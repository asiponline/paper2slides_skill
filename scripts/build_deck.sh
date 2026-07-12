#!/usr/bin/env bash
# build_deck.sh — compile a Swiss-minimal Beamer deck to PDF.
# (PowerPoint export is intentionally removed; the deliverable is the PDF.)
# Usage:
#   bash scripts/build_deck.sh deck.tex
set -euo pipefail

TEX="${1:-deck.tex}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
THEME_DIR="$SKILL_DIR/assets/theme"
[ -f "$TEX" ] || { echo "ERROR: $TEX not found"; exit 1; }
OUT="${TEX%.tex}"
OUT_DIR="$(cd "$(dirname "$TEX")" && pwd)"
PDF="$OUT.pdf"

tex_path_sep() {
  case "$(uname -s 2>/dev/null || echo unknown)" in
    MINGW*|MSYS*|CYGWIN*) printf ';' ;;
    *) printf ':' ;;
  esac
}

tex_theme_dir() {
  case "$(uname -s 2>/dev/null || echo unknown)" in
    MINGW*|MSYS*|CYGWIN*)
      if command -v cygpath >/dev/null 2>&1; then
        cygpath -m "$THEME_DIR"
      else
        printf '%s\n' "$THEME_DIR"
      fi
      ;;
    *) printf '%s\n' "$THEME_DIR" ;;
  esac
}

echo ">> Compiling $TEX with xelatex (via latexmk) ..."
cp -f "$THEME_DIR"/*.sty "$OUT_DIR"/
sep="$(tex_path_sep)"
theme_path="$(tex_theme_dir)"
TEXINPUTS="$theme_path//$sep.$sep${TEXINPUTS:-}$sep" \
  latexmk -xelatex -interaction=nonstopmode -halt-on-error "$TEX"
echo ">> Built: $PDF"
