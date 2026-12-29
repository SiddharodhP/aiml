"""Cut the object out of a photo before the fine-detail check, so that keypoints can only match the
object. Without this, two photos taken on the same blanket or desk share hundreds of keypoint
matches and look like the "same object" even when the object itself barely matches.

Uses U2-Net small (u2netp, Apache-2.0): a 4.6 MB model, about 1.3 s per photo on a laptop CPU. If
onnxruntime or the model is missing, photos are left whole and a warning is printed once."""
from __future__ import annotations

import hashlib
import os
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

MODEL_URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx"
MODEL_SHA256 = "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8"
MAX_SIDE = 1024            # shrink phone photos first: the keypoint step uses 640 px anyway
GREY = 128                 # background fill: flat, so it produces no keypoints
MIN_AREA, MAX_AREA = 0.01, 0.97   # outside this the mask found nothing useful: keep the whole photo
_MEAN, _STD = np.array([.485, .456, .406]), np.array([.229, .224, .225])


def _model_path() -> Path:
    folder = Path(os.environ.get("SMARTFIND_MODEL_DIR", Path.home() / ".cache" / "smartfind"))
    path = folder / "u2netp.onnx"
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        urllib.request.urlretrieve(MODEL_URL, tmp)
        if hashlib.sha256(tmp.read_bytes()).hexdigest() != MODEL_SHA256:
            tmp.unlink()
            raise ValueError("downloaded cut-out model failed its checksum")
        tmp.replace(path)
    return path


@lru_cache(maxsize=1)
def _session():
    try:
        import onnxruntime as ort
        return ort.InferenceSession(str(_model_path()), providers=["CPUExecutionProvider"])
    except Exception as e:  # noqa: BLE001  (a missing model must not stop search or upload)
        print("object cut-out unavailable, using whole photos:", e)
        return None


def available() -> bool:
    return _session() is not None


def object_mask(img: Image.Image) -> np.ndarray:
    """Boolean mask of the main object, same size as `img`."""
    sess = _session()
    x = np.asarray(img.resize((320, 320), Image.BILINEAR), np.float32) / 255.0
    x = ((x - _MEAN) / _STD).transpose(2, 0, 1)[None].astype(np.float32)
    p = sess.run(None, {sess.get_inputs()[0].name: x})[0].squeeze()
    p = (p - p.min()) / (p.max() - p.min() + 1e-8)
    return np.asarray(Image.fromarray((p * 255).astype(np.uint8)).resize(img.size, Image.BILINEAR)) > 127


def apply_mask(img: Image.Image, mask: np.ndarray) -> Image.Image:
    """Grey out everything but the mask and crop to it. An unusable mask returns the photo unchanged."""
    if not MIN_AREA <= mask.mean() <= MAX_AREA:
        return img
    ys, xs = np.where(mask)
    pad = int(0.03 * max(img.size))
    x0, x1 = max(0, xs.min() - pad), min(img.size[0], xs.max() + pad + 1)
    y0, y1 = max(0, ys.min() - pad), min(img.size[1], ys.max() + pad + 1)
    a = np.array(img)
    a[~mask] = GREY
    return Image.fromarray(a[y0:y1, x0:x1])


def cut_out(img: Image.Image) -> Image.Image:
    if not available():
        return img
    img = img.copy()
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    return apply_mask(img, object_mask(img))
