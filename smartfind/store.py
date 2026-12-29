"""Storage for the running app.

* LocalStore (default): JSON records + .npz embeddings in work/app/. No setup needed.
* PgStore: PostgreSQL + pgvector, reusing the DBMS schema (users, category, location, item,
  item_image, claim) plus the AIML columns in sql/aiml_extension.sql. Used when
  database.url (or SMARTFIND_DATABASE_URL) is set.
Both expose the same small interface used by pipeline.SmartFind.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime
from pathlib import Path

import numpy as np

from .taxonomy import Tree


class LocalStore:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.rec_path, self.emb_path = root / "found.json", root / "embeddings.npz"
        self.claims_path = root / "claims.json"
        self.lock = threading.Lock()
        self.records: list[dict] = json.loads(self.rec_path.read_text()) if self.rec_path.exists() else []
        self.claims: list[dict] = json.loads(self.claims_path.read_text()) if self.claims_path.exists() else []
        self.clip = self.dino = None
        if self.emb_path.exists():
            with np.load(self.emb_path) as z:
                self.clip, self.dino = z["clip"], z["dino"]

    def _flush(self):
        self.rec_path.write_text(json.dumps(self.records, indent=1, default=str))
        self.claims_path.write_text(json.dumps(self.claims, indent=1, default=str))
        if self.clip is not None:
            np.savez(self.emb_path, clip=self.clip, dino=self.dino)

    def add_found(self, rec: dict, clip: np.ndarray, dino: np.ndarray) -> str:
        with self.lock:
            rec = dict(rec, id=f"F{len(self.records) + 1:04d}", status="open",
                       created_at=datetime.now().isoformat(timespec="seconds"))
            self.records.append(rec)
            self.clip = clip[None] if self.clip is None else np.vstack([self.clip, clip[None]])
            self.dino = dino[None] if self.dino is None else np.vstack([self.dino, dino[None]])
            self._flush()
            return rec["id"]

    def open_found(self) -> tuple[list[dict], np.ndarray, np.ndarray]:
        idx = [i for i, r in enumerate(self.records) if r["status"] == "open"]
        if not idx:
            return [], np.zeros((0, 1), np.float32), np.zeros((0, 1), np.float32)
        return [self.records[i] for i in idx], self.clip[idx], self.dino[idx]

    def get(self, fid: str) -> dict | None:
        return next((r for r in self.records if r["id"] == fid), None)

    def set_status(self, fid: str, status: str):
        with self.lock:
            self.get(fid)["status"] = status
            self._flush()

    def add_claim(self, claim: dict):
        with self.lock:
            self.claims.append(dict(claim, at=datetime.now().isoformat(timespec="seconds")))
            self._flush()

    def failed_claims(self, fid: str) -> int:
        return sum(1 for c in self.claims if c["found_id"] == fid and not c["passed"])


class PgStore:
    """PostgreSQL + pgvector. Untested on this machine (pgvector was not installed); see README."""

    def __init__(self, url: str, cat_tree: Tree, loc_tree: Tree, clip_dim: int, dino_dim: int):
        import psycopg
        from pgvector.psycopg import register_vector
        self.conn = psycopg.connect(url, autocommit=True)
        self.conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self.conn)
        self.cat_tree, self.loc_tree = cat_tree, loc_tree
        sql = (Path(__file__).resolve().parent.parent / "sql" / "aiml_extension.sql").read_text()
        sql = sql.replace("vector(512)", f"vector({clip_dim})").replace("vector(768)", f"vector({dino_dim})")
        self.conn.execute(sql)
        self.cat_ids = self._sync_tree("category", cat_tree)
        self.loc_ids = self._sync_tree("location", loc_tree)
        self.user_id = self.conn.execute(
            "INSERT INTO users(name, email, role) VALUES ('SmartFind app', 'app@smartfind.local', 'admin') "
            "ON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name RETURNING user_id").fetchone()[0]

    def _sync_tree(self, table: str, tree: Tree) -> dict[str, int]:
        ids: dict[str, int] = {}
        levels = ["campus", "block", "floor", "room"]
        for node in tree.nodes:  # parents are inserted before children (insertion order)
            parent = tree.parent[node]
            pid = ids.get(parent) if parent is not None else None
            name = node.split(" > ")[-1]
            cols, vals = ["name", "parent_id"], [name, pid]
            if table == "location":
                cols.append("level")
                vals.append(levels[min(tree.depth(node), 3)] if node != tree.root else "campus")
            row = self.conn.execute(
                f"SELECT {table}_id FROM {table} WHERE name = %s AND parent_id IS NOT DISTINCT FROM %s",
                [name, pid]).fetchone()
            if row is None:
                row = self.conn.execute(
                    f"INSERT INTO {table}({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(vals))}) "
                    f"RETURNING {table}_id", vals).fetchone()
            ids[node] = row[0]
        return ids

    def add_found(self, rec: dict, clip: np.ndarray, dino: np.ndarray) -> str:
        row = self.conn.execute(
            """INSERT INTO item(user_id, category_id, location_id, type, title, description, reported_at,
                                clip_embedding, dino_embedding, caption, predicted_category_id,
                                hidden_question, hidden_answer, colour_probs)
               VALUES (%s,%s,%s,'found',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING item_id""",
            [self.user_id, self.cat_ids[rec["category"]], self.loc_ids[rec["location"]],
             rec.get("title") or rec["category"].split(" > ")[-1], rec.get("note") or rec.get("caption") or "",
             rec.get("found_at") or datetime.now(), clip, dino, rec.get("caption", ""),
             self.cat_ids[rec["category"]], rec.get("hidden_question", ""), rec.get("hidden_answer", ""),
             json.dumps(rec.get("colour_probs", []))]).fetchone()
        iid = row[0]
        # seq 1 = public (blurred), 2 = unblurred original, 3 = hidden-detail close-up
        for seq, (key, public) in enumerate([("public_image", True), ("original_image", False),
                                             ("private_image", False)], 1):
            if rec.get(key):
                self.conn.execute("INSERT INTO item_image(item_id, seq_no, image_url, is_public) VALUES (%s,%s,%s,%s)",
                                  [iid, seq, rec[key], public])
        return str(iid)

    def _rows(self, where: str, params: list) -> list[tuple]:
        return self.conn.execute(f"""
            SELECT i.item_id, i.category_id, i.location_id, i.reported_at, i.caption, i.title, i.description,
                   i.hidden_question, i.hidden_answer, i.status, i.clip_embedding, i.dino_embedding, i.colour_probs,
                   (SELECT image_url FROM item_image m WHERE m.item_id = i.item_id AND m.seq_no = 1),
                   (SELECT image_url FROM item_image m WHERE m.item_id = i.item_id AND m.seq_no = 3),
                   (SELECT image_url FROM item_image m WHERE m.item_id = i.item_id AND m.seq_no = 2)
            FROM item i WHERE i.type = 'found' AND {where} ORDER BY i.item_id""", params).fetchall()

    def _to_rec(self, r) -> dict:
        cat = {v: k for k, v in self.cat_ids.items()}
        loc = {v: k for k, v in self.loc_ids.items()}
        return {"id": str(r[0]), "category": cat[r[1]], "location": loc[r[2]], "found_at": r[3].isoformat(),
                "caption": r[4], "title": r[5], "note": r[6], "hidden_question": r[7], "hidden_answer": r[8],
                "status": r[9], "colour_probs": json.loads(r[12] or "[]"), "public_image": r[13],
                "private_image": r[14], "original_image": r[15]}

    def open_found(self):
        rows = self._rows("i.status = 'open'", [])
        if not rows:
            return [], np.zeros((0, 1), np.float32), np.zeros((0, 1), np.float32)
        return ([self._to_rec(r) for r in rows], np.stack([np.asarray(r[10], np.float32) for r in rows]),
                np.stack([np.asarray(r[11], np.float32) for r in rows]))

    def shortlist(self, q: np.ndarray, k: int) -> list[str]:
        """pgvector cosine top-K (uses the HNSW index)."""
        return [str(r[0]) for r in self.conn.execute(
            "SELECT item_id FROM item WHERE type='found' AND status='open' "
            "ORDER BY clip_embedding <=> %s LIMIT %s", [q, k]).fetchall()]

    def get(self, fid: str) -> dict | None:
        rows = self._rows("i.item_id = %s", [int(fid)])
        return self._to_rec(rows[0]) if rows else None

    def set_status(self, fid: str, status: str):
        self.conn.execute("UPDATE item SET status = %s WHERE item_id = %s", [status, int(fid)])

    def failed_claims(self, fid: str) -> int:
        return self.conn.execute(
            "SELECT count(*) FROM ownership_check o JOIN claim c ON c.claim_id = o.claim_id "
            "WHERE c.item_id = %s AND NOT o.passed", [int(fid)]).fetchone()[0]

    def add_claim(self, claim: dict):
        with self.conn.transaction():
            row = self.conn.execute(
                """INSERT INTO claim(item_id, claimant_id, proof_description, status) VALUES (%s,%s,%s,%s)
                   ON CONFLICT (item_id, claimant_id) DO UPDATE SET proof_description = EXCLUDED.proof_description,
                   status = EXCLUDED.status RETURNING claim_id""",
                [int(claim["found_id"]), self.user_id, claim["answer"],
                 "approved" if claim["passed"] else "rejected"]).fetchone()
            self.conn.execute("INSERT INTO ownership_check(claim_id, question, answer_given, score, passed) "
                              "VALUES (%s,%s,%s,%s,%s)",
                              [row[0], claim["question"], claim["answer"], claim["score"], claim["passed"]])
