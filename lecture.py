"""Finish a landscape lecture: colour, soft cuts, anatomy labels with leader lines, headings, music, subtitles -> REEL/REEL_v1.mp4 + REEL/REEL.srt
usage: python3 lecture.py REEL                whole video (needs REEL/render/f####.png)
       python3 lecture.py REEL f,f,f OUT      only some finished frames, as pictures in OUT  (RD=folder uses other frames)
REEL/cues.py: CUT (shot times + end), HEAD (from, to, small line, big line[, colour]), LAB (from, to, pin(s), text, (x,y) of the text 0..1[, colour]), BIG (from, to, text or f(t), (x,y), size[, colour]), NOTE, SFX."""
import sys,os,json,subprocess,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.environ.setdefault('OMP_NUM_THREADS','1')
R=os.path.dirname(os.path.abspath(__file__));T=sys.argv[1].strip('/');D=f'{R}/{T}';X={};exec(open(D+'/cues.py').read(),X);FPS=24;W,H=1920,1080;RD=os.environ.get('RD',D+'/render')
CUT=X['CUT'];N=round(CUT[-1]*FPS);VER=X.get('VER','v1');WORDS=json.load(open(D+'/words.json'));FT=lambda s,b='ExtraBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf',round(s))
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1));YEL=(255,214,60)
yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j];VIG=(1-.16*np.clip(xx**2*.6+yy**2*.5,0,1))[...,None].astype(np.float32)
def grade(x):
    w,h=W//6,H//6;s=np.asarray(Image.fromarray(x).resize((w,h),Image.BOX),np.float32)/255;hot=np.clip((s.max(-1,keepdims=True)-.86)/.12,0,1)*np.clip((s.max(-1,keepdims=True)-s.min(-1,keepdims=True)-.25)*4,0,1);g=Image.fromarray((hot*s*255).astype('uint8'))
    g=sum(np.asarray(g.filter(ImageFilter.GaussianBlur(w*k)).resize((W,H),Image.BICUBIC),np.float32)/255*m for k,m in((.012,.30),(.04,.45)))*X.get('GLOW',.5);f=x.astype(np.float32)/255;f=1-(1-f)*(1-np.clip(g,0,1));f*=VIG
    l=f.mean(-1,keepdims=True);f=l+(f-l)*X.get('SAT',1.12);k=X.get('CON',.12);f=np.clip(f,0,None)*X.get('EXP',1.);f=np.where(f>.8,.8+.2*(1-np.exp(-(f-.8)/.2)),f);return f*(1-k)+f*f*(3-2*f)*k
