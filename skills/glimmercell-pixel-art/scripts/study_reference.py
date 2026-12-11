"""Inspect a bundled CC0 native reference. Read-only, Pillow only, no network."""
from __future__ import annotations
import argparse,base64,hashlib,html,json
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw
from review_changes import cluster_summary
from review_animation import checker

LIBRARY=Path(__file__).resolve().parents[1]/'references'/'micro-library'

def load_study(library,study_id):
    root=Path(library).resolve();catalog=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
    matches=[s for s in catalog['studies'] if s['id']==study_id]
    if len(matches)!=1:raise ValueError(f'unknown or ambiguous study: {study_id}')
    study=matches[0];sources={s['id']:s for s in catalog['sources']}
    if not isinstance(study.get('studyPreviewDurationMs'),int) or not 20<=study['studyPreviewDurationMs']<=5000:raise ValueError('invalid study preview exposure')
    source=sources[study['source']]
    if source['license']!='CC0-1.0':raise ValueError('bundled study requires explicit CC0 provenance')
    images=[]
    for record in study['frames']:
        file=(root/record['file']).resolve()
        if not file.is_relative_to(root):raise ValueError('reference path escapes the library')
        data=file.read_bytes()
        if hashlib.sha256(data).hexdigest()!=record['sha256']:raise ValueError(f'reference hash mismatch: {record["file"]}')
        image=Image.open(file).convert('RGBA')
        if list(image.size)!=record['size'] or image.size!=(16,16):raise ValueError('reference is not the declared native 16x16')
        images.append(image)
    return catalog,study,source,images

def measure(image):
    raw=image.tobytes();px=[tuple(raw[i:i+4]) for i in range(0,len(raw),4)]
    counts=Counter(c[:3] for c in px if c[3]);colors=sorted(counts,key=lambda c:(-counts[c],c))
    lookup={c:i for i,c in enumerate(colors)};palette=['#%02X%02X%02X'%c for c in colors]
    cel=[lookup[c[:3]] if c[3] else -1 for c in px]
    rows=[]
    for y in range(image.height):
        spans=[];start=None
        for x in range(image.width+1):
            occupied=x<image.width and px[y*image.width+x][3]>0
            if occupied and start is None:start=x
            if not occupied and start is not None:spans.append([start,x-1]);start=None
        rows.append({'y':y,'opaque_spans_inclusive':spans})
    bounds=image.getchannel('A').getbbox()
    return {'size':list(image.size),'boundsXYXY':list(bounds) if bounds else None,'occupiedPixels':sum(counts.values()),
      'palette':[{'hex':h,'pixels':counts[c]} for c,h in zip(colors,palette)],'colorCount':len(colors),
      'partialAlphaPixels':sum(1 for c in px if 0<c[3]<255),'rows':rows,
      'sameColor4Connected':cluster_summary(cel,palette,image.width,image.height,4),
      'sameColor8Connected':cluster_summary(cel,palette,image.width,image.height,8),
      'silhouetteComponents4':cluster_summary([0 if c[3] else -1 for c in px],['#182033'],image.width,image.height,4)['components']}

