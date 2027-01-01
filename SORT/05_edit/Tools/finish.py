"""Build and verify a portable edit from its final, globally numbered shots.

Run from this workstation: python -B finish.py SORT (or COCOA).
Use --test for a private generated two-shot pipeline test.
A copy in 05_edit/Tools can be run from a restored project with --root .
Set BLENDER, FFMPEG and FFPROBE or put their executables on PATH.
"""
from pathlib import Path
import sys,os,json,subprocess as sp,shutil,argparse,platform,struct,wave,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import PIL

SOURCE=Path(__file__).resolve().parent
IS_PACKAGED=SOURCE.name=='Tools'
def locate(var,exe,default):
    path=os.environ.get(var) or (shutil.which(exe) if IS_PACKAGED else None) or default or shutil.which(exe)
    if not path or not Path(path).is_file(): raise RuntimeError('Set '+var+' to the executable location')
    return str(Path(path).resolve().parent)
try:
    from local_paths import EXES,BASE
except ImportError:
    EXES=[None,None,None]
    BASE=SOURCE.parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('name',choices=['SORT','COCOA'])
parser.add_argument('--root',type=Path)
parser.add_argument('--test',action='store_true')
parser.add_argument('--check-only',action='store_true')
parser.add_argument('--edit-only',action='store_true')
args=parser.parse_args()
name=args.name
layout=[(1,120,'Overview'),(121,240,'Optical gate'),(241,336,'Linkage'),(337,456,'Grip and lift'),(457,600,'Large part'),(601,840,'Small part'),(841,960,'Return')] if name=='SORT' else [(1+240*i,240*(i+1),title) for i,title in enumerate(['Mould','Fissure','Break','Section','Ribbon','Finish'])]
R=(args.root or (SOURCE/'sandbox'/name if args.test else (BASE if IS_PACKAGED else BASE/name))).resolve()
if args.test:
    assert R==(SOURCE/'sandbox'/name).resolve()
    layout=[(1,24,'Mark'),(25,48,'Turn')]
    R.mkdir(parents=True,exist_ok=True)
assert R.is_dir()
os.chdir(R)
os.environ['PATH']=os.pathsep.join([str(Path(sys.executable).parent)]+[locate(k,e,d) for k,e,d in zip(['BLENDER','FFMPEG','FFPROBE'],['blender','ffmpeg','ffprobe'],EXES)]+[os.environ['PATH']])
os.environ['PYTHONDONTWRITEBYTECODE']='1'
N=layout[-1][1]
edit=Path('05_edit');audio=Path('06_audio');out=Path('07_output');pre=Path('08_preview')
tools=edit/'Tools';clips=pre/'Shots';checks=pre/'Checks'
for d in [tools,audio,out,clips,checks]: d.mkdir(exist_ok=True,parents=True)
for f in ['foley.py','edit.py','finish.py']:
    if (SOURCE/f).resolve()!=(tools/f).resolve():shutil.copyfile(SOURCE/f,tools/f)
wav=audio/f'{name}_Foley.wav';master=out/f'{name}_Master.mp4';web=pre/f'{name}_720p.mp4'
log=edit/('Recheck.txt' if args.check_only else 'Verification.txt')
debug=SOURCE/(name+('_test' if args.test else '')+'_blender.log') if not IS_PACKAGED else None
if not args.check_only and not args.edit_only and not args.test:
    assert (R/'04_render').is_dir() and (R/'04_render'/f'S{len(layout):02d}'/f'S{len(layout):02d}_{N:04d}.png').is_file()
log.write_text('',encoding='utf8')
def say(*items):
    line=' '.join(map(str,items))
    print(line,flush=True)
    with log.open('a',encoding='utf8',newline='\n') as f:f.write(line+'\n')
def call(cmd,kind='all'):
    cmd=[s.as_posix() if isinstance(s,Path) else str(s) for s in cmd]
    say('$',sp.list2cmdline(cmd))
    proc=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT)
    data=proc.stdout.decode('utf8','replace').strip().replace('\r\n','\n')
    if kind=='blender':
        if debug:
            with debug.open('ab') as f:f.write(proc.stdout)
        if proc.returncode:print(data,flush=True)
        data='\n'.join(t for t in data.splitlines() if t.startswith('VSE '))
    elif kind=='version':data=data.splitlines()[0]
    if data:say(data)
    proc.check_returncode()
    return data
