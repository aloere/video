"""Kokoro voice lines. Clean takes: no pitch shifting, no trimming into the words."""
import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=sys.argv[1]; k=Kokoro(S+'/tools/kok/kokoro.onnx',S+'/tools/kok/voices.bin')
mix=lambda a,b,w:(k.get_voice_style(a)*w+k.get_voice_style(b)*(1-w)).astype('float32')
V=dict(nar=mix('am_michael','am_onyx',.6),gary=mix('am_puck','am_eric',.75),friend=mix('am_fenrir','am_liam',.7),rep=k.get_voice_style('am_echo'),scream=k.get_voice_style('af_bella'))
L=dict(
s1=('nar',1.3,"In this town, everyone uses the same website. Nobody asks what happens if it closes."),
j1=('nar',1.3,"Bob stopped reading. Linda stopped walking. Dave just stopped."),
g1=('gary',1.0,"Wait, what?!"),
r1=('rep',1.2,"Breaking news! The town's research supplier has shut down!"),
g2=('gary',1.05,"There's got to be another website!"),
f1=('friend',1.1,"Gary! Gary! I think I found something!"),
f2=('friend',1.0,"Pep Geeks!"),
g4=('gary',.95,"Pep... what?"),
f5=('friend',1.12,"They show the batch numbers, everything's tested three times, and it's actually affordable!"),
f4=('friend',1.05,"So, are we good?"),
g5=('gary',1.1,"Man, let me look at the website first!"),
n3=('nar',1.25,"Now, everyone uses Pep Geeks."),
n7=('nar',1.25,"Even Dave."),
n8=('nar',1.05,"Because..."),
x1=('scream',.8,"Aaaaaah!"),x2=('gary',1.0,"Ha ha ha ha ha!"))
for id,(v,sp,t) in L.items():
    if len(sys.argv)>2 and id not in sys.argv[2:]: continue
    a,sr=k.create(t,voice=V[v],speed=sp,lang='en-us',trim=False); e=np.abs(a)>.012; i=np.flatnonzero(e); a=a[max(0,i[0]-int(.03*sr)):i[-1]+int(.09*sr)]
    n=int(.012*sr); a[:n]*=np.linspace(0,1,n); n=int(.06*sr); a[-n:]*=np.linspace(1,0,n); a=a/np.abs(a).max()*.9
    w=int(.01*sr); q=np.array([np.abs(a[j:j+w]).max() for j in range(0,len(a),w)])<.02; gaps=[]; c=0
    for j,x in enumerate(q):
        if x: c+=1
        else:
            if c>=8: gaps.append((round((j-c)/100,2),round(c/100,2)))
            c=0
    sf.write(f'{S}/vo/{id}.wav',a,sr); print(id,f'{len(a)/sr:.2f}s {len(t.split())/(len(a)/sr)*60:.0f}wpm pauses',gaps,flush=True)
