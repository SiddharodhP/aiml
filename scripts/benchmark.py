"""Feasibility benchmark: time every stage and record peak RAM on THIS machine.

    python scripts/make_demo_data.py data/demo_large 5     (150 items, 600 photos = real-dataset size)
    $env:SMARTFIND_DATA_DIR="data/demo_large"; $env:SMARTFIND_WORK_DIR="work_large"
    python scripts/benchmark.py

Writes work_large/results/benchmark.md. Image content does not change the timings, so synthetic
photos give realistic numbers for a dataset of the same size.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smartfind.config import load_config  # noqa: E402


class PeakRAM:
    def __init__(self):
        self.proc, self.peak, self.stop = psutil.Process(os.getpid()), 0, False
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while not self.stop:
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(0.2)

    def reset(self):
        self.peak = self.proc.memory_info().rss


def main():
    cfg = load_config()
    from smartfind import experiments as E
    ram, rows = PeakRAM(), []

    def stage(name, fn, note=""):
        ram.reset()
        t = time.time()
        fn()
        rows.append({"stage": name, "minutes": round((time.time() - t) / 60, 2),
                     "peak_RAM_GB": round(ram.peak / 2**30, 2), "note": note})
        print(rows[-1], flush=True)

    c = E.Ctx(cfg)
    n_items, n_ph = len(c.ds.items), sum(len(i.photos) for i in c.ds.items.values())
    stage("exp1 retrieval (MiniLM, CLIP, SigLIP: embeds all test photos)", lambda: E.exp1(cfg))
    stage("exp3 DINOv2 + LightGlue", lambda: E.exp3(cfg))
    stage("dedup (K-means)", lambda: E.exp_dedup(cfg))
    stage("exp5 classifier (embeds all photos)", lambda: E.exp5(cfg))
    stage("exp4 ranking (no captions)", lambda: E.exp4(cfg, captions=False))
    stage("exp6 verification", lambda: E.exp6(cfg))

    from smartfind.finetune import finetune
    stage("fine-tune CLIP, 10 epochs, hard negatives",
          lambda: finetune(cfg, c.ds, c.split, "clip", True, out_dir=cfg.work_dir / "models" / "bench_clip"))
    cfg.raw["finetune"]["epochs"] = 1
    stage("fine-tune SigLIP, 1 epoch (x10 for a full run)",
          lambda: finetune(cfg, c.ds, c.split, "siglip", True, out_dir=cfg.work_dir / "models" / "bench_siglip"))

    from smartfind.vlm import get_vlm
    vlm = get_vlm(cfg["models"]["vlm"])
    photos = [it.finder_photo for it in list(c.ds.items.values())[:5]]
    stage("VLM caption x5 (per finder photo, cached once)", lambda: [vlm.caption(p) for p in photos])

    md = ["# Feasibility benchmark", "",
          f"Machine: {psutil.cpu_count(False)} cores / {psutil.cpu_count()} threads, "
          f"{psutil.virtual_memory().total / 2**30:.1f} GB RAM, CPU only.",
          f"Dataset: {n_items} items, {n_ph} photos, {len(c.ds.descriptions)} descriptions; split "
          f"{ {k: len(v) for k, v in c.split.items()} }.", "",
          "| stage | minutes | peak RAM (GB) |", "|---|---:|---:|"]
    md += [f"| {r['stage']} | {r['minutes']} | {r['peak_RAM_GB']} |" for r in rows]
    out = cfg.work("results", "benchmark.md")
    out.write_text("\n".join(md), encoding="utf-8")
    cfg.work("results", "benchmark.json").write_text(json.dumps(rows, indent=1))
    print("\n".join(md))


if __name__ == "__main__":
    main()
