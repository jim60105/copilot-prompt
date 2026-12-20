#!/usr/bin/env python3
"""Confine one full-canvas painted or generated outfit pass to approved pixels."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('edit', type=Path, help='white where replacement is permitted')
    parser.add_argument('output', type=Path, help='new directory')
    parser.add_argument('--protect', type=Path, help='white forces parent pixels')
    parser.add_argument('--barrier', type=Path, help='white blocks restoration flood')
    parser.add_argument('--restore', nargs=2, type=int, action='append', metavar=('X', 'Y'))
    parser.add_argument('--seed', type=int, help='actual generator seed, if applicable')
    args = parser.parse_args()
    if bool(args.restore) != bool(args.barrier):
        parser.error('provide --barrier and --restore together')

    parent = Image.open(args.parent).convert('RGBA')
    candidate = Image.open(args.candidate).convert('RGBA')
    if parent.size != candidate.size:
        parser.error('parent and candidate must share the same canvas')
    width, height = parent.size

    def mask(path):
        image = Image.open(path)
        if image.size != parent.size or image.mode not in ('1', 'L'):
            parser.error(f'{path}: expected a registered grayscale mask')
        pixels = np.asarray(image.convert('L'))
        if np.any((pixels != 0) & (pixels != 255)):
            parser.error(f'{path}: provide a binary mask, separate from the generation feather')
        return pixels == 255

    edit = mask(args.edit)
    allowed = edit.copy()
    if args.protect:
        allowed &= ~mask(args.protect)
    if args.restore:
        reachable = allowed & ~mask(args.barrier)
        starts = np.zeros_like(reachable)
        for x, y in args.restore:
            if not (0 <= x < width and 0 <= y < height and reachable[y, x]):
                parser.error(f'restore point {(x, y)} is outside the reachable region')
            starts[y, x] = True
        restored = ndi.binary_propagation(starts, mask=reachable)
        allowed &= ~restored

    before, after = np.asarray(parent), np.asarray(candidate)
    changed = np.any(before != after, axis=2)
    retained = int(np.count_nonzero(changed & allowed))
    if not retained:
        parser.error('no retained change; check mask polarity, candidate and barrier gaps')
    result = before.copy()
    result[allowed] = after[allowed]
    inputs = {}
    for key in ('parent', 'candidate', 'edit', 'protect', 'barrier'):
        path = getattr(args, key)
        if path:
            with path.open('rb') as stream:
                inputs[key] = dict(file=path.name, sha256=hashlib.file_digest(stream, 'sha256').hexdigest())
    report = dict(canvas=parent.size, inputs=inputs, seed=args.seed, restore=args.restore or [],
                  changed_outside_edit=int(np.count_nonzero(changed & ~edit)),
                  discarded_changes=int(changed.sum()) - retained, retained_changes=retained)
    args.output.mkdir()
    Image.fromarray(allowed.astype(np.uint8) * 255).save(args.output / 'effective-mask.png')
    if args.restore:
        Image.fromarray(restored.astype(np.uint8) * 255).save(args.output / 'restored.png')
    Image.fromarray(result).save(args.output / 'locked.png')
    (args.output / 'pass.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
