"""Reel: why a disc in the back hurts in the leg (sciatica). See kit.py for usage.
Spine shots: 1 unit = 1 cm, the back of the body looks at the camera (-y), +x is the patient's right. Body shots: 1 unit = 10 cm, the person faces -y."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from wet import *
from scipy.ndimage import gaussian_filter1d
_look=look
def look(*a,fstop=2.,**k): _look(*a,fstop=fstop*.075,**k)
CUT=[0,3.5,5.95,7.75,9.35,11.65,14.5,18.4,21.65,25.2,28.8,34.35,37.5]
NERVE=V3(.90,.66,.22);RED=V3(.80,.035,.02)
def night(top=(.035,.10,.17),low=(.004,.010,.022),k=.22,soft=.8): world(top=top,low=low,k=k,soft=soft)
def shake(t,f=60): return V3(math.sin(f*t),0,math.cos(.88*f*t))
def bez(P,n=120,sg=.05): 
    P=np.asarray(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,d[-1],n);Q=np.stack([np.interp(u,d,P[:,i]) for i in range(3)],1);return gaussian_filter1d(Q,n*sg,axis=0,mode='nearest')
# ---------- one lumbar vertebra ----------
BC=2.70;RX,RY=2.45,1.72
def rad(th,k=1.):
    """outline of a disc or a vertebral body around (0,BC): a kidney shape, hollow at the back"""
    c,s=np.abs(np.cos(th)),np.abs(np.sin(th));r=((c/RX)**2.4+(s/RY)**2.4)**(-1/2.4);d=np.angle(np.exp(1j*(th+math.pi/2)));return k*(r-.26*np.exp(-(d/.50)**2))
def vertf(Q):
    x,y,z=Q;ax=np.abs(x);A=(ax,y,z);th=np.arctan2(y-BC,x);r=np.hypot(x,y-BC);w=1-.10*np.cos(np.clip(z/1.4,-1,1)*math.pi/2)
    b=smax((r-rad(th)*w)*.85,np.abs(z)-1.40,.22);f=seg(A,(1.42,1.5,.55),(1.50,-.35,.50),.50,.48);f=smin(f,seg(A,(1.45,-.5,.35),(.25,-1.45,-.35),.46,.40),.25)
    q=seg((x,y,z),(0,-1.5,-.45),(0,-3.7,-1.0),.34,.40);q=np.minimum(q,seg((x,y,z),(0,-1.6,-.95),(0,-3.6,-1.45),.30,.36));f=smin(f,q,.35)
    f=smin(f,seg(A,(1.7,-.25,.45),(4.15,-.75,.75),.36,.27,1.),.30);f=smin(f,seg(A,(1.72,-.72,.4),(1.78,-.88,1.75),.44,.36),.22);f=smin(f,seg(A,(1.05,-1.35,-.5),(1.22,-1.50,-1.95),.40,.34),.22)
    return smin(b,f,.22)-.045*(n3(np.stack(np.broadcast_arrays(x,y,z),-1),1.5,4,2)-.47)*2
def bonecol(v):
    n=n3(v,1.1,7);m=n3(v,5.,9);C=mix(np.broadcast_to(V3(.70,.50,.30),v.shape),[.90,.76,.56],np.clip((n-.25)*2,0,1));C=mix(C,[.46,.16,.09],np.clip((m-.56)*4,0,1)*.45)
    r=np.hypot(v[:,0],v[:,1]-BC)/rad(np.arctan2(v[:,1]-BC,v[:,0]));e=sm(1.30,1.38,np.abs(v[:,2]))*sm(.96,.90,r)*(v[:,1]>.9);return mix(C,[.72,.70,.62],e*.8)
BONE=lambda:mat('bone',rough=.42,coat=.35,bump=.40,bscale=7,bdist=.04,attr=True,sss=.08)
def vert(name,h=.085): return sdf(name,vertf,(-4.7,-4.5,-2.7),(4.7,4.8,2.5),h,BONE(),bonecol)
def copy(o,name): c=link(bpy.data.objects.new(name,o.data));return c
def lamps(k=1.,z=0.): return [light((-7,-9,z+10),(0,.5,z),1500*k,2.0,(1,.95,.88)),light((9,-5,z+4),(0,.5,z),650*k,2.5,(1,.66,.46)),light((-3,9,z+7),(0,1,z),1100*k,3.,(.55,.78,1)),light((-8,-5,z-6),(0,0,z),220*k,3.5,(.55,.72,1))]
def muscleback(y=9.,z=None):
    X,Z=np.meshgrid(np.linspace(-26,26,200),np.linspace(-26,26,200),indexing='ij');h=fbm(X*.35+20,Z*.10+20,3);f=fbm(X*2.2+30,Z*.18+20,5);C=mix(np.broadcast_to(V3(.10,.016,.016),X.shape+(3,)),[.26,.045,.035],np.clip((f-.3)*2,0,1));H=1.5*h+.35*f
    P=np.stack([X,y-H,Z],-1) if z is None else np.stack([X,Z,z+H],-1);F=gridfaces(200,200);return mesh('mback',P,F if z is None else F[:,::-1],wet('mbackm',cscale=.45,fine=2.2,cap=0,bdist=.10,coat=.2,rough=.5,sss=0),C)
# ---------- the disc seen from above, with the nerves behind it ----------
class Disc:
    def __init__(s,upper=False):
        s.v=vert('vlow');s.v.location=(0,0,-1.93);s.u=None
        if upper:s.u=copy(s.v,'vup')
        muscleback(z=-7.5);nu,nt=150,560;s.th=np.linspace(0,TAU,nt+1);s.U,s.T=np.meshgrid(np.r_[np.linspace(.01,1,nu),np.full(26,1.)],s.th,indexing='ij');s.k=np.r_[np.zeros(nu),np.linspace(0,1,26)][:,None];s.F=gridfaces(nu+26,nt+1);s.nt=nt
        s.dm=wet('annm',cap=0,cscale=1.2,fine=8,sss=.30,scale=.10,bump=.28,bdist=.03,coat=.75,rough=.26,var=.10);s.jm=wet('jelm',cap=0,cscale=.9,fine=3.,sss=.60,scale=.30,bump=.16,bdist=.04,coat=1.,rough=.14,var=.05);s.nm=wet('nerm',cap=.5,cscale=2.4,fine=10,sss=.25,scale=.08,bump=.25,bdist=.02,coat=.7,capcol=(.55,.03,.02))
        r=np.random.default_rng(5);s.rl=[]
        for i in range(17): a=i*2.39996;q=.60*math.sqrt((i+.4)/17);x,y=q*math.cos(a)*1.25,q*math.sin(a)*.9-.05;z=np.linspace(-6,.95+r.uniform(-.1,.45),110);tp=sm(.6,1.6,z);s.rl.append(np.stack([x*(1+.35*tp)+.05*np.sin(z*1.7+i),y*(1+.3*tp)+.05*np.sin(z*1.3+2*i),z],1))
        s.gl=light((1.2,-.6,1.2),(1.2,.7,.1),0,.5,(1,.06,.03),'POINT')
    def push(s,P,c,R,kz=1.15,lim=-.80):
        """moves points out of the way of the jelly (ball at c), backwards more than sideways"""
        if R<.05:return P
        q=(P-c)/V3(1,1,kz);d=np.linalg.norm(q,axis=-1);k=np.clip(1-d/(R*1.6),0,1);P=P.copy();P[...,1]-=1.25*R*k**.8;P[...,0]+=.18*np.sign(q[...,0])*R*k;L=lim*np.sqrt(np.clip(1-(P[...,0]/1.12)**2,.05,1));P[...,1]=np.where(k>0,np.maximum(P[...,1],np.minimum(L,q[...,1]+c[1])),P[...,1]);return P
    def set(s,t,h=0.,tear=0.,cen=False,inf=0.,lift=None,open_=1.,flow=0.):
        """h: how much jelly is out, tear: how open the wall is, cen: big one in the middle, inf: nerve inflamed, lift: height of the upper bone"""
        E=V3(.15,1.30,.10) if cen else V3(1.18,1.18,.08);B=V3(.12,.60,.10) if cen else V3(1.22,.72,.10);R=h*(1.02 if cen else .62);c0=V3(0,BC-.02,0)
        th=s.T;r=rad(th,1.02)*(1+.02*np.sin(s.k*math.pi));bul=.10*tear*np.exp(-(np.angle(np.exp(1j*(th-math.atan2(E[1]-BC,E[0]))))/.35)**2);x=s.U*(r+bul)*np.cos(th);y=BC+s.U*(r+bul)*np.sin(th)
        u=s.U+.018*(fbm(np.cos(th)*2+9,np.sin(th)*2+9+s.U*3,3)-.47)*2;ring=.5+.5*np.cos(u*TAU*12.5);fi=fbm(th*70+20,u*12+9+3*(np.floor(u*12.5)%2),6,3);pit=sm(.66,.56,u);z=.46-.10*u**4-.75*pit+.045*ring*(1-pit)
        a,b=c0[:2]+(E[:2]-c0[:2])*.42,E[:2]+(E[:2]-c0[:2])*.12;d=b-a;q=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1);w=fbm(x*3+9,y*3+9,8)-.47;ds=np.hypot(x-a[0]-q*d[0],y-a[1]-q*d[1])+.10*w;ch=np.exp(-(ds/(.10+.17*tear))**2)*tear;z=z-.72*ch*(1-pit);z=np.where(s.k>0,(.36-.72*ch)*(1-s.k)-.48*s.k,z)
        C=mix(np.broadcast_to(V3(.50,.20,.15),x.shape+(3,)),[.90,.74,.62],ring*.75+.25*np.clip((fi-.3)*2,0,1));C=mix(C,[.62,.34,.26],np.clip((fi-.55)*3,0,1)*.4);C=mix(C,[.80,.42,.34],pit*.6);C=mix(C,[.42,.035,.03],np.clip(ch*1.3,0,1)*.80);mesh('disc',np.stack([x,y,z],-1),s.F,s.dm,C)
        wob=.015*math.sin(5*t)
        def f(Q):
            X,Y,Z=Q;sh=(E[:2]-c0[:2])*.16*tear;g=ell((X,Y,Z),(sh[0],c0[1]+sh[1],.02),(1.60*(1-.10*h),1.08*(1-.10*h),.41+wob-.04*h))
            if h>.01:g=smin(g,seg((X,Y,Z),(sh[0]+.5*(E[0]-sh[0]),c0[1]+.5*(E[1]-c0[1]),0),tuple(E),.26*min(1,h*2),.24*min(1,h*2.2)),.20);p=E+(B-E)*min(1,h*1.3);g=smin(g,ell((X,Y,Z),tuple(p),(R*(1.25 if cen else 1.),R*.92,R*1.0)),.18)
            return g-.05*(n3(np.stack([X,Y,Z],-1),2.1,3,2)-.47)*2
        v,fc=iso(f,(-1.7,-.8,-1.3),(2.2,3.9,1.4),.05);n=n3(v,1.6,5);jc=mix(np.broadcast_to(V3(.02,.30,.38),v.shape),[.18,.66,.70],np.clip((n-.25)*2,0,1));blob('jelly',v,fc,s.jm,jc)
        if s.u is not None:s.u.location=(0,0,1.93+(lift or 0));show(lift is not None and lift<14,s.u)
        # sac, its rootlets, and the two roots that leave it
        if not hasattr(s,'sz'):s.sz=np.linspace(-6,.72,90);s.sq=np.linspace(0,TAU,64,endpoint=False)
        Z,A=np.meshgrid(s.sz,s.sq,indexing='ij');lip=sm(.5,.72,Z);P=np.stack([1.06*np.cos(A)*(1+.05*lip),-.04+.76*np.sin(A),Z],-1);P=s.push(P,B+V3(0,-.02,0),R);sc=mix(np.broadcast_to(V3(.62,.52,.50),Z.shape+(3,)),[.86,.76,.70],np.clip((fbm(A*4+9,Z*.7+9,3)-.3)*2,0,1));sc=mix(sc,[.70,.10,.07],inf*(cen)*np.exp(-((Z-.1)/1.4)**2)*.75)
        i=np.arange(90*64).reshape(90,64);j=np.roll(i,-1,1);ff=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4);mesh('sac',P,ff,wet('sacm',cap=.5,cscale=1.6,fine=8,sss=.3,scale=.1,bump=.2,bdist=.02,coat=.7),sc)
        col=lambda z,k:mix(np.broadcast_to(NERVE,(len(z),3)),RED,np.clip(k*np.exp(-(np.clip(z-.3,0,None)/.5)**2),0,1));cr=float(cen)*inf
        L=[s.push(p,B,R*1.1,lim=-.62) for p in s.rl];tubes('rootl',L,[np.full(110,.085)*(1-.25*h*float(cen)*np.exp(-((p[:,2]-.1)/.9)**2)) for p in L],s.nm,10,[col(p[:,2],cr) for p in L])
        pr=[];s.root=None
        for sg in(1,-1):
            p=bez([(sg*.62,-.12,.40),(sg*.98,.02,.34),(sg*1.24,.18,0.),(sg*1.42,.28,-1.0),(sg*2.0,.55,-2.4),(sg*3.6,1.1,-3.6),(sg*6,1.4,-5.2)],150,.03);k=np.zeros(150)
            if sg>0 and not cen: g=np.exp(-((p[:,2]-.10)/.85)**2);g=g*sm(.0,.10,np.linspace(0,1,150));p=p+g[:,None]*V3(.10,-.98,.05)*R/.62*.72;k=inf*sm(.7,.1,p[:,2]);s.root=p
            elif cen:p=s.push(p,B,R*1.15);k=np.full(150,cr*.9)
            pr.append((p,np.interp(p[:,2],[-6,-1,.1,2.5],[.17,.23,.24,.20])*(1+.35*np.exp(-((p[:,2]+.8)/.5)**2)*k*.6)*(1-(.22*h if sg>0 and not cen else 0)*np.exp(-((p[:,2]-.1)/.45)**2)),k))
        tubes('roots',[a for a,_,_ in pr],[b for _,b,_ in pr],s.nm,20,[mix(np.broadcast_to(NERVE,(150,3)),RED,np.clip(k,0,1)*(.65+.35*math.sin(9*t))) for *_,k in pr])
        p=s.root if s.root is not None else pr[0][0];n=16;C_=[];S_=[]
        for i in range(n): u=((i/n)+flow)%1.;x=u*149;a=int(x);b_=min(a+1,149);c=p[a]*(1-x+a)+p[b_]*(x-a);C_.append(c+V3(0,-.20,.13));S_.append(.075*sm(0,.1,u)*sm(1,.9,u)*(inf>.05)*min(1,inf*2)*(not cen))
        if not hasattr(s,'sp'):s.sp=Swarm('sparks',n,glow('spm',(1.,.50,.12),4.,1.),sub=2);s.sp.o.visible_shadow=False
        s.sp.set(np.array(C_),np.maximum(np.array(S_),1e-5));s.gl.data.energy=float(26*inf*(.6+.4*math.sin(9*t))) if not cen else float(60*inf*(.6+.4*math.sin(9*t)));s.B,s.R=B,R
def B_():                                               # bones with soft discs between them
    night();lamps(1.5,1.);v0=vert('v0');V=[v0]+[copy(v0,'v%d'%i) for i in range(1,5)];H=3.86;muscleback(13.)
    def cd(v): r=np.hypot(v[:,0],v[:,1]-BC);w=n3(v,2.,3);return mix(np.broadcast_to(V3(.30,.55,.66),v.shape),[.62,.84,.90],np.clip((w-.25)*2,0,1))
    dm=wet('dskm',cap=0,cscale=1.,fine=5,sss=.45,scale=.2,bump=.25,bdist=.04,coat=.9,rough=.2,var=.08)
    d0=sdf('d0',lambda Q:smax((np.hypot(Q[0],Q[1]-BC)-rad(np.arctan2(Q[1]-BC,Q[0]),1.05)*(1-.05*(Q[2]/.5)**2))*.85,np.abs(Q[2])-.53,.20),(-3,.4,-.8),(3,5,.8),.06,dm,cd);D=[d0]+[copy(d0,'d%d'%i) for i in range(1,5)]
    z=np.linspace(-13,13,200);ps=[np.stack([sg*.30+0*z,-.02+0*z,z],1) for sg in(-1,1)];R=[]
    for i in range(-2,3):
        for sg in(-1,1): zz=i*H;R.append(bez([(sg*.5,0,zz+1.5),(sg*1.0,.2,zz+.2),(sg*1.55,.5,zz-1.75),(sg*2.35,.95,zz-2.6),(sg*(2.75-.18*i),1.0-.25*i,zz-5.5),(sg*(2.9-.18*i),1.1-.25*i,-24)],260,.012))
    tubes('cordy',ps,[np.full(200,.62)]*2,wet('nerB',cap=.4,cscale=1.4,fine=8,coat=.7),18,[(.86,.74,.58)]*2);tubes('rt',R,[np.full(260,.21)]*len(R),wet('nerB',),14,[NERVE]*len(R))
    def fr(t):
        g=S(4.85,5.5,t);k=.5+.5*math.sin(9*t)
        for i,(a,b) in enumerate(zip(V,D)):
            zz=(i-2)*H;cv=-.045*zz**2*.55;tl=math.radians(3.2)*(i-2);put(a,(0,cv,zz),(-tl,0,0));zz=(i-1.5)*H;tl=math.radians(3.2)*(i-1.5);s_=1+.10*spring(4.95+.09*i,t,.4,13)*(1);put(b,(0,-.045*zz**2*.55-(s_-1)*BC,zz),(-tl,0,0),(s_,s_,1.0))
        I=dm.node_tree.nodes['Principled BSDF'].inputs;I['Emission Color'].default_value=(.10,.60,.85,1);I['Emission Strength'].default_value=.55*g*(.6+.4*k)
        q=S(3.3,6.1,t);look(lerp((-15.5,-15.5,5.0),(-13.0,7.0,3.2),q)*lerp(1.12,.96,q)+V3(-2.5,0,0)*math.sin(q*math.pi),lerp((0,.4,.6),(0,1.9,.1),q),50,t,.004,roll=lerp(-.08,.05,q),focus=(-1.5,.5,0),fstop=5.)
    return fr
def C_():                                               # one disc opened: jelly in the middle
    night();lamps(1.05);d=Disc(True)
    def fr(t): q=S(5.9,7.8,t);d.set(t,lift=11*S(5.95,6.75,t)**1.3);look(lerp((-5.0,-13.5,7.5),(1.6,-4.6,12.2),q),lerp((0,.8,1.0),(0,1.75,0),q),50,t,.004,roll=lerp(-.08,.04,q),focus=(0,2.3,.3),fstop=5.)
    return fr
def F_():                                               # jelly squeezes out and presses on a nerve
    night(top=(.05,.09,.14));lamps(1.05);d=Disc();js=[13.15]
    def fr(t): h=S(11.85,13.35,t);h=h+.05*math.sin(11*(t-13.35))*math.exp(-4*(t-13.35))*(t>13.35);i=S(13.0,13.6,t);d.set(t,h,.55+.45*S(11.6,12.3,t),inf=i,flow=1.1*(t-13));q=S(11.5,14.6,t);look(lerp((-1.6,-5.6,11.2),(4.0,-5.0,7.6),q)+.05*math.exp(-6*max(t-13.15,0))*(t>13.15)*shake(t),lerp((.2,1.5,0),(.95,.85,0),q),50,t,.004,roll=lerp(.05,-.06,q),focus=(1.1,.4,.2),fstop=5.)
    return fr
def I_():                                               # healing: scavenger cells eat the jelly
    night(top=(.05,.14,.16),k=.28);lamps(1.15);d=Disc();r=np.random.default_rng(3);n=13;cm=wet('macm',cap=0,cscale=2.,fine=7,sss=.55,scale=.12,bump=.3,bdist=.03,coat=.8,var=.12);v,f=ico(4);bm=wet('jelbit',cap=0,sss=.4,coat=1.,rough=.15);sw=Swarm('bits',46,mat('bitm',(.80,.62,.56),.2,coat=.9,sss=.3),sub=2);bs=[(r.normal(size=3),r.uniform(0,1),r.uniform(.6,1.2)) for _ in range(46)]
    A=[(a,e) for a,e in zip(np.linspace(-2.9,.35,n),r.uniform(-.1,1.05,n))]
    def fr(t):
        h=1-.93*S(22.9,25.0,t);inf=1-S(23.4,25.0,t);d.set(t,h,.45+.55*h,inf=inf*.95,flow=.55*t);B,R=d.B,d.R
        for i,(a,e) in enumerate(A):
            on=S(21.35+.05*i,22.75+.05*i,t);go=S(24.4,25.3,t);dr=V3(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e));rr=lerp(3.2,max(R,.12)*.98+.13+.03*math.sin(6*t+i),on)+1.2*go;c=B+dr*rr;k=(.17+.03*math.sin(i*2.1))*(1+.25*S(22.8,24.6,t));w=v*(1+.42*(n3(v+V3(.5*t+i,0,.3*t),1.9,i,3)-.45))[:,None]*k;C=mix(np.broadcast_to(V3(.42,.40,.80),v.shape),[.78,.74,.98],np.clip((n3(v+i,2.6,7)-.3)*2,0,1));mesh('mac%d'%i,w,f,cm,C).location=tuple(c)
        Q=[];S_=[]
        for g,p0,k in bs: u=(p0+.55*t)%1.;g=g/np.linalg.norm(g);g=V3(g[0],-abs(g[1]),abs(g[2]));Q.append(B+g*(R+.45*u));S_.append(.045*k*math.sin(u*math.pi)*S(22.7,23.1,t)*(1-S(24.6,25.0,t))+1e-5)
        sw.set(np.array(Q),np.array(S_));q=S(21.6,25.3,t);look(lerp((4.0,-5.0,7.4),(-.8,-5.4,10.2),q),lerp((1.0,.8,0),(.5,1.3,0),q),50,t,.004,roll=lerp(-.05,.05,q),focus=(1.1,.4,.2),fstop=5.)
    return fr
def L_():                                               # emergency: a huge one crushes every nerve in the canal
    night(top=(.20,.02,.02),low=(.018,.003,.005));lamps(.95);d=Disc()
    def fr(t): h=lerp(.45,1.,S(34.3,35.6,t))+.03*math.sin(TAU*1.6*t)*S(35.5,36,t);d.set(t,h,1.,True,S(34.4,35.5,t));q=S(34.2,37.6,t);look(lerp((-2.4,-4.6,11.6),(1.8,-4.4,7.6),q)+.035*S(35.0,36.,t)*shake(t,40),lerp((0,1.3,0),(0,.45,.1),q),50,t,.004,roll=lerp(-.06,.07,q),focus=(0,.2,.6),fstop=5.)
    return fr
# ---------- side view, cut through the middle: front of the body on the left ----------
def E_():
    night(top=(.09,.03,.03));light((-8,-13,9),(0,0,0),1900,2.0,(1,.95,.88));light((10,-5,3),(1,0,0),800,2.5,(1,.62,.42));light((-7,-7,-10),(0,0,0),420,3.5,(.55,.74,1))
    nx,nz=560,900;X,Z=np.meshgrid(np.linspace(-7.6,7.6,nx),np.linspace(-11.5,11.5,nz),indexing='ij');F=gridfaces(nx,nz);m=wet('cutm',cap=.10,cscale=1.,fine=7,sss=.30,scale=.12,bump=.30,bdist=.04,coat=.7,rough=.26);hd,bw,bh=.98,2.75,2.15;per=2*(hd+bh);gl=light((3.4,-1.6,0),(3.4,0,0),0,.5,(1,.08,.03),'POINT')
    def fr(t):
        a=.30*S(9.35,10.55,t);te=S(10.45,10.85,t);o=S(10.7,11.6,t);jt=math.exp(-7*max(t-10.74,0))*(t>10.74);an=np.sign(Z)*a/2*sm(0,hd*1.1,np.abs(Z))*sm(12,4,np.abs(Z));px=.7;c,s_=np.cos(-an),np.sin(-an);lx=(X-px)*c-Z*s_+px;lz=(X-px)*s_+Z*c
        zc=(lz+per/2)%per-per/2;main=np.abs(lz)<per/2;w=fbm(lx*1.1+20,lz*1.1+20,3)-.47;fib=fbm(lx*5+40,lz*.35+20,5,4);wf,_=worley(lx*2.7+30,lz*2.7+30,6)
        waist=.28*np.cos(np.clip((np.abs(zc)-hd-bh/1.)/bh,-1,1)*0+np.clip((per/2-np.abs(zc))/bh,0,1)*math.pi/2);db=np.maximum(np.abs(lx)-(bw-waist),(hd-np.abs(zc)));inb=sm(.04,-.04,db);shell=np.exp(-(db/.13)**2)
        trab=np.clip(1-wf*1.55,0,1)**1.0;C=mix(np.broadcast_to(V3(.36,.045,.03),X.shape+(3,)),[.84,.60,.38],1-trab*.95);C=mix(C,[.93,.80,.60],np.clip(shell*1.2,0,1));Y=.16*trab-.10*shell
        ed=np.clip((hd-np.abs(zc))/hd,0,1);xs=lx-main*.16*S(9.4,10.6,t)*(1-ed**2)*0;bu=.18*np.sqrt(np.clip(1-(zc/hd)**2,0,1));dd=np.maximum(np.abs(lx)-bw-bu*(1+main*a*(lx<0)*1.5),np.abs(zc)-hd);ind=sm(.04,-.04,dd)
        bow=lx+np.sign(lx)*.55*(1-(zc/hd)**2)*-1;lam=.5+.5*np.cos(bow*TAU*2.6);A_=mix(np.broadcast_to(V3(.62,.34,.26),X.shape+(3,)),[.95,.83,.73],lam*.8+.2*np.clip((fib-.3)*2,0,1));C=mix(C,A_,ind);Y=Y*(1-ind)+ind*(-.16-.05*lam-.22*np.sqrt(np.clip(1-(zc/hd)**2,0,1)))
        # jelly: a drop that is pushed back, then out through the tear
        nxp=main*(.05+.75*S(9.4,10.7,t));e1=np.sqrt(((lx-nxp)/(1.35-.12*o*main))**2+((zc+.05*w)/(.70-.08*o*main))**2);tw=.05+.22*te*(1+.3*jt);seg_=sm(1.4,1.9,lx)*sm(3.35,3.1,lx);e2=np.where(main,np.abs(lz-.10*np.sin(lx*3)+.10*w)/np.maximum(tw*o**.5,1e-3),9.);e2=np.where((lx>1.2)&(lx<2.9+.5*o),e2,9.);rb=.72*o+1e-3;e3=np.where(main,np.sqrt(((lx-2.95-.42*o)/(rb*.95))**2+(lz/(rb*1.25))**2),9.);e=np.minimum(np.minimum(e1,e2),e3)
        crk=np.where(main,te*np.exp(-((lz-.10*np.sin(lx*3)+.10*w)/(.10+.16*te))**2)*sm(1.1,1.6,lx)*sm(3.15,2.95,lx),0);C=mix(C,[.48,.02,.02],np.clip(crk*1.3,0,1)*.9);Y=Y+.35*crk
        ink=sm(1.04,.96,e);J=mix(np.broadcast_to(V3(.02,.30,.38),X.shape+(3,)),[.18,.66,.70],np.clip((fbm(lx*1.3+9,lz*1.3+9,12)-.25)*2,0,1));J=J
        # behind the bones: the canal with nerves, then the arches
        bk=main*(1.02*o)*np.exp(-(lz/1.05)**2);x0=bw+.22+.10*np.cos(zc/per*TAU)+bk;wid=1.95-.0*bk;q=(lx-x0)/np.maximum(4.95-x0,.2);can=sm(-.02,.02,q)*sm(1.02,.98,q);strand=.5+.5*np.cos((q*5.+.10*np.sin(lz*.9))*TAU);N=mix(np.broadcast_to(V3(.38,.20,.13),X.shape+(3,)),NERVE*1.05,sm(.15,.75,strand));ir=main*S(11.1,11.6,t)*np.exp(-((lz)/1.7)**2);N=mix(N,RED,ir*sm(.15,.75,strand)*.9)
        rest=1-np.clip(inb+ind,0,1);fat=mix(np.broadcast_to(V3(.70,.34,.08),X.shape+(3,)),[.95,.68,.26],np.sqrt(np.clip(1-worley(lx*1.5+9,lz*1.5+9,9)[0]**2,0,1)));mus=mix(np.broadcast_to(V3(.30,.022,.02),X.shape+(3,)),[.66,.12,.09],np.clip((fib-.25)*2,0,1));B_=np.where((lx<0)[...,None],mix(fat,mus,sm(-3.9,-4.2,lx+.3*w)),fat);Yb=np.where(lx<0,.10-.12*fib,.05)
        zs=(lz+per/2+.9+.16*(lx-5))%per-per/2;sp=np.maximum(np.abs(zs)-1.45,5.02+.05*w-lx);sb=sm(.04,-.04,sp);B_=mix(B_,mix(np.broadcast_to(V3(.40,.055,.035),X.shape+(3,)),[.84,.60,.38],1-trab*.9),sb);B_=mix(B_,[.93,.80,.60],np.exp(-(sp/.12)**2));Yb=np.where(sb>.5,.14*trab,Yb)
        lg=np.exp(-((lx-x0+.05)/.07)**2)*(lx>0)+np.exp(-((np.abs(lx)-bw-.16-bu*(np.abs(zc)<hd)*(1+main*a*1.5))/.09)**2)*(lx<0);C=mix(C,B_,rest);Y=Y*(1-rest)+Yb*rest;C=mix(C,N,can*(lx>0));Y=np.where((can>.5)&(lx>0),.20-.26*np.sqrt(np.clip(strand,0,1)),Y);C=mix(C,[.95,.90,.82],np.clip(lg,0,1)*(1-ink));Y=Y-.10*lg
        C=mix(C,J,ink);Y=np.where(ink>.5,-.20-.42*np.sqrt(np.clip(1-np.minimum(e,1)**2,0,1)),Y);mesh('cut',np.stack([X,Y,Z],-1),F,m,C);gl.data.energy=float(35*S(11.1,11.6,t))
        for i,sg in enumerate((1,-1)): r=S(9.45,10.5,t)*(1-S(10.9,11.2,t));ar=arrow('ar%d'%i,(-3.05+.12*math.sin(9*t),-1.2,sg*(3.7-1.5*S(9.4,10.4,t)+.08*math.sin(9*t))),(.12,-sg),1.75,.17,(1.,.62,.08));show(r>.05,ar)
        q=S(9.3,10.6,t);d=S(10.4,11.7,t);look(lerp(lerp((-4.6,-17.5,2.6),(-1.0,-16.6,.6),q),(4.6,-12.2,1.6),d)+.12*jt*shake(t),lerp(lerp((.4,0,0),(.6,0,0),q),(2.0,0,0),d),50,t,.004,roll=lerp(-.05,.05,S(9.3,11.7,t)),focus=(1.4,-.3,0),fstop=5.)
    return fr
# ---------- the body ----------
from human import Human
X_=(1,0,0);RP=[(-.10,.30,1.30),(-.34,.42,.98),(-.62,.52,.62),(-.86,.40,.18),(-1.03,.10,-.5),(-1.22,-.04,-1.8),(-1.42,-.02,-3.0),(-1.52,.12,-3.5),(-1.62,.14,-4.3),(-1.72,.08,-5.5),(-1.82,.02,-6.8),(-1.80,.10,-7.5),(-1.85,-.30,-7.98),(-1.92,-1.1,-8.08)]
PE=[(-1.38,-.03,-2.9),(-1.62,.02,-3.4),(-1.84,-.12,-3.9),(-1.88,-.28,-5.0),(-1.86,-.36,-6.4),(-1.80,-.62,-7.4),(-1.78,-1.3,-7.85)]
def skinpts(h,P,side):
    """moves points inside the body along with the bones around them"""
    B=['root','spine05','spine04','spine03','spine02','spine01']+(['upperleg01.','upperleg02.','lowerleg01.','lowerleg02.','foot.'] if side else []);B=[b+side if b[-1]=='.' else b for b in B];W=[]
    for b in B: a=h.head[b];d=h.tail[b]-a;k=np.clip((P-a)@d/(d@d),0,1);W.append(np.exp(-np.maximum(np.linalg.norm(P-a-k[:,None]*d,axis=1)-.15,0)/.13))
    W=np.array(W);W/=W.sum(0);return B,W
def movepts(h,P,BW): B,W=BW;Q=np.c_[P,np.ones(len(P))];return sum(w[:,None]*(Q@np.array(h.M[b])[:3].T) for b,w in zip(B,W))
class Holo:
    """see-through person with the lower spine and both sciatic nerves"""
    def __init__(s,col=(.20,.52,1.),a=.62,bone=(.62,.80,1.)):
        light((-8,10,9),(0,0,1),900,2.5);light((9,6,2),(0,0,0),420,3,(1,.80,.7));light((0,-9,8),(0,0,2),1300,6,(.5,.75,1));h=s.h=Human('male','hb');s.o,s.mv=h.build('hb',[f for f,g in zip(h.F,h.G) if g=='body'],glow('hbm',col,.95,a,edge=-1.9),None,2);s.o.visible_shadow=False
        bm=mat('hbone',bone,.4,coat=.3,emit=(.30,.55,.9),es=.16);v=sdf('hv',vertf,(-4.7,-4.5,-2.7),(4.7,4.8,2.5),.16,bm);v.hide_render=True;s.V=[]
        lv=[(1.42,.30,1.),(1.80,.32,1.),(2.17,.32,.97),(2.52,.32,.94),(2.86,.32,.90)]+[(3.18+.29*i,.34+.10*math.sin(i*.35),.84-.030*i) for i in range(12)]+[(6.72+.21*i,.12-.04*i,.50) for i in range(6)]
        for i,(z,y,k) in enumerate(lv): s.V.append((copy(v,'hv%d'%i),V3(0,y,z),k*.092,min(1.,(lv[i+1][0]-z if i+1<len(lv) else .21)/(3.95*k*.092))))
        sac=sdf('hsac',lambda Q:smin(ell(Q,(0,.42,.86),(.44,.20,.52)),ell(Q,(0,.42,.42),(.20,.12,.35)),.12),(-.7,0,-.1),(.7,.9,1.6),.035,bm);s.sac=sac;s.b0=h.V[np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='body'])),2].min()
        s.N={}
        for sd,sg in(('R',1),('L',-1)):
            P=[bez(np.array(RP)*[sg,1,1],240,.012),bez(np.array(PE)*[sg,1,1],150,.02)]+[bez(np.array([(-.10,.28,z),(-.26,.40,(z+.98)/2+.05),(-.44,.47,.86),(-.62,.52,.62)])*[sg,1,1],60,.05) for z in(1.68,1.05,.80)];s.N[sd]=[(p,skinpts(h,p,sd)) for p in P]
        s.nm=glow('hnerve',(1,1,1),1.5,1.,attr=True)
    def set(s,P=None,shift=(0,0,0),nerve=None,rn=1.):
        """nerve(side, u, z): colour of the nerve at every point (u 0..1 from the back to the foot)"""
        h=s.h;v=h.pose(P or {});sh=np.asarray(shift,float);s.mv(v+sh);s.sh=sh
        for o,c,k,kz in s.V: b=min(['spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03'],key=lambda b:abs((h.head[b][2]+h.tail[b][2])/2-c[2]));o.matrix_world=Matrix.Translation(tuple(sh))@h.M[b]@Matrix.Translation(tuple(c))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Diagonal((k,k,k*kz,1))
        s.sac.matrix_world=Matrix.Translation(tuple(sh))@h.M['root'];pp,rr,cc=[],[],[];s.path={}
        for sd in'RL':
            for i,(p,w) in enumerate(s.N[sd]):
                q=movepts(h,p,w)+sh;u=(1.30-p[:,2])/9.4 if i<2 else np.zeros(len(p));u=np.clip(u,0,1);pp.append(q);rr.append(np.interp(u,[0,.08,.45,1],[.060,.085,.060,.028])*(1. if i==0 else .7 if i==1 else .55)*rn);cc.append(nerve(sd,u,p[:,2]))
                if i==0:s.path[sd]=q
        tubes('hner',pp,rr,s.nm,10,cc).visible_shadow=False
def pulse(u,ph,w=.05): d=np.abs((u-ph+.5)%1.-.5);return np.exp(-(d/w)**2)
CALM=V3(.10,.34,.62);HOT=V3(1.,.16,.03)
def aimarm(h,P,sd,d1,d2):
    from people import arc
    u,l=['%s.%s'%(b,sd) for b in('upperarm01','lowerarm01')];m=arc(h.head[l]-h.head[u],np.asarray(d1,float));R=np.array(Matrix.Rotation(math.radians(m[1]),3,Vector(m[0])));P[u]=m;P[l]=arc(h.head['wrist.'+sd]-h.head[l],R.T@np.asarray(d2,float))
def walkpose(h,t,k=1.,f=1.05):
    a=math.sin(TAU*f*t);b=math.sin(TAU*f*t+math.pi);kn=lambda p:max(0,math.sin(TAU*f*t+p+.95))**1.3;P={}
    for sd,s_,p in(('R',a,0.),('L',b,math.pi)): P['upperleg01.'+sd]=(X_,-24*k*s_-4);P['lowerleg01.'+sd]=(X_,46*k*kn(p)+5);P['foot.'+sd]=(X_,-9*k*kn(p)+6*k*s_)
    for sd,s_,g in(('R',b,-1),('L',a,1)): an=.42*k*s_;aimarm(h,P,sd,(.20*g,-math.sin(an)+.05,-math.cos(an)),(.10*g,-math.sin(an+.32),-math.cos(an+.32)))
    P['spine03']=((0,0,1),4*k*a);return P
def grounded(H,P):
    v=H.h.pose(P);return V3(0,0,H.b0-v[H.fi,2].min())
def D_():                                               # bend and lift something heavy
    night(top=(.05,.14,.30),low=(.004,.012,.035),k=.4);H=Holo(a=.80);H.fi=np.unique(np.concatenate([np.asarray(f) for f,g in zip(H.h.F,H.h.G) if g=='body']));bx=rbox('box',(4.4,3.0,2.9),.12,mat('card',(.50,.27,.10),.7,bump=.2,bscale=5,bdist=.03));tp=rbox('tape',(.55,3.03,2.93),.12,mat('tape',(.80,.62,.36),.35,coat=.4));gl=ball('hot',(0,0,0),1.,glow('hotm',(1.,.12,.02),2.2,.95,edge=5.),4);gl.visible_shadow=False;fl=mesh('floor',[(-40,-40,H.b0),(40,-40,H.b0),(40,40,H.b0),(-40,40,H.b0)],[(0,1,2,3)],mat('flm',(.02,.05,.10),.35,coat=.5))
    def fr(t):
        k=1-.55*S(8.45,9.3,t)+.02*math.sin(30*t)*S(8.4,8.6,t);P={'root':(X_,34*k)}
        for b in('spine05','spine04','spine03'):P[b]=(X_,13*k)
        for b in('spine02','spine01'):P[b]=(X_,7*k)
        P['neck01']=(X_,-14*k);tot=34*k+53*k
        for sd,g in(('R',1),('L',-1)): P['upperleg01.'+sd]=(X_,-34*k-30*k);P['lowerleg01.'+sd]=(X_,44*k);P['foot.'+sd]=(X_,-14*k);P['upperarm01.'+sd]=[((0,1,0),-27*g),(X_,-tot-10)];P['lowerarm01.'+sd]=(X_,12)
        v=H.h.pose(P);ft=np.array(H.h.M['foot.R'])@np.r_[H.h.head['foot.R'],1];sh=V3(0,H.h.head['foot.R'][1]-ft[1],H.h.head['foot.R'][2]-ft[2]);str_=S(8.4,8.7,t);H.set(P,sh,lambda sd,u,z:mix(np.broadcast_to(CALM,(len(u),3)),HOT,.0*u))
        w=[(np.array(H.h.M['wrist.'+q])@np.r_[H.h.tail['wrist.'+q],1])[:3]+sh for q in'RL'];c=(w[0]+w[1])/2+V3(0,-.35,-.55);c[2]=max(c[2],H.b0+1.46)
        for o in(bx,tp):o.location=tuple(c)
        p=(np.array(H.h.M['spine05'])@np.r_[0,.32,1.55,1])[:3]+sh;pu=.5+.5*math.sin(14*t);put(gl,tuple(p),(0,0,0),(.55+.35*pu*str_)+.45*str_);q=S(7.7,9.4,t);look(lerp((-26.,3.5,1.5),(-19.5,7.5,2.2),q)+.05*str_*shake(t,45),lerp((0,-2.2,-3.2),(0,-2.1,-1.6),q),50,t,.004,roll=lerp(-.04,.05,q))
    return fr
def G_():                                               # the nerve from the back to the foot
    night(top=(.03,.09,.20),low=(.003,.007,.022),k=.4);H=Holo(a=.55);hd=ball('hd',(0,0,0),1.,glow('hdm',(1.,.55,.14),3.5,1.,edge=5.),4);hd.visible_shadow=False
    def fr(t):
        s=S(14.75,17.95,t)*.62+.38*np.clip((t-14.75)/3.2,0,1);lit=lambda sd,u,z:mix(np.broadcast_to(CALM,(len(u),3)),V3(1.,.55,.10)*(1.+.5*pulse(u,s,.05)[:,None]),sm(s+.012,s-.012,u)*(sd=='R')*(t>14.7));H.set(None,(0,0,0),lit);p=H.path['R'];i=np.clip(s,0,1)*239;a=int(i);b=min(a+1,239);c=p[a]*(1-i+a)+p[b]*(i-a);put(hd,tuple(c),(0,0,0),(.34+.03*math.sin(20*t))*(1-S(18.1,18.4,t)*.3)*S(14.6,14.9,t)+1e-4);q=S(14.5,18.3,t)
        z=c[2];k=S(14.5,15.1,t);look(lerp((-1.2,10.5,2.6),V3(c[0]-lerp(2.2,5.8,q),lerp(7.0,4.6,q),z+lerp(1.9,1.3,q)),k),lerp((-.2,.2,1.1),V3(c[0]*.8,0,z+lerp(-.3,.75,q)),k),50,t,.004,roll=lerp(.05,-.05,q))
    return fr
def painshell(H_,col=(1.,.03,.012),off=.035,es=1.15,wd=.30):
    """a second skin over the back of the right leg that glows where it hurts"""
    h=H_;f=[f for f,g in zip(h.F,h.G) if g=='body' and h.V[f][:,0].max()<-.03 and h.V[f][:,2].max()<1.6];from people import vnormals
    n=vnormals(h.V,[q for q,g in zip(h.F,h.G) if g=='body']);o,mv=h.build('pain',f,glow('painm',col,es,1.,attr=True),np.ones((len(h.V),3)),2);o.visible_shadow=False;L=bez(RP[2:11],300,.02);d=np.linalg.norm((h.V[:,None]-L[None])*[1,.0,1],axis=2);j=d.argmin(1);d=d.min(1);u=(1.30-L[j,2])/9.4;bk=sm(-.25,.35,n[:,1]);w=np.exp(-(d/wd)**2)*bk;ids=np.unique(np.concatenate([np.asarray(q) for q in f]));a=o.data.color_attributes['Col']
    def setp(v,k): mv(v+n*off);c=np.ones((len(ids),4),np.float32);c[:,:3]=mix(np.broadcast_to(V3(*col),(len(ids),3)),[1.,.36,.08],np.clip(k(u)-.75,0,1)[ids]);c[:,3]=np.clip(w*k(u),0,.92)[ids];a.data.foreach_set('color',c.ravel());o.data.update()
    return setp
def saddle(h):
    """cold blue skin over the seat: the part that goes numb"""
    from people import vnormals
    F_all=[f for f,g in zip(h.F,h.G) if g=='body'];n=vnormals(h.V,F_all);f=[q for q in F_all if h.V[q][:,2].max()<1.9 and h.V[q][:,2].min()>-1.9];o,mv=h.build('numb',f,glow('numbm',(.22,.50,1.),1.5,1.,attr=True),np.ones((len(h.V),3)),2);o.visible_shadow=False;x,y,z=h.V.T;w=np.exp(-((x/.95)**2+((z+.02)/.66)**2)**1.4)*sm(-.35,.30,y);ids=np.unique(np.concatenate([np.asarray(q) for q in f]));a=o.data.color_attributes['Col']
    def setp(v,k): mv(v+n*.015);c=np.ones((len(ids),4),np.float32);c[:,:3]=(.20,.48,1.);c[:,3]=(w*k*.9)[ids];a.data.foreach_set('color',c.ravel());o.data.update()
    return setp
def A_():                                               # hook: pain in the leg, camera climbs to the back
    from people import skincol,cloth
    world(top=(.10,.30,.42),low=(.012,.045,.075),k=.45,soft=.85);light((-7,7,7),(0,0,-1),760,1.8,(1,.94,.86));light((7,4,1),(0,0,-2),420,2.5,(1,.70,.50));light((4,-8,5),(0,0,0),900,4,(.55,.78,1));light((-5,6,-7),(-1,0,-5),240,2.5,(.8,.9,1));h=Human('male','pt');body=[f for f,g in zip(h.F,h.G) if g=='body'];C=skincol(h,V3(.50,.245,.15),False);o,mv=h.build('skin',body,mat('skA',rough=.48,coat=.14,sss=.15,bump=.20,bscale=24,bdist=.010,attr=True),C,3);mv(h.pose({'upperarm01.R':((0,1,0),-16),'upperarm01.L':((0,1,0),16)}))
    from people import vnormals
    T=[f for f,g in zip(h.F,h.G) if g=='helper-tights' and np.abs(h.V[f][:,0]).max()<2.6 and h.V[f][:,2].max()<1.6 and h.V[f][:,2].min()>-2.6];nn=vnormals(h.V,[f for f,g in zip(h.F,h.G) if g=='helper-tights']);top,bot=1.02,-1.55;so,sv=h.build('shorts',T,cloth('shc',(.03,.06,.13),(('plane',(0,0,top),(0,0,1)),('plane',(0,0,bot),(0,0,-1))),.8,.35,60),None,3);sv(h.V+nn*.065)
    bo,bv=h.build('band',T,cloth('shb',(.62,.66,.70),(('plane',(0,0,top),(0,0,1)),('plane',(0,0,top-.17),(0,0,-1))),.7,.5,90),None,3);bv(h.V+nn*.085);ps=painshell(h);bk=[glow('bkm%d'%i,(1.,.06,.015),1.7,.95,edge=3.6) for i in range(1)];bb=ball('bb',(0,0,0),1.,bk[0],4);bb.visible_shadow=False;rg=[ball('rg%d'%i,(0,0,0),1.,glow('rgm%d'%i,(1.,.35,.15),1.6,.6,edge=-3.),4) for i in range(2)]
    for q in rg:q.visible_shadow=False
    c=V3(-.10,.86,1.62)
    def fr(t):
        g=1-.72*S(1.7,2.6,t);ps(h.V,lambda u:g*(.55+.18*math.sin(TAU*1.7*t)+.9*pulse(u,.95*t+.25,.075)));on=S(2.25,2.75,t);pu=.5+.5*math.sin(TAU*1.7*t);put(bb,tuple(c),(0,0,0),(.66+.14*pu)*on+1e-4)
        for i,q in enumerate(rg): x=((t-2.4)*.9+i/2)%1.;put(q,tuple(c),(0,0,0),((.4+.9*x)*(t>2.4))+1e-4);setalpha(q.data.materials[0],.5*(1-x)**1.4*on)
        k=S(1.35,2.75,t);s=S(-.2,1.5,t);look(lerp(lerp((-4.6,6.4,-5.4),(-3.6,7.2,-4.2),s),(1.6,7.6,2.7),k),lerp(lerp((-1.35,0,-4.1),(-1.3,0,-3.5),s),(-.12,.3,1.55),k),50,t,.005,roll=lerp(-.09,.05,k))
    return fr
def H_():                                               # so the leg hurts
    night(top=(.13,.04,.06),low=(.012,.004,.012),k=.4);H=Holo(a=.62,col=(.24,.42,.95));ps=painshell(H.h,off=.01,es=1.5,wd=.50);hs=ball('src',(-.10,.36,1.36),1.,glow('srcm',(1.,.45,.10),3.,1.,edge=5.),4);hs.visible_shadow=False
    def fr(t):
        ph=.85*t;f=lambda sd,u,z:mix(np.broadcast_to(CALM,(len(u),3)),HOT*(1+1.6*pulse(u,ph,.05)[:,None]),np.full(len(u),1. if sd=='R' else 0));P={};H.set(P,(0,0,0),f,1.1);ps(H.h.V,lambda u:.38+.10*math.sin(TAU*1.7*t)+.85*pulse(u,ph,.08));put(hs,(-.10,.36,1.36),(0,0,0),.42+.09*math.sin(TAU*1.7*t));q=S(18.3,21.7,t);look(lerp((-6.2,9.0,-3.4),(3.4,17.5,.2),q),lerp((-1.1,0,-3.3),(-.35,0,-2.6),q),50,t,.004,roll=lerp(-.07,.04,q))
    return fr
def J_():                                               # better within weeks: walking again
    world(top=(.05,.32,.34),low=(.005,.035,.05),k=.5,soft=.85);H=Holo(a=.98,col=(.30,.95,1.),bone=(.7,.95,.95));H.fi=np.unique(np.concatenate([np.asarray(f) for f,g in zip(H.h.F,H.h.G) if g=='body']));r=np.random.default_rng(2);ln=[rbox('ln%d'%i,(9,.10,.03),.0,glow('lnm',(.15,.8,.85),.8,.45)) for i in range(16)]
    for o in ln:o.visible_shadow=False
    mesh('floor',[(-60,-60,H.b0-.05),(60,-60,H.b0-.05),(60,60,H.b0-.05),(-60,60,H.b0-.05)],[(0,1,2,3)],mat('flj',(.002,.030,.038),.75))
    def fr(t):
        P=walkpose(H.h,t);sh=grounded(H,P);cg=S(25.2,26.6,t);f=lambda sd,u,z:mix(np.broadcast_to(HOT if sd=='R' else V3(.20,.9,.75),(len(u),3)),V3(.20,.9,.75)*(1+.6*pulse(u,-.8*t,.05)[:,None]),np.full(len(u),cg));H.set(P,sh,f)
        for i,o in enumerate(ln): o.location=(0,((i*2.6+5.4*t)%41.6)-16,H.b0-.03)
        q=S(25.1,28.9,t);look(lerp((-13.5,15.5,1.8),(-17.0,-15.5,2.4),q)+V3(-8,0,0)*math.sin(q*math.pi),(0,-.2,-.3+0*q),50,t,.004,roll=lerp(.05,-.04,q))
    return fr
def K_():                                               # numb between the legs, bladder: go to the ER
    night(top=(.17,.02,.02),low=(.018,.003,.005),k=.4);H=Holo(a=.66,col=(1.,.24,.18),bone=(1.,.72,.62));numb=saddle(H.h);bl=sdf('blad',lambda Q:smin(ell(Q,(0,-.42,.66),(.40,.34,.34)),seg(Q,(0,-.40,.45),(0,-.38,.10),.10,.05),.12),(-.6,-1.,-.1),(.6,.1,1.2),.03,mat('bladm',(1.,.62,.10),.25,coat=.8,emit=(1.,.50,.05),es=.0));rg=[ball('rg%d'%i,(0,0,0),1.,glow('rgk%d'%i,(1.,.10,.05),1.4,.5,edge=-3.),4) for i in range(3)]
    for o in rg+[bl]:o.visible_shadow=False
    c=V3(0,.34,1.42)
    def fr(t):
        nb=S(29.35,29.9,t)*(1-.55*S(30.9,31.4,t));bt=((t-28.8)*1.6)%1.;pu=math.exp(-5*bt);P={};[aimarm(H.h,P,q,(.62*g,.05,-.78),(.55*g,-.1,-.83)) for q,g in(('R',-1),('L',1))];H.set(P,(0,0,0),lambda sd,u,z:np.broadcast_to(HOT*(1+.8*pu),(len(u),3))*1.)
        numb(H.h.V,nb*(.85+.15*math.sin(7*t)))
        b=S(30.75,31.4,t);tint(bl.data.materials[0],es=1.2*b*(.6+.4*math.sin(8*t)));kb=S(30.65,31.1,t);put(bl,V3(0,-.4,.6)*(1-kb),(0,0,0),kb+1e-4)
        for i,o in enumerate(rg): x=((t-28.8)*.8+i/3)%1.;on=S(32.5,33.0,t);put(o,tuple(c),(0,0,0),.3+1.6*x);setalpha(o.data.materials[0],.6*on*(1-x)**1.5)
        q=S(28.7,30.6,t);d=S(30.5,31.6,t);e=S(32.5,34.4,t);look(lerp(lerp(lerp((-5.5,10.5,1.6),(-2.6,7.6,-.9),q),(-5.6,-6.4,1.7),d)+V3(-4.2,0,0)*math.sin(d*math.pi),(-9.5,-12.5,3.0),e)+.05*pu*e*shake(t),lerp(lerp((0,0,.5),(0,.1,.3),q),lerp((0,0,.65),(0,0,1.2),e),d),50,t,.004,roll=lerp(.05,-.05,S(28.8,34.3,t)))
    return fr
if __name__=='__main__':run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_),CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4)
