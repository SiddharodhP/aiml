"""The experiments of handover section 9. Each writes work/results/<name>.json and .md.

    exp1  text-only DBMS baseline vs zero-shot CLIP vs zero-shot SigLIP vs fine-tuned
    exp2  fine-tuning with random negatives vs hard (look-alike) negatives
    exp3  photo queries: CLIP vs DINOv2 vs DINOv2 + LightGlue re-ranking (look-alike focus)
    exp4  ranking: cosine vs hand-set vs logistic regression vs LambdaRank + feature ablation + latency
    exp5  classifier: zero-shot / Naive Bayes / decision tree / flat MLP / hierarchy-aware
    exp6  owner verification: real owners vs impostors (TAR / FAR)
    blur  share of faces / IDs / screens hidden
    dedup K-means duplicate detection between finder posts
"""
from __future__ import annotations

import json
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .dataset import Dataset, load_dataset, load_or_make_split, validate
from .encoders import get_clip, get_dino, get_text, retrieval_model_name
from .features import FEATURE_GROUPS, FEATURES, build_features, query_from_description
from .gallery import build_gallery, colour_index
from .metrics import hierarchical_prf, ranks_of_truth, retrieval_report, verification_report
from .taxonomy import load_trees


# ---------------------------------------------------------------------------- helpers
class Ctx:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.cat_tree, self.loc_tree = load_trees(cfg.taxonomy_dir)
        self.ds: Dataset = load_dataset(cfg.data_dir, self.cat_tree, self.loc_tree)
        self.split = load_or_make_split(self.ds, cfg.work("split.json"), cfg["split"])
        self.cache = str(cfg.work_dir / "cache")

    def items(self, name):
        return self.ds.split_items(self.split, name)

    def descs(self, name):
        return self.ds.split_descriptions(self.split, name)


