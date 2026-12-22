#!/usr/bin/env python3
"""Find strings that will not fit their UI container, per language.

Input is a CSV with a header: one key column plus one column per language.
Wrapping keeps CJK closing punctuation off line starts and opening brackets
off line ends, and never splits a doubled dash or ellipsis.

Examples:
  text_fit.py dialogue.csv --width 28 --lines 3
  text_fit.py buttons.csv --width 6 --lines 1 --pseudo en
  text_fit.py dialogue.csv --width 28 --lines 3 --font zh-TW=NotoSansTC.otf

--width is in em, so one full-width CJK character is 1. Without --font, other
characters count as 0.5 em (0.55 for capitals): good for triage, not sign-off.
Exit status is 1 when anything overflows.
"""
import argparse
import csv
import re
import sys
import unicodedata

NO_START = set('、。，．・：；！？」』）］｝〉》〕】”’…‥—～ー々ゝゞぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ,.:;!?)]}%')
NO_END = set('「『（［｛〈《〔【“‘([{')
PAIRS = {'……', '——', '‥‥', '⸺'}
TAGS = re.compile(r'\{/?[a-zA-Z#=][^{}]*\}|</?[a-zA-Z#][^<>]*>')
ACCENTS = str.maketrans('aceinosuyzACEINOSUYZ', 'áçéîñöšüýžÁÇÉÎÑÖŠÜÝŽ')


def is_wide(ch):
    return unicodedata.east_asian_width(ch) in 'WF' or ch in '…—‥“”‘’'


def estimate(text):
    """Ambiguous-width quotes, dashes and dots count as full width only beside CJK."""
    cjk = any(unicodedata.east_asian_width(c) in 'WF' for c in text)
    total = 0.0
    for ch in text:
        if unicodedata.combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in 'WF' or (cjk and is_wide(ch)):
            total += 1
        elif ch.isupper():
            total += 0.55
        else:
            total += 0.5
    return total


def font_measure(path):
    try:
        from PIL import ImageFont
    except ImportError:
        sys.exit('Pillow is required for --font: python3 -m pip install pillow')
    font = ImageFont.truetype(path, 100)
    return lambda text: font.getlength(text) / 100


def units(text):
    """Split into chunks that must stay on one line."""
    raw, i = [], 0
    while i < len(text):
        if text[i:i + 2] in PAIRS:
            raw.append(text[i:i + 2])
            i += 2
        elif text[i].isspace() or is_wide(text[i]):
            raw.append(text[i])
            i += 1
        else:
            j = i
            while j < len(text) and not text[j].isspace() and not is_wide(text[j]):
                j += 1
            raw.append(text[i:j])
            i = j
    merged = []
    for u in raw:
        glue = merged and not u.isspace() and not merged[-1].isspace() and (
            u[0] in NO_START or merged[-1][-1] in NO_END)
        if glue:
            merged[-1] += u
        else:
            merged.append(u)
    return merged


def wrap(text, width, measure):
    """Return (lines, widest unbreakable chunk)."""
    lines, widest = [], 0.0
    for paragraph in text.split('\n'):
        line = ''
        for u in units(paragraph):
            if u.isspace():
                line += u if line else ''
                continue
            widest = max(widest, measure(u))
            if line.strip() and measure(line + u) > width + 1e-6:
                lines.append(line.rstrip())
                line = u
            else:
                line += u
        lines.append(line.rstrip())
    return lines, widest


def pseudo(text):
    """Accent and pad: short labels triple, long text grows by half."""
    plain = TAGS.sub('', text)
    factor = 3.0 if len(plain) <= 10 else 2.0 if len(plain) <= 20 else 1.5
    out, last = [], 0
    for m in TAGS.finditer(text):
        out += [text[last:m.start()].translate(ACCENTS), m.group()]
        last = m.end()
    out.append(text[last:].translate(ACCENTS))
    pad = max(0, round(len(plain) * factor) - len(plain) - 2)
    # Break the padding into words so it wraps like prose.
    filler = ' '.join('~' * min(6, pad - k) for k in range(0, pad, 7) if pad - k > 0)
    return '[' + ''.join(out) + (' ' + filler if filler else '') + ']'


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('table')
    p.add_argument('--key', help='key column (default: first)')
    p.add_argument('--lang', action='append', help='check only this column; repeatable')
    p.add_argument('--width', type=float, required=True, help='container width in em')
    p.add_argument('--lines', type=int, required=True)
    p.add_argument('--font', action='append', default=[], metavar='LANG=FILE')
    p.add_argument('--pseudo', metavar='LANG', help='also check a pseudo-localised copy')
    p.add_argument('--show', action='store_true', help='print the wrapped lines of failures')
    args = p.parse_args()
    if args.width <= 0 or args.lines <= 0:
        p.error('--width and --lines must be positive')

    with open(args.table, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        rows = list(reader)
    if len(columns) < 2:
        p.error('the table needs a key column and at least one language column')
    key = args.key or columns[0]
    langs = args.lang or [c for c in columns if c != key]
    fonts = {}
    for item in args.font:
        lang, sep, path = item.partition('=')
        if not sep:
            p.error('--font takes LANG=FILE')
        fonts[lang] = font_measure(path)
    unknown = {key, *langs, *([args.pseudo] if args.pseudo else [])} - set(columns)
    if unknown:
        p.error(f'no such column: {", ".join(sorted(unknown))}')

    checks = [(lang, lang, str) for lang in langs]
    if args.pseudo:
        checks.append(('pseudo', args.pseudo, pseudo))
    failures = missing = 0
    for row in rows:
        for label, column, convert in checks:
            source = row.get(column) or ''
            if not source.strip():
                missing += 1
                print(f'MISSING {row[key]} [{label}]')
                continue
            text = TAGS.sub('', convert(source))
            lines, widest = wrap(text, args.width, fonts.get(column, estimate))
            problems = []
            if len(lines) > args.lines:
                problems.append(f'{len(lines)} lines > {args.lines}')
            if widest > args.width + 1e-6:
                problems.append(f'unbreakable {widest:.1f}em > {args.width:g}em')
            if problems:
                failures += 1
                print(f'OVERFLOW {row[key]} [{label}] {"; ".join(problems)}')
                if args.show:
                    print(''.join(f'    | {line}\n' for line in lines), end='')
    print(f'{len(rows)} keys, {len(checks)} columns, {failures} overflow, {missing} missing')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
