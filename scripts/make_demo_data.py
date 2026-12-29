"""Generate a small SYNTHETIC dataset (drawn objects) to smoke-test the whole pipeline before the
real campus photos are collected. Results on it mean nothing; never report them.

    python scripts/make_demo_data.py                       -> data/demo/ (30 items)
    python scripts/make_demo_data.py data/demo_large 5     -> 150 items (real-dataset size, for timing)
    set SMARTFIND_DATA_DIR=data/demo  (PowerShell: $env:SMARTFIND_DATA_DIR="data/demo")
"""
from __future__ import annotations

import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "data/demo")
SCALE = int(sys.argv[2]) if len(sys.argv) > 2 else 1
rng = random.Random(7)

COL = {"black": (25, 25, 28), "white": (235, 235, 230), "blue": (40, 80, 200), "red": (200, 40, 40),
       "green": (40, 150, 70), "grey": (130, 130, 135), "pink": (230, 130, 170), "yellow": (235, 200, 40)}
WORDS = ["NASA", "MIT", "ROCK", "ZEN", "PIXEL", "TIGER", "LUNA", "ORBIT", "BOLT", "JAZZ", "NOVA",
         "ECHO", "VIBE", "KIWI", "MANGO", "DELTA", "OMEGA", "RAVEN", "FROST", "BLAZE", "CORAL", "AMBER",
         "STORM", "HONEY", "CEDAR", "MAPLE", "OPAL", "SOLAR", "PANDA", "CHESS"]
LOCS = ["Library > Ground floor", "Library > First floor", "Admin Block > First floor", "CSE Dept > Ground floor",
        "Thoda Aur Canteen > Ground floor", "PE & Sports Dept > Ground floor", "Admin Block > Second floor",
        "Krishna Hostel > Ground floor"]

# (group, category, kind, colour, count)
SPEC = [("black_bottle", "Water bottles", "bottle", "black", 6),
        ("white_charger", "Chargers & cables", "charger", "white", 5),
        ("earphone_case", "Earphones & headphones", "case", "white", 5),
        ("blue_backpack", "Backpacks", "backpack", "blue", 4),
        ("", "ID cards", "card", "white", 2), ("", "Umbrellas", "umbrella", "red", 2),
        ("", "Calculators", "calculator", "grey", 2), ("", "Flasks", "bottle", "green", 2),
        ("", "Caps", "cap", "yellow", 1), ("", "Wallets", "wallet", "pink", 1)]
NAMES = {"bottle": "bottle", "charger": "charger", "case": "earphone case", "backpack": "backpack",
         "card": "ID card", "umbrella": "umbrella", "calculator": "calculator", "cap": "cap", "wallet": "wallet"}


