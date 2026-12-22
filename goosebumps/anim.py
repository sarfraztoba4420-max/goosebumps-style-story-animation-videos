"""Goosebumps animation. python3 anim.py WORKER NWORKERS OUTDIR SCALE SAMPLES [frame,frame,...]   (24 fps; skips frames already on disk)"""
import sys,os,math,time
W,NW,OUTD,SC_,SP_=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
ONLY=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
FPS=24;END=22.1
HERE=os.path.dirname(os.path.abspath(__file__));src=open(HERE+'/scene.py').read()
defs=src[:src.index('# ---------- build shots')]; world=src[src.index('# ---------- world:'):src.rindex('sc.render.filepath=OUT')]
sys.argv=['s','muscle','/dev/null',str(SC_),str(SP_)]
exec(defs)
CFG.clear()
# ---- persistent-object versions of the helpers ----
_mat=mat;MC={}
def mat(name,col=None,rough=.35,sss=0,coat=0,**k):
    if name not in MC:
        m=MC[name]=_mat(name,col,rough,0,coat,**k);nt=m.node_tree   # texture sticks to the surface while it deforms
        for n in list(nt.nodes):
            if n.type=='NEW_GEOMETRY':
                at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='rest'
                for l in list(n.outputs['Position'].links): nt.links.new(at.outputs['Vector'],l.to_socket)
    return MC[name]
_mesh=mesh
def mesh(name,v,f,m,col=None):
    o=bpy.data.objects.get(name);v=np.asarray(v,dtype=np.float32)
    if o is None:
        o=_mesh(name,v,f,m,col);a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.ravel());return o
    me=o.data;assert len(me.vertices)==len(v),name
    me.vertices.foreach_set('co',v.ravel())
    if col is not None: me.color_attributes['Col'].data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    me.update();o.hide_render=False;return o
def setT(t):
    global T,ang,BUMP,exit_,down,perp
    T=t;ang=A0+(A1-A0)*t;BUMP=.40*t;exit_=np.array([0,0,BUMP]);down=np.array([-math.sin(ang),0,-math.cos(ang)]);perp=np.array([math.cos(ang),0,-math.sin(ang)])
from mathutils import Matrix
_blob=blob;BL={}
def blob(name,c,r,m,vox=.016):      # follicle-attached parts move rigidly with the follicle
    if name not in BL:
        o=_blob(name,c,r,m,vox)
        bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));a=me.attributes.new('rest','FLOAT_VECTOR','POINT');co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);a.data.foreach_set('vector',co)
        BL[name]=(o,Matrix.Translation((0,0,BUMP))@Matrix.Rotation(ang,4,'Y'))   # built pose
    o,M0=BL[name];o.matrix_world=Matrix.Translation((0,0,BUMP))@Matrix.Rotation(ang,4,'Y')@M0.inverted();o.hide_render=False
class Skin:
    def __init__(s,x0,x1,y0,y1,nx,ny,hairs,curve=0.):
        s.a=(x0,x1,y0,y1,nx,ny);s.h=hairs
        X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij');s.X,s.Y=X,Y
        d1,d2=worley(X*3.4+.9*fbm(X*2,Y*2,3),Y*3.4+.9*fbm(X*2,Y*2,9),5);L=np.exp(-((d2-d1)/.16)**2);e1,e2=worley(X*6,Y*6,15);L2=np.exp(-((e2-e1)/.12)**2)
        ed=sm(0,.06,Y-y0) if y0==0 else 1
        Z=-(.007*L+.005*L2)*ed+.05*(fbm(X*.6,Y*.6,21)-.5)*ed
        C=np.broadcast_to(np.array([.72,.36,.235]),X.shape+(3,));C=mix(C,[.80,.47,.33],fbm(X*.8,Y*.8,31)*.9);C=mix(C,[.62,.26,.17],L*.13)
        s.win=[];g=np.zeros_like(X)
        for hx,hy in hairs:
            i0,i1=np.searchsorted(X[:,0],[hx-1.7,hx+2.6]);j0,j1=np.searchsorted(Y[0],[hy-1.7,hy+1.7]);w=(slice(i0,i1),slice(j0,j1))
            dx,dy=X[w]-hx,Y[w]-hy;Z[w]-=.05*np.exp(-(dx**2+dy**2)/(2*.07**2));g[w]=np.maximum(g[w],np.exp(-(dx**2+dy**2)/(2*.12**2)))
            s.win.append((w,bump_h(dx,dy,1.)))
        s.Z0=Z-curve*(Y-(y0+y1)/2)**2;s.C=mix(C,[.66,.22,.15],.45*g).reshape(-1,3);s.F=gridfaces(nx,ny)
    def update(s,ts):
        Z=s.Z0.copy()
        for (w,b),t in zip(s.win,ts): Z[w]+=b*t
        s.Z=Z;mesh('skin',np.stack([s.X,s.Y,Z],-1).reshape(-1,3),s.F,mat('skin',rough=.45,coat=.15,bump=.22,bscale=16,attr='Col'),s.C)
    def z(s,x,y):
        x0,x1,y0,y1,nx,ny=s.a;i=np.clip(np.round((np.asarray(x)-x0)/(x1-x0)*(nx-1)).astype(int),0,nx-1);j=np.clip(np.round((np.asarray(y)-y0)/(y1-y0)*(ny-1)).astype(int),0,ny-1);return s.Z[i,j]