def shotframe(f): return grade(np.asarray(Image.open(f'{RD}/f{f:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8,70,0))))
class Pen:
    """draws crisp shapes and text with one soft shadow under all of them"""
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.sh=Image.new('L',(W//2,H//2),0);s.d=ImageDraw.Draw(s.im);s.e=ImageDraw.Draw(s.sh);s.on=False
    def text(s,xy,txt,size,col=(255,255,255),anchor='lm',a=1.,w='ExtraBold'):
        F=FT(size,w);s.on=True;s.e.text((xy[0]/2+1,xy[1]/2+2),txt,font=FT(size/2,w),fill=int(230*a),anchor=anchor,stroke_width=3);s.d.text(xy,txt,font=F,fill=(*col,int(255*a)),anchor=anchor);return F.getlength(txt)
    def line(s,p,q,a=1.,w=3): s.on=True;s.e.line([p[0]/2+1,p[1]/2+1,q[0]/2+1,q[1]/2+1],fill=int(170*a),width=4);s.big(lambda d,k:d.line([p[0]*k,p[1]*k,q[0]*k,q[1]*k],fill=(255,255,255,int(255*a)),width=w*k),p,q)
    def box(s,x0,y0,x1,y1,a=1.): s.on=True;s.big(lambda d,k:d.rounded_rectangle([x0*k,y0*k,x1*k,y1*k],radius=12*k,fill=(9,14,24,int(205*a))),(x0,y0),(x1,y1))
    def dot(s,p,r,a=1.,col=(255,255,255)): s.on=True;s.e.ellipse([p[0]/2-r/2-1,p[1]/2-r/2-1,p[0]/2+r/2+2,p[1]/2+r/2+2],fill=int(200*a));s.big(lambda d,k:d.ellipse([(p[0]-r)*k,(p[1]-r)*k,(p[0]+r)*k,(p[1]+r)*k],fill=(*col,int(255*a))),(p[0]-r,p[1]-r),(p[0]+r,p[1]+r))
    def big(s,f,p,q,k=3):                                  # smooth edges: draw three times larger in a small window
        x0,y0=int(max(min(p[0],q[0])-8,0)),int(max(min(p[1],q[1])-8,0));x1,y1=int(min(max(p[0],q[0])+8,W)),int(min(max(p[1],q[1])+8,H))
        if x1<=x0 or y1<=y0:return
        t=Image.new('RGBA',((x1-x0)*k,(y1-y0)*k),(255,255,255,0));d=ImageDraw.Draw(t);o=d.line,d.ellipse
        class Sh:
            def line(_,c,**q):o[0]([v-(x0 if i%2==0 else y0)*k for i,v in enumerate(c)],**q)
            def ellipse(_,c,**q):o[1]([v-(x0 if i%2==0 else y0)*k for i,v in enumerate(c)],**q)
            def rounded_rectangle(_,c,**q):d.rounded_rectangle([v-(x0 if i%2==0 else y0)*k for i,v in enumerate(c)],**q)
        f(Sh(),k);s.im.alpha_composite(t.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0))
    def put(s,I):
        if not s.on:return I
        sh=Image.new('RGBA',(W,H),(4,8,14,0));sh.putalpha(s.sh.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR).point(lambda v:int(min(v*.95,200))));I=I.convert('RGBA');I.alpha_composite(sh);I.alpha_composite(s.im);return I.convert('RGB')
def overlay(I,f):
    t=f/FPS;P=Pen();hs=max([ez(q[0],q[0]+.35,t)*(1-ez(q[1]-.3,q[1],t)) for q in X.get('HEAD',[])]+[0]);I=Image.composite(Image.new('RGB',(W,H),(5,9,16)),I,HG.point(lambda v:int(v*hs))) if hs>0 else I;pf=f'{RD}/p{f:04d}.json';pins=json.load(open(pf)) if os.path.exists(pf) else {}
    for q in X.get('HEAD',[]):
        a,b,sm_,bg=q[:4];col=q[4] if len(q)>4 else YEL
        if a<=t<b:
            al=ez(a,a+.35,t)*(1-ez(b-.3,b,t));dx=-46*(1-ez(a,a+.45,t));P.line((84+dx,916),(84+dx,916+96*ez(a,a+.45,t)),al,7);P.text((112+dx,934),sm_,38,col,a=al);P.text((112+dx,988),bg,54,a=al) if bg else 0
    for q in X.get('LAB',[]):
        a,b,pn,txt,(x,y)=q[:5];col=q[5] if len(q)>5 else (255,255,255)
        if a<=t<b:
            pn=[pn] if isinstance(pn,str) else pn;al=1-ez(b-.25,b,t);x*=W;y*=H;L=txt.split('\n');sz=46;tw=max(FT(sz).getlength(l) for l in L);left=x<np.mean([pins[p][0]*W for p in pn if p in pins] or [W/2]);g=ez(a,a+.32,t)
            for p in pn:
                if p not in pins:continue
                px,py=pins[p][0]*W,pins[p][1]*H;ex=x+(tw/2+(20 if len(q)>5 else 18))*(1 if left else -1)
                if abs(px-x)<tw/2+30: ex=x;ey=y+(sz*.62*len(L)+6)*(1 if py>y else -1)
                else: ey=y
                P.line((px,py),(px+(ex-px)*g,py+(ey-py)*g),al);P.dot((px,py),8*min(1,ez(a-.05,a+.12,t)+.2),al)
            ta=ez(a+.18,a+.42,t)*al
            if len(q)>5:P.box(x-tw/2-20,y-sz*.58*len(L)-9,x+tw/2+20,y+sz*.58*len(L)+9,ta)      # coloured words get a dark box, readable on pale bone
            for i,l in enumerate(L):P.text((x,y+(i-(len(L)-1)/2)*sz*1.16),l,sz,col,'mm',ta)
    for q in X.get('BIG',[]):
        a,b,txt,(x,y),sz=q[:5];col=q[5] if len(q)>5 else (255,255,255)
        if a<=t<b:
            al=ez(a,a+.22,t)*(1-ez(b-.25,b,t));z=sz*(1.10-.10*ez(a,a+.28,t));s=txt(t) if callable(txt) else txt
            for i,l in enumerate(s.split('\n')):P.text((x*W,y*H+i*sz*1.15),l,z,col,'mm',al)
    for a,b,txt in X.get('NOTE',[]):
        if a<=t<b:al=ez(a,a+.4,t)*(1-ez(b-.3,b,t));P.box(W-76-FT(28,'Medium').getlength(txt),H-74,W-44,H-26,al);P.text((W-60,H-50),txt,28,(232,238,246),'rm',al,'Medium')
    return P.put(I)
HG=Image.fromarray((255*.80*np.clip((yy-.42)/.45,0,1)**1.2*np.clip((.55-xx)/1.1,0,1)**.8).astype(np.uint8));FAD=5
def frame(f):
    t=f/FPS;x=shotframe(f);k=[c for c in CUT[1:-1] if 0<=f-int(np.ceil(c*FPS-1e-6))<FAD]
    if k and not os.environ.get('RD'): c=int(np.ceil(k[0]*FPS-1e-6));u=(f-c+1)/(FAD+1);x=x*u+shotframe(c-1)*(1-u)
    x=x*(ez(-.1,.35,t)*(1-ez(CUT[-1]-.8,CUT[-1]-.05,t)));return overlay(Image.fromarray((x*255).clip(0,255).astype(np.uint8)),f).tobytes()
# ---------- sound ----------
def music(dur,SR=48000):
    """slow warm chords with a few soft bell notes: tense (minor) until X['TURN'], hopeful (major) after it"""
    from scipy.signal import butter,sosfilt,fftconvolve
    r=np.random.default_rng(5);n=int(dur*SR);o=np.zeros((n,2));hz=lambda m:440*2**((m-69)/12);turn=X.get('TURN',dur/2);A=[(45,52,60,64,71),(41,48,57,60,67),(38,50,57,60,65),(40,47,55,62,67)];B=[(48,55,60,64,71),(43,50,59,62,67),(45,52,60,64,67),(41,48,57,60,64)];st=8.;i=0;t0=0.
    while t0<dur:
        C=(A if t0<turn else B)[i%4];L=int(min(st+3.5,dur-t0)*SR)
        if L<SR:break
        q=np.arange(L)/SR;e=np.clip(q/2.6,0,1)**1.5*np.clip((st+3.5-q)/3.5,0,1)**1.5;k0=int(t0*SR)
        for j,m in enumerate(C):
            for det,pan in((-.06,.3),(.05,.7)):
                f=hz(m+det);w=sum(np.sin(2*np.pi*f*h*q+j*1.7+h)*a for h,a in((1,1.),(2,.28),(3,.10)))*e*(.9 if j<2 else .55);o[k0:k0+L,0]+=w*(1-pan);o[k0:k0+L,1]+=w*pan
        for j in range(4):
            s=t0+j*2+(1. if j%2 else 0)*0;m=C[2+int(r.integers(0,3))]+12;k1=int(s*SR);M=min(int(3.5*SR),n-k1)
            if M<100 or r.random()<.25:continue
            q=np.arange(M)/SR;f=hz(m);w=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*2*f*q)*np.exp(-q*3)+.12*np.sin(2*np.pi*3.01*f*q)*np.exp(-q*6))*np.exp(-q*1.7)*np.clip(q*120,0,1)*.55;p=r.uniform(.25,.75);o[k1:k1+M,0]+=w*(1-p);o[k1:k1+M,1]+=w*p
        t0+=st;i+=1
    q=np.arange(int(2.6*SR))/SR;ir=r.normal(size=(len(q),2))*np.exp(-q*2.4)[:,None];ir=sosfilt(butter(1,[250,3200],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(o[:,c],ir[:,c])[:n] for c in(0,1)],1);o=o*.7+wet*.5
    return sosfilt(butter(1,[70,5200],'band',fs=SR,output='sos'),o,axis=0)/np.sqrt((o**2).mean())
def mix(out):
    import sound;SR=48000;D_=int(N/FPS*SR);v=np.zeros(D_);a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/voice.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32);n=min(D_,len(a));v[:n]=a[:n];v*=.89/np.abs(v).max();fx=np.zeros(D_)
    for c in [('whoosh',c-.2,.16,dict(d=.5,f=520)) for c in CUT[1:-1]]+list(X.get('SFX',[])):
        s=sound.FX[c[0]](**(c[3] if len(c)>3 else {}));i=max(int(c[1]*SR),0);n=min(len(s),D_-i)
        if n>0:fx[i:i+n]+=s[:n]*c[2]
    env=np.sqrt(np.maximum(sound.low(v*v,2.5),0));dk=np.clip(env/.08,0,1);tt=np.arange(D_)/SR;rms=np.sqrt((v[np.abs(v)>.02]**2).mean());m=music(N/FPS)*(rms*X.get('MUSIC',.115)*(1-.42*dk)*np.clip(tt/2,0,1)*np.clip((N/FPS-tt)/2.5,0,1))[:,None];x=(v+fx*.5*(1-.5*dk))[:,None]+m;x=np.tanh(x*1.03)*.93
    with wave.open(out,'wb') as o:o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x*32767).astype(np.int16).tobytes())
