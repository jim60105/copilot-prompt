"""Small registered renders exercising the standalone comparison tools."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


class LayerChecks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.layers = []

    def add(self, name, size, x=0, y=0, density=1, color='white', **fields):
        path = self.root / f'{name}.png'
        Image.new('RGBA', (size[0] * density, size[1] * density), color).save(path)
        self.layers.append(dict(id=name, file=path.name, x=x, y=y, density=density, **fields))
        return path

    def check(self, tool, *args, status=0, native=False):
        manifest = dict(canvas=[24, 12], layers=self.layers)
        if native:
            entries = []
            for entry in self.layers:
                with Image.open(self.root / entry['file']) as part:
                    w, h = part.size
                d = entry['density']
                entries.append(dict(id=entry['id'], image=dict(path=entry['file'], width=w, height=h),
                                    visible=entry.get('visible', True), opacity=entry.get('opacity', 1),
                                    rect=dict(left=entry['x'], top=entry['y'], width=w // d, height=h // d)))
            manifest = dict(canvas=dict(width=24, height=12), layers=entries)
        path = self.root / 'layers.json'
        path.write_text(json.dumps(manifest))
        out = self.root / tool
        command = [sys.executable, '-B', Path(__file__).with_name(tool + '.py')]
        if tool == 'compare':
            command.append(self.root / 'reference.png')
        result = subprocess.run([*command, path, out, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        if status == 2:
            return result.stderr
        return json.loads((out / 'metrics.json').read_text())

    def test_negative_translation_and_union_outside_rear(self):
        self.add('rear', (2, 3), x=1, y=4)
        self.add('front', (4, 3), y=4, density=3)
        report = self.check('coverage', '--front', 'front', '--rear', 'rear', '--shifts-only',
                            '--shift', '-1', '0', '--shift', '1', '0', status=1, native=True)
        self.assertEqual([p['missing_pixels'] for p in report['poses']], [6, 3, 3])
        self.assertEqual(report['poses'][1]['worst_xy'], [3, 4])
        self.assertEqual(report['missing_pixels'], 6)
        with Image.open(self.root / 'coverage/gaps.png') as gaps:
            self.assertEqual(gaps.size, (24, 12))
            self.assertEqual(gaps.getbbox(), (0, 4, 4, 7))
            self.assertFalse(gaps.getpixel((1, 4)))

    def test_direct_mask_eroded_over_translucent_group(self):
        self.add('left', (3, 1), x=1, y=3, opacity=0.5)
        self.add('right', (2, 1), x=2, y=3, opacity=0.5)
        mask = Image.new('L', (24, 12))
        mask.paste(255, (0, 2, 5, 5))
        path = self.root / 'mask.png'
        mask.save(path)
        report = self.check('coverage', '--rear', 'left', 'right', '--mask', path,
                            '--erode', '1', '--alpha', '190', status=1)
        self.assertEqual(report['expected_pixels'], 3)
        self.assertEqual(report['missing_pixels'], 1)
        self.assertEqual(report['worst_xy'], [1, 3])
        self.assertEqual(report['worst_alpha'], 128)

    def test_coincident_subpixel_holes_survive_compositing(self):
        self.add('front', (1, 1), x=3)
        for name in ('a', 'b'):
            path = self.add(name, (1, 1), x=3, density=3)
            image = Image.new('RGBA', (3, 3))
            image.paste('white', (0, 0, 2, 2))
            image.save(path)
        report = self.check('coverage', '--front', 'front', '--rear', 'a', 'b', status=1)
        self.assertEqual(report['worst_xy'], [3, 0])
        self.assertEqual(report['worst_alpha'], 113)

    def test_stationary_front_can_hide_missing_rear(self):
        self.add('rear', (2, 1), x=1, y=3)
        self.add('front', (4, 1), y=3)
        report = self.check('coverage', '--rear', 'rear', '--front', 'front',
                            '--shift', '0', '0', '--shifts-only')
        self.assertEqual(report['missing_pixels'], 0)
        self.assertEqual(report['poses'][0]['missing_pixels'], 2)

    def test_native_rejects_inconsistent_vertical_density(self):
        self.add('other', (3, 2))
        path = self.add('mask', (3, 2), density=2)
        Image.new('RGBA', (6, 5)).save(path)
        error = self.check('coverage', '--front', 'mask', '--rear', 'other', status=2, native=True)
        self.assertIn('both axes', error)

    def test_recompose_skips_hidden_and_preserves_scaled_origin(self):
        self.add('paint', (3, 2), x=4, y=1, density=3, opacity=0.5)
        self.add('unused', (24, 12), visible=False)
        ref = Image.new('RGBA', (48, 24))
        ref.paste((255, 255, 255, 128), (8, 2, 14, 6))
        ref.save(self.root / 'reference.png')
        report = self.check('compare', '--scale', '2', '--max-delta', '0', native=True)
        self.assertEqual(report['changed_pixels'], 0)


if __name__ == '__main__':
    unittest.main()
