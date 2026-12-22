"""Run with: python3 -m unittest discover -s scripts"""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import contrast_check as cc  # noqa: E402
import text_fit as tf  # noqa: E402


def run(script, *args):
    return subprocess.run([sys.executable, '-B', HERE / script, *map(str, args)],
                          capture_output=True, text=True)


class Contrast(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(cc.ratio(cc.luminance((1, 1, 1)), cc.luminance((0, 0, 0))), 21)

    def test_minimum_opacity_depends_on_blend_space(self):
        white = [[(1, 1, 1)]]
        args = (white, (1, 1, 1), (0, 0, 0))
        self.assertEqual(cc.minimum_alpha(*args, 'srgb', 4.5), 0.54)
        self.assertEqual(cc.minimum_alpha(*args, 'linear', 4.5), 0.82)

    def test_impossible_colours_report_none(self):
        self.assertIsNone(cc.minimum_alpha([[(1, 1, 1)]], (1, 1, 1), (1, 1, 1), 'srgb', 4.5))

    def test_gradient_fails_at_its_thin_end(self):
        self.assertEqual(run('contrast_check.py', '--alpha', '0.2:0.9').returncode, 1)
        self.assertEqual(run('contrast_check.py', '--alpha', '0.6:0.9').returncode, 0)

    def test_image_region_only(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Pillow missing')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bg.png'
            im = Image.new('RGB', (200, 100), 'white')
            im.paste((10, 10, 10), (0, 50, 200, 100))
            im.save(path)
            low = run('contrast_check.py', path, '--alpha', '0', '--region', '0,0.6,1,0.4')
            whole = run('contrast_check.py', path, '--alpha', '0', '--region', '0,0,1,1')
        self.assertEqual((low.returncode, whole.returncode), (0, 1), low.stdout + whole.stdout)

    def test_bad_region(self):
        self.assertEqual(run('contrast_check.py', '--region', '0.5,0,0.9,1').returncode, 2)


class TextFit(unittest.TestCase):
    def lines(self, text, width):
        return tf.wrap(text, width, tf.estimate)[0]

    def test_closing_punctuation_never_starts_a_line(self):
        self.assertEqual(self.lines('一二三四。', 4), ['一二三', '四。'])

    def test_opening_bracket_never_ends_a_line(self):
        self.assertEqual(self.lines('一二三「四五」', 4), ['一二三', '「四五」'])

    def test_doubled_marks_stay_together(self):
        self.assertEqual(self.lines('一二三……四', 4), ['一二', '三……四'])

    def test_latin_wraps_on_spaces(self):
        self.assertEqual(self.lines('alpha beta gamma', 5.5), ['alpha beta', 'gamma'])

    def test_pseudo_expands_short_labels_most(self):
        self.assertGreaterEqual(len(tf.pseudo('Save')), 11)
        self.assertIn('{b}', tf.pseudo('{b}Load{/b}'))

    def table(self, body, *args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 't.csv'
            path.write_text(body, encoding='utf-8')
            return run('text_fit.py', path, *args)

    def test_cli_reports_overflow_and_missing(self):
        r = self.table('key,en,de\nsave,Save,Speichern\nload,Load,\n', '--width', '4', '--lines', '1')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('OVERFLOW save [de]', r.stdout)
        self.assertIn('MISSING load [de]', r.stdout)

    def test_cli_pass_and_pseudo(self):
        body = 'key,en\nsave,Save\n'
        self.assertEqual(self.table(body, '--width', '4', '--lines', '1').returncode, 0)
        self.assertEqual(self.table(body, '--width', '4', '--lines', '1', '--pseudo', 'en').returncode, 1)

    def test_cli_unknown_column(self):
        self.assertEqual(self.table('key,en\na,b\n', '--width', '4', '--lines', '1',
                                    '--lang', 'fr').returncode, 2)


if __name__ == '__main__':
    unittest.main()
