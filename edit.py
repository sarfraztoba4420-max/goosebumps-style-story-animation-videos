"""Finish a reel: colour, cuts, captions and sound -> REEL/REEL_v1.mp4
usage: python3 edit.py REEL            whole video (needs REEL/render/f####.png)
       python3 edit.py REEL f,f,f OUT  only some finished frames, as pictures in OUT
REEL/cues.py holds CUT (shot times + end), CAPS (caption chunks split by |, *word* = yellow), TAGS, SFX, CAPY (other caption heights: start, end, y), CHIP (the follow button that pops up in the middle of the story)
BLUR (0..1: camera motion blur, needs rail.py), ZOOMCUTS (only these cuts get the zoom push), SEAM (the last frame already flows into the first)
and LOOP (extra frames at the end that push back into the opening picture and land on frame 0, so the video repeats without a visible jump)."""
import sys,os,json,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.environ.setdefault('OMP_NUM_THREADS','1')
R=os.path.dirname(os.path.abspath(__file__));T=sys.argv[1].strip('/');D=f'{R}/{T}';X={};exec(open(D+'/cues.py').read(),X);FPS=24;W,H=1080,1920
CUT=X['CUT'];N=round(CUT[-1]*FPS);LOOP=X.get('LOOP',0);NT=N+LOOP;VER=X.get('VER','v1');FN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf';YCAP=X.get('YCAP',1462)
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
# ---- captions: chunks of the script, timed from words.json ----
WORDS=json.load(open(D+'/words.json'));CAP=[];i=0
for c in X['CAPS'].split('|'):
    w=c.split();n=len(w);got=[q[2] for q in WORDS[i:i+n]];assert [a.replace('*','') for a in w]==got,(w,got);CAP.append([WORDS[i][0]-.05,WORDS[i+n-1][1],w]);i+=n
assert i==len(WORDS),('words left without a caption',WORDS[i:])
for a,b in zip(CAP,CAP[1:]+[[CUT[-1]+1,0,0]]): a[1]=min(max(a[1]+.45,a[0]+.5),b[0])
def capimg(w,z=1.):
    s=74
    while True:
        F=ImageFont.truetype(FN,round(s*z));sp=F.getlength(' ')*1.05;L=[F.getlength(a.replace('*','')) for a in w];tot=sum(L)+sp*(len(w)-1)
        if tot<=990*z or s<44:break
        s-=2
    h=round(200*z);im=Image.new('RGBA',(W,h),(0,0,0,0));sh=Image.new('L',(W,h),0);x=(W-tot)/2;ds=ImageDraw.Draw(sh);d=ImageDraw.Draw(im);P=[]
    for a,l in zip(w,L):P.append((x,a));x+=l+sp
    for x,a in P: ds.text((x+3,h/2+5),a.replace('*',''),font=F,fill=255,stroke_width=7,anchor='lm')
    sh=sh.filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*.7));im.putalpha(sh)
    for x,a in P: d.text((x,h/2),a.replace('*',''),font=F,fill=(255,216,54) if '*' in a else 'white',stroke_width=5,stroke_fill=(12,12,14),anchor='lm')
    return im
