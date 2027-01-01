import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; exec(open('scripts/v3.py').read().split("t=sup()")[0]); t=sup(); r=2**(2.5/12)
L.update(n3="Linda asked who tested it. Her door disappeared.",n5="Last night, Gary asked all three. The website closed.",n7b="Nobody here had ever seen a sale.")
W=dict(n1=2.35,n2=2.45,n3=2.5,n4=2.55,n5=2.95,n6=2.55,n7=4.35,n7b=1.65,n8=1.7,n9=1.6,n10=.72)
for k in sys.argv[1:]:
    c=[]
    for sp in (1.24,1.32,1.4):
        a,sr=gen(t,L[k],5,sp); i=np.flatnonzero(abs(a)>.02*abs(a).max()); a=a[max(0,i[0]-300):i[-1]+1800]; b=librosa.resample(a,orig_sr=sr*r,target_sr=44100); D=len(b)/44100; o=difflib.SequenceMatcher(None,nn(L[k]),nn(asr(b,44100))).ratio(); m,sd,_=expr(b,44100); c.append((2.5*o+.2*min(sd,5)-4*max(0,D/W[k]-1.05),sp,D,o,sd,m,b))
    c.sort(key=lambda z:-z[0]); q=c[0]; sf.write(f'v3/{k}.wav',q[6],44100); print(k,'speed %.2f dur %.2f match %.2f sd %.1f f0 %.0f'%q[1:6],'target',W[k],flush=True)
