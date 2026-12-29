"""Blur private details before a finder photo is shown publicly: faces, ID-card / printed text
regions, and phone/laptop screens. The ORIGINAL is kept in private storage: embeddings are
computed from it and the owner-check question is written from it.

Detectors
* Faces:   OpenCV YuNet DNN face detector (downloaded once, ~300 KB), Haar cascade fallback.
* Text:    morphological text-region detector (finds dense printed lines like ID cards,
           labels, receipts); no extra model needed.
* Screens: YOLOv8n COCO classes cell phone / laptop / tv (optional: `pip install ultralytics`);
           only the inner screen area is blurred so the device itself stays recognisable.
"""
from __future__ import annotations

import urllib.request
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

YUNET_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/"
             "face_detection_yunet_2023mar.onnx")


@lru_cache(maxsize=1)
def _yunet(model_dir: str):
    p = Path(model_dir) / "face_detection_yunet_2023mar.onnx"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            urllib.request.urlretrieve(YUNET_URL, p)
        except Exception:
            return None
    try:
        return cv2.FaceDetectorYN.create(str(p), "", (320, 320), 0.7)
    except Exception:
        return None


def detect_faces(bgr: np.ndarray, model_dir: str) -> list[tuple[int, int, int, int]]:
    det = _yunet(model_dir)
    h, w = bgr.shape[:2]
    if det is not None:
        det.setInputSize((w, h))
        _, faces = det.detect(bgr)
        if faces is None:
            return []
        return [tuple(int(v) for v in f[:4]) for f in faces]
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return [tuple(map(int, r)) for r in casc.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))]


def detect_text(bgr: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Classic gradient + closing text detector; returns boxes around dense text blocks."""
    h, w = bgr.shape[:2]
    scale = 800 / max(h, w)
    small = cv2.resize(bgr, (int(w * scale), int(h * scale))) if scale < 1 else bgr.copy()
    s = small.shape[1] / w
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    grad = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    _, bw = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    closed = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 3)))
    # RETR_LIST, not EXTERNAL: a card's outline would otherwise swallow the text lines inside it.
    contours, _ = cv2.findContours(closed, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cand = []
    for c in contours:
        x, y, bw_, bh = cv2.boundingRect(c)
        if bh < 8 or bw_ < 25 or bw_ / max(bh, 1) < 2.0 or bh > small.shape[0] * 0.15:
            continue
        fill = cv2.countNonZero(bw[y:y + bh, x:x + bw_]) / float(bw_ * bh)
        if 0.2 < fill < 0.85:
            cand.append((x, y, bw_, bh))
    cand.sort(key=lambda b: -b[2] * b[3])
    kept = []
    for b in cand:   # drop boxes nested inside an already-kept one
        if not any(b[0] >= k[0] and b[1] >= k[1] and b[0] + b[2] <= k[0] + k[2] and b[1] + b[3] <= k[1] + k[3]
                   for k in kept):
            kept.append(b)
    # Only keep text when there are several lines (a card / label), not a single logo.
    if len(kept) < 3:
        return []
    return _merge_lines([(int(x / s), int(y / s), int(w_ / s), int(h_ / s)) for x, y, w_, h_ in kept])


def _merge_lines(boxes: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
    """Merge text lines that are stacked close together into one block, so a whole ID card /
    label is blurred instead of separate strips with readable gaps between them."""
    blocks = [list(b) for b in sorted(boxes, key=lambda b: b[1])]
    merged = True
    while merged:
        merged = False
        for i in range(len(blocks)):
            for j in range(i + 1, len(blocks)):
                a, b = blocks[i], blocks[j]
                line_h = min(a[3], b[3])
                v_gap = max(a[1], b[1]) - min(a[1] + a[3], b[1] + b[3])
                h_overlap = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
                if v_gap < 2.0 * line_h and h_overlap > -line_h:
                    x0, y0 = min(a[0], b[0]), min(a[1], b[1])
                    x1, y1 = max(a[0] + a[2], b[0] + b[2]), max(a[1] + a[3], b[1] + b[3])
                    blocks[i] = [x0, y0, x1 - x0, y1 - y0]
                    del blocks[j]
                    merged = True
                    break
            if merged:
                break
    return [tuple(b) for b in blocks]


@lru_cache(maxsize=1)
def _yolo():
    try:
        from ultralytics import YOLO
        return YOLO("yolov8n.pt")
    except Exception:
        return None


SCREEN_CLASSES = {"cell phone", "laptop", "tv"}


def detect_screens(rgb: np.ndarray) -> list[tuple[int, int, int, int]]:
    model = _yolo()
    if model is None:
        return []
    res = model(rgb, verbose=False)[0]
    out = []
    for box, cls in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy()):
        if res.names[int(cls)] in SCREEN_CLASSES:
            x1, y1, x2, y2 = box
            dx, dy = 0.12 * (x2 - x1), 0.12 * (y2 - y1)      # inner area = the screen
            out.append((int(x1 + dx), int(y1 + dy), int(x2 - x1 - 2 * dx), int(y2 - y1 - 2 * dy)))
    return out


def _blur(bgr: np.ndarray, box, pad: float = 0.1) -> tuple[int, int, int, int] | None:
    """Blur the box plus a margin; returns the area actually blurred (x, y, w, h)."""
    x, y, w, h = box
    H, W = bgr.shape[:2]
    x0, y0 = max(0, int(x - pad * w)), max(0, int(y - pad * h))
    x1, y1 = min(W, int(x + w * (1 + pad))), min(H, int(y + h * (1 + pad)))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    k = max(15, (max(x1 - x0, y1 - y0) // 4) | 1)
    bgr[y0:y1, x0:x1] = cv2.GaussianBlur(bgr[y0:y1, x0:x1], (k, k), 0)
    return x0, y0, x1 - x0, y1 - y0


def blur_private(img: Image.Image, model_dir: str, faces: bool = True, text: bool = True,
                 screens: bool = True) -> tuple[Image.Image, dict[str, list]]:
    """Returns the blurred image and, per kind, the regions that were actually blurred."""
    rgb = np.asarray(img.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    found = {"faces": detect_faces(bgr, model_dir) if faces else [],
             "text": detect_text(bgr) if text else [],
             "screens": detect_screens(rgb) if screens else []}
    blurred = {k: [r for r in (_blur(bgr, b) for b in boxes) if r] for k, boxes in found.items()}
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)), blurred


def box_covered(gt, boxes, min_cover: float = 0.5) -> bool:
    """True if at least `min_cover` of the ground-truth box area is inside the blurred boxes."""
    gx, gy, gw, gh = gt
    mask = np.zeros((gy + gh + 1, gx + gw + 1), bool)
    for x, y, w, h in boxes:
        mask[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True
    return mask[gy:gy + gh, gx:gx + gw].mean() >= min_cover if gw * gh > 0 else False
