"""Frames with nothing to look at (plain backdrop). usage: python3 empty.py REEL   (needs REEL/render/f####.png)"""
import sys,glob,numpy as np
from PIL import Image
from multiprocessing import Pool
def q(f):
    a=np.asarray(Image.open(f).convert('RGB').resize((54,96)),float);g=np.abs(np.diff(a.mean(2),axis=0)).max(1).mean()+np.abs(np.diff(a.mean(2),axis=1)).max(0).mean();return int(f[-8:-4]),round(float(g),1)
if __name__=='__main__':
    r=Pool(4).map(q,sorted(glob.glob(sys.argv[1]+'/render/f*.png')));e=[a for a,b in r if b<14];print('empty frames:',e)
