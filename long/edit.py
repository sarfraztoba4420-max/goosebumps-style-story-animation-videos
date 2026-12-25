"""Finish a long video.  usage: python3 long/edit.py VIDEO wide|tall|short RENDERDIR [frame,frame,... OUTDIR]
wide = 1920x1080 for YouTube; tall = 1080x1920 with the square middle of the picture, a headline above and captions below; short = the tall cut of SHORT in cues.py (under 90 s)
Needs long/VIDEO/timeline.json, words.json, voice.wav (long/narrate.py), cues.py and the pictures of long/wide.py. RENDERDIR/alt holds pictures that replace the normal ones in the tall versions."""
import sys,os,json,math,subprocess,wave,re,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.environ.setdefault('OMP_NUM_THREADS','1');ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT)
V,MODE,RD=sys.argv[1:4];D=f'{ROOT}/long/{V}';X={};exec(open(D+'/cues.py').read(),X);J=json.load(open(D+'/timeline.json'));WD=json.load(open(D+'/words.json'));FPS=24;TALL=MODE!='wide';W,H=(1080,1920) if TALL else (1920,1080);FN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf';YEL=(255,216,54)
ez=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1));F_=lambda s:ImageFont.truetype(FN,max(round(s),4));clean=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
SH=J['shots'];ID={s['id']:i for i,s in enumerate(SH)};keep=list(range(len(SH)))
if MODE=='short':keep=[i for a,b in X['SHORT'] for i in range(ID[a],ID[b]+1)]
FR=[];CUT=[];HARD=[]                                     # every output frame: (shot, frame in the shot); cut times
for i in keep:
    if FR:CUT.append(len(FR)/FPS)
    if FR and (SH[i]['sec']!=SH[last]['sec'] or i!=last+1):HARD.append(len(FR)/FPS)
    FR+=[(i,k) for k in range(SH[i]['n'])];last=i
N=len(FR);ST={}                                          # shot -> start in the output
for f,(i,k) in enumerate(FR):
    if k==0:ST[i]=f/FPS
def out(t):
    """time in the narration -> time in the output, or None if that part is not used"""
    for i in keep:
        a=SH[i]['f0']/FPS
        if a-1e-6<=t<a+SH[i]['n']/FPS:return ST[i]+t-a
def word(shot,w):
    """time of a word in the line that a shot belongs to"""
    i=ID[shot];j=i
    while not SH[j]['text']:j-=1
    a=SH[j]['f0']/FPS;k=j+1
    while k<len(SH) and not SH[k]['text']:k+=1
    b=(SH[k-1]['f0']+SH[k-1]['n'])/FPS;q=[x[0] for x in WD if a-.02<=x[0]<b and clean(x[2])==w];assert q,('word not in this line',shot,w);return min(q,key=lambda t:abs(t-SH[i]['f0']/FPS)) if len(q)>1 else q[0]
# ---- captions: short groups that stop at commas and full stops ----
CAP=[];g=[];MAXC=22 if TALL else 38
def flush():
    global g
    if g:
        o=out(g[0][0])
        if o is not None:CAP.append([o-.04,o+g[-1][1]-g[0][0],[q[2] for q in g]])
    g=[]
for i,w in enumerate(WD):
    if g and len(' '.join(q[2] for q in g)+' '+w[2])>MAXC:flush()
    g.append(w)
    if w[2][-1] in '.,?!' and (len(g)>2 or w[2][-1]!=','):flush()
    elif i+1<len(WD) and WD[i+1][0]-w[1]>.35:flush()
flush()
for a,b in zip(CAP,CAP[1:]+[[N/FPS,0,0]]):a[1]=min(max(a[1]+.45,a[0]+.5),b[0])
YCAP=1590 if TALL else 962
def capimg(w,z=1.):
    s=78 if TALL else 60;mx=1000 if TALL else 1500
    while True:
        F=F_(s*z);sp=F.getlength(' ')*1.05;L=[F.getlength(a) for a in w];tot=sum(L)+sp*(len(w)-1)
        if tot<=mx*z or s<44:break
        s-=2
    h=round(170*z);im=Image.new('RGBA',(W,h),(0,0,0,0));sh=Image.new('L',(W,h),0);x=(W-tot)/2;ds=ImageDraw.Draw(sh);d=ImageDraw.Draw(im);P=[]
    for a,l in zip(w,L):P.append((x,a));x+=l+sp
    for x,a in P:ds.text((x+3,h/2+5),a,font=F,fill=255,stroke_width=7,anchor='lm')
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*.75)))
    for x,a in P:d.text((x,h/2),a,font=F,fill=YEL if clean(a) in X['YELLOW'] else 'white',stroke_width=5,stroke_fill=(12,12,14),anchor='lm')
    return im
