"""Reel: how a popcorn kernel explodes and kicks itself into the air. 1 unit = 1 mm. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from extras import *
CUT=[0,1.96,4.74,6.42,9.20,10.80,12.20,13.12,15.72,18.44,20.95]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
# ---------- the kernel ----------
def kshape(d):
    """corn kernel: rounded wide crown up, narrow tip down, slightly flat. d = directions on a sphere"""
    x,y,z=d.T;w=np.interp(z,[-1,-.75,-.3,.3,.75,1],[.50,.55,.86,1.04,1.02,.98]);r=1+.02*(n3(d+5,1.6,3)-.47);return np.stack([x*w*3.3*r,y*w*2.45*r,(z*3.5-.55*np.exp(-((z-1)/.10)**2)*0-.9*sm(-.7,-1,z))*r],1)
def kcol(v): 
    z=v[:,2];g=n3(v,.9,4);C=mix(np.broadcast_to(V3(.74,.27,.004),v.shape),[.90,.46,.03],sm(.35,.65,g));C=mix(C,[.80,.66,.36],sm(-2.3,-3.7,z)*.9);return mix(C,[.35,.17,.05],sm(-4.0,-4.25,z)*.8)
def kernel(name='ker',sub=6,m=None): v,f=ico(sub);p=kshape(v);return mesh(name,p,f,m or mat('kerm',rough=.16,coat=.9,bump=.05,bscale=1.5,bdist=.03,attr=True),kcol(p))
def pan(e=1.,glo=.0,R=60.):
    """dark pan with a film of oil and a hot glow"""
    n=260;a=np.linspace(-R,R,n);X,Y=np.meshgrid(a,a,indexing='ij');H=.10*fbm(X*.20+40,Y*.20+40,3);q=np.exp(-(X**2+Y**2)/420.);C=mix(np.broadcast_to(V3(.035,.036,.042),X.shape+(3,)),[.42,.07,.015],q*glo);return mesh('pan',np.stack([X,Y,H-.05],-1),gridfaces(n,n),mat('panm',rough=.16,coat=.8,metal=.3,attr=True),C)
class Oil:
    """little oil bubbles that swell and burst around a spot"""
    def __init__(s,n=80,seed=2,r=(3.2,15),k=1.): g=np.random.default_rng(seed);a=g.uniform(0,TAU,n);q=g.uniform(*r,n);s.p=np.stack([q*np.cos(a),q*np.sin(a),0*q+.05],1);s.r=g.uniform(.10,.42,n)*k;s.f=g.uniform(1.2,3.,n);s.o=g.uniform(0,1,n);s.s=Swarm('oil',n,glass('oilm',(1,.85,.45),.35,.45),sub=3)
    def set(s,t,k=1.): u=(t*s.f+s.o)%1;s.s.set(s.p,s.r*k*np.sin(np.minimum(u*1.15,1)*math.pi*.62)*(u<.87)+1e-4)
def kitchen(k=1.,warm=(1.,.50,.16),top=(.95,.42,.06),low=(.36,.07,.01)): world(top=top,low=low,k=.6);return [light((-16,-22,24),(0,0,2),6500*k,10,(1,.95,.88)),light((20,-14,8),(0,0,2),2600*k,12,(1,.78,.5)),light((3,22,18),(0,0,2),7000*k,11,(1,.86,.62))]
# ---------- popped popcorn ----------
class Pop:
    """white starch foam that grows out of a kernel, made of many lumps. set(g): 0 = closed .. 1 = open; L: how far the leg's foot is from the middle (0 = no leg)"""
    def __init__(s,name='pc',seed=4,n=17):
        r=np.random.default_rng(seed);s.n=name;D=r.normal(size=(n,3));
        for _ in range(60):                                   # spread the lumps, but not evenly
            D/=np.linalg.norm(D,axis=1)[:,None];d=D[:,None]-D[None];q=(d**2).sum(-1)+np.eye(n);D=D+.018*(d/q[...,None]**1.5).sum(1)
        D/=np.linalg.norm(D,axis=1)[:,None];D[:,1]*=.85;s.D=D*r.uniform(1.9,4.1,n)[:,None];s.R=r.uniform(1.15,2.15,n);s.de=r.uniform(0,.35,n);s.m=mat('popm',rough=.55,coat=.15,bump=.35,bscale=2.6,bdist=.06,attr=True)
        k=[];kr=[]
        for i in range(n):
            for _ in range(3):v=r.normal(size=3);v/=np.linalg.norm(v);e=nrm(D[i]);v=nrm(v-e*(v@e)*.9+.45*e);k.append(s.D[i]+v*s.R[i]*.62);kr.append(s.R[i]*r.uniform(.58,.84))
        s.D=np.r_[s.D,k];s.de=np.r_[s.de,np.repeat(s.de,3)+.05];s.R=np.r_[s.R,kr];h=nrm(V3(.5,-.35,-.75));s.hd=h
    def set(s,g,M=Matrix(),L=0.,legd=(0,0,-1),foot=.95):
        gi=np.clip((g*1.4-s.de),0,1)**.6;C=s.D*gi[:,None];R=s.R*gi+.02;d=nrm(V3(*legd));lo=np.minimum((C-R[:,None]).min(0),-2.1)-.5;hi=np.maximum((C+R[:,None]).max(0),2.1)+.5
        if L:e=d*L;lo=np.minimum(lo,e-foot-.5);hi=np.maximum(hi,e+foot+1.9)
        h=.19;ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)];P=np.meshgrid(*ax,indexing='ij');f=np.sqrt(P[0]**2+P[1]**2+P[2]**2)-(1.2+1.0*g)
        for c,q in zip(C,R):
            if q>.05:
                i=[slice(max(int((c[j]-q-.8-lo[j])/h),0),int((c[j]+q+.8-lo[j])/h)+2) for j in range(3)];w=[P[j][i[0],i[1],i[2]]-c[j] for j in range(3)];f[i[0],i[1],i[2]]=smin(f[i[0],i[1],i[2]],np.sqrt(w[0]**2+w[1]**2+w[2]**2)-q,.26)
        if L:f=smin(f,seg(P,(0,0,0),d*L*.95,2.0,.95),.7);f=smin(f,ell(P,d*L+V3(.55,-.1,.05),(1.75,1.25,.80)),.5)
        v,fc,_,_=marching_cubes(f,0,spacing=(h,)*3);v=v+lo;q=np.linalg.norm(v[:,None]-C[None],axis=2)-R[None]*1.;q=np.sort(q,axis=1);cr=sm(.42,.02,q[:,1]-q[:,0]);u=v/(np.linalg.norm(v,axis=1)[:,None]+1e-6);nz=n3(v+20,1.5,7,3)-.47;v2=v+u*(.75*nz+.26*(n3(v+30,3.4,8,2)-.47))[:,None]
        c=mix(np.broadcast_to(V3(.90,.86,.76),v.shape),[.84,.58,.22],cr*.30);c=mix(c,[.95,.92,.86],np.clip(nz*2.4,0,1)*(1-cr));hl=sm(.80,.90,u@s.hd+.35*nz)*sm(3.4,2.6,np.linalg.norm(v,axis=1)*.0+q[:,0]*0+3);c=mix(c,[.62,.24,.02],hl*.9)
        if L:t=np.clip((v@d-3.0)/1.5,0,1)*sm(1.7,1.2,np.linalg.norm(v-np.outer(v@d,d),axis=1));c=mix(c,[.88,.68,.34],t*.40)
        o=blob(s.n,v2,fc[:,::-1],s.m,c);o.matrix_world=M;return s
