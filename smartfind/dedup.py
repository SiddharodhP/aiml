"""Duplicate detection between finder posts: K-means++ (with restarts) on DINOv2 embeddings,
K chosen by silhouette score (Ikotun et al. 2023: K is unknown and must be chosen)."""
from __future__ import annotations

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score


def choose_k(X: np.ndarray, k_min: int = 2, k_max: int | None = None, seed: int = 0) -> tuple[int, dict]:
    n = len(X)
    k_max = min(k_max or n - 1, n - 1)
    scores = {}
    for k in range(max(2, k_min), k_max + 1):
        lab = KMeans(k, init="k-means++", n_init=10, random_state=seed).fit_predict(X)
        scores[k] = float(silhouette_score(X, lab, metric="cosine"))
    best = max(scores, key=scores.get)
    return best, scores


def cluster(X: np.ndarray, k: int, seed: int = 0) -> np.ndarray:
    return KMeans(k, init="k-means++", n_init=10, random_state=seed).fit_predict(X)


def pairwise_prf(true: list, pred: np.ndarray) -> dict[str, float]:
    """Precision/recall over pairs of posts: a pair is 'duplicate' if same item."""
    true = np.asarray(true)
    same_t = true[:, None] == true[None, :]
    same_p = pred[:, None] == pred[None, :]
    iu = np.triu_indices(len(true), 1)
    t, p = same_t[iu], same_p[iu]
    tp = float((t & p).sum())
    prec = tp / p.sum() if p.sum() else 0.0
    rec = tp / t.sum() if t.sum() else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"pair_precision": prec, "pair_recall": rec, "pair_F1": f1,
            "ARI": float(adjusted_rand_score(true, pred))}


def near_duplicates(query_emb: np.ndarray, embs: np.ndarray, ids: list[str], thr: float = 0.85) -> list[tuple[str, float]]:
    """Online check used by the app when a new finder post arrives."""
    sims = embs @ query_emb
    order = np.argsort(-sims)
    return [(ids[i], float(sims[i])) for i in order if sims[i] >= thr]
