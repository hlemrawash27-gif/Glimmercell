"""Original phase/lifetime study, not a finished VFX pack. Existing Pillow only."""
import argparse
import base64
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE = ['#3b120c','#b82916','#ff6a1a','#ffd94a','#fff4b8','#30204a','#584276','#8a65ad']
DURATIONS = [60,30,40,50,50,60,60,70,80,90,100,110,120,130,140,150,160,220]
FLAME_SHAPES = [
    [(24,46),(25,40),(22,35),(28,37),(31,30),(34,37),(39,35),(36,42),(39,46)],
    [(17,46),(21,37),(17,31),(25,32),(26,22),(32,28),(37,20),(38,31),(46,29),(41,39),(45,46)],
    [(12,46),(18,36),(14,27),(23,29),(20,18),(29,23),(34,14),(38,25),(47,21),(44,33),(51,37),(44,47)],
    [(12,45),(16,35),(13,29),(23,31),(25,23),(30,27),(35,18),(40,28),(47,25),(45,35),(50,40),(44,46)],
    [(15,43),(18,34),(24,36),(23,27),(28,30),(33,23),(37,32),(44,29),(43,39),(37,44)],
    [(17,39),(20,32),(25,34),(29,27),(32,34),(39,29),(42,35),(37,40),(28,39),(23,42)],
    [(18,35),(22,29),(26,32),(29,27),(32,31),(29,36),(24,34),(22,38)],
    [(20,31),(23,27),(26,30),(24,34),(21,33)]
]
SMOKE = [
    [(22,31,8,6),(33,27,10,7),(43,32,7,6)],
    [(19,28,9,8),(31,23,12,9),(44,28,10,8)],
    [(18,25,10,8),(30,18,12,10),(44,23,11,8)],
    [(16,22,10,9),(29,16,12,9),(44,20,12,9)],
    [(15,20,10,9),(29,13,12,9),(46,17,12,9)],
    [(15,18,10,9),(28,12,10,8),(46,15,10,8)],
    [(13,16,9,7),(27,10,9,7),(46,13,9,7)],
    [(12,14,8,7),(26,9,8,6),(47,11,8,6)],
    [(11,13,6,6),(25,8,6,5),(47,10,6,5)],
    [(10,11,4,4),(24,7,4,4),(47,9,4,4)],
    [(9,10,2,2),(24,6,2,2),(47,8,2,2)]
]


def blank(): return Image.new('RGBA',(64,64))
def poly(image,points,index): ImageDraw.Draw(image).polygon(points,fill=PALETTE[index])


def render(frame):
    parts={name:blank() for name in ['smoke','shock','flame','flash','debris']}
    if frame in (2,3):
        radius=6 if frame==2 else 12
        points=[]
        for n in range(16):
            angle=n*math.pi/8; r=radius if n%2==0 else radius*.36
            points.append((round(30+math.cos(angle)*r),round(44+math.sin(angle)*r*.8)))
        poly(parts['flash'],points,4 if frame==2 else 3)
        ImageDraw.Draw(parts['flash']).rectangle((29,43,31,45),fill=PALETTE[4])
    if 3<=frame<=7:
        radius=[5,10,16,21,26][frame-3]; draw=ImageDraw.Draw(parts['shock'])
        arcs=[(-170,-10),(10,80),(100,170)] if frame<6 else [(-165,-115),(-75,-18),(25,65),(112,155)]
        for first,last in arcs:
            points=[(round(30+radius*math.cos(math.radians(a))),round(44+radius*.24*math.sin(math.radians(a)))) for a in range(first,last+1,5)]
            draw.line(points,fill=PALETTE[3 if frame<6 else 2],width=2 if frame<6 else 1)
    if 3<=frame<=10:
        shape=FLAME_SHAPES[frame-3]; poly(parts['flame'],shape,1 if frame>=8 else 2)
        flame_mask=parts['flame'].getchannel('A')
        # Separate hand-shaped heat planes follow the asymmetric tongues.
        if frame<=6:
            poly(parts['flame'],[(23,44),(26,35),(26,30),(31,35),(35,25),(37,35),(40,41),(35,45)],3)
            poly(parts['flame'],[(28,43),(30,37),(33,34),(35,40),(33,44)],4)
        elif frame==7:
            poly(parts['flame'],[(24,40),(27,35),(29,36),(32,30),(34,35),(31,40)],3)
        elif frame==8:
            poly(parts['flame'],[(21,37),(23,33),(26,36),(25,39)],2)
            poly(parts['flame'],[(34,34),(38,31),(39,35),(36,37)],3)
        elif frame==9:
            poly(parts['flame'],[(21,31),(23,30),(24,33),(22,35)],2)
            poly(parts['flame'],[(29,29),(31,27),(32,30),(30,32)],2)
        else:
            poly(parts['flame'],[(21,29),(23,28),(24,30),(22,32)],2)
        parts['flame'].putalpha(flame_mask)
    if 7<=frame<=17:
        for index,(x,y,w,h) in enumerate(SMOKE[frame-7]):
            puff=blank()
            poly(puff,[(x-w,y),(x-w+2,y-h+2),(x-1,y-h),(x+w-2,y-h+1),(x+w,y-1),
                (x+w-1,y+h-2),(x+2,y+h),(x-w+2,y+h-1)],5 if frame>=14 else 6)
            puff_mask=puff.getchannel('A')
            if frame<=12:
                poly(puff,[(x-w+3,y-1),(x-w+4,y-h+3),(x,y-h+1),(x+w-3,y-h+3),(x+1,y-1)],7 if frame<=9 else 6)
            puff.putalpha(puff_mask)
            # Distinct breakup pockets appear as the puffs roll away from each other.
            if 10<=frame<=14:
                cut=ImageDraw.Draw(puff); cut.polygon([(x+1,y+1),(x+4,y),(x+5,y+3),(x+2,y+4)],fill=(0,0,0,0))
            parts['smoke'].alpha_composite(puff)
    if 4<=frame<=14:
        age=frame-4
        debris=[(-1.8,-2.8,11),(-1.1,-3.5,8),(.7,-3.8,10),(1.6,-3.0,11),(2.0,-2.1,7)]
        for i,(vx,vy,life) in enumerate(debris):
            if age>=life: continue
            x=round(30+vx*(age+1)); y=round(43+vy*(age+1)+.18*(age+1)**2)
            size=2 if age<4 else 1
            ImageDraw.Draw(parts['debris']).rectangle((x,y,x+size-1,y+size-1),fill=PALETTE[3 if age<3 else 2 if age<6 else 0])
    return parts


