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
def clunk(): return boom(.5,150,45)*.8+np.pad(f(noise(.05),800,6000)*np.exp(-tt(.05)*90),(0,int(.45*SR)))*.6     # breaker switch
def buzz(d): return fade(f(np.sign(np.sin(2*np.pi*120*tt(d)))*.2+noise(d)*.1,300,5000),.002,.01)
def pop(): return sweep(260,900,.09)*np.exp(-tt(.09)*18)*.7
B=AT['bob']
for d,l in((0,.07),(.13,.07)): put(sfx,buzz(l),B+d,.7,.3)
put(sfx,clunk(),B+.24,1.2)
L=AT['linda']; put(sfx,pop(),L,1.2,.2); put(sfx,f(noise(.35),400,3500)*np.exp(-tt(.35)*12)*.6,L,.8,.2); put(sfx,np.sin(2*np.pi*1900*tt(.25))*np.exp(-tt(.25)*22)*.3,L+.3,.5)
Dv=AT['dave']; put(sfx,buzz(.08),Dv-.16,.7); put(sfx,buzz(.09),Dv-.03,.7); put(sfx,boom(1.2,85,32),Dv,1.0); put(sfx,f(noise(.25),150,1200)*np.exp(-tt(.25)*20),Dv+.12,.8)      # the cap lands in the snow
for i in range(17): put(sfx,key(),Z['ask']+.02+i*.08+rng.uniform(-.02,.02),.8,-.1)
c=Z['closed']+.5
for i in range(8): put(sfx,buzz(.05),Z['closed']+i*.062,.5,rng.uniform(-.5,.5))
for q,d0 in((622,0),(466,.16),(311,.34)): put(sfx,(np.sin(2*np.pi*q*tt(.5))+.4*np.sin(4*np.pi*q*tt(.5)))*np.exp(-tt(.5)*6)*.35,c+d0)
put(sfx,boom(1.1,90,35),c,.8); put(sfx,whoosh(.3),Z['email']-.1,.5)
w0=Z['wake']; put(sfx,fade(sweep(210,330,.9,1)*.05*(1+np.sign(np.sin(2*np.pi*19*tt(.9))))+f(noise(.9),900,2600)*.05,.05,.1),w0+.35,1.4)          # hinge creak
P_=AT['laptop']; put(sfx,whoosh(.4),P_-.34,.8); put(sfx,boom(1.8,120,38),P_,1.1); put(sfx,(np.sin(2*np.pi*523*tt(.7))+np.sin(2*np.pi*784*tt(.7)))*np.exp(-tt(.7)*6)*.16,P_+.1,.8)
C=AT['crowd']
for i,d in enumerate((0,.14,.3,.42)): put(sfx,pop()*(.9-.1*i),C+d,.8,(-.5,.5,-.25,.25)[i])
K=AT['dark']
for i in range(9): put(sfx,clunk()*(.3+.09*i),K+1.0*(i/8)**1.25,.9,(-1)**i*.35)
put(sfx,fade(sweep(220,40,.9)*.35,.01,.2),K+.9,.8)                                                                    # power winding down
R_=AT['back']; put(sfx,buzz(.05),R_,.7); put(sfx,clunk(),R_+.12,.7)
# --- score: supplied ominous drone (trimmed before the watermark jingle)
bg,_=sf.read(os.path.dirname(os.path.abspath(__file__))+'/../assets/bg_drone.wav'); bg=bg[:N]; bg=bg*np.linspace(.75,1,N)[:,None]; mus[:len(bg)]+=bg
# --- voices
for n,t in VO.items():
    x=f(voice(n),70); q=np.sqrt(fftconvolve(x**2,np.hanning(3600)/np.hanning(3600).sum(),'same').clip(1e-9)); x=x*(np.maximum(q,.03)/.1)**-.25   # gentle levelling only
    x/=np.sqrt((x[np.abs(x)>.02]**2).mean()); x*=.16
    put(vo,x,t,1,0)
e=np.sqrt(fftconvolve((vo.sum(1))**2,np.ones(4800)/4800,'same').clip(0)); duck=1-.55*np.clip(e/.12,0,1)
def rmsn(x,l): return x*l/np.sqrt((x**2).mean())
mix=vo+rmsn(mus,.075)*duck[:,None]+sfx*.30*(1-.45*np.clip(e/.12,0,1))[:,None]
g=np.ones(N); i=int(6.06*SR); mix=np.tanh(mix*1.32)*.9; n=int(.04*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(sys.argv[1],mix,SR)
