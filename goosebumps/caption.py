from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys
S=sys.argv[1]; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
C=[('macro','It grabs your hair'),('muscle','This tiny muscle'),('pull','pulls it upright'),('field',"That's a goosebump"),('fur','traps warm air')]
sheet=Image.new('RGB',(5*540+4*16,960),(255,255,255))
for i,(n,t) in enumerate(C):
    im=Image.open(f'{S}/f/{n}.png').convert('RGB').resize((720,1280)); w=F.getlength(t); p=((720-w)/2,978)
    sh=Image.new('L',im.size,0);ImageDraw.Draw(sh).text((p[0]+2,p[1]+3),t,font=F,fill=255,stroke_width=4); sh=sh.filter(ImageFilter.GaussianBlur(3))
    im=Image.composite(Image.new('RGB',im.size,0),im,sh.point(lambda v:int(v*.75)))
    ImageDraw.Draw(im).text(p,t,font=F,fill='white',stroke_width=2,stroke_fill=(15,15,15)); im.save(f'preview_{i+1}_{n}.png')
    sheet.paste(im.resize((540,960)),(i*556,0))
sheet.save('preview_sheet.png')
