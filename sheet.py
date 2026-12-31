"""Contact sheet. usage: python3 sheet.py OUT.png COLUMNS frame.png ...   (names are printed under each picture)"""
import sys;from PIL import Image,ImageDraw
o,c,f=sys.argv[1],int(sys.argv[2]),sys.argv[3:];w,h=(360,640) if (lambda z:z[0]<z[1])(Image.open(f[0]).size) else (640,360);r=-(-len(f)//c);s=Image.new('RGB',(w*c,h*r));d=ImageDraw.Draw(s)
for i,x in enumerate(f): p=(w*(i%c),h*(i//c));s.paste(Image.open(x).convert('RGB').resize((w,h),Image.LANCZOS),p);n=x.split('/')[-1][:-4];d.text((p[0]+6,p[1]+6),n+(' %.2fs'%(int(n[-4:])/24) if n[-4:].isdigit() else ''),fill='yellow')
s.save(o)
