"""Assemble: ghost-fur blend, transitions, captions, sound. python3 edit.py -> goosebumps_v2.mp4"""
import numpy as np,subprocess,os,wave,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS=24;N=530;SR=48000
CAP=[(0,.56,'It grabs'),(.40,.95,'your hair'),(.95,2.3,'and yanks it upright'),(2.45,3.3,'This tiny muscle'),(3.3,4.18,'is attached'),(4.18,4.92,'to most of the hairs'),(4.92,5.8,'on your body'),(5.9,6.75,"So when you're cold"),(6.75,7.8,'or scared'),(7.8,8.4,'your nerves'),(8.4,9.7,'tell it to squeeze'),(9.8,10.6,'and the skin'),(10.6,11.08,'around the hair'),(11.08,11.8,'bulges into'),(11.8,12.9,'a goosebump'),(13.0,13.95,'In furry animals'),(13.95,15.25,'this traps warm air'),(15.25,16.6,'and makes them look bigger'),(16.85,17.8,'But your body hair'),(17.8,19.1,'is too thin for that'),(19.2,20.1,'So your body'),(20.1,20.75,'is puffing up'),(20.75,21.08,'fur'),(21.08,22.1,"you don't have")]
CAP[0]=(0,.42,'It grabs');CAP[1]=(.42,.88,'your hair');CAP[2]=(.88,2.3,'and yanks it upright')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
def layer(t):
    w=F.getlength(t);p=((720-w)/2,978);sh=Image.new('L',(720,1280),0);ImageDraw.Draw(sh).text((p[0]+2,p[1]+3),t,font=F,fill=255,stroke_width=4);sh=sh.filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*.75))
    im=Image.new('RGBA',(720,1280),(0,0,0,0));im.putalpha(sh);ImageDraw.Draw(im).text(p,t,font=F,fill='white',stroke_width=2,stroke_fill=(15,15,15));return im
LY={c[2]:layer(c[2]) for c in CAP}
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
load=lambda k,f:np.asarray(Image.open(f'render/{k}{f:04d}.png').convert('RGB').resize((720,1280),Image.LANCZOS),np.float32)
CUTS=[2.3,11.7,12.95,16.75]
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
add(whoosh(.35),1.02,.8);add(thump(120),1.15,.35);add(thump(),8.95,.5);add(thump(110),11.05,.45);add(whoosh(.8),14.0,.5);add(whoosh(.7),20.0,.5);add(whoosh(.5),21.1,.4)
for i in range(6):add(tick(1300+120*i),7.8+.17*i,.10)
pad=sum(np.sin(2*np.pi*f*tt+p)*(.6+.4*np.sin(2*np.pi*.11*tt+p)) for f,p in((110,0),(164.8,1),(220,2),(277.2,3)))*.010
mix=v+fx*.5+pad*np.clip(tt/.3,0,1)*np.clip((N/FPS-tt)/.3,0,1);mix=np.tanh(mix*1.05)*.93
with wave.open('mix.wav','wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*32767).astype(np.int16).tobytes())
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(FPS),'-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.4','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest','goosebumps_v2.mp4'],stdin=subprocess.PIPE)
for f in range(N):
    t=f/FPS;im=load('f',f)
    k=.8*ez(20.05,20.5,t)*(1-ez(21.1,21.5,t))
    if k>.004 and os.path.exists(f'render/g{f:04d}.png'):
        g=load('g',f);g=g*.75+np.array([150,205,255])*.25;im=im*(1-k)+g*k
    s=max([ez(c-.14,c,t) if t<c else 1-ez(c,c+.16,t) for c in CUTS]+[0]);im=zoomblur(im,s)
    I=Image.fromarray(im.clip(0,255).astype(np.uint8))
    for a0,b0,x in CAP:
        if a0<=t<b0:I.paste(LY[x],(0,0),LY[x])
    p.stdin.write(I.tobytes())
p.stdin.close();p.wait()