def srt(out):
    """subtitles: whole phrases, at most two lines of 42 letters"""
    C=[];c=[]
    for i,(a,b,w) in enumerate(WORDS):
        if c and len(' '.join(q[2] for q in c)+' '+w)>78: C.append(c);c=[]
        c.append((a,b,w))
        if w[-1] in '.?!' or (w[-1] in ',:' and len(' '.join(q[2] for q in c))>42): C.append(c);c=[]
    if c:C.append(c)
    s=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000);o=open(out,'w')
    for i,c in enumerate(C):
        e=min(c[-1][1]+.35,C[i+1][0][0]-.02 if i+1<len(C) else 1e9);w=[q[2] for q in c];t=' '.join(w)
        if len(t)>42: k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:]))));t=' '.join(w[:k])+'\n'+' '.join(w[k:])
        o.write(f'{i+1}\n{s(c[0][0])} --> {s(max(e,c[0][0]+.5))}\n{t}\n\n')
if __name__=='__main__':
    if len(sys.argv)>3:
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): Image.frombytes('RGB',(W,H),frame(f)).save(f'{sys.argv[3]}/f{f:04d}.png')
        sys.exit()
    srt(f'{D}/{T}.srt');mix(D+'/mix.wav')
    if len(sys.argv)>2 and sys.argv[2]=='sound':sys.exit()
    miss=[f for f in range(N) if not os.path.exists(f'{RD}/f{f:04d}.png')];assert not miss,('frames missing',miss[:20],len(miss))
    from multiprocessing import Pool
    pool=Pool(4);out=f'{D}/{T}_{VER}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',D+'/mix.wav','-c:v','libx264','-crf','18','-maxrate','14M','-bufsize','28M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5,aresample=192000,alimiter=limit=.7:level=false:attack=1:release=60','-ar','48000','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for b in pool.imap(frame,range(N),chunksize=4):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0;pool.close();print(out,round(os.path.getsize(out)/1e6,1),'MB')
