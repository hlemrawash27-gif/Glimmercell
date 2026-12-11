"""Build a clean local release candidate; never publish or recover deleted artwork."""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, re, shutil, zipfile

ROOT=Path(__file__).resolve().parents[1]
FILES=['README.md','BRAND.md','package.json','requirements.txt','.gitignore','.gitattributes','AGENTS.md','CONTRIBUTING.md','Open Glimmercell Studio.cmd','NOTICE.md']
DIRS=['src','studio','skills','test','examples','.github']
EXTRAS=['assets/logo.png','assets/logo-preview.png','scripts/package_release.py','scripts/showcase-selection.json','docs/getting-started.md','docs/studio.md','docs/studio.png']
EXCLUDED={'__pycache__','node_modules','.git','.pytest_cache'}

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def safe_name(value):
    if not isinstance(value,str) or not value or Path(value).name!=value or '/' in value or '\\' in value or value in {'.','..'}:
        raise ValueError(f'gallery entry must be a single filename: {value!r}')
    return value

def selected_files(gallery,selection):
    """Validate the complete selection before writing any showcase files."""
    gallery=Path(gallery).resolve();items=selection.get('items')
    if not isinstance(items,list) or not items:raise ValueError('selection needs a nonempty items list')
    selected=[];seen=set()
    for row in items:
        src=gallery/safe_name(row['source']);name=safe_name(row['destination'])
        if name.casefold() in seen:raise ValueError(f'duplicate destination: {name}')
        seen.add(name.casefold())
        if not src.is_file():raise FileNotFoundError(f'Selected gallery file is missing; update the selection rather than restoring it: {src.name}')
        if src.resolve().parent!=gallery:raise ValueError('gallery links must stay in the chosen gallery')
        if src.suffix.lower() not in {'.png','.gif'} or Path(name).suffix.lower()!=src.suffix.lower():raise ValueError('showcase entries must preserve PNG/GIF format')
        selected.append((src,name,str(row['title'])))
    return selected

def curate_gallery(gallery,selection,destination):
    selected=selected_files(gallery,selection);destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    entries=[]
    for src,name,title in selected:
        target=destination/name;shutil.copy2(src,target)
        entries.append({'file':name,'title':title,'sha256':digest(target),'bytes':target.stat().st_size,'status':'selected showcase sample','license':'MIT','creator':'hlemrawash'})
    manifest={'selection':selection['selection'],'items':entries,'newTrials':'Excluded until selected. File validity is separate from visual acceptance.'}
    (destination/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return manifest

def source_files(root):
    root=Path(root)
    result=[root/f for f in FILES+EXTRAS]
    if (root/'LICENSE').is_file():result.append(root/'LICENSE')
    for folder in DIRS:
        result.extend(p for p in (root/folder).rglob('*') if p.is_file() and not any(s in EXCLUDED for s in p.relative_to(root).parts) and p.suffix not in {'.pyc','.log'})
    for p in result:
        if not p.is_file():raise FileNotFoundError(p)
        if not p.resolve().is_relative_to(root.resolve()):raise ValueError(f'source link escapes repository: {p}')
    return sorted(set(result))

def check_links(root):
    broken=[];root=Path(root).resolve()
    for doc in root.rglob('*.md'):
        text=doc.read_text(encoding='utf-8')
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',text):
            target=target.strip('<>').split('#',1)[0]
            if not target or re.match(r'^[a-zA-Z][\w+.-]*:',target):continue
            path=(doc.parent/target).resolve()
            if not path.is_relative_to(root) or not path.exists():broken.append(f'{doc.relative_to(root)}: {target}')
    return broken

def build_release(root,gallery,selection,out):
    root=Path(root).resolve();out=Path(out).resolve()
    if out==root or root.is_relative_to(out):raise ValueError('output must not contain the source repository')
    if out.exists() and any(out.iterdir()):raise FileExistsError('choose an empty output directory; existing release files are never deleted')
    selected_files(gallery,selection) # fail before output creation when user-selected art is missing
    sources=source_files(root)
    stage=out/'Glimmercell';stage.mkdir(parents=True)
    for src in sources:
        target=stage/src.relative_to(root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
    curate_gallery(gallery,selection,stage/'docs'/'showcase')
    broken=check_links(stage)
    if broken:raise ValueError('broken packaged links:\n'+'\n'.join(broken))
    hashes={p.relative_to(stage).as_posix():digest(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    report={'format':'glimmercell/release-candidate/v1','files':hashes,
      'licenseStatus':'root LICENSE present; separate font notice retained' if (stage/'LICENSE').is_file() else 'Public license undecided; choose before publishing.',
      'showcase':'Explicit user-kept or user-accepted selection only. Unselected new trials excluded.',
      'excluded':['local drafts','unselected raw reference archives','rejected art','maintenance','history','caches'],'published':False}
    (stage/'release-manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    archive=out/'Glimmercell-release-candidate.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,PurePosixPath('Glimmercell')/p.relative_to(stage).as_posix())
    return {'folder':str(stage),'zip':str(archive),'fileCount':len(hashes)+1,'licenseStatus':report['licenseStatus'],'published':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gallery',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--selection',type=Path,default=ROOT/'scripts'/'showcase-selection.json')
    args=parser.parse_args()
    try:result=build_release(ROOT,args.gallery,json.loads(args.selection.read_text(encoding='utf-8')),args.output_dir)
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as error:parser.exit(1,str(error)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
