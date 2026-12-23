"""Reel: how casinos catch loaded dice. A die is 2 units wide (about 2 cm). See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from props import *
from people import Person,Hand
CUT=[0,2.40,4.42,6.62,8.62,10.92,13.30,16.62,19.22,21.05,23.50,25.6]
STEEL=lambda:mat('steel',(.80,.82,.86),.24,metal=.9,coat=.3)
PIP={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(-1,1),(1,-1),(1,1)],5:[(-1,-1),(-1,1),(1,-1),(1,1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
FACE={6:((0,0,1),(1,0,0)),1:((0,0,-1),(1,0,0)),2:((0,-1,0),(1,0,0)),5:((0,1,0),(1,0,0)),3:((-1,0,0),(0,1,0)),4:((1,0,0),(0,1,0))}   # outward direction, first direction inside the face; opposite sides add up to 7
def bx(n,x,y,z,m,b=.04): o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2));return o
def fade(name,**k):
    """painted material whose fourth colour value makes it see-through"""
    if name in MC:return MC[name]
    m=mat(name,attr=True,**k);n=m.node_tree.nodes;a=n.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs[1],n.get('Principled BSDF').inputs['Alpha']);return m
class Die:
    """ivory die with a red one. hole: depth of the drilled hole behind the one; xray(k) fades it to glass"""
    def __init__(s,name='die',r=.17,n=88,pr=.205,sp=.50,dent=.085,hole=0.,base=(.90,.885,.84)):
        V=[];C=[];F=[];s.pip=[];u=np.linspace(-1,1,n);U,W=np.meshgrid(u,u,indexing='ij')
        for q,(k,(N,A)) in enumerate(FACE.items()):
            N,A=V3(*N),V3(*A);B=np.cross(N,A);p=N+U[...,None]*A+W[...,None]*B;c=np.clip(p,-(1-r),1-r);d=p-c;v=c+r*d/(np.linalg.norm(d,axis=-1,keepdims=True)+1e-9);R=pr*(1.45 if k==1 else 1.);ds=np.min([np.hypot(U-sp*a,W-sp*b) for a,b in PIP[k]],0);dp=(dent*(1.3 if k==1 else 1.))*np.sqrt(np.clip(1-(ds/R)**2,0,1))
            if hole and k==1:dp=hole*sm(.27,.245,ds)
            pk=sm(R,R-.025,ds);V.append((v-N*dp[...,None]).reshape(-1,3));C.append(mix(np.broadcast_to(V3(*base),U.shape+(3,)),[.74,.012,.015] if k==1 else [.012,.013,.02],pk).reshape(-1,3));s.pip.append(pk.ravel());F.append(gridfaces(n,n)+q*n*n)
        s.C=np.concatenate(C);s.pip=np.concatenate(s.pip);s.name=name;s.o=mesh(name,np.concatenate(V),np.concatenate(F),fade('ivory'+name,rough=.22,coat=.7),np.c_[s.C,np.ones(len(s.C))]);s.V=verts(s.o);s.k=0.
    def xray(s,k,a=.16,col=(.45,.80,1.)):
        """k=0 solid, k=1 glass with visible dots"""
        if abs(k-s.k)<1e-4:return
        s.k=k;al=lerp(np.ones(len(s.pip)),np.maximum(a,s.pip*.85),k);mesh(s.name,s.V,col=np.c_[mix(s.C,np.asarray(col),(1-s.pip)*k*.8),al]);s.o.visible_shadow=k<.5
    def put(s,M): s.o.matrix_world=M
def slug(name='slug',r=.235,L=.56,es=0.):
    """the hidden weight: a little metal cylinder along z"""
    return lathe(name,[(0,L/2),(r-.03,L/2),(r,L/2-.03),(r,-L/2+.03),(r-.03,-L/2),(0,-L/2)][::-1],mat(name+'m',(.42,.44,.50),.22,metal=.85,coat=.4,emit=(1.,.34,.04),es=es),40)
SL=Matrix.Translation((0,0,-.60))                         # where the weight sits inside the die (behind the one)
COR=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*.945
mx=lambda M:np.array(M)[:3,:3]
def roll(t,t0,t1,p0,p1,yaw=0.,turns=2.,hop=(1.9,.55),side=.8,base=0.):
    """a throw from p0 to p1 that comes to rest at t1 with the six on top"""
    p0,p1=V3(*p0),V3(*p1);p=min(max((t-t0)/(t1-t0),0),1);c=lerp(p0,p1,1-(1-p)**1.55);d=nrm((p1-p0)*V3(1,1,0));a=turns*TAU*(1-p)**1.45;R=Matrix.Rotation(-a,4,Vector((-d[1],d[0],0)))@Matrix.Rotation(side*math.sin(5*(1-p))*(1-p),4,Vector(tuple(d)))@Matrix.Rotation(yaw,4,'Z');low=-(mx(R)@COR.T)[2].min();T=(0,.44,.74,.91)
    h=p0[2]*(1-(p/T[1])**2) if p<T[1] else sum(H*4*q*(1-q) for H,q in((hop[0],(p-T[1])/(T[2]-T[1])),(hop[1],(p-T[2])/(T[3]-T[2]))) if 0<q<1);return Matrix.Translation((c[0],c[1],base+low+max(h,0)))@R
# ---------- casino ----------
def chip(name,col):
    p=[(0,.30),(1.32,.30),(1.36,.33),(1.90,.33),(1.97,.27),(1.97,.06),(1.90,0),(0,0)][::-1];p=sum([[tuple(lerp(a,b,q)) for q in np.linspace(0,1,7)[:-1]] for a,b in zip(p[:-1],p[1:])],[])+[p[-1]]
    def f(v): r=np.hypot(v[:,0],v[:,1]);a=np.arctan2(v[:,1],v[:,0]);C=np.broadcast_to(V3(*col),v.shape);C=mix(C,[.90,.89,.85],((np.cos(6*a)>.55)&(r>1.40))*1.);return mix(C,[.90,.89,.85],((np.abs(r-1.02)<.05)&(v[:,2]>.2))*1.)
    return lathe(name,p,mat('chipm',rough=.36,coat=.4,attr=True),144,f)
CH={}
def stack(x,y,n,c,seed=1):
    r=np.random.default_rng(seed);cs=dict(r=(.72,.03,.03),b=(.03,.16,.55),k=(.03,.03,.035),g=(.03,.42,.16),y=(.92,.55,.05),w=(.80,.80,.78));O=[]
    for i in range(n):
        k=c[i%len(c)];me=CH.get(k)
        if me is None:o0=chip('chip'+k,cs[k]);me=CH[k]=o0.data;show(False,o0)
        o=link(bpy.data.objects.new('st',me));o.matrix_world=Matrix.Translation((x+r.normal(0,.05),y+r.normal(0,.05),.335*i))@Matrix.Rotation(r.uniform(0,6),4,'Z');O.append(o)
    return O
def bokeh(n=26,y=(34,46),x=16,z=(3,30),seed=5,k=1.):
    r=np.random.default_rng(seed);cs=((1.,.66,.20),(1.,.25,.45),(.30,.75,1.),(1.,.45,.12),(.75,.35,1.));O=[]
    for i in range(n): c=i%len(cs);o=ball('bk%d'%i,(r.uniform(-x,x),r.uniform(*y),r.uniform(*z)),(r.uniform(.7,1.7),)*3,glow('bkm%d'%c,cs[c],1.0,.55*k,edge=.55),4);o.visible_shadow=False;O.append(o)
    return O
def casino(chips=True,top=(.36,.07,.20),low=(.07,.012,.06),lines=True,felt=(.012,.25,.115),back=True):
    world(top=top,low=low,k=.85,cy=.70);n=420;a=np.linspace(-34,34,n);X,Y=np.meshgrid(a,a,indexing='ij');C=mix(np.broadcast_to(V3(*felt),X.shape+(3,)),V3(*felt)*.68,fbm(X*.5+40,Y*.5+40,3))
    if lines:
        r=np.hypot(X-1.,Y-24);L=np.maximum.reduce([sm(.15,.09,np.abs(r-27.4)),sm(.15,.09,np.abs(r-22.6)),sm(.13,.08,np.abs(np.sin((np.arctan2(X-1.,24-Y))*5.5))*r/5.5)*(r>22.6)*(r<27.4)]);C=mix(C,[.86,.66,.22],L*.9)
    mesh('felt',np.stack([X,Y,0*X],-1),gridfaces(n,n),mat('feltm',rough=.92,bump=.5,bscale=16,bdist=.02,attr=True),C);u=np.linspace(-34,34,60);back and tubes('railt',[np.stack([u,0*u+15.5,0*u+.9],1)],[np.full(60,1.7)],mat('leath',(.16,.035,.02),.35,coat=.5,bump=.3,bscale=2.5,bdist=.05),20)
    if chips: stack(-6.8,8.2,9,'rrw',1);stack(-3.0,10.6,12,'kky',2);stack(7.0,8.6,7,'bbw',3);stack(10.6,11.2,13,'gyg',4);stack(-10.8,11.5,14,'yrr',5)
    if back:bokeh()
def lights(k=1.,c=(0,0,1)): return [light((-10,-14,17),c,3000*k,6),light((11,-11,7),c,1000*k,8,(1,.86,.74)),light((2,13,16),c,2400*k,7,(.85,.88,1))]
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
# ---------- shots ----------
def A_():                                               # rigged to roll a six
    casino();lights();d=Die();h=Hand('R',name='ha');P=dict(yaw=.42,turns=2.6,hop=(2.6,.6));t0,t1=.18,1.62;p0,p1=(-2.4,15.,9.5),(.15,0,0)
    def fr(t):
        k=S(.0,.35,t);o=V3(-2.4,18.5-2.5*k,12.6-1.2*k);h.set(o,(0.05,-1,-.35+.5*k),(0,.25,1),curl=(lerp(.62,.10,k),)*4,thumb=(.5*(1-k)+.1,.4*(1-k)),scale=9.5);show(t<.8,h.o);d.put(Matrix.Translation(tuple(V3(-2.3,14.6,10.2)))@Matrix.Rotation(3*t,4,'X') if t<t0 else roll(t,t0,t1,p0,p1,**P));j=shake(t,((t0+.44*(t1-t0),1.),(t0+.74*(t1-t0),.5),(t1-.1,.25)),.20);u=S(.1,1.55,t);w=S(1.4,2.4,t);look(lerp(lerp((-2.5,-13.5,3.2),(-1.2,-9.6,8.2),u),(.6,-6.4,8.6),w)+V3(j,0,j),lerp(lerp((-1.,6,4.2),(.05,.3,1.3),u),(.15,0,1.15),w),50,t,.004,roll=lerp(-.12,.10,S(0,2.4,t)))
    return fr
def forceps(name,c,d,g):
    """steel tweezers: tips at c, handle towards -d, tips g apart"""
    u=np.linspace(0,1,40);R=rotto(d,(0,.2,1))[0];Q=[]
    for sg in(1,-1):
        p=np.stack([lerp(-11,.15,u),0*u,sg*np.interp(u,[0,.35,.75,.93,1],[.05,.95,1.05,g+.08,g])],1)
        for _ in range(8):p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
        Q.append(np.asarray(c)+p@R.T)
    return tubes(name,Q,[np.interp(u,[0,.1,.6,1],[.16,.24,.19,.085])]*2,STEEL(),14)
def B_():                                               # a tiny weight behind the one
    world(top=(.42,.10,.50),low=(.08,.015,.16));lights(.95,(0,0,0));d=Die(hole=.92);s=slug();lid=lathe('lid',[(0,.05),(.20,.05),(.285,.02),(.285,-.06),(0,-.06)][::-1],mat('lidm',(.74,.012,.015),.22,coat=.7),48);Q=Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Identity(4);O=Matrix.Rotation(.20,4,'X')
    def fr(t):
        # the one looks at the camera, a little to the right
        M=Matrix.Rotation(-.55+.35*S(2.4,4.4,t),4,'Z')@O@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Rotation(math.pi/2,4,'Z');j=.05*math.exp(-9*max(t-4.02,0))*math.sin(60*(t-4.02))*(t>4.02);M=Matrix.Translation((0,j,0))@M;d.put(M);op=S(2.45,2.75,t)-S(3.80,4.02,t);lid.matrix_world=M@Matrix.Translation((-1.5*op,1.1*op,-.965-1.3*math.sin(math.pi/2*op)))@Matrix.Rotation(2.2*op,4,'Y')@Matrix.Rotation(math.pi,4,'X');q=1-S(2.72,3.52,t);z=lerp(-.52,-5.2,q**1.2);s.matrix_world=M@Matrix.Translation((.8*q,1.1*q,z));c=np.array((M@Matrix.Translation((.8*q,1.1*q,z-.22))).translation);dr=np.array(M.to_3x3()@Vector((-.10,-.42,1.)));out=S(3.50,3.95,t);f=forceps('fc',c-nrm(dr)*7*out**1.4,dr,.235+.30*S(3.40,3.52,t));k=S(4.06,4.30,t);d.xray(k,.14);tint(MC['slugm'],es=2.4*k*(1+.3*math.sin(20*t)));u=S(2.4,4.42,t);look(lerp((1.4,-11.5,2.2),(-.6,-7.0,.8),u),lerp((0,0,-.1),(.05,0,0),u),50,t,.005,roll=lerp(.09,-.06,u))
    return fr
def C_():                                               # the heavy side keeps landing on the bottom
    casino(False,top=(.09,.24,.50),low=(.012,.04,.13),lines=False,felt=(.010,.05,.15),back=False);lights(.8);d=Die();s=slug(es=2.2);d.xray(1,.24,(.55,.85,1.));gl=ball('sg',(0,0,0),.75,glow('sgm',(1.,.42,.06),1.5,.75,edge=1.7),4);gl.visible_shadow=False;b1=np.array([.30,1.,.10]);r=np.random.default_rng(4)
    def fr(t):
        # starts on the wrong side with the weight on top, then keeps tipping over until the weight is below
        a=math.pi*(1-S(4.55,5.55,t)**1.25)+(-.62*math.exp(-3.4*(t-5.55))*math.sin(8.6*(t-5.55)) if t>5.55 else 0);x=1.9*(1-S(4.45,5.60,t))-(1.05*math.exp(-3.4*max(t-5.55,0))*math.sin(8.6*max(t-5.55,0))*.55);R=Matrix.Rotation(a,4,'Y')@Matrix.Rotation(.40,4,'Z');low=-(mx(R)@COR.T)[2].min();M=Matrix.Translation((x,0,low))@R;d.put(M);s.matrix_world=M@SL;w=np.array((M@SL).translation);gl.location=tuple(w);setalpha(MC['sgm'],.6+.18*math.sin(9*t));k=spring(5.72,t,.4,13);o=arrow('dn',(w[0],-1.6,w[2]-.25-.10*math.sin(9*t)),(0,-1),1.25*max(k,.01),.17*max(k,.01));show(False,o);j=shake(t,((5.40,.8),),.10);u=S(4.4,6.6,t);look(lerp((3.6,-10.6,3.6),(-2.6,-9.0,2.6),u)+V3(j,0,j),lerp((.8,0,1.15),(-.25,0,1.0),u),50,t,.005,roll=lerp(-.08,.07,u))
    return fr
HITS=(6.94,7.32,7.72,8.08)
def D_():                                               # and six keeps coming up
    casino();lights();P=[(-1.9,1.9),(1.75,2.5),(-1.35,-1.5),(2.0,-1.1)];D=[Die('d%d'%i,n=64) for i in range(4)];F=[(-9,9),(9,10),(-10,2),(10,3)]
    def fr(t):
        for i,(o,p,f,h) in enumerate(zip(D,P,F,HITS)): t0=h-.62;o.put(roll(t,t0,h+.28,(f[0],f[1],6.5),(p[0],p[1],0),(.35,-.5,.9,-.2)[i],1.6,(1.1,.25),.6));show(t>t0,o.o)
        j=shake(t,[(h-.22,1.) for h in HITS],.13);u=S(6.6,8.6,t);look(lerp((-2.2,-12.5,16.5),(1.6,-9.2,15.2),u)+V3(j,0,j),lerp((0,1.2,.6),(.15,.40,.6),u),50,t,.004,roll=lerp(.10,-.08,u))
    return fr
# ---------- glass of salt water ----------
WL=6.3
class Tumbler:
    def __init__(s):
        g=[(0,0),(3.10,0),(3.25,.12),(3.62,8.55),(3.56,8.66),(3.46,8.55),(3.10,.55),(0,.50)];s.g=lathe('gl',g,glass('glm',(.92,.98,1.),.10,.42),128);s.g.visible_shadow=False;R=lambda z:3.10+(z-.55)*.36/8.0-.02;s.R=R(WL);z=np.linspace(.56,WL,20);s.w=lathe('wat',[(0,.56)]+[(R(q),q) for q in z],glass('watm',(.22,.70,.95),.55,.30),128);s.w.visible_shadow=False;nr,nt=60,96;s.r,s.t=np.meshgrid(np.linspace(0,1,nr),np.linspace(0,TAU,nt,endpoint=False),indexing='ij');s.F=np.concatenate([gridfaces(nr,nt),np.stack([np.arange(nr-1)*nt+nt-1,np.arange(1,nr)*nt+nt-1,np.arange(1,nr)*nt,np.arange(nr-1)*nt],-1)]);s.m=glass('sur',(.60,.90,1.),.22,.30);[n for n in s.m.node_tree.nodes if n.type=='BSDF_GLOSSY'][0].inputs[0].default_value=(.20,.27,.33,1);s.surf(0,[])
    def surf(s,t,hits,amb=.02):
        """rings on the water. hits: (time, x, y, strength)"""
        X,Y=s.R*s.r*np.cos(s.t),s.R*s.r*np.sin(s.t);Z=WL+amb*np.sin(2.1*X+3*t)*np.cos(1.7*Y-2.3*t)
        for h,x,y,k in hits:
            a=t-h
            if a>0:d=np.hypot(X-x,Y-y);Z=Z+k*np.exp(-1.7*a)*np.sin(5.2*d-13*a)*np.exp(-((d-2.6*a)/1.5)**2)
        o=mesh('surf',np.stack([X,Y,Z],-1),s.F,s.m);o.visible_shadow=False
class Bubbles:
    def __init__(s,n=60,seed=3,name='bub'): r=np.random.default_rng(seed);s.n=n;s.s=Swarm(name,n,glass(name+'m',(.9,1,1),.0,.55),sub=2);s.s.o.visible_shadow=False;s.p=np.stack([r.normal(0,1.0,n),r.normal(0,1.0,n),r.uniform(0,1,n)],1);s.z=r.uniform(.04,.13,n);s.t0=r.uniform(0,.5,n);s.v=r.uniform(1.8,3.6,n)
    def set(s,t,h,deep=3.4): a=np.clip(t-h-s.t0,0,None);z=WL-.1-deep*(1-s.p[:,2]*.6)+s.v*a;s.s.set(np.stack([s.p[:,0]+.10*np.sin(9*a+s.v*7),s.p[:,1],z],1),s.z*(a>0)*(z<WL-.05)+1e-5);show(h<t<h+2.2,s.s.o)
class Splash:
    def __init__(s,n=70,seed=6): r=np.random.default_rng(seed);s.n=n;a=r.uniform(0,TAU,n);k=r.uniform(.5,1,n);s.v=np.stack([2.6*np.cos(a)*k,2.6*np.sin(a)*k,r.uniform(3.,8.5,n)],1);s.z=r.uniform(.05,.17,n);s.p=np.stack([np.cos(a),np.sin(a),0*a],1);s.s=Swarm('spl',n,glass('splm',(.55,.88,1.),.25,.55),sub=2);s.s.o.visible_shadow=False
    def set(s,t,h): a=max(t-h,0);c=s.p+V3(0,0,WL)+s.v*a+V3(0,0,-8.5)*a*a;s.s.set(c,s.z*(c[:,2]>WL-.2)*(a>0)+1e-5);show(0<a<1.1,s.s.o)
def bar():
    world(top=(.08,.34,.56),low=(.015,.07,.20),k=.95);light((-11,-15,20),(0,0,5),3900,6);light((12,-12,9),(0,0,5),1300,8,(1,.86,.72));light((2,13,18),(0,0,5),3000,7,(.85,.92,1));bokeh(24,(26,40),17,(1,34),9,.8);n=200;a=np.linspace(-34,34,n);X,Y=np.meshgrid(a,a,indexing='ij');mesh('felt',np.stack([X,Y,0*X],-1),gridfaces(n,n),mat('barm',rough=.35,coat=.4,attr=True),mix(np.broadcast_to(V3(.05,.30,.52),X.shape+(3,)),[.03,.22,.42],fbm(X*.5+40,Y*.5+40,3)));stack(-8.6,7.5,8,'rrw',1);stack(8.6,8.0,11,'kky',2)
def E_():                                               # an easy way to catch it
    bar();T=Tumbler();gs=[T.g,T.w,bpy.data.objects['surf']];n=420;r=np.random.default_rng(5);gr=Swarm('salt',n,mat('saltm',(.92,.93,.95),.35,coat=.3,emit=(1,1,1),es=.12),np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);gr.o.visible_shadow=False;ph=r.uniform(9.45,10.95,n);jx=r.normal(0,.22,(n,2));M0=rotto(r.normal(size=(n,3)));sz=r.uniform(.035,.07,n);sk=[lathe('shb',[(0,-5.0),(1.35,-5.0),(1.5,-4.85),(1.15,1.3),(1.1,1.4),(0,1.4)],glass('shbm',(.92,.97,1),.05,.5),64),lathe('shs',[(0,-4.8),(1.34,-4.8),(1.06,1.2),(0,1.2)],mat('saltb',(.90,.90,.92),.7),48),lathe('shc',[(1.18,1.2),(1.25,1.3),(1.22,1.9),(.95,2.35),(.45,2.55),(0,2.6)],STEEL(),64)];sg=group('shk',sk);h=Hand('R',name='ha')
    def fr(t):
        k=1-S(8.6,9.24,t)**1.8;b=.0 if t<9.24 else .35*math.exp(-8*(t-9.24))*abs(math.sin(16*(t-9.24)))
        for o in gs:o.location=(0,0,9*k+b)
        T.surf(t,((9.24,0,0,.16),(9.95,0,0,.06),(10.4,.3,0,.06)));q=S(9.0,9.45,t)-S(10.75,10.95,t)*.0;w=.16*math.sin(24*t)*S(9.4,9.6,t);A=Matrix.Translation((lerp(7.5,2.1,q)+w,-.2,lerp(18,12.6,q)+.5*w))@Matrix.Rotation(-math.radians(lerp(40,128,S(9.05,9.5,t))),4,'Y');sg.matrix_world=A;c=np.array((A@Matrix.Translation((0,0,-4.1))).translation);ax=mx(A)@V3(0,0,1);up=nrm(V3(.25,.25,1)-ax*(V3(.25,.25,1)@ax));fx=np.cross(ax,up);fx=fx if fx[1]<0 else -fx;h.set(c+up*2.05-fx*.35,fx+.05*ax,up,curl=(.50,.52,.54,.58),thumb=(.75,.55),scale=8.6);tip=np.array((A@Matrix.Translation((0,0,2.6))).translation);a=np.clip(t-ph,0,None);z=tip[2]-1.5*a-15.*a*a;tw=(-1.5+math.sqrt(2.25+60*max(tip[2]-WL,.1)))/30;inw=a>tw;zz=np.where(inw,WL-1.5*(a-tw)-.0,z);C=np.stack([tip[0]*(1-.0)+jx[:,0]*(1+1.6*a)+np.where(inw,.25*np.sin(5*a+ph*40),0)-1.4*np.minimum(a,tw),tip[1]+jx[:,1]*(1+1.6*a),zz],1);gr.set(C,sz*(a>0)*np.where(inw,np.clip(1-(a-tw)/1.4,0,1),1)+1e-5,M0);show(t>9.4,gr.o);j=shake(t,((9.24,1.),),.16);u=S(8.6,10.9,t);look(lerp((-6.5,-24,11.5),(3.6,-20.5,12.6),u)+V3(j,0,j),lerp((0,0,6.6),(.5,0,7.8),u),50,t,.005,roll=lerp(-.08,.07,u))
    return fr
class Finger1(Hand):
    """a hand whose index finger flicks something; tip(target) puts the fingertip there"""
    def __init__(s,**k): super().__init__('R',**k);b='finger2-3.R';s.i=np.argmin(np.linalg.norm(s.h.V-(s.h.tail[b]+.02*s.h.dir(b)),axis=1))
    def tip(s,p,x,z,curl=(.06,.70,.78,.84),thumb=(.7,.5),scale=9.0): a=dict(x=x,z=z,curl=curl,thumb=thumb,scale=scale);s.set((0,0,0),**a);return s.set(np.asarray(p)-s.v[s.i],**a)
def upright(a):
    """angle after a flick: turns over once and swings back, because the weight pulls the one down"""
    return TAU*(1-math.exp(-3.1*a)*math.cos(5.2*a)) if a>0 else 0.
FL=(12.60,13.98,14.92)
def turn(t,yaw=.5):
    a=0.;
    for i,h in enumerate(FL):
        if t>=h:a=upright(t-h);q=i
    ax=((1,.25,0),(.35,1,0),(1,-.5,0))[q if t>=FL[0] else 0];return Matrix.Rotation(a,4,Vector(ax))@Matrix.Rotation(yaw+.10*math.sin(1.3*t),4,'Z')
def F_():                                               # drop it in salt water and give it a spin
    bar();T=Tumbler();d=Die();b=Bubbles(80);sp=Splash();h=Finger1(name='ha');H=11.42
    def fr(t):
        if t<H:q=(t-10.92)/(H-10.92);z=lerp(18.,WL+.6,q**1.8);R=Matrix.Rotation(3.8*(t-10.9)+2.2,4,Vector((1,.4,.2)))
        else: a=t-H;z=WL-.70-2.6*math.exp(-2.6*a)*math.sin(min(3.6*a,math.pi*1.0)) if 3.6*a<math.pi else WL-.70-.20*math.exp(-1.6*(a-.87))*math.sin(5*(a-.87));m=S(H,12.25,t);R=turn(t)@Matrix.Rotation((1-m)**1.5*(3.8*.5+2.2),4,Vector((1,.4,.2)))
        z+=.05*math.sin(3.1*t)*(t>H);d.put(Matrix.Translation((0,0,z))@R);T.surf(t,((H,0,0,.34),(FL[0],.4,-.3,.13)));b.set(t,H+.05);sp.set(t,H);w=S(12.15,12.55,t)-S(12.66,13.0,t);fl=S(12.55,12.66,t);h.tip(V3(2.2,-.4,WL+3.8)*(1-w)*2.2+V3(1.15-1.5*fl,-.55,WL+.10-.35*fl)*1.,(-.55,.10,-.83),(.80,-.25,.55));show(t>12.1,h.o);j=shake(t,((H,.8),),.10);u=S(10.9,12.3,t);v=S(12.0,13.3,t);look(lerp(lerp((4.6,-21,12.5),(1.0,-17.5,13.5),u),(-1.6,-13.6,14.6),v)+V3(j,0,j),lerp(lerp((0,0,8.2),(0,0,6.2),u),(.1,0,5.9),v),50,t,.005,roll=lerp(.09,-.05,S(10.9,13.3,t)))
    return fr
def G_():                                               # the same number keeps floating to the top
    bar();T=Tumbler();d=Die();s=slug(es=0.);h=Finger1(name='ha');gl=ball('sg',(0,0,0),.9,glow('sgm',(1.,.16,.04),1.5,.0,edge=1.7),4);gl.visible_shadow=False;L=15.86;rg=lathe('rg',[(1+.022*math.cos(q),.022*math.sin(q)) for q in np.linspace(0,TAU,9)],glow('rgm',(1.,.12,.05),1.5,1.),96);rg.visible_shadow=False
    def fr(t):
        z=WL-.70+.06*math.sin(3.1*t)+sum(-.45*math.exp(-3*(t-q))*math.sin(6*(t-q)) for q in FL if t>q);M=Matrix.Translation((.05*math.sin(1.7*t),0,z))@turn(t);d.put(M);k=S(L,L+.18,t);d.xray(k,.34,(1.,.62,.58));s.matrix_world=M@SL;show(k>0,s);tint(MC['slugm'],es=2.6*k);gl.location=tuple((M@SL).translation);setalpha(MC['sgm'],1.*k*(1+.2*math.sin(16*t)));show(k>0,gl);T.surf(t,[(q,.4,-.3,.11) for q in FL]+[(L,0,0,.10)]);f=None
        for q in FL[1:]:
            if q-.42<t<q+.42:f=q
        if f: w=S(f-.40,f-.04,t)-S(f+.07,f+.40,t);fl=S(f-.04,f+.07,t);h.tip(V3(2.4,-.6,WL+4.2)*(1-w)*2.2+V3(1.15-1.5*fl,-.55,WL+.12-.35*fl),(-.55,.10,-.83),(.80,-.25,.55))
        show(f is not None,h.o);a=(t-L)%.45 if t>L else 0;rg.matrix_world=Matrix.Translation((0,0,WL+.12))@Matrix.Scale(1.5+4.2*a,4);setalpha(MC['rgm'],max(0,1-a/.45));show(t>L,rg);j=shake(t,((L,.8),),.10);u=S(13.3,15.6,t);v=S(15.6,16.3,t);look(lerp(lerp((-2.4,-12.6,15.0),(2.6,-11.2,14.6),u),(.8,-8.6,11.6),v)+V3(j,0,j),lerp(lerp((0,0,5.8),(0,0,5.7),u),(0,0,5.2),v),50,t,.005,roll=lerp(-.07,.07,S(13.3,16.6,t)))
    return fr
# ---------- casino dice ----------
def redglass():
    if 'rgl' in MC:return MC['rgl']
    m=MC['rgl']=bpy.data.materials.new('rgl');m.use_nodes=True;I=m.node_tree.nodes.get('Principled BSDF').inputs;I['Base Color'].default_value=(.93,.035,.045,1);I['Transmission Weight'].default_value=1;I['Roughness'].default_value=.0;I['IOR'].default_value=1.40;return m
class Clear:
    """transparent casino die with sharp edges and flat white dots"""
    n=0
    def __init__(s,sp=.50,pr=.185):
        i=Clear.n;Clear.n+=1;s.b=rbox('cd%d'%i,(2,2,2),.045,redglass(),3);s.b.visible_shadow=False;C=[];M=[]
        for k,(N,A) in FACE.items():
            N,A=V3(*N),V3(*A);B=np.cross(N,A)
            for a,b in PIP[k]:C.append(N*.962+sp*(a*A+b*B));M.append(np.stack([A,B,N],1))
        a=np.linspace(0,TAU,28,endpoint=False);v=np.r_[np.c_[np.cos(a),np.sin(a),0*a+1],np.c_[np.cos(a),np.sin(a),0*a-1]];q=np.arange(28);f=[tuple(q),tuple(q[::-1]+28)]+[(int(x),int(x+28),int((x+1)%28+28),int((x+1)%28)) for x in q];me=bpy.data.meshes.new('cp%d'%i);V=np.concatenate([(m@(v*V3(pr,pr,.045)).T).T+c for c,m in zip(C,M)]);F=[tuple(int(x)+j*56 for x in g) for j in range(len(C)) for g in f];me.from_pydata(V.tolist(),[],F);me.update();s.p=link(bpy.data.objects.new('cp%d'%i,me));me.materials.append(mat('pipw',(.92,.92,.90),.25,coat=.6,emit=(1,.95,.93),es=.10));s.p.visible_shadow=False
        rr,tt=np.meshgrid(np.linspace(0,1,24),np.linspace(0,TAU,49),indexing='ij');s.g=mesh('ca%d'%i,np.stack([rr*np.cos(tt),rr*np.sin(tt),0*rr],-1),gridfaces(24,49),glow('cam',(1.,.05,.05),.75,1.,attr=True),np.stack([0*rr+1.,0*rr+.05,0*rr+.05,.62*np.exp(-(rr/.42)**2)*(1-rr)],-1));s.g.visible_shadow=False
    def put(s,M,caustic=True): s.b.matrix_world=M;s.p.matrix_world=M;c=M.translation;s.g.matrix_world=Matrix.Translation((c[0]+.7,c[1]+.5,.02))@Matrix.Diagonal((3.4,3.0,1,1));show(caustic,s.g)
def deep(): sc.cycles.max_bounces=8;sc.cycles.transmission_bounces=8;sc.cycles.glossy_bounces=4
def H_():                                               # that is why casino dice are see-through
    casino();deep();lights();a,b=Clear(),Clear();be=light((-3,7,9),(0,0,1),1800,2.5,(1,.9,.8))
    def fr(t):
        a.put(roll(t,16.35,18.05,(-7,9,6.),(-1.15,-.1,0),.62,1.7,(1.5,.4)));b.put(roll(t,16.50,18.35,(8,10,7.),(1.45,1.1,0),-.35,1.9,(1.7,.4)));j=shake(t,((17.1,.8),(17.32,.8)),.12);u=S(16.6,18.3,t);v=S(18.0,19.25,t);look(lerp(lerp((-4.6,-13.5,5.4),(3.6,-11.5,7.0),u),(-.6,-9.4,6.2),v)+V3(j,0,j),lerp(lerp((-.4,2.0,2.2),(.1,.5,1.0),u),(.05,.35,.9),v),50,t,.004,roll=lerp(-.10,.09,S(16.6,19.2,t)))
    return fr
def I_():                                               # nowhere to hide a weight
    world(top=(.50,.80,.92),low=(.10,.38,.60));deep();light((-9,-14,13),(0,0,0),2600,6);light((11,-10,2),(0,0,0),1000,8,(1,.9,.8));light((0,9,5),(0,0,0),2600,5);d=Clear();show(False,d.g);s=slug();T=20.42
    def fr(t):
        M=Matrix.Translation((0,0,.10*math.sin(2*t)))@Matrix.Rotation(.45+.55*(t-19.2),4,'Z')@Matrix.Rotation(.42,4,'X')@Matrix.Rotation(.25,4,'Y');d.put(M,False);q=1-S(19.35,19.98,t);w=M@Vector((0,0,-.45));c=V3(*w)+V3(5.5,-3.5,2.2)*q**1.3;wg=.12*math.sin(15*t)*S(19.98,20.1,t)*(t<T);s.matrix_world=Matrix.Translation((c[0]+wg,c[1],c[2]+.6*wg))@Matrix.Rotation(.9+2*q,4,'Y')@Matrix.Rotation(.5,4,'X');tint(MC['slugm'],es=1.7*S(T,T+.1,t));k=S(T,T+.13,t);cross('no',(0,-2.6,-.1),.25,k);j=shake(t,((T+.1,1.),),.14);u=S(19.2,21.05,t);look(lerp((3.4,-9.6,2.6),(-1.8,-8.6,1.6),u)+V3(j,0,j),lerp((.3,0,.2),(0,0,0),u),50,t,.005,roll=lerp(.09,-.06,u))
    return fr
ST=(22.42,22.90,23.36)
def J_():                                               # they mark every single one
    world(top=(.10,.50,.62),low=(.015,.15,.26));deep();light((-9,-14,15),(0,0,1),3000,6);light((11,-10,6),(0,0,1),1000,8,(1,.88,.76));light((0,12,13),(0,0,1),2600,7,(.85,.92,1));n=9;P=3.3;D=[Clear() for _ in range(n)];dk=mat('dk',(.07,.08,.10),.35,metal=.5,coat=.4);bx('tr',(-40,40),(-1.7,1.7),(-.6,0),dk,.08);bx('t1',(-40,40),(-1.9,-1.55),(-.6,.35),mat('ylw',(.95,.60,.04),.35,coat=.4),.06);bx('t2',(-40,40),(1.55,1.9),(-.6,.35),mat('ylw',(.95,.60,.04),.35,coat=.4),.06);bx('ar',(-1.1,1.1),(2.2,4.4),(-.6,11),dk,.2);bx('ar2',(-1.3,1.3),(-1.3,4.4),(8.4,11),mat('hs',(.80,.06,.04),.35,coat=.5),.25);ps=lathe('pst',[(0,0),(.42,0),(.50,.05),(.50,.18),(.62,.24),(.62,1.3),(.34,1.45),(.34,7.4),(0,7.4)],STEEL(),64);mk=[]
    for i in range(n):
        q=np.linspace(0,TAU,60);R=[np.stack([.62*np.cos(q),.62*np.sin(q),0*q],1)]+[np.stack([np.linspace(-.44,.44,60),sg*np.linspace(-.44,.44,60),0*q],1) for sg in(1,-1)];o=tubes('mk%d'%i,R,[np.full(60,.055)]*3,mat('mkm',(.95,.95,.93),.5,emit=(1,1,1),es=.55),8);o.scale=(1,1,.35);o.visible_shadow=False;mk.append(o)
    n2=60;ch=Dust(n2,4,mat('dstm',(.98,.70,.70),.5),.06,'cdu');ch.s.o.visible_shadow=False
    def fr(t):
        sh=sum(S(a+.14,a+.40,t) for a in ST[:-1])+S(21.1,21.9,t);x0=-P*(sh-1)+0;dn=max([max(0,1-abs(t-a)/.11)**.6 if t<a else max(0,1-(t-a)/.16) for a in ST]);z=lerp(3.7,2.02,dn);ps.location=(0,0,z);j=shake(t,[(a,1.) for a in ST],.10)
        for i,(d,o) in enumerate(zip(D,mk)): x=x0+(i-3)*P;d.put(Matrix.Translation((x,0,1))@Matrix.Rotation(((i*7)%4)*math.pi/2,4,'Z')@Matrix.Rotation(((i*3)%4)*math.pi/2,4,'X'),False);o.location=(x,0,2.012);k=i-3;done=(k<0) or (k<3 and t>=ST[k]);show(done,o)
        h=[a for a in ST if t>=a];ch.set(np.tile(V3(0,-.2,2.1),(n2,1)),np.full(n2,t-h[-1]) if h else np.zeros(n2),.55,(0,-1.2,2.2),2.6,7.);u=S(21.0,23.5,t);look(lerp((-6.4,-14.5,8.6),(4.2,-10.2,7.4),u)+V3(j,0,j),lerp((-1.2,0,2.4),(-.3,0,2.0),u),50,t,.004,roll=lerp(-.10,.08,u))
    return fr
def shades(p):
    """dark sunglasses"""
    p.specs((.02,.02,.022));e=p.h.head['eye.L']
    for q in(-1,1): o=ball(p.n+'ls%d'%q,(0,0,0),(.25,.03,.235),mat('lens',(.008,.008,.012),.06,coat=1.),4);v=verts(o)+V3(q*(e[0]+.02),e[1]-.43,e[2]-.03);mesh(p.n+'ls%d'%q,v);p.rigid.append((o,V3(0,0,0),'head'))
    return p
def K_():                                               # nobody can sneak it back in (1 unit = 10 cm)
    world(top=(.36,.07,.20),low=(.07,.012,.06),k=.85,cy=.70);deep();light((-8,-13,21),(0,0,10),3000,6);light((10,-10,12),(0,0,10),1000,8,(1,.86,.74));light((1,11,20),(0,0,11),1900,6,(.85,.88,1));bokeh(26,(16,26),13,(6,26),5,.9);n=260;a=np.linspace(-14,14,n);X,Y=np.meshgrid(a,np.linspace(-10,1.55,n),indexing='ij');r=np.hypot(X,Y-8);C=mix(np.broadcast_to(V3(.012,.25,.115),X.shape+(3,)),[.008,.17,.08],fbm(X*2+40,Y*2+40,3));C=mix(C,[.86,.66,.22],np.maximum(sm(.05,.03,np.abs(r-8.9)),sm(.05,.03,np.abs(r-10.6)))*.9);mesh('felt',np.stack([X,Y,0*X+8.6],-1),gridfaces(n,n),mat('feltm',rough=.92,bump=.4,bscale=60,bdist=.006,attr=True),C);u=np.linspace(-14,14,40);tubes('railt',[np.stack([u,0*u+1.75,0*u+8.62],1)],[np.full(40,.30)],mat('leath',(.16,.035,.02),.35,coat=.5),20)
    for i,(x,y,k,c) in enumerate(((-1.75,.55,8,'rrw'),(1.85,.75,11,'kky'),(2.45,.25,6,'bbw'))):
        for o in stack(0,0,k,c,i):o.matrix_world=Matrix.Translation((x,y,8.6))@Matrix.Scale(.17,4)@o.matrix_world
    p=shades(Person('snk','male',hair='short',haircol=(.012,.010,.010),shirt=(.035,.035,.045),pants=(.03,.03,.04),sleeve='long')).tache((.012,.010,.010));d=Clear();show(False,d.g);q=np.linspace(0,TAU,60);mk=tubes('mk',[np.stack([.62*np.cos(q),.62*np.sin(q),0*q],1)]+[np.stack([np.linspace(-.44,.44,60),sg*np.linspace(-.44,.44,60),0*q],1) for sg in(1,-1)],[np.full(60,.06)]*3,mat('mkm',(.95,.95,.93),.5,emit=(1,1,1),es=.7),8);mk.visible_shadow=False;h=Hand('L',name='dl',glove=(.58,.58,.57),sleeve=None);al=light((0,4,17),(0,0,10),0,2.5,(1,.04,.02));al2=light((-5,-7,14),(0,0,10),0,3,(1,.05,.03));sr=ball('sir',(3.3,9,17.4),(.9,.9,1.),glow('sirm',(1.,.05,.03),1.7,.0,edge=.7),4);sr.visible_shadow=False;T=25.04;SC_=.19
    def fr(t):
        k=S(23.55,24.85,t);y=lerp(.65,-1.75,k);x=.05+.05*math.sin(3*t);M=Matrix.Translation((x,y,8.6+SC_))@Matrix.Scale(SC_,4)@Matrix.Rotation(.30,4,'Z');d.put(M,False);mk.matrix_world=M@Matrix.Translation((0,0,1.012))@Matrix.Diagonal((1,1,.35,1));al_=(t>T)*(.55+.45*math.sin(26*(t-T)));al.data.energy=5200*al_;al2.data.energy=2600*al_;setalpha(MC['sirm'],.9*al_);sh=S(T,T+.12,t);g=S(23.5,24.0,t);p.act({'spine03':((1,0,0),9),'neck01':[((1,0,0),4),((0,0,1),9*math.sin(3.4*t)*(1-sh))],'head':[((1,0,0),4),((0,0,1),13*math.sin(3.4*t)*(1-sh))],'jaw':((1,0,0),11*sh)},(-.15,2.75+.35*sh,-3.55),0,{'R':dict(at=(x-.12,y+1.22+.5*sh,9.02+.35*sh),x=(.05,-1,-.16+.4*sh),z=(0,-.12,1),pole=(-1,.3,-.6),curl=(.05,.62+.1*sh,.72,.80),thumb=(.6,.45)),'L':dict(at=(1.45,1.75,8.98+.9*sh),x=(-.6,-.8,.0+.6*sh),z=(.1,-.2,1),pole=(1,.3,-.6),curl=(.25,.3,.34,.4))},gaze=(0,-1,0),extra=p.smile(.75*(1-sh)-.4*sh))
        f=S(T-.16,T,t);h.set(V3(x+.62,y-.15,lerp(13.5,9.18,f)),(-.95,.25,-.10),(-.05,0,1),curl=(.16,.18,.20,.24),thumb=(.15,.1),scale=1.0);show(t>T-.2,h.o);j=shake(t,((T,1.),),.10);u=S(23.5,25.1,t);look(lerp((1.0,-8.0,11.3),(-.5,-7.5,11.6),u)+V3(j,0,j),lerp((0,0,10.45),(.05,0,10.2),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.6,27.34,29.75,follow.die(lambda:Die('fd')),top=(.36,.07,.30),low=(.07,.012,.09))
    run({**dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_),'Z':Z_},CUT+[29.75],exposure=-.05)
