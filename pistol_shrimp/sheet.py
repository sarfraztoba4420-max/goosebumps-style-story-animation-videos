import sys
from PIL import Image
fs=sys.argv[2:];im=[Image.open(f).convert('RGB') for f in fs];w,h=im[0].size
o=Image.new('RGB',(w*3,h*((len(im)+2)//3)))
for i,x in enumerate(im):o.paste(x,(i%3*w,i//3*h))
o.save(sys.argv[1])
