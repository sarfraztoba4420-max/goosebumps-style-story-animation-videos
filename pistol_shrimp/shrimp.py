"""Pistol shrimp stills. usage: python3 shrimp.py SHOT OUT SCALE% SAMPLES   (shots: hook cock jet flash stun regrow)
x = forward, z = up, sand at z=0."""
import bpy,sys,math,numpy as np
from mathutils import Matrix,Vector
from skimage.measure import marching_cubes
SHOT,OUT,SCALE,SAMP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','goosebumps','scene.py')).read()
rng=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
a=src.index('# ---------- noise helpers');b=src.index('# ---------- anatomy parameters')
exec(src[a:b])
FOG=(.012,.13,.22);FK={'hook':.045,'cock':.05,'jet':.05,'flash':.05,'stun':.045,'regrow':.045}[SHOT]
_mat=mat
def mat(name,*a,fog=True,**k):
    m=_mat(name,*a,**k)
    if fog:
        nt=m.node_tree;N=nt.nodes;L=nt.links;o=N.get('Material Output');b=N.get('Principled BSDF')
        cd=N.new('ShaderNodeCameraData');mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=-FK
        ex=N.new('ShaderNodeMath');ex.operation='EXPONENT';s=N.new('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[0].default_value=1
        e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOG,1);mx=N.new('ShaderNodeMixShader')
        L.new(cd.outputs['View Distance'],mu.inputs[0]);L.new(mu.outputs[0],ex.inputs[0]);L.new(ex.outputs[0],s.inputs[1])
        L.new(s.outputs[0],mx.inputs[0]);L.new(b.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
    return m
# ---------- SDF tools ----------
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=[(p[i]-c[i]) for i in range(3)];k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)));k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-6
    return k0*(k0-1)/k1
