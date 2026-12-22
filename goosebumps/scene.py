"""Goosebumps scene. usage: python3 scene.py SHOT OUT SCALE% SAMPLES
Units: 1 = ~1 mm. x = direction hairs lean, y = depth, z = up. Cut face at y=0."""
import bpy, sys, math, numpy as np
from mathutils import Vector, noise as mn
SHOT,OUT,SCALE,SAMP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
rng=np.random.default_rng(7)
CFG={ # contraction t, highlight
 'macro':dict(t=.12), 'muscle':dict(t=0.,hl='muscle'), 'pull':dict(t=1.,arrow=True),
 'field':dict(t=1.), 'fur':dict(t=1.)}[SHOT]
T=CFG['t']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---------- noise helpers (vectorised value noise) ----------
def vnoise(x,y,seed=0):
    r=np.random.default_rng(seed).random((256,256))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    g=lambda a,b:r[a%256,b%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,seed=0,o=4):
    return sum(vnoise(x*2**i,y*2**i,seed+i)/2**(i+1) for i in range(o))
def worley(x,y,seed=0):
    r=np.random.default_rng(seed).random((64,64,2))
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int)
    d1=np.full(x.shape,9.);d2=d1.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            p=r[(xi+a)%64,(yi+b)%64]
            d=np.hypot(xi+a+p[...,0]-x,yi+b+p[...,1]-y)
            d2=np.where(d<d1,d1,np.minimum(d2,d));d1=np.minimum(d,d1)
    return d1,d2
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,f:a*(1-f[...,None])+np.asarray(b)*f[...,None]

# ---------- materials ----------
def mat(name,col=None,rough=.35,sss=.0,coat=.0,emit=None,es=0,bump=0,bscale=40,attr=None,rad=(1,.35,.2)):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    b=n.get('Principled BSDF')
    if attr:
        a=n.new('ShaderNodeVertexColor');a.layer_name=attr;l.new(a.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Subsurface Weight'].default_value=sss
    b.inputs['Subsurface Radius'].default_value=rad
    b.inputs['Subsurface Scale'].default_value=.12
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    if emit: b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    if bump:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bscale;t.inputs['Detail'].default_value=5
        g=n.new('ShaderNodeNewGeometry');l.new(g.outputs['Position'],t.inputs['Vector'])
        k=n.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.03
        l.new(t.outputs[0],k.inputs['Height']);l.new(k.outputs[0],b.inputs['Normal'])
    return m
def mesh(name,v,f,m,col=None):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist());me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
        a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(m);return o
def gridfaces(nu,nv):
    i=np.arange(nu*nv).reshape(nu,nv)
    return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
def tubes(name,paths,radii,m,sides=10):
    V=[];F=[];o=0
    for P,R in zip(paths,radii):
        P=np.asarray(P,float);n=len(P);R=np.broadcast_to(R,(n,))
        tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9
        ref=np.array([0,1,0.]) if abs(tg[0][1])<.9 else np.array([1.,0,0])
        a=np.cross(tg,ref);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(tg,a)
        th=np.linspace(0,2*np.pi,sides,endpoint=False)
        v=P[:,None]+R[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None])
        V.append(v.reshape(-1,3));i=o+np.arange(n*sides).reshape(n,sides);j=np.roll(i,-1,1)
        F.append(np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4));o+=n*sides
    return mesh(name,np.concatenate(V),np.concatenate(F),m)

# ---------- anatomy parameters ----------
A0,A1=math.radians(42),math.radians(13)
ang=A0+(A1-A0)*T
BUMP=.40*T; FL=2.65; BULGE=1.7
def bump_h(dx,dy,t=T):           # raised cone at the hair, dimple where the muscle inserts
    r2=dx*dx+dy*dy
    return .40*t*np.exp(-(r2/(2*.40**2))**.85)-.10*t*np.exp(-((dx-1.45)**2+dy*dy)/(2*.3**2))
exit_=np.array([0,0,BUMP])
down=np.array([-math.sin(ang),0,-math.cos(ang)]); perp=np.array([math.cos(ang),0,-math.sin(ang)])
fol=lambda d:exit_+down*d
def frad(d):                      # follicle radius along depth, wider at bulge and bulb
    return .125+.03*np.exp(-((d-BULGE)/.18)**2)+.15*np.exp(-((d-2.42)/.24)**2)+.05*np.exp(-(d/.15)**2)