def write_study(library,study_id,output,zoom=12,force=False):
    if not 1<=zoom<=20:raise ValueError('zoom must be 1..20')
    catalog,study,source,images=load_study(library,study_id)
    root=Path(library).resolve();output=Path(output).resolve()
    if output==root or output.is_relative_to(root):raise ValueError('write reviews outside the reference library')
    if output.exists() and any(output.iterdir()) and not force:raise FileExistsError('choose an empty review directory or use --force')
    output.mkdir(parents=True,exist_ok=True)
    metrics=[measure(im) for im in images]
    report={'study':study,'source':source,'frames':metrics,
      'interpretation':'Measured rows/colors/clusters do not infer anatomy or artistic quality. Study before constructing an original design; do not use these pixels as Glimmercell showcase art.'}
    cell=16*zoom;cols=min(4,len(images));board=Image.new('RGB',(cols*(cell+24),((len(images)+cols-1)//cols)*(cell*2+100)),'#f4ebdb');d=ImageDraw.Draw(board)
    for i,im in enumerate(images):
        x=(i%cols)*(cell+24)+12;y=(i//cols)*(cell*2+100)+24
        stage=checker((cell,cell));big=im.resize(stage.size,Image.Resampling.NEAREST);stage.paste(big,(0,0),big);board.paste(stage,(x,y))
        silhouette=Image.new('RGBA',(16,16),'#182033');silhouette.putalpha(im.getchannel('A'));big=silhouette.resize((cell,cell),Image.Resampling.NEAREST)
        board.paste(big,(x,y+cell+20),big)
        for t in range(17):
            d.line((x+t*zoom,y,x+t*zoom,y+cell),fill='#8a7f7340',width=1)
            d.line((x,y+t*zoom,x+cell,y+t*zoom),fill='#8a7f7340',width=1)
        d.text((x,y-18),f'{i+1} / native 16x16',fill='#182033')
        d.text((x,y+cell*2+30),f'{metrics[i]["occupiedPixels"]}px / {metrics[i]["colorCount"]} colors',fill='#182033')
    board.save(output/'construction.png')
    (output/'study-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    encoded=['data:image/png;base64,'+base64.b64encode((root/f['file']).read_bytes()).decode() for f in study['frames']]
    text=html.escape(study['title']);credit=html.escape(source['creator']);notes=''.join('<li>'+html.escape(n)+'</li>' for n in study['lessons'])
    page='''<!doctype html><meta charset="utf-8"><title>Native reference study</title><style>body{max-width:950px;margin:35px auto;background:#f4ebdb;color:#182033;font:16px system-ui}img,canvas{image-rendering:pixelated}.stage{display:flex;gap:40px;align-items:center;background:#d6d2c4;padding:20px;border-radius:14px}button{padding:10px;margin:12px 0;border-radius:8px}li{margin:10px}img{max-width:100%}</style>'''
    page+=f'<h1>{text}</h1><p>{credit} · CC0 reference · 16×16</p><div class="stage"><canvas id="big" width="256" height="256"></canvas><canvas id="native" width="16" height="16"></canvas></div><button id="play">Pause</button><p>Preview exposure is a study choice; no source timing is asserted.</p><ul>{notes}</ul><img src="construction.png"><p>Original Glimmercell designs must use their own silhouettes, clusters and palette choices.</p>'
    data=json.dumps({'images':encoded,'duration':study['studyPreviewDurationMs']}).replace('</','<\/')
    page+='<script>const data='+data+''',ims=data.images.map(src=>{const i=new Image();i.src=src;return i});let playing=true,t=0,last=performance.now();document.getElementById('play').onclick=()=>{playing=!playing;document.getElementById('play').textContent=playing?'Pause':'Play'};function tick(now){if(playing)t+=Math.max(0,now-last);last=now;const i=ims[Math.floor(t/data.duration)%ims.length];for(const id of ['big','native']){const c=document.getElementById(id),ctx=c.getContext('2d');ctx.clearRect(0,0,c.width,c.height);ctx.imageSmoothingEnabled=false;if(i&&i.naturalWidth)ctx.drawImage(i,0,0,c.width,c.height)}requestAnimationFrame(tick)}requestAnimationFrame(tick);</script>'''
    (output/'preview.html').write_text(page,encoding='utf-8')
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--list',action='store_true')
    parser.add_argument('--study');parser.add_argument('--library',type=Path,default=LIBRARY)
    parser.add_argument('--output-dir',type=Path);parser.add_argument('--zoom',type=int,default=12);parser.add_argument('--force',action='store_true');args=parser.parse_args()
    try:
        if args.list:
            catalog=json.loads((args.library/'catalog.json').read_text(encoding='utf-8'))
            print(json.dumps([{'id':s['id'],'category':s['category'],'view':s['view'],'frames':len(s['frames'])} for s in catalog['studies']],indent=2));return
        if not args.study or not args.output_dir:parser.error('use --list or --study ID --output-dir PATH')
        report=write_study(args.library,args.study,args.output_dir,args.zoom,args.force)
    except (ValueError,KeyError,OSError,TypeError) as error:parser.exit(2,f'Reference study failed: {error}\n')
    print(json.dumps({'study':args.study,'source':report['source']['creator'],'license':'CC0-1.0','frames':len(report['frames']),'report':str(args.output_dir/'study-report.json')},indent=2))

if __name__=='__main__':main()
