"""Campus dataset: loading, validation and the item-level train/val/test split.

Folder layout (see DATASET.md):
    data/raw/items.csv          one row per physical item
    data/raw/descriptions.csv   2-3 owner-style descriptions per item (each one is a query)
    data/raw/photos/<item_id>/  3-5 photos; the first (sorted by name) is the finder's post
    data/raw/private/<item_id>.jpg   optional close-up showing the hidden detail
    data/raw/impostor_answers.csv    optional, for the verification experiment
    data/raw/privacy_boxes.csv       optional, for the blur experiment
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import pandas as pd

from .taxonomy import Tree

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


@dataclass
class Item:
    item_id: str
    category: str              # full category path
    location: str              # full location path where it was found
    found_at: datetime | None
    group: str                 # look-alike group ("" if none)
    hidden_question: str
    hidden_answer: str
    title: str
    finder_note: str = ""       # what the finder typed (used by the text-only DBMS baseline)
    photos: list[Path] = field(default_factory=list)
    private_photo: Path | None = None

    @property
    def finder_photo(self) -> Path:
        return self.photos[0]

    @property
    def owner_photos(self) -> list[Path]:
        """Other photos of the same item: used as 'owner has a gallery photo' queries."""
        return self.photos[1:]


@dataclass
class Description:
    desc_id: str
    item_id: str
    text: str
    author: str
    owner_location: str | None   # where the owner thinks they lost it (None = unknown)
    lost_at: datetime | None
    category: str | None         # category the owner picked (None = not given)


@dataclass
class Dataset:
    items: dict[str, Item]
    descriptions: list[Description]
    root: Path

    def split_items(self, split: dict[str, list[str]], name: str) -> list[Item]:
        return [self.items[i] for i in split[name]]

    def split_descriptions(self, split: dict[str, list[str]], name: str) -> list[Description]:
        ids = set(split[name])
        return [d for d in self.descriptions if d.item_id in ids]


def _ts(v) -> datetime | None:
    if v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == "":
        return None
    return pd.to_datetime(v).to_pydatetime()


def _s(v) -> str:
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v).strip()


def load_dataset(data_dir: Path, cat_tree: Tree, loc_tree: Tree) -> Dataset:
    items_df = pd.read_csv(data_dir / "items.csv", dtype=str).fillna("")
    desc_df = pd.read_csv(data_dir / "descriptions.csv", dtype=str).fillna("")
    items: dict[str, Item] = {}
    for r in items_df.to_dict("records"):
        iid = _s(r["item_id"])
        pdir = data_dir / "photos" / iid
        photos = sorted(p for p in pdir.glob("*") if p.suffix.lower() in IMG_EXT) if pdir.exists() else []
        priv = None
        if _s(r.get("private_photo")):
            priv = data_dir / "private" / _s(r["private_photo"])
        else:
            for ext in IMG_EXT:
                cand = data_dir / "private" / f"{iid}{ext}"
                if cand.exists():
                    priv = cand
                    break
        items[iid] = Item(
            item_id=iid,
            category=cat_tree.resolve(r["category"]),
            location=loc_tree.resolve(r["location"]),
            found_at=_ts(r.get("found_at")),
            group=_s(r.get("group")),
            hidden_question=_s(r.get("hidden_question")),
            hidden_answer=_s(r.get("hidden_answer")),
            title=_s(r.get("title")) or cat_tree.resolve(r["category"]).split(" > ")[-1],
            finder_note=_s(r.get("finder_note")),
            photos=photos,
            private_photo=priv,
        )
    descs = []
    for k, r in enumerate(desc_df.to_dict("records")):
        iid = _s(r["item_id"])
        if iid not in items:
            raise ValueError(f"descriptions.csv row {k + 2}: unknown item_id {iid!r}")
        descs.append(Description(
            desc_id=f"{iid}#{k}",
            item_id=iid,
            text=_s(r["description"]),
            author=_s(r.get("author")),
            owner_location=loc_tree.resolve(r["owner_location"]) if _s(r.get("owner_location")) else None,
            lost_at=_ts(r.get("lost_at")),
            category=cat_tree.resolve(r["category"]) if _s(r.get("category")) else None,
        ))
    return Dataset(items=items, descriptions=descs, root=data_dir)


def validate(ds: Dataset) -> list[str]:
    """Return a list of human-readable problems (empty = OK)."""
    problems = []
    n_desc = {i: 0 for i in ds.items}
    for d in ds.descriptions:
        n_desc[d.item_id] += 1
        if len(d.text.split()) < 3:
            problems.append(f"{d.desc_id}: description is very short: {d.text!r}")
    for it in ds.items.values():
        if len(it.photos) < 2:
            problems.append(f"item {it.item_id}: has {len(it.photos)} photo(s); need >= 2 (3-5 recommended)")
        if n_desc[it.item_id] < 2:
            problems.append(f"item {it.item_id}: has {n_desc[it.item_id]} description(s); need >= 2")
        if not it.hidden_question or not it.hidden_answer:
            problems.append(f"item {it.item_id}: missing hidden_question / hidden_answer")
        if it.found_at is None:
            problems.append(f"item {it.item_id}: missing found_at (time feature will be blank)")
    groups = pd.Series([it.group for it in ds.items.values() if it.group]).value_counts()
    if len(groups) == 0:
        problems.append("no look-alike groups: set the `group` column (e.g. black_bottle) - needed for objective 2")
    for g, n in groups.items():
        if n < 3:
            problems.append(f"look-alike group {g!r} has only {n} item(s); aim for 5-6")
    return problems


def make_split(ds: Dataset, train: float, val: float, seed: int) -> dict[str, list[str]]:
    """Split by ITEM, never by photo. Look-alike groups are spread over all three splits so
    train has hard negatives and test still contains look-alikes."""
    rng = random.Random(seed)
    buckets: dict[str, list[str]] = {}
    for it in ds.items.values():
        buckets.setdefault(it.group or f"__solo__{it.category}", []).append(it.item_id)
    out = {"train": [], "val": [], "test": []}
    leftovers = []
    for key, ids in sorted(buckets.items()):
        ids = sorted(ids)
        rng.shuffle(ids)
        if not key.startswith("__solo__") and len(ids) >= 4:
            # Look-alike group: keep >= 2 in test so the test set really asks "which black bottle?"
            # (within-group R@1), and the rest in train as hard negatives for fine-tuning.
            n_test = max(2, round(len(ids) * (1 - train - val)))
            n_val = 1 if len(ids) >= 5 else 0
            out["test"] += ids[:n_test]
            out["val"] += ids[n_test:n_test + n_val]
            out["train"] += ids[n_test + n_val:]
        elif len(ids) >= 3:
            n_val = max(1, round(len(ids) * val))
            n_test = max(1, round(len(ids) * (1 - train - val)))
            out["val"] += ids[:n_val]
            out["test"] += ids[n_val:n_val + n_test]
            out["train"] += ids[n_val + n_test:]
        else:
            leftovers += ids
    rng.shuffle(leftovers)
    n = len(leftovers)
    a, b = int(n * train), int(n * (train + val))
    out["train"] += leftovers[:a]
    out["val"] += leftovers[a:b]
    out["test"] += leftovers[b:]
    return {k: sorted(v) for k, v in out.items()}


def load_or_make_split(ds: Dataset, path: Path, cfg_split: dict) -> dict[str, list[str]]:
    if path.exists():
        split = json.loads(path.read_text())
        if set(sum(split.values(), [])) == set(ds.items):
            return split
    split = make_split(ds, cfg_split["train"], cfg_split["val"], cfg_split["seed"])
    path.write_text(json.dumps(split, indent=1))
    return split
