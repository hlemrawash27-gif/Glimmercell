"""Original walk/run and traveling-wave studies. Pillow only, no borrowed pixels.

python build_studies.py --output-dir output/motion-craft-01
These are editable educational sources, not sprite presets or a physics engine.
"""
import argparse
import base64
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

COURIER = ['#142638', '#1f69bd', '#45cbff', '#d78a43', '#ffd27a', '#fff0b6', '#71132d', '#e52d3f', '#ff7748', '#47304c']
CAPE = ['#3b0c28', '#a81432', '#ed3044', '#ff8652', '#ffdc91']

# Each side keeps its own hip/knee/ankle throughout crossings. x right, y down.
# dy, near ankle, near knee, far ankle, far knee, phase.
WALK = [
    (0, (16,21), (14,18), (8,21), (8,18), 'near contact / double support'),
    (1, (14,21), (13,18), (8,18), (8,16), 'near down / far lift'),
    (0, (12,21), (12,18), (11,18), (9,16), 'far passing'),
    (-1,(10,21), (11,18), (15,19), (13,16), 'near up / far reach'),
    (0, (8,21), (8,18), (16,21), (14,18), 'far contact / double support'),
    (1, (8,18), (8,16), (14,21), (13,18), 'far down / near lift'),
    (0, (11,18), (9,16), (12,21), (12,18), 'near passing'),
    (-1,(15,19), (13,16), (10,21), (11,18), 'far up / near reach')]
RUN = [
    (1, (17,21), (15,18), (7,18), (8,15), 'near contact'),
    (1, (15,21), (13,18), (9,16), (8,15), 'near compression'),
    (0, (13,21), (12,18), (13,17), (12,14), 'near push / far drive'),
    (-1,(8,18), (9,15), (18,19), (15,16), 'flight / far reach'),
    (1, (7,18), (8,15), (17,21), (15,18), 'far contact'),
    (1, (9,16), (8,15), (15,21), (13,18), 'far compression'),
    (0, (13,17), (12,14), (13,21), (12,18), 'far push / near drive'),
    (-1,(18,19), (15,16), (8,18), (9,15), 'flight / near reach')]


def blank(size): return Image.new('RGBA', (size, size))


def poly(image, points, color): ImageDraw.Draw(image).polygon(points, fill=color)


def box(image, bounds, color): ImageDraw.Draw(image).rectangle(bounds, fill=color)


def beam(image, a, b, color, width=2.4):
    dx, dy = b[0] - a[0], b[1] - a[1]; length = max(1, math.hypot(dx, dy))
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    poly(image, [(round(a[0]+nx), round(a[1]+ny)), (round(b[0]+nx), round(b[1]+ny)),
                 (round(b[0]-nx), round(b[1]-ny)), (round(a[0]-nx), round(a[1]-ny))], color)


def composite(parts):
    image = blank(next(iter(parts.values())).width)
    for part in parts.values(): image.alpha_composite(part)
    return image


def courier_pose(spec, frame, running):
    dy, na, nk, fa, fk, phase = spec; lean = (2 if frame % 4 == 3 else 1) if running else 0
    parts = {name: blank(24) for name in ['scarf', 'far_arm', 'far_leg', 'torso', 'head', 'near_leg', 'near_arm']}
    chest = lean + (1 if running else 0)
    root = [11+lean, 14+dy]; nh, fh = [12+lean, 14+dy], [10+lean, 14+dy]
    # Ankles/knees are authored in the fixed action cell; never move planted feet with torso bob.
    def leg(name, hip, knee, ankle, far):
        beam(parts[name], hip, knee, COURIER[0 if far else 1], 2.4)
        beam(parts[name], knee, ankle, COURIER[0 if far else 1], 2.0)
        box(parts[name], (ankle[0]-1, ankle[1], ankle[0]+2, ankle[1]+1), COURIER[9])
        if not far:
            # Short consistent plane, not a second border around the limb.
            x, y = knee; box(parts[name], (x, y-1, x, y), COURIER[2])
    leg('far_leg', fh, fk, fa, True); leg('near_leg', nh, nk, na, False)
    poly(parts['torso'], [(9+chest,9+dy),(13+chest,9+dy),(14+lean,14+dy),(12+lean,15+dy),(9+lean,15+dy)], COURIER[1])
    poly(parts['torso'], [(9+chest,10+dy),(10+chest,10+dy),(10+lean,14+dy),(9+lean,15+dy)], COURIER[0])
    box(parts['torso'], (11+chest,10+dy,12+chest,11+dy), COURIER[2])
    rows = ['..BBBB..','.BCCBBB.','BCCBBBB.','BBBSSS..','.SSSDS..','.SSSSSS.','..SSSS..','..SSS...']
    colors = {'B':1, 'C':2, 'S':4, 'D':0}
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if symbol != '.': parts['head'].putpixel((8+chest+x, 2+dy+y), tuple(bytes.fromhex(COURIER[colors[symbol]][1:]))+(255,))
    # Root is behind the neck; tail lags a phase without dragging the torso.
    tip_y = 11 + dy + [0,0,1,1,0,0,-1,-1][frame]
    poly(parts['scarf'], [(11+chest,9+dy),(10+chest,11+dy),(5,tip_y+1),(4,tip_y),(8,9+dy)], COURIER[6])
    beam(parts['scarf'], (10+chest,9+dy), (6,tip_y), COURIER[7], 1.4)
    wrist_x = ([7,9,13,17,18,16,11,8] if running else [8,9,12,15,16,15,12,9])[frame]
    wrist_y = ([13,14,13,10,10,11,13,14] if running else [15,15,16,14,13,14,16,15])[frame]
    nw = [wrist_x+lean, wrist_y+dy]; fw = [24-wrist_x, 25-wrist_y+dy]
    ns, fs = [13+chest,10+dy], [10+chest,10+dy]
    ne = [round((ns[0]+nw[0])/2), 12+dy]; fe = [round((fs[0]+fw[0])/2), (11 if running else 12)+dy]
    for name, shoulder, elbow, wrist, far in [('far_arm',fs,fe,fw,True), ('near_arm',ns,ne,nw,False)]:
        beam(parts[name], shoulder, elbow, COURIER[0 if far else 1], 2.0)
        beam(parts[name], elbow, wrist, COURIER[0 if far else 1], 2.0)
        box(parts[name], (wrist[0],wrist[1],wrist[0]+1,wrist[1]+1), COURIER[3 if far else 4])
    pose = {'root':root, 'neck':[11+chest,9+dy], 'hip_near':nh, 'knee_near':list(nk), 'ankle_near':list(na),
            'hip_far':fh, 'knee_far':list(fk), 'ankle_far':list(fa), 'shoulder_near':ns, 'elbow_near':ne,
            'wrist_near':nw, 'shoulder_far':fs, 'elbow_far':fe, 'wrist_far':fw}
    return parts, pose, phase


