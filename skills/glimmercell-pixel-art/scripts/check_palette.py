"""Check exact locked-palette membership without modifying artwork (Pillow only).

python check_palette.py --palette palette.json sprite.glimmercell.json sheet.png effect.gif
Exit 0: passed; 1: off-palette colors; 2: invalid/unreadable input.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from PIL import Image

from review_animation import load_project


def normalize(colors):
    if not isinstance(colors, list) or not colors:
        raise ValueError('palette must be a nonempty JSON list of #RRGGBB strings')
    if any(not isinstance(c, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', c) for c in colors):
        raise ValueError('every palette entry must be a #RRGGBB string')
    return list(dict.fromkeys(c.lower() for c in colors))


def load_lock(path):
    value = json.loads(path.read_text(encoding='utf-8-sig'))
    return normalize(value.get('palette') if isinstance(value, dict) else value)


def check_image(path, approved):
    allowed = {tuple(bytes.fromhex(c[1:])) for c in approved}
    frames = []
    with Image.open(path) as image:
        if image.format not in ('PNG', 'GIF'):
            raise ValueError('expected PNG/APNG or GIF artwork')
        # seek sequentially so Pillow applies GIF/APNG frame disposal/composition.
        for index in range(getattr(image, 'n_frames', 1)):
            image.seek(index)
            rgba = image.convert('RGBA')
            counts = Counter()
            samples = []
            partial = 0
            pixels = rgba.tobytes()
            for offset in range(0, len(pixels), 4):
                i = offset // 4
                r, g, b, a = pixels[offset:offset + 4]
                if a == 0:
                    continue
                partial += a != 255
                if (r, g, b) not in allowed:
                    color = f'#{r:02x}{g:02x}{b:02x}'
                    counts[color] += 1
                    if len(samples) < 20:
                        samples.append({'x': i % rgba.width, 'y': i // rgba.width,
                                        'hex': color, 'alpha': a})
            frames.append({'frame': index + 1, 'width': rgba.width, 'height': rgba.height,
                           'off_palette_pixels': sum(counts.values()),
                           'off_palette_colors': dict(sorted(counts.items())),
                           'samples': samples, 'partial_alpha_pixels': partial})
    return {'path': str(path), 'kind': 'image',
            'passed': all(not f['off_palette_pixels'] for f in frames), 'frames': frames}


def check_project(path, approved):
    project = load_project(path)
    allowed = set(approved)
    off = {i: c.lower() for i, c in enumerate(project['palette']) if c.lower() not in allowed}
    findings = []
    for frame_index, frame in enumerate(project['frames'], 1):
        for layer in project['layers']:
            counts = Counter()
            samples = []
            for i, color_index in enumerate(frame['cels'][layer['id']]):
                if color_index in off:
                    counts[off[color_index]] += 1
                    if len(samples) < 20:
                        samples.append({'x': i % project['width'], 'y': i // project['width'],
                                        'hex': off[color_index], 'palette_index': color_index})
            if counts:
                findings.append({'frame': frame_index, 'layer': layer['id'],
                                 'off_palette_pixels': sum(counts.values()),
                                 'off_palette_colors': dict(sorted(counts.items())), 'samples': samples})
    return {'path': str(path), 'kind': 'project', 'passed': not off,
            'frame_count': len(project['frames']),
            'off_palette_entries': [{'index': i, 'hex': c} for i, c in off.items()],
            'findings': findings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--palette', required=True, type=Path, help='pre-approved palette JSON')
    parser.add_argument('files', nargs='+', type=Path, help='project JSON or PNG/APNG/GIF files')
    parser.add_argument('--report', type=Path, help='optional JSON report (replaced on rerun)')
    args = parser.parse_args(argv)
    try:
        if args.report and args.report.resolve() in {p.resolve() for p in [args.palette, *args.files]}:
            raise ValueError('report path must differ from the palette and artwork paths')
        approved = load_lock(args.palette)
        files = []
        for path in args.files:
            files.append(check_project(path, approved) if path.suffix.lower() == '.json'
                         else check_image(path, approved))
        report = {'palette_file': str(args.palette), 'approved_palette': approved,
                  'passed': all(f['passed'] for f in files), 'files': files,
                  'scope': 'Exact RGB membership only; not a visual-quality or hard-alpha verdict.'}
        serialized = json.dumps(report, indent=2)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(serialized + '\n', encoding='utf-8')
        print(serialized)
        return 0 if report['passed'] else 1
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(2, f'palette check: {error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
