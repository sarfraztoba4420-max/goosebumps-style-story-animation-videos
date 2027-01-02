"""Cover images for the clean-style reels: python3 covers.py -> REEL/REEL_cover.jpg (1080x1920; the words stay inside the middle 3:4 that the profile grid shows)"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys                                              # python3 covers.py [REEL]: only that reel
F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
for reel,fr,acc,rows in(('root_canal_reel',28,(255,122,96),[('WHY DOESN\'T',0),('IT ROT?',1)]),('knee',22,(255,196,84),[('WALKING IN',0),('ONE DAY?',1)]),('toenail',76,(255,216,54),[('NEVER CUT',0),('IT LIKE THIS',1)])):
    if sys.argv[1:] and reel not in sys.argv[1:]:continue
    im=Image.open(f'{reel}/render/f{fr:04d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS);y=1290;sh=Image.new('L',im.size,0);d=ImageDraw.Draw(sh);T=[]
    for s,a in rows:
        f=ImageFont.truetype(F,132);w=d.textlength(s,font=f)
        if w>940:f=ImageFont.truetype(F,int(132*940/w))
        T.append((s,f,y,acc if a else (255,255,255)));d.text((540,y),s,font=f,fill=255,anchor='mm');y+=140
    im.paste((0,8,12),mask=sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v:min(255,int(v*1.6))));d=ImageDraw.Draw(im)
    for s,f,y,c in T:d.text((540,y),s,font=f,fill=c,anchor='mm')
    im.save(f'{reel}/{reel}_cover.jpg',quality=92)