# ---------- shots ----------
def A_():                                               # about to explode
    kitchen();k=kernel();oi=Oil(90);pan(glo=1.);r=np.random.default_rng(8);O=[kernel('kb%d'%i,5) for i in range(7)];at=[(-11,9),(12,12),(-15,22),(3,19),(17,27),(-6,31),(9,-9.5)];hg=ball('hot',(0,0,2.),(5.6,3.,5.4),glow('hotm',(1.,.32,.03),1.1,.5,edge=3.2),4);hg.location=(0,5.5,3.4);hg.visible_shadow=False;pf=Puffs('stp',16,3,smoke('stpm',(1,.95,.9),.35,1.4,.6),1.4)
    for i,(x,y) in enumerate(at):O[i].matrix_world=TR(x,y,2.3)@RZ(i*1.3)@RX(1.45+.1*i)
    def fr(t):
        a=.05+.16*S(0,1.9,t);j=a*V3(math.sin(71*t),math.sin(83*t+1),.8*abs(math.sin(64*t)));z=1+.05*S(.3,1.96,t)+.02*math.sin(40*t);k.matrix_world=TR(*(V3(0,0,3.6)+j))@RY(.10+.05*math.sin(53*t))@RX(.05*math.sin(47*t))@Matrix.Scale(z*1.02,4);oi.set(t);setalpha(MC['hotm'],.45+.45*S(0,1.9,t)+.12*math.sin(23*t));pf.set((3,3,2),(t%.95)+.02,(0,1,1.),2.,.9,4.);u=S(0,1.96,t);look(lerp((7.5,-24,10.),(-3.2,-18.5,6.4),u)+j*.25,lerp((.3,0,2.9),(0,0,3.1),u),50,t,.004,roll=lerp(-.10,.07,u),focus=(0,-2.4,3.6),fstop=1.3)
    return fr