def save(cfg: Config, name: str, result: dict, tables: dict[str, pd.DataFrame], notes: list[str] = ()) -> None:
    out = cfg.work("results", f"{name}.json")
    out.write_text(json.dumps(result, indent=1, default=str))
    md = [f"# {name}", ""] + [f"> {n}" for n in notes] + ([""] if notes else [])
    for title, df in tables.items():
        md += [f"## {title}", "", df.to_markdown(floatfmt=".3f"), ""]
    cfg.work("results", f"{name}.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


def _within_group(scores: np.ndarray, truth: np.ndarray, gal_items, q_items) -> np.ndarray:
    """Rank of the true item among only the items of its own look-alike group."""
    ranks = []
    groups = np.array([it.group for it in gal_items])
    for i, qi in enumerate(q_items):
        if not qi.group:
            continue
        mask = groups == qi.group
        if mask.sum() < 2:
            continue
        ranks.append(int((scores[i][mask] >= scores[i, truth[i]]).sum()))   # ties count against it
    return np.array(ranks)


def _report_block(scores, truth, gal_items, q_items) -> dict:
    ranks = ranks_of_truth(scores, truth)
    look = np.array([bool(q.group) for q in q_items])
    wg = _within_group(scores, truth, gal_items, q_items)
    return {"all": retrieval_report(ranks),
            "look-alike queries": retrieval_report(ranks[look]) if look.any() else {},
            "within-group R@1": float(np.mean(wg == 1)) if len(wg) else float("nan"),
            "within-group n": int(len(wg))}


def _flat(rows: dict[str, dict]) -> pd.DataFrame:
    recs = {}
    for k, v in rows.items():
        r = {f"{m}": v["all"].get(m) for m in ("R@1", "R@5", "MRR", "nDCG@5")}
        r.update({f"look-alike {m}": v["look-alike queries"].get(m) for m in ("R@1", "MRR")})
        r["within-group R@1"] = v["within-group R@1"]
        r["queries"] = v["all"].get("n_queries")
        recs[k] = r
    return pd.DataFrame(recs).T


# ---------------------------------------------------------------------------- validate
def run_validate(cfg: Config) -> None:
    c = Ctx(cfg)
    probs = validate(c.ds)
    n_ph = sum(len(it.photos) for it in c.ds.items.values())
    groups = {it.group for it in c.ds.items.values() if it.group}
    print(f"{len(c.ds.items)} items, {n_ph} photos, {len(c.ds.descriptions)} descriptions, "
          f"{len(groups)} look-alike groups")
    print("split:", {k: len(v) for k, v in c.split.items()})
    print("\n".join(f"  ! {p}" for p in probs) if probs else "no problems found")


# ---------------------------------------------------------------------------- exp1
def exp1(cfg: Config) -> dict:
    c = Ctx(cfg)
    gal, descs = c.items("test"), c.descs("test")
    idx = {it.item_id: i for i, it in enumerate(gal)}
    truth = np.array([idx[d.item_id] for d in descs])
    texts = [d.text for d in descs]
    rows, notes = {}, []

    # Text-only DBMS baseline: MiniLM(owner text) vs MiniLM(finder's text).
    te = get_text(cfg["models"]["text_baseline"])
    finder_txt = [it.finder_note for it in gal]
    if not all(finder_txt):
        from .gallery import caption_images
        caps = caption_images(cfg, [it.finder_photo for it in gal])
        finder_txt = [f or cap for f, cap in zip(finder_txt, caps)]
        notes.append("Some items have no finder_note; the VLM caption was used as the finder's text for those.")
    rows["Text-only (DBMS, MiniLM)"] = _report_block(te.encode_texts(texts) @ te.encode_texts(finder_txt).T,
                                                     truth, gal, descs_items(c, descs))
    for label, name in [("Zero-shot CLIP", cfg["models"]["clip"]), ("Zero-shot SigLIP", cfg["models"]["siglip"]),
                        ("Fine-tuned CLIP", retrieval_model_name(cfg, "clip")),
                        ("Fine-tuned SigLIP", retrieval_model_name(cfg, "siglip"))]:
        if label.startswith("Fine-tuned") and name in (cfg["models"]["clip"], cfg["models"]["siglip"]):
            notes.append(f"{label}: not trained yet (run `python -m smartfind finetune --backbone "
                         f"{label.split()[-1].lower()}`), skipped.")
            continue
        enc = get_clip(name, c.cache)
        S = enc.encode_texts(texts) @ enc.encode_images([it.finder_photo for it in gal]).T
        rows[label] = _report_block(S, truth, gal, descs_items(c, descs))
    notes.append(f"Gallery = {len(gal)} test items (finder photo = first photo); queries = their owner descriptions.")
    save(cfg, "exp1_retrieval", rows, {"Text -> photo retrieval (test split)": _flat(rows)}, notes)
    return rows


def descs_items(c: Ctx, descs):
    return [c.ds.items[d.item_id] for d in descs]


# ---------------------------------------------------------------------------- exp2
def exp2(cfg: Config, backbone: str = "clip") -> dict:
    from .finetune import finetune
    c = Ctx(cfg)
    gal, descs = c.items("test"), c.descs("test")
    idx = {it.item_id: i for i, it in enumerate(gal)}
    truth = np.array([idx[d.item_id] for d in descs])
    rows = {}
    zs = get_clip(cfg["models"][backbone], c.cache)
    rows["Zero-shot"] = _report_block(zs.encode_texts([d.text for d in descs]) @
                                      zs.encode_images([it.finder_photo for it in gal]).T, truth, gal, descs_items(c, descs))
    for label, hard in [("Random negatives", False), ("Hard negatives (look-alikes)", True)]:
        out = cfg.work_dir / "models" / f"exp2_{backbone}_{'hard' if hard else 'random'}"
        finetune(cfg, c.ds, c.split, backbone, hard_negatives=hard, out_dir=out)
        enc = get_clip(str(out), c.cache)
        S = enc.encode_texts([d.text for d in descs]) @ enc.encode_images([it.finder_photo for it in gal]).T
        rows[label] = _report_block(S, truth, gal, descs_items(c, descs))
    save(cfg, f"exp2_finetune_{backbone}", rows, {f"Fine-tuning {backbone} (test split)": _flat(rows)},
         ["Same epochs, learning rate and trainable layers; only the batch composition differs."])
    return rows


# ---------------------------------------------------------------------------- exp3
def exp3(cfg: Config) -> dict:
    from .keypoints import get_matcher
    c = Ctx(cfg)
    gal = c.items("test")
    q_items, q_photos = [], []
    for i, it in enumerate(gal):
        for p in it.owner_photos:
            q_items.append(it)
            q_photos.append(p)
    truth = np.array([gal.index(it) for it in q_items])
    rows = {}
    clip = get_clip(retrieval_model_name(cfg), c.cache)
    rows["CLIP image-image (retrieval only)"] = _report_block(
        clip.encode_images(q_photos) @ clip.encode_images([it.finder_photo for it in gal]).T, truth, gal, q_items)
    dino = get_dino(cfg["models"]["dinov2"], c.cache)
    S = dino.encode_images(q_photos) @ dino.encode_images([it.finder_photo for it in gal]).T
    rows["+ DINOv2"] = _report_block(S, truth, gal, q_items)
    m = get_matcher(cfg["models"]["keypoints"], cfg["retrieval"]["lightglue_max_kpts"],
                    str(cfg.work_dir / "cache" / "keypoints"))
    top = cfg["retrieval"]["rerank_top"]
    S2 = S - 10.0
    inl_true, inl_false = [], []
    t0 = time.time()
    for qi in range(len(q_photos)):
        for gi in np.argsort(-S[qi])[:top]:
            n = m.inliers(q_photos[qi], gal[gi].finder_photo)
            S2[qi, gi] = S[qi, gi] + n / 100.0
            (inl_true if gi == truth[qi] else inl_false).append(n)
    lg_time = (time.time() - t0) / max(1, len(q_photos))
    rows["+ DINOv2 + LightGlue re-rank"] = _report_block(S2, truth, gal, q_items)
    # Augmented copies of the finder photo (`*_aug.jpg`, stock demo) are easy queries: report the
    # real second photos on their own as well.
    real = [i for i, p in enumerate(q_photos) if not p.stem.endswith("_aug")]
    if 0 < len(real) < len(q_photos):
        for name, M in (("+ DINOv2", S), ("+ DINOv2 + LightGlue re-rank", S2)):
            rows[f"{name} (real photos only, {len(real)} queries)"] = _report_block(
                M[real], truth[real], gal, [q_items[i] for i in real])
    extra = pd.DataFrame({"same object": pd.Series(inl_true).describe(),
                          "different object": pd.Series(inl_false).describe()})
    save(cfg, "exp3_instance", {"rows": rows, "lightglue_sec_per_query": lg_time,
                                "inliers_same": inl_true, "inliers_diff": inl_false},
         {"Photo query -> finder photo (test split)": _flat(rows),
          "LightGlue inlier counts (top candidates)": extra},
         [f"Queries = the owner's other photos of each test item ({len(q_photos)}); gallery = finder photos.",
          f"LightGlue re-ranks the top {top} by DINOv2; {lg_time:.2f} s per query on this machine.",
          "Use the inlier table to set retrieval.same_object_inliers in config.yaml."])
    return rows


# ---------------------------------------------------------------------------- exp4
def _query_set(c: Ctx, items, descs, gallery, text_enc_clip, minilm):
    from .ranker import QuerySet
    q_clip = text_enc_clip.encode_texts([d.text for d in descs])
    q_ml = minilm.encode_texts([d.text for d in descs])
    Xs, ys, groups = [], [], []
    for i, d in enumerate(descs):
        q = query_from_description(d, c.ds.items[d.item_id], c.loc_tree, c.cfg["ranker"])
        X = build_features(q, q_clip[i], q_ml[i], gallery, c.cat_tree, c.loc_tree, colour_index())
        Xs.append(X)
        ys.append(np.array([gid == d.item_id for gid in gallery.ids], np.float32))
        groups.append(len(gallery.ids))
    return QuerySet(np.vstack(Xs), np.concatenate(ys), groups, [d.desc_id for d in descs],
                    [gallery.ids] * len(descs))


def exp4(cfg: Config, captions: bool = True, train_on: str = "auto") -> dict:
    from .ranker import LambdaRanker, LogRegRanker, ranks_from_scores, score_cosine, score_hand, with_tie_break
    c = Ctx(cfg)
    clip_name = retrieval_model_name(cfg)
    finetuned = clip_name not in (cfg["models"]["clip"], cfg["models"]["siglip"])
    if train_on == "auto":
        train_on = "val" if finetuned else "train"
    clip = get_clip(clip_name, c.cache)
    minilm = get_text(cfg["models"]["text_baseline"])
    sets = {}
    for name in {"train", "val", "test"}:
        g = build_gallery(cfg, c.items(name), c.cat_tree, with_captions=captions)
        sets[name] = _query_set(c, c.items(name), c.descs(name), g, clip, minilm)
    tr, va, te = sets[train_on], sets["val"] if train_on == "train" else None, sets["test"]
    base_feats = [f for f in FEATURES if f not in ("dino_sim", "lg_inliers")]
    if not captions:
        base_feats.remove("caption_desc_sim")
    rows, imp = {}, {}
    rows["Cosine only"] = retrieval_report(ranks_from_scores(te, score_cosine(te.X)))
    rows["Hand-set weights (DBMS)"] = retrieval_report(ranks_from_scores(te, score_hand(te.X)))
    rows["Logistic regression"] = retrieval_report(ranks_from_scores(te, LogRegRanker(base_feats).fit(tr).score(te.X)))
    t0 = time.time()
    lr = LambdaRanker(base_feats).fit(tr, va)
    rows["LambdaRank (as the app ranks)"] = retrieval_report(ranks_from_scores(te, with_tie_break(lr.score(te.X), te.X)))
    rows["LambdaRank alone (ties count as misses)"] = retrieval_report(ranks_from_scores(te, lr.score(te.X)))
    imp = lr.importance()
    lr.save(cfg.work_dir / "models" / "ranker.txt")
    abl = {}
    for grp, feats in FEATURE_GROUPS.items():
        fs = [f for f in base_feats if f not in feats]
        if len(fs) == len(base_feats):
            continue
        abl[f"LambdaRank - {grp}"] = retrieval_report(ranks_from_scores(
            te, with_tie_break(LambdaRanker(fs).fit(tr, va).score(te.X), te.X)))
    context = {f for grp in ("location", "category", "time", "colour") for f in FEATURE_GROUPS[grp]}
    abl["LambdaRank - all context (description only)"] = retrieval_report(ranks_from_scores(
        te, with_tie_break(LambdaRanker([f for f in base_feats if f not in context]).fit(tr, va).score(te.X), te.X)))
    # Latency: one query end to end over the test gallery (encode + features + score).
    d = c.descs("test")[0]
    g = build_gallery(cfg, c.items("test"), c.cat_tree, with_captions=captions)
    t0 = time.time()
    for _ in range(5):
        q = query_from_description(d, c.ds.items[d.item_id], c.loc_tree, cfg["ranker"])
        X = build_features(q, clip.encode_texts([d.text])[0], minilm.encode_texts([d.text])[0], g,
                           c.cat_tree, c.loc_tree, colour_index())
        lr.score(X)
    latency = (time.time() - t0) / 5
    df = pd.DataFrame(rows).T[["R@1", "R@5", "MRR", "nDCG@5", "n_queries"]]
    dfa = pd.DataFrame({**{"LambdaRank (all features)": rows["LambdaRank (as the app ranks)"]}, **abl}).T[["R@1", "R@5", "MRR", "nDCG@5"]]
    save(cfg, "exp4_ranking", {"rows": rows, "ablation": abl, "importance": imp, "latency_s": latency,
                               "trained_on": train_on, "encoder": clip_name},
         {"Ranking methods (test split)": df, "Feature ablation": dfa,
          "LambdaRank feature importance (gain share)": pd.DataFrame({"gain": imp})},
         [f"Ranker trained on the {train_on} split{' (encoder was fine-tuned on train, so train scores are optimistic)' if train_on == 'val' else ''}.",
          f"Owner location: from descriptions.csv if given, else simulated with noise {cfg['ranker']['location_noise']}.",
          "Owner category: from descriptions.csv if given, else the item's TRUE category (optimistic: real owners can pick wrongly or not at all). The 'all context' row shows results without this help.",
          f"LambdaRank kept {lr.model.best_iteration or lr.model.num_trees()} tree(s) after early stopping. Few trees means flat scores: compare 'as the app ranks' with 'alone' and with 'Cosine only' to see what it really learned.",
          f"Latency per query on CPU (encode + features + LambdaRank, {len(g.ids)} candidates): {latency:.3f} s."])
    return rows


# ---------------------------------------------------------------------------- exp5
def exp5(cfg: Config) -> dict:
    from sklearn.naive_bayes import GaussianNB
    from sklearn.tree import DecisionTreeClassifier
    from .classifier import TreeClassifier, classifier_features, zero_shot_categories
    c = Ctx(cfg)
    clip = get_clip(retrieval_model_name(cfg), c.cache)
    dino = get_dino(cfg["models"]["dinov2"], c.cache)

    def feats(items):
        ps = [p for it in items for p in it.photos]
        ys = [it.category for it in items for _ in it.photos]
        ce, de = clip.encode_images(ps), dino.encode_images(ps)
        return classifier_features(ce, de), ys, ce
    Xtr, ytr, _ = feats(c.items("train"))
    Xva, yva, _ = feats(c.items("val"))
    Xte, yte, Cte = feats(c.items("test"))
    T = c.cat_tree
    rows = {"Zero-shot CLIP (leaf names)": hierarchical_prf(yte, zero_shot_categories(clip, Cte, T), T),
            "Naive Bayes": hierarchical_prf(yte, list(GaussianNB().fit(Xtr, ytr).predict(Xte)), T),
            "Decision tree": hierarchical_prf(yte, list(DecisionTreeClassifier(max_depth=12, random_state=0)
                                                       .fit(Xtr, ytr).predict(Xte)), T)}
    flat = TreeClassifier(T, hierarchical=False).fit(Xtr, ytr, Xva, yva)
    rows["Flat MLP (cross-entropy)"] = hierarchical_prf(yte, flat.predict(Xte), T)
    hier = TreeClassifier(T, hierarchical=True).fit(Xtr, ytr, Xva, yva)
    rows["Hierarchy-aware MLP"] = hierarchical_prf(yte, hier.predict(Xte), T)
    hier.save(cfg.work_dir / "models" / "category_classifier.pt")
    (cfg.work_dir / "models" / "category_classifier.json").write_text(json.dumps({"clip": clip.name}))
    save(cfg, "exp5_classifier", rows, {"Category classifier (test photos)": pd.DataFrame(rows).T},
         ["Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between "
          "predicted and true category (lower = near-miss errors).",
          "The hierarchy-aware model is saved and used by the app to label finder photos."])
    return rows


# ---------------------------------------------------------------------------- exp6
def exp6(cfg: Config) -> dict:
    from .verify import _key_words, _tokens, answer_score, get_entailment
    c = Ctx(cfg)
    te = get_text(cfg["models"]["text_baseline"])
    nli = get_entailment(cfg["models"]["nli"])
    items = [it for it in c.items("test") + c.items("val") if it.hidden_answer]
    path = cfg.data_dir / "impostor_answers.csv"
    notes = []
    owner, imp = [], []
    if path.exists():
        df = pd.read_csv(path, dtype=str).fillna("")
        for r in df.to_dict("records"):
            it = c.ds.items.get(r["item_id"])
            if it is None or not it.hidden_answer:
                continue
            s = answer_score(r["answer"], it.hidden_answer, te, nli, it.hidden_question)
            (owner if str(r["is_owner"]).strip() in ("1", "true", "True", "yes") else imp).append(s)
        notes.append(f"Real answers from {path.name}.")
    else:
        rng = random.Random(0)
        notes.append("SIMULATED: no impostor_answers.csv. Owners = stored answer with small slips; impostors = "
                     "answers of look-alike items, generic guesses, and 'stuffed' answers listing several guesses "
                     "including the right one, and half answers (one key word of a two-word answer). "
                     "Collect real answers before the viva.")
        generic = ["a sticker", "nothing", "scratch on the side", "my name", "blue", "a keychain", "I don't know"]
        for it in items:
            words = it.hidden_answer.split()
            slip = " ".join(words[::-1]) if len(words) > 1 else it.hidden_answer
            slip = slip.lower().replace("e", "3", 1) if rng.random() < 0.3 else slip.lower()
            score = lambda a: answer_score(a, it.hidden_answer, te, nli, it.hidden_question)  # noqa: E731
            owner.append(score(slip))
            others = [o for o in c.ds.items.values() if o.item_id != it.item_id and o.hidden_answer
                      and (o.group == it.group and it.group)]
            for o in others[:3]:
                imp.append(score(o.hidden_answer))
            imp.append(score(rng.choice(generic)))
            keys = _key_words(_tokens(it.hidden_answer))
            if len(keys) > 1:   # half answer: only one of the key words
                imp.append(score(rng.choice(keys)))
            if others:   # answer stuffing: several guesses in one answer, the right one among them
                guesses = [o.hidden_answer for o in others[:4]] + [it.hidden_answer]
                rng.shuffle(guesses)
                imp.append(score(" ".join(guesses)))
    thr = cfg["verification"]["accept_threshold"]
    sweep = {f"{t:.2f}": verification_report(owner, imp, t) for t in np.arange(0.5, 0.96, 0.05)}
    res = verification_report(owner, imp, thr)
    save(cfg, "exp6_verification", {"at_threshold": res, "sweep": sweep},
         {"Owner check at configured threshold": pd.DataFrame({"value": res}),
          "Threshold sweep": pd.DataFrame(sweep).T[["TAR (real owners accepted)", "FAR (impostors accepted)"]]},
         notes)
    return res


# ---------------------------------------------------------------------------- blur
def exp_blur(cfg: Config) -> dict:
    from PIL import Image
    from .privacy import blur_private, box_covered
    path = cfg.data_dir / "privacy_boxes.csv"
    if not path.exists():
        print(f"skip: {path} not found (columns: image,kind,x,y,w,h; kind = face|id|screen)")
        return {}
    df = pd.read_csv(path)
    res: dict[str, list[bool]] = {}
    cache: dict[str, list] = {}
    for r in df.to_dict("records"):
        img = str(r["image"])
        if img not in cache:
            _, found = blur_private(Image.open(cfg.data_dir / img), str(cfg.work_dir / "models"))
            cache[img] = sum(found.values(), [])
        res.setdefault(r["kind"], []).append(box_covered((int(r["x"]), int(r["y"]), int(r["w"]), int(r["h"])), cache[img]))
    rows = {k: {"hidden": float(np.mean(v)), "n": len(v)} for k, v in res.items()}
    save(cfg, "exp_blur", rows, {"Private regions hidden (>=50% of box blurred)": pd.DataFrame(rows).T})
    return rows


# ---------------------------------------------------------------------------- dedup
def exp_dedup(cfg: Config) -> dict:
    from .dedup import choose_k, cluster, pairwise_prf
    c = Ctx(cfg)
    items = c.items("test")
    posts = [(it.item_id, p) for it in items for p in it.photos[:2]]   # each item "posted twice"
    X = get_dino(cfg["models"]["dinov2"], c.cache).encode_images([p for _, p in posts])
    true = [i for i, _ in posts]
    k_best, sil = choose_k(X, k_min=max(2, len(items) // 2), k_max=min(len(posts) - 1, len(items) * 2))
    rows = {f"K-means++ (K by silhouette = {k_best})": pairwise_prf(true, cluster(X, k_best)),
            f"K-means++ (oracle K = {len(items)})": pairwise_prf(true, cluster(X, len(items)))}
    save(cfg, "exp_dedup", {"rows": rows, "silhouette": sil},
         {"Duplicate finder posts (test items, 2 posts each)": pd.DataFrame(rows).T},
         ["Pair precision/recall: a pair of posts is a duplicate if both show the same item."])
    return rows


def write_summary(cfg: Config) -> Path:
    parts = ["# SmartFind AIML: results", ""]
    for p in sorted(cfg.work("results", "x").parent.glob("*.md")):
        if p.name != "SUMMARY.md":
            parts.append(p.read_text(encoding="utf-8"))
    out = cfg.work("results", "SUMMARY.md")
    out.write_text("\n\n".join(parts), encoding="utf-8")
    return out
