"""Synthesised SFX + score + voice mix -> OUT.wav (48 kHz stereo)."""
import os,sys,numpy as np,soundfile as sf,librosa; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import *; from scipy.signal import butter,sosfilt,fftconvolve
import os
V=os.path.dirname(os.path.abspath(__file__))+'/../../assets/vo/'; SR=48000; DUR=SHOTS[-1][2]; N=int(DUR*SR); rng=np.random.default_rng(1)
T0={s:a for s,a,b in SHOTS}
sfx=np.zeros((N,2)); mus=np.zeros((N,2)); vo=np.zeros((N,2))
def put(bus,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; bus[i:i+len(x),0]+=x*g*min(1,1-pan); bus[i:i+len(x),1]+=x*g*min(1,1+pan)
tt=lambda d:np.arange(int(d*SR))/SR
def f(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
noise=lambda d:rng.standard_normal(int(d*SR))
def fade(x,a=.005,r=.02): n=len(x); a=int(a*SR); r=int(r*SR); x=x.copy(); x[:a]*=np.linspace(0,1,a); x[n-r:]*=np.linspace(1,0,r); return x
def sweep(f0,f1,d,c=1): t=tt(d); fr=f0*(f1/f0)**((t/d)**c); return np.sin(2*np.pi*np.cumsum(fr)/SR)
def verb(x,d=1.2,w=.3):
    return x   # dry on purpose
def _verb(x,d=1.2,w=.3): ir=noise(d)*np.exp(-tt(d)*5/d); ir=f(ir,200,6000); ir/=np.sqrt((ir**2).sum()); y=fftconvolve(x,ir); y[:len(x)]+=0; o=y*w; o[:len(x)]+=x; return o
def key(): return f(noise(.045),1200,7000)*np.exp(-tt(.045)*110)*.35+np.pad(f(noise(.02),300,1500)*np.exp(-tt(.02)*200)*.3,(0,int(.025*SR)))
def boom(d=2,f0=120,f1=30): x=sweep(f0,f1,d,.4)*np.exp(-tt(d)*2.4); return np.tanh(x*2.2)*.8+f(noise(d),None,500)*np.exp(-tt(d)*7)*.9
def whoosh(d=.5,lo=300,hi=5000): t=tt(d)/d; e=np.sin(np.pi*t**1.6)**2; a=f(noise(d),lo,1200); b=f(noise(d),1500,hi); return e*(a*(1-t)+b*t)*.5
def bird(s): r=np.random.default_rng(s); return np.concatenate([np.pad(sweep(r.uniform(3200,4600),r.uniform(2600,5200),.07)*np.hanning(int(.07*SR)),(0,int(.03*SR))) for _ in range(r.integers(3,7))])*.12
def crash():
    x=f(noise(.9),900)*np.exp(-tt(.9)*9)*.7
    for _ in range(26): q=rng.uniform(1800,7500); d=.25; i=int(rng.uniform(0,.35)*SR); y=np.sin(2*np.pi*q*tt(d))*np.exp(-tt(d)*rng.uniform(14,40))*.16; x[i:i+len(y)]+=y[:len(x)-i]
    b=sweep(160,60,.25)*np.exp(-tt(.25)*16); x[:len(b)]+=b; return x
def scratch(): d=.5; t=tt(d); m=np.abs(np.sin(2*np.pi*3.2*t))**.7; c=np.cumsum(500+2600*m*np.sign(np.sin(2*np.pi*3.2*t)))/SR; return f(np.sign(np.sin(2*np.pi*c))*.3+noise(d)*.35*m,400,5500)*m*np.hanning(len(t))**.3
def siren(d): t=tt(d); fr=900+350*np.sin(2*np.pi*1.1*t); return f(np.tanh(3*np.sin(2*np.pi*np.cumsum(fr)/SR)),300,3500)*.3
def horn(d): t=tt(d); return fade(f(sum(np.tanh(3*np.sin(2*np.pi*q*t)) for q in(415,523)),200,3500)*.3,.01,.05)
def skid(d): t=tt(d); q=1900+500*np.sin(2*np.pi*23*t)*.1-600*t; return fade((np.sin(2*np.pi*np.cumsum(q)/SR)*.3+f(noise(d),1500,4500)*.5)*np.linspace(1,.5,len(t)),.02,.08)
def voice(n,rate=1): a,sr=sf.read(V+n+'.wav'); a=librosa.resample(a,orig_sr=int(sr*rate),target_sr=SR); return a
def comp(x,drive=2.2): x=x/np.abs(x).max(); return np.tanh(x*drive)/np.tanh(drive)

Z=T0
def pop(): return sweep(260,900,.09)*np.exp(-tt(.09)*18)*.7
def tick(q=2400): return np.sin(2*np.pi*q*tt(.03))*np.exp(-tt(.03)*160)*.35
def chime(qs,g=.2,gap=.07,dec=5):
    x=np.zeros(int(1.3*SR))
    for i,q in enumerate(qs): y=(np.sin(2*np.pi*q*tt(.9))+.3*np.sin(4*np.pi*q*tt(.9))+.12*np.sin(6.01*np.pi*q*tt(.9)))*np.exp(-tt(.9)*dec); j=int(i*gap*SR); x[j:j+len(y)]+=y*g
    return fade(x,.003,.1)
def glass(q=3100): return sum(np.sin(2*np.pi*q*m*tt(.7))*np.exp(-tt(.7)*d)*g for m,d,g in((1,9,.3),(2.32,14,.16),(3.9,22,.08)))
def card(d=.3): return f(noise(d),250,3800)*(.5+.5*np.abs(np.sin(2*np.pi*13*tt(d))))*np.hanning(int(d*SR))**.6*.6
def tape(d=.35): t=tt(d); return f(noise(d),900,7000)*(.4+.6*(np.sin(2*np.pi*60*t)>0))*np.linspace(.4,1,len(t))*.5
def step(): return f(noise(.09),90,900)*np.exp(-tt(.09)*45)*.9
night=np.where(tt(DUR)<Z['carry'],1,.0); wd=f(noise(DUR),150,700)*(.6+.4*np.sin(2*np.pi*.23*tt(DUR)))*night; put(sfx,wd,0,.05)
# phone
for t in(.35,.8,1.25,2.0,2.45): put(sfx,tick(rng.uniform(2100,2600)),t,.8,-.3)
put(sfx,chime((880,659),.16,.1,7),Z['shut']+1.25,.9,-.2)
put(sfx,pop(),Z['again']+.02,1.1,.2); put(sfx,boom(.7,110,40),Z['again'],.6)
put(sfx,whoosh(.3),Z['relax']+.35,.7,.2); put(sfx,whoosh(.4),Z['phone']-.06,1.1); put(sfx,chime((659,988,1319),.2),Z['phone']+.26,1.0)
put(sfx,tick(1800),Z['phone']+.3,1)
# delivery
d=Z['door']; put(sfx,boom(.35,120,50),d+.14,.8); put(sfx,card(.2),d+.1,1.1); put(sfx,chime((784,622),.22,.28,4),d+.3,.8,.2)
for i in range(4): put(sfx,step(),d+.65+i*.3,.7-.12*i,-.3)
put(sfx,f(noise(.12),200,1500)*np.exp(-tt(.12)*30),d+.48,.8)
for i in range(4): put(sfx,step(),Z['carry']+.1+i*.235,.9)
# box
o=Z['open']; put(sfx,boom(.5,130,55),o,.8); put(sfx,tape(.3),o+.04,.9); put(sfx,card(.34),o+.32,1.3,-.2); put(sfx,card(.3),o+.45,1.1,.2); put(sfx,chime((523,784,1047,1568),.2,.08,3),o+.62,1)
for i,n in enumerate(('vial1','vial2','vial3')): put(sfx,whoosh(.4),Z[n]-.2,.8,(-.3,.3,0)[i]); put(sfx,glass((3100,3500,2800)[i]),Z[n]+.06,.8); put(sfx,boom(.9,95,38),Z[n],.7)
for i in range(3): put(sfx,glass(2700+i*330),Z['told']+.02+i*.05,.25)
put(sfx,chime((523,784,1047),.2,.06,3),LOGO,.8); put(sfx,pop(),LOGO,.5)
# music: supplied drone under the talk, then a clean warm beat for the product half
bg,_=sf.read(os.path.dirname(os.path.abspath(__file__))+'/../../assets/bg_drone.wav'); n=int(Z['door']*SR); k=int(.5*SR); b=bg[:n+k].copy(); b[-k:]*=np.linspace(1,0,k)[:,None]; b/=np.sqrt((b**2).mean()); mus[:len(b)]+=b*.05
bt=(Z['vial1']-Z['open'])/3; s0=Z['door']+.3; CH=((220,262,330),(175,220,262),(262,330,392),(196,247,294)); i=0
while s0+i*bt<DUR-.2:
    t=s0+i*bt; c=CH[(i//4)%4]
    put(mus,sweep(115,44,.22)*np.exp(-tt(.22)*15),t,.17 if i%2==0 else 0); put(mus,f(noise(.05),6000)*np.exp(-tt(.05)*80),t+bt/2,.03,.2)
    if i%2: put(mus,f(noise(.16),900,6000)*np.exp(-tt(.16)*28),t,.07)
    if i%4==0:
        L=min(4*bt,DUR-t); pad=fade(f(sum(np.tanh(1.5*np.sin(2*np.pi*q*(1+dt)*tt(L))) for q in c for dt in(-.002,.002)),120,1500)*.012,.04,.08); put(mus,pad,t); put(mus,fade(np.sin(np.pi*c[0]*tt(L))*.05,.02,.08),t)
    put(mus,chime((c[i%3]*2,),.05,0,9),t,1,.25*(-1)**i); i+=1
for n,t in VO.items():
    x=f(voice(n),70); q=np.sqrt(fftconvolve(x**2,np.hanning(3600)/np.hanning(3600).sum(),'same').clip(1e-9)); x=x*(np.maximum(q,.03)/.1)**-.25
    x/=np.sqrt((x[np.abs(x)>.02]**2).mean()); put(vo,x*.16,t,1,0)
e=np.sqrt(fftconvolve((vo.sum(1))**2,np.ones(4800)/4800,'same').clip(0)); dk=np.clip(e/.12,0,1)
mix=vo+mus*(1-.5*dk)[:,None]+sfx*.30*(1-.4*dk)[:,None]; mix=np.tanh(mix*1.32)*.9; n=int(.25*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]; sf.write(sys.argv[1],mix,SR)