class Cut:
    """kernel sliced open towards the camera: hull, hard outer starch, soft starch, germ, with water drops inside"""
    def __init__(s,n=74):
        v,f=ico(6);p=kshape(v);kp=f[(v[f][:,:,1].mean(1)>0)];
        s.back=mesh('cbk',p*1.0,kp,mat('cbm',rough=.2,coat=.8,attr=True),kcol(p));a=np.linspace(0,TAU,360,endpoint=False);d=np.stack([np.cos(a),0*a,np.sin(a)],1);E=kshape(d);q=np.r_[0,np.linspace(.03,.905,120),np.linspace(.915,1,10)];Q,A=np.meshgrid(q,np.arange(360),indexing='ij');X=E[A]*Q[...,None];cz=X[...,2];cx=X[...,0]
        no=fbm(cx*1.3+20,cz*1.3+20,4);hull=sm(.925,.94,Q);soft=sm(.60,.42,np.hypot(cx/2.4,(cz-.1)/3.)+.25*(no-.5));w1,w2=worley(cx*2.4+30,cz*2.4+30,4);C=mix(np.broadcast_to(V3(.80,.46,.07),Q.shape+(3,)),[.90,.60,.16],np.clip(w2-w1,0,1)*.7);C=mix(C,[.86,.80,.66],soft);gm=sm(1.02,.94,np.hypot((cx-.0)/1.25,(cz+2.1)/1.55)+.1*(no-.5));C=mix(C,[.74,.58,.20],gm);C=mix(C,[.56,.34,.06],gm*sm(.62,.50,np.hypot((cx-.0)/1.25,(cz+2.0)/1.4)));C=mix(C,[.55,.13,.004],hull)
        H=.05*(w2-w1)*(1-soft)*(1-hull)+.05*no;s.X=X.copy();s.X[...,1]=-H-.10*hull;s.C=C;s.F=woodfaces(len(q),360);s.m=mat('cutm',rough=.34,coat=.5,attr=True);s.face=mesh('cface',s.X.reshape(-1,3),s.F,s.m,C.reshape(-1,3));r=np.random.default_rng(5);P=[]
        while len(P)<n:
            x,z=r.uniform(-2.7,2.7),r.uniform(-3.0,2.9);
            if (x/2.75)**2+((z-.2)/3.1)**2<1 and all((x-a_)**2+(z-b_)**2>.12 for a_,b_ in P):P.append((x,z))
        s.P=np.array([(x,-.15,z) for x,z in P]);s.r=r.uniform(.10,.21,n);s.o=r.uniform(0,TAU,n);s.w=Swarm('wat',n,mat('watm',(.015,.26,.80),.06,coat=1.,emit=(.02,.30,1.),es=.18),sub=3)
        s.all=[s.back,s.face,s.w.o]
