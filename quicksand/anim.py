"""Reel: quicksand can't swallow you. 1 unit = 10 cm, the ground is at z = 0. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from trunk.anim import bx,lie
from car import Car
from extras import *
CUT=[0,1.62,4.44,6.06,7.28,9.08,10.02,12.88,16.18,17.12,18.80]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
JAW=lambda a:{'jaw':((1,0,0),a)}
def man(): return Person('man','male',hair='short',haircol=(.13,.055,.02),shirt=(.80,.05,.03),pants=(.05,.12,.34),shoes=(.92,.90,.84))
SAND=V3(.66,.45,.23);WET=V3(.36,.225,.115)
class Field:
    """sand with ripples and a wet, soft pool around the middle. set(time, depth of the dent, splash strength)"""
    def __init__(s,r=6.5,ymin=None,n=300,cx=0.,cy=0.):
        u=np.linspace(-1,1,n);f=lambda u:np.sinh(u*3.2)/np.sinh(3.2)*120;x=f(u)+cx;y=f(u)+cy
        if ymin is not None:y=np.r_[ymin,y[y>ymin+.02]]
        s.X,s.Y=np.meshgrid(x,y,indexing='ij');s.d=np.hypot((s.X-cx)*1.,s.Y-cy)+1.1*(fbm(s.X*.35+40,s.Y*.35+40,3)-.47);s.pool=sm(r+.5,r-.5,s.d);s.rp=.13*np.sin(s.Y*2.1+2.2*fbm(s.X*.12+30,s.Y*.12+30,7)*4)*(1-s.pool)*sm(90,40,np.hypot(s.X,s.Y));C=mix(np.broadcast_to(SAND,s.X.shape+(3,)),SAND*.74,np.clip(fbm(s.X*1.6+50,s.Y*1.6+50,4)*1.5-.35,0,1));C=mix(C,SAND*.80,sm(.02,-.10,s.rp)*.7);C=mix(C,WET,s.pool);C=mix(C,SAND*.60,np.exp(-((s.d-r)/.55)**2)*.7);s.C=C;s.F=gridfaces(*s.X.shape);s.m=mat('sand',rough=.42,coat=.45,bump=.25,bscale=14,bdist=.02,attr=True);s.r=r
    def set(s,t,dent=.25,amp=.12,h=1.5):
        q=np.hypot(s.X,s.Y);Z=s.rp-.18*s.pool+s.pool*(amp*np.sin(3.4*q-9*t)*np.exp(-q*.35)-dent*np.exp(-(np.maximum(q-h,0)/1.1)**2)+.22*np.exp(-((q-h-1.7)/.8)**2)*min(dent*3,1))+.10*np.exp(-((s.d-s.r)/.7)**2);s.o=mesh('field',np.stack([s.X,s.Y,Z],-1),s.F,s.m,s.C);return s
class Bubbles:
    def __init__(s,n=26,seed=3): r=np.random.default_rng(seed);s.a=r.uniform(0,TAU,n);s.q=r.uniform(1.9,4.6,n);s.o=r.uniform(0,1,n);s.z=r.uniform(.12,.34,n);s.s=Swarm('bub',n,mat('sandb',tuple(WET*1.25),.18,coat=.9),sub=3)
    def set(s,t,k=1.):
        u=(t*.9+s.o)%1;R=s.z*np.sqrt(u)*(u<.92)*k+1e-4;s.s.set(np.stack([s.q*np.cos(s.a),s.q*np.sin(s.a),-.14+0*u],1),np.stack([R,R,R*.8],1))
def beachsky(k=1.,dusk=0.):
    world(top=tuple(lerp((.16,.48,.86),(.16,.17,.36),dusk)),low=tuple(lerp((.74,.88,.95),(.98,.56,.30),dusk)),k=.9);light((-16,-28,28),(0,0,4),9000*k,9,tuple(lerp((1,.95,.86),(1,.80,.62),dusk)));light((20,-20,8),(0,0,4),2500*k,12,(1,.9,.8));light((2,30,20),(0,0,6),7500*k,11,tuple(lerp((.85,.93,1),(1,.62,.40),dusk)))
class Sea:
    """sea that rolls in: yf = where its edge is, h = height of the front"""
    def __init__(s,nx=220,ny=200): s.x=np.linspace(-110,110,nx);s.v=np.linspace(0,1,ny);s.F=gridfaces(nx,ny);s.m=mat('seam',rough=.10,coat=.9,attr=True)
    def set(s,t,yf,h=.4,far=230.):
        X,V=np.meshgrid(s.x,s.v,indexing='ij');e=yf+2.4*np.sin(X*.10+.8*t)+1.3*np.sin(X*.27-1.3*t)+.004*X**2;D=V**2.4*(far-yf);Y=e+D;f=1-np.exp(-D/.9);b=np.exp(-((D-3.2)/3.)**2);w=.35*np.sin(D*.55-2.6*t+.05*X)*sm(4,14,D)*np.minimum(1,30/(D+1));n=fbm(X*.35+60+.3*t,D*.6+40-1.2*t,4);Z=.05+h*f*(.55+.9*b)+w+.16*(n-.47)*f;C=mix(np.broadcast_to(V3(.05,.34,.40),X.shape+(3,)),[.01,.10,.22],sm(6,60,D));fo=np.clip(sm(2.0,.2,D+2.4*(n-.5))+sm(.60,.74,n)*sm(40,6,D)*.8+np.exp(-((np.sin(D*.55-2.6*t+.05*X)-1)/.10)**2)*sm(5,14,D)*sm(110,30,D)*.7,0,1);C=mix(C,[.70,.77,.80],fo);s.o=mesh('sea',np.stack([X,Y,Z],-1),s.F,s.m,C);return s
class Section:
    """ground cut open: sand surface, layers at the back, see-through wet sand in front and grains in between"""
    def __init__(s,y0=-2.0,y1=2.6,n=900,box=(-7,7,-14,-.4)):
        s.f=Field(ymin=y0,r=7.5,n=240);nx,nz=340,300;x=np.linspace(-40,40,nx);z=np.linspace(-40,-.05,nz);X,Z=np.meshgrid(x,z,indexing='ij');w=Z+.9*fbm(X*.10+20,Z*.05+20,3)+.25*np.sin(X*.3);C=mix(np.broadcast_to(V3(.50,.31,.15),X.shape+(3,)),[.30,.18,.085],sm(-1,-22,Z));C=mix(C,[.62,.42,.22],.45*np.exp(-((((w*.55)%1)-.5)/.13)**2));w1,w2=worley(X*1.4+90,Z*1.4+90,5);C=mix(C,[.72,.54,.32],sm(.30,.12,w1)*.55);mesh('bk',np.stack([X,y1+0*X,Z],-1),gridfaces(nx,nz),mat('bkm',rough=.7,coat=.2,attr=True),C);o=mesh('fr',np.array([(-60,y0,-60),(60,y0,-60),(60,y0,-.10),(-60,y0,-.10)]),np.array([(0,1,2,3)]),glow('frm',(.62,.38,.17),.75,.26));o.visible_shadow=False;light((-7,-15,-3),(0,0,-6),900,6,(1,.95,.86));light((9,-13,-9),(0,0,-6),420,6,(1,.85,.7))
        r=np.random.default_rng(6);s.n=n;s.P=np.stack([r.uniform(box[0],box[1],n),r.uniform(y0+.05,y0+.35,n),r.uniform(box[2],box[3],n)],1);s.ph=r.uniform(0,9,(n,2));s.R=r.uniform(.05,.15,n);s.sw=Swarm('grain',n,mat('grm',rough=.4,coat=.4,attr=True),sub=2,col=True);s.C=np.array([(.80,.58,.32),(.58,.36,.17),(.92,.78,.55),(.42,.25,.12)])[r.integers(0,4,n)]
    def set(s,t,amp=.10,dent=.2,pull=0.): s.f.set(t,dent,amp);k=.05+.25*amp;P=s.P+np.stack([k*np.sin(2.2*t+s.ph[:,0]),0*s.R,k*np.cos(1.9*t+s.ph[:,1])+pull*np.exp(-(s.P[:,0]/2.4)**2)],1);s.sw.set(P,s.R,col=s.C);return s
def stand(p,t,d,hands,P=None,x=0.,y=0.,rz=0.,gaze=(0,-1,0),k=1.,smile=0.,**kw): return p.act(dict(P or {}),(x,y,-d),rz,hands,gaze=gaze,extra=p.smile(smile),**kw)
def flail(t,z,k=1.,y=-2.2): return {sd:dict(at=(q*(3.3+.6*math.sin(9*t+q)),y,z+1.3*k*math.sin(11*t+1.4*q)),x=(q*.25,-.35,1),z=(-q*.1,1,.3),pole=(q,.3,-.8),curl=(.10,.08,.10,.14),spread=.6,thumb=(.05,.05)) for sd,q in(('R',-1),('L',1))}
def tug(p,t,d,dz,gaze=(0,-1,-.5)):
    """one knee up in front, both hands under it, pulling hard"""
    k=max(dz,0);P={'spine03':((1,0,0),24-9*k),'spine02':((1,0,0),12-5*k),'neck01':((1,0,0),-14),'upperleg01.R':((1,0,0),-62-7*k),'lowerleg01.R':((1,0,0),66+6*k),'upperleg01.L':((1,0,0),6),**JAW(9+7*k)};p.act(P,(0,0,-d));c=p.bone('lowerleg01.R')
    return p.act(P,(0,0,-d),0.,{sd:dict(at=c+V3(x,-.15,-.75),x=(q*-.55,-.55,.25),z=(q*.75,-.55,-.25),pole=(q,.6,.1),curl=(.40,.44,.48,.52),thumb=(.2,.2)) for sd,q,x in(('R',-1,-.85),('L',1,.80))},gaze=gaze,extra=p.smile(-.6))
JRK=(6.22,6.62,7.02)
def jerk(t,T): a=min([t-x for x in T if t>=x]+[9]);b=min([x-t for x in T if x>t]+[9]);return .75*math.exp(-4*a)*math.cos(9*a)*(a<9)-.35*S(.22,0,b)
# ---------- shots ----------
def A_():                                               # quicksand can't swallow you
    beachsky();f=Field();p=man();b=Bubbles();sea=Sea()
    def fr(t):
        d=lerp(11.3,13.9,S(0,.62,t))-3.4*S(.72,1.45,t)+.18*math.sin(6*t);f.set(t,.35,.22);b.set(t);sea.set(t,62,.4);stand(p,t,d,flail(t,18.6-d,1-.5*S(1.0,1.5,t)),{'neck01':((1,0,0),-10),**JAW(17-8*S(.9,1.4,t))},gaze=(0,-1,.12));u=S(0,1.62,t);j=.05*math.sin(31*t);look(lerp((1.8,-13.5,8.6),(-2.4,-20.,9.6),u)+V3(j,0,j),lerp((0,-.6,3.2),(0,0,3.8),u),50,t,.006,roll=lerp(.10,-.06,u))
    return fr
def B_():                                               # you're lighter than it is, so you stop sinking at your waist
    beachsky();s=Section();p=man();sp=glow('lvm',(.35,1.,.65),2.2,.95);lv=bx('lv',(-6.5,6.5),(-2.15,-2.05),(-.07,.07),sp,0);lv.visible_shadow=False
    def fr(t):
        d=lerp(2.2,12.2,S(1.5,2.85,t))-2.5*S(2.95,3.55,t)+.35*math.exp(-3*max(t-3.55,0))*math.sin(9*(t-3.55))*(t>3.55)+.06*math.sin(3*t);s.set(t,.16,.25);stand(p,t,d,flail(t,16.8-d,.7-.5*S(3.4,3.9,t),-1.2),{'upperleg01.R':((1,0,0),-6-5*math.sin(7*t)),'upperleg01.L':((1,0,0),-6+5*math.sin(7*t)),**JAW(12-8*S(3.4,3.9,t))},gaze=(0,-1,-.1),smile=.5*S(3.5,3.9,t));k=spring(2.95,t,.5,11) if t>2.95 else 0
        for i,x in enumerate((-2.6,0,2.6)):arrow('up%d'%i,(x,-2.4,-d-.35+.35*math.sin(8*t+i)-.5*abs(i-1)),(0,1),2.6*k+.01,.42*k+.01,(.20,1.,.50))
        q=spring(3.62,t,.5,12) if t>3.62 else 0;lv.matrix_world=TR(0,-2.1,0)@Matrix.Diagonal((max(q,.001),1,1,1));show(q>.02,lv);u=S(1.62,4.44,t);look(lerp((3.,-39,6.),(-2.,-33,1.5),u),lerp((0,0,-1.),(0,0,-1.6),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def C_():                                               # the real trap is your foot
    beachsky(.8);s=Section(n=500);p=man();r=np.random.default_rng(12);n=1500;a=r.uniform(0,TAU,n);q=1.0+2.6*r.uniform(0,1,n)**.8;C=np.array([(.84,.62,.36),(.60,.38,.18),(.95,.82,.60),(.45,.27,.13)])[r.integers(0,4,n)];R=r.uniform(.09,.20,n);sw=Swarm('pk',n,mat('grm',rough=.4,coat=.4,attr=True),sub=2,col=True);y=r.uniform(-1.95,1.2,n)
    def fr(t):
        d=9.7;s.set(t,.10,.2);j=.22*math.sin(8*t)*S(5.4,5.7,t);stand(p,t,d-.10*abs(j),flail(t,7,.3,-1.),{'upperleg01.R':((1,0,0),-6+4*j),'upperleg01.L':((1,0,0),-6)});c=p.bone('foot.R')+V3(0,-.6,-.1);k=S(4.7,5.5,t);rr_=q*lerp(1.55,1.,k)*(1+.03*np.sin(6*t+a*3));P=np.stack([c[0]+rr_*np.cos(a)*1.05,y,c[2]+rr_*np.sin(a)*.85],1);ok=(np.hypot((P[:,0]-c[0])/1.05,(P[:,2]-c[2])/.72)>.98)|(y>.4);sw.set(P,R*ok*(np.hypot(P[:,0]-c[0],P[:,2]-c[2]-2.2)>.0)+1e-4,col=C);g=spring(5.42,t,.5,12) if t>5.42 else 0
        for i,an in enumerate((math.pi,0,math.pi*1.25,-math.pi*.25)):dv=V3(math.cos(an),0,math.sin(an));e=1.35+.16*math.sin(10*t);arrow('pr%d'%i,(c[0]+dv[0]*e,-2.6,c[2]+dv[2]*e*.8),(-dv[0],-dv[2]),1.5*g+.01,.24*g+.01,(1.,.22,.05))
        u=S(4.44,5.5,t);v=S(5.5,6.06,t);look(lerp((1.5,-30,0.),(c[0]+1.6,-14.5,c[2]+1.6),u)+V3(-.8*v,1.*v,0),lerp((0,0,-3.),(c[0],0,c[2]+.15),u),50,t,.004,roll=lerp(.05,-.06,u))
    return fr
def D_():                                               # yanking it out can take ...
    beachsky();f=Field(cx=-.9,cy=-.4,r=5.5);p=man();b=Bubbles(18);sea=Sea()
    def fr(t):
        dz=jerk(t,JRK);f.set(t,.30,.10+.12*abs(dz));b.set(t,.8);sea.set(t,62,.4);tug(p,t,5.5-.42*dz,dz);u=S(6.06,7.28,t);j=sum(shake(t,[(x,.5)],.16) for x in JRK);look(lerp((-9.5,-23.5,5.5),(-4.5,-20.5,8.6),u)+V3(j,0,j),lerp((-.2,-.8,4.9),(-.2,-.8,5.9),u),50,t,.005,roll=lerp(.09,-.04,u))
    return fr
def E_():                                               # ... as much force as lifting a car
    beachsky();f=Field(r=.1);p=man();c=Car('ca',(.90,.60,.02),plate='');sea=Sea();T=7.46
    def fr(t):
        k=S(7.28,8.35,t);tr=.07*math.sin(43*t);h=lerp(14.9,18.9,k)+tr+.25*math.sin(7*t)*k;f.set(t,.0,0.);sea.set(t,62,.4);kn=22*(1-k);H={sd:dict(at=(q*lerp(3.1,3.6,k),-.7,h),x=(q*.35,-.5,.35),z=(0,.0,-1),pole=(q,.1,-.8),curl=(.05,.05,.05,.05),spread=.3,thumb=(.1,.1)) for sd,q in(('R',-1),('L',1))};p.act({'upperleg01.L':((1,0,0),-kn),'upperleg01.R':((1,0,0),-kn),'lowerleg01.L':((1,0,0),2*kn),'lowerleg01.R':((1,0,0),2*kn),'foot.L':((1,0,0),-kn),'foot.R':((1,0,0),-kn),'neck01':((1,0,0),-6),**JAW(9+3*math.sin(20*t))},(0,0,-17.5*.10*0),0.,H,gaze=(.0,-1,.1),extra=p.smile(-.6));c.set(TR(0,2.5,h+.55)@RY(.035*math.sin(5*t)*k)@RZ(math.pi+.30-.18*k));u=S(7.28,9.08,t);look(lerp((-9,-46,5.),(7.,-56,9.),u),lerp((0,0,13.5),(0,0,16.),u),50,t,.004,roll=lerp(.06,-.05,u)+.004*math.sin(43*t))
    return fr
def F_():                                               # so don't pull
    beachsky();s=Section(n=600);p=man();T=9.56
    def fr(t):
        dz=jerk(t,(9.12,9.42))*(t<T+.3)-.3*S(T,T+.2,t);s.set(t,.10+.1*abs(dz),.3,.25*dz);tug(p,t,6.4-.38*dz,dz);cross('nx',(0,-5.2,3.2),1.35*(spring(T,t,.5,13) if t>T else 1e-3)+1e-3,1.);u=S(9.08,10.02,t);j=shake(t,[(T,.9)],.4);look(lerp((-3.,-33,5.),(2.,-29,3.),u)+V3(j,0,j),lerp((0,0,2.),(0,0,2.6),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
def G_():                                               # lean back, and wiggle, until water loosens the sand
    beachsky();s=Section(y0=-3.0,y1=3.4,n=700,box=(-10,10,-13,-.4));p=man();r=np.random.default_rng(4);n=170;o=r.uniform(0,1,(n,4));wt=Swarm('wat',n,mat('watm',(.10,.52,1.),.06,coat=1.,emit=(.10,.50,1.),es=.9),sub=2);al=glow('halo',(.15,.60,1.),1.1,.42,edge=1.2)
    def fr(t):
        lean=S(10.0,10.75,t);wg=S(10.7,11.0,t);fl=S(11.7,12.75,t);th=lerp(.10,.98,lean)+.32*fl;d=lerp(8.6,6.4,lean)-3.5*fl;x0=lerp(.5,6.6,lean)+1.6*fl;R=np.array((RY(-th)@RZ(math.pi/2)).to_3x3());loc=V3(x0,0,-d);ax=R@V3(0,0,1);sh=loc+14.0*ax;a=wg*13*math.sin(12*t);P={'upperleg01.R':((1,0,0),-8-a),'upperleg01.L':((1,0,0),-8+a),'lowerleg01.R':((1,0,0),10+.9*abs(a)),'lowerleg01.L':((1,0,0),10+.9*abs(a)),'neck01':((1,0,0),16*lean),**JAW(5)}
        H={sd:dict(at=sh+V3(lerp(1.5,-2.6,lean),q*3.6,lerp(-1.5,-.2,lean)+.2*math.sin(5*t+q)),x=(lerp(.6,-.45,lean),q*.8,.05),z=(.1,0,1),pole=(0,q*.4,-1),curl=(.05,.05,.06,.08),spread=.5,thumb=(.05,.05)) for sd,q in(('R',-1),('L',1))};lie(p,P,loc,R,H,gaze=(0,-1,-.1),extra=p.smile(.4*fl));s.set(t,.10+.14*wg,.2)
        hip=.5*(p.bone('upperleg01.L')+p.bone('upperleg01.R'));u=(o[:,0]+t*.75)%1;c=loc+(hip-loc)*(1-u)[:,None];L=V3(ax[2],0,-ax[0]);sd=(o[:,1]*2-1)[:,None];Q=c+L*sd*(1.5+.5*np.sin(5*t+o[:,2]*9))[:,None]+V3(0,-1,0)*(.6+1.6*o[:,3])[:,None];wt.set(Q,(.10+.11*o[:,2])*wg*(Q[:,2]<-.2)*np.minimum(1,np.minimum(u,1-u)*8)+1e-4);v=np.linspace(-.12,1.0,24);hal=tubes('hal',[loc+(hip-loc)*v[:,None]+V3(0,.6,0)],[np.maximum(2.3*np.sin(np.clip((v+.12)/1.12,0,1)*math.pi*.94+.09)**.6,.02)*max(S(10.95,11.9,t),.01)],al,28);hal.visible_shadow=False
        q=S(10.02,11.0,t);w=S(11.6,12.88,t);look(lerp((6.,-39,5.),(-1.5,-41,2.),q)+V3(1.5*w,-1.*w,2.*w),lerp((.5,0,1.),(-.3,0,.4),q)+V3(.3*w,0,0),50,t,.004,roll=lerp(-.05,.04,q))
    return fr
def H_():                                               # follow, because the next part is what actually kills people
    beachsky(.95,.85);f=Field(r=5.5);p=man();sea=Sea();b=Bubbles(14)
    def fr(t):
        k=S(14.3,14.9,t);dz=.35*jerk(t,(13.05,13.55,14.05));f.set(t,.28,.10);b.set(t,.8);sea.set(t,lerp(105,64,S(12.9,16.2,t)),.5+.5*S(14.,16.,t));H={'R':dict(at=(-3.2,-1.2,6.6+.25*math.sin(4*t)),x=(-.55,-.5,-.35),z=(-.4,-.3,1),pole=(-1,.4,-.6),curl=(.15,.18,.2,.25),spread=.3,thumb=(.1,.1)),'L':dict(at=lerp((3.3,-1.2,6.8),(4.7,1.6,9.4),k),x=lerp((.6,-.5,-.3),(.42,.9,.12),k),z=(.1,-.2,1),pole=(1,.2,-.8),curl=(.05,lerp(.18,.8,k),lerp(.2,.85,k),lerp(.25,.9,k)),spread=.1,thumb=(.4,.4))};stand(p,t,5.0-dz,H,{'neck01':((0,0,1),30*math.sin(1.9*(t-12.9))*(1-k)+62*k),'spine03':((0,0,1),16*k),**JAW(6+5*k)},gaze=(.55*k,-1,0));u=S(12.88,14.6,t);v=S(14.4,16.18,t);look(lerp((-5.,-27,5.),(3.0,-22,7.4),u)+V3(2.6*v,4.*v,2.6*v),lerp((0,0,7.4),(0,0,8.2),u)+V3(.9*v,3*v,.6*v),50,t,.005,roll=lerp(.06,-.05,u))
    return fr
def I_():                                               # it isn't the sand
    beachsky(.95,.85);f=Field(r=5.5);p=man();sea=Sea();b=Bubbles(14)
    def fr(t):
        f.set(t,.28,.08);b.set(t,.8);sea.set(t,56,1.);h=S(16.2,16.45,t);H={sd:dict(at=(q*(3.4+.8*h),-2.6,lerp(3.2,5.2,h)),x=(q*.85,-.45,.25),z=(q*.1,.25,-1),pole=(q*.4,.6,-1),curl=(.12,.12,.16,.2),spread=.35,thumb=(.05,.05)) for sd,q in(('R',-1),('L',1))};stand(p,t,9.7-.05*math.sin(5*t),H,{'neck01':((0,1,0),7*math.sin(9*t)*h),**JAW(5)},gaze=(0,-1,-.1));cross('nx',(0,-6.4,1.4),.52*(spring(16.68,t,.5,13) if t>16.68 else 1e-3)+1e-3,1.);u=S(16.18,17.12,t);j=shake(t,[(16.68,.6)],.25);look(lerp((3.,-22,9.),(-1.,-18.5,8.),u)+V3(j,0,j),lerp((0,0,3.8),(0,0,3.2),u),50,t,.005,roll=lerp(-.05,.04,u))
    return fr
def J_():                                               # it's the tide, coming in
    beachsky(.95,.85);f=Field(r=5.5);p=man();sea=Sea();sp=Sparks('dr',90,5,(.85,.95,1.),1.6,.16)
    def fr(t):
        w=S(17.0,18.55,t);yf=lerp(46,-9,w**1.15);f.set(t,.28,.12);sea.set(t,yf,lerp(2.4,2.5,w));k=S(17.25,17.6,t)*(1-S(18.0,18.3,t));stand(p,t,9.7-.4*S(18.2,18.7,t),flail(t,8.9,.6+.6*w),{'neck01':((0,0,1),75*k),'spine03':((0,0,1),26*k),**JAW(8+12*S(17.6,18.2,t))},gaze=(.5*k,-1,.1));sp.set((0,2.5,2.5),(0,-.5,1),t-18.05,13,14,.9,2.4);u=S(17.12,18.8,t);look(lerp((-3.,-21,5.6),(1.8,-15.5,7.4),u)+V3(0,0,.05*math.sin(30*t)),lerp((0,3,5.2),(0,0,4.6),u),50,t,.006,roll=lerp(-.08,.09,u))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_),CUT)
