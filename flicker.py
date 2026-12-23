"""Flicker check. usage: python3 flicker.py FOLDER [first last]  -> share of pixels that jump for one frame and come back, per frame triple"""
import sys,os,glob,numpy as np;from PIL import Image;from multiprocessing import Pool
d=sys.argv[1];fs=sorted(int(os.path.basename(f)[1:5]) for f in glob.glob(d+'/f[0-9]*.png'));lo,hi=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,99999);have=set(fs)
def L(f): return np.asarray(Image.open(f'{d}/f{f:04d}.png').convert('L').resize((216,384),Image.BOX),np.float32)/255
def one(f):
    a,b,c=L(f-1),L(f),L(f+1);j=(np.abs(b-(a+c)/2)>.07)&(np.abs(a-c)<.035);return f,100*j.mean(),abs(b.mean()-(a.mean()+c.mean())/2)*255
if __name__=='__main__':
    q=[f for f in fs if f-1 in have and f+1 in have and lo<=f<=hi]
    with Pool(4) as p:r=p.map(one,q,chunksize=8)
    bad=sorted(r,key=lambda x:-x[1])[:8];print(len(q),'checked; worst pixels %:',[(f,round(p,2)) for f,p,_ in bad],'; brightness jumps >1.5:',[(f,round(m,1)) for f,_,m in r if m>1.5][:20])
