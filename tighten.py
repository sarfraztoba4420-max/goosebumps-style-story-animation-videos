"""Shorten long silences in a narration. usage: python3 tighten.py REEL [longest pause in seconds, 0.30]   (changes voice.wav; run before timing.py)"""
import sys,numpy as np,soundfile as sf
T=sys.argv[1].strip('/');M=float(sys.argv[2]) if len(sys.argv)>2 else .30;x,r=sf.read(T+'/voice.wav',dtype='float32');n=int(.01*r);k=len(x)//n
q=np.sqrt((x[:k*n].reshape(k,n)**2).mean(1))<.014;keep=np.ones(len(x),bool);i=0
while i<k:
    j=i
    while j<k and q[j]:j+=1
    if (j-i)*.01>M: a=i+int(M*50);b=j-int(M*50);keep[a*n:b*n]=False
    i=max(j,i+1)
# a short fade on both sides of every removed piece, so nothing clicks
e=np.flatnonzero(np.diff(keep.astype(int)));f=int(.004*r);w=np.ones(len(x),np.float32)
for p in e: w[max(p-f,0):p+1]*=np.linspace(1,0,len(w[max(p-f,0):p+1]));w[p+1:p+1+f]*=np.linspace(0,1,len(w[p+1:p+1+f]))
sf.write(T+'/voice.wav',(x*w)[keep],r);print(T,round(len(x)/r,2),'->',round(keep.sum()/r,2))
