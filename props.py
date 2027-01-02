"""Props shared by several reels: shapes that are rebuilt every frame, wood, a fingertip, tissue backgrounds."""
from flesh import *
def place(o,loc,d,roll=0.,s=1.,up=(0,0,1)):
    """move an object so that its own +x axis points along d"""
    R=rotto(d,up)[0];o.matrix_world=Matrix.Translation(tuple(loc))@Matrix([list(map(float,r)) for r in R]).to_4x4()@Matrix.Rotation(roll,4,'X')@Matrix.Scale(s,4);return o
def blob(name,v,f,m,col=None):
    """like mesh(), but the number of points may change from frame to frame"""
    o=bpy.data.objects.get(name);me=bpy.data.meshes.new(name);n,k=len(v),len(f);w=f.shape[1]
    me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(k*w);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(0,k*w,w,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(k,bool))
    if col is not None: c=me.color_attributes.new('Col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[np.asarray(col,np.float32),np.ones(n,np.float32)].ravel())
    me.materials.append(m)
    if o is None:o=link(bpy.data.objects.new(name,me))
    else: p=o.data;o.data=me;bpy.data.meshes.remove(p)
    o.hide_render=False;return o
def iso(f,lo,hi,h):
    """surface where f(points)=0, as points and faces"""
    ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)];P=np.meshgrid(*ax,indexing='ij');v,fc,_,_=marching_cubes(np.asarray(f(P),np.float32),0,spacing=(h,)*3);return v+np.asarray(lo,np.float32),fc[:,::-1]
# ---------- wood ----------
WOOD=lambda:mat('wood',rough=.46,coat=.22,bump=.25,bscale=22,attr=True)
def splinter(name,L=9.,r=.5,seed=1,jag=1.1,nu=320,nv=150,tipl=2.6,flat=.72,m=None):
    """sharp piece of wood: point at x=0, broken end at x=-L"""
    u=np.r_[np.linspace(0,1,nu)**1.15,np.ones(14)];rr=np.r_[np.ones(nu),np.linspace(.93,0,14)];th=np.linspace(0,TAU,nv,endpoint=False);U,T=np.meshgrid(u,th,indexing='ij');Q=rr[:,None]*np.ones((1,nv));c,s=np.cos(T),np.sin(T)
    g=fbm(c*5+20+U*L*.05,s*5+20+U*L*.035,seed,4);g2=fbm(c*13+40+U*L*.10,s*13+40+U*L*.07,seed+9,3);fr=vnoise(c*6*Q+9,s*6*Q+9,seed+4)
    pr=np.clip(U*L/tipl,0,1)**.8*(1+.08*np.sin(U*9+seed)+.05*np.sin(U*23));R=r*pr*Q*(1+.15*np.cos(3*T+1+U*1.2)+.08*np.cos(5*T+2.1))*(1+.55*(g-.47)+.30*(g2-.47))
    x=-(U*L-jag*fr**1.5*U**14);C=mix(np.broadcast_to(V3(.74,.43,.18),U.shape+(3,)),[.40,.17,.055],sm(.42,.66,g));C=mix(C,[.90,.64,.34],sm(.55,.75,g2)*.6);C=mix(C,[.17,.065,.02],sm(.36,.27,g2)*.8);C=mix(C,[.92,.68,.38],sm(.985,1,U)*(.4+.6*fr))
    v=np.stack([x,R*c,R*s*flat],-1);return mesh(name,v.reshape(-1,3),gridfaces(len(u),nv).reshape(-1,4) if False else woodfaces(len(u),nv),m or WOOD(),C.reshape(-1,3))
def woodfaces(n,k):
    i=np.arange(n*k).reshape(n,k);j=np.roll(i,-1,1);return np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4)
def endgrain(name,r=1.2,L=3.,seed=2,m=None,n=170,k=260):
    """a stick seen from its cut end (looking towards -y) with growth rings"""
    q=np.r_[np.linspace(0,1,n),np.ones(40)];y=np.r_[np.zeros(n),np.linspace(.02,L,40)];th=np.linspace(0,TAU,k,endpoint=False);Q,T=np.meshgrid(q,th,indexing='ij');Y=y[:,None]*np.ones((1,k));c,s=np.cos(T),np.sin(T)
    R=r*Q*(1+.10*np.cos(3*T+seed)+.06*np.cos(5*T+1)+.05*(vnoise(c*5+9,s*5+9,seed)-.5));X,Z=R*c,R*s;w=np.hypot(X+.35,Z-.25)+.05*(fbm(X*2+9,Z*2+9,seed)-.5);ring=(.5+.5*np.cos(w*21))**2.2;pores=(vnoise(X*24+99,Z*24+99,5)>.78)*1.
    C=mix(np.broadcast_to(V3(.84,.56,.28),Q.shape+(3,)),[.42,.19,.07],ring*.85);C=mix(C,[.30,.12,.04],pores*.5*(Y<.01));C=mix(C,[.30,.12,.04],sm(.94,1,Q)*.6);H=(-.05*ring-.05*pores+.10*(vnoise(X*7+50,Z*7+50,8)-.5))*(Y<.01)*sm(1,.95,Q);C=np.where((Y>.01)[...,None],mix(C,[.50,.25,.10],vnoise(c*14+20,s*14+20,3)),C)
    return mesh(name,np.stack([X,Y-H,Z],-1).reshape(-1,3),woodfaces(n+40,k)[:,::-1],m or WOOD(),C.reshape(-1,3))
