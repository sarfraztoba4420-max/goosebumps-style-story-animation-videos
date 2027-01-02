"""Lecture: what happens in a heart attack. See kit.py for usage, heart.py for the heart, its slice and the cut artery. Units: heart 1 = 1 cm, artery 1 = 1 mm, bodies 1 = 10 cm."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from heart import *
from people import *
X_={};exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cues.py')).read(),X_);CUT=X_['CUT']
NAMES='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz123456';assert len(NAMES)==len(CUT)-1,(len(NAMES),len(CUT)-1)
def c0(q): i=NAMES.index(q);return CUT[i],CUT[i+1]
def dark(top=(.060,.085,.12),low=(.006,.009,.016),k=.40,soft=.85): world(top=top,low=low,k=k,soft=soft)
def lamps(e=1.,c=(0,0,0),k=1.):
    c=V3(*c);light(c+V3(-14,-26,26)*k,c,5000*e*k*k,9*k,(1,.96,.90));light(c+V3(22,-16,6)*k,c,1700*e*k*k,9*k,(.80,.90,1));light(c+V3(4,18,22)*k,c,3000*e*k*k,8*k,(.70,.85,1))
def cam(t,q,a,b,ta,tb,lens=50,**k):
    s,e=c0(q);u=S(-.12,1.12,(t-s)/(e-s));look(lerp(a,b,u),lerp(ta,tb,u),lens,t,.0025,**k)
def beat(t,f=1.15): x=(t*f)%1.;return math.exp(-9*abs(x-.28))
def hot(name,col=(1.,.07,.02),s=1.5,e=2.6): o=ball(name,(0,0,0),1.25,glow(name+'m',tuple(np.asarray(col)**1.4),s,.9,edge=e*1.9),5);o.visible_shadow=False;return o
def aim_(h,P,sd,d1,d2):
    u,l=['%s.%s'%(b,sd) for b in('upperarm01','lowerarm01')];m=arc(h.head[l]-h.head[u],np.asarray(d1,float));R=np.array(Matrix.Rotation(math.radians(m[1]),3,Vector(m[0])));P[u]=m;P[l]=arc(h.head['wrist.'+sd]-h.head[l],R.T@np.asarray(d2,float))
class Body:
    """a glass person with a small beating heart inside"""
    def __init__(s,sex='male',col=(.20,.50,1.),a=.62,es=.95,name='bd',heart=True,edge=-1.6,hh=None):
        h=s.h=Human(sex,name);f=[q for q,g in zip(h.F,h.G) if g=='body'];s.m=glow(name+'m',col,es,a,edge=edge);s.o,s.mv=h.build(name,f,s.m,None,1);s.o.visible_shadow=False;s.mv(h.V);s.hc=V3(.24,-.42,4.62) if sex=='male' else V3(.20,-.42,3.42);s.H=None
        if heart:
            s.H=Heart(h=.17,small=False);s.obs=[bpy.data.objects[n] for n in('heart','cora','corv')+tuple(o.name for o in s.H.g)] if False else None
    def place(s,t,M=None,**k):
        s.H.set(t,**k)
        for n in ['heart','cora','corv']+[o.name for o in s.H.g]:bpy.data.objects[n].matrix_world=(M or Matrix.Identity(4))@Matrix.Translation(tuple(s.hc))@Matrix.Scale(.098,4)
def bodylight(z=4.6): light((-5,-9,10),(0,0,z),700,4,(1,.95,.9));light((6,-7,5),(0,0,z),260,4,(.75,.88,1));light((0,7,9),(0,0,z),500,4,(.6,.8,1))
# ---------- shots ----------
def A_():
    dark(top=(.045,.075,.14));bodylight();B=Body();g=hot('pn')
    def fr(t):
        k=S(2.3,3.3,t);b=beat(t);B.place(t,isch=k,block=k,amp=1-.3*k);put(g,tuple(B.hc+V3(.15,-.35,-.1)),(0,0,0),(.9+.25*b)*k+1e-4);setalpha(g.data.materials[0],.55+.35*b);cam(t,'A',(-4.2,-17,6.0),(-1.5,-9.0,5.0),(0,-.3,4.2),(.15,-.3,4.6))
    return fr
def B_():
    dark(top=(.045,.075,.14));bodylight(1.);h=Human('male','m');f=[q for q,g in zip(h.F,h.G) if g=='body'];v=h.pose({'upperarm01.R':((0,1,0),-24),'upperarm01.L':((0,1,0),24)});O=[];G=[]
    for i in range(5):
        m=glow('pm%d'%i,(.20,.50,1.) if i!=3 else (1.,.66,.16),.95,.62,edge=-1.6);o,mv=h.build('p%d'%i,f,m,None,1);mv(v);o.visible_shadow=False;o.location=((i-2)*5.6,0,0);O.append(o);G.append(hot('ph%d'%i));
    def fr(t):
        k=S(6.5,7.3,t);b=beat(t)
        for i,(o,g) in enumerate(zip(O,G)):
            put(g,((i-2)*5.6+.25,-.75,4.55),(0,0,0),.75+.28*b);setalpha(g.data.materials[0],.9);setalpha(o.data.materials[0],lerp(.62,.62 if i==3 else .16,k));setalpha(g.data.materials[0],lerp(.9,.95 if i==3 else .2,k))
        pin('one',(5.6,-.5,8.5));cam(t,'B',(-3,-41,2.5),(2,-37,2.1),(0,0,.9),(0,0,.9))
    return fr
def C_():
    dark();lamps();H=Heart()
    def fr(t): H.set(t);cam(t,'C',(-9,-44,10),(-3,-24,3),(0,.3,1.4),(0,.3,.4))
    return fr
def D_():
    dark();lamps();H=Heart()
    def fr(t): k=S(13.8,15.0,t);d=S(15.0,18.3,t);H.set(t,isch=k,block=1.,dead=d);cam(t,'D',(3,-23,1),(6,-19,-1),(.6,0,-.5),(1.3,0,-1.6))
    return fr
def E_():
    dark();lamps();H=Heart()
    def fr(t): H.set(t);cam(t,'E',(-8,-25,4),(0,-25,3),(0,.3,.6),(0,.3,.6))
    return fr
def F_():
    dark();lamps();s=Slice();r=np.random.default_rng(3);n=260;q=np.sqrt(r.random(n));a=r.uniform(0,TAU,n);R=RBC(n);ax=r.normal(size=(n,3));dy=r.uniform(-.1,1.1,n)
    def fr(t):
        b=s_beat(t);s.set(k=b,clot=0.);e=1-.26*b;an=a+.5*t*(1-.5*q);rr=np.interp(a%TAU,s.th,s.ri)*q*.80;R.set(np.stack([rr*np.cos(a+0*an),dy,rr*np.sin(a)],-1),ax+np.stack([0*a,np.sin(t+a*3),np.cos(t+a*2)],-1),size=.34/7.8,thin=.55);pin('blood',(.1,-.1,.1));pin('wall',(2.4,-.06,-.3));cam(t,'F',(2.,-12.6,4),(.6,-10.8,2.6),(-.9,0,0),(-.6,0,0))
    return fr
def s_beat(t,f=1.15): x=(t*f)%1.;return S(.10,.24,x)*(1-S(.36,.60,x))
def G_():
    dark();lamps();H=Heart()
    def fr(t): k=S(26.4,27.4,t);H.set(t,hl='LAD',hlk=0.);tint(H.ma,emit=(1.,.10,.04),es=.9*k*(1-S(31,32,t)));pin('c1',H.at(0,.52));pin('c2',H.at(1,.45));u=S(28.5,33.2,t);look(lerp((-6,-25,4),(7.0,-10.5,-1.4),u),lerp((0,.3,.6),(2.3,-1.9,-2.2),u),50,t,.0025)
    return fr
def H_():
    dark();lamps();H=Heart()
    def fr(t): k=S(33.5,34.2,t);H.set(t,hl='RCA',hlk=k);tint(H.ma,emit=(.6,.05,.02),es=.5*k);pin('rca',H.at(0,.54));cam(t,'H',(-11,-23,3),(-13,-20,-3),(-.6,0,-.2),(-.8,0,-.8))
    return fr
def I_():
    dark();lamps();H=Heart()
    def fr(t): H.set(t);tint(H.ma,emit=(.6,.05,.02),es=.55);pin('lm',H.at(1,.03));cam(t,'I',(10,-16,7),(9.5,-12,6),(1.9,-.6,1.2),(2.2,-.8,1.1))
    return fr
def J_():
    dark();lamps();H=Heart()
    def fr(t): k=S(41.5,42.1,t);H.set(t,hl='LAD',hlk=k);tint(H.ma,emit=(.6,.05,.02),es=.5*k);pin('lad',H.at(1,.50));cam(t,'J',(4,-25,2),(7,-21,-1),(.8,0,-.4),(1.1,0,-1.2))
    return fr
def K_():
    dark();lamps();light((26,-8,8),(3,0,0),2600,9);H=Heart()
    def fr(t): k=S(45.8,46.4,t);H.set(t,hl='LCX',hlk=k);tint(H.ma,emit=(.6,.05,.02),es=.5*k);pin('lcx',H.at(2,.42));cam(t,'K',(17,-17,4),(23,-9,3),(1.,0,-.2),(1.,0,-.3))
    return fr
# --- inside the artery
def art(k=.6,n=260): dark();lamps(k=k);return Artery(L=14.,nx=700),Flow(int(n*1.27),L=14.)
def L_():
    A,F=art()
    def fr(t): A.set(0.,pulse=beat(t));F.set(A,3.2*(t-49)+.5*s_beat(t),t=t);cam(t,'L',(-5,-15,5),(-1,-11,2.5),(0,0,0),(0,0,0))
    return fr
def M_():
    A,F=art();n=90;r=np.random.default_rng(6);P=r.uniform(0,1,(n,3));q=Swarm('ldl',n,mat('ldlm',(.98,.66,.10),.3,coat=.7,sss=.1,emit=(1.,.55,.05),es=.25),sub=3)
    def fr(t):
        g=.20+.06*S(51.6,55,t);A.set(g);F.set(A,2.6*(t-49),t=t);a=np.clip((t-51.4)/2.6*1.3-P[:,0]*.9,0,1);x=-3.4+6.4*P[:,1]+1.0*a;z0=-.1-.9*P[:,2];lb=-np.interp(x,A.x,A.bot);e=sm(.25,.9,a);z=z0*(1-e)+(lb-.16-.13*P[:,0])*e;q.set(np.stack([x,np.full(n,-.16)+.10*e,z],-1),.085+.03*P[:,2]);pin('ldl',(x[7],-.2,z[7]));pin('ldl',(.6,-.2,-1.62));cam(t,'M',(-1.6,-5.6,.4),(.4,-4.6,.1),(-.3,0,-1.1),(.3,0,-1.25))
    return fr
def N_():
    A,F=art();n=9;r=np.random.default_rng(9);C=Cells('mac',n,CELLM('macm'),3,2,body=(.80,.72,.92),nuc=(.32,.14,.52));m=70;q=Swarm('ldl',m,mat('ldlm',(.98,.66,.10),.3,coat=.7,sss=.1,emit=(1.,.55,.05),es=.25),sub=3);P=r.uniform(0,1,(m,3));own=r.integers(0,n,m);hx=np.linspace(-2.3,2.7,n)+r.normal(0,.08,n);dr=Swarm('drop',n*26,mat('drm',(1.,.80,.34),.2,coat=.8,sss=.2),sub=2);do=r.normal(size=(n*26,3));do/=np.linalg.norm(do,axis=1)[:,None];do[:,1]=-np.abs(do[:,1])
    def fr(t):
        g=.42+.20*S(55,61,t);A.set(g);F.set(A,2.6*(t-49),t=t);e=sm(0,1,np.clip((t-55.3-.10*np.arange(n))/1.3,0,1));lb=-np.interp(hx,A.x,A.bot);ht=np.interp(hx,A.x,A.prof(A.x,g)[0]);c=np.stack([hx+.05*np.sin(t+np.arange(n)),np.full(n,-.20),(lb-.30-.10*(np.arange(n)%2))*e+(lb+.75)*(1-e)],-1);f=S(57.2,60.6,t);R=.20+.11*f;col=mix(C.C,mix(C.C,[.92,.50,.08],np.full(len(C.C),.80)),np.full(len(C.C),f));C.set(c,np.full(n,R),t=t*.8,col=col)
        a=np.clip((t-56.2-1.9*P[:,0])/.9,0,1);a=a*a*(3-2*a);p0=np.stack([-3+6.4*P[:,1],np.full(m,-.22),-np.interp(-3+6.4*P[:,1],A.x,A.bot)-.12-.3*P[:,2]],-1);q.set(p0*(1-a)[:,None]+c[own]*a[:,None],.062*(1-a**4)+1e-5);k=np.repeat(np.arange(n),26);dr.set(c[k]+do*R*.93,(.030+.030*np.abs(np.sin(np.arange(n*26)*7.)))*f+1e-5)
        pin('mac',c[5]+V3(0,-.2,.05));cam(t,'N',(-.6,-4.9,.1),(.3,-3.9,-.2),(.1,0,-1.1),(.3,0,-1.2))
    return fr
def O_():
    A,F=art()
    def fr(t): A.set(.55+.45*S(61.4,63.4,t));F.set(A,2.6*(t-49),t=t);cam(t,'O',(0,-9,2.),(0,-10,2.),(0,0,-.4),(0,0,-.5))
    return fr
def P_():
    A,F=art()
    def fr(t): A.set(1.);F.set(A,2.6*(t-49),t=t);pin('core',(-.5,-.2,-1.40));pin('cap',(1.55,-.05,float(A.span(1.55)[0])-.07));cam(t,'P',(1.,-7.6,1.4),(-.3,-6.4,1.1),(.2,0,-.7),(.2,0,-.75))
    return fr
def Q_():
    dark();lamps(k=.9);A=Artery(L=19.,nx=760,na=110,pre='a');B=Artery(L=19.,nx=760,na=110,pre='b')
    def fr(t):
        k=S(70.0,70.8,t);A.set(1.,tight=.55,cap=.62);B.set(.80,cap=.10)
        for o in A.objs():o.location=(0,0,3.1)
        for o in B.objs():o.location=(0,0,-3.1)
        pin('thick',(.2,-.1,float(A.span(.2)[0])+3.1-.25));pin('thin',(.9,-.1,float(B.span(.9)[0])-3.1-.03));cam(t,'Q',(1,-21,2.),(.5,-19.5,1.5),(1.9,0,-.7),(1.9,0,-.7))
    return fr
def R_():
    A,F=art()
    def fr(t): A.set(.72,cap=.11);F.set(A,3.2*(t-69),t=t);pin('pl',(-.2,-.15,-1.4));cam(t,'R',(-3,-13,3),(2,-11.5,2.),(0,0,-.1),(0,0,-.1))
    return fr
def S__():
    dark(top=(.045,.075,.14));bodylight();B=Body()
    def fr(t): B.place(t);cam(t,'S',(5.5,-18,5.5),(3.,-15,5.2),(0,-.2,4.0),(0,-.2,4.2))
    return fr
def T_():
    A,F=art(n=170)
    def fr(t): k=S(82.9,84.0,t);A.set(1.,cap=.11,tear=k**1.3);F.set(A,2.4*(t-79),t=t);pin('cap',(A.XR-.9,-.05,float(A.span(A.XR-.9)[0])-.03));cam(t,'T',(-1,-7,2),(.9,-3.9,.9),(.2,0,-.5),(.95,0,-.75))
    return fr
TEAR=dict(tear=1.,cap=.11)
def U_():
    A,F=art(n=170);A.set(1.,**TEAR);K=Clot(A)
    def fr(t): A.set(1.,**TEAR);F.set(A,2.0*(t-79),t=t);K.set(.015+.10*S(86.0,88.8,t),t,fib=0.);pin('core',(.95,-.1,-1.45));cam(t,'U',(1.2,-4.0,.8),(.4,-5.0,1.),(.95,0,-.75),(.7,0,-.6))
    return fr
def V_():
    A,F=art(n=170);A.set(1.,**TEAR);K=Clot(A)
    def fr(t): A.set(1.,**TEAR);F.set(A,1.5*(t-79),t=t);K.set(.115+.38*(t-88.8)/4.5,t,fib=.45*S(91.1,93.1,t));pin('plt',(.9,-.6,-1.0));pin('fib',(1.2,-.6,-.62));cam(t,'V',(.3,-5.6,1.3),(1.1,-4.2,.7),(.8,0,-.4),(1.1,0,-.4))
    return fr
def W_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A);d=lambda t:1.5*(93.3-79)+1.5*(min(t,95.)-93.3)*(1-.5*S(93.3,95.,t))
    def fr(t): k=.5+.5*S(93.3,95.6,t);A.set(1.,**TEAR);F.set(A,d(t),t=min(t,95.5),stop=lerp(11,-.35,S(93.9,95.4,t)) if t>93.9 else None);K.set(k,t,fib=min(k,1.));pin('clot',(1.2,-.6,.3));cam(t,'W',(-1,-8.5,2.),(-1.2,-12.5,3.),(.7,0,-.2),(0,0,0))
    return fr
def hx(q,f):
    def b():
        dark();lamps();H=Heart();return f(H)
    return b
def X__(H):
    c=hot('xc',s=1.6)
    def fr(t): k=S(97.2,99.8,t);H.set(t,isch=k,block=S(96.6,97.4,t),amp=1-.25*k);p=H.at(1,.40);put(c,tuple(p+V3(0,-.15,0)),(0,0,0),.55+.12*math.sin(6*t));pin('clot',p);cam(t,'X',(5,-20,1),(4,-24,2),(1.3,0,-.4),(.5,0,.3))
    return fr
def Y_(H):
    def fr(t): H.set(t,isch=1.,block=1.,amp=.75);pin('isc',(2.9,-2.6,-3.2));cam(t,'Y',(7,-17,-1),(8.5,-13.5,-2.5),(1.5,0,-1.7),(2.,-.3,-2.3))
    return fr
def sl(f):
    def b(): dark();lamps();return f(Slice())
    return b
def Z_(s):
    def fr(t): s.set(isch=S(104.3,105.6,t),k=s_beat(t));pin('still',(-.5,-.06,2.35));pin('go',(1.3,-.06,-2.0));cam(t,'Z',(2.,-12.2,4),(.6,-11.,3.4),(-.9,0,0),(-.8,0,.1))
    return fr
def a_(s):
    def fr(t): s.set(isch=1.,w=.20*S(110.6,112.8,t),k=.5*s_beat(t));pin('in',(-.33,-.06,1.85));cam(t,'a',(.6,-11.,3.4),(.2,-8.,4.),(-.8,0,.1),(-.5,0,1.2))
    return fr
def b_(s):
    def fr(t): s.set(isch=1.,w=.20+.08*S(112.8,115.7,t),k=.5*s_beat(t));pin('endo',(-.33,-.06,1.90));pin('lad',s.lad);cam(t,'b',(.2,-7.,4.2),(-.1,-6.2,3.4),(-.55,0,2.1),(-.55,0,2.2))
    return fr
def c_(s):
    def fr(t): s.set(isch=1.,w=.28+.72*S(115.9,122.2,t)**.9,k=.5*s_beat(t));cam(t,'c',(.0,-7.4,4.),(.3,-10.5,4.),(-.6,0,1.9),(-.8,0,1.1))
    return fr
def d_(H):
    def fr(t): H.set(t,isch=1.,block=1.,dead=S(123.0,126.0,t),amp=.7);cam(t,'d',(9,-17,-1),(4,-22,1),(1.7,0,-1.4),(.6,0,0))
    return fr
def e_():
    dark(top=(.045,.075,.14));bodylight();B=Body();g=hot('pn');q=np.linspace(0,TAU,120);rg=[tubes('sq%d'%i,[np.stack([1.45*np.cos(q),-.35+1.28*np.sin(q),0*q],1)],[.035],glow('sqm%d'%i,(1.,.35,.10),2.,.9),8) for i in range(3)]
    for o in rg:o.visible_shadow=False
    def fr(t):
        k=S(129.0,130.0,t)*(1-.72*S(133.9,134.7,t)*(1-S(135.3,136.1,t)));b=.5+.5*math.sin(2.1*t);B.place(t,isch=1.,block=1.,amp=.7);put(g,(.05,-1.05,4.65),(0,0,0),(1.45+.15*b)*k+1e-4);setalpha(g.data.materials[0],.62*k)
        for i,o in enumerate(rg): put(o,(0,0,4.0+.62*i),(0,0,0),(1.18-.16*b,1.18-.16*b,1.));setalpha(o.data.materials[0],.55*k)
        pin('ch',(.1,-1.4,4.9));cam(t,'e',(-3.,-15.5,5.4),(2.,-13,5.2),(0,-.2,4.5),(0,-.2,4.6))
    return fr
def bezp(P,n=60): return catm(P,n)
def f_():
    dark(top=(.045,.075,.14));bodylight();B=Body();h=B.h;el=h.head['lowerarm01.L'];w=h.head['wrist.L'];el2=h.head['lowerarm01.R'];c=V3(.1,-.5,4.7);sh=h.head['upperarm01.L'];sh2=h.head['upperarm01.R']
    T=[catm([c,sh,el,lerp(el,w,.9)],90),catm([c,(0,-.45,6.0),(0,-.6,6.8),(0,-.95,7.25)],60),catm([c,sh2,el2],70),catm([c,(0,.2,5.0),(0,.45,5.3),(0,.50,4.6)],40)];G=[hot('s%d'%i,(1.,.16,.05),1.7) for i in range(4)];tm=[glow('tr%d'%i,(1.,.20,.06),1.6,.55,edge=.9) for i in range(4)];t0=[137.7,138.4,137.9,139.6];g=hot('pn')
    def fr(t):
        b=.5+.5*math.sin(3*t);B.place(t,isch=1.,block=1.,amp=.7);put(g,(.05,-1.05,4.65),(0,0,0),1.3+.1*b);setalpha(g.data.materials[0],.5)
        for i,(P,o) in enumerate(zip(T,G)):
            k=S(t0[i],t0[i]+.9,t);n=len(P);j=np.minimum(np.arange(n),max(int(k*(n-1)),1));x=tubes('ray%d'%i,[P[j]+np.outer(np.linspace(0,1e-3,n),V3(1,1,1))],[np.where(np.arange(n)<=k*(n-1),.30*(1-.45*np.linspace(0,1,n)),1e-4)],tm[i],20);x.visible_shadow=False;put(o,tuple(P[j[-1]]),(0,0,0),(.55+.05*b)*k+1e-4);setalpha(o.data.materials[0],.8)
        pin('arm',el);pin('jaw',(0,-1.05,7.2));pin('neck',(0,-.5,6.5));pin('back',(.1,.55,5.0));u=S(138.9,140.7,t);a=-.15+1.15*u;look((17*math.sin(a),-17*math.cos(a),6.),(0.6*(1-u),-.2,4.9),50,t,.0025)
    return fr
def lungs(name='lg',zc=4.9,k=1.):
    m=glow(name+'m',(.25,.70,1.),1.,.0,edge=-.7);o=sdf(name,lambda p:np.minimum(*[smax(smax(smin(ell(p,(g*.98*k,-.12,zc-.45),(.74*k,.80,1.15)),ell(p,(g*.72*k,-.08,zc+.55),(.50*k,.58,.95)),.5),-(ell(p,(.22,-.5,zc-.35),(.72,.8,1.05))),.12),zc-1.35-.25*(p[1]+.1)-p[2],.15) for g in(-1,1)]),(-2,-1.4,zc-1.9),(2,1.2,zc+1.9),.07,m);o.visible_shadow=False;return o
def sweat(n,h,name='sw',seed=3):
    """drops of sweat on the face"""
    r=np.random.default_rng(seed);f=np.unique(np.concatenate([np.asarray(q) for q,g in zip(h.F,h.G) if g=='body']));V=h.V[f];z0=h.tail['jaw'][2];c=V[(V[:,2]>z0+1.1)&(V[:,1]<-.75)&(np.abs(V[:,0])<.85)];P=c[r.integers(0,len(c),n)];s=Swarm(name,n,mat('swm',(.75,.92,1.),.05,coat=1.,emit=(.5,.8,1.),es=.5),sub=3);ph=r.random(n)
    def st(t,k): u=(t*.45+ph)%1.;s.set(P+np.stack([0*u,-.05-.06*u,-.75*u**2],-1),np.stack([.045+0*u,.045+0*u,.07+0*u],-1)*(k*np.minimum(u*6,1)*np.minimum((1-u)*6,1))[:,None]+1e-5)
    return st
def g_():
    dark(top=(.045,.075,.14));bodylight();B=Body();lg=lungs();st=sweat(26,B.h);sm_=hot('stom',(.45,1.,.25),1.3)
    def fr(t):
        B.place(t,isch=1.,block=1.,amp=.7);st(t,S(141.0,141.6,t));k=S(142.0,142.6,t);b=.5+.5*math.sin(4*t);put(sm_,(.35,-.75,3.15),(0,0,0),(.75+.10*b)*k+1e-4);setalpha(sm_.data.materials[0],.7);l=S(143.0,143.6,t);setalpha(lg.data.materials[0],.85*l);br=1+.03*math.sin(TAU*.9*t);lg.matrix_world=Matrix.Translation((0,0,4.9))@Matrix.Diagonal((br,br,1+(br-1)*.6,1))@Matrix.Translation((0,0,-4.9))
        pin('face',(-.55,-1.0,8.75));pin('sto',(.35,-1.2,3.15));pin('lun',(-1.05,-.8,5.3));cam(t,'g',(-4.,-16,6.4),(-1.,-15,5.8),(0,-.2,5.2),(0,-.2,5.2))
    return fr
def h_():
    dark(top=(.10,.05,.11),low=(.014,.006,.018));bodylight(3.5);B=Body('female',col=(.95,.36,.62));lg=lungs('lg',3.65,.82);sm_=hot('stom',(.45,1.,.25),1.3);g=hot('pn');ti=hot('tire',(.35,.45,1.),1.)
    def fr(t):
        z=S(152.6,154.2,t);v=B.h.pose({'neck01':((1,0,0),9*z),'head':((1,0,0),17*z)});B.mv(v)
        b=.5+.5*math.sin(3*t);B.place(t,isch=1.,block=1.,amp=.7);c=S(146.3,147.1,t)*(1-.55*S(148.6,149.4,t));put(g,(.05,-1.2,3.45),(0,0,0),(1.25+.12*b)*c+1e-4);setalpha(g.data.materials[0],.62);l=S(150.1,150.8,t);setalpha(lg.data.materials[0],.85*l);br=1+.03*math.sin(TAU*.9*t);lg.matrix_world=Matrix.Translation((0,0,3.65))@Matrix.Diagonal((br,br,1,1))@Matrix.Translation((0,0,-3.65))
        k=S(151.5,152.2,t);put(sm_,(.28,-.75,2.0),(0,0,0),(.62+.08*b)*k+1e-4);setalpha(sm_.data.materials[0],.7);put(ti,(0,-.45-.35*z,7.0),(0,0,0),(1.1*z+1e-4));setalpha(ti.data.materials[0],.6);pin('ch',(.05,-1.6,3.6));pin('lun',(-.9,-.8,4.0));pin('sto',(.28,-1.1,2.0));pin('head',(.3,-.9,7.2));cam(t,'h',(4.2,-16,5.2),(0.,-14.5,4.6),(0,-.2,3.9),(0,-.2,4.1))
    return fr
def i_():
    dark(top=(.045,.075,.14));bodylight();B=Body(col=(.34,.50,.72),a=.55);g=hot('pn',(1.,.30,.15),1.)
    def fr(t): B.place(t,isch=1.,block=1.,amp=.7);b=beat(t);put(g,tuple(B.hc+V3(.1,-.5,0)),(0,0,0),.42+.05*b);setalpha(g.data.materials[0],.42);pin('h',tuple(B.hc+V3(.1,-.6,0)));cam(t,'i',(-5,-16,5.2),(-3,-14,5.),(0,-.2,4.7),(0,-.2,4.7))
    return fr
def j_():
    dark(top=(.05,.08,.13));lamps(.8,k=.9);b=rbox('ph',(7.,.75,14.2),.34,mat('phb',(.03,.035,.045),.22,metal=.6,coat=.8),6);sc_=rbox('phs',(6.4,.05,13.5),.02,mat('phs',(.02,.03,.05),.12,coat=1.,emit=(.03,.07,.14),es=1.));T=[text('n%d'%i,'911'[:i+1],3.1,.02,mat('ntm',(1,1,1),.4,emit=(1,1,1),es=1.4)) for i in range(3)];c=lathe('cb',[(0,0),(1.15,0),(1.15,.05),(0,.05)],mat('cbm',(.05,.75,.22),.35,emit=(.05,.85,.25),es=.9),64);ic=text('ic','CALL',.80,.02,mat('ctm',(.005,.06,.02),.4));R=[tubes('rg%d'%i,[np.stack([np.cos(q_),0*q_,np.sin(q_)],1) for q_ in [np.linspace(0,TAU,90)]],[.03],glow('rgm%d'%i,(.2,1.,.45),1.6,.6),8) for i in range(3)]
    for o in R:o.visible_shadow=False
    for o,z in((b,0.),(sc_,-.38)):o.location=(0,z,0)
    def fr(t):
        n=sum(t>q for q in(161.55,161.95,162.25))
        for i,o in enumerate(T):o.hide_render=i!=n-1;put(o,(0,-.44,3.2),(math.pi/2,0,0))
        p=S(162.5,162.7,t)*(1-S(162.8,163.0,t));put(c,(0,-.40,-3.6),(math.pi/2,0,0),1-.10*p);put(ic,(0,-.50,-3.6),(math.pi/2,0,0),1-.10*p)
        for i,o in enumerate(R):u=((t-162.8)*.8+i/3)%1.;put(o,(0,-.45,-3.6),(0,0,0),(1.2+3.2*u) if t>162.8 else 1e-4);setalpha(o.data.materials[0],.8*(1-u))
        cam(t,'j',(-9,-27,4),(3,-25,1),(0,0,0),(0,0,0))
    return fr
def k_():
    dark(top=(.07,.08,.10));lamps(.55,k=.55);m=mat('asp',(.66,.66,.65),.62,coat=.05,bump=.25,bscale=7,bdist=.02,sss=.1)
    def half(sg):
        f=lambda p:smax(smax(cylf(p,(0,0,0),3.,.72,1,.22),-(np.sqrt((p[0]*1.)**2+(np.abs(p[1])-.86)**2)-.26),.05),-sg*p[0]+.10*(fbm(p[2]*1.9+20,p[1]*2+20,4,4)-.5)*2+.0,.03);return sdf('tb%d'%sg,f,(-3.3,-1.,-3.3),(3.3,1.,3.3),.06,m)
    a,b=half(1),half(-1);n=90;r=np.random.default_rng(4);V=r.normal(size=(n,3))*V3(1.1,.8,1.);Z=r.uniform(-2.6,2.6,n);R_=r.uniform(.03,.13,n);v,f=ico(1);cr=Swarm('cr',n,m,v*(1+.3*r.normal(size=(len(v),1))),f)
    def fr(t):
        k=S(166.95,167.25,t);e=max(t-166.95,0.);d=.05*0+1.15*k+.10*e*k;q=.28+.10*math.sin(t);put(a,(d,0,0),(0,.20*k,q));put(b,(-d,0,0),(0,-.24*k,q));cr.set(np.stack([0*Z,0*Z,Z],-1)+V*e*.9*np.exp(-.5*e)+V3(0,0,-.5)*e*e*.5,R_*(k>0)+1e-5);cam(t,'k',(-3,-15,5),(2.5,-13,3),(0,0,0),(0,0,0))
    return fr
def l_():
    dark(top=(.045,.075,.14));bodylight(0);B=Body();M=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Translation((0,0,-4.6));B.o.matrix_world=M;PP={};[aim_(B.h,PP,sd,(.34*g,.16,-1),(.16*g,.05,-1)) for sd,g in(('R',-1),('L',1))];V0=B.h.pose(PP);g=np.exp(-((V0[:,0]/.95)**2+((V0[:,2]-4.6)/1.3)**2))*(V0[:,1]<-.1);R=Hand('R',name='hr');L=Hand('L',name='hl');H2=[(h,np.where(np.linalg.norm(h.h.V-h.c,axis=1)<.36)[0],z,x,0) for h,z,x in((R,.20,-.04),(L,.50,.06))]
    def fr(t):
        p=.5-.5*math.cos(TAU*1.83*(t-169));k=.52*p;B.mv(V0+np.outer(g*k,V3(0,1,0)));B.place(t,M=M@Matrix.Translation((0,.55*k,0)),amp=.0,isch=1.);top=1.43-k
        for h,i,z,x,d in H2:
            ax=h.B[1];o3=V3(x,-.05,top+z);q=.34 if h.sd=='R' else -.34;h.set((0,0,0),(q,-.34,-.9),(0,-.92,.36),(.10,.08,.08,.10),(.25,.1),.12,1.,extra={'wrist.'+h.sd:(tuple(ax),-84 if np.linalg.det(h.B)>0 else 84)},fix=lambda v:v+o3-v[i].mean(0))
        cam(t,'l',(-3.3,-5.5,3.5),(-2.,-5.7,3.0),(-.15,0,1.15),(-.05,0,1.25))
    return fr
# --- ECG
def wave(x,st):
    """one lead of the ECG over time x in beats. st: 0 normal, 1 raised ST segment"""
    p=x%1.;g=lambda c,w,a:a*np.exp(-((p-c)/w)**2);return g(.17,.030,.13)+g(.315,.011,-.10)+g(.345,.0135,1.15)+g(.380,.013,-.28*(1-st))+g(.62,.060,.28)*(1-st*.2)+st*.52*sm(.365,.40,p)*(1-sm(.56,.76,p))*(1+.25*np.sin((p-.40)*6))
def ecgscene():
    dark(top=(.012,.035,.04),low=(.003,.008,.010),k=.15);gx=[np.array([[x,.12,-6.],[x,.12,6.]]) for x in np.arange(-14,14.1,.5)];gz=[np.array([[-14,.12,z],[14,.12,z]]) for z in np.arange(-6,6.1,.5)];P=gx+gz;r=[.022 if i%5==0 else .009 for i in range(len(gx))]+[.022 if i%5==2 else .009 for i in range(len(gz))];G=tubes('grid',P,[np.full(2,q) for q in r],glow('grm',(.05,.50,.38),.5,.55),4);hd=ball('hd',(0,0,0),.17,glow('hdm',(.75,1.,.9),3.,1.,edge=1.),4);n=2200;lm=glow('ln',(1,1,1),1.15,1.,attr=True);hl=ball('hg',(0,0,0),.55,glow('hgm',(.3,1.,.7),1.6,.8,edge=3.),4)
    def draw(pen,st,x0=-11.,span=22.,beats=5,mark=0.,A=2.6,zc=-.8):
        x=np.linspace(0,1,n);b=x*beats;stx=np.clip(st(b) if callable(st) else st,0,1)*np.ones(n);y=wave(b,stx);j=np.minimum(np.arange(n),max(int(pen*(n-1)),1));X=x0+span*x;P=np.stack([X[j],0*X,zc+A*y[j]],-1)+np.outer(np.linspace(0,1e-3,n),V3(1,0,1));p=b%1.;c=np.tile([.16,1.,.55],(n,1));z=sm(.355,.37,p)*(1-sm(.60,.66,p))*mark*(stx>.97);c=mix(c,[1.,.34,.10],z);tubes('ecg',[P],[np.where(np.arange(n)<=pen*(n-1),.062+.03*z,1e-4)],lm,8,[c]);put(hd,tuple(P[-1]));put(hl,tuple(P[-1]));hd.hide_render=hl.hide_render=pen>=.999;return lambda bb:(x0+span*bb/beats,-.1,zc+A*float(wave(np.array([bb]),np.array([float(np.interp(bb,b,stx))]))[0]))
    return draw
def m_():
    d=ecgscene()
    def fr(t): d(min((t-174.3)/4.3,1.),0.);cam(t,'m',(-4,-25,2),(1,-22,1),(0,0,.2),(0,0,.2))
    return fr
def n_():
    d=ecgscene()
    def fr(t):
        q=d(min((t-178.9)/3.6,1.),lambda b:sm(1.35,1.65,b),mark=S(180.6,181.3,t));pin('st',q(3.47));pin('ok',q(.47));cam(t,'n',(0,-23,1),(2.5,-16,1.),(0,0,.2),(2.9,0,.4))
    return fr
def o_():
    dark();lamps(k=.6);X=np.linspace(-11,11,900);a=np.linspace(0,TAU,120,endpoint=False);m=wet('myo',sss=.25,scale=.12,rough=.28,cap=0.,fine=5,bump=.2,bdist=.03,coat=.7,var=.12);r=np.random.default_rng(7)
    def cell(name,y,z,R,ph,holes=()):
        G,A=np.meshgrid(X,a,indexing='ij');q=.5+.5*np.sin(G*7.5+.25*np.sin(A*3)+ph);d=np.zeros_like(G)
        for hx_,ha,hr in holes:d=np.maximum(d,sm(hr,hr*.72,np.hypot(G-hx_,(np.angle(np.exp(1j*(A-ha))))*R)))
        RR=R*(1+.05*np.sin(G*.5+ph)+.02*q)-.55*d;P=np.stack([G,y+RR*np.cos(A),z+RR*np.sin(A)],-1);C=mix(np.broadcast_to(V3(.62,.12,.11),P.shape),[.95,.50,.44],q*.75);C=mix(C,[.20,.03,.05],d);return mesh(name,P,gridfaces(900,120,wrap=False)[:0].tolist() or np.stack([np.add.outer(np.arange(899)*120,np.arange(120)).ravel(),np.add.outer(np.arange(899)*120,(np.arange(120)+1)%120).ravel(),np.add.outer(np.arange(1,900)*120,(np.arange(120)+1)%120).ravel(),np.add.outer(np.arange(1,900)*120,np.arange(120)).ravel()],1),m,C)
    H=[(-2.2,math.radians(238),.62),(.9,math.radians(250),.75),(3.6,math.radians(228),.5)];cell('c1',.4,1.35,1.5,0.,H);cell('c2',1.6,4.5,1.5,2.);cell('c0',2.4,-1.2,1.3,1.);ht=halftube('capl',np.linspace(-11,11,200),.95,1.08,-1.5,1.5,wet('artw',sss=.35,scale=.1,cap=0,coat=.8,bump=.1),(.90,.45,.38),(.95,.6,.5));ht.location=(0,.3,-3.1);n=70;R_=RBC(n);p=r.uniform(0,1,(n,3));ax=r.normal(size=(n,3));N=150;b=ico(2)[0];v=np.concatenate([b*.6+V3(*o) for o in((.5,0,0),(-.35,.35,0),(-.35,-.4,.15))]);f=np.concatenate([ico(2)[1]+len(b)*i for i in range(3)]);T=Swarm('trop',N,mat('trm',(1.,.62,.08),.25,coat=.8,emit=(1.,.50,.05),es=.8),v,f);q=r.uniform(0,1,(N,4));MM=rots(N,r);src=np.array([[x,.4+1.4*math.cos(w),1.35+1.4*math.sin(w)] for x,w,_ in H])
    def fr(t):
        R_.set(np.stack([-11+(p[:,0]*22+1.6*t)%22,.2+.5*p[:,1],-3.1+(p[:,2]-.5)*1.25],-1),ax,size=.62/7.8,thin=.55);u=np.clip((t-189.3)/5.2*1.5-q[:,0],0,1);i=(q[:,1]*3).astype(int);s=src[i]+np.stack([.5*(q[:,2]-.5),0*u,.3*(q[:,3]-.5)],-1);e=np.stack([s[:,0]+1.5*(q[:,2]-.5)+2.6*np.clip(u-.55,0,1)*2,-.45+.5*q[:,3],-3.1+(q[:,3]-.5)*1.1],-1);w=sm(0,.72,u)[:,None];c=s*(1-w)+e*w+np.stack([.5*np.sin(5*u+q[:,2]*6),-.7*np.sin(np.pi*w[:,0]),0*u],-1);T.set(c,.115*np.clip(u*12,0,1)+1e-5,MM);pin('trop',(.1,-.6,-2.75));pin('cell',(-5.5,-1.0,1.6));pin('bl',(4.5,-.3,-3.1));cam(t,'o',(-2,-16,2),(1.5,-12.5,.2),(0,0,.2),(.3,0,-.5))
    return fr
def p_():
    d=ecgscene();light((-6,-12,10),(-5,0,0),1500,5);light((8,-10,4),(-5,0,0),700,5,(.8,.9,1));g=lathe('vg',[(0,-4.9),(.75,-4.75),(1.15,-4.3),(1.2,-3.6),(1.2,4.6),(1.32,4.7),(1.32,4.9),(1.1,4.9),(1.08,-3.6),(1.0,-4.2),(0,-4.7)],glass('vgl',(.85,.95,1.),.10,.5),80);l=lathe('vb',[(0,-4.65),(.70,-4.5),(1.02,-4.1),(1.07,-3.6),(1.07,2.4),(0,2.4)],mat('vbm',(.42,.008,.012),.15,coat=.8,sss=.2),80);cp=lathe('vc',[(0,4.5),(1.36,4.5),(1.42,4.7),(1.42,6.0),(1.25,6.15),(0,6.15)],mat('vcm',(.45,.18,.62),.4,coat=.3),80);N=46;r=np.random.default_rng(2);a=r.uniform(-2.7,-.45,N);z=r.uniform(-3.6,2.0,N);T=hot('tg',(1.,.55,.06),1.2);q=Swarm('tv',N,mat('trm',(1.,.62,.08),.25,coat=.8,emit=(1.,.50,.05),es=2.6),sub=2)
    for o in(g,l,cp):o.location=(-6.2,-3.,0)
    def fr(t): k=S(195.6,196.6,t);d(1.,0.,x0=-3.2,span=14,beats=3,A=2.2);q.set(np.stack([-6.2+1.09*np.cos(a),-3.+1.09*np.sin(a),z+.15*np.sin(t+a*5)],-1),(.10+.02*np.sin(3*t+a*7))*k+1e-5);put(T,(-6.2,-3.6,-.6),(0,0,0),(1.9*k+1e-4,.6,3.4*k+1e-4));setalpha(T.data.materials[0],.0);pin('tr',(-6.2+.75,-4.,.9));cam(t,'p',(-3,-26,2),(0,-24,1),(-.4,0,.3),(-.2,0,.3))
    return fr
def q_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A);K.set(1.)
    def fr(t): A.set(1.,**TEAR);F.set(A,21.4+.05*math.sin(3*t),stop=-.35,t=1.);cam(t,'q',(-2,-14,4),(0,-10.5,2.5),(0,0,0),(.4,0,0))
    return fr
def tree(h):
    w,el,sh=[{g:h.head[b+'.'+g] for g in'LR'} for b in('wrist','lowerarm01','upperarm01')];c=V3(.28,-.45,4.75);rt=V3(.20,-.45,5.0);ar=V3(.1,-.1,5.55);P={}
    for g,s in(('R',-1),('L',1)):
        P['arm'+g]=catm([w[g]+V3(0,-.02,0),lerp(el[g],w[g],.5)+V3(0,-.10,0),el[g]+V3(0,-.12,0),lerp(sh[g],el[g],.5),sh[g]+V3(-.05*s,-.05,0),V3(1.1*s,-.2,5.95),V3(.45*s,-.15,5.85),ar,rt,c],220);P['leg'+g]=catm([V3(.98*s,-.62,-.6),V3(.90*s,-.72,.75),V3(.62*s,-.35,1.55),V3(.10*s,.05,2.35),V3(.08,.15,3.4),V3(.16,.15,4.6),V3(.25,.10,5.35),ar,rt,c],260)
    return P
def r_():
    dark(top=(.045,.075,.14));bodylight();B=Body();P=tree(B.h);K=list(P);tr=tubes('tree',[P[k] for k in K],[np.linspace(.055,.11,len(P[k])) for k in K],glow('trm',(1.,.16,.10),.9,.55,edge=-.5),14);tr.visible_shadow=False;cm=mat('cath',(1.,.84,.25),.3,coat=.5,emit=(1.,.75,.15),es=1.2);tip=hot('tip',(1.,.85,.30),2.);G=[hot('e%d'%i,(1.,.75,.2),1.6) for i in range(2)]
    def fr(t):
        B.place(t,isch=1.,block=1.,amp=.7);u=S(203.9,208.5,t);Q=P['armR'];n=len(Q);j=np.minimum(np.arange(n),max(int(u*(n-1)),1));tubes('cat',[Q[j]+np.outer(np.linspace(0,1e-3,n),V3(1,1,1))],[np.where(np.arange(n)<=u*(n-1),.052,1e-4)],cm,10);put(tip,tuple(Q[j[-1]]),(0,0,0),.26*(u>0)+1e-4)
        for o,p,t1 in((G[0],P['armR'][0],204.5),(G[1],P['legR'][60],205.5)):k=S(t1,t1+.4,t)*(1-S(206.6,207.2,t));put(o,tuple(p),(0,0,0),.5*k+1e-4)
        pin('wrist',P['armR'][0]);pin('groin',P['legR'][60]);k=S(206.2,209.1,t);look(lerp((-4,-24,4.5),(-.6,-8.5,5.2),k),lerp((-.3,-.3,3.7),(.15,-.3,4.9),k),50,t,.0025)
    return fr
WIRE=lambda u:tubes('wire',[np.stack([np.linspace(-11,-11+21*max(u,.01),200),.05+0*np.zeros(200),.28+.10*np.sin(np.linspace(-11,-11+21*max(u,.01),200)*.7)],1)],[.055],mat('wim',(.86,.88,.92),.18,metal=1.,coat=.3,emit=(.8,.9,1.),es=.25),10)
def s_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A);K.set(1.)
    def fr(t): A.set(1.,**TEAR);F.set(A,21.4,stop=-.35,t=1.);u=S(209.2,211.4,t);o=WIRE(u);o.location=(0,-.75,0);pin('wire',(-5.2,-.7,.25));cam(t,'s',(-5,-10,2.5),(1,-11,2.5),(-2.5,0,0),(.6,0,0))
    return fr
def t_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A)
    def fr(t):
        e=S(212.9,214.3,t);d=S(216.5,217.2,t);A.set(1.,tear=1-.9*e,cap=.11,ex=e);lo,hi=A.span(0.);c=(lo+hi)/2;K.set(1.,squash=min(e*1.15,1.));slide=lerp(-9.5,0.,S(211.9,212.9,t));r=lerp(.30,(hi-lo)/2-.06,e);A.cen=c*e+.28*(1-e);s=stent(A,r);s.location=(slide,-.25*(1-e),0);b=balloon(A,max(lerp(r-.05,.14,d),.1),c=A.cen);b.location=(slide-9.*S(217.0,218.0,t),-.25*(1-e),0);w=WIRE(1.);w.location=(0,-.75*(1-e)-.0,(A.cen-.28));w.hide_render=t>217.4
        F.set(A,21.4+(4.*max(t-217.1,0)**1.4),stop=lerp(-.35,-5.2,S(211.9,212.8,t)) if t<217.1 else None,t=t,dens=1.);pin('bal',(1.2,-.3,c-.2));pin('stent',(-2.6,-.2,hi-.35));cam(t,'t',(-1,-11.5,3),(1,-10,2.4),(0,0,-.1),(0,0,0))
    return fr
def u_(H):
    c=hot('xc',(.35,1.,.55),1.5)
    def fr(t): k=S(220.,223.5,t);H.set(t,isch=1-k,block=1-S(219.5,221,t),amp=.72+.28*k);p=H.at(1,.40);put(c,tuple(p+V3(0,-.15,0)),(0,0,0),.5*(1-k)+1e-4);pin('op',p);cam(t,'u',(5,-24,2),(2,-22,1),(-.9,0,.1),(-.9,0,0))
    return fr
def v_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A);n=240;r=np.random.default_rng(8);q=r.uniform(0,1,(n,3));D=Swarm('drug',n,mat('dgm',(.10,.75,1.),.25,coat=.8,emit=(.05,.6,1.),es=1.1),sub=2)
    def fr(t):
        k=S(227.6,231.2,t);A.set(1.,**TEAR);K.set(1-.93*k,t,fib=1-min(k*1.5,1),fly=False);F.set(A,21.4+2.2*max(t-229.6,0)**1.3,stop=-.35 if t<229.6 else lerp(-.35,11.,S(229.6,231.3,t)),t=t);u=np.clip((t-225.3)/3.2*1.6-q[:,0]*.9,0,1);x=-10.5+u*(10.2+2.9*q[:,1]);lo,hi=A.span(x);D.set(np.stack([x,-.55+.4*q[:,2],lo+.25+(hi-lo-.5)*q[:,2]],-1),.075*(u>0)*(1-sm(.93,1.,u)*S(229,231,t))+1e-5);pin('drug',(-4.,-.5,.3));pin('clot',(1.2,-.6,.3));cam(t,'v',(-4,-12,3),(1,-11,2.5),(-1.3,0,0),(.3,0,0))
    return fr
def w_(H):
    def fr(t): H.set(t,dead=1.,stiff=1.,amp=.8);pin('dead',(2.9,-2.6,-3.2));cam(t,'w',(6,-20,0),(7.5,-15,-2),(1.2,0,-1.),(1.8,0,-2.))
    return fr
def x_(s):
    def fr(t): k=S(236.3,238.4,t);s.set(w=(1-k),isch=1.-k,scar=k,k=s_beat(t));pin('scar',(-.55,-.06,2.5));cam(t,'x',(1.8,-12,4),(.4,-10.,3.4),(-1.,0,.2),(-.9,0,.5))
    return fr
def y_(H):
    def fr(t): H.set(t,scar=1.,amp=.42,f=1.);cam(t,'y',(9,-20,0),(4,-23,1),(1.,0,-.7),(.4,0,.1))
    return fr
def z_(H):
    def fr(t): H.set(t);cam(t,'z',(-7,-26,4),(-1,-23,2.5),(0,.3,.5),(0,.3,.5))
    return fr
def n1_():
    dark(top=(.08,.075,.07));lamps(k=.5);r=np.random.default_rng(1);jag=r.normal(size=40)*.10
    def hf(nm,sg,L,c): 
        a=np.linspace(0,TAU,64,endpoint=False);x=np.linspace(0,1,60);G,A=np.meshgrid(x,a,indexing='ij');xx=sg*(G*L+(1-G)*(.13*np.interp(A,np.linspace(0,TAU,40),jag)));R=.52*np.ones_like(G);P=np.stack([xx,R*np.cos(A),R*np.sin(A)],-1);C=np.broadcast_to(V3(.93,.92,.89),P.shape).copy();ax=np.abs(xx);C=mix(C,V3(.86,.46,.14)*(1+.25*(fbm(ax*5,A*3,2)[...,None]-.5)),sm(c,c+.02,ax)) if c<9 else mix(C,[.10,.09,.085],sm(L-.55,L-.40,ax));o=mesh(nm,P,np.concatenate([gridfaces(60,64),np.stack([np.arange(59)*64+63,np.arange(1,60)*64+63,np.arange(1,60)*64,np.arange(59)*64],1),[[59*64+i,59*64+(i+1)%64,59*64+(i+2)%64,59*64+(i+2)%64] for i in []] or np.zeros((0,4),int)]),mat('cig',rough=.7,bump=.1,bscale=30,attr=True),C);return o
    a,b=hf('cl',-1,4.3,2.2),hf('cr',1,4.1,99.);tb=ball('tb',(0,0,0),(.05,.49,.49),mat('tob',(.30,.15,.05),.8,bump=1.,bscale=9,bdist=.1),3);t2=ball('tb2',(0,0,0),(.05,.49,.49),mat('tob'),3);fe=ball('fe',(0,0,0),(.05,.5,.5),mat('fem',(.90,.70,.45),.8),3);em=ball('em',(0,0,0),(.22,.50,.50),mat('emm',(.10,.07,.06),.8,emit=(1.,.20,.02),es=3.,bump=1.,bscale=8,bdist=.1),4);n=110;V=r.normal(size=(n,3));cr=Swarm('bits',n,mat('tob'),sub=1)
    def fr(t):
        k=snap(250.62,250.95,t);e=max(t-250.62,0.);M=lambda sg:Matrix.Translation((sg*.35*k,0,.5*k-1.2*e*e*0))@Matrix.Rotation(sg*.55*k,4,'Y')@Matrix.Rotation(-.35,4,'Z')
        for o,sg,x in((a,-1,0),(tb,-1,-.02),(fe,-1,-4.3),(b,1,0),(t2,1,.02),(em,1,4.1)):o.matrix_world=M(sg)@Matrix.Translation((x,0,0))
        tint(em.data.materials[0],es=3.5*(1-S(250.9,251.4,t)));cr.set(V*V3(.9,.7,1.)*e*1.6+V3(0,0,.5)*k-V3(0,0,4.)*e*e,np.stack([np.full(n,.09),np.full(n,.025),np.full(n,.025)],-1)*(k>0)+1e-5);cam(t,'1',(-2,-15,4),(1,-13.5,3),(0,0,.2),(0,0,.2))
    return fr
def n2_():
    A,F=art()
    def fr(t): A.set(.62-.06*S(252,255.5,t),cap=.18+.16*S(252,255.3,t));F.set(A,3.4*(t-240)+.5*s_beat(t),t=t);cam(t,'2',(-3,-13,3),(1,-12,2.5),(0,0,-.1),(0,0,-.1))
    return fr
def n3_():
    from human import Human
    dark(top=(.03,.10,.12));bodylight(1.);B=Body(col=(.16,.85,.72));h=B.h;X_=(1,0,0)
    fi=np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='body']));b0=h.V[fi,2].min();pass
    def fr(t):
        f=1.05;a=math.sin(TAU*f*t);b=-a;kn=lambda p:max(0,math.sin(TAU*f*t+p+.95))**1.3;P={}
        for sd,s_,p in(('R',a,0.),('L',b,math.pi)):P['upperleg01.'+sd]=(X_,-26*s_-4);P['lowerleg01.'+sd]=(X_,50*kn(p)+5);P['foot.'+sd]=(X_,-9*kn(p)+6*s_)
        for sd,s_,g in(('R',b,-1),('L',a,1)):an=.48*s_;aim_(h,P,sd,(.20*g,-math.sin(an)+.05,-math.cos(an)),(.10*g,-math.sin(an+.9),-math.cos(an+.9)))
        P['spine03']=((0,0,1),5*a);v=h.pose(P);dz=b0-v[fi,2].min();B.mv(v+V3(0,0,dz));B.place(t,M=Matrix.Translation((0,0,dz)),f=1.5);cam(t,'3',(-17,-28,4),(-9,-32,3),(0,0,1.7),(0,0,1.7))
    return fr
def n4_():
    A,F=art();A.set(1.,**TEAR);K=Clot(A)
    def fr(t): k=S(261.9,262.6,t);A.set(1.,cap=.11,tear=k);g=S(262.4,263.35,t)*.95;K.set(g,t) if t>262.3 else K.set(0.,t);F.set(A,1.8*(t-240),t=t,stop=None);cam(t,'4',(-1,-8.5,2.),(.9,-6.,1.3),(.2,0,-.4),(.9,0,-.3))
    return fr
def n5_(H):
    def fr(t): H.set(t,isch=S(263.3,264.3,t),block=1.,dead=.75*S(264.3,266.3,t),amp=.75);cam(t,'5',(4,-22,1),(6,-19,0),(.9,0,-.5),(1.2,0,-1.))
    return fr
def n6_(H):
    def fr(t): k=S(266.6,268.8,t);H.set(t,isch=1-k,block=1-k,dead=.26,amp=.75+.2*k);cam(t,'6',(5,-21,1),(-2,-26,3),(.8,0,-.3),(0,.3,.6))
    return fr
SH_=dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,M=M_,N=N_,O=O_,P=P_,Q=Q_,R=R_,S=S__,T=T_,U=U_,V=V_,W=W_,X=hx('X',X__),Y=hx('Y',Y_),Z=sl(Z_),a=sl(a_),b=sl(b_),c=sl(c_),d=hx('d',d_),e=e_,f=f_,g=g_,h=h_,i=i_,j=j_,k=k_,l=l_,m=m_,n=n_,o=o_,p=p_,q=q_,r=r_,s=s_,t=t_,u=hx('u',u_),v=v_,w=hx('w',w_),x=sl(x_),y=hx('y',y_),z=hx('z',z_));SH_.update({'1':n1_,'2':n2_,'3':n3_,'4':n4_,'5':hx('5',n5_),'6':hx('6',n6_)})
if __name__=='__main__':run(SH_,CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4,size=(1920,1080))
