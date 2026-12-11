"""Cut a declared sheet without resizing/color-keying; preserve PNG/APNG alpha."""
from __future__ import annotations
import argparse
import json
import re
import shutil
from pathlib import Path
from PIL import Image


def integer(v):
    return type(v) is int


def plan(sheet, manifest, allow_non_native=False):
    cols, rows = manifest.get('columns'), manifest.get('rows')
    cell = manifest.get('cellSize')
    if not all(integer(v) and v > 0 for v in (cols, rows)) or not isinstance(cell, list) or len(cell) != 2 or not all(integer(v) and v > 0 for v in cell):
        raise ValueError('positive columns, rows and cellSize [width,height] required')
    expected = (cols*cell[0], rows*cell[1])
    if sheet.size != expected and not allow_non_native:
        raise ValueError(f'raw sheet {sheet.size} does not match native sheet {expected}; no resize performed')
    rects = manifest.get('rects')
    if rects is None:
        if sheet.width % cols or sheet.height % rows:
            raise ValueError('irregular dimensions require measured rects; boundaries will not be guessed')
        cw, ch = sheet.width//cols, sheet.height//rows
        rects = [[x*cw,y*ch,(x+1)*cw,(y+1)*ch] for y in range(rows) for x in range(cols)]
    if not isinstance(rects, list) or len(rects) != cols*rows:
        raise ValueError('rects needs one rectangle per sheet cell')
    for i, rect in enumerate(rects):
        if (not isinstance(rect, list) or len(rect) != 4 or not all(integer(v) for v in rect)
                or not 0 <= rect[0] < rect[2] <= sheet.width
                or not 0 <= rect[1] < rect[3] <= sheet.height):
            raise ValueError(f'invalid rectangle {i}')
        for prior in rects[:i]:
            if max(rect[0],prior[0]) < min(rect[2],prior[2]) and max(rect[1],prior[1]) < min(rect[3],prior[3]):
                raise ValueError('rectangles overlap')
    size = (max(r[2]-r[0] for r in rects), max(r[3]-r[1] for r in rects))
    native = sheet.size == expected and all((r[2]-r[0],r[3]-r[1]) == tuple(cell) for r in rects)
    if not native and not allow_non_native:
        raise ValueError('cuts do not match native cellSize')
    animations = manifest.get('animations')
    if not isinstance(animations, list) or not animations:
        raise ValueError('animations list is required')
    names = set()
    for a in animations:
        name, row, frames, durations = (a.get(k) for k in ('name','row','frames','durations'))
        if not isinstance(name,str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]*',name) or name in names:
            raise ValueError('animation names must be unique safe lowercase filenames')
        names.add(name)
        if not integer(row) or not 0 <= row < rows or not isinstance(frames,list) or not frames or any(not integer(f) or not 0 <= f < cols for f in frames):
            raise ValueError(f'{name}: invalid row or frame columns')
        if not isinstance(durations,list) or len(durations)!=len(frames) or any(not integer(d) or not 20 <= d <= 5000 for d in durations) or type(a.get('loop')) is not bool:
            raise ValueError(f'{name}: explicit loop and one duration (20–5000ms) per frame required')
    return rects, size, native


def make_project(name, frames, durations, loop, threshold=None):
    w,h=frames[0].size
    if max(w,h)>128 or len(frames)>120:
        return None,'canvas/frame count exceeds studio limits'
    pixels=[]
    for image in frames:
        raw=image.convert('RGBA').tobytes()
        pixels.append([tuple(raw[i:i+4]) for i in range(0,len(raw),4)])
    if threshold is None and any(p[3] not in (0,255) for frame in pixels for p in frame):
        return None,'partial alpha: PNG/APNG preserved; explicit alpha threshold needed for a derived cel project'
    cutoff=threshold if threshold is not None else 1
    colors=sorted({p[:3] for frame in pixels for p in frame if p[3]>=cutoff})
    if not colors:
        return None,'no opaque pixels after alpha selection'
    if len(colors)>64:
        return None,'palette exceeds 64 studio colors; no automatic quantization performed'
    index={c:i for i,c in enumerate(colors)}
    return dict(format='glimmercell/v1',name=name,width=w,height=h,
        palette=['#%02x%02x%02x'%c for c in colors],
        paletteLighting=dict(mode='locked',ramps=[]),
        layers=[dict(id='imported_pose',name='Imported flattened pose',visible=True,partColor='#e77564')],
        frames=[dict(duration=d,cels={'imported_pose':[index[p[:3]] if p[3]>=cutoff else -1 for p in frame]}) for frame,d in zip(pixels,durations)],
        light=dict(x=.25,y=.15,radius=.9,strength=.9,ambient=.8,dither=False,keyframed=False,type='radial',angle=45,spread=70,rim=.65),
        rig=dict(loop=loop)),None