# ---------- fingertip ----------
class Finger:
    """fingertip with a real-looking print: points up (+z), tip at z=0, the print looks towards -y. 1 unit = 1 mm"""
    def __init__(s,nt=520,dz=.075,rx=8.,ry=6.6,zlo=-27.,tone=(.79,.45,.32)):
        h=7.5;a=np.linspace(.015,math.pi/2,int(h*1.5/dz));zr=np.r_[-h+h*np.cos(a),np.arange(-h-dz,zlo,-dz)];k=np.r_[np.sin(a)**.84,np.ones(len(zr)-len(a))];T,Z=np.meshgrid(np.linspace(math.pi-.6,TAU+.6,nt),zr);K=k[:,None]
        w=1+.05*np.exp(-((Z+7)/4)**2)-.05*np.exp(-((Z+17)/2.6)**2);fr=np.clip(-np.sin(T),0,1);X=rx*K*w*np.cos(T);Y=ry*K*w*np.sin(T)-1.7*np.exp(-((Z+8)/4.4)**2)*fr**2*K+.5*np.exp(-((Z+17)/1.6)**2)*fr**2
        P=np.stack([X,Y,Z],-1);N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));N/=np.linalg.norm(N,axis=-1)[...,None]+1e-9;N*=np.sign(-(N[...,1]*np.sin(T)*-1+0*Y)).clip(-1,1)[...,None]*0+1;N=np.where((N[...,0]*X+N[...,1]*Y)[...,None]<0,-N,N)
        u=X+1.5*(fbm(X*.16+5,Z*.16+5,3)-.47);q=(Z+8.8)/1.25+1.2*(fbm(X*.2+15,Z*.2+15,6)-.47);ph=np.hypot(u,q);an=np.arctan2(q,u);ri=.5+.5*np.cos(TAU*ph/.66+an+.9*np.sin(an*2));m=sm(.05,.45,-N[...,1])*sm(-19.,-17.8,Z)*sm(-.2,-1.6,Z);m2=sm(-15.8,-17.4,Z);ri2=.5+.5*np.cos(TAU*(Z+.02*X**2)/.7)
        d=.10*(ri**.8-.5)*m*(1-m2)+.06*(ri2-.5)*m2*sm(.05,.45,-N[...,1]);cr=sum(np.exp(-((Z-c+.35*np.sin(X*.33+p))/.20)**2) for c,p in((-16.9,0),(-17.9,1.2)))*fr;d-=.42*cr;s.P=(P+N*d[...,None]).reshape(-1,3);s.N=N.reshape(-1,3)
        C=np.broadcast_to(V3(*tone),X.shape+(3,));C=mix(C,[.86,.44,.33],np.exp(-((Z+7)/6)**2)*fr**2*.7);C=mix(C,np.asarray(tone)*.70,(1-ri)*m*.55);C=mix(C,np.asarray(tone)*.62,np.clip(cr,0,1)*.6);C=mix(C,np.asarray(tone)*.92,fbm(X*.5,Z*.5,12));s.C=C.reshape(-1,3);s.F=gridfaces(len(zr),nt,True);s.m=mat('fing',rough=.40,coat=.25,bump=.12,bscale=7,bdist=.05,attr=True);s.set(s.P,s.C)
    def at(s,x,z):
        """point on the print side at (x,z)"""
        i=np.argmin((s.P[:,0]-x)**2+(s.P[:,2]-z)**2+(s.N[:,1]>0)*99);return s.P[i].copy()
    def set(s,P,C): s.o=mesh('finger',P,s.F,s.m,C)
# ---------- tissue ----------
def wallback(col=(.46,.12,.11),y=4.4,amp=.9,sx=9.,sz=12.,name='back',dark=.5):
    X,Z=np.meshgrid(np.linspace(-sx,sx,170),np.linspace(-sz,sz,220),indexing='ij');h=fbm(X*.9+20,Z*.9+20,3);return mesh(name,np.stack([X,y-amp*h,Z],-1),gridfaces(170,220),mat(name,rough=.5,coat=.25,attr=True),mix(np.broadcast_to(np.asarray(col),X.shape+(3,)),np.asarray(col)*dark,fbm(X*1.7+20,Z*1.7+20,8)))
def strands(name,n,seed,box=((-6,1.5,-8),(6,4,8)),r=(.06,.16),col=(.80,.36,.31),d=(1,0,.25),wob=.35,m=None,L=9.):
    """loose collagen strands that cross the background"""
    g=np.random.default_rng(seed);u=np.linspace(-1,1,40);P=[];R=[];C=[];lo,hi=np.array(box,float)
    for i in range(n):
        c=g.uniform(lo,hi);e=np.asarray(d,float)+g.normal(0,.35,3)*V3(1,.3,1);e/=np.linalg.norm(e);f=g.uniform(2,5);p=c+e*(u*L)[:,None]+np.stack([0*u,wob*.4*np.sin(f*u+i),wob*np.sin(f*1.3*u+2*i)],1);P.append(p);R.append(np.full(40,g.uniform(*r)));C.append(np.asarray(col)*g.uniform(.75,1.15))
    tubes(name,P,R,m or mat('coll',rough=.33,coat=.5,bump=.35,bscale=9,bdist=.04,attr=True),10,C)
