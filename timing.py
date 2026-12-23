"""Time of every script word in a reel's voice-over. usage: python3 timing.py REEL_FOLDER   (voice.wav + script.txt -> words.json)
The speech recogniser gives the times; the words themselves always come from the script."""
import sys,json,os,re,difflib
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import numpy as np,soundfile as sf
from faster_whisper import WhisperModel
T=sys.argv[1];a,r=sf.read(T+'/voice.wav',dtype='float32');D=len(a)/r
n=int(D*16000);x=np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
s,_=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=1).transcribe(x,word_timestamps=True,beam_size=5,condition_on_previous_text=False)
H=[(w.start,w.end,w.word.strip()) for g in s for w in g.words];S=open(T+'/script.txt').read().split()
k=lambda w:re.sub(r'[^a-z0-9]','',w.lower());O=[None]*len(S)
for i,j,m in difflib.SequenceMatcher(None,[k(w) for w in S],[k(h[2]) for h in H],autojunk=False).get_matching_blocks():
    for q in range(m):O[i+q]=[H[j+q][0],H[j+q][1]]
miss=[S[i] for i,o in enumerate(O) if o is None]
i=0
while i<len(S):                                  # words heard differently share the time between their neighbours
    if O[i] is None:
        j=i
        while j<len(S) and O[j] is None:j+=1
        t0=O[i-1][1] if i else 0.;t1=O[j][0] if j<len(S) else D
        for q in range(i,j):O[q]=[t0+(t1-t0)*(q-i)/(j-i),t0+(t1-t0)*(q-i+1)/(j-i)]
        i=j
    else:i+=1
json.dump([[round(float(o[0]),2),round(float(o[1]),2),w] for o,w in zip(O,S)],open(T+'/words.json','w'))
print(T,round(D,2),'guessed:',miss,'|',' '.join(f'{o[0]:.2f}:{w}' for o,w in zip(O,S)))
