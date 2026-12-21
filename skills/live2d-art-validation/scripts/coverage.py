#!/usr/bin/env python3
"""Check rear paint under a removable or translating foreground on the logical canvas."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import minimum_filter

from registered import composite, read_manifest


class Group:
    """Composite only the group's bounding rectangle, retaining its registration."""

    def __init__(self, layers):
        self.x = min(part.x for part in layers.values())
        self.y = min(part.y for part in layers.values())
        right = max(part.x + part.native_size[0] // part.density for part in layers.values())
        bottom = max(part.y + part.native_size[1] // part.density for part in layers.values())
        size = right - self.x, bottom - self.y
        # Averaging each layer first can invent coverage where holes coincide.
        scale = math.lcm(*(part.density for part in layers.values()))
        if size[0] * size[1] * scale**2 > Image.MAX_IMAGE_PIXELS:
            raise ValueError('group at common native density is too large; use registered local crops')
        self.image = composite((size[0]*scale, size[1]*scale), layers, scale, (self.x, self.y))
        if scale > 1:
            self.image = self.image.resize(size, Image.Resampling.BOX)

    def crop(self, box, shift=(0, 0)):
        return self.image.crop(translated(box, (self.x + shift[0], self.y + shift[1])))


def required_region(args, size, front):
    if args.mask:
        with Image.open(args.mask, formats=['PNG']) as mask:
            if mask.size != size or mask.mode not in ('1', 'L', 'RGBA', 'LA'):
                raise ValueError('expected a logical-canvas grayscale or alpha mask')
            values = mask.getchannel('A') if 'A' in mask.mode else mask.convert('L')
    else:
        values = front.image.getchannel('A')
    bounds = values.getbbox()
    if not bounds:
        raise ValueError('empty expected region')
    required = np.asarray(values.crop(bounds)) >= args.alpha
    if args.erode:
        if min(required.shape) <= 2 * args.erode:
            raise ValueError('erosion removes the entire expected region')
        required = minimum_filter(required, size=2 * args.erode + 1, mode='constant')
    if not required.any():
        raise ValueError('empty expected region after threshold or erosion')
    if not args.mask:
        bounds = translated(bounds, (-front.x, -front.y))
    return bounds, required


def measure(alpha, threshold, bounds):
    count = int(np.count_nonzero(alpha < threshold))
    if not count:
        return dict(missing_pixels=0, worst_xy=None, worst_alpha=None)
    y, x = divmod(int(alpha.argmin()), alpha.shape[1])
    return dict(missing_pixels=count, worst_xy=(bounds[0] + x, bounds[1] + y),
                worst_alpha=int(alpha[y, x]))


def translated(box, shift):
    dx, dy = shift
    return box[0] - dx, box[1] - dy, box[2] - dx, box[3] - dy


def shifted_score(base, front, bounds, shift, score):
    """Clip without wrapping and reuse the same score buffer across translations."""
    x, y, right, bottom = translated(bounds, shift)
    left, top = max(0, x), max(0, y)
    right, bottom = min(front.shape[1], right), min(front.shape[0], bottom)
    score[:] = base
    if right > left and bottom > top:
        target = score[top - y:bottom - y, left - x:right - x]
        np.maximum(target, front[top:bottom, left:right], out=target)


def preview(path, rear, front, expected, poses, center, threshold):
    """Draw each pose in the same local frame, including one-pixel failures at 1:1."""
    side = 256
    left, top = (n - side // 2 for n in center)
    box = left, top, left + side, top + side
    columns = min(4, len(poses))
    rows = (len(poses) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * side, rows * (side + 24)), 'white')
    draw = ImageDraw.Draw(sheet)
    background = rear.crop(box)
    missing = np.asarray(expected.crop(box)) & (np.asarray(background.getchannel('A')) < threshold)
    for i, pose in enumerate(poses):
        shift = pose['shift']
        tile = Image.new('RGBA', background.size, '#37636b')
        tile.alpha_composite(background)
        gaps = missing
        if shift is not None:
            moved = front.crop(box, shift)
            tile.alpha_composite(moved)
            gaps = missing & (np.asarray(moved.getchannel('A')) < threshold)
        tile.paste('#ff007f', (0, 0, side, side), Image.fromarray(gaps))
        x, y = (i % columns) * side, (i // columns) * (side + 24)
        label = 'Rear alone' if shift is None else f'Shift {tuple(shift)}'
        draw.text((x + 4, y + 4), f"{label}: {pose['missing_pixels']} missing", fill='black')
        sheet.paste(tile, (x, y + 24))
    sheet.save(path)
    return box


def coverage_registered(size, back, moving, args):
    front = Group(moving) if moving else None
    bounds, required = required_region(args, size, front)
    rear = Group(back)
    # Restrict work to the expected region, never to the rear crop.
    base = np.array(rear.crop(bounds).getchannel('A'))
    base[~required] = 255
    poses = [dict(shift=None, **measure(base, args.alpha, bounds))]
    # Every shifted gap is a subset of the rear-only gaps.
    worst = np.full_like(base, 255) if args.shifts_only else base
    if args.shift:
        alpha = np.asarray(front.image.getchannel('A'))
        local = translated(bounds, (front.x, front.y))
        score = np.empty_like(base)
        for shift in args.shift:
            shifted_score(base, alpha, local, shift, score)
            if args.shifts_only:
                np.minimum(worst, score, out=worst)
            poses.append(dict(shift=shift, **measure(score, args.alpha, bounds)))

    report = dict(canvas=size, rear=list(back), front=list(moving), mask=str(args.mask) if args.mask else None,
                  alpha=args.alpha, erode=args.erode, shifts_only=args.shifts_only, poses=poses,
                  expected_pixels=int(np.count_nonzero(required)), **measure(worst, args.alpha, bounds))
    args.output.mkdir()
    mask = Image.new('1', size)
    mask.paste(Image.fromarray(worst < args.alpha), bounds)
    mask.save(args.output / 'gaps.png')
    mask.paste(Image.fromarray(required), bounds)
    center = report['worst_xy'] or ((bounds[0] + bounds[2]) // 2, (bounds[1] + bounds[3]) // 2)
    report['preview_box'] = preview(args.output / 'preview.png', rear, front, mask, poses, center, args.alpha)
    (args.output / 'metrics.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path, help='new directory')
    parser.add_argument('--rear', nargs='+', required=True, metavar='ID')
    parser.add_argument('--front', nargs='+', metavar='ID')
    parser.add_argument('--mask', type=Path, help='override the required foreground silhouette')
    parser.add_argument('--include-hidden', action='store_true', help='allow explicitly selected hidden IDs')
    parser.add_argument('--alpha', type=int, default=128, help='minimum mask and group alpha (1..255)')
    parser.add_argument('--erode', type=int, default=0, help='inset in logical pixels (square kernel)')
    parser.add_argument('--shift', nargs=2, action='append', type=int, metavar=('DX', 'DY'),
                        help='translate the foreground in logical pixels; repeat for each pose')
    parser.add_argument('--shifts-only', action='store_true', help='exclude removal from the verdict and union')
    args = parser.parse_args()
    if not args.front and (not args.mask or args.shift):
        parser.error('--front is required unless checking a stationary --mask')
    if args.shifts_only and not args.shift:
        parser.error('--shifts-only requires at least one --shift')
    if args.erode < 0 or not 1 <= args.alpha <= 255:
        parser.error('erode must be nonnegative and alpha in 1..255')
    try:
        size, layers = read_manifest(args.manifest, args.rear + (args.front or []), args.include_hidden)
        back = {name: part for name, part in layers.items() if name in args.rear}
        moving = {name: part for name, part in layers.items() if name not in back}
        report = coverage_registered(size, back, moving, args)
        print(json.dumps(report, indent=2))
        return int(report['missing_pixels'] > 0)
    except (ValueError, OSError, KeyError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
