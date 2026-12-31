"""Shared tools for the 3D reels. A reel's anim.py does `from kit import *`, writes its shots and calls run(shots,cuts).
usage of an anim.py: python3 anim.py SHOT WORKER NWORKERS OUTDIR SCALE% SAMPLES [frame,frame,...]
Frames that already exist are skipped, so a stopped render can be resumed."""
import bpy,os,sys,math,time,json,numpy as np
from mathutils import Vector,Matrix
from skimage.measure import marching_cubes
FPS=24;ROOT=os.path.dirname(os.path.abspath(__file__));LIGHTS=bpy.utils.resource_path('LOCAL')+'/datafiles/studiolights/world/'
V3=lambda *a:np.array(a,float);TAU=2*math.pi
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0.),1.))            # smooth 0..1 between two times
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))               # same for arrays
snap=lambda a,b,x:1-(1-min(max((x-a)/(b-a),0.),1.))**4                          # fast start, soft end
lerp=lambda a,b,f:np.asarray(a)*(1-f)+np.asarray(b)*f
mix=lambda a,b,f:a*(1-f[...,None])+np.asarray(b)*f[...,None]
def spring(a,x,d=.5,w=14.):                                                     # 0 -> 1 with a little overshoot
    q=x-a;return 0. if q<=0 else 1-math.exp(-q/d*4)*math.cos(w*q)
# ---------- noise ----------
def vnoise(x,y,seed=0):
    r=np.random.default_rng(seed).random((256,256));xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);g=lambda a,b:r[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,seed=0,o=4): return sum(vnoise(x*2**i,y*2**i,seed+i)/2**(i+1) for i in range(o))
def worley(x,y,seed=0):
    r=np.random.default_rng(seed).random((64,64,2));xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);d1=np.full(x.shape,9.);d2=d1.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            p=r[(xi+a)%64,(yi+b)%64];d=np.hypot(xi+a+p[...,0]-x,yi+b+p[...,1]-y);d2=np.where(d<d1,d1,np.minimum(d2,d));d1=np.minimum(d,d1)
    return d1,d2
