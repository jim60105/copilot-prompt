#!/usr/bin/env python3
"""Check dialogue text contrast over a translucent text box.

Composites a scrim over real backgrounds (or over pure white and pure black
when no image is given) and reports the worst WCAG contrast ratio.

Examples:
  contrast_check.py --text '#ffffff' --scrim '#000000' --alpha 0.6
  contrast_check.py bg/*.png --region 0.2,0.72,0.6,0.22 --alpha 0.3:0.8
  contrast_check.py bg/*.png --alpha 0.7 --blend linear   # Unity linear colour space

Images need Pillow. Exit status is 1 when any case misses the target.
"""
import argparse
import sys


def parse_hex(value):
    v = value.lstrip('#')
    if len(v) == 3:
        v = ''.join(c * 2 for c in v)
    try:
        if len(v) != 6:
            raise ValueError
        return tuple(int(v[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except ValueError:
        raise argparse.ArgumentTypeError(f'not a #rgb or #rrggbb colour: {value}')


def parse_alpha(value):
    """One opacity, or TOP:BOTTOM for a vertical gradient across the region."""
    try:
        parts = [float(p) for p in value.split(':')]
    except ValueError:
        parts = []
    if len(parts) not in (1, 2) or not all(0 <= p <= 1 for p in parts):
        raise argparse.ArgumentTypeError('alpha must be A or TOP:BOTTOM, each 0..1')
    return parts[0], parts[-1]


def parse_region(value):
    try:
        x, y, w, h = (float(p) for p in value.split(','))
    except ValueError:
        raise argparse.ArgumentTypeError('region must be x,y,w,h as fractions')
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > 1.0001 or y + h > 1.0001:
        raise argparse.ArgumentTypeError('region must lie inside 0..1')
    return x, y, w, h


def to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def blended_luminance(bg, scrim, alpha, blend):
    if blend == 'linear':
        return alpha * luminance(scrim) + (1 - alpha) * luminance(bg)
    return luminance(tuple(alpha * s + (1 - alpha) * b for s, b in zip(scrim, bg)))


def evaluate(rows, text, scrim, alpha, blend, target):
    """rows: list of rows of RGB tuples. Returns (worst, 1st percentile, share failing)."""
    text_l = luminance(text)
    top, bottom = alpha
    ratios = []
    for i, row in enumerate(rows):
        a = top + (bottom - top) * (i / (len(rows) - 1) if len(rows) > 1 else 0)
        ratios += [ratio(text_l, blended_luminance(p, scrim, a, blend)) for p in row]
    ratios.sort()
    failing = sum(r < target for r in ratios) / len(ratios)
    return ratios[0], ratios[int(len(ratios) * 0.01)], failing


def minimum_alpha(rows, text, scrim, blend, target):
    """Smallest uniform opacity that passes from there up to fully opaque."""
    lowest = None
    for step in range(100, -1, -1):
        a = step / 100
        if evaluate(rows, text, scrim, (a, a), blend, target)[0] < target:
            break
        lowest = a
    return lowest


def load_rows(path, region, width):
    try:
        from PIL import Image
    except ImportError:
        sys.exit('Pillow is required to read images: python3 -m pip install pillow')
    with Image.open(path) as im:
        im = im.convert('RGB')
        x, y, w, h = region
        box = (round(x * im.width), round(y * im.height),
               round((x + w) * im.width), round((y + h) * im.height))
        im = im.crop(box)
        if not im.width or not im.height:
            sys.exit(f'{path}: region is empty at this resolution')
        if im.width > width:
            # Average only a little: heavy downscaling would hide bright noise.
            im = im.resize((width, max(1, round(im.height * width / im.width))), Image.BOX)
        return [[tuple(c / 255 for c in im.getpixel((px, py))) for px in range(im.width)]
                for py in range(im.height)]


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('images', nargs='*', help='background images; omit for the white/black bound')
    p.add_argument('--text', type=parse_hex, default='#ffffff')
    p.add_argument('--scrim', type=parse_hex, default='#000000')
    p.add_argument('--alpha', type=parse_alpha, default='0.6',
                   help='scrim opacity A, or TOP:BOTTOM across the region')
    p.add_argument('--region', type=parse_region, default='0.2,0.72,0.6,0.22',
                   help='text area x,y,w,h as fractions of the image')
    p.add_argument('--blend', choices=('srgb', 'linear'), default='srgb',
                   help='space the engine blends in; Unity linear projects use linear')
    p.add_argument('--target', type=float, default=4.5)
    p.add_argument('--sample-width', type=int, default=320)
    args = p.parse_args()

    if args.images:
        cases = [(path, load_rows(path, args.region, args.sample_width)) for path in args.images]
    else:
        # Two rows so a gradient is measured at both ends.
        cases = [(name, [[c], [c]]) for name, c in
                 (('any-white', (1, 1, 1)), ('any-black', (0, 0, 0)))]

    failed = False
    for name, rows in cases:
        worst, p1, failing = evaluate(rows, args.text, args.scrim, args.alpha,
                                      args.blend, args.target)
        need = minimum_alpha(rows, args.text, args.scrim, args.blend, args.target)
        ok = worst >= args.target
        failed |= not ok
        need_text = 'none (change colours)' if need is None else f'{need:.2f}'
        print(f'{"PASS" if ok else "FAIL"} {name} worst={worst:.2f} p1={p1:.2f} '
              f'failing={failing:.1%} min_alpha={need_text}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
