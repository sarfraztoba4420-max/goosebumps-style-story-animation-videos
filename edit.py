"""Finish a reel: colour, cuts, captions and sound -> REEL/REEL_v1.mp4
usage: python3 edit.py REEL            whole video (needs REEL/render/f####.png)
       python3 edit.py REEL f,f,f OUT  only some finished frames, as pictures in OUT
STYLE='clean' in cues.py: small white words that appear one by one, *word* in the colour ACC, labels LAB with a thin line to a 3D point (pin),
YCAPS caption heights per time, MUSIC parts for sound.music; a second file REEL_v1_music.mp4 has the same picture without the voice.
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
CLEAN=X.get('STYLE')=='clean';ACC=X.get('ACC',(255,122,96));FB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def cleancap(I,t):
    for (a,b,w),n0 in zip(CAP,NW):
        if not a<=t<b:continue
        F=ImageFont.truetype(FB,X.get('CAPSIZE',82));sp=F.getlength(' ');L=[F.getlength(q.replace('*','')) for q in w];x=(W-sum(L)-sp*(len(w)-1))/2;y=next((v for p,q,v in X.get('YCAPS',[]) if p<=t<q),YCAP);im=Image.new('RGBA',(W,240),(0,0,0,0));sh=Image.new('L',(W,240),0);d=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh);out=1-ez(b-.10,b,t)
        for i,(q,l) in enumerate(zip(w,L)):
            k=ez(WORDS[n0+i][0]-.06,WORDS[n0+i][0]+.10,t)*out;z=q.replace('*','')
            if k>0:ds.text((x+1,123),z,font=F,fill=int(235*k),stroke_width=5,anchor='lm');d.text((x,120),z,font=F,fill=(*(ACC if '*' in q else (255,255,255)),int(255*k)),anchor='lm')
            x+=l+sp
        s2=Image.new('RGBA',(W,240),(2,10,14,0));s2.putalpha(sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(min(v*1.15,215))));I.paste(s2,(0,y-120),s2);I.paste(im,(0,y-120),im)
def labels(I,t,f):
    now=[q for q in X.get('LAB',[]) if q[0]<=t<q[1]]
    if not now:return
    pf=f'{D}/render/p{f:04d}.json';pins=json.load(open(pf)) if os.path.exists(pf) else {};im=Image.new('RGBA',(W*2,H*2),(*ACC,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(FB,84)
    for q in now:
        a,b,pn,txt,(x,y)=q[:5];k=ez(a,a+.22,t)*(1-ez(b-.15,b,t));x*=W*2;y*=H*2;w=F.getlength(txt)/2+42;h=66;p=pins.get(pn) if isinstance(pn,str) else pn;al=int(255*k)
        if p:
            px,py=p[0]*W*2,p[1]*H*2;g=ez(a+.05,a+.30,t);y0=y+h if py>y else y-h;ex,ey=x+(px-x)*g,y0+(py-y0)*g;d.line([x,y0,ex,ey],fill=(*ACC,al),width=6);d.ellipse([ex-13,ey-13,ex+13,ey+13],fill=(*ACC,al))
        d.rounded_rectangle([x-w,y-h,x+w,y+h],radius=26,fill=(6,20,26,int(225*k)),outline=(*ACC,al),width=5);d.text((x,y),txt,font=F,fill=(255,255,255,al),anchor='mm')
    im=im.resize((W,H),Image.BOX);I.paste(im,(0,0),im)
NW=[];_n=0
for c in CAP:NW.append(_n);_n+=len(c[2])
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
    t=f/FPS;im=Image.open(f'{D}/render/f{f:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,60,0));x=grade(np.asarray(im));s=max([ez(c-.13,c,t) if t<c else 1-ez(c,c+.15,t) for c in CUT[1:-1]]+[0]);x=zoomblur(x,s*X.get('ZOOM',1.))
    for a,b,k in X.get('FLASH',[]):
        if a<=t<b:x=x+(1-x)*k*(1-(t-a)/(b-a))**2
    I=Image.fromarray((x*255).clip(0,255).astype(np.uint8))
    for g in X.get('TAGS',[]):
        a,b,txt=g[:3];o=dict(g[3]) if len(g)>3 else {}
        if a<=t<b:
            q=t-a;z=.6+.5*min(1,q/.09) if q<.09 else max(1.,1.1-(q-.09)*1.1);im=tagimg(txt(t) if callable(txt) else txt,z=z,**o);al=min(1,q/.06,(b-t)/.12)
            if al<1:im.putalpha(im.getchannel('A').point(lambda v:int(v*al)))
            I.paste(im,(0,0),im)
    if 'LAB' in X:labels(I,t,f)
    if CLEAN:cleancap(I,t);return I.tobytes()
    for (a,b,w),l in zip(CAP,LY):
        if a<=t<b: k=min(int((t-a)*FPS+1e-6),3);I.paste(l[k],(0,YCAP-l[k].height//2),l[k])
    return I.tobytes()
if __name__=='__main__':
    if len(sys.argv)>3:
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): Image.frombytes('RGB',(W,H),frame(f)).save(f'{sys.argv[3]}/e{f:04d}.png')
        sys.exit()
    miss=[f for f in range(N) if not os.path.exists(f'{D}/render/f{f:04d}.png')];assert not miss,('frames missing',miss[:20],len(miss))
    import sound;sound.build(D+'/voice.wav',D+'/mix.wav',N/FPS,X['SFX'],CUT[1:-1],**(dict(parts=X['MUSIC'],pad=0,wh=X.get('WH',.22)) if 'MUSIC' in X else {}))
    from multiprocessing import Pool
    pool=Pool(4);out=f'{D}/{T}_{VER}.mp4'            # workers start before ffmpeg so the pipe is not inherited
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',D+'/mix.wav','-c:v','libx264','-crf','18','-maxrate','14M','-bufsize','28M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5,aresample=192000,alimiter=limit=.7:level=false:attack=1:release=60','-ar','48000','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for b in pool.imap(frame,range(N),chunksize=4):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0;pool.close();print(out,round(os.path.getsize(out)/1e6,1),'MB')
    if 'MUSIC' in X:                                  # the same picture with music and effects only
        sound.build(D+'/voice.wav',D+'/mix_music.wav',N/FPS,X['SFX'],CUT[1:-1],pad=0,parts=X['MUSIC'],talk=False,wh=X.get('WH',.22));o2=out[:-4]+'_music.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-i',D+'/mix_music.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5,aresample=192000,alimiter=limit=.7:level=false:attack=1:release=60','-ar','48000','-movflags','+faststart','-shortest',o2],check=True);print(o2)
