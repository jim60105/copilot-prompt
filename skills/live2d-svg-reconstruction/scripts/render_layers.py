#!/usr/bin/env python3
"""Render registered top-level SVG groups and an independent whole-document reference."""
import argparse
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

import cairo
import gi

gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg

SVG = '{http://www.w3.org/2000/svg}'
NON_PAINT = {SVG + tag for tag in ('title', 'desc', 'metadata', 'defs', 'style')}


def groups(root):
    visible = [child for child in root if child.tag not in NON_PAINT]
    if len(visible) == 1 and visible[0].tag == SVG + 'g' and 'id' not in visible[0].attrib:
        visible = [child for child in visible[0] if child.tag not in NON_PAINT]
    ids = [node.get('id') for node in root.iter() if 'id' in node.attrib]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate SVG id')
    names = []
    for group in visible:
        name = group.get('id', '')
        if group.tag != SVG + 'g' or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name):
            raise ValueError('put all artwork in named groups such as FrontPanel')
        names.append(name)
    if not names:
        raise ValueError('no paint groups')
    return names


def dimension(root, key):
    match = re.fullmatch(r'([1-9][0-9]*)(?:px)?', root.get(key, ''))
    if not match:
        raise ValueError(f'set an integer pixel {key}')
    return int(match[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path, help='new directory')
    parser.add_argument('--density', default=1, type=int)
    args = parser.parse_args()
    data = args.source.read_bytes()
    root = ET.fromstring(data)
    if root.tag != SVG + 'svg':
        parser.error('expected a namespaced SVG document')
    try:
        width, height = dimension(root, 'width'), dimension(root, 'height')
        names = groups(root)
    except ValueError as exc:
        parser.error(str(exc))
    scale = args.density
    if scale < 1 or width * height * scale * scale > 64_000_000:
        parser.error('choose a positive density and at most 64 million output pixels per layer')
    # No base URL: resolve local ID references without opening linked assets.
    svg = Rsvg.Handle.new_from_data(data)
    viewport = Rsvg.Rectangle()
    viewport.width, viewport.height = width, height
    args.output.mkdir()
    layers = []
    for index, name in enumerate([None, *names]):
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width * scale, height * scale)
        context = cairo.Context(surface)
        context.scale(scale, scale)
        if name is None:
            svg.render_document(context, viewport)
            filename = 'whole.png'
        else:
            svg.render_layer(context, '#' + name, viewport)
            filename = f'{index:03}-{name}.png'
            layers.append(dict(id=name, file=filename, x=0, y=0, density=scale))
        surface.flush()
        alpha = 3 if sys.byteorder == 'little' else 0
        if not any(surface.get_data()[alpha::4]):
            parser.error(f'empty render: {name or "document"}; check visibility and references')
        surface.write_to_png(str(args.output / filename))
        surface.finish()
    manifest = dict(canvas=[width, height], layers=layers)
    (args.output / 'layers.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
