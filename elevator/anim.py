"""Reel: what really happens when an elevator cable snaps. 1 unit = 10 cm in scenes with people. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from saw.anim import *
from extras import *
from trunk.anim import shake,wife,victim
CUT=[0,1.78,2.86,5.16,7.54,9.30,11.06,12.08,14.28,16.30,19.62,20.95]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
IRON=lambda:mat('iron',(.34,.37,.42),.34,metal=.75,coat=.3,bump=.12,bscale=6,bdist=.02);BRASS=lambda:mat('brass',(.86,.55,.14),.24,metal=.9,coat=.4);ROPE=lambda:mat('rope',(.62,.60,.56),.34,metal=.7,coat=.35)
# ---------- parts ----------
def strands(P,r,turn=1.1,n=6,open_=None,seed=0,back=False):
    """paths of the twisted strands of a wire rope along P; open_ = how far each point has come loose (0 = tight)"""
    P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L=L-L[-1] if back else L;T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;a=np.cross(T,V3(0,1,0));a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(T,a);o=np.zeros(len(P)) if open_ is None else np.asarray(open_);Q=[]
    for i in range(n):
        f=i*TAU/n+L*turn/r*.55*(1-.0*o);g=i*TAU/n+seed+.5*o;R=r*.58;Q.append(P+a*(R*np.cos(f)*(1-np.clip(o,0,1))+o*np.cos(g)*(1+.3*math.sin(3.7*i+seed)))[:,None]+b*(R*np.sin(f)*(1-np.clip(o,0,1))+o*np.sin(g)*(1+.3*math.cos(2.9*i+seed)))[:,None]-T*(o**1.5*.35)[:,None])
    return Q
def rope(name,parts,r): Q=[q for p in parts for q in p];return tubes(name,Q,[np.full(len(q),r*.46) for q in Q],ROPE(),8)
class Spray:
    """steady shower of sparks"""
    def __init__(s,name,n=130,seed=2,col=(1.,.62,.16),size=.07): r=np.random.default_rng(seed);s.n=n;s.o=r.uniform(0,1,n);s.d=r.normal(size=(n,3));s.d/=np.linalg.norm(s.d,axis=1)[:,None];s.q=r.uniform(.4,1.,n);s.sz=size*r.uniform(.5,1.2,n);v,f=ico(1);s.s=Swarm(name,n,glow('spray'+name,col,3.2),v,f);s.s.o.visible_shadow=False
    def set(s,t,C,d,k=1.,speed=22.,g=26.,life=.34,cone=.45):
        u=(t/life+s.o)%1;a=u*life;C=np.atleast_2d(np.asarray(C,float));v=s.d*cone+np.asarray(d,float);v=v/np.linalg.norm(v,axis=1)[:,None]*(speed*s.q)[:,None];p=C[np.arange(s.n)%len(C)]+v*a[:,None];p[:,2]-=.5*g*a*a;w=v.copy();w[:,2]-=g*a;l=np.linalg.norm(w,axis=1);z=s.sz*(1-u)**.6*k;s.s.set(p,np.stack([z*(1+.16*l),z*.35,z*.35],1)+1e-6,rotto(w));show(k>.02,s.s.o)
def tex(name,s,size,m,loc,d=.12): o=text(name,s,size,d,m,.02);o.matrix_world=TR(*loc)@FACE;return o
class Shaft:
    """elevator shaft behind the car: floors 28 apart that slide past; set(z)"""
    def __init__(s,w=17.,y=8.,col=(.20,.27,.36),n=5,lamp=(1.,.62,.24)):
        s.n=n;s.g=[];c=mat('conc',col,.85,bump=.4,bscale=1.2,bdist=.12);b=mat('beam',(.42,.20,.07),.5,metal=.2,coat=.25);lm=mat('flamp',lamp,.4,emit=lamp,es=2.6);dr=mat('fdoor',(.52,.42,.27),.35,metal=.55,coat=.4)
        for i in range(n):
            P=[bx('sw%d'%i,(-w,w),(y,y+1),(0,28.05),c,0),bx('sb%d'%i,(-w,w),(y-1.,y+.2),(-1.2,1.2),b,.12),bx('sd%d'%i,(-5.2,-.1),(y-.35,y+.2),(1.3,20.),dr,.1),bx('se%d'%i,(.1,5.2),(y-.35,y+.2),(1.3,20.),dr,.1),bx('sl%d'%i,(-2.6,2.6),(y-.6,y+.2),(21.5,22.7),lm,.2)]
            for q in(-1,1):P+=[bx('sx%d%d'%(i,q),(q*w-.6,q*w+.6),(-7,y),(0,28.05),c,0),bx('sy%d%d'%(i,q),(q*w-1.4,q*w+1.4),(-7.4,y-.1),(-1.2,1.2),b,.12)]
            s.g.append(group('sg%d'%i,P))
        s.r=[bx('rail%d'%q,(q*9.3-.35,q*9.3+.35),(1.,3.2),(-90,120),STEEL(),.05) for q in(-1,1)]
    def set(s,z):
        for i,g in enumerate(s.g):g.location=(0,0,((i*28+z)%(28*s.n))-28*(s.n//2))
class Car:
    """cabin, open towards the camera; origin = middle of the floor"""
    def __init__(s,name='car',old=False,W=8.,D=5.6,H=22.):
        wd=mat('cwall',(.42,.15,.045) if old else (.70,.72,.76),.28,coat=.6,metal=0. if old else .35);tr=BRASS() if old else STEEL();fl=mat('cfl',(.24,.05,.05) if old else (.10,.12,.16),.6);lm=mat('clamp',(1,.93,.78),.4,emit=(1.,.90,.72),es=2.4);ir=IRON()
        P=[bx(name+'f',(-W,W),(-D,D),(-.8,0),fl,.1),bx(name+'f2',(-W-.4,W+.4),(-D-.2,D),(-1.7,-.8),ir,.1),bx(name+'r',(-W-.4,W+.4),(-D-.2,D),(H,H+1.1),ir,.1),bx(name+'l',(-4.6,4.6),(-3,3),(H-.35,H+.05),lm,.1)]
        for i in range(5):P.append(bx(name+'b%d'%i,(-W+i*W*.4+.07,-W+(i+1)*W*.4-.07),(D-.5,D),(0,H),wd,.12))
        for q in(-1,1):P+=[bx(name+'s%d'%q,(q*W-.25,q*W+.25),(-D,D),(0,H),wd,.05),bx(name+'e%d'%q,(q*W-.4,q*W+.4),(-D-.3,-D+.4),(-.8,H+.3),tr,.1)]
        P.append(tubes(name+'h',[np.array([(-W+.4,D-1.3,9.4),(W-.4,D-1.3,9.4)])],[np.full(2,.28)],tr,12));P.append(bx(name+'q',(-1.6,1.6),(-1.6,1.6),(H+1.1,H+2.4),ir,.2));P.append(bx(name+'k',(-W-.6,W+.6),(-1.,1.),(H+1.0,H+2.0),mat('ybeam',(.90,.55,.03),.4,coat=.4),.15));s.g=group(name,P);s.H=H;s.lm=lm
    def set(s,z=0.,x=0.,tilt=0.): s.g.matrix_world=TR(x,0,z)@RY(tilt)
def shaftlight(k=1.,c=(0,0,10),top=(.10,.17,.30),low=(.02,.03,.06),wk=.45): world(top=top,low=low,k=wk);c=V3(*c);return [light(c+V3(-17,-34,24),c,17000*k,9,(1,.95,.88)),light(c+V3(20,-28,-4),c,5200*k,12,(1.,.60,.30)),light(c+V3(0,-14,34),c,7000*k,8,(.55,.78,1.))]
class Lines:
    """thin bright streaks that rush upwards: the feeling of falling"""
    def __init__(s,n=60,seed=3,w=15.): r=np.random.default_rng(seed);s.n=n;s.x=r.uniform(-w,w,n);s.y=r.uniform(-12,6,n);s.z=r.uniform(0,90,n);s.f=r.uniform(.8,1.6,n);s.l=r.uniform(2.,6.,n);s.s=Swarm('lines',n,glow('linem',(.75,.90,1.),1.2,.55),ico(2)[0],ico(2)[1]);s.s.o.visible_shadow=False
    def set(s,d,k=1.): s.s.set(np.stack([s.x,s.y,(s.z+d*s.f)%90-35],1),np.stack([np.full(s.n,.035),np.full(s.n,.035),s.l*max(k,.02)],1));setalpha(MC['linem'],.55*k)
def woman(): return Person('bt','female',hair='bob',haircol=(.20,.075,.02),shirt=(.55,.03,.05),pants=(.07,.06,.10),shoes=(.05,.02,.02),sleeve='long')
JAW=lambda a:{'jaw':((1,0,0),a)}
def floaty(p,t,z,k=1.,jaw=13,gaze=(0,-1,.1),x=0.,rz=0.):
    """body that has come off the floor, arms drifting up"""
    w=lambda f,a:a*math.sin(f*t);P={'upperleg01.L':((1,0,0),-24*k+w(5,4)),'upperleg01.R':((1,0,0),-10*k+w(6,5)),'lowerleg01.L':((1,0,0),40*k+w(5.5,5)),'lowerleg01.R':((1,0,0),26*k+w(4.6,6)),'neck01':((1,0,0),-7*k),**JAW(jaw)};H={sd:dict(at=(x+q*(5.0+w(6+q,.4)),-2.3,z+lerp(9.,14.6,k)+w(7+q,.5)),x=(q*.45,-.25,1),z=(q*.3,.9,.2),pole=(q,.3,-.7),curl=(.15,.12,.16,.22),spread=.55,thumb=(.1,.1)) for sd,q in(('R',-1),('L',1))};return p.act(P,(x,0,z),rz,H,gaze=gaze,extra=p.smile(-.9))
# ---------- shots ----------
def ropeset(xs,T,seed=1,r=.42,zb=None,top=60.):
    """hoist ropes that tear at times T. set(t,zcar): zcar = top of the car"""
    n=len(xs);R=np.random.default_rng(seed);zb=R.uniform(4,10,n) if zb is None else zb;u=np.linspace(0,1,110)
    def st(t,zc):
        Q=[]
        for i,x in enumerate(xs):
            a=t-T[i]
            if a<0: fr=.55*S(T[i]-.55,T[i],t);g=lambda z:np.stack([x+.05*np.sin(40*t+z*.6)*fr,0*u,z],1);h=lambda z:fr*1.1*np.exp(-((z-zb[i])/1.1)**2);z=zb[i]+(top-zb[i])*u;z2=zc+(zb[i]-zc)*u;Q+=[strands(g(z),r,open_=h(z),seed=0),strands(g(z2),r,open_=h(z2),seed=0,back=True)]
            else:
                e=zb[i]+34*(1-math.exp(-3.2*a));z=e+(top-e)*u;w=np.exp(-(z-e)/5.)*(1-math.exp(-8*a));P=np.stack([x+w*3.2*math.sin(15*a+i),-w*2.5*math.cos(12*a+i*2),z],1);Q.append(strands(P,r,open_=(.75+.5*min(a*3,1))*np.exp(-(z-e)/1.6),seed=i))
                L=max(zb[i]-(zc if a<0 else zc),2.);L=min(L,8.);v=u;c=1-math.exp(-5*a);P=np.stack([x+c*L*.42*np.sin(v*2.2+4*a+i)*v,-c*L*.30*v**2,zc+L*v*(1-.35*c*v)],1);Q.append(strands(P,r,open_=(.75+.5*min(a*3,1))*np.exp(-(1-v)*L/1.6),seed=i+3))
        rope('ropes',Q,r)
    st.zb=zb;return st
def A_():                                               # your elevator cable just snapped
    shaftlight(1.,(0,0,6));sh=Shaft();c=Car();T=.62;st=ropeset([0.],[T],r=.95,zb=[7.2]);sp=Sparks('rs',90,3,(1.,.75,.30),4.5,.13);sq=Spray('fr',60,5,(1.,.85,.5),.06);pf=Puffs('rd',14,3,smoke('rdm',(.9,.85,.75),.35,1.6,.4),1.8);L=Lines(40)
    def fr(t):
        a=max(t-T-.03,0);d=.5*105*a*a;d=min(d,8+46*a);c.set(-26-d,0,.02*math.sin(30*t)*(a>0));st(t,-1.6-d);sh.set(0);sp.set((0,-.8,7.2),(0,-.3,.1),t-T,34,26,.6,1.3);sq.set(t,(0,-.6,7.2),(0,-.5,-.2),.8*S(.05,.4,t)*(t<T),9.,20,.3,1.2);pf.set((0,-.5,7.2),t-T,(0,0,0),3.,.8,1.);L.set(-30*a,S(.1,.5,a));u=S(0,.62,t);w=S(T,1.78,t);j=shake(t,[(T,1.)],.5)
        look(lerp((6.,-33,17.),(2.6,-24,12.5),u)*(1-w)+V3(-3.5,-29,21)*w+V3(j,0,j),lerp((0,0,4.6),(0,0,6.0),u)*(1-w)+V3(0,0,-5.)*w,46,t,.004,roll=lerp(-.10,.05,u)+.10*w)
    return fr
def B_():                                               # but you won't fall
    shaftlight(.8,(0,0,10));sh=Shaft();c=Car();p=victim();L=Lines(50);lp=light((0,-3,20),(0,0,8),700,5,(1,.92,.78));lp.visible_glossy=False
    def fr(t):
        a=t-1.7;c.set(.10*math.sin(33*t),.08*math.sin(41*t),.012*math.sin(27*t));sh.set(70*a);L.set(70*a,.8);f=1.-.35*math.exp(-((t-1.98)/.09)**2);lp.data.energy=360*f;tint(MC['clamp'],None,(1.,.90,.72),2.4*f);floaty(p,t,.5+1.9*S(1.7,2.5,t)+.2*math.sin(5*t),S(1.6,2.1,t),14,(0,-1,-.22));u=S(1.78,2.86,t);look(lerp((3.6,-37,7.5),(-1.8,-29,10.5),u)+V3(.08*math.sin(50*t),0,.08*math.sin(61*t)),(0,0,lerp(11.2,12.3,u)),50,t,.003,roll=lerp(.09,-.05,u))
    return fr
def C_():                                               # go too fast, and this wheel locks
    world(top=(.10,.50,.74),low=(.012,.15,.32),k=.75);light((-13,-20,17),(0,0,0),5600,7,(1,.97,.92));light((15,-14,-3),(0,0,0),1900,9,(1,.80,.55));light((2,16,14),(0,0,0),3600,8,(.75,.9,1));red=mat('red',(.80,.03,.02),.28,coat=.7);T=4.22
    wh=[lathe('gw',[(2.6,-.55),(4.4,-.55),(4.4,-.85),(5.0,-.85),(5.0,-.55),(4.72,0),(5.0,.55),(5.0,.85),(4.4,.85),(4.4,.55),(2.6,.55)][::-1],STEEL(),160),lathe('gh',[(0,-1.),(1.1,-1.),(1.25,-.85),(1.25,.85),(1.1,1.),(0,1.)][::-1],BRASS(),64)];rim=lathe('gr',[(2.6,-.5),(2.6,.5)],STEEL(),96)
    sk=[bx('gs%d'%i,(-.42,.42),(-2.75,-1.) if False else (1.,2.8),(-.35,.35),IRON(),.1) for i in range(6)];AX=RX(math.pi/2);g=np.linspace(0,TAU,24*18,endpoint=False);ph=(g/TAU*24)%1;tr=6.15+.62*np.where(ph<.12,ph/.12,(1-ph)/.88);out=[(7.6*math.cos(a),7.6*math.sin(a)) for a in np.linspace(0,TAU,200,endpoint=False)];ho=extrude('ghs',[out,[(r*math.cos(a),r*math.sin(a)) for r,a in zip(tr,g)][::-1]],1.5,mat('housing',(.02,.22,.42),.3,coat=.6),.10);ho.matrix_world=AX;bk=lathe('gbk',[(0,0),(7.4,0)],mat('hback',(.012,.07,.16),.5),96);bk.matrix_world=TR(0,1.7,0)@AX
    q=np.linspace(0,1,40);ar=[]                              # flyweight: a fat curved arm with a claw at its end, turning about its own pin
    for i in range(2):
        a=2.05*q;c0=np.stack([3.35*np.cos(a),3.35*np.sin(a)],1);w=.50+.42*np.sin(q*math.pi)**.7;n=np.stack([np.cos(a),np.sin(a)],1);lp=np.r_[c0+n*w[:,None],[(3.35*math.cos(2.05)+1.25*math.cos(2.02),3.35*math.sin(2.05)+1.25*math.sin(2.02)),(3.35*math.cos(2.3),3.35*math.sin(2.3))],(c0-n*w[:,None]*.8)[::-1]];ar.append((extrude('fw%d'%i,[lp-V3(3.35,0,0)[:2]],.8,red,.10),lathe('fp%d'%i,[(0,-.9),(.42,-.9),(.42,.9),(0,.9)][::-1],BRASS(),32)))
    ro=np.linspace(0,1,150);sp=Sparks('gsp',80,3,(1.,.75,.25),4.,.11);gl=ball('gl',(0,0,0),1.,glow('glm',(1.,.35,.06),1.6,.0,edge=1.6),4);gl.visible_shadow=False;hb=[np.zeros(1)]
    def ang(t): x=t-2.86;return 1.2*x+3.4*x**2 if t<T else 1.2*(T-2.86)+3.4*(T-2.86)**2+.05*math.exp(-10*(t-T))*math.sin(70*(t-T))
    def fr(t):
        A=-ang(t);k=S(3.2,T-.06,t);sw=.40*k+.02*math.sin(40*t)*(t<T)
        for o in wh+[rim]:o.matrix_world=AX@Matrix.Rotation(0,4,'Z')@RZ(-A)
        for i,o in enumerate(sk):o.matrix_world=AX@RZ(-A+i*TAU/6)@TR(0,1.9,0)
        for i,(o,p) in enumerate(ar):M=TR(0,-1.25,0)@AX@RZ(-A+i*math.pi)@TR(3.35,0,0);o.matrix_world=M@RZ(-sw);p.matrix_world=M
        R=5.02;l=ro*(48+math.pi*R);P=np.stack([np.where(l<24,-R,np.where(l<24+math.pi*R,-R*np.cos((l-24)/R),R)),0*l,np.where(l<24,l-24,np.where(l<24+math.pi*R,R*np.sin((l-24)/R),24+math.pi*R-l))],1)
        tubes('grope',strands(P+0,.34,open_=None),[np.full(150,.17)]*6,ROPE(),8)
        c=[V3(4.7*math.cos(-A*1.+2.05-sw*.5+i*math.pi),-1.4,4.7*math.sin(-A+2.05-sw*.5+i*math.pi)) for i in(0,1)];c=c[int(c[1][2]>c[0][2])]*V3(1.25,1,1.25);sp.set(c,(0,-.3,.2),t-T,22,16,.6,1.2);e=math.exp(-4*max(t-T,0))*(t>T);gl.location=tuple(c);gl.scale=(1.2*e+1e-3,)*3;setalpha(MC['glm'],.5*e);u=S(2.86,T,t);w=S(T,5.16,t);j=shake(t,[(T,1.)],.35)
        look(lerp((-8,-35,7.),(4.,-31,2.),u)+V3(-2.5*w,2*w,0)+V3(j,0,j),(0,0,-.1),50,t,.004,roll=lerp(-.10,.05,u)+.05*w)
    return fr
def D_():                                               # steel jaws bite the rails, and you stop
    world(top=(.12,.20,.34),low=(.02,.03,.07),k=.7);light((-12,-18,14),(0,0,0),4200,6,(1,.96,.9));light((13,-14,-4),(0,0,0),1500,8,(1,.62,.32));light((2,13,14),(0,0,0),3200,7,(.6,.8,1));T,E=5.62,6.98;rl=bx('rl',(-.8,.8),(-1.,1.4),(-60,60),STEEL(),.06);rf=bx('rfl',(-2.6,2.6),(1.4,2.2),(-60,60),IRON(),.05);bl=[bx('rb%d'%i,(-2.2,2.2),(1.2,2.0),(-.5,.5),BRASS(),.1) for i in range(9)];nt=[bx('rn%d'%i,(-.82,.82),(-1.03,-.9),(-.10,.10),mat('dk',(.05,.055,.07),.5),0) for i in range(24)]
    red=mat('jaw',(.85,.05,.02),.28,coat=.7);ho=mat('hous',(.95,.55,.03),.32,coat=.6);J=[];tl=.20
    for q in(-1,1):
        w=extrude('jw%d'%q,[[(q*x,z) for x,z in((0,-3.),(3.0,-3.),(3.0-6*tl,3.),(0,3.))][::q]],2.3,red,.10);J.append((q,w,[bx('jt%d%d'%(q,i),(-.10,.10),(-1.25,1.05),(-.16,.16),STEEL(),.03) for i in range(9)]));h=extrude('hw%d'%q,[[(q*x,z) for x,z in((3.95+.9,-4.6),(7.6,-4.6),(7.6,6.4),(3.95-11*tl+.9,6.4))][::q]],2.9,ho,.16);h.matrix_world=FACE;[put(lathe('hb%d%d'%(q,i),[(0,-.3),(.42,-.3),(.42,.0),(.30,.12),(0,.12)][::-1],STEEL(),6),(q*(6.4+.2*i),-1.5,-3+4.1*i),(math.pi/2,0,0)) for i in range(3)]
    fl=bx('slab',(-14,14),(-3.6,4),(6.4,8.4),IRON(),.15);sq=[Spray('d%d'%q,150,7+q,(1.,.66,.20),.085) for q in(-1,1)];hb=[ball('hg%d'%q,(0,0,0),1.,glow('hgm',(1.,.30,.03),1.5,.0,edge=3.5),4) for q in(-1,1)]
    for o in hb:o.visible_shadow=False
    def zr(t): v=48.;return v*(t-5.1) if t<T else v*(T-5.1)+v*(E-T)/2*(1-(1-min((t-T)/(E-T),1))**2)
    def fr(t):
        z=zr(t);vel=0 if t>E else (1 if t<T else 1-(t-T)/(E-T));k=S(5.2,T,t);up=lerp(-2.6,1.2,k);gx=.82+ (1.2-up)*tl
        for i,o in enumerate(bl):o.location=(0,1.6,((i*9+z)%81)-40)
        for i,o in enumerate(nt):o.location=(0,-.965,((i*1.7+z)%40.8)-20)
        j=.05*vel*k
        for q,o,tt in J:
            p=V3(q*gx+j*math.sin(90*t+q),-.05,up+j*math.sin(77*t));o.matrix_world=TR(*p)@FACE
            for i,s in enumerate(tt):s.matrix_world=TR(p[0]+q*.0,p[1]-.05,p[2]-2.6+.65*i)
        kk=vel**.6*(t>T)
        for s,q in zip(sq,(-1,1)):s.set(t,[(q*.85,-1.25,up+z_) for z_ in(-2.,0,1.5,2.8)],(q*.45,-.55,1.),kk,30.,20.,.34,.5)
        for o,q in zip(hb,(-1,1)):o.location=(q*.8,-1.5,up);o.scale=(1.1,.4,3.4)
        setalpha(MC['hgm'],0.);[show(False,o) for o in hb];u=S(5.16,E,t);w=S(E-.1,7.54,t);h=shake(t,[(T,1.),(E,1.)],.35)+.05*vel*k*math.sin(80*t);look(lerp((-7.5,-24,-5.),(4.5,-20.5,2.),u)+V3(0,-2.5*w,0)+V3(h,0,h),lerp((0,0,.8),(0,0,1.0),u),50,t,.003,roll=lerp(-.10,.06,u))
    return fr
def tower(loc=(0,0,0),s=1.):
    """tall art-deco tower with setbacks, windows in vertical rows"""
    V=[];F=[];C=[];nv=0
    def wall(p0,ex,w,z0,z1,seed):
        nonlocal nv
        nx=int(w*8)+2;nz=int((z1-z0)*7)+2;X,Z=np.meshgrid(np.linspace(0,w,nx),np.linspace(z0,z1,nz),indexing='ij');col=(X/1.05)%1;row=(Z/1.25)%1;win=((col>.28)&(col<.78)&(row>.22)&(row<.80)&(X>.4)&(X<w-.4)).astype(float);id_=np.floor(X/1.05)*57+np.floor(Z/1.25)*131+seed;lit=(np.modf(np.abs(np.sin(id_*12.9898)*43758.5453))[0]>.62).astype(float);c=mix(np.broadcast_to(V3(.60,.55,.47),X.shape+(3,)),[.30,.27,.24],((col>.24)&(col<.82)).astype(float)*.8);c=mix(c,mix(np.broadcast_to(V3(.05,.08,.13),X.shape+(3,)),[1.,.74,.30],lit),win);v=np.asarray(p0)+X[...,None]*np.asarray(ex)+Z[...,None]*V3(0,0,1);V.append(v.reshape(-1,3));C.append(c.reshape(-1,3));F.append(np.asarray(gridfaces(nx,nz))+nv);nv+=v.size//3
    T=[(17,13,0,26),(13.6,10.5,26,40),(10.6,8.6,40,88),(8.4,7.,88,96)]
    for i,(w,d,a,b) in enumerate(T):
        wall((-w/2,-d/2,0),(1,0,0),w,a,b,i);wall((-w/2,d/2,0),(0,-1,0),d,a,b,i+9);wall((w/2,-d/2,0),(0,1,0),d,a,b,i+17)
    o=mesh('tw',np.concatenate(V),np.concatenate(F),mat('twm',rough=.6,coat=.15,attr=True),np.concatenate(C),smooth=False);st=mat('stone',(.55,.51,.44),.6);P=[o]+[bx('tc%d'%i,(-w/2,w/2),(-d/2+.05,d/2),(b-.05,b+.35),st,.05) for i,(w,d,a,b) in enumerate(T)];al=STEEL();P+=[lathe('tm',[(0,96),(2.7,96),(2.7,99),(2.2,99.4),(2.1,106),(1.7,106.5),(1.6,109),(.9,110.5),(.35,111),(.22,124),(0,124)][::-1],al,48)]+[bx('tf%d'%i,(-.25,.25),(-2.9,2.9),(96,105),al,.05) for i in range(2)];P[-1].rotation_euler=(0,0,math.pi/2);bpy.context.view_layer.update();g=group('tower',P);g.matrix_world=TR(*loc)@Matrix.Scale(s,4);return g
class Bomber:
    """1940s twin-engine plane with two tail fins; nose towards +x, about 10 long"""
    def __init__(s):
        m=mat('ps',(.42,.45,.36),.34,metal=.35,coat=.4);d=mat('pd',(.05,.06,.07),.3,coat=.5);gl=mat('pg',(.10,.22,.32),.06,coat=1.);r=[(0,-5.2),(.22,-5.1),(.42,-4.2),(.62,-2.5),(.72,-.5),(.74,1.6),(.70,3.0),(.52,4.2),(.28,4.9),(0,5.1)];f=lathe('pf',r[::-1],m,40);f.matrix_world=RY(math.pi/2);bpy.context.view_layer.update();P=[f,ball('pn',(4.3,0,.02),(.85,.50,.50),gl,4),ball('pc',(2.2,0,.62),(1.1,.42,.42),gl,4)]
        def wing(n,x0,c0,x1,c1,y0,y1,z0,z1,h): v=[(x0,y0,z0-h),(x0+c0,y0,z0),(x0,y0,z0+h),(x1,y1,z1-h*.5),(x1+c1,y1,z1),(x1,y1,z1+h*.5)];v=np.array(v)*1.;return mesh(n,v,[(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5),(0,2,1)],m,smooth=False)
        for q in(-1,1):P+=[wing('pw%d'%q,-.6,2.3,-.1,1.0,q*.3,q*7.2,.10,.62,.16),wing('pt%d'%q,-5.0,1.2,-4.9,1.0,0,q*2.2,.32,.36,.07),bx('pv%d'%q,(-5.35,-4.0),(q*2.2-.07,q*2.2+.07),(-.35,1.35),m,.06)];e=lathe('pe%d'%q,[(0,-1.9),(.2,-1.8),(.46,-.6),(.52,1.2),(.44,1.7),(0,1.75)][::-1],m,32);e.matrix_world=TR(1.2,q*2.2,.12)@RY(math.pi/2);P.append(e);k=lathe('ph%d'%q,[(0,0),(1.25,0)],glow('disc',(.8,.85,.9),.6,.28),40);k.matrix_world=TR(3.05,q*2.2,.12)@RY(math.pi/2);k.visible_shadow=False;P.append(k)
        bpy.context.view_layer.update();s.g=group('pl',P)
    def set(s,p,d,roll=0.,k=1.): d=nrm(np.asarray(d,float));y=nrm(np.cross(V3(0,0,1),d));z=np.cross(d,y);M=np.eye(4);M[:3,0]=d;M[:3,1]=y;M[:3,2]=z;s.g.matrix_world=TR(*p)@Matrix(M.tolist()[0:3]+[[0,0,0,1]])@RX(roll)@Matrix.Scale(k,4)
def fog(n=70,seed=3,box=((-60,60),(-14,50),(30,130)),size=(8,17),a=.5): r=np.random.default_rng(seed);P=np.stack([r.uniform(*b,n) for b in box],1);v,f=ico(4);v=v*(1+.30*(n3(v+3,2.,3)-.47))[:,None];s=Swarm('fog',n,smoke('fogm',(.66,.72,.80),a,1.7,.28),v,f);s.o.visible_shadow=False;R=r.uniform(*size,n);M=rotto(r.normal(size=(n,3)));return lambda t:s.set(P+V3(1.6*t,0,0),R[:,None]*V3(1.4,1.1,.75),None)
def city(n=70,seed=5):
    r=np.random.default_rng(seed)
    for i in range(n):x=r.uniform(-75,75);y=r.uniform(12,95);h=r.uniform(10,34)*(1.2 if y>40 else .8);w=r.uniform(6,12);c=r.uniform(.8,1.1);bx('ct%d'%i,(x-w/2,x+w/2),(y,y+w),(-2,h),mat('ctm%d'%(i%5),V3(*[(.44,.33,.27),(.38,.40,.44),(.50,.44,.36),(.30,.28,.30),(.46,.38,.32)][i%5]),.8),.1) if abs(x)>11 or y>22 else None
def sky45(): world(top=(.34,.46,.60),low=(.62,.60,.56),k=.50);light((-70,-80,130),(0,0,70),150000,30,(1,.86,.68));light((70,-50,60),(0,0,60),26000,40,(.7,.85,1))
def E_():                                               # but in 1945, a plane ...
    sky45();tower();city();f=fog(46,a=.42);pl=Bomber()
    def fr(t):
        f(t-7.5);u=(t-7.54)/1.76;p=lerp((-26.5,-62,39),(-10,-17,79),u);pl.set(p,(16,45,30),.10*math.sin(3*t)-.18,.95);q=S(7.54,9.3,t);look(lerp((-25,-86,26),(-21,-76,34),q),lerp((-6,0,60),(-4,0,72),q),50,t,.002,roll=lerp(-.08,.04,q))
    return fr
def F_():                                               # ... hit the Empire State Building
    sky45();tower();city(40);f=fog(56,5,((-46,46),(2,50),(56,118)),(6,13),.42);pl=Bomber();T=9.52;C=V3(-1.,-4.4,79);pf=Puffs('im',44,4,smoke('imm',(.13,.12,.125),.85,1.1,.25),4.);pw=Puffs('iw',30,6,smoke('iwm',(.62,.58,.56),.6,1.3,.3),3.2);fl=ball('ifl',C,1.,glow('iflm',(1.,.42,.06),2.,.0,edge=2.2),4);fl.visible_shadow=False;L=light(C+V3(0,-8,0),C,1.,4,(1,.5,.15));gs=bits('igl',150,4,(.8,.9,1.),.35,.3);r=np.random.default_rng(3);v=r.normal(size=(150,3))*V3(9,5,7)+V3(-2,-9,3)
    def fr(t):
        f(t-7.5);a=t-T;p=C+V3(-21,-32,-4)*(1-(t-9.2)/(T-9.2))*.42;pl.set(p,(21,32,4),-.1,.8);showg(a<0,pl.g);e=math.exp(-3.2*max(a,0))*(a>0);fl.scale=(9*(1-math.exp(-9*max(a,0)))*(.4+.6*e)+1e-3,)*3;setalpha(MC['iflm'],.95*e);L.data.energy=60000*e+1;pf.set(C+V3(0,-1,1),a,(-1,-4,3),6.,3.2,6.);pw.set(C+V3(0,-1,-1),a,(0,-5,2),6.,2.6,3.);b=max(a,0);gs.set(C+V3(0,-1,0)+v*b+V3(0,0,-12)*b*b,b*TAU*0+b*3,1. if a>0 else 0.,(0,0,0),.10,9.) if False else None;show(False,gs.s.o if hasattr(gs,'s') else gs.o)
        q=S(9.3,11.06,t);j=shake(t,[(T,1.)],1.2);look(lerp((-22,-58,70),(15,-52,76),q)+V3(j,0,j),lerp((-3,0,78),(0,0,79.5),q),50,t,.002,roll=lerp(-.07,.06,q))
    return fr
def G_():                                               # and cut everything
    shaftlight(1.,(0,0,6),top=(.26,.13,.08),low=(.05,.02,.02));sh=Shaft(col=(.30,.22,.18));c=Car(old=True);xs=[-3.75,-2.25,-.75,.75,2.25,3.75];T=[11.30,11.16,11.24,11.38,11.20,11.34];st=ropeset(xs,T,3,.46,zb=[8.4,5.2,9.6,6.2,8.8,4.6]);sp=[Sparks('g%d'%i,40,3+i,(1.,.70,.25),4.,.12) for i in range(6)];TD=11.42;L=Lines(50);pf=Puffs('gd',30,3,smoke('gdm',(.45,.36,.30),.32,1.8,.3),3.4)
    def fr(t):
        a=max(t-TD,0);d=min(.5*120*a*a,8+50*a);c.set(-27-d,0,.03*math.sin(26*t));st(t,-2.6-d);sh.set(0)
        for i,s in enumerate(sp):s.set((xs[i],-.6,st.zb[i]),(0,-.3,.1),t-T[i],28,26,.5,1.3)
        pf.set((0,2,26),t-11.0,(0,0,-14),9.,1.6,-6);L.set(-20*a,S(.05,.3,a));u=S(11.06,12.08,t);j=sum(shake(t,[(x,.35)],.4) for x in T);look(lerp((-8.5,-28,2.),(5.,-27,14.),u)+V3(j,0,j),lerp((0,0,6.4),(0,0,2.5),u),46,t,.003,roll=lerp(.10,-.10,u))
    return fr
def fallset(k=1.): shaftlight(.85*k,(0,0,10),top=(.12,.14,.26));sh=Shaft(col=(.26,.24,.27));c=Car(old=True);p=woman();L=Lines(80);lp=light((0,-3,20),(0,0,8),650,5,(1,.88,.68));return sh,c,p,L,lp
def H_():                                               # a woman fell 75 floors
    sh,c,p,L,lp=fallset()
    def fr(t):
        a=t-12.0;d=40*a+22*a*a;c.set(.12*math.sin(31*t),.10*math.sin(43*t),.014*math.sin(23*t));sh.set(d);L.set(d*1.1,1.);floaty(p,t,2.2+.5*math.sin(3.4*t),1.,15,(.1*math.sin(3*t),-1,.05));f=1-.5*(math.sin(37*t)>.7);lp.data.energy=650*f;u=S(12.08,14.28,t);look(lerp((-9.,-62,22.),(3.,-41,8.5),u)+V3(.10*math.sin(50*t),0,.10*math.sin(61*t)),lerp((0,0,10.),(0,0,11.2),u),50,t,.002,roll=lerp(-.10,.07,u))
    return fr
def I_():                                               # follow, because here's how she lived
    sh,c,p,L,lp=fallset()
    def fr(t):
        a=t-12.0;d=40*a+22*a*a;c.set(.08*math.sin(31*t),.06*math.sin(43*t));sh.set(d);show(False,L.s.o);lk=S(15.2,15.6,t);floaty(p,t,1.6+.35*math.sin(3.4*t),1.,lerp(13,5,lk),tuple(lerp((0,-1,.06),(0,-1,-.42),lk)));u=S(14.28,16.3,t);look(lerp((4.,-18.5,18.),(-2.6,-14.,16.8),u)+V3(.05*math.sin(50*t),0,.05*math.sin(61*t)),lerp((0,-1,15.6),(0,-1,16.),u),50,t,.002,roll=lerp(.08,-.06,u))
    return fr
def J_():                                               # the air trapped under the car got squeezed into a giant cushion
    shaftlight(.95,(0,0,8),top=(.10,.20,.36),low=(.02,.05,.11));sh=Shaft(w=10.6,col=(.22,.27,.36));fl=bx('pit',(-14,14),(-8,10),(-40,-14),mat('pitm',(.16,.18,.22),.8,bump=.4,bscale=1.2,bdist=.1),.1);c=Car(old=True);p=woman();n=950;r=np.random.default_rng(4);X=np.stack([r.uniform(-9.4,9.4,n),r.uniform(-5.6,5.6,n),r.uniform(0,1,n)],1);w=r.uniform(2,5,n);o_=r.uniform(0,9,n);s=Swarm('air',n,glow('airm',(.25,.80,1.),1.6,.85,attr=True),sub=2,col=True);s.o.visible_shadow=False;pads=[ball('pad%d'%i,(0,0,0),1.,glow('padm%d'%i,(.15,.65,1.),1.0,.5,edge=1.2),4) for i in range(4)];L=Lines(50);sz=r.uniform(.10,.24,n);lg=light((0,-6,-8),(0,0,-4),1,6,(.3,.8,1.))
    for q in pads:q.visible_shadow=False
    def zc(t): return tween(t,(16.2,34.),(16.9,16.),(17.6,1.),(18.35,-7.6),(18.75,-6.4),(19.2,-7.2),(19.7,-7.0))
    def fr(t):
        z=zc(t);b=z-1.8;B=-13.8;h=b-B;q=np.clip(1-h/26.,0,1);sh.set(0);c.set(z,.06*math.sin(37*t)*(t<18.3));k=S(18.6,17.4,t) if False else 1-S(17.6,18.6,t);floaty(p,t,z+.05+1.7*k,max(k,.12),lerp(5,13,k),(0,-1,lerp(-.12,.05,k)));P=X.copy();P[:,2]=B+.2+(h-.4)*((X[:,2]+.02*np.sin(w*t+o_))%1);P[:,0]+=.25*np.sin(w*t+o_);d=1-P[:,2]*0;C=mix(np.broadcast_to(V3(.12,.55,1.),(n,3)),[.85,1.,1.],np.full(n,q)*.8);s.set(P,sz*(1+.25*q),col=C)
        for i,o in enumerate(pads):zz=B+h*(i+.5)/4;o.location=(0,0,zz);o.scale=(9.3,5.,max(h/8*1.02,.3));setalpha(MC['padm%d'%i],.10+.55*q)
        lg.data.energy=200+3500*q
        for i in range(5):a=(t*1.6+i*.21)%1;x=-7.6+3.8*i;arrow('au%d'%i,(x,-6.4,lerp(B+1.2,b-.4,.45+.55*a)),(0,1),max(min(h*.5,4.)*S(16.6,17.2,t),.05),.34*S(16.6,17.2,t)*math.sin(math.pi*min(a*1.2,1))+.01,(1,.86,.12),)
        L.set(60*(t-16),1-S(17.,18.,t));u=S(16.3,18.4,t);v=S(18.3,19.6,t);look(lerp((-9,-66,4.),(6,-56,-3.),u)+V3(-7*v,9*v,2*v),lerp((0,0,3.),(0,0,-1.5),u)+V3(0,0,.4*v),50,t,.002,roll=lerp(.08,-.05,u))
    return fr
def K_():                                               # so think of her, when ...
    world(top=(.34,.40,.50),low=(.05,.07,.11),k=.6);light((-14,-13,15),(0,0,0),2000,5,(1,.94,.86));light((14,-9,-5),(0,0,0),1100,6,(1,.60,.32));bx('pp',(-5.2,5.2),(0,.6),(-14,14),mat('plate',(.30,.33,.38),.30,metal=.75,coat=.3,bump=.06,bscale=30,bdist=.01),.15);bx('pw',(-40,40),(.7,1.),(-40,40),mat('wallp',(.42,.17,.06),.35,coat=.5),0);T=20.42;B=[]
    for i in range(10):
        x=-2.1+4.2*(i%2);z=8.8-4.2*(i//2);s=str(10-i) if False else str(9+ (i%2)-2*(i//2)+0);k=i==5;rg=glow('bg%d'%i,(1.,.52,.10) if k else (.85,.92,1.),1.6 if k else .5,.95 if k else .35);o=[lathe('bt%d'%i,[(0,.35),(1.15,.35),(1.28,.22),(1.28,-.2)][::-1],mat('btn',(.74,.76,.80),.25,coat=.6),64),lathe('br%d'%i,[(1.36,.10),(1.36,.24),(1.66,.24),(1.66,.10)][::-1],rg,64),text('bn%d'%i,s,1.35,.06,mat('bnum',(.03,.035,.05),.5),.0)];B.append((x,z,o,rg))
    h=Pointer();ringm=B[5][3];X,Z=B[5][:2];lt=light((X,-3,Z),(X,0,Z),1,1.,(1,.5,.12))
    def fr(t):
        p=S(T-.12,T,t);d=.30*p;on=t>=T-.02
        for i,(x,z,o,rg) in enumerate(B):
            dy=d if i==5 else 0;M=TR(x,-.0+dy,z);o[0].matrix_world=M@RX(math.pi/2);o[1].matrix_world=TR(x,0,z)@RX(math.pi/2);o[2].matrix_world=TR(x,-.38+dy,z)@FACE
        setalpha(ringm,1. if on else .30);gcol('bg5',(1.,.42,.06) if on else (.85,.92,1.),2.6 if on else .5);lt.data.energy=260*on+.1;y=lerp(-7.5,-.37,S(19.66,T-.10,t))+d;w=1-S(19.66,T-.1,t);h.tip((X+.25+2.6*w,y,Z-.35-2.2*w),x=(-.55,.62,.62),z=(.10,-.75,.72),curl=(.04,1.15,1.25,1.3));u=S(19.62,20.95,t);j=shake(t,[(T+.10,1.)],.4);look(lerp((-5.5,-26,6.),(-2.2,-17,2.2),u)+V3(j,0,j),lerp((0,0,.2),(X-.9,0,Z-.3),u),50,t,.003,roll=lerp(-.08,.07,u))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_),CUT,exposure=-.1)
