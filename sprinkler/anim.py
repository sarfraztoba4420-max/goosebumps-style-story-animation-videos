"""Reel: the tiny glass tube in a fire sprinkler. 1 unit = 1 cm; the ceiling is z=0, the floor z=-250; the sprinkler hangs at the origin. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
from functools import partial
Rail=partial(Rail,keep=.4)                                                      # shorter swings in and out, so that no frame shows only the background
T=24.33;CUT=[0,2.86,5.56,8.40,14.10,16.76,18.44,20.62,21.72,T];HIT=13.10
HE=dict(sex='male',hair='short',haircol=(.02,.015,.012),shirt=(.90,.88,.82),pants=(.10,.11,.15),shoes=(.05,.03,.02),tone=(.36,.19,.11),eye=(.05,.025,.01),sleeve='long',fineeye=True)
WAT=lambda:mat('wat',(.03,.36,.85),.08,coat=1.,emit=(.05,.42,1.),es=.30);LITE=lambda:mat('watl',(.55,.85,1.),.1,coat=1.,emit=(.45,.80,1.),es=.55);BR=lambda:mat('brs',(.88,.60,.22),.22,metal=.9,coat=.4)
class Head:
    """one sprinkler with a glass bulb. set(sw: how far the liquid has swollen 0..1, open: seconds since the glass burst or None)"""
    def __init__(s,n='h',fine=True):
        s.n=n;k=64 if fine else 20;b=BR();P=[lathe(n+'esc',[(1.3,.05),(3.3,.02),(3.5,-.12),(3.2,-.30),(1.5,-.62),(1.3,-.62)],mat('chr',(.85,.87,.90),.16,metal=.9,coat=.5),k),lathe(n+'nut',[(.62,.4),(1.25,.4),(1.25,-.75),(1.05,-1.05),(.62,-1.05),(.62,.4)],b,6 if fine else 6)]
        for q in(-1,1):P.append(tubes(n+'arm%d'%q,[path((q*1.0,-.75),(q*1.55,-1.7),(q*1.5,-3.2),(q*.35,-4.35),n=40,k=2)],[np.interp(np.linspace(0,1,40),[0,.5,1],[.27,.21,.26])],b,14 if fine else 8))
        P.append(lathe(n+'bos',[(0,-3.95),(.28,-3.95),(.42,-4.15),(.5,-4.7),(.3,-4.95),(0,-4.95)],b,k//2));g=[]
        for i in range(12):a=TAU*i/12;w=TAU/12;g+=[(r*math.cos(a+f*w),r*math.sin(a+f*w)) for r,f in((1.0,-.06),(1.95,-.03),(2.0,.2),(2.0,.62),(1.95,.85),(1.0,.88))]
        d=extrude(n+'def',[np.array(g)],.10,b,.02);d.location=(0,0,-5.0);P.append(d);s.cap=lathe(n+'cap',[(0,-.75),(.60,-.75),(.60,-1.0),(.34,-1.12),(.30,-1.42),(0,-1.42)],mat('capm',(.90,.92,.95),.2,metal=.8,coat=.5),k//2);s.fine=fine;s.b=[]
        if fine:
            a=np.linspace(0,math.pi/2,14);L0,L1=-3.95,-1.42;s.gl=lathe(n+'gl',np.r_[[(.0,L0),(.13,L0),(.15,L0+.22)],np.stack([.15+.20*np.sin(a),L0+.62-.38*np.cos(a)],1),np.stack([.35*np.cos(a[:-1]),L1-.30+.30*np.sin(a[:-1])],1),[(0,L1)]],glass('blg',(1.,.95,.95),.0,.42),64);s.liq=lathe(n+'lq',np.r_[[(0,L0+.18)],np.stack([.10+.185*np.sin(a),L0+.60-.34*np.cos(a)],1),np.stack([.285*np.cos(a),L1-.33+.26*np.sin(a)],1)],mat('red',(.85,.008,.012),.10,coat=1.,emit=(1.,.01,.01),es=.34),48);s.bub=ball(n+'bb',(0,0,0),1.,mat('bubm',(1.,.78,.72),.08,coat=1.,emit=(1.,.6,.5),es=.55),4);s.b=[s.gl,s.liq,s.bub]
        else:s.b=[tubes(n+'lq',[np.array([(0,0,-3.9),(0,0,-3.0),(0,0,-1.42)])],[np.array([.2,.36,.3])],mat('red',(.85,.008,.012),.10,coat=1.,emit=(1.,.01,.01),es=.34),12)]
        s.P=P
        if fine:
            r=np.random.default_rng(3);s.m=70;s.sv=nrm_(r.normal(size=(s.m,3)))*r.uniform(8,30,(s.m,1))+V3(0,-5,-6);s.sr=r.uniform(-12,12,(s.m,3));s.p0=np.c_[r.normal(0,.16,(s.m,2)),r.uniform(-3.8,-1.6,s.m)];v=np.array([(0,0,0),(1,.1,0),(.35,.9,.05),(.4,.3,.16)],float)-V3(.4,.3,.05);s.sh=Swarm(n+'sh',s.m,mat('shm',(1.,.88,.86),.05,coat=1.,emit=(1.,.5,.45),es=.25),v,[(0,1,2),(0,1,3),(1,2,3),(0,2,3)]);s.dr=Swarm(n+'dr',s.m,mat('red',(.85,.008,.012),.10),sub=1)
    def set(s,sw=0.,op=None,jit=0.,t=0.):
        show(op is None,*s.b)
        if s.fine:
            if op is None:
                j=jit*.012*math.sin(90*t)
                for o in s.b[:2]:o.location=(j,0,0)
                s.liq.scale=(1+.05*sw,1+.05*sw,1);b=max(1-sw,0.);s.bub.location=(.02+j,-.17,-1.86+.03*math.sin(2.4*t)+.16*sw);s.bub.scale=(.155*b**.5+1e-4,.13*b**.5+1e-4,.21*b**.5+1e-4)
            on=op is not None and op<.9;show(on,s.sh.o,s.dr.o)
            if on:
                a=op;C=s.p0+s.sv*a+V3(0,0,-40)*a*a;M=np.array([np.array(Matrix.Rotation(float(np.linalg.norm(q))*a,3,Vector(q))) for q in s.sr]);z=max(1-a/.9,0)**.5;s.sh.set(C,np.linspace(.12,.42,s.m)*z,M);s.dr.set(s.p0+s.sv[::-1]*a*.8+V3(0,0,-45)*a*a,np.linspace(.04,.13,s.m)*z)
        s.cap.location=(0,0,0) if op is None else (.0+9*op,-12*op,-14*op-60*op*op);s.cap.rotation_euler=(0 if op is None else 9*op,0 if op is None else 14*op,0);show(op is None or op<.6,s.cap)
def nrm_(v): return v/np.linalg.norm(v,axis=1)[:,None]
def pipes(t0=None):
    """the pipe above the ceiling, cut open; returns set(t, flowing)"""
    m=mat('sect',rough=.35,coat=.4,attr=True);R_=(.78,.10,.06);bx('cei',(-60,60),(.0,80),(.05,1.6),mat('ceim',(.84,.83,.80),.8,bump=.3,bscale=1.2,bdist=.04),.0);bx('ce2',(-60,60),(-.06,.02),(.07,1.55),mat('ceic',(.62,.55,.46),.9),0)
    pipe('drp',[(0,0,z) for z in np.linspace(.35,10.2,30)],1.55,1.05,m,R_,(.25,.05,.05),(1.,.42,.32));pipe('mai',[(x,0,13.) for x in np.linspace(-40,40,60)],4.2,3.4,m,R_,(.25,.05,.05),(1.,.42,.32));o=core('w1',[(x,0,13.) for x in np.linspace(-40,40,40)],3.36,WAT(),.12);core('w2',[(0,0,z) for z in np.linspace(-.74,10.6,30)],1.03,WAT(),.06);bx('gap',(-1.03,1.03),(-.04,.1),(9.4,10.4),WAT(),0)
    r=np.random.default_rng(1);n=150;o_=r.uniform(0,1,n);z=r.uniform(-2.9,2.9,n);sw=Swarm('wst',n,LITE(),sub=2);k=70;ox=r.uniform(0,1,k);xx=r.uniform(-.85,.85,k);sd=Swarm('wsd',k,LITE(),sub=2)
    def st(t,fl=0.):
        u=(o_+t*(.05+.55*fl))%1;x=-30+60*u;sw.set(np.stack([x,np.full(n,.05),13+z+.25*np.sin(3*t+o_*20)],1),np.c_[np.full(n,.35+1.4*fl),np.full(n,.05),np.full(n,.12)]);v=(ox-t*(.12+2.2*fl))%1;sd.set(np.stack([xx,np.full(k,.0),-.6+10.5*v],1),np.c_[np.full(k,.07),np.full(k,.04),np.full(k,.10+.9*fl)])
    return st
def headlights(k=1.): light((-14,-26,-2),(0,0,-2),5200*k,9,(1,.95,.90));light((18,-16,8),(0,0,3),2600*k,9,(.7,.86,1));light((3,-14,-24),(0,0,-3),1900*k,9,(1,.78,.55))
class Fire:
    def __init__(s,n=150,name='fire',R=9.,H=46.):
        r=np.random.default_rng(6);s.n=n;s.o=r.uniform(0,1,n);a=r.uniform(0,TAU,n);q=np.sqrt(r.uniform(0,1,n));s.x=q*np.cos(a)*R;s.y=q*np.sin(a)*R;s.q=q;s.f=r.uniform(.7,1.25,n);s.H=H;s.z=r.uniform(.6,1.2,n);s.s=Swarm(name,n,glow('firem',(1,1,1),1.35,.80,edge=.8,attr=True),sub=2,col=True);s.s.o.visible_shadow=False;s.R=R
    def set(s,t,c,k=1.):
        u=(s.o+t*1.25*s.f)%1;h=u*s.H*(1.12-.62*s.q)*k;w=(1-u)**.75;p=np.asarray(c,float)+np.stack([s.x*(1-.62*u)+1.6*np.sin(8*u-9*t+s.o*20),s.y*(1-.62*u),h],1);z=s.R*.40*s.z*w*(.25+.75*np.minimum(u*6,1))*k;C=np.stack([np.ones(s.n),np.clip(.90-.95*u-.25*s.q,.08,1),np.clip(.42-.9*u-.3*s.q,.01,1)],1);show(k>.02,s.s.o);s.s.set(p,np.stack([z,z,z*1.8],1)+1e-4,None,C)
class Spray:
    """umbrella of water under a sprinkler"""
    def __init__(s,n=260,name='spr',size=1.1):
        r=np.random.default_rng(9);s.n=n;s.o=r.uniform(0,1,n);a=r.uniform(0,TAU,n);v=r.uniform(20,150,n);s.v=np.stack([v*np.cos(a),v*np.sin(a),r.uniform(-60,-10,n)],1);s.z=size*r.uniform(.5,1.1,n);s.s=Swarm(name,n,LITE(),sub=1);s.s.o.visible_shadow=False
    def set(s,t,c,k=1.,since=9.,life=.78,g=460.):
        u=(s.o+t/life)%1;a=u*life;ok=a<since;p=np.asarray(c,float)+s.v*a[:,None];p[:,2]-=.5*g*a*a;w=s.v.copy();w[:,2]-=g*a;l=np.linalg.norm(w,axis=1);z=s.z*k*ok*(p[:,2]>-249);show(k>.02,s.s.o);s.s.set(p,np.stack([z*(1.6+l*.014),z*.30,z*.30],1)+1e-5,rotto(w))
class Room:
    def __init__(s,spr=((0,0),),k=1.,desk=True):
        world(top=(.60,.62,.66),low=(.25,.29,.36),k=.62*k);cl=mat('cl',(.86,.86,.84),.8);wl=mat('wl',(.62,.74,.78),.8);bx('clg',(-190,190),(-260,560),(.05,4),cl,0);bx('flr',(-190,190),(-260,560),(-254,-250),mat('flr',(.22,.30,.40),.85,bump=.4,bscale=.5,bdist=.1),0);bx('bk',(-190,190),(560,566),(-250,4),wl,0);[bx('sw%d'%q,sorted((q*190,q*196)),(-260,560),(-250,4),wl,0) for q in(-1,1)]
        for i,x in enumerate(np.arange(-160,161,80)):bx('gx%d'%i,(x-.8,x+.8),(-260,560),(-.35,.1),mat('gr',(.62,.63,.64),.6),0)
        for i,y in enumerate(np.arange(-240,560,80)):bx('gy%d'%i,(-190,190),(y-.8,y+.8),(-.35,.1),mat('gr',(.62,.63,.64),.6),0)
        lm=mat('lmp',(1,.97,.9),.4,emit=(1,.95,.86),es=2.6);[bx('lp%d%d'%(x,y),(x-34,x+34),(y-16,y+16),(-.6,.2),lm,.1) for x in(0,) for y in(-120,120,280,440)]
        wd=mat('dsk',(.72,.46,.22),.45,coat=.3);dk=mat('dks',(.05,.055,.07),.4,coat=.4)
        if desk:
            for i,(x,y) in enumerate(((-118,150),(118,150),(-118,330),(118,330),(-125,-20))):
                bx('dt%d'%i,(x-52,x+52),(y-30,y+30),(-178,-174),wd,.8);[bx('dl%d%d'%(i,q),(x+q*48-2,x+q*48+2),(y-27,y+27),(-250,-178),dk,.4) for q in(-1,1)];bx('mo%d'%i,(x-26,x+26),(y+2,y+5),(-166,-134),dk,1.);bx('ms%d'%i,(x-24,x+24),(y+1.6,y+2.1),(-164,-136),mat('scrn',(.1,.4,.8),.3,emit=(.2,.55,1.),es=.9),.3);bx('mf%d'%i,(x-3,x+3),(y+2,y+6),(-174,-164),dk,.5)
        bx('dor',(-40,40),(556,561),(-250,-30),mat('dorm',(.85,.20,.10),.4,coat=.5),1.);bx('ex',(-26,26),(550,554),(-22,-6),mat('exm',(.05,.7,.3),.4,emit=(.1,1.,.4),es=1.2),1.)
        s.h=[]
        for i,(x,y) in enumerate(spr):
            h=Head('q%d'%i,False);g=group('qg%d'%i,h.P+[h.cap]+h.b);g.matrix_world=TR(x,y,0)@Matrix.Scale(2.0,4);s.h.append((h,g))
        light((-60,-200,-20),(0,40,-160),520000*k,120,(1,.96,.90));light((60,200,-10),(0,120,-200),380000*k,150);b=lathe('bin',[(0,0),(13,0),(17,38),(17.8,38),(17.8,39.5),(16,39.5),(12.4,1),(0,1)],mat('binm',(.55,.57,.60),.3,metal=.7),48);b.location=(0,0,-250);s.fl=light((0,-6,-180),(0,0,-250),1,14,(1,.42,.10),'POINT')
def him(p,x,y,rz=0.,P=None,hands=None,z=-250.,gaze=(0,-1,0),jaw=0.,**m):
    P,e=p.mood(P=P or {},**m)
    if jaw:P['jaw']=(X,jaw)
    return posed(p,P,TR(x,y,z)@RZ(rz)@Matrix.Scale(10,4),hands,gaze=gaze,extra=e)
START=((-4.2,-16.8,-5.0),(.0,0,-.6)),((-3.2,-14.4,-4.4),(.0,0,-.9)),dict(roll=.05,lens=40)
def back(): world(top=(.18,.30,.40),low=(.02,.05,.09),k=.55)
def A_(end=False):
    back();headlights();h=Head();w=pipes();R=Rail([(21.68,21.72,((3,-20,-14),(-60,0,-6)),((3,-20,-14),(-54,0,-6)),dict(roll=0.,lens=40)),(22.10,22.10,((3,-20,-14),(-60,0,-6)),((3,-20,-14),(-54,0,-6)))][:0]+[(21.60,21.70,((8,-22,-8),(60,0,0)),((8,-22,-8),(54,0,0)),dict(roll=0.,lens=40)),(22.20,T,*[START[0],START[0],START[2]]),(T,T+1.1,*START)]) if end else Rail([(0,.98,*START),(1.40,2.52,((6.5,-27,17),(0,0,10.5)),((4.,-21.5,13),(0,0,6.5)),dict(roll=-.06,lens=38)),(2.86,2.90,((4.,-21.5,13),(0,0,-22)),((4.,-21.5,13),(0,0,-26)),dict(roll=0.,lens=38))])
    def fr(t): a=t-T if end else t;h.set(0.,None,0,a);w(a,0.);R(t)
    return fr
def B_():                                               # a red liquid and one little bubble
    back();headlights();h=Head();w=pipes();R=Rail([(2.82,2.86,((-3,-12,-3),(0,0,22)),((-3,-12,-3),(0,0,18)),dict(roll=0.,lens=46)),(3.20,4.18,((-2.6,-9.4,-3.2),(0,0,-2.6)),((-1.6,-7.6,-2.8),(0,0,-2.6)),dict(roll=.06,lens=46)),(4.48,5.22,((.9,-4.4,-1.5),(0,0,-1.95)),((.6,-3.5,-1.6),(0,0,-1.92)),dict(roll=-.06,lens=46)),(5.56,5.60,((.6,-3.5,-1.6),(0,0,-20)),((.6,-3.5,-1.6),(0,2,-24)),dict(roll=0.,lens=46))])
    def fr(t): h.set(0.,None,0,t);w(t,0.);R(t)
    return fr
def C_():                                               # a fire starts, hot air climbs
    s=Room(((0,0),(0,160),(0,320)));f=Fire(H=58.);p=Person('him',**HE);r=np.random.default_rng(5);n=110;o=r.uniform(0,1,n);a=r.uniform(0,TAU,n);q=r.uniform(.3,1,n);hs=Swarm('hot',n,smoke('hotm',(1.,.42,.12),.13,edge=1.6,lit=.8),sub=3);hs.o.visible_shadow=False;s.fl.data.energy=110000
    R=Rail([(5.52,5.56,((-60,-190,-110),(0,0,120)),((-60,-190,-110),(0,0,90)),dict(roll=0.,lens=30)),(5.92,6.62,((-70,-215,-150),(14,0,-178)),((-56,-190,-160),(10,0,-176)),dict(roll=.05,lens=30)),(7.12,8.06,((-38,-128,-96),(3,0,-34)),((-24,-92,-74),(2,0,-20)),dict(roll=-.05,lens=30)),(8.40,8.44,((-24,-92,-74),(0,0,60)),((-24,-92,-74),(0,0,70)),dict(roll=0.,lens=30))])
    def fr(t):
        k=S(5.5,5.95,t);f.set(t,(0,0,-216),.35+.65*k);u=(o+t*.62)%1;v=np.clip(u/.6,0,1);w=np.clip((u-.6)/.4,0,1);R_=9+16*v+q*85*w**.8;hs.set(np.stack([R_*np.cos(a),R_*np.sin(a),-190+186*v-3-6*w*q],1),(5+6*v+3*w)*np.sin(np.clip(u*1.02,0,1)*math.pi)**.6*k*S(5.7,6.6,t)+1e-3);s.fl.data.energy=120000*k*(1+.2*math.sin(31*t))
        him(p,56,44,-.62,{'spine05':(X,-9),'spine04':(X,-5),'neck01':(X,10),'head':[(X,6),(Z,8)]},{sd:dict(at=(56+q_*20-8,18,-128+3*math.sin(9*t+q_)),x=(-.25*q_,-.3,1),z=(.1,.95,.2),pole=(q_,.2,-.6),curl=(.1,.08,.1,.15),spread=.5,thumb=(.1,.1)) for sd,q_ in(('L',1),('R',-1))},wide=1.,pain=.6,jaw=10,gaze=(-.2,-1,-.15));R(t)
    return fr
def D_():                                               # it swells, the bubble goes, the glass bursts
    world(top=(.42,.16,.06),low=(.06,.025,.03),k=.5);headlights();light((0,-8,-30),(0,0,-3),2600,9,(1,.40,.10));h=Head();w=pipes();sp=Spray(420,'spd',.16);r=np.random.default_rng(5);n=46;o=r.uniform(0,1,n);x=r.uniform(-9,9,n);y=r.uniform(-1,8,n);hs=Swarm('hot',n,smoke('hotm',(1.,.40,.10),.22,edge=1.4,lit=.8),sub=3);hs.o.visible_shadow=False
    R=Rail([(8.36,8.40,((-3,-10,-7),(0,0,-34)),((-3,-10,-7),(0,0,-30)),dict(roll=0.,lens=46)),(8.76,9.50,((-2.2,-7.4,-3.6),(0,0,-2.6)),((-1.6,-6.2,-3.2),(0,0,-2.5)),dict(roll=.05,lens=46)),(9.80,10.92,((1.0,-3.9,-1.6),(0,0,-1.9)),((.6,-3.3,-1.7),(0,0,-1.86)),dict(roll=-.06,lens=46)),(11.26,12.92,((-2.6,-9.0,-4.4),(0,0,-2.7)),((-1.5,-6.6,-3.4),(0,0,-2.65)),dict(roll=.06,lens=46)),(13.10,13.86,((-2.6,-15.5,-4.6),(0,0,-2.6)),((-3.6,-19.5,-5.2),(0,0,-3.2)),dict(roll=-.03,lens=44)),(14.10,14.14,((-3.6,-19.5,-5.2),(50,0,-3)),((-3.6,-19.5,-5.2),(56,0,-3)),dict(roll=0.,lens=44))],lambda t:(lambda q:(.22*q,0,.22*q,.012*q))(bump(t,(HIT,1.),d=6.)+.10*math.sin(80*t)*S(12.1,13.1,t)*(t<HIT)))
    def fr(t):
        op=None if t<HIT else t-HIT;h.set(S(8.6,10.45,t),op,S(11.2,13.0,t),t);w(t,0. if op is None else 1.);u=(o+t*.5)%1;hs.set(np.stack([x+np.sin(3*u+o*9),y,-14+13.4*u],1),(1.+1.6*u)*np.sin(u*math.pi)+1e-4);show(op is None,hs.o);show(op is not None,sp.s.o)
        if op is not None:
            zb=max(-1.05-60*op,-4.9);core('jet',[(0,0,z) for z in np.linspace(-.70,zb,16)],np.linspace(.60,.52,16)*(1+.06*np.sin(np.arange(16)*1.4-40*t)),WAT(),0.);q=max(op-.05,0);sp.set(t*2.2,(0,0,-4.95),1.,q*2.2,life=.62,g=130.)
            if not hasattr(sp,'k'):sp.v=sp.v*V3(.30,.30,.16)+V3(0,0,4);sp.k=1
        R(t)
    return fr
GRID=[(x,y) for y in(0,130,260,390) for x in(-70,70)]
def E_():                                               # in movies they all go off
    s=Room(GRID);sp=[Spray(240,'sp%d'%i,1.5) for i in range(8)];[setattr(q,'o',(q.o+.13*i)%1) for i,q in enumerate(sp)];[show(False,*h.b,h.cap) for h,g in s.h];p=Person('him',**HE);p2=Person('her',sex='female',hair='bob',haircol=(.20,.075,.02),shirt=(.95,.55,.05),pants=(.08,.09,.16),shoes=(.7,.1,.1),sleeve='long',fineeye=True)
    R=Rail([(14.06,14.10,((0,-190,-100),(-190,40,-90)),((0,-190,-100),(-170,40,-90)),dict(roll=0.,lens=27)),(14.46,16.40,((26,-236,-86),(0,60,-104)),((10,-196,-100),(0,60,-108)),dict(roll=.06,lens=27)),(16.76,16.80,((10,-196,-100),(170,40,-90)),((10,-196,-100),(190,40,-90)),dict(roll=0.,lens=27))])
    def run(p,x,y,t,f,**k):
        a=math.sin(f*t);b=max(math.cos(f*t),0);c=max(-math.cos(f*t),0);P=legs((38*a+12,-38*a+12),(30+50*c,30+50*b),3);P.update({'spine05':(X,12)});him(p,x,y,k.pop('rz',0.),P,{sd:dict(at=(x+q*13,y-8,-250+186+2*math.sin(f*t+q)),x=(-q*.9,-.2,.15),z=(0,-.2,1),pole=(q,.1,.3),curl=(.2,.2,.25,.3),spread=.3,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))},wide=.8,pain=.9,jaw=12,**k)
    def fr(t): [q.set(t,(x,y,-10),1.) for q,(x,y) in zip(sp,GRID)];run(p,-26+4*math.sin(2*t),150-86*(t-14.1),t,13.);run(p2,40,250-92*(t-14.1),t+.2,14.);R(t)
    return fr
def F_():                                               # that is wrong
    s=Room(GRID);p=Person('him',**HE);r=np.random.default_rng(2);n=60;o=r.uniform(0,1,n);x=r.uniform(-20,20,n);y=r.uniform(-8,8,n);dr=Swarm('dr',n,LITE(),sub=1);R=Rail([(16.72,16.76,((-10,-150,-90),(-190,0,-80)),((-10,-150,-90),(-170,0,-80)),dict(roll=0.,lens=36)),(17.08,18.10,((-22,-112,-92),(2,0,-92)),((-14,-92,-92),(2,0,-90)),dict(roll=-.05,lens=36)),(18.44,18.48,((-14,-92,-92),(150,40,-90)),((-14,-92,-92),(170,40,-90)),dict(roll=0.,lens=36))])
    def fr(t):
        a=.30*math.sin(9*t)*S(17.1,17.3,t);him(p,2,0,.05,{'neck01':(Z,24*math.sin(8.5*t)*S(17.2,17.4,t)),'spine05':(X,3)},{'R':dict(at=(-19.5+3*math.sin(17*t),-22,-97),x=(.15*math.sin(17*t),-.15,1),z=(0,1,.1),pole=(-1,.3,-.7),curl=(.02,.85,.9,.95),thumb=(.75,.7))},squint=.35,pain=.25,gaze=(-.05,-1,0));u=(o+t*1.4)%1;dr.set(np.stack([2+x,y-6,-62-150*u*u],1),np.c_[np.full(n,.5),np.full(n,.5),np.full(n,1.8)]*.9);R(t)
    return fr
def G_():                                               # only the one above the fire
    pos=[(0,0),(0,130),(0,260),(0,390)];s=Room(pos);f=Fire(H=58.);sp=Spray(520,'spg',1.8);r=np.random.default_rng(8);n=90;o=r.uniform(0,1,n);a=r.uniform(0,TAU,n);st=Swarm('stm',n,smoke('stmm',(.95,.96,1.),.5),sub=2);st.o.visible_shadow=False
    R=Rail([(18.40,18.44,((0,-180,-90),(-170,40,-90)),((0,-180,-90),(-150,40,-90)),dict(roll=0.,lens=27)),(18.78,20.28,((66,-216,-134),(0,18,-106)),((40,-186,-126),(0,18,-104)),dict(roll=-.05,lens=27)),(20.62,20.66,((40,-186,-126),(0,60,120)),((40,-186,-126),(0,60,140)),dict(roll=0.,lens=27))])
    def fr(t):
        k=1-.94*S(18.9,20.2,t);f.set(t,(0,0,-216),k);sp.set(t,(0,0,-10),1.);s.fl.data.energy=120000*k*k;u=(o+t*.6)%1;st.set(np.stack([(8+26*u)*np.cos(a),(8+26*u)*np.sin(a),-212+110*u],1),(5+13*u)*np.sin(u*math.pi)*S(18.9,19.6,t)*.8+1e-3)
        for h,g in s.h[:1]:show(False,*h.b,h.cap)
        R(t)
    return fr
def H_():                                               # smoke cannot do it
    back();headlights();h=Head();w=pipes();r=np.random.default_rng(4);n=90;o=r.uniform(0,1,n);x=r.uniform(-7,7,n);y=r.uniform(-2.5,6,n);sm_=Swarm('smk',n,smoke('smkm',(.50,.50,.52),.62,lit=.6),sub=3)
    R=Rail([(20.58,20.62,((-4,-14,-10),(0,0,-60)),((-4,-14,-10),(0,0,-50)),dict(roll=0.,lens=42)),(20.94,21.44,((-3.6,-15,-6.4),(0,0,-2.)),((-2.6,-12.6,-5.4),(0,0,-2.2)),dict(roll=.06,lens=42)),(21.72,21.76,((-2.6,-12.6,-5.4),(-40,0,-2)),((-2.6,-12.6,-5.4),(-46,0,-2)),dict(roll=0.,lens=42))])
    def fr(t): h.set(0,None,0,t);w(t,0.);u=(o+t*.55)%1;sm_.set(np.stack([x*(.5+.8*u)+np.sin(3*u+9*o),y,-15+14.4*u],1),(.7+1.7*u)*np.sin(np.clip(u,0,1)*math.pi)**.7+1e-4);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,K=lambda:A_(True)),CUT)