def B_():                                               # a tiny bit of water with no way out
    world(top=(.98,.56,.10),low=(.62,.17,.02));light((-10,-16,14),(0,0,0),3300,7,(1,.97,.92));light((13,-12,-4),(0,0,0),900,8,(1,.8,.6));light((2,14,12),(0,0,0),1800,7,(1,.9,.75));c=Cut();k=kernel('kf');v,f=ico(6);fk=f[v[f][:,:,1].mean(1)<=0];bpy.data.objects.remove(k);p=kshape(v);fr_=mesh('cfr',p*1.002,fk,mat('kerm',rough=.16,coat=.9,bump=.05,bscale=1.5,bdist=.03,attr=True),kcol(p))
    def fr(t):
        k=snap(2.05,2.75,t);fr_.matrix_world=TR(-9.5*k,-3.5*k,3.*k*k)@RZ(-1.9*k);show(k<.99,fr_);P=c.P+.07*np.stack([np.sin(5*t+c.o),0*c.o,np.cos(4.3*t+c.o*2)],1);hit=0
        for tb in(3.45,3.86,4.25):hit+=math.exp(-7*(t-tb))*(t>tb)
        P=P*(1+.05*hit*np.array([1,0,1]));s=.55+.45*spring(2.7,t,.6,9);c.w.set(P,c.r*s*(1+.15*np.sin(6*t+c.o)));u=S(1.96,4.74,t);look(lerp((-3.8,-25,3.5),(2.4,-19.,.6),u),lerp((0,0,-.2),(.1,0,0),u),50,t,.004,roll=lerp(.08,-.05,u))
    return fr
def C_():                                               # at 356 degrees
    world(top=(.80,.16,.03),low=(.16,.012,.004),k=.7);light((-9,-14,13),(0,0,0),2300,6,(1,.92,.84));light((9,-9,-8),(0,0,-1),1900,6,(1.,.35,.06));light((2,13,10),(0,0,0),2200,7,(1,.6,.3));gl=glass('thg',(.95,.98,1),.05,.6);tb=lathe('tht',[(0,-5.0),(.55,-5.0),(.62,-4.9),(.62,5.2),(.45,5.6),(0,5.75)],gl,64);bl=ball('thb',(3.55,0,-5.4),(1.12,)*3,mat('merc',(.95,.03,.02),.12,coat=1.,emit=(1,.05,.02),es=.5),4);tb.location=(3.55,0,0);u0=np.linspace(0,1,40);k=kernel();tk=[bx_('tk%d'%i,(2.15 if i%5==0 else 2.45,2.85),(-.1,.1),(-4+.42*i-.035,-4+.42*i+.035),mat('tkm',(1,1,1),.4,emit=(1,1,1),es=.5)) for i in range(22)];fl=Flames();hg=ball('hot',(-1.6,0,.3),(5.4,2.,5.6),glow('hotm',(1.,.28,.03),1.1,.5,edge=3.2),4);hg.location=(-1.6,6,.2);hg.visible_shadow=False
    def fr(t):
        q=S(4.78,6.15,t);z=lerp(-3.6,4.4,q)+.06*math.sin(30*t);tubes('merl',[np.stack([0*u0+3.55,0*u0,-5.4+(z+5.4)*u0],1)],[np.full(40,.36)],mat('merc'),20);j=(.05+.16*q)*V3(math.sin(71*t),math.sin(83*t),math.sin(64*t));k.matrix_world=TR(*(V3(-1.7,0,.6)+j))@RY(-.08)@Matrix.Scale(.80*(1+.05*q),4);fl.set(t,(-1.7,0,-6.1),q);setalpha(MC['hotm'],.25+.55*q);u=S(4.74,6.42,t);look(lerp((1.5,-29,1.5),(-1.,-26,-.6),u)+j*.4,(.35,0,-.5),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
def bx_(n,x,y,z,m,b=.03): o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2));return o
class Flames:
    """a ring of gas flames: blue at the bottom, orange tips"""
    def __init__(s,n=9,seed=2):
        r=np.random.default_rng(seed);s.n=n;s.x=np.linspace(-2.7,2.7,n)+r.normal(0,.1,n);s.y=r.uniform(-1.4,.9,n);s.o=r.uniform(0,9,n);s.h=r.uniform(.8,1.25,n);s.u=np.linspace(0,1,40);s.a=np.linspace(0,TAU,28,endpoint=False);C=np.zeros((40,28,4));u=s.u[:,None]*np.ones((1,28));C[...,:3]=mix(mix(np.broadcast_to(V3(.05,.25,1.),u.shape+(3,)),[1.,.62,.08],sm(.10,.38,u)),[1.,.16,.01],sm(.5,1,u));C[...,3]=.95*sm(1.,.55,u)*(.45+.55*sm(0,.3,u));s.C=np.concatenate([C.reshape(-1,4)]*n);F=woodfaces(40,28);s.F=np.concatenate([F+i*1120 for i in range(n)])
    def set(s,t,c,k=1.):
        V=[]
        for i in range(s.n):
            H=s.h[i]*(2.6+1.8*k)*(1+.16*math.sin(17*t+s.o[i])+.10*math.sin(29*t+2*s.o[i]))*(1-.05*abs(s.x[i])**1.5*.6);r=.52*np.sin(np.clip(s.u*.93+.07,0,1)**.55*math.pi)**.9*(1-.25*s.u);U,A=np.meshgrid(s.u,s.a,indexing='ij');w=.30*U**1.6*np.sin(11*t+3*U+s.o[i]);V.append(np.stack([s.x[i]*(1-.18*U)+w+r[:,None]*np.cos(A),s.y[i]+r[:,None]*np.sin(A),U*H],-1).reshape(-1,3)+np.asarray(c))
        mesh('flm',np.concatenate(V),s.F,glow('flmm',(1,1,1),2.0,1.,attr=True),s.C).visible_shadow=False
