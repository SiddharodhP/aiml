"""Model wrappers: CLIP / SigLIP (text<->image), DINOv2 (instance features), MiniLM (text baseline).

All encoders return L2-normalised float32 numpy arrays, so cosine similarity = dot product.
Image embeddings are cached on disk per (model, file, mtime) so experiments re-run quickly.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def load_image(path_or_img) -> Image.Image:
    if isinstance(path_or_img, Image.Image):
        return path_or_img.convert("RGB")
    img = Image.open(path_or_img)
    return ImageOps.exif_transpose(img).convert("RGB")


def _norm(x: torch.Tensor) -> np.ndarray:
    x = torch.nn.functional.normalize(x.float(), dim=-1)
    return x.cpu().numpy().astype(np.float32)


class EmbeddingCache:
    def __init__(self, path: Path | None):
        self.path = path
        self.data: dict[str, np.ndarray] = {}
        if path and path.exists():
            with np.load(path, allow_pickle=False) as z:
                self.data = {k: z[k] for k in z.files}
        self.dirty = False

    @staticmethod
    def key(p) -> str | None:
        if not isinstance(p, (str, Path)):
            return None
        p = Path(p)
        return hashlib.md5(f"{p.resolve()}|{p.stat().st_mtime_ns}".encode()).hexdigest()

    def save(self) -> None:
        if self.path and self.dirty:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(self.path, **self.data)
            self.dirty = False


class _ImageEncoderMixin:
    cache: EmbeddingCache

    def _encode_images_raw(self, imgs: list[Image.Image]) -> np.ndarray:
        raise NotImplementedError

    def encode_images(self, items: list, batch_size: int = 16) -> np.ndarray:
        out: list[np.ndarray | None] = [None] * len(items)
        todo = []
        for i, it in enumerate(items):
            k = EmbeddingCache.key(it)
            if k and k in self.cache.data:
                out[i] = self.cache.data[k]
            else:
                todo.append(i)
        for s in range(0, len(todo), batch_size):
            idx = todo[s:s + batch_size]
            embs = self._encode_images_raw([load_image(items[i]) for i in idx])
            for i, e in zip(idx, embs):
                out[i] = e
                k = EmbeddingCache.key(items[i])
                if k:
                    self.cache.data[k] = e
                    self.cache.dirty = True
        self.cache.save()
        return np.stack(out) if out else np.zeros((0, self.dim), np.float32)


class CLIPEncoder(_ImageEncoderMixin):
    """Dual encoder. Works for CLIP and SigLIP checkpoints (and a fine-tuned local folder)."""

    def __init__(self, name: str, cache_dir: Path | None = None):
        from transformers import AutoModel, AutoProcessor
        self.name = name
        self.model = AutoModel.from_pretrained(name).to(DEVICE).eval()
        self.processor = AutoProcessor.from_pretrained(name)
        self.is_siglip = "siglip" in self.model.config.model_type
        self.dim = self.model.config.projection_dim if hasattr(self.model.config, "projection_dim") \
            else self.model.config.text_config.hidden_size
        tag = hashlib.md5(str(Path(name).resolve() if Path(name).exists() else name).encode()).hexdigest()[:8]
        self.cache = EmbeddingCache(cache_dir / f"img_{tag}.npz" if cache_dir else None)

    @torch.no_grad()
    def _encode_images_raw(self, imgs):
        inputs = self.processor(images=imgs, return_tensors="pt").to(DEVICE)
        feats = self.model.get_image_features(**inputs)
        if not isinstance(feats, torch.Tensor):  # newer transformers may return an output object
            feats = feats.pooler_output
        return _norm(feats)

    @torch.no_grad()
    def encode_texts(self, texts: list[str], batch_size: int = 64) -> np.ndarray:
        outs = []
        for s in range(0, len(texts), batch_size):
            chunk = texts[s:s + batch_size]
            if self.is_siglip:
                inputs = self.processor(text=chunk, padding="max_length", max_length=64,
                                        truncation=True, return_tensors="pt").to(DEVICE)
            else:
                inputs = self.processor(text=chunk, padding=True, truncation=True,
                                        return_tensors="pt").to(DEVICE)
            feats = self.model.get_text_features(**inputs)
            if not isinstance(feats, torch.Tensor):
                feats = feats.pooler_output
            outs.append(_norm(feats))
        return np.concatenate(outs) if outs else np.zeros((0, self.dim), np.float32)


class DINOv2Encoder(_ImageEncoderMixin):
    """Global instance descriptor: CLS token concatenated with GeM-pooled patch tokens."""

    def __init__(self, name: str, cache_dir: Path | None = None):
        from transformers import AutoImageProcessor, AutoModel
        self.model = AutoModel.from_pretrained(name).to(DEVICE).eval()
        self.processor = AutoImageProcessor.from_pretrained(name)
        self.dim = self.model.config.hidden_size * 2
        tag = hashlib.md5(name.encode()).hexdigest()[:8]
        self.cache = EmbeddingCache(cache_dir / f"dino_{tag}.npz" if cache_dir else None)

    @torch.no_grad()
    def _encode_images_raw(self, imgs):
        inputs = self.processor(images=imgs, return_tensors="pt").to(DEVICE)
        h = self.model(**inputs).last_hidden_state
        cls = torch.nn.functional.normalize(h[:, 0], dim=-1)
        patches = h[:, 1:].clamp(min=1e-6)
        gem = patches.pow(3).mean(dim=1).pow(1 / 3)
        gem = torch.nn.functional.normalize(gem, dim=-1)
        return _norm(torch.cat([cls, gem], dim=-1))


class TextEncoder:
    """Sentence-transformer text encoder: the DBMS version's MiniLM baseline."""

    def __init__(self, name: str):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(name, device=DEVICE)
        self.dim = self.model.get_sentence_embedding_dimension()

    def encode_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), np.float32)
        return self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True,
                                 show_progress_bar=False).astype(np.float32)


@lru_cache(maxsize=8)
def get_clip(name: str, cache_dir: str | None = None) -> CLIPEncoder:
    return CLIPEncoder(name, Path(cache_dir) if cache_dir else None)


@lru_cache(maxsize=2)
def get_dino(name: str, cache_dir: str | None = None) -> DINOv2Encoder:
    return DINOv2Encoder(name, Path(cache_dir) if cache_dir else None)


@lru_cache(maxsize=2)
def get_text(name: str) -> TextEncoder:
    return TextEncoder(name)


def retrieval_model_name(cfg, backbone: str | None = None, finetuned: bool = True) -> str:
    """Name/path of the dual encoder; prefers the fine-tuned copy in work/models if present."""
    backbone = backbone or cfg["models"]["retrieval_backbone"]
    ft = cfg.work_dir / "models" / f"{backbone}_finetuned"
    if finetuned and (ft / "config.json").exists():
        return str(ft)
    return cfg["models"][backbone]
