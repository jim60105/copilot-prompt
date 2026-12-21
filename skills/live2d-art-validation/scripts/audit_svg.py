#!/usr/bin/env python3
"""Check self-contained SVG masters and fingerprint their named export groups."""
import argparse
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET


SVG = '{http://www.w3.org/2000/svg}'
DEFINITIONS = {'clipPath', 'mask', 'linearGradient', 'radialGradient', 'pattern',
               'marker', 'symbol', 'filter'}
NON_PAINT = DEFINITIONS | {'defs', 'style', 'title', 'desc', 'metadata'}
NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?')
SEPARATOR = re.compile(r'\s*,\s*|\s+')
SPACE = re.compile(r'\s*')
TRANSFORMS = {'matrix': (6,), 'translate': (1, 2), 'rotate': (1, 3),
              'scale': (1, 2), 'skewX': (1,), 'skewY': (1,)}
ARITY = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4, 'T': 2, 'A': 7}
LENGTHS = {'circle': ('cx', 'cy', 'r'), 'ellipse': ('cx', 'cy', 'rx', 'ry'),
           'rect': ('x', 'y', 'width', 'height', 'rx', 'ry'), 'line': ('x1', 'y1', 'x2', 'y2')}
RESOURCE_TAGS = {'image', 'feImage', 'foreignObject', 'script', 'link', 'audio', 'video',
                 'animate', 'animateMotion', 'animateTransform', 'set'}


