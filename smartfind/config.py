"""Load config.yaml and resolve paths relative to the project root."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Config:
    raw: dict[str, Any]
    root: Path

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw.get(key, default)

    @property
    def data_dir(self) -> Path:
        return self.root / self.raw["data_dir"]

    @property
    def taxonomy_dir(self) -> Path:
        return self.root / self.raw["taxonomy_dir"]

    @property
    def work_dir(self) -> Path:
        p = self.root / self.raw["work_dir"]
        p.mkdir(parents=True, exist_ok=True)
        return p

    def work(self, *parts: str) -> Path:
        p = self.work_dir.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def database_url(self) -> str:
        return os.environ.get("SMARTFIND_DATABASE_URL") or self.raw.get("database", {}).get("url", "")


def load_config(path: str | os.PathLike | None = None) -> Config:
    path = Path(path or os.environ.get("SMARTFIND_CONFIG") or PROJECT_ROOT / "config.yaml")
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    cfg = Config(raw=raw, root=path.resolve().parent)
    # Allow switching dataset without editing the file (used by the demo data script).
    if os.environ.get("SMARTFIND_DATA_DIR"):
        cfg.raw["data_dir"] = os.environ["SMARTFIND_DATA_DIR"]
    if os.environ.get("SMARTFIND_WORK_DIR"):
        cfg.raw["work_dir"] = os.environ["SMARTFIND_WORK_DIR"]
    return cfg