class Dust:
    """little bits that appear at their own time, drift off and shrink away"""
    def __init__(s,n,seed,m,size=.05,name='dust'): s.r=np.random.default_rng(seed);s.n=n;s.d=s.r.normal(size=(n,3));s.sz=size*s.r.uniform(.3,1,n);s.s=Swarm('%s%d'%(name,seed),n,m,sub=2)
    def set(s,C,age,life=1.,vel=(0,0,.8),spread=.35,grav=0.):
        a=np.clip(age,0,None);C=C+s.d*spread*np.sqrt(a)[:,None]+np.asarray(vel)*a[:,None]+V3(0,0,-grav)*(a*a)[:,None];s.s.set(C,s.sz*np.clip(a*9,0,1)*np.clip(1-a/life,0,1))
# ---------- signs, Earth, cutaway tubes, red blood cells ----------
def cross(name,c,s,k,m=None):
    """a big red X that slams in (k: 0..1)"""
    m=m or mat('redx',(.82,.02,.02),.25,coat=.8,emit=(1,.03,.02),es=.35)
    for i in(0,1):
        o=bpy.data.objects.get(name+str(i)) or rbox(name+str(i),(9,1.0,1.7),.35,m);put(o,c,(0,(.80 if i else -.80),0),max(s*(1+1.6*(1-k)),1e-3));show(k>.01,o)
def earth(R=5.,nu=1000,nv=500):
    """the Earth (Natural Earth map, public domain) with clouds and a thin haze; returns the objects to turn: (ground, clouds)"""
    from PIL import Image
    im=(np.asarray(Image.open(ROOT+'/assets/earth.jpg').convert('RGB'),float)/255);H_,W_=im.shape[:2];lo=np.linspace(-math.pi,math.pi,nu,endpoint=False);la=np.linspace(-math.pi/2+1e-3,math.pi/2-1e-3,nv);A,B=np.meshgrid(lo,la,indexing='ij');c=im[np.clip(((.5-B/math.pi)*H_).astype(int),0,H_-1),((A/TAU+.5)*W_).astype(int)%W_]
    ice=sm(.80,.88,c.min(-1));sea=sm(.02,.14,c[...,2]-c[...,0])*(1-ice);g=c**2.2;l=g.mean(-1,keepdims=True);g=np.clip(l+(g-l)*1.9,0,1);land=np.clip(g**1.25*V3(.95,.92,.70),0,1);wat=mix(np.broadcast_to(V3(.010,.085,.30),g.shape),[.03,.27,.52],np.clip((l[...,0]-.10)*4.5,0,1));C=land*(1-sea[...,None])+wat*sea[...,None];C=mix(C,[.90,.93,.97],ice)
    D=np.stack([np.cos(B)*np.cos(A),np.cos(B)*np.sin(A),np.sin(B)],-1);h=(1-sea)*(.006+.022*np.clip(fbm(A*9+40,B*9+40,3)-.35,0,1));F_=gridfaces(nu,nv,wrap=True);g_=mesh('earth',(D*R*(1+h[...,None])).reshape(-1,3),F_,mat('ground',rough=.42,coat=.35,attr=True),C.reshape(-1,3))
    a=np.linspace(-math.pi,math.pi,360,endpoint=False);b=np.linspace(-math.pi/2+1e-3,math.pi/2-1e-3,180);A,B=np.meshgrid(a,b,indexing='ij');D=np.stack([np.cos(B)*np.cos(A),np.cos(B)*np.sin(A),np.sin(B)],-1);w=n3(D+4,2.2,7,3);k=n3(D*V3(1,1,1.7)+7+w[...,None]*.9,2.6,3,5);al=sm(.50,.66,k)*.85;cl=mesh('clouds',(D*R*1.022).reshape(-1,3),gridfaces(360,180,wrap=True),glow('cloud',(1,1,1),.95,1.,attr=True),np.dstack([np.ones(al.shape+(3,)),al]).reshape(-1,4));cl.visible_shadow=False
    hz=ball('haze',(0,0,0),R*1.035,glow('haze',(.25,.62,1),1.1,.75,edge=-3.2),6);hz.visible_shadow=False
    rr=np.linspace(0,1,24);th=np.linspace(0,TAU,120,endpoint=False);Q,T=np.meshgrid(rr,th,indexing='ij');r=R*(.96+.34*Q);C=np.dstack([np.broadcast_to(V3(.20,.55,1),Q.shape+(3,)),.75*(1-Q)**2.2]);hl=mesh('halo',np.stack([r*np.cos(T),r*np.sin(T),0*T],-1).reshape(-1,3),woodfaces(24,120),glow('halo',(1,1,1),1.1,1.,attr=True),C.reshape(-1,4));hl.visible_shadow=False;return g_,cl,hl
def stars(n=500,R=160.,seed=2):
    g=np.random.default_rng(seed);d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];s=Swarm('stars_',n,glow('star',(.85,.92,1),1.6,1.),sub=1);s.set(d*R,g.uniform(.10,.42,n)**1.3*R/160);s.o.visible_shadow=False
def spiral(R,u,tilt=.32,drift=.22,turns=2.55):
    """points on a sphere along a slowly drifting loop; u = how far around (in turns)"""
    a=u*TAU+1.5;b=drift*(u/turns-.5)*2;p=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1);c,s=math.cos(tilt),math.sin(tilt);return R*np.stack([p[:,0]*c+p[:,2]*s,p[:,1],-p[:,0]*s+p[:,2]*c],-1)