class Cut:                       # painted + carved section; static parts cached
    def __init__(s,nx=1000,nz=680):
        x=np.linspace(-6,6,nx);q=np.linspace(0,1,nz)**1.25;s.x=x;X=np.repeat(x[:,None],nz,1);dep=np.repeat(q[None]*5.2,nx,0);s.X,s.dep=X,dep
        rete=.13+.04*np.sin(X*17+3*fbm(X*2,X*0,2))+.03*vnoise(X*9,X*0,4);fl=2.75+.56*(fbm(X*.9,X*0,6)-.5)
        wx=dep+.22*np.sin(X*2.1+4*fbm(X*.7,dep*.9,8))+.25*fbm(X*1.1,dep*1.3,9);fib=(1-np.abs(2*fbm(X*1.3,wx*11,12,3)/.875-1))**5;fib=fib*sm(.25,.6,dep)+.25*(1-sm(.25,.6,dep))
        C=mix(np.broadcast_to(np.array([.74,.33,.27]),X.shape+(3,)),[.86,.52,.42],fbm(X*1.5,dep*5,41));C=mix(C,[.90,.62,.52],fib*.6);H=.045*fib+.02*(fbm(X*6,dep*14,44)-.5)
        f1,f2=worley(X*2.1,dep*2.5,51);g1,_=worley(X*7,dep*7,53);fat=mix(np.broadcast_to(np.array([.90,.58,.16]),X.shape+(3,)),[.98,.76,.33],np.clip(1-g1*1.1,0,1));fat=mix(fat,[.93,.66,.42],np.exp(-((f2-f1)/.10)**2)*.6)
        fm=sm(-.05,.05,dep-fl);C=C*(1-fm[...,None])+fat*fm[...,None];H=H*(1-fm)+fm*(.26*np.clip(1-f1**2*1.3,0,1)+.07*np.sqrt(np.clip(1-(g1*1.15)**2,0,1)))
        em=1-sm(-.012,.012,dep-rete);C=mix(C,[.60,.20,.20],em);C=mix(C,[.42,.11,.13],em*np.exp(-((dep-rete)/.03)**2)*.7);C=mix(C,[.88,.60,.44],1-sm(.02,.035,dep));s.C=C;s.H=H*sm(0,.12,dep);s.F=gridfaces(nx,nz)[:,::-1]
    def update(s):
        X,dep=s.X,s.dep;top=bump_h(s.x,0*s.x,T)-.05*np.exp(-s.x**2/(2*.07**2));Z=top[:,None]*np.exp(-dep/1.3)-dep
        px,pz=X,Z-exit_[2];d=px*down[0]+pz*down[2];r=np.abs(px*perp[0]+pz*perp[2]);R=frad(d);cap=np.clip((FL-d)/.2,0,1);R=R*np.sqrt(np.clip(1-(1-cap)**2,0,1))
        q=np.where((d>-.05)&(d<FL),r/np.maximum(R,1e-3),9);C=s.C
        for a,b,c in((1.,1.22,[.93,.70,.62]),(.66,1.,[.56,.17,.24]),(.42,.66,[.86,.55,.50]),(-.2,.42,[.30,.08,.09])): C=mix(C,c,sm(a-.05,a+.02,q)*(1-sm(b-.02,b+.05,q)))
        H=s.H*sm(.95,1.3,q)-np.where(q<1,R*np.sqrt(np.clip(1-q*q,0,1)),0)*.9
        mesh('cut',np.stack([X,-H,Z],-1).reshape(-1,3),s.F,mat('cut',rough=.4,coat=.35,bump=.2,bscale=30,attr='Col'),C.reshape(-1,3))
