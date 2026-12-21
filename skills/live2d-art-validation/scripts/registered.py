"""Read registered PNG crops in simple layers.json or psd2live layout order."""
from dataclasses import dataclass
import json
from pathlib import Path

from PIL import Image


@dataclass(frozen=True)
class Layer:
    name: str
    path: Path
    x: int
    y: int
    density: int
    native_size: tuple[int, int]
    visible: bool
    opacity: float

    def read(self):
        with Image.open(self.path, formats=['PNG']) as source:
            if source.size != self.native_size:
                raise ValueError(f'{self.name}: PNG size changed after registration')
            return source.convert('RGBA')

    def render(self, source, scale=1):
        """Convert one owned RGBA crop to display density and apply layer opacity."""
        if scale != self.density:
            size = tuple(n // self.density * scale for n in source.size)
            source = source.resize(size, Image.Resampling.BOX)
        if self.opacity != 1:
            source.putalpha(source.getchannel('A').point(lambda a: round(a * self.opacity)))
        return source


def dimensions(size):
    if len(size) != 2 or any(type(n) is not int or n < 1 for n in size):
        raise ValueError(f'invalid dimensions: {size}')
    return tuple(size)


def read_manifest(path, ids=None, include_hidden=False):
    data = json.loads(path.read_text(encoding='utf-8'))
    canvas = data['canvas']
    native = isinstance(canvas, dict)
    size = dimensions((canvas['width'], canvas['height']) if native else canvas)
    root = path.parent.resolve()
    wanted = set(ids) if ids is not None else None
    if wanted is not None and len(wanted) != len(ids):
        raise ValueError('duplicate ID in selection; groups must be disjoint')
    seen = set()
    layers = {}
    for item in data['layers']:
        name = item['id']
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError(f'invalid or duplicate layer ID: {name}')
        seen.add(name)
        if wanted is not None and name not in wanted:
            continue
        visible, opacity = item.get('visible', True), item.get('opacity', 1)
        if type(visible) is not bool or type(opacity) not in (int, float) or not 0 <= opacity <= 1:
            raise ValueError(f'{name}: expected boolean visible and opacity in 0..1')
        if not include_hidden and (not visible or opacity == 0):
            continue
        file = Path(item['image']['path'] if native else item['file'])
        resolved = (root / file).resolve()
        if file.is_absolute() or not resolved.is_relative_to(root):
            raise ValueError(f'layer path outside manifest directory: {file}')
        with Image.open(resolved, formats=['PNG']) as png:
            w, h = png.size
        if native:
            rect, image = item['rect'], item['image']
            x, y = rect['left'], rect['top']
            width, height = dimensions((rect['width'], rect['height']))
            if 'width' in image or 'height' in image:
                if dimensions((image['width'], image['height'])) != (w, h):
                    raise ValueError(f'{name}: image dimensions disagree with PNG')
            density = w // width
            if density < 1 or (width * density, height * density) != (w, h):
                raise ValueError(f'{name}: PNG must have the same integer density on both axes')
        else:
            x, y, density = item['x'], item['y'], item['density']
            if type(density) is not int or density < 1 or w % density or h % density:
                raise ValueError(f'{name}: invalid density or fractional crop')
            width, height = w // density, h // density
        if (type(x) is not int or type(y) is not int or min(x, y) < 0
                or x + width > size[0] or y + height > size[1]):
            raise ValueError(f'{name}: invalid origin or outside canvas')
        layers[name] = Layer(name, resolved, x, y, density, (w, h), visible, opacity)
    if wanted is not None and (missing := wanted - layers.keys()):
        raise ValueError(f'unknown or hidden layers: {sorted(missing)}')
    if not layers:
        raise ValueError('no layers selected')
    return size, layers


def composite(size, layers, scale=1, origin=(0, 0)):
    canvas = Image.new('RGBA', size)
    for layer in layers.values():
        dest = (layer.x - origin[0]) * scale, (layer.y - origin[1]) * scale
        canvas.alpha_composite(layer.render(layer.read(), scale), dest)
    return canvas
