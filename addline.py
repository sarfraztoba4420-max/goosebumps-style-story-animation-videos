"""Add the spoken follow line to a finished narration.
usage: python3 addline.py REEL START "line"    START = where the last scene of the story ends (seconds)
Changes voice.wav, script.txt and words.json; prints when the line ends. Refuses to add the same line twice."""
import os,sys,json,subprocess,tempfile,numpy as np,soundfile as sf
R=os.path.dirname(os.path.abspath(__file__));D=os.environ.get('KOKORO_DIR',R+'/models');T,A,L=sys.argv[1].strip('/'),float(sys.argv[2]),sys.argv[3].strip()
os.chdir(R);s=open(T+'/script.txt').read().strip();assert L not in s,'line is already there'
from kokoro_onnx import Kokoro
a,r=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin').create(L,voice='am_michael',speed=1.08,lang='en-us');x,q=sf.read(T+'/voice.wav',dtype='float32');assert q==r and len(x)/r<A+.08,(q,r,len(x)/r)
i=np.argmax(np.abs(a)>.01);a=a[max(i-240,0):];n=int((A+.10)*r)
with tempfile.TemporaryDirectory() as t:
    sf.write(t+'/voice.wav',a,r);open(t+'/script.txt','w').write(L);print(subprocess.run([sys.executable,'timing.py',t],capture_output=True,text=True).stdout.split(' ',1)[1].strip());w=json.load(open(t+'/words.json'))
W=json.load(open(T+'/words.json'))+[[round(p+n/r,2),round(e+n/r,2),k] for p,e,k in w]
sf.write(T+'/voice.wav',np.concatenate([x,np.zeros(n-len(x),np.float32),a]),r);json.dump(W,open(T+'/words.json','w'));open(T+'/script.txt','w').write(s+' '+L+'\n');print(T,'ends',W[-1][1],[(k[0],k[2]) for k in W[-len(w):]])
