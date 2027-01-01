import sys; sys.path.insert(0,'scripts'); from eng import *; import soundfile as sf
t=sup(); X={'s1':("In this town, everyone uses the same website. Nobody asks what happens if it closes.",4.65),'j1':("Bob stopped reading. Linda stopped walking. Dave, just stopped.",3.05),'n3':("Now, everyone uses Pep Geeks.",1.6)}
for st in (1.5,2.5):
    r=2**(st/12)
    for k,(x,lim) in X.items():
        best=None
        for sp in (1.05,1.15,1.25,1.35):
            a,sr=gen(t,x,5,sp); i=np.flatnonzero(abs(a)>.02*abs(a).max()); a=a[max(0,i[0]-400):i[-1]+2500]
            b=librosa.resample(a,orig_sr=sr*r,target_sr=44100,res_type='soxr_hq') ; D=len(b)/44100; m,sd,_=expr(b,44100)
            if best is None or abs(D-lim)<abs(best[0]-lim): best=(D,m,sd,sp,b)
        sf.write(f'v2/{k}_n2_{st}.wav',best[4],44100); print(k,st,'dur %.2f f0 %.0f sd %.1f speed %.2f'%best[:4],flush=True)
