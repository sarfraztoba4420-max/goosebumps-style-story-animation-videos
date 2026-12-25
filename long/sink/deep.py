"""Animals, machines and things on the way down and at the bottom."""
from long.sink.water import *
from long.sink.person import dim
def loft(name,x,W,H,zc,m,colf=None,n=72,bend=None,yc=None,pw=1.):
    """a body along x made of oval rings: W = half width (y), H = half height (z); bend(points) moves it"""
    x=np.asarray(x,float);a=np.linspace(0,TAU,n,endpoint=False);c,s=np.cos(a),np.sin(a);W,H=[np.broadcast_to(q,x.shape)[:,None] for q in(W,H)];zc=np.broadcast_to(zc,x.shape)[:,None];yc=np.zeros_like(zc) if yc is None else np.broadcast_to(yc,x.shape)[:,None];f=lambda q:np.sign(q)*np.abs(q)**pw
    v=np.stack([x[:,None]*np.ones(n),yc+W*f(c),zc+H*f(s)],-1).reshape(-1,3);C=None if colf is None else colf(v,np.tile(s,len(x)));return mesh(name,v if bend is None else bend(v),woodfaces(len(x),n),m,C)
class Loft:
    """like loft, but moves every frame: set(bend)"""
    def __init__(s,*a,**k): s.o=loft(*a,**k);s.v=verts(s.o).copy();s.n=a[0]
    def set(s,f,M=None): mesh(s.n,f(s.v));s.o.matrix_world=M if M is not None else s.o.matrix_world
def blade(name,L,c0,c1,th,m,sweep=0.,colf=None,n=26,rnd=.35):
    """flat fin: grows along +x from the origin, chord along y, thin in z"""
    u=np.linspace(0,1,n);ch=(c0+(c1-c0)*u)*np.sqrt(np.clip(1-np.clip((u-1+rnd)/rnd,0,1)**2,.0025,1))/2;return loft(name,L*u,ch,th*(1-.75*u)+.01,0*u,m,colf,28,yc=sweep*u**1.3)
def bed(amp=1.,L=90.,n=260,col=(.60,.58,.52),seed=3,f=.05,name='bed',flat=9.,far=(.004,.012,.04),R=60.):
    x=np.linspace(-1,1,n);x=np.sign(x)*np.abs(x)**1.5*L;X,Y=np.meshgrid(x,x,indexing='ij');d=np.hypot(X,Y);h=amp*((fbm(X*f+50,Y*f+50,seed,5)-.47)*3.2)*sm(flat*.5,flat*2.2,d)+.16*amp*(fbm(X*.6+50,Y*.6+50,seed+4)-.47);C=mix(np.broadcast_to(np.asarray(col),X.shape+(3,)),np.asarray(col)*.62,fbm(X*.22+30,Y*.22+30,seed+7));C=mix(C,far,sm(R*.35,R,d));o=mesh(name,np.stack([X,Y,h],-1),gridfaces(n,n),mat(name+'m',rough=.95,bump=.35,bscale=1.2,bdist=.06,attr=True),C);return lambda x_,y_:float(amp*((fbm(np.array([x_*f+50.]),np.array([y_*f+50.]),seed,5)[0]-.47)*3.2)*sm(flat*.5,flat*2.2,np.hypot(x_,y_)))
def deepsea(c=(0,0,0),r=12.,k=1.,top=(.006,.034,.12),low=(.0006,.003,.018),warm=(.80,.93,1.),rim=(.10,.55,1.)):
    world(top=top,low=low,k=.10);c=V3(*c);e=r*r*k;return [light(c+V3(-.6,-.9,1.1)*r,c,e*13,r*.45,warm),light(c+V3(1.,-.7,.1)*r,c,e*3.6,r*.5,(.45,.70,1)),light(c+V3(.3,1.,.6)*r,c,e*17,r*.5,rim)]
# ---------- can and balloon ----------
class Can:
    """a plain drinks can, 12 high, that can be crushed. set(k 0..1, matrix)"""
    def __init__(s,name='can',col=(.80,.03,.04)):
        s.n=name;R=3.3;q=[(0,.55),(1.6,.55),(2.3,.15),(2.55,0),(2.75,.05),(3.0,.5)]+[(R,z) for z in np.linspace(1.1,10.5,70)]+[(3.05,11.1),(2.65,11.6),(2.62,11.85),(2.72,12.0),(2.80,11.9),(2.60,11.72),(2.45,11.45),(0,11.45)];s.p=np.array(q);a=np.linspace(0,TAU,180,endpoint=False);s.Z,s.A=np.meshgrid(s.p[:,1],a,indexing='ij');s.R=s.p[:,0][:,None]*np.ones(180);side=(s.R>3.2);wv=s.Z-(5.6+1.5*np.sin(s.A*1+.6)+.45*np.sin(2*s.A));C=np.broadcast_to(V3(.80,.82,.85),s.Z.shape+(3,));C=np.where(side[...,None],np.asarray(col),C)
        C=np.where((side&(np.abs(wv)<.85))[...,None],V3(.95,.95,.93),C);C=np.where((side&(np.abs(wv-1.25)<.16))[...,None],V3(.98,.72,.08),C);r=np.random.default_rng(5);d=np.full(s.Z.shape,9.)
        for x,z in zip(r.uniform(0,TAU,34),r.uniform(1.4,10.2,34)):d=np.minimum(d,np.hypot(((s.A-x+math.pi)%TAU-math.pi)*R,s.Z-z)/r.uniform(.12,.34))
        C=np.where((side&(d<1)&(np.abs(wv)>1.5))[...,None],V3(1.,.60,.55),C);s.C=C.reshape(-1,3);s.m=mat('canm',rough=.18,coat=.7,metal=.25,attr=True);tb=group(name+'tab',[put(rbox(name+'t1',(1.1,2.0,.10),.04,mat('tab',(.80,.82,.85),.2,metal=1.)),(0,-.3,11.62))]);s.tab=tb;s.set(0,Matrix.Identity(4))
    def set(s,k,M):
        Z,A,R=s.Z,s.A,s.R;w=np.exp(-((Z-6.)/3.6)**4);fold=.5+.5*np.sin(3*A+1.1*np.sin(Z*.9)+.5);f2=1-np.abs(2*fbm(np.cos(A)*1.6+9,np.sin(A)*1.6+Z*.45+9,3)/.94-1);r=R*(1-k*w*(.22+.42*fold+.20*f2));fl=1-.45*k*w;x=r*np.cos(A)*(1+.10*k*w);y=r*np.sin(A)*fl;z=Z*(1-.13*k)+k*.35*np.sin(A*2+1)*w+.5*k*(Z/12)*np.sin(A+.4);x=x+k*.7*np.sin(Z*.55)*w;s.o=mesh(s.n,np.stack([x,y,z],-1).reshape(-1,3),woodfaces(len(s.p),180),s.m,s.C);s.o.matrix_world=M;s.tab.matrix_world=M@TR(0,0,-12*.13*k)@RY(-.05*k)
def can_():                                              # like a soda can; at the end the can pops back out
    end=SEC=='end';D=NT-A0;s=Sea(420 if not end else 300,(0,0,0),10,1.7);c=Can();sn=Snow(300,(30,30,24),(0,5,0),.04);b=Bubs(60,5,.32);T=when('crushes')+.05 if not end else A0+.9;ds=[(1,0),(-1,0),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)]
    def fr(t):
        k=min(1.,1-math.exp(-9*(t-T))) if t>T else 0.;k=k*(1+.08*math.sin(30*(t-T))*math.exp(-6*(t-T))) if t>T else .04*S(T-1.6,T,t)*(1+.6*math.sin(26*t))
        if end:k=1-spring(T,t,.45,13) if t>T else 1.
        M=TR(0,0,.3*math.sin(1.3*t))@RY(.30+.10*math.sin(1.1*t))@RX(.14*math.sin(.9*t))@RZ(.55*t);c.set(max(k,-.12),M@TR(0,0,-6));sn.set(t,6.);b.set((0,0,4),t,15,9,2.4,1. if not end else 0.,T);g=S(.2,1.,t) if not end else 0
        for i,(x,z) in enumerate(ds):q=nrm(V3(x,0,z));o=arrow('cp%d'%i,tuple(-q*(5.4+.5*math.sin(6*t)+(0 if z==0 else 1.9)-(1.3 if t>T else 0))*V3(1,1,1)+V3(0,-2,0)),(q[0],q[2]),3.0*max(g,.01),.34*max(g,.01),(.25,.85,1.));show(g>.02,o)
        j=.35*math.exp(-8*max(t-T,0))*math.sin(55*(t-T))*(t>T);u=LU(t);look(lerp((-7,-33,6),(6,-27,1),u)+V3(j,0,j),(0,0,lerp(.2,0,u)),50,t,.006,roll=lerp(-.06,.06,u))
    return fr
class Balloon:
    def __init__(s): 
        q=np.linspace(0,1,60);r=5.*np.sin(q*math.pi)**.62*(1-.28*q**2.2);z=5.4*np.cos(q*math.pi)*-1;p=np.stack([np.maximum(r,.0),-z],1);p=np.r_[p[:-3],[[.55,-5.45],[.42,-5.8],[.95,-6.4],[.75,-6.45],[0,-6.0]]];p[0,0]=0;s.o=lathe('bal',p[::-1],mat('balm',(.10,.42,.95),.10,coat=1.,alpha=.82),120);s.h=ball('balh',(-1.9,-4.05,1.9),(.55,.10,.95),glow('balhm',(1,1,1),1.3,.75,edge=.8),3);s.v=verts(s.o).copy();s.h.visible_shadow=False;s.g=group('balg',[s.o,s.h])
def pair_():                                             # a can full of air and a balloon full of water
    s=Sea(500,(0,0,0),13,1.9);c=Can();b=Balloon();sn=Snow(420,(40,34,34),(0,6,0),.05);bb=Bubs(60,5,.32);T=when('chance')-.75 if A0>5 else 99.;T0=A0+.2
    def fr(t):
        k=min(1.,1-math.exp(-9*(t-T))) if t>T else 0.;s.set(lerp(300,2500,S(0,5.7,t)));k=k*(1+.08*math.sin(30*(t-T))*math.exp(-6*(t-T))) if t>T else (.05*(1+.7*math.sin(26*t))*S(3.5,5.5,t));e=.35*math.sin(1.4*t);p=spring(A0+.35,t,.5,9) if A0<5 else 1.;q=spring(A0+.95,t,.5,9) if A0<5 else 1.
        c.set(k,TR(-7.2,0,e+18*(1-min(p,1.2)))@RY(.22+.08*math.sin(1.1*t))@RZ(.7*t)@TR(0,0,-6));w=.055*math.sin(4.2*t);v=b.v*[1+w,1+w,1-w];mesh('bal',v*.985**(1 if t>T else 0));b.g.matrix_world=TR(7.2,0,-e+.6+18*(1-min(q,1.2)))@RY(-.10+.10*math.sin(1.2*t));sn.set(t,13.);bb.set((-7.2,0,4),t,17,10,2.4,1.,T);j=.3*math.exp(-8*max(t-T,0))*math.sin(55*(t-T))*(t>T);u=LU(t);look(lerp((-5,-38,4),(5,-33,-1),u)+V3(j,0,j),(0,0,0),50,t,.006,roll=lerp(-.05,.05,u))
    return fr