def import_sheet(source, manifest, output, allow_non_native=False, alpha_threshold=None):
    source,output=Path(source),Path(output)
    if alpha_threshold is not None and (not integer(alpha_threshold) or not 1 <= alpha_threshold <= 255):
        raise ValueError('alpha threshold must be 1–255')
    with Image.open(source) as image:
        sheet=image.convert('RGBA')
    rects,size,native=plan(sheet,manifest,allow_non_native)
    alpha=sheet.getchannel('A');hist=alpha.histogram()
    if not hist[0]:
        raise ValueError('source has no alpha-zero background; PNG/RGBA alone is not transparency')
    corners=[alpha.getpixel(p) for p in [(0,0),(sheet.width-1,0),(0,sheet.height-1),(sheet.width-1,sheet.height-1)]]
    if any(corners):
        raise ValueError('sheet corners are not transparent; inspect backdrop/framing before cutting')
    if not any(hist[1:]):
        raise ValueError('source is entirely transparent')
    # Refuse existing contents: imports should remain reproducible and not leave stale cuts.
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('output folder is not empty; choose a new import folder')
    report=dict(source_size=list(sheet.size),requested_cell_size=manifest['cellSize'],
        exported_cell_size=list(size),native_grid_passed=native,
        status='draft: visual and playback review pending',
        transparent_pixels=hist[0],partial_alpha_pixels=sum(hist[1:255]),
        alpha_preserved_in_png=True,project_alpha_threshold=alpha_threshold,animations=[])
    output.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,output/'source-sheet.png')
    (output/'cuts.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    for a in manifest['animations']:
        out=output/a['name'];out.mkdir()
        frames=[];findings=[]
        for i,col in enumerate(a['frames']):
            box=rects[a['row']*manifest['columns']+col]
            crop=sheet.crop(box);frame=Image.new('RGBA',size);frame.paste(crop,(0,0))
            frame.save(out/f'{i:03}.png');frames.append(frame)
            bounds=frame.getbbox()
            if bounds is None:findings.append(dict(frame=i,issue='empty-frame'))
            elif bounds[0]==0 or bounds[1]==0 or bounds[2]==size[0] or bounds[3]==size[1]:
                findings.append(dict(frame=i,issue='touches-cell-edge',bounds=list(bounds)))
        # APNG preserves source alpha; no palette reduction or matte removal.
        frames[0].save(out/'animation.png',save_all=True,append_images=frames[1:],duration=a['durations'],loop=0 if a['loop'] else 1,disposal=0,blend=0)
        strip=Image.new('RGBA',(size[0]*len(frames),size[1]))
        for i,frame in enumerate(frames):strip.paste(frame,(i*size[0],0))
        strip.save(out/'sheet.png')
        (out/'timing.json').write_text(json.dumps(dict(durations=a['durations'],loop=a['loop'],frameSize=list(size)),indent=2))
        project,reason=make_project(a['name'],frames,a['durations'],a['loop'],alpha_threshold)
        if project:(out/'animation.glimmercell.json').write_text(json.dumps(project),encoding='utf-8')
        report['animations'].append(dict(name=a['name'],frames=len(frames),duration_ms=sum(a['durations']),loop=a['loop'],findings=findings,project_written=project is not None,project_skip_reason=reason))
    (output/'import-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet',type=Path)
    parser.add_argument('--manifest',required=True,type=Path)
    parser.add_argument('--output-dir',required=True,type=Path)
    parser.add_argument('--allow-non-native-draft',action='store_true')
    parser.add_argument('--alpha-threshold',type=int)
    args=parser.parse_args()
    try:
        report=import_sheet(args.sheet,json.loads(args.manifest.read_text(encoding='utf-8-sig')),args.output_dir,args.allow_non_native_draft,args.alpha_threshold)
    except (ValueError,TypeError,KeyError,OSError) as error:
        parser.exit(2,f'Import rejected: {error}\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