def hair_path(base,t,L=4.6,below=0,n=26,jit=0.,az=0.):
    a=A0+(A1-A0)*t+jit; s=np.linspace(0,1,n)
    th=a+s**1.3*(math.radians(34)*(1-t)+math.radians(9))
    d=np.stack([np.sin(th)*math.cos(az),np.sin(th)*math.sin(az),np.cos(th)],1)*L/(n-1)
    P=np.asarray(base)+np.r_[np.zeros((1,3)),np.cumsum(d[:-1],0)]
    if below:
        dn=np.linspace(below,0,14,endpoint=False)
        P=np.r_[np.asarray(base)+down*dn[:,None],P]
    return P

HAIR=mat('hair',(.045,.018,.008),.25,coat=.6)
# ---------- skin surface ----------
def surface(x0,x1,y0,y1,nx,ny,hairs,curve=0.):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij')
    Z=np.zeros_like(X)
    for hx,hy,t in hairs: 
        Z+=bump_h(X-hx,Y-hy,t)
        Z-=.05*np.exp(-((X-hx)**2+(Y-hy)**2)/(2*.07**2))        # follicle mouth
    # fine criss-cross skin lines
    d1,d2=worley(X*3.4+.9*fbm(X*2,Y*2,3),Y*3.4+.9*fbm(X*2,Y*2,9),5); lines=np.exp(-((d2-d1)/.16)**2)
    d1b,d2b=worley(X*6,Y*6,15); lines2=np.exp(-((d2b-d1b)/.12)**2)
    edge=sm(0,.06,Y-y0) if y0==0 else 1
    Z=Z-(.007*lines+.005*lines2)*edge+.05*(fbm(X*.6,Y*.6,21)-.5)*edge
    C=np.broadcast_to(np.array([.72,.36,.235]),X.shape+(3,))
    C=mix(C,[.80,.47,.33],fbm(X*.8,Y*.8,31)*.9); C=mix(C,[.62,.26,.17],lines*.13)
    for hx,hy,t in hairs: C=mix(C,[.66,.22,.15],.45*np.exp(-((X-hx)**2+(Y-hy)**2)/(2*.12**2)))
    Zc=Z-curve*(Y-(y0+y1)/2)**2
    return mesh('skin',np.stack([X,Y,Zc],-1).reshape(-1,3),gridfaces(nx,ny),
        mat('skin',rough=.45,sss=.3,coat=.15,bump=.22,bscale=16,attr='Col'),C.reshape(-1,3)),(lambda x,y:0)

def poisson(x0,x1,y0,y1,d,keep=()):
    pts=list(keep)
    for _ in range(int(60*(x1-x0)*(y1-y0)/d/d)):
        p=(rng.uniform(x0,x1),rng.uniform(y0,y1))
        if all((p[0]-q[0])**2+(p[1]-q[1])**2>d*d for q in pts): pts.append(p)
    return pts