def font(sz):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def draw_object(kind, colour, word, mark, size=512):
    """One canonical drawing of the object; photos are random views of it."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = COL[colour]
    edge = tuple(max(0, v - 40) for v in c)
    if kind == "bottle":
        d.rounded_rectangle([190, 120, 320, 450], 40, fill=c, outline=edge, width=4)
        d.rectangle([215, 70, 295, 125], fill=(60, 60, 60))
    elif kind == "charger":
        d.rounded_rectangle([170, 180, 340, 330], 20, fill=c, outline=(150, 150, 150), width=4)
        d.rectangle([225, 140, 240, 180], fill=(180, 180, 180)); d.rectangle([270, 140, 285, 180], fill=(180, 180, 180))
        d.line([255, 330, 255, 420, 330, 470], fill=c, width=10)
    elif kind == "case":
        d.ellipse([150, 170, 360, 360], fill=c, outline=(160, 160, 160), width=4)
        d.line([150, 255, 360, 255], fill=(170, 170, 170), width=3)
    elif kind == "backpack":
        d.rounded_rectangle([140, 130, 370, 450], 60, fill=c, outline=edge, width=5)
        d.rounded_rectangle([180, 300, 330, 420], 20, fill=edge)
        d.arc([200, 70, 310, 180], 180, 360, fill=edge, width=12)
    elif kind == "card":
        d.rounded_rectangle([110, 170, 400, 350], 14, fill=c, outline=(90, 90, 90), width=3)
        d.rectangle([130, 200, 210, 300], fill=(180, 160, 140))
        for y in (210, 240, 270):
            d.line([230, y, 380, y], fill=(60, 60, 60), width=6)
    elif kind == "umbrella":
        d.pieslice([110, 120, 400, 400], 180, 360, fill=c, outline=edge, width=4)
        d.line([255, 260, 255, 440], fill=(60, 60, 60), width=8); d.arc([225, 410, 260, 460], 0, 180, fill=(60, 60, 60), width=8)
    elif kind == "calculator":
        d.rounded_rectangle([170, 110, 340, 420], 16, fill=c, outline=(70, 70, 70), width=4)
        d.rectangle([190, 130, 320, 190], fill=(170, 200, 170))
        for r in range(4):
            for q in range(3):
                d.rectangle([195 + q * 45, 215 + r * 48, 225 + q * 45, 245 + r * 48], fill=(60, 60, 60))
    elif kind == "cap":
        d.chord([150, 170, 360, 380], 180, 360, fill=c, outline=edge, width=4)
        d.rectangle([150, 270, 420, 295], fill=edge)
    elif kind == "wallet":
        d.rounded_rectangle([150, 190, 370, 330], 18, fill=c, outline=edge, width=4)
        d.line([150, 230, 370, 230], fill=edge, width=3)
    # The instance-level details: a sticker with a word, and a scratch/mark at an item-specific spot.
    sx, sy = mark
    d.rounded_rectangle([sx, sy, sx + 90, sy + 34], 6, fill=(250, 250, 245), outline=(30, 30, 30), width=2)
    d.text((sx + 6, sy + 5), word, fill=(200, 30, 30), font=font(20))
    sx2, sy2 = 512 - sx - 40, sy + 70
    d.line([sx2, sy2, sx2 + 35, sy2 + 18], fill=(255, 255, 255) if colour == "black" else (20, 20, 20), width=3)
    return im


def photo(obj, bg_seed, size=448):
    r = random.Random(bg_seed)
    bg = Image.new("RGB", (size, size), tuple(r.randint(90, 230) for _ in range(3)))
    bd = ImageDraw.Draw(bg)
    for _ in range(6):   # table-top clutter
        x, y = r.randint(0, size), r.randint(0, size)
        bd.rectangle([x, y, x + r.randint(20, 120), y + r.randint(5, 40)], fill=tuple(r.randint(60, 240) for _ in range(3)))
    o = obj.rotate(r.uniform(-25, 25), expand=False, resample=Image.BICUBIC)
    s = r.uniform(0.7, 0.95)
    o = o.resize((int(512 * s), int(512 * s)))
    bg.paste(o, (r.randint(-20, size - o.width + 20), r.randint(-20, size - o.height + 20)), o)
    bg = bg.point(lambda v: max(0, min(255, int(v * r.uniform(0.85, 1.15)))))
    return bg.filter(ImageFilter.GaussianBlur(r.uniform(0, 0.8)))


def main():
    (OUT / "photos").mkdir(parents=True, exist_ok=True)
    (OUT / "private").mkdir(parents=True, exist_ok=True)
    items, descs = [], []
    words = WORDS[:]
    syl = ["ka", "lo", "mi", "ro", "ta", "ve", "zu", "ni", "po", "sa", "di", "fe"]
    while len(words) < 30 * SCALE:   # extra made-up sticker words for larger datasets
        w = "".join(rng.choice(syl) for _ in range(rng.randint(2, 3))).upper()
        if w not in words:
            words.append(w)
    rng.shuffle(words)
    base = datetime(2026, 9, 1, 9, 0)
    n = 0
    spec = [(f"{g}_{k}" if g else "", cat, kind, colour, count)
            for k in range(SCALE) for g, cat, kind, colour, count in SPEC]
    for group, cat, kind, colour, count in spec:
        for _ in range(count):
            n += 1
            iid = f"I{n:03d}"
            word = words.pop()
            mark = (rng.randint(170, 260), rng.randint(200, 300))
            obj = draw_object(kind, colour, word, mark)
            pdir = OUT / "photos" / iid
            pdir.mkdir(exist_ok=True)
            for k in range(4):
                photo(obj, f"{iid}-{k}").save(pdir / f"{k + 1}.jpg", quality=90)
            # private close-up of the sticker
            crop = obj.crop((mark[0] - 20, mark[1] - 20, mark[0] + 120, mark[1] + 60)).resize((420, 240))
            priv = Image.new("RGB", crop.size, (220, 220, 220)); priv.paste(crop, (0, 0), crop)
            priv.save(OUT / "private" / f"{iid}.jpg")
            loc = rng.choice(LOCS)
            found = base + timedelta(hours=rng.randint(0, 24 * 30))
            name = NAMES[kind]
            items.append({"item_id": iid, "title": f"{colour} {name}", "category": cat, "location": loc,
                          "found_at": found.isoformat(timespec="minutes"), "group": group,
                          "finder_note": f"found a {colour} {name} at {loc.split(' > ')[0]}",
                          "hidden_question": "What word is written on the small sticker?", "hidden_answer": word})
            place = loc.split(" > ")[0].lower()
            descs += [
                {"item_id": iid, "author": "A", "description": f"{colour} {name} with a white sticker that says {word}"},
                {"item_id": iid, "author": "B", "description": f"I lost my {name}, it is {colour} and has a {word} label on it, near the {place}"},
                {"item_id": iid, "author": "C", "description": f"{colour} coloured {name} with small scratch and a sticker"},
            ]
    for name, rows in [("items.csv", items), ("descriptions.csv", descs)]:
        with open(OUT / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"wrote {len(items)} items, {len(descs)} descriptions to {OUT}")


if __name__ == "__main__":
    main()
