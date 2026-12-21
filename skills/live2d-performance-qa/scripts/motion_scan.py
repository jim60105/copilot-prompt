"""Locate abrupt changes in a fixed-rate sequence of registered PNG frames."""
import argparse
import json
import math
from pathlib import Path
import re
from statistics import median

from PIL import Image, ImageChops, ImageDraw, ImageStat


def sequence(directory):
    frames = []
    for path in directory.iterdir():
        if path.suffix.lower() != '.png':
            continue
        match = re.fullmatch(r'(.*?)([0-9]+)', path.stem)
        if not match:
            raise ValueError(f'expected a numbered PNG: {path}')
        frames.append((int(match[2]), match[1], path))
    frames.sort()
    for i, (number, prefix, path) in enumerate(frames):
        if prefix != frames[0][1] or number != frames[0][0] + i:
            raise ValueError(f'expected one consecutive sequence, check {path}')
    return [row[2] for row in frames]


def read_frame(path, crop=None):
    with Image.open(path, formats=['PNG']) as image:
        if crop:
            image = image.crop(crop)
        if image.mode == 'RGB' and 'transparency' not in image.info:
            return image if crop else image.convert('L')
        # Ignore hidden RGB. Use the same backing for analysis and review.
        rgba = image.convert('RGBA')
        result = Image.new('RGB', image.size, '#808080')
        result.paste(rgba, mask=rgba.getchannel('A'))
        return result if crop else result.convert('L')


def analyze(paths, fps, start=0):
    if len(paths) < 5 or not 0 < fps < math.inf or not math.isfinite(start):
        raise ValueError('need at least five frames, positive finite fps and finite start')
    changes = []
    tiles = []
    tile = 32
    previous = None
    for i, path in enumerate(paths):
        current = read_frame(path)
        if previous is not None:
            if current.size != previous.size:
                raise ValueError(f'{path}: frame size changed')
            delta = ImageChops.difference(previous, current)
            # A small moving seam can disappear in the full-frame average.
            coarse = delta.reduce(tile)
            tiles.append(coarse.tobytes())
            changes.append(dict(frame=i, time=start+i/fps, mean=ImageStat.Stat(delta).mean[0]))
        previous = current

    spikes = []
    for i, row in enumerate(changes):
        nearby = [j for j in range(max(0, i-6), min(len(changes), i+7)) if j != i]
        row['median'] = median(changes[j]['mean'] for j in nearby)
        # A constantly moving region must not mask a jump in a quieter tile.
        grid = tiles[i]
        best = grid.index(max(grid))
        excess = 0
        for k, value in enumerate(grid):
            if value > max(1, excess):
                score = value - 3*median(tiles[j][k] for j in nearby)
                if score > excess:
                    best, excess = k, score
        y, x = divmod(best, coarse.width)
        left, top = x*tile, y*tile
        row['tile_mean'] = grid[best]
        row['tile_median'] = median(tiles[j][best] for j in nearby)
        row['tile_box'] = [left, top, min(left+tile, previous.width), min(top+tile, previous.height)]
        if row['mean'] > max(.05, 3*row['median']) or excess:
            spikes.append(row['frame'])

    # Keep both edges of a one-frame glitch in the data but show it only once.
    candidates = [changes[i-1] for i in spikes] if spikes else changes
    selected = []
    for row in sorted(candidates, key=lambda r: (r['tile_mean'], r['mean']), reverse=True):
        if all(abs(row['frame']-i) > 2 for i in selected):
            selected.append(row['frame'])
        if not spikes or len(selected) == 3:
            break
    return dict(fps=fps, start=start, size=previous.size, frames=len(paths), changes=changes,
                spikes=spikes, selected=selected)


def strip(paths, report):
    """Show the same crop in five consecutive frames per selected transition."""
    w, h = report['size']
    cw, ch = min(192, w), min(192, h)
    cell = max(cw, 150)
    sheet = Image.new('RGB', (5*cell, (ch+20)*len(report['selected'])), '#17171c')
    draw = ImageDraw.Draw(sheet)
    for n, i in enumerate(report['selected']):
        row = report['changes'][i-1]
        x, y, right, bottom = row['tile_box']
        left = min(w-cw, max(0, (x+right-cw)//2))
        top = min(h-ch, max(0, (y+bottom-ch)//2))
        row['crop'] = [left, top, left+cw, top+ch]
        first = min(len(paths)-5, max(0, i-2))
        for k in range(5):
            j = first+k
            image = read_frame(paths[j], row['crop'])
            u, v = k*cell, n*(ch+20)
            sheet.paste(image, (u+(cell-cw)//2, v+20))
            tag = ('review' if report['spikes'] else 'peak') if j == i else ''
            draw.text((u+2, v+2), f'#{j} {report["start"]+j/report["fps"]:.4f}s {tag}',
                      fill='#ffbf66' if tag else 'white')
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames', type=Path)
    parser.add_argument('--fps', type=float, required=True)
    parser.add_argument('--start', type=float, default=0)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.suffix.lower() != '.png' or args.out.resolve().parent == args.frames.resolve():
        parser.error('--out must be a PNG outside the input frame directory')
    try:
        paths = sequence(args.frames)
        report = analyze(paths, args.fps, args.start)
        report['files'] = [path.name for path in paths]
        sheet = strip(paths, report)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(args.out)
        args.out.with_suffix('.json').write_text(json.dumps(report, indent=2)+'\n')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f'{len(report["spikes"])} candidate transitions; {args.out}')


if __name__ == '__main__':
    main()
