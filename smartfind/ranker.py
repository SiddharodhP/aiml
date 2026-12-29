"""Ranking models compared in experiment 4: cosine only, hand-set weights (DBMS version),
logistic regression (pointwise), LightGBM LambdaRank (listwise, optimises nDCG)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .features import FEATURES

# Hand-set weights in the spirit of the DBMS version (similarity + hierarchy bonuses).
HAND_WEIGHTS = {"text_image_sim": 1.0, "category_dist": -0.15, "location_dist": -0.10, "time_gap_h": 0.0}


@dataclass
class QuerySet:
    X: np.ndarray          # (sum n_candidates, n_features)
    y: np.ndarray          # 1 for the true item, else 0
    groups: list[int]      # candidates per query
    qids: list[str]
    cand_ids: list[list[str]]


def _cols(features: list[str]) -> list[int]:
    return [FEATURES.index(f) for f in features]


def score_cosine(X: np.ndarray) -> np.ndarray:
    return X[:, FEATURES.index("text_image_sim")]


def with_tie_break(scores: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Text-image similarity orders items the ranker scored the same (a ranker trained on few queries
    can output flat scores). The app and experiment 4 both rank this way."""
    return scores + 1e-3 * X[:, FEATURES.index("text_image_sim")]


def score_hand(X: np.ndarray) -> np.ndarray:
    s = np.zeros(len(X))
    for f, w in HAND_WEIGHTS.items():
        s += w * np.nan_to_num(X[:, FEATURES.index(f)], nan=0.5 if "dist" in f else 0.0)
    return s


class LogRegRanker:
    def __init__(self, features: list[str]):
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler
        self.features, self.cols = features, _cols(features)
        self.scaler, self.model = StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", C=1.0)

    def _prep(self, X):
        Z = X[:, self.cols].astype(np.float64)
        miss = np.isnan(Z)
        Z = np.where(miss, self.fill, Z)
        return np.hstack([Z, miss.astype(float)])

    def fit(self, qs: QuerySet):
        Z = qs.X[:, self.cols]
        self.fill = np.nan_to_num(np.nanmean(Z, axis=0), nan=0.0)
        self.model.fit(self.scaler.fit_transform(self._prep(qs.X)), qs.y)
        return self

    def score(self, X):
        return self.model.decision_function(self.scaler.transform(self._prep(X)))


class LambdaRanker:
    def __init__(self, features: list[str], params: dict | None = None):
        self.features, self.cols = features, _cols(features)
        self.params = dict(objective="lambdarank", metric="ndcg", ndcg_eval_at=[1, 5],
                           learning_rate=0.05, num_leaves=7, min_data_in_leaf=5, min_sum_hessian_in_leaf=1e-3,
                           feature_fraction=0.9, bagging_fraction=0.9, bagging_freq=1, lambdarank_truncation_level=10,
                           verbose=-1, seed=0)
        self.params.update(params or {})
        self.model = None

    def fit(self, train: QuerySet, val: QuerySet | None = None, rounds: int = 400):
        import lightgbm as lgb
        dtr = lgb.Dataset(train.X[:, self.cols], train.y, group=train.groups, feature_name=self.features)
        sets, cbs = [dtr], []
        if val is not None and len(val.groups):
            sets.append(lgb.Dataset(val.X[:, self.cols], val.y, group=val.groups, reference=dtr))
            cbs.append(lgb.early_stopping(40, verbose=False))
        self.model = lgb.train(self.params, dtr, num_boost_round=rounds, valid_sets=sets, callbacks=cbs)
        return self

    def score(self, X):
        return self.model.predict(X[:, self.cols], num_iteration=self.model.best_iteration or None)

    def importance(self) -> dict[str, float]:
        g = self.model.feature_importance("gain")
        return {f: float(v) for f, v in zip(self.features, g / max(g.sum(), 1e-9))}

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.model.save_model(str(path))
        Path(str(path) + ".json").write_text(json.dumps({"features": self.features}))

    @classmethod
    def load(cls, path: Path) -> "LambdaRanker":
        import lightgbm as lgb
        meta = json.loads(Path(str(path) + ".json").read_text())
        r = cls(meta["features"])
        r.model = lgb.Booster(model_file=str(path))
        return r


def ranks_from_scores(qs: QuerySet, scores: np.ndarray) -> np.ndarray:
    """1-based rank of the true item per query (queries without a true candidate get rank = n+1)."""
    out, s = [], 0
    for g in qs.groups:
        sc, yy = scores[s:s + g], qs.y[s:s + g]
        if yy.sum() == 0:
            out.append(g + 1)
        else:
            t = sc[yy.argmax()]
            out.append(int((sc >= t).sum()))   # ties count against the true item
        s += g
    return np.array(out)
