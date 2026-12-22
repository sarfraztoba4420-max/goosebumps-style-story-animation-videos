"""Assemble: glow, transitions, captions, sound. python3 edit.py -> pistol_shrimp_v1.mp4"""
import numpy as np,subprocess,os,wave,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from grade import grade
FPS=24;N=630;SR=48000
CAP=[(0,.58,'This shrimp'),(.58,1.55,'just fired a bubble'),(1.55,2.4,'almost as hot'),(2.4,3.1,'as the surface'),(3.1,4.05,'of the sun'),(4.12,4.95,'It cocks its giant claw'),(4.95,6.1,'wide open'),(6.15,6.95,'then slams it'),(6.95,7.8,'shut'),(7.95,8.85,'A plug rams'),(8.85,9.5,'into a socket'),(9.5,10.15,'and blasts out'),(10.15,11.2,'a jet of water'),(11.2,11.95,'so fast'),(11.95,12.6,'that it rips open'),(12.6,13.55,'a bubble'),(13.68,14.1,'Then the ocean'),(14.1,15.5,'crushes that bubble'),(15.65,16.55,'For a split second'),(16.55,17.5,'it flashes with light'),(17.5,18.35,'and the shockwave'),(18.35,18.98,'knocks out'),(18.98,19.75,'its prey'),(19.75,20.4,'without the claw'),(20.4,21.7,'ever touching it'),(21.9,22.45,'And if the shrimp'),(22.45,23.9,'loses that claw?'),(24.05,24.55,'The other one'),(24.55,25.15,'grows into'),(25.15,26.25,'a new gun')]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46)
def layer(t):
    w=F.getlength(t);p=((720-w)/2,978);sh=Image.new('L',(720,1280),0);ImageDraw.Draw(sh).text((p[0]+2,p[1]+3),t,font=F,fill=255,stroke_width=4);sh=sh.filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*.75))
    im=Image.new('RGBA',(720,1280),(0,0,0,0));im.putalpha(sh);ImageDraw.Draw(im).text(p,t,font=F,fill='white',stroke_width=2,stroke_fill=(15,15,15));return im
LY={c[2]:layer(c[2]) for c in CAP}
F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',64)
def tag(x):
    im=Image.new('RGBA',(720,1280),(0,0,0,0));d=ImageDraw.Draw(im);w=F2.getlength(x);d.text(((720-w)/2,250),x,font=F2,fill=(255,214,60),stroke_width=4,stroke_fill=(20,15,5));return im
TAG=tag('8,500°F+')
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
load=lambda k,f:np.asarray(Image.open(f'render/{k}{f:04d}.png').convert('RGB').resize((720,1280),Image.LANCZOS),np.float32)
CUTS=[4.1,7.9,13.7,17.7,21.9]
def zoomblur(im,s):                # fast push through each cut, like the references
    if s<=.01:return im
    n=8+int(48*s);I=Image.fromarray(im.astype(np.uint8));acc=np.zeros_like(im)
    for i in range(n):
        z=1+s*.24*i/(n-1);w,h=720/z,1280/z;acc+=np.asarray(I.resize((720,1280),Image.BILINEAR,box=((720-w)/2,(1280-h)/2,(720+w)/2,(1280+h)/2)),np.float32)
    return acc/n
# ---- sound: soft whooshes on cuts, low thump on squeeze, quiet pad; all synthesised here ----
w=subprocess.run(['ffmpeg','-v','error','-i','voice.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
D=int(N/FPS*SR);v=np.zeros(D);a=np.frombuffer(w,np.float32);v[:min(D,len(a))]=a[:D];v*=.89/np.abs(v).max()
r=np.random.default_rng(1);fx=np.zeros(D);tt=np.arange(D)/SR
def add(s,at,g): i=max(int(at*SR),0);n=min(len(s),D-i);fx[i:i+n]+=s[:n]*g
def whoosh(d=.45):
    n=int(d*SR);x=r.normal(0,1,n);o=np.zeros(n);y=0;q=np.linspace(0,1,n);al=.02+.16*np.sin(np.pi*q)**2
    for i in range(n): y+=al[i]*(x[i]-y);o[i]=y
    return o*np.sin(np.pi*q)**2
def thump(f=95,d=.35): n=int(d*SR);q=np.arange(n)/SR;return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*6))*np.exp(-q*12)
def tick(f=1500,d=.07): n=int(d*SR);q=np.arange(n)/SR;return np.sin(2*np.pi*f*q)*np.exp(-q*70)
for c in CUTS:add(whoosh(),c-.25,.55)
def crack(d=.30,f=70):           # sharp snap: click, noise burst, low boom
    n=int(d*SR);q=np.arange(n)/SR;return r.normal(0,1,n)*np.exp(-q*85)*.9+np.sin(2*np.pi*(f*q+9*(1-np.exp(-q*30))/30*6))*np.exp(-q*13)*.9
