#!/usr/bin/env python3
"""Extract one registered Live2D crop from a matte or an aligned repaint."""
import argparse
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageColor
from scipy import ndimage as ndi


def color_band(text):
    try:
        h0, h1, s0, s1, v0, v1 = map(int, text.split(','))
        if 0 <= h0 <= 360 and 0 <= h1 <= 360 and 0 <= s0 <= s1 <= 100 and 0 <= v0 <= v1 <= 100:
            return h0, h1, s0, s1, v0, v1
    except ValueError:
        pass
    raise argparse.ArgumentTypeError('expected H0,H1,S0,S1,V0,V1 in degrees and percent')


def select(image, before, allowed, args):
    rgb = image.convert('RGB')
    delta = np.abs(np.asarray(rgb, dtype=np.int16) - np.asarray(before.convert('RGB')))
    changed = (delta.max(axis=2) > args.diff) & allowed
    core = changed
    if args.hsv:
        h, s, v = np.asarray(rgb.convert('HSV'), dtype=np.float32).transpose(2, 0, 1)
        h = h * (360 / 255)
        s, v = s * (100 / 255), v * (100 / 255)
        core = np.zeros_like(changed)
        for low, high, s0, s1, v0, v1 in args.hsv:
            hue = (h >= low) & (h <= high) if low <= high else (h >= low) | (h <= high)
            core |= hue & (s >= s0) & (s <= s1) & (v >= v0) & (v <= v1)
        core &= changed
    if args.min_area > 1:
        labels, _ = ndi.label(core)
        core &= np.bincount(labels.ravel())[labels] >= args.min_area
    if args.outline:
        core = ndi.binary_dilation(core, mask=changed, iterations=args.outline)
    if args.hole:
        holes = ndi.binary_fill_holes(core) & ~core
        labels, _ = ndi.label(holes)
        core |= holes & (np.bincount(labels.ravel())[labels] <= args.hole) & allowed
    return core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('mask', type=Path, help='grayscale coverage, white inside')
    parser.add_argument('name')
    parser.add_argument('output', type=Path, help='new directory')
    parser.add_argument('--before', type=Path, help='enable difference selection on aligned opaque images')
    parser.add_argument('--diff', type=int, default=0)
    parser.add_argument('--hsv', type=color_band, action='append', metavar='H0,H1,S0,S1,V0,V1')
    parser.add_argument('--min-area', type=int, default=1)
    parser.add_argument('--outline', type=int, default=0)
    parser.add_argument('--hole', type=int, default=0)
    parser.add_argument('--background', help='remove a known flat RGB matte, for example #ffffff')
    parser.add_argument('--pad', type=int, default=2)
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', args.name):
        parser.error('use a letter followed by letters, digits or underscores')
    if min(args.pad, args.hole, args.outline) < 0 or args.min_area < 1 or not 0 <= args.diff < 255:
        parser.error('invalid pixel count or difference threshold')
    if not args.before and (args.hsv or args.diff or args.outline or args.hole or args.min_area != 1):
        parser.error('selection options require --before')
    image = Image.open(args.image).convert('RGBA')
    mask = Image.open(args.mask)
    if mask.mode not in ('1', 'L') or mask.size != image.size:
        parser.error('supply a same-size grayscale mask without an alpha channel')
    coverage = np.array(mask.convert('L'))
    opaque = image.getchannel('A').getextrema() == (255, 255)
    if args.before:
        before = Image.open(args.before).convert('RGBA')
        if before.size != image.size or not opaque or before.getchannel('A').getextrema() != (255, 255):
            parser.error('difference selection requires aligned opaque images of the same size')
        keep = select(image, before, coverage > 0, args)
        coverage[~keep] = 0
    if args.background and not opaque:
        parser.error('do not unmix an already transparent image')
    rgba = np.array(image)
    rgba[..., 3] = (rgba[..., 3].astype(np.uint16) * coverage + 127) // 255
    box = Image.fromarray(rgba[..., 3]).getbbox()
    if not box:
        parser.error('empty selection; inspect alignment, mask polarity and color limits')
    left, top, right, bottom = box
    x, y = max(0, left - args.pad), max(0, top - args.pad)
    crop = rgba[y:bottom + args.pad, x:right + args.pad]
    if args.background:
        bg = np.asarray(ImageColor.getcolor(args.background, 'RGB'), dtype=np.float32)
        alpha = crop[..., 3]
        solid = alpha >= 32
        if not solid.any():
            parser.error('no reliable interior color; supply a painted edge')
        rgb = crop[..., :3]
        a = alpha[solid, None] / 255.0
        rgb[solid] = np.clip(np.rint(bg + (rgb[solid] - bg) / a), 0, 255)
        faint = (alpha > 0) & ~solid
        if faint.any():
            nearest = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
            rgb[faint] = rgb[tuple(nearest[:, faint])]
    # Never carry pixels from the underlying illustration in transparent gutters.
    crop[crop[..., 3] == 0] = 0
    layer = dict(id=args.name, file=args.name + '.png', x=x, y=y, density=1)
    args.output.mkdir()
    Image.fromarray(crop).save(args.output / layer['file'])
    Image.fromarray(rgba[..., 3]).save(args.output / 'selection-mask.png')
    manifest = dict(canvas=image.size, layers=[layer])
    (args.output / 'layers.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
