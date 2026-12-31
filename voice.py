"""Narration for a reel. usage: python3 voice.py REEL_FOLDER [speed] [gap]   (reads script.txt, writes voice.wav)
A script with blank lines (a lecture) is read paragraph by paragraph with a pause of `gap` seconds between them.
SAY = respellings in phonemes for words the reader gets wrong. Needs kokoro-v1.0.onnx and voices-v1.0.bin in models/ (or set KOKORO_DIR)."""
import os,sys,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=os.path.dirname(os.path.abspath(__file__));D=os.environ.get('KOKORO_DIR',R+'/models');T=sys.argv[1];SP=float(sys.argv[2]) if len(sys.argv)>2 else 1.08;GAP=float(sys.argv[3]) if len(sys.argv)>3 else .6
k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin');P=[re.sub(r'\s+',' ',p).strip() for p in open(T+'/script.txt').read().strip().split('\n\n')];o=[]
SAY=dict(l.rstrip('\n').split('\t') for l in open(T+'/say.txt')) if os.path.exists(T+'/say.txt') else {}      # phonemes as produced -> phonemes wanted
for p in P:
    q=k.tokenizer.phonemize(p,'en-us')
    for a,b in SAY.items():q=q.replace(a,b)
    if '-v' in sys.argv:print(p[:50],'|',q)
    a,r=k.create(q,voice='am_michael',speed=SP,lang='en-us',is_phonemes=True)
    if len(P)>1:i=np.flatnonzero(np.abs(a)>.006);a=a[max(i[0]-int(.04*r),0):i[-1]+int(.12*r)]
    o+=[a.astype(np.float32),np.zeros(int(GAP*r),np.float32)]
a=np.concatenate(o[:-1]);sf.write(T+'/voice.wav',a,r);print('voice seconds',round(len(a)/r,2))