say('Project',name,'|',platform.system(),platform.release(),platform.machine(),'| Python',platform.python_version(),'| Pillow',PIL.__version__,'| NumPy',np.__version__)
say('Working directory = project root. Version commands show line 1. Blender commands show lines beginning with VSE. Other command output is unfiltered.')
say('Invocation: python -B 05_edit/Tools/finish.py',name,'--root .',('--check-only' if args.check_only else ''))
for tool in ('ffmpeg','ffprobe','blender'):call([tool,'-version' if tool!='blender' else '--version'],'version')
ff=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-xerror','-y']
if args.test and not args.check_only:
    for i,(a,z,_) in enumerate(layout,1):
        sh=f'S{i:02d}'
        d=Path('04_render')/sh;d.mkdir(exist_ok=True,parents=True)
        call(ff+['-f','lavfi','-i',('testsrc2' if i==1 else 'smptebars')+'=size=1920x1080:rate=24','-frames:v',z-a+1,'-start_number',a,'-pix_fmt','rgb48be','-threads','3',d/(sh+'_%04d.png')])
if not args.check_only:
    call(['python','-B',tools/'foley.py',name,wav]+([str(N/24)] if args.test else []))
with wave.open(str(wav),'rb') as w:
    assert (w.getnframes(),w.getnchannels(),w.getframerate(),w.getsampwidth())==(N*2000,2,48000,2)
    samples=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768.
    peak=abs(samples).max();rms=np.mean(samples*samples)**.5
    assert .001<peak<.98 and rms>.0001
    say('WAV',w.getnframes(),'stereo samples at',w.getframerate(),'Hz; peak',round(20*np.log10(peak),3),'dBFS, RMS',round(20*np.log10(rms),3),'dBFS')
