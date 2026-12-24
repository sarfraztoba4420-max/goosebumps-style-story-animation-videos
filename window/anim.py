"""Reel: the little hole in a plane window. Seat view: 1 unit = 2.7 cm. Cutaway: cabin left, sky right. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from saw.anim import Pointer,bx
from bullet.anim import Clouds
from extras import *
CUT=[0,3.00,4.78,6.98,8.32,11.96,14.80,16.24,18.94,21.46]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
W,H=4.3,6.2;HZ=-4.3                                      # half width, half height, height of the hole
def rr(w,h,n=200,p=3.4):
    a=np.linspace(0,TAU,n,endpoint=False);c,s=np.cos(a),np.sin(a);return np.stack([w*np.sign(c)*np.abs(c)**(2/p),h*np.sign(s)*np.abs(s)**(2/p)],1)
def ring(name,prof,m,w=W,h=H,n=200):
    """surface that follows the window outline; prof: (distance outwards, depth y)"""
    P=[np.insert(rr(w+o,h+o,n),1,y,axis=1) for o,y in prof];return mesh(name,np.stack(P,1).reshape(-1,3),gridfaces(n,len(P),wrap=True),m)
def pane(name,y,th,fill,edge,w=W,h=H,hole=None,n=200):
    """one window pane: faint glass, solid bright edge, optional little hole"""
    q=rr(w,h,n);e=ring(name+'e',[(-.22,-th/2),(0,-th/2),(.06,-th/3),(.06,th/3),(0,th/2),(-.22,th/2)],edge,w,h,n);k=np.linspace(0,1,14);P=np.stack([np.insert(q*x,1,-th/2,axis=1) for x in k],1);f=mesh(name+'f',P.reshape(-1,3),gridfaces(n,14,wrap=True),fill);f.visible_shadow=False;e.visible_shadow=False;o=[e,f]
    if hole:
        r=lathe(name+'h',[(hole+.05*math.cos(a)+.03,.16*math.sin(a)) for a in np.linspace(0,TAU,13)],mat('holer',(.95,.97,1.),.15,coat=1.,emit=(.8,.9,1.),es=.4),48);r.matrix_world=TR(0,-th/2,HZ)@RX(math.pi/2);d=lathe(name+'d',[(0,0),(hole,0)],mat('holed',(.02,.05,.10),.3),40);d.matrix_world=TR(0,-th/2-.03,HZ)@RX(math.pi/2);o+=[r,d]
    for x in o:x.matrix_world=TR(0,y,0)@x.matrix_world
    return o
def frost(y,n=90):
    r=np.random.default_rng(6);P=[];R=[]
    for i in range(n):
        a=r.uniform(0,TAU);q=.34+.5*r.uniform()**2;L=r.uniform(.35,1.25)*(1.1-.5*q);b=a+r.normal()*.35;u=np.linspace(0,1,7);P.append(np.stack([q*math.cos(a)+u*L*np.cos(b+.25*u*np.sin(i)),0*u+y,HZ+q*math.sin(a)+u*L*np.sin(b+.25*u*np.sin(i))],1));R.append(.022*(1-u)+.004)
    o=tubes('frost',P,R,glow('frostm',(.93,.97,1.),1.1,.75),5);o.visible_shadow=False;return o
def seat():
    """view from the seat: cabin wall, window recess, clouds outside"""
    world(top=(.10,.40,.88),low=(.62,.84,1.),k=.95);light((-9,-24,20),(0,0,0),5200,10,(1,.95,.88));light((12,-20,-6),(0,0,-2),1500,10,(1,.9,.8));light((3,30,18),(0,0,0),9000,10,(1,.97,.9));m=mat('cabw',(.80,.79,.75),.42,coat=.25,bump=.10,bscale=30,bdist=.006);k=mat('cabk',(.62,.61,.58),.5);ring('wall',[(60,-.0),(14,0),(3.4,0),(2.6,.05),(2.1,.30),(1.9,.32),(1.3,.05),(1.0,.0),(.75,.08),(.55,.35),(.28,1.3),(.1,2.0)],m);ring('gask',[(.12,1.9),(-.10,1.85),(-.16,2.05),(-.12,3.1),(.2,3.2)],mat('gask',(.05,.055,.06),.55,coat=.2));bx('blind',(-W-.4,W+.4),(1.15,1.4),(4.7,9),m,.08);bx('tab',(-1.,1.),(.92,1.2),(4.75,5.05),k,.08)
    r=np.random.default_rng(5);n=42;C=np.stack([r.uniform(-90,90,n),r.uniform(70,170,n),r.uniform(-46,-24,n)],1);cl=Clouds(C,r.uniform(7,15,n),name='sea',es=.35);w=mat('wingm',(.66,.70,.76),.25,metal=.4,coat=.5);v=np.array([(2,26,-15.),(12,26,-15),(17,62,-10.5),(13.5,62,-10.5)]);u=v-V3(0,0,1.1);mesh('wing',np.concatenate([v,u]),np.array([(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),w,smooth=False)
    g1=glow('gin',(.85,.93,1.),1.,.05);g2=glow('gmid',(.85,.93,1.),1.,.05);pane('pm',2.35,.25,g2,mat('ped',(.75,.88,.95),.15,coat=1.),W+.05,H+.05,.17);frost(2.15);bx('shn',(-.35,.35),(.9,.91),(-9,9),glow('shm',(1,1,1),1.,.10),0).matrix_world=TR(-1.6,.95,1.)@RY(.55);bx('shn2',(-.12,.12),(.9,.91),(-9,9),glow('shm',(1,1,1),1.,.10),0).matrix_world=TR(-.6,.95,1.)@RY(.55)
    cl.set();return cl
# ---------- cutaway ----------
XI,XM,XO=(-3.30,-3.02),(-.62,.0),(2.35,3.35);ZT=7.2
class Cut:
    """window cut in half from the side: plastic inner layer, spare with the hole, thick outer pane, frame and seals"""
    def __init__(s,air=260,finger=False):
        world(top=(.20,.55,.95),low=(.06,.25,.58),k=.8);light((-10,-19,15),(0,0,0),3000,7,(1,.97,.93));light((13,-15,-4),(0,0,0),1100,9,(1,.9,.8));light((2,16,14),(0,0,0),3600,8,(.75,.9,1))
        a_=mat('alu',(.62,.66,.72),.28,metal=.55,coat=.4,bump=.08,bscale=5,bdist=.01);ru=mat('rub',(.045,.05,.055),.6,coat=.15);pl=mat('trim',(.86,.84,.78),.4,coat=.3);ins=mat('insu',(.95,.72,.20),.9,bump=.8,bscale=2.2,bdist=.12)
        for q in(-1,1):
            z=lambda a,b:(min(q*a,q*b),max(q*a,q*b));n='tb'[q>0];bx('fr'+n,(-1.3,4.4),(-1.,3),z(ZT+.55,ZT+2.0),a_,.12);bx('fl'+n,(3.52,4.42),(-1.03,3),z(ZT-.7,ZT+20),a_,.12);bx('ru'+n,(-1.0,3.45),(-.92,3),z(ZT-.55,ZT+.62),ru,.18);bx('ru2'+n,(-1.0,-.68),(-.92,3),z(ZT-1.0,ZT+.62),ru,.12);bx('in'+n,(-2.6,3.4),(-.9,3),z(ZT+2.05,ZT+20),ins,.2);bx('tr'+n,(-3.75,-2.75),(-1.,3),z(ZT-.15+(.0 if q>0 else .15),ZT+20),pl,.18)
        s.g=[mat('sg%d'%i,c,.08,coat=1.,emit=c,es=.25,alpha=a) for i,(c,a) in enumerate((((.90,.92,.92),.80),((.30,.92,.62),.82),((.20,.62,1.),.82)))];s.e=[glow('se%d'%i,c,1.35,.9) for i,c in enumerate(((1,1,1),(.65,1.,.82),(.70,.90,1.)))];s.sky=Clouds([(17,24,-9),(9,26,-17),(24,30,8),(13,28,15)],[4,4,5,4],name='far',es=.3);bx('cabb',(-40,XI[0]+.1),(3.25,3.5),(-40,40),mat('cabb',(.40,.20,.13),.8),0)
        r=np.random.default_rng(8);s.n=air;s.u=r.uniform(0,1,(air,4));s.sw=Swarm('air',air,glow('airm',(1.,.93,.55),1.7,.95),sub=2);s.sw.o.visible_shadow=False;s.nf=70;s.fl=Swarm('flow',s.nf,glow('flm',(1.,.80,.20),2.2,.95),sub=2);s.fl.o.visible_shadow=False;s.fu=r.uniform(0,1,(s.nf,2))
    def slab(s,i,x,b=0.,z=(-ZT,ZT),hole=False,part=0,at=None):
        Z=np.linspace(z[0],z[1],90 if not hole else 45);f=lambda Z:b*np.clip(1-(Z/ZT)**2,0,1) if at is None else b*np.exp(-((Z-at)/2.6)**2);d=f(Z);sec=[(x[0],-.85),(x[1],-.85),(x[1],3.),(x[0],3.),(x[0],-.85)];P=np.stack([np.stack([Z*0+a+d,Z*0+y,Z],1) for a,y in sec],1);v=[];g=[]
        for k in range(4):q=P[:,[k,k+1]].reshape(-1,3);g.append(gridfaces(len(Z),2)+sum(len(o) for o in v));v.append(q)
        for k in(0,-1):v.append(P[k][:4]);g.append(np.array([[0,1,2,3]])+sum(len(o) for o in v[:-1]))
        o=mesh('sl%d_%d'%(i,part),np.concatenate(v),np.concatenate(g),s.g[i],smooth=False);w=tubes('sle%d_%d'%(i,part),[np.stack([Z+x[0]*0-Z+x[0]+d,0*Z-.87,Z],1),np.stack([0*Z+x[1]+d,0*Z-.87,Z],1)],[np.full(len(Z),.045)]*2,s.e[i],6);w.visible_shadow=False;return f
    def set(s,t,bo=0.,bm=0.,bi=0.,at=0.,gap=1.,flow=0.,rush=0.):
        """bo,bm,bi: how far each pane bends; gap: how full of air the outer gap is; flow: air slipping through the hole"""
        s.sky.set((-.8*(t%7),0,0));s.slab(2,XO,bo);h=.24;s.slab(1,XM,bm,(HZ+h,ZT),True,0);s.slab(1,XM,bm,(-ZT,HZ-h),True,1);s.slab(0,XI,bi,(-ZT+.95,ZT),False,0,at);n=s.n;u=s.u;k=np.arange(n)%20;X=np.zeros(n);jit=lambda i,a:a*np.sin((2.+u[:,3]*3)*t+u[:,i]*40)
        for sel,(x0,x1) in((k<9,(-11,XI[0]-.2)),((k>=9)&(k<14),(XI[1]+.2,XM[0]-.2)),((k>=14)&(k<18),(XM[1]+.2,XO[0]-.2)),(k>=18,(XO[1]+.4,11))):X[sel]=(x0+(x1-x0)*u[:,0])[sel]
        g=(k>=14)&(k<18);bd=np.clip(1-(((u[:,1]*2-1))**2),0,1);X=X+g*(.5*(bo+bm))*bd;Z=(u[:,1]*2-1)*np.where(k>=18,11,np.where(k<9,10,ZT-.8));R=np.where(g,np.clip(gap*1.0001-u[:,2]*.0,0,1),1.)*np.where(k>=18,.8,1.)*.085*(.7+.6*u[:,2]);s.sw.set(np.stack([X+jit(1,.14),-.95-.5*u[:,2]+0*X,Z+jit(2,.25)],1),R+1e-4)
        w=(s.fu[:,0]+t*.42)%1;L=(s.fu[:,1]-.5)*2;U=[0,.22,.40,.50,.56,.68,1.];px=np.interp(w,U,[-8,-4.2,-2.0,-.75,.12,1.0,1.25]);pz=np.interp(w,U,[-7.4,-6.95,-5.5,HZ,HZ,-3.2,5.6]);sp=np.interp(w,U,[1.2,.22,.7,.10,.10,.7,.85]);px=px+np.where(w>.6,L*sp,0);pz=pz+np.where(w<=.6,L*sp,0)+(w>.6)*.4*L;s.fl.set(np.stack([px,0*px-1.05,pz],1),.13*flow*np.minimum(1,np.minimum(w,1-w)*9)+1e-4)
def push(name,x,t,k,zs=(-3.9,-1.3,1.3,3.9),L=2.4,col=(1.,.30,.08),d=1):
    for i,z in enumerate(zs):q=.22*math.sin(9*t+i*.8);arrow('%s%d'%(name,i),(x+d*(q-.15),-1.9,z),(d,0),L*k+.01,.34*k+.01,col)
def cracks(t,T,seed=2):
    r=np.random.default_rng(seed);P=[];R=[]
    for i in range(16):
        a=r.uniform(0,TAU);p=np.array([(XO[0]+XO[1])/2+.1,1.0]);v=[p.copy()]
        for j in range(12):a+=r.normal()*.45;p=p+np.array([math.cos(a)*.22,math.sin(a)*.75]);p[0]=np.clip(p[0],XO[0]+.05,XO[1]-.05);v.append(p.copy())
        v=np.array(v);k=S(T,T+.22,t);u=np.linspace(0,1,13)*max(k,.01);q=np.stack([np.interp(u,np.linspace(0,1,13),v[:,c]) for c in(0,1)],1);P.append(np.stack([q[:,0],np.full(13,-.95),q[:,1]],1));R.append(np.full(13,.05*(t>T)+1e-5))
    return P,R
# ---------- shots ----------
def A_():                                               # there's a hole in your plane window, and it's there to protect you
    cl=seat();h=Pointer();q=lathe('hl',[(1+.05*math.cos(a),.05*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('hlm',(1.,.85,.10),2.2,1.),64);q.visible_shadow=False;mi=Swarm('mist',40,glow('mim',(.95,.98,1.),1.2,.5,edge=1.2),sub=2);mi.o.visible_shadow=False;r=np.random.default_rng(3);a=r.uniform(0,1,(40,3))
    def fr(t):
        cl.set((-3.2*t,0,0));k=S(1.35,1.9,t);tp=abs(math.sin(8.5*t))*(1-k);h.tip((.42+5.5*k,1.35-.55*tp-3*k,HZ-.42-3.5*k),x=(-.50,.34,.80),z=(.42,-.78,.46),curl=(.04,.72,.80,.85),scale=3.3)
        b=(t*1.6)%1;q.matrix_world=TR(0,1.7,HZ)@RX(math.pi/2)@Matrix.Scale(lerp(.55,1.6,b),4);setalpha(MC['hlm'],(1-b)*.95);w=(a[:,0]+t*.9)%1;an=a[:,1]*TAU+w*3;mi.set(np.stack([w*1.5*np.cos(an)*(.3+a[:,2]),2.0-1.1*w,HZ+w*1.5*np.sin(an)*(.3+a[:,2])],1),(.05+.10*w)*np.sin(np.pi*w)*S(1.4,1.9,t)+1e-4)
        u=S(0,1.5,t);v=S(1.3,3.0,t);look(lerp((-2.6,-24.,-1.4),(-1.0,-19.,-2.4),u)+V3(1.8*v,10.6*v,-1.6*v),lerp((0,0,-1.6),(0,0,-3.),u)+V3(0,2*v,-1.25*v),50,t,.005,roll=lerp(-.07,.04,u)+.05*v)
    return fr
def C_():                                               # your window is three layers
    world(top=(.10,.42,.86),low=(.02,.14,.42),k=.85);light((-12,-20,16),(0,0,0),3600,7,(1,.97,.93));light((14,-12,-4),(0,0,0),1300,9,(1,.9,.8));light((0,18,14),(0,0,0),4200,8,(.8,.92,1));mk=lambda n,c,a:(glow(n+'f',c,.9,a),mat(n+'e',c,.12,coat=1.,emit=c,es=.35));P=[pane(n,0,th,*mk(n,c,a),hole=hl) for n,th,c,a,hl in(('p1',.22,(.92,.94,.95),.16,None),('p2',.50,(.20,.90,.55),.22,.26),('p3',.95,(.12,.50,1.),.26,None))];g=[(o,o.matrix_world.copy(),i) for i,p in enumerate(P) for o in p];fr_=frost(-.3);fr_.parent=P[1][0]
    def fr(t):
        k=[spring(3.06+.30*i,t,.6,8) if t>3.06+.30*i else 0 for i in range(3)];Y=[lerp(0,-6.2,k[0]),0,lerp(0,6.4,k[2])]
        for o,m,i in g:h=spring(3.9+.14*i,t,.4,12) if t>3.9+.14*i else 0;o.matrix_world=TR(0,Y[i],.25*math.sin(2.2*t+i*1.2)+.7*math.exp(-6*max(t-3.9-.14*i,0))*(t>3.9+.14*i))@m
        a=lerp(.72,1.06,S(3.,4.78,t));r=lerp(34,43,S(3.,3.9,t));look((-r*math.sin(a),-r*math.cos(a),lerp(8,4.,S(3.,4.78,t))),(0,0,.4),50,t,.004,roll=lerp(-.08,.05,S(3.,4.78,t)))
    return fr
def D_():                                               # the outer one holds back all the pressure
    c=Cut()
    def fr(t):
        k=spring(5.25,t,.5,11) if t>5.25 else 0;b=.62*S(5.3,6.4,t)+.05*math.sin(22*t)*S(5.3,5.8,t);c.set(t,b);push('pa',XO[0]+b*.55-.1,t,k,L=1.9);tint(MC['sg2'],None,(.20,.62,1.),.25+.5*k*(.6+.4*math.sin(9*t)));u=S(4.78,6.98,t);look(lerp((-1.5,-41,3.),(3.0,-29.5,-1.),u),lerp((0,0,0),(1.6,0,.2),u),50,t,.004,roll=lerp(-.07,.05,u))
    return fr
def E_():                                               # the middle one is the spare
    c=Cut()
    def fr(t):
        c.set(t,.55);k=spring(7.02,t,.5,11) if t>7.02 else 0;tint(MC['sg1'],None,(.15,1.,.55),.25+1.0*k*(.65+.35*math.sin(10*t)));arrow('ptr',(-.31,-2.2,3.2+.35*abs(math.sin(6*t))),(0,-1),3.6*k+.01,.6*k+.01,(1,.86,.12));u=S(6.98,8.32,t);look(lerp((3.2,-31,2.6),(-1.6,-26,-.4),u),lerp((.8,0,.8),(-.2,0,.3),u),50,t,.004,roll=lerp(.06,-.05,u))
    return fr
def F_():                                               # the hole lets air slip past it, so the spare stays fresh
    c=Cut()
    def fr(t):
        c.set(t,.55,0.,flow=S(8.4,8.8,t));k=(spring(10.25,t,.5,11) if t>10.25 else 0);push('ea',XM[0]-.15,t,k,(-1.4,1.0,3.4),1.6,(.15,.95,.45));push('eb',XM[1]+.15,t,k,(-1.4,1.0,3.4),1.6,(.15,.95,.45),-1);tint(MC['sg1'],None,(.15,1.,.55),.25+.6*k*(.65+.35*math.sin(10*t)));u=S(8.32,10.0,t);v=S(10.1,11.0,t);w=S(11.,11.96,t);look(lerp((-3.,-30,-1.5),(.6,-16.5,-3.6),u)+V3(-.6*v,-12*v,4*v)+V3(.8*w,3*w,0),lerp((-.6,0,-2.8),(-.2,0,-3.8),u)+V3(0,0,4.2*v),50,t,.004,roll=lerp(.06,-.06,u)+.09*v)
    return fr
def G_():                                               # if the outer one cracks, the spare takes over
    c=Cut();T=12.66;sp=Sparks('gl',70,4,(.75,.92,1.),2.6,.13)
    def fr(t):
        a=t-T;b=.55+.10*math.sin(40*t)*S(12.1,T,t)*(a<0);out=S(T,T+.35,t);c.set(t,b*(1-.8*out),.42*S(T+.2,T+.7,t)*(1+.10*math.sin(26*t)*math.exp(-2.5*max(a,0))),0.,gap=1-.8*out,flow=.55*S(T+.2,T+.6,t));P,R=cracks(t,T)
        o=tubes('crk',P,R,glow('crkm',(1,1,1),2.,1.),5);o.visible_shadow=False;sp.set((3.3,-1.1,1.),(1,-.4,.1),a,14,3,.8,1.6);k1=1-S(T,T+.15,t);k2=spring(13.3,t,.5,11) if t>13.3 else 0;push('pa',XO[0]+.2,t,k1,L=1.9);push('pb',XM[0]+.25,t,k2,L=2.);tint(MC['sg1'],None,(.15,1.,.55),.25+1.1*k2*(.65+.35*math.sin(10*t)));tint(MC['sg2'],None,(.6,.8,1.),.25+.35*out,.82-.40*out)
        u=S(11.96,T,t);v=S(T+.35,13.6,t);j=shake(t,[(T,1.)],.5);look(lerp((3.6,-33,3.),(4.4,-24,1.4),u)+V3(-5.2*v,-3.5*v,-1.*v)+V3(j,0,j),lerp((1.4,0,.6),(2.2,0,.8),u)+V3(-1.9*v,0,-.4*v),50,t,.004,roll=lerp(-.05,.06,u)-.10*v)
    return fr
def H_():                                               # follow, if you've ever touched that hole
    cl=seat();h=Pointer()
    def fr(t):
        cl.set((-3.2*(t-12),0,0));tp=abs(math.sin(6.5*(t-14.8)));k=S(14.8,15.15,t);h.tip((.30+4*(1-k),1.05-1.0*tp,HZ-.10-3*(1-k)),x=(-.62,.38,.68),z=(.40,-.76,.50),curl=(.04,.72,.80,.85),scale=3.3);u=S(14.8,16.24,t);look(lerp((5.5,-17.5,-5.6),(1.2,-14.5,-4.2),u),lerp((.4,0,-3.4),(.3,0,-3.7),u),50,t,.005,roll=lerp(.09,-.04,u))
    return fr
def I_():                                               # because you didn't. you touched the third layer
    c=Cut();h=Pointer()
    def fr(t):
        z=HZ+.15;p=S(16.24,16.55,t);tp=(.5+.5*math.cos(11*(t-16.55)) if t<17.69 else .82+.18*math.cos(11*(t-16.55))) if t>16.55 else p;press=max(tp-.55,0)*1.1*p;c.set(t,.55,0.,press*.55,z);h.tip((XI[0]+.03-3.4*(1-p)-.25*(1-tp)*p+press*.5,-.95,z),x=(1,.05,-.06),z=(.06,-.25,1),curl=(.04,.72,.80,.85),scale=3.3)
        cross('nx',(-.31,-2.0,HZ),1.05*(spring(16.96,t,.5,13) if t>16.96 else 1e-3)*(1-S(17.75,17.95,t))+1e-3,1.);k=spring(18.0,t,.5,11) if t>18.0 else 0;tint(MC['sg0'],None,(1.,.75,.10),.25+1.2*k*(.65+.35*math.sin(10*t)));arrow('ptr',(-3.16,-2.2,1.6+.3*abs(math.sin(6*t))),(0,-1),3.2*k+.01,.55*k+.01,(1,.86,.12));u=S(16.24,17.7,t);v=S(17.7,18.94,t);j=shake(t,[(16.96,.6)],.3);look(lerp((-6.,-27,-2.6),(-2.4,-18.5,-4.2),u)+V3(-.5*v,-6.5*v,3.2*v)+V3(j,0,j),lerp((-2.8,0,-3.6),(-1.8,0,-4.),u)+V3(-.6*v,0,2.6*v),50,t,.004,roll=lerp(.05,-.05,u)+.08*v)
    return fr
def K_():                                               # it's just plastic, to protect the window, from you
    world(top=(.10,.42,.90),low=(.55,.80,1.),k=.9);light((-14,-26,30),(0,0,15),8200,9,(1,.96,.88));light((14,-20,8),(0,0,15),2200,10,(1,.9,.8));light((-1,-1.2,20.5),(0,3,15.5),420,3,(1,.93,.82));m=mat('fus',(.60,.64,.70),.22,coat=.8);zc=15.7;w,h=2.55,3.55;o=[ring('fw',[(60,.0),(9,.0),(.75,.0),(.62,-.05),(.40,-.05),(.32,.02),(.06,.10),(.0,.45),(-.02,1.0)],m,w,h),ring('fg',[(.03,.40),(-.14,.38),(-.18,.6),(-.1,1.0)],mat('gask',(.05,.055,.06),.55,coat=.2),w,h)];rv=Swarm('riv',64,mat('rivm',(.72,.75,.80),.3,metal=.4,coat=.4),sub=2);q=rr(w+1.25,h+1.25,64);rv.set(np.stack([q[:,0],0*q[:,0]-.0,q[:,1]],1),np.array([[.09,.05,.09]]*64))
    st=bx('stripe',(-60,60),(-.03,.0),(-7.4,-5.6),mat('strp2',(.02,.30,.72),.25,coat=.8),0);o+=[rv.o,st]
    for x in o:x.matrix_world=TR(0,0,zc)@x.matrix_world
    bx('cab',(-14,14),(9,9.4),(4,30),mat('cabin',(.80,.62,.38),.6),0);sh=[bx('gs%d'%i,(-a,a),(.30,.31),(-7,7),glow('shm2',(1,1,1),1.,.06),0) for i,a in enumerate((.42,.14))];p=Person('pas','male',hair='short',haircol=(.12,.05,.02),shirt=(.92,.45,.05),pants=(.1,.12,.2))
    for i,x in enumerate(sh):x.matrix_world=TR(-.9+1.1*i,.3,zc)@RY(.5);x.visible_shadow=False
    def fr(t):
        k=S(19.,19.5,t);b=math.sin(7.*t);sl=.45*math.sin(4.2*t);H_={sd:dict(at=(s*1.55+.25*b*s,1.05,14.3+s*sl),x=(s*.12,-.10,1),z=(0,1,.10),pole=(s,.7,-1),curl=(.02,.02,.03,.04),spread=.6,thumb=(.05,.05)) for sd,s in(('R',-1),('L',1))};d=.45*S(20.6,21.0,t);p.act({'neck01':[((1,0,0),6),((0,1,0),7*math.sin(3.6*t))],'jaw':((1,0,0),14*S(20.6,20.9,t))},(0,2.75-d,-.25),0.,H_,gaze=(.25*math.sin(2.6*t),-1,-.03),extra=p.smile(.6))
        u=S(18.94,21.46,t);j=shake(t,[(19.22,.5),(20.65,.6)],.12);look(lerp((-3.6,-20,17.0),(1.6,-15.2,15.6),u)+V3(j,0,j),lerp((0,0,15.6),(0,0,15.6),u),50,t,.004,roll=lerp(-.09,.05,u))
    return fr
if __name__=='__main__': run(dict(A=A_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,K=K_),CUT)
