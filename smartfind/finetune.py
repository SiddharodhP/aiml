"""Light contrastive fine-tuning of CLIP / SigLIP on campus items (objective 3).

* Pairs: (owner description, photo of that item) plus (photo, another photo of the same item).
* Each batch holds one pair per item, so every other item in the batch is a negative.
* Hard-negative mode fills a share of each batch with whole look-alike groups (e.g. six black
  bottles together), so the model must learn the fine differences between them.
* Only the last N transformer blocks of both towers + projections are trained (small dataset).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import ImageEnhance, ImageOps

from .encoders import DEVICE, load_image
from .metrics import ranks_of_truth, retrieval_report


def augment(img, rng: random.Random):
    w, h = img.size
    s = rng.uniform(0.75, 1.0)
    cw, ch = int(w * s), int(h * s)
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    img = img.crop((x, y, x + cw, y + ch))
    if rng.random() < 0.5:
        img = ImageOps.mirror(img)
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(0.8, 1.2))
    img = ImageEnhance.Contrast(img).enhance(rng.uniform(0.8, 1.2))
    return img.rotate(rng.uniform(-12, 12), expand=False)


def _unfreeze(model, n_last: int) -> list[str]:
    for p in model.parameters():
        p.requires_grad = False
    keys = ["visual_projection", "text_projection", "post_layernorm", "final_layer_norm",
            "logit_scale", "logit_bias", "vision_model.head", "text_model.head"]
    for tower in ("vision_model", "text_model"):
        n_layers = len(getattr(model, tower).encoder.layers)
        keys += [f"{tower}.encoder.layers.{i}." for i in range(n_layers - n_last, n_layers)]
    names = []
    for name, p in model.named_parameters():
        if any(k in name for k in keys):
            p.requires_grad = True
            names.append(name)
    return names


def make_batches(items, batch_size: int, hard_frac: float, rng: random.Random) -> list[list]:
    """Each batch: unique items; `hard_frac` of the slots filled with complete look-alike groups."""
    groups: dict[str, list] = {}
    for it in items:
        if it.group:
            groups.setdefault(it.group, []).append(it)
    remaining = list(items)
    rng.shuffle(remaining)
    used, batches = set(), []
    group_list = list(groups.values())
    while len(used) < len(items):
        batch = []
        if hard_frac > 0 and group_list:
            rng.shuffle(group_list)
            for g in group_list:
                free = [it for it in g if it.item_id not in used]
                if len(free) >= 2 and len(batch) + len(free) <= batch_size * hard_frac:
                    batch += free
                    used.update(it.item_id for it in free)
        for it in remaining:
            if len(batch) >= batch_size:
                break
            if it.item_id not in used:
                batch.append(it)
                used.add(it.item_id)
        if len(batch) < 2:
            break
        batches.append(batch)
    return batches


def contrastive_loss(model, img_emb, txt_emb, is_siglip: bool):
    img_emb, txt_emb = F.normalize(img_emb, dim=-1), F.normalize(txt_emb, dim=-1)
    logits = img_emb @ txt_emb.T * model.logit_scale.exp()
    if is_siglip:
        logits = logits + model.logit_bias
        labels = 2 * torch.eye(len(logits), device=logits.device) - 1
        return -F.logsigmoid(labels * logits).sum() / len(logits)
    target = torch.arange(len(logits), device=logits.device)
    return (F.cross_entropy(logits, target) + F.cross_entropy(logits.T, target)) / 2


def image_image_loss(a, b, temperature: float = 0.07):
    """InfoNCE between two views of the same items. Uses its own fixed temperature: the model's
    text-image logit scale/bias (SigLIP's bias especially) is calibrated for text-image similarity,
    and image-image similarities are much higher, so reusing it would blow up the loss and
    disturb the text-image calibration."""
    a, b = F.normalize(a, dim=-1), F.normalize(b, dim=-1)
    logits = a @ b.T / temperature
    target = torch.arange(len(logits), device=logits.device)
    return (F.cross_entropy(logits, target) + F.cross_entropy(logits.T, target)) / 2


def _feats(out):
    return out if isinstance(out, torch.Tensor) else out.pooler_output


@torch.no_grad()
def evaluate(model, processor, is_siglip, items, descs) -> dict:
    model.eval()
    pix = processor(images=[load_image(it.finder_photo) for it in items], return_tensors="pt").to(DEVICE)
    I = F.normalize(_feats(model.get_image_features(**pix)), dim=-1)
    kw = dict(padding="max_length", max_length=64) if is_siglip else dict(padding=True)
    tok = processor(text=[d.text for d in descs], truncation=True, return_tensors="pt", **kw).to(DEVICE)
    T = F.normalize(_feats(model.get_text_features(**tok)), dim=-1)
    idx = {it.item_id: i for i, it in enumerate(items)}
    scores = (T @ I.T).cpu().numpy()
    return retrieval_report(ranks_of_truth(scores, np.array([idx[d.item_id] for d in descs])))


def finetune(cfg, ds, split, backbone: str = "clip", hard_negatives: bool = True,
             out_dir: Path | None = None, seed: int = 0, log=print) -> dict:
    from transformers import AutoModel, AutoProcessor
    fc = cfg["finetune"]
    rng = random.Random(seed)
    torch.manual_seed(seed)
    name = cfg["models"][backbone]
    model = AutoModel.from_pretrained(name).to(DEVICE)
    processor = AutoProcessor.from_pretrained(name)
    is_siglip = "siglip" in model.config.model_type
    trainable = _unfreeze(model, fc["train_last_n_layers"])
    log(f"fine-tuning {name}: {len(trainable)} trainable tensors, hard negatives={hard_negatives}")
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=fc["lr"], weight_decay=0.1)

    train_items = ds.split_items(split, "train")
    descs_by_item: dict[str, list] = {}
    for d in ds.split_descriptions(split, "train"):
        descs_by_item.setdefault(d.item_id, []).append(d.text)
    train_items = [it for it in train_items if descs_by_item.get(it.item_id) and it.photos]
    val_items, val_descs = ds.split_items(split, "val"), ds.split_descriptions(split, "val")

    history = []
    best = evaluate(model, processor, is_siglip, val_items, val_descs) if val_descs else {"MRR": 0}
    log(f"  epoch 0 (zero-shot) val {best}")
    history.append({"epoch": 0, **best})
    out_dir = out_dir or cfg.work_dir / "models" / f"{backbone}_finetuned"
    best_saved = False
    kw = dict(padding="max_length", max_length=64) if is_siglip else dict(padding=True)
    for ep in range(1, fc["epochs"] + 1):
        model.train()
        losses = []
        for batch in make_batches(train_items, fc["batch_size"], fc["hard_negative_frac"] if hard_negatives else 0, rng):
            imgs, imgs2, texts = [], [], []
            for it in batch:
                a, b = rng.sample(it.photos, 2) if len(it.photos) >= 2 else (it.photos[0], it.photos[0])
                imgs.append(augment(load_image(a), rng))
                imgs2.append(augment(load_image(b), rng))
                texts.append(rng.choice(descs_by_item[it.item_id]))
            pix = processor(images=imgs + imgs2, return_tensors="pt").to(DEVICE)
            tok = processor(text=texts, truncation=True, return_tensors="pt", **kw).to(DEVICE)
            ie = _feats(model.get_image_features(**pix))
            te = _feats(model.get_text_features(**tok))
            n = len(batch)
            loss = contrastive_loss(model, ie[:n], te, is_siglip) + 0.5 * image_image_loss(ie[:n], ie[n:])
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(loss.item())
        rep = evaluate(model, processor, is_siglip, val_items, val_descs) if val_descs else {"MRR": 0}
        log(f"  epoch {ep} loss {np.mean(losses):.4f} val {rep}")
        history.append({"epoch": ep, "loss": float(np.mean(losses)), **rep})
        if rep["MRR"] > best["MRR"] or not best_saved:
            best = rep
            best_saved = True
            model.save_pretrained(out_dir)
            processor.save_pretrained(out_dir)
    (out_dir / "history.json").write_text(json.dumps(history, indent=1))
    return {"best_val": best, "history": history, "path": str(out_dir)}
