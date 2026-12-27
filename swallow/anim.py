"""Reel: why you don't choke when you swallow. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from swallow.parts import *
from rail import Rail as Rail_
import functools;Rail=functools.partial(Rail_,keep=.38)          # short swings: the subject stays in the picture
CUT=[0,3.56,4.22,7.20,8.78,10.58,12.74,14.28,15.94,18.62,21.40,23.16,24.41]
END=CUT[-1];SHUT=lambda k:dict(soft=k,lift=k,flap=k,cords=k,ues=k)
START=(((-3.6,-27,2.2),(-1.9,0,-2.2)),((-2.6,-22.5,.9),(-1.3,0,-2.8)),dict(roll=-.05,lens=40))
def swallow_state(u):
    """the whole swallow in one number: 0 food on the tongue ... 1 food far down"""
    q=pathpt(u);k=S(.12,.27,u);return dict(push=S(.0,.10,u),base=S(.17,.36,u)*(1-S(.74,.9,u)),food=q,**SHUT(k*(1-S(.80,.97,u))))
def ring_(n,r=.9,th=.09): b=np.linspace(0,TAU,60);return tubes(n,[np.stack([r*np.cos(b),0*b,r*np.sin(b)],1)],[np.full(60,th)],mat('rng',(1.,.80,.05),.3,emit=(1,.70,.02),es=1.6),12)
def A_():                                               # every bite you swallow slides right over the hole to your lungs
    s=Section((-8.2,6.5,-13,6.0));R=Rail([(0,.90,START[0],START[1],START[2]),(1.30,2.24,((5.4,-10,-1.6),(2.4,0,-4.6)),((3.6,-9.0,-3.6),(2.1,0,-6.0)),dict(roll=.05,lens=40)),(2.62,3.30,((-.4,-11,-5.4),(1.7,0,-8.4)),((.6,-9.6,-6.8),(1.6,0,-9.4)),dict(roll=-.05,lens=40)),(3.62,3.70,((1,-10,-7),(1.6,0,-24)),((1,-10,-7),(1.6,0,-27)),dict(roll=0.,lens=40))])
    def fr(t):
        u=lerp(0.,.055,S(.0,.8,t))+.10*S(.75,1.25,t)+.36*S(1.2,2.45,t)+.45*S(2.4,3.3,t);s.set(red=.35*S(1.9,2.3,t)+.5*S(2.4,2.7,t)*(.6+.4*math.sin(13*t)),**swallow_state(u));R(t)
    return fr
def B_():                                               # one mistake
    s=Section((-2.5,6.0,-11.,-1.));R=Rail([(3.46,3.50,((3,-13,0),(2.2,0,12)),((3,-13,0),(2.2,0,8)),dict(roll=0.,lens=40)),(3.72,4.10,((4.6,-10,-3.2),(2.0,0,-5.6)),((3.4,-8.2,-4.6),(1.9,0,-6.6)),dict(roll=.07,lens=40)),(4.28,4.36,((3,-9,-5),(22,0,-6)),((3,-9,-5),(26,0,-6)),dict(roll=0.,lens=40))],lambda t:(lambda k:(.05*k*math.sin(61*t),0,.05*k*math.sin(53*t),0.))(math.exp(-7*max(t-3.98,0))*(t>3.98)))
    def fr(t): k=S(3.60,4.0,t);s.set(push=1,base=.35,food=tuple(WRONG(k)),r=lerp(.74,.62,k),red=.5+.4*math.sin(17*t));R(t)
    return fr
def C_():                                               # and you choke. So why don't you? Look inside your throat
    s=Diner();p=s.p;at=V3(0,0,0);h=V3(0,-.9,16.4);bg=burger('bg',1.5);bx_('tbl',(-16,16),(-7.5,-1.9),(8.6,9.1),mat('tblm',(.95,.92,.86),.25,coat=.8),.12);pl=lathe('pl',[(0,0),(1.0,0),(1.6,.18),(1.65,.24),(1.0,.08),(0,.08)],mat('plm',(.20,.55,.62),.2,coat=.9),60);pl.location=(-2.4,-4.4,9.12);bg.location=(-2.4,-4.4,9.2)
    R=Rail(keep=(.38,1.),st=[(4.12,4.16,(h+V3(-3,-11,0),h+V3(-20,0,0)),(h+V3(-3,-11,0),h+V3(-16,0,0)),dict(roll=0.,lens=40)),(4.40,4.98,(h+V3(-1.8,-10.4,.5),h+V3(0,0,-1.0)),(h+V3(-1.,-8.6,.3),h+V3(0,0,-.8)),dict(roll=.07,lens=40)),(5.30,5.88,(h+V3(2.4,-15,.6),h+V3(0,0,-1.5)),(h+V3(1.5,-13.4,.4),h+V3(0,0,-1.4)),dict(roll=-.05,lens=40)),(6.20,6.62,(h+V3(.3,-6.0,.0),h+V3(0,0,-.35)),(h+V3(.1,-4.4,-.1),h+V3(0,0,-.5)),dict(roll=.03,lens=40)),(7.14,7.22,(h+V3(0,-1.5,-.30),h+V3(0,2,-.42)),(h+V3(0,-1.2,-.30),h+V3(0,2,-.42)),dict(roll=0.,lens=30))],shake=lambda t:(lambda k:(.05*k*math.sin(41*t),0,.04*k*math.sin(37*t),.004*k*math.sin(33*t)))(S(4.3,4.4,t)*(1-S(5.0,5.2,t))))
    def fr(t):
        k=1-S(5.02,5.35,t);o=S(6.15,6.6,t);sh=math.sin(23*t)*k
        H={sd:dict(at=lerp(V3(q*3.1,-2.3,14.2+.25*S(5.35,5.55,t)*(1-S(5.8,6.0,t))),V3(q*.80,-1.55,14.40+.05*sh),k),x=(-q*lerp(-.55,.75,k),lerp(-.6,-.10,k),lerp(.3,.45,k)),z=(q*lerp(.1,.35,k),lerp(.25,.9,k),lerp(-.95,-.35,k)),pole=(q*1.,-.1,-.7),curl=(lerp(.2,.55,k),lerp(.24,.6,k),lerp(.28,.65,k),lerp(.3,.7,k)),thumb=(.3,.3)) for sd,q in(('R',-1),('L',1))}
        if o>.0:H={sd:dict(H[sd],at=H[sd]['at']+V3(0,-.2,-3.6*o)) for sd in H}
        P={'spine05':(X,3+4*k+.8*math.sin(2*t)),'neck01':[(X,8*k-5*o)],'head':[(X,5*k-9*o+3*sh*.5),(Z,-7*(1-k)*(1-o)),(Y,8*S(5.3,5.5,t)*(1-o))],'jaw':(X,13*k+26*o)};P,e=p.mood(P=P,pain=.9*k,wide=.8*k+.35*(1-k),squint=0.);p.act(P,at,0.,H,gaze=(0,-1,-.02),extra=e);R(t)
    return fr
def E_():                                               # your tongue pushes the food back
    s=Section((-7.2,5.5,-8.,4.));R=Rail([(7.10,7.14,((-3,-9,-1),(-3,0,-1)),((-3,-10,-1),(-2.6,0,-1)),dict(roll=0.,lens=40)),(7.36,8.42,((-5.0,-13.5,1.2),(-1.2,0,-1.6)),((-1.8,-11.5,.2),(.5,0,-1.9)),dict(roll=.05,lens=40)),(8.84,8.92,((0,-12,0),(0,0,18)),((0,-12,0),(0,0,22)),dict(roll=0.,lens=40))])
    def fr(t): u=.085*S(7.3,7.7,t)+.105*S(7.7,8.25,t)+.10*S(8.2,8.8,t);s.set(**swallow_state(u));R(t)
    return fr
def F_():                                               # and for about a second, you stop breathing
    s=Section((-8.2,6.,-12,5.));b=Breath();bar=[tubes('stp%d'%i,[np.array([(-.62,0,q*.62),(.62,0,-q*.62)],float)],[np.full(2,.17)],mat('rng',(1.,.80,.05),.3,emit=(1,.70,.02),es=1.6),14) for i,q in enumerate((1,-1))]
    R=Rail([(8.68,8.72,((-2,-19,2),(-1,0,-22)),((-2,-19,2),(-1,0,-17)),dict(roll=0.,lens=40)),(8.98,9.72,((-4.5,-25,3.0),(-1.9,0,-1.8)),((-2.8,-22,1.6),(-1.2,0,-2.4)),dict(roll=-.05,lens=40)),(10.02,10.40,((3.4,-11,-2),(1.6,0,-3.6)),((3.0,-10,-2.6),(1.6,0,-4.0)),dict(roll=.05,lens=40)),(10.64,10.72,((2,-11,-2),(24,0,-4)),((2,-11,-2),(28,0,-4)),dict(roll=0.,lens=40))])
    def fr(t):
        k=S(9.52,9.82,t);s.set(push=.8,base=.0,**SHUT(k));b.set(.55*(t if t<9.5 else 9.5+.12*(1-math.exp(-(t-9.5)/.12))),1-.65*S(9.9,10.3,t),k*.0)
        a=spring(9.86,t,.4,14)*(t>9.86)
        for o in bar:put(o,(1.35,-.75,-6.0),(0,0,0),max(a,1e-3));show(a>.01,o)
        R(t)
    return fr
def G_():                                               # follow, because three things shut at once
    s=Section((-3.,6.,-12,-.5));q=[ring_('r%d'%i,r) for i,r in enumerate((1.75,.95,.75))];R=Rail([(10.48,10.52,((3,-13,-4),(-24,0,-5)),((3,-13,-4),(-19,0,-5)),dict(roll=0.,lens=40)),(10.80,11.70,((5.0,-14,-2.4),(1.9,0,-5.9)),((3.6,-12.6,-3.4),(1.8,0,-6.2)),dict(roll=.05,lens=40)),(11.96,12.56,((-.6,-11.4,-4.4),(1.8,0,-6.3)),((.4,-10.6,-4.9),(1.8,0,-6.4)),dict(roll=-.05,lens=40)),(12.80,12.88,((1,-11,-5),(1.6,0,14)),((1,-11,-5),(1.6,0,18)),dict(roll=0.,lens=40))])
    def fr(t):
        k=S(11.80,12.15,t)*(1-S(12.45,12.7,t));s.set(push=.8,**SHUT(k));L=V3(-.75*k,0,1.7*k)
        for i,(o,p,t0) in enumerate(zip(q,((1.6,-.5,-8.3),(1.9,-.6,-5.6),(1.55,-.7,-8.2)),(11.06,11.30,11.52))):
            a=spring(t0,t,.4,14)*(t>t0);c=V3(*p)+L
            if i==1:c=V3(*(lerp(V3(1.75,-.6,-5.75),V3(1.5,-.6,-5.0),k)))
            put(o,c,(0,0,0),max(a*(1+.05*math.sin(14*t+i)),1e-3));show(a>.01,o)
        R(t)
    return fr
def H_():                                               # your voice box jumps up
    s=Section((-2.2,5.6,-12.5,-2.));up=arrow('up',(0,0,0),(0,0,1),3.0,.75,(1.,.62,.05));R=Rail([(12.64,12.68,((2,-12,-6),(1.6,0,-26)),((2,-12,-6),(1.6,0,-22)),dict(roll=0.,lens=40)),(12.92,13.32,((-2.6,-12.5,-7.4),(1.3,0,-7.4)),((-2.2,-12,-7.2),(1.3,0,-7.3)),dict(roll=-.05,lens=40)),(13.60,14.10,((-1.4,-10.8,-5.6),(1.2,0,-6.2)),((-.6,-10,-5.2),(1.2,0,-6.1)),dict(roll=.04,lens=40)),(14.34,14.42,((1,-10,-5),(23,0,-6)),((1,-10,-5),(27,0,-6)),dict(roll=0.,lens=40))])
    def fr(t):
        k=S(13.34,13.66,t);k=k+.06*math.sin(26*(t-13.66))*math.exp(-7*max(t-13.66,0))*(t>13.66);s.set(push=.8,lift=k,flap=.28*k);a=spring(13.02,t,.4,13)*(t>13.02);put(up,(-1.7,-.9,-9.6+1.7*k+.15*math.sin(9*t)),up.rotation_euler,max(a,1e-3));show(a>.01,up);R(t)
    return fr
def I_():                                               # a flap folds down over it
    s=Section((-1.4,4.8,-9.,-2.));R=Rail([(14.18,14.22,((3,-10,-4),(-20,0,-5)),((3,-10,-4),(-16,0,-5)),dict(roll=0.,lens=40)),(14.48,14.80,((4.4,-7.8,-2.4),(1.75,0,-4.5)),((3.8,-7.2,-2.6),(1.75,0,-4.5)),dict(roll=.06,lens=40)),(15.10,15.76,((.2,-7.2,-2.8),(1.7,0,-4.9)),((.9,-6.6,-3.2),(1.75,0,-5.0)),dict(roll=-.05,lens=40)),(16.00,16.08,((1,-7,-3),(1.7,0,-20)),((1,-7,-3),(1.7,0,-24)),dict(roll=0.,lens=40))])
    def fr(t): k=S(14.58,15.02,t);k=k+.05*math.sin(24*(t-15.02))*math.exp(-7*max(t-15.02,0))*(t>15.02);s.set(push=.8,lift=1.,flap=k);R(t)
    return fr
def J_():                                               # and below that, your vocal cords squeeze closed
    s=Glottis();R=Rail([(15.84,15.88,((0,-1,14),(0,12,-1)),((0,-1,13),(0,9,-1)),dict(roll=0.,lens=40)),(16.16,17.10,((.8,-2.6,9.0),(0,.12,-1.)),((-.5,-1.9,7.4),(0,.08,-1.)),dict(roll=.10,lens=40)),(17.44,18.36,((-.7,-2.0,6.0),(0,.0,-1.)),((.4,-1.4,5.0),(0,-.02,-1.)),dict(roll=-.08,lens=40)),(18.68,18.76,((0,-1,6),(0,-9,-1)),((0,-1,6),(0,-12,-1)),dict(roll=0.,lens=40))])
    def fr(t): k=S(17.36,17.92,t);s.set(np.clip(k+.02*math.sin(5*t)*(1-k),0,1),t);R(t)
    return fr
def K_():                                               # so the food slides past, into the pipe behind
    s=Section((-2.8,5.8,-17.,.5),(330,900));R=Rail([(18.52,18.56,((3,-11,-2),(2,0,16)),((3,-11,-2),(2,0,12)),dict(roll=0.,lens=40)),(18.80,19.30,((4.8,-9.6,-1.4),(2.2,0,-4.0)),((4.6,-9,-2.6),(2.3,0,-5.2)),dict(roll=.05,lens=40)),(19.68,20.10,((-.8,-9,-5.6),(2.5,0,-6.8)),((-.2,-8.6,-6.4),(2.6,0,-7.6)),dict(roll=-.05,lens=40)),(20.45,21.12,((5.0,-9.6,-8.4),(2.6,0,-10.4)),((4.4,-9.2,-9.6),(2.6,0,-11.6)),dict(roll=.04,lens=40)),(21.46,21.54,((3,-9,-10),(2.4,0,10)),((3,-9,-10),(2.4,0,14)),dict(roll=0.,lens=40))])
    def fr(t): u=.24+.09*S(18.6,19.1,t)+.12*S(19.0,19.75,t)+.13*S(19.7,20.4,t)+.21*S(20.3,21.4,t);d=swallow_state(u);d.update(SHUT(1.),base=S(18.7,19.3,t));s.set(**d);R(t)
    return fr
def L_():                                               # then it all opens, and you breathe
    s=Section((-8.2,6.,-13,5.));b=Breath();R=Rail([(21.30,21.34,((2,-12,-4),(1.8,0,-26)),((2,-12,-4),(1.8,0,-21)),dict(roll=0.,lens=40)),(21.62,22.02,((4.2,-11.4,-3.2),(1.7,0,-6.0)),((3.6,-11.,-3.6),(1.7,0,-6.2)),dict(roll=.05,lens=40)),(22.40,22.96,((-4.6,-25,2.8),(-1.8,0,-2.2)),((-3.2,-23,1.8),(-1.5,0,-2.6)),dict(roll=-.05,lens=40)),(23.22,23.30,((-2,-17,1),(26,0,-3)),((-2,-17,1),(31,0,-3)),dict(roll=0.,lens=40))])
    def fr(t): k=1-S(21.62,21.95,t);s.set(push=.6*(1-S(21.7,22.,t)),**SHUT(k));b.set(.62*max(t-21.75,0)+.2,S(21.75,22.05,t));R(t)
    return fr
def M_():                                               # it's wild, because, (first picture again)
    s=Section((-8.2,6.5,-13,6.0));R=Rail([(23.06,23.10,((-2,-19,1),(-28,0,-3)),((-2,-19,1),(-22,0,-3)),dict(roll=0.,lens=40)),(23.44,23.86,((1.4,-24,2.8),(-1.8,0,-2.0)),((.4,-25,2.6),(-1.8,0,-2.1)),dict(roll=.04,lens=40)),(END,END+.9,START[0],START[1],START[2])])
    def fr(t): s.set(**swallow_state(0.));R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,M=M_),CUT)
