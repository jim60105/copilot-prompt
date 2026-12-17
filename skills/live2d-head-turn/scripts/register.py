"""Fit translation and uniform scale, preserving the supplied head orientation."""
import argparse
import csv
import math
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('model', 'reference', 'points', 'overlay'):
        p.add_argument(name, type=Path)
    p.add_argument('--grid', type=int, default=40)
    args = p.parse_args()
    if args.grid <= 0 or args.overlay.exists():
        p.error('Use a positive grid size and a new output path')
    groups = {'fit': [], 'test': []}
    with args.points.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            role = row['role']
            coords = tuple(float(row[k]) for k in ('model_x', 'model_y', 'ref_x', 'ref_y'))
            if role not in groups or not all(map(math.isfinite, coords)):
                p.error(f'Invalid landmark: {row}')
            groups[role].append((row['name'], *coords))
    fit = groups['fit']
    if len(fit) < 2 or not groups['test']:
        p.error('Need two or more fit points and independent test points')
    mx, my, rx, ry = (mean(col) for col in list(zip(*fit))[1:])
    denom = sum((x-mx)**2 + (y-my)**2 for _, x, y, _, _ in fit)
    if not denom:
        p.error('Coincident model anchors')
    scale = sum((x-mx)*(u-rx) + (y-my)*(v-ry) for _, x, y, u, v in fit) / denom
    if scale <= 0:
        p.error('Check axis signs and landmark correspondences')
    dx, dy = rx-scale*mx, ry-scale*my
    print(f'scale={scale:.6f} tx={dx:.3f} ty={dy:.3f}')
    ref = Image.open(args.reference).convert('RGBA')
    model = Image.open(args.model).convert('RGBA')
    aligned = model.transform(ref.size, Image.Transform.AFFINE,
                              (1/scale, 0, -dx/scale, 0, 1/scale, -dy/scale),
                              Image.Resampling.BICUBIC)
    out = Image.blend(ref, Image.alpha_composite(ref, aligned), 0.5).convert('RGB')
    draw = ImageDraw.Draw(out, 'RGBA')
    for x in range(0, out.width, args.grid):
        draw.line((x, 0, x, out.height), (128, 128, 128, 120))
    for y in range(0, out.height, args.grid):
        draw.line((0, y, out.width, y), (128, 128, 128, 120))
    for role, points in groups.items():
        errors = []
        color = 'cyan' if role == 'fit' else 'yellow'
        for name, x, y, u, v in points:
            a, b = scale*x+dx, scale*y+dy
            errors.append((u-a)**2 + (v-b)**2)
            print(f'{role} {name} dx={u-a:.2f} dy={v-b:.2f}')
            draw.ellipse((a-3, b-3, a+3, b+3), outline=color)
            draw.line((a, b, u, v), color, 2)
            angle = math.atan2(v-b, u-a)
            for sign in (-1, 1):
                t = angle + sign*0.5
                length = min(7, math.sqrt(errors[-1])*0.5)
                draw.line((u, v, u-length*math.cos(t), v-length*math.sin(t)), color, 2)
            draw.text((u+4, v), name, fill=color, stroke_width=1, stroke_fill='black')
        print(f'{role} RMS={math.sqrt(mean(errors)):.3f} px')
    out.save(args.overlay, format='PNG')


if __name__ == '__main__':
    main()
