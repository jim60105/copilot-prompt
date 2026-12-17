"""Scan streamed mesh snapshots for collapse or reversal relative to rest."""
import argparse
import json
import math


def areas(xy, triangles):
    for i, j, k in triangles:
        yield ((xy[j]-xy[i])*(xy[k+1]-xy[i+1]) - (xy[j+1]-xy[i+1])*(xy[k]-xy[i]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('jsonl')
    p.add_argument('--floor', type=float, default=0.1)
    args = p.parse_args()
    if not 0 <= args.floor <= 1:
        p.error('Expected a floor between zero and one')
    rest = {}
    worst = {}
    with open(args.jsonl, encoding='utf-8') as f:
        for line, text in enumerate(f, 1):
            frame = json.loads(text)
            mesh, pose, xy = frame['mesh'], frame['pose'], frame['xy']
            if len(xy) % 2 or not all(map(math.isfinite, xy)):
                p.error(f'Line {line}: invalid coordinates')
            if mesh not in rest:
                ids = frame.get('indices', [])
                if pose != 'rest' or not ids or len(ids) % 3 or any(
                        type(i) is not int or not 0 <= 2*i < len(xy) for i in ids):
                    p.error(f'Line {line}: expected rest with valid triangle indices')
                offsets = iter(2*i for i in ids)
                triangles = list(zip(offsets, offsets, offsets))
                base = list(areas(xy, triangles))
                for n, a in enumerate(base):
                    if not a or not math.isfinite(a):
                        p.error(f'{mesh}: invalid rest triangle {n}')
                rest[mesh] = len(xy), ids, triangles, base
                continue
            size, ids, triangles, base = rest[mesh]
            if len(xy) != size or frame.get('indices', ids) != ids:
                p.error(f'Line {line}: topology changed')
            for n, area in enumerate(areas(xy, triangles)):
                ratio = area/base[n]
                if not math.isfinite(ratio):
                    p.error(f'Line {line}: nonfinite area ratio')
                if mesh not in worst or ratio < worst[mesh][0]:
                    worst[mesh] = ratio, pose, n
    if not rest or rest.keys() != worst.keys():
        p.error('Need rest and at least one posed frame per mesh')
    failed = False
    for mesh, (ratio, pose, n) in worst.items():
        print(f'{mesh} minimum={ratio:.6g} pose={pose} triangle={n}')
        failed |= ratio <= 0 or ratio < args.floor
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
