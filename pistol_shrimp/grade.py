import sys,numpy as np
from PIL import Image,ImageFilter
def grade(a):
    """glow on the hot spots, soft vignette, a little extra colour"""
    a=a.convert('RGB');w=a.width;x=np.asarray(a,np.float32)/255
    hot=np.clip((x-.80)/.15,0,1)*np.clip((x.min(-1,keepdims=True)-.72)*6,0,1);h=Image.fromarray((hot*255).astype('uint8')).resize((w//4,a.height//4),Image.BOX)
    g=sum(np.asarray(h.filter(ImageFilter.GaussianBlur(w/4*s)).resize(a.size,Image.BICUBIC),np.float32)/255*k for s,k in((.012,.4),(.04,.9),(.11,1.6)))
    x=1-(1-x)*(1-np.clip(g*np.float32([1,.75,.42]),0,1));yy,xx=np.mgrid[-1:1:x.shape[0]*1j,-1:1:x.shape[1]*1j];x*=(1-.22*np.clip(xx**2*.5+yy**2*.7,0,1))[...,None].astype(np.float32)
    l=x.mean(-1,keepdims=True);return Image.fromarray((np.clip(l+(x-l)*1.12,0,1)*255).astype('uint8'))
if __name__=='__main__':
    for f in sys.argv[1:]: grade(Image.open(f)).save(f.replace('.png','_g.png'))
