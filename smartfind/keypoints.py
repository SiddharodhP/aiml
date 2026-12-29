"""Fine-detail check: local keypoints (DISK or SuperPoint) matched with LightGlue, then a
RANSAC fundamental-matrix check. The number of geometrically consistent matches (inliers)
says whether two photos show the same physical object (stickers, scratches, logos). The object
is cut out first (cutout.py), so a shared background cannot count as a match.

Keypoint extraction is the slow part on CPU (~3-4 s per photo); matching is ~0.3 s per pair.
So keypoints of stored photos are cached on disk (computed once per photo), and the owner's
photo is extracted once per query and reused for every candidate."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import torch

from . import cutout
from .encoders import DEVICE, EmbeddingCache, load_image


class KeypointMatcher:
    def __init__(self, features: str = "disk", max_kpts: int = 1024, size: int = 640,
                 cache_dir: Path | None = None):
        import kornia.feature as KF
        self.features = features
        self.max_kpts = max_kpts
        self.size = size
        if features == "disk":
            self.extractor = KF.DISK.from_pretrained("depth").to(DEVICE).eval()
        else:
            raise ValueError("Only 'disk' is bundled with kornia; see README for SuperPoint via the lightglue package.")
        self.matcher = KF.LightGlueMatcher(features).to(DEVICE).eval()
        self._cache: dict[str, tuple] = {}
        self._last_pil = None          # (image object, features) for an in-memory owner photo
        self.cache_dir = cache_dir

    def _prep(self, img) -> torch.Tensor:
        im = cutout.cut_out(load_image(img))
        w, h = im.size
        s = self.size / max(w, h)
        im = im.resize((max(32, int(w * s) // 16 * 16), max(32, int(h * s) // 16 * 16)))
        t = torch.from_numpy(np.array(im)).permute(2, 0, 1).float() / 255.0
        return t[None].to(DEVICE)

    @torch.no_grad()
    def _extract(self, img):
        key = disk = None
        if hasattr(img, "size"):
            if self._last_pil is not None and self._last_pil[0] is img:
                return self._last_pil[1]
        else:
            key = EmbeddingCache.key(img)
            if key in self._cache:
                return self._cache[key]
            if self.cache_dir is not None:
                tag = "_cut" if cutout.available() else ""
                disk = self.cache_dir / f"{key}_{self.max_kpts}_{self.size}{tag}.pt"
                if disk.exists():
                    kp, desc, hw = torch.load(disk, map_location=DEVICE)
                    self._cache[key] = (kp, desc, tuple(hw))
                    return self._cache[key]
        t = self._prep(img)
        feats = self.extractor(t, self.max_kpts, pad_if_not_divisible=True)[0]
        hw = (int(t.shape[2]), int(t.shape[3]))
        out = (feats.keypoints, feats.descriptors, hw)
        if key:
            self._cache[key] = out
            if disk is not None:
                disk.parent.mkdir(parents=True, exist_ok=True)
                torch.save((out[0].cpu(), out[1].cpu(), list(hw)), disk)
        else:
            self._last_pil = (img, out)
        return out

    def warm(self, img) -> None:
        """Compute and cache keypoints for a stored photo (called when a finder uploads)."""
        self._extract(img)

    @torch.no_grad()
    def inliers(self, img_a, img_b) -> int:
        import kornia.feature as KF
        ka, da, hwa = self._extract(img_a)
        kb, db, hwb = self._extract(img_b)
        if len(ka) < 8 or len(kb) < 8:
            return 0
        lafs_a = KF.laf_from_center_scale_ori(ka[None], torch.ones(1, len(ka), 1, 1, device=DEVICE))
        lafs_b = KF.laf_from_center_scale_ori(kb[None], torch.ones(1, len(kb), 1, 1, device=DEVICE))
        _, idx = self.matcher(da, db, lafs_a, lafs_b, hw1=hwa, hw2=hwb)
        if len(idx) < 8:
            return int(len(idx) // 2)
        pa = ka[idx[:, 0]].cpu().numpy()
        pb = kb[idx[:, 1]].cpu().numpy()
        # OpenCV 5's MAGSAC can raise on degenerate point sets (e.g. all matches on a line)
        # instead of returning no model; fall back to plain RANSAC, then to "no geometry".
        for method in (cv2.USAC_MAGSAC, cv2.FM_RANSAC):
            try:
                _, mask = cv2.findFundamentalMat(pa, pb, method, 1.0, 0.999, 10000)
                return int(mask.sum()) if mask is not None else 0
            except cv2.error:
                continue
        return 0


@lru_cache(maxsize=2)
def get_matcher(features: str = "disk", max_kpts: int = 1024, cache_dir: str | None = None) -> KeypointMatcher:
    return KeypointMatcher(features, max_kpts, cache_dir=Path(cache_dir) if cache_dir else None)