def cutface():
    nx,nz=1300,900; x=np.linspace(-6,6,nx); s=np.linspace(0,1,nz)**1.25
    X=np.repeat(x[:,None],nz,1); top=bump_h(x,0*x)+.0-.05*np.exp(-x**2/(2*.07**2)); D=s[None]*5.2
    Z=top[:,None]*np.exp(-D/1.6)+0-D if False else top[:,None]*np.exp(-D/1.3)-D
    dep=D
    # layers
    rete=.13+.05*np.sin(X*17+3*fbm(X*2,X*0,2))*.8+.03*vnoise(X*9,X*0,4)
    fatline=2.75+.28*(fbm(X*.9,X*0,6)-.5)*2
    wx=dep+.22*np.sin(X*2.1+4*fbm(X*.7,dep*.9,8))+.25*fbm(X*1.1,dep*1.3,9); fib=(1-np.abs(2*fbm(X*1.3,wx*11,12,3)/.875-1))**5; fib=fib*sm(.25,.6,dep)+.25*(1-sm(.25,.6,dep))
    C=mix(np.broadcast_to(np.array([.74,.33,.27]),X.shape+(3,)),[.86,.52,.42],fbm(X*1.5,dep*5,41))
    C=mix(C,[.90,.62,.52],fib*.6)
    H=.045*fib+.02*(fbm(X*6,dep*14,44)-.5)
    # subcutaneous fat lobules
    f1,f2=worley(X*2.1,dep*2.5,51); g1,g2=worley(X*7,dep*7,53)
    fat=mix(np.broadcast_to(np.array([.90,.58,.16]),X.shape+(3,)),[.98,.76,.33],np.clip(1-g1*1.1,0,1))
    sept=np.exp(-((f2-f1)/.10)**2); fat=mix(fat,[.93,.66,.42],sept*.6)
    fm=sm(-.05,.05,dep-fatline); C=C*(1-fm[...,None])+fat*fm[...,None]
    H=H*(1-fm)+fm*(.26*np.clip(1-f1**2*1.3,0,1)+.07*np.sqrt(np.clip(1-(g1*1.15)**2,0,1)))
    # epidermis (dips between dermal papillae) + corneum
    em=1-sm(-.012,.012,dep-rete); C=mix(C,[.60,.20,.20],em); C=mix(C,[.42,.11,.13],em*np.exp(-((dep-rete)/.03)**2)*.7)
    cm=1-sm(.02,.035,dep); C=mix(C,[.88,.60,.44],cm); H=H*sm(0,.12,dep)
    # follicle channel in the moving frame
    px,pz=X-exit_[0],Z-exit_[2]; d=px*down[0]+pz*down[2]; r=np.abs(px*perp[0]+pz*perp[2])
    R=frad(d); cap=np.clip((FL-d)/.2,0,1); R=R*np.sqrt(np.clip(1-(1-cap)**2,0,1))
    ins=(d>-.05)&(d<FL); q=np.where(ins,r/np.maximum(R,1e-3),9)
    def band(a,b,c): 
        global_=(sm(a-.05,a+.02,q)*(1-sm(b-.02,b+.05,q))); return mix(C,c,global_)
    C=band(1.0,1.22,[.93,.70,.62])      # connective tissue sheath
    C=band(.66,1.0,[.56,.17,.24])       # outer root sheath (continuous with epidermis)
    C=band(.42,.66,[.86,.55,.50])       # inner root sheath
    C=band(-.2,.42,[.30,.08,.09])
    hole=np.where(q<1,R*np.sqrt(np.clip(1-q*q,0,1)),0); H=H*sm(.95,1.3,q)-hole*.9
    # above skin line of the mouth: keep flush at very top
    V=np.stack([X,-H,Z],-1)
    # shift into the block's top edge
    return mesh('cut',V.reshape(-1,3),gridfaces(nx,nz)[:,::-1],mat('cut',rough=.4,sss=.2,coat=.35,bump=.2,bscale=30,attr='Col'),C.reshape(-1,3))

def blob(name,cents,rads,m,vox=.016):
    import bmesh
    obs=[]
    for c,r in zip(cents,rads):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
        for v in bm.verts: v.co=Vector((v.co.x*r+c[0],v.co.y*r+c[1],v.co.z*r+c[2]))
        me=bpy.data.meshes.new('b');bm.to_mesh(me);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);me.materials.append(m);obs.append(o)
    for o in [q for q in bpy.context.view_layer.objects if q]:o.select_set(False)
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=name
    k=o.modifiers.new('r','REMESH');k.mode='VOXEL';k.voxel_size=vox;k.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=4
    return o

GLOW=(1,.62,.02)
def arrow(tip,dirv,L=1.1,w=.17,y=-.75):
    d=np.array([dirv[0],0,dirv[1]]);d=d/np.linalg.norm(d);p=np.array([-d[2],0,d[0]]);tip=np.array([tip[0],y,tip[1]])
    b=tip-d*L;n=tip-d*L*.42
    v=[b-p*w,b+p*w,n+p*w,n+p*w*2.3,tip,n-p*w*2.3,n-p*w]
    m=bpy.data.materials.new('arr');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.9,.32,1);e.inputs[1].default_value=1
    u=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],u.inputs[0])
    o=mesh('arrow',v,[[0,1,2,6]],m);o.data.clear_geometry();o.data.from_pydata([tuple(q) for q in v],[],[(0,1,2,6),(6,2,3),(6,3,4),(6,4,5)]);o.data.update()
    o.visible_shadow=False;return o

