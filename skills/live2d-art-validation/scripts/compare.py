#!/usr/bin/env python3
"""Compare registered RGBA artwork or a back-to-front layer manifest."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree


def recompose(path, size, scale):
    manifest = json.loads(path.read_text())
    width, height = manifest['canvas']
    if (width * scale, height * scale) != size:
        raise ValueError('manifest canvas at requested scale must match the reference')
    canvas = Image.new('RGBA', size)
    root = path.parent.resolve()
    ids = set()
    for layer in manifest['layers']:
        name = layer['id']
        if not name or name in ids:
            raise ValueError(f'empty or duplicate layer ID: {name}')
        ids.add(name)
        file = Path(layer['file'])
        if file.is_absolute() or not (root / file).resolve().is_relative_to(root):
            raise ValueError(f'layer path outside manifest directory: {file}')
        x, y, density = layer['x'], layer['y'], layer['density']
        if any(type(n) is not int for n in (x, y, density)) or min(x, y) < 0 or density < 1:
            raise ValueError(f'invalid origin or density: {name}')
        with Image.open(root / file) as source:
            w, h = source.size
            if w % density or h % density or x + w // density > width or y + h // density > height:
                raise ValueError(f'fractional crop or outside canvas: {name}')
            part = source.convert('RGBA')
        if scale != density:
            part = part.resize((w // density * scale, h // density * scale), Image.Resampling.BOX)
        canvas.alpha_composite(part, (x * scale, y * scale))
    if not ids:
        raise ValueError('empty layer list')
    return canvas


def edge(mask):
    return mask & ~binary_erosion(mask)


def contours(reference, candidate, threshold, output):
    a = np.asarray(reference.getchannel('A')) >= threshold
    b = np.asarray(candidate.getchannel('A')) >= threshold
    union = int(np.count_nonzero(a | b))
    if not union:
        raise ValueError('both silhouettes empty at this alpha threshold')
    iou = np.count_nonzero(a & b) / union
    ea, eb = edge(a), edge(b)
    overlay = np.zeros((*a.shape, 3), dtype=np.uint8)
    overlay[ea] = (0, 255, 255)
    overlay[eb] = (255, 0, 255)
    overlay[ea & eb] = 255
    Image.fromarray(overlay).save(output / 'edges.png')
    result = dict(iou=iou, threshold=threshold)
    if not ea.any() or not eb.any():
        return result
    points = np.argwhere(ea), np.argwhere(eb)
    for label, src, dst in (('reference_to_candidate', *points),
                            ('candidate_to_reference', *reversed(points))):
        distance = cKDTree(dst).query(src)[0]
        worst = int(distance.argmax())
        result[label] = dict(p95=float(np.percentile(distance, 95)), maximum=float(distance[worst]),
                             xy=src[worst, ::-1].tolist())
    return result


def compare(args):
    reference = Image.open(args.reference).convert('RGBA')
    size = reference.size
    if args.candidate.suffix.lower() == '.json':
        candidate = recompose(args.candidate, size, args.scale)
    else:
        if args.scale != 1:
            raise ValueError('--scale applies only to layer manifests')
        candidate = Image.open(args.candidate).convert('RGBA')
    if args.under:
        candidate = Image.alpha_composite(Image.open(args.under).convert('RGBA'), candidate)
    if candidate.size != size:
        raise ValueError('different canvas sizes; align the inputs first')

    failures = []
    report = dict(size=size, failures=failures)
    args.output.mkdir()
    candidate.save(args.output / 'candidate.png')
    if args.protect:
        mask = Image.open(args.protect)
        if mask.size != size or mask.mode not in ('L', '1'):
            raise ValueError('expected a same-size grayscale protection mask')
        protected = np.asarray(mask.convert('L')) >= 128
        if not protected.any():
            raise ValueError('empty protection mask')
        changed = np.any(np.asarray(reference) != np.asarray(candidate), axis=2) & protected
        report['protected_changes'] = int(np.count_nonzero(changed))
        Image.fromarray(changed).save(args.output / 'protected-changes.png')
        if report['protected_changes']:
            failures.append('protected pixels changed')

    # Premultiply before subtraction so invisible RGB does not count as visible error.
    difference = ImageChops.difference(reference.convert('RGBa'), candidate.convert('RGBa'))
    delta = np.asarray(difference).max(axis=2)
    Image.fromarray(delta).save(args.output / 'delta.png')
    worst = np.unravel_index(delta.argmax(), delta.shape)
    report.update(max_delta=int(delta[worst]), worst_xy=list(map(int, reversed(worst))),
                  mean_delta=float(delta.mean()), changed_pixels=int(np.count_nonzero(delta)))
    if args.max_delta is not None and report['max_delta'] > args.max_delta:
        failures.append('pixel delta above limit')
    if not args.pixels_only:
        shape = contours(reference, candidate, args.alpha, args.output)
        report['silhouette'] = shape
        if 'reference_to_candidate' not in shape:
            failures.append('one silhouette is empty')
        elif args.max_edge is not None and max(shape[k]['maximum'] for k in
                ('reference_to_candidate', 'candidate_to_reference')) > args.max_edge:
            failures.append('boundary distance above limit')
        if args.min_iou is not None and shape['iou'] < args.min_iou:
            failures.append('silhouette IoU below limit')
    summary = json.dumps(report, indent=2)
    (args.output / 'metrics.json').write_text(summary + '\n')
    print(summary)
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('candidate', type=Path, help='registered image or layers.json')
    parser.add_argument('output', type=Path, help='new directory')
    parser.add_argument('--scale', type=int, default=1, help='reference pixels per logical canvas pixel')
    parser.add_argument('--under', type=Path, help='composite candidate over this image')
    parser.add_argument('--protect', type=Path, help='white requires exact RGBA equality')
    parser.add_argument('--alpha', type=int, default=128)
    parser.add_argument('--pixels-only', action='store_true')
    parser.add_argument('--min-iou', type=float)
    parser.add_argument('--max-edge', type=float, help='maximum boundary error in reference pixels')
    parser.add_argument('--max-delta', type=int, help='maximum premultiplied per-channel change')
    args = parser.parse_args()
    if args.scale < 1 or not 1 <= args.alpha <= 255:
        parser.error('scale must be positive and alpha in 1..255')
    if args.max_delta is not None and not 0 <= args.max_delta <= 255:
        parser.error('max-delta must be in 0..255')
    if args.min_iou is not None and not 0 <= args.min_iou <= 1:
        parser.error('min-iou must be in 0..1')
    if args.max_edge is not None and (not math.isfinite(args.max_edge) or args.max_edge < 0):
        parser.error('max-edge must be finite and nonnegative')
    if args.pixels_only and (args.min_iou is not None or args.max_edge is not None):
        parser.error('silhouette limits require silhouette measurements')
    try:
        return compare(args)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
