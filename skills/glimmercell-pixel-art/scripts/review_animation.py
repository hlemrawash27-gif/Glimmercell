"""Render every frame of a Glimmercell project for visual animation review.

Requires Pillow. Example:
  python review_animation.py sprite.glimmercell.json --output-dir review --zoom 6
"""
from __future__ import annotations

import argparse
import json
import re
from math import hypot
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont

PART_COLORS = ('#e8655b', '#6fb8c3', '#f3ba50', '#a888d4', '#76c49a', '#e98bb3', '#84a8e8', '#db9b62')


def load_project(path: Path):
    project = json.loads(path.read_text(encoding='utf-8'))
    if project.get('format') != 'glimmercell/v1':
        raise ValueError('expected a glimmercell/v1 project')
    width, height = project['width'], project['height']
    if not all(isinstance(value, int) and value > 0 for value in (width, height)):
        raise ValueError('canvas dimensions must be positive integers')
    palette = project['palette']
    if not palette or any(not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color)
                          for color in palette):
        raise ValueError('palette must contain #RRGGBB colors')
    layers = project['layers']
    if not layers or not project['frames']:
        raise ValueError('project needs layers and frames')
    for frame in project['frames']:
        if not isinstance(frame['duration'], int) or frame['duration'] < 1:
            raise ValueError('frame duration must be a positive integer')
        for layer in layers:
            cel = frame['cels'][layer['id']]
            if len(cel) != width*height:
                raise ValueError('cel size does not match canvas')
            if any(not isinstance(value, int) or value < -1 or value >= len(palette) for value in cel):
                raise ValueError('cel contains an invalid palette index')
    return project


