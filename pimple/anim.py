"""Reel: what happens if you don't pop a pimple. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pimple.parts import *
from fat.parts import bathroom
from rail import Rail as Rail_
import functools;Rail=functools.partial(Rail_,keep=.38)          # short swings: the subject stays in the picture
CUT=[0,2.84,6.22,9.00,10.22,11.58,14.60,16.08,18.46,21.56,23.14,24.08]
W=V3(-.45,-1.06,15.35)                                    # where the pimple is; measured on the first set()
START=((V3(-.55,-3.4,.05),V3(.17,0,.42)),(V3(-.30,-2.9,.0),V3(.13,0,.32)),dict(roll=-.05,lens=45))
def off(w,q): return tuple((w+a) for a in q)
def girl():
    bathroom();light((-5,-9,18),(0,0,15),420,4);g=Girl();g.set(0.);return g,g.w.copy()
def A_():                                               # you really want to pop this. But what happens if you don't?
    g,w=girl();R=Rail(keep=(.38,1.),st=[(0,.80,off(w,START[0]),off(w,START[1]),START[2]),(1.12,1.60,off(w,(V3(.5,-1.9,.1),V3(.0,0,.0))),off(w,(V3(.4,-1.55,.08),V3(0,0,0))),dict(roll=.06,lens=45)),(1.92,2.50,off(w,(V3(.35,-3.5,.35),V3(.32,0,.32))),off(w,(V3(.3,-3.2,.3),V3(.30,0,.30))),dict(roll=-.04,lens=45)),(2.86,2.92,off(w,(V3(.0,-.45,.0),V3(0,0,0))),off(w,(V3(0,-.35,0),V3(0,0,0))),dict(roll=0.,lens=45))])
    def fr(t):
        a=S(0,1.35,t);b=S(1.75,2.0,t);solve(g,t,tiphands(g,lerp(.17,.10,a)+.30*b+.015*math.sin(16*t)*a*(1-b),t),turn=0,gaze=lerp(V3(-.10,-1,-.12),V3(.02,-1,.02),b),squint=.25*(1-b),pain=.35*(1-b),wide=.35*b,jaw=3*a);R(t)
    return fr
def B_():                                               # under your skin, one pore is blocked with oil and dead skin
    porelights();p=Pore()
    R=Rail([(2.78,2.84,((0,-10,14),(0,0,30)),((0,-10,14),(0,0,24)),dict(roll=0.,lens=42)),(3.10,3.85,((-5.0,-22,8.0),(0,0,-3.6)),((-2.6,-19,6.0),(0,0,-3.6)),dict(roll=-.05,lens=42)),(4.18,5.02,((3.5,-11.5,1.0),(0,0,-2.9)),((1.6,-10.2,.2),(0,0,-2.8)),dict(roll=.05,lens=42)),(5.34,5.98,((-2.2,-7.6,3.0),(0,0,-.3)),((-1.2,-6.8,2.4),(0,0,-.35)),dict(roll=-.06,lens=42)),(6.26,6.34,((-1,-7,1),(0,0,-14)),((-1,-7,1),(0,0,-17)),dict(roll=0.,lens=42))])
    def fr(t): k=S(3.5,5.0,t);p.set(t,F=.30+.38*k,A=.15+.55*k,W=.25*S(5.2,5.6,t),red=.15+.15*k,pus=0.,plug=.4+.6*S(5.0,5.5,t),arrive=0.,bac=0.);R(t)
    return fr
def C_():                                               # bacteria grow in there, so your body sends in an army
    porelights();p=Pore()
    R=Rail([(6.12,6.16,((1,-8,-3),(0,0,12)),((1,-8,-3),(0,0,9)),dict(roll=0.,lens=42)),(6.44,7.20,((-1.6,-6.8,-2.2),(0,0,-3.2)),((-.8,-6.0,-2.6),(0,0,-3.2)),dict(roll=.05,lens=42)),(7.52,8.70,((4.6,-17.5,-3.2),(1.0,0,-4.6)),((2.0,-14.5,-2.6),(.4,0,-3.9)),dict(roll=-.05,lens=42)),(9.02,9.10,((1.,-14,0),(0,0,13)),((1.,-14,0),(0,0,16)),dict(roll=0.,lens=42))])
    def fr(t): a=S(7.35,8.95,t);p.set(t,F=.68+.32*a,A=.7+.8*a,W=.25+.55*a,red=.30+.6*a,pus=.85*a,plug=1.,arrive=a,bac=.10+.90*S(6.15,7.2,t));R(t)
    return fr
def D_():                                               # that white stuff
    porelights();p=Pore(full=True,cells=False)
    R=Rail([(8.90,8.94,((0,-24,14),(0,0,-16)),((0,-24,14),(0,0,-13)),dict(roll=0.,lens=42)),(9.20,9.90,((-6,-19,11.5),(0,0,.9)),((-3.4,-13,8.0),(0,0,1.4)),dict(roll=-.06,lens=42)),(10.24,10.30,((0,-3.2,4.4),(0,0,1.9)),((0,-2.6,3.8),(0,0,1.9)),dict(roll=0.,lens=42))])
    def fr(t): p.set(t,F=1.,A=1.6,O=.55,W=1.1+.05*math.sin(9*t),red=.95,pus=1.,plug=0.,bac=0.);R(t)
    return fr
def E_():                                               # is your own white blood cells
    f=Fight();R=Rail([(10.12,10.18,((0,-26,2),(0,0,0)),((0,-23,2),(0,0,0)),dict(roll=.1,lens=42)),(10.46,11.26,((-2.4,-12.5,1.2),(0,0,.1)),((-.6,-10.4,.5),(0,0,0)),dict(roll=.05,lens=42)),(11.60,11.66,((0,-10,0),(16,0,0)),((0,-10,0),(19,0,0)),dict(roll=0.,lens=42))])
    def fr(t): f.set(t);R(t)
    return fr
BR=12.62
def F_():                                               # squeeze it, and some can burst deeper, and the fight gets bigger
    porelights();p=Pore();h=Tips();sp=Cells('lk',60,CELLM('wbcm'),3,17,body=(.96,.94,.90),nuc=(.45,.20,.62),nr=.50,lobes=3,var=.03);g=np.random.default_rng(4);a=g.uniform(-1.9,1.3,60);q=np.sqrt(g.uniform(0,1,60));t0=BR+.02+.5*g.uniform(0,1,60)**1.3
    R=Rail([(11.48,11.52,((2,-25,5),(-22,0,0)),((2,-25,5),(-18,0,0)),dict(roll=0.,lens=42)),(11.80,12.42,((-3.0,-23,5.5),(0,0,-1.4)),((-1.8,-20.5,4.),(0,0,-1.8)),dict(roll=.05,lens=42)),(12.70,13.20,((4.4,-13.5,-3.6),(2.2,0,-5.0)),((3.6,-12.2,-3.9),(2.5,0,-5.4)),dict(roll=-.07,lens=42)),(13.54,14.28,((2.4,-21,2.5),(.8,0,-3.6)),((1.2,-19,1.8),(.7,0,-3.6)),dict(roll=.05,lens=42)),(14.62,14.70,((0,-24,3),(20,0,-2)),((0,-24,3),(24,0,-2)),dict(roll=0.,lens=42))],lambda t:(lambda k:(.12*k,0,.10*k,.006*k))(math.exp(-7*max(t-BR,0))*math.sin(47*(t-BR))*(t>BR)))
    def fr(t):
        k=S(11.72,12.45,t);r=1-S(13.25,13.6,t);pr=k*(.55+.45*r)*r+.0;l=snap(BR,13.0,t)*.75+.45*S(13.4,14.3,t);p.set(t,F=1.-.28*pr-.18*l,A=1.5+.5*S(13.3,14.2,t),O=.25,W=1.,red=.85+.35*S(12.8,14.2,t),press=pr,b2=.75*k*(1-.5*S(BR,13.,t)),leak=l,pus=1.,plug=.6,arrive=1.,bac=.25);h.set(pr,pr>.01,z=2.0)
        e=np.clip((t-t0)/.55,0,1);e=1-(1-e)**3;rr=q*(1.45+.65*S(13.4,14.3,t));C=np.stack([lerp(1.75+0*a,3.1+rr*np.cos(a)*1.15,e),0*a-.10,lerp(-5.7+0*a,-6.35+rr*np.sin(a*1.4)*.80,e)],1);sp.set(C+.06*np.sin(3*t+C*7),.30*np.clip(e*8,0,1),None,t,.30,1.8,.6);R(t)
    return fr
def G_():                                               # follow, because if you wait, this happens
    g,w=girl();R=Rail(keep=(.38,1.),st=[(14.50,14.54,off(w,(V3(-3,-4.6,.2),V3(-7,0,.3))),off(w,(V3(-3,-4.6,.2),V3(-6,0,.3))),dict(roll=0.,lens=45)),(14.84,15.74,off(w,(V3(.9,-5.2,.5),V3(.42,0,-.25))),off(w,(V3(.7,-4.5,.4),V3(.40,0,.0))),dict(roll=.05,lens=45)),(16.10,16.18,off(w,(V3(.0,-.45,.0),V3(0,0,0))),off(w,(V3(0,-.35,0),V3(0,0,0))),dict(roll=0.,lens=45))])
    def fr(t):
        k=S(14.62,15.25,t);solve(g,t,tiphands(g,.25+1.0*k,t,-3.2*k*k),turn=6*k,tilt=-5*k,gaze=lerp(V3(-.10,-1,-.12),V3(.0,-1,.0),k),grin=.55*S(15.0,15.4,t),pain=.3*(1-k),wide=.15*k);R(t)
    return fr
def H_():                                               # clean-up cells eat the mess
    e=Eater([16.62,16.95,17.25,17.52,17.78,18.05,18.3]);R=Rail([(15.98,16.02,((0,-30,0),(0,0,0)),((0,-27,0),(0,0,0)),dict(roll=.12,lens=42)),(16.34,17.20,((-4.2,-15.5,2.4),(0,0,.1)),((-2.0,-13.2,1.4),(0,0,0)),dict(roll=-.05,lens=42)),(17.48,18.18,((4.0,-12.6,-1.2),(.3,0,-.2)),((2.6,-11.0,-.6),(.2,0,-.1)),dict(roll=.05,lens=42)),(18.48,18.56,((2,-11,0),(0,0,-16)),((2,-11,0),(0,0,-19)),dict(roll=0.,lens=42))])
    def fr(t): e.set(t,S(16.2,18.4,t));R(t)
    return fr
def I_():                                               # the swelling goes down. And new skin closes over
    porelights();p=Pore();n=30;nc=Cells('new',2*n,CELLM('newm'),3,12,body=(.96,.56,.46),nuc=(.62,.16,.22),nr=.45,lobes=1,var=.05)
    R=Rail([(18.36,18.40,((0,-22,4),(0,0,17)),((0,-22,4),(0,0,14)),dict(roll=0.,lens=42)),(18.70,19.42,((4.0,-21,5.0),(0,0,-3.4)),((2.2,-18.5,3.6),(0,0,-3.4)),dict(roll=.05,lens=42)),(19.78,21.22,((-3.4,-9.6,4.6),(0,0,-.25)),((.6,-8.2,3.4),(0,0,-.35)),dict(roll=-.05,lens=42)),(21.58,21.66,((0,-8,3),(17,0,0)),((0,-8,3),(20,0,0)),dict(roll=0.,lens=42))])
    def fr(t):
        k=S(18.55,19.55,t);c=S(19.75,20.95,t);h=1-S(18.6,19.35,t);p.set(t,F=.95*(1-k)+.02,A=1.5*(1-k)+.02,O=lerp(.45,1.5,k)*(1-c)+.0,W=0. if k>.35 else 1-k*2.8,red=.9*(1-.72*k)*(1-.6*c),pus=1.,plug=h*.6,arrive=1.,bac=.12*h,hold=h)
        e=np.tile(((np.arange(n)%5)+.5*((np.arange(n)//5)%2))/5.,2);yy_=np.tile((np.arange(n)//5)*.40,2);sd=np.repeat([-1,1],n);RR=float(p.rad(np.float64(0.)));x=sd*(RR+.42-(RR+.2)*c*1.0*(1-e*.25)+1.5*(e-.0)*0);u=e;sx=sd*lerp(RR+.30,lerp(-.0,RR+1.9,u),0) if False else sd*(lerp(RR+.25,.16,c)+u*2.1);y=yy_*1.1+.10;z=.02-.50*np.exp(-((np.abs(sx)-0)/(.9))**2)*(1-c)+.03;q=np.stack([sx,y*.9-.1,z],1);nc.set(q+.02*np.sin(5*t+q*9),np.stack([.25+0*e,.25+0*e,.10+0*e],1)*S(19.45,19.75,t)*(1-.85*S(21.0,21.4,t)),None,t,.2,1.6,.4);R(t)
    return fr
def J_():                                               # most are gone in about a week
    g,w=girl();sun=light((9,-8,17),(0,0,15),10,3,(1.,.80,.55))
    R=Rail([(21.46,21.50,off(w,(V3(2,-3.4,.2),V3(-6,0,.3))),off(w,(V3(2,-3.4,.2),V3(-5,0,.3))),dict(roll=0.,lens=45)),(21.80,22.80,off(w,(V3(.45,-3.4,.12),V3(.36,0,.20))),off(w,(V3(.35,-2.9,.08),V3(.34,0,.16))),dict(roll=.04,lens=45)),(23.16,23.24,off(w,(V3(0,-3,0),V3(6,0,.3))),off(w,(V3(0,-3,0),V3(7,0,.3))),dict(roll=0.,lens=45))])
    def fr(t):
        k=S(21.75,22.75,t);sun.data.energy=30+650*(.5+.5*math.sin(TAU*7*S(21.62,22.85,t)*1.))**2;g.set(t,None,k=1-.98*k,red=1-.95*S(21.9,22.95,t),turn=5*k,gaze=(-.08*(1-k),-1,-.05),grin=.8*S(22.0,22.5,t),wide=.2*k);R(t)
    return fr
def K_():                                               # so, even if (first picture again)
    g,w=girl();T=CUT[-1];R=Rail([(23.02,23.06,off(w,(V3(0,-4.4,.2),V3(-6,0,.4))),off(w,(V3(0,-4.4,.2),V3(-5,0,.4))),dict(roll=0.,lens=45)),(T,T+.80,off(w,START[0]),off(w,START[1]),START[2])])
    def fr(t): solve(g,t,tiphands(g,lerp(.17,.10,S(T,T+1.35,t))+.5*(1-S(23.3,24.0,t)),t),gaze=(-.10,-1,-.12),squint=.25,pain=.35);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_),CUT)
