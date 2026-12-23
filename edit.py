"""Finish a reel: colour, cuts, captions and sound -> REEL/REEL_v1.mp4
usage: python3 edit.py REEL            whole video (needs REEL/render/f####.png)
       python3 edit.py REEL f,f,f OUT  only some finished frames, as pictures in OUT
REEL/cues.py holds CUT (shot times + end), CAPS (caption chunks split by |, *word* = yellow), TAGS and SFX."""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.environ.setdefault('OMP_NUM_THREADS','1')
R=os.path.dirname(os.path.abspath(__file__));T=sys.argv[1].strip('/');D=f'{R}/{T}';X={};exec(open(D+'/cues.py').read(),X);FPS=24;W,H=1080,1920
CUT=X['CUT'];N=round(CUT[-1]*FPS);VER=X.get('VER','v1');FN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf';YCAP=X.get('YCAP',1462)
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
def tagimg(txt,size=150,col=(255,214,60),y=300,z=1.):
    F=ImageFont.truetype(FN,round(size*z));im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).multiline_text((W/2+4,y+7),txt,font=F,fill=255,stroke_width=9,anchor='mm',align='center')
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.65)));d.multiline_text((W/2,y),txt,font=F,fill=col,stroke_width=7,stroke_fill=(20,15,5),anchor='mm',align='center');return im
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
def frame(f):
    t=f/FPS;im=Image.open(f'{D}/render/f{f:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,60,0));x=grade(np.asarray(im));s=max([ez(c-.13,c,t) if t<c else 1-ez(c,c+.15,t) for c in CUT[1:-1]]+[0]);x=zoomblur(x,s)
    for a,b,k in X.get('FLASH',[]):
        if a<=t<b:x=x+(1-x)*k*(1-(t-a)/(b-a))**2
    I=Image.fromarray((x*255).clip(0,255).astype(np.uint8))
    for g in X.get('TAGS',[]):
        a,b,txt=g[:3];o=dict(g[3]) if len(g)>3 else {}
        if a<=t<b:
            q=t-a;z=.6+.5*min(1,q/.09) if q<.09 else max(1.,1.1-(q-.09)*1.1);im=tagimg(txt(t) if callable(txt) else txt,z=z,**o);al=min(1,q/.06,(b-t)/.12)
            if al<1:im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
            I.paste(im,(0,0),im)
    for (a,b,w),l in zip(CAP,LY):
        if a<=t<b: k=min(int((t-a)*FPS+1e-6),3);I.paste(l[k],(0,YCAP-l[k].height//2),l[k])
    return I.tobytes()
if __name__=='__main__':
    if len(sys.argv)>3:
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): Image.frombytes('RGB',(W,H),frame(f)).save(f'{sys.argv[3]}/e{f:04d}.png')
        sys.exit()
    miss=[f for f in range(N) if not os.path.exists(f'{D}/render/f{f:04d}.png')];assert not miss,('frames missing',miss[:20],len(miss))
    import sound;sound.build(D+'/voice.wav',D+'/mix.wav',N/FPS,X['SFX'],CUT[1:-1])
    from multiprocessing import Pool
    pool=Pool(4);out=f'{D}/{T}_{VER}.mp4'            # workers start before ffmpeg so the pipe is not inherited
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',D+'/mix.wav','-c:v','libx264','-crf','18','-maxrate','14M','-bufsize','28M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for b in pool.imap(frame,range(N),chunksize=4):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0;pool.close();print(out,round(os.path.getsize(out)/1e6,1),'MB')
