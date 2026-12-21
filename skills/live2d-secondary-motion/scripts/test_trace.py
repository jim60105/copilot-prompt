"""Synthetic paired traces, exercised through the CLI to avoid stdlib trace imports."""
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TraceTest(unittest.TestCase):
    def trace(self, values, *options, rate=60, onset=1):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'paired.csv'
            with path.open('w') as f:
                f.write('time,point,x,y,base_x,base_y\n')
                for i, value in enumerate(values, -3):
                    # A moving reference and nonzero held offset on each axis.
                    f.write(f'{onset+i/rate},tip,{i+6+value},{7-i-value},{i},{-i}\n')
            return subprocess.run(
                [sys.executable, '-B', Path(__file__).with_name('trace.py'), path,
                 '--onset', str(onset), '--epsilon', '0.02', *options],
                capture_output=True, text=True)

    def response(self, values, target=4, event='step', axis='x', rate=60):
        result = self.trace([0, 0, 0, *values], '--axis', axis, '--event', event,
                            '--equilibrium', str(target), rate=rate)
        self.assertEqual(result.returncode, 0, result.stderr)
        return dict(field.split('=') for field in result.stdout.split()[1:])

    def test_delayed_damped_step_and_release(self):
        # 2 Hz damped frequency, exponential envelope exp(-2t), first peak at 0.25 s.
        w = 4 * math.pi
        for rate, event, axis, target in [(60, 'step', 'x', 4), (120, 'release', 'y', -4)]:
            times = (max(0, i/rate - 0.1) for i in range(4*rate))
            signal = [4*(1 - math.exp(-2*t)*(math.cos(w*t) + 2/w*math.sin(w*t))) for t in times]
            report = self.response(signal, target, event, axis, rate)
            self.assertAlmostEqual(float(report['frequency_hz']), 2)
            self.assertAlmostEqual(float(report['damping_ratio']), 2/math.hypot(w, 2), places=5)
            self.assertAlmostEqual(float(report['overshoot']), 4*math.exp(-0.5), places=5)
            self.assertAlmostEqual(float(report['peak']), target*(1+math.exp(-0.5)), places=5)
            self.assertAlmostEqual(float(report['onset_lag'][:-1]), 0.1 + 1/rate, places=5)
            last = max(i for i, v in enumerate(signal) if abs(v-4) > 0.02)
            self.assertAlmostEqual(float(report['settled'][:-1]), (last+1)/rate, places=5)

    def test_isolated_noise_before_true_onset_and_short_tail(self):
        values = [0, .03, 0, 1, 2, 4]
        for a in (1, -.8, .6):
            values.extend([4+a/2, 4+a, 4+a/2, 4])
        report = self.response(values)
        self.assertEqual(report['onset_lag'], '0.05000s')
        self.assertEqual(report['overshoot'], '1')
        self.assertEqual(report['settled'], 'unresolved')
        self.assertAlmostEqual(float(report['frequency_hz']), 7.5)
        self.assertGreater(float(report['damping_ratio']), 0)

    def test_monotonic_negative_step(self):
        report = self.response([0, -1, -2, -3] + [-4]*20, -4)
        self.assertEqual(report['settled'], '0.06667s')
        self.assertEqual(report['overshoot'], '0')
        self.assertEqual(report['frequency_hz'], 'unresolved')
        self.assertEqual(report['damping_ratio'], 'unresolved')

    def test_unreliable_excursions(self):
        for amplitudes in ([1, -0.8], [1, 0.8, 0.6], [1, -1.2, 1.4], [0.05, -0.04, 0.03]):
            values = [0, 2, 4]
            for a in amplitudes:
                values.extend([4+a/2, 4+a, 4+a/2, 4])
            report = self.response(values + [4]*30)
            self.assertEqual(report['frequency_hz'], 'unresolved')
            self.assertEqual(report['damping_ratio'], 'unresolved')

    def test_missing_onset_or_tail(self):
        for values in ([2, 3] + [4]*20, [0, 2, 5, 4], [0, 0.01]*20):
            report = self.response(values)
            self.assertEqual(report['settled'], 'unresolved')
            self.assertEqual(report['overshoot'], 'unresolved')

    def test_isolated_spikes(self):
        report = self.response([0, 2, 4, 5, 4, 3.2, 4, 4.6] + [4]*20)
        self.assertEqual(report['overshoot'], 'unresolved')
        self.assertEqual(report['frequency_hz'], 'unresolved')
        self.assertEqual(report['damping_ratio'], 'unresolved')

    def test_early_motion(self):
        result = self.trace([0, 0, 1, 2, 3], '--axis', 'x', '--event', 'step', '--equilibrium', '4')
        self.assertEqual(result.returncode, 2)
        self.assertIn('motion before onset', result.stderr)

    def test_legacy_magnitude(self):
        result = self.trace([0, 0, 0, 0, -3, 0], rate=20, onset=-1)
        self.assertEqual(result.stdout, 'tip peak=4.2426 final=0.0000 half=0.02500s '
                         'peak_time=0.05000s settled=0.10000s\n')


if __name__ == '__main__':
    unittest.main()