def glass_():                                            # water only shrinks by about five percent
    deepsea((0,0,0),13,1.25,(.015,.10,.30),(.0015,.012,.06));R=4.;H=12.;gl=lathe('cyl',[(0,-7.1),(R+.45,-7.1),(R+.45,8.2),(R+.12,8.2),(R+.12,-6.5),(0,-6.5)],glass('cylm',(.8,.95,1.),.06,.55),96);wm=mat('watr',(.02,.32,.85),.08,coat=1.,alpha=.72,emit=(.0,.20,.75),es=.35);w=lathe('watb',[(0,0),(R,0),(R,1),(0,1)],wm,96);w.data.set_sharp_from_angle(angle=.5);P=mat('pist',(.72,.75,.80),.22,metal=1.);pi_=lathe('pis',[(0,0),(R+.05,0),(R+.05,1.1),(1.1,1.5),(1.1,14.),(0,14.)],P,96);sharp(pi_,30);base=lathe('bas',[(0,-8.),(R+1.8,-8.),(R+1.8,-7.3),(R+1.2,-7.1),(0,-7.1)],mat('basm',(.08,.10,.14),.3,coat=.6),96);sharp(base,30);tk=[rbox('tk%d'%i,(1.2 if i%5==0 else .7,.05,.10),.02,mat('tick',(1,1,1),.5,emit=(1,1,1),es=.7)) for i in range(21)];yl=glow('lny',(1.,.84,.12),1.6,1.);ln=lathe('lin',[(R+.52,-.06),(R+.60,0),(R+.52,.06)],yl,96);ln.visible_shadow=False;tx=text('t5','5%',2.6,.25,mat('t5m',(1.,.80,.05),.3,coat=.6,emit=(1.,.75,.03),es=.8),.05);n=130;sw=Swarm('mol',n,glow('molm',(.55,.9,1.),1.2,.8),sub=2);sw.o.visible_shadow=False;g=np.random.default_rng(3);q=np.c_[g.uniform(0,TAU,n),g.uniform(0,1,n)**.5*R*.9,g.uniform(.03,.97,n)];T=when('shrinks')-.1;T5=when('five')-.05;sn=Snow(200,(34,30,26),(0,9,0),.045)
    for i,o in enumerate(tk):o.matrix_world=RZ(.35)@TR(0,-R-.50,-6.5+H*i/20)
    def fr(t):
        k=S(T-.9,T+.5,t)*.05;h=H*(1-k);w.matrix_world=TR(0,0,-6.5)@Matrix.Diagonal((1,1,h,1));e=.02*math.sin(40*t)*S(T-1.2,T-.8,t);pi_.matrix_world=TR(e,0,-6.5+h+7*(1-S(A0+.2,A0+1.3,t)));ln.matrix_world=TR(0,0,-6.5+H);show(t>T-.6,ln);p=spring(T5,t,.5,12) if t>T5 else 0;tx.matrix_world=TR(R+4.1,-1.5,-6.5+H-.3)@RX(math.pi/2)@SC(p);show(t>T5,tx);sw.set(np.stack([q[:,1]*np.cos(q[:,0]+.3*t),q[:,1]*np.sin(q[:,0]+.3*t),-6.5+h*q[:,2]+.08*np.sin(3*t+q[:,0]*9)],1),np.full(n,.075));sn.set(t,2.)
        a=S(A0+1.,A0+1.6,t)
        for i,x in enumerate((-3.1,3.1)):o=arrow('gp%d'%i,(x,-2,7.6-.25*math.sin(7*t)-H*k),(0,-1),3.6*max(a,.01),.36*max(a,.01),(1.,.45,.08));show(a>.02,o)
        u=LU(t);look(lerp((-8,-38,7),(6,-31,5.5),u),lerp((0,0,.8),(1.2,0,2.2),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
# ---------- animals ----------
def swim(v,t,A,x0,x1,w,k,ax=2):
    """body wave that grows towards the tail (x1)"""
    q=sm(x0,x1,v[:,0])**1.4;o=v.copy();o[:,ax]+=A*q*np.sin(w*t-k*v[:,0]);return o
def seal_():                                             # seals do it, whales do it
    s=Sea(60,(0,0,0),11,1.25);r=Rays(9,40,28,11,a=.24,z=20.);sn=Snow(300,(40,30,26),(0,5,0),.05);x=np.linspace(-9,9,90);u=(x+9)/18;W=np.interp(u,[0,.02,.07,.13,.19,.30,.45,.62,.80,.93,1],[.05,.55,1.05,1.32,1.28,1.85,2.45,2.15,1.25,.62,.40]);H=np.interp(u,[0,.02,.07,.13,.19,.30,.45,.62,.80,.93,1],[.05,.50,.95,1.38,1.32,1.75,2.25,1.95,1.12,.55,.30])
    for _ in range(3):W[1:-1]=(W[:-2]+2*W[1:-1]+W[2:])/4;H[1:-1]=(H[:-2]+2*H[1:-1]+H[2:])/4
    zc=np.interp(u,[0,.13,.3,.6,1],[.10,.45,.0,0,.0])
    def col(v,sn_):d=worley(v[:,0]*1.0+9,(v[:,1]*.7+v[:,2])*1.0+9,3)[0];C=mix(np.broadcast_to(V3(.30,.32,.35),v.shape),[.66,.66,.63],sm(.3,-.7,sn_));C=mix(C,[.10,.11,.13],sm(.36,.22,d)*sm(-.6,.2,sn_)*.85);return mix(C,[.05,.05,.06],sm(-8.55,-8.9,v[:,0]))
    m=mat('sealm',rough=.28,coat=.6,attr=True);b=Loft('seal',x,W,H,zc,m,col);fm=mat('sfin',(.20,.21,.24),.35,coat=.5);ff=[blade('sf%d'%i,3.4,1.7,1.0,.22,fm,.9) for i in(0,1)];hf_=[blade('sh%d'%i,3.4,.9,2.3,.16,fm,0.,rnd=.25) for i in(0,1)];ey=[ball('se%d'%i,(0,0,0),.27,mat('seye',(.008,.007,.01),.04,coat=1.),4) for i in(0,1)];gl=[ball('sg%d'%i,(0,0,0),.06,glow('sgm',(1,1,1),2.,1.),2) for i in(0,1)]
    wk=[]
    for q in(-1,1):
        for i in range(6):a=-.5+.2*i;wk.append(np.stack([-8.35+np.linspace(0,.7,12),q*(.55+1.5*np.linspace(0,1,12)),.05+a*np.linspace(0,1,12)-.35*np.linspace(0,1,12)**2],1))
    ws=tubes('whi',wk,[np.linspace(.022,.006,12)]*len(wk),mat('whim',(.92,.92,.88),.5),5);ps=Loft.__new__(Loft);wv=verts(ws).copy();p=you()
    def fr(t):
        f=lambda v:swim(v,t,1.1,-1,9,4.6,.35,1);M=TR(lerp(6.5,-3.5,LU(t)),-2,.6*math.sin(1.4*t)+.8)@RY(-.16)@RX(.55*math.sin(.9*t+.4))@RZ(-.12);b.set(f,M);ws.matrix_world=M
        for i,q in enumerate((-1,1)):
            ff[i].matrix_world=M@TR(-3.6,q*1.6,-.7)@RZ(q*1.05)@RX(q*(-.35+.25*math.sin(2.3*t)))@RY(.30);e=f(np.array([[8.8,0,0]]))[0];sl=1.1*4.6*0+.55*math.cos(4.6*t-.35*8.8-.7)
            hf_[i].matrix_world=M@TR(*e)@RZ(sl+q*.22)@RX(math.pi/2+q*.3);c=V3(-7.45,q*.98,.98);ey[i].matrix_world=M@TR(*c);gl[i].matrix_world=M@TR(*(c+V3(-.08,q*.22,.12)))
        sinkpose(p,t,(3,30,13.5),rz=1.7,rx=-.9);r.set(t,.8);sn.set(t,5.,2.);u=LU(t);look(lerp((-7,-30,-2),(-2,-26,2),u),lerp((1.5,0,.4),(-.5,0,.2),u),50,t,.006,roll=lerp(-.05,.06,u))
    return fr
class Whale:
    """a goose-beaked whale (6.5 m = 21 units): cigar body, short beak with an upturned mouth line, pale head, small fin far back, flukes without a notch"""
    def __init__(s,ghost=False):
        x=np.linspace(-10.5,9.,130);u=(x+10.5)/19.5;K=[0,.012,.04,.075,.11,.16,.26,.40,.55,.70,.85,.95,1];W=np.interp(u,K,[.02,.22,.36,.52,.95,1.25,1.62,1.80,1.68,1.25,.62,.32,.26]);H=np.interp(u,K,[.02,.20,.34,.55,1.10,1.45,1.78,2.0,1.88,1.45,.82,.46,.34])
        for q in(W,H):
            for _ in range(3):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        zc=np.interp(u,[0,.05,.12,.3,1],[-.55,-.45,-.05,0,.10]);r=np.random.default_rng(6);sc_=[(r.uniform(-7,6),r.uniform(-2.6,2.6),r.uniform(-.5,.5),r.uniform(1,4)) for _ in range(26)]
        def col(v,sn_):
            n=n3(v+9,.5,3);C=mix(np.broadcast_to(V3(.36,.27,.21),v.shape),[.20,.17,.16],n);C=mix(C,[.50,.42,.36],sm(-.2,-.9,sn_)*.6);C=mix(C,[.88,.84,.78],sm(-4.6,-7.2,v[:,0]+1.2*sn_*-1+1.3*(n-.47)));a=np.arctan2(v[:,2],v[:,1])*1.6
            for x0,a0,k,L in sc_:d=np.abs(a-a0-k*(v[:,0]-x0));C=mix(C,[.80,.76,.70],np.exp(-(d/.035)**2)*(np.abs(v[:,0]-x0)<L/2)*.75)
            for i in range(20):q=r.uniform(-6,7);b=r.uniform(-2.6,1.);C=mix(C,[.82,.78,.72],np.exp(-(np.hypot(v[:,0]-q,(a-b)*1.1)/.16)**4)*.7)
            mo=np.exp(-((v[:,2]-(-.62+.05*(v[:,0]+10.5)**1.35))/.045)**2)*sm(-7.3,-7.6,v[:,0])*(np.abs(v[:,1])>.1);return mix(C,[.10,.07,.07],mo*.9)
        m=mat('whm',rough=.30,coat=.5,bump=.06,bscale=2,attr=True) if not ghost else glow('whg',(.35,.75,1.),1.,.85,edge=-1.5);fm=mat('whf',(.27,.21,.18),.35,coat=.4) if not ghost else m;s.b=Loft('wh',x,W,H,zc,m,None if ghost else col);s.fl=[blade('wf%d'%i,2.3,.95,.55,.14,fm,.5) for i in(0,1)];s.fk=[blade('wk%d'%i,2.9,2.1,.5,.16,fm,1.1) for i in(0,1)];s.d=blade('wd',1.1,1.5,.35,.12,fm,.75);s.e=[ball('we%d'%i,(0,0,0),.15,mat('seye',(.008,.007,.01),.04,coat=1.),3) for i in(0,1)];s.parts=[s.b.o,*s.fl,*s.fk,s.d,*s.e]
    def f(s,t): return lambda v:swim(v,t,1.25,-3,9,2.6,.26)
    def set(s,t,M):
        f=s.f(t);s.b.set(f,M);at=lambda x,y,z:f(np.array([[x,y,z]]))[0]
        for i,q in enumerate((-1,1)):s.fl[i].matrix_world=M@TR(-5.3,q*1.25,-1.1)@RZ(q*.95)@RX(q*(-.45+.08*math.sin(2*t)))@RY(.35);p=at(8.6,0,.1);a=.75*math.cos(2.6*t-.26*8.8-.9);s.fk[i].matrix_world=M@TR(*p)@RY(-a)@RZ(q*1.12)@Matrix.Diagonal((1,q,1,1));s.e[i].matrix_world=M@TR(-7.35,q*1.10,.0)
        p=at(3.4,0,1.55);s.d.matrix_world=M@TR(*p)@RY(-math.pi/2+.35)@RX(math.pi/2)@Matrix.Diagonal((1,-1,1,1))
def whale_():                                            # the deepest dive of any mammal; its lungs fold flat
    gh=A0>4;deepsea((0,0,0),17,1.5 if not gh else 1.);w=Whale(gh);sn=Snow(560,(60,44,44),(0,6,0),.07,es=.6);T=when('fold')-.15 if gh else 0
    if gh:
        lm=glow('wlm',(1.,.42,.38),1.4,.9,edge=.5);lu=[ball('wl%d'%i,(0,0,0),1.,lm,5) for i in(0,1)];a=np.linspace(0,1,30);wp=tubes('wt',[np.stack([-6.6+3.2*a,0*a-.1,.55+0*a],1)],[np.full(30,.16)],mat('wtm',(.95,.72,.66),.3,emit=(.9,.5,.45),es=.4),10);rb=[]
        for i in range(9):
            for q in(-1,1):z=np.linspace(.05,.80,26)*math.pi;rb.append(np.stack([-4.7+.72*i+.45*np.linspace(0,1,26),q*1.42*np.sin(z),1.45*np.cos(z)],1))
        rr=tubes('wr',rb,[np.full(26,.07)]*len(rb),mat('wrb',(.93,.90,.80),.4,alpha=.75),8);[setattr(o,'visible_shadow',False) for o in lu]
    def fr(t):
        M=TR(.4*math.sin(.6*t),0,.5*math.sin(.8*t))@RY(-.62 if not gh else -.30)@RX(.25*math.sin(.5*t+.3)-.12);w.set(t,M);sn.set(t,7.,3.)
        if gh:
            k=S(T,T+1.3,t);h=lerp(1.,.13,k);f=1-.22*k;q=1+.03*math.sin(3*t);wp.matrix_world=M;rr.matrix_world=M@Matrix.Diagonal((1,1-.16*k,1-.10*k,1))
            for i,o in enumerate(lu):o.matrix_world=M@TR(-1.9,(-.62,.62)[i],.62)@Matrix.Diagonal((2.3*f*q,.60*f,.72*h*q,1))
            for i in range(4):o=arrow('wq%d'%i,(-3.6+1.4*(i%2)*2-.5+1.*(i//2),-2.6,(3.1 if i<2 else -2.6)*(1-.12*k)),(0,-1 if i<2 else 1),1.7*max(S(A0+.2,A0+.7,t),.01),.24,(.30,.85,1.));o.matrix_world=Matrix.Identity(4)
        u=LU(t);look(lerp((-13,-36,3),(4,-33,-3),u),lerp((-1.5,0,0),(-.5,0,0),u) if not gh else (-1.8,0,.3),66,t,.006,roll=lerp(-.06,.06,u))
    return fr
def jellyset(i,t,c,k,col,name='j',seed=0,al=.75):
    """a glowing jellyfish at c, size k"""
    n='%s%d'%(name,i);p=t*2.6+seed;b=.5+.5*math.sin(p);q=np.linspace(0,1,40);r=np.sin(q*math.pi/2*1.12)*(1.0-.16*b*q**2)*(1+.03*np.cos(q*30)*0);z=.78*np.cos(q*math.pi/2*1.12)*(1+.22*b);a=np.linspace(0,TAU,96,endpoint=False);Q,A=np.meshgrid(np.arange(40),a,indexing='ij');R=r[Q]*(1+.035*np.cos(16*A)*(q[Q]>.6)*(q[Q]-.6)*2.5);M=TR(*c)@SC(k)@RY(.25*math.sin(.5*t+seed))@RX(.2*math.cos(.6*t+seed));o=mesh(n+'b',np.stack([R*np.cos(A),R*np.sin(A),z[Q]],-1).reshape(-1,3),woodfaces(40,96),glow(n+'bm',tuple(col),1.7,al,edge=-1.3));o.matrix_world=M;o.visible_shadow=False
    u=np.linspace(0,1,34);T=[];W=[]
    for j in range(18):g=j/18*TAU+.2;L=2.6+1.1*math.sin(j*2.3+seed);s_=u*L;T.append(np.stack([(r[-1]*.97)*math.cos(g)*(1-.15*u)+.16*u*np.sin(4*u*2-2.2*t+j),(r[-1]*.97)*math.sin(g)*(1-.15*u)+.16*u*np.cos(4*u*2-2*t+j*2),z[-1]-s_*(1-.12*b)],1));W.append(.017*(1-.6*u))
    for j in range(4):g=j/4*TAU+.6;T.append(np.stack([.20*math.cos(g)+.20*u*np.sin(6*u-2.4*t+j),.20*math.sin(g)+.2*u*np.cos(5*u-2.1*t+j*2),.35-1.9*u],1));W.append((.10+.03*np.sin(u*26+j))*(1-.75*u))
    o=tubes(n+'t',T,W,glow(n+'tm',tuple(col),1.5,.85),6);o.matrix_world=M;o.visible_shadow=False;o=ball(n+'c',(0,0,0),(.34,.34,.22),glow(n+'cm',tuple(np.clip(np.asarray(col)*1.3+.15,0,1)),1.8,.9,edge=.7),3);o.matrix_world=M@TR(0,0,.42);o.visible_shadow=False
def jelly_():                                            # every light you see is alive
    deepsea((0,0,0),14,.55,(.006,.030,.11),(.0006,.003,.016));p=you();tint(MC['shirt_you'],(.02,.02,.026));sn=Snow(420,(60,50,44),(0,8,0),.055,es=.45);J=[((-13,3,3),3.2,(.20,.65,1.)),((12,6,6),3.8,(1.,.25,.75)),((8,-6,-6),1.9,(.25,1.,.75)),((-9,10,-7),2.6,(.75,.35,1.)),((-1,16,9),3.0,(.20,.9,1.)),((20,14,-3),3.0,(1.,.55,.20))]
    for i,(c,k,col) in enumerate(J):light(tuple(V3(*c)+[0,-1,0]),(0,0,0),170*k,2.,col,'POINT')
    def fr(t):
        for i,(c,k,col) in enumerate(J):jellyset(i,t,V3(*c)+V3(.5*math.sin(.6*t+i),0,1.4*(t-1.4)*.9),k,col,seed=i*1.7)
        sinkpose(p,t,(0,2,0),f=2.);sn.set(t,6.);u=LU(t);look(lerp((-7,-33,-4),(6,-28,3),u),(0,0,.4),50,t,.006,roll=lerp(-.07,.06,u))
    return fr
def angler_():                                           # and some of those lights are bait
    world(top=(.004,.014,.045),low=(.0004,.0015,.007),k=.03);B=mat('ang',rough=.38,coat=.5,bump=.30,bscale=3.2,bdist=.06,attr=True)
    def f(p):
        x,y,z=p;b=smin(ell(p,(0,1.6,0),(3.1,3.9,3.2)),ell(p,(0,5.2,.1),(1.5,3.0,1.6)),.9);jw=ell(p,(0,-1.4,-1.75),(2.75,1.7,1.0));b=smin(b,jw,.5);b=smin(b,ell(p,(0,-.6,1.7),(1.9,1.5,1.1)),.7);mo=ell((x,y,z-.10*x*x*.6),(0,-2.7,-.15),(2.25,3.1,1.45));b=smax(b,-mo,.22);return b+.05*np.sin(5*x+2*z)*np.cos(4*z+1.5*y)
    o=sdf('ang',f,(-4,-4,-4),(4,9,4),.10,B,lambda v:mix(mix(np.broadcast_to(V3(.17,.085,.055),v.shape),[.07,.035,.035],n3(v+9,1.1,3)),[.30,.05,.05],sm(.25,-.3,ell((v[:,0],v[:,1],v[:,2]-.06*v[:,0]**2),(0,-2.7,-.15),(2.25,3.1,1.45)))));r=np.random.default_rng(3);T=[];W=[]
    for up in(1,-1):
        for i in range(15):a=(i-7)/7*1.18;x=2.35*math.sin(a);y=-2.35*math.cos(a)*.92-.25;z=(1.05 if up>0 else -1.25)+.06*x*x;L=r.uniform(.7,1.35)*(1.15 if up<0 else .9);u=np.linspace(0,1,12);T.append(np.stack([x+0*u,y+.25*u**2*1.,z-up*L*u+.0*u],1));W.append(.095*(1-u)**.8+.004)
    te=tubes('teeth_',T,W,mat('teem',(.88,.90,.82),.12,coat=.9,alpha=.88),8);ey=[ball('ae%d'%i,((-1.75,1.75)[i],-1.35,1.75),.34,mat('aeye',(.30,.42,.38),.05,coat=1.,emit=(.10,.35,.30),es=.35),4) for i in(0,1)];pu=[ball('ap%d'%i,((-1.83,1.83)[i],-1.62,1.78),.17,mat('apu',(.004,.004,.006),.05,coat=1.),3) for i in(0,1)];g=group('ag',[o,te,*ey,*pu]);es=ball('esca',(0,0,0),.34,glow('escam',(.55,1.,.90),3.2,1.),4);ha=ball('esch',(0,0,0),1.0,glow('eschm',(.25,.95,.85),1.0,.35,edge=2.4),5);[setattr(q,'visible_shadow',False) for q in(es,ha)];L=light((0,-4,3),(0,0,0),700,.5,(.55,1.,.92),'POINT');light((9,10,8),(0,0,0),1500,6,(.10,.45,1.));light((-10,6,2),(0,0,0),500,6,(.25,.30,1.));sn=Snow(260,(26,26,22),(0,0,0),.04,es=.5);i0=mat('illi',(.16,.09,.07),.5)
    def fr(t):
        q=t-A0;k=S(.0,.9,q);y=lerp(5.5,-1.2,1-(1-k)**2);M=TR(.3,y,-.4)@RZ(.18*math.sin(1.5*t));g.matrix_world=M;ja=0;ro=np.array(M@Vector((0,.2,2.7)))[:3];e=V3(.35+.35*math.sin(3*t),y-4.9,2.35+.25*math.sin(4*t));u=np.linspace(0,1,30)[:,None];c=(1-u)**2*ro+2*u*(1-u)*(ro+V3(0,-1.6,3.2))+u*u*e;tubes('ill',[c],[np.linspace(.17,.06,30)],i0,8);es.matrix_world=TR(*e);ha.matrix_world=TR(*e)@SC(1+.12*math.sin(9*t));L.matrix_world=TR(*(e+V3(0,-.5,0)));L.data.energy=620*(1+.2*math.sin(9*t))*lerp(.5,1.4,k);sn.set(t,2.);v=LU(t);look(lerp((-4.5,-19,1.2),(2.5,-16,.2),v),lerp((0,-1,.9),(0,0,.4),v),50,t,.008,roll=lerp(-.05,.06,v))
    return fr
def snail_():                                            # the deepest fish ever filmed
    from long.everyday7.new import pen
    deepsea((0,0,0),13,1.15,(.010,.045,.17),(.0008,.004,.024));x=np.linspace(-8.5,9.5,120);u=(x+8.5)/18;K=[0,.015,.05,.11,.18,.27,.38,.52,.70,.86,1];W=np.interp(u,K,[.10,1.12,1.52,1.78,1.78,1.45,1.02,.66,.36,.16,.03]);H=np.interp(u,K,[.10,.98,1.42,1.76,1.92,1.82,1.50,1.20,.82,.45,.05])
    for q in(W,H):
        for _ in range(2):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    zc=np.interp(u,[0,.1,.25,1],[-.25,-.05,-.10,.15])
    def col(v,s_):n=n3(v+9,.8,3);C=mix(np.broadcast_to(V3(.93,.68,.66),v.shape),[.98,.86,.84],n);C=mix(C,[.86,.38,.38],np.exp(-(((v[:,0]+4.4)/1.5)**2+((v[:,2]+.65)/.85)**2))*.75);C=mix(C,[.80,.45,.55],np.exp(-((v[:,0]+7.9)/.5)**2)*.35);return mix(C,[.72,.62,.85],sm(3,9,v[:,0])*.55)
    m=mat('snm',rough=.16,coat=1.,sss=.55,attr=True,emit=(.55,.28,.30),es=.10);b=Loft('sf',x,W,H,zc,m,col);fm=glow('snf',(1.,.72,.74),.55,.55);n=70;xf=np.linspace(-3.6,9.4,n);fh=.95*np.sin(np.clip((xf+3.6)/13.,0,1)*math.pi)**.55;fin=[]
    fg=np.linspace(0,1,8);pf=[blade('pf%d'%i,2.9,1.5,2.4,.07,mat('pfm',(.96,.74,.73),.2,coat=.7,alpha=.62),.6) for i in(0,1)];ey=[ball('ne%d'%i,(0,0,0),.20,mat('seye',(.008,.007,.01),.04,coat=1.),4) for i in(0,1)];mo=tubes('nm',[np.stack([-8.36+.95*np.abs(a:=np.linspace(-1,1,24))**2.2,1.32*a,-.72+.0*a+.22*a*a],1)],[np.full(24,.075)],mat('nmm',(.55,.20,.24),.4),6);pn=pen();sn=Snow(420,(44,34,30),(0,6,0),.05,es=.6);mz=lambda xx:np.interp(xx,x,zc);mh=lambda xx:np.interp(xx,x,H);T=when('pen')-.25 if A0<6 else 99;show(False,*[bpy.data.objects[q] for q in pn['parts']])
    def fr(t):
        f=lambda v:swim(v,t,1.35,-4,9.5,3.6,.42,1);M=TR(.6*math.sin(.7*t),0,.4*math.sin(1.1*t)+1.0)@RY(.05*math.sin(t))@RZ(.10*math.sin(.8*t));b.set(f,M);mo.matrix_world=M
        for j,sg in enumerate((1,-1)):
            P=np.stack([np.stack([xf+.35*q,0*xf+.10*q*np.sin(7*t+xf*1.7),mz(xf)+sg*(mh(xf)*.92+fh*q*(.75 if sg<0 else 1.))],1) for q in fg],1).reshape(-1,3);o=mesh('nf%d'%j,f(P),gridfaces(n,8),fm);o.matrix_world=M;o.visible_shadow=False
        for i,q in enumerate((-1,1)):pf[i].matrix_world=M@TR(-4.9,q*1.45,-.75)@RZ(q*.62)@RX(q*(-.7+.35*math.sin(3*t+i)))@RY(.35);ey[i].matrix_world=M@TR(-7.05,q*1.40,.62)
        k=spring(T,t,.5,12) if t>T else 0;show(t>T,*[bpy.data.objects[q] for q in pn['parts']]);pn.matrix_world=TR(.3,-1.5,-3.9-9*(1-min(k,1.2))*(k<1))@RZ(.04*math.sin(t))@RY(-math.pi/2)@SC(1.15)@TR(0,0,3.);sn.set(t,3.,1.5);u=LU(t);look(lerp((-9,-31,3.5),(3,-27,1.5),u),lerp((0,0,.3),(0,0,-.6 if A0<6 else .8),u),50,t,.005,roll=lerp(-.05,.05,u))
    return fr
# ---------- the wreck, the trench, the steel ball ----------
def wreck_():                                            # the bow of the Titanic
    bw=lambda q:131*(1-(1-np.clip(np.asarray(q,float)/330,0,1))**1.9);kit._c.clip_end=3000;r=170.;deepsea((60,0,70),r,1.5,(.008,.050,.16),(.0008,.005,.030),(.72,.92,1.),(.06,.45,.95));nx,nz=420,200;X=np.r_[0,np.linspace(.4,60,120),np.linspace(60.8,560,299)];Z=np.linspace(-20,128,nz);x,z=np.meshgrid(X,Z,indexing='ij');v=(z+20)/148;w=bw(x)*(.60+.40*np.clip(v,0,1)**.7)+1.2;dr=vnoise(x*.55+9,z*.035+9,3)*.6+vnoise(x*1.3+9,z*.06+30,4)*.4;pl=np.exp(-(((z/14)%1-.5)/.035)**2);pv=np.exp(-(((x/52+.5*(np.floor(z/14)%2))%1-.5)/.012)**2);w=w+2.6*np.clip(dr-.42,0,1)*sm(1.,.5,v)*3-.5*pl;C=mix(np.broadcast_to(V3(.34,.15,.075),x.shape+(3,)),[.62,.27,.09],sm(.35,.75,dr));C=mix(C,[.13,.075,.06],.75*sm(.60,.30,fbm(x*.05+40,z*.012+40,8)));C=mix(C,[.46,.22,.10],.5*sm(.5,.8,vnoise(x*.9+40,z*.02+40,9)));C=mix(C,[.80,.50,.22],sm(.72,.92,dr)*.8);C=mix(C,[.05,.04,.045],np.clip(pl+pv,0,1)*.6);C=mix(C,[.70,.62,.48],sm(.955,.97,v)*.8)
    ph=np.zeros_like(x)
    for i in range(16):
        for zz in(88,64):ph=np.maximum(ph,sm(3.4,2.6,np.hypot(x-(120+26*i),z-zz)))
    C=mix(C,[.008,.008,.012],ph);m=mat('hullm',rough=.75,bump=.6,bscale=.18,bdist=1.2,attr=True)
    for sd in(-1,1):mesh('hl%d'%sd,np.stack([x,sd*w,z],-1).reshape(-1,3),gridfaces(nx,nz,sd>0),m,C.reshape(-1,3))
    xd=X[::3];W=bw(xd)+1.2;q=np.linspace(-1,1,40);D,Q=np.meshgrid(xd,q,indexing='ij');dc=mix(np.broadcast_to(V3(.40,.24,.14),D.shape+(3,)),[.16,.10,.08],np.exp(-(((Q*W[:,None]/7)%1-.5)/.08)**2)*.7);dc=mix(dc,[.60,.34,.14],fbm(D*.05+9,Q*4+9,5)*.6);mesh('deck',np.stack([D,Q*W[:,None],121+0*D],-1).reshape(-1,3),gridfaces(len(xd),40),mat('deckm',rough=.85,attr=True),dc.reshape(-1,3));xs=np.linspace(1,260,150);ws=bw(xs)+1.2;R=[];K=[];rm=mat('railm',(.42,.20,.10),.8,bump=.6,bscale=1.,bdist=.2)
    for sd in(-1,1):
        for h in(132,137,142):R.append(np.stack([xs,sd*ws,h+.8*np.sin(xs*.11+h)],1));K.append(np.full(150,.62))
    R2=[np.stack([0*(k:=np.linspace(0,1,150))+a,0*k+sd*(float(bw(a))+1.2),120+23*k],1) for a in np.linspace(3,255,26) for sd in(-1,1)];tubes('rail',R+R2,K+[np.full(150,.55)]*len(R2),rm,6);an=[tubes('anc%d'%sd,[np.stack([0*(k:=np.linspace(0,1,30))+58,0*k+sd*(float(bw(58))*.95+4),96-34*k],1),np.stack([58+15*np.sin(a_:=np.linspace(-1.15,1.15,30)),0*a_+sd*(float(bw(58))*.93+5.5),70-13*np.cos(a_)],1)],[np.full(30,2.4),3.4*np.cos(np.linspace(-1.2,1.2,30))+.6],mat('ancm',(.30,.15,.09),.7,bump=.5,bscale=.6,bdist=.4),12) for sd in(-1,1)]
    a=np.linspace(-1,1,240);a=np.sign(a)*np.abs(a)**1.3*800;Xb,Yb=np.meshgrid(a+100,a,indexing='ij');wb=bw(np.maximum(Xb,0))*.62;d=np.where(Xb>0,np.abs(Yb)-wb,np.hypot(Xb,Yb));hb=26*np.exp(-np.maximum(d,0)/46)*sm(-60,30,Xb+40)+9*(fbm(Xb*.012+9,Yb*.012+9,3)-.47)*2-6;Cb=mix(np.broadcast_to(V3(.42,.36,.27),Xb.shape+(3,)),[.20,.17,.14],fbm(Xb*.03+9,Yb*.03+9,6));Cb=mix(Cb,[.002,.010,.036],sm(180,430,np.hypot(Xb-40,Yb)));mesh('mud',np.stack([Xb,Yb,hb],-1),gridfaces(240,240),mat('mudm',rough=.95,bump=.4,bscale=.2,bdist=1.,attr=True),Cb);p=you();tint(MC['shirt_you'],(.02,.02,.026));light((-60,-120,175),(-22,-75,120),60000,30,(.8,.95,1));sn=Snow(700,(420,300,240),(20,-60,110),.55,es=.6)
    def fr(t):
        sinkpose(p,t,(-28,-84,150-7.*(t if A0<4 else t-1.)),rz=1.2,rx=-.95);sn.set(t,14.);u=LU(t);look(lerp((-300,-205,58),(-245,-235,84),u),lerp((52,-18,82),(40,-24,88),u),40,t,.003,roll=lerp(-.03,.03,u))
    return fr
def trench_():                                           # the sea floor opens up
    deepsea((0,0,0),60,2.1,(.007,.040,.14),(.0005,.003,.018),(.75,.92,1.),(.05,.40,1.));kit._c.clip_end=2000;p=you();tint(MC['shirt_you'],(.02,.02,.026));light((-14,-22,30),(0,0,0),7000,14,(.85,.95,1));m=mat('rock',rough=.9,bump=.5,bscale=.4,bdist=.5,attr=True);ny,nz=150,170;y=np.linspace(-70,190,ny);z=np.linspace(-150,70,nz);Y,Z=np.meshgrid(y,z,indexing='ij');sn=Snow(560,(110,90,90),(0,10,0),.13,es=.55);F=[gridfaces(ny,nz,q>0) for q in(-1,1)]
    def fr(t):
        s=Z-13.*t
        for i,q in enumerate((-1,1)):
            sh=fbm(Y*.022+40+17*i,s*.018+90,3+i,5);la=fbm(Y*.10+20,s*.13+90,9+i,4);cr=np.abs(2*fbm(Y*.055+70,s*.035+60,14+i,4)/.94-1);g=(np.floor(s/17+2.6*sh)+sm(.35,1.,(s/17+2.6*sh)%1))*17-s;x=q*(27+.20*(Z+40)+44*(sh-.42)+13*(la-.45)+7*np.exp(-(cr/.10)**2)-.20*(g-8));C=mix(np.broadcast_to(V3(.24,.21,.20),Y.shape+(3,)),[.42,.37,.32],sm(.35,.6,la));C=mix(C,[.10,.09,.10],sm(.52,.36,sh));C=mix(C,[.05,.045,.05],.8*np.exp(-(cr/.09)**2));C=mix(C,[.0015,.006,.022],sm(30,170,Y));C=mix(C,[.0008,.003,.012],sm(-20,-120,Z));mesh('tw%d'%i,np.stack([x,Y,Z],-1),F[i],m,C)
        sinkpose(p,t,(0,0,0),rz=.9+.12*t,rx=-1.1);sn.set(t,13.);u=LU(t);look(lerp((-10,-46,30),(8,-40,17),u),lerp((0,4,-7),(0,4,-4),u),40,t,.006,roll=lerp(-.09,.09,u))
    return fr
def sub_():                                              # two men in a steel ball under a big float
    deepsea((0,0,0),32,1.35,(.007,.040,.15),(.0006,.003,.020));kit._c.clip_end=1500;Wm=mat('flt',(.82,.83,.80),.38,coat=.4,bump=.05,bscale=.6);O=mat('orm',(.85,.20,.03),.35,coat=.5);St=mat('dst',(.35,.38,.42),.32,metal=.8);x=np.linspace(-30,30,140);R=6.1*np.clip(1-np.abs(x/30.3)**9,0,1)**.5;fl=loft('flo',x,R*.94,R,0*x,Wm,None,72);bd=[loft('bnd%d'%i,np.linspace(a,a+2.2,6),5.78,6.14,0,O,None,72) for i,a in enumerate((-22,19.8))];kl=rbox('kl',(44,1.,2.2),.3,St);kl.matrix_world=TR(0,0,-6.4);tw=rbox('tow',(9,3.4,5.),.9,Wm);tw.matrix_world=TR(5,0,7.6);rl=tubes('rls',[np.stack([(q:=np.linspace(-20,20,50)),0*q+s_*3.4,0*q+h],1) for s_ in(-1,1) for h in(7.4,8.3)]+[np.stack([0*(k:=np.linspace(0,1,50))+a,0*k+s_*3.4,5+3.3*k],1) for a in np.linspace(-20,20,11) for s_ in(-1,1)],[np.full(50,.09)]*26,St,6);sl=[put(lathe('sil%d'%i,[(0,-12.6),(.8,-12.6),(2.3,-9.6),(2.3,-4.),(0,-4.)],O,48),(a,0,0)) for i,a in enumerate((-15,15))]
    [sharp(q,30) for q in sl];sp=ball('sph',(0,0,-10.4),3.65,mat('sphm',(.62,.65,.68),.30,metal=.75,coat=.3,bump=.05,bscale=1.),5);wi=lathe('wng',[(.75,-.25),(1.3,-.25),(1.45,.1),(1.2,.4),(.75,.4)],St,48);wi.matrix_world=TR(-3.0,-2.0,-10.8)@Vector((-3.,-2.0,-.35)).to_track_quat('Z','Y').to_matrix().to_4x4();wg=ball('wgl',(-2.95,-1.98,-10.78),.85,glow('wglm',(1.,.80,.42),2.6,1.),4);ct=rbox('clp',(3.2,3.2,2.6),.5,St);ct.matrix_world=TR(0,0,-7.2);g=group('sub',[fl,*bd,kl,tw,rl,*sl,sp,wi,wg,ct]);wg.visible_shadow=False;lm=glow('beam',(.75,.95,1.),1.,1.,attr=True);n=40;Q,A=np.meshgrid(np.linspace(0,1,30),np.linspace(0,TAU,n,endpoint=False),indexing='ij');r=.5+7*Q;be=mesh('bea',np.stack([r*np.cos(A),r*np.sin(A),-34*Q],-1).reshape(-1,3),woodfaces(30,n),lm,np.dstack([np.broadcast_to(V3(.65,.90,1.),Q.shape+(3,)),.16*(1-Q)**1.6]).reshape(-1,4));be.visible_shadow=False;be.parent=g;be.matrix_local=TR(-9,-1,-7)@RY(.42);L=light((-9,-1,-8),(-24,-1,-40),9000,1.,(.8,.95,1.),'SPOT');L.data.spot_size=.6;sn=Snow(700,(110,80,70),(0,6,0),.13,es=.7);p=you();tint(MC['shirt_you'],(.02,.02,.026))
    def fr(t):
        z=1.3*math.sin(.7*t);g.matrix_world=TR(0,0,z+4)@RY(.03*math.sin(.8*t))@RX(.03*math.sin(.9*t));sn.set(t,11.);u=LU(t);sm_=S(0,1,u);look(lerp((-34,-92,-10),(-17,-46,-15),sm_),lerp((0,0,-.5),(-1.5,0,-5.6),sm_),46,t,.004,roll=lerp(-.05,.05,u))
        k=.36;M=TR(26,-22,-13);p.visible(False)
    return fr
def crack_():                                            # an outer window cracked
    world(top=(.01,.05,.17),low=(.0008,.005,.026),k=.25);light((-9,-13,10),(0,0,0),1900,5,(.85,.95,1));light((11,-8,-3),(0,0,0),700,6,(.35,.65,1));St=mat('dst',(.40,.43,.47),.30,metal=.85,bump=.10,bscale=3.);pl=mesh('plt',np.stack([*(q:=np.meshgrid(np.linspace(-22,22,60),np.linspace(-14,14,40),indexing='ij')),0*q[0]],-1)[...,[0,2,1]]*[1,1,1],gridfaces(60,40,True),St);pl.location=(0,.9,0);rg=lathe('rgw',[(3.6,.9),(3.6,-.2),(3.9,-.6),(5.9,-.6),(6.2,-.3),(6.2,.9)],St,120);sharp(rg,35);rg.matrix_world=RX(-math.pi/2)@Matrix.Diagonal((1,1,-1,1));bo=[]
    for i in range(16):b=lathe('blt%d'%i,[(0,.55),(.34,.55),(.40,.45),(.40,0)][::-1],mat('bol',(.62,.64,.68),.25,metal=1.),6);sharp(b,20);a=i/16*TAU;b.matrix_world=TR(5.0*math.cos(a),-.55,5.0*math.sin(a))@RX(math.pi/2)
    gw=lathe('gwn',[(0,0),(3.65,0),(3.65,.3),(0,.3)],glass('gwm',(.75,.93,1.),.18,.72),96);gw.matrix_world=TR(0,-.05,0)@RX(math.pi/2);wm=ball('win',(0,3.0,0),(4.2,.5,4.2),glow('winm',(1.,.62,.22),1.5,1.,edge=.7),5);wm.visible_shadow=False;light((0,2.,0),(0,-5,0),260,3.,(1.,.70,.35));r=np.random.default_rng(12);P=[];o0=V3(.7,0,.5)
    def grow(p,a,L,d):
        n=16;q=[p]
        for i in range(n):a+=r.normal(0,.17);q.append(q[-1]+L/n*V3(math.cos(a),0,math.sin(a)))
        q=np.array(q);ok=np.hypot(q[:,0],q[:,2])<3.6;k=int(np.argmin(ok)) if not ok.all() else len(q);
        if k>3:P.append((q[:k],d))
        if d<2:
            for j in(5,10):
                if j<k and r.random()<.8:grow(q[j],a+r.choice([-1,1])*r.uniform(.5,1.1),L*.5,d+1)
    for i in range(9):grow(o0,i/9*TAU+r.normal(0,.2),r.uniform(3.2,4.8),0)
    T=when('cracked')-.02;cm=glow('crm',(.93,1.,1.),1.8,.95);n=60;sn=Snow(200,(24,8,16),(0,-5,0),.04);far=[np.linalg.norm(q[0]-o0) for q,d in P]
    def fr(t):
        g=5.2*(1-math.exp(-7*(t-T))) if t>T else 0.;Q=[];R=[]
        for (q,d),f in zip(P,far):
            L=max(g-f,0);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,min(L,s[-1])+1e-4,24);Q.append(np.stack([np.interp(u,s,q[:,a]) for a in(0,1,2)],1)+V3(0,-.10,0)+np.stack([1e-5*u*0+1e-6*np.arange(24),0*u,0*u],1));R.append((.060-.016*d)*np.linspace(1,.35,24)*(L>0)+1e-5)
        c=tubes('crk',Q,R,cm,5);c.visible_shadow=False;show(t>T,c);j=.22*math.exp(-7*max(t-T,0))*math.sin(62*(t-T))*(t>T);sn.set(t,8.);u=LU(t);look(lerp((-6,-25,3),(2.5,-18,1.),u)+V3(j,0,j),(0,0,0),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
# ---------- divers ----------
class Helmet:
    """a working diver's helmet around the head of a Person"""
    def __init__(s,p,clear=False,col=(.92,.62,.05)):
        n=p.n;e=p.h.head['eye.L'];c=V3(0,e[1]+.95,e[2]+.05);s.c=c
        def f(q):x,y,z=[q[i]-c[i] for i in range(3)];d=smin(ell((x,y,z),(0,0,.10),(1.42,1.62,1.62)),cylf((x,y,z),(0,0,-1.35),1.18,.45,2,.1),.35);d=np.maximum(d,-ell((x,y,z),(0,0,.05),(1.22,1.42,1.42)));w=smax(np.abs(x)-.95,np.abs(z-.05)-.72,.35);return np.maximum(d,-np.maximum(w,y+.35))
        sh=sharp(sdf(n+'hm',f,c-2.,c+2.05,.055,mat('hm_'+n,tuple(col),.25,coat=.8)),40);a=np.linspace(0,TAU,80);sq=lambda k:np.sign(np.cos(a))*np.abs(np.cos(a))**.55*k;fy=lambda x,z:-1.62*np.sqrt(np.clip(1-(x/1.42)**2-((z-.1)/1.62)**2,.02,1));fx,fz=sq(.98),.05+np.sign(np.sin(a))*np.abs(np.sin(a))**.55*.75;fr=tubes(n+'fr',[np.stack([c[0]+fx,c[1]+fy(fx,fz)-.03,c[2]+fz],1)],[np.full(80,.12)],mat('frm',(.75,.78,.82),.2,metal=1.),10);U_,V_=np.meshgrid(np.linspace(-.96,.96,24),np.linspace(-.72,.78,20),indexing='ij');gl=mesh(n+'fp',np.stack([c[0]+U_,c[1]+fy(U_,V_)+.02,c[2]+V_],-1).reshape(-1,3),gridfaces(24,20),glass('fpm',(.75,.93,1.),.12,.45));sb=rbox(n+'sb',(.55,.9,.6),.12,mat('frm',(.75,.78,.82),.2,metal=1.));sb.matrix_world=TR(*(c+V3(-1.55,-.1,-.45)));lt=lathe(n+'lt',[(0,0),(.30,0),(.42,.5),(.42,.75),(0,.62)],mat('ltb',(.08,.08,.10),.3,coat=.5),40);lt.matrix_world=TR(*(c+V3(1.05,-.75,1.45)))@RX(math.pi/2+.12);lg=ball(n+'lg',tuple(c+V3(1.05,-1.55,1.36)),(.34,.08,.34),glow('ltg',(1.,.97,.85),4.,1.),3);s.o=[sh,fr,gl,sb,lt,lg]
        for o in s.o:p.wear(o) if o not in(sb,lt,lg) else None
        s.x=[(o,o.matrix_world.copy()) for o in(sb,lt)]+[(lg,TR(*(c+V3(1.05,-1.55,1.36))))];lg.location=(0,0,0)
    def set(s,p):
        for o,M in s.x:o.matrix_world=Matrix(p.Hm.tolist())@M
        s.H=Matrix(p.Hm.tolist())
def diver(name,col=(.80,.10,.03)): return Person(name,'male',hair='short',haircol=(.05,.025,.01),shirt=col,pants=(.03,.035,.05),shoes=(.03,.03,.035),sleeve='long')
def hydra_():                                            # the deepest working dive in the open sea
    deepsea((0,0,8),17,1.35,(.010,.070,.24),(.0008,.006,.036),(.85,.95,1.),(.10,.55,1.));g=bed(1.6,110,240,(.50,.46,.38),R=75);A=diver('d1');B=diver('d2',(.05,.30,.75));HA,HB=Helmet(A),Helmet(B);St=mat('pip',(.55,.57,.55),.45,metal=.6,bump=.25,bscale=.8,bdist=.1);Y=mat('flg',(.92,.60,.05),.35,coat=.5);x=np.linspace(-60,60,80);pi_=loft('pipe',x,2.6,2.6,0*x,St,None,64);pi_.matrix_world=TR(0,2.6,5.4);fl=[loft('fl%d'%i,np.linspace(a,a+.9,5),3.9,3.9,0,Y,None,64) for i,a in enumerate((-1.,.15))];bt=[]
    for o in fl:sharp(o,30);o.matrix_world=TR(0,2.6,5.4)
    for i in range(12):b=lathe('fb%d'%i,[(0,-1.5),(.30,-1.5),(.30,1.5),(0,1.5)],mat('bol',(.70,.72,.76),.25,metal=1.),6);sharp(b,20);a=i/12*TAU;b.matrix_world=TR(0,2.6+3.3*math.cos(a),5.4+3.3*math.sin(a))@RY(math.pi/2)
    wr=group('wr',[tubes('wrb',[np.array([[0,0,z] for z in np.linspace(0,7,20)])],[np.full(20,.24)],mat('wrm',(.75,.10,.05),.3,coat=.6),12),put(rbox('wrh',(1.2,.6,1.5),.2,mat('bol',(.70,.72,.76),.25,metal=1.)),(0,0,-.2))]);um=mat('umb',(.95,.75,.05),.45,coat=.3);sn=Snow(460,(60,44,40),(0,4,14),.07,es=.7);b=[Bubs(26,5+i,.3,'bb%d'%i) for i in(0,1)];sl=light((-26,8,34),(0,0,6),26000,4,(.85,.97,1.),'SPOT');sl.data.spot_size=.8;cone=np.meshgrid(np.linspace(0,1,24),np.linspace(0,TAU,40,endpoint=False),indexing='ij')
    def fr(t):
        a=.42*math.sin(2.6*t);pv=V3(-.2,-1.25,5.4);d=V3(-math.sin(a)*.2-.35,-.25,1);d=nrm(d);wr.matrix_world=TR(*pv)@Vector(tuple(d)).to_track_quat('Z','Y').to_matrix().to_4x4();h=pv+d*6.2;h2=pv+d*4.6;zf=0.
        A.act({'spine03':((1,0,0),14),'upperleg01.L':((1,0,0),-14),'lowerleg01.L':((1,0,0),20),'upperleg01.R':((1,0,0),4)},(-5.2,-4.6,zf),1.15,{'R':dict(at=h+V3(-.35,-.2,0),x=(.55,.5,.1),z=(-.8,-.3,.2),pole=(-.4,-.6,-.6),curl=(.75,.78,.8,.82),thumb=(.6,.6)),'L':dict(at=h2+V3(-.35,.2,0),x=(.55,-.4,.1),z=(-.8,.3,.2),pole=(-.3,.6,-.8),curl=(.75,.78,.8,.82),thumb=(.6,.6))});HA.set(A)
        B.act({'spine03':((1,0,0),12),'neck01':((1,0,0),8)},(7.2,-3.6,zf),-1.0+.08*math.sin(t),{'L':dict(at=(3.3,-1.7,8.2),x=(-.75,.6,-.2),z=(-.2,-.2,1),pole=(.4,-.5,-.7),curl=(.3,.35,.4,.45)),'R':dict(at=(4.8,-3.4,11.4+.4*math.sin(3*t)),x=(-.8,.1,.35),z=(0,-.2,1),pole=(.2,-.8,-.6),curl=(.1,.6,.7,.75))});HB.set(B)
        for i,(q,H) in enumerate(((A,HA),(B,HB))):p=np.array(H.H@Vector(tuple(H.c+V3(-1.5,.9,.2))))[:3];u=np.linspace(0,1,40)[:,None];e=p+V3((-14,16)[i],14,26);c=(1-u)**2*p+2*u*(1-u)*(p+V3(0,7,1+math.sin(t+i)))+u*u*e;tubes('um%d'%i,[c],[np.full(40,.22)],um,10);b[i].set(p+V3(0,-.8,.6),t,16,10,.8)
        sn.set(t,-1.2,1.5);u=LU(t);look(lerp((-13,-40,15),(9,-34,12),u),lerp((.4,0,9.2),(.4,0,9.8),u),48,t,.005,roll=lerp(-.05,.05,u))
    return fr
def helmet_():                                           # the gas was almost half hydrogen
    deepsea((0,0,15.5),8,1.35,(.012,.085,.28),(.001,.008,.045));p=diver('d1');H=Helmet(p,True);n=150;g=np.random.default_rng(4);ty=np.arange(n)%100;hy=ty<49;hs=Swarm('h2a',n,glow('h2m',(.25,.90,1.),1.7,.95),sub=2);hb=Swarm('h2b',n,glow('h2m',(.25,.90,1.),1.7,.95),sub=2);he=Swarm('hea',n,glow('hem',(1.,.62,.12),1.5,.95),sub=2);[setattr(q.o,'visible_shadow',False) for q in(hs,hb,he)];ph=g.uniform(0,1,n);D=g.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];D*=g.uniform(.3,1,n)[:,None]**(1/3);ax=nrm3(g.normal(size=(n,3)));um=mat('umb',(.95,.75,.05),.45,coat=.3,alpha=.42);T=when('hydrogen')-1.4;sn=Snow(200,(24,20,18),(0,4,16),.03,es=.6);b=Bubs(40,5,.16)
    def fr(t):
        p.pose({'head':[((0,0,1),8*math.sin(.9*t)),((1,0,0),2*math.sin(1.3*t))],**JAW(2+2*max(0,math.sin(3*t)))},(0,0,0),rot=r3(RY(.04*math.sin(1.1*t))),gaze=(.2*math.sin(1.2*t),-1,.02));H.set(p);M=np.array(H.H);c=(M@np.r_[H.c,1])[:3];s0=(M@np.r_[H.c+V3(-1.6,-.1,-.5),1])[:3];u=np.linspace(0,1,50)[:,None];e=s0+V3(-9,3,-5);k0=s0+V3(-3.2,-1.6,-1.2);cv=(1-u)**2*e+2*u*(1-u)*k0+u*u*s0;tb=tubes('hos',[cv],[np.full(50,.34)],um,16);tb.visible_shadow=False;x=(ph+.20*t)%1;ins=x>.55;a=np.clip(x/.55,0,1);Q=np.stack([np.interp(a,u[:,0],cv[:,i]) for i in range(3)],1)+D*.20;w=np.clip((x-.55)/.12,0,1)[:,None];I=c+D*V3(1.05,.55,.95)+V3(0,-.85,0)+.08*np.stack([np.sin(3*t+ph*40),0*ph,np.cos(2.6*t+ph*60)],1);P=np.where(ins[:,None],Q*(1-w)+I*w,Q);z=0.062*np.minimum(1,(1-x)*14)*np.minimum(1,x*14);an=3*t+ph*30;d=ax*np.cos(an)[:,None]+nrm3(np.cross(ax,[0,1,.2]))*np.sin(an)[:,None];pu=1+.35*S(T,T+.4,t);hs.set(P+d*.055,z*hy*pu+1e-5);hb.set(P-d*.055,z*hy*pu+1e-5);he.set(P,z*(~hy)*1.05*(1-.45*S(T,T+.4,t))+1e-5);b.set(c+V3(1.5,-.6,-.9),t,7,5,.4);sn.set(t,1.5);v=LU(t);look(c+lerp(V3(-3.6,-13.,1.),V3(2.2,-9.6,.4),v),c+lerp(V3(-.9,0,-.3),V3(-.2,0,-.05),v),50,t,.004,roll=lerp(-.05,.05,v))
    return fr
nrm3=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
# ---------- the bottom ----------
def cucumbers(P):
    m=mat('cuc',(.80,.36,.46),.25,coat=.8,alpha=.9);o=[]
    for i,(x,y,k,r) in enumerate(P):
        u=np.linspace(-1,1,40);q=loft('cu%d'%i,2.1*u,.62*np.sqrt(np.clip(1-u**2,0,1))+.01,.55*np.sqrt(np.clip(1-u**2,0,1))+.01,.5,m,None,28);L=[np.stack([0*(s:=np.linspace(0,1,10))+a,sd*(.35+.35*s),.35-.35*s],1) for a in np.linspace(-1.5,1.5,6) for sd in(-1,1)]+[np.stack([a+.5*(s:=np.linspace(0,1,10)),.2*(j-1)+0*s,.9+1.0*s**.8],1) for j,a in enumerate((-1.,-.6,-.2))];l=tubes('cl%d'%i,L,[np.linspace(.10,.05,10)]*len(L),m,8);g=group('cg%d'%i,[q,l]);g.matrix_world=TR(x,y,0)@RZ(r)@SC(k);o.append((g,x,y,k,r))
    return o
def bottom(c=(0,0,8),k=1.55):
    L=deepsea(c,17,k,(.006,.034,.12),(.0005,.0025,.015),(.86,.95,1.),(.08,.45,1.));return L,bed(1.2,120,280,(.72,.68,.58),R=64)
def land_():                                             # the bottom
    L,h=bottom();p=you();tint(MC['shirt_you'],(.03,.03,.04));cu=cucumbers([(-9,5,.9,.4),(10,9,1.1,2.2),(4.5,-7,.6,1.2)]);sn=Snow(420,(50,40,34),(0,4,14),.055,es=.55);st=0 if A0<2 else 1 if A0<6 else 2;T=A0+1.55;pf=Puffs('silt',90,3,smoke('siltm',(.50,.50,.48),.20,2.2,.06),2.6);pf2=Puffs('silt2',60,8,MC['siltm'],1.7)
    def fr(t):
        for i,(g,x,y,k,r) in enumerate(cu):g.matrix_world=TR(x-.10*t,y,0)@RZ(r)@Matrix.Diagonal((k*(1+.05*math.sin(2*t+i)),k,k*(1+.05*math.cos(2*t+i)),1))
        sn.set(t,-1.)
        if st==0:
            q=t-T;z=max(-7.5*q,0) if q<0 else 0.;k=math.exp(-3.2*max(q,0))*math.sin(min(max(q,0)*7,math.pi)) if q>0 else 0;fl=S(T-.2,T+1.5,t);H={sd:dict(at=(s_*lerp(4.8,3.3,fl),lerp(-2.2,-1.2,fl),lerp(15.5,8.6,fl)+z+.3*math.sin(2*t+s_)),x=(s_*lerp(.6,.35,fl),-.3,lerp(.7,-.7,fl)),z=(s_*.2,.2,1) if fl<.5 else (s_,-.1,.3),pole=(s_,.4,-.5),curl=(.15,.2,.25,.3)) for sd,s_ in(('R',-1),('L',1))};kn=30*k+10*(1-fl);dz=1.1*k;p.act({'upperleg01.L':((1,0,0),-kn),'upperleg01.R':((1,0,0),-kn),'lowerleg01.L':((1,0,0),2*kn),'lowerleg01.R':((1,0,0),2*kn),'foot.L':((1,0,0),-kn*.6+18*(q<0)),'foot.R':((1,0,0),-kn*.6+18*(q<0)),'head':((1,0,0),14*(1-fl)),**JAW(2)},(0,0,z-dz*.9),.25,H);pf.set((0,0,.2),q,(0,0,.6),5.2,3.4,.5);pf2.set((0,-1,.2),q-.1,(0,0,.3),3.2,2.8,.4);u=LU(t);j=.18*math.exp(-6*max(q,0))*math.sin(50*q)*(q>0);look(lerp((-9,-37,10),(6,-29,6.5),u)+V3(j,0,j),lerp((0,0,11.),(0,0,8.2),u),50,t,.005,roll=lerp(-.06,.05,u));return
        if st==1:
            H={sd:dict(at=(s_*1.55,-3.4+.1*math.sin(4*t+s_),12.7+.25*math.sin(3*t+s_)),x=(s_*-.10,-.25,1),z=(s_*.15,-1,-.2) if math.sin(4.4*(t-A0)+.4)>0 else (s_*.15,1,-.2),pole=(s_*.7,.1,-1),curl=(.08,.10,.12,.15),spread=.5,thumb=(.05,.05)) for sd,s_ in(('R',-1),('L',1))};p.act({'head':[((1,0,0),16),((0,0,1),10*math.sin(3*t))]},(0,0,0),.10,H,gaze=(.4*math.sin(3*t),-1,-.3));u=LU(t);look(lerp((-5,-24,13),(3,-19,12.5),u),(0,0,12.4),50,t,.005,roll=lerp(-.05,.05,u));return
        w=S(A0+1.3,A0+1.8,t);H={'R':dict(at=lerp((-3.3,-1.2,8.6),(-3.2,-2.4,14.6),w)+V3(.5*w*math.sin(9*t),0,0),x=lerp((-.3,-.3,-.8),(-.1+.3*math.sin(9*t),-.1,1),w),z=lerp((-1,-.1,.2),(0,1,0),w),pole=(-1,.3,-.7),curl=(.06,.06,.08,.1),spread=.4,thumb=(.1,.1)),'L':dict(at=(3.4,-1.2,8.6),x=(.3,-.3,-.8),z=(1,-.1,.2),pole=(1,.4,-.4),curl=(.2,.25,.3,.35))};p.act({'head':((0,1,0),5*math.sin(2*t)*w)},(0,0,0),-.10,H,extra=p.smile(.9*w));u=LU(t);look(lerp((8,-36,7),(-3,-29,11),u),lerp((0,0,9.4),(0,0,10.2),u),50,t,.005,roll=lerp(.05,-.04,u))
    return fr
def up_():                                               # how do you get back up
    L,h=bottom(k=1.35);p=you();tint(MC['shirt_you'],(.03,.03,.04));cu=cucumbers([(-13,9,1.,.4),(12,14,1.1,2.2)]);sn=Snow(620,(90,70,70),(0,10,30),.085,es=.6);far=A0>5;d=ball('pin',(6,60,170),2.2,glow('pinm',(.55,.85,1.),1.6,.8,edge=1.6),4);d.visible_shadow=False
    def fr(t):
        k=S(A0+.3,A0+1.6,t);q=30*k;p.act({'head':((1,0,0),-q*.75),'neck01':((1,0,0),-q*.45),'spine02':((1,0,0),-q*.2)},(0,0,0),2.5 if not far else .45,{sd:dict(at=(s_*1.,0,0)) if False else None for sd,s_ in(('R',-1),('L',1))},gaze=(0,-1,.45*k));sn.set(t,-1.4);u=S(0,1,LU(t))
        if not far:look(lerp((7,-24,5.5),(4,-21,3.2),u),lerp((0,0,11.),(0,2,15.2),u),44,t,.005,roll=lerp(-.05,.05,u))
        else:look(lerp((-9,-34,13),(-20,-95,46),u**1.2),lerp((0,0,10.),(0,8,14.),u),44,t,.005,roll=lerp(.05,-.04,u))
    return fr
def elephant_():                                         # a big elephant standing on a postage stamp
    world(top=(.07,.30,.62),low=(.008,.05,.17),k=.7);c=V3(0,0,17);light(c+V3(-26,-36,34),c,30000,16,(1,.96,.9));light(c+V3(34,-24,4),c,9000,18,(.7,.86,1));light(c+V3(6,36,24),c,30000,16,(.6,.85,1));feet=[(-2.6,-2.),(2.6,-2.),(-2.6,2.),(2.6,2.)];hipz=[(-6.8,-4.),(6.6,-4.),(-6.8,4.),(6.6,4.)]
    def f(p):
        x,y,z=p;d=smin(ell(p,(0,0,19.5),(9.8,6.8,7.4)),ell(p,(4.5,0,18.8),(6.2,6.4,7.0)),1.5)
        for (a,b),(e,g) in zip(feet,hipz):kn=(.45*a+.55*e,.45*b+.55*g,8.6);d=smin(d,smin(seg(p,(e,g*.85,16.5),kn,3.1,2.35),seg(p,kn,(a,b,1.7),2.3,1.95),.5),1.2);d=smin(d,np.maximum(np.hypot(x-a,y-b)-2.15,np.abs(z-.95)-.95),.35)
        d=smin(d,ell(p,(-11.6,0,24.2),(4.6,3.9,5.0)),1.6);d=smin(d,ell(p,(-12.,0,27.2),(3.0,2.9,2.4)),1.);d=smin(d,seg(p,(-8,0,21.8),(-11,0,23.4),4.2,3.6),1.);T=[(-14.8,0,22.8),(-17.4,0,19.),(-18.0,0,14.4),(-17.3,0,10.4),(-18.8,0,8.2),(-20.6,0,9.2)];R=[2.4,1.75,1.4,1.1,.9,.72]
        for i in range(5):d=smin(d,seg(p,T[i],T[i+1],R[i],R[i+1]),.8 if i==0 else .45)
        return smin(d,seg(p,(-12.8,0,20.2),(-14.2,0,18.8),1.5,.9),.6)
    G=V3(.205,.195,.205);m=mat('elem',rough=.72,coat=.08,bump=.55,bscale=.9,bdist=.22,attr=True);cl=lambda v:mix(mix(np.broadcast_to(G,v.shape),G*.62,n3(v+20,.35,3)),[.34,.24,.23],np.exp(-((v[:,0]+19)/3)**2)*.35*(v[:,2]<14));e=sdf('ele',f,(-22.5,-9,-.4),(12,9,31),.26,m,cl);ob=[e]
    for q in(-1,1):
        a,b=np.meshgrid(np.linspace(0,1,40),np.linspace(0,TAU,60,endpoint=False),indexing='ij');r=a*(1+.16*np.cos(b-.4)+.10*np.cos(2*b+1.)+.03*np.sin(7*b));X=r*np.cos(b)*5.6;Z=r*np.sin(b)*6.6-1.6*a*np.clip(-np.sin(b),0,1);Y=.7*np.sin(X*.6)+.25*np.cos(Z*.9);o=mesh('ear%d'%q,np.stack([X,q*Y,Z],-1).reshape(-1,3),woodfaces(40,60),m,mix(np.broadcast_to(G*1.02,X.shape+(3,)),[.36,.25,.24],sm(.95,.2,a)*.45).reshape(-1,3));md=o.modifiers.new('s','SOLIDIFY');md.thickness=.35;ob.append(o);ey=ball('eey%d'%q,(-14.2,q*3.35,25.4),.48,mat('seye',(.02,.012,.008),.06,coat=1.),4);ob.append(ey);u=np.linspace(0,1,30);ob.append(tubes('tus%d'%q,[np.stack([-14.4-5.4*u,q*(2.1+1.0*np.sin(u*2.4)),20.6-3.6*u+3.8*u*u],1)],[.62*(1-u**2.2)**.6+.03],mat('tusk',(.95,.89,.74),.25,coat=.6),20))
    tl=[np.stack([10.6+1.6*np.sin((u:=np.linspace(0,1,30))*1.6),0*u,21-10*u],1)];ob.append(tubes('tai',tl,[.42*(1-.6*np.linspace(0,1,30))],m,10,[G*.8]));tf=ball('taf',(12.2,0,10.4),(.5,.5,1.4),mat('hairt',(.03,.025,.025),.7),3);ob.append(tf);g=group('elg',ob);w,h=6.6,5.6;k=11;pts=[]
    def edge(a,b,nr,n):
        for i in range(n):
            t0=i/n;c_=a+(b-a)*(t0+.5/n);L=np.linalg.norm(b-a)/n;d=(b-a)/np.linalg.norm(b-a);pts.append(a+(b-a)*t0)
            for th in np.linspace(math.pi,0,8):pts.append(c_+d*.30*L*math.cos(th)-nr*.30*L*math.sin(th))
    A=[V3(-w,-h,0),V3(w,-h,0),V3(w,h,0),V3(-w,h,0)];N=[V3(0,-1,0),V3(1,0,0),V3(0,1,0),V3(-1,0,0)]
    for i in range(4):edge(A[i],A[(i+1)%4],N[i],(12,10)[i%2])
    st=extrude('stp',[[(q[0],q[1]) for q in pts]],.28,mat('stpm',(.96,.94,.88),.6),.03);pi_=rbox('stpi',(w*2-1.8,h*2-1.8,.05),.02,mat('stpb',(.05,.42,.62),.45,coat=.3));pi_.matrix_world=TR(0,0,.15);wh=text('stt','1',3.,.05,mat('stw',(1,.98,.9),.5));wh.matrix_world=TR(w-2.3,-h+2.2,.19);wv=[extrude('sw%d'%i,[[(x,.9*math.sin(x*1.5+i)+.2) for x in np.linspace(-5.4,5.4,40)]+[(x,.9*math.sin(x*1.5+i)-.12) for x in np.linspace(5.4,-5.4,40)]],.05,mat('stw',(1,.98,.9),.5)) for i in range(2)];[setattr(o,'matrix_world',TR(0,-3.6+1.3*i,.19)) for i,o in enumerate(wv)];S_=group('stg',[st,pi_,wh,*wv]);fl=rbox('flo',(900,500,1),.1,mat('flom',(.018,.13,.34),.95));put(fl,(0,120,-.68));T=A0+.45 if A0<1 else -9;pf=Puffs('dst',24,3,smoke('dstm',(.7,.8,.9),.25,2.0,.2),2.2)
    def fr(t):
        q=t-T;z=max(60*(1-(q+.45)/.45),0) if q<0 else 0;sq=.10*math.exp(-5*max(q,0))*math.cos(16*q)*(q>0);wb=.035*math.sin(3.4*t)*(q>0);g.matrix_world=TR(0,0,z+.15)@RY(wb)@RX(wb*.6)@Matrix.Diagonal((1+sq*.5,1+sq*.5,1-sq,1))
        for i,s_ in enumerate((-1,1)):bpy.data.objects['ear%d'%s_].matrix_local=TR(-8.2,s_*4.2,24.8)@RZ(s_*(.85+.22*math.sin(4*t)))@TR(4.4,0,0)
        pf.set((0,-2,.5),q,(0,0,.6),9,1.6,1.2);j=.7*math.exp(-6*max(q,0))*math.sin(50*q)*(q>0);u=LU(t);look(lerp((-22,-76,16),(-8,-62,12),u)+V3(j,0,j) if A0<1 else lerp((-20,-66,17),(-12,-50,8.),u),lerp((-3,0,16),(-3,0,15),u) if A0<1 else lerp((-3,0,13),(-1,0,8.5),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
def stamps_():                                           # cover the whole body in those stamps
    deepsea((0,0,9),17,1.7,(.03,.16,.42),(.003,.02,.09));p=you();tint(MC['shirt_you'],(.05,.05,.07));H={sd:dict(at=(s_*5.4,-.6,10.4),x=(s_*.75,-.1,-.5),z=(s_*.3,0,1),pole=(s_*.4,.8,-.6),curl=(.05,.05,.08,.1),spread=.5,thumb=(.05,.05)) for sd,s_ in(('R',-1),('L',1))};p.act({'upperleg01.L':((0,1,0),-5),'upperleg01.R':((0,1,0),5)},(0,0,0),0.,H);h=p.h;F=[f for f,g in zip(h.F,h.G) if g=='body'];v=p.v;Q=np.array([f if len(f)==4 else list(f)+[f[2]] for f in F]);a,b,c,d=[v[Q[:,i]] for i in range(4)];N=np.cross(c-a,d-b);Ar=np.linalg.norm(N,axis=1)/2;N=N/(2*Ar[:,None]+1e-9);cen=(a+b+c+d)/4;e=h.head['eye.L'];hz=p.tf(h.head['neck01'])[2];ok=~((cen[:,2]>hz+.55)&(cen[:,1]<p.lips[1]+.9)&(np.abs(cen[:,0])<.75));Ar=Ar*ok;g=np.random.default_rng(3);n=9000;i=g.choice(len(Ar),n,p=Ar/Ar.sum());u,w=g.random((2,n));P=(1-u)[:,None]*((1-w)[:,None]*a[i]+w[:,None]*b[i])+u[:,None]*((1-w)[:,None]*d[i]+w[:,None]*c[i]);keep=[];G={}
    for k in range(n):                                   # keep points that are not too close to each other
        q=tuple(np.floor(P[k]/.23).astype(int));
        if all(np.linalg.norm(P[k]-P[j])>.225 for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) for j in G.get((q[0]+x,q[1]+y,q[2]+z),())):G.setdefault(q,[]).append(k);keep.append(k)
    P,No=P[keep],N[i[keep]];m=len(P);print('stamps',m);cz=(P[:,2]-P[:,2].min())/np.ptp(P[:,2]);up=np.cross(No,g.normal(size=(m,3))*.25+[0,0,1.]);up=nrm3(up);t2=np.cross(No,up);M=np.stack([up,t2,No],-1);qv=np.array([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.36,-.36,.06),(.36,-.36,.06),(.36,.36,.06),(-.36,.36,.06)],float);pal=np.array([(.85,.12,.08),(.05,.42,.72),(.95,.62,.05),(.10,.55,.25),(.55,.18,.62),(.92,.35,.50)]);A=Swarm('sta',m,mat('stam',(.97,.95,.88),.5,coat=.3),qv[:4],[(0,1,2,3)]);B=Swarm('stb',m,mat('stbm',rough=.4,coat=.4,attr=True),qv[4:],[(0,1,2,3)],col=True);cc=pal[g.integers(0,6,m)];sn=Snow(200,(50,40,34),(0,8,9),.05,es=.6);jt=g.uniform(0,.25,m)
    for o in(A.o,B.o):o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
    def fr(t):
        k=np.clip((t-.15-cz*1.55-jt)/.22,0,1);s=k*(1+.55*np.sin(k*math.pi));off=(.17+1.6*(1-k)**2)[:,None]*No;A.set(P+off,.262*s+1e-5,M);B.set(P+off+No*.012,.262*s+1e-5,M,cc);sn.set(t,-1.);u=LU(t);an=lerp(-.55,.5,u);look((38*math.sin(an),-38*math.cos(an),lerp(6,12,u)),(0,0,9.2),52,t,.004,roll=lerp(-.05,.05,u))
    return fr
