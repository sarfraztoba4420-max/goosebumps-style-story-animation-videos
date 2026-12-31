"""Sound effects made from scratch, and the mix with the voice. Used by edit.py."""
import numpy as np,subprocess,wave
from scipy.signal import butter,sosfilt
SR=48000;r=np.random.default_rng(1)
q_=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def low(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
noise=lambda n:r.normal(0,1,n)
def whoosh(d=.45,f=900):                           # air rushing past, louder in the middle
    n=int(d*SR);u=np.linspace(0,1,n);x=noise(n);a=low(x,f*.45);b=band(x,f*.5,f*2.2);k=np.sin(np.pi*u);return (a*.9*(1-k)+b*.8*k)*k**2
def thump(f=95,d=.35): q=q_(d);return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*6))*np.exp(-q*12)
def tick(f=1500,d=.07): q=q_(d);return np.sin(2*np.pi*f*q)*np.exp(-q*70)
def crack(d=.30,f=70): q=q_(d);return noise(len(q))*np.exp(-q*85)*.9+np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*30))/30*6))*np.exp(-q*13)*.9
def pop(f=320,d=.10): q=q_(d);return np.sin(2*np.pi*(f*q+f*4*q*q))*np.exp(-q*42)*np.clip(q*900,0,1)
def ding(f=1320,d=.9): q=q_(d);return sum(np.sin(2*np.pi*f*m*q)*k*np.exp(-q*e) for m,k,e in((1,.6,5),(2.01,.25,8),(3.02,.12,13)))
def clink(f=2600,d=.5): q=q_(d);return sum(np.sin(2*np.pi*f*m*q+m)*k*np.exp(-q*e) for m,k,e in((1,.5,11),(1.48,.35,15),(2.23,.3,20),(3.1,.2,28)))+noise(len(q))*np.exp(-q*300)*.4
def squish(d=.35): q=q_(d);n=len(q);u=q/d;return band(noise(n),180,900)*np.sin(np.pi*u)**1.5*(.55+.45*np.sin(2*np.pi*(17*q+30*q*q)))*1.6
def zipp(d=.5,f=1400): q=q_(d);u=q/d;return band(noise(len(q)),f*.6,f*2)*(.35+.65*(np.sin(2*np.pi*(60*q+60*q*q))>0))*np.sin(np.pi*u)*.8       # thread pulled through
def fizz(d,rate=38,lo=500,hi=1700):                 # little bubbles
    o=np.zeros(int(d*SR))
    for _ in range(int(d*rate)): q=q_(r.uniform(.02,.05));n=len(q);k=r.integers(0,max(1,len(o)-n));f=r.uniform(lo,hi);o[k:k+n]+=np.sin(2*np.pi*(f*q+f*3*q*q))*np.sin(np.pi*np.linspace(0,1,n))*r.uniform(.2,1)
    return o