def D_():                                               # it pushes ten times harder than the air around you
    world(top=(.70,.10,.03),low=(.10,.008,.004),k=.7);light((-10,-16,14),(0,0,0),3300,7,(1,.95,.9));light((13,-12,-4),(0,0,0),1500,8,(1,.45,.2));light((2,14,12),(0,0,0),2200,7,(1,.6,.35));c=Cut(110);r=np.random.default_rng(3);nA=12;an=np.linspace(0,TAU,nA,endpoint=False)+.12;AR=[]
    d=[(math.cos(a),math.sin(a)) for a in an];E=kshape(np.array([(x,0,z) for x,z in d]));o0=c.X.copy()
    def fr(t):
        q=S(6.42,8.6,t);b=1+.10*q+.02*math.sin(46*t)*q;pul=.5+.5*math.sin(13*t);X=o0*b;C=mix(c.C,[1.,.35,.05],np.full(c.C.shape[:2],.30*q));mesh('cface',X.reshape(-1,3),c.F,c.m,C.reshape(-1,3));c.back.matrix_world=Matrix.Scale(b,4);tt=t*(1.5+4*q);P=c.P*b+.12*(1+1.6*q)*np.stack([np.sin(tt*2.1+c.o*3),0*c.o,np.cos(tt*1.8+c.o*2)],1)*.7;c.w.set(P*np.array([.90,1,.90]),c.r*(1+.42*q)*(1+.12*np.sin(20*t+c.o)));tint(MC['watm'],lerp((.015,.26,.80),(.62,.80,.95),q),(.35,.65,1.),.18+.25*q)
        for i,(e,(x,z)) in enumerate(zip(E,d)):
            k=spring(6.75+.05*i,t,.5,12);p=V3(e[0]*(b*(.80+.12*pul*q)),-.6,e[2]*(b*(.80+.12*pul*q)));L=(1.0+.5*q)*k;arrow('ar%d'%i,p+V3(x,0,z)*(L*.55),(x,z),max(L,.05),.17*max(k,.05),(1,.86,.12),)
        u=S(6.42,9.2,t);j=.06*q*V3(math.sin(71*t),0,math.sin(64*t));look(lerp((2.8,-24,-1.),(-1.8,-22,1.2),u)+j,lerp((0,0,0),(0,0,.1),u),50,t,.004,roll=lerp(-.07,.05,u))
    return fr
