"""Reel: why new concrete gets cut. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from concrete.parts import *
from rail import Rail as Rail_
import functools;Rail=functools.partial(Rail_,keep=.38)          # short swings: the subject stays in the picture
CUT=[0,3.26,4.80,6.88,8.54,11.66,13.80,15.56,18.74,21.94,22.63]
YB=lambda t:-1.0-1.15*t                                   # where the blade is while he cuts
START=((V3(3.6,-11.0,1.7),V3(.1,2.6,8.4)),(V3(4.4,-11.8,2.0),V3(.2,1.0,7.6)),dict(roll=-.06,lens=26))
def saw_at_work(R,t0=0.,mood=None):
    s=Site();w=Worker();m=Saw();sp=Spray()
    def fr(t):
        q=t-t0;yb=YB(q);s.groove(yb);m.set(yb,q);sp.set(q+3.,yb);w.set(q,V3(0,yb+13.6,0),0,grips(yb),step=2.6*q,lean=9,**(mood(t) if mood else dict(nod=18,gaze=(0,-1,-.45),squint=.25)));R(t)
    return fr
def A_():                                               # this concrete is only hours old, and they're already cutting it
    R=Rail([(0,.95,START[0],START[1],START[2]),(1.36,2.05,(V3(-5.5,-9.5,1.3),V3(-.3,-2.4,.9)),(V3(-4.2,-8.0,.9),V3(-.2,-3.0,.8)),dict(roll=.07,lens=32)),(2.40,2.96,(V3(8.5,-25,13),V3(0,3,5.6)),(V3(7.0,-23,11),V3(0,1,5.8)),dict(roll=-.05,lens=30)),(3.32,3.38,(V3(4,-16,9),V3(40,4,9)),(V3(4,-16,9),V3(46,4,9)),dict(roll=0.,lens=32))],lambda t:(.02*math.sin(61*t),0,.02*math.sin(53*t),.002*math.sin(47*t)))
    return saw_at_work(R)
def B_():                                               # they're not fixing a mistake
    y=YB(4.0)+13.6;h=V3(0,y-.9,16.4)
    R=Rail([(3.16,3.20,(h+V3(-6,-9,0),h+V3(-20,0,0)),(h+V3(-6,-9,0),h+V3(-17,0,0)),dict(roll=0.,lens=40)),(3.50,4.44,(h+V3(-1.4,-9.6,-.4),h+V3(0,0,-.4)),(h+V3(-.6,-8.0,-.2),h+V3(0,0,-.2)),dict(roll=.05,lens=42)),(4.82,4.90,(h+V3(0,-8,-2),h+V3(0,-6,-30)),(h+V3(0,-8,-2),h+V3(0,-6,-36)),dict(roll=0.,lens=40))])
    def mood(t): k=S(3.5,3.7,t);return dict(turn=11*math.sin(9.5*(t-3.55))*k*(1-S(4.35,4.5,t)),nod=12*(1-k),gaze=(0,-1,-.02),grin=.7*S(3.7,4.1,t),wide=.2*k)
    return saw_at_work(R,0.,mood)
def C_():                                               # as concrete dries, it shrinks
    s=Slab();r=np.random.default_rng(6);n=130;px=r.uniform(-15,15,n);py=r.uniform(.3,16,n);pp=r.uniform(0,1,n);dr=Swarm('wdr',n,mat('wat',(.35,.72,1.),.06,coat=1.,emit=(.2,.55,1.),es=.35),sub=3);st=Smoke_('vap',26);ar=[arrow('ai%d'%i,(0,0,0),(-q,0,0),5.2,1.1,(1.,.62,.05)) for i,q in enumerate((-1,1))]
    R=Rail([(4.70,4.74,((0,-50,20),(0,0,42)),((0,-50,20),(0,0,34)),dict(roll=0.,lens=40)),(5.02,5.80,((-15,-56,20),(0,3,-5.5)),((-9,-50,16),(0,2,-5.5)),dict(roll=-.05,lens=40)),(6.08,6.66,((9,-46,9),(0,1,-5.5)),((6,-43,8),(0,1,-6.)),dict(roll=.04,lens=40)),(6.92,7.0,((4,-42,4),(0,0,-46)),((4,-42,4),(0,0,-52)),dict(roll=0.,lens=40))])
    def fr(t):
        k=S(5.85,6.55,t);s.set(t,shrink=1.35*k,wet=1-S(4.8,6.2,t));u=(pp+t*.55)%1.;z=.2+13*u**1.3;dr.set(np.stack([px+.6*np.sin(5*u+px),py,z],1),r_z*np.clip(u*8,0,1)*np.clip((1-u)*2.4,0,1)*(1-.5*k));st.set(t)
        for o,q in zip(ar,(-1,1)):put(o,(q*(19.2-2.6*k+.35*math.sin(9*t)),-1.,-6.),o.rotation_euler,max(spring(5.9,t,.45,13)*(t>5.9),1e-3));show(t>5.9,o)
        R(t)
    r_z=r.uniform(.12,.34,n);return fr
class Smoke_:
    """thin vapour that rises from the top"""
    def __init__(s,name,n): r=np.random.default_rng(4);s.n=n;s.p=r.uniform(0,1,n);s.x=r.uniform(-14,14,n);s.y=r.uniform(1,16,n);v,f=ico(4);v=v*(1+.4*(n3(v+3,2.,4)-.47))[:,None];s.s=Swarm(name,n,smoke(name+'m',(.92,.96,1.),.045,1.7,.5),v,f);s.s.o.visible_shadow=False
    def set(s,t): u=(s.p+t*.4)%1.;s.s.set(np.stack([s.x+1.5*np.sin(3*u+s.x),s.y,1+13*u],1),(1.6+3.2*u)*np.clip((1-u)*2,0,1)*np.clip(u*6,0,1)+1e-4)
def D_():                                               # but the ground holds on to it
    s=Slab();ar=[arrow('ao%d'%i,(0,0,0),(q,0,0),4.2,.95,c) for i,(q,c) in enumerate(((1,(1.,.62,.05)),(-1,(1.,.62,.05)),(-1,(1.,.08,.04)),(1,(1.,.08,.04))))];pl=[(-11,-6.6),(11,-6.6),(-6.,-14.6),(6.,-14.6)]
    R=Rail([(6.78,6.82,((-4,-40,0),(0,0,30)),((-4,-40,0),(0,0,23)),dict(roll=0.,lens=40)),(7.12,8.26,((-7,-31,-8.0),(0,0,-11.3)),((2.5,-28,-8.8),(0,0,-11.3)),dict(roll=.05,lens=40)),(8.56,8.64,((2,-30,-6),(40,0,-8)),((2,-30,-6),(47,0,-8)),dict(roll=0.,lens=40))])
    def fr(t):
        p=.5+.5*math.sin(15*t);s.set(t,shrink=1.35+.30*p,shear=1.)
        for i,(o,(x,z)) in enumerate(zip(ar,pl)):k=spring(7.05+.35*(i>1),t,.45,13)*(t>7.05+.35*(i>1));put(o,(x+(1 if i%2==0 else -1)*(.5*p)*(1 if i<2 else -1),-1.3,z),o.rotation_euler,max(k,1e-3)*(1 if i<2 else .85));show(k>.01,o)
        R(t)
    return fr
PA=[(-1.5,-15),(-3.2,-9),(.6,-3),(-1.8,4),(2.6,10),(-.6,18),(3.5,28),(0,40),(4,60)];PB=[(-3.2,-9),(-6.5,-6.4),(-11,-7.6)];PC=[(2.6,10),(6.2,8.2),(8.2,3),(11,1.6)];PD=[(-1.8,4),(-6.,7.5),(-11,6.2)]
def E_():                                               # so it pulls itself apart, and cracks wherever it wants
    s=Slab();R1=Rail([(8.44,8.48,((-6,-36,2),(-44,0,-4)),((-6,-36,2),(-38,0,-4)),dict(roll=0.,lens=40)),(8.74,9.34,((-5,-40,6),(0,0,-6)),((-1,-34,3),(0,0,-6)),dict(roll=-.05,lens=40)),(9.72,9.80,((0,-20,12),(0,20,-16)),((0,-16,14),(0,20,-18)),dict(roll=0.,lens=40))]);fr1=None
    def fr(t):
        k=snap(8.80,9.15,t);s.set(t,shrink=1.35+.7*k,shear=1.,crack=k,op=.62*k+.03*math.sin(20*t)*k,d=0.);R1(t)
    return fr
def F_():                                               # the crack runs over the slab (cracks wherever it wants) ... follow
    s=Site();s.groove();w=Worker();C=[Crack('ca',PA,1,.17),Crack('cb',PB,2,.12),Crack('cc',PC,3,.13),Crack('cd',PD,4,.12)];at=V3(1.0,14.5,0);h=at+V3(0,-1.,16.4);d=Dust(70,3,mat('slum',(.52,.52,.50),.35,coat=.4),.10,'cdu')
    R=Rail([(9.60,9.64,(V3(-3,-27,16),V3(0,-10,-12)),(V3(-3,-27,16),V3(0,-10,-8)),dict(roll=0.,lens=30)),(9.92,10.62,(V3(-6.,-25,13),V3(-.6,-4,-.5)),(V3(-3,-20,11),V3(-.4,1,.5)),dict(roll=-.06,lens=30)),(10.98,11.44,(V3(5.5,-8,5.),V3(.6,9,6.5)),(V3(4.6,-5,5.5),V3(.7,11,7.5)),dict(roll=.05,lens=30)),(11.84,12.70,(h+V3(-2.2,-12,-1.4),h+V3(0,0,-1.5)),(h+V3(-1.2,-9.6,-.6),h+V3(0,0,-1.0)),dict(roll=-.04,lens=40)),(13.02,13.60,(V3(3.4,-9,2.6),V3(1.0,13,6.6)),(V3(2.6,-6,2.2),V3(1.,14,7.0)),dict(roll=.05,lens=30)),(13.86,13.94,(V3(2,-2,3),V3(40,20,4)),(V3(2,-2,3),V3(47,20,4)),dict(roll=0.,lens=30))])
    def fr(t):
        k=.12+.30*S(9.6,10.3,t)+.16*S(10.6,11.3,t)+.42*S(12.7,13.6,t);p=C[0].set(k,1.);C[1].set(S(9.9,10.5,t));C[2].set(S(10.9,11.5,t));C[3].set(S(10.2,10.8,t));a=S(10.55,10.85,t)*(1-S(11.65,11.95,t));b=S(11.85,12.1,t);sh=.12*math.sin(17*t)*a
        H={sd:dict(at=h+V3(q*lerp(1.75,3.6,b),lerp(-.2,-1.9,b),lerp(.75,-3.6+.25*S(12.0,12.2,t),b)+sh),x=(-q*lerp(.75,-.55,b),lerp(.15,-.6,b),lerp(.65,.25,b)),z=(q*lerp(.6,.1,b),lerp(.3,.2,b),lerp(.6,-.95,b)),pole=(q,.2,-.5),curl=(.15,.18,.22,.26),thumb=(.2,.1),spread=.2) for sd,q in(('R',-1),('L',1))} if a+b>.02 else {}
        w.set(t,at,0,H,nod=lerp(22,4,b)-6*S(12.0,12.3,t)*(1-S(12.6,12.8,t))+20*S(12.75,13.,t),gaze=lerp(lerp(V3(-.05,-1,-.6),V3(0,-1,-.02),b),V3(0,-1,-.7),S(12.75,13.,t)),jaw=14*a+4*b,pain=.9*a+.5*b,wide=.5*a,tilt=-7*b);q=np.linspace(0,1,70);i=(np.clip(k-.10*q,0,1)*699).astype(int);d.set(np.c_[C[0].c[i],0*q+.1],q*.8,.8,(0,0,1.6),.5,2.);R(t)
    return fr
def G_():                                               # you can only tell it where to go
    s=Site();w=Worker();at=V3(2.7,-2.0,0);ln=mat('chk',(.02,.16,.85),.8,emit=(.02,.2,1.),es=.25);r=np.random.default_rng(2);y=np.linspace(Y0+.1,60,900);wd=.10*(.7+.6*vnoise(y*3+60,0*y+3,3));pd=Dust(80,6,mat('chkd',(.10,.35,1.),.8),.12,'chd')
    R=Rail([(13.70,13.74,(V3(-6,-22,8),V3(-50,0,5)),(V3(-6,-22,8),V3(-43,0,5)),dict(roll=0.,lens=30)),(14.02,14.62,(V3(-6.5,-24,9),V3(.8,-3,6.8)),(V3(-5,-21,7.5),V3(.8,-3,6.4)),dict(roll=.05,lens=30)),(14.92,15.36,(V3(-1.6,-19.5,3.4),V3(0,2,.6)),(V3(-.9,-18.5,2.8),V3(0,2,.6)),dict(roll=-.05,lens=30)),(15.62,15.70,(V3(0,-19,3),V3(0,-12,-20)),(V3(0,-19,3),V3(0,-12,-24)),dict(roll=0.,lens=30))])
    def fr(t):
        s.groove();e=S(14.25,15.05,t);yy=np.minimum(y,lerp(Y0+.1,60,e));n=len(y);mesh('chl',np.r_[np.c_[-wd,yy,0*y+.045],np.c_[wd,yy,0*y+.045]],[(i,n+i,n+i+1,i+1) for i in range(n-1)],ln);show(e>.003,bpy.data.objects['chl']);a=S(13.85,14.1,t);p=V3(.2,-7.2,5.2+.15*math.sin(9*t));H={'R':dict(at=lerp(V3(.5,-3.4,8.),p,a),x=(-.35,-.72,-.75),z=(-.2,-.7,.6),pole=(-.8,.5,-.4),curl=(.03,.80,.86,.9),thumb=(.7,.7))}
        w.set(t,at,.25,H,nod=16*a,turn=-14*a,gaze=lerp(V3(0,-1,0),V3(-.25,-1,-.55),a*(1-S(14.7,14.9,t))),grin=.5*a,lean=7*a);pd.set(np.stack([.3*r0,np.linspace(Y0,10,80),0*r0+.1],1),t-14.3-.0*r0-np.linspace(0,.2,80),.6,(0,0,2.),.5,2.);R(t)
    r0=r.normal(0,1,80);return fr
class Disc:
    """the blade, at the scale of the block"""
    def __init__(s):
        n=20;pts=[]
        for i in range(n):
            a0,a1=TAU*i/n,TAU*(i+.86)/n;pts+=[(17*math.cos(a),17*math.sin(a)) for a in np.linspace(a0,a1,8)]+[(15.2*math.cos(a1),15.2*math.sin(a1)),(15.2*math.cos(TAU*(i+1)/n),15.2*math.sin(TAU*(i+1)/n))]
        a=extrude('disc',[pts],.34,mat('bld2',(.55,.60,.68),.32,metal=.35,coat=.5,bump=.1,bscale=20,bdist=.01),.03);h=lathe('dhub',[(0,-1.3),(5,-1.3),(5,1.3),(0,1.3)],mat('sawb',(.03,.03,.035),.45,coat=.3),50);d=[ball('dd%d'%i,(9.5*math.cos(i*TAU/3),9.5*math.sin(i*TAU/3),0),(1.3,1.3,.35),mat('dtm',ORG,.3),3) for i in range(3)];s.g=group('discg',[a,h]+d)
    def set(s,t,y,z): s.g.matrix_world=Matrix.Translation((0,y,z))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(-13*t,4,'Z')
def H_():                                               # one cut, a quarter of the way down, makes the weakest line
    s=Slab();D=Disc();ym=mat('mk',(1.,.72,.02),.3,emit=(1.,.65,.02),es=.6);wm=mat('mkw',(.95,.95,.95),.4);T=[bx('tk%d'%i,(-6.2,-3.8),(-.7,-.45),(-3*i-.10,-3*i+.10),wm if i>1 else ym,.03) for i in range(5)];bar=bx('br',(-.28,.28),(-.75,-.45),(-1.5,1.5),ym,.05);b2=bx('br2',(-.18,.18),(-.7,-.45),(-4.5,4.5),wm,.05);sp=Dust(110,5,mat('slum',(.52,.52,.50),.35,coat=.4),.22,'cd');r=np.random.default_rng(3);yy=r.uniform(-.5,9,110);ph=r.uniform(0,1,110);ar=arrow('dn',(0,0,0),(0,0,-1),4.2,1.,(1,.10,.04))
    R=Rail([(15.46,15.50,((8,-34,14),(0,0,46)),((8,-34,14),(0,0,38)),dict(roll=0.,lens=40)),(15.78,16.36,((15,-38,13),(0,2,2.5)),((11,-33,9),(0,1,-1.)),dict(roll=.06,lens=40)),(16.70,17.30,((-7,-31,1.5),(-1.6,0,-5.2)),((-4,-29,.5),(-1.6,0,-5.6)),dict(roll=-.04,lens=40)),(17.66,18.42,((4.6,-14,3.2),(0,0,-2.6)),((2.0,-11.5,1.6),(0,0,-3.2)),dict(roll=.05,lens=40)),(18.76,18.84,((2,-13,2),(0,0,-34)),((2,-13,2),(0,0,-39)),dict(roll=0.,lens=40))],lambda t:(lambda k:(.10*k*math.sin(61*t),0,.10*k*math.sin(53*t),0.))(S(15.8,15.9,t)*(1-S(16.5,16.6,t))))
    def fr(t):
        k=S(15.75,16.15,t);o=S(16.42,16.95,t);z=lerp(26,14,k)+34*o**2;D.set(t,3.5,z);show(z<40,D.g,*D.g.children);d=3.*k;s.set(t,d=d);u=(ph+t*2.2)%1.;sp.set(np.stack([.2*np.sign(ph-.5),yy,0*yy+.1],1),u*.7*(k>.3)*(o<.4)-(k<=.3)*1.-(o>=.4)*1.,.7,(0,-1.5,14),3.,24.)
        for i,q in enumerate(T):a=spring(16.62+.09*i,t,.5,14)*(t>16.62);q.scale=(max(a,1e-3),1,1);show(a>.01,q)
        a=S(16.62,16.95,t);put(bar,(-5.,-.6,-1.5),(0,0,0),1.);bar.scale=(1,1,max(a,1e-3));show(a>.01,bar);a=S(16.8,17.15,t);put(b2,(-5.,-.58,-7.5),(0,0,0),1.);b2.scale=(1,1,max(a,1e-3));show(a>.01,b2);k=spring(17.62,t,.45,13)*(t>17.62);put(ar,(1.9*0,-1.4,-3.3+.3*math.sin(11*t)),ar.rotation_euler,max(k,1e-3)*.55);show(False,ar);R(t)
    return fr
def I_():                                               # so the crack forms right there, hidden at the bottom of the groove
    s=Slab();b=np.linspace(0,TAU,60);ring=tubes('ring',[np.stack([1.25*np.cos(b),0*b,1.25*np.sin(b)],1)],[np.full(60,.11)],mat('rng',(1.,.05,.02),.3,emit=(1,.03,.01),es=2.5),12)
    R=Rail([(18.64,18.68,((-3,-34,4),(0,0,26)),((-3,-34,4),(0,0,20)),dict(roll=0.,lens=40)),(18.98,19.95,((-9,-34,4),(0,0,-6)),((-3.4,-28,1.),(0,0,-6.4)),dict(roll=-.05,lens=40)),(20.34,20.90,((3.8,-11,3.4),(0,0,-2.6)),((2.4,-9.4,2.4),(0,0,-3.0)),dict(roll=.05,lens=40)),(21.20,21.72,((6.5,-9,17),(0,7,-1.)),((3.0,-7,13),(0,6,-2.)),dict(roll=-.05,lens=40)),(21.98,22.06,((2,-7,10),(44,6,0)),((2,-7,10),(51,6,0)),dict(roll=0.,lens=40))])
    def fr(t):
        k=snap(19.02,19.40,t);s.set(t,d=3.,crack=k,op=.26*k+.012*math.sin(18*t)*k,shrink=.5*k);q=spring(20.42,t,.4,14)*(1-S(21.0,21.15,t));put(ring,(0,-.6,-3.3),(0,0,0),max(q*(1+.10*math.sin(15*t)),1e-3));show(q>.02,ring);R(t)
    return fr
def J_():                                               # that's why, (first picture again)
    T=CUT[-1];R=Rail([(21.80,21.84,(V3(3,-16,9),V3(-44,4,9)),(V3(3,-16,9),V3(-38,4,9)),dict(roll=0.,lens=30)),(T,T+.95,START[0],START[1],START[2])],lambda t:(.02*math.sin(61*(t-T)),0,.02*math.sin(53*(t-T)),.002*math.sin(47*(t-T))));return saw_at_work(R,T)
CUT=[0,3.26,4.80,6.88,8.54,9.66,13.80,15.56,18.74,21.94,22.63]
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_),CUT)
