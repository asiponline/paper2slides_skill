#!/usr/bin/env python3
r"""Collect figure/table assets for paper-slides.

Preferred path: parse a LaTeX source project and copy original assets referenced by
\includegraphics. Fallback path: render PDF pages and auto-crop figure regions from
caption locations. This avoids hand-tuned page screenshots with inaccurate edges.

Usage:
  python scripts/collect_assets.py --source paper.tex --out assets/paper-assets
  python scripts/collect_assets.py --source paper-project/ --out assets/paper-assets
  python scripts/collect_assets.py --pdf paper.pdf --out assets/paper-assets
  python scripts/collect_assets.py --source paper-project/ --pdf paper.pdf --out assets/paper-assets
"""
from __future__ import annotations
import argparse, json, os, re, shutil, sys
from pathlib import Path

GRAPHICS_EXTS = [".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg"]
RASTER_EXTS = {".png", ".jpg", ".jpeg"}


def read_text(path: Path) -> str:
    for enc in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            pass
    return path.read_text(errors="ignore")


def find_tex_files(source: Path) -> list[Path]:
    if source.is_file() and source.suffix.lower() == ".tex":
        return [source]
    if source.is_dir():
        files = sorted(source.rglob("*.tex"))
        mains = [p for p in files if "\\documentclass" in read_text(p)[:3000]]
        return mains or files
    return []


def resolve_graphic(ref: str, tex_file: Path) -> Path | None:
    ref = ref.strip().strip("{}")
    raw = Path(ref)
    roots = [tex_file.parent, tex_file.parent / "figures", tex_file.parent / "figure", tex_file.parent / "figs", tex_file.parent / "images", tex_file.parent / "img"]
    candidates = []
    if raw.suffix:
        candidates += [r / raw for r in roots]
    else:
        for ext in GRAPHICS_EXTS:
            candidates += [r / (ref + ext) for r in roots]
    for c in candidates:
        if c.exists():
            return c.resolve()
    return None


def caption_near(text: str, start: int) -> str:
    window = text[start:start+1800]
    m = re.search(r"\\caption(?:\[[^\]]*\])?\{(.{0,500}?)\}", window, re.S)
    if not m:
        return ""
    cap = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{([^{}]*)\})?", lambda x: x.group(1) or "", m.group(1))
    return re.sub(r"\s+", " ", cap).strip()


def collect_from_tex(source: Path, out: Path) -> list[dict]:
    assets=[]; seen=set()
    for tex in find_tex_files(source):
        text = read_text(tex)
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}", text):
            src = resolve_graphic(m.group(1), tex)
            if not src or src in seen:
                continue
            seen.add(src)
            safe = re.sub(r"[^A-Za-z0-9_.-]+", "-", src.name.lower())
            dst = out / safe
            shutil.copy2(src, dst)
            assets.append({
                "id": f"fig-{len(assets)+1:02d}",
                "source": "tex",
                "path": str(dst).replace('\\\\','/'),
                "original_path": str(src).replace('\\\\','/'),
                "caption": caption_near(text, m.start()),
                "format": src.suffix.lower().lstrip('.'),
            })
    return assets


def collect_from_pdf_pdfplumber(pdf: Path, out: Path, dpi: int = 220, reason: str = "") -> list[dict]:
    try:
        import pdfplumber
    except Exception as e:
        print(f"WARN: PDF crop skipped: {reason}; pdfplumber unavailable: {e}", file=sys.stderr)
        return []
    assets=[]
    print(f"WARN: using pdfplumber page-image fallback; source figures are preferred. {reason}", file=sys.stderr)
    with pdfplumber.open(str(pdf)) as doc:
        for pi, page in enumerate(doc.pages, 1):
            text = page.extract_text() or ""
            if not re.search(r"(?i)(fig\.?\s*\d+|figure\s*\d+|table\s+[ivx0-9]+)", text):
                continue
            im = page.to_image(resolution=dpi).original
            w,h = im.size
            # Conservative content crop: removes page margins but avoids hand-tuned figure boxes.
            crop = im.crop((int(w*0.06), int(h*0.07), int(w*0.94), int(h*0.92)))
            dst = out / f"pdf-page-candidate-{pi:02d}-{len(assets)+1:02d}.png"
            crop.save(dst)
            caption_match = re.search(r"(?i)(fig\.?\s*\d+[^\n]*|figure\s*\d+[^\n]*|table\s+[ivx0-9]+[^\n]*)", text)
            assets.append({"id": f"pdf-page-{len(assets)+1:02d}", "source":"pdf-page-fallback", "page": pi, "path": str(dst).replace('\\\\','/'), "caption": caption_match.group(1).strip() if caption_match else "", "format":"png", "note":"page-level candidate crop; prefer source project figures for exact edges"})
    return assets


def collect_from_pdf(pdf: Path, out: Path, dpi: int = 220) -> list[dict]:
    try:
        import fitz  # PyMuPDF
    except Exception as e:
        return collect_from_pdf_pdfplumber(pdf, out, dpi, f"PyMuPDF not available: {e}")
    doc = fitz.open(str(pdf))
    assets=[]
    for pi, page in enumerate(doc, 1):
        text = page.get_text("text") or ""
        if not re.search(r"(?i)(fig\.?\s*\d+|figure\s*\d+|table\s+[ivx0-9]+)", text):
            continue
        # Find caption blocks and crop the visual area above the caption with margins.
        blocks = page.get_text("blocks")
        caption_blocks=[]
        for b in blocks:
            s=b[4] if len(b)>4 else ""
            if re.search(r"(?i)^(fig\.?\s*\d+|figure\s*\d+|table\s+[ivx0-9]+)", s.strip()):
                caption_blocks.append(b)
        if not caption_blocks:
            # whole content area fallback, still tighter than full-page screenshot
            rect = page.rect
            crop = fitz.Rect(rect.x0+36, rect.y0+54, rect.x1-36, rect.y1-72)
            caption="page visual crop"
        else:
            b = caption_blocks[0]
            x0,y0,x1,y1 = b[:4]
            rect = page.rect
            top = max(rect.y0+36, y0 - rect.height*0.42)
            crop = fitz.Rect(rect.x0+36, top, rect.x1-36, min(rect.y1-36, y1+10))
            caption = re.sub(r"\s+", " ", b[4]).strip()
        mat = fitz.Matrix(dpi/72, dpi/72)
        pix = page.get_pixmap(matrix=mat, clip=crop, alpha=False)
        dst = out / f"pdf-fig-page-{pi:02d}-{len(assets)+1:02d}.png"
        pix.save(str(dst))
        assets.append({"id": f"pdf-fig-{len(assets)+1:02d}", "source":"pdf-crop", "page": pi, "path": str(dst).replace('\\\\','/'), "caption": caption, "format":"png"})
    return assets


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, help="LaTeX main .tex or project directory")
    ap.add_argument("--pdf", type=Path, help="PDF fallback for figure crops")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dpi", type=int, default=220)
    args=ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    assets=[]
    if args.source:
        assets += collect_from_tex(args.source, args.out)
    if not assets and args.pdf:
        assets += collect_from_pdf(args.pdf, args.out, args.dpi)
    manifest={"assets": assets, "preferred_source": "tex" if args.source and assets else "pdf-crop", "count": len(assets)}
    (args.out/"manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    safe_stdout = sys.stdout.encoding and sys.stdout.encoding.lower() not in {"utf-8", "utf8"}
    print(json.dumps(manifest, ensure_ascii=bool(safe_stdout), indent=2))
    return 0 if assets else 2

if __name__ == "__main__":
    raise SystemExit(main())