def burst(T,cam,T0,T1,far=0.):
    """the hull rips and the starch blows up"""
    kitchen(1.,top=(.98,.50,.08),low=(.45,.09,.01));k=kernel();pc=Pop();pan(glo=.9);oi=Oil(70);pf=Puffs('stm',34,5,smoke('stmm',(1,.96,.90),.42,1.6,.5),2.3);sp=Sparks('oils',70,3,(1.,.80,.30),3.,.10);r=np.random.default_rng(6);v,f=ico(2);n=46;D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];D[:,2]=np.abs(D[:,2])*.8;sh=Swarm('sh',n,mat('shm',(.90,.42,.03),.25,coat=.8),v,f);M0=rotto(r.normal(size=(n,3)));w=r.uniform(4,14,n);sz=r.uniform(.10,.34,n)
    u=np.linspace(0,1,40);ck=[]
    for i in range(5):
        a0=-1.55+.35*(i-2);d=np.stack([np.cos(a0+.25*np.sin(u*9+i))*np.cos(1.25-2.2*u*(.5+.12*i)),np.sin(a0+.25*np.sin(u*9+i))*np.cos(1.25-2.2*u*(.5+.12*i)),np.sin(1.25-2.2*u*(.5+.12*i))],1);ck.append(kshape(d/np.linalg.norm(d,axis=1)[:,None])*1.012)
    def fr(t):
        a=t-T;q=S(T-.45,T,t);j=.16*q*V3(math.sin(71*t),math.sin(83*t),math.sin(64*t))*(a<0);g=1-math.exp(-7.5*max(a,0)) if a>0 else 0;M=TR(*(V3(0,0,3.7+1.6*g)+j))@RY(.08+.35*g)
        k.matrix_world=M@Matrix.Scale(1.02+.06*q,4);show(a<=0,k)
        pc.set(max(g,.05),M@Matrix.Scale(.9,4));show(a>0,bpy.data.objects['pc']);m=max(int(q*39),1);o=tubes('ckl',[lerp(c[0],c,np.minimum(np.arange(40),m)[:,None]/39) if False else c[np.minimum(np.arange(40),m)] +1e-4*np.arange(40)[:,None] for c in ck],[np.full(40,.075)*np.clip(1.2-u,.3,1)]*5,glow('cklm',(1.,.95,.70),4.,1.),8);o.matrix_world=k.matrix_world;show(q>.02 and a<=0,o);o.visible_shadow=False
        b=max(a,0);sh.set(V3(0,0,4)+D*(3.2+15*(1-math.exp(-3*b))/1.6)[...,None]*1. if np.ndim(b) else V3(0,0,4)+D*(3.2+9.5*(1-math.exp(-3*b)))+V3(0,0,-9)*b*b,np.stack([sz,sz*.8,sz*.18],1)*(1. if a>0 else 0)+1e-5,np.array([np.array(Matrix.Rotation(w_*b,3,Vector(x))) for w_,x in zip(w,D)])@M0);pf.set((0,0,4.),a,(0,.6,1.),7.,.9,5.);sp.set((0,-1,4),(0,-.4,.6),a,26,14,.5,1.3);oi.set(t,1+.6*q);u_=S(T0,T1,t);cam(t,u_,j+V3(shake(t,[(T,1.)],.45),0,shake(t,[(T+.02,1.)],.4)))
    return fr
def E_(): return burst(9.62,lambda t,u,j:look(lerp((-6,-21,7.5),(5.,-32,10.),u)+j,lerp((0,0,3.6),(0,0,4.6),u),50,t,.004,roll=lerp(.09,-.06,u)),9.2,10.8)
def F_():                                               # hot starch blows up into foam: close, growing bubbles
    world(top=(1.,.62,.18),low=(.70,.22,.03));light((-9,-14,13),(0,0,0),3300,7,(1,.97,.93));light((12,-11,-3),(0,0,0),1100,8,(1,.75,.5));light((2,12,12),(0,0,0),2200,7,(1,.9,.8));r=np.random.default_rng(5);n=1100;an=r.uniform(0,TAU,n);R=np.sqrt(r.uniform(0,1,n))*9;P=np.stack([R*np.cos(an),r.uniform(-.8,3,n)+.03*R**2,R*np.sin(an)*1.6],1);sz=r.uniform(.22,.95,n)**1.2;de=.55*np.hypot(P[:,0],P[:,2])/9+r.uniform(0,.12,n);v,f=ico(4);v=v*(1+.10*(n3(v+3,3.,5)-.47))[:,None];s=Swarm('foa',n,mat('foam',rough=.30,coat=.5,bump=.15,bscale=4,attr=True),v,f,col=True);C=mix(np.broadcast_to(V3(.86,.80,.66),(n,3)),[.84,.58,.22],r.uniform(0,.7,n)**2);o=np.asarray(r.uniform(0,TAU,n))
    def fr(t):
        a=np.clip((t-10.72-de)*2.6,0,9);g=np.where(a>0,1-np.exp(-2.4*a)*np.cos(4.*a),0);s.set(P+V3(0,1,0)*(3*(1-np.clip(g,0,1)))[:,None],sz*1.25*np.clip(g,.001,2)*(1+.05*np.sin(9*t+o)),col=C);u=S(10.8,12.2,t);look(lerp((-2.5,-10.5,-1.5),(2.2,-17,2.2),u),lerp((0,0,-.4),(0,0,.2),u),50,t,.004,roll=lerp(-.12,.10,u))
    return fr
