from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,csv,sys,math
W=Path(__file__).resolve().parent
R=W.parents[2];D=W/'local_results';D.mkdir(parents=True,exist_ok=True)
data={}
for p in sorted((R/'03_cache').glob('S??_rigid.csv')):
 for row in csv.DictReader(p.open()):data[int(row['frame'])]=row
ink='#101d2c';light='#e8f2f5';muted='#9bb2c8';grid='#37516c';orange='#ff8a47';teal='#48dac5'
fonts={n:ImageFont.load_default(size=n) for n in (15,16,18,20,22,24,26,28,34)}
def draw(f):
 code='L' if f<654 else 'S'
 a,g,z,t,end=(337,370,553,554,580) if code=='L' else (654,694,815,816,840)
 col=orange if code=='L' else teal
 im=Image.new('RGB',(1280,720),ink);d=ImageDraw.Draw(im)
 im.paste(Image.open(W/'side'/f'{f:04}.png').convert('RGB'),(0,74))
 row=data[f]
 def text(x,y,s,size=18,c=light,anchor='lm'):d.text((x,y),s,font=fonts[size],fill=c,anchor=anchor)
 def line(x0,y0,x1,y1,c=grid,w=1):d.line((x0,y0,x1,y1),fill=c,width=w)
 text(30,35,'AX2',34,col);text(117,36,'TRANSFER CELL    /    SIDE ELEVATION',20)
 text(934,36,'0.5x    /    24 fps source',18,muted,'rm')
 text(987,36,'FRAME',18,muted);text(1246,35,f'{f:04d}',28,light,'rm')
 line(0,73,1280,73);line(960,74,960,614)
 text(987,110,'LOAD  '+code+'      /      '+('270 mm' if code=='L' else '170 mm'),22,col)
 text(987,151,'Approach' if f<g else 'Clamped' if f<z else 'Free fall' if f<t else 'Landed',28)
 line(987,184,1248,184)
 tup=[('Jaw opening',float(row['gap_m'])),('Tool height',float(row['tcp_z_m'])),('Load centre',float(row[code+'_z_m'])),('Travel limit Z',.249)]
 for j,(title,val) in enumerate(tup):
  y=218+j*49;text(987,y,title,16,muted);text(1248,y,f'{val*1000:5.1f} mm',20,light,'rm')
 line(987,408,1248,408)
 for j,(label,event) in enumerate([('Grip',g),('Release',z),('Impact',t)]):
  y=448+53*j;line(999,y-6,999,y+6,col if f>=event else grid,4);text(1014,y,label,18);text(1248,y,'F '+str(event),20,col if f>=event else muted,'rm')
 line(0,614,1280,614)
 text(29,647,'IN    /    Belt',18,muted);text(1246,647,'OUT    /    Dock '+code,18,muted,'rm')
 left,right=192,1056
 line(left,650,right,650,grid,4)
 xp=lambda k:round(left+(right-left)*(k-a)/(end-a))
 line(left,650,xp(f),650,col,4)
 for e in (g,z):
  x=xp(e);line(x,642,x,659,light,2);text(x,679,'F '+str(e),16,muted,'mm')
 d.ellipse((xp(f)-6,644,xp(f)+6,656),fill=light)
 return im
ff=Path('ffmpeg')
out=D/'AX2_Side_12fps.mp4'
cmd=[str(ff),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','12','-i','-','-vcodec','libx264','-threads','3','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
print(subprocess.check_output([str(ff),'-version']).splitlines()[0]);print(' '.join(cmd))
pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
seq=list(range(337,581))+list(range(654,841))
for f in seq:
 im=draw(f)
 if f==445:im.save(W/'panel.png')
 pr.stdin.write(im.tobytes())
pr.stdin.close();assert pr.wait()==0
p=subprocess.run([str(ff),'-hide_banner','-i',str(out),'-f','null','-'],capture_output=True)
print(p.stderr.decode('utf8','replace')[-800:]);assert p.returncode==0
print('AX2 side study',len(seq),'frames',out.stat().st_size,'bytes')

