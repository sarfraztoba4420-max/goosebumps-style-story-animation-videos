"""Reel: where fat goes when you lose weight. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from fat.parts import *
from rail import Rail
CUT=[0,5.90,10.06,12.24,16.56,17.42,22.83]
STAND={sd:dict(at=(q*2.9,-.5,8.6),x=(q*.10,-.2,-1),z=(q,0,.1),pole=(q*.6,1,-.3),curl=(.2,.25,.3,.35),thumb=(.2,.2)) for sd,q in(('L',1),('R',-1))}
HOLD={sd:dict(at=(q*2.05,-2.75,11.15),x=(-q*.62,-.72,-.18),z=(q*.72,-.62,-.15),pole=(q,.7,-.35),curl=(.15,.18,.22,.25),spread=.5,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))}
START=((0,.6,((-9.6,-18.4,12.6),(-.1,-.4,11.0)),((-7.6,-15.6,11.8),(-.1,-.5,11.5)),dict(roll=-.06,lens=40)))
def lh(a,b,k):
    """from one set of hands to another"""
    return {sd:{q:(lerp(np.asarray(a[sd][q],float),np.asarray(b[sd][q],float),k) if q!='spread' else a[sd].get(q,0)*(1-k)+b[sd].get(q,0)*k) for q in a[sd]} for sd in'LR'}
def A_():                                               # when you lose weight the fat has to leave. most never sees a toilet. it doesn't turn into muscle either
    bathroom();scale_();w=Man();h=w.head;b=w.belly;tl=V3(-10.5,1.6,3.6);cr=cross('no',None,None,None) if False else None
    red=mat('redx',(.92,.03,.02),.25,coat=.8,emit=(.9,.02,.01),es=.35);x=[rbox('x%d'%i,(7.6,.7,1.15),.25,red) for i in(0,1)]
    R=Rail([START,(.95,1.95,(b+V3(-5.5,-10,1.2),b+V3(0,1.,1.6)),(b+V3(-3.6,-9.0,.8),b+V3(0,1.,1.3)),dict(roll=.05,lens=40)),(2.40,3.55,((-7.6,-13.5,9.2),tl+V3(0,0,.4)),((-9.2,-10.8,8.2),tl+V3(0,0,.3)),dict(roll=-.05,lens=42)),(3.98,5.42,(h+V3(-3.2,-19.5,-.6),h+V3(0,0,-1.7)),(h+V3(-1.8,-16.4,-.4),h+V3(0,0,-1.2)),dict(roll=.04,lens=42)),(5.88,5.95,(b+V3(-.3,-3.4,.3),b+V3(0,0,0)),(b+V3(0,-1.2,0),b+V3(0,1,0)),dict(roll=-.05,lens=42))])
    def fr(t):
        k=1.25-.50*S(.7,1.9,t);f=S(3.72,4.0,t)*(1-S(5.45,5.7,t));p=S(4.86,5.0,t);v=math.sin(16*t)*.05
        FL={'L':dict(at=h+V3(3.35,-.5,.75+v),x=(-.45,-.15,.88),z=(.88,.1,.45),pole=(1,.1,-.5),curl=(1.,1.,1.,1.),thumb=(.9,.8)),'R':dict(at=h+V3(-3.35,-.5,.75-v),x=(.45,-.15,.88),z=(-.88,.1,.45),pole=(-1,.1,-.5),curl=(1.,1.,1.,1.),thumb=(.9,.8))}
        H=lh(STAND,HOLD,S(.45,.8,t)*(1-S(3.4,3.7,t)));H=lh(H,FL,f);w.set(t,k,H,turn=-22*f*(1-p)+8*p*f,nod=lerp(14,2,S(.1,.6,t)*0+f),gaze=lerp(V3(0,-1,-.35),V3(-.45,-1,-.05),f*(1-p)) if f<1 or p<1 else (.1,-1,0),pain=.75*p,wide=.35*S(1.0,1.3,t)*(1-f),grin=.8*f*(1-p),wob=S(.6,.8,t)*(1-S(1.2,1.9,t)))
        s=spring(2.92,t,.4,14)*(t<4.2);[put(o,tuple(tl+V3(0,-4.2,1.2)),(0,0,0),max(s,1e-3)) for o in x];[setattr(o,'matrix_world',Matrix.Translation(tuple(tl+V3(0,-3.9,1.0)))@Matrix.Rotation((1 if i else -1)*.72,4,'Y')@Matrix.Scale(max(s,1e-3),4)) for i,o in enumerate(x)];show(s>.02,*x);R(t)
    return fr
def D_():                                               # zoom into your belly: cells like little balloons full of oil
    c=FatCells();h=V3(0,-1.6,0)
    R=Rail([(5.84,5.90,((0,-46,3),(0,0,0)),((0,-44,3),(0,0,0)),dict(roll=-.05,lens=46)),(6.30,7.70,((3.4,-27,5.),(0,0,.2)),((-1.6,-23,2.),(0,0,.1)),dict(roll=.05,lens=46)),(8.10,9.72,((-3.6,-13.2,2.6),h),((2.2,-10.6,1.2),h),dict(roll=-.05,lens=46)),(10.12,10.2,((2.5,-9,2),(7.5,-1,3)),((2.5,-9,2),(9,-1,3)),dict(roll=0.,lens=46))])
    def fr(t): c.set(t,1.,.10*math.exp(-4*max(t-8.55,0))*math.sin(16*(t-8.55))*(t>8.55));R(t)
    return fr
def E_():                                               # follow, because the way out is strange
    bathroom();scale_();w=Man();h=w.head
    R=Rail([(10.0,10.04,(h+V3(-9,-10,1),h+V3(-7,0,0)),(h+V3(-9,-10,1),h+V3(-5.5,0,0)),dict(roll=-.08,lens=42)),(10.36,11.70,(h+V3(-1.6,-11.4,-.4),h+V3(-.1,0,-1.0)),(h+V3(-.5,-8.4,-.2),h+V3(-.0,0,-.55)),dict(roll=.05,lens=45)),(12.22,12.3,(h+V3(-.2,-3.0,-.75),h+V3(0,0,-.8)),(h+V3(-.2,-2.4,-.75),h+V3(0,0,-.8)),dict(roll=-.03,lens=45))])
    def fr(t):
        q=S(10.75,11.0,t);H=dict(STAND);H['R']=dict(at=h+V3(-1.05,-1.6,-1.75),x=(.55,-.10,.85),z=(-.5,-.7,.25),pole=(-1,.2,-.8),curl=(.05,.75,.8,.85),thumb=(.35,.3));H['L']=dict(at=(2.3,-2.2,9.2),x=(-.9,-.35,.2),z=(.3,-.9,.3),pole=(1,.4,-.6),curl=(.3,.35,.4,.45),thumb=(.3,.3))
        w.set(t,.75,H,turn=lerp(-12,3,q),tilt=lerp(9,-4,q),nod=lerp(-9,0,q),gaze=lerp(V3(-.30,-1,.14),V3(0,-1,.0),q),jaw=2+6*S(11.3,11.6,t)+12*S(11.8,12.1,t),wide=.9*q,squint=.3*(1-q),pain=.25*(1-q));R(t)
    return fr
def F_():                                               # your body mixes that fat with oxygen: water, and a gas
    b=Burn()
    R=Rail([(12.18,12.22,((-9,-40,3),(-15,0,0)),((-9,-40,3),(-12,0,0)),dict(roll=-.06,lens=46)),(12.55,13.70,((-5.6,-22,4.6),(-1.6,0,.0)),((1.2,-20.5,2.2),(.3,0,.0)),dict(roll=.05,lens=44)),(13.95,14.75,((3.4,-19,-.6),(1.2,0,.1)),((-.8,-20.5,-1.6),(-.4,0,-.5)),dict(roll=-.05,lens=44)),(15.0,15.42,((-3.,-20,-1.5),(-1.4,0,-3.2)),((-2.4,-19.4,-1.8),(-1.6,0,-3.8)),dict(roll=.04,lens=44)),(15.72,16.36,((-4.4,-20,3.),(-3.2,0,4.4)),((-3.4,-19,3.6),(-3.4,0,5.2)),dict(roll=-.05,lens=44)),(16.62,16.7,((-3,-19,4),(-3,-4,40)),((-3,-19,4),(-3,-4,44)),dict(roll=0.,lens=44))])
    def fr(t): b.set(t);R(t)
    return fr
def G_():                                               # the balloons shrink
    c=FatCells();R=Rail([(16.4,16.44,((1,-24,2.),(0,0,-20)),((1,-24,2),(0,0,-16)),dict(roll=0.,lens=46)),(16.70,17.30,((2.4,-20,2.),(0,0,.1)),((-1.,-21.5,1.4),(0,0,0)),dict(roll=.05,lens=46)),(17.48,17.55,((-1,-22,1.4),(-9,0,1)),((-1,-22,1.4),(-11,0,1)),dict(roll=.05,lens=46))])
    def fr(t): c.set(t,1-.50*S(16.55,17.25,t));R(t)
    return fr
def H_():                                               # out of ten kilos more than eight leave through your mouth. you breathe it out. that's what happens, (first picture again)
    bathroom();scale_();w=Man();h=w.head;o,P=bricks();br=Breath();B=V3(-.2,-7.0,0);m=h+V3(0,-1.15,-.95);n=len(o);off=[19.42+.17*i for i in range(8)]
    c=lambda t:t-CUT[-1];st=[(a+CUT[-1],b+CUT[-1],A,Q,k) for a,b,A,Q,k in(START,)]
    R=Rail([(17.30,17.34,((12,-20,11),(11,0,11)),((12,-20,11),(8,0,11)),dict(roll=.06,lens=40)),(17.66,18.95,((9.0,-22.5,14.6),(-.2,-3,12.0)),((6.2,-20.6,13.8),(-.2,-3,12.2)),dict(roll=-.05,lens=42)),(19.30,20.85,((-19.5,-15.5,14.6),(.2,-4.6,12.3)),((-17.,-16.4,14.0),(.2,-4.8,12.3)),dict(roll=.05,lens=42)),(21.12,21.55,((-6.4,-10.4,15.6),(.0,-2.2,15.0)),((-5.2,-10.2,15.4),(.0,-2.2,15.0)),dict(roll=-.05,lens=42)),(CUT[-1],CUT[-1]+.6,START[2],START[3],dict(roll=-.06,lens=40))])
    def fr(t):
        g=S(19.25,19.45,t);z=S(21.72,22.4,t);out=g*(1-S(21.60,21.85,t));k=lerp(lerp(.75,.10,S(19.3,21.2,t)),1.25,z);H=lh(STAND,HOLD,0.);hd=t>17.2 and t<21.9
        for i,(q,p) in enumerate(zip(o,P)):
            j=n-1-i;s=1.-S(off[j],off[j]+.16,t) if j<8 else 1.;s*=spring(17.42+.03*i,t,.35,14) if t<18.6 else 1.;s*=1+(.22*math.exp(-((t-off[j])/.05)**2) if j<8 else 0);put(q,tuple(p+B),(0,0,0),max(s,1e-3));show(s>.01 and hd,q)
        show(hd,*[bpy.data.objects[a] for a in('stt','sl0','sl1','sl2','sl3')])
        for a in('stt','sl0','sl1','sl2','sl3'):ob=bpy.data.objects[a];ob.delta_location=tuple(B)
        w.set(t if t<22.3 else c(t),k,H,turn=lerp(12*(1-g),0,z),nod=lerp(lerp(18,-2,g),14,z),gaze=lerp(lerp(V3(.1,-1,-.6),V3(0,-1,0),g),V3(0,-1,-.35),z),jaw=lerp(2+3*(1-g)+13*out,0,z),wide=lerp(.7*(1-g)+.35*g,0,z),lean=4*out)
        br.set(w.mouth+w.fwd*.05,w.fwd+V3(0,0,-.06),t,out,9.5,.95);R(t,frame=round(t*FPS))
    return fr
if __name__=='__main__': run(dict(A=A_,D=D_,E=E_,F=F_,G=G_,H=H_),CUT)