def stagefloor(col=(.02,.30,.60)):
    world(top=(.10,.58,.86),low=(.015,.24,.50));light((-13,-20,20),(0,0,4),6500,8,(1,.97,.92));light((16,-14,2),(0,0,4),1900,10,(1,.86,.72));light((2,18,17),(0,0,4),4200,9,(.8,.92,1));n=50;a=np.linspace(-90,90,n);X,Y=np.meshgrid(a,a,indexing='ij');return mesh('fl',np.stack([X,Y,0*X],-1),gridfaces(n,n),mat('flm',col,.22,coat=.6))
def G_():                                               # look underneath (follow)
    stagefloor();pc=Pop();mg=[lathe('mgr',[(3.6+.28*math.cos(a),.28*math.sin(a)) for a in np.linspace(0,TAU,13)],mat('mgm',(.95,.72,.15),.18,metal=1.,coat=.5),96),lathe('mgl',[(0,-.10),(3.4,-.06),(3.4,.06),(0,.10)],glass('mgg',(.85,.95,1),.12,.5),64),tubes('mgh',[np.array([(3.8,0,0),(4.6,0,0),(9.,0,0)])],[np.array([.24,.42,.46])],mat('mgw',(.45,.12,.04),.3,coat=.7),20)]
    def fr(t):
        z=lerp(3.4,5.9,S(12.24,13.0,t))+.2*math.sin(3*t);pc.set(1.,TR(0,0,z)@RY(.15*math.sin(1.7*t))@RZ(.9*(t-12.2))@Matrix.Scale(.62,4),L=4.2);M=TR(*lerp((9,-5.5,1.5),(1.9,-6.,3.3),S(12.3,12.95,t)))@RX(1.35)@RZ(-.75)
        for o in mg:o.matrix_world=M
        if t<12.2:pass
        u=S(12.2,13.12,t);look(lerp((4,-22,9.),(-2.,-21,1.6),u),lerp((0,0,4.3),(.4,0,4.6),u),50,t,.004,roll=lerp(.05,-.06,u))
    return fr