def seg(p,a,b,ra,rb,sy=1.):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/(d@d),0,1)
    return np.sqrt((p[0]-a[0]-t*d[0])**2+((p[1]-a[1]-t*d[1])/sy)**2+(p[2]-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def sdf(name,f,lo,hi,h,m,colf):
    ax=[np.arange(lo[i],hi[i],h) for i in range(3)];P=np.meshgrid(*ax,indexing='ij')
    v,fc,_,_=marching_cubes(f(P).astype(np.float32),0,spacing=(h,)*3);v=v+np.array(lo)
    return mesh(name,v,fc[:,::-1],m,colf(v))
n3=lambda v,s,seed:(fbm(v[:,0]*s+v[:,1]*s*.7,v[:,2]*s+v[:,1]*s*.5,seed))
CREAM=np.array([.80,.46,.19]);RUST=np.array([.42,.045,.012]);DARK=np.array([.17,.03,.02]);PALE=np.array([.88,.64,.38])
SHELL=lambda:mat('shell'+str(rng.integers(1e9)),rough=.28,sss=0,coat=.7,bump=.12,bscale=22,attr='Col')
# ---------- claw (local frame: x forward, hinge near x=1.45) ----------
HG=(1.45,0,.24)
def claw_fixed(p):
    d=ell(p,(.80,0,.0),(1.12,.43,.55));d=smin(d,seg(p,(-.35,0,0),(.2,0,0),.17,.34),.2)
    d=smin(d,seg(p,(1.35,0,-.18),(2.4,0,-.16),.33,.11,1.1),.18);d=smin(d,ell(p,(1.93,0,-.17),(.44,.31,.27)),.12)
    d=smin(d,seg(p,(2.35,0,-.17),(2.72,0,.04),.12,.035),.08)
    d=smax(d,-seg(p,(1.95,0,.2),(1.95,0,-.15),.17,.15),.03)           # socket
    d=smax(d,-seg(p,(1.95,0,.09),(2.6,0,.12),.085,.10),.04)             # groove that aims the jet
    d=smax(d,-ell(p,(1.5,0,.42),(.30,.24,.22)),.05)                    # room for the hinge
    return d
def claw_finger(p):
    d=seg(p,(1.45,0,.24),(1.95,0,.42),.20,.21,1.05);d=smin(d,seg(p,(1.95,0,.42),(2.5,0,.36),.21,.12),.1)
    d=smin(d,seg(p,(2.5,0,.36),(2.80,0,.10),.12,.03),.08)
    return smin(d,seg(p,(1.95,0,.33),(1.95,0,-.03),.17,.10),.07)       # plunger
def clawcol(v):
    t=n3(v,2.6,11);C=mix(np.broadcast_to(RUST,v.shape),CREAM,sm(.40,.56,t));C=mix(C,DARK,sm(.62,.7,n3(v,5,12))*.6)
    C=mix(C,PALE,sm(2.25,2.7,v[:,0])*.8);return mix(C,PALE,sm(.25,.55,-v[:,2])*.5)
def glowmat(n,s): return mat(n,(1,.42,.01),.3,emit=(1,.36,.0),es=s*.75)
def claw(M,open_,s=1.,h=.022,glow=False,name='claw',g=0):
    f=sdf(name,claw_fixed,(-.6,-.6,-.75),(2.95,.6,.75),h,SHELL(),clawcol)
    def dc(v):
        C=clawcol(v);k=sm(.24,.14,v[:,2])*sm(.24,.17,np.abs(v[:,0]-1.95));return mix(C,[1,.62,.05],k) if glow else mix(C,PALE,k)
    d=sdf(name+'_f',claw_finger,(1.1,-.35,-.35),(2.95,.35,.8),h*.8,SHELL(),dc)
    if glow:
        # emissive plug and socket lining
        q=lambda p:np.maximum(claw_finger(p)-.006,np.maximum(p[2]-.17,np.abs(p[0]-1.95)-.2));e=sdf('plug',q,(1.7,-.25,-.3),(2.2,.25,.25),.014,glowmat('g1',1.5),lambda v:np.ones((len(v),3)))
        w=lambda p:np.maximum(seg(p,(1.95,0,.2),(1.95,0,-.135),.172,.152),np.maximum(-seg(p,(1.95,0,.3),(1.95,0,-.13),.150,.130),p[2]-.03))
        k=sdf('sock',w,(1.7,-.25,-.4),(2.2,.25,.15),.012,glowmat('g2',1.5),lambda v:np.ones((len(v),3)));k.matrix_world=M
    open_=open_ if open_ else -.13
    H=Matrix.Translation(HG)@Matrix.Rotation(-open_,4,'Y')@Matrix.Translation([-q for q in HG])
    f.matrix_world=M;d.matrix_world=M@H
    if glow:e.matrix_world=M@H
    return f,d
# ---------- body ----------
SEG=[(-.95,1.02,.50),(-1.45,1.05,.50),(-1.95,1.00,.47),(-2.42,.88,.42),(-2.82,.70,.36),(-3.18,.50,.29)]
def body(p):
    d=ell(p,(.15,0,1.0),(1.25,.52,.56));d=smin(d,ell(p,(1.15,0,1.05),(.55,.33,.32)),.25);d=smin(d,seg(p,(1.45,0,1.2),(1.85,0,1.2),.09,.02),.1)
    for x,z,r in SEG: d=np.minimum(d,ell(p,(x,0,z),(.42,r*.92,r)))
    return d
def bodycol(v):
    x=v[:,0]+.12*(n3(v,3,5)-.5);C=np.broadcast_to(CREAM,v.shape).copy()
    band=sum(np.exp(-((x-s[0]-.08)/.13)**2) for s in SEG)+np.exp(-((x-.75)/.13)**2)+np.exp(-((x-.1)/.17)**2)+np.exp(-((x+.5)/.12)**2)
    C=mix(C,RUST,np.clip(band,0,1)*.95);C=mix(C,DARK,sm(.55,.7,n3(v,6,8))*.35)
    return mix(C,PALE,sm(.85,.45,v[:,2])*sm(-2.6,-1.6,v[:,0])*.8)
def leg(pts,r0,r1,m): 
    P=np.array(pts,float);t=np.linspace(0,len(P)-1,28);Q=np.stack([np.interp(t,range(len(P)),P[:,i]) for i in range(3)],1)
    for _ in range(2):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    R=np.interp(t,[0,len(P)-1],[r0,r1])*(1+.18*np.exp(-((t-np.round(t))/.10)**2)*(t>.5));return Q,R
def shrimp(big=True,openA=0.,side=-1,stump=False,glow=False,bigM=None):
    sdf('body',body,(-3.7,-.7,.1),(2.0,.7,1.75),.026,SHELL(),bodycol)
    fan=lambda p:np.minimum.reduce([ell(p,(-3.62,0,.33),(.42,.14,.07))]+[ell(p,(-3.66,s*o,.28),(.44,.15,.055)) for s in(-1,1) for o in(.20,.42)])
    sdf('fan',fan,(-4.2,-.65,.1),(-3.1,.65,.5),.02,SHELL(),lambda v:mix(np.broadcast_to(CREAM,v.shape),RUST,sm(-3.75,-3.95,v[:,0])))
    L=mat('leg',(.72,.30,.12),.3,coat=.6);Ps=[];Rs=[]
    for s in(-1,1):
        for i,x in enumerate((.65,.3,-.05,-.4)):
            r=leg([(x,s*.32,.68),(x+.25-.2*i,s*.85,.95),(x+.35-.28*i,s*1.2,.45),(x+.45-.34*i,s*1.35,.02)],.075,.022,L);Ps.append(r[0]);Rs.append(r[1])
    tubes('legs',Ps,Rs,L,10)
    pl=lambda p:np.minimum.reduce([ell(p,(x-.05,s*.2,.42),(.10,.07,.24)) for x in(-1.0,-1.45,-1.9,-2.35) for s in(-1,1)])
    sdf('pleo',pl,(-2.6,-.35,.1),(-.8,.35,.75),.02,SHELL(),lambda v:np.broadcast_to(PALE,v.shape))
    AN=mat('ant',(.62,.08,.05),.35,coat=.4);t=np.linspace(0,1,40);A=[];R=[]
    for s in(-1,1):
        A.append(np.stack([1.55+2.0*t-.9*t**2,s*(.2+1.5*t**1.3),1.05+1.6*t-.5*t**2],1));R.append(.03*(1-t)+.006)
        for q in(0,1):A.append(np.stack([1.6+(1.1-.2*q)*t,s*(.12+.4*t+.12*q*t),1.12+(.5+.3*q)*t],1));R.append(.024*(1-t)+.006)
    tubes('ant',A,R,AN,8)
    ey=mat('eye',(.004,.004,.006),.05,coat=1)
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.105,segments=32,ring_count=20,location=(1.47,s*.21,1.24));o=bpy.context.object;o.data.materials.append(ey);bpy.ops.object.shade_smooth()
    M=bigM or Matrix.Translation((1.75,side*.72,.82))@Matrix.Rotation(-.08,4,'Y')@Matrix.Rotation(side*-.05,4,'Z')
    w=np.array(M@Vector((-.35,0,0)));AR=mat('arm',(.62,.22,.08),.3,coat=.6)
    if stump:
        q=leg([(.95,side*.3,.8),(1.15,side*.6,.72),(1.45,side*.75,.85)],.13,.12,AR);tubes('arm',[q[0]],[q[1]],AR,14)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=q[0][-1]);bpy.context.object.data.materials.append(mat('st',(.75,.12,.09),.3,emit=(1,.05,.03),es=.6))
    else:
        q=leg([(.9,side*.3,.8),(1.1,side*.62,.62),tuple(w)],.14,.17,AR);tubes('arm',[q[0]],[q[1]],AR,14);claw(M,openA,glow=glow)
    return M