POPS=(.80,1.07,1.03);LY=[[capimg(c[2],z) for z in(*POPS,1.)] for c in CAP]
def tagimg(txt,size=150,col=(255,214,60),y=300,z=1.,x=None):
    x=W/2 if x is None else x
    F=ImageFont.truetype(FN,round(size*z));im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).multiline_text((x+4,y+7),txt,font=F,fill=255,stroke_width=9,anchor='mm',align='center')
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.65)));d.multiline_text((x,y),txt,font=F,fill=col,stroke_width=7,stroke_fill=(20,15,5),anchor='mm',align='center');return im
# ---- the quick follow chip: CHIP=(start, press, end[, y]) pops up over the story, turns green, leaves ----
def chip(t):
    a,p,b,*r=X['CHIP'];y=r[0] if r else 1240
    if not a<=t<b:return None
    e=t-a;z=1-math.exp(-e*13)*math.cos(e*24);z*=1-.10*math.exp(-((t-p)/.05)**2);z*=1-ez(b-.13,b,t);z=max(z,.02);on=t>=p;w_,h_,q=640,176,3;W2,H2=(w_+120)*q,(h_+120)*q;im=Image.new('RGBA',(W2,H2),(0,0,0,0));sh=Image.new('L',(W2,H2),0);o=60*q
    ImageDraw.Draw(sh).rounded_rectangle((o,o+16*q,o+w_*q,o+(h_+16)*q),h_*q//2,fill=170);im.putalpha(sh.resize((W2//6,H2//6)).filter(ImageFilter.GaussianBlur(7)).resize((W2,H2)));d=ImageDraw.Draw(im);d.rounded_rectangle((o,o,o+w_*q,o+h_*q),h_*q//2,fill=(255,255,255,255));k=11*q;c0,c1=(((255,62,62),(205,12,32)) if not on else ((62,214,104),(8,150,66)))
    g=np.linspace(0,1,h_*q-2*k)[:,None,None];G=Image.fromarray((np.float32(c0)*(1-g)+np.float32(c1)*g).repeat(w_*q-2*k,1).astype('uint8'));m=Image.new('L',G.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,G.width-1,G.height-1),G.height//2,fill=255);im.paste(G,(o+k,o+k),m)
    hl=Image.new('RGBA',G.size,(0,0,0,0));ImageDraw.Draw(hl).rounded_rectangle((40*q,9*q,G.width-40*q,46*q),19*q,fill=(255,255,255,58));im.alpha_composite(hl,(o+k,o+k));d=ImageDraw.Draw(im);F=ImageFont.truetype(FN,(84 if not on else 70)*q);cx,cy=W2/2,o+h_*q/2
    if not on:d.text((cx,cy),'FOLLOW',font=F,fill='white',anchor='mm')
    else:
        d.text((cx-36*q,cy),'FOLLOWING',font=F,fill='white',anchor='mm');u=min((t-p)/.12,1);x0,y0=cx+206*q,cy;P=[(x0,y0+2*q),(x0+18*q,y0+20*q),(x0+52*q,y0-22*q)];d.line(P[:2] if u<.5 else P,fill='white',width=13*q,joint='curve')
    im=im.resize((max(int(W2/q*z),2),max(int(H2/q*z),2)),Image.LANCZOS).rotate(3.2*math.sin(5.5*e)*math.exp(-1.2*e)-2,Image.BICUBIC,expand=True);return im,(W//2-im.width//2,int(y)-im.height//2)
# ---- picture ----
def grade(x):
    """glow on the hot spots, soft vignette, a little extra colour"""
    a=Image.fromarray(x);w,h=W//6,H//6;s=np.asarray(a.resize((w,h),Image.BOX),np.float32)/255;hot=np.clip((s-.80)/.15,0,1)*np.clip((s.min(-1,keepdims=True)-.72)*6,0,1);g=Image.fromarray((hot*255).astype('uint8'))
    g=sum(np.asarray(g.filter(ImageFilter.GaussianBlur(w*k)).resize((W,H),Image.BICUBIC),np.float32)/255*m for k,m in((.012,.25),(.04,.45),(.11,.6)))*X.get('GLOW',.55);f=x.astype(np.float32)/255;f=1-(1-f)*(1-np.clip(g*np.float32([1,.85,.65]),0,1));f*=VIG
    l=f.mean(-1,keepdims=True);f=l+(f-l)*X.get('SAT',1.16);k=X.get('CON',.10);f=np.clip(f,0,1);return f*(1-k)+f*f*(3-2*f)*k
yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j];VIG=(1-.20*np.clip(xx**2*.5+yy**2*.7,0,1))[...,None].astype(np.float32)
def zoomblur(f,s):                                    # fast push through each cut
    if s<=.01:return f
    n=8+int(40*s);I=Image.fromarray((f*255).clip(0,255).astype('uint8'));acc=np.zeros_like(f)
    for i in range(n): z=1+s*.24*i/(n-1);w,h=W/z,H/z;acc+=np.asarray(I.resize((W,H),Image.BILINEAR,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2)),np.float32)
    return acc/n/255
