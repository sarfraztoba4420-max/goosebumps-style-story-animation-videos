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
def build(voice,out,dur,cues,cuts,pad=.010,dip=.45,loop=False):
    """cues: (name, time, loudness, {options}); a soft whoosh is added on every cut; dip = how far effects step back under the voice (DUCK in cues.py); loop = the soft bed runs through the end instead of fading out"""
    D=int(dur*SR);v=np.zeros(D);a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',voice,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32);n=min(D,len(a));v[:n]=a[:n];v*=.89/np.abs(v).max();fx=np.zeros(D);tt=np.arange(D)/SR
    for c in [('whoosh',c-.24,.50) for c in cuts]+list(cues):
        s=FX[c[0]](**(c[3] if len(c)>3 else {}));i=max(int(c[1]*SR),0);n=min(len(s),D-i)
        if n>0:fx[i:i+n]+=s[:n]*c[2]
    env=np.sqrt(np.maximum(low(v*v,6),0));duck=1-dip*np.clip(env/(.12 if dip<.5 else .07),0,1)                                      # effects step back while Michael talks
    fd=.03 if loop else .3;bed=sum(np.sin(2*np.pi*f*tt+p)*(.6+.4*np.sin(2*np.pi*.11*tt+p)) for f,p in((110,0),(164.8,1),(220,2),(277.2,3)))*pad;x=v+fx*.62*duck+bed*np.clip(tt/fd,0,1)*np.clip((dur-tt)/fd,0,1);x=np.tanh(x*1.05)*.93
    with wave.open(out,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x*32767).astype(np.int16).tobytes())
