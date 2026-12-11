"""Check declared effect lifetimes, contact paint and endings. Pillow only.

Review rig.effectTimeline or supply --plan plan.json. Never modifies art.
Exit 0: declared checks pass, 1: findings, 2: invalid input.
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw
from review_animation import load_project
from review_changes import exposure_timeline


def validate_plan(project, plan):
    if not isinstance(plan, dict) or plan.get('endState') not in ('empty', 'residue', 'loop'):
        raise ValueError('effect plan needs endState: empty, residue or loop')
    layers = {layer['id'] for layer in project['layers']}; count = len(project['frames'])
    tracks = plan.get('tracks')
    if not isinstance(tracks, list) or not tracks: raise ValueError('effect plan needs tracks')
    seen = set()
    def valid_frames(values):
        return isinstance(values, list) and all(type(i) is int and 1 <= i <= count for i in values) and len(set(values)) == len(values)
    for track in tracks:
        if not isinstance(track, dict) or track.get('layer') not in layers or track['layer'] in seen:
            raise ValueError('tracks must name distinct existing layer IDs')
        if not valid_frames(track.get('activeFrames')): raise ValueError('activeFrames needs distinct 1-based frames within the project')
        seen.add(track['layer'])
    events = plan.get('events', [])
    if not isinstance(events, list): raise ValueError('events must be a list')
    event_names = set()
    for event in events:
        if not isinstance(event, dict) or not isinstance(event.get('name'), str) or not event['name'] or not valid_frames([event.get('frame')]):
            raise ValueError('each event needs a name and a valid 1-based frame')
        if event['name'] in event_names: raise ValueError('event names must be unique')
        event_names.add(event['name'])
        if 'origin' in event:
            point = event['origin']; radius = event.get('radius', 0); bound = event.get('layers')
            if (not isinstance(point, list) or len(point) != 2 or any(type(n) is not int for n in point)
                    or not 0 <= point[0] < project['width'] or not 0 <= point[1] < project['height']
                    or type(radius) is not int or not 0 <= radius <= 3
                    or not isinstance(bound, list) or not bound or any(layer not in seen for layer in bound)
                    or len(set(bound)) != len(bound)):
                raise ValueError('event origin needs in-canvas [x,y], radius 0..3 and distinct tracked layer IDs')
    for track in tracks:
        if 'startEvent' in track and track['startEvent'] not in event_names:
            raise ValueError('track startEvent must name a declared event')
    if plan['endState'] == 'residue':
        residue = plan.get('residueLayers')
        if not isinstance(residue, list) or not residue or any(layer not in layers for layer in residue) or len(set(residue)) != len(residue):
            raise ValueError('residue ending needs distinct existing residueLayers')
    return plan


def inspect_effect(project, plan=None):
    plan = validate_plan(project, plan if plan is not None else project.get('rig', {}).get('effectTimeline'))
    width, height = project['width'], project['height']; frames = project['frames']
    visible = {layer['id'] for layer in project['layers'] if layer['visible']}
    findings, tracks = [], []
    timing = exposure_timeline(project)
    event_frames = {event['name']:event['frame'] for event in plan.get('events', [])}
    expected_loop = plan['endState'] == 'loop'
    if project.get('rig', {}).get('loop', True) != expected_loop:
        findings.append({'issue':'playback-mode-mismatch', 'expected_loop':expected_loop})
    for track in plan['tracks']:
        layer = track['layer']; expected = set(track['activeFrames'])
        counts = [sum(value >= 0 for value in frame['cels'][layer]) for frame in frames]
        actual = {i+1 for i, count in enumerate(counts) if count}
        if 'startEvent' in track:
            onset = event_frames[track['startEvent']]
            if not expected or min(expected) != onset or not actual or min(actual) != onset:
                findings.append({'issue':'event-onset-mismatch', 'layer':layer, 'event':track['startEvent'],
                                 'expected_frame':onset, 'first_actual_frame':min(actual) if actual else None})
        if layer not in visible: findings.append({'issue':'hidden-effect-track', 'layer':layer})
        for issue, values in [('missing-activity', expected-actual), ('unexpected-activity', actual-expected)]:
            if values: findings.append({'issue':issue, 'layer':layer, 'frames':sorted(values)})
        tracks.append({'layer':layer, 'expected_active_frames':sorted(expected), 'actual_active_frames':sorted(actual), 'painted_cells':counts})
    if not any(any(track['painted_cells']) for track in tracks): findings.append({'issue':'empty-effect'})
    events = []
    for event in plan.get('events', []):
        events.append({**event, 'start_ms':timing['frames'][event['frame']-1]['start_ms']})
        if 'origin' not in event: continue
        x, y = event['origin']; radius = event.get('radius', 0)
        for layer in event['layers']:
            cel = frames[event['frame']-1]['cels'][layer]
            if not any(cel[yy*width+xx] >= 0 for yy in range(max(0,y-radius), min(height,y+radius+1))
                       for xx in range(max(0,x-radius), min(width,x+radius+1))):
                findings.append({'issue':'missing-event-origin-paint', 'event':event['name'], 'frame':event['frame'], 'layer':layer, 'origin':[x,y]})
    final_active = {layer for layer in visible if any(value >= 0 for value in frames[-1]['cels'][layer])}
    if plan['endState'] == 'empty' and final_active:
        findings.append({'issue':'nonempty-ending', 'layers':sorted(final_active)})
    elif plan['endState'] == 'residue':
        approved = set(plan['residueLayers'])
        if final_active-approved: findings.append({'issue':'unexpected-ending-layer', 'layers':sorted(final_active-approved)})
        if approved-final_active: findings.append({'issue':'missing-residue', 'layers':sorted(approved-final_active)})
    return {'project':project.get('name', ''), 'passed':not findings, 'end_state':plan['endState'],
            'timing':timing, 'tracks':tracks, 'events':events, 'findings':findings,
            'untracked_layers':[layer['id'] for layer in project['layers'] if layer['id'] not in {track['layer'] for track in tracks}],
            'limits':'Declared timing/contact/ending checks only. Does not infer physics, judge design, detect all cuts, or prove a good explosion.'}


def write_effect_review(project, output, plan=None, force=False):
    report = inspect_effect(project, plan)
    out = Path(output)
    if out.exists() and any(out.iterdir()) and not force: raise FileExistsError('choose an empty review directory or use --force')
    out.mkdir(parents=True, exist_ok=True)
    image = Image.new('RGB', (1100, 110+55*len(report['tracks'])), '#fbf3e4'); draw = ImageDraw.Draw(image)
    draw.text((18,12), f"EFFECT TRACKS / {report['timing']['duration_ms']} ms / {report['end_state'].upper()}", fill='#142638')
    draw.text((18,32), 'Per track: planned activity above (blue), actual cel paint below (red). Event lines show declared onset.', fill='#142638')
    total = report['timing']['duration_ms']
    for row, track in enumerate(report['tracks']):
        y = 65+row*55; draw.text((18,y+5), track['layer'], fill='#142638')
        for frames, offset, color in [(track['expected_active_frames'],0,'#1f78c8'),(track['actual_active_frames'],17,'#e52d3f')]:
            draw.rectangle((180,y+offset,1080,y+offset+12), fill='#e9dfd0')
            for frame in frames:
                record = report['timing']['frames'][frame-1]
                a = 180+round(900*record['start_ms']/total); b = 180+round(900*record['end_ms']/total)
                draw.rectangle((a,y+offset,max(a,b-1),y+offset+12), fill=color)
    for event in report['events']:
        x = 180+round(900*event['start_ms']/total)
        draw.line((x,59,x,image.height-27),fill='#a86a22',width=1)
        draw.text((min(x+3,980),image.height-22),event['name'],fill='#142638')
    image.save(out/'effect-timing.png')
    (out/'effect-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path); parser.add_argument('--plan',type=Path)
    parser.add_argument('--output-dir',required=True,type=Path); parser.add_argument('--force',action='store_true')
    args=parser.parse_args()
    try:
        if any(path and path.resolve().parent == args.output_dir.resolve() for path in [args.project,args.plan]):
            raise ValueError('use a dedicated review subfolder separate from input files')
        plan=json.loads(args.plan.read_text(encoding='utf-8')) if args.plan else None
        report=write_effect_review(load_project(args.project),args.output_dir,plan,args.force)
    except (OSError,ValueError,KeyError,TypeError) as error: parser.exit(2,f'Effect review failed: {error}\n')
    print(f"Effect timeline: {'PASS' if report['passed'] else 'FINDINGS'}; {len(report['findings'])} findings. Artwork was not modified.")
    return 0 if report['passed'] else 1


if __name__=='__main__': raise SystemExit(main())
