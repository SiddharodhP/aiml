"""Category classifier over the category tree (objective 4).

Input features: frozen CLIP image embedding concatenated with the DINOv2 embedding.
* Flat:            MLP, plain cross-entropy over leaves (every wrong leaf is equally wrong).
* Hierarchy-aware: same MLP, but the target is a soft distribution over leaves that decays with
                   tree distance from the true leaf, plus a cross-entropy term on the top-level
                   category. Predicting "Power banks" for "Chargers & cables" (same parent) costs
                   less than predicting "Jackets & hoodies".
* Baselines:       Gaussian Naive Bayes and a decision tree on the same features; zero-shot CLIP.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from .taxonomy import Tree


class Head(nn.Module):
    def __init__(self, d_in: int, n_out: int, hidden: int = 256, p: float = 0.3):
        super().__init__()
        self.net = nn.Sequential(nn.Dropout(0.1), nn.Linear(d_in, hidden), nn.GELU(),
                                 nn.Dropout(p), nn.Linear(hidden, n_out))

    def forward(self, x):
        return self.net(x)


class TreeClassifier:
    def __init__(self, tree: Tree, hierarchical: bool = True, beta: float = 1.5, top_weight: float = 0.5):
        self.tree = tree
        self.leaves = tree.leaves
        self.tops = sorted({tree.top(l) for l in self.leaves})
        self.hierarchical = hierarchical
        self.beta = beta
        self.top_weight = top_weight
        L = len(self.leaves)
        dist = np.array([[tree.distance(a, b) for b in self.leaves] for a in self.leaves], np.float32)
        self.soft = torch.softmax(torch.tensor(-beta * dist), dim=1)            # (L, L) soft targets
        self.leaf_to_top = torch.tensor([self.tops.index(tree.top(l)) for l in self.leaves])
        self.top_matrix = torch.zeros(L, len(self.tops))
        self.top_matrix[torch.arange(L), self.leaf_to_top] = 1.0
        self.model: Head | None = None

    def fit(self, X: np.ndarray, y: list[str], Xv: np.ndarray | None = None, yv: list[str] | None = None,
            epochs: int = 400, lr: float = 1e-3, wd: float = 1e-2, seed: int = 0,
            min_epochs: int = 100) -> "TreeClassifier":
        """Early stopping on validation LOSS after `min_epochs`. (Validation accuracy on a small
        split that lacks some categories picked an almost untrained early checkpoint.)"""
        torch.manual_seed(seed)
        X_t = torch.tensor(X)
        yi = torch.tensor([self.leaves.index(c) for c in y])
        if Xv is not None and len(Xv):
            Xv_t, yv_i = torch.tensor(Xv), torch.tensor([self.leaves.index(c) for c in yv])
        self.model = Head(X.shape[1], len(self.leaves))
        opt = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=wd)
        best, best_state, patience = float("inf"), None, 0
        for ep in range(epochs):
            self.model.train()
            logits = self.model(X_t)
            logp = torch.log_softmax(logits, dim=1)
            if self.hierarchical:
                loss = -(self.soft[yi] * logp).sum(1).mean()
                top_logp = torch.log(torch.softmax(logits, 1) @ self.top_matrix + 1e-9)
                loss = loss + self.top_weight * nn.functional.nll_loss(top_logp, self.leaf_to_top[yi])
            else:
                loss = nn.functional.nll_loss(logp, yi)
            opt.zero_grad()
            loss.backward()
            opt.step()
            if Xv is not None and len(Xv) and ep >= min_epochs - 1 and ep % 10 == 9:
                self.model.eval()
                with torch.no_grad():
                    vloss = float(nn.functional.cross_entropy(self.model(Xv_t), yv_i))
                if vloss < best:
                    best, patience = vloss, 0
                    best_state = {k: v.clone() for k, v in self.model.state_dict().items()}
                else:
                    patience += 1
                    if patience >= 8:
                        break
        if best_state is not None:
            self.model.load_state_dict(best_state)
        return self

    @torch.no_grad()
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        self.model.eval()
        return torch.softmax(self.model(torch.tensor(X)), 1).numpy()

    def predict(self, X: np.ndarray) -> list[str]:
        return [self.leaves[i] for i in self.predict_proba(X).argmax(1)]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save({"state": self.model.state_dict(), "d_in": self.model.net[1].in_features,
                    "hierarchical": self.hierarchical, "leaves": self.leaves}, path)

    @classmethod
    def load(cls, path: Path, tree: Tree) -> "TreeClassifier":
        ck = torch.load(path, map_location="cpu", weights_only=False)
        c = cls(tree, hierarchical=ck["hierarchical"])
        if ck["leaves"] != c.leaves:
            raise ValueError("category tree changed since the classifier was trained; retrain it")
        c.model = Head(ck["d_in"], len(c.leaves))
        c.model.load_state_dict(ck["state"])
        return c


def zero_shot_categories(clip_encoder, image_embs: np.ndarray, tree: Tree) -> list[str]:
    leaves = tree.leaves
    prompts = [f"a photo of {l.split(' > ')[-1].lower()}, a lost item" for l in leaves]
    T = clip_encoder.encode_texts(prompts)
    return [leaves[i] for i in (image_embs @ T.T).argmax(1)]


def classifier_features(clip_embs: np.ndarray, dino_embs: np.ndarray) -> np.ndarray:
    return np.concatenate([clip_embs, dino_embs], axis=1).astype(np.float32)


def predict_categories(cfg, tree: Tree, clip_encoder, clip_embs: np.ndarray, dino_embs: np.ndarray,
                       min_confidence: float = 0.35) -> list[str]:
    """Used when indexing finder photos: trained hierarchy-aware classifier if available and
    confident, else zero-shot CLIP over the leaf names."""
    path = cfg.work_dir / "models" / "category_classifier.pt"
    meta = cfg.work_dir / "models" / "category_classifier.json"
    zero_shot = zero_shot_categories(clip_encoder, clip_embs, tree)
    if path.exists() and meta.exists() and json.loads(meta.read_text()).get("clip") == clip_encoder.name:
        try:
            clf = TreeClassifier.load(path, tree)
        except ValueError:
            return zero_shot
        proba = clf.predict_proba(classifier_features(clip_embs, dino_embs))
        # Unsure (e.g. a category with few training photos): trust zero-shot CLIP instead.
        return [clf.leaves[p.argmax()] if p.max() >= min_confidence else zs for p, zs in zip(proba, zero_shot)]
    return zero_shot