def courier_rig(poses, phases, running):
    bindings = {'root':['torso'], 'neck':['head','torso']}
    joints = []
    for name in poses[0]:
        parent = None if name == 'root' else 'root'
        side = 'near' if name.endswith('near') else 'far' if name.endswith('far') else 'center'
        layers = bindings.get(name, [])
        if name.startswith('hip_'): layers = ['torso', side+'_leg']
        if name.startswith('knee_'): parent = 'hip_'+side; layers = [side+'_leg']
        if name.startswith('ankle_'): parent = 'knee_'+side; layers = [side+'_leg']
        if name.startswith('shoulder_'): layers = ['torso', side+'_arm']
        if name.startswith('elbow_'): parent = 'shoulder_'+side; layers = [side+'_arm']
        if name.startswith('wrist_'): parent = 'elbow_'+side; layers = [side+'_arm']
        # Projected lengths deliberately vary during compression and foreshortening.
        lo, hi = (0, 3) if name.startswith('hip_') else (1, 8)
        joints.append({'id':name, 'parent':parent, 'rest':poses[0][name], 'side':side,
                       'layers':layers, 'radius':1, 'minLength':lo, 'maxLength':hi})
    contacts = [{'joint':'ankle_near', 'frames':[1,2,3] if running else [1,2,3,4,5], 'space':'world', 'tolerance':0},
                {'joint':'ankle_far', 'frames':[5,6,7] if running else [5,6,7,8], 'space':'world', 'tolerance':0}]
    return {'loop':True, 'groundY':22,
            'cycleTravel':[16,0], 'phaseLabels':phases,
            'attachments':[{'parent':'torso','child':name,'maxGap':0} for name in ['head','near_leg','far_leg','near_arm','far_arm','scarf']],
            'skeleton':{'joints':joints, 'poses':poses, 'contacts':contacts, 'worldOffsets':[[2*i,0] for i in range(8)]}}


def cape_pose(frame):
    phase = 2*math.pi*frame/12; parts = {'cloth':blank(32), 'clasp':blank(32)}; bounds = []
    for y in range(6,28):
        t = (y-6)/21
        center = 24 - 12*t + 2.5*t*math.sin(2*math.pi*1.2*t-phase)
        span = 3 + 14*t + 1.2*t*math.sin(2*math.pi*t-phase)
        left, right = round(center-span/2), round(center+span/2)
        if y <= 7: left, right = 23, 25
        bounds.append([y,left,right])
        fold = .38+.15*math.sin(2*math.pi*1.2*t-phase)
        for x in range(left,right+1):
            u = (x-left)/max(1,right-left)
            color = 1 if u < fold else 2
            if abs(u-fold) < .10 and .28 < t < .82: color = 0
            if fold+.16 < u < fold+.35 and .22 < t < .72: color = 3
            parts['cloth'].putpixel((x,y), tuple(bytes.fromhex(CAPE[color][1:]))+(255,))
    box(parts['clasp'], (24,6,25,7), CAPE[4])
    return parts, bounds


