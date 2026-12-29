"""Download freely licensed photos of everyday items from Wikimedia Commons for a real-photo test.

    python scripts/fetch_commons.py data/stock_candidates

Only CC0 / public domain / CC BY / CC BY-SA files are kept; author, licence and source URL of
every file go to credits.csv (cite them if you show these photos in your report).
"""
from __future__ import annotations

import csv
import re
import sys
import time
from pathlib import Path

import requests

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "SmartFindStudentProject/0.1 (educational lost-and-found retrieval test)"}
QUERIES = {
    "water_bottle": "water bottle steel",
    "black_bottle": "black water bottle",
    "backpack": "backpack bag",
    "black_backpack": "black backpack",
    "earbuds": "wireless earbuds case",
    "headphones": "headphones",
    "charger": "phone charger adapter",
    "power_bank": "power bank",
    "umbrella": "umbrella closed",
    "keys": "keychain keys",
    "wallet": "leather wallet",
    "calculator": "scientific calculator",
    "spectacles": "eyeglasses",
    "watch": "wristwatch",
    "cap": "baseball cap",
    "usb_drive": "usb flash drive",
    "pencil_case": "pencil case",
    "smartphone": "smartphone",
}
OK_LICENCE = re.compile(r"^(cc0|public domain|pd|cc by(-sa)? ?\d)", re.I)


def search(query: str, n: int = 12) -> list[dict]:
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
              "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": 40, "prop": "imageinfo",
              "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 640}
    for attempt in range(5):
        try:
            r = requests.get(API, params=params, headers=HEADERS, timeout=30)
            r.raise_for_status()
            pages = r.json().get("query", {}).get("pages", {})
            break
        except Exception as e:  # noqa: BLE001  (flaky network: retry)
            print("  retry", query, type(e).__name__)
            time.sleep(5)
    else:
        return []
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if ii.get("mime") not in ("image/jpeg", "image/png") or not OK_LICENCE.match(lic):
            continue
        if min(ii.get("width", 0), ii.get("height", 0)) < 400:
            continue
        artist = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()
        out.append({"title": p["title"], "thumb": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl"),
                    "licence": lic, "author": artist[:120]})
        if len(out) >= n:
            break
    return out


def main():
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "data/stock_candidates")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug, q in QUERIES.items():
        hits = search(q)
        print(f"{slug}: {len(hits)} usable")
        for k, h in enumerate(hits):
            dest = out_dir / f"{slug}_{k:02d}.jpg"
            if not dest.exists():
                for attempt in range(4):
                    try:
                        r = requests.get(h["thumb"], headers=HEADERS, timeout=60)
                        r.raise_for_status()
                        dest.write_bytes(r.content)
                        break
                    except Exception:  # noqa: BLE001
                        time.sleep(5)
                else:
                    continue
                time.sleep(0.3)   # be polite to the Commons servers
            rows.append({"file": dest.name, **h})
    with open(out_dir / "credits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "title", "author", "licence", "page", "thumb"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} photos in {out_dir}")


if __name__ == "__main__":
    main()
