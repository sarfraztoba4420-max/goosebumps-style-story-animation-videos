"""The office of the paper cut reel. 1 unit = 10 cm; the desk top is at z=0, the person stands behind it and faces -y."""
from people import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);PAPER=(.93,.91,.86)
def bx(n,x,y,z,m,b=.05,rz=0.):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,rz));return o
def office():
    world(top=(.10,.50,.62),low=(.03,.28,.40),k=.80);light((-9,-13,15),(0,1,5),2600,7);light((12,-9,8),(0,1,5),900,8,(1,.88,.74));light((5,9.5,13),(0,1,6),900,6,(.75,.88,1))
    wall=mat('wall',(.045,.36,.42),.7,bump=.12,bscale=6,bdist=.01);bx('wl',(-40,40),(13,14),(-12,30),wall,.0);wood=mat('desk',(.62,.33,.13),.35,coat=.35,bump=.2,bscale=5,bdist=.01);bx('dk',(-17,17),(-5.2,2.7),(-.5,0),wood,.12)
    w=mat('white',(.88,.88,.86),.5);bx('sh',(-12,-3.6),(11.2,13),(9.2,9.6),w,.05)
    for i,(c,h,k) in enumerate(zip([(.85,.18,.12),(.95,.62,.05),(.10,.32,.62),(.90,.88,.82),(.16,.50,.30),(.75,.25,.10),(.12,.14,.30),(.95,.55,.45)],[3.1,2.7,3.3,2.5,3.0,2.8,3.2,2.6],[.6,.5,.7,.5,.6,.5,.6,.5])):bx('bk%d'%i,(-11.4+i*.72,-11.4+i*.72+k),(11.3,12.8),(9.6,9.6+h),mat('bkm%d'%i,c,.5),.05)
    gl=glow('sky',(.50,.78,.96),1.15);bx('wf',(3.6,13.2),(12.7,13),(4.2,14.6),w,.1);o=bx('wn',(4.1,12.7),(12.6,12.72),(4.7,14.1),gl,.0);bx('wb',(8.2,8.6),(12.45,12.7),(4.7,14.1),w,.03);bx('wc',(4.1,12.7),(12.45,12.7),(9.2,9.6),w,.03)
    pot=lathe('pot',[(0,0),(1.0,0),(1.25,1.9),(1.1,1.9),(1.0,1.7),(0,1.7)][::-1],mat('potm',(.86,.36,.18),.5));pot.location=(-10.2,.6,0);r=np.random.default_rng(3);u=np.linspace(0,1,16);P=[];R=[];C=[]
    for i in range(26):
        a=r.uniform(0,TAU);l=r.uniform(2.6,4.4);k=r.uniform(.35,1.);P.append(np.stack([-10.2+math.cos(a)*l*k*u**1.4,.6+math.sin(a)*l*k*u**1.4,1.7+l*(1.1*u-.75*k*u**2.2)],1));R.append(.30*np.sin(math.pi*np.clip(u*.95+.04,0,1))**.8+.015);C.append(V3(.05,.36,.10)*r.uniform(.7,1.6))
    tubes('leaf',P,R,mat('leafm',rough=.35,coat=.4,attr=True),8,C)
    m=mat('mug',(.93,.76,.08),.25,coat=.7);g=lathe('mg',[(0,.05),(.52,.05),(.56,.15),(.56,1.25),(.50,1.25),(.48,.3),(0,.3)][::-1],m);g.location=(6.3,-2.2,0);t=np.linspace(-1.35,1.35,24);h=tubes('mh',[np.stack([6.8+.42*np.cos(t),0*t-2.2,.66+.40*np.sin(t)],1)],[np.full(24,.09)],m,10)
    pm=mat('pap',PAPER,.75)
    for i in range(9):bx('st%d'%i,(-7.4,-4.4),(-3.6,.6),(.05*i,.05*i+.045),pm,.0,.05*math.sin(i*2.1))
class Sheet:
    """a sheet of paper that is held by a hand; put(corner frame) places it, bend curls it"""
    def __init__(s,name='sheet',w=2.1,h=2.97):
        s.n=name;s.w,s.h=w,h;s.U,s.Vv=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,56),indexing='ij');C=np.broadcast_to(V3(*PAPER),s.U.shape+(3,)).copy();r=np.random.default_rng(2);y=.10
        while y<.93:
            e=.90 if r.random()<.75 else r.uniform(.4,.8);C=mix(C,[.12,.14,.22],sm(.010,.004,np.abs(s.Vv-y))*sm(.09,.11,s.U)*sm(e+.01,e-.01,s.U)*.8);y+=.055
        s.o=mesh(name,np.zeros((40*56,3)),gridfaces(40,56),mat('papc',rough=.7,attr=True),C.reshape(-1,3));q=s.o.modifiers.new('t','SOLIDIFY');q.thickness=.012
    def put(s,o,ex,ey,curl=0.,t=0.):
        """o: where the sheet is held (middle of the near edge); ex along the short side, ey along the long side"""
        ex=nrm(np.asarray(ex,float));ey=nrm(np.asarray(ey,float));n=np.cross(ex,ey);a=s.Vv*s.h;b=curl*s.Vv**2*(1+.12*math.sin(5*t));P=np.asarray(o,float)+(s.U[...,None]-.5)*s.w*ex+a[...,None]*ey+(b+.10*np.sin(math.pi*s.U)*s.Vv)[...,None]*n;mesh(s.n,P)
HERO=dict(sex='male',shirt=(.92,.60,.04),haircol=(.10,.045,.018),sleeve='long',eye=(.05,.17,.27),fineeye=True)
class Worker:
    """the person at the desk; at: where the feet are"""
    def __init__(s):s.p=Person('hero',**HERO);s.at=V3(0,3.9,-9.9);s.head=s.at+V3(0,-.6,15.9)
    def set(s,t,hands=None,turn=0.,nod=0.,tilt=0.,lean=0.,gaze=(0,-1,0),jaw=0.,**mood):
        P={'neck01':[(Z,turn*.4),(X,nod*.4)],'head':[(Z,turn*.6),(X,nod*.6),(Y,tilt)],'spine05':(X,3+lean+.7*math.sin(2.1*t)),'spine02':(Z,turn*.15),'jaw':(X,jaw)};P,e=s.p.mood(P=P,**mood);s.p.act(P,s.at,0,hands or {},gaze=gaze,extra=e);return s