def nrm(a): return a/(np.linalg.norm(a)+1e-9)
n3=lambda v,s=1.,seed=0,o=4:fbm(v[...,0]*s+v[...,1]*s*.7+9,v[...,2]*s+v[...,1]*s*.5+9,seed,o)
# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;MC={}
def link(o): sc.collection.objects.link(o);return o
def world(top=(.12,.56,.84),low=(.025,.36,.68),hdri='studio',k=.9,rot=0.,cx=.5,cy=.62,soft=.55):
    """plain coloured studio for the camera; a real studio light map for reflections and fill light"""
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;L=w.node_tree.links.new;n.clear();N=n.new
    tc=N('ShaderNodeTexCoord');se=N('ShaderNodeSeparateXYZ');cb=N('ShaderNodeCombineXYZ');di=N('ShaderNodeVectorMath');di.operation='DISTANCE';di.inputs[1].default_value=(cx,cy,0)
    L(tc.outputs['Window'],se.inputs[0]);L(se.outputs[0],cb.inputs[0]);L(se.outputs[1],cb.inputs[1]);L(cb.outputs[0],di.inputs[0])
    rp=N('ShaderNodeValToRGB');L(di.outputs['Value'],rp.inputs[0]);e=rp.color_ramp.elements;e[0].color=(*top,1);e[1].color=(*low,1);e[1].position=soft
    b1=N('ShaderNodeBackground');L(rp.outputs[0],b1.inputs[0]);b2=N('ShaderNodeBackground');b2.inputs[1].default_value=k
    if hdri:
        im=N('ShaderNodeTexEnvironment');im.image=bpy.data.images.load(LIGHTS+hdri+'.exr');mp=N('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,rot);L(tc.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],im.inputs[0])
        hs=N('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.35;L(im.outputs[0],hs.inputs['Color']);L(hs.outputs[0],b2.inputs[0])
    else: b2.inputs[0].default_value=(.80,.90,1,1)
    lp=N('ShaderNodeLightPath');mx=N('ShaderNodeMath');mx.operation='MAXIMUM';L(lp.outputs['Is Camera Ray'],mx.inputs[0]);L(lp.outputs['Is Transmission Ray'],mx.inputs[1])
    ms=N('ShaderNodeMixShader');L(mx.outputs[0],ms.inputs[0]);L(b2.outputs[0],ms.inputs[1]);L(b1.outputs[0],ms.inputs[2]);o=N('ShaderNodeOutputWorld');L(ms.outputs[0],o.inputs[0]);return w
def mat(name,col=(.8,.8,.8),rough=.35,coat=0.,metal=0.,emit=None,es=0.,bump=0.,bscale=40.,attr=False,trans=0.,ior=1.45,alpha=1.,sss=0.,bdist=.03):
    if name in MC: return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;b=n.get('Principled BSDF');I=b.inputs
    if attr: a=n.new('ShaderNodeVertexColor');a.layer_name='Col';L(a.outputs[0],I['Base Color'])
    else: I['Base Color'].default_value=(*col,1)
    for k,v in dict(Roughness=rough,Metallic=metal,IOR=ior,Alpha=alpha).items():I[k].default_value=v
    I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12;I['Transmission Weight'].default_value=trans
    if sss: I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.35,.2);I['Subsurface Scale'].default_value=.12
    if emit: I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    if bump:                                                                    # texture is tied to the rest shape, so it never slides
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bscale;t.inputs['Detail'].default_value=4;r=n.new('ShaderNodeAttribute');r.attribute_name='rest';L(r.outputs['Vector'],t.inputs['Vector'])
        k=n.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=bdist;L(t.outputs[0],k.inputs['Height']);L(k.outputs[0],I['Normal'])
    return m
def tint(m,col=None,emit=None,es=None,alpha=None):
    I=m.node_tree.nodes.get('Principled BSDF').inputs
    if col is not None:I['Base Color'].default_value=(*col,1)
    if emit is not None:I['Emission Color'].default_value=(*emit,1)
    if es is not None:I['Emission Strength'].default_value=float(es)
    if alpha is not None:I['Alpha'].default_value=float(alpha)
def glow(name,col,s=1.,alpha=1.,edge=None,attr=False):
    """light-emitting, see-through material. edge: power of the falloff towards the rim (soft ball); negative: bright rim, empty middle"""
    if name in MC: return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;n.clear();N=n.new
    e=N('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;t=N('ShaderNodeBsdfTransparent');x=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');x.inputs[0].default_value=alpha
    k=N('ShaderNodeMath');k.name='alpha';k.operation='MULTIPLY';k.inputs[0].default_value=1;k.inputs[1].default_value=alpha;L(k.outputs[0],x.inputs[0])
    if edge is not None:
        w=N('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;f=w.outputs['Facing']
        if edge>0: q=N('ShaderNodeMath');q.operation='SUBTRACT';q.inputs[0].default_value=1;L(f,q.inputs[1]);f=q.outputs[0]
        p=N('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=abs(edge);L(f,p.inputs[0]);L(p.outputs[0],k.inputs[0])
    if attr: a=N('ShaderNodeVertexColor');a.layer_name='Col';L(a.outputs[0],e.inputs[0]);L(a.outputs[1],k.inputs[0])
    L(t.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);return m
def setalpha(m,a): m.node_tree.nodes['alpha'].inputs[1].default_value=float(a)
def glass(name,col=(1,1,1),tintk=.0,rim=.5):
    """cheap clear glass/water: see-through in the middle, reflective at the rim, no real refraction"""
    if name in MC: return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;n.clear();N=n.new
    g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;g.inputs[0].default_value=(1,1,1,1);t=N('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*[1-tintk*(1-c) for c in col],1)
    w=N('ShaderNodeLayerWeight');w.inputs[0].default_value=rim;p=N('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=1.6;x=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial')
    L(w.outputs['Facing'],p.inputs[0]);L(p.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);return m
# ---------- meshes (calling again with the same name moves the points instead of making a new object) ----------
def mesh(name,v,f=None,m=None,col=None,smooth=True):
    v=np.asarray(v,np.float32).reshape(-1,3);o=bpy.data.objects.get(name)
    if o is None:
        me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],[list(map(int,q)) for q in f]);me.update();me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
        a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.ravel());o=link(bpy.data.objects.new(name,me));me.materials.append(m)
        if col is not None: me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    else: assert len(o.data.vertices)==len(v),name;o.data.vertices.foreach_set('co',v.ravel())
    if col is not None:
        col=np.asarray(col,np.float32).reshape(len(v),-1);col=np.c_[col,np.ones(len(v),np.float32)] if col.shape[1]==3 else col;o.data.color_attributes['Col'].data.foreach_set('color',col.astype(np.float32).ravel())
    o.data.update();o.hide_render=False;return o
def gridfaces(nu,nv,flip=False,wrap=False):
    i=np.arange(nu*nv).reshape(nu,nv);j=np.concatenate([i,i[:1]]) if wrap else i;f=np.stack([j[:-1,:-1],j[1:,:-1],j[1:,1:],j[:-1,1:]],-1).reshape(-1,4);return f[:,::-1] if flip else f
def tubeverts(P,R,sides,ell=1.):
    P=np.asarray(P,float);R=np.broadcast_to(R,(len(P),));tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9
    ref=V3(0,1,0) if abs(tg[0][1])<.9 else V3(1,0,0);a=np.cross(tg,ref);a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(tg,a);th=np.linspace(0,TAU,sides,endpoint=False)
    return (P[:,None]+R[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+ell*np.sin(th)[None,:,None]*b[:,None])).reshape(-1,3)
def tubes(name,paths,radii,m,sides=10,cols=None):
    """a bundle of round strands with closed ends; every path must keep its number of points between calls"""
    V=[];F=[];C=[];o=0;new=bpy.data.objects.get(name) is None
    for q,(P,R) in enumerate(zip(paths,radii)):
        n=len(P);V.append(tubeverts(P,R,sides))
        if new:
            i=o+np.arange(n*sides).reshape(n,sides);j=np.roll(i,-1,1);F+=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist();F+=[i[0][::-1].tolist(),i[-1].tolist()]
        if cols is not None:C.append(np.repeat(np.atleast_2d(cols[q])*np.ones((n,1)),sides,0))
        o+=n*sides
    V=np.concatenate(V)
    if new:
        me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F);me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',V.astype(np.float32).ravel())
        link(bpy.data.objects.new(name,me));me.materials.append(m)
        if cols is not None:me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    return mesh(name,V,col=np.concatenate(C) if cols is not None else None)
