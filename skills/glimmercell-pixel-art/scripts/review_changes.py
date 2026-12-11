"""Inspect per-layer frame changes and optional color clusters. Pillow only.

Never edits art or decides whether a change is an artistic mistake.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from PIL import Image, ImageDraw
from review_animation import load_project, checker

MARKERS = {'added': '#29e56a', 'removed': '#ff5938', 'recolored': '#4de2ff',
           'reindexed': '#ffdc4a', 'unchanged': '#485568'}


def transitions(project):
    count = len(project['frames'])
    pairs = [(i - 1, i, False) for i in range(1, count)]
    if count > 1 and project.get('rig', {}).get('loop', True) is not False:
        pairs.append((count - 1, 0, True))
    return pairs


def change_map(before, after, palette, width, height):
    counts = {key: 0 for key in ('added', 'removed', 'recolored', 'reindexed')}
    samples = {key: [] for key in counts}
    image = Image.new('RGBA', (width, height))
    paint = image.load()
    for i, (a, b) in enumerate(zip(before, after)):
        category = None
        if a < 0 <= b: category = 'added'
        elif b < 0 <= a: category = 'removed'
        elif a >= 0 and b >= 0 and a != b:
            category = 'recolored' if palette[a].lower() != palette[b].lower() else 'reindexed'
        if category:
            counts[category] += 1
            if len(samples[category]) < 24: samples[category].append([i % width, i // width])
            paint[i % width, i // width] = tuple(bytes.fromhex(MARKERS[category][1:])) + (255,)
        elif a >= 0 or b >= 0:
            paint[i % width, i // width] = tuple(bytes.fromhex(MARKERS['unchanged'][1:])) + (255,)
    return image, {'counts': counts, 'samples': samples,
                   'changed_cells': sum(counts.values()), 'samples_limited_to': 24}


def cluster_summary(cel, palette, width, height, connectivity):
    """Connected same-RGB components; duplicate palette entries share a color."""
    values = [palette[index].lower() if index >= 0 else None for index in cel]
    seen = bytearray(len(cel)); areas = Counter(); by_color = {}; singletons = []
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if connectivity == 8: neighbors += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    count = 0
    for start, color in enumerate(values):
        if color is None or seen[start]: continue
        stack = [start]; seen[start] = 1; area = 0
        while stack:
            i = stack.pop(); area += 1; x, y = i % width, i // width
            for dx, dy in neighbors:
                xx, yy = x + dx, y + dy
                if 0 <= xx < width and 0 <= yy < height:
                    index = yy * width + xx
                    if not seen[index] and values[index] == color:
                        seen[index] = 1; stack.append(index)
        count += 1; areas[area] += 1
        entry = by_color.setdefault(color, {'components': 0, 'singletons': 0, 'pixels': 0, 'largest': 0})
        entry['components'] += 1; entry['pixels'] += area; entry['largest'] = max(entry['largest'], area)
        if area == 1:
            entry['singletons'] += 1
            if len(singletons) < 24: singletons.append([start % width, start // width])
    return {'connectivity': connectivity, 'components': count, 'area_histogram': dict(sorted(areas.items())),
            'by_color': by_color, 'singleton_samples': singletons, 'samples_limited_to': 24}


def exposure_timeline(project):
    elapsed = 0; records = []
    for i, frame in enumerate(project['frames']):
        records.append({'frame': i + 1, 'start_ms': elapsed, 'duration_ms': frame['duration'],
                        'end_ms': elapsed + frame['duration']})
        elapsed += frame['duration']
    return {'duration_ms': elapsed, 'loop': project.get('rig', {}).get('loop', True), 'frames': records}


def selected_layers(project, requested=None):
    if requested is None: return project['layers']
    result = []
    for token in requested:
        candidates = [layer for layer in project['layers'] if layer['id'] == token]
        if not candidates: candidates = [layer for layer in project['layers'] if layer['name'] == token]
        if len(candidates) != 1: raise ValueError(f'unknown or ambiguous layer: {token}')
        if candidates[0] not in result: result.append(candidates[0])
    return result


def write_timing(timing, path):
    image = Image.new('RGB', (1024, 140), '#fbf3e4'); draw = ImageDraw.Draw(image)
    draw.text((20, 14), f"EXPOSURE TIMELINE / {timing['duration_ms']} ms / {'LOOP' if timing['loop'] else 'ONE SHOT'}", fill='#142c4c')
    for i, record in enumerate(timing['frames']):
        x0 = 24 + round(976 * record['start_ms'] / timing['duration_ms'])
        x1 = 24 + round(976 * record['end_ms'] / timing['duration_ms'])
        draw.rectangle((x0, 44, max(x0, x1 - 1), 83), fill=['#1f78c8', '#a52b24'][i % 2])
        if x1 - x0 >= 24: draw.text((x0 + 4, 57), str(record['frame']), fill='#ffffff')
    draw.text((24, 96), 'Bar widths show actual exposure time. Exact per-frame boundaries are in change-report.json.', fill='#142c4c')
    image.save(path)


def write_change_review(project, output, layers=None, zoom=6, components=False, force=False):
    if not 1 <= zoom <= 12: raise ValueError('zoom must be 1 to 12')
    chosen = selected_layers(project, layers)
    if not chosen: raise ValueError('select at least one layer')
    out = Path(output)
    if out.exists() and any(out.iterdir()) and not force:
        raise FileExistsError('choose an empty review directory or use --force')
    out.mkdir(parents=True, exist_ok=True)
    width, height = project['width'], project['height']; palette = project['palette']
    timing = exposure_timeline(project); report = {'project': project.get('name', ''), 'timing': timing,
        'markers': MARKERS, 'layers': [],
        'interpretation': 'Layer-local changes include hidden/occluded paint. Findings are inspection cues, not automatic errors or repairs.'}
    pairs = transitions(project)
    for number, layer in enumerate(chosen):
        records = []; images = []
        for a, b, seam in pairs:
            image, record = change_map(project['frames'][a]['cels'][layer['id']],
                                       project['frames'][b]['cels'][layer['id']], palette, width, height)
            records.append({'from_frame': a + 1, 'to_frame': b + 1, 'loop_seam': seam, **record})
            images.append(image)
        slug = f"layer-{number:02}-" + (re.sub(r'[^a-zA-Z0-9_-]', '-', layer['id'])[:50] or 'part')
        filenames = []
        cell_w, cell_h = width * zoom + 24, height * zoom + 65
        for start in range(0, len(images), 16):
            group = images[start:start + 16]; columns = min(4, len(group))
            page = Image.new('RGB', (columns * cell_w + 16, ((len(group) + columns - 1) // columns) * cell_h + 48), '#fbf3e4')
            draw = ImageDraw.Draw(page)
            draw.text((12, 10), layer['name'] + ' / added green, removed red, recolored cyan, reindexed gold', fill='#142c4c')
            for i, image in enumerate(group):
                x, y = 8 + (i % columns) * cell_w, 42 + (i // columns) * cell_h
                stage = checker((width * zoom, height * zoom))
                scaled = image.resize(stage.size, Image.Resampling.NEAREST)
                stage.paste(scaled, (0, 0), scaled); page.paste(stage, (x + 6, y))
                record = records[start + i]
                draw.text((x + 6, y + height * zoom + 6), f"{record['from_frame']} -> {record['to_frame']}" + (' SEAM' if record['loop_seam'] else ''), fill='#142c4c')
                draw.text((x + 6, y + height * zoom + 23), f"{record['changed_cells']} changed", fill='#142c4c')
            filename = f'{slug}-changes-{start // 16 + 1:02}.png'; page.save(out / filename); filenames.append(filename)
        item = {'id': layer['id'], 'name': layer['name'], 'visible': layer['visible'], 'transitions': records, 'pages': filenames}
        if components:
            item['clusters'] = [{'frame': i + 1,
                'four_connected': cluster_summary(frame['cels'][layer['id']], palette, width, height, 4),
                'eight_connected': cluster_summary(frame['cels'][layer['id']], palette, width, height, 8)}
                for i, frame in enumerate(project['frames'])]
        report['layers'].append(item)
    write_timing(timing, out / 'timing.png')
    (out / 'change-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--layers', nargs='+', help='exact layer IDs or unambiguous names; default all, including hidden layers')
    parser.add_argument('--zoom', type=int, default=6)
    parser.add_argument('--components', action='store_true', help='also summarize same-color 4/8-connected clusters')
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    try:
        if args.project.resolve().parent == args.output_dir.resolve():
            raise ValueError('use a dedicated review subfolder, separate from the input project')
        report = write_change_review(load_project(args.project), args.output_dir, args.layers,
                                     args.zoom, args.components, args.force)
    except (ValueError, KeyError, TypeError, OSError) as error: parser.exit(2, f'Change review failed: {error}\n')
    print(f"Reviewed {len(report['layers'])} layers. Inspect change maps, timing.png and change-report.json; artwork was not modified.")


if __name__ == '__main__': main()
