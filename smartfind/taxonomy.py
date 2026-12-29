"""Category and campus-location trees, and the tree distance used by the classifier and ranker.

Tree distance = number of edges between two nodes through their lowest common ancestor,
the same definition as category_distance()/location_distance() in the DBMS schema.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

SEP = " > "


@dataclass
class Tree:
    root: str
    parent: dict[str, str | None] = field(default_factory=dict)   # node path -> parent path
    children: dict[str, list[str]] = field(default_factory=dict)

    # ---- construction -------------------------------------------------
    @classmethod
    def from_yaml(cls, path: Path) -> "Tree":
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        (root_name, body), = data.items()
        t = cls(root=root_name)
        t.parent[root_name] = None
        t.children[root_name] = []
        t._add(root_name, body)
        return t

    def _add(self, parent: str, body) -> None:
        if body is None:
            return
        if isinstance(body, dict):
            for name, sub in body.items():
                node = self._join(parent, name)
                self._link(parent, node)
                self._add(node, sub)
        elif isinstance(body, list):
            for name in body:
                if isinstance(name, dict):
                    self._add(parent, name)
                else:
                    self._link(parent, self._join(parent, str(name)))
        else:
            self._link(parent, self._join(parent, str(body)))

    def _join(self, parent: str, name: str) -> str:
        # Paths exclude the root name so they read naturally ("Electronics > Phones").
        return name if parent == self.root else f"{parent}{SEP}{name}"

    def _link(self, parent: str, node: str) -> None:
        self.parent[node] = parent
        self.children.setdefault(parent, []).append(node)
        self.children.setdefault(node, [])

    # ---- queries --------------------------------------------------------
    @property
    def nodes(self) -> list[str]:
        return list(self.parent)

    @property
    def leaves(self) -> list[str]:
        return [n for n, c in self.children.items() if not c and n != self.root]

    def ancestors(self, node: str, include_self: bool = True) -> list[str]:
        """Path from node up to (excluding) the root."""
        out = []
        cur = node if include_self else self.parent[node]
        while cur is not None and cur != self.root:
            out.append(cur)
            cur = self.parent[cur]
        return out

    def depth(self, node: str) -> int:
        return len(self.ancestors(node))

    def distance(self, a: str, b: str) -> int:
        if a == b:
            return 0
        up_a = [a] + self.ancestors(a, include_self=False) + [self.root]
        up_b = [b] + self.ancestors(b, include_self=False) + [self.root]
        pos_b = {n: i for i, n in enumerate(up_b)}
        for i, n in enumerate(up_a):
            if n in pos_b:
                return i + pos_b[n]
        raise ValueError(f"no common ancestor for {a!r} and {b!r}")

    def max_distance(self) -> int:
        d = max(self.depth(leaf) for leaf in self.leaves)
        return 2 * d

    def resolve(self, name: str) -> str:
        """Accept a full path or a unique leaf/short name ("Water bottles")."""
        name = name.strip()
        if name in self.parent:
            return name
        hits = [n for n in self.parent if n.split(SEP)[-1].lower() == name.lower()]
        if len(hits) == 1:
            return hits[0]
        hits = [n for n in self.parent if n.lower().endswith(name.lower())]
        if len(hits) == 1:
            return hits[0]
        raise KeyError(f"{name!r} not found in tree (or ambiguous: {hits})")

    def top(self, node: str) -> str:
        """First level below the root (e.g. 'Electronics')."""
        return self.ancestors(node)[-1]

    def siblings(self, node: str) -> list[str]:
        p = self.parent[node]
        return [c for c in self.children.get(p, []) if c != node]


def load_trees(taxonomy_dir: Path) -> tuple[Tree, Tree]:
    return (Tree.from_yaml(taxonomy_dir / "categories.yaml"),
            Tree.from_yaml(taxonomy_dir / "locations.yaml"))
