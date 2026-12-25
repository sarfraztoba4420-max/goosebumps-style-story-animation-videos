"""YouTube thumbnails (1280x720 JPEG) from sharp single pictures.  python3 long/thumb.py VIDEO PICTUREDIR"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
V,D=sys.argv[1:3];ROOT=os.path.dirname(os.path.abspath(__file__));W,H=1280,720;FN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf';YEL=(255,220,40)
def pic(n,z,cx,cy,px=.5,py=.5):
    """zoom z on point cx,cy (0..1) of the picture, shown at px,py"""
    a=Image.open(f'{D}/{n}').convert('RGB');w,h=int(W*z),int(H*z);a=a.resize((w,h),Image.LANCZOS);x,y=int(cx*w-px*W),int(cy*h-py*H);o=np.asarray(a);X=np.clip(np.arange(x,x+W),0,w-1);Y=np.clip(np.arange(y,y+H),0,h-1);I=Image.fromarray(o[Y][:,X]);return ImageEnhance.Contrast(ImageEnhance.Color(I).enhance(1.25)).enhance(1.08)
def text(I,xy,s,size,col,anchor='lm',rot=0):
    F=ImageFont.truetype(FN,size);l=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).text((xy[0]+6,xy[1]+10),s,font=F,fill=255,stroke_width=16,anchor=anchor);l.putalpha(sh.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.8)));ImageDraw.Draw(l).text(xy,s,font=F,fill=col,stroke_width=12,stroke_fill=(10,10,14),anchor=anchor);l=l.rotate(rot,center=xy,resample=Image.BICUBIC) if rot else l;I.paste(l,(0,0),l)
def arrow(I,a,b,w=34,bend=.25,col=(235,25,30)):
    K=3;l=Image.new('L',(W*K,H*K),0);d=ImageDraw.Draw(l);a,b=np.array(a,float),np.array(b,float);v=b-a;n=np.array([-v[1],v[0]]);c=(a+b)/2+n*bend;u=np.linspace(0,1,60)[:,None];P=(1-u)**2*a+2*u*(1-u)*c+u*u*b;t=P[-1]-P[-6];t/=np.linalg.norm(t);m=np.array([-t[1],t[0]]);e=b-t*w*1.9
    keep=[p for p in P if (p-b)@t<-w*1.5];r=[w*(.35+.65*i/len(keep)) for i in range(len(keep))]
    for p,q in zip(keep,r):d.ellipse([*( (p-q/2)*K),*((p+q/2)*K)],fill=255)
    d.polygon([tuple(q*K) for q in(b,e+m*w*1.35,e-m*w*1.35)],fill=255);l=l.resize((W,H),Image.LANCZOS);o=l.filter(ImageFilter.MaxFilter(15));s=Image.new('RGB',(W,H),(255,255,255));I.paste(s,(0,0),o);I.paste(Image.new('RGB',(W,H),col),(0,0),l)
if V=='everyday7':
    I=pic('s035_0060.png',1.75,.505,.42,.27,.46);text(I,(640,150),'WHY IS',118,'white');text(I,(640,278),'THIS HERE?',104,YEL);arrow(I,(870,400),(440,330),44,-.28)
    b=pic('s001g_0007.png',.62,.5,.5,.5,.5).crop((400,150,880,580)).resize((390,349));m=Image.new('L',b.size,0);ImageDraw.Draw(m).ellipse((20,0,370,349),fill=255);r=Image.new('L',(W,H),0);ImageDraw.Draw(r).ellipse((888,358,1254,723),fill=255);I.paste((255,255,255),(0,0),r);I.paste(b,(876,366),m)
else:
    I=pic('s045_0036.png',1.6,.50,.40,.40,.47);a=np.asarray(I,np.float32);y=np.linspace(0,1,H)[:,None,None];I=Image.fromarray((np.clip(a*1.25*(1-.35*y),0,255)).astype('uint8'));text(I,(W-46,118),'35,876 FT',138,YEL,'rm');text(I,(W-46,604),'DOWN',150,'white','rm');arrow(I,(1130,215),(1130,500),52,0)
o=f'{ROOT}/{V}/thumb.jpg';I.save(o,quality=92);print(o,os.path.getsize(o)//1024,'KB')
