"""SmartFind service: the methodology flowchart as code.

Finder side: upload photo -> blur private details -> AI labels (category, caption, embeddings) -> save.
Owner side:  describe item -> search photos by meaning -> rank -> check fine details -> owner check.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

from .classifier import predict_categories
from .config import Config, load_config
from .dedup import near_duplicates
from .encoders import get_clip, get_dino, get_text, load_image, retrieval_model_name
from .features import COLOURS, Query, build_features, colour_probs, colour_prompts
from .gallery import Gallery
from .privacy import blur_private
from .ranker import LambdaRanker, score_hand, with_tie_break
from .store import LocalStore, PgStore
from .taxonomy import load_trees
from .verify import MAX_FAILED, check_owner, get_entailment


class SmartFind:
    def __init__(self, cfg: Config | None = None, captions: bool = True):
        self.cfg = cfg or load_config()
        self.cat_tree, self.loc_tree = load_trees(self.cfg.taxonomy_dir)
        cache = str(self.cfg.work_dir / "cache")
        self.clip = get_clip(retrieval_model_name(self.cfg), cache)
        self.dino = get_dino(self.cfg["models"]["dinov2"], cache)
        self.text = get_text(self.cfg["models"]["text_baseline"])
        self.colour_T = self.clip.encode_texts(colour_prompts())
        self.captions = captions
        self.img_dir = self.cfg.work_dir / "app" / "images"
        (self.img_dir / "public").mkdir(parents=True, exist_ok=True)
        (self.img_dir / "private").mkdir(parents=True, exist_ok=True)
        if self.cfg.database_url:
            self.store = PgStore(self.cfg.database_url, self.cat_tree, self.loc_tree, self.clip.dim, self.dino.dim)
        else:
            self.store = LocalStore(self.cfg.work_dir / "app")
        rp = self.cfg.work_dir / "models" / "ranker.txt"
        self.ranker = LambdaRanker.load(rp) if rp.exists() else None

    def _matcher(self):
        from .keypoints import get_matcher
        return get_matcher(self.cfg["models"]["keypoints"], self.cfg["retrieval"]["lightglue_max_kpts"],
                           str(self.cfg.work_dir / "cache" / "keypoints"))

    # ------------------------------------------------------------------ finder side
    def add_found(self, photo: Image.Image, location: str, found_at: datetime | None = None,
                  note: str = "", private_photo: Image.Image | None = None,
                  hidden_question: str = "", hidden_answer: str = "", category: str | None = None) -> dict:
        pc = self.cfg["privacy"]
        photo = load_image(photo)
        public, found_boxes = blur_private(photo, str(self.cfg.work_dir / "models"), pc["blur_faces"],
                                           pc["blur_text"], pc["blur_screens"])
        key = uuid.uuid4().hex[:12]
        pub_path = self.img_dir / "public" / f"{key}.jpg"            # blurred, shown to everyone
        orig_path = self.img_dir / "private" / f"{key}.jpg"          # unblurred original: fine-detail check
        priv_path = self.img_dir / "private" / f"{key}_detail.jpg"   # hidden-detail close-up: owner question
        public.save(pub_path, quality=90)
        photo.save(orig_path, quality=92)
        (load_image(private_photo) if private_photo is not None else photo).save(priv_path, quality=92)

        clip_e = self.clip.encode_images([photo])[0]     # embeddings from the original, in memory
        dino_e = self.dino.encode_images([photo])[0]
        pred_cat = predict_categories(self.cfg, self.cat_tree, self.clip, clip_e[None], dino_e[None])[0]
        caption = ""
        if self.captions:
            from .vlm import get_vlm
            caption = get_vlm(self.cfg["models"]["vlm"]).caption(public)
        if not (hidden_question and hidden_answer):
            from .vlm import get_vlm
            qa = get_vlm(self.cfg["models"]["vlm"]).owner_question(priv_path)
            if qa:
                hidden_question, hidden_answer = qa

        try:
            self._matcher().warm(orig_path)   # keypoints computed once now, not at search time
        except Exception as e:  # noqa: BLE001  (weights download failure must not block an upload)
            print("keypoint warm-up skipped:", e)

        recs, _, dinos = self.store.open_found()
        dups = near_duplicates(dino_e, dinos, [r["id"] for r in recs]) if len(recs) else []

        rec = {
            "category": self.cat_tree.resolve(category) if category else pred_cat,
            "predicted_category": pred_cat,
            "location": self.loc_tree.resolve(location),
            "found_at": (found_at or datetime.now()).isoformat(timespec="minutes"),
            "note": note, "caption": caption,
            "hidden_question": hidden_question, "hidden_answer": hidden_answer,
            "public_image": str(pub_path), "original_image": str(orig_path), "private_image": str(priv_path),
            "blurred": {k: len(v) for k, v in found_boxes.items()},
            "colour_probs": colour_probs(clip_e[None], self.colour_T)[0].round(4).tolist(),
        }
        rec["id"] = self.store.add_found(rec, clip_e, dino_e)
        rec["possible_duplicates"] = dups
        return rec

    # ------------------------------------------------------------------ owner side
    def search(self, text: str, category: str | None = None, location: str | None = None,
               lost_at: datetime | None = None, photo: Image.Image | None = None, k: int = 10) -> list[dict]:
        recs, clips, dinos = self.store.open_found()
        if not recs:
            return []
        q_clip = self.clip.encode_texts([text])[0]
        # 1) search by meaning: top-K shortlist
        K = min(self.cfg["retrieval"]["shortlist_k"], len(recs))
        if isinstance(self.store, PgStore):
            short_ids = self.store.shortlist(q_clip, K)
            idx = [i for i, r in enumerate(recs) if r["id"] in set(short_ids)]
        else:
            idx = list(np.argsort(-(clips @ q_clip))[:K])
        recs = [recs[i] for i in idx]
        clips, dinos = clips[idx], dinos[idx]
        caps = [r.get("caption") or r.get("note") or "" for r in recs]
        gal = Gallery(
            ids=[r["id"] for r in recs], image_paths=[Path(r["public_image"]) for r in recs], clip=clips,
            dino=dinos, captions=caps,
            caption_minilm=self.text.encode_texts(caps) if any(caps) else None,
            categories=[r.get("predicted_category") or r["category"] for r in recs],
            locations=[r["location"] for r in recs],
            found_at=[datetime.fromisoformat(r["found_at"]) for r in recs],
            colour_probs=np.array([r["colour_probs"] for r in recs], np.float32))
        q = Query("live", text, self.cat_tree.resolve(category) if category else None,
                  self.loc_tree.resolve(location) if location else None, lost_at)
        dino_sim = lg = None
        if photo is not None:
            dino_sim = dinos @ self.dino.encode_images([photo])[0]
        X = build_features(q, q_clip, self.text.encode_texts([text])[0], gal, self.cat_tree, self.loc_tree,
                           {c: i for i, c in enumerate(COLOURS)}, dino_sim, None)
        # 2) rank: learned LambdaRank if trained, else the hand-set baseline.
        scores = with_tie_break(self.ranker.score(X) if self.ranker else score_hand(X), X)
        if dino_sim is not None:
            # The text ranker is trained on text-only queries, so blend in the photo similarity
            # (both standardised) when the owner also gives a photo.
            z = lambda v: (v - v.mean()) / (v.std() + 1e-9)  # noqa: E731
            scores = z(scores) + z(dino_sim)
        order = list(np.argsort(-scores))
        # 3) fine-detail check on the top few when the owner also has a photo: confirmed
        #    same-object matches go first, ordered by inlier count.
        same = {}
        if photo is not None:
            m = self._matcher()
            for i in order[: self.cfg["retrieval"]["rerank_top"]]:
                same[i] = m.inliers(photo, recs[i].get("original_image") or recs[i]["private_image"])
            thr = self.cfg["retrieval"]["same_object_inliers"]
            order = sorted(order, key=lambda i: (-(same.get(i, 0) >= thr), -same.get(i, 0) if same.get(i, 0) >= thr
                                                 else 0, -scores[i]))
        out = []
        for i in order[:k]:
            r = recs[i]
            out.append({
                "id": r["id"], "score": float(scores[i]), "text_image_sim": float(X[i, 0]),
                "category": r["category"], "location": r["location"], "found_at": r["found_at"],
                "caption": r.get("caption", ""), "note": r.get("note", ""), "public_image": r["public_image"],
                "inliers": same.get(i), "same_object": (same.get(i, 0) >= self.cfg["retrieval"]["same_object_inliers"])
                if i in same else None,
            })
        return out

    def claim_question(self, fid: str) -> str:
        r = self.store.get(fid)
        if r is None:
            raise KeyError(fid)
        return r.get("hidden_question") or "Describe a detail of the item that is not visible in the photo."

    def claim(self, fid: str, answer: str) -> dict:
        r = self.store.get(fid)
        if r is None or r["status"] != "open":
            raise KeyError(f"{fid} is not open")
        if self.store.failed_claims(fid) >= MAX_FAILED:
            return {"passed": False, "score": 0.0, "locked": True,
                    "message": f"{MAX_FAILED} wrong answers already: this item is locked, please contact the admin office."}
        thr = self.cfg["verification"]["accept_threshold"]
        passed, score = check_owner(answer, r.get("hidden_answer", ""), thr, self.text,
                                    get_entailment(self.cfg["models"]["nli"]), r.get("hidden_question", ""))
        self.store.add_claim({"found_id": fid, "question": self.claim_question(fid), "answer": answer,
                              "score": round(score, 3), "passed": passed})
        if passed:
            self.store.set_status(fid, "returned")
        return {"passed": passed, "score": round(score, 3),
                "message": "Owner check passed: arrange handover." if passed else "Answer did not match: claim rejected and flagged."}
