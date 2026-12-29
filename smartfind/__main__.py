"""Command line: python -m smartfind <command>

  validate                 check the dataset and show the item-level split
  finetune [--backbone clip|siglip] [--random-negatives]
  exp1 | exp2 | exp3 | exp4 | exp5 | exp6 | blur | dedup
  all                      run every experiment in the plan-of-work order (exp2 excluded: slow)
  summary                  merge all result tables into work/results/SUMMARY.md
  seed-app                 load the dataset's finder photos into the app's store (for the demo)
"""
from __future__ import annotations

import argparse
import sys

from .config import load_config


def main(argv=None):
    ap = argparse.ArgumentParser(prog="smartfind")
    ap.add_argument("command")
    ap.add_argument("--config", default=None)
    ap.add_argument("--backbone", default="clip", choices=["clip", "siglip"])
    ap.add_argument("--random-negatives", action="store_true")
    ap.add_argument("--no-captions", action="store_true", help="skip VLM captions (much faster on CPU)")
    ap.add_argument("--ranker-train", default="auto", choices=["auto", "train", "val"])
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    from . import experiments as E

    cmd = a.command
    if cmd == "validate":
        E.run_validate(cfg)
    elif cmd == "finetune":
        from .finetune import finetune
        c = E.Ctx(cfg)
        r = finetune(cfg, c.ds, c.split, a.backbone, hard_negatives=not a.random_negatives)
        print("best val:", r["best_val"], "saved to", r["path"])
    elif cmd == "exp1":
        E.exp1(cfg)
    elif cmd == "exp2":
        E.exp2(cfg, a.backbone)
    elif cmd == "exp3":
        E.exp3(cfg)
    elif cmd == "exp4":
        E.exp4(cfg, captions=not a.no_captions, train_on=a.ranker_train)
    elif cmd == "exp5":
        E.exp5(cfg)
    elif cmd == "exp6":
        E.exp6(cfg)
    elif cmd == "blur":
        E.exp_blur(cfg)
    elif cmd == "dedup":
        E.exp_dedup(cfg)
    elif cmd == "all":
        E.run_validate(cfg)
        E.exp1(cfg)
        E.exp3(cfg)
        E.exp_dedup(cfg)
        E.exp5(cfg)                       # classifier first: the ranker uses its predicted categories
        E.exp4(cfg, captions=not a.no_captions, train_on=a.ranker_train)
        E.exp6(cfg)
        E.exp_blur(cfg)
        print("summary:", E.write_summary(cfg))
    elif cmd == "summary":
        print(E.write_summary(cfg))
    elif cmd == "seed-app":
        seed_app(cfg, captions=not a.no_captions)
    else:
        ap.print_help()
        sys.exit(1)


def seed_app(cfg, captions: bool):
    """Put every dataset item's finder photo into the app store, as if finders had uploaded them."""
    from .dataset import load_dataset
    from .encoders import load_image
    from .pipeline import SmartFind
    from .taxonomy import load_trees
    cat, loc = load_trees(cfg.taxonomy_dir)
    ds = load_dataset(cfg.data_dir, cat, loc)
    sf = SmartFind(cfg, captions=captions)
    for it in ds.items.values():
        r = sf.add_found(load_image(it.finder_photo), it.location, it.found_at, note=it.finder_note,
                         private_photo=load_image(it.private_photo) if it.private_photo else None,
                         hidden_question=it.hidden_question, hidden_answer=it.hidden_answer)
        print(f"{it.item_id} -> {r['id']}  predicted {r['predicted_category']} (true {it.category})")


if __name__ == "__main__":
    main()