def unit():
    """hair, gland, muscle, bulb, papilla, nerve, vessels on the cut face"""
    hp=hair_path(exit_,T,below=2.2); n=len(hp)
    rad=np.r_[np.full(14,.055),np.linspace(.055,.012,n-14)]
    tubes('hair',[hp],[rad],HAIR,16)
    # hair matrix + dermal papilla
    bulb=[fol(d) for d in(2.25,2.38,2.48)]
    blob('matrix',[b+np.array([0,-.0,0]) for b in bulb],[.12,.17,.19],mat('mx',(.33,.10,.12),.35,.2,.4))
    blob('papilla',[fol(2.52)+[0,-.13,0],fol(2.42)+[0,-.14,0],fol(2.62)+[0,-.08,0]],[.085,.06,.075],mat('pap',(.95,.45,.42),.3,.3,.5))
    # sebaceous gland: lobules between follicle and muscle, duct into upper follicle
    g=fol(.80)+perp*.36; c=[];r=[]
    c.append(g+np.array([0,-.09,0]));r.append(.14)
    for k in range(9):
        a=k*2.4; c.append(g+down*(.17*math.cos(a))+perp*(.15*math.sin(a))+np.array([0,-.05-.03*(k%3),0]));r.append(.105+.02*(k%2))
    for q in np.linspace(0,1,7): c.append(fol(.52+.13*q)+perp*(.1+.16*q)+np.array([0,-.02,0]));r.append(.05+.03*q)
    blob('gland',c,r,mat('seb',(.96,.70,.27),.3,.3,.6,bump=.15,bscale=30))
    # arrector pili: bulge -> papillary dermis
    a=fol(BULGE)+perp*.13; b=np.array([1.62-.16*T,0,-.24-.13*T])
    ax=b-a;L=np.linalg.norm(ax);ax/=L;up=np.array([-ax[2],0,ax[0]]);s=np.linspace(0,1,40);P=[];R=[]
    # sag below the gland, taut when contracted
    sag=-.10*(1-.6*T)*np.sin(np.pi*s)
    W=(.105+.045*T)
    for k in range(19):
        rr=math.sqrt((k+.5)/19);th=k*2.39996
        env=W*(.55+.45*np.sin(np.pi*s)**.7)*rr*(1+.9*np.clip(s-.86,0,1)*7*.5)
        wob=.012*np.sin(s*9+k)
        P.append(a+ax*(s*L)[:,None]+up*(sag+env*math.cos(th)+wob)[:,None]+np.array([0,1,0])*(env*math.sin(th)*.9-.07+.17*(sm(.80,1,s)+sm(.12,0,s)*.6))[:,None])
        R.append((.034+.013*T)*(.35+.65*np.sin(np.pi*np.clip(s,.02,.98))**.5))
    hl=CFG.get('hl')=='muscle'
    tubes('muscle',P,R,mat('mus',(.95,.55,.03) if hl else (.62,.09,.07),.3,.15,.6,emit=GLOW if hl else None,es=.9 if hl else 0),10)
    # sympathetic nerve twig to the muscle (thin, runs up from deep dermis)
    m0=a+ax*L*.55; q=np.linspace(0,1,40)[:,None]; st=np.array([3.1,-.04,-2.6])
    nv=(1-q)**3*st+3*(1-q)**2*q*(st+[-.3,0,1.2])+3*(1-q)*q*q*(m0+[.9,-.02,-.7])+q**3*(m0+[0,-.1,-.08])
    paths=[nv];rr=[np.linspace(.042,.022,40)]
    for e in(-.35,.28):
        k=nv[30];tg=m0+ax*e+np.array([0,-.12,-.07]);paths.append((1-q)**2*k+2*(1-q)*q*(k+(tg-k)*.5+[0,-.03,-.08])+q*q*tg);rr.append(np.linspace(.022,.012,40))
    tubes('nerve',paths,rr,mat('nv',(.93,.85,.50),.35,.1,.4))
    # vessels: deep plexus with a loop to the papilla
    xs=np.linspace(-6,6,160);f=lambda o,p:np.stack([xs,0*xs-.045,-2.45+o+.09*np.sin(xs*1.3+p)],1)
    e=fol(2.62)
    def twig(o,dx):
        s0=np.array([e[0]-.75+dx,-.045,-2.45+o+.09*np.sin((e[0]-.75+dx)*1.3+(0 if o>0 else .3))]);return (1-q)**2*s0+2*(1-q)*q*(e+[-.25+dx,-.05,-.28])+q*q*(e+[dx*.3,-.1,0])
    tubes('art',[f(.07,0),twig(.07,0)],[np.full(160,.045),np.linspace(.03,.014,40)],mat('ar',(.62,.015,.015),.25,.1,.6))
    tubes('vein',[f(-.07,.3),twig(-.07,.12)],[np.full(160,.055),np.linspace(.03,.014,40)],mat('ve',(.05,.09,.36),.25,.1,.6))

