"""SmartFind REST API.  Run:  uvicorn api.main:app --port 8000   (from the smartfind folder)

POST /found          finder uploads a photo (+ location, optional private close-up and hidden Q/A)
POST /search         owner describes the lost item (+ category, location, time, optional photo)
GET  /claim/{id}     get the owner-check question for a found item
POST /claim/{id}     answer it -> pass (return item) or fail (reject + flag)
GET  /image/{id}     the PUBLIC (blurred) photo; the private original is never served
GET  /taxonomy       category and location trees for the UI dropdowns
"""
from __future__ import annotations

import io
import os
import sys
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smartfind.pipeline import SmartFind  # noqa: E402

app = FastAPI(title="SmartFind AIML")
_sf: SmartFind | None = None
PRIVATE_KEYS = {"hidden_answer", "hidden_question", "private_image", "original_image", "public_image"}


def sf() -> SmartFind:
    global _sf
    if _sf is None:
        _sf = SmartFind(captions=os.environ.get("SMARTFIND_CAPTIONS", "1") == "1")
    return _sf


def _img(f: UploadFile | None) -> Image.Image | None:
    if f is None or not f.filename:
        return None
    return Image.open(io.BytesIO(f.file.read()))


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


@app.get("/taxonomy")
def taxonomy():
    s = sf()
    return {"categories": s.cat_tree.leaves, "locations": s.loc_tree.leaves}


@app.post("/found")
def add_found(photo: UploadFile = File(...), location: str = Form(...), found_at: str | None = Form(None),
              note: str = Form(""), private_photo: UploadFile | None = File(None),
              hidden_question: str = Form(""), hidden_answer: str = Form(""), category: str | None = Form(None)):
    try:
        rec = sf().add_found(_img(photo), location, _dt(found_at), note, _img(private_photo),
                             hidden_question, hidden_answer, category or None)
    except KeyError as e:
        raise HTTPException(400, str(e))
    return {k: v for k, v in rec.items() if k not in PRIVATE_KEYS} | {"has_owner_question": bool(rec["hidden_answer"])}


@app.post("/search")
def search(text: str = Form(...), category: str | None = Form(None), location: str | None = Form(None),
           lost_at: str | None = Form(None), photo: UploadFile | None = File(None), k: int = Form(10)):
    try:
        res = sf().search(text, category or None, location or None, _dt(lost_at), _img(photo), k)
    except KeyError as e:
        raise HTTPException(400, str(e))
    for r in res:
        r.pop("public_image", None)
        r["image_url"] = f"/image/{r['id']}"
    return res


@app.get("/image/{fid}")
def image(fid: str):
    r = sf().store.get(fid)
    if r is None:
        raise HTTPException(404)
    return FileResponse(r["public_image"])


@app.get("/claim/{fid}")
def claim_question(fid: str):
    try:
        return {"question": sf().claim_question(fid)}
    except KeyError:
        raise HTTPException(404)


@app.post("/claim/{fid}")
def claim(fid: str, answer: str = Form(...)):
    try:
        return sf().claim(fid, answer)
    except KeyError as e:
        raise HTTPException(409, str(e))