class StaticSVG(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError('DOCTYPE is unsupported')

    def pi(self, target, text):
        if target.lower() == 'xml-stylesheet':
            raise ValueError('external stylesheets are unsupported')


def numbers(value):
    fields = SEPARATOR.split(value.strip())
    if not all(NUMBER.fullmatch(field) for field in fields):
        raise ValueError('invalid number list')
    values = list(map(float, fields))
    if not all(map(math.isfinite, values)):
        raise ValueError('non-finite number')
    return values


def transform(value):
    value = value.strip()
    while True:
        match = re.match(r'([a-zA-Z]+)\s*\(([^()]*)\)', value)
        if not match:
            raise ValueError('invalid transform')
        name, args = match.groups()
        v = numbers(args)
        if len(v) not in TRANSFORMS.get(name, ()):
            raise ValueError(f'invalid transform {name}')
        if name == 'scale' and 0 in v:
            raise ValueError('zero scale')
        if name == 'matrix':
            det = v[0] * v[3] - v[1] * v[2]
            if not det or not math.isfinite(det):
                raise ValueError('singular or non-finite matrix')
        if match.end() == len(value):
            return
        separator = SEPARATOR.match(value, match.end())
        value = value[separator.end() if separator else match.end():]


def path_moves(data):
    """Parse SVG path arguments, including implicit repetitions and packed arc flags."""
    data = data.strip()
    if not data or data[0] not in 'Mm':
        raise ValueError('path must start with moveto')
    i = 0
    x = y = 0
    moves = draws = False
    command = ''
    while i < len(data):
        if data[i].isalpha():
            command = data[i]
            i = SPACE.match(data, i + 1).end()
            if command in 'Zz':
                x, y = start
                command = ''
                continue
        if command.upper() not in ARITY:
            raise ValueError(f'invalid path command at offset {i}')
        op = command.upper()
        args = []
        for n in range(ARITY[op]):
            if n:
                sep = SEPARATOR.match(data, i)
                if sep:
                    i = sep.end()
            if op == 'A' and n in (3, 4):
                if i == len(data) or data[i] not in '01':
                    raise ValueError(f'invalid arc flag at offset {i}')
                args.append(int(data[i]))
                i += 1
                continue
            match = NUMBER.match(data, i)
            if not match or not math.isfinite(v := float(match[0])):
                raise ValueError(f'invalid {op} argument at offset {i}')
            args.append(v)
            i = match.end()
        dx, dy = (x, y) if command.islower() else (0, 0)
        if op == 'H':
            end = (args[0] + dx, y)
        elif op == 'V':
            end = (x, args[0] + dy)
        else:
            end = (args[-2] + dx, args[-1] + dy)
        if not all(map(math.isfinite, end)):
            raise ValueError('non-finite path endpoint')
        if op == 'M':
            start = end
            command = 'l' if command == 'm' else 'L'
        else:
            draws = True
            moves |= end != (x, y)
            if op in ('C', 'Q', 'S'):
                moves |= any((a + dx, b + dy) != (x, y)
                             for a, b in zip(args[:-2:2], args[1:-2:2]))
        x, y = end
        sep = SEPARATOR.match(data, i)
        if sep:
            i = sep.end()
            if ',' in sep[0] and (i == len(data) or data[i].isalpha()):
                raise ValueError(f'unexpected comma at offset {i}')
    if not draws:
        raise ValueError('path has no drawing commands')
    return moves


def geometry(node, tag):
    """Return False for a point stroke: caps or markers can still paint it."""
    if tag == 'path':
        return path_moves(node.get('d', ''))
    if tag in ('polygon', 'polyline'):
        points = numbers(node.get('points', ''))
        if len(points) % 2 or len(points) < (6 if tag == 'polygon' else 4):
            raise ValueError('invalid point count')
        return any(points[i] != points[i % 2] for i in range(2, len(points)))
    if tag not in LENGTHS:
        return True
    lengths = {}
    for key in LENGTHS[tag]:
        raw = node.get(key, '0').strip()
        match = NUMBER.match(raw)
        if not match or raw[match.end():] not in ('', 'px', '%', 'em', 'ex', 'cm', 'mm', 'in', 'pt', 'pc'):
            raise ValueError(f'invalid {key}')
        size = float(match[0])
        if not math.isfinite(size):
            raise ValueError(f'non-finite {key}')
        if key in ('r', 'rx', 'ry', 'width', 'height'):
            if size < 0 or (not size and not (tag == 'rect' and key in ('rx', 'ry'))):
                raise ValueError(f'degenerate {key}')
        lengths[key] = size, raw[match.end():] if size else ''
    return tag != 'line' or (lengths['x1'], lengths['y1']) != (lengths['x2'], lengths['y2'])


def references(node, tag):
    if tag in RESOURCE_TAGS:
        raise ValueError(f'unsupported <{tag}> content')
    refs = set()

    def add(url):
        if not re.fullmatch(r'#[^\s#\'"()]+', url):
            raise ValueError('external, embedded or invalid URL')
        refs.add(url[1:])

    values = []
    for key, value in node.items():
        if key.endswith('}base') or key == 'src' or key.lower().startswith('on'):
            raise ValueError(f'unsupported attribute {key}')
        if key.rsplit('}', 1)[-1] == 'href':
            add(value.strip())
        elif key == 'style' or '(' in value or '\\' in value:
            values.append(value)
    if tag == 'use' and not refs:
        raise ValueError('missing href')
    if tag == 'style':
        values.append(node.text or '')
    for value in values:
        css = re.sub(r'/\*.*?\*/', '', value, flags=re.S)
        if re.search(r'\\|@import\b|(?:image(?:-set)?|src)\s*\(|data:', css, re.I):
            raise ValueError('unsupported CSS resource or escape')
        for url in re.finditer(r'\burl\s*\(', css, re.I):
            arg = re.match(r'''\s*(['"]?)([^'"\s()]+)\1\s*\)''', css[url.end():])
            if not arg:
                raise ValueError('invalid CSS URL')
            add(arg[2])
    return sorted(refs)


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def inspect(root, report):
    errors, warnings = report['errors'], report['warnings']
    if root.tag != SVG + 'svg':
        raise ValueError('expected a namespaced SVG document')
    for key in ('width', 'height'):
        value = root.get(key, '')
        if not re.fullmatch('[1-9][0-9]*', value):
            raise ValueError(f'expected a positive integer {key}')
        report[key] = int(value)
    if 'viewBox' in root.attrib:
        box = numbers(root.get('viewBox'))
        if len(box) != 4 or min(box[2:]) <= 0:
            raise ValueError('invalid viewBox')
        if not math.isclose(box[2] * report['height'], box[3] * report['width']):
            warnings.append('viewBox and viewport have different aspect ratios')

    groups = root.findall(SVG + 'g')
    wrapper = len(groups) == 1 and 'id' not in groups[0].attrib
    container = groups[0] if wrapper else root
    exports = dict.fromkeys(container.findall(SVG + 'g'))
    if not exports:
        errors.append('no export groups')
    parents = {child: node for node in root.iter() for child in node}
    tags = {e: e.tag.removeprefix(SVG) for e in root.iter()}
    ids, refs, labels = {}, {}, {}
    for node, tag in tags.items():
        name = node.get('id')
        context = labels.get(parents.get(node), '')
        label = labels[node] = f'#{name}' if name else f'{context} <{tag}>'.strip()
        if name is not None:
            if not name or re.search(r'\s', name):
                errors.append(f'{label}: invalid id')
            if name in ids:
                errors.append(f'{label}: duplicate id')
            ids[name] = node
        if node in exports and not re.fullmatch('[A-Za-z][A-Za-z0-9_]*', name or ''):
            errors.append(f'{label}: missing or invalid export id')
        if parents.get(node) in (root, container) and tag not in NON_PAINT | {'g'} and node.get('display') != 'none':
            errors.append(f'{label}: artwork outside export groups')
        refs[node] = []
        try:
            refs[node] = references(node, tag)
            for key in ('transform', 'gradientTransform', 'patternTransform'):
                if key in node.attrib:
                    transform(node.get(key))
            if not geometry(node, tag):
                warnings.append(f'{label}: zero-length geometry; check caps and markers')
        except ValueError as exc:
            errors.append(f'{label}: {exc}')

    # Resolve children and local paint servers once, in dependency order.
    children = {e: [c for c in e if tags[c] not in NON_PAINT] for e in tags}
    graph = TopologicalSorter()
    for node, names in refs.items():
        for name in names:
            if name not in ids:
                errors.append(f'{labels[node]}: missing reference #{name}')
        graph.add(node, *children[node], *(ids[n] for n in names if n in ids))
    if errors:
        return
    styles = [e for e in tags if tags[e] == 'style']
    # Only simple type/class selectors are independent of an export's ID
    # and sibling position. Don't try to implement a CSS cascade here.
    css = '\n'.join(e.text or '' for e in styles)
    selectors = re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', css, flags=re.S))
    simple = all(re.fullmatch(r'[\w.*,\s-]+', s) for s in selectors)
    attrs = {e: sorted(e.items()) for e in tags}

    def ancestors(node):
        while node in parents:
            node = parents[node]
            yield node

    fingerprints, painted, own = {}, {}, {}
    try:
        for node in graph.static_order():
            tag = tags[node]
            links = [(fingerprints[ids[n]], [attrs[a] for a in ancestors(ids[n])]) for n in refs[node]]
            attributes = attrs[node]
            if node in exports and simple:
                attributes = [(k, v) for k, v in attributes if k != 'id']
            own[node] = digest([tag, attributes, (node.text or '').strip(), links])
            fingerprints[node] = digest([own[node], [fingerprints[c] for c in children[node]]])
            if tag == 'use':
                painted[node] = any(painted[ids[n]] for n in refs[node])
            elif tag in ('g', 'clipPath', 'mask', 'svg', 'symbol'):
                painted[node] = any(painted[c] for c in children[node])
                if not painted[node] and tag != 'svg':
                    issues = warnings if tag == 'g' and node not in exports else errors
                    issues.append(f'{labels[node]}: empty {tag}')
            else:
                painted[node] = tag not in NON_PAINT
    except CycleError as exc:
        errors.append('circular reference: ' + ' -> '.join(labels[n] for n in exc.args[1]))
        return

    used = set()
    stack = [root, *styles]
    while stack:
        node = stack.pop()
        if node not in used:
            used.add(node)
            stack.extend(children[node])
            stack.extend(ids[n] for n in refs[node])
    for name, node in ids.items():
        if node not in used and (tags[node] in DEFINITIONS or tags.get(parents.get(node)) == 'defs'):
            warnings.append(f'unused definition #{name}')
    stylesheets = [fingerprints[e] for e in styles]
    for node in exports:
        report['groups'][node.get('id')] = digest(
            [[own[a] for a in ancestors(node)], fingerprints[node], stylesheets])


def audit(path: Path) -> dict:
    """Return source diagnostics and SHA-256 fingerprints, without rendering."""
    report = dict(errors=[], warnings=[], groups={})
    try:
        tree = ET.parse(path, parser=ET.XMLParser(target=StaticSVG()))
    except (ET.ParseError, OSError, ValueError, LookupError) as exc:
        report['errors'].append(str(exc))
        return report
    try:
        inspect(tree.getroot(), report)
    except ValueError as exc:
        report['errors'].append(str(exc))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+', metavar='FILE_OR_DIR')
    reports = {}
    for path in parser.parse_args().paths:
        paths = sorted(path.rglob('*.svg')) if path.is_dir() else [path]
        if not paths:
            reports[str(path)] = dict(errors=['no SVG files'], warnings=[], groups={})
        for source in paths:
            reports[str(source)] = audit(source)
    print(json.dumps(reports, indent=2))
    return int(any(r['errors'] for r in reports.values()))


if __name__ == '__main__':
    raise SystemExit(main())
