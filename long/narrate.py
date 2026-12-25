"""Narration and timeline of a long video. usage: python3 long/narrate.py VIDEO   (needs the voice model, see voice.py)
story.py -> voice.wav, words.json (start, end, word) and timeline.json (one entry per shot: id, src, a, b, start frame f0, frames n, cam)"""
import sys,os,json,re,difflib,importlib
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import numpy as np,soundfile as sf
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R);V=sys.argv[1];D=f'{R}/long/{V}';FPS=24
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
K=os.environ.get('KOKORO_DIR',R+'/models');ko=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin');wh=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2)
M=importlib.import_module(f'long.{V}.story');SAY=getattr(M,'SAY',{});GAP=getattr(M,'GAP',{});key=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
def tight(x,r,M_):                                       # shorten long silences, trim the ends
    n=int(.01*r);k=len(x)//n;q=np.sqrt((x[:k*n].reshape(k,n)**2).mean(1))<.012;keep=np.ones(len(x),bool);i=0
    while i<k:
        j=i
        while j<k and q[j]:j+=1
        lim=M_ if i>0 and j<k else .06
        if (j-i)*.01>lim: a=i+int(lim*50);b=j-int(lim*50);keep[a*n:b*n]=False
        i=max(j,i+1)
    e=np.flatnonzero(np.diff(keep.astype(int)));f=int(.004*r);w=np.ones(len(x),np.float32)
    for p in e: w[max(p-f,0):p+1]*=np.linspace(1,0,len(w[max(p-f,0):p+1]));w[p+1:p+1+f]*=np.linspace(0,1,len(w[p+1:p+1+f]))
    return (x*w)[keep]
def times(x,r,S):
    d=len(x)/r;n=int(d*16000);y=np.interp(np.arange(n)*r/16000,np.arange(len(x)),x).astype(np.float32);s,_=wh.transcribe(y,word_timestamps=True,beam_size=5,condition_on_previous_text=False);H=[(w.start,w.end,w.word.strip()) for g in s for w in g.words];O=[None]*len(S)
    for i,j,m in difflib.SequenceMatcher(None,[key(w) for w in S],[key(h[2]) for h in H],autojunk=False).get_matching_blocks():
        for q in range(m):O[i+q]=[H[j+q][0],H[j+q][1]]
    miss=[S[i] for i,o in enumerate(O) if o is None];i=0
    while i<len(S):
        if O[i] is None:
            j=i
            while j<len(S) and O[j] is None:j+=1
            t0=O[i-1][1] if i else 0.;t1=O[j][0] if j<len(S) else d
            for q in range(i,j):O[q]=[t0+(t1-t0)*(q-i)/(j-i),t0+(t1-t0)*(q-i+1)/(j-i)]
            i=j
        else:i+=1
    return O,miss,' '.join(h[2] for h in H)
CUTS={}
def srcrange(src):
    r,l=src.split(':')
    if r=='new':return 0.,None
    if r not in CUTS:CUTS[r]=eval(re.search(r'^CUT=(\[.*?\])',open(f'{R}/{r}/anim.py').read(),re.M).group(1))
    L=dict(door='ABCDEFGHIJKMNO',window='ACDEFGHIK').get(r,'ABCDEFGHIJKLMNOP');i=L.index(l);return CUTS[r][i],CUTS[r][i+1]
out=[];W=[];T=[];t=0.;sr=None;n=0;secs=[]
for sk,title,L in M.STORY:
    txt=' '.join(x[1] for x in L);say=txt
    for a,b in SAY.items():say=say.replace(a,b)
    x,sr=ko.create(say,voice='am_michael',speed=1.08,lang='en-us');x=tight(np.asarray(x,np.float32),sr,M.PAUSE);S=txt.split();O,miss,heard=times(x,sr,S);lead=GAP.get(sk,.55) if t else .12
    x=np.concatenate([np.zeros(int(lead*sr),np.float32),x]);W0=len(W);W+=[[round(t+lead+float(o[0]),2),round(t+lead+float(o[1]),2),w] for o,w in zip(O,S)];i=W0;secs.append([sk,title,round(t,3)])
    for src,s,o in L:T.append([src,s,o,(t if i==W0 else max(W[i][0]-.10,0)),sk]);i+=len(s.split())
    out.append(x);t+=len(x)/sr;print(sk,title,round(len(x)/sr,1),'s guessed:',miss,'\n   ',heard if miss else '',flush=True)
end=t+M.TAIL;out.append(np.zeros(int(M.TAIL*sr),np.float32));sf.write(D+'/voice.wav',np.concatenate(out),sr);json.dump(W,open(D+'/words.json','w'));F=[round(q[3]*FPS) for q in T]+[round(end*FPS)];J=[]
for i,(src,s,o,_,sk) in enumerate(T):
    n=F[i+1]-F[i];o=dict(o);P=o.pop('split',None) or [o];ws=np.cumsum([0]+[float(p.get('w',1)) for p in P]);g=[F[i]+round(n*w/ws[-1]) for w in ws]
    for j,p in enumerate(P):                             # one line of narration can be shown as several shots
        p={**{k:v for k,v in o.items()},**p};p.pop('w',None);q=p.pop('src',src);a,b=srcrange(q);a=p.pop('a',a);b=p.pop('b',b);d=(g[j+1]-g[j])/FPS;b=a+d if b is None else b;J.append(dict(id='s%03d'%len(J),src=q,a=a,b=b,f0=g[j],n=g[j+1]-g[j],sec=sk,cam=p,text=s if j==0 else ''))
json.dump(dict(fps=FPS,frames=F[-1],sections=secs,shots=J),open(D+'/timeline.json','w'),indent=0);print('total',round(end,1),'s',F[-1],'frames')
for q in J:print(q['id'],q['src'],round(q['n']/FPS,2),'slow x%.2f'%(q['n']/FPS/(q['b']-q['a'])))
