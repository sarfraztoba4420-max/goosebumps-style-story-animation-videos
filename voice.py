"""Narration for a reel. usage: python3 voice.py REEL_FOLDER   (reads script.txt, writes voice.wav)
Needs kokoro-v1.0.onnx and voices-v1.0.bin in models/ (or set KOKORO_DIR)."""
import os,sys,soundfile as sf
from kokoro_onnx import Kokoro
R=os.path.dirname(os.path.abspath(__file__));D=os.environ.get('KOKORO_DIR',R+'/models');T=sys.argv[1]
k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
a,r=k.create(open(T+'/script.txt').read().strip(),voice='am_michael',speed=1.08,lang='en-us')
sf.write(T+'/voice.wav',a,r);print('voice seconds',round(len(a)/r,2))