def pixel_quality(project, composites):
    """Report measurable pixel-grid issues; a finding never edits the artwork."""
    width, height = project['width'], project['height']
    rig = project.get('rig', {})
    micro = width <= 32 and height <= 32
    palette = [color.lower() for color in project['palette']]
    usage = [0] * len(palette)
    for frame in project['frames']:
        for layer in project['layers']:
            for index in frame['cels'][layer['id']]:
                if index >= 0:
                    usage[index] += 1
    duplicates = [[first, second] for first in range(len(palette))
                  for second in range(first + 1, len(palette))
                  if usage[first] and usage[second] and palette[first] == palette[second]]
    near_colors = []
    for first in range(len(palette)):
        if not usage[first]:
            continue
        a = tuple(int(palette[first][channel:channel+2], 16) for channel in (1, 3, 5))
        for second in range(first + 1, len(palette)):
            if not usage[second] or palette[first] == palette[second]:
                continue
            b = tuple(int(palette[second][channel:channel+2], 16) for channel in (1, 3, 5))
            if max(abs(a[channel] - b[channel]) for channel in range(3)) <= 10:
                near_colors.append([first, second])

    frame_findings = []
    masks = []
    for number, image in enumerate(composites, 1):
        raw = image.tobytes()
        mask = [raw[i+3] != 0 for i in range(0, len(raw), 4)]
        colors = [tuple(raw[i:i+4]) if mask[i//4] else None for i in range(0, len(raw), 4)] if micro else []
        masks.append(mask)
        isolated, diagonal_only, color_specks = [], [], []
        for index, color in enumerate(colors):
            if color is None:
                continue
            x, y = index % width, index // width
            direct = [(nx, ny) for nx, ny in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))
                      if 0 <= nx < width and 0 <= ny < height]
            diagonal = [(nx, ny) for nx, ny in ((x-1, y-1), (x+1, y-1),
                                               (x-1, y+1), (x+1, y+1))
                        if 0 <= nx < width and 0 <= ny < height]
            direct_opaque = any(mask[ny*width+nx] for nx, ny in direct)
            diagonal_opaque = any(mask[ny*width+nx] for nx, ny in diagonal)
            if not direct_opaque:
                (diagonal_only if diagonal_opaque else isolated).append([x, y])
            if not any(colors[ny*width+nx] == color for nx, ny in direct + diagonal):
                color_specks.append([x, y])
        outline = None
        outline_color = rig.get('outlineColor')
        if micro and isinstance(outline_color, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', outline_color):
            target = tuple(int(outline_color[i:i+2], 16) for i in (1, 3, 5))
            edge = []
            for index, color in enumerate(colors):
                if color is None:
                    continue
                x, y = index % width, index // width
                if any(not (0 <= nx < width and 0 <= ny < height) or not mask[ny*width+nx]
                       for nx, ny in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))):
                    edge.append(index)
            outline = {'edge_cells': len(edge),
                       'matching_edge_cells': sum(colors[i][:3] == target for i in edge)}
        frame_findings.append({'frame': number, 'isolated_opaque': isolated,
                               'diagonal_only_contacts': diagonal_only,
                               'single_color_cells': color_specks, 'outline': outline})

    attachment_findings = []
    layer_ids = {layer['id'] for layer in project['layers']}
    for attachment in rig.get('attachments', []):
        parent, child = attachment['parent'], attachment['child']
        gap = attachment.get('maxGap', 0)
        if parent not in layer_ids or child not in layer_ids or not isinstance(gap, int) or not 0 <= gap <= 3:
            raise ValueError('rig attachment needs known parent/child IDs and maxGap from 0 to 3')
        for frame_index, frame in enumerate(project['frames'], 1):
            parent_cel, child_cel = frame['cels'][parent], frame['cels'][child]
            parent_pixels = {i for i, value in enumerate(parent_cel) if value >= 0}
            child_pixels = [i for i, value in enumerate(child_cel) if value >= 0]
            if not parent_pixels or not child_pixels:
                attachment_findings.append({'frame': frame_index, 'parent': parent, 'child': child,
                                            'issue': 'empty-part'})
                continue
            reach = gap + 1
            touching = any((ny*width + nx) in parent_pixels
                           for i in child_pixels
                           for ny in range(max(0, i//width-reach), min(height, i//width+reach+1))
                           for nx in range(max(0, i%width-reach), min(width, i%width+reach+1)))
            if not touching:
                attachment_findings.append({'frame': frame_index, 'parent': parent, 'child': child,
                                            'issue': 'gap-exceeds-limit', 'max_gap': gap})

    transitions = []
    if len(masks) > 1:
        for index in range(len(masks)):
            if index == 0 and project.get('rig', {}).get('loop', True) is False:
                continue
            before = masks[index - 1]
            after = masks[index]
            layer_changes = {layer['id']: sum((a >= 0) != (b >= 0) for a, b in zip(
                project['frames'][index-1]['cels'][layer['id']],
                project['frames'][index]['cels'][layer['id']]))
                             for layer in project['layers']}
            transitions.append({'from_frame': index or len(masks), 'to_frame': index + 1,
                                'changed_alpha_cells': sum(a != b for a, b in zip(before, after)),
                                'changed_alpha_cells_by_layer': layer_changes,
                                'loop_seam': index == 0})
    return {'palette': {'used_colors': sum(count > 0 for count in usage),
                        'unused_indices': [index for index, count in enumerate(usage) if not count],
                        'duplicate_used_indices': duplicates,
                        'near_used_indices': near_colors},
            'frames': frame_findings, 'transitions': transitions,
            'attachments': attachment_findings,
            'micro_checks_applied': micro,
            'interpretation': 'Coordinates are review candidates, not automatic deletion targets.'}


def layer_image(project, frame, layer):
    width, height = project['width'], project['height']
    palette = [tuple(int(color[i:i+2], 16) for i in (1, 3, 5)) for color in project['palette']]
    pixels = bytearray(width*height*4)
    for i, index in enumerate(frame['cels'][layer['id']]):
        if index >= 0:
            pixels[i*4:i*4+4] = bytes((*palette[index], 255))
    return Image.frombytes('RGBA', (width, height), bytes(pixels))


def render_frame(project, frame):
    size = (project['width'], project['height'])
    source = Image.new('RGBA', size)
    parts = Image.new('RGBA', size)
    per_layer = {}
    for number, layer in enumerate(project['layers']):
        image = layer_image(project, frame, layer)
        per_layer[layer['id']] = image
        if not layer['visible']:
            continue
        source.alpha_composite(image)
        marker = Image.new('RGBA', size, layer.get('partColor', PART_COLORS[number % len(PART_COLORS)]))
        parts.paste(marker, (0, 0), image.getchannel('A'))
    return source, parts, per_layer


def geometry(image):
    alpha = image.getchannel('A')
    box = alpha.getbbox()
    if box is None:
        return {'bbox': None, 'center': None, 'opaque_pixels': 0}
    total_x = total_y = count = 0
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if alpha.getpixel((x, y)):
                total_x += x
                total_y += y
                count += 1
    return {'bbox': list(box), 'center': [round(total_x/count, 2), round(total_y/count, 2)],
            'opaque_pixels': count}


def find_layer(project, pattern, override):
    if override:
        match = next((layer for layer in project['layers'] if layer['id'] == override or
                      layer['name'].lower() == override.lower()), None)
        if match is None:
            raise ValueError(f'layer not found: {override}')
        return match
    return next((layer for layer in project['layers'] if re.search(pattern, layer['name'], re.I)), None)


def checker(size, tile=12):
    background = Image.new('RGB', size, '#f6f0e7')
    draw = ImageDraw.Draw(background)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x//tile+y//tile) % 2:
                draw.rectangle((x, y, x+tile-1, y+tile-1), fill='#e9dfd2')
    return background


def silhouette(image):
    shape = Image.new('RGBA', image.size, '#302838')
    shape.putalpha(image.getchannel('A'))
    return shape


def contact_pages(images, frames, out: Path, prefix: str, zoom: int, columns: int,
                  grid: bool = False, ground_y: int | None = None):
    width, height = images[0].size
    cell_w = width*zoom+24
    cell_h = height*zoom*(2 if grid else 1)+(68 if grid else 55)
    per_page = columns*4
    for start in range(0, len(images), per_page):
        group = images[start:start+per_page]
        rows = (len(group)+columns-1)//columns
        page = Image.new('RGB', (columns*cell_w+24, rows*cell_h+42), '#ebe3d9')
        draw = ImageDraw.Draw(page)
        draw.text((14, 12), f'{prefix.upper()}  /  FRAMES {start+1}-{start+len(group)}',
                  fill='#46342d', font=ImageFont.load_default())
        for offset, image in enumerate(group):
            index = start+offset
            x = 12+(offset % columns)*cell_w
            y = 38+(offset // columns)*cell_h
            draw.rounded_rectangle((x, y, x+cell_w-9, y+cell_h-9), radius=4,
                                   fill='#fbf7f0', outline='#cdb9a7')
            stage = checker((width*zoom, height*zoom))
            enlarged = image.resize(stage.size, Image.Resampling.NEAREST)
            stage.paste(enlarged, (0, 0), enlarged)
            page.paste(stage, (x+7, y+7))
            if grid:
                grid_stage = stage.convert('RGBA')
                overlay = Image.new('RGBA', grid_stage.size)
                marks = ImageDraw.Draw(overlay)
                for gx in range(0, grid_stage.width, zoom):
                    marks.line((gx, 0, gx, grid_stage.height-1), fill=(80, 101, 116, 55))
                for gy in range(0, grid_stage.height, zoom):
                    marks.line((0, gy, grid_stage.width-1, gy), fill=(80, 101, 116, 55))
                if ground_y is not None and 0 <= ground_y < height:
                    marks.line((0, (ground_y+1)*zoom-1, grid_stage.width-1,
                                (ground_y+1)*zoom-1), fill=(199, 83, 68, 180), width=2)
                grid_stage = Image.alpha_composite(grid_stage, overlay).convert('RGB')
                page.paste(grid_stage, (x+7, y+height*zoom+16))
            key = '  LIGHT KEY' if frames[index].get('light') else ''
            label_y = y+height*zoom*(2 if grid else 1)+(25 if grid else 14)
            draw.text((x+7, label_y), f'{index+1:02}  {frames[index]["duration"]} ms{key}',
                      fill='#765743', font=ImageFont.load_default())
        page.save(out/f'{prefix}-{start//per_page+1:02}.png')


def compare(project, composites, per_layers, head, body):
    width, height = project['width'], project['height']
    frames = project['frames']
    durations = [frame['duration'] for frame in frames]
    records = []
    warnings = []
    for index, image in enumerate(composites):
        item = {'frame': index+1, 'duration_ms': durations[index], **geometry(image)}
        for label, layer in (('head', head), ('body', body)):
            item[label] = geometry(per_layers[index][layer['id']]) if layer else None
        if item['opaque_pixels'] == 0:
            warnings.append(f'Frame {index+1} is blank.')
        if item['bbox'] and not project.get('rig', {}).get('fullBleed', False) and (
                item['bbox'][0] == 0 or item['bbox'][1] == 0 or
                item['bbox'][2] == width or item['bbox'][3] == height):
            warnings.append(f'Frame {index+1} touches the canvas edge; check for clipping.')
        if index:
            current, previous = image.tobytes(), composites[index-1].tobytes()
            changed = sum(current[p:p+4] != previous[p:p+4] for p in range(0, len(current), 4))
            item['changed_pixels_from_previous'] = changed
            if changed == 0:
                warnings.append(f'Frames {index} and {index+1} are identical; check whether the hold is intentional.')
            elif changed < max(2, width*height*.002):
                warnings.append(f'Frame {index+1} changes only {changed} pixels; check for a stalled pose.')
        if durations[index] > median(durations)*3:
            warnings.append(f'Frame {index+1} lasts much longer than the median frame.')
        if index and item['center'] and records[-1]['center']:
            distance = hypot(item['center'][0]-records[-1]['center'][0],
                             item['center'][1]-records[-1]['center'][1])
            if distance > max(4, min(width, height)*.15):
                warnings.append(f'Frame {index+1} shifts the whole sprite by {distance:.1f} pixels.')
        if index and head and body:
            current_head, current_body = item['head']['center'], item['body']['center']
            previous_head, previous_body = records[-1]['head']['center'], records[-1]['body']['center']
            if all(center is not None for center in (current_head, current_body, previous_head, previous_body)):
                relative_now = [current_head[i]-current_body[i] for i in (0, 1)]
                relative_prev = [previous_head[i]-previous_body[i] for i in (0, 1)]
                relative_jump = hypot(relative_now[0]-relative_prev[0], relative_now[1]-relative_prev[1])
                if relative_jump > max(2, min(width, height)*.08):
                    warnings.append(f'Frame {index+1} moves the head {relative_jump:.1f} pixels relative to the body.')
        records.append(item)
    if (len(composites) > 1 and project.get('rig', {}).get('loop', True) is not False
            and records[0]['center'] and records[-1]['center']):
        loop_jump = hypot(records[0]['center'][0]-records[-1]['center'][0],
                          records[0]['center'][1]-records[-1]['center'][1])
        if loop_jump > max(4, min(width, height)*.15):
            warnings.append(f'Last-to-first loop shifts the sprite by {loop_jump:.1f} pixels.')
    return {'project': project['name'], 'frame_count': len(frames),
            'head_layer': head['name'] if head else None, 'body_layer': body['name'] if body else None,
            'frames': records, 'warnings': warnings}


def review(args):
    project = load_project(args.project)
    rendered = [render_frame(project, frame) for frame in project['frames']]
    composites = [item[0] for item in rendered]
    parts = [item[1] for item in rendered]
    per_layers = [item[2] for item in rendered]
    head = find_layer(project, r'head|face|helmet|visor', args.head_layer)
    body = find_layer(project, r'body|torso|chest|cuirass|core', args.body_layer)
    out = args.output_dir
    if not args.force and out.exists() and any(out.iterdir()):
        raise FileExistsError('output directory contains files; choose a new directory or use --force')
    out.mkdir(parents=True, exist_ok=True)
    contact_pages(composites, project['frames'], out, 'source', args.zoom, args.columns)
    contact_pages(parts, project['frames'], out, 'parts', args.zoom, args.columns)
    contact_pages(composites, project['frames'], out, 'source-native', 1, args.columns)
    contact_pages(parts, project['frames'], out, 'parts-native', 1, args.columns)
    if args.grid:
        ground_y = project.get('rig', {}).get('groundY')
        contact_pages(composites, project['frames'], out, 'source-grid', args.zoom,
                      args.columns, grid=True, ground_y=ground_y)
        contact_pages(parts, project['frames'], out, 'parts-grid', args.zoom,
                      args.columns, grid=True, ground_y=ground_y)
    if project['width'] <= 32 and project['height'] <= 32:
        silhouettes = [silhouette(image) for image in composites]
        contact_pages(silhouettes, project['frames'], out, 'silhouette-native', 1, args.columns)
        contact_pages(silhouettes, project['frames'], out, 'silhouette', args.zoom, args.columns)
    if len(composites) > 1:
        durations = [frame['duration'] for frame in project['frames']]
        gif_options = {'loop': 0} if project.get('rig', {}).get('loop', True) is not False else {}
        composites[0].save(out/'playback-native.gif', save_all=True, append_images=composites[1:],
                           duration=durations, disposal=2, **gif_options)
        enlarged = [image.resize((image.width*args.zoom, image.height*args.zoom),
                                Image.Resampling.NEAREST) for image in composites]
        enlarged[0].save(out/'playback.gif', save_all=True, append_images=enlarged[1:],
                         duration=durations, disposal=2, **gif_options)
    report = compare(project, composites, per_layers, head, body)
    report['pixel_quality'] = pixel_quality(project, composites)
    for item in report['pixel_quality']['frames']:
        if item['isolated_opaque']:
            count = len(item['isolated_opaque'])
            report['warnings'].append(
                f"Frame {item['frame']} has {count} isolated opaque cell{'s' if count != 1 else ''}; inspect coordinates in pixel_quality.")
    for item in report['pixel_quality']['attachments']:
        report['warnings'].append(
            f"Frame {item['frame']} attachment {item['parent']} to {item['child']}: {item['issue']}.")
    (out/'motion-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'output_dir': str(out), 'frame_count': report['frame_count'],
                      'warnings': report['warnings']}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--zoom', type=int, default=5)
    parser.add_argument('--columns', type=int, default=4)
    parser.add_argument('--grid', action='store_true', help='add an enlarged pixel-grid panel below each frame')
    parser.add_argument('--head-layer', help='head layer ID or name; auto-detected otherwise')
    parser.add_argument('--body-layer', help='body layer ID or name; auto-detected otherwise')
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    if not args.project.is_file(): parser.error('project JSON does not exist')
    if not 1 <= args.zoom <= 12: parser.error('zoom must be 1 to 12')
    if not 1 <= args.columns <= 8: parser.error('columns must be 1 to 8')
    try:
        review(args)
    except (ValueError, KeyError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
