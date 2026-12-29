"""Build a small REAL-PHOTO test set from the Wikimedia Commons photos fetched by fetch_commons.py.

    python scripts/fetch_commons.py data/stock_candidates
    python scripts/build_stock_demo.py data/stock_candidates data/stock_demo

Item list, look-alike groups, hidden details and owner descriptions: scripts/stock_demo_items.csv
(written by looking at each photo). Photo 1 of every item is the Commons photo (the finder's post).
Where Commons has a real second photo of the same object (column `extra`) it is used as the owner's
photo; otherwise two AUGMENTED copies (crop, rotation, lighting) stand in, named `*_aug.jpg` so the
experiments can report real-photo queries separately. Locations and times are random (simulated).

This is a sanity check on real photos, NOT the campus dataset: one or two photos per object, and
the descriptions were written from the photos by one person.
"""
from __future__ import annotations

import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

import yaml
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]


def leaves(tree, prefix=()):
    if isinstance(tree, dict):
        for k, v in tree.items():
            yield from leaves(v, prefix + (k,))
    elif isinstance(tree, list):
        for v in tree:
            yield from leaves(v, prefix)
    else:
        yield " > ".join(prefix + (str(tree),))


def load(path: Path, max_side: int = 640) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((max_side, max_side))
    return im


def augment(im: Image.Image, rng: random.Random) -> Image.Image:
    """A different 'shot' of the same photo: crop, small rotation, lighting/colour change."""
    w, h = im.size
    s = rng.uniform(0.72, 0.9)
    cw, ch = int(w * s), int(h * s)
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    im = im.crop((x, y, x + cw, y + ch))
    im = im.rotate(rng.uniform(-10, 10), resample=Image.BICUBIC, expand=False)
    w, h = im.size
    im = im.crop((int(w * 0.08), int(h * 0.08), int(w * 0.92), int(h * 0.92)))   # drop rotation corners
    for enh in (ImageEnhance.Brightness, ImageEnhance.Contrast, ImageEnhance.Color):
        im = enh(im).enhance(rng.uniform(0.75, 1.25))
    return im


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "data/stock_candidates")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "data/stock_demo")
    rng = random.Random(7)
    locs = list(leaves(yaml.safe_load((ROOT / "data/taxonomy/locations.yaml").read_text())["Campus"]))
    credits = {r["file"]: r for r in csv.DictReader(open(src / "credits.csv", encoding="utf-8"))}
    spec = list(csv.DictReader(open(ROOT / "scripts/stock_demo_items.csv", encoding="utf-8")))

    items, descs, credit_rows = [], [], []
    start = datetime(2026, 9, 1, 9, 0)
    for k, r in enumerate(spec, 1):
        iid = f"S{k:03d}"
        pdir = out / "photos" / iid
        pdir.mkdir(parents=True, exist_ok=True)
        base = load(src / f"{r['src']}.jpg")
        base.save(pdir / "1.jpg", quality=92)
        extra = [e for e in r["extra"].split(";") if e]
        for n, e in enumerate(extra, 2):
            load(src / f"{e}.jpg").save(pdir / f"{n}.jpg", quality=92)
        if not extra:
            for n in (2, 3):
                augment(base, rng).save(pdir / f"{n}_aug.jpg", quality=90)
        for n, f in enumerate([r["src"]] + extra, 1):
            c = credits[f"{f}.jpg"]
            credit_rows.append({"item_id": iid, "photo": f"{n}.jpg", "commons_title": c["title"],
                                "author": c["author"], "licence": c["licence"], "source": c["page"]})
        found = start + timedelta(hours=rng.randint(0, 24 * 40))
        loc = rng.choice(locs)
        items.append({"item_id": iid, "title": r["title"], "category": r["category"], "location": loc,
                      "found_at": found.strftime("%Y-%m-%dT%H:00"), "group": r["group"],
                      "finder_note": f"found a {r['title']} at {loc.split(' > ')[0]}",
                      "hidden_question": r["hidden_question"], "hidden_answer": r["hidden_answer"]})
        for author, col in (("A", "desc1"), ("B", "desc2")):
            descs.append({"item_id": iid, "author": author, "description": r[col]})

    def write(name, rows):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write("items.csv", items)
    write("descriptions.csv", descs)
    write("CREDITS.csv", credit_rows)
    n_real = sum(1 for r in spec if r["extra"])
    print(f"{len(items)} items, {len(descs)} descriptions -> {out}  "
          f"({n_real} items have a real second photo, the rest use augmented copies)")


if __name__ == "__main__":
    main()