def frame(i,f):return Path(f'04_render/S{i:02d}/S{i:02d}_{f:04d}.png')
def samples_for(a,z):return (a,(a+z)//2,z)
def timenum(f):
    f-=1
    return '%02d:%02d:%02d:%02d'%(f//86400,(f//1440)%60,(f//24)%60,f%24)
for i,(a,z,title) in enumerate(layout,1):
    folder=frame(i,a).parent
    expected=[frame(i,f) for f in range(a,z+1)]
    actual=sorted(folder.glob('*.png'))
    if actual!=expected:raise RuntimeError(str(folder)+' missing '+str(sorted(set(expected)-set(actual))[:4])+' extra '+str(sorted(set(actual)-set(expected))[:4]))
    for p in actual:
        with p.open('rb') as src:
            raw=src.read(26)
            assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',raw[16:])==(1920,1080,16,2),p
            src.seek(-12,2)
            assert src.read(12)==b'\0\0\0\0IEND\xaeB\x60\x82',p
    say(f'S{i:02d}',title,a,z,'count',len(actual),'1920x1080 RGB16 PNG',timenum(a),timenum(z))
    for f in samples_for(a,z):
        src=frame(i,f);cp=checks/src.name
        if not args.check_only:shutil.copyfile(src,cp)
        assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(cp.read_bytes()).digest()
for mode in (['check'] if args.check_only else ['write','check']):
    cmd=['blender','--background','--factory-startup','--offline-mode','--disable-autoexec','--python-exit-code','1','--python',tools/'edit.py','--',name,json.dumps(layout,separators=(',',':')),mode]
    result=call(cmd,'blender')
    assert 'VSE ' in result and (mode=='write' or 'missing external files 0' in result)
if args.edit_only:sys.exit(0)
def font(f,s):
    try:return ImageFont.truetype(f,s)
    except OSError:return ImageFont.load_default(size=s)
def contact():
    chocolate=name=='COCOA'
    bg='#231912' if chocolate else '#111b21'
    fg='#f5ecdb' if chocolate else '#f0f5f7'
    dim='#cfbca9' if chocolate else '#a3b7bf'
    accent='#efb46c' if chocolate else '#89dbd2'
    w=560;h=315;g=16;margin=48
    width=3*w+2*g+margin*2
    height=154+(h+86)*len(layout)+21
    image=Image.new('RGB',(width,height),bg);d=ImageDraw.Draw(image)
    bold=font('arialbd.ttf',44);label=font('arialbd.ttf',23);mono=font('consola.ttf',21)
    d.text((margin,31),name+'   /   '+('Shell & centre' if chocolate else 'Pick & place'),fill=fg,font=bold)
    d.text((width-margin,47),f'{N//24} SEC    /    24 FPS    /    1920 x 1080    /    {len(layout):02d} SHOTS',fill=accent,font=mono,anchor='ra')
    d.line((margin,104,width-margin,104),fill=dim)
    for j,tag in enumerate(('IN','MID','OUT')):
        d.text((margin+j*(w+g),119),tag,fill=dim,font=mono)
    for i,(a,z,title) in enumerate(layout,1):
        y=154+(i-1)*(h+86)
        for j,f in enumerate(samples_for(a,z)):
            x=margin+j*(w+g)
            with Image.open(frame(i,f)) as im:image.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
            d.text((x,y+h+12),f'S{i:02d}  /  {title}' if j==0 else f'S{i:02d}',fill=accent if j==0 else dim,font=label)
            d.text((x+w,y+h+14),f'{f:04d}    {timenum(f)}',fill=fg,font=mono,anchor='ra')
    image.save(pre/f'{name}_Contact.jpg',quality=93,subsampling=0,optimize=True)
    say('Contact',width,height,len(layout)*3,'source frames')
def encode():
    inputs=[];filters='';outs=''
    for i,(a,z,_) in enumerate(layout,1):
        inputs+=['-threads','3','-framerate','24','-start_number',a,'-i',f'04_render/S{i:02d}/S{i:02d}_%04d.png']
        filters+=f'[{i-1}:v]setpts=PTS-STARTPTS[v{i}];'
        outs+=f'[v{i}]'
    filters+=outs+f'concat=n={len(layout)}:v=1:a=0,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p[picture]'
    common=['-c:v','libx264','-threads','6','-preset','medium','-r','24','-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-ar','48000','-movflags','+faststart']
    call(ff+inputs+['-i',wav,'-filter_complex_threads','3','-filter_complex',filters,'-map','[picture]','-map',str(len(layout))+':a:0']+common+['-crf','17','-maxrate','10M','-bufsize','16M','-b:a','192k','-force_key_frames',','.join(f'{(a-1)/24:.7f}' for a,z,t in layout),master])
    call(ff+['-i',master,'-vf','scale=1280:720:flags=lanczos']+common+['-crf','23','-maxrate','2600k','-bufsize','3600k','-b:a','128k',web])
    for i,(a,z,title) in enumerate(layout,1):
        call(ff+['-ss',f'{(a-1)/24:.9f}','-i',master,'-t',f'{(z-a+1)/24:.9f}','-vf','scale=960:540:flags=lanczos']+common+['-crf','25','-maxrate','1400k','-bufsize','2100k','-b:a','96k',clips/f'S{i:02d}.mp4'])
if not args.check_only:
    contact();encode()
def inspect(path,n,w,h):
    say('FILE',path.as_posix(),path.stat().st_size,'bytes')
    assert path.stat().st_size<90*1024**2
    data=call(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,duration,sample_rate,channels,nb_read_frames,start_time','-of','json',path])
    streams=json.loads(data)['streams']
    v,a=streams
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'],int(v['nb_read_frames']))==('h264',w,h,'24/1','yuv420p',n)
    assert (a['codec_name'],int(a['sample_rate']),a['channels'])==('aac',48000,2)
    assert abs(float(v['duration'])-n/24)<.0001 and abs(float(a['duration'])-n/24)<.022
    assert abs(float(v['start_time']))<.001 and abs(float(a['start_time']))<.022
    call(ff+['-i',path,'-map','0:v','-map','0:a','-f','null','-'])
inspect(master,N,1920,1080);inspect(web,N,1280,720)
for i,(a,z,title) in enumerate(layout,1):inspect(clips/f'S{i:02d}.mp4',z-a+1,960,540)
# Compare each cut boundary and the midpoint against the display-referred PNG source.
for i,(a,z,title) in enumerate(layout,1):
    for f in samples_for(a,z):
        cmd=ff+['-ss',f'{(f-1)/24:.9f}','-i',master.as_posix(),'-frames:v','1','-vf','scale=320:180:flags=lanczos:in_color_matrix=bt709','-pix_fmt','rgb24','-f','rawvideo','-']
        rgb=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(180,320,3).astype(float)
        with Image.open(frame(i,f)) as src:
            ref=np.array(src.convert('RGB').resize((320,180),Image.Resampling.LANCZOS),dtype=float)
        mae=abs(rgb-ref).mean()
        say(f'S{i:02d} F{f:04d}',timenum(f),'decoded master vs source MAE (8-bit RGB, 320 x 180)',round(mae,4))
        assert mae<5
say('PASS',name,N,'frames',N/24,'seconds,',len(layout),'shots;',3*len(layout),'source checks')