# ---- chapter number: comes in big, then stays small in the corner (wide) or above the picture (tall) ----
SEC={}
for k,(n,name,t) in enumerate(J['sections']):
    e=J['sections'][k+1][2] if k+1<len(J['sections']) else J['frames']/FPS
    if n.isdigit():SEC[n]=(name,t,e)
def chapter(t,s):
    if s['sec'] not in SEC or MODE=='short':return None
    name,a,e=SEC[s['sec']];o=out(a)
    if o is None:return None
    q=t-o;u=ez(1.75,2.15,q);pop=1-math.exp(-q*12)*math.cos(q*20) if q<.6 else 1.;big=lambda a,b:a*(1-u)+b*u
    if TALL:x,y,r,fs=big(540,120),big(960,250),big(230,74),big(120,66)
    else:x,y,r,fs=big(960,104),big(430,100),big(210,58),big(120,44)
    r*=max(pop,.02);im=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W//4,H//4),0);ds=ImageDraw.Draw(sh);ds.ellipse([(x-r)/4,(y-r+8)/4,(x+r)/4,(y+r+8)/4],fill=150);im.putalpha(sh.filter(ImageFilter.GaussianBlur(3)).resize((W,H)));d=ImageDraw.Draw(im);K=3;c=Image.new('RGBA',(int(2*r*K)+2,)*2,(0,0,0,0));dc=ImageDraw.Draw(c);dc.ellipse((0,0,2*r*K,2*r*K),fill=(255,255,255,255));w=.07*r*K;dc.ellipse((w,w,2*r*K-w,2*r*K-w),fill=(226,28,40,255));c=c.resize((max(int(2*r),1),)*2,Image.LANCZOS);im.alpha_composite(c,(int(x-r),int(y-r)));d.text((x,y),s['sec'],font=F_(r*1.25),fill='white',anchor='mm')
    al=ez(.12,.30,q)
    if al>0:
        if u<.5:p,an=(x,y+r+big(95,60)),'mm';al*=1-ez(1.70,1.90,q)
        else:p,an=(x+r+(26 if TALL else 20),y),'lm';al*=ez(1.98,2.2,q)
        f=F_(fs)
        while f.getlength(name)>(W-60 if u<.5 else W-p[0]-40):f=F_(f.size-3)
        t_=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(t_).text(p,name,font=f,fill='white',stroke_width=7 if u<.5 else 5,stroke_fill=(12,12,14),anchor=an);t_.putalpha(t_.getchannel('A').point(lambda v:int(v*al)));im.alpha_composite(t_)
    return im
TG=[]
for s,w,d,txt in X['TAGS']:
    if ID[s] in keep:
        try:a=out(word(s,w)-.05) if w else ST[ID[s]]
        except AssertionError as e:print('TAG skipped',e.args[0]);continue
        if a is not None:TG.append((a,a+d,txt))
TG.sort();[print('TAG shortened',x[2],round(x[1]-y[0],2)) for x,y in zip(TG,TG[1:]) if x[1]>y[0]-.04]
TG=[(a,min(b,TG[i+1][0]-.04) if i+1<len(TG) else b,x) for i,(a,b,x) in enumerate(TG)]   # one big text at a time
def tagimg(txt,z):
    F=F_((120 if TALL else 128)*z)
    while F.getlength(txt)>W*.92:F=F_(F.size-4)
    y=495 if TALL else 185;im=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).text((W/2+4,y+7),txt,font=F,fill=255,stroke_width=9,anchor='mm');im.putalpha(sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.65)));ImageDraw.Draw(im).text((W/2,y),txt,font=F,fill=(255,214,60),stroke_width=7,stroke_fill=(20,15,5),anchor='mm');return im