def verts(o): v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);return v.reshape(-1,3)
def faces(o): return [tuple(p.vertices) for p in o.data.polygons]
def ico(sub=3):
    import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);b.verts.index_update();v=np.array([q.co[:] for q in b.verts]);f=np.array([[q.index for q in p.verts] for p in b.faces]);b.free();return v,f
def ball(name,c,r,m,sub=4,lump=0.,seed=0,s=1.6,colf=None):
    v,f=ico(sub);k=1+lump*(n3(v+5,s,seed)-.47) if lump else np.ones(len(v));v=v*k[:,None]*np.asarray(r);o=mesh(name,v,f,m,colf(v) if colf else None);o.location=tuple(c);return o
class Swarm:
    """many copies of one small shape in a single mesh. set(centres, sizes, optional rotation matrices, optional colours)"""
    def __init__(s,name,n,m,v=None,f=None,sub=2,col=False): 
        if v is None:v,f=ico(sub)
        s.b=np.asarray(v,float);s.n=n;s.name=name;k=len(s.b);s.col=col;s.o=mesh(name,np.concatenate([s.b]*n),np.concatenate([np.asarray(f)+i*k for i in range(n)]),m,np.ones((n*k,3)) if col else None)
    def set(s,C,R,M=None,col=None):
        R=np.asarray(R,float);R=np.full(s.n,float(R)) if R.ndim==0 else R;R=np.repeat(R[:,None],3,1) if R.ndim==1 else R;b=s.b[None]*np.maximum(R,1e-5)[:,None]
        if M is not None:b=np.einsum('nij,nkj->nki',M,b)
        mesh(s.name,np.asarray(C)[:,None]+b,col=np.repeat(np.asarray(col),len(s.b),0) if col is not None else None);return s
def rotto(d,up=(0,0,1)):
    """matrices (n,3,3) that turn +x to the directions d"""
    d=np.atleast_2d(d).astype(float);d=d/(np.linalg.norm(d,axis=1)[:,None]+1e-9);u=np.where(np.abs(d@np.asarray(up,float))[:,None]>.95,[[0,1.,0]],[up]);y=np.cross(u,d);y/=np.linalg.norm(y,axis=1)[:,None]+1e-9;return np.stack([d,y,np.cross(d,y)],-1)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=[(p[i]-c[i]) for i in range(3)];k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)));k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-6;return k0*(k0-1)/k1