def rbcshape(nr=15,na=30):
    """flat parameters of a red cell's surface: distance from the middle (0..1), angle, side; plus faces"""
    r=np.sin(np.linspace(0,math.pi/2,nr));R_=np.r_[r,r[::-1][1:]];S_=np.r_[np.ones(nr),-np.ones(nr-1)];a=np.linspace(0,TAU,na,endpoint=False);A,B=np.meshgrid(np.arange(len(R_)),a,indexing='ij');return R_[A].ravel(),B.ravel(),S_[A].ravel(),woodfaces(len(R_),na)
class RBC:
    """red blood cells (1 unit = 1 micrometre). bend 0 = flat disc, 1 = folded like a parachute to fit a tube of radius a; their axis points along dir"""
    def __init__(s,n,name='rbc',m=None): s.r,s.a,s.s,f=rbcshape();s.n=n;s.name=name;k=len(s.r);s.f=np.concatenate([f+i*k for i in range(n)]);s.m=m or mat('rbc',rough=.24,coat=.7,attr=True)
    def set(s,C,D,bend=0.,a=2.1,D0=7.8,size=1.,wob=0.,t=0.,roll=0.,col=None,ck=0.,thin=1.):
        n=s.n;C=np.asarray(C,float);D=np.broadcast_to(np.asarray(D,float),(n,3));bend=np.broadcast_to(np.asarray(bend,float),(n,));size=np.broadcast_to(np.asarray(size,float),(n,));roll=np.broadcast_to(np.asarray(roll,float),(n,));r=s.r[None];h=.5*D0*np.sqrt(np.maximum(1-r*r,0))*(.207+2.003*r**2-1.123*r**4);l=r*D0/2;k=np.maximum(bend,1e-3)[:,None]/a;th=l*k;cap=np.minimum(th,math.pi/2);x=-(1-np.cos(cap))/k-np.maximum(th-math.pi/2,0)/k;rad=np.sin(cap)/k
        h=h*thin*(1-.18*bend[:,None]);hh=h*s.s[None];X=x+hh*np.cos(cap);Q=rad+hh*np.sin(cap);an=s.a[None]+roll[:,None];Q=Q*(1+np.broadcast_to(np.asarray(wob,float),(n,))[:,None]*np.sin(2*an+3*t+np.arange(n)[:,None]))
        L=np.stack([X,Q*np.cos(an),Q*np.sin(an)],-1)*size[:,None,None];V=np.einsum('nij,nkj->nki',rotto(D),L)+C[:,None];c=mix(np.broadcast_to(V3(.60,.012,.014),(len(s.r),3)),[.34,.004,.008],np.exp(-(s.r/.42)**2)*.75);c=np.tile(c,(n,1));c=c if col is None else mix(c,np.repeat(np.broadcast_to(np.asarray(col,float),(n,3)),len(s.r),0),np.repeat(np.broadcast_to(np.asarray(ck,float),(n,)),len(s.r)));mesh(s.name,V,s.f,s.m,c);return s
def halftube(name,X,Ri,Ro,a0,a1,m,col,cutcol,n=90,ax=None,nuc=0,seed=0):
    """a tube along x that is cut open towards -y: inner wall, outer wall and the two cut edges. Ri, Ro: radius for every x; a0..a1: kept angles measured from +y"""
    X=np.asarray(X,float);k=len(X);a=np.linspace(a0,a1,n);g=np.random.default_rng(seed);G,A=np.meshgrid(X,a,indexing='ij');Ri=np.broadcast_to(Ri,X.shape)[:,None]*np.ones((1,n));Ro=np.broadcast_to(Ro,X.shape)[:,None]*np.ones((1,n));b=0*G
    for i in range(nuc): x,q=g.uniform(X[0],X[-1]),g.uniform(a0+.3,a1-.3);b=np.maximum(b,np.exp(-((G-x)/2.6)**2-((A-q)*Ri/1.5)**2))
    Rn=Ri-.50*b*np.clip(Ri/3,.6,1.6)-.06*(fbm(G*.8+50,A*2+9,seed)-.5);V=[];F=[];C=[];o=0;axf=ax if ax is not None else (lambda x:np.stack([x,0*x,0*x],-1))
    def add(R,A_,G_,c,fl):
        nonlocal o;p=axf(G_);p=p+np.stack([0*R,R*np.cos(A_),R*np.sin(A_)],-1);V.append(p.reshape(-1,3));F.append(gridfaces(*R.shape,fl)+o);C.append(c.reshape(-1,3));o+=R.size
    base=np.broadcast_to(np.asarray(col,float),G.shape+(3,));ci=mix(base,np.asarray(col)*V3(.72,.50,.72),b*.8);ci=mix(ci,np.asarray(col)*.82,fbm(G*.5+20,A*3+20,4)*.5);add(Rn,A,G,ci,False);add(Ro,A,G,base*.8,True)
    for q,fl in((0,True),(-1,False)):
        u=np.linspace(0,1,8)[None];R=Rn[:,q][:,None]*(1-u)+Ro[:,q][:,None]*u;aa=A[:,q][:,None]*np.ones((1,8));gg=X[:,None]*np.ones((1,8));add(R,aa,gg,mix(np.broadcast_to(np.asarray(cutcol,float),R.shape+(3,)),np.asarray(cutcol)*.7,np.exp(-((u-.0)/.18)**2)*np.ones((k,1))),fl)
    return mesh(name,np.concatenate(V),np.concatenate(F),m,np.concatenate(C))