def H1_():                                              # follow, because almost nobody has seen this: slow orbit from below
    stagefloor();pc=Pop();rg=[lathe('hr%d'%i,[(1+.018*math.cos(a),.018*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('hrm%d'%i,(1.,.90,.35),2.,1.),96) for i in range(3)];sp=Oil
    def fr(t):
        z=5.4+.25*math.sin(2.6*t);l=.05+.35*S(14.7,15.6,t)+.12*math.sin(17*t)*S(14.4,15.6,t);pc.set(1.,TR(0,0,z)@RZ(1.4*(t-13.1))@Matrix.Scale(.62,4),L=4.2+3*l)
        for i,o in enumerate(rg):q=(t*.8+i/3)%1;o.matrix_world=TR(0,0,.06)@Matrix.Scale(2.+8*q,4);o.visible_shadow=False;setalpha(MC['hrm%d'%i],.7*(1-q)*S(0,.2,q))
        u=S(13.12,15.72,t);look(lerp((-9,-20,1.2),(7.5,-17,.9),u),lerp((0,0,4.6),(0,0,5.0),u),50,t,.004,roll=lerp(-.05,.07,u))
    return fr
def I_():                                               # it grows a leg and kicks itself into the air
    stagefloor((.92,.42,.05));world(top=(1.,.70,.22),low=(.80,.30,.03));pc=Pop();T=16.92;ds=Puffs('kd',22,4,smoke('kdm',(1,.93,.8),.45,1.6,.5),1.5);sp=Sparks('ks',44,5,(1.,.95,.6),4.,.10);ln=[lathe('jr%d'%i,[(1+.04*math.cos(a),.04*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('jrm%d'%i,(1,1,1),1.6,1.),72) for i in range(2)]
    def fr(t):
        g=S(15.80,16.55,t);cr=S(16.60,T-.03,t)*(1-S(T-.03,T+.05,t));a=max(t-T,0);k=.62;L=4.2+2.7*g+.25*math.sin(24*t)*(1-g)*g*4-1.4*cr+1.0*S(T-.02,T+.06,t)*math.exp(-5*a);h=15.*a-8.2*a*a;ft=.42;zc=k*L+ft+h;M=TR(.8*a,0,zc)@RY(6.3*a)@RY(.10*math.sin(5*t)*(a<=0))@Matrix.Diagonal((k*(1+.07*cr),k*(1+.07*cr),k*(1-.05*cr),1));pc.set(1.,M,L=L);ds.set((0,-.5,.3),a,(0,0,.2),5.,.50,1.);sp.set((0,-.5,.3),(0,-.2,.5),a,15,14,.5,1.2)
        for i,o in enumerate(ln):b=a-.07*i;q=1-math.exp(-5*max(b,0));o.matrix_world=TR(0,0,.08)@Matrix.Scale(1.+8*q,4);o.visible_shadow=False;show(0<b<.6,o);setalpha(MC['jrm%d'%i],.8*(1-S(0,.6,b)))
        u=S(15.72,16.7,t);w=S(T-.05,18.2,t);z=lerp(4.6,5.0,u)+lerp(0,3.8,w)
        look(lerp((-5.5,-24,3.2),(2.0,-22,2.2),u)+V3(2*w,-7*w,3*w)+V3(shake(t,[(T,1.)],.3),0,shake(t,[(T,1.)],.3)),(.2+.5*w,0,z-.6),50,t,.003,roll=lerp(-.06,.04,u)-.06*w)
    return fr
def J_():                                               # and the pop is just the steam, escaping
    kitchen(1.,top=(.10,.42,.74),low=(.01,.09,.26));pc=Pop(seed=9);n=5;W_=[ball('ws%d'%i,(0,0,0),1.,glow('wsm%d'%i,(.75,.92,1.),1.6,.8,edge=-2.6),5) for i in range(n)];pf=[Puffs('jp%d'%i,24,7+i,smoke('jpm',(.80,.90,1.),.34,1.7,.5),1.7) for i in range(4)];T=[18.62,19.08,19.54,20.02]
    def fr(t):
        g=.55+.45*spring(18.5,t,.6,11);pul=sum(math.exp(-9*(t-x))*(t>x) for x in T);pc.set(min(g,1.),TR(0,0,.3*math.sin(2.4*t))@RZ(.8*(t-18.4))@RY(.2*math.sin(2*t))@Matrix.Scale(.64*(1+.07*pul),4),L=6.6)
        for i,o in enumerate(W_):
            b=t-(T[i] if i<4 else 20.45);q=1-math.exp(-2.4*max(b,0));o.matrix_world=Matrix.Scale(3.2+11*q,4);o.visible_shadow=False;show(0<b<.8,o);setalpha(MC['wsm%d'%i],.75*(1-S(0,.75,b)))
        for i,p in enumerate(pf):a=i*1.9+.6;p.set((2.5*math.cos(a),-1,2.5*math.sin(a)),t-T[i],(5*math.cos(a),-1.5,5*math.sin(a)),3.,1.3,2.)
        u=S(18.44,20.95,t);look(lerp((4,-21,4),(-3,-27,-1.5),u)+V3(shake(t,[(x,.6) for x in T],.2),0,0),(0,0,0),50,t,.004,roll=lerp(.07,-.06,u))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H1_,I=I_,J=J_),CUT,exposure=-.45)