def seg(p,a,b,ra,rb,sy=1.):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/(d@d),0,1);return np.sqrt((p[0]-a[0]-t*d[0])**2+((p[1]-a[1]-t*d[1])/sy)**2+(p[2]-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def boxf(p,c,h,r=0.):
    q=[np.abs(p[i]-c[i])-(h[i]-r) for i in range(3)];return np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-r
def cylf(p,c,r,h,ax=2,rd=0.):
    i,j=[k for k in range(3) if k!=ax];a=np.hypot(p[i]-c[i],p[j]-c[j])-(r-rd);b=np.abs(p[ax]-c[ax])-(h-rd);return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-rd
def sdf(name,f,lo,hi,h,m,colf=None):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)];P=np.meshgrid(*ax,indexing='ij');v,fc,_,_=marching_cubes(np.asarray(f(P),np.float32),0,spacing=(h,)*3);v=v+np.array(lo);return mesh(name,v,fc[:,::-1],m,colf(v) if colf else None)
def lathe(name,prof,m,n=96,colf=None):
    p=np.asarray(prof,float);th=np.linspace(0,TAU,n,endpoint=False);v=np.stack([np.cos(th)[:,None]*p[:,0],np.sin(th)[:,None]*p[:,0],np.ones((n,1))*p[:,1]],-1).reshape(-1,3);return mesh(name,v,gridfaces(n,len(p),wrap=True),m,colf(v) if colf else None)
def sharp(o,deg=35): o.data.set_sharp_from_angle(angle=math.radians(deg));return o
def rbox(name,size,bev,m,seg_=4):
    import bmesh;b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=size,verts=b.verts)
    if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=seg_,profile=.5,affect='EDGES',clamp_overlap=True)
    b.verts.index_update();v=[q.co[:] for q in b.verts];f=[[q.index for q in p.verts] for p in b.faces];b.free();me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.polygons.foreach_set('use_smooth',[True]*len(f))
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.asarray(v,np.float32).ravel());o=link(bpy.data.objects.new(name,me));me.materials.append(m);return sharp(o,50)
def extrude(name,loops,depth,m,bev=0.,res=3):
    """flat outline(s) in x-y (later loops are holes) pushed out along z"""
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=max(depth/2-bev,0);c.bevel_depth=bev;c.bevel_resolution=res
    for l in loops: s=c.splines.new('POLY');s.points.add(len(l)-1);s.use_cyclic_u=True;s.points.foreach_set('co',np.c_[np.asarray(l,float),np.zeros(len(l)),np.ones(len(l))].ravel())
    return tomesh(c,name,m)
def tomesh(c,name,m):
    o=link(bpy.data.objects.new('_'+name,c));bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.name=name;me.materials.clear();me.materials.append(m)
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=link(bpy.data.objects.new(name,me));return sharp(o,40)
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def text(name,s,size,depth,m,bev=0.,font=FONT):
    c=bpy.data.curves.new(name,'FONT');c.body=s;c.size=size;c.extrude=depth/2;c.bevel_depth=bev;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(font,check_existing=True);return tomesh(c,name,m)
def put(o,loc=(0,0,0),rot=(0,0,0),s=1.): 
    o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')@Matrix.Diagonal((*((s,)*3 if np.isscalar(s) else s),1));return o
def show(on,*obs):
    for o in obs:o.hide_render=not on
def arrow(name,tip,d,L=1.,w=.16,col=(1,.80,.10),y=None):
    """flat bright arrow facing the camera side (-y)"""
    d=V3(d[0],0,d[1]);d/=np.linalg.norm(d);p=V3(-d[2],0,d[0]);tip=np.asarray(tip,float);b=tip-d*L;n=tip-d*min(L*.5,w*3.4)
    v=[b-p*w,b+p*w,n+p*w,n+p*w*2.2,tip,n-p*w*2.2,n-p*w];o=mesh(name,v,[(0,1,2),(0,2,6),(5,3,4)],glow('arr%s'%(col,),col,1.),smooth=False);o.visible_shadow=False;return o
