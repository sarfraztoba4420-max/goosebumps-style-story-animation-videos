"""Reel: runway lights are built to break. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from runway.parts import *
from rail import Rail
CUT=[0,3.10,7.82,8.98,11.44,13.90,16.36,18.76,22.40,23.15]
L0=V3(LX,0,0)
START=(0,.45,((10.7,-10.6,2.2),(11.2,30,9.5)),((11.4,-8.4,2.1),(11.6,30,7.6)),dict(roll=-.07,lens=30))
def far(p,t,y0=520,v=300,x=-72): p.set((x,y0-v*t,0),spin=-v*t/6,fan=30*t);return p
def A_():                                               # these lights beside the runway are built to break. on purpose
    field((LX,0));a=Lamp('la');p=Plane();red=mat('rng',(1.,.05,.02),.3,emit=(1,.03,.01),es=2.5);b=np.linspace(0,TAU,60);ring=tubes('ring',[np.stack([.75*np.cos(b),.75*np.sin(b),0*b],1)],[np.full(60,.075)],red,12);sm_=Smoke('tsA',50,size=8.,a=.10);Lg=[Lamp('l%d'%i,(LX,150*i)) for i in(1,2)]
    R=Rail([START,(.85,1.45,(L0+V3(-6,-10.,4.2),L0+V3(0,0,2.9)),(L0+V3(-4.2,-9.,3.5),L0+V3(0,0,2.6)),dict(roll=.06,lens=40)),(1.80,2.36,(L0+V3(3.6,-5.6,1.5),L0+V3(0,0,.95)),(L0+V3(2.4,-4.6,1.2),L0+V3(0,0,.80)),dict(roll=-.06,lens=42)),(2.60,2.90,(L0+V3(1.2,-8.6,2.6),L0+V3(0,0,2.1)),(L0+V3(.6,-8.4,2.6),L0+V3(0,0,2.1)),dict(roll=.03,lens=42)),(3.18,3.24,(L0+V3(0,-9,2.6),L0+V3(-70,60,8)),(L0+V3(0,-9,2.6),L0+V3(-76,60,8)),dict(roll=0.,lens=42))])
    def fr(t):
        far(p,t,420,230);k=S(2.44,2.52,t);w=.10*math.exp(-6*max(t-1.5,0))*math.sin(30*(t-1.5))*(t>1.5);a.set((0,0,0),Matrix.Rotation(w+.62*spring(2.44,t,.45,13)*(t>2.44),4,'Y'),1-.0*k);r=spring(1.66,t,.4,14)*(1-S(2.5,2.6,t));put(ring,tuple(L0+V3(0,0,GR)),(0,0,0),max(r*(1+.12*math.sin(16*t)),1e-3));show(r>.02,ring);sm_.set(t,lambda q:(-72+(29 if int(q*97)%2 else -29),438-230*q,0),drift=(0,40,6));R(t,frame=round(t*FPS))
    return fr
HIT=7.10
def wheelpos(t):
    """x, y of the wheel that slides off the runway and meets the post at HIT"""
    q=t-HIT;return V3(LX-4.6+(9. if q<0 else 0)*q*1.6,6.9-q*(46 if q<0 else 0),0)
def B_():                                               # imagine they weren't. a plane slides off the runway and hits a solid steel post
    field((LX,10));a=Lamp('pw',solid=True);p=Plane();sk=Smoke('tsB',90,size=9.,a=.13);du=Smoke('duB',60,(.40,.30,.18),size=6.,a=.20,seed=4);sp=Sparks('spB',70,2,es=7.,size=.10)
    sh=lambda t:(lambda q:(.5*q,0,.6*q,.02*q))(math.exp(-8*(t-HIT))*math.sin(55*(t-HIT)) if t>HIT else .10*math.sin(47*t)*S(5.9,6.3,t))
    pos=lambda t:V3(-118+92*S(4.0,6.2,t)-0,420-128*(t-3.1),0);D=lambda t:pos(t)
    R=Rail([(3.02,3.06,(L0+V3(3,-10,3),L0+V3(70,60,6)),(L0+V3(3,-10,3),L0+V3(64,60,6)),dict(roll=0.,lens=40)),(3.34,4.10,(L0+V3(4.6,-9.6,3.4),L0+V3(0,0,2.6)),(L0+V3(3.2,-9.,3.0),L0+V3(-.2,0,2.6)),dict(roll=.06,lens=40)),(4.50,5.75,(V3(30,-42,13),V3(-60,170,26)),(V3(24,-34,10),V3(-22,100,26)),dict(roll=-.07,lens=34)),(6.10,6.95,(L0+V3(13.5,-20,6.0),L0+V3(-3.,6,5.4)),(L0+V3(11.,-17,4.8),L0+V3(-2.4,3,4.4)),dict(roll=.06,lens=36)),(HIT+.12,7.62,(L0+V3(8.0,-12.5,4.0),L0+V3(-1.5,2,3.4)),(L0+V3(7.2,-12.,3.8),L0+V3(-1.5,2,3.4)),dict(roll=-.06,lens=36)),(7.90,7.98,(L0+V3(7,-12,3.8),L0+V3(-60,2,9)),(L0+V3(7,-12,3.8),L0+V3(-66,2,9)),dict(roll=0.,lens=36))],sh)
    def fr(t):
        if t<5.92:q=pos(t);p.set(q,rz=.32*S(4.1,5.0,t),roll=-.02*math.sin(6*t),spin=-128*t/6,fan=30*t)
        else:
            q=wheelpos(t);k=max(t-HIT,0);p.set((q[0]-29.,q[1]-18.,.1*abs(math.sin(23*t))*(t<HIT)),rz=0.,pitch=0.,spin=-min(t-HIT,0)*-46/6*1.,fan=30*t)
        a.set((0,0,0),Matrix.Rotation(-.10*S(HIT,HIT+.05,t),4,'X') if t>HIT else None);x=lambda b:tuple(pos(b)+V3(-22 if int(b*113)%2 else 32,20,0)) if b<5.92 else tuple(wheelpos(b)+V3(4*math.sin(b*91),3,0));sk.set(t,x,on=lambda b:float(4.0<b<5.92),drift=(0,60,8));du.set(t,x,on=lambda b:float(5.95<b<HIT+.1)*.8,drift=(0,16,5));sp.set(L0+V3(0,1.0,2.4),(-.2,.3,.7),t-HIT,speed=46,g=60,life=.6);R(t)
    return fr
def C_():                                               # it could rip off a wheel,
    field((LX,0));a=Lamp('pw',solid=True);g=Wheels('gx');T0=7.94;du=Smoke('duC',60,(.40,.30,.18),size=4.5,a=.09,seed=4);sp=Sparks('spC',80,3,es=7.,size=.11);w=bx('wgb',(-60,40),(-24,40),(25,29),mat('plg',(.52,.55,.60),.28,coat=.5),1.5);a.set((0,0,0),Matrix.Rotation(-.10,4,'X'))
    R=Rail([(7.74,7.78,(L0+V3(8,-24,8),L0+V3(60,0,9)),(L0+V3(8,-24,8),L0+V3(54,0,9)),dict(roll=0.,lens=34)),(8.0,8.60,(L0+V3(13.,-40,9.5),L0+V3(-1,0,9.5)),(L0+V3(10.,-36,8.),L0+V3(0.,-3,8.5)),dict(roll=.07,lens=34)),(8.98,9.08,(L0+V3(9,-34,7),L0+V3(-50,4,9)),(L0+V3(9,-34,7),L0+V3(-56,4,9)),dict(roll=0.,lens=34))],lambda t:(lambda q:(.4*q,0,.5*q,.02*q))(math.exp(-6*max(t-T0,0))*math.sin(50*(t-T0))))
    def fr(t):
        q=max(t-T0,0);yy=6.9-30*q;W={}
        if q>0:
            W[1]=(V3(LX+1.+5*q,3-22*q,6+22*q-26*q*q if 22*q-26*q*q>-0.2 else 6),tumble(q,-7,(.25,.2,1))@tumble(q,3.,(1,0,0)))
        g.set((LX-4.6,yy,25-2.5*S(0,.3,q)),-4*q,Matrix.Rotation(-.55*S(0,.35,q),4,'X'),W);w.location=(LX-14,yy+6,27-2.5*S(0,.3,q));sp.set(L0+V3(0,1.,2.6),(.2,-.3,.7),q+.04,speed=50,g=60,life=.75);du.set(t,lambda b:(LX-5,8-20*max(b-T0,0),0),drift=(6,8,8));R(t)
    return fr
class Wing:
    """underside of a wing that slides over the post: the skin tears open in a slit, fuel pours out of the tank behind it. Wing coordinates: s along the slide (+ = towards the tail), x along the span"""
    def __init__(s):
        s.u=np.linspace(-40,60,420);s.v=np.linspace(-24,0,200);s.U,s.V=np.meshgrid(s.u,s.v,indexing='ij');s.m=platemat('wsk',.30,.75,.4,.05);s.nz=vnoise(s.U*1.2+80,s.V*2.+80,3);r=np.random.default_rng(2);g=mat('rib',(.34,.36,.40),.4,metal=.7);s.rb=[bx('rb%d'%i,(x-.25,x+.25),(-40,60),(0,9),g,.05) for i,x in enumerate((-15,-7.5))]+[bx('wsp%d'%i,(-24,-.0),(y-.3,y+.3),(0,9),g,.05) for i,y in enumerate((-26,-13,0,13,26,40))];s.top=bx('wtp',(-24,0),(-40,60),(8.8,9.4),mat('plg',(.52,.55,.60),.28,coat=.5),.2);s.fu=bx('fue',(-24,-.25),(-39,59),(.30,5.6),mat('fuel',(1.,.52,.03),.06,coat=1.,emit=(1.,.42,.02),es=.12),.1);s.g=group('wing',s.rb+[s.top,s.fu]);s.n=1500;s.p=np.sort(r.uniform(0,1,s.n));s.d=r.normal(0,1,(s.n,3));s.dr=Swarm('fdr',s.n,mat('fuel',(1.,.46,.02),.10,coat=.6,emit=(1.,.36,.01),es=.12),sub=2);s.sz=r.uniform(.05,.17,s.n)
    def set(s,t,yw,z,t0,L):
        """yw: shift of the wing along y; the slit reaches from the post (y=0) L long towards the front of the slide"""
        a=s.U+yw;q=np.clip((-a)/max(L,1e-3),0,1);inside=(a<.9)&(a>-L);w=(1.15+.55*(s.nz-.5)*2)*np.sqrt(np.clip((a+L)/3.,0,1))*inside;dx=np.abs(s.V);hole=dx<w;b=np.exp(-((dx-w)/1.5)**2)*inside*(dx>=w*.98);zz=-1.5*b*(.6+.9*s.nz)+.0*a;C=np.dstack([np.broadcast_to(V3(.60,.63,.68),a.shape+(3,))*(1-.35*b[...,None]),np.where(hole,0.,1.)]);seam=np.minimum(np.abs((s.U/14)%1-.5),np.abs(((s.V+3.7)/7.5)%1-.5));C[...,:3]*=(1-.45*sm(.488,.496,seam))[...,None]
        o=mesh('wsk',np.stack([s.V+LX,s.U,zz],-1).reshape(-1,3),gridfaces(420,200),s.m,C.reshape(-1,4));e=s.u+yw;zb=-1.5*np.exp(-np.clip(e-.9,0,9)/1.2)*(e>.9)*(L>.5)+z;on=(e>.9)|(e<-L);tubes('wcut',[np.stack([0*e+LX+.05,e,zb],1),np.stack([0*e+LX+.05,e,0*e+z+9.1],1)],[np.where(on,.24,1e-4),np.full(len(e),.30)],mat('hub',(.72,.74,.78),.25,metal=.85),12);o.location=(0,yw,z);s.g.location=(LX,yw,z);age=np.clip((t-t0)*1.7-s.p*0,0,None);ph=(s.p+t*1.9)%1.;al=(t-ph/1.9>t0);y0=-s.p[::-1]*L*.9;P=np.stack([LX-.5+s.d[:,0]*.4+s.d[:,0]*1.2*ph,y0+s.d[:,1]*.4+3*ph,z-.2-14*ph*ph],1);P[:,2]=np.maximum(P[:,2],.15);q=s.sz*al*np.clip(ph*9,0,1);s.dr.set(P,np.stack([q,q,q*np.where(P[:,2]<.2,.5,1.6+3.5*ph)],1))
def D_():                                               # or tear open a wing, where the fuel is
    field((LX,0));a=Lamp('pw',solid=True);a.set();w=Wing();T0=9.10;sp=Sparks('spD',90,4,es=7.,size=.09);light((LX+22,-10,14),(LX,0,6),4200,8,(1.,.90,.74));light((LX+16,8,1.5),(LX,0,5),1300,6,(1.,.74,.5))
    R=Rail([(8.90,8.94,(L0+V3(30,-14,8),L0+V3(-2,0,-34)),(L0+V3(30,-14,8),L0+V3(-2,0,-28)),dict(roll=0.,lens=34)),(9.20,10.06,(L0+V3(30,-13,7.5),L0+V3(0,-1.,7.0)),(L0+V3(27,-8,6.5),L0+V3(0,-2.4,6.4)),dict(roll=.05,lens=36)),(10.34,11.18,(L0+V3(17,5.,3.2),L0+V3(0,-1.6,4.6)),(L0+V3(15,1.,3.0),L0+V3(0,-3.0,4.5)),dict(roll=-.05,lens=36)),(11.48,11.6,(L0+V3(15,0,3),L0+V3(0,-50,6)),(L0+V3(15,0,3),L0+V3(0,-58,6)),dict(roll=0.,lens=36))],lambda t:(.03*math.sin(61*t),0,.05*math.sin(53*t),.003*math.sin(47*t)))
    def fr(t): q=max(t-T0,0);L=min(1.5+13*q*(1-.22*q),19.);w.set(t,-L+4,4.6,T0+.1,L);sp.set(L0+V3(0,-.3,4.6),(0,-.5,.2),(q*1.0)%.45+.03,speed=26,g=30,life=.45);R(t)
    return fr
def E_():                                               # follow, because the fix is one weak spot
    field((LX,0));a=Lamp('la');red=mat('rng',(1.,.05,.02),.3,emit=(1,.03,.01),es=2.5);b=np.linspace(0,TAU,60);ring=tubes('ring',[np.stack([.62*np.cos(b),.62*np.sin(b),0*b],1)],[np.full(60,.05)],red,12);light((LX-4,-7,3),(LX,0,.7),500,2.5,(.8,.9,1.))
    R=Rail([(11.36,11.40,(L0+V3(3,-12,4),L0+V3(-40,0,8)),(L0+V3(3,-12,4),L0+V3(-34,0,8)),dict(roll=0.,lens=40)),(11.70,12.45,(L0+V3(4.2,-10.5,4.0),L0+V3(0,0,2.5)),(L0+V3(3.0,-9.4,3.4),L0+V3(0,0,2.3)),dict(roll=.06,lens=40)),(12.82,13.70,(L0+V3(-2.0,-3.6,1.15),L0+V3(0,0,.70)),(L0+V3(-1.2,-2.8,.95),L0+V3(0,0,.66)),dict(roll=-.06,lens=42)),(14.04,14.1,(L0+V3(-1,-2.8,.9),L0+V3(1.,0,.66)),(L0+V3(-1,-2.8,.9),L0+V3(1.,0,.66)),dict(roll=0.,lens=42))])
    def fr(t): a.set();r=spring(12.86,t,.4,14);put(ring,tuple(L0+V3(0,0,GR)),(0,0,0),max(r*(1+.10*math.sin(15*t)),1e-3));show(r>.02,ring);R(t)
    return fr
def F_():                                               # each light stands on a neck with a thin groove
    field((LX,0));a=Lamp('la');light((LX-4,-7,3),(LX,0,.7),500,2.5,(.8,.9,1.));ar=[arrow('af%d'%i,(0,0,0),(-q,0,0),1.0,.20,(1,.80,.10)) for i,q in enumerate((1,-1))]
    R=Rail([(13.80,13.84,(L0+V3(3,-9,2),L0+V3(-3,0,2)),(L0+V3(3,-9,2),L0+V3(-2.5,0,2)),dict(roll=0.,lens=42)),(14.10,14.90,(L0+V3(3.4,-9.4,2.8),L0+V3(0,0,2.1)),(L0+V3(1.6,-7.8,1.9),L0+V3(0,0,1.7)),dict(roll=.05,lens=42)),(15.16,16.10,(L0+V3(-2.2,-4.0,1.2),L0+V3(0,0,.80)),(L0+V3(1.3,-3.6,.95),L0+V3(0,0,.74)),dict(roll=-.05,lens=42)),(16.44,16.5,(L0+V3(1.2,-2.7,.85),L0+V3(3,2,.7)),(L0+V3(1.2,-2.7,.85),L0+V3(3.4,2,.7)),dict(roll=0.,lens=42))])
    def fr(t):
        a.set();k=spring(15.28,t,.4,14)
        for o,q in zip(ar,(1,-1)):put(o,tuple(L0+V3(q*(.36+.05*math.sin(12*t)),-.05,GR)),o.rotation_euler,max(k,1e-3)*.42);show(k>.02,o)
        R(t)
    return fr
class Wind:
    """streaks of air that race past, along +y"""
    def __init__(s,n=70,name='wnd',seed=3): r=np.random.default_rng(seed);s.n=n;s.p=r.uniform(0,1,n);s.x=r.uniform(-7,8,n);s.z=r.uniform(.4,8,n);s.v=r.uniform(.8,1.3,n);v,f=ico(2);s.s=Swarm(name,n,glow(name+'m',(.92,.96,1.),.9,.30),v,f);s.s.o.visible_shadow=False
    def set(s,t,k,sp=60.):
        u=(s.p+t*s.v*sp/60)%1.;C=np.stack([LX+s.x+.3*np.sin(9*u+s.x),-26+60*u,s.z],1);z=k*np.clip(u*6,0,1)*np.clip((1-u)*6,0,1);s.s.set(C,np.stack([.035*z,3.2*z,.035*z],1)+1e-4)
def G_():                                               # strong enough for wind, and jet blast
    field((LX,0));a=Lamp('la');w=Wind();p=Plane(False);du=Smoke('duG',70,(.62,.50,.40),size=4.,a=.035,seed=5,life=.7);gs=bpy.data.objects['grs'];v0=verts(gs).copy();n=len(v0)//4;b0=v0.reshape(n,4,3);ht=(b0[:,:,2]-b0[:,:1,2])
    R=Rail([(16.26,16.30,(L0+V3(4,-9,2),L0+V3(-6,0,2)),(L0+V3(4,-9,2),L0+V3(-5,0,2)),dict(roll=0.,lens=40)),(16.56,17.24,(L0+V3(5.4,-10.5,2.8),L0+V3(0,0,2.5)),(L0+V3(4.0,-9.8,2.5),L0+V3(0,0,2.5)),dict(roll=.06,lens=40)),(17.62,18.50,(L0+V3(-5.5,17.5,3.2),L0+V3(.6,-20,7.0)),(L0+V3(-3.2,14.,2.8),L0+V3(.4,-20,6.2)),dict(roll=-.06,lens=34)),(18.84,18.92,(L0+V3(-6,13,3),L0+V3(-60,-20,8)),(L0+V3(-6,13,3),L0+V3(-66,-20,8)),dict(roll=0.,lens=34))],lambda t:(lambda k:(.05*k*math.sin(61*t),0,.05*k*math.sin(71*t),.006*k*math.sin(53*t)))(S(17.5,17.8,t)))
    def fr(t):
        k=.45*S(16.5,16.8,t)+.55*S(17.4,17.7,t);p.set((LX-56+4,-78,0),fan=40*t);f=ht*k*(1.05+.35*np.sin(14*t+b0[:,:1,0]*.3-b0[:,:1,1]*.22));q=b0.copy();q[:,:,1]+=f*1.2;q[:,:,2]-=np.minimum(f*.75,ht*.85);mesh('grs',q.reshape(-1,3));a.set((0,0,0),Matrix.Rotation(-(.012*k*math.sin(38*t)+.020*k),4,'X'));w.set(t,.6*k+.4*(k>.6),60+60*(k>.6));du.set(t,lambda b:(LX+5*math.sin(b*77),-30+4*math.sin(b*31),.5),on=lambda b:0.,drift=(0,75,3));R(t)
    return fr
H1=20.02
def H_():                                               # but hit it with a plane, and it snaps clean off, and the plane rolls on
    field((LX,0));a=Lamp('la');p=Plane();sp=Sparks('spH',50,6,es=6.,size=.05);tufts('tf2',42,-235,20,45);ch=Dust(60,8,mat('alu',(.80,.81,.84),.22,metal=.9),.09,'chp');du=Smoke('duH',60,(.40,.30,.18),size=6.,a=.13,seed=4)
    def wy(t):                                          # slow motion around the hit
        q=t-H1;return 6.1-(52*q if q<-.12 else -6.24+9*(q+.12) if q<.75 else 1.59+9*(q-.75)+34*(q-.75)**2 if q<1.4 else 21.8+52*(q-1.4))
    R=Rail([(18.66,18.70,(L0+V3(5,-14,4),L0+V3(40,0,6)),(L0+V3(5,-14,4),L0+V3(34,0,6)),dict(roll=0.,lens=36)),(19.0,19.62,(L0+V3(9.5,-21,5.4),L0+V3(-3,10,7.5)),(L0+V3(7.4,-17,4.2),L0+V3(-2,4,5.0)),dict(roll=.06,lens=36)),(19.88,20.72,(L0+V3(4.6,-7.6,2.6),L0+V3(-.4,0,2.1)),(L0+V3(3.6,-7.2,2.0),L0+V3(-.2,-.6,2.0)),dict(roll=-.05,lens=38)),(21.14,22.02,(V3(66,-262,13),V3(-16,-40,33)),(V3(54,-306,11),V3(-18,-90,34)),dict(roll=.05,lens=34)),(22.42,22.5,(V3(54,-306,11),V3(-200,40,20)),(V3(54,-306,11),V3(-215,40,20)),dict(roll=0.,lens=34))],lambda t:(lambda q:(.12*q,0,.14*q,.008*q))(math.exp(-7*max(t-H1,0))*math.sin(50*(t-H1))*(t>H1)))
    def fr(t):
        y=wy(t);p.set((LX-4.6-29,y-18,0),spin=(y-6)/6,fan=30*t);q=max(t-H1,0);T_=q*.62
        if q<=0:a.set()
        else:
            z=5.2*T_*2-13*T_*T_*1.0;z=max(z,-.1);a.set((1.6*T_*3,-9.5*q-3*q*q,z),tumble(T_,8.5,(1,.25,.1)),float(q<.05 or (.10<q<.15)))
        sp.set(L0+V3(0,0,GR),(0,-.5,.5),q*.6,speed=16,g=18,life=.5);ch.set(np.tile(L0+V3(0,0,GR),(60,1)),np.full(60,q*.7),1.,(0,-6,3),1.3,9.);du.set(t,lambda b:(LX-5+5*math.sin(b*91),wy(b)+3,0),drift=(0,14,4));R(t)
    return fr
def I_():                                               # that's why, (first picture again)
    field((LX,0));a=Lamp('la');p=Plane();Lg=[Lamp('l%d'%i,(LX,150*i)) for i in(1,2)];T=CUT[-1]
    R=Rail([(22.26,22.30,(V3(20,-26,12),V3(120,60,30)),(V3(20,-26,12),V3(108,60,30)),dict(roll=0.,lens=30)),(T,T+.45,START[2],START[3],START[4])])
    def fr(t): a.set();far(p,t-T,420,230);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_),CUT)
