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
def verb(x,d=1.2,w=.3): ir=noise(d)*np.exp(-tt(d)*5/d); ir=f(ir,200,6000); ir/=np.sqrt((ir**2).sum()); y=fftconvolve(x,ir); y[:len(x)]+=0; o=y*w; o[:len(x)]+=x; return o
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
# --- scene 1
for i in range(9): put(sfx,bird(i),.05+i*.33,.8,rng.uniform(-.7,.7))
put(sfx,fade(f(noise(1.9),80,500),.4,.3),0,.10)                       # street air
for i in range(11): put(sfx,key(),1.82+i*.082+rng.uniform(-.02,.02),.9,-.1)
t=2.72
for i in range(11): d=rng.uniform(.03,.07); q=rng.uniform(200,3000); put(sfx,fade(np.sign(np.sin(2*np.pi*q*tt(d)))*.16+noise(d)*.12,.001,.004),t,1,rng.uniform(-.6,.6)); t+=d+.005
for q,d0 in((622,0),(466,.16),(311,.34)): put(sfx,(np.sin(2*np.pi*q*tt(.5))+.4*np.sin(4*np.pi*q*tt(.5)))*np.exp(-tt(.5)*6)*.35,3.5+d0)   # original error chime
put(sfx,boom(1.1,90,35),3.5,.8); put(sfx,whoosh(.35),4.2,.5)
put(sfx,whoosh(.3),5.3,.7); put(sfx,crash(),6.0,1.1,.25); put(sfx,scratch(),6.08,.9)
# --- scene 2
S2=6.5
put(sfx,f(noise(.35),1500,8000)*np.hanning(int(.35*SR))*.5,6.62,.9); put(sfx,voice('x1',1.0),7.2,.55); put(sfx,voice('x1',.72),6.72,.4,-.4); put(sfx,voice('x1',1.25),9.95,.18,.5); put(sfx,voice('x1',.8),10.9,.16,-.5)
put(sfx,skid(.62),7.9,.9); put(sfx,horn(.5),8.1,.8); put(sfx,fade(siren(4.6),.3,.6),7.3,.20,.3)
for i in range(4): put(sfx,fade(np.sin(2*np.pi*(988 if i%2 else 1319)*tt(.085)),.003,.02)*.4,8.66+i*.09,.6)
h=f(noise(2.3),60,900)*(np.maximum(0,np.sin(2*np.pi*13*tt(2.3)))**3); put(sfx,fade(h,.25,.3),9.75,.5)
# --- scene 3
put(sfx,boom(.5,190,55)+np.pad(f(noise(.2),400,3000)*np.exp(-tt(.2)*30),(0,int(.3*SR))),13.66,1.1); 
for i in range(7): put(sfx,(sweep(140,70,.09)+f(noise(.09),200,1800)*.5)*np.exp(-tt(.09)*35),13.82+i*.165,.55,-.3+.08*i)
put(sfx,whoosh(.45),16.42,1); put(sfx,verb(boom(2.2),1.8,.35),16.86,1.25)
z=sweep(300,5200,.7)*.12+f(noise(.7),2500)*(rng.random(int(.7*SR))>.985)*1.2; put(sfx,z*np.exp(-tt(.7)*3),16.9,.8)
put(sfx,np.sin(2*np.pi*60*tt(2.6))*.1*np.exp(-tt(2.6)*.6),17.1,.8); put(sfx,(np.sin(2*np.pi*180*tt(.2)*(1+tt(.2)*4)))*np.hanning(int(.2*SR)),19.45,.25)
# --- scene 4
put(sfx,whoosh(.75,200,9000),19.7,1.3); put(sfx,verb(boom(1.6),1.4,.3),20.38,1)
for i,c in enumerate((21.3,22.65,23.95)): put(sfx,whoosh(.35),c-.2,.8,(-1)**i*.4); put(sfx,boom(.5,110,45),c,.5)
for i in range(22): q=rng.choice([1568,1865,2093,2489,3136]); put(sfx,np.sin(2*np.pi*q*tt(.05))*np.exp(-tt(.05)*70),20.6+i*.19,.1,rng.uniform(-.8,.8)); 
for i in range(10): put(sfx,key(),22.55+i*.09,.5,.3)
# --- scene 5
put(sfx,whoosh(.45)[::-1].copy(),24.85,.8); put(sfx,voice('x2'),27.02,.45,-.3); put(sfx,sweep(600,40,.5,.6)*.5*np.exp(-tt(.5)*2),27.62,.8); put(sfx,verb(boom(2.1),2,.4),27.8,1.25)
st=sum(np.sin(2*np.pi*q*tt(1.9)+.3*np.sin(2*np.pi*q*2*tt(1.9)))*np.exp(-tt(1.9)*1.6) for q in(146.8,220,293.7,440,587.3))*.09; put(sfx,verb(st,1.5,.4),28.0,1)
# --- score: pluck groove day / tension / neon
def pluck(q,d=.35): t=tt(d); return (np.sin(2*np.pi*q*t)+.35*np.sin(4*np.pi*q*t)+.15*np.sin(6*np.pi*q*t))*np.exp(-t*9)*.35
mid=lambda m:440*2**((m-69)/12)
for i in range(18):
    t=i*.15
    if t<2.68: put(mus,pluck(mid([60,64,67,72,67,64,65,69,72,77,72,69][i%12])),t,.5,(-1)**i*.3)
    if i%4==0 and t<2.6: put(mus,pluck(mid([48,53,48][(i//6)%3]),.5),t,.7)
def pulse(a,b,bpm,notes,g=.5,drum=True):
    st=60/bpm/2; i=0; t=a
    while t<b-.05:
        x=tt(st*.95); q=mid(notes[i%len(notes)]); saw=2*((q*x)%1)-1; put(mus,fade(f(saw,None,900)*np.exp(-x*7),.003,.02),t,g)
        if drum and i%2==0: put(mus,sweep(130,45,.18)*np.exp(-tt(.18)*16),t,g*1.3)
        if drum and i%4==2: put(mus,f(noise(.14),900,7000)*np.exp(-tt(.14)*26),t,g*.45)
        if drum: put(mus,f(noise(.03),7000)*np.exp(-tt(.03)*120),t,g*.3)
        t+=st; i+=1
def pad(a,b,ns,g): x=tt(b-a); put(mus,fade(f(sum(2*((mid(n)*(1+d)*x)%1)-1 for n in ns for d in(-.003,.003)),None,700)*.12,.3,.3),a,g)
pad(3.5,6.0,(38,45,50),.6); pulse(6.5,13.4,152,[38,38,41,38,44,43,41,38],.42); pad(6.5,13.4,(50,53,56),.35)
pad(13.6,16.5,(43,50,55,58),.5); pulse(14.4,16.4,120,[43,43,46,43],.25,False); pad(16.9,19.8,(38,45,50,57),.7); pulse(20.4,24.95,128,[38,38,50,38,41,41,53,45],.62); pad(20.4,24.95,(50,57,60,65),.6)
for i in range(18): put(mus,pluck(mid([62,65,69,74,72,69][i%6]),.3),20.4+i*.234,.32,(-1)**i*.5)
for i in range(13): put(mus,pluck(mid([60,64,67,72,67,64][i%6])),25.05+i*.2,.34,(-1)**i*.3)
pad(27.8,29.9,(38,50,57,62),.7)
# --- voices
for n,t in VO.items():
    x=comp(f(voice(n),90),3.0 if n in('g1','r1','r2','g2','f1','f2') else 2.0)
    if n in('r1','r2'): x=comp(f(x,250,6500),2)
    x/=np.sqrt((x[np.abs(x)>.05]**2).mean()); x*=.17
    if n[0]=='n': x=verb(x,.9,.10)
    elif n!='r1' and n!='r2': x=verb(x,.35,.08)
    put(vo,x,t,1,{'f':-.08}.get(n[0],0))
e=np.sqrt(fftconvolve((vo.sum(1))**2,np.ones(4800)/4800,'same').clip(0)); duck=1-.55*np.clip(e/.12,0,1)
def rmsn(x,l): a=np.abs(x).max(1); return x*l/np.sqrt((x[a>.01]**2).mean())
mix=vo+rmsn(mus,.055)*duck[:,None]+sfx*.30*(1-.45*np.clip(e/.12,0,1))[:,None]
g=np.ones(N); i=int(6.06*SR); mix=np.tanh(mix*1.15)*.9; n=int(.25*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(sys.argv[1],mix,SR)