class Hairs:
    def __init__(s,pts,L,name='hairs',r=.045,jit=.07,az=.15,m=None,n=26,sides=8):
        k=len(pts);s.p=pts;s.L=rng.uniform(*L,k);s.j=rng.normal(0,jit,k);s.a=rng.normal(0,az,k);s.r=np.linspace(r,r*.2,n);s.name=name;s.m=m or HAIR;s.n=n;s.sd=sides
    def update(s,skin,ts,wind=0.):
        P=np.array(s.p);z=skin.z(P[:,0],P[:,1])-.02
        w=wind*np.sin(P[:,0]*1.1+P[:,1]*.7)
        tubes(s.name,[hair_path((x,y,zz),t,L=L,jit=j+q,az=a,n=s.n) for (x,y),zz,t,L,j,a,q in zip(s.p,z,ts,s.L,s.j,s.a,w)],[s.r]*len(s.p),s.m,s.sd)

# ---- easing / camera ----
def ez(a,b,x): t=min(max((x-a)/(b-a),0),1);return t*t*(3-2*t)
def snap(a,b,x):                    # quick pull with a small overshoot
    t=min(max((x-a)/(b-a),0),1);return 1-math.exp(-5.5*t)*math.cos(6.5*t) if 0<t<1 else float(t>=1)
def path(keys,t):
    ks=[k[0] for k in keys];V=np.array([k[1:] for k in keys],float);i=int(np.clip(np.searchsorted(ks,t)-1,0,len(ks)-2));h=ks[i+1]-ks[i];u=(t-ks[i])/h
    def tan(k):
        if k==0:return (V[1]-V[0])/(ks[1]-ks[0])
        if k==len(ks)-1:return (V[-1]-V[-2])/(ks[-1]-ks[-2])
        return (V[k+1]-V[k-1])/(ks[k+1]-ks[k-1])
    return (2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*tan(i)+(-2*u**3+3*u*u)*V[i+1]+(u**3-u*u)*h*tan(i+1)
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);sc.collection.objects.link(CAM);sc.camera=CAM;cd.sensor_fit='VERTICAL';cd.sensor_height=36
def setcam(keys,t,fstop):
    v=path(keys,t);l=Vector(v[:3])+Vector((.05*math.sin(t*1.3),0,.04*math.sin(t*1.7+1)));g=Vector(v[3:6]);CAM.location=l;CAM.rotation_euler=(g-l).to_track_quat('-Z','Y').to_euler();cd.lens=v[6]
    cd.dof.use_dof=bool(fstop)
    if fstop: cd.dof.focus_distance=(g-l).length;cd.dof.aperture_fstop=fstop
def light(loc,tgt,e,size,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def glow(name,base,k,col=GLOW):
    b=MC[name].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[a*(1-k)+c*k for a,c in zip(base,(.95,.55,.03))],1);b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=.9*k

