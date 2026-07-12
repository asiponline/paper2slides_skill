#!/usr/bin/env python3
"""make_diagrams.py — compile standalone TikZ *.diag.tex into PDF figures.

The agent writes each drawn figure as a standalone TikZ document named
`<name>.diag.tex` that does \\input{common} (shared Swiss tokens + blocks).
This script copies `assets/diagrams/common.tex` next to them and runs
xelatex on each, producing `<name>.diag.pdf` ready for \\includegraphics.

Usage:
  python scripts/make_diagrams.py --dir path/to/figures
"""
from __future__ import annotations
import argparse, shutil, subprocess, sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
COMMON_SRC = SKILL_DIR / "assets" / "diagrams" / "common.tex"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path,
                    help="directory containing *.diag.tex")
    ap.add_argument("--xelatex", default="xelatex")
    args = ap.parse_args()
    d = args.dir.resolve()
    if not d.is_dir():
        print(f"ERROR: {d} is not a directory"); return 1
    if not COMMON_SRC.exists():
        print(f"ERROR: common.tex not found at {COMMON_SRC}"); return 1
    shutil.copy2(COMMON_SRC, d / "common.tex")

    diag = sorted(d.glob("*.diag.tex"))
    if not diag:
        print("WARN: no *.diag.tex found in", d); return 0
    for f in diag:
        out = f.with_suffix(".pdf")
        print(f">> xelatex {f.name} -> {out.name}")
        r = subprocess.run(
            [args.xelatex, "-interaction=nonstopmode", "-halt-on-error", f.name],
            cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if r.returncode != 0:
            log = f.with_suffix(".log")
            print(f"   FAIL: {f.name} (see {log})")
            return 1
        print(f"   OK: {out.name}")
    print(f">> Built {len(diag)} diagram PDF(s) in {d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
