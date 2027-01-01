import sherpa_onnx as s,numpy as np,librosa
T='/tmp/claude-0/s/117619091743/scratchpad/tts/'
def sup():
    d=T+'sherpa-onnx-supertonic-tts-int8-2026-03-06/'; m=s.OfflineTtsModelConfig(); m.supertonic=s.OfflineTtsSupertonicModelConfig(d+'duration_predictor.int8.onnx',d+'text_encoder.int8.onnx',d+'vector_estimator.int8.onnx',d+'vocoder.int8.onnx',d+'tts.json',d+'unicode_indexer.bin',d+'voice.bin'); m.num_threads=2; c=s.OfflineTtsConfig(); c.model=m; return s.OfflineTts(c)
def pock():
    d=T+'sherpa-onnx-pocket-tts-2026-01-26/'; m=s.OfflineTtsModelConfig(); m.pocket=s.OfflineTtsPocketModelConfig(d+'lm_flow.onnx',d+'lm_main.onnx',d+'encoder.onnx',d+'decoder.onnx',d+'text_conditioner.onnx',d+'vocab.json',d+'token_scores.json'); m.num_threads=2; c=s.OfflineTtsConfig(); c.model=m; return s.OfflineTts(c)
def gen(t,text,sid=0,speed=1.0,steps=16,ref=None,rsr=0,**ex):
    g=s.GenerationConfig(); g.sid=sid; g.speed=speed; g.num_steps=steps; g.silence_scale=1.0
    if ref is not None: g.reference_audio=ref; g.reference_sample_rate=rsr; e=dict(ex)
    else: e=dict(lang='en')
    g.extra={k:str(v) for k,v in e.items()}
    a=t.generate(text,g); return np.array(a.samples,dtype='float32'),a.sample_rate
def expr(a,sr):
    y=librosa.resample(a,orig_sr=sr,target_sr=16000); f,v,_=librosa.pyin(y,fmin=65,fmax=420,sr=16000,hop_length=320); g=f[v&~np.isnan(f)]
    if len(g)<8: return 0,0,0
    st=12*np.log2(g/np.median(g)); return float(np.median(g)),float(np.std(st)),float(np.percentile(st,95)-np.percentile(st,5))
