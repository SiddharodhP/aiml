"""Retrieval, classification and verification metrics (handover section 9)."""
from __future__ import annotations

import numpy as np

from .taxonomy import Tree


def ranks_of_truth(scores: np.ndarray, truth_idx: np.ndarray) -> np.ndarray:
    """scores: (n_queries, n_gallery), truth_idx: (n_queries,) -> 1-based rank of the true item.
    Ties count against the true item, so a model giving everything the same score cannot look perfect."""
    true_scores = scores[np.arange(len(truth_idx)), truth_idx][:, None]
    return (scores >= true_scores).sum(axis=1)


def retrieval_report(ranks: np.ndarray) -> dict[str, float]:
    ranks = np.asarray(ranks, dtype=float)
    if len(ranks) == 0:
        return {"n_queries": 0}
    return {
        "R@1": float(np.mean(ranks <= 1)),
        "R@5": float(np.mean(ranks <= 5)),
        "R@10": float(np.mean(ranks <= 10)),
        "MRR": float(np.mean(1.0 / ranks)),
        # One relevant item per query, so IDCG = 1 and DCG = 1/log2(rank+1) if rank <= 5.
        "nDCG@5": float(np.mean(np.where(ranks <= 5, 1.0 / np.log2(ranks + 1), 0.0))),
        "n_queries": int(len(ranks)),
    }


def hierarchical_prf(y_true: list[str], y_pred: list[str], tree: Tree) -> dict[str, float]:
    """Silla & Freitas (2011) hierarchical precision/recall/F1 over ancestor sets."""
    inter = tp = tt = 0
    for t, p in zip(y_true, y_pred):
        at, ap = set(tree.ancestors(t)), set(tree.ancestors(p))
        inter += len(at & ap)
        tp += len(ap)
        tt += len(at)
    hp = inter / tp if tp else 0.0
    hr = inter / tt if tt else 0.0
    hf = 2 * hp * hr / (hp + hr) if hp + hr else 0.0
    acc = float(np.mean([t == p for t, p in zip(y_true, y_pred)])) if y_true else 0.0
    top_acc = float(np.mean([tree.top(t) == tree.top(p) for t, p in zip(y_true, y_pred)])) if y_true else 0.0
    mean_dist = float(np.mean([tree.distance(t, p) for t, p in zip(y_true, y_pred)])) if y_true else 0.0
    return {"accuracy": acc, "top_level_acc": top_acc, "hP": hp, "hR": hr, "hF1": hf,
            "mean_tree_dist": mean_dist, "n": len(y_true)}


def verification_report(scores_owner: list[float], scores_impostor: list[float], thr: float) -> dict:
    so, si = np.asarray(scores_owner), np.asarray(scores_impostor)
    return {
        "threshold": thr,
        "TAR (real owners accepted)": float(np.mean(so >= thr)) if len(so) else float("nan"),
        "FAR (impostors accepted)": float(np.mean(si >= thr)) if len(si) else float("nan"),
        "n_owner": int(len(so)), "n_impostor": int(len(si)),
    }
