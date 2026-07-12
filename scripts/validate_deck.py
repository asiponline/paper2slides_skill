#!/usr/bin/env python3
"""validate_deck.py — Swiss-minimal Beamer deck linter (stdlib only).

Checks the structural / color-discipline rules from
references/academic-deck-rubric.md that can be verified automatically.

Usage:
    python scripts/validate_deck.py deck.tex
Exit code: 0 = no FAIL, 1 = at least one FAIL.
"""
import re
import sys
import os

ACCENT = "mInsAccent"
FAIL, WARN, OK = "FAIL", "WARN", "OK"


def main(path: str) -> int:
    if not os.path.isfile(path):
        print(f"[{FAIL}] file not found: {path}")
        return 1

    with open(path, encoding="utf-8", errors="ignore") as fh:
        tex = fh.read()

    # strip comments (lines starting with %, and trailing % ...)
    lines = []
    for ln in tex.splitlines():
        lines.append(re.sub(r"(?<!\\)%.*$", "", ln))
    clean = "\n".join(lines)

    fails, warns, oks = [], [], []

    # 1) theme loaded
    if re.search(r"\\usetheme\{MinSwiss\}", clean) or re.search(
        r"\\usepackage\{beamerthemeMinSwiss\}", clean
    ):
        oks.append("uses MinSwiss theme")
    else:
        fails.append("theme not loaded: add \\usetheme{MinSwiss}")

    # 2) frame count
    opens = len(re.findall(r"\\begin\{frame", clean))
    closes = len(re.findall(r"\\end\{frame", clean))
    if opens != closes:
        fails.append(f"frame env mismatch: {opens} begin / {closes} end")
    if not (16 <= opens <= 34):
        warns.append(f"frame count {opens} outside 16-34 (typical 22-30)")
    else:
        oks.append(f"frame count {opens} in range")

    # 3) title page present
    if re.search(r"\\maketitle", clean) or re.search(r"\\titlepage", clean):
        oks.append("title page present")
    else:
        warns.append("no \\maketitle / \\titlepage found")

    # 4) accent discipline
    accent_hits = len(re.findall(ACCENT, clean))
    alert_hits = len(re.findall(r"\\alert\{", clean))
    total_accent = accent_hits + alert_hits
    if total_accent == 0:
        warns.append("no accent used at all (title page should carry accent)")
    elif total_accent > 45:
        warns.append(
            f"accent used {total_accent}x — likely over-applied; keep it rare"
        )
    else:
        oks.append(f"accent usage moderate ({total_accent}x)")

    # 5) forbidden inline hex colors (agent must not invent colors)
    hex_colors = re.findall(r"\\color\{#[0-9A-Fa-f]{3,6}\}", clean)
    hex_colors += re.findall(r"#[0-9A-Fa-f]{6}", clean)
    if hex_colors:
        fails.append(
            f"found {len(hex_colors)} inline hex color(s); use tokens only"
        )

    # 6) no off-topic decoration packages (heuristic)
    for bad in ("\\usepackage{beamerthemeWarsaw}", "\\usepackage{beamerthemeMadrid}"):
        if bad in clean:
            warns.append(f"non-minimal theme fragment present: {bad}")

    # ---- report ----
    print(f"== validate_deck: {os.path.basename(path)} ==")
    for o in oks:
        print(f"  [{OK}] {o}")
    for w in warns:
        print(f"  [{WARN}] {w}")
    for f in fails:
        print(f"  [{FAIL}] {f}")

    if fails:
        print(f"RESULT: {FAIL} ({len(fails)} issue(s))")
        return 1
    if warns:
        print(f"RESULT: {WARN} (passed, {len(warns)} suggestion(s))")
        return 0
    print(f"RESULT: {OK}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python scripts/validate_deck.py deck.tex")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