# ---------- build shots ----------
def cam(loc,tgt,lens,fstop=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36
    if fstop:c.dof.use_dof=True;c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length;c.dof.aperture_fstop=fstop
    sc.camera=o
def light(loc,tgt,e,size,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()

def zsurf(h,x,y): return sum(float(bump_h(x-a,y-b,t)) for a,b,t in h if (x-a)**2+(y-b)**2<9)
if SHOT in('muscle','pull'):
    pts=[p for p in poisson(-6,6,1.3,9,1.75)]
    hs=[(0,0,T)]+[(x,y,T) for x,y in pts]
    surface(-6,6,0,9,900,680,hs); cutface(); unit()
    tubes('hairs',[hair_path((x,y,zsurf(hs,x,y)-.03),T,L=rng.uniform(3,4.6),jit=rng.normal(0,.07),az=rng.normal(0,.15)) for x,y in pts],[np.linspace(.045,.01,26)]*len(pts),HAIR,8)
    if CFG.get('arrow'):
        arrow((1.0,-1.32),(1.62,1.0),1.05,.13)       # muscle pulls bulge toward the surface
        arrow((1.12,2.35),(-1,.25),.92,.14)          # hair swings upright
    cam((.25,-15,2.3),(.1,0,-.35),68); light((-5,-8,8),(0,0,-1),900,4); light((6,-5,3),(0,0,-1),260,5,(1,.93,.85)); light((2,9,6),(0,0,1),500,4)
elif SHOT in('macro','field'):
    R=(-9,9,-6,16) if SHOT=='field' else (-6,7,-5,11)
    pts=poisson(*R,1.75 if SHOT=='field' else 1.6,keep=[(0,0)]); hs=[(x,y,float(np.clip(T+rng.normal(0,.06),0,1))) for x,y in pts]
    cv=.022 if SHOT=='field' else .008
    surface(*R,1200,1300,hs,cv); ym=(R[2]+R[3])/2
    tubes('hairs',[hair_path((x,y,zsurf(hs,x,y)-.05-cv*(y-ym)**2),t,L=rng.uniform(3.2,5.2),jit=rng.normal(0,.09),az=rng.normal(0,.2)) for x,y,t in hs],[np.linspace(.05,.01,26)]*len(hs),HAIR,10)
    if SHOT=='macro': cam((-1.2,-8,3.6),(.9,0,.75),58,.3)
    else: cam((-1,-13.5,7.2),(.3,2.2,.3),60,.4)
    light((-9,-1,3.6),(0,2,0),800,1.8); light((6,12,5),(0,2,0),500,4); light((4,-9,6),(0,0,0),90,5)
elif SHOT=='fur':
    pts=poisson(-6,6,1.4,9,1.6); surface(-6,6,0,9,700,520,[(x,y,.5) for x,y in pts],0)
    x=np.linspace(-6,6,900);z=np.linspace(0,-6,300);X,Z=np.meshgrid(x,z,indexing='ij')
    C=mix(np.broadcast_to(np.array([.74,.33,.27]),X.shape+(3,)),[.88,.56,.45],fbm(X*1.5,Z*5,41));C=mix(C,[.60,.20,.20],1-sm(.08,.11,-Z+.03*np.sin(X*17)))
    mesh('cut',np.stack([X,-.03*fbm(X*5,Z*9,3)*sm(0,.2,-Z),Z],-1).reshape(-1,3),gridfaces(900,300),mat('cut',rough=.4,sss=.2,coat=.35,attr='Col'),C.reshape(-1,3))
    n=5200;bx=rng.uniform(-6,6,n);by=rng.uniform(.03,8,n)
    ps=[hair_path((a,b,-.03),1,L=rng.uniform(2.3,3.3)*(1.25 if k%6==0 else .85),n=12,jit=rng.normal(0,.13),az=rng.uniform(-.5,.5)) for k,(a,b) in enumerate(zip(bx,by))]
    cols=[(.55,.20,.05),(.75,.36,.11),(.88,.62,.34)]
    for i,c in enumerate(cols): 
        q=ps[i::3];tubes('fur%d'%i,q,[np.linspace(.026,.005,12)]*len(q),mat('f%d'%i,c,.35,0,.3),5)
    # warm air held between the hairs: soft glow sheet, fades upward
    xx=np.linspace(-6,6,300);zz=np.linspace(0,2.2,120);AX,AZ=np.meshgrid(xx,zz,indexing='ij')
    al=.62*(1-sm(.7,2.0,AZ+.5*(fbm(AX*.9,AZ*.9,61)-.5)*2))*sm(-.02,.1,AZ)*(.55+.6*fbm(AX*1.4,AZ*1.4,71))
    m=bpy.data.materials.new('air');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;K=nt.links.new
    a=N('ShaderNodeVertexColor');a.layer_name='Col';e=N('ShaderNodeEmission');e.inputs[0].default_value=(1,.36,.05,1);e.inputs[1].default_value=1.1
    t=N('ShaderNodeBsdfTransparent');q=N('ShaderNodeMixShader');u=N('ShaderNodeOutputMaterial');K(a.outputs[0],q.inputs[0]);K(t.outputs[0],q.inputs[1]);K(e.outputs[0],q.inputs[2]);K(q.outputs[0],u.inputs[0])
    o=mesh('air',np.stack([AX,0*AX-.6,AZ],-1).reshape(-1,3),gridfaces(300,120),m,np.repeat(al.reshape(-1,1),3,1));o.visible_shadow=False;o.visible_diffuse=False
    cam((.25,-15,3.6),(.1,0,1.0),68); light((-5,-8,8),(0,0,0),900,4); light((2,9,6),(0,0,1),600,4)

# ---------- world: blue studio for camera, soft white for lighting ----------
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;n.clear()
tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeVectorMath');mp.operation='DISTANCE';mp.inputs[1].default_value=(.5,.62,0)
sep=n.new('ShaderNodeSeparateXYZ');cmb=n.new('ShaderNodeCombineXYZ');l.new(tc.outputs['Window'],sep.inputs[0]);l.new(sep.outputs[0],cmb.inputs[0]);l.new(sep.outputs[1],cmb.inputs[1])
l.new(cmb.outputs[0],mp.inputs[0]);rp=n.new('ShaderNodeValToRGB');l.new(mp.outputs['Value'],rp.inputs[0])
rp.color_ramp.elements[0].color=(.12,.56,.84,1);rp.color_ramp.elements[1].color=(.025,.36,.68,1);rp.color_ramp.elements[1].position=.55
b1=n.new('ShaderNodeBackground');l.new(rp.outputs[0],b1.inputs[0]);b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(.75,.88,1,1);b2.inputs[1].default_value=.55
lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');l.new(lp.outputs[0],mx.inputs[0]);l.new(b2.outputs[0],mx.inputs[1]);l.new(b1.outputs[0],mx.inputs[2])
o=n.new('ShaderNodeOutputWorld');l.new(mx.outputs[0],o.inputs[0])
sc.render.engine='CYCLES';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12
sc.view_settings.view_transform='Standard'
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1080,1920,SCALE
sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
