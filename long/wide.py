"""Widescreen (1920x1080) shots for the long videos. Reuses the shots of finished reels with their own timing and camera.
usage: python3 long/wide.py VIDEO SHOT WORKER NWORKERS OUTDIR SCALE% SAMPLES [frame,frame,...]
long/VIDEO/shots.py holds SHOTS: a list of dict(id, src='reel:LETTER' or 'new:NAME', a, b = time in the source, n = frames, cam = camera changes).
Frame k of a shot shows the source at a+(b-a)*k/n. cam (single value or (start,end)): zoom, yaw, pitch (degrees around the target), dist (factor), dx, dz (shift of the picture, part of its height)."""
import sys,os,math,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT)
V,ID,WK,NWK,OUT,SCL,SPP=sys.argv[1:8];WK,NWK,SCL,SPP=int(WK),int(NWK),int(SCL),int(SPP);ONLY_=[int(x) for x in sys.argv[8].split(',')] if len(sys.argv)>8 else None
sys.argv=[sys.argv[0],'A','0','1',OUT,str(SCL),str(SPP)]
import numpy as np,kit,importlib,bpy
from mathutils import Vector,Matrix
_look=kit.look;C={};U=[0.]
ZD=1.35
val=lambda k,d:(lambda v:v if np.isscalar(v) else v[0]+(v[1]-v[0])*(U[0]*U[0]*(3-2*U[0]) if C.get('ease',1) else U[0]))(C.get(k,d))
def look(loc,tgt,lens=50,t=0.,sway=.0,roll=0.,focus=None,fstop=2.8):
    loc=np.asarray(loc,float);tgt=np.asarray(tgt,float);d=loc-tgt;y=math.radians(val('yaw',0));d=np.array([d[0]*math.cos(y)-d[1]*math.sin(y),d[0]*math.sin(y)+d[1]*math.cos(y),d[2]])
    p=math.radians(val('pitch',0))
    if p:h=math.hypot(d[0],d[1]);e=math.atan2(d[2],h)+p;L=np.linalg.norm(d);d=np.array([d[0]/h*L*math.cos(e),d[1]/h*L*math.cos(e),L*math.sin(e)])
    d=d*val('dist',1.);tgt=tgt+np.array([val('tx',0),val('ty',0),val('tz',0)],float);_look(tgt+d,tgt,lens*val('zoom',ZD),t,sway,roll*.6,focus,fstop);kit._c.shift_x=-val('dx',0.)*9/16;kit._c.shift_y=-val('dz',0.)*9/16
kit.look=look
EXPO=dict(spoon=-.05,door=-.05,trunk=-.05,window=0.,elevator=-.1,popcorn=-.45,saw=-.05,dice=-.05);ALIAS={('spoon','H'):'Hh',('popcorn','H'):'H1_'}
def main():
    X=dict(ROOT=ROOT);exec(open(f'{ROOT}/long/{V}/shots.py').read(),X);S=X['SHOTS'];s=next(q for q in S if q['id']==ID);n=s['n'];os.environ['SHOT']=ID;C.update(s.get('cam',{}))
    fr=[k for k in(ONLY_ if ONLY_ is not None else range(n)[WK::NWK]) if not os.path.exists(f'{OUT}/{ID}_{k:04d}.png')]
    if not fr:return
    global ZD;ZD=1. if s['src'][:4]=='new:' else 1.35;m,l=s['src'].split(':');mod=importlib.import_module(f'long.{V}.new' if m=='new' else m+'.anim');sc=kit.sc;r=sc.render;c=sc.cycles
    r.engine='CYCLES';c.samples=SPP;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.denoising_quality='FAST';c.max_bounces=int(os.environ.get('MB',2));c.transparent_max_bounces=16;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=False
    c.sample_clamp_indirect=4;c.sample_clamp_direct=0;r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=1;r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,SCL;r.image_settings.color_mode='RGB';r.image_settings.compression=30
    sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None';sc.view_settings.exposure=s.get('expo',EXPO.get(m,0.));t0=time.time();fn=getattr(mod,ALIAS.get((m,l),l+'_'))()
    if sc.world is None:kit.world()
    print('built',round(time.time()-t0,1),flush=True);a,b=s['a'],s['b']
    for k in fr:
        U[0]=k/max(n-1,1);q=time.time();fn(a+(b-a)*k/n);bpy.context.view_layer.update();tmp=f'{OUT}/_{ID}{k:04d}.png';r.filepath=tmp;bpy.ops.render.render(write_still=True);os.replace(tmp,f'{OUT}/{ID}_{k:04d}.png');print('F',k,round(time.time()-q,1),flush=True)
main()