# ---- shots: (name,start,end) ----
SH=[('macro',0,2.3),('cut',2.3,11.7),('field',11.7,12.95),('fur',12.95,16.75),('end',16.75,END)]
def shot_at(t): return next(s for s in SH[::-1] if t>=s[1]-1e-6)[0]
class Scene: pass
S=Scene()
FURCOL=[(.55,.20,.05),(.75,.36,.11),(.88,.62,.34)]
def build(n):
    global rng
    rng=np.random.default_rng(7);S.n=n
    if n=='cut':
        S.pts=poisson(-6,6,1.3,9,1.75);S.skin=Skin(-6,6,0,9,760,560,[(0,0)]+S.pts);S.cut=Cut();S.hair=Hairs(S.pts,(3,4.6))
        light((-5,-8,8),(0,0,-1),900,4);light((6,-5,3),(0,0,-1),260,5,(1,.93,.85));light((2,9,6),(0,0,1),500,4)
        setT(0);S.a1=arrow((0,0),(1.62,1.0),1.05,.13);S.a1.name='a1';S.a1.data.name='a1';S.a2=arrow((0,0),(0,1),.8,.13,y=-.3);S.a2.name='a2'
        import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=.1);me=bpy.data.meshes.new('p');bm.to_mesh(me);S.pulse=bpy.data.objects.new('pulse',me);sc.collection.objects.link(S.pulse);me.materials.append(S.a1.data.materials[0])
    elif n=='fur':
        S.pts=poisson(-6,6,1.4,9,1.6);S.skin=Skin(-6,6,0,9,500,380,S.pts)
        c=Cut(900,360);mesh('cut',np.stack([c.X,-c.H,-c.dep],-1).reshape(-1,3),c.F,mat('cut',rough=.4,coat=.35,bump=.2,bscale=30,attr='Col'),c.C.reshape(-1,3))
        k=4200;S.fx=[]
        for i,cc in enumerate(FURCOL):
            p=list(zip(rng.uniform(-6,6,k//3),rng.uniform(.03,8,k//3)));S.fx.append(Hairs(p,(2.0,3.4),'fur%d'%i,.026,.13,.28,mat('f%d'%i,cc,.35,coat=.3),12,5))
        i=src.index("    xx=np.linspace(-6,6,300)");j=src.index("    cam((.25,-15,3.6)");import textwrap;exec(textwrap.dedent(src[i:j]),dict(globals()))
        S.air=bpy.data.objects['air'];nt=bpy.data.materials['air'].node_tree;vc=next(x for x in nt.nodes if x.type=='VERTEX_COLOR');ms=next(x for x in nt.nodes if x.type=='MIX_SHADER')
        S.k=nt.nodes.new('ShaderNodeMath');S.k.operation='MULTIPLY';nt.links.new(vc.outputs[0],S.k.inputs[0]);nt.links.new(S.k.outputs[0],ms.inputs[0])
        light((-5,-8,8),(0,0,0),900,4);light((2,9,6),(0,0,1),600,4)
    else:
        R=(-6,7,-5,11) if n=='macro' else (-9,9,-6,16);cv=.008 if n=='macro' else .022
        S.pts=poisson(*R,1.6 if n=='macro' else 1.75,keep=[(0,0)]);S.skin=Skin(*R,860,960,S.pts,cv);S.hair=Hairs(S.pts,(3.2,5.2),r=.05 if n=='macro' else .032 if n=='end' else .045,jit=.09,az=.2,sides=10)
        S.v=rng.normal(0,.06,len(S.pts))
        if n=='end':
            k=9000;S.fx=[Hairs(list(zip(rng.uniform(-7,7,k//3),rng.uniform(-6,14,k//3))),(2.0,3.2),'fur%d'%i,.03,.13,.28,mat('f%d'%i,c,.35,coat=.3),10,4) for i,c in enumerate(FURCOL)]
        light((-9,-1,3.6),(0,2,0),800,1.8);light((6,12,5),(0,2,0),500,4);light((4,-9,6),(0,0,0),90,5)
def pose(t,fur=False):
    n=S.n
    if n=='macro':
        k=.05*ez(.1,.6,t)+.95*snap(1.04,1.75,t);ts=[k if i==0 else .9*k*ez(1.2,1.9,t) for i in range(len(S.pts))]
        S.skin.update(ts);S.hair.update(S.skin,ts,.03*math.sin(t*3))
        setcam([(0,-.6,-6.2,2.4,.9,0,.7,62),(1.0,-1.0,-7.0,2.7,.9,0,.9,60),(2.3,-1.9,-9.2,3.6,.9,0,1.5,54)],t,.3)
    elif n=='cut':
        k=max(.02*math.sin(t*2)+.02+.55*snap(8.92,9.5,t)+.43*snap(11.0,11.55,t),0);setT(k)
        S.skin.update([k]*(1+len(S.pts)));S.cut.update();S.hair.update(S.skin,[k]*len(S.pts),.025*math.sin(t*2.2));unit()
        g=ez(2.55,2.85,t)*(1-ez(5.2,5.7,t))*(.85+.15*math.sin(t*9));sq=ez(8.85,9.0,t)*(1-ez(9.6,10.0,t));glow('mus',(.62,.09,.07),max(g,.8*sq))
        glow('nv',(.93,.85,.50),ez(7.6,7.9,t)*(1-ez(9.0,9.4,t)))
        a0,b0=fol(BULGE)+perp*.13,np.array([1.62-.16*T,0,-.24-.13*T]);m0=a0+(b0-a0)*.55;q=min(max((t-7.75)/1.1,0),1);st=np.array([3.1,-.04,-2.6])
        p=(1-q)**3*st+3*(1-q)**2*q*(st+[-.3,0,1.2])+3*(1-q)*q*q*(m0+[.9,-.02,-.7])+q**3*(m0+[0,-.1,-.08]);S.pulse.location=p+[0,-.05,0];S.pulse.hide_render=not 0<q<1;S.pulse.scale=(.9+.35*math.sin(t*22),)*3
        a=.16*math.sin((t-8.9)*8);S.a1.hide_render=not 8.95<t<10.0;S.a1.location=(1.0+a*.85,0,-1.32+a*.52)
        S.a2.hide_render=not 10.95<t<11.7;S.a2.location=(-.62,0,.1+.35*ez(11.0,11.5,t))
        setcam([(2.3,-1.6,-15.5,3.6,.2,0,.5,52),(3.3,-.4,-13.5,1.0,.35,0,-.55,72),(5.7,1.1,-12.5,-.2,.45,0,-.85,84),(7.6,1.5,-12.6,.2,1.05,0,-1.25,86),(9.2,.3,-13.5,1.2,.25,0,-.75,78),(10.4,-.6,-13.0,2.0,.0,0,-.05,80),(11.7,-1.3,-11.5,2.9,.05,0,.45,84)],t,0)
    elif n=='field':
        ts=[float(np.clip(snap(11.65+.032*(x+9),12.3+.032*(x+9),t)+v*ez(12,12.4,t),0,1.1)) for (x,y),v in zip(S.pts,S.v)]
        S.skin.update(ts);S.hair.update(S.skin,ts);setcam([(11.7,-3.2,-12.0,5.6,.2,1.6,.3,56),(12.95,-.6,-13.4,7.0,.3,2.0,.3,58)],t,.4)
    elif n=='fur':
        k=ez(13.95,14.7,t)*.8+.2*ez(15.4,16.1,t);S.skin.update([.45*k]*len(S.pts))
        for f in S.fx:f.update(S.skin,[k*1.02-.25*(1-k)]*len(f.p),.05*math.sin(t*2.5))
        S.k.inputs[1].default_value=ez(14.2,15.0,t)*(.88+.12*math.sin(t*4));S.air.location=(.25*math.sin(t*1.5),0,0)
        setcam([(12.95,-2.2,-11.0,3.2,.0,0,.75,70),(14.5,-.4,-12.0,2.6,.1,0,.8,72),(16.75,1.6,-15.8,4.0,.1,0,1.1,66)],t,0)
    else:
        r=1-ez(21.55,22.05,t)*.9;ts=[float(np.clip(1+v,0,1.1))*r for v in S.v];S.skin.update(ts);S.hair.update(S.skin,ts,.03*math.sin(t*2.2))
        for f in S.fx:
            if fur:f.update(S.skin,[.97]*len(f.p),.04*math.sin(t*2.2))
            elif bpy.data.objects.get(f.name):bpy.data.objects[f.name].hide_render=True
        setcam([(16.75,1.6,-9.5,2.6,.5,.6,.9,60),(18.9,.4,-11.2,3.9,.4,1.2,.7,58),(22.1,-1.2,-13.0,6.0,.3,2.0,.5,56)],t,.45)
def frames():                    # 'g' frames = same view with ghost fur, blended in the edit
    for f in range(int(round(END*FPS))):
        t=f/FPS;yield f,t,False
        if 19.9<=t<=21.6: yield f,t,True
jobs=[j for j in frames() if ONLY is None or j[0] in ONLY]
if ONLY is None: jobs=[j for i,j in enumerate(jobs) if (i//6)%NW==W]
def wipe():
    for o in list(bpy.data.objects):
        if o is not CAM:bpy.data.objects.remove(o)
    for c in(bpy.data.meshes,bpy.data.lights,bpy.data.materials):
        for x in list(c):c.remove(x)
    MC.clear();BL.clear();bpy.context.view_layer.update()
exec(world)
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.05;sc.render.threads_mode='FIXED';sc.render.threads=max(1,4//NW)
S.n=None
for f,t,fur in jobs:
    out=f'{OUTD}/{"g" if fur else "f"}{f:04d}.png'
    if os.path.exists(out):continue
    n=shot_at(t)
    if n!=S.n:
        wipe();HAIR=mat('hair',(.045,.018,.008),.25,coat=.6);build(n)
    fast=n in('cut','fur');sc.cycles.denoising_prefilter='FAST' if fast else 'ACCURATE';sc.cycles.denoising_quality='BALANCED';sc.cycles.use_light_tree=False;sc.cycles.samples=7 if fast else 8
    t0=time.time();pose(t,fur);t1=time.time()
    sc.render.filepath=out[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(out[:-4]+'.tmp.png',out);print('F',f,n,fur,round(t1-t0,1),round(time.time()-t1,1),flush=True)
