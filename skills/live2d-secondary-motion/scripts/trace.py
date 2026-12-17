"""Measure one stimulus against a synchronized baseline in canvas coordinates."""
import argparse
import csv
import math
from collections import defaultdict


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--onset', type=float, default=0)
    p.add_argument('--epsilon', type=float, required=True)
    args = p.parse_args()
    if not math.isfinite(args.onset) or not 0 <= args.epsilon < math.inf:
        p.error('Use finite onset and nonnegative finite tolerance')
    series = defaultdict(list)
    with open(args.csv, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            t, x, y, bx, by = (float(row[k]) for k in ('time', 'x', 'y', 'base_x', 'base_y'))
            samples = series[row['point']]
            if not all(map(math.isfinite, (t, x, y, bx, by))) or (samples and t <= samples[-1][0]):
                p.error(f'Expected finite samples with increasing times: {row}')
            samples.append((t-args.onset, x-bx, y-by))
    if not series:
        p.error('Empty input')
    for name, samples in series.items():
        start, x0, y0 = samples[0]
        if start > 0 or samples[-1][0] <= 0:
            p.error(f'{name}: include baseline at or before onset and samples after onset')
        signal = [(t, math.hypot(x-x0, y-y0)) for t, x, y in samples if t >= 0]
        peak_time, peak = max(signal, key=lambda item: item[1])
        print(f'{name} peak={peak:.4f} final={signal[-1][1]:.4f}', end=' ')
        if peak <= args.epsilon:
            print('below tolerance')
            continue
        half = peak/2
        crossing = 'unresolved'
        if signal[0][1] < half:
            for (t0, a), (t1, b) in zip(signal, signal[1:]):
                if b >= half:
                    crossing = f'{t0+(t1-t0)*(half-a)/(b-a):.5f}s'
                    break
        last = max(i for i, (_, value) in enumerate(signal) if value > args.epsilon)
        settled = f'{signal[last+1][0]:.5f}s' if last+1 < len(signal) else 'not observed'
        print(f'half={crossing} peak_time={peak_time:.5f}s settled={settled}')


if __name__ == '__main__':
    main()
