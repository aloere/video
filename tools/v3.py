import sys,re,difflib; sys.path.insert(0,'scripts'); from eng import *; import soundfile as sf
d='tools/asr/sherpa-onnx-whisper-base.en/base.en-'; R=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=1)
def asr(a,sr): q=R.create_stream(); q.accept_waveform(16000,np.pad(librosa.resample(a,orig_sr=sr,target_sr=16000),(3200,8000))); R.decode_stream(q); return q.result.text.strip()
nn=lambda x:re.sub(r'[^a-z ]','',x.lower().replace('pepgeeks','pep geeks')).split()
L=dict(n1="In this town, you never ask the website questions.",n2="Bob asked for a batch number. His lights went out.",n3="Linda asked who tested it. Her front door disappeared.",n4="Dave asked why it cost so much. We don't talk about Dave.",n5="Last night, Gary asked all three. And the website closed.",n6="Then his laptop turned on by itself. Pep Geeks.",n7="Batch numbers, right there. Everything tested three times. Even a holiday sale!",n7b="Nobody here had ever seen a sale.",n8="So Gary asked one more question.",n9="Every light in town went out.",n10="Because...")
t=sup(); r=2**(2.5/12)
for k in sys.argv[1:]:
    x=L[k]; c=[]
    for sp in (1.1,1.18,1.26):
        a,sr=gen(t,x,5,sp); i=np.flatnonzero(abs(a)>.02*abs(a).max()); a=a[max(0,i[0]-400):i[-1]+2200]; b=librosa.resample(a,orig_sr=sr*r,target_sr=44100); o=difflib.SequenceMatcher(None,nn(x),nn(asr(b,44100))).ratio(); m,sd,_=expr(b,44100); c.append((2*o+.2*min(sd,5),sp,len(b)/44100,o,sd,m,b))
    c.sort(key=lambda z:-z[0]); q=c[0]; sf.write(f'v3/{k}.wav',q[6],44100); print(k,'speed %.2f dur %.2f match %.2f sd %.1f f0 %.0f'%q[1:6],flush=True)