# ---------- groups, smoke, sparks, metal plates ----------
def group(name,parts):
    """one handle that moves several objects together"""
    r=bpy.data.objects.new(name,None);link(r)
    for o in parts:o.parent=r
    r['parts']=[o.name for o in parts];return r
def showg(on,*gs):
    for g in gs:show(on,*[bpy.data.objects[n] for n in g['parts']])
def smoke(name,col=(.80,.79,.78),a=.95,edge=.9,lit=.35):
    """soft-edged smoke that still catches the light"""
    if name in MC:return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;n.clear();N=n.new
    w=N('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;q=N('ShaderNodeMath');q.operation='SUBTRACT';q.inputs[0].default_value=1;L(w.outputs['Facing'],q.inputs[1]);p=N('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=edge;L(q.outputs[0],p.inputs[0]);k=N('ShaderNodeMath');k.name='alpha';k.operation='MULTIPLY';k.inputs[1].default_value=a;L(p.outputs[0],k.inputs[0])
    d=N('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*col,1);e=N('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=lit;g=N('ShaderNodeAddShader');L(d.outputs[0],g.inputs[0]);L(e.outputs[0],g.inputs[1]);t=N('ShaderNodeBsdfTransparent');x=N('ShaderNodeMixShader');L(k.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);o=N('ShaderNodeOutputMaterial');L(x.outputs[0],o.inputs[0]);return m
class Puffs:
    """soft lumps of smoke that swell up, drift and shrink away"""
    def __init__(s,name,n,seed=1,m=None,size=1.):
        s.r=np.random.default_rng(seed);s.n=n;s.d=s.r.normal(size=(n,3));s.d/=np.linalg.norm(s.d,axis=1)[:,None];s.q=s.r.uniform(.35,1,n);s.sz=size*s.r.uniform(.45,1,n);s.de=s.r.uniform(0,.12,n);v,f=ico(4);v=v*(1+.34*(n3(v+3,2.2,seed)-.47)+.16*(n3(v+9,5.,seed+1)-.47))[:,None];s.M=rotto(s.r.normal(size=(n,3)));s.s=Swarm(name,n,m or smoke('smoke_'+name),v,f);s.s.o.visible_shadow=False
    def set(s,c,age,d=(0,0,0),spread=1.,life=1.2,rise=.6):
        a=np.clip(age-s.de,0,None);g=1-np.exp(-a*7);C=np.asarray(c,float)+(np.asarray(d,float)*s.q[:,None]+s.d*spread*s.q[:,None])*g[:,None]+V3(0,0,rise)*a[:,None];s.s.set(C,s.sz*g*np.clip(1-a/life,0,1)**.6+1e-5,s.M);show(age>0 and age<life+.2,s.s.o)
class Sparks:
    """bright streaks that fly out of an impact"""
    def __init__(s,name,n,seed=1,col=(1,.72,.25),es=5.,size=.08):
        r=np.random.default_rng(seed);s.n=n;s.v=r.normal(size=(n,3));s.v/=np.linalg.norm(s.v,axis=1)[:,None];s.sp=r.uniform(.35,1,n);s.sz=size*r.uniform(.4,1,n);v,f=ico(1);s.s=Swarm(name,n,glow('spark'+name,col,es),v,f);s.s.o.visible_shadow=False
    def set(s,c,d,age,speed=9.,g=9.,life=.55,cone=.9):
        v=s.v*cone+np.asarray(d,float);v=v/np.linalg.norm(v,axis=1)[:,None]*(speed*s.sp)[:,None];a=max(age,0);C=np.asarray(c,float)+v*(1-math.exp(-3*a))/3+V3(0,0,-g*a*a*.5);w=v*math.exp(-3*a)+V3(0,0,-g*a);l=np.linalg.norm(w,axis=1);k=max(0,1-a/life);s.s.set(C,np.stack([s.sz*(1+.35*l),s.sz*.22,s.sz*.22],1)*k**.5+1e-6,rotto(w));show(0<age<life,s.s.o)
def platemat(name,rough=.26,metal=1.,coat=0.,bump=.12):
    """metal with holes: painted points whose alpha is below one half are cut away"""
    if name in MC:return MC[name]
    m=mat(name,rough=rough,metal=metal,coat=coat,bump=bump,bscale=2.2,bdist=.02,attr=True);n=m.node_tree.nodes;L=m.node_tree.links.new;a=n.new('ShaderNodeVertexColor');a.layer_name='Col';g=n.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5;L(a.outputs[1],g.inputs[0]);L(g.outputs[0],n.get('Principled BSDF').inputs['Alpha']);return m
class Cuirass:
    """breastplate (or backplate) in body size: 1 unit = 10 cm, waist z=10.2, faces -y. set(dents, hole) reshapes the metal"""
    def __init__(s,name='cu',col=(.62,.64,.68),trim=(.86,.58,.20),back=False,nu=460,nv=460,rough=.24):
        from scipy.interpolate import PchipInterpolator as I
        ph=np.linspace(-1.62,1.62,nu);P,T=np.meshgrid(ph,np.linspace(0,1,nv),indexing='ij');a=np.abs(P);ks=[0,.22,.42,.56,.70,.84,1.0,1.2,1.62];top=I(ks,[14.75,14.78,14.88,15.0,15.02,14.55,13.8,13.1,12.8] if back else [13.95,14.02,14.45,14.92,15.0,14.55,13.75,13.0,12.7])(a);Z=10.15+T*(top-10.15);u=(Z-10.15)/4.85;f=lambda y:I([0,.05,.13,.35,.6,.8,1.],y)(u)
        rx=f([1.86,1.60,1.54,1.78,1.98,1.94,1.62]);ry=f([1.50,1.28,1.24,1.36,1.52,1.45,1.12] if back else [1.62,1.36,1.34,1.72,1.78,1.52,1.06]);X=rx*np.sign(P)*np.abs(np.sin(P))**.92;Y=-ry*np.sign(np.cos(P))*np.abs(np.cos(P))**.80
        if not back:Y-=.17*np.exp(-(P/.15)**2)*sm(.03,.2,u)*(1-.7*sm(.72,1,u))
        if back:X,Y=-X,-Y
        A=np.stack([X,Y,Z],-1);N=np.cross(np.gradient(A,axis=0),np.gradient(A,axis=1));N/=np.linalg.norm(N,axis=-1)[...,None]+1e-9;N*=np.sign((N*np.stack([X,Y,0*Z],-1)).sum(-1))[...,None]+0.;fl=.028*np.exp(-((a-(.42+.42*u))/.035)**2)*sm(.10,.2,u)*sm(.86,.75,u);A=A+N*fl[...,None]
        s.A=A.reshape(-1,3);s.N=N.reshape(-1,3);s.F=gridfaces(nu,nv,back);w=fbm(X*1.3+20,Z*1.3+20,3);C=np.asarray(col)*(1+.16*(w-.47)-.10*(vnoise(X*9+50,Z*1.1+50,4)>.72))[...,None];s.C=C.reshape(-1,3);s.name=name;s.m=platemat('pl_'+name,rough);s.mi=platemat('pli_'+name,.55,.6)
        g=mat('trim_'+name,trim,.25,metal=1.);B=[A[:,-1],A[:,0],A[0,:],A[-1,:]];s.ed=tubes(name+'ed',B,[np.full(len(b),.085) for b in B],g,12);i=np.r_[14:nu-14:26];q=np.r_[A[i,-26],A[i,24]];qn=np.r_[N[i,-26],N[i,24]];s.rv=Swarm(name+'rv',len(q),g,sub=2);s.rv.set(q+qn*.01,np.full(len(q),.055));s.set();s.obj=[s.o,s.oi,s.ed,s.rv.o];s.root=group(name+'root',s.obj)
    def at(s,x,z):
        i=np.argmin((s.A[:,0]-x)**2+(s.A[:,2]-z)**2);return s.A[i].copy(),s.N[i].copy()
    def set(s,dents=(),hole=None,ring=None):
        """dents: (x,z,depth,radius); hole: (x,z,radius,how far the edge bends, +1 inwards / -1 outwards); ring: (x,z,age) = shaking wave"""
        d=np.zeros(len(s.A));al=np.ones(len(s.A));cl=s.C
        for x,z,dp,r in dents:
            c,_=s.at(x,z);q=np.linalg.norm(s.A-c,axis=1);d+=-dp*np.exp(-(q/r)**2.6)+dp*.20*np.exp(-((q-r*1.45)/(r*.42))**2)
            if dp>.01:
                v=s.A-c;an=np.arctan2(v[:,2],v[:,0]);k=np.clip(dp/.13,0,1);i=np.exp(-(q/(r*1.02))**5);ln=np.clip(np.abs(np.sin(an*8.5+2*np.sin(an*3)))-.93,0,1)/.07*sm(r*.9,r*1.1,q)*np.exp(-np.clip(q-r,0,9)/(r*.55));w=i*(.62+.25*np.clip(v[:,2]/r,-1,1))+.55*ln+.30*np.exp(-((q-r*1.12)/(r*.10))**2);cl=cl*(1-k*np.clip(w,0,.88))[:,None]
        if ring: c,_=s.at(*ring[:2]);q=np.linalg.norm(s.A-c,axis=1);d+=.05*np.sin(q*9-ring[2]*60)*np.exp(-ring[2]*7-q*.7)
        if hole and hole[2]>1e-3:
            x,z,r,b,sg=hole;c,n=s.at(x,z);v=s.A-c;q=np.linalg.norm(v,axis=1);an=np.arctan2(v[:,2],v[:,0]);rr=r*(1+.10*np.sin(7*an+1)+.07*np.sin(13*an+2)+.05*np.sin(23*an));al=np.where(q<rr,0.,1.);d+=-sg*b*np.exp(-np.maximum(q-rr*.95,0)/(.33*r+.03))
        P=s.A+s.N*d[:,None];C=np.c_[cl,al];s.o=mesh(s.name,P,s.F,s.m,C);s.oi=mesh(s.name+'in',P-s.N*.075,s.F[:,::-1],s.mi,np.c_[s.C*[.42,.33,.26],al]);return s
def petals(name,r,L,m,seed=1,out=1.,col=(.62,.64,.68)):
    """torn metal around a hole of radius r in the x-z plane, bent towards +y (out=1)"""
    n,k=360,16;g=np.random.default_rng(seed);a=np.linspace(0,TAU,n,endpoint=False);q=0*a
    for i in range(13): c=TAU*(i+g.uniform(-.3,.3))/13;w=g.uniform(.13,.21);q=np.maximum(q,g.uniform(.45,1)*np.clip(1-np.abs((a-c+math.pi)%TAU-math.pi)/w,0,1)**.8)
    l=L*(.10+q);t=np.linspace(0,1,k);A,T=np.meshgrid(a,t,indexing='ij');l=l[:,None];th=T*1.75;R=r*1.03-l*np.sin(th)*.38+.05*r*np.sin(7*A+1)*(1-T);y=l*(1-np.cos(th))*.75+.02;return mesh(name,np.stack([R*np.cos(A),out*y,R*np.sin(A)],-1).reshape(-1,3),gridfaces(n,k,wrap=True),m,np.tile(np.r_[np.asarray(col),1.],(n*k,1)))
# ---------- arm, needle, holes ----------
def cols(o):
    c=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['Col'].data.foreach_get('color',c);return c.reshape(-1,4)
def punch(v,p,d,r,ext=1.3,lip=.2,r0=.4):
    """opens a round hole of radius r through a wall along the line p + s*d; returns the moved points and the ones to cut away (alpha 0)"""
    if r<1e-3:return v,np.zeros(len(v),bool)
    d=nrm(np.asarray(d,float));w=v-np.asarray(p,float);a=w@d;q=w-a[:,None]*d;h=np.linalg.norm(q,axis=1)+1e-9;k=np.abs(a)<ext;R0=r0*r;R2=2.6*r;n=np.where(h<R2,r+(np.maximum(h,R0)-R0)*(R2-r)/(R2-R0),h);return v+q/h[:,None]*((n-h)*k)[:,None]+d*(lip*np.exp(-((n-r)/(.5*r))**2)*k)[:,None],(h<R0)&k
def needle(name='ndl',r=.075,L=5.,n=48,slant=2.5,m=None):
    """hollow needle along +x with a slanted sharp tip at the origin; the opening looks up (+z)"""
    a=np.linspace(0,TAU,n,endpoint=False);xt=-(1+np.sin(a))*r*slant;s=np.r_[np.linspace(.35,0,8),np.linspace(0,1,40)**1.6];rr=np.r_[np.full(8,.66),np.full(40,1.)]*r;x=xt[None]*(1-s[:,None])-L*s[:,None];v=np.stack([x,rr[:,None]*np.cos(a)[None],rr[:,None]*np.sin(a)[None]],-1).reshape(-1,3);o=mesh(name,v,woodfaces(48,n)[:,::-1],m or mat('ndlst',(.86,.88,.92),.30,metal=.80,coat=.4,emit=(.8,.85,.95),es=.05));return sharp(o,50)
def syringe(name='syr',r=.075,L=3.6,k=1.,hub=(.02,.45,.30)):
    """needle, coloured hub and clear barrel with blood; returns the group and a function that sets how full it is (0..1)"""
    X=lambda o:(o.data.transform(Matrix.Rotation(math.pi/2,4,'Y')),o)[1];nd=needle(name+'n',r,L+.5);hb=X(lathe(name+'h',[(0,-L-1.5*k),(.40*k,-L-1.5*k),(.40*k,-L-1.1*k),(.30*k,-L-1.0*k),(.20*k,-L-.1*k),(.12*k,-L),(0,-L)],mat('hub_'+name,hub,.3,coat=.6),48));z=-L-1.4*k;ba=X(lathe(name+'b',[(.36*k,z+.1*k),(.64*k,z-.25*k),(.66*k,z-.5*k),(.66*k,z-7.8*k),(1.0*k,z-7.85*k),(1.0*k,z-8.*k),(.58*k,z-8.*k)],glass('gl_'+name,(.9,.95,1.),.12,.42),64))
    bl=X(lathe(name+'f',[(0,.0),(.5*k,-.12*k),(.575*k,-.3*k),(.575*k,-1.),(0,-1.)],mat('blood_'+name,(.36,.006,.010),.18,coat=.9),48));pl=X(lathe(name+'p',[(0,.1*k),(.585*k,.05*k),(.585*k,-.5*k),(.3*k,-.55*k),(.3*k,-9*k),(.7*k,-9.05*k),(.7*k,-9.3*k),(0,-9.3*k)],mat('plunger',(.05,.05,.06),.4,coat=.3),48));g=group(name,[nd,hb,ba,bl,pl]);b0=verts(bl).copy()
    def fill(q):
        l=.35*k+4.6*k*q;v=b0.copy();v[:,0]=np.where(v[:,0]<-.9,-l,v[:,0])+z-.12*k;mesh(name+'f',v);pl.location=(z-.12*k-l,0,0)
    fill(0.);return g,fill
class Arm:
    """inner side of an elbow: the arm runs along z (upper arm up) and the inner side looks towards -y. 1 unit = 1 cm"""
    VP=([(-2.3,-17),(-1.7,-9),(-.2,-3.2),(.55,-.6),(1.7,4.),(2.5,15)],[(-.2,-3.2),(-1.5,1.6),(-2.4,6.),(-2.7,15)],[(1.9,-17),(1.5,-8),(.55,-.6)])
    def __init__(s,nz=760,nt=460,z0=-17.,z1=16.,tone=(.63,.325,.21)):
        from scipy.interpolate import PchipInterpolator as I
        z=np.linspace(z0,z1,nz);Z,A=np.meshgrid(z,np.linspace(math.pi-.65,TAU+.65,nt),indexing='ij');rx=I([-24,-15,-8,-3,0,4,10,17],[3.0,3.9,4.75,4.95,4.8,4.6,4.9,5.4])(Z);ry=I([-24,-15,-8,-3,0,4,10,17],[2.3,3.2,3.9,3.9,3.65,3.8,4.5,4.8])(Z);X=rx*np.cos(A);Y=ry*np.sin(A);fr=np.clip(-np.sin(A),0,1)
        Y-=.75*np.exp(-((Z-10.5)/5.5)**2)*fr**2;Y-=.45*np.exp(-((Z+8)/5)**2-((X-2.0)/1.9)**2)*fr;Y-=.35*np.exp(-((Z+9)/5)**2-((X+2.4)/1.7)**2)*fr;Y+=.55*np.exp(-((X-.1)/1.6)**2-((Z+.6)/2.5)**2)*fr;Y-=.16*np.exp(-((X-.75-.04*Z)/.38)**2)*sm(.3,2.5,Z)*sm(8,4,Z)*fr;P=np.stack([X,Y,Z],-1);N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));N/=np.linalg.norm(N,axis=-1)[...,None]+1e-9;N=np.where((N[...,0]*X+N[...,1]*Y)[...,None]<0,-N,N)
        dv=np.full(X.shape,9.);wx=X+.30*np.sin(Z*.9)+.12*np.sin(Z*2.3+1)
        for L in s.VP:
            for (a,b),(c,d) in zip(L,L[1:]): q=np.clip(((wx-a)*(c-a)+(Z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1);dv=np.minimum(dv,np.hypot(wx-a-(c-a)*q,Z-b-(d-b)*q))
        vn=np.exp(-(dv/.40)**2)*fr;cr=sum(k*np.exp(-((Z-c-b*X-g*X*X-.10*np.sin(X*1.7+c))/w)**2) for c,b,g,w,k in((.0,.05,.030,.10,1.),(.85,-.04,.022,.08,.6),(-.75,.02,.035,.08,.5)))*fr*sm(4.6,3.0,np.abs(X));C,H=surface(X*1.15+20,Z*1.15+30);C=C*(np.asarray(tone)/V3(.76,.41,.28));C=mix(C,np.asarray(tone)*V3(1.05,.86,.84),.5*fbm(X*.35+30,Z*.35+30,8));C=mix(C,[.09,.22,.36],.46*np.exp(-(dv/.34)**2)*fr);C=mix(C,np.asarray(tone)*.55,np.clip(cr,0,1)*.65)
        s.P=(P+N*(H*1.5+.10*vn-.11*cr)[...,None]).reshape(-1,3);s.N=N.reshape(-1,3);s.C=C.reshape(-1,3);s.F=gridfaces(nz,nt,False);s.X,s.Z,s.fr=X.ravel(),Z.ravel(),fr.ravel();q1=fbm(X*.8+11,Z*.8+17,5)-.47;q2=fbm(X*.8+61,Z*.8+37,6)-.47;U=.79*X-.61*Z+2.6*q1;W=.61*X+.79*Z+2.6*q2;s.nw=fbm(U*.50+40,W*.50+40,21).ravel();s.n2=fbm(U*1.7+40,W*1.7+40,22).ravel();s.m=mat('armskin',rough=.50,coat=.06,bump=.16,bscale=9,bdist=.03,attr=True)
    def at(s,x,z): i=np.argmin((s.P[:,0]-x)**2+(s.P[:,2]-z)**2+(s.fr<.2)*99);return s.P[i].copy(),s.N[i].copy()
    def bruise(s,c,R,k,stage,C=None):
        """colours with a bruise at c=(x,z), radius R, strength k; stage 0 purple, 1 green, 2 yellow"""
        C=s.C if C is None else C
        if k<=0:return C
        r=np.hypot(s.X-c[0],(s.Z-c[1])/1.3)/R+1.5*(s.nw-.47);m=sm(1.05,.30,r)*s.fr;co=sm(.75,.05,r+.5*(s.n2-.47));P0=mix(np.broadcast_to(V3(.40,.085,.165),(len(r),3)),[.095,.020,.095],co);P1=mix(np.broadcast_to(V3(.52,.34,.13),(len(r),3)),[.105,.25,.05],co*.95);P1=mix(P1,[.24,.10,.20],np.clip(co*1.4-.75,0,1)*.15);P2=mix(np.broadcast_to(V3(.84,.62,.20),(len(r),3)),[.80,.52,.05],co);a=min(max(stage,0),1);b=min(max(stage-1,0),1);Q=P0*(1-a)+P1*a;Q=Q*(1-b)+P2*b;return mix(C,Q,np.clip(m*k*(.92+.40*(s.n2-.47)),0,.96))
    def set(s,d=0.,C=None): return mesh('arm',s.P+s.N*np.reshape(d,(-1,1)) if np.ndim(d) else s.P,s.F,s.m,s.C if C is None else C)
