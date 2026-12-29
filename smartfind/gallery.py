"""The gallery = the finder posts that owners search over, with everything computed once at
upload time: CLIP/SigLIP embedding, DINOv2 embedding, VLM caption, predicted category, colour."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

from .classifier import predict_categories
from .encoders import EmbeddingCache, get_clip, get_dino, get_text, retrieval_model_name
from .features import COLOURS, colour_probs, colour_prompts
from .taxonomy import Tree


@dataclass
class Gallery:
    ids: list[str]
    image_paths: list[Path]
    clip: np.ndarray
    dino: np.ndarray
    captions: list[str]
    caption_minilm: np.ndarray | None
    categories: list[str]
    locations: list[str]
    found_at: list[datetime | None]
    colour_probs: np.ndarray | None
    clip_name: str = ""


def caption_images(cfg, paths: list[Path], verbose: bool = True) -> list[str]:
    """VLM captions, cached in work/cache/captions.json (slow on CPU: a few seconds each)."""
    from .vlm import get_vlm
    cache_path = cfg.work("cache", "captions.json")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    out, vlm = [], None
    for i, p in enumerate(paths):
        k = EmbeddingCache.key(p)
        if k not in cache:
            vlm = vlm or get_vlm(cfg["models"]["vlm"])
            cache[k] = vlm.caption(p)
            if verbose:
                print(f"  caption {i + 1}/{len(paths)}: {Path(p).name}: {cache[k]}")
            if i % 10 == 0:
                cache_path.write_text(json.dumps(cache, indent=0))
        out.append(cache[k])
    cache_path.write_text(json.dumps(cache, indent=0))
    return out


def build_gallery(cfg, items, cat_tree: Tree, backbone: str | None = None, finetuned: bool = True,
                  with_captions: bool = True, use_true_category: bool = False) -> Gallery:
    cache_dir = str(cfg.work_dir / "cache")
    clip = get_clip(retrieval_model_name(cfg, backbone, finetuned), cache_dir)
    dino = get_dino(cfg["models"]["dinov2"], cache_dir)
    paths = [it.finder_photo for it in items]
    clip_e = clip.encode_images(paths)
    dino_e = dino.encode_images(paths)
    if use_true_category:
        cats = [it.category for it in items]
    else:
        cats = predict_categories(cfg, cat_tree, clip, clip_e, dino_e)
    caps, cap_e = [""] * len(items), None
    if with_captions:
        caps = caption_images(cfg, paths)
        cap_e = get_text(cfg["models"]["text_baseline"]).encode_texts(caps)
    col = colour_probs(clip_e, clip.encode_texts(colour_prompts()))
    return Gallery(ids=[it.item_id for it in items], image_paths=paths, clip=clip_e, dino=dino_e,
                   captions=caps, caption_minilm=cap_e, categories=cats,
                   locations=[it.location for it in items], found_at=[it.found_at for it in items],
                   colour_probs=col, clip_name=clip.name)


def colour_index() -> dict[str, int]:
    return {c: i for i, c in enumerate(COLOURS)}
