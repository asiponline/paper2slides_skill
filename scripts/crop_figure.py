#!/usr/bin/env python3
"""crop_figure.py — precisely crop a sub-region of a raster figure.

Two modes:

A) Region mode (user's ① "precise in-text chart crop"):
   Lift a SPECIFIC sub-panel out of an in-paper figure using NORMALIZED
   coordinates (0..1) so the crop reproduces at any source resolution.

   python scripts/crop_figure.py --in technical-details.png --out sub-cpm.png \
       --region 0.30,0.10,0.70,0.55          # x0,y0,x1,y1 (top-left origin)
       [--margin 0.02]                          # grow each side by 2% of the crop box
       [--tight]                                 # shave anti-aliased white fringe
       [--pad-px 4]                             # add N px symmetric padding after crop

B) Autocrop mode (content-aware, no vision needed):
   Detect the tight bounding box of non-background pixels (white or transparent)
   and crop to it. Ideal for lifting a clean in-paper figure or trimming page
   margins off a plot/diagram.

   python scripts/crop_figure.py --in scenario.png --out scenario.png \
       --autocrop [--margin 0.01] [--tight] [--largest] [--bg 245]

Precision features:
  * Coarse→fine edge refinement: finds the content box at stride-4, then walks
    each edge inward at 1px resolution (not loose stride-2 bounding).
  * --tight removes anti-aliased near-white halos: shrinks any edge that is
    >=98.5% background, so the crop sits flush on real ink, no white fringe.
  * --largest keeps only the largest 4-connected non-bg component (ignores
    stray specks / isolated ticks that would otherwise expand the box).
  * --bg / --alpha tune background detection (near-white threshold, alpha cutoff).
  * Reports the exact pixel box, the normalized box, and the output size.
"""
from __future__ import annotations

import argparse
import sys
from collections import deque
from pathlib import Path

from PIL import Image


def is_background(px, bg_thresh=245, alpha_thresh=8) -> bool:
    """True if a pixel is page background (near-white or transparent)."""
    if len(px) == 4 and px[3] < alpha_thresh:
        return True
    if len(px) >= 3 and px[0] > bg_thresh and px[1] > bg_thresh and px[2] > bg_thresh:
        return True
    return False


def _make_mask(im_rgba, bg_thresh, alpha_thresh):
    W, H = im_rgba.size
    px = im_rgba.load()
    mask = bytearray(W * H)
    for y in range(H):
        row = y * W
        for x in range(W):
            mask[row + x] = 0 if is_background(px[x, y], bg_thresh, alpha_thresh) else 1
    return mask, W, H