def small_claw(side,s=.42,open_=.35,glow=0):
    M=Matrix.Translation((1.85,side*.62,.72))@Matrix.Rotation(side*.12,4,'Z')@Matrix.Scale(s,4)
    AR=mat('arm2',(.62,.22,.08),.3,coat=.6);w=M@Vector((-.35,0,0));q=leg([(.9,side*.3,.8),(1.2,side*.6,.55),tuple(w)],.09,.075,AR);tubes('arm2',[q[0]],[q[1]],AR,12)
    claw(M,open_,name='sc',h=.03);return M
# ---------- water things ----------
def emis(n,c,s,alpha=1.,edge=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=s;t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');o=N.new('ShaderNodeOutputMaterial')
    x.inputs[0].default_value=alpha
    if edge:
        w=N.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.35;p=N.new('ShaderNodeMath');p.operation='MULTIPLY';p.inputs[1].default_value=alpha;L.new(w.outputs['Facing'],p.inputs[0]);L.new(p.outputs[0],x.inputs[0])
    L.new(t.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
def bubmat():
    m=bpy.data.materials.new('bub');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
    g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;g.inputs[0].default_value=(.9,.97,1,1);t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.86,.95,1,1)
    w=N.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.55;x=N.new('ShaderNodeMixShader');o=N.new('ShaderNodeOutputMaterial')
    L.new(w.outputs['Facing'],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
def ball(c,r,m,lump=0,seed=0,sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=c);o=bpy.context.object;v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    k=1+lump*(n3(v+5,1.6,seed)-.47);o.data.vertices.foreach_set('co',(v*k[:,None]*np.asarray(r)).ravel());o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def bubbles(c,spread,n,r,m):
    for _ in range(n): ball(np.asarray(c)+rng.normal(size=3)*spread,r*rng.uniform(.3,1),m,sub=3)
def jet(a,b,r0,r1):
    a=np.array(a);b=np.array(b);P=[];R=[]
    for k in range(46):
        th=k*2.4;q=math.sqrt((k+.5)/46);t=np.linspace(rng.uniform(0,.25),rng.uniform(.6,1),30);w=(r0+(r1-r0)*t)*q
        P.append(a+(b-a)*t[:,None]+np.stack([0*t,w*np.cos(th+2.5*t),w*np.sin(th+2.5*t)],1));R.append(.011*np.sin(np.pi*np.linspace(.03,.97,30))+.002)
    tubes('jet',P,R,emis('jet',(.62,.92,1),1.3,.55),6)
# ---------- environment ----------
def seabed():
    X,Y=np.meshgrid(np.linspace(-26,26,520),np.linspace(-9,40,520),indexing='ij');Z=.10*np.sin(X*1.7+2*fbm(X*.4,Y*.4,2)*3+Y*.5)*.6+.5*(fbm(X*.35,Y*.35,4)-.5)+.03*fbm(X*4,Y*4,6)
    Z*=np.clip((np.hypot(X-.5,Y)-1.5)/4,.12,1);Z+=1.6*sm(8,30,Y)*fbm(X*.2,Y*.2,9)
    C=mix(np.broadcast_to(np.array([.30,.22,.13]),X.shape+(3,)),[.46,.36,.22],fbm(X*3,Y*3,8))
    mesh('sand',np.stack([X,Y,Z],-1).reshape(-1,3),gridfaces(520,520),mat('sand',rough=.9,bump=.5,bscale=30,attr='Col'),C.reshape(-1,3))
    cols=[(.45,.10,.16),(.60,.27,.08),(.22,.17,.30),(.16,.27,.18),(.55,.36,.22)]
    for i in range(34):
        x,y=rng.uniform(-13,13),rng.uniform(3.5,17);r=rng.uniform(.5,1.7);ball((x,y,r*.3),(r,r*.9,r*rng.uniform(.6,1.2)),mat('rk%d'%i,cols[i%5],.7,bump=.8,bscale=6),1.0,i,5)
    P=[];R=[]
    for i in range(16):
        x,y=rng.uniform(-11,11),rng.uniform(4,11)
        for k in range(9):
            t=np.linspace(0,1,16);az=rng.uniform(0,6.28);l=rng.uniform(1.2,2.6);P.append(np.stack([x+np.cos(az)*t*l*.45,y+np.sin(az)*t*l*.45,l*t**.8],1));R.append(.10*(1-.6*t))
    tubes('coral',P,R,mat('coral',(.75,.20,.16),.6,bump=.6,bscale=14),8)
    for _ in range(60):
        x,y=rng.uniform(-6,6),rng.uniform(-3,5)
        if abs(y)>1.7:ball((x,y,.03),rng.uniform(.04,.13),PEB[rng.integers(3)],.6,int(rng.integers(99)),3)
    mo=emis('mote',(.6,.85,.95),.6,.5)
    for _ in range(70): ball((rng.uniform(-6,7),rng.uniform(-3,8),rng.uniform(.3,5)),rng.uniform(.008,.022),mo,sub=2)
PEB=[mat('p%d'%i,c,.6) for i,c in enumerate([(.5,.42,.33),(.25,.2,.18),(.7,.6,.5)])]
def light(t,loc,tgt,e,size,col=(1,1,1),caustic=False):
    l=bpy.data.lights.new('l',t);l.energy=e;l.color=col
    if t=='AREA':l.size=size
    if t=='SPOT':
        l.spot_size=size;l.spot_blend=.6;l.shadow_soft_size=.15;l.use_nodes=True;N=l.node_tree.nodes;L=l.node_tree.links;em=N.get('Emission')
        g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeTexVoronoi');v.feature='SMOOTH_F1';v.inputs['Scale'].default_value=13;tc=N.new('ShaderNodeTexCoord');r=N.new('ShaderNodeMath');r.operation='POWER';r.inputs[1].default_value=3;q=N.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=16;q.inputs[2].default_value=.35
        L.new(tc.outputs['Normal'],v.inputs['Vector']);L.new(v.outputs['Distance'],r.inputs[0]);L.new(r.outputs[0],q.inputs[0]);L.new(q.outputs[0],em.inputs['Strength'])
    o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
def cam(loc,tgt,lens,f=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o
    if f is not None:c.dof.use_dof=True;c.dof.focus_distance=(Vector(f)-Vector(loc)).length;c.dof.aperture_fstop=1.1
def crab(c,flip,yaw):
    M=Matrix.Translation(c)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(flip,4,'X');B=mat('crab',(.10,.30,.33),.3,coat=.7,bump=.3,bscale=14);BL=mat('crabl',(.75,.62,.42),.35,coat=.5)
    obs=[ball((0,0,0),(.62,.46,.26),B,.12,3),ball((0,0,-.05),(.55,.40,.23),BL)]
    P=[];R=[]
    for s in(-1,1):
        for i in range(4):
            y=.25-.17*i;q=leg([(s*.45,y,-.02),(s*.95,y*1.7,.28),(s*1.25,y*2.2,-.05),(s*1.35,y*2.4,-.38)],.07,.018,B);P.append(q[0]);R.append(q[1])
        q=leg([(s*.4,.3,0),(s*.8,.62,.05),(s*.55,.95,.05)],.08,.09,B);P.append(q[0]);R.append(q[1]);obs.append(ball((s*.45,1.08,.05),(.15,.24,.12),B))
        obs.append(ball((s*.2,.46,.2),.075,mat('ce',(.005,.005,.005),.05,coat=1)))
    obs.append(tubes('cl',P,R,B,10))
    for o in obs:o.matrix_world=M@o.matrix_world
def shock(c,rs):
    for k,r in enumerate(rs):
        m=emis('sh%d'%k,(.75,.95,1) if k else (1,.8,.4),1.5,.75-.17*k,True);nt=m.node_tree
        w=[n for n in nt.nodes if n.type=='LAYER_WEIGHT'][0];w.inputs[0].default_value=.5
        p=[n for n in nt.nodes if n.type=='MATH'][0];q=nt.nodes.new('ShaderNodeMath');q.operation='POWER';q.inputs[1].default_value=5
        nt.links.new(w.outputs['Facing'],q.inputs[0]);nt.links.new(q.outputs[0],p.inputs[0])
        o=ball(c,r,m,.05,k,5);o.visible_shadow=False
# ---------- world + shots ----------
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;bg=N.get('Background')
g=N.new('ShaderNodeTexGradient');tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(sp.outputs['Z'],cr.inputs[0]);L.new(cr.outputs[0],bg.inputs[0])
cr.color_ramp.elements[0].color=(*FOG,1);cr.color_ramp.elements[0].position=.02;cr.color_ramp.elements[1].color=(.10,.50,.62,1);cr.color_ramp.elements[1].position=.75;bg.inputs[1].default_value=1.0
BUB=bubmat()
seabed()
light('SPOT',(1,-4,13),(1,0,0),7500,math.radians(75),(1,.96,.85))
light('AREA',(4,-7,5),(1,0,1),190,3,(1,.93,.85));light('AREA',(-4,5,4),(0,0,1),420,3,(.35,.8,1))
AIM=lambda M,x=2.75,z=.08:np.array(M@Vector((x,0,z)))
if SHOT=='hook':
    M=shrimp();small_claw(1);tip=AIM(M);c=tip+[1.35,0,.13]
    jet(tip-[.2,0,0],c+[.1,0,0],.05,.26);ball(c,(.46,.40,.40),BUB,.4,2);ball(c,.13,emis('hot',(1,.72,.28),26));bubbles(tip+[.8,0,.1],.15,40,.05,BUB)
    light('POINT',c+[0,-.1,.1],(0,0,0),110,0,(1,.62,.25));cam((10.6,-6.4,3.2),(3.75,-.45,.95),42,(4,-.7,1))
elif SHOT=='cock':
    M=shrimp(openA=1.3,glow=True);small_claw(1);t=M@Vector((1.8,0,.3));cam((6.9,-4.6,3.3),tuple(t+Vector((0,0,.05))),46,t)
elif SHOT=='jet':
    M=shrimp();small_claw(1);tip=AIM(M);jet(tip-[.25,0,0],tip+[1.5,0,.12],.06,.32);ball(tip+[1.0,0,.1],(.62,.42,.42),BUB,.5,6);bubbles(tip+[.7,0,.05],.24,80,.05,BUB);cam((8.6,-5.2,2.3),tuple(tip+[-.2,0,.0]),46,tip)
elif SHOT=='flash':
    M=shrimp();small_claw(1);tip=AIM(M);c=tip+[1.25,0,.12];ball(c,.40,BUB,.75,4);bpy.context.object.visible_shadow=False;ball(c,.11,emis('hot',(1,.8,.45),60))
    bubbles(c,.42,90,.035,BUB);light('POINT',c+[0,-.45,.2],(0,0,0),120,0,(1,.7,.4));cam((8.6,-4.6,2.0),tuple(c+[-.45,0,0]),50,c)
elif SHOT=='stun':
    M=shrimp();small_claw(1);tip=AIM(M);c=tip+[.75,0,.12];shock(c,[.5,.85,1.25]);bubbles(c,.3,70,.05,BUB);light('POINT',c,(0,0,0),70,0,(1,.7,.35))
    crab((tip[0]+2.35,-.75,1.35),2.45,.55);bubbles(tip+[2.0,0,.4],.35,30,.045,BUB);cam((11.6,-6.4,3.0),(5.3,-.55,1.1),38,(5.8,-.7,1.2))
elif SHOT=='regrow':
    shrimp(stump=True,side=-1)
    M=Matrix.Translation((1.75,.78,.95))@Matrix.Rotation(-.12,4,'Y');AR=mat('arm3',(.62,.22,.08),.3,coat=.6);q=leg([(.9,.3,.8),(1.1,.62,.65),tuple(M@Vector((-.35,0,0)))],.14,.17,AR);tubes('arm3',[q[0]],[q[1]],AR,14);claw(M,.9,glow=True)
    cam((10.4,-5.0,4.1),(2.35,.25,1.05),42,(3,.4,1.1))
r=sc.render;r.engine='CYCLES';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=24;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
r.resolution_x,r.resolution_y=1080,1920;r.resolution_percentage=SCALE;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-.05;r.filepath=OUT;r.threads_mode='FIXED';r.threads=2
bpy.ops.render.render(write_still=True)
