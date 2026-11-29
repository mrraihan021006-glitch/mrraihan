#!/usr/bin/env python3
"""Rebuild the Trending snapshot for Adobe Tracker.

Fetches the public Nextools Trending lists (no login needed) and rebuilds
  public/adobe-tracker/data/trending.json
  public/adobe-tracker/data/trending.csv
in the same schema as the 2026-10-29 snapshot.

Run by .github/workflows/update-trending.yml (daily). Also runnable locally:
  python3 scripts/update_trending.py

NOTE: only Trending can be auto-fetched. Nextools Explore requires a
Nextools account login (it redirects to /login without one), so it cannot
be fetched by an unattended job and is NOT updated here. Explore in the
tracker therefore shows the saved snapshot (unique files from Trending).
Only stdlib is used (urllib) — no extra dependencies.
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://nextools.mobarokhsn.com/microstock-studio/adobe-stock-tracker"
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "public" / "adobe-tracker" / "data"

COLUMNS = [
    "trending_slug", "trending_label", "trending_category", "trending_query",
    "fetched_at", "id", "title", "type", "creator", "creator_id",
    "creator_country", "downloads", "views", "width", "height", "ai",
    "uploaded", "category", "url", "creator_url", "thumbnail",
    "thumbnail_large", "keywords",
]


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "adobe-tracker-updater/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    listing = get_json(BASE + "/trending")
    sets = listing.get("sets", [])
    if not sets:
        raise SystemExit("No trending sets returned — aborting, old data kept.")

    rows = []
    for s in sets:
        slug = s["slug"]
        data = get_json(f"{BASE}/trending/{slug}")
        for item in data.get("items", []):
            kws = item.get("keywords") or []
            row = {
                "trending_slug": slug,
                "trending_label": s.get("label"),
                "trending_category": s.get("category"),
                "trending_query": s.get("query"),
                "fetched_at": s.get("fetched_at"),
                "id": item.get("id"),
                "title": item.get("title"),
                "type": item.get("type"),
                "creator": item.get("creator"),
                "creator_id": item.get("creator_id"),
                "creator_country": item.get("creator_country"),
                "downloads": item.get("downloads"),
                "views": item.get("views"),
                "width": item.get("width"),
                "height": item.get("height"),
                "ai": item.get("ai"),
                "uploaded": item.get("uploaded"),
                "category": item.get("category"),
                "url": item.get("url"),
                "creator_url": item.get("creator_url"),
                "thumbnail": item.get("thumbnail"),
                "thumbnail_large": item.get("thumbnail_large"),
                "keywords": "; ".join(kws) if isinstance(kws, list) else (kws or ""),
            }
            rows.append(row)
        print(f"{slug}: {len(data.get('items', []))} items")
        time.sleep(0.2)

    payload = {
        "source": BASE + "/trending",
        "note": "Trending sets snapshot from Nextools (public, no login). Fetched by scripts/update_trending.py.",
        "sets": sets,
        "rows": rows,
    }
    with open(out_dir / "trending.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    # Also write the script-tag version used by index.html so the page works
    # even when opened directly from disk (file://), where fetch() is blocked.
    with open(out_dir / "trending-data.js", "w", encoding="utf-8") as f:
        f.write("window.TRENDING_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n")

    with open(out_dir / "trending.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    unique = len({str(r["id"]) for r in rows})
    print(f"Done: {len(sets)} sets, {len(rows)} rows, {unique} unique IDs -> {out_dir}")


if __name__ == "__main__":
    main()