def fizz(d):                      # bubbles
    o=np.zeros(int(d*SR))
    for _ in range(int(d*38)):
        n=int(r.uniform(.02,.05)*SR);k=r.integers(0,max(1,len(o)-n));q=np.arange(n)/SR;f=r.uniform(500,1700);o[k:k+n]+=np.sin(2*np.pi*(f*q+f*3*q*q))*np.sin(np.pi*np.linspace(0,1,n))*r.uniform(.2,1)
    return o
def rise(d,a=70,b=260): n=int(d*SR);q=np.linspace(0,1,n);return np.sin(2*np.pi*np.cumsum(a+(b-a)*q**2)/SR)*q**2*(1-q**30)
add(crack(),.55,.75);add(fizz(2.4),.65,.10);add(rise(1.3),2.05,.22);add(crack(.4,55),3.36,.65)
for i in range(7):add(tick(420+45*i,.05),4.35+.17*i,.12)
add(rise(1.2,60,150),5.7,.20);add(crack(),6.95,.85);add(fizz(.8),7.05,.10)
add(crack(.3,90),9.22,.60);add(whoosh(1.2),9.35,.8);add(fizz(3.8),9.7,.09)
for i in range(3):add(thump(80,.4),14.05+.55*i,.35)
add(rise(1.5,70,420),15.2,.25);add(crack(.6,45),16.68,1.0);add(fizz(.9),16.8,.12)
add(thump(50,.8),17.93,.8);add(whoosh(.7),18.0,.6);add(thump(110),18.42,.5);add(thump(75),19.65,.45);add(fizz(.8),18.45,.08)
add(tick(700,.09),22.75,.35);add(thump(85),23.48,.45);add(rise(1.2,90,300),24.05,.22);add(crack(),25.9,.85)
pad=sum(np.sin(2*np.pi*f*tt+p)*(.6+.4*np.sin(2*np.pi*.11*tt+p)) for f,p in((110,0),(164.8,1),(220,2),(277.2,3)))*.010
mix=v+fx*.5+pad*np.clip(tt/.3,0,1)*np.clip((N/FPS-tt)/.3,0,1);mix=np.tanh(mix*1.05)*.93
with wave.open('mix.wav','wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*32767).astype(np.int16).tobytes())
def frame(f):
    t=f/FPS;im=np.asarray(grade(Image.fromarray(load('f',f).clip(0,255).astype(np.uint8))),np.float32)
    s=max([ez(c-.14,c,t) if t<c else 1-ez(c,c+.16,t) for c in CUTS]+[0]);im=zoomblur(im,s)
    I=Image.fromarray(im.clip(0,255).astype(np.uint8))
    for a0,b0,x in CAP:
        if a0<=t<b0:I.paste(LY[x],(0,0),LY[x])
    if 2.15<=t<3.9:
        q=TAG.copy();q.putalpha(TAG.getchannel('A').point(lambda v:int(v*min(1,(t-2.15)/.12,(3.9-t)/.15))));I.paste(q,(0,0),q)
    return I.tobytes()
from multiprocessing import Pool
pool=Pool(4)                      # started before ffmpeg so the pipe is not inherited
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(FPS),'-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.4','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest','pistol_shrimp_v1.mp4'],stdin=subprocess.PIPE)
for b in pool.imap(frame,range(N),chunksize=4):p.stdin.write(b)
p.stdin.close();p.wait();pool.close()
