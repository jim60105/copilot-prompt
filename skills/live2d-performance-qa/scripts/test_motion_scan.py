"""Run with python3 -B test_motion_scan.py from the scripts directory."""
from pathlib import Path
import tempfile
import unittest

from PIL import Image

import motion_scan


class MotionScanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.paths = [self.root/f'f{i}.png' for i in range(8, 15)]

    def test_single_frame_at_edge(self):
        for i, path in enumerate(self.paths):
            image = Image.new('RGB', (512, 512))
            if i == 3:
                image.paste('white', (508, 508, 512, 512))
            image.save(path)
        paths = motion_scan.sequence(self.root)
        report = motion_scan.analyze(paths, 20, 1)
        self.assertEqual(report['spikes'], [3, 4])
        self.assertLess(report['changes'][2]['mean'], .05)
        self.assertEqual(report['changes'][2]['time'], 1.15)
        self.assertEqual(report['selected'], [3])
        sheet = motion_scan.strip(paths, report)
        self.assertEqual(report['changes'][2]['crop'], [320, 320, 512, 512])
        self.assertEqual(sheet.getpixel((3*192-1, 211)), (255, 255, 255))

    def test_steady_motion_elsewhere_does_not_hide_a_jump(self):
        for i, path in enumerate(self.paths):
            image = Image.new('RGB', (1024, 1024))
            image.paste((24*i,)*3, (0, 0, 32, 32))
            if i == 3:
                image.paste((16,)*3, (320, 32, 352, 64))
            image.save(path)
        report = motion_scan.analyze(self.paths, 30)
        self.assertEqual(report['spikes'], [3, 4])
        self.assertEqual(report['changes'][2]['tile_box'], [320, 32, 352, 64])

    def test_no_false_spikes_from_invisible_rgb(self):
        for i, path in enumerate(self.paths):
            Image.new('RGBA', (40, 40), (255 if i == 1 else 0, 0, 0, 0)).save(path)
        report = motion_scan.analyze(self.paths, 30)
        self.assertEqual(report['spikes'], [])
        self.assertEqual(max(row['mean'] for row in report['changes']), 0)

    def test_reject_skipped_duplicate_and_resized_frames(self):
        for path in self.paths:
            Image.new('L', (32, 32)).save(path)
        self.paths[1].rename(self.root/'f08.png')
        with self.assertRaisesRegex(ValueError, 'consecutive'):
            motion_scan.sequence(self.root)
        (self.root/'f08.png').unlink()
        with self.assertRaisesRegex(ValueError, 'consecutive'):
            motion_scan.sequence(self.root)
        Image.new('L', (32, 31)).save(self.paths[1])
        with self.assertRaisesRegex(ValueError, 'size changed'):
            motion_scan.analyze(self.paths, 60)


if __name__ == '__main__':
    unittest.main()
