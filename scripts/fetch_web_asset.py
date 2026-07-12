#!/usr/bin/env python3
"""fetch_web_asset.py — download an OPENLY-LICENSED image and log attribution.

STRICT RULE: only use for CC-BY / CC-BY-SA / Public-Domain images.
Verify the license on the source page (e.g. Wikimedia Commons) BEFORE calling.
Attribution is appended to <out>/CREDITS.md so the deck can cite it.

Usage:
  python scripts/fetch_web_asset.py \
      --url "https://upload.wikimedia.org/wikipedia/commons/.../File.jpg" \
      --name iot-devices --author "Photographer Name" \
      --license "CC-BY 4.0" \
      --source "https://commons.wikimedia.org/wiki/File:..." \
      --out assets/web
"""
from __future__ import annotations
import argparse, sys, urllib.request
from pathlib import Path

UA = "paper-slides/3.0 (+educational use; contact maintainer)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="direct image URL")
    ap.add_argument("--name", required=True, help="output base filename (no extension)")
    ap.add_argument("--author", default="", help="copyright holder / author")
    ap.add_argument("--license", required=True,
                    help="e.g. CC-BY 4.0 / CC-BY-SA 3.0 / Public Domain")
    ap.add_argument("--source", default="", help="human-readable source page URL")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    ext = Path(args.url.split("?")[0]).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        ext = ".png"
    dst = args.out / f"{args.name}{ext}"

    print(f">> GET {args.url}")
    req = urllib.request.Request(args.url, headers={"User-Agent": UA})
    try:
        data = urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: download failed: {e}"); return 1
    dst.write_bytes(data)
    print(f">> Saved {dst} ({len(data)} bytes)")

    credit = args.out / "CREDITS.md"
    line = (f"- `{dst.name}` — © {args.author or 'unknown'} · {args.license}"
            f"{(' · ' + args.source) if args.source else ''}\n")
    if credit.exists():
        credit.write_text(credit.read_text(encoding="utf-8") + line, encoding="utf-8")
    else:
        credit.write_text("# Image credits (openly licensed)\n\n" + line, encoding="utf-8")
    print(f">> Logged attribution to {credit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