# ---- running depth: a number and a thin gauge with a marker that sinks ----
GA=X.get('GAUGE')
if GA:import importlib;_g=importlib.import_module(GA['module']);GT=_g.table();gv=_g.depth
def gauge(I,t):
    v=gv(t);d=ImageDraw.Draw(I,'RGBA');q=min([t-a for a,_ in GT if t>=a-1e-6] or [9]);z=1+.22*math.exp(-q*7) if t>.5 else 1.;s=f'{int(round(v)):,}';u=(v/GA['max'])**.5
    if TALL:x0,y,fs,x1,ya,yb=540,322,112,1046,PY+40,PY+PH-40
    else:x0,y,fs,x1,ya,yb=92,104,92,1866,120,860
    F=F_(fs*z);f=F_(fs*.42);w=F.getlength(s);wu=f.getlength(' '+GA['unit']);x=x0-(w+wu)/2 if TALL else x0;sw=dict(stroke_width=6,stroke_fill=(10,12,18));d.text((x,y),s,font=F,fill='white',anchor='ls' if not TALL else 'ls',**sw);d.text((x+w,y),' '+GA['unit'],font=f,fill=YEL,anchor='ls',**sw)
    if not TALL:d.text((x0+3,y+24),GA['name'],font=F_(26),fill=YEL,anchor='lt',stroke_width=4,stroke_fill=(10,12,18))
    d.rounded_rectangle((x1-5,ya-3,x1+5,yb+3),5,fill=(8,14,30,150));ym=ya+(yb-ya)*u;d.rounded_rectangle((x1-3,ya,x1+3,ym),3,fill=(255,214,60,255))
    for ft in(0,1000,5000,12500,20000,35876):yy_=ya+(yb-ya)*(ft/GA['max'])**.5;d.line((x1-11,yy_,x1-5,yy_),fill=(255,255,255,200),width=3)
    d.ellipse((x1-11,ym-11,x1+11,ym+11),fill='white',outline=(10,12,18,255),width=3)
# ---- picture ----
PW,PH=(1080,1080) if TALL else (1920,1080);PY=420       # the picture; its top edge in the tall version
yy,xx=np.mgrid[-1:1:PH*1j,-1:1:PW*1j];VIG=(1-.18*np.clip(xx**2*.5+yy**2*.6,0,1))[...,None].astype(np.float32)
def grade(x):
    a=Image.fromarray(x);w,h=PW//6,PH//6;s=np.asarray(a.resize((w,h),Image.BOX),np.float32)/255;hot=np.clip((s-.80)/.15,0,1)*np.clip((s.min(-1,keepdims=True)-.72)*6,0,1);g=Image.fromarray((hot*255).astype('uint8'))
    g=sum(np.asarray(g.filter(ImageFilter.GaussianBlur(h*k)).resize((PW,PH),Image.BICUBIC),np.float32)/255*m for k,m in((.012,.25),(.04,.45),(.11,.6)))*.42;f=x.astype(np.float32)/255;f=1-(1-f)*(1-np.clip(g*np.float32([1,.85,.65]),0,1));f*=VIG;l=f.mean(-1,keepdims=True);f=np.clip(l+(f-l)*1.16,0,1);return f*.9+f*f*(3-2*f)*.1
def zoomblur(f,s):
    if s<=.01:return f
    n=6+int(26*s);I=Image.fromarray((f*255).clip(0,255).astype('uint8'));acc=np.zeros_like(f)
    for i in range(n):z=1+s*.24*i/(n-1);w,h=PW/z,PH/z;acc+=np.asarray(I.resize((PW,PH),Image.BILINEAR,box=((PW-w)/2,(PH-h)/2,(PW+w)/2,(PH+h)/2)),np.float32)
    return acc/n/255
def path(i,k):
    p=f"{RD}/alt/{SH[i]['id']}_{k:04d}.png";return p if TALL and os.path.exists(p) else f"{RD}/{SH[i]['id']}_{k:04d}.png"
