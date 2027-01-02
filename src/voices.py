"""Expressive voices: Pocket TTS performing in the style of short synthetic reference reads. Best of several takes.
usage: voices.py OUTDIR line..."""
import sys,re,difflib,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/tmp/claude-0/s/117619091743/scratchpad/scripts'); from eng import *
d='/tmp/claude-0/s/117619091743/scratchpad/tools/asr/sherpa-onnx-whisper-base.en/base.en-'; A=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2,tail_paddings=800)
REF=dict(nar=(6,1.25,"Every winter, somebody in this town goes missing. And every winter, we all pretend that nothing happened! Funny, isn't it?"),
gary=(5,1.25,"No way! You have got to be kidding me! Who would do that?! Oh man, oh man, this is bad. This is really, really bad!"),
friend=(8,1.3,"Dude! Dude! You are not going to believe this! I just saw it with my own eyes! It's amazing, come on, look!"),
rep=(7,1.25,"We interrupt this program! This is a live report from the scene, and folks, it is absolute chaos out here!"),
dave=(7,1.3,"Uh, hey guys? I've got kind of a weird question. Is anybody else, you know, a little bit worried?"))
L=dict(s1=('nar',"In this town, everyone uses the same website. Nobody asks what happens if it closes.",4.62),j1=('nar',"Bob stopped reading. Linda stopped walking. And Dave just stopped.",3.02),n3=('nar',"Now everyone uses Pep Geeks.",1.55),
g1=('gary',"Wait, what?! What?!",1.15),q1=('gary',"It was one email!",1.15),q2=('gary',"Why doesn't everyone use this?",1.6),g2=('gary',"There's gotta be another website!",1.5),g4=('gary',"Pep... what?",.85),g5=('gary',"Man, let me look at the website first!",1.85),
r1=('rep',"Breaking news! Amino Club has shut down!",2.85),f1=('friend',"Gary! Gary! I think I found something!",1.8),f2=('friend',"Pep Geeks!",.85),f5=('friend',"They show the batch numbers, everything's tested three times, and it's actually affordable!",4.5),d1=('dave',"Wait, so what if this one closes?",1.6))
L.update(k1=('gary',"Bro, tell me you heard.",1.3),k2=('friend',"Heard what?",.8),k3=('gary',"My research supplier's shutting down.",1.9),k4=('friend',"Again?!",.7),k5=('gary',"Yeah, apparently everyone's closing.",1.8),k6=('friend',"So now what?",.95),
k7=('friend',"Bro, relax. Look.",1.4),k8=('gary',"Pep Geeks? Never heard of it.",1.8),k9=('friend',"Well, there's your answer.",1.3),k10=('gary',"Well, that didn't take long.",1.4),k11=('friend',"Told you.",.7),k12=('gary',"Alright, bro.",.9))
def asr(a,sr): q=A.create_stream(); q.accept_waveform(16000,np.pad(librosa.resample(a,orig_sr=sr,target_sr=16000),(3200,8000))); A.decode_stream(q); return q.result.text.strip()
n=lambda x:re.sub(r'[^a-z ]','',x.lower().replace('...',' ').replace('got to be','gotta be').replace('pepgeeks','pep geeks')).split()
def cut(a,sr): i=np.flatnonzero(np.abs(a)>.015*np.abs(a).max()+.004); a=a[max(0,i[0]-int(.02*sr)):i[-1]+int(.07*sr)].copy(); m=int(.01*sr); a[:m]*=np.linspace(0,1,m); m=int(.05*sr); a[-m:]*=np.linspace(1,0,m); return a
su,po=sup(),pock()
for id in sys.argv[2:]:
    who,tx,lim=L[id]; sid,sp,rt=REF[who]; ra,rs=gen(su,rt,sid,sp); c=[]
    for tk in range(7 if lim<2 else 5):
        for eng in ('P','S') if tk<2 else ('P',):
            try: a,sr=gen(po,tx,0,1.0,steps=6,ref=ra,rsr=rs,temperature=.8,seed=11*tk+3) if eng=='P' else gen(su,tx,sid,1.15+.15*tk)
            except Exception: continue
            if len(a)<4000: continue
            a=cut(a,sr); D=len(a)/sr; h=asr(a,sr); o=difflib.SequenceMatcher(None,n(tx),n(h)).ratio(); sd=expr(a,sr)[1]; over=max(1,D/lim)
            c.append((3*o+.25*min(sd,5)-4*max(0,over-1.12)-.8*(over-1)+(.25 if eng=='P' else 0),eng,tk,D,round(o,2),round(sd,1),over,h,a,sr))
    c.sort(key=lambda x:-x[0]); q=c[0]; sf.write(f'{sys.argv[1]}/{id}_raw.wav',q[8],q[9]); r=min(q[6],1.3)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{sys.argv[1]}/{id}_raw.wav','-af',(f'atempo={r:.4f},' if r>1.005 else '')+'equalizer=f=3500:t=q:w=1:g=2,highshelf=f=7000:g=3','-ar','44100',f'{sys.argv[1]}/{id}.wav'])
    print(id,q[1],'take',q[2],f'{q[3]:.2f}s tempo x{r:.2f} match {q[4]} sd {q[5]} | {q[7]}',flush=True)
