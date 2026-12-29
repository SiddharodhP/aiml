"""Per (query, candidate) ranking features for the learning-to-rank model (objective 5).

Features (handover section 5, "Rank"):
    text_image_sim    CLIP/SigLIP cosine(owner text, finder photo)
    tis_gap           text_image_sim minus the best score for this query (listwise context)
    tis_rank          rank of the candidate by text_image_sim within the query (1 = best)
    caption_desc_sim  MiniLM cosine(owner text, VLM caption of finder photo)
    text_desc_sim     MiniLM cosine(owner text, finder's own short note / title)
    category_dist     tree distance owner category <-> predicted category (normalised 0..1)
    location_dist     tree distance owner location <-> found location (normalised 0..1)
    time_gap_h        hours between "lost at" and "found at" (negative = found before lost)
    colour_match      CLIP probability that the photo has the colour named in the text
    dino_sim, lg_inliers   only when the owner also gives a photo (NaN otherwise)
"""
from __future__ import annotations

import hashlib
import random
import re
from dataclasses import dataclass
from datetime import datetime, timedelta

import numpy as np

from .taxonomy import SEP, Tree

COLOURS = ["black", "white", "grey", "silver", "red", "maroon", "pink", "orange", "yellow", "gold",
           "green", "olive", "blue", "navy", "sky blue", "purple", "brown", "beige", "transparent"]
COLOUR_SYNONYMS = {"gray": "grey", "dark blue": "navy", "light blue": "sky blue", "violet": "purple",
                   "cream": "beige", "tan": "beige", "golden": "gold", "clear": "transparent",
                   "see-through": "transparent", "steel": "silver", "metallic": "silver"}
_COLOUR_RE = re.compile(r"\b(" + "|".join(sorted(
    [re.escape(c) for c in COLOURS + list(COLOUR_SYNONYMS)], key=len, reverse=True)) + r")\b", re.I)

FEATURES = ["text_image_sim", "tis_gap", "tis_rank", "caption_desc_sim", "category_dist",
            "location_dist", "time_gap_h", "colour_match", "dino_sim", "lg_inliers"]
FEATURE_GROUPS = {  # used by the ablation in experiment 4
    "location": ["location_dist"],
    "category": ["category_dist"],
    "time": ["time_gap_h"],
    "caption": ["caption_desc_sim"],
    "colour": ["colour_match"],
}


def colours_in(text: str) -> list[str]:
    out = []
    for m in _COLOUR_RE.findall(text):
        c = COLOUR_SYNONYMS.get(m.lower(), m.lower())
        if c not in out:
            out.append(c)
    return out


def colour_prompts() -> list[str]:
    return [f"a photo of a {c} object" for c in COLOURS]


def colour_probs(image_embs: np.ndarray, colour_text_embs: np.ndarray, temp: float = 100.0) -> np.ndarray:
    logits = temp * image_embs @ colour_text_embs.T
    logits -= logits.max(axis=1, keepdims=True)
    p = np.exp(logits)
    return p / p.sum(axis=1, keepdims=True)


@dataclass
class Query:
    qid: str
    text: str
    category: str | None
    location: str | None
    lost_at: datetime | None
    true_item: str | None = None
    photo: object | None = None     # optional owner photo (path or PIL image)


def _rng_for(key: str) -> random.Random:
    return random.Random(int(hashlib.md5(key.encode()).hexdigest()[:8], 16))


def simulate_owner_location(true_loc: str, loc_tree: Tree, noise: float, key: str) -> str:
    """Owners often remember the building but not the exact spot. With probability `noise`
    return a nearby place instead of the true one: another leaf under the same parent (another
    floor of the same building), else a leaf under a sibling parent, but never a whole other
    building picked from across the campus."""
    rng = _rng_for("loc" + key)
    if rng.random() >= noise:
        return true_loc
    sib = loc_tree.siblings(true_loc)
    if sib and rng.random() < 0.6:
        return rng.choice(sib)
    floor = loc_tree.parent[true_loc]
    if loc_tree.parent.get(floor) in (None, loc_tree.root):   # campus > place > floor: no "nearby" level above
        return rng.choice(sib) if sib else true_loc
    other_floors = loc_tree.siblings(floor)
    rooms = [r for f in other_floors for r in loc_tree.children.get(f, [])]
    return rng.choice(rooms) if rooms else true_loc


def simulate_lost_at(found_at: datetime | None, key: str) -> datetime | None:
    if found_at is None:
        return None
    rng = _rng_for("time" + key)
    return found_at - timedelta(hours=rng.uniform(0.5, 36))


def build_features(q: Query, q_text_clip: np.ndarray, q_text_minilm: np.ndarray,
                   gallery, cat_tree: Tree, loc_tree: Tree,
                   colour_clip_idx: dict[str, int] | None = None,
                   dino_sim: np.ndarray | None = None, lg_inliers: np.ndarray | None = None) -> np.ndarray:
    """Return an (n_gallery, len(FEATURES)) matrix for one query."""
    n = len(gallery.ids)
    tis = gallery.clip @ q_text_clip
    order = np.argsort(-tis)
    rank = np.empty(n)
    rank[order] = np.arange(1, n + 1)
    cap = gallery.caption_minilm @ q_text_minilm if gallery.caption_minilm is not None else np.full(n, np.nan)
    cmax, lmax = cat_tree.max_distance(), loc_tree.max_distance()
    cat = np.array([cat_tree.distance(q.category, c) / cmax for c in gallery.categories]) \
        if q.category else np.full(n, np.nan)
    loc = np.array([loc_tree.distance(q.location, l) / lmax for l in gallery.locations]) \
        if q.location else np.full(n, np.nan)
    if q.lost_at is not None:
        tg = np.array([(f - q.lost_at).total_seconds() / 3600 if f is not None else np.nan
                       for f in gallery.found_at])
    else:
        tg = np.full(n, np.nan)
    cols = colours_in(q.text)
    if cols and gallery.colour_probs is not None and colour_clip_idx:
        idx = [colour_clip_idx[c] for c in cols if c in colour_clip_idx]
        cm = gallery.colour_probs[:, idx].max(axis=1) if idx else np.full(n, np.nan)
    else:
        cm = np.full(n, np.nan)
    ds = dino_sim if dino_sim is not None else np.full(n, np.nan)
    li = lg_inliers if lg_inliers is not None else np.full(n, np.nan)
    return np.column_stack([tis, tis - tis.max(), rank, cap, cat, loc, tg, cm, ds, li]).astype(np.float32)


def query_from_description(d, item, loc_tree: Tree, cfg_ranker: dict) -> Query:
    loc = d.owner_location
    if loc is None and item is not None and cfg_ranker.get("simulate_owner_location", True):
        loc = simulate_owner_location(item.location, loc_tree, cfg_ranker.get("location_noise", 0.35), d.desc_id)
    lost = d.lost_at or (simulate_lost_at(item.found_at, d.desc_id) if item is not None else None)
    cat = d.category or (item.category if item is not None else None)
    return Query(qid=d.desc_id, text=d.text, category=cat, location=loc, lost_at=lost, true_item=d.item_id)


def short_path(p: str) -> str:
    return p.split(SEP)[-1]