CA=np.array(CUT or [-9.]);HS=set(HARD);LY={}
def frame(f):
    i,k=FR[f];t=f/FPS;im=Image.open(path(i,k)).convert('RGB')
    if TALL:w,h=im.size;im=im.crop(((w-h)//2,0,(w+h)//2,h))
    x=grade(np.asarray(im.resize((PW,PH),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0,55,0))));c=CA[np.argmin(np.abs(CA-t))];s=(ez(c-.11,c,t) if t<c else 1-ez(c,c+.13,t))*(1. if c in HS else .38);I=Image.fromarray((zoomblur(x,s)*255).clip(0,255).astype(np.uint8))
    if TALL:                                             # soft, darker copy of the picture behind it
        b=I.resize((90,90)).crop((20,0,70,90)).resize((W//8,H//8),Image.BICUBIC).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC).point(lambda v:int(v*.46));b.paste(I,(0,PY));I=b;d=ImageDraw.Draw(I);d.rectangle((0,PY-5,W,PY-1),fill='white');d.rectangle((0,PY+PH,W,PY+PH+4),fill='white')
        q=out(SEC[SH[i]['sec']][1]) if SH[i]['sec'] in SEC and MODE!='short' else None
        if q is None or MODE=='short':
            for n,l in enumerate(X['HEAD'][MODE]):d.text((W/2,(215+n*98) if not GA else 95+n*66),l,font=F_(78 if not GA else 56),fill=YEL if n else 'white',stroke_width=6,stroke_fill=(12,12,14),anchor='mm')
    if not TALL:                                         # thin line that fills up as the video runs
        d=ImageDraw.Draw(I,'RGBA');d.rectangle((0,H-7,W,H),fill=(0,0,0,90));d.rectangle((0,H-7,int(W*f/N),H),fill=(255,214,60,255))
    if GA:gauge(I,SH[i]['f0']/FPS+k/FPS)
    for a,b,txt in TG:
        if a<=t<b:
            q=t-a;z=.6+.5*q/.09 if q<.09 else max(1.,1.1-(q-.09)*1.1);g=tagimg(txt,z);al=min(1,q/.06,(b-t)/.12);g.putalpha(g.getchannel('A').point(lambda v:int(v*al)));I.paste(g,(0,0),g)
    g=chapter(t,SH[i])
    if g:I.paste(g,(0,0),g)
    for n,(a,b,w) in enumerate(CAP):
        if a<=t<b:
            z=(.80,1.07,1.03,1.)[min(int((t-a)*FPS+1e-6),3)]
            if (n,z) not in LY:LY.clear() if len(LY)>40 else None;LY[n,z]=capimg(w,z)
            l=LY[n,z];I.paste(l,(0,YCAP-l.height//2),l)
    return I.tobytes()
# ---- sound ----
def music(dur,marks,path):
    """quiet plucked tune: a new key and mood for each chapter; marks: (time, mood)"""
    SR=48000;o=np.zeros(int(dur*SR)+SR*3);B=60/104;r=np.random.default_rng(2);sine=lambda f,q:np.sin(2*np.pi*f*q);cache={}
    def pluck(m):
        if m not in cache:f=440*2**((m-69)/12);q=np.arange(int(1.1*SR))/SR;cache[m]=(sine(f,q)*np.exp(-q*5.5)+.35*sine(f*4,q)*np.exp(-q*18)+.12*sine(f*9.2,q)*np.exp(-q*45))*np.clip(q*400,0,1)
        return cache[m]
    def add(t,x,g):i=int(t*SR);n=min(len(x),len(o)-i);o[i:i+n]+=x[:n]*g if n>0 else 0
    prog=dict(up=[(0,4,7),(9,12,16),(5,9,12),(7,11,14)],odd=[(0,3,7),(8,12,15),(3,7,10),(10,14,17)],dark=[(0,3,7),(0,3,8),(5,8,12),(7,10,14)]);t=0.;b=0
    while t<dur-1.2:
        k=max([q for q in range(len(marks)) if marks[q][0]<=t+1e-6]);mood=marks[k][1];root=[57,60,55,58,62,57,60,55,57,60][k%10];ch=prog[mood][(b//8)%4];e=b%8
        if e==0:
            q=np.arange(int(B*4*1.05*SR))/SR;env=np.clip(q*2.5,0,1)*np.clip((q[-1]-q)*2.5,0,1);add(t,sum(sine(440*2**((root+c-69)/12),q)+sine(440*2**((root+c-69)/12)*1.004,q) for c in ch)*env,.028);q=np.arange(int(.9*SR))/SR;add(t,sine(440*2**((root-24+ch[0]-69)/12),q)*np.exp(-q*3.2)*np.clip(q*200,0,1),.20)
        if mood=='dark':
            if e in(0,3,6):add(t,pluck(root+ch[e//3]),.055)
        else:
            m=[0,2,1,2,0,2,1,3][e];add(t+(.02 if e%2 else 0),pluck(root+12+(ch+(ch[0]+12,))[m]),.075*(1. if e%4==0 else .7)*(.85+.3*r.random()))
            if e in(2,6):q=np.arange(int(.05*SR))/SR;add(t,r.normal(0,1,len(q))*np.exp(-q*120),.018)
        t+=B/2;b+=1
    o=o[:int(dur*SR)];n=len(o);tt=np.arange(n)/SR
    for a,_ in marks[1:]:o*=1-.8*np.exp(-((tt-a)/.12)**2)
    return o*np.clip(tt*2,0,1)*np.clip((dur-tt)/1.5,0,1)
def sound():
    import sound as S;SR=48000;a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/voice.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32);v=[]
    runs=[]
    for i in keep:
        if runs and i==runs[-1][1]+1:runs[-1][1]=i
        else:runs.append([i,i])
    for p,q in runs:x=a[round(SH[p]['f0']/FPS*SR):round((SH[q]['f0']+SH[q]['n'])/FPS*SR)].copy();n=round(ST[q]*SR+SH[q]['n']/FPS*SR)-round(ST[p]*SR);x=np.pad(x,(0,max(0,n-len(x))))[:n];m=240;x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);v.append(x)
    v=np.concatenate(v);n=len(v);v*=.89/np.abs(v).max();fx=np.zeros(n);Q=[('whoosh',c-.24,.55 if c in HS else .20) for c in CUT];cu={}
    for i in keep:
        s=SH[i];m,l=s['src'].split(':')
        if m=='new':continue
        if m not in cu:Y={};exec(open(f'{ROOT}/{m}/cues.py').read(),Y);cu[m]=Y['SFX']
        k=(s['n']/FPS)/(s['b']-s['a'])
        for c in cu[m]:
            if s['a']-.02<=c[1]<s['b']-.05 and c[0] not in('rise',):
                o=dict(c[3]) if len(c)>3 else {}
                if 'd' in o and o['d']>.5:o['d']=min(o['d']*k,(s['b']-c[1])*k+.15)
                Q.append((c[0],ST[i]+(c[1]-s['a'])*k,c[2]*.8,o))
    for c in X['SFX']:
        i=ID[c[0]]
        if i in keep:t=out(word(c[0],c[1])) if isinstance(c[1],str) else ST[i]+c[1];Q.append((c[2],t,c[3],c[4] if len(c)>4 else {}))
    for nm,(name,t0,e) in SEC.items():
        t=out(t0)
        if t is not None and MODE!='short':Q+=[('boom',t+.02,.55),('ding',t+.10,.40),('whoosh',t+1.7,.3)]
    Q+=[('pop',a,.35) for a,b,_ in TG]
    for c in Q:
        s=S.FX[c[0]](**(c[3] if len(c)>3 else {}));i=max(int(c[1]*SR),0);m=min(len(s),n-i)
        if m>0:fx[i:i+m]+=s[:m]*c[2]
    env=np.sqrt(np.maximum(S.low(v*v,6),0));k=np.clip(env/.12,0,1);mood=X.get('MOOD',{});mk=[(0.,mood.get(SH[keep[0]]['sec'],'up'))]+[(c,mood.get(SH[FR[round(c*FPS)][0]]['sec'],'up')) for c in HARD]
    x=v+fx*.55*(1-.5*k)+music(n/SR,mk,None)*(1-.45*k)*.62;x=np.tanh(x*1.05)*.93;p=f'{D}/{MODE}.wav'
    with wave.open(p,'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x*32767).astype(np.int16).tobytes())
    return p
if __name__=='__main__':
    if len(sys.argv)>4 and sys.argv[4]!='sound':
        os.makedirs(sys.argv[5],exist_ok=True)
        for f in map(int,sys.argv[4].split(',')):Image.frombytes('RGB',(W,H),frame(f)).save(f'{sys.argv[5]}/{MODE}{f:05d}.png')
        sys.exit()
    print(MODE,N,'frames',round(N/FPS,1),'s',len(CUT),'cuts',len(CAP),'captions');wav=sound()
    if len(sys.argv)>4:sys.exit()
    miss=[path(i,k) for i,k in FR if not os.path.exists(path(i,k))];assert not miss,('pictures missing',miss[:9],len(miss))
    from multiprocessing import Pool
    pool=Pool(4);o=f'{D}/{V}_{MODE}.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-crf','19','-maxrate','12M','-bufsize','24M','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5,alimiter=limit=0.8:level=disabled','-ar','48000','-movflags','+faststart','-shortest',o],stdin=subprocess.PIPE)
    for b in pool.imap(frame,range(N),chunksize=4):p.stdin.write(b)
    p.stdin.close();assert p.wait()==0;pool.close();print(o,round(os.path.getsize(o)/1e6,1),'MB')
