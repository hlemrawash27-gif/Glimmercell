"""Original native-grid teaching studies; Pillow only, no reference pixels/presets.

python build_studies.py --output-dir output/micro-craft-01
Study outputs are instructional comparisons, not a finished game-art pack.
"""
from pathlib import Path
import argparse
import base64
import json
from PIL import Image, ImageDraw

COLORS = ['#142c4c', '#1f78c8', '#4de2ff', '#e6ffff', '#a52b24', '#ff5938', '#f4b85b', '#fff0b6']


def layer(size):
    return Image.new('RGBA', (size, size))


def cells(image, x, y, rows, legend):
    for dy, row in enumerate(rows):
        for dx, symbol in enumerate(row):
            if symbol != '.': image.putpixel((x + dx, y + dy), tuple(bytes.fromhex(COLORS[legend[symbol]][1:])) + (255,))


def rect(image, bounds, index):
    ImageDraw.Draw(image).rectangle(bounds, fill=COLORS[index])


def polygon(image, points, index):
    ImageDraw.Draw(image).polygon(points, fill=COLORS[index])


def composite(parts):
    image = layer(next(iter(parts.values())).width)
    for part in parts.values(): image.alpha_composite(part)
    return image


def source_cases():
    cases = []
    parts = {name: layer(8) for name in ['handle', 'glass', 'frame']}
    cells(parts['handle'], 2, 0, ['.gg.', 'g..g', '....'], {'g': 6})
    cells(parts['glass'], 2, 2, ['bbb.', 'bcbb', 'bcb.', 'bbb.'], {'b': 1, 'c': 3})
    cells(parts['frame'], 1, 2, ['ggggg', '.....', '.....', '.....', '.ggg.', 'ggggg'], {'g': 6})
    good = composite(parts); bad = good.copy(); bad.putpixel((7, 0), tuple(bytes.fromhex(COLORS[3][1:])) + (255,))
    cases.append(('lantern-8', parts, bad, 'Remove the detached glint at (7,0); keep the handle opening.'))

    parts = {name: layer(16) for name in ['far_leg', 'torso', 'head', 'scarf', 'near_leg', 'near_arm']}
    rect(parts['far_leg'], (5, 10, 6, 13), 0); rect(parts['far_leg'], (4, 14, 6, 14), 0)
    cells(parts['torso'], 5, 7, ['BBB', 'CBB', 'CBB', 'BBB', 'BBB'], {'B': 1, 'C': 2})
    cells(parts['head'], 5, 2, ['.BBB..', 'BBBBB.', 'BHHBH.', '.HHHHH', '.HHHH.'], {'B': 1, 'H': 6})
    parts['head'].putpixel((8, 5), tuple(bytes.fromhex(COLORS[0][1:])) + (255,))
    cells(parts['scarf'], 2, 6, ['rr....', '.rrrrr', '...RRR', '.....R'], {'r': 4, 'R': 5})
    rect(parts['near_leg'], (8, 11, 9, 13), 1); rect(parts['near_leg'], (8, 14, 10, 14), 0)
    cells(parts['near_arm'], 8, 8, ['BC', 'BC', '.H', '.H'], {'B': 1, 'C': 2, 'H': 6})
    good = composite(parts); bad = good.copy()
    for x in range(16): bad.putpixel((x, 7), (0, 0, 0, 0))
    rect(bad, (7, 12, 7, 14), 1)
    cases.append(('scout-16', parts, bad, 'Restore neck/shoulder row y=7; reopen the stance gap at x=7,y=12..14.'))

    parts = {name: layer(24) for name in ['shaft', 'blade', 'binding']}
    cells(parts['shaft'], 11, 9, ['gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg', 'gg'], {'g': 6})
    polygon(parts['blade'], [(6, 3), (11, 4), (13, 5), (18, 4), (18, 9), (16, 12), (12, 10), (8, 10), (5, 8)], 1)
    polygon(parts['blade'], [(6, 3), (11, 4), (13, 5), (17, 5), (15, 7), (8, 7), (5, 6)], 2)
    cells(parts['blade'], 5, 6, ['L...', 'L...', '.LL.'], {'L': 3})
    rect(parts['binding'], (10, 10, 13, 11), 4); rect(parts['binding'], (11, 12, 12, 12), 5)
    good = composite(parts); bad = good.copy()
    rect(bad, (11, 12, 12, 13), 0)
    for y in (12, 13):
        for x in (11, 12): bad.putpixel((x, y), (0, 0, 0, 0))
    cases.append(('hatchet-24', parts, bad, 'Restore shaft cells (11..12,12..13) beneath the binding; keep blade planes distinct.'))

    parts = {name: layer(32) for name in ['rock']}
    outline = [(4, 23), (6, 13), (11, 6), (21, 4), (27, 11), (29, 23), (24, 28), (10, 28)]
    polygon(parts['rock'], outline, 0)
    polygon(parts['rock'], [(6, 13), (11, 6), (21, 4), (24, 11), (20, 18), (10, 21), (4, 23)], 1)
    polygon(parts['rock'], [(11, 6), (21, 4), (24, 11), (16, 13), (8, 12)], 2)
    cells(parts['rock'], 13, 6, ['..LLL', 'LLL..'], {'L': 3})
    good = composite(parts)
    # Counterexample: concentric alpha erosions ignore the authored planes/light.
    bad = good.copy(); mask = good.getchannel('A')
    for y in range(32):
        for x in range(32):
            if not mask.getpixel((x, y)): continue
            distance = min(max(abs(x - a), abs(y - b)) for b in range(32) for a in range(32) if not mask.getpixel((a, b)))
            bad.putpixel((x, y), tuple(bytes.fromhex(COLORS[min(3, (distance - 1) // 2)][1:])) + (255,))
    cases.append(('rock-32', parts, bad, 'Replace concentric bands with top, front and side planes; place the glint on the lit facet.'))
    return cases


def project_for(name, parts, poses=None):
    size = next(iter(parts.values())).width
    palette = {tuple(bytes.fromhex(color[1:])): i for i, color in enumerate(COLORS)}
    def cel(image):
        raw = image.tobytes()
        return [palette[tuple(raw[i:i + 3])] if raw[i + 3] else -1 for i in range(0, len(raw), 4)]
    poses = poses or [parts]
    return {'format': 'glimmercell/v1', 'name': name, 'width': size, 'height': size,
            'palette': COLORS, 'paletteLighting': {'mode': 'locked', 'ramps': [[0, 1, 2, 3], [4, 5], [6, 7]]},
            'layers': [{'id': key, 'name': key.replace('_', ' '), 'visible': True} for key in parts],
            'frames': [{'duration': duration, 'cels': {key: cel(image) for key, image in pose.items()}}
                       for pose, duration in zip(poses, [180, 140, 180, 220] if len(poses) == 4 else [120])],
            'light': {'x': 0.2, 'y': 0.1, 'radius': 1, 'strength': 1, 'ambient': 0.7, 'dither': False},
            'rig': {'loop': True, 'groundY': composite(parts).getbbox()[3] - 1}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    if args.output_dir.exists() and any(args.output_dir.iterdir()) and not args.force:
        parser.error('choose an empty output directory or use --force')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    page = Image.new('RGB', (1040, 1110), '#f8f0df'); draw = ImageDraw.Draw(page)
    draw.text((24, 16), 'ORIGINAL MICRO STUDIES / FLAT BLOCKING / BROKEN COUNTEREXAMPLE / REPAIRED', fill='#142c4c')
    records = []; idle_frames = []
    for row, (name, parts, bad, repair) in enumerate(source_cases()):
        good = composite(parts); size = good.width
        flat_parts = {}
        for key, image in parts.items():
            flat = Image.new('RGBA', image.size, COLORS[1]); flat.putalpha(image.getchannel('A')); flat_parts[key] = flat
        flat = composite(flat_parts)
        for stage, image in [('flat', flat), ('broken', bad), ('repaired', good)]:
            image.save(args.output_dir / f'{name}-{stage}.png')
        poses = None
        if size == 16:
            poses = []
            for phase in (0, 1, 1, 0):
                pose = {key: image.copy() for key, image in parts.items()}
                # Chest highlights move within existing torso paint; feet/head/alpha do not move.
                for x, y in ((5, 8), (5, 9)):
                    pose['torso'].putpixel((x, y), tuple(bytes.fromhex(COLORS[1][1:])) + (255,))
                for x, y in ((5, 9 + phase), (6, 9 + phase)):
                    pose['torso'].putpixel((x, y), tuple(bytes.fromhex(COLORS[2][1:])) + (255,))
                poses.append(pose)
            idle_frames = [composite(pose) for pose in poses]
            assert all(image.getchannel('A').tobytes() == good.getchannel('A').tobytes() for image in idle_frames)
        project = project_for(name, parts, poses)
        for index, image in enumerate(idle_frames if size == 16 else [good]): image.save(args.output_dir / f'{name}-frame-{index:02}.png')
        # Lock contains only the colors actually approved for this case, shared across its frames.
        used = sorted({value for frame in project['frames'] for cel in frame['cels'].values() for value in cel if value >= 0})
        (args.output_dir / f'{name}-palette.json').write_text(json.dumps([COLORS[index] for index in used]), encoding='utf-8')
        # Remove unused entries and remap all cels/ramps to keep the editable project within the same lock.
        remap = {old: new for new, old in enumerate(used)}
        project['palette'] = [COLORS[index] for index in used]
        project['paletteLighting']['ramps'] = [[remap[index] for index in ramp if index in remap] for ramp in project['paletteLighting']['ramps']]
        project['paletteLighting']['ramps'] = [ramp for ramp in project['paletteLighting']['ramps'] if ramp]
        for frame in project['frames']:
            for key, cel in frame['cels'].items(): frame['cels'][key] = [remap[value] if value >= 0 else -1 for value in cel]
        (args.output_dir / f'{name}.glimmercell.json').write_text(json.dumps(project), encoding='utf-8')
        y = 48 + row * 260
        draw.text((24, y), f'{size} x {size} / {name}', fill='#142c4c')
        for col, image in enumerate([flat, bad, good]):
            x = 180 + col * 275; scale = 192 // size
            draw.rectangle((x, y + 20, x + 250, y + 220), fill='#172638')
            zoomed = image.resize((size * scale, size * scale), Image.Resampling.NEAREST)
            page.paste(zoomed, (x + 28, y + 24), zoomed)
            draw.text((x, y + 225), ['FLAT', 'BROKEN', 'REPAIRED'][col], fill='#142c4c')
        draw.text((24, y + 35), 'Native:', fill='#142c4c'); page.paste(good, (24, y + 60), good)
        records.append({'name': name, 'size': size, 'repair': repair, 'colors': len(used),
                        'purpose': 'Instructional source, not a finished game-art pack.'})
    page.save(args.output_dir / 'construction-repairs.png')
    (args.output_dir / 'study-index.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    encoded = []
    for i in range(4): encoded.append('data:image/png;base64,' + base64.b64encode((args.output_dir / f'scout-16-frame-{i:02}.png').read_bytes()).decode())
    html = '''<!doctype html><meta charset="utf-8"><title>Stable silhouette motion study</title>
<style>body{background:#f8f0df;color:#142c4c;font:16px system-ui;max-width:1040px;width:calc(100% - 40px);margin:40px auto}canvas{image-rendering:pixelated;background:#172638;margin:20px}button{padding:10px;border-radius:8px;border:1px solid #b57c2a;background:#fff4b8}.comparison{overflow:auto}img{max-width:none;image-rendering:pixelated}</style>
<h1>Original micro construction studies</h1><p>Native 16×16 and 8× nearest-neighbor playback. This is a stable-silhouette shade-motion exercise. The head, feet and every alpha cell stay fixed.</p>
<canvas width="16" height="16" id="native"></canvas><canvas width="128" height="128" id="zoom"></canvas><button id="pause">Pause</button>
<p>Inspect the chest highlight changing within the torso. This is a building block for subtle motion; it is not a complete breathing or locomotion animation.</p><div class="comparison"><img src="construction-repairs.png" alt="Original flat, broken and repaired pixel studies"></div>
<script>const urls=URLS,images=urls.map(url=>{const image=new Image;image.src=url;return image}),durations=[180,140,180,220];let time=0,last=performance.now(),running=true,frame=0;pause.onclick=()=>{running=!running;pause.textContent=running?'Pause':'Play'};function tick(now){if(running)time+=now-last;last=now;let t=time%720;frame=0;while(t>=durations[frame]&&frame<3)t-=durations[frame++];for(const id of ['native','zoom']){const c=document.getElementById(id),ctx=c.getContext('2d');ctx.clearRect(0,0,c.width,c.height);ctx.imageSmoothingEnabled=false;if(images[frame].complete)ctx.drawImage(images[frame],0,0,c.width,c.height)}requestAnimationFrame(tick)}requestAnimationFrame(tick)</script>'''.replace('URLS', json.dumps(encoded))
    (args.output_dir / 'preview.html').write_text(html, encoding='utf-8')
    print('Built four original native-grid construction studies and one four-frame stable-silhouette motion exercise.')


if __name__ == '__main__': main()