def motionblur(im,f):
    """true camera blur: the picture is smeared along the path the camera takes around this frame (stored by rail.py)"""
    p=f'{D}/render/c{f:04d}.json'
    if not X.get('BLUR') or not os.path.exists(p):return im
    import cv2;cv2.setNumThreads(1);q=json.load(open(p));M=[np.array(m) for m in q['m']];d=max(q['d'],.5);K=np.array([(0,0),(W,0),(W,H),(0,H)],np.float32);C=M[2];F=q['l'][2]/36*H;c=np.c_[(K[:,0]-W/2)/F*d,-(K[:,1]-H/2)/F*d,np.full(4,-d),np.ones(4)]@C.T
    def corners(s):
        i=min(int((s+1)*2),3);k=(s+1)*2-i;m=M[i]*(1-k)+M[i+1]*k;l=(q['l'][i]*(1-k)+q['l'][i+1]*k)/36*H;v=c@np.linalg.inv(m).T;z=np.minimum(v[:,2],-.05*d);return np.stack([W/2-v[:,0]/z*l,H/2+v[:,1]/z*l],1).astype(np.float32)
    b=X['BLUR'];e=max(np.abs(corners(-b)-K).max(),np.abs(corners(b)-K).max());n=int(min(max(e/1.5,3),110))
    if e<1.5:return im
    a=np.asarray(im,np.float32);sc_=.5 if e>40 else 1.;small=cv2.resize(a,None,fx=sc_,fy=sc_,interpolation=cv2.INTER_AREA) if sc_<1 else a;acc=np.zeros_like(small);n=max(n,3)
    for s in np.linspace(-b,b,n):acc+=cv2.warpPerspective(small,cv2.getPerspectiveTransform(K*sc_,corners(s)*sc_),(small.shape[1],small.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    acc/=n;acc=cv2.resize(acc,(W,H),interpolation=cv2.INTER_LINEAR) if sc_<1 else acc;return Image.fromarray(acc.clip(0,255).astype(np.uint8))
def frame(f):
    tail=f>=N;now=f/FPS;src=NT-f if tail else f;t=src/FPS
    im=Image.open(f'{D}/render/f{src:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,60,0));im=motionblur(im,src);x=grade(np.asarray(im));s=max([ez(c-.13,c,now) if now<c else 1-ez(c,c+.15,now) for c in X.get('ZOOMCUTS',CUT[1:] if LOOP else CUT[1:-1])]+[0]);x=zoomblur(x,s)
    for a,b,k in X.get('FLASH',[]):
        if a<=t<b:x=x+(1-x)*k*(1-(t-a)/(b-a))**2
    I=Image.fromarray((x*255).clip(0,255).astype(np.uint8))
    for g in X.get('TAGS',[]):
        a,b,txt=g[:3];o=dict(g[3]) if len(g)>3 else {}
        if a<=t<b:
            q=t-a;z=.6+.5*min(1,q/.09) if q<.09 else max(1.,1.1-(q-.09)*1.1);im=tagimg(txt(t) if callable(txt) else txt,z=z,**o);al=min(1,q/.06,(b-t)/.12)*(ez(CUT[-1]+.02,CUT[-1]+.20,now) if tail else 1)
            if al<1:im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
            I.paste(im,(0,0),im)
    if tail:return I.tobytes()
    if 'CHIP' in X:
        c=chip(t)
        if c:I.paste(c[0],c[1],c[0])
    for (a,b,w),l in zip(CAP,LY):
        if a<=t<b: k=min(int((t-a)*FPS+1e-6),3);yc=next((y for p,q,y in X.get('CAPY',[]) if p<=t<q),YCAP);I.paste(l[k],(0,yc-l[k].height//2),l[k])
    return I.tobytes()
if __name__=='__main__':
    if len(sys.argv)>3:
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): Image.frombytes('RGB',(W,H),frame(f)).save(f'{sys.argv[3]}/e{f:04d}.png')
        sys.exit()
    miss=[f for f in range(N) if not os.path.exists(f'{D}/render/f{f:04d}.png')];assert not miss,('frames missing',miss[:20],len(miss))
    import sound;sound.build(D+'/voice.wav',D+'/mix.wav',NT/FPS,X['SFX'],X.get('ZOOMCUTS',CUT[1:] if LOOP else CUT[1:-1]),dip=X.get('DUCK',.45),loop=LOOP>0 or X.get('SEAM',False))
    from multiprocessing import Pool
    pool=Pool(4);out=f'{D}/{T}_{VER}.mp4'            # workers start before ffmpeg so the pipe is not inherited
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',D+'/mix.wav','-c:v','libx264','-crf','18','-maxrate','14M','-bufsize','28M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for b in pool.imap(frame,range(NT),chunksize=4):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0;pool.close();print(out,round(os.path.getsize(out)/1e6,1),'MB')