def make_project(name, palette, material_ramps, frames, durations, rig):
    size = next(iter(frames[0].values())).width
    lookup = {tuple(bytes.fromhex(color[1:])):i for i,color in enumerate(palette)}
    def cel(image):
        pixels=image.tobytes()
        return [lookup[tuple(pixels[i:i+3])] if pixels[i+3] else -1 for i in range(0,len(pixels),4)]
    return {'format':'glimmercell/v1','name':name,'width':size,'height':size,'palette':palette,
            'paletteLighting':{'mode':'locked','ramps':material_ramps},
            'layers':[{'id':key,'name':key.replace('_',' '),'visible':True} for key in frames[0]],
            'frames':[{'duration':duration,'cels':{key:cel(image) for key,image in parts.items()}}
                      for parts,duration in zip(frames,durations)],
            'light':{'x':.2,'y':.1,'radius':1,'strength':1,'ambient':.7,'dither':False},'rig':rig}


def export_case(out, name, palette, frames, durations, project):
    folder=out/name; folder.mkdir(exist_ok=True)
    composites=[composite(parts) for parts in frames]
    for i,(image,parts) in enumerate(zip(composites,frames)):
        image.save(folder/f'frame-{i:02}.png')
        for key,part in parts.items():
            layer_dir=folder/'layers'/key; layer_dir.mkdir(parents=True,exist_ok=True); part.save(layer_dir/f'frame-{i:02}.png')
    sheet=Image.new('RGBA',(composites[0].width*len(frames),composites[0].height))
    for i,image in enumerate(composites): sheet.paste(image,(i*image.width,0))
    sheet.save(folder/'sheet.png')
    (folder/f'{name}.glimmercell.json').write_text(json.dumps(project),encoding='utf-8')
    (folder/'palette.json').write_text(json.dumps(palette),encoding='utf-8')
    (folder/'timing.json').write_text(json.dumps({'durations':durations,'loop':True},indent=2))
    return {'id':name,'size':composites[0].width,'durations':durations,
            'frames':['data:image/png;base64,'+base64.b64encode((folder/f'frame-{i:02}.png').read_bytes()).decode() for i in range(len(frames))],
            'phases':project['rig'].get('phaseLabels',[]),'travel':project['rig'].get('cycleTravel',[0,0])[0]}


def write_preview(out, data):
    html = Path(__file__).with_name('viewer.html').read_text(encoding='utf-8').replace('__STUDIES__', json.dumps(data))
    (out / 'preview.html').write_text(html, encoding='utf-8')


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--output-dir',type=Path,required=True); parser.add_argument('--force',action='store_true'); args=parser.parse_args()
    out=args.output_dir
    if out.exists() and any(p.name!='asset.brief.md' for p in out.iterdir()) and not args.force: parser.error('choose an empty output directory or use --force')
    out.mkdir(parents=True,exist_ok=True)
    if not (out/'asset.brief.md').exists(): (out/'asset.brief.md').write_text('# Original motion teaching studies\n\nCode-first layered 24x24 courier walk/run and independent 32x32 red cape. Preserve support, near/far identity, fixed cloth attachment and native palette. Study key poses and traveling waves from the SLYNYRD links in references/motion-studies.md; no reference pixels are reused.\n')
    for name,colors in [('courier',COURIER),('cape',CAPE)]:
        lock=out/f'{name}-palette.json'
        if lock.exists() and json.loads(lock.read_text())!=colors: raise ValueError('palette differs from pre-approved lock; revise deliberately before drawing')
        lock.write_text(json.dumps(colors),encoding='utf-8')
    data=[]
    for name,specs,running,duration in [('walk',WALK,False,110),('run',RUN,True,80)]:
        frames=[]; poses=[]; phases=[]
        for i,spec in enumerate(specs):
            parts,pose,phase=courier_pose(spec,i,running); frames.append(parts); poses.append(pose); phases.append(phase)
        durations=[duration]*8
        project=make_project(name,COURIER,[[0,1,2],[3,4,5],[6,7,8],[9]],frames,durations,courier_rig(poses,phases,running))
        data.append(export_case(out,name,COURIER,frames,durations,project))
    frames=[]; bounds=[]
    for i in range(12):
        parts,rows=cape_pose(i); frames.append(parts); bounds.append(rows)
    project=make_project('cape',CAPE,[[0,1,2,3],[4]],frames,[90]*12,{'loop':True,'pinnedCells':[[24,6],[25,6]],'waveRows':bounds,
        'attachments':[{'parent':'clasp','child':'cloth','maxGap':0}]})
    data.append(export_case(out,'cape',CAPE,frames,[90]*12,project))
    write_preview(out,data)
    (out/'manifest.json').write_text(json.dumps([{k:v for k,v in item.items() if k!='frames'} for item in data],indent=2))
    print('Built layered 24x24 walk/run studies and a 32x32 twelve-phase cape wave.')


if __name__=='__main__': main()
