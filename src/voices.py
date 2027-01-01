import sys,json,numpy as np,soundfile as sf,librosa
import onnxruntime as ort
from kokoro_onnx import Kokoro
S=sys.argv[1]
k=Kokoro(S+'/tools/kok/kokoro.onnx',S+'/tools/kok/voices.bin')
# id: voice, speed, pitch shift (semitones), text
L=dict(
g1=('am_puck',0.95,1,"Wait. WHAT?!"),
r1=('am_eric',1.15,1,"Breaking news!"),
r2=('am_eric',1.25,1,"The town's research supplier has shut down!"),
g2=('am_puck',1.05,1,"There's GOTTA be another website!"),
f1=('am_fenrir',1.1,2,"Gary! Gary! I think I found something!"),
f2=('am_fenrir',0.9,2,"Pep Geeks!"),
g4=('am_puck',0.85,1,"Pep... what?"),
n1=('am_michael',1.1,-1.5,"Meet Pep Geeks!"),
n4=('am_michael',1.3,-1.5,"Transparent batch numbers."),
n5=('am_michael',1.2,-1.5,"Everything triple tested."),
n6=('am_michael',1.1,-1.5,"Affordable prices!"),
f4=('am_fenrir',1.05,2,"So... are we good?"),
g5=('am_puck',1.1,1,"Man, let me look at the website first!"),
n3=('am_michael',1.1,-1.5,"Pep Geeks dot com. Because..."),
s1=('am_michael',1.45,-1.5,"In this town, everyone uses the same website."),
s2=('am_michael',1.4,-1.5,"Nobody asks what happens if it closes."),
j1=('am_michael',1.45,-1.5,"Bob stopped reading. Linda stopped walking. Dave just stopped."),
x1=('af_bella',0.8,3,"Aaaaaah!"),
x2=('am_puck',1.0,2,"Ha ha ha ha ha!"))
out={}
for id,(v,sp,ps,t) in L.items():
    if len(sys.argv)>2 and id not in sys.argv[2:]: continue
    a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); a,_=librosa.effects.trim(a,top_db=38)
    a=librosa.effects.pitch_shift(a,sr=sr,n_steps=ps); a=a/np.abs(a).max()*.9
    sf.write(f'{S}/vo/{id}.wav',a,sr); d=len(a)/sr; out[id]=dict(dur=round(d,2),text=t); print(id,f'{d:.2f}s',f'{len(t.split())/d*60:.0f}wpm',flush=True)

