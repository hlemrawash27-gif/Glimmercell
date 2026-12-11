"""Original 64x64 Sakura cut: native curves, separate echo/core/petals, locked pinks."""
from pathlib import Path
from PIL import Image,ImageDraw
import math,json,base64

ROOT=Path(__file__).resolve().parent
PAL=json.loads((ROOT/'palette.json').read_text())
RGB=[tuple(bytes.fromhex(c[1:])) for c in PAL]
W=H=64
IDS=['echo_ribbon','cut_body','hot_edge','petals']
PARTS=['#6bc3bd','#ec8b65','#ffdd76','#b794d0']
TIMES=[50,30,30,40,50,50,60,60,70,70,80,80,90,100,360]
PATH=[(7,51),(9,22),(34,7),(57,11)]
ECHO=[(13,53),(26,35),(47,41),(58,19)]
STAGES={1:[(0,.20,2)],2:[(0,.48,5)],3:[(0,.85,8)],4:[(0,1,10)],
 5:[(.15,1,8)],6:[(.35,1,6)],7:[(.52,.73,3),(.80,1,3)],
 8:[(.70,.81,2),(.90,1,1)],9:[(.89,.96,1)]}

def blank():return Image.new('RGBA',(64,64))
def poly(im,pts,c):ImageDraw.Draw(im).polygon([(round(x),round(y)) for x,y in pts],fill=RGB[c]+(255,))
def bezier(path,t):
    a,b,c,d=path;v=1-t
    return(v**3*a[0]+3*v*v*t*b[0]+3*v*t*t*c[0]+t**3*d[0],
           v**3*a[1]+3*v*v*t*b[1]+3*v*t*t*c[1]+t**3*d[1])
def ribbon(im,path,start,end,width,color,low=-.5,high=.5,span=(0,1)):
    if end<=start:return
    left=[];right=[]
    for i in range(101):
        u=span[0]+(span[1]-span[0])*i/100;t=start+(end-start)*u
        x,y=bezier(path,t);a=bezier(path,max(0,t-.002));b=bezier(path,min(1,t+.002))
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy) or 1
        nx,ny=dy/length,-dx/length
        size=width*math.sin(math.pi*u)**.7*(.65+.35*t)
        left.append((x+nx*size*low,y+ny*size*low));right.append((x+nx*size*high,y+ny*size*high))
    poly(im,left+right[::-1],color)

PETAL=[
 '.3.3.',
 '23333',
 '23343',
 '.234.',
 '..2..',
]
def petal_pose(age):
    im=Image.new('RGBA',(5,5))
    for y,row in enumerate(PETAL):
        for x,c in enumerate(row):
            if c!='.':im.putpixel((x,y),RGB[int(c)]+(255,))
    # Whole-cell quarter turns; an edge-on authored shape gives a narrower in-between.
    key=(age//2)%4
    if key==1:
        im=Image.new('RGBA',(5,5))
        for y,row in enumerate(['..3..','..33.','.234.','.23..','..2..']):
            for x,c in enumerate(row):
                if c!='.':im.putpixel((x,y),RGB[int(c)]+(255,))
    elif key==2:im=im.transpose(Image.Transpose.ROTATE_90)
    elif key==3:im=im.transpose(Image.Transpose.ROTATE_180)
    return im

def render(f):
    out={k:blank() for k in IDS}
    for a,b,w in STAGES.get(f,[]):
        ribbon(out['cut_body'],PATH,a,b,w,1 if f>=7 else 2)
        if f<=7:ribbon(out['cut_body'],PATH,a,b,w,3 if f<=6 else 2,low=.04,high=.5,span=(.05,.98))
        if f<=6:
            ribbon(out['hot_edge'],PATH,a,b,w,4,low=.32,high=.49,span=(.14,.97))
            if 2<=f<=5:ribbon(out['hot_edge'],PATH,a,b,w,5,low=.43,high=.5,span=(.38,.90))
    if 3<=f<=8:
        start,end=[(0,.25),(0,.60),(.05,.95),(.20,1),(.45,1),(.70,1)][f-3]
        ribbon(out['echo_ribbon'],ECHO,start,end,2.4 if f<7 else 1.2,1 if f<7 else 0)
        if f<7:ribbon(out['echo_ribbon'],ECHO,start,end,2.4,3,low=.1,high=.5,span=(.1,.95))
    # Release positions and drift belong to the same rising cut, not random scatter.
    for birth,x,y,vx,vy,life in [(4,37,17,.9,.25,8),(5,29,25,1.2,.7,8),(6,46,19,.5,.7,7),(7,20,35,1.,.5,7)]:
        age=f-birth
        if age<0 or age>=life:continue
        x=round(x+vx*age);y=round(y+vy*age+.045*age*age)
        if age>=life-2:
            # End as a short curved pink fragment, then empty; no RGB/alpha fade.
            ImageDraw.Draw(out['petals']).line([(x,y),(x+1,y+1),(x+2,y)],fill=RGB[2 if age==life-2 else 1]+(255,),width=1)
        else:
            p=petal_pose(age);out['petals'].alpha_composite(p,(x-2,y-2))
    return out

def pixels(im):
    raw=im.tobytes();return [tuple(raw[i:i+4]) for i in range(0,len(raw),4)]
def composite(parts,inspection=False):
    im=blank()
    for i,(k,p) in enumerate(parts.items()):
        if inspection:
            q=Image.new('RGBA',p.size,PARTS[i]);q.putalpha(p.getchannel('A'));im.alpha_composite(q)
        else:im.alpha_composite(p)
    return im
def gif(images,path,scale=1,loop=False):
    palette=[0,0,0]+[v for rgb in RGB for v in rgb]+[0]*(768-3-3*len(RGB));frames=[]
    for im in images:
        p=Image.new('P',im.size);p.putpalette(palette);p.putdata([RGB.index(c[:3])+1 if c[3] else 0 for c in pixels(im)])
        if scale>1:p=p.resize((64*scale,64*scale),Image.Resampling.NEAREST)
        frames.append(p)
    args={'loop':0} if loop else {}
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=TIMES,transparency=0,disposal=2,optimize=False,**args)

