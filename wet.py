"""Realistic wet tissue for medical reels: soft light-soaked flesh with capillaries, cut tubes, a cut kidney, amber fluid, crystal stones."""
from props import *
def wet(name,sss=.35,scale=.12,rough=.30,cap=.55,cscale=1.3,fine=9.,bump=.35,bdist=.05,coat=.6,var=.22,capcol=(.30,.012,.02)):
    """vertex colour + blotches + thin branching capillaries; light goes into it (sss); shine broken up by noise so it looks moist, not plastic"""
    if name in MC:return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;N=n.new;I=n.get('Principled BSDF').inputs
    a=N('ShaderNodeVertexColor');a.layer_name='Col';r=N('ShaderNodeAttribute');r.attribute_name='rest'
    def noise(s,d=3,dist=0.): q=N('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;q.inputs['Distortion'].default_value=dist;L(r.outputs['Vector'],q.inputs['Vector']);return q
    def rng(x,a0,a1,b0,b1): q=N('ShaderNodeMapRange');[q.inputs[i+1].__setattr__('default_value',v) for i,v in enumerate((a0,a1,b0,b1))];L(x,q.inputs[0]);return q.outputs[0]
    def mixc(f,A,B,mode='MIX'):
        q=N('ShaderNodeMix');q.data_type='RGBA';q.blend_type=mode;L(f,q.inputs[0])
        for s,v in((6,A),(7,B)):
            if isinstance(v,tuple):q.inputs[s].default_value=(*v,1)
            else:L(v,q.inputs[s])
        return q.outputs[2]
    b=noise(cscale*1.1,3);c=mixc(rng(b.outputs[0],.35,.7,0,var*2),a.outputs[0],(.45,.10,.07),'MULTIPLY')
    if cap:                                                                      # capillaries: warped cell borders, thinned out by a second noise
        w=noise(cscale*1.6,1);vm=N('ShaderNodeVectorMath');vm.operation='MULTIPLY_ADD';L(w.outputs['Color'],vm.inputs[0]);vm.inputs[1].default_value=(.9/cscale,)*3;L(r.outputs['Vector'],vm.inputs[2])
        v=N('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=cscale;L(vm.outputs[0],v.inputs['Vector']);k=rng(v.outputs['Distance'],.0,.045,1,0);g=N('ShaderNodeMath');g.operation='MULTIPLY';L(k,g.inputs[0]);L(rng(noise(cscale*.8,0).outputs[0],.42,.62,0,cap),g.inputs[1]);c=mixc(g.outputs[0],c,capcol)
    L(c,I['Base Color']);f=noise(fine,3);L(rng(f.outputs[0],.3,.7,rough-.12,rough+.18),I['Roughness'])
    n.get('Principled BSDF').subsurface_method=os.environ.get('SSSM','BURLEY');I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.10;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.28,.16);I['Subsurface Scale'].default_value=scale
    h=N('ShaderNodeMath');h.operation='ADD';L(f.outputs[0],h.inputs[0]);g=noise(fine*3.5,1);q=N('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.35;L(g.outputs[0],q.inputs[0]);L(q.outputs[0],h.inputs[1])
    k=N('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=bdist;L(h.outputs[0],k.inputs['Height']);L(k.outputs[0],I['Normal']);L(k.outputs[0],I['Coat Normal']);return m
def liquid(name='urine',col=(1.,.62,.10),dens=.62,gloss=.9):
    """a sheet of clear coloured liquid; the vertex colour's alpha says where it is"""
    if name in MC:return MC[name]
    m=MC[name]=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;n.clear();N=n.new
    t=N('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*[1-dens*(1-c) for c in col],1);g=N('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.06;fr=N('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;q=N('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=gloss;L(fr.outputs[0],q.inputs[0])
    r=N('ShaderNodeAttribute');r.attribute_name='rest';z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.4;L(r.outputs['Vector'],z.inputs['Vector']);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.12;L(z.outputs[0],b.inputs['Height']);L(b.outputs[0],g.inputs['Normal']);L(b.outputs[0],fr.inputs['Normal'])
    e=N('ShaderNodeEmission');e.inputs[0].default_value=(*[c*c for c in col],1);e.inputs[1].default_value=.30;x0=N('ShaderNodeMixShader');x0.inputs[0].default_value=.22;L(t.outputs[0],x0.inputs[1]);L(e.outputs[0],x0.inputs[2])
    x=N('ShaderNodeMixShader');L(q.outputs[0],x.inputs[0]);L(x0.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);a=N('ShaderNodeVertexColor');a.layer_name='Col';y=N('ShaderNodeMixShader');c=N('ShaderNodeBsdfTransparent');L(a.outputs[1],y.inputs[0]);L(c.outputs[0],y.inputs[1]);L(x.outputs[0],y.inputs[2]);o=N('ShaderNodeOutputMaterial');L(y.outputs[0],o.inputs[0]);return m
# ---------- crystals and stones ----------
OCT=V3([1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,.72],[0,0,-.72]);OF=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]
def crystalmat(name='xtal',col=(.95,.72,.38),trans=.55,rough=.12,sss=0.): 
    m=mat(name,col,rough,coat=.6,trans=trans,ior=1.5,sss=sss,bump=.12,bscale=14,bdist=.02,attr=True);return m
def rots(n,r):
    q=r.normal(size=(n,4));q/=np.linalg.norm(q,axis=1)[:,None];w,x,y,z=q.T;return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(n,3,3)
def crystals(name,C,R,M,m,col): 
    """n envelope-shaped crystals (calcium oxalate dihydrate): centres, sizes, rotations"""
    n=len(C);v=np.einsum('nij,kj->nki',M,OCT)*np.reshape(R,(-1,1,1))+np.asarray(C)[:,None];v=v[:,np.array(OF).ravel()];f=np.arange(n*24).reshape(-1,3)
    return mesh(name,v,f,m,np.repeat(np.broadcast_to(col,(n,3)),24,0),smooth=False)
class Stone:
    """a rough brown kidney stone: a lumpy core covered in sharp crystals. radius about 1"""
    def __init__(s,name='stone',n=2600,seed=3,size=(.045,.15)):
        r=np.random.default_rng(seed);i=np.arange(n);z=1-2*(i+.5)/n;a=i*2.39996;d=np.stack([np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z],1);d+=r.normal(size=d.shape)*.05;d/=np.linalg.norm(d,axis=1)[:,None]
        w1,_=worley(a*0+d[:,0]*1.9+d[:,1]*.9+20,d[:,2]*1.9+d[:,1]*1.1+20,seed);lump=.70+.24*(n3(d*1.0+3,1.7,seed,3)-.3)+.17*np.sqrt(np.clip(1-w1**2,0,1));s.C=d*lump[:,None]*V3(1.,.92,1.16);s.R=(size[0]+(size[1]-size[0])*r.uniform(0,1,n)**2.2)*(.7+.6*n3(d+9,2.5,seed+3,2));s.M=rots(n,r);b=r.uniform(0,1,n)[:,None];dk=sm(.70,.92,lump)[:,None];s.col=(V3(.20,.060,.014)*(1-b)+V3(.74,.36,.09)*b)*(.30+.85*dk)
        s.name=name;s.m=mat('stonem',rough=.13,coat=1.,trans=.30,ior=1.5,sss=.20,bump=.25,bscale=26,bdist=.012,attr=True);s.o=crystals(name,s.C,s.R,s.M,s.m,s.col)
    def put(s,c,rot=(0,0,0),k=1.): put(s.o,c,rot,k)
# ---------- an opened tube (ureter), cut lengthways, open towards the camera (-y) ----------
class Tube:
    def __init__(s,name,z,path,th=.55,A=1.72,ni=230,seed=0,m=None,folds=7):
        """z: positions along the tube (top to bottom), path(z)->x"""
        s.name=name;s.z=np.asarray(z,float);s.x=path(s.z);s.n=len(z);s.th=th;s.sd=seed;s.k=folds
        a=np.r_[np.linspace(A-1.1,A,26),np.full(26,A),np.linspace(A,-A,ni),np.full(26,-A),np.linspace(-A,-A+1.1,26)];f=np.r_[np.ones(26),np.linspace(1,0,26),np.zeros(ni),np.linspace(0,1,26),np.ones(26)];s.a,s.f=a,f;s.na=len(a)
        dx=np.gradient(s.x,s.z);q=np.sqrt(1+dx*dx);s.Nx,s.Nz=1/q,-dx/q;s.Z,s.AA=np.meshgrid(s.z,a,indexing='ij');s.FF=np.broadcast_to(f,s.Z.shape);s.F=gridfaces(s.n,s.na);s.m=m or wet('ureter',cscale=.9,fine=5.5)
        Z,Q=s.Z,s.AA;s.ph=1.6*(fbm(Z*.22+7,Z*0+3,seed,3)-.45);s.fold=np.cos(s.k*(Q+s.ph))*.6+.4*np.cos((s.k*2+1)*(Q-.6*s.ph)+Z*.4);s.wr=fbm(Z*1.6+30,Q*2.2+30,seed+4)-.47;s.fib=fbm(Z*.9+40,s.FF*16+Q*3+9,seed+9,4);s.fat=worley(Z*2.0+30,s.FF*3.+Q*3+20,seed+2)[0]
    def rin(s,R,fold): return np.asarray(R)[:,None]*(1+fold*.16*s.fold+.10*s.wr*fold)
    def set(s,R,fold=1.,red=0.,th=None,stone=None,wetc=None):
        """R: inner radius at every z. red: inflammation at every z (0..1). stone: (z, radius) pushes the wall out"""
        fold=np.reshape(np.broadcast_to(fold,(s.n,)),(-1,1));r=s.rin(R,fold)
        if stone is not None: rs=np.sqrt(np.clip(stone[1]**2-(s.z-stone[0])**2,0,None))[:,None]+.02;k=9.;r=np.log(np.exp(k*r)+np.exp(k*rs))/k
        th=np.reshape(np.broadcast_to(s.th if th is None else th,(s.n,)),(-1,1));rr=r+s.FF*th+.05*s.FF*(1-s.FF)*4*(s.fib-.47)*2+.10*(s.FF>.99)*(s.fat-.4);Q=s.AA;off=rr*np.sin(Q)
        edge=(s.FF>0)&(np.abs(np.abs(Q)-np.abs(s.a).max())<1e-6);y=rr*np.cos(Q)-.05*edge*(s.fib-.47)*2
        P=np.stack([s.x[:,None]+off*s.Nx[:,None],y,s.Z+off*s.Nz[:,None]],-1)
        C=mix(np.broadcast_to(V3(.56,.115,.095),Q.shape+(3,)),[.80,.30,.23],np.clip(.5+.5*s.fold*fold,0,1)*.75);f=s.FF
        mus=mix(np.broadcast_to(V3(.40,.04,.04),Q.shape+(3,)),[.72,.17,.13],np.clip((s.fib-.25)*2.2,0,1));adv=mix(np.broadcast_to(V3(.88,.58,.30),Q.shape+(3,)),[.97,.76,.46],1-np.clip(s.fat,0,1));C=mix(C,[.90,.56,.48],sm(.02,.06,f));C=mix(C,mus,sm(.16,.22,f));C=mix(C,adv,sm(.78,.86,f))
        C=mix(C,[.50,.02,.025],np.broadcast_to(np.reshape(np.broadcast_to(red,(s.n,)),(-1,1)),Q.shape)*(1-.55*sm(.2,.8,f))*(.55+.7*np.clip(s.wr+.5,0,1)))
        s.r=r;return mesh(s.name,P,s.F,s.m,C)
    def fluid(s,R,on,y=-.05,name=None,m=None,nx=26,wave=0.,t=0.):
        """liquid between the walls; on: 0..1 at every z"""
        u=np.linspace(-1,1,nx);R=np.asarray(R)[:,None];off=R*u*1.02;yy=y+.10*u**2+wave*np.sin(s.z*1.7+3*t)[:,None]*(1-u**2)
        P=np.stack([s.x[:,None]+off*s.Nx[:,None],np.broadcast_to(yy,off.shape),s.z[:,None]+off*s.Nz[:,None]],-1);C=np.ones(P.shape[:2]+(4,));C[...,3]=np.reshape(np.broadcast_to(on,(s.n,)),(-1,1));o=mesh(name or s.name+'_fl',P,gridfaces(s.n,nx),m or liquid(),C);o.visible_shadow=False;return o
# ---------- a kidney cut in half, facing -y. about 11 units tall, hilum at +x ----------
def caps(x,z,L):
    d=None
    for (x0,z0,r0),(x1,z1,r1) in L:
        ux,uz=x1-x0,z1-z0;h=np.clip(((x-x0)*ux+(z-z0)*uz)/(ux*ux+uz*uz),0,1);q=np.hypot(x-x0-h*ux,z-z0-h*uz)-(r0+(r1-r0)*h);d=q if d is None else -np.log(np.exp(-7*d)+np.exp(-7*q))/7
    return d
class Kidney:
    A,B=3.05,5.4
    def __init__(s,name='kid',nu=640,nq=1300,ns=150,depth=2.5):
        s.name=name;s.nu,s.nq,s.ns=nu,nq,ns;q=np.linspace(0,TAU,nq+1);u=np.linspace(.004,1,nu);s.fk=.62+np.arange(8)*(TAU-1.24)/7
        s.U,s.Q=np.meshgrid(u,q,indexing='ij');s.X,s.Z=s.at(s.U,s.Q);U,Q,X,Z=s.U,s.Q,s.X,s.Z
        d=(Q[...,None]-s.fk);k=np.abs(d).argmin(-1);dq=np.take_along_axis(d,k[...,None],-1)[...,0];g=(U-.40)/.40;hw=.045+.255*np.clip(g,0,1)**.8;base=.80+.03*np.cos(dq*5)-.30*dq**2
        wob=.018*(fbm(X*1.3+20,Z*1.3+20,3)-.47)*2;s.py=sm(.030,-.012,np.abs(dq)+wob-hw)*sm(.385,.42,U)*sm(base+.018,base-.018,U+wob);s.dq=dq
        ray=fbm(dq/np.maximum(U,.2)*26+50,U*2.2+k*3,5,4);s.ray=ray;cor=fbm(X*3+30,Z*3+30,7,5);w1,w2=worley(X*6.5+40,Z*6.5+40,9);s.glo=np.exp(-(w1/.22)**2)*(1-s.py)*sm(.60,.75,U)
        C=mix(np.broadcast_to(V3(.40,.07,.045),X.shape+(3,)),[.60,.16,.09],np.clip((cor-.25)*1.9,0,1));C=mix(C,[.36,.03,.03],s.glo*.75)
        crt=np.clip((fbm(Q*60+9,U*3+9,13,3)-.42)*3,0,1)*sm(.80,.88,U);C=mix(C,[.78,.36,.24],crt*.28)
        P=mix(np.broadcast_to(V3(.28,.018,.03),X.shape+(3,)),[.64,.14,.12],np.clip((ray-.22)*2.0,0,1));P=mix(P,[.86,.48,.40],sm(.56,.42,U)*.7);C=mix(C,P,s.py)
        arc=np.exp(-((U-base-.012-wob)/.010)**2)*(np.abs(dq)<.30);C=mix(C,[.62,.01,.015],arc*.9);C=mix(C,[.90,.55,.44],sm(.982,.992,U));s.C0=C
        s.H=.05*(cor-.47)*(1-s.py)+.085*(ray-.47)*s.py+.05*s.py+.05*s.glo-.05*arc
        fl,_=worley(X*2.6+30,Z*2.6+30,21);s.fatc=mix(np.broadcast_to(V3(.88,.56,.22),X.shape+(3,)),[.98,.80,.50],np.clip(1-fl*1.2,0,1));s.fath=.16*np.sqrt(np.clip(1-fl**2,0,1))
        ang=np.linspace(0,2.5,ns+1)[1:];s.sa=ang[:,None];s.ox,s.oz=s.at(1.,q[None]);s.dep=depth;s.lum=.10*(fbm(np.cos(q)[None]*2+s.sa*.8+9,np.sin(q)[None]*2+s.sa+9,31,3)-.47);s.F=gridfaces(nu+ns,nq+1);s.m=wet('kidneym',cscale=1.0,fine=7,cap=.35,bump=.30,bdist=.05,sss=.28,scale=.10)
        s.sh=mix(np.broadcast_to(V3(.46,.095,.065),(ns,nq+1,3)),[.66,.20,.13],fbm(np.cos(q)[None]*3+s.sa*1.3+9,np.sin(q)[None]*3+s.sa+9,41));s.wob=.05*(fbm(X*2+11,Z*2+11,51)-.47)
        s.wr=fbm(X*1.2+60,Z*5+60,61,3)
    def at(s,u,q): R=1-.34*np.exp(-(np.angle(np.exp(1j*q))/.50)**2);return s.A*np.cos(q)*R*u,s.B*np.sin(q)*(1-.03*np.cos(q))*(.35+.65*R)*u
    def tree(s,p=0.):
        """pelvis and calyces as round-ended pipes; p: 0 normal .. 1 badly swollen"""
        g=1+.95*p;a=.17*g;L=[((.95,-.05,.50*g),(1.75,-.55,.44*g)),((1.75,-.55,.44*g),(2.9,-1.15,.30*g)),((.95,.1,.34*g),(.35,2.05,.24*g)),((.95,-.1,.34*g),(.35,-2.05,.24*g)),((.95,0,.30*g),(-.25,0,.22*g))];hub=[(.35,2.05),(.35,2.05),(-.05,1.2),(-.25,0),(-.25,0),(-.05,-1.2),(.35,-2.05),(.35,-2.05)]
        for f,h in zip(s.fk,hub): x,z=s.at(.415,np.array(f));L.append(((*h,a*1.1),(float(x),float(z),(.27+.12*p))))
        L+=[((.95,.1,.3*g),(-.05,1.2,.2*g)),((.95,-.1,.3*g),(-.05,-1.2,.2*g))];return L
    def set(s,p=0.,red=0.,level=None,t=0.,swell=None):
        """p: back-pressure, red: infection, level: fluid height (z)"""
        sw=1+.05*(p if swell is None else swell);d=caps(s.X,s.Z,s.tree(p))+s.wob;pyk=s.py*(1-sm(.0,-.25,d)*min(p*1.3,1));dd=np.where(pyk>.5,np.maximum(d,.10*pyk),d);cav=sm(.02,-.04,dd)
        q=np.clip(-dd/(.42+.25*p),0,1);depth=(1.0+.55*p)*np.sqrt(1-(1-q)**2);fat=sm(.40,.22,d)*(1-s.py)*(1-cav)*sm(.80,.66,s.U+.0*s.X)*(1-.45*p);hil=sm(.35,.55,s.X)*sm(1.7,1.1,np.abs(s.Z+.4));fat=np.maximum(fat,hil*(1-cav)*(1-s.py))
        C=mix(s.C0,s.fatc,fat);lin=np.exp(-((dd-.035)/.045)**2)*(1-.6*s.py);C=mix(C,[.93,.62,.55],lin*.9);muc=mix(np.broadcast_to(V3(.72,.27,.22),C.shape),[.90,.52,.44],np.clip((s.wr-.25)*1.7,0,1));C=mix(C,muc,cav)
        if red>0: C=mix(C,C*V3(1.15,.30,.28)+V3(.10,0,0),np.clip(red*(.55+.6*(s.wr)),0,1))
        Y=depth*cav+.05*cav*(s.wr-.4)*2-(s.H*(1-fat)+s.fath*fat)*(1-cav)-.07*lin;X,Z=s.X*sw,s.Z*sw
        c,sn=np.cos(s.sa),np.sin(s.sa);k=1+s.lum;dy=s.dep*sn*k;rim=Y[-1][None]*np.exp(-(s.sa/.5)**2);X2=s.ox*sw*(c*.98+.02)*k;Z2=s.oz*sw*(c*.98+.02)*k;ho=np.exp(-((s.sa)/.35)**2)*(cav[-1][None]>.5)
        sh=s.sh if red<=0 else mix(s.sh,[.62,.02,.02],np.full(s.sh.shape[:2],red*.6));C2=mix(sh,[.72,.27,.22],ho);P=np.concatenate([np.stack([X,Y,Z],-1),np.stack([X2,np.maximum(dy,rim),Z2],-1)]);o=mesh(s.name,P,s.F,s.m,np.concatenate([C,C2]))
        j=(slice(None,None,3),slice(None,None,3));a=sm(.03,-.03,d[j])*(1-s.py[j]*(1-min(p*1.3,1)))*(sm(level+.06,level-.06,s.Z[j]+.03*np.sin(s.X[j]*5+4*t)) if level is not None else 0);co=np.ones(a.shape+(4,));co[...,3]=a;yy=.16+0*a
        l=mesh(s.name+'_fl',np.stack([X[j],yy,Z[j]],-1),gridfaces(*a.shape),liquid(),co);l.visible_shadow=False;show(level is not None,l);return o
