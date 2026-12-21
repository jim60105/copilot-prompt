"""Synthetic vector masters for the SVG source audit."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import audit_svg


SHAPE = '<circle r="4" cx="8"/>'
GROUP = f'<g id="Arm">{SHAPE}</g>'


class SVGChecks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'master.svg'

    def check(self, content, *, viewport='', size='width="40" height="30"', error=None):
        self.path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" '
                             f'xmlns:xlink="http://www.w3.org/1999/xlink" '
                             f'{size} {viewport}>{content}</svg>', encoding='utf-8')
        report = audit_svg.audit(self.path)
        if error:
            self.assertRegex('\n'.join(report['errors']), error)
        else:
            self.assertEqual(report['errors'], [])
        return report

    def test_viewport_and_anonymous_wrapper(self):
        art = f'<g fill="red" transform="translate(10 0) scale(-1,1)">{GROUP}</g>'
        first = self.check(art, viewport='viewBox="-10 -12 80 60"')
        self.assertEqual((first['width'], first['height']), (40, 30))
        self.assertEqual(first['warnings'], [])
        self.assertEqual(list(first['groups']), ['Arm'])
        for other in (self.check(art), self.check(art.replace('10 0', '12 0'), viewport='viewBox="-10 -12 80 60"'),
                      self.check(art.replace('red', 'tan'), viewport='viewBox="-10 -12 80 60"')):
            self.assertNotEqual(first['groups'], other['groups'])

    def test_transitive_paint_and_stylesheets(self):
        art = ('''<defs><style>.ink { fill: url( '#paint' ); }</style>
                  <linearGradient id="paint" href="#base"/>
                  <linearGradient id="base"><stop stop-color="blue"/></linearGradient>
                  <path id="p" class="ink" d="M0 0h8v2z"/>
                  <g id="drawing"><use xlink:href="#p"/></g></defs>
                  <g id="One"><use x="2" href="#drawing"/></g>
                  <g id="Two">
                    <use href="#drawing" x="2"/>
                  </g>''')
        report = self.check(art)
        self.assertEqual(report['warnings'], [])
        one = report['groups']['One']
        self.assertEqual(one, report['groups']['Two'])
        for before, after in [('h8', 'h5'), ('blue', 'red'), ('fill:', 'stroke:')]:
            self.assertNotEqual(one, self.check(art.replace(before, after))['groups']['One'])
        self.assertEqual(one, self.check(f'<defs><path id="extra" d="M0 0H1"/></defs>{art}')['groups']['One'])

    def test_references_and_empty_groups(self):
        self.check(GROUP + GROUP, error='duplicate id')
        self.check(GROUP + '<g/>', error='export id')
        self.check('<g id="Empty"><title>none</title></g>', error='empty g')
        self.check('<g id="A"><use/></g>', error='missing href')
        self.check('<g id="A"><use href="#A"/></g>', error='circular reference')
        self.check('<g id="A" mask="url(#missing)"/>', error='missing reference #missing')
        self.check('<style>.ink {fill:url(#missing)}</style>' + GROUP, error='missing reference')
        self.check('<defs><clipPath id="clip"/></defs>' + GROUP, error='empty clipPath')
        report = self.check('<defs><g id="spare">' + SHAPE + '</g></defs>'
                            '<g id="Art"><g id="empty"/>' + SHAPE + '</g>')
        self.assertIn('unused definition #spare', report['warnings'])
        self.assertTrue(any('#empty' in w for w in report['warnings']))

    def test_stylesheet_id_selector_vs_color(self):
        groups = f'<g id="abc">{SHAPE}</g><g id="def">{SHAPE}</g>'
        same = self.check('<style>g { fill: #abc; }</style>' + groups)['groups']
        self.assertEqual(same['abc'], same['def'])
        for selector in ('#abc', 'g[id="abc"]', 'g:nth-child(2)', 'g + g'):
            different = self.check('<style>' + selector + ' { fill: #abc; }</style>' + groups)['groups']
            self.assertNotEqual(different['abc'], different['def'])

    def test_local_clip_and_nonzero_strokes(self):
        report = self.check('''<defs><clipPath id="clip"><use href="#shape"/></clipPath>
                            <rect id="shape" width="10" height="3"/></defs>
                            <g id="Ink" clip-path="url(#clip)" stroke="red" fill="none">
                              <line y2="10"/><polyline points="0 0, 8 0"/>
                              <path d="M 0 0 1 2z m.5-.5l1e-3-2 A5 5 0 0110 0"/>
                              <path d="M0 0 Q5 4 0 0"/>
                            </g>''')
        self.assertEqual(report['warnings'], [])
        report = self.check('<g id="Dot"><line stroke="red" stroke-linecap="round"/></g>')
        self.assertIn('zero-length', report['warnings'][0])

    def test_bad_geometry(self):
        for data in ['', 'M5 2Z', 'L0 0', 'M 0 0 L', 'M0 0 C0 0 2 1',
                     'M0 0 VNaN', 'M0 0 A5 5 0 2 0 2 3', 'M0 0L1,,2', 'M0 0H1e999']:
            with self.subTest(data=data):
                self.check(f'<g id="Bad"><path d="{data}"/></g>', error='Bad')
        for element in ['circle r="0"', 'ellipse rx="-1" ry="5"', 'rect width="10"',
                        'polygon points="0 0 5 1 3"', 'line x1="NaN"']:
            with self.subTest(element=element):
                self.check(f'<g id="Bad"><{element}/></g>', error='Bad')

    def test_bad_registration(self):
        self.check(GROUP, size='width="0" height="10"', error='width')
        self.check(GROUP, viewport='viewBox="1 2 0 2"', error='viewBox')
        for transform in ['rotate(90 0)', 'scale(0)', 'matrix(1 1 1 1 1 1)',
                          'translate(1 2) junk', 'skewX(1e400)']:
            with self.subTest(transform=transform):
                self.check(GROUP, viewport=f'transform="{transform}"', error='svg')

    def test_external_content(self):
        for element in ['<image href="data:image/png;base64,x"/>', '<feImage href="#Arm"/>',
                        '<g><use xlink:href="local.svg#x"/></g>', '<script/>',
                        '<style>@import "bad.css";</style>',
                        '<style>.a {stroke:URL("https://example.org/a.svg")}</style>',
                        '<style>.a {fill:url(data:image/png;base64,x)}</style>',
                        '<style>.a {fill:image-set("x.png" 1x)}</style>',
                        '<style>.a {fill:u\\72l(other.svg)}</style>',
                        '<g style="fill: url(../other.svg#ink)"/>']:
            with self.subTest(element=element):
                self.check(GROUP + element, error='unsupported|external|URL')

    def test_cli_directory_and_malformed_file(self):
        self.check(GROUP)
        nested = self.path.parent / 'sub'
        nested.mkdir()
        bad = nested / 'bad.svg'
        bad.write_text('<svg>')
        result = subprocess.run([sys.executable, audit_svg.__file__, self.path.parent],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        reports = json.loads(result.stdout)
        self.assertTrue(reports[str(bad)]['errors'])
        self.assertIn('Arm', reports[str(self.path)]['groups'])


if __name__ == '__main__':
    unittest.main()
