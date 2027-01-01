"""Recover the Blender project and full 16-bit RGB sequence from anonymous GitHub Release assets.
Python 3.11+, install numpy and imagecodecs for frame restoration. --project-only uses the standard library.
"""
import argparse,hashlib,csv,zipfile,sys,os,urllib.request,shutil,time,platform
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pixels(a):
 assert a.shape==(1080,1920,3) and a.dtype.name=='uint16'
 return hashlib.sha256(a.astype('<u2',copy=False).tobytes()).hexdigest()
def recover(seq,dst,idx):
 import imagecodecs as ic
 import numpy as np
 recovered=0
 with zipfile.ZipFile(seq) as z:
  for name in z.namelist():
   assert name.endswith('.jxl') and '..' not in name and '\\' not in name and ':' not in name and not name.startswith('/')
   key=name[:-4]+'.png'
   digest=idx[key]
   p=dst/key;p.parent.mkdir(exist_ok=True,parents=True)
   if p.exists():
    assert pixels(ic.png_decode(p.read_bytes()))==digest,key
    continue
   a=ic.jpegxl_decode(z.read(name),numthreads=3)
   assert pixels(a)==digest,key
   raw=ic.png_encode(a,level=2,filter=16)
   assert pixels(ic.png_decode(raw))==digest
   tmp=p.with_suffix('.partial');tmp.write_bytes(raw);tmp.replace(p);recovered+=1
 return recovered
def fetch(path,url,size,expected):
 assert url.startswith('https://github.com/wsd465/') and url.endswith('.zip')
 tmp=path.with_suffix('.partial')
 for attempt in range(4):
  try:
   with urllib.request.urlopen(url,timeout=220) as src,tmp.open('wb') as out:
    shutil.copyfileobj(src,out,1024**2)
   assert tmp.stat().st_size==size and sha(tmp)==expected
   tmp.replace(path)
   return
  except (OSError,AssertionError):
   if attempt==3:raise
   time.sleep(3*(attempt+1))
def read_csv(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))[1:]
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--archives',type=Path,default=Path('Packages'))
 parser.add_argument('--dest',type=Path,default=Path('Recovered'))
 parser.add_argument('--download',action='store_true')
 parser.add_argument('--project-only',action='store_true')
 parser.add_argument('--verify-only',action='store_true')
 a=parser.parse_args()
 work=Path(__file__).resolve().parent;rows=read_csv(work/'downloads.csv')
 assert rows and len(rows)==len(set(r[0] for r in rows))
 idx={k:h for k,h in read_csv(work/'pixels.csv')}
 target=a.dest.resolve();a.archives.mkdir(exist_ok=True,parents=True)
 count=size=frames=0
 fragments={}
 print('Python',platform.python_version(),platform.system(),platform.machine())
 if not a.project_only and not a.verify_only:
  import imagecodecs,numpy
  print('imagecodecs',imagecodecs.__version__,'numpy',numpy.__version__)
 for name,n,digest,url,kind in rows:
  if a.project_only and kind=='sequence':continue
  assert Path(name).name==name and kind in ['sequence','project','film','cache']
  p=a.archives/name
  if a.download and not p.exists():fetch(p,url,int(n),digest)
  assert p.stat().st_size==int(n) and sha(p)==digest,name
  count+=1;size+=int(n)
  if a.verify_only:continue
  if kind=='sequence':frames+=recover(p,target,idx)
  else:
   with zipfile.ZipFile(p) as z:
    for info in z.infolist():
     key=info.filename
     assert key.split('/')[0] in ('SORT','COCOA') and not any(s in key for s in ['..','\\',':'])
     if '/.volumes/' in key:
      rel=key.replace('/.volumes/','/').rsplit('.chunk',1)[0]
      q=target/rel
      assert q.resolve().is_relative_to(target)
      q.parent.mkdir(exist_ok=True,parents=True)
      fragments.setdefault(q,[]).append((key,p))
      continue
     q=target/key
     assert q.resolve().is_relative_to(target)
     if q.exists():
      assert q.is_file() and sha(q)==hashlib.sha256(z.read(info)).hexdigest(),key
     else:z.extract(info,target)
  print('OK',name,flush=True)
 print('SHA256 OK',count,'archives',size,'bytes')
 for q,members in fragments.items():
  temporary=q.with_suffix(q.suffix+'.partial')
  with temporary.open('wb') as out:
   for key,p in sorted(members):
    with zipfile.ZipFile(p) as z,z.open(key) as part:shutil.copyfileobj(part,out,1024**2)
  if q.exists():
   assert sha(q)==sha(temporary)
   temporary.unlink()
  else:temporary.replace(q)
 if not a.project_only and not a.verify_only:
  assert all((target/k).is_file() for k in idx)
  print('PNG RGB16 1920x1080',len(idx),'frames with matching pixel hashes, newly recovered',frames)
 if not a.verify_only:
  project=target/next(iter(idx)).split('/')[0]
  matched=0
  for key,kind,digest in read_csv(project/'FileIndex.csv'):
   f=project/key
   assert f.resolve().is_relative_to(project.resolve())
   if kind=='RGB16LE':
    if a.project_only:continue
    if key.startswith('08_preview/Checks/') and not f.exists():
     f.parent.mkdir(exist_ok=True,parents=True)
     shutil.copyfile(project/'04_render'/f.name[:3]/f.name,f)
    assert f.is_file() and idx[project.name+'/04_render/'+f.name[:3]+'/'+f.name]==digest
   else:assert sha(f)==digest,key
   matched+=1
  print('PROJECT OK',project.name,'indexed files',matched)
if __name__=='__main__':main()

