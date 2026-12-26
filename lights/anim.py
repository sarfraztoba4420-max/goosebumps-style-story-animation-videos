"""Reel: why the cabin lights go out before a night landing. One connected plane, one camera. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from lights.cabin import *
from lights.bake import sit,lap,run_
from lights.eye import Eye,Retina
from lights.outside import *
from door.anim import Flames
CUT=[0,4.05,6.55,9.15,14.42,16.42,18.72,19.92,20.55,23.62,24.60]
HERO=dict(sex='male',shirt=(.92,.60,.04),haircol=(.10,.045,.018),sleeve='long',eye=(.05,.17,.27),fineeye=True);PAX=['sit%d_%d'%(k,j) for k in range(6) for j in(0,1)]
class Hero:
    """the traveller in the yellow shirt, seat 4 on the aisle"""
    def __init__(s,row=4):s.p=Person('hero',**HERO);s.at=V3(SX[0],row*PITCH,0)+SEAT+V3(0,0,-3.05);s.head=s.at+V3(0,-.6,15.9)
    def sit(s,t,look_=(0,-1,0),turn=0.,nod=0.,hands=None,jaw=0.,smile=0.,lean=0.,brow=0.,spread=0.):
        P=sit(spread);P['neck01']=[((0,0,1),turn*.4),((1,0,0),nod*.4)];P['head']=[((0,0,1),turn*.6),((1,0,0),nod*.6),((0,1,0),2.5*math.sin(1.7*t))];P['spine05']=((1,0,0),4+lean+.8*math.sin(2.1*t));P['spine02']=((0,0,1),turn*.15)
        if jaw:P['jaw']=((1,0,0),jaw)
        H=lap(s.p,*s.at[:2],s.at[2]+3.05);H.update(hands or {});s.p.act(P,s.at,0,H,gaze=look_,extra=s.p.smile(smile) if smile else None);return s
def mask(p):
    """a sleep mask"""
    e=p.h.head['eye.L'];u=np.linspace(-1.35,1.35,60);w=np.linspace(-1,1,16);V=[]
    for a in u:
        for b in w:
            h=.33*(1-.55*max(abs(a)-.55,0)**1.0)*(1-.32*math.exp(-(a/.16)**2)*(b<0));z=e[2]+b*h+.02;d=V3(math.sin(a),-math.cos(a),0);q=p.cast((3*d[0],e[1]+1.0+3*d[1],z),-d);q=(e[1]*V3(0,1,0)+V3(0,1.,z)+d*1.05) if q is None else q[0];V.append(q+d*(.07+.05*(1-b*b)))
    V=np.array(V).reshape(60,16,3)
    for _ in range(6):V[1:-1]=(V[:-2]+2*V[1:-1]+V[2:])/4;V[:,1:-1]=(V[:,:-2]+2*V[:,1:-1]+V[:,2:])/4
    o=mesh(p.n+'mask',V.reshape(-1,3),gridfaces(60,16),mat('maskm',(.30,.07,.42),.5,coat=.3,bump=.2,bscale=20,bdist=.01));m=o.modifiers.new('t','SOLIDIFY');m.thickness=.05;return p.wear(o)
SKIP=((4,0),(4,1));X=(1,0,0);Z=(0,0,1)
def plane(names=PAX,skip=SKIP,density=.86):
    c=Cabin(row0=-2,rows=15);c.fill(names,skip=skip,rows=range(-2,13),density=density);c.near=[c.pas.get((3,j)) for j in range(3)]+[bpy.data.objects['seat3_%d'%j] for j in range(3)];c.near=[o for o in c.near if o];return c
def neighbour():
    n=Person('nb','female',hair='flow',haircol=(.30,.12,.03),shirt=(.10,.45,.42),sleeve='long');mask(n);return n,V3(SX[1],4*PITCH,0)+SEAT+V3(0,0,-3.05)
def asleep(n,na,t):
    b=math.sin(1.9*t);P=sit();P['neck01']=[((0,1,0),-11),(X,-2+1.5*b)];P['head']=[((0,1,0),-13),(X,-3+1.5*b)];P['jaw']=(X,8+4*b);P['spine03']=(X,1.5*b);n.act(P,na,0,lap(n,*na[:2],na[2]+3.05))
def shrug(h,t,t0,k=1.): return {sd:dict(at=h.at+V3(q*2.15,-3.9,13.3+.35*math.sin(9*(t-t0))*math.exp(-3*max(t-t0,0))),x=(q*.62,-.62,.48),z=(q*.1,.55,-.85),pole=(q*.55,.6,-1),curl=(.1,.12,.15,.2),spread=.5,thumb=(.0,.0)) for sd,q in(('L',1),('R',-1))}
def row_lights(c,a,t,d=.035,on=False):
    """strips switch one after another from the far end"""
    n=len(c.strip);k=[S(a+d*(n-1-i),a+d*(n-1-i)+.08,t) for i in range(n)];return k if on else [1-q for q in k]
def A_():                                               # when your plane lands at night, the lights go out. and it's not so you can sleep
    c=plane();h=Hero();n,na=neighbour();hd=h.head;nh=na+V3(.1,-.8,15.6)
    R=Rail([(0,.42,((0,-19,15.2),(0,30,12.5)),((0,-8,15.),(0,30,12.3)),dict(roll=-.05,lens=34)),(.95,1.58,((-.6,17,14.2),(1.6,44,13.2)),((-.5,18.6,14.),(1.8,44,13.2)),dict(roll=.03,lens=34)),
            (1.88,2.34,(hd+V3(-3.6,-9.5,.5),hd+V3(.1,0,-.5)),(hd+V3(-3.2,-8.0,.3),hd+V3(.1,0,-.4)),dict(roll=-.03,lens=45)),(2.62,3.28,(nh+V3(-3.0,-8.4,-.4),nh+V3(0,0,-.5)),(nh+V3(-2.4,-7.0,-.5),nh+V3(0,0,-.4)),dict(roll=.05,lens=45)),(3.56,4.05,(hd+V3(-1.2,-13.2,-.4),hd+V3(.1,0,-2.0)),(hd+V3(-.9,-12.4,-.4),hd+V3(.1,0,-1.9)),dict(roll=-.02,lens=34))])
    def fr(t):
        c.set(1-S(1.3,1.85,t),kk=row_lights(c,1.22,t));show(t<1.66,*c.near);up=S(1.5,1.75,t)*(1-S(2.35,2.6,t));tn=S(2.4,2.7,t);sh=S(3.42,3.7,t)
        h.sit(t,(.25*tn*(1-sh)-.1*up,-1,.36*up),turn=26*tn*(1-sh),nod=-13*up,hands=shrug(h,t,3.6) if t>3.42 else None,smile=.4*sh);asleep(n,na,t);R(t)
    return fr
def C_():                                               # imagine they stayed on, and something goes wrong
    c=plane();h=Hero();n,na=neighbour();hd=h.head;M=people(['scare%d'%k for k in range(6)]);T=5.34;fl=light((40,38,12),(5,34,12),1.,14,(1.,.38,.08));cal={k:o.data for k,o in c.pas.items()};wn=V3(17.8,3*PITCH-2.4,10.6);FL=Flames('wfl',[(x,0,0) for x in np.linspace(-.72,.72,6)],h=3.7,r=.30,seed=3);fo=bpy.data.objects['wfl'];fo.matrix_world=Matrix.Translation((17.70,wn[1],9.05))@Matrix.Rotation(-math.pi/2,4,'Z')
    def jolt(t): a=t-T;return (0,0,0,0) if a<0 else tuple(q*math.exp(-2.6*a) for q in(.55*math.sin(47*a),.2*math.sin(39*a),.8*math.sin(41*a+1),.07*math.sin(31*a)))
    R=Rail([(4.05,4.14,(hd+V3(-.9,-12.4,-.4),hd+V3(.1,0,-1.9)),(hd+V3(-.85,-12.2,-.4),hd+V3(.1,0,-1.9)),dict(roll=-.02,lens=34)),(4.5,5.2,((.4,12,13.6),(-1.2,60,16.4)),((.1,15,13.8),(-.8,60,16.)),dict(roll=.05,lens=30)),
            (5.44,5.86,(wn+V3(-9.0,-4.,1.2),wn+V3(0,.3,0)),(wn+V3(-7.4,-3.2,.8),wn+V3(0,.2,0)),dict(roll=-.08,lens=40)),(6.10,6.55,((.2,6,14.6),(0,44,12.6)),((.1,9.5,14.4),(0,44,12.4)),dict(roll=.07,lens=32))],jolt)
    def fr(t):
        k=S(4.16,4.5,t);bad=t>T+.05;red=.62*(.5+.5*math.sin(15*(t-T)))*S(T+.1,T+.3,t);c.set(k,kk=row_lights(c,4.12,t,.016,True),red=red);show(not 4.05<=t<4.3 and not 5.3<t<6.0,*c.near);f=(.75+.25*math.sin(43*t)*math.sin(29*t))*S(T,T+.06,t)
        e=[q for q in MC['pane'].node_tree.nodes if q.type=='EMISSION'][0];e.inputs[0].default_value=(*lerp(V3(.015,.03,.075),V3(.42,.045,.01),f),1);e.inputs[1].default_value=float(1+.8*f);show(f<.05,c.city.o);show(f>.05,fo);FL.set(t,max(f*1.05,.01));fl.data.energy=float(60000*f)
        for i,(q,o) in enumerate(c.pas.items()):o.data=M['scare%d'%(i%6)] if bad else cal[q]
        H=shrug(h,t,3.6) if t<4.25 else ({sd:dict(at=h.at+V3(q*1.8,-4.2,13.8+.15*math.sin(30*t)),x=(0,-.3,1),z=(0,1,.3),pole=(q,.6,-.7),curl=(.12,.12,.15,.2),spread=.7,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))} if bad else None);h.sit(t,(.3 if bad else 0,-1,0),turn=16 if bad else 0,hands=H,jaw=18 if bad else 0,lean=8 if bad else 0,smile=0 if bad else .4);asleep(n,na,t);R(t)
        if 5.86<t<5.94:                                # the camera swings right through a row here
            e=sc.camera.matrix_world.translation
            for q,o in c.pas.items():show(math.hypot(o.location[0]-e[0],o.location[1]-e[1])>5.5,o)
            show(False,*[bpy.data.objects['seat%d_%d'%(r,q)] for r in(2,3,4) for q in range(3)])
    return fr
def D_():                                               # a full plane must empty in ninety seconds
    c=plane(['scare%d'%k for k in range(6)],skip=(),density=.42);p=Person('hero',**HERO);N=9;M=people(['run%d_%d'%(k,i) for k in range(6) for i in range(8)]);r=np.random.default_rng(4);ph=r.uniform(0,1,N);V_=25.;T0=6.55;y0=58.
    R=Rail([(6.55,6.9,((.1,9.5,14.4),(0,44,12.4)),((.2,8,14.),(0,44,12.)),dict(roll=.07,lens=32)),(7.25,8.15,((-1.6,14,9.),(.6,40,11.8)),((-1.4,-9,8.6),(.4,17,11.8)),dict(roll=-.06,lens=32)),(8.45,9.0,((1.3,-20.,16.6),(-.4,8,12.8)),((1.0,-31.,16.4),(-.3,-2,12.6)),dict(roll=.06,lens=32)),(9.16,9.2,((1.4,-33,16.),(60,-42,14)),((1.4,-33,16.),(66,-42,14)),dict(roll=.1,lens=32))],lambda t:(.10*math.sin(23*t),0,.14*math.sin(31*t),.01*math.sin(19*t)))
    def fr(t):
        c.set(1.,red=.45*(.5+.5*math.sin(15*(t-5.34))));a=(t*2.35)%1;P,H,z=run_(a);y=y0-V_*(t-T0);P['jaw']=(X,12);at=V3(.1+.25*math.sin(5*t),y,z);
        for q in H.values():q['at']=tuple(np.asarray(q['at'])+at)
        p.act(P,at,0,H)
        for i in range(N):yy=y+5.6*(i+1)+.6*math.sin(3*t+i);b=(t*2.3+ph[i])%1;w=run_(int(b*8)/8)[2];inst('rn%d'%i,M['run%d_%d'%((i*5+1)%6,int(b*8))],(.75*(-1)**i+.2*math.sin(4*t+i),yy,0),.10*math.sin(4*t+2*i))
        R(t)
    return fr
class Leap:
    """the traveller jumps out of the door, slides down, and gets up. T: moment of the jump"""
    def __init__(s,T,more=0):s.p=Person('hero',**HERO);s.T=T;s.M=people(['run%d_%d'%(k,i) for k in range(6) for i in(1,3,5,7)]+['scare%d'%k for k in range(6)]);s.more=more
    def way(s,a):
        """(hip place, phase): a = seconds after the jump"""
        if a<.30:u=a/.30;return lerp(V3(0,-19.2,SILL+9.),bed(.16)+UP*1.5,u)+V3(0,0,5.2*u*(1-u)*1.6),'air'
        if a<1.02:u=(a-.30)/.72;return bed(.16+.80*u**1.25)+UP*1.5,'slide'
        return None,'up'
    def set(s,t,hands=None,look_=(0,-1,0),turn=0.,nod=0.,jaw=0.,end=None,smile=0.):
        a=t-s.T;p=s.p;h,k=s.way(max(a,0)) if a>=0 else (V3(0,-19.2+3*a,SILL+9.),'in');wob=math.sin(9*t)
        if k=='in':P,H,z=run_((t*2.3)%1);at=h-V3(0,0,9.)+V3(0,0,z)
        elif k in('air','slide'):
            f=1. if k=='slide' else S(0,.25,a);P={}
            for sd,q in(('L',1),('R',-1)):P['upperleg01.'+sd]=[(X,-52*f-18*(1-f)),(Z,q*4)];P['lowerleg01.'+sd]=(X,6+24*(1-f))
            P['spine05']=(X,8*f);P['jaw']=(X,16);at=h-V3(0,0,9.);H={sd:dict(at=(q*(2.2+2.2*(1-f)),-2.6-1.2*f,12.2+1.8*(1-f)+.3*wob*q),x=(q*.5*(1-f),-1,.35),z=(q*.3,.2,1),pole=(q,.6,-.5),curl=(.1,.1,.15,.2),spread=.6,thumb=(0,0)) for sd,q in(('L',1),('R',-1))}
        else:
            u=S(1.02,1.34,a);P={}
            for sd,q in(('L',1),('R',-1)):P['upperleg01.'+sd]=(X,-62*(1-u)-3*q*math.sin(2.4*t));P['lowerleg01.'+sd]=(X,70*(1-u)+4)
            P['spine05']=(X,24*(1-u)+4);at=lerp(V3(0,-65.5,-3.4),V3(0,-72.,.3),u);H=hands(t) if hands else {}
        P.setdefault('jaw',(X,jaw));P['head']=[(Z,turn),(X,nod)]
        if k=='up' and end:P,H,at=end(t,P,H,at)
        for q in H.values():
            if 'at' in q:q['at']=tuple(np.asarray(q['at'])+at)
        p.act(P,at,0,H,gaze=look_,extra=p.smile(smile) if smile else None);s.at=at
        for i in range(s.more):                                       # the others follow
            b=t-s.T-.62-.62*i
            if b<0:inst('fo%d'%i,s.M['scare%d'%((i*2+1)%6)],(0,-150,-90));show(False,bpy.data.objects['fo%d'%i]);continue
            hh,kk=s.way(b);o=inst('fo%d'%i,s.M['scare%d'%((i*2+1)%6)],(0,0,0));show(kk!='up',o);
            if hh is not None:o.matrix_world=Matrix.Translation(tuple(hh-V3(0,0,5.6)+V3(0,.8,0)))@Matrix.Rotation(.10*math.sin(7*b+i),4,'Z')
        return s
FACE=V3(0,-72.75,16.15)                                 # face of the standing traveller at the end of the slide
def grope(t,v=lambda t:S(10.98,11.2,t)): return {sd:dict(at=(q*(1.6-.1*v(t)+.7*math.sin(3.1*t+q)),-4.6-.9*v(t)-.5*math.sin(4.3*t+2*q),13.6+1.5*v(t)+(1.1-.4*v(t))*math.sin(3.7*t+1.7*q)),x=(-q*.15+.3*math.sin(3.1*t+q),-1,.40),z=(0,.45,1),pole=(q,.5,-.8),curl=(.06,.10,.14,.2),spread=.9,thumb=(0,0)) for sd,q in(('L',1),('R',-1))}
def E_():                                               # you jump into the dark, and you can't see a thing. follow, because the answer is in your eyes
    o=Outside();L=Leap(9.46,2);f=FACE
    R=Rail([(9.10,9.14,((5.8,-45,31),(-60,-46,40)),((5.8,-45,31),(-54,-44,40)),dict(roll=.0,lens=36)),(9.36,9.56,((6.5,-46,30),(0,-19,44)),((6.8,-48,28),(0,-20,43)),dict(roll=.08,lens=36)),(9.84,10.2,((13,-62,24),(0,-31,31)),((11,-78,16),(0,-47,19)),dict(roll=-.10,lens=36)),(10.52,10.98,(f+V3(2.2,-15,-1.6),f+V3(0,0,-2.6)),(f+V3(1.6,-13.4,-1.4),f+V3(0,0,-2.4)),dict(roll=.03,lens=42)),
            (11.24,11.62,(f+V3(.1,-1.75,.75),f+V3(0,-30,-4.4)),(f+V3(.1,-2.05,.75),f+V3(1.4,-30,-4.2)),dict(roll=-.04,lens=24)),(11.96,13.1,(f+V3(-2.6,-9.2,.2),f+V3(0,0,-.25)),(f+V3(-1.6,-7.4,.1),f+V3(.05,0,-.1)),dict(roll=.03,lens=45)),(14.2,14.42,(f+V3(.36,-2.6,.80),f+V3(.34,0,.80)),(f+V3(.35,-2.0,.80),f+V3(.34,0,.80)),dict(roll=0.,lens=50))])
    def fr(t):
        o.set(t,.0);k=S(11.7,12.,t);w=(1-k)*.35*math.sin(3.4*t);L.set(t,grope if t<11.9 else None,(w,-1,0),turn=16*w,jaw=7*(1-k),nod=2*math.sin(2.*t));o.key.data.energy=2500+9500*S(11.6,12.0,t)+2500*S(10.3,10.6,t)*(t<11.2);b=S(10.98,11.2,t)*(1-S(11.62,11.85,t));o.warm.data.energy=13000*(1-.94*b);o.back.data.energy=16000*(1-.9*b);R(t)
    return fr
def G_():                                               # bright light keeps your pupils tiny
    e=Eye()
    R=Rail([(14.42,14.75,((3.,-74,2.),(0,-9,0)),((2.4,-64,1.5),(0,-9,0)),dict(roll=0.,lens=50)),(15.05,16.02,((-5.,-40,1.),(0,-9,0)),((-3.,-34,.4),(0,-9,0)),dict(roll=-.05,lens=50)),(16.42,16.6,((0,-10.4,0),(0,-2,0)),((0,-9.6,0),(0,-2,0)),dict(roll=.12,lens=40))])
    def fr(t):
        k=S(14.72,14.86,t);e.lamp(k);u=S(14.85,15.55,t);e.set(lerp(3.3,1.02,u)+.10*math.sin(16*(t-15.5))*math.exp(-5*max(t-15.5,0))*(t>15.5)+.03*math.sin(5*t),1-.13*S(14.8,14.95,t)*(1-S(15.2,15.6,t)));R(t)
    return fr
def H_():                                               # and night vision takes minutes to wake up
    r=Retina()
    R=Rail([(16.42,16.55,((0,-10,42),(0,3,12)),((0,-11,40),(0,3,12)),dict(roll=.12,lens=40)),(16.95,17.55,((-7,-23,11.5),(0,0,5.6)),((-4.5,-21,10.),(0,0,5.)),dict(roll=-.05,lens=42)),(17.85,18.45,((4.2,-13.5,4.6),(1.0,0,3.4)),((1.,-12.5,4.2),(-.6,0,3.3)),dict(roll=.05,lens=42)),(18.76,18.8,((2.,-12.5,5.),(40,-4,7)),((2,-12.5,5.),(44,-3,7)),dict(roll=0.,lens=42))])
    def fr(t): r.set(t,S(17.0,18.55,t),1-S(16.5,17.0,t));R(t)
    return fr
def I_():                                               # so they dim the lights early
    c=plane();h=Hero();n,na=neighbour();hd=h.head
    R=Rail([(18.66,18.70,((-3.,55,18.4),(60,40,10)),((-3.,54,18.4),(52,36,10)),dict(roll=0.,lens=30)),(18.94,19.42,((-3.6,50,19.2),(1.4,16,9.5)),((-3.2,47.5,18.8),(1.4,16,9.5)),dict(roll=-.06,lens=30)),(19.74,19.93,(hd+V3(-.6,-4.6,.80),hd+V3(.34,-.8,.72)),(hd+V3(.25,-3.0,.80),hd+V3(.38,-.8,.75)),dict(roll=.02,lens=50))])
    def fr(t):
        n_=len(c.strip);kk=[1-S(19.02+.03*i,19.10+.03*i,t) for i in range(n_)];c.set(1-S(19.1,19.6,t),kk=kk);show(t<19.55,*c.near);h.sit(t,(0,-1,.0),nod=-3);asleep(n,na,t);R(t)
    return fr
def M_():                                               # the pupils open wide
    e=Eye()
    R=Rail([(19.92,20.36,((-3.6,-46,1.),(0,-9,0)),((-1.8,-35,.5),(0,-9,0)),dict(roll=.05,lens=50)),(20.7,20.8,((0,-10.2,0),(0,-2,0)),((0,-9.6,0),(0,-2,0)),dict(roll=0.,lens=40))])
    def fr(t): e.lamp(.12);e.set(lerp(1.1,3.5,snap(19.9,20.45,t)),1.+.03*S(20.,20.3,t));R(t)
    return fr
def J_():                                               # now, if you have to run, you can already see the way out
    o=Outside();L=Leap(20.78,4);f=FACE;M=people(['run%d_%d'%(k,i) for k in range(6) for i in range(8)]);r=np.random.default_rng(6);N=11;px=r.uniform(-26,26,N);py=-np.linspace(108,186,N);sp=r.uniform(17,23,N);ph=r.uniform(0,1,N)
    def end(t,P,H,at):
        a=t-22.02
        if a<0:return P,H,at
        P,H,z=run_((t*2.3)%1);return P,H,V3(0,-72-24*max(a-.05,0),z+.3)
    R=Rail([(20.55,20.84,((7.5,-50,31),(0,-19,44)),((7.,-52,29),(0,-20,43)),dict(roll=.08,lens=36)),(21.16,21.5,((13,-62,24),(0,-31,31)),((11,-78,16),(0,-46,19)),dict(roll=-.08,lens=36)),(21.86,22.18,(f+V3(-2.6,-13,-.8),f+V3(0,0,-2.0)),(f+V3(-2.2,-12.,-.8),f+V3(0,-1,-1.9)),dict(roll=.03,lens=42)),(22.52,23.32,((5.,-62,20.5),(-1.,-170,9)),((2.4,-88,18.6),(-1.,-190,11)),dict(roll=-.03,lens=30)),(23.62,23.7,((2.,-118,20),(60,-170,22)),((2,-119,20),(66,-170,22)),dict(roll=0.,lens=30))])
    def fr(t):
        o.set(t,1.);L.set(t,None,(0,-1,.0),jaw=0,end=end,smile=.7*S(21.8,22.0,t))
        for i in range(N):
            y=py[i]-sp[i]*(t-21.5)*.6;b=(t*2.2+ph[i])%1;inst('go%d'%i,M['run%d_%d'%(i%6,int(b*8))],(px[i]*(1-.2*(t-21)),y,.2),.0)
        R(t)
    return fr
def K_():                                               # that's why ... (and the first picture again)
    c=plane();h=Hero();n,na=neighbour()
    R=Rail([(-.99,-.95,((-7.,-39,17),(-50,-20,14)),((-6.8,-38.6,17),(-46,-18,14)),dict(roll=0.,lens=34)),(-.44,0,((0,-30.4,15.2),(0,30,12.6)),((0,-19,15.2),(0,30,12.5)),dict(roll=-.05,lens=34))])
    def fr(t):
        q=t-CUT[-1];c.set(1.);h.sit(q);asleep(n,na,q);R(q,frame=round(t*FPS))
    return fr
if __name__=='__main__': run(dict(A=A_,C=C_,D=D_,E=E_,G=G_,H=H_,I=I_,M=M_,J=J_,K=K_),CUT)
