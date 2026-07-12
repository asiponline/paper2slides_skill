#!/usr/bin/env python3
"""extract.py — pull text + figures from a paper PDF (PyMuPDF).

Usage:
    python scripts/extract.py paper.pdf [--out figures/] [--pages all]

Outputs:
    - prints per-page text to stdout (redirect to outline.txt if you like)
    - saves embedded images into --out/ as fig-<page>-<idx>.png
Requires: pip install pymupdf   (this environment already has it)
"""
import argparse
import sys
import os

try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("ERROR: PyMuPDF not installed. Run: pip install pymupdf")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default="figures")
    ap.add_argument("--pages", default="all")
    args = ap.parse_args()

    if not os.path.isfile(args.pdf):
        sys.exit(f"ERROR: {args.pdf} not found")

    doc = fitz.open(args.pdf)
    os.makedirs(args.out, exist_ok=True)

    pages = (
        range(doc.page_count)
        if args.pages == "all"
        else [int(p) - 1 for p in args.pages.split(",")]
    )

    for pno in pages:
        page = doc[pno]
        print(f"\n===== PAGE {pno + 1} =====")
        print(page.get_text("text").strip())
        imgs = page.get_images(full=True)
        for i, img in enumerate(imgs, 1):
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)
            if pix.n > 4:  # CMYK -> RGB
                pix = fitz.Pixmap(fitz.csRGB, pix)
            out = os.path.join(args.out, f"fig-{pno + 1}-{i}.png")
            pix.save(out)
            print(f"  [saved image] {out}")

    doc.close()
    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
