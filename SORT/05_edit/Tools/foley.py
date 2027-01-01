"""Procedural stereo effects for the SORT and COCOA picture edits. No external samples."""
from pathlib import Path
import sys, wave
import numpy as np
SR = 48000
FPS = 24
PI = np.pi

def synth(project, dest, seconds=None):
    assert project in ('SORT','COCOA')
    rng=np.random.default_rng(4608 if project=='SORT' else 4678)
    rand=rng.uniform
    frames=960 if project=='SORT' else 1440
    size=frames*(SR//FPS)
    track=np.zeros((size,2),dtype=np.float64)
    def tsec(f): return (f-1)/FPS
    def span(d): return np.arange(round(d*SR))/SR
    def add(start,x,pan=0):
        i=round(start*SR)
        j=min(i+len(x),size)
        if j<=max(i,0): return
        a=(np.clip(pan,-1,1)+1)*PI/4
        pan=np.array([np.cos(a),np.sin(a)]).T
        if pan.ndim==2: pan=pan[max(-i,0):j-i]
        track[max(i,0):j]+=x[max(-i,0):j-i,None]*pan
    def noise(t,lo,hi):
        # Difference of moving low-pass windows. Preserve transient detail.
        n=rng.standard_normal(len(t)); z=np.cumsum(n)
        def sm(hz):
            k=max(1,round(.44*SR/hz))
            return (z-np.roll(z,k))/k
        out=sm(hi)-sm(lo)
        return out/max(1e-8,np.std(out))
    def envelope(t,a=.03,b=.07):
        return np.sin(np.minimum(1,t/a)*PI/2)**2*np.sin(np.minimum(1,(t[-1]-t)/b)*PI/2)**2
    def impulse(f,level,pan,pitch=1,kind='steel'):
        steel=kind=='steel'
        t=span(.46 if steel else .23)
        modes=[218,543,1048,1787,3101,4730] if steel else [116,328,713,1430,2840,4532]
        decay=[.056,.075,.096,.035,.044,.026] if steel else [.041,.027,.024,.019,.015,.007]
        x=np.zeros_like(t)
        for h,(hz,rel) in enumerate(zip(modes,decay)):
            x+=np.sin(2*PI*t*hz*pitch*rand(.97,1.03))*np.exp(-t/rel)/(1+.52*h)
        x+=noise(t,1300,11500)*np.exp(-t/.0055)*1.35
        x+=noise(t,180,1200)*np.exp(-t/.018)*.47
        add(tsec(f),level*x*envelope(t,.0005,.012),pan)
    def air(a,b,level,pan,lo,hi):
        t=span((b-a)/FPS)
        add(tsec(a),level*noise(t,lo,hi)*np.maximum(0,np.sin(PI*t/t[-1]))**1.6,pan)
    def servo(a,b,p0,p1,speed,amp):
        t=span((b-a)/FPS)
        u=t/t[-1]
        v=np.sin(PI*u)**.66
        shaft=speed*(.2+.8*v)*(1+.009*np.sin(55*t)+.0015*np.sin(234*t))
        phase=2*PI*np.cumsum(shaft)/SR
        motor=(np.sin(phase)+.33*np.sin(phase*2)+.14*np.sin(phase*3)+.085*np.sin(phase*6.015)+.09*np.sin(phase*10.025))
        motor+=noise(t,120,540)*.28+noise(t,1150,5800)*.08
        add(tsec(a),amp*motor*v*envelope(t,.07,.08),p0+(p1-p0)*(.5-.5*np.cos(PI*u)))
        impulse(b,.12*amp,p1,1.4,'steel')
    def droplet(f,amp,pan,pitch):
        t=span(.4)
        phase=2*PI*np.cumsum(pitch*(.48+.72*(1-np.exp(-t/.04))+.07*np.sin(30*t)))/SR
        x=np.exp(-t/.059)*(np.sin(phase)+.32*np.sin(phase*1.95)+noise(t,360,1640)*.55)
        x+=np.exp(-t/.033)*np.sin(2*PI*97*t)
        add(tsec(f),amp*x*envelope(t,.006,.05),pan)
    # Broad, low-level stereo air with no sustained musical pitch.
    for side in (-.85,.85):
        for n in range(0,frames//FPS,5):
            t=span(6)
            bed=(noise(t,46,190)+noise(t,370,2900)*.12)
            add(n-.5,(.0075 if project=='SORT' else .0034)*bed*envelope(t,.97,.97),side)
    if project=='SORT':
        for start,end in ((89,264),(464,639)):
            t=span((end-start)/FPS)
            ramp=np.minimum(1,t/.38)*np.minimum(1,(t[-1]-t)/.47)
            phase=2*PI*np.cumsum(77.3*ramp)/SR
            hum=.86*np.sin(phase)+.19*np.sin(2.03*phase)+.095*np.sin(4*phase)
            hum+=noise(t,160,680)*.48+noise(t,960,6300)*.12
            add(tsec(start),hum*.036*ramp,-.34)
            for j in range(start+6,end-2,6):
                impulse(j,.011*rand(.65,1),-.52+.32*(j-start)/(end-start),rand(.5,.7),'rubber')
            impulse(start,.084,-.53,.67)
            impulse(end,.072,-.18,.69)
        for f in (180,554):
            impulse(f,.038,-.17,1.64)
            impulse(f+1,.031,-.13,1.82)
        for a,b,l,r,hz,amp in [(222,308,.44,-.22,158,.083),(313,361,-.21,-.26,260,.073),
          (384,430,-.26,-.16,208,.088),(426,502,-.16,.43,138,.104),(498,536,.43,.55,245,.064),
          (581,652,.55,-.23,175,.075),(651,682,-.23,-.25,287,.061),
          (702,733,-.22,-.12,232,.08),(730,781,-.12,.26,185,.083),(780,805,.26,.19,296,.053),
          (832,926,.19,.45,141,.071)]:
            servo(a,b,l,r,hz,amp)
            air(a-3,b+3,.01,(l+r)/2,90,450)
        for close,release,land,out,h in [(370,553,556,.55,.82),(694,815,818,.19,1.14)]:
            air(close-9,close+1,.046,-.25,1700,9100)
            impulse(close,.134,-.25,h,'steel')
            impulse(close+.87,.072,-.21,h*.74,'rubber')
            air(release-3,release+4,.034,out,1500,7200)
            impulse(release,.085,out,1.3*h)
            impulse(land,.223,out,h*.61)
            impulse(land+1.2,.063,out,h*.79)
            impulse(land+2.8,.034,out,h*.96)
        impulse(927,.065,.42,.94)
        air(14,116,.016,-.36,72,320)
        air(859,948,.009,.51,85,510)
    else:
        # Macro movement of molded ridges, light friction and a stressed shell.
        for a,b,p,amp in [(1,112,-.58,.009),(66,212,.18,.012),(163,261,.55,.008),
                           (242,358,.27,.013),(321,488,-.28,.017),(455,521,.15,.021),
                           (521,718,-.5,.012),(701,928,.42,.009),(882,1101,-.15,.016),
                           (1039,1186,.33,.015),(1193,1417,-.1,.01)]:
            air(a,b,amp,p,63,350)
            air(a+6,b-10,amp*.16,p,750,4900)
        for i in range(88):
            u=rand(0,1)
            f=296+191*(1-(1-u)**1.63)
            impulse(f,.0013+.010*u**1.8,rand(-.42,.42),rand(1.22,2.25),'shell')
        for f,amp,p in [(405,.022,-.24),(430,.032,-.18),(467,.046,.12),(482,.053,.2),
                        (493,.086,-.12),(496,.195,.0),(496.42,.101,.18),(498,.065,-.19),(503,.042,.32)]:
            impulse(f,amp,p,rand(.82,1.29),'shell')
        t=span(.45)
        add(tsec(496),.18*np.sin(2*PI*(132*t-94*t*t))*np.exp(-t/.085)*envelope(t,.004,.03),0)
        for j in range(60):
            f=502+rand(0,1)**1.39*125
            amp=rand(.003,.025)*np.exp(-(f-502)/119)
            p=rand(-.7,.68)
            impulse(f,amp,p,rand(1.25,2.12),'shell')
            impulse(f+rand(.5,2.1),amp*.31,p,rand(1.4,2.42),'shell')
        # Soft wet film with small air pockets and sequential strand releases.
        for a,b,p in [(548,708,-.13),(663,869,.12),(797,1036,-.21),(919,1112,.13),
                      (1088,1160,.2),(1210,1360,-.23)]:
            t=span((b-a)/FPS)
            env=np.maximum(0,np.sin(PI*t/t[-1]))**1.6
            texture=(noise(t,113,440)+.27*noise(t,730,1800))*(1+.28*np.cos(23*t)+.15*np.cos(47*t))
            add(tsec(a),.0097*texture*env,p)
        for j in range(95):
            f=rand(557,1140)
            droplet(f,rand(.002,.009),rand(-.3,.25),rand(270,850))
        for f,amp,p,hz in [(1022,.043,-.23,461),(1058,.053,.25,377),(1094,.076,.01,286),
                            (1140,.064,.16,233),(1144,.022,.17,339)]:
            droplet(f,amp,p,hz)
            air(f-4,f+2,amp*.16,p,640,2900)
    # An asymmetric short room tail, softer for the food macro.
    for delay,gain in [(.012,.107),(.021,.081),(.034,.048),(.057,.032),(.095,.019)]:
        n=round(delay*SR)
        track[n:]+=track[:-n,::-1]*(gain if project=='SORT' else gain*.59)
    track-=np.mean(track,axis=0)
    track=np.tanh(track*(2.95 if project=='SORT' else 5.0))
    for ch in (0,1):
        track[:,ch]=np.convolve(track[:,ch],[.0625,.25,.375,.25,.0625],mode='same')
    if project=='COCOA':
        # Soft side-chain over the transients keeps the quiet viscous effects audible.
        pk=np.max(np.abs(track.reshape(-1,480,2)),axis=(1,2))
        pk=np.maximum(pk,np.roll(pk,-1))
        for k in range(1,len(pk)): pk[k]=max(pk[k],.94*pk[k-1])
        for k in range(len(pk)-2,-1,-1): pk[k]=max(pk[k],.75*pk[k+1])
        gain=np.interp(np.arange(size),np.arange(len(pk))*480,2.65/(1+1.68*pk))
        track*=gain[:,None]
    assert np.isfinite(track).all()
    track*=.735/np.max(np.abs(track))
    if seconds is not None: track=track[:round(seconds*SR)]
    n=min(len(track)//3,round(.65*SR))
    fade=np.sin(np.linspace(0,PI/2,n))**2
    track[:n]*=fade[:,None]
    track[-n:]*=fade[::-1,None]
    dest=Path(dest)
    dest.parent.mkdir(exist_ok=True,parents=True)
    with wave.open(str(dest),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
        w.writeframes(np.rint(track*32767).astype('<i2').tobytes())
    print('Foley',project,'stereo PCM16',SR,'samples/channel',len(track),'peak dBFS',round(20*np.log10(np.max(np.abs(track))),2),'RMS dBFS',round(10*np.log10(np.mean(track**2)),2))

if __name__=='__main__':
    synth(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else None)
