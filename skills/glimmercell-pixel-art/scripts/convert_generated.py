"""Convert an isolated generated image into a crisp Glimmercell draft.

Requires Pillow. Example:
  python convert_generated.py concept.png --output-dir draft-01 --name "Copper knight" --size 64x64 --colors 24
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, deque
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw


def parse_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r'(\d+)[xX](\d+)', value)
    if not match:
        raise argparse.ArgumentTypeError('size must look like 64x64')
    width, height = map(int, match.groups())
    if not (1 <= width <= 128 and 1 <= height <= 128):
        raise argparse.ArgumentTypeError('Glimmercell canvas limits are 1 to 128 pixels per side')
    return width, height


def parse_hex(value: str) -> tuple[int, int, int]:
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise argparse.ArgumentTypeError('color must be #RRGGBB')
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def inferred_background(image: Image.Image) -> tuple[int, int, int]:
    width, height = image.size
    pixels = image.load()
    step = min(8, width, height)
    sample = []
    for top in (0, height-step):
        for left in (0, width-step):
            for y in range(top, top+step):
                for x in range(left, left+step):
                    sample.append(pixels[x, y][:3])
    common = Counter(sample).most_common(1)[0]
    if common[1] >= len(sample) // 4:
        return common[0]
    return tuple(round(median(p[i] for p in sample)) for i in range(3))


def connected_background(image: Image.Image, color: tuple[int, int, int], tolerance: int) -> bytearray:
    width, height = image.size
    raw = image.tobytes()
    removed = bytearray(width * height)
    queue = deque()

    def near(index: int) -> bool:
        pos = index * 4
        return max(abs(raw[pos+i] - color[i]) for i in range(3)) <= tolerance

    def enqueue(index: int):
        if not removed[index] and near(index):
            removed[index] = 1
            queue.append(index)

    for x in range(width):
        enqueue(x)
        enqueue((height-1)*width+x)
    for y in range(height):
        enqueue(y*width)
        enqueue(y*width+width-1)
    while queue:
        i = queue.popleft()
        x, y = i % width, i // width
        if x: enqueue(i-1)
        if x+1 < width: enqueue(i+1)
        if y: enqueue(i-width)
        if y+1 < height: enqueue(i+width)
    return removed


def extract_subject(source: Image.Image, background: str, tolerance: int):
    image = source.convert('RGBA')
    width, height = image.size
    pixels = bytearray(image.tobytes())
    has_alpha = min(pixels[3::4]) < 250
    if background == 'transparent' and not has_alpha:
        raise ValueError('source has no transparency; use auto, white, magenta, or #RRGGBB')
    use_alpha = background == 'transparent' or (background == 'auto' and has_alpha)
    selected = None
    removed = 0
    if use_alpha:
        for i in range(width*height):
            pos = i*4
            pixels[pos+3] = 255 if pixels[pos+3] >= 128 else 0
            removed += pixels[pos+3] == 0
    else:
        selected = inferred_background(image) if background == 'auto' else {
            'white': (255, 255, 255), 'magenta': (255, 0, 255)
        }.get(background)
        if selected is None:
            selected = parse_hex(background)
        mask = connected_background(image, selected, tolerance)
        removed = sum(mask)
        for i, is_background in enumerate(mask):
            pixels[i*4+3] = 0 if is_background else 255
    return Image.frombytes('RGBA', (width, height), bytes(pixels)), selected, removed


def fit_nearest(subject: Image.Image, size: tuple[int, int], padding: int):
    alpha = subject.getchannel('A')
    box = alpha.getbbox()
    if box is None:
        raise ValueError('no subject found after background removal')
    cropped = subject.crop(box)
    available_w, available_h = size[0]-2*padding, size[1]-2*padding
    if available_w < 1 or available_h < 1:
        raise ValueError('padding leaves no room for art')
    ratio = min(available_w/cropped.width, available_h/cropped.height)
    scaled_size = (max(1, round(cropped.width*ratio)), max(1, round(cropped.height*ratio)))
    scaled = cropped.resize(scaled_size, Image.Resampling.NEAREST)
    target = Image.new('RGBA', size)
    target.paste(scaled, ((size[0]-scaled.width)//2, (size[1]-scaled.height)//2))
    raw = bytearray(target.tobytes())
    for i in range(size[0]*size[1]):
        raw[i*4+3] = 255 if raw[i*4+3] >= 128 else 0
    return Image.frombytes('RGBA', size, bytes(raw)), box, ratio


def quantize_subject(image: Image.Image, colors: int):
    width, height = image.size
    raw = image.tobytes()
    positions = [i for i in range(width*height) if raw[i*4+3]]
    if not positions:
        raise ValueError('no opaque pixels survived downscaling')
    foreground = [(raw[i*4], raw[i*4+1], raw[i*4+2]) for i in positions]
    sample = Image.new('RGB', (len(foreground), 1))
    sample.putdata(foreground)
    quantized = sample.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    source_palette = quantized.getpalette()
    palette = []
    indexed = [-1] * (width*height)
    remap = {}
    for position, old_index in zip(positions, quantized.tobytes()):
        if old_index not in remap:
            rgb = source_palette[old_index*3:old_index*3+3]
            remap[old_index] = len(palette)
            palette.append('#%02x%02x%02x' % tuple(rgb))
        indexed[position] = remap[old_index]
    return indexed, palette


def cleanup_pixels(indexed: list[int], palette: list[str], size: tuple[int, int]):
    width, height = size
    original = indexed[:]
    removed = recolored = 0
    rgb = [parse_hex(color) for color in palette]
    for i, color in enumerate(original):
        if color < 0:
            continue
        x, y = i % width, i // width
        near = [original[ny*width+nx] for ny in range(max(0, y-1), min(height, y+2))
                for nx in range(max(0, x-1), min(width, x+2)) if nx != x or ny != y]
        opaque = [other for other in near if other >= 0]
        if not opaque:
            indexed[i] = -1
            removed += 1
            continue
        if color in opaque:
            continue
        direct = [original[ny*width+nx] for nx, ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))
                  if 0 <= nx < width and 0 <= ny < height and original[ny*width+nx] >= 0]
        if len(direct) < 3:
            continue
        candidate, count = Counter(direct).most_common(1)[0]
        difference = max(abs(rgb[color][channel]-rgb[candidate][channel]) for channel in range(3))
        if count >= 3 and difference <= 60:
            indexed[i] = candidate
            recolored += 1
    return removed, recolored


def inner_outline(indexed: list[int], palette: list[str], size: tuple[int, int], color: str):
    if color not in palette:
        palette.append(color)
    outline_index = palette.index(color)
    width, height = size
    original = indexed[:]
    for i, value in enumerate(original):
        if value < 0:
            continue
        x, y = i % width, i // width
        if x == 0 or y == 0 or x == width-1 or y == height-1 or any(
            original[ny*width+nx] < 0 for nx, ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))
        ):
            indexed[i] = outline_index


def render_indexed(indexed: list[int], palette: list[str], size: tuple[int, int]):
    pixels = bytearray(len(indexed)*4)
    rgb = [parse_hex(color) for color in palette]
    for i, value in enumerate(indexed):
        if value < 0:
            continue
        pixels[i*4:i*4+4] = bytes((*rgb[value], 255))
    return Image.frombytes('RGBA', size, bytes(pixels))


def checker_preview(image: Image.Image, scale: int):
    enlarged = image.resize((image.width*scale, image.height*scale), Image.Resampling.NEAREST)
    canvas = Image.new('RGB', enlarged.size, '#f6efe5')
    draw = ImageDraw.Draw(canvas)
    tile = scale*2
    for y in range(0, canvas.height, tile):
        for x in range(0, canvas.width, tile):
            if (x//tile+y//tile) % 2:
                draw.rectangle((x, y, x+tile-1, y+tile-1), fill='#e8dccd')
    canvas.paste(enlarged, (0, 0), enlarged)
    return canvas


def convert(args):
    source = Image.open(args.input)
    if source.width*source.height > 16_000_000:
        raise ValueError('source image is too large; use 16 megapixels or less')
    subject, bg_color, removed = extract_subject(source, args.background, args.bg_tolerance)
    fitted, crop_box, scale = fit_nearest(subject, args.size, args.padding)
    indexed, palette = quantize_subject(fitted, args.colors-(1 if args.outline_color else 0))
    clean_removed = clean_recolored = 0
    if args.cleanup == 'auto':
        clean_removed, clean_recolored = cleanup_pixels(indexed, palette, args.size)
    if args.outline_color:
        inner_outline(indexed, palette, args.size, args.outline_color.lower())
    pixel_art = render_indexed(indexed, palette, args.size)
    if not any(value >= 0 for value in indexed):
        raise ValueError('cleanup removed the entire subject')
    out = args.output_dir
    outputs = ['pixel.png', 'pixel-6x.png', 'mask-preview.png',
               'pixel.glimmercell.json', 'conversion-report.json']
    if not args.force and any((out/name).exists() for name in outputs):
        raise FileExistsError('output files already exist; choose a new output directory or use --force')
    out.mkdir(parents=True, exist_ok=True)
    pixel_art.save(out/'pixel.png')
    checker_preview(pixel_art, 6).save(out/'pixel-6x.png')
    mask = Image.new('RGB', args.size, '#f5f0e8')
    mask.putdata([((36, 41, 54) if value >= 0 else (245, 240, 232)) for value in indexed])
    mask.resize((args.size[0]*6, args.size[1]*6), Image.Resampling.NEAREST).save(out/'mask-preview.png')
    layer_id = 'generated-draft'
    project = {
        'format': 'glimmercell/v1', 'name': args.name,
        'width': args.size[0], 'height': args.size[1], 'palette': palette,
        'paletteLighting': {'mode': 'locked', 'ramps': []},
        'layers': [{'id': layer_id, 'name': 'Generated draft', 'visible': True, 'partColor': '#e8655b'}],
        'frames': [{'duration': 120, 'cels': {layer_id: indexed}}],
        'light': {'x': .25, 'y': .15, 'radius': .9, 'strength': .9,
                  'ambient': .55, 'dither': False, 'keyframed': False}
    }
    (out/'pixel.glimmercell.json').write_text(json.dumps(project, indent=2), encoding='utf-8')
    warnings = []
    foreground = sum(value >= 0 for value in indexed)
    if removed < source.width*source.height*.01 or removed > source.width*source.height*.97:
        warnings.append('Background removal is unusual; inspect mask-preview.png closely.')
    if scale > 1:
        warnings.append('Source subject was upscaled; generate a larger source for cleaner detail.')
    if foreground < args.size[0]*args.size[1]*.05:
        warnings.append('Subject occupies little of the output canvas; inspect crop and padding.')
    report = {
        'input': str(args.input), 'canvas': list(args.size), 'source': list(source.size),
        'background_rgb': list(bg_color) if bg_color else None,
        'background_pixels_removed': removed, 'source_crop': list(crop_box),
        'nearest_scale': round(scale, 4), 'palette_colors': len(palette),
        'opaque_pixels': foreground, 'isolated_pixels_removed': clean_removed,
        'minor_color_specks_merged': clean_recolored, 'warnings': warnings
    }
    (out/'conversion-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'output_dir': str(out), **report}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='generated PNG or other Pillow-supported image')
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--name', default='Generated pixel draft')
    parser.add_argument('--size', type=parse_size, default=(64, 64))
    parser.add_argument('--colors', type=int, default=24)
    parser.add_argument('--background', default='auto', help='auto, transparent, white, magenta, or #RRGGBB')
    parser.add_argument('--bg-tolerance', type=int, default=48)
    parser.add_argument('--padding', type=int, default=2, help='transparent target pixels around the cropped subject')
    parser.add_argument('--cleanup', choices=('auto', 'none'), default='auto')
    parser.add_argument('--outline-color', type=str, help='optional #RRGGBB inner outline draft')
    parser.add_argument('--force', action='store_true', help='replace existing conversion outputs')
    args = parser.parse_args()
    if not args.input.is_file(): parser.error('input image does not exist')
    if not 2 <= args.colors <= 64: parser.error('colors must be 2 to 64')
    if not 0 <= args.bg_tolerance <= 255: parser.error('bg-tolerance must be 0 to 255')
    if args.padding < 0: parser.error('padding must be nonnegative')
    try:
        if args.outline_color:
            parse_hex(args.outline_color)
        if args.background not in ('auto', 'transparent', 'white', 'magenta'):
            parse_hex(args.background)
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    try:
        convert(args)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