# ---------- camera and lights ----------
_c=bpy.data.cameras.new('c');CAM=link(bpy.data.objects.new('c',_c));sc.camera=CAM;_c.sensor_fit='VERTICAL';_c.sensor_height=36;_c.clip_start=.01;_c.clip_end=500
def look(loc,tgt,lens=50,t=0.,sway=.0,roll=0.,focus=None,fstop=2.8):
    d=np.linalg.norm(np.subtract(loc,tgt));k=sway*d;loc=np.asarray(loc,float)+k*V3(math.sin(1.1*t+1),math.sin(.8*t),.7*math.sin(1.4*t+2));q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')
    CAM.matrix_world=Matrix.Translation(loc)@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z');_c.lens=lens;_c.dof.use_dof=focus is not None
    if focus is not None:_c.dof.focus_distance=(Vector(focus)-Vector(loc)).length;_c.dof.aperture_fstop=fstop
def light(loc,tgt,e,size=3.,col=(1,1,1),kind='AREA',name='l'):
    l=bpy.data.lights.new(name,kind);l.energy=e;l.color=col
    if kind=='AREA':l.size=size
    elif kind=='SPOT':l.spot_size=size;l.spot_blend=.5;l.shadow_soft_size=.3
    elif kind=='POINT':l.shadow_soft_size=size
    else:l.angle=size
    o=link(bpy.data.objects.new(name,l));aim(o,loc,tgt);return o
def aim(o,loc,tgt): o.matrix_world=Matrix.Translation(loc)@(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4()
def rig(c=(0,0,0),r=10.,e=1.,warm=(1,.93,.85),cool=(.75,.88,1)):
    """three soft lights around a subject of size r"""
    c=np.asarray(c,float);k=e*r*r*.9;return [light(c+V3(-.5,-.8,.9)*r,c,k*9,r*.45),light(c+V3(.75,-.45,.35)*r,c,k*3,r*.5,warm),light(c+V3(.2,.9,.7)*r,c,k*5,r*.45,cool)]
# ---------- render loop ----------
A=sys.argv[1:] if len(sys.argv)>6 else ['A','0','1','/tmp','30','4']
SH,W,NW,OUTD,SC,SP=A[0],int(A[1]),int(A[2]),A[3],int(A[4]),int(A[5]);ONLY=[int(x) for x in A[6].split(',')] if len(A)>6 else None
PINS={}
def pin(name,p): PINS[name]=tuple(map(float,p))                                 # a 3D point that a label in the edit should follow
def run(shots,cuts,view='Khronos PBR Neutral',look_='None',exposure=0.,bounces=3,size=(1080,1920)):
    """shots: {'A':build,...}, cuts: start time of each shot plus the end. build() makes the scene and returns frame(t)"""
    i=list(shots).index(SH);fr=range(math.ceil(cuts[i]*FPS-1e-6),math.ceil(cuts[i+1]*FPS-1e-6));fr=[f for f in fr if f in ONLY] if ONLY else list(fr)[W::NW];fr=[f for f in fr if os.environ.get('PINONLY') or not os.path.exists(f'{OUTD}/f{f:04d}.png')]
    if not fr:return
    r=sc.render;c=sc.cycles;r.engine='CYCLES';c.samples=SP;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.denoising_quality=os.environ.get('DQ','FAST');c.max_bounces=int(os.environ.get('MB',bounces));c.transparent_max_bounces=16;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=False
    c.sample_clamp_indirect=4;c.sample_clamp_direct=0;r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=int(os.environ.get('TH',1));r.resolution_x,r.resolution_y,r.resolution_percentage=*size,SC;r.image_settings.color_mode='RGB';r.image_settings.compression=30
    sc.view_settings.view_transform=view;sc.view_settings.look=look_;sc.view_settings.exposure=exposure;t0=time.time();fn=shots[SH]()
    if sc.world is None:world()
    print('built',round(time.time()-t0,1),flush=True)
    for f in fr:
        a=time.time();PINS.clear();fn(f/FPS);bpy.context.view_layer.update();b=time.time()
        if PINS:
            M=np.array(CAM.matrix_world.inverted());k=_c.lens/18.;P={n:M@np.r_[p,1.] for n,p in PINS.items()};json.dump({n:[round(float(q[0]/-q[2]*k*size[1]/size[0]*.5+.5),4),round(float(.5-q[1]/-q[2]*k*.5),4)] for n,q in P.items() if q[2]<0},open(f'{OUTD}/p{f:04d}.json','w'))
        if os.environ.get('PINONLY'):continue
        tmp=f'{OUTD}/_{SH}{f:04d}.png';r.filepath=tmp;bpy.ops.render.render(write_still=True);os.replace(tmp,f'{OUTD}/f{f:04d}.png');print('F',f,round(b-a,1),round(time.time()-b,1),flush=True)