def rise(d,a=70,b=260): n=int(d*SR);u=np.linspace(0,1,n);return np.sin(2*np.pi*np.cumsum(a+(b-a)*u**2)/SR)*u**2*(1-u**30)
def motor(d,f=120,g=0.): q=q_(d);u=q/d;ph=np.cumsum(f*(1+g*u))/SR*2*np.pi;return (np.sin(ph)+.5*np.sin(2*ph+1)+.35*np.sin(3*ph)+.25*band(noise(len(q)),700,4000))*np.clip(u*12,0,1)*np.clip((1-u)*12,0,1)*.5
def hum(d,f=50): q=q_(d);u=q/d;return (np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)+.35*np.sin(6*np.pi*f*q+.5)+.2*np.sin(2*np.pi*9*f*q))*np.clip(u*8,0,1)*np.clip((1-u)*8,0,1)*.45
def splash(d=.7): q=q_(d);return band(noise(len(q)),300,3500)*np.exp(-q*7)*np.clip(q*200,0,1)+np.sin(2*np.pi*(160*q+200*q*q))*np.exp(-q*14)*.7
def heart(): q=q_(.5);a=np.sin(2*np.pi*52*q)*np.exp(-q*18);o=a.copy();k=int(.17*SR);o[k:]+=.7*a[:-k];return o
def boom(d=1.2,f=48): q=q_(d);return np.sin(2*np.pi*(f*q+30*(1-np.exp(-q*14))/14*2))*np.exp(-q*4)+low(noise(len(q)),500)*np.exp(-q*9)*1.2
def scrape(d=.6): q=q_(d);u=q/d;return band(noise(len(q)),1800,6000)*np.sin(np.pi*u)*(.6+.4*np.sin(2*np.pi*31*q))*.7
FX={k:v for k,v in globals().items() if callable(v) and k not in('q_','band','low','noise','butter','sosfilt')}
def pluck(f,d=.5): q=q_(d);return (np.sin(2*np.pi*f*q)+.35*np.sin(4*np.pi*f*q)*np.exp(-q*9)+.18*np.sin(2*np.pi*3.98*f*q)*np.exp(-q*26))*np.exp(-q*7)*np.clip(q*400,0,1)
def music(dur,parts,bpm=100):
    """own score in D minor. parts: (start time, level) with level 0 = held breath, 1 = dark pulse, 2 = pulse and plucks, 3 = full beat, 4 = warm (major) ending"""
    D=int(dur*SR)+SR*3;o=np.zeros(D);b=60/bpm;lev=lambda t:[k for a,k in parts if a<=t+1e-6][-1];CH=[(146.8,174.6,220.,329.6),(116.5,174.6,233.1,293.7),(174.6,220.,261.6,349.2),(130.8,196.,261.6,329.6)];ARP=(0,2,1,3,2,1,3,2)
    def add(t,x,k): i=int(t*SR);n=min(len(x),D-i);o[i:i+n]+=x[:n]*k if n>0 else 0
    n8=int(dur/(b/2))+1;hat=noise(int(.05*SR));hat=(hat-low(hat,7000))*np.exp(-q_(.05)*90);kick=lambda:thump(52,.30)
    for i in range(n8):
        t=i*b/2;k=lev(t);c=CH[(i//16)%4]
        if k>=1 and i%8 in(0,3): x=q_(.55);add(t,np.sin(2*np.pi*c[0]/2*x)*np.exp(-x*4)*np.clip(x*150,0,1)+.3*np.sin(2*np.pi*c[0]*x)*np.exp(-x*7),.34)
        if k>=2: add(t,pluck(c[ARP[i%8]]*2),.085 if i%2 else .12)
        if k>=3:
            if i%4==0:add(t,kick(),.42)
            if i%2:add(t,hat,.05)
        elif k==1 and i%8==0:add(t,kick(),.30)
    for j in range(int(dur/(8*b))+1):                                                                          # one soft chord every two bars
        q=q_(8*b+1.2);e=np.clip(q/1.2,0,1)*np.clip((q[-1]-q)/1.2,0,1);x=sum(np.sin(2*np.pi*f*m*q+a) for a,f in enumerate(CH[j%4]) for m in(1,1.004,.5));add(j*8*b,x*e,.012)
    for a,k in parts:
        if k==0 or a==0:continue
        x=rise(1.2,90,300);add(max(a-1.2,0),x,.10)
    return low(o[:int(dur*SR)],9000)
def build(voice,out,dur,cues,cuts,pad=.010,parts=None,talk=True,wh=.50):
    """cues: (name, time, loudness, {options}); a soft whoosh is added on every cut"""
    D=int(dur*SR);v=np.zeros(D);a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',voice,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32);n=min(D,len(a));v[:n]=a[:n];v*=.89/np.abs(v).max();fx=np.zeros(D);tt=np.arange(D)/SR
    for c in [('whoosh',c-.24,wh) for c in cuts]+list(cues):
        s=FX[c[0]](**(c[3] if len(c)>3 else {}));i=max(int(c[1]*SR),0);n=min(len(s),D-i)
        if n>0:fx[i:i+n]+=s[:n]*c[2]
    env=np.sqrt(np.maximum(low(v*v,6),0));duck=1-.45*np.clip(env/.12,0,1)                                      # effects step back while Michael talks
    bed=sum(np.sin(2*np.pi*f*tt+p)*(.6+.4*np.sin(2*np.pi*.11*tt+p)) for f,p in((110,0),(164.8,1),(220,2),(277.2,3)))*pad;x=(v if talk else 0)+fx*(.62*duck if talk else .85)+bed*np.clip(tt/.3,0,1)*np.clip((dur-tt)/.3,0,1)
    if parts: x=x+music(dur,parts)*(.55*(1-.35*np.clip(env/.12,0,1)) if talk else 1.25)*np.clip((dur-tt)/.5,0,1)
    x=np.tanh(x*1.05)*.93
    with wave.open(out,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x*32767).astype(np.int16).tobytes())