def composite(parts):
    image=blank()
    for layer in parts.values(): image.alpha_composite(layer)
    return image


def build_project(frames):
    lookup={tuple(bytes.fromhex(color[1:])):i for i,color in enumerate(PALETTE)}
    def cel(image):
        raw=image.tobytes(); return [lookup[tuple(raw[i:i+3])] if raw[i+3] else -1 for i in range(0,len(raw),4)]
    plan={'endState':'empty','tracks':[{'layer':name,'activeFrames':list(range(first,last+1))} for name,first,last in
        [('flash',2,3),('shock',3,7),('flame',3,10),('smoke',7,17),('debris',4,14)]],
        'events':[{'name':'contact','frame':2,'origin':[30,44],'layers':['flash'],'radius':0},
                  {'name':'bloom','frame':5},{'name':'cooling','frame':11}]}
    plan['tracks'][0]['startEvent']='contact'
    light={'x':30/64,'y':44/64,'radius':.75,'strength':0,'ambient':1,'dither':False,'keyframed':True}
    project={'format':'glimmercell/v1','name':'Impact lifetime study','width':64,'height':64,'palette':PALETTE,
        'paletteLighting':{'mode':'locked','ramps':[[0,1,2,3,4],[5,6,7]]},
        'layers':[{'id':name,'name':name,'visible':True} for name in frames[0]],
        'frames':[{'duration':duration,'cels':{name:cel(image) for name,image in parts.items()}} for parts,duration in zip(frames,DURATIONS)],
        'light':light,'rig':{'loop':False,'effectTimeline':plan}}
    for frame,x,y,strength in [(1,30,44,0),(2,30,44,1.4),(5,32,31,1.0),(10,25,29,.25),(18,25,29,0)]:
        project['frames'][frame-1]['light']={**light,'x':x/64,'y':y/64,'strength':strength}
    return project


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--output-dir',type=Path,required=True); parser.add_argument('--force',action='store_true'); args=parser.parse_args()
    out=args.output_dir
    if out.exists() and any(path.name!='asset.brief.md' for path in out.iterdir()) and not args.force: parser.error('choose an empty study directory or use --force')
    out.mkdir(parents=True,exist_ok=True)
    brief=out/'asset.brief.md'
    if not brief.exists(): brief.write_text('# Original effect timing study\n\nCode-first 64x64 impact, five independent tracks: flash, shock, flame, smoke, debris. Contact at [30,44]; asymmetric bloom then outward/upward breakup and slower cooling smoke. Blank opening and empty one-shot ending are intentional. Palette locked before drawing; hard alpha, no outline, no random jitter or RGB fade. Source observation: Saint11 Explosion.gif, studied for independent phase timing; no reference pixels copied. This is an instructional fixture, not a visual-quality benchmark or finished asset.\n')
    lock=out/'palette.json'
    if lock.exists() and json.loads(lock.read_text())!=PALETTE: raise ValueError('approved palette differs; revise the lock deliberately before drawing')
    lock.write_text(json.dumps(PALETTE),encoding='utf-8')
    frames=[render(frame) for frame in range(1,19)]; project=build_project(frames)
    images=[composite(parts) for parts in frames]; sheet=Image.new('RGBA',(64*len(images),64)); encoded=[]
    for i,(image,parts) in enumerate(zip(images,frames)):
        path=out/f'frame-{i:02}.png'; image.save(path); sheet.paste(image,(i*64,0))
        encoded.append('data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode())
        for name,part in parts.items():
            folder=out/'layers'/name; folder.mkdir(parents=True,exist_ok=True); part.save(folder/f'frame-{i:02}.png')
    sheet.save(out/'sheet.png'); (out/'impact.glimmercell.json').write_text(json.dumps(project),encoding='utf-8')
    (out/'timing.json').write_text(json.dumps({'durations':DURATIONS,'loop':False,'effectTimeline':project['rig']['effectTimeline']},indent=2))
    template=Path(__file__).with_name('viewer.html').read_text(encoding='utf-8')
    data={'frames':encoded,'durations':DURATIONS,'plan':project['rig']['effectTimeline']}
    (out/'preview.html').write_text(template.replace('__STUDY__',json.dumps(data)),encoding='utf-8')
    print('Built one original 18-exposure, five-track effect timing study with explicit one-shot ending.')


if __name__=='__main__': main()
