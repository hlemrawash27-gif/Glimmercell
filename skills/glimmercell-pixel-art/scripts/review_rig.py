"""Review declared pose skeletons without modifying art. Requires existing Pillow."""
from __future__ import annotations

import argparse
import json
from math import dist, isfinite
from pathlib import Path

from PIL import ImageDraw
from review_animation import load_project, render_frame, checker


def point(value):
    return (isinstance(value, list) and len(value) == 2
            and all(type(n) is int for n in value))


def number(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def inspect_rig(project):
    rig = project.get('rig', {}).get('skeleton')
    if not isinstance(rig, dict):
        raise ValueError('project needs rig.skeleton; see references/skeleton-review.md')
    joints, poses = rig.get('joints'), rig.get('poses')
    if not isinstance(joints, list) or not joints:
        raise ValueError('skeleton needs a nonempty joints list')
    ids = [j.get('id') for j in joints]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('joint IDs must be unique nonempty strings')
    lookup = {j['id']: j for j in joints}
    layers = {l['id'] for l in project['layers']}
    for j in joints:
        if not point(j.get('rest')) or j.get('side', 'center') not in ('near', 'far', 'center'):
            raise ValueError('joint needs integer rest [x,y] and side near/far/center')
        if not isinstance(j.get('layers', []), list) or any(l not in layers for l in j.get('layers', [])):
            raise ValueError('joint bindings must name existing layers')
        if type(j.get('radius', 1)) is not int or not 0 <= j.get('radius', 1) <= 2:
            raise ValueError('paint radius must be 0, 1 or 2 cells')
        visited = {j['id']}
        parent = j.get('parent')
        while parent is not None:
            if parent not in lookup or parent in visited:
                raise ValueError('joint parents must exist and form an acyclic hierarchy')
            visited.add(parent)
            parent = lookup[parent].get('parent')
        if j.get('parent') is not None:
            rest = dist(j['rest'], lookup[j['parent']]['rest'])
            lo, hi = j.get('minLength', max(0, rest-1)), j.get('maxLength', rest+1)
            if not number(lo) or not number(hi) or hi < lo:
                raise ValueError('invalid bone length range')
    count = len(project['frames'])
    if not isinstance(poses, list) or len(poses) != count:
        raise ValueError('skeleton needs exactly one complete pose per project frame')
    if any(not isinstance(p, dict) or set(p) != set(ids)
           or any(not point(v) for v in p.values()) for p in poses):
        raise ValueError('every pose must give every joint an integer [x,y]')
    offsets = rig.get('worldOffsets', [[0, 0] for _ in poses])
    if not isinstance(offsets, list) or len(offsets) != count or any(not point(p) for p in offsets):
        raise ValueError('worldOffsets needs one integer [x,y] per frame')
    findings = []
    width, height = project['width'], project['height']
    for f, pose in enumerate(poses):
        for j in joints:
            name = j['id']; x, y = pose[name]
            base = {'frame': f+1, 'joint': name, 'point': [x, y]}
            if not (0 <= x < width and 0 <= y < height):
                findings.append(dict(base, issue='joint-outside-canvas'))
            if j.get('parent') is not None:
                rest = dist(j['rest'], lookup[j['parent']]['rest'])
                length = dist(pose[name], pose[j['parent']])
                lo, hi = j.get('minLength', max(0, rest-1)), j.get('maxLength', rest+1)
                if not lo <= length <= hi:
                    findings.append(dict(base, issue='bone-length', length=round(length, 3), allowed=[lo, hi]))
            radius = j.get('radius', 1)
            for layer in j.get('layers', []):
                cel = project['frames'][f]['cels'][layer]
                if not any(cel[yy*width+xx] >= 0
                           for yy in range(max(0, y-radius), min(height, y+radius+1))
                           for xx in range(max(0, x-radius), min(width, x+radius+1))):
                    findings.append(dict(base, issue='missing-paint-at-joint', layer=layer))
    for pin in rig.get('contacts', []):
        frames, joint = pin.get('frames'), pin.get('joint')
        tolerance = pin.get('tolerance', 0)
        space = pin.get('space', 'canvas')
        if (joint not in lookup or not isinstance(frames, list) or len(frames) < 2
                or any(type(f) is not int or not 1 <= f <= count for f in frames)
                or len(set(frames)) != len(frames) or not number(tolerance)
                or space not in ('canvas', 'world')):
            raise ValueError('contact needs a joint, distinct 1-based frames, space, and nonnegative tolerance')
        if space == 'world' and 'worldOffsets' not in rig:
            raise ValueError('world contacts require explicit worldOffsets')
        def position(f):
            return [poses[f-1][joint][axis] + (offsets[f-1][axis] if space == 'world' else 0)
                    for axis in (0, 1)]
        anchor = position(frames[0])
        for f in frames[1:]:
            drift = dist(position(f), anchor)
            if drift > tolerance:
                findings.append({'frame': f, 'joint': joint, 'issue': 'support-drift',
                                 'space': space, 'distance': round(drift, 3)})
    return {'frame_count': count, 'joint_count': len(joints), 'findings': findings,
            'limits': 'Declared geometry and joint-local paint checks only; no automatic skinning, '
                      'anatomy inference, pixel repair, or proof of attractive motion.'}


def write_review(project, output, zoom=8, force=False):
    report = inspect_rig(project)
    output = Path(output)
    pages = (len(project['frames'])+15)//16
    paths = [output/'rig-report.json'] + [output/f'skeleton-{i+1:02}.png' for i in range(pages)]
    if not force and any(p.exists() for p in paths):
        raise FileExistsError('review output exists; choose a new folder or use --force')
    if not 2 <= zoom <= 16:
        raise ValueError('zoom must be between 2 and 16')
    output.mkdir(parents=True, exist_ok=True)
    skeleton = project['rig']['skeleton']
    colors = {'near': '#ffb34e', 'far': '#6dbbff', 'center': '#e95fbd'}
    w, h = project['width']*zoom, project['height']*zoom
    for page in range(pages):
        indices = list(range(page*16, min((page+1)*16, len(project['frames']))))
        sheet = checker((4*(w+8), ((len(indices)+3)//4)*(h+25)))
        draw = ImageDraw.Draw(sheet)
        for tile, f in enumerate(indices):
            ox, oy = (tile % 4)*(w+8), (tile//4)*(h+25)
            source = render_frame(project, project['frames'][f])[0]
            from PIL import Image
            source = source.resize((w, h), Image.Resampling.NEAREST)
            sheet.paste(source, (ox, oy), source)
            pose = skeleton['poses'][f]
            def screen(p): return (ox+p[0]*zoom+zoom//2, oy+p[1]*zoom+zoom//2)
            for j in skeleton['joints']:
                p = screen(pose[j['id']]); color = colors[j.get('side', 'center')]
                if j.get('parent') is not None:
                    draw.line([screen(pose[j['parent']]), p], fill=color, width=2)
                draw.ellipse((p[0]-2, p[1]-2, p[0]+2, p[1]+2), fill=color)
            draw.text((ox+2, oy+h+3), f"Frame {f+1}: {project['frames'][f]['duration']} ms", fill='#292333')
        sheet.save(paths[page+1])
    paths[0].write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--zoom', type=int, default=8)
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    try:
        report = write_review(load_project(args.project), args.output_dir, args.zoom, args.force)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f'Rig review failed: {error}\n')
    print(f"Reviewed {report['frame_count']} frames; {len(report['findings'])} findings. Inspect overlay and report.")


if __name__ == '__main__':
    main()