def main():
    frames=[render(i) for i in range(len(TIMES))];images=[composite(p) for p in frames]
    lookup={rgb:i for i,rgb in enumerate(RGB)}
    def cel(im):return [lookup[c[:3]] if c[3] else -1 for c in pixels(im)]
    plan={'endState':'empty','tracks':[
      {'layer':'echo_ribbon','activeFrames':list(range(4,10))},
      {'layer':'cut_body','activeFrames':list(range(2,11)),'startEvent':'onset'},
      {'layer':'hot_edge','activeFrames':list(range(2,8)),'startEvent':'onset'},
      {'layer':'petals','activeFrames':list(range(5,15))}],
      'events':[{'name':'onset','frame':2},{'name':'peak','frame':5},{'name':'petal_release','frame':5}]}
    light={'x':.65,'y':.22,'radius':.7,'strength':0,'ambient':1,'dither':False,'keyframed':False,'type':'form','angle':315,'spread':70,'rim':.65}
    project={'format':'glimmercell/v1','name':'Sakura silk slash','width':64,'height':64,'palette':PAL,
      'paletteLighting':{'mode':'locked','ramps':[list(range(6))]},
      'layers':[{'id':k,'name':k.replace('_',' ').title(),'visible':True,'partColor':PARTS[i]} for i,k in enumerate(IDS)],
      'frames':[{'duration':t,'cels':{k:cel(im) for k,im in p.items()}} for t,p in zip(TIMES,frames)],
      'light':light,'rig':{'loop':False,'origin':[31,32],'effectTimeline':plan}}
    encoded=[];parts_encoded=[];sheet=Image.new('RGBA',(64*len(images),64))
    for i,(im,p) in enumerate(zip(images,frames)):
        folder=ROOT/'frames';folder.mkdir(exist_ok=True);file=folder/f'{i:02}.png';im.save(file);sheet.paste(im,(64*i,0))
        encoded.append('data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode())
        import io
        buffer=io.BytesIO();composite(p,True).save(buffer,format='PNG');parts_encoded.append('data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode())
        for k,layer in p.items():
            folder=ROOT/'layers'/k;folder.mkdir(parents=True,exist_ok=True);layer.save(folder/f'{i:02}.png')
    (ROOT/'sakura.glimmercell.json').write_text(json.dumps(project),encoding='utf-8')
    (ROOT/'timing.json').write_text(json.dumps({'size':[64,64],'durations':TIMES,'loop':False,'effectTimeline':plan},indent=2))
    sheet.save(ROOT/'sakura-sheet.png');images[4].save(ROOT/'peak.png')
    gif(images,ROOT/'sakura.gif');gif(images,ROOT/'sakura-6x.gif',6,True)
    board=Image.new('RGB',(5*264,3*288),'#201b2c');d=ImageDraw.Draw(board)
    for i,im in enumerate(images):
        x=(i%5)*264;y=(i//5)*288;big=im.resize((256,256),Image.Resampling.NEAREST);board.paste(big,(x,y),big)
        d.text((x+8,y+264),f'{i+1:02} / {TIMES[i]}ms',fill='#fff2f8')
    board.save(ROOT/'contact.png')
    palette=Image.new('RGB',(900,108),'#fff6e8');d=ImageDraw.Draw(palette)
    for i,c in enumerate(PAL):
        d.rectangle((i*150,0,i*150+149,72),fill=c);d.text((i*150+38,84),c,fill='#241d2b')
    palette.save(ROOT/'palette-preview.png')
    template=(ROOT/'viewer.html').read_text(encoding='utf-8')
    (ROOT/'preview.html').write_text(template.replace('__DATA__',json.dumps({'frames':encoded,'parts':parts_encoded,'durations':TIMES,'palette':PAL})),encoding='utf-8')
    print('Sakura: 15 native 64x64 exposures, four layers, six locked colors.')

if __name__=='__main__':main()
