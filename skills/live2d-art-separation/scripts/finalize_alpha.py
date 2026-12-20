#!/usr/bin/env python3
"""Make the base and outfit cut-outs share one alpha outside outfit regions,
and remove faint detached matte specks from both. Semi-transparent edge
colours are un-mixed from the white generation background (no white halo).

The outfit alpha is taken from its own matte only where the white-background
working images differ (garments, accessories, repaint passes), dilated by
--grow px; everywhere else it is the base alpha, so base and outfit layers
agree pixel for pixel outside the outfit. Specks: alpha below --faint that
lies more than --reach px from the solid figure (alpha >= 128) is zeroed.

Usage:
  finalize_alpha.py base-white.png outfit-white.png base-cut.png outfit-cut.png \
      base-out.png outfit-out.png [--pad-top 160] [--grow 6] [--faint 64] [--reach 4]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def clean(alpha, faint, reach):
    solid = alpha >= 128
    near = ndi.binary_dilation(solid, iterations=reach)
    lab, n = ndi.label(alpha > 0)
    keep = np.zeros(n + 1, bool)
    keep[np.unique(lab[solid])] = True
    detached = (alpha > 0) & ~keep[lab]
    far_faint = (alpha > 0) & (alpha < faint) & ~near
    drop = detached | far_faint
    out = alpha.copy()
    out[drop] = 0
    return out, int(drop.sum())


def unmix_white(rgba):
    """Remove the white background blended into semi-transparent edge pixels:
    C = a*F + (1-a)*255  =>  F = (C - (1-a)*255) / a."""
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    c = rgba[..., :3].astype(np.float32)
    edge = (a > 0) & (a < 1)
    f = np.where(edge, (c - (1 - a) * 255.0) / np.maximum(a, 1e-3), c)
    out = rgba.copy()
    out[..., :3] = np.clip(np.round(f), 0, 255).astype(np.uint8)
    return out


def tighten(rgba, lo, hi):
    """Narrow the soft matte ring: alpha below lo drops to 0 (removes faint
    shadow/halo), lo..hi is stretched to 0..255. Interior (255) is unchanged."""
    a = rgba[..., 3].astype(np.float32)
    t = np.clip((a - lo) / float(hi - lo), 0, 1) * 255.0
    out = rgba.copy()
    out[..., 3] = np.where(a >= 255, 255, np.round(t)).astype(np.uint8)
    return out


def main():
    ap = argparse.ArgumentParser()
    for n in ("base_white", "outfit_white", "base_cut", "outfit_cut", "base_out", "outfit_out"):
        ap.add_argument(n)
    ap.add_argument("--pad-top", type=int, default=160)
    ap.add_argument("--grow", type=int, default=6)
    ap.add_argument("--faint", type=int, default=64)
    ap.add_argument("--reach", type=int, default=4)
    ap.add_argument("--lo", type=int, default=80)
    ap.add_argument("--hi", type=int, default=230)
    a = ap.parse_args()

    outputs = Path(a.base_out), Path(a.outfit_out)
    if outputs[0].resolve() == outputs[1].resolve() or any(p.exists() or p.is_symlink() for p in outputs):
        ap.error("choose two distinct unused output paths")
    if a.pad_top < 0 or min(a.grow, a.reach) < 1 or not 0 <= a.lo < a.hi <= 255:
        ap.error("require nonnegative padding, positive grow/reach and 0 <= lo < hi <= 255")
    w0 = np.asarray(Image.open(a.base_white).convert("RGB")).astype(np.int16)
    w1 = np.asarray(Image.open(a.outfit_white).convert("RGB")).astype(np.int16)
    if w0.shape != w1.shape:
        ap.error("white plates must share one canvas")
    region = ndi.binary_dilation(np.abs(w0 - w1).max(2) > 2, iterations=a.grow)
    b = np.asarray(Image.open(a.base_cut).convert("RGBA")).copy()
    o = np.asarray(Image.open(a.outfit_cut).convert("RGBA")).copy()
    if b.shape != o.shape or b.shape[1] != region.shape[1] or a.pad_top + region.shape[0] > b.shape[0]:
        ap.error("align both cutouts with the white plates and check --pad-top")
    reg = np.zeros(b.shape[:2], bool)
    reg[a.pad_top:a.pad_top + region.shape[0]] = region

    ba, nb = clean(b[..., 3], a.faint, a.reach)
    oa = np.where(reg, o[..., 3], ba)
    oa_clean, no = clean(oa, a.faint, a.reach)
    oa = np.where(reg, oa_clean, ba)
    b[..., 3] = ba
    o[..., 3] = oa
    # outside the outfit region the colour must match the base too
    o[~reg, :3] = b[~reg, :3]
    b = tighten(unmix_white(b), a.lo, a.hi)
    o = tighten(unmix_white(o), a.lo, a.hi)
    Image.fromarray(b, "RGBA").save(a.base_out)
    Image.fromarray(o, "RGBA").save(a.outfit_out)
    diff = (np.abs(b.astype(int) - o.astype(int)).max(2) > 0) & ~reg
    print(json.dumps({"outfit_region_px": int(reg.sum()), "base_specks_removed": nb,
                      "outfit_specks_removed": no, "diff_outside_region_px": int(diff.sum())}))


if __name__ == "__main__":
    main()
