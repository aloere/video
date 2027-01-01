"""Synthesised SFX + score + voice mix -> OUT.wav (48 kHz stereo)."""
import sys,numpy as np,soundfile as sf,librosa; sys.path.insert(0,__file__.rsplit('/',1)[0])
from timeline import *; from scipy.signal import butter,sosfilt,fftconvolve
import os
V=os.path.dirname(__file__)+'/../assets/vo/'; SR=48000; DUR=SHOTS[-1][2]; N=int(DUR*SR); rng=np.random.default_rng(1)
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
wd=f(noise(DUR),150,700)*(.6+.4*np.sin(2*np.pi*.23*tt(DUR))); put(sfx,wd,0,.05)                       # winter wind, continuous so the loop has no seam
for i in range(11): put(sfx,key(),Z['desk']+.02+i*.082+rng.uniform(-.02,.02),.8,-.1)
t=Z['desk']+.9
for i in range(11): d=rng.uniform(.03,.07); q=rng.uniform(200,3000); put(sfx,fade(np.sign(np.sin(2*np.pi*q*tt(d)))*.16+noise(d)*.12,.001,.004),t,1,rng.uniform(-.6,.6)); t+=d+.005
c=Z['screen']+.5
for q,d0 in((622,0),(466,.16),(311,.34)): put(sfx,(np.sin(2*np.pi*q*tt(.5))+.4*np.sin(4*np.pi*q*tt(.5)))*np.exp(-tt(.5)*6)*.35,c+d0)   # original error chime
put(sfx,boom(1.1,90,35),c,.8); put(sfx,whoosh(.35),Z['wait']-.1,.5)
j=Z['jump']; put(sfx,whoosh(.3),j,.7); put(sfx,crash(),j+.7,1.1,.25); put(sfx,scratch(),j+.78,.8)
put(sfx,f(noise(.35),1500,8000)*np.hanning(int(.35*SR))*.5,Z['paper']+.12,.9); put(sfx,voice('x1'),Z['scream'],.5); put(sfx,voice('x1',.72),Z['paper']+.25,.25,-.4); put(sfx,voice('x1',1.25),Z['heli']+.1,.16,.5); put(sfx,voice('x1',.8),Z['heli']+.9,.14,-.5)
put(sfx,skid(.62),Z['car'],.9); put(sfx,horn(.5),Z['car']+.3,.7); put(sfx,fade(siren(4.6),.3,.6),Z['scream'],.18,.3)
for i in range(4): put(sfx,fade(np.sin(2*np.pi*(988 if i%2 else 1319)*tt(.085)),.003,.02)*.4,Z['reporter']-.08+i*.09,.5)
h=f(noise(1.9),60,900)*(np.maximum(0,np.sin(2*np.pi*13*tt(1.9)))**3); put(sfx,fade(h,.25,.3),Z['heli']-.15,.5)
d=Z['door']; put(sfx,boom(.5,190,55)+np.pad(f(noise(.2),400,3000)*np.exp(-tt(.2)*30),(0,int(.3*SR))),d+.16,1.1)
for i in range(6): put(sfx,(sweep(140,70,.09)+f(noise(.09),200,1800)*.5)*np.exp(-tt(.09)*35),d+.32+i*.165,.5,-.3+.08*i)
r=Z['reveal']; put(sfx,whoosh(.45),r+.02,1); put(sfx,verb(boom(2.2),1.8,.35),r+.46,1.25)
z=sweep(300,5200,.7)*.12+f(noise(.7),2500)*(rng.random(int(.7*SR))>.985)*1.2; put(sfx,z*np.exp(-tt(.7)*3),r+.5,.8)
put(sfx,np.sin(2*np.pi*180*tt(.2)*(1+tt(.2)*4))*np.hanning(int(.2*SR)),Z['what']+.6,.25)
s_=Z['site']; put(sfx,whoosh(.35),s_-.1,.5)
put(sfx,whoosh(.4),Z['crew']-.15,.35)
put(sfx,fade(sum(np.sin(2*np.pi*q*tt(1.5)) for q in(55,110.4,164.8))*.12,.5,.3),Z['crew']+.05,.8)          # laptop hum
put(sfx,boom(.6,110,45),Z['crew']+.94,.8)                                                                     # everyone looks up
put(sfx,f(noise(.3),150,1500)*np.exp(-tt(.3)*22)+.6*boom(.3,120,60),Z['dave']+.42,.8)                           # snow lands on Dave
for i in range(7): put(sfx,(np.sin(2*np.pi*(330*2**(i/7))*tt(.16))*.25+f(noise(.16),1500)*.10)*np.exp(-tt(.16)*18),Z['loop']+.15+i*.085,.7,(-1)**i*.5)   # windows flick on
# --- score: supplied ominous drone (trimmed before the watermark jingle)
bg,_=sf.read(os.path.dirname(os.path.abspath(__file__))+'/../assets/bg_drone.wav'); bg=bg[:N]; bg=bg*np.linspace(.75,1,N)[:,None]; mus[:len(bg)]+=bg
# --- voices
for n,t in VO.items():
    x=f(voice(n),70); q=np.sqrt(fftconvolve(x**2,np.hanning(3600)/np.hanning(3600).sum(),'same').clip(1e-9)); x=x*(np.maximum(q,.03)/.1)**-.25   # gentle levelling only
    x/=np.sqrt((x[np.abs(x)>.02]**2).mean()); x*=.16
    put(vo,x,t,1,{'f':-.08}.get(n[0],0))
e=np.sqrt(fftconvolve((vo.sum(1))**2,np.ones(4800)/4800,'same').clip(0)); duck=1-.55*np.clip(e/.12,0,1)
def rmsn(x,l): return x*l/np.sqrt((x**2).mean())
mix=vo+rmsn(mus,.075)*duck[:,None]+sfx*.30*(1-.45*np.clip(e/.12,0,1))[:,None]
g=np.ones(N); i=int(6.06*SR); mix=np.tanh(mix*1.32)*.9; n=int(.04*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(sys.argv[1],mix,SR)
