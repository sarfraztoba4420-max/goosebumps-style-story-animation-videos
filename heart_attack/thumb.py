"""Thumbnail: python3 heart_attack/thumb.py A 0 1 OUTDIR 100 6 1 renders the heart; then python3 heart_attack/thumb.py text OUTDIR writes heart_attack/thumbnail.jpg"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__))
if sys.argv[1]=='text':
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf';I=Image.open(sys.argv[2]+'/f0001.png').convert('RGB').resize((1280,720),Image.LANCZOS);sh=Image.new('L',I.size,0);d=ImageDraw.Draw(sh);R=[('HEART',150,212,(255,255,255)),('ATTACK',150,364,(255,255,255)),('FROM INSIDE',88,506,(255,214,40))]
    for s,z,y,c in R:d.text((48,y),s,font=ImageFont.truetype(F,z),fill=255,anchor='lm',stroke_width=9)
    I.paste((0,4,10),mask=sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.5))));d=ImageDraw.Draw(I)
    for s,z,y,c in R:d.text((48,y),s,font=ImageFont.truetype(F,z),fill=c,anchor='lm',stroke_width=7,stroke_fill=(4,6,10))
    I.save(D+'/thumbnail.jpg',quality=92);sys.exit()
exec(open(D+'/anim.py').read().split("if __name__=='__main__'")[0])
def T():
    dark();lamps(1.1);H=Heart();c=hot('xc',(1.,.10,.02),2.2)
    def fr(t): H.set(.35,isch=1.,block=1.,dead=.35);p=H.at(1,.40);put(c,tuple(p+V3(.05,-.3,0)),(0,0,0),1.15);look((5,-19.5,1),(-2.75,0,.15),50)
    return fr
run(dict(A=T),[0,1],view='AgX',look_='AgX - Medium High Contrast',exposure=.55,bounces=4,size=(1280,720))