def _largest_component_box(mask, W, H, min_frac=0.005):
    """Bounding box of the largest 4-connected non-bg blob.

    Downsamples the mask (max dim <= 700) so the BFS stays fast, then maps the
    result back to full resolution.
    """
    scale = max(1, (max(W, H) + 699) // 700)
    sw, sh = (W + scale - 1) // scale, (H + scale - 1) // scale
    smask = bytearray(sw * sh)
    for sy in range(sh):
        for sx in range(sw):
            f = False
            for yy in range(sy * scale, min(H, (sy + 1) * scale)):
                base = yy * W
                for xx in range(sx * scale, min(W, (sx + 1) * scale)):
                    if mask[base + xx]:
                        f = True
                        break
                if f:
                    break
            smask[sy * sw + sx] = 1 if f else 0
    seen = bytearray(sw * sh)
    best = None
    best_area = 0
    for start in range(sw * sh):
        if smask[start] and not seen[start]:
            stack = deque([start])
            seen[start] = 1
            comp = []
            while stack:
                p = stack.pop()
                comp.append(p)
                cx, cy = p % sw, p // sw
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < sw and 0 <= ny < sh:
                        np_ = ny * sw + nx
                        if smask[np_] and not seen[np_]:
                            seen[np_] = 1
                            stack.append(np_)
            if len(comp) > best_area:
                best_area = len(comp)
                best = comp
    if best is None:
        return None
    min_x = min(p % sw for p in best) * scale
    max_x = (max(p % sw for p in best) + 1) * scale - 1
    min_y = min(p // sw for p in best) * scale
    max_y = (max(p // sw for p in best) + 1) * scale - 1
    if (max_x - min_x + 1) * (max_y - min_y + 1) < min_frac * W * H:
        return None
    return (min_x, min_y, max_x, max_y)


def _coarse_box(im_rgba, bg_thresh, alpha_thresh, stride=4):
    W, H = im_rgba.size
    px = im_rgba.load()
    min_x, min_y, max_x, max_y = W, H, 0, 0
    found = False
    for y in range(0, H, stride):
        for x in range(0, W, stride):
            if not is_background(px[x, y], bg_thresh, alpha_thresh):
                found = True
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
    if not found:
        return None
    return (min_x, min_y, max_x, max_y)


def _refine_edge(im_rgba, box, bg_thresh, alpha_thresh):
    """Walk each of the 4 edges inward at 1px resolution until ink is hit."""
    px = im_rgba.load()
    min_x, min_y, max_x, max_y = box

    while min_x < max_x:
        x = min_x
        bg = True
        for y in range(min_y, max_y + 1):
            if not is_background(px[x, y], bg_thresh, alpha_thresh):
                bg = False
                break
        if bg:
            min_x += 1
        else:
            break
    while max_x > min_x:
        x = max_x
        bg = True
        for y in range(min_y, max_y + 1):
            if not is_background(px[x, y], bg_thresh, alpha_thresh):
                bg = False
                break
        if bg:
            max_x -= 1
        else:
            break
    while min_y < max_y:
        y = min_y
        bg = True
        for x in range(min_x, max_x + 1):
            if not is_background(px[x, y], bg_thresh, alpha_thresh):
                bg = False
                break
        if bg:
            min_y += 1
        else:
            break
    while max_y > min_y:
        y = max_y
        bg = True
        for x in range(min_x, max_x + 1):
            if not is_background(px[x, y], bg_thresh, alpha_thresh):
                bg = False
                break
        if bg:
            max_y -= 1
        else:
            break
    return (min_x, min_y, max_x, max_y)


def _tighten(im_rgba, box, bg_thresh, alpha_thresh, fringe=0.985):
    """Shrink edges while the outer line is >= fringe fraction background.

    Removes anti-aliased white halos left by sub-pixel rendering.
    """
    px = im_rgba.load()
    min_x, min_y, max_x, max_y = box

    def col_bg(x, y0, y1):
        n = y1 - y0 + 1
        if n <= 0:
            return True
        c = sum(1 for y in range(y0, y1 + 1)
                if is_background(px[x, y], bg_thresh, alpha_thresh))
        return c / n >= fringe

    def row_bg(y, x0, x1):
        n = x1 - x0 + 1
        if n <= 0:
            return True
        c = sum(1 for x in range(x0, x1 + 1)
                if is_background(px[x, y], bg_thresh, alpha_thresh))
        return c / n >= fringe

    while min_x < max_x and col_bg(min_x, min_y, max_y):
        min_x += 1
    while max_x > min_x and col_bg(max_x, min_y, max_y):
        max_x -= 1
    while min_y < max_y and row_bg(min_y, min_x, max_x):
        min_y += 1
    while max_y > min_y and row_bg(max_y, min_x, max_x):
        max_y -= 1
    return (min_x, min_y, max_x, max_y)


def autocrop(im, margin, bg_thresh, alpha_thresh, tight, largest):
    im_rgba = im.convert("RGBA")
    W, H = im_rgba.size
    if largest:
        mask, _, _ = _make_mask(im_rgba, bg_thresh, alpha_thresh)
        box = _largest_component_box(mask, W, H)
        if box is None:
            print("WARN: --largest found no significant component; "
                  "falling back to full-content box")
            box = _coarse_box(im_rgba, bg_thresh, alpha_thresh)
        else:
            box = (max(0, box[0]), max(0, box[1]),
                   min(W - 1, box[2]), min(H - 1, box[3]))
    else:
        box = _coarse_box(im_rgba, bg_thresh, alpha_thresh)
    if box is None:
        print("WARN: no non-background content found; returning full image")
        return (0, 0, W - 1, H - 1)
    box = _refine_edge(im_rgba, box, bg_thresh, alpha_thresh)
    if tight:
        box = _tighten(im_rgba, box, bg_thresh, alpha_thresh)
    bw = box[2] - box[0] + 1
    bh = box[3] - box[1] + 1
    mx = int(margin * bw)
    my = int(margin * bh)
    return (max(0, box[0] - mx), max(0, box[1] - my),
            min(W - 1, box[2] + mx), min(H - 1, box[3] + my))


def apply_margin(box, im, margin):
    if not margin:
        return box
    W, H = im.size
    bw = box[2] - box[0] + 1
    bh = box[3] - box[1] + 1
    mx = int(margin * bw)
    my = int(margin * bh)
    return (max(0, box[0] - mx), max(0, box[1] - my),
            min(W - 1, box[2] + mx), min(H - 1, box[3] + my))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True, type=Path)
    ap.add_argument("--out", dest="outp", required=True, type=Path)
    ap.add_argument("--region", default=None,
                    help="x0,y0,x1,y1 normalized 0..1 (top-left origin)")
    ap.add_argument("--margin", type=float, default=0.0,
                    help="grow each side by this fraction of the crop box (e.g. 0.02)")
    ap.add_argument("--tight", action="store_true",
                    help="shave anti-aliased near-white fringe from edges")
    ap.add_argument("--pad-px", type=int, default=0,
                    help="add N px symmetric padding after crop (clamped to image)")
    ap.add_argument("--largest", action="store_true",
                    help="autocrop: keep only the largest connected component")
    ap.add_argument("--bg", type=int, default=245,
                    help="background white threshold (0-255); pixels above are bg")
    ap.add_argument("--alpha", type=int, default=8,
                    help="treated as transparent if alpha < this")
    ap.add_argument("--autocrop", action="store_true",
                    help="crop to content bounding box (ignores --region)")
    args = ap.parse_args()

    if not args.inp.exists():
        print(f"ERROR: {args.inp} not found")
        return 1

    im = Image.open(args.inp)

    if args.autocrop:
        box = autocrop(im, args.margin, args.bg, args.alpha, args.tight, args.largest)
    else:
        if not args.region:
            print("ERROR: provide --region x0,y0,x1,y1 or --autocrop")
            return 1
        try:
            x0, y0, x1, y1 = [float(v) for v in args.region.split(",")]
        except Exception:  # noqa: BLE001
            print("ERROR: --region must be x0,y0,x1,y1")
            return 1
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
            print("ERROR: region must satisfy 0<=x0<x1<=1 and 0<=y0<y1<=1")
            return 1
        W, H = im.size
        box = (max(0, int(x0 * W)), max(0, int(y0 * H)),
               min(W - 1, int(x1 * W)), min(H - 1, int(y1 * H)))
        if args.tight:
            im_rgba = im.convert("RGBA")
            box = _tighten(im_rgba, box, args.bg, args.alpha)
        box = apply_margin(box, im, args.margin)

    if args.pad_px:
        W, H = im.size
        box = (max(0, box[0] - args.pad_px), max(0, box[1] - args.pad_px),
               min(W - 1, box[2] + args.pad_px), min(H - 1, box[3] + args.pad_px))

    out = im.crop(box)
    out.save(args.outp)
    W, H = im.size
    n_x0, n_y0, n_x1, n_y1 = (box[0] / W, box[1] / H,
                                 (box[2] + 1) / W, (box[3] + 1) / H)
    print(f">> Cropped {args.inp.name} pixel_box={box} size={out.size[0]}x{out.size[1]} "
          f"norm=({n_x0:.4f},{n_y0:.4f},{n_x1:.4f},{n_y1:.4f}) -> {args.outp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
