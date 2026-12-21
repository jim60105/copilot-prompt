"""Measure one stimulus against a synchronized baseline in canvas coordinates."""
import argparse
import csv
import math
from collections import defaultdict
from itertools import groupby
from statistics import median


def _decay(signal, target, epsilon):
    """Estimate one damped mode from complete, alternating excursions."""
    def side(i):
        error = signal[i][1] - target
        return (error > epsilon) - (error < -epsilon)

    peaks = []
    for sign, indices in groupby(range(len(signal)), side):
        if not sign:
            continue
        first = last = peak = next(indices)
        if first == 0:
            continue  # The initial distance to equilibrium is not a response peak.
        trough = math.inf
        for last in indices:
            value = sign * signal[last][1]
            height = sign * signal[peak][1]
            if value > trough + epsilon:
                return None  # A second rise without an opposite excursion.
            if value > height:
                peak = last
            elif value < height - epsilon:
                trough = min(trough, value)
        amplitude = sign * (signal[peak][1] - target)
        if amplitude < 3 * epsilon or last == len(signal) - 1:
            continue
        if not first < peak < last:
            return None
        if peaks and (sign == peaks[-1][1] or amplitude >= peaks[-1][2]):
            return None
        peaks.append((signal[peak][0], sign, amplitude))

    if len(peaks) < 3:
        return None
    halves = [peaks[i][0] - peaks[i-1][0] for i in range(1, len(peaks))]
    if max(halves) > 1.5 * min(halves):
        return None
    periods, decrements = [], []
    for i in range(2, len(peaks)):
        t0, _, a = peaks[i-2]
        t1, _, b = peaks[i]
        if a - b <= epsilon:
            return None
        periods.append(t1 - t0)
        decrements.append(math.log(a / b))
    delta = median(decrements)
    return median(periods), delta / math.hypot(math.tau, delta)


def _signed(name, samples, args, parser):
    axis = 1 if args.axis == 'x' else 2
    epsilon, target = args.epsilon, args.equilibrium
    before = [row[axis] for row in samples if row[0] < 0]
    if not before:
        parser.error(f'{name}: signed analysis needs a baseline strictly before onset')
    baseline = median(before)
    if any(abs(v - baseline) > epsilon for v in before):
        parser.error(f'{name}: motion before onset exceeds epsilon; check timing and warm-up')
    signal = [(row[0], row[axis] - baseline) for row in samples if row[0] >= 0]
    peak = max(signal, key=lambda item: abs(item[1]))[1]
    lag = settled = overshoot = frequency = damping = 'unresolved'
    # Require a bracketed departure with a second sample on the same side.
    start = next((i for i in range(1, len(signal)-1)
                  if abs(signal[i-1][1]) <= epsilon < abs(signal[i][1])
                  and math.copysign(1, signal[i][1]) * signal[i+1][1] > epsilon), None)
    if start is not None:
        lag = f'{signal[start][0]:.5f}s'
        last = max((i for i, (_, v) in enumerate(signal) if abs(v - target) > epsilon),
                   default=-1)
        decay = _decay(signal[start-1:], target, epsilon)
        hold = max(0.2, decay[0]) if decay else 0.2
        if last >= 0 and last + 3 < len(signal) and signal[-1][0] - signal[last+1][0] >= hold:
            settled = f'{signal[last+1][0]:.5f}s'
        if abs(target) > epsilon:
            direction = math.copysign(1, target)
            top = max(range(start, len(signal)), key=lambda i: direction * signal[i][1])
            excess = direction * (signal[top][1] - target)
            if excess <= epsilon and settled != 'unresolved':
                overshoot = '0'
            elif top+1 < len(signal) and all(direction * (signal[i][1] - target) > epsilon
                                             for i in (top-1, top+1)):
                overshoot = f'{excess:.6g}'
        if decay:
            frequency = f'{1/decay[0]:.6g}'
            damping = f'{decay[1]:.6g}'
    print(f'{name} event={args.event} axis={args.axis} equilibrium={target:.6g} '
          f'peak={peak:.6g} final={signal[-1][1]:.6g} onset_lag={lag} '
          f'overshoot={overshoot} settled={settled} frequency_hz={frequency} damping_ratio={damping}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--onset', type=float, default=0)
    p.add_argument('--epsilon', type=float, required=True)
    signed = p.add_argument_group('signed response (supply all three)')
    signed.add_argument('--axis', choices=('x', 'y'))
    signed.add_argument('--event', choices=('step', 'release'),
                        help='start of a held step or end of a settled hold')
    signed.add_argument('--equilibrium', type=float,
                        help='signed change from the pre-onset paired offset to the settled offset')
    args = p.parse_args()
    if not math.isfinite(args.onset) or not 0 <= args.epsilon < math.inf:
        p.error('Use finite onset and nonnegative finite tolerance')
    options = (args.axis, args.event, args.equilibrium)
    if any(v is not None for v in options):
        if None in options:
            p.error('Supply --axis, --event and --equilibrium together')
        if not math.isfinite(args.equilibrium) or not args.epsilon:
            p.error('Signed analysis requires finite equilibrium and positive epsilon')
    series = defaultdict(list)
    with open(args.csv, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            try:
                t, x, y, bx, by = (float(row[k]) for k in ('time', 'x', 'y', 'base_x', 'base_y'))
                samples = series[row['point']]
            except (KeyError, TypeError, ValueError):
                p.error(f'Expected time,point,x,y,base_x,base_y: {row}')
            sample = (t-args.onset, x-bx, y-by)
            if not all(map(math.isfinite, sample)) or (samples and sample[0] <= samples[-1][0]):
                p.error(f'Expected finite samples with increasing times: {row}')
            samples.append(sample)
    if not series:
        p.error('Empty input')
    for name, samples in series.items():
        start, x0, y0 = samples[0]
        if start > 0 or samples[-1][0] <= 0:
            p.error(f'{name}: include baseline at or before onset and samples after onset')
        if args.axis:
            _signed(name, samples, args, p)
            continue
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
