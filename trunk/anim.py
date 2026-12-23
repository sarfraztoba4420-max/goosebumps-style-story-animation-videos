"""Reel: the handle that opens a car trunk from the inside. 1 unit = 10 cm, cars look towards +y. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from car import *
from people import Person,Hand
CUT=[0,1.00,2.72,4.42,6.95,9.25,10.02,11.72,12.62,13.95,15.30,16.55,18.15,20.25,22.08,24.15,25.6]
RED,BLUE,SILVER,TEAL,GOLD=(.62,.03,.035),(.03,.16,.55),(.50,.53,.58),(.02,.36,.40),(.85,.42,.03);GREEN=(.25,1.,.12)
RX,RY,RZ=[(lambda a,q=q:np.array(Matrix.Rotation(a,3,q))) for q in 'XYZ']
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
def slam(t,t0,t1,a): p=min(max((t-t0)/(t1-t0),0),1);return a*(1-p**2.2)+(.07*math.exp(-11*(t-t1))*abs(math.sin(24*(t-t1))) if t>t1 else 0)
def pops(t,t0,a): return 0. if t<t0 else a*(1-math.exp(-5.5*(t-t0))*math.cos(8.5*(t-t0)))
def bx(n,x,y,z,m,b=.04): o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2));return o
# ---------- people ----------
def victim(): return Person('vic','male',hair='short',haircol=(.10,.05,.02),shirt=(.02,.38,.50),pants=(.06,.08,.16))
def wife(): return Person('wo','female',hair='flow',haircol=(.17,.07,.025),shirt=(.86,.40,.03),pants=(.04,.07,.18),shoes=(.70,.68,.64),sleeve='long')
def husband(): return Person('hu','male',hair='short',haircol=(.035,.022,.015),shirt=(.05,.24,.62),pants=(.30,.24,.16),shoes=(.10,.05,.03))
def lie(p,P,loc,R,hands=None,**k):
    """act() for a body that is turned by R; loc, hands and directions are world coordinates"""
    loc=V3(*loc);c=lambda v:np.asarray(v,float)@R;H={sd:dict(q,at=loc+c(np.asarray(q['at'],float)-loc),x=c(q['x']),z=c(q['z']),pole=c(q.get('pole',(0,1,-1)))) for sd,q in(hands or {}).items()};return p.act(P,loc,0.,H,rot=R,**k)
def curl(a=88,b=76,c=100,d=88,**k): P={'upperleg01.L':((1,0,0),-a),'upperleg01.R':((1,0,0),-b),'lowerleg01.L':((1,0,0),c),'lowerleg01.R':((1,0,0),d),'spine03':((1,0,0),10)};P.update(k);return P
def shadowman(name):
    """dark figure with a hood, no face"""
    def f(p):
        q=[np.abs(p[0]),p[1],p[2]];a=smin(ell(p,(0,0,16.1),(1.42,1.55,1.75)),seg(p,(0,.1,15.),(0,.1,13.4),1.15,1.7),.7);a=smin(a,ell(p,(0,0,12.9),(3.1,1.5,1.35)),.9);a=smin(a,seg(p,(0,0,12.2),(0,0,7.6),2.25,1.75),.8);a=smin(a,seg(q,(2.75,0,12.7),(3.75,.5,8.9),.92,.74),.5);a=smin(a,seg(q,(3.75,.5,8.9),(3.5,1.6,6.2),.72,.62),.4);return smin(a,seg(q,(1.05,0,8.),(1.35,0,.4),1.2,.85),.5)
    return sdf(name,f,(-5.,-2.4,-.6),(5.,3.,18.4),.16,mat('shad',(.006,.006,.010),.95))
# ---------- places ----------
def plane(col,m,size=170,n=220,paintf=None):
    a=np.linspace(-size,size,n);X,Y=np.meshgrid(a,a,indexing='ij');C=mix(np.broadcast_to(V3(*col),X.shape+(3,)),V3(*col)*.72,fbm(X*.16+40,Y*.16+40,3));C=C if paintf is None else paintf(X,Y,C);return mesh('gr',np.stack([X,Y,0*X],-1),gridfaces(n,n),m,C)
def tree(i,x,y,s=1.,col=(.06,.36,.10)):
    r=np.random.default_rng(i);tubes('tt%d'%i,[np.stack([0*np.linspace(0,1,8)+x,0*np.linspace(0,1,8)+y,np.linspace(-.5,13*s,8)],1)],[np.linspace(1.1,.7,8)*s],mat('bark',(.20,.10,.05),.8),10)
    for j in range(4): a=j*1.9+r.uniform(0,1);ball('tl%d_%d'%(i,j),(x+3.*s*math.cos(a)*(j>0),y+3.*s*math.sin(a)*(j>0),(17+r.uniform(-2,3)-2.*(j>0))*s),np.array((5.6,5.4,5.2))*s*(1 if j==0 else .72),mat('leaf',col,.6,coat=.15),4,.22,i*5+j,1.4)
def cloud(i,x,y,z,s=1.):
    for j,(a,b,r) in enumerate(((0,0,1.),(-1.15,-.18,.72),(1.2,-.15,.78),(.5,.35,.75),(-.5,.30,.66))):ball('cl%d_%d'%(i,j),(x+a*6*s,y,z+b*6*s),np.array((6.,4.4,4.4))*r*s,mat('cloud',(.94,.96,1.),.9,emit=(.85,.93,1.),es=.45),3)
def daylights(c=(0,0,6),k=1.): c=V3(*c);return [light(c+V3(-22,-40,36),c,26000*k,14,(1,.96,.88)),light(c+V3(30,-30,14),c,8000*k,18,(1,.9,.8)),light(c+V3(0,40,30),c,13000*k,16,(.85,.93,1))]
def day(c=(0,0,6),k=1.,lines=True,back=1):
    """parking lot under a blue sky; back=-1 puts trees and clouds behind the car's back, where the camera looks out of the trunk"""
    world(top=(.40,.72,.95),low=(.09,.40,.74));daylights(c,k);f=lambda X,Y,C:mix(C,[.74,.75,.76],np.maximum(sm(.55,.40,np.abs((X+13)%26-0)*1.)*0,sm(.50,.36,np.abs(np.abs(X)-13.)))*(np.abs(Y)<27)) if lines else C;plane((.155,.165,.185),mat('road',rough=.85,bump=.35,bscale=2.5,bdist=.05,attr=True),paintf=lambda X,Y,C:mix(f(X,Y,C),[.09,.34,.08],sm(43,44,back*Y)),n=420,size=130);[ball('bu%d'%i,(x,back*y,1.5),(q,q*.8,q*.75),mat('leaf',(.06,.36,.10),.6,coat=.15),4,.2,i,1.3) for i,(x,y,q) in enumerate(((-24,52,6),(-6,56,4.6),(3,50,5.4),(22,54,6.5),(42,50,5),(-44,55,7)))]
    r=np.random.default_rng(4);[tree(i,x,back*y,s) for i,(x,y,s) in enumerate(((-34,60,1.),(-14,72,1.25),(12,66,1.05),(33,58,.95),(50,80,1.4),(-56,78,1.35)))];[cloud(i,x,back*150,z,s) for i,(x,z,s) in enumerate(((-34,74,1.1),(26,96,1.4),(4,58,.8),(-8,120,1.)))]
def house(i,x,y,w,h,col,lit=True):
    """a small house with warm windows"""
    m=mat('hw%d'%(i%4),col,.8);bx('ho%d'%i,(x-w/2,x+w/2),(y,y+18),(0,h),m,.1);e=mat('roof',(.10,.045,.05),.7);o=extrude('hr%d'%i,[[(-w/2-1.6,0),(w/2+1.6,0),(0,w*.36)]],21,e,.1);o.matrix_world=Matrix.Translation((x,y+9,h-.2))@Matrix.Rotation(math.pi/2,4,'X');g=mat('win',(.9,.65,.25),.4,emit=(1.,.62,.20),es=1.5 if lit else .1);f=mat('frame',(.75,.72,.66),.6)
    for k,(a,b) in enumerate(((-.28,.62),(.28,.62),(-.28,.22))):bx('hf%d_%d'%(i,k),(x+a*w-2.7,x+a*w+2.7),(y-.35,y+.1),(b*h-2.9,b*h+2.9),f,.05);bx('hg%d_%d'%(i,k),(x+a*w-2.2,x+a*w+2.2),(y-.45,y+.1),(b*h-2.4,b*h+2.4),g,.03);bx('hm%d_%d'%(i,k),(x+a*w-.15,x+a*w+.15),(y-.55,y+.1),(b*h-2.4,b*h+2.4),f,.02)
    bx('hd%d'%i,(x+.28*w-1.9,x+.28*w+1.9),(y-.3,y+.1),(0,.36*h),mat('hdoor',(.35,.08,.05),.5),.05)
def lamp(i,x,y,h=30.,e=0.):
    u=np.linspace(0,1,24);P=np.stack([x+3.4*np.sin(np.clip(u-.72,0,1)/.28*math.pi/2)*(1 if x<0 else -1),0*u+y,np.interp(u,[0,.72,.86,1],[0,h*.94,h,h])],1);tubes('la%d'%i,[P],[np.full(24,.34)],mat('pole',(.05,.055,.065),.4,metal=.6),10);q=P[-1]-V3(0,0,.7);o=ball('lb%d'%i,q,(1.2,1.2,.8),mat('bulb',(1,.85,.6),.4,emit=(1.,.74,.40),es=4.),3);g=ball('lh%d'%i,q,(5.,5.,5.),glow('halo',(1.,.62,.26),.8,.32,edge=2.2),4);g.visible_shadow=False
    if e:light(q-V3(0,0,1.),q-V3(0,0,9),e,1.6,(1.,.74,.42),'SPOT','ls%d'%i)
def night(c=(0,0,6),k=1.,top=(.13,.17,.44),low=(.025,.03,.11),row=52,moon=True):
    """quiet street at night"""
    world(top=top,low=low,k=.30,cy=.70);c=V3(*c);light(c+V3(-24,-36,34),c,15000*k,12,(.72,.82,1));light(c+V3(28,-26,12),c,7000*k,14,(1,.70,.42));light(c+V3(6,36,30),c,16000*k,14,(.45,.62,1));plane((.060,.066,.085),mat('road',rough=.55,coat=.25,bump=.35,bscale=2.5,bdist=.05,attr=True),paintf=lambda X,Y,C:mix(mix(C,[.05,.12,.07],sm(38,40,Y)),[.20,.20,.22],sm(37,37.4,Y)*sm(41,40.6,Y)),n=300)
    for i,(x,w,h,cc) in enumerate(((-46,24,20,(.20,.27,.38)),(-16,25,23,(.42,.23,.18)),(15,24,19,(.20,.33,.29)),(46,26,24,(.38,.31,.20)))):house(i,x,row,w,h,cc)
    r=np.random.default_rng(3);n=90;st=Swarm('stars',n,glow('star',(1,1,1),1.2,.9),sub=1);st.set(np.stack([r.uniform(-70,70,n),0*np.ones(n)+190,r.uniform(48,150,n)],1),r.uniform(.12,.34,n));st.o.visible_shadow=False
    if moon:ball('moon',(22,185,104),7.,mat('moonm',(.9,.9,.8),.9,emit=(1.,.95,.80),es=1.1),4)
# ---------- shots ----------
def A_():                                               # locked in a car trunk
    day((0,-16,6),.9);car=Car('ca',RED,plate='');p=victim();R=RX(-.80)@RY(math.pi/2);T=.86
    def fr(t):
        car.set(lid=slam(t,.10,T,1.22));k=S(.05,.72,t);w=.12*math.sin(26*t);p.a=lie(p,curl(jaw=((1,0,0),14),neck01=((1,0,0),-6)),(-13.7,-15.4,5.5),R,{'R':dict(at=(-1.5+w,-20.0+1.4*k,lerp(11.2,8.0,k)),x=(-.10,-.15,1),z=(0,1,.25),pole=(-1,0,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1)),'L':dict(at=(1.0-w,-21.0+1.0*k,lerp(10.6,7.6,k)),x=(.15,-.15,1),z=(0,1,.25),pole=(1,0,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1))},gaze=(0,-1,.05),extra=p.smile(-1.));j=shake(t,((T,1.),),.35);look(lerp((-1.2,-33,25.5),(2.0,-29.5,23.5),S(0,1,t))+V3(j,0,j),(1.2,-17.0,7.2+.4*k),50,t,.003,roll=lerp(-.08,.05,S(0,1,t)))
    return fr
def inside(blue=26.): return light((0,-10.6,8.3),(0,-20,5),blue,1.6,(.30,.52,1.),'POINT')
def B_():                                               # look for this
    day((0,-16,6),.9,back=-1);car=Car('ca',RED,plate='',handle=True);car.h.k=1.18;inside(30);h=Hand('R',name='pov')
    def fr(t):
        g=.42+.10*math.sin(5*t)+.60*S(1.80,2.10,t);car.set(g=g,power=150);car.h.p[0].data.update();k=S(1.70,2.70,t);h.set(lerp((3.6,-14.2,3.6),(1.35,-19.3,5.55),k),(-.16,-1,.38),(.10,.40,1),curl=(.10+.05*math.sin(9*t),.16,.22,.28),thumb=(.1,.15));j=shake(t,((1.0,.7),),.10);u=S(1.0,2.72,t);look(lerp((-.9,-10.9,6.1),(.15,-14.2,6.9),u)+V3(j,0,j),lerp((-.2,-21.7,6.6),(0,-21.7,6.95),u),30,t,.010,roll=lerp(.16,-.03,u))
    return fr
def C_():                                               # one pull and you are out
    day((0,-16,6),1.,back=-1);car=Car('ca',RED,plate='',handle=True);car.h.k=1.18;il=inside(30);h=Hand('R',name='pov');T=3.12;sun=ball('sun',(9,-150,66),24,glow('sunm',(1.,.84,.42),1.5,.95,edge=2.4),4);sun.visible_shadow=False
    def fr(t):
        q=S(2.98,T+.04,t);car.set(lid=pops(t,T,1.24),g=1.0-.75*S(T,T+.3,t),pull=q,power=150*(1-S(T,T+.2,t)));at=car.h.at if t<T+.10 else fr.at;fr.at=at;r=S(T+.08,T+.42,t);h.set(at+V3(.05,.62,-.10)+V3(2.6,3.6,-3.6)*r+V3(1.6,2.2,-1.4)*(1-S(2.72,2.92,t)),(0,-.30,.95),(0,1,.28),curl=(.66*(1-r),.68*(1-r),.70*(1-r),.72*(1-r)),thumb=(.55,.45));show(t<T+.45,h.o);il.data.energy=30*(1-S(T,T+.2,t));j=shake(t,((T,1.),),.14);u=S(3.30,4.42,t);v=S(2.72,3.1,t);a=lerp(lerp((.15,-14.0,6.9),(0,-13.6,6.9),v),(0,-13.6,7.3),S(3.1,3.4,t));look(lerp(a,(0,-24.5,16.),u**1.15)+V3(j,0,j),lerp(lerp((0,-21.7,6.95),(0,-24,8.6),S(T,3.5,t)),(3,-70,25),S(3.25,4.1,t)),30,t,.006,roll=.03*math.sin(3*t))
    fr.at=V3(0,-21.7,6.9);return fr
def D_():                                               # because of one woman
    world(top=(.13,.10,.26),low=(.012,.010,.035),k=.10,cy=.6);plane((.03,.03,.05),mat('stage',(.03,.03,.05),.22,coat=.5,attr=True),size=80,n=40);w=wife();hd=Handle('hn',1.);T=6.24;rim=[light((-12,12,22),(0,0,12),2200,5,(.45,.60,1)),light((13,10,18),(0,0,12),1900,5,(1.,.40,.75))];sp=light((0,-9,34),(0,0,10),0,.42,(1.,.94,.82),'SPOT');fl=light((-7,-18,17),(0,0,13),0,6,(1,.93,.85));cone=lathe('cone',[(5.4,0),(1.3,30)],glow('conem',(1.,.93,.78),.5,.0,edge=.8),64);cone.visible_shadow=False
    def fr(t):
        on=S(T,T+.12,t);sp.data.energy=52000*on;fl.data.energy=1050*on;setalpha(MC['conem'],.030*on);u=S(4.42,6.2,t);at=V3(-1.75,-2.75,14.05+.05*math.sin(2.2*t));a=.30*math.sin(3.4*(t-4.4))*math.exp(-.55*(t-4.4));b=.05*math.sin(2*t);w.act({'spine03':((0,0,1),4*math.sin(1.1*t)),'head':[((0,0,1),-12*(1-S(5.6,6.3,t))),((1,0,0),7*(1-S(5.6,6.3,t)))]},(0,0,0),0,{'R':dict(at=at,x=(.55,-.75,.12),z=(-.45,-.25,.85),pole=(-1,.1,-1),curl=(.92,.95,.98,1.),thumb=(.9,.7))},gaze=(0,-1,0),extra=w.smile(.55*S(5.6,6.4,t)));hd.set(Matrix.Translation(tuple(at+V3(.12,-.35,-.35)))@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(b,4,'X')@Matrix.Rotation(math.pi,4,'Z'),1.-.35*on,46);j=shake(t,((T,.8),),.10);look(lerp(lerp((-3.0,-8.6,12.4),(-.9,-13.2,13.4),u),(1.4,-15.8,13.9),S(6.1,6.95,t))+V3(j,0,j),lerp(lerp((-1.65,-3,11.95),(-.75,-1,13.3),u),(-.62,0,13.3),S(5.9,6.6,t)),50,t,.004,roll=lerp(-.07,.05,S(4.4,6.9,t)))
    return fr
def pair(shadow):
    night((0,2,8),1.,top=(.42,.22,.42),low=(.09,.05,.20),moon=False);light((-10,-26,20),(0,-2,12),5200,9,(1,.90,.78));car=Car('cr',RED,plate='1995');car.set(Matrix.Translation((1.5,25.5,0)));lamp(1,-20,30,36);w,h=wife(),husband();M=[shadowman('s1'),shadowman('s2')] if shadow else [];return w,h,M
def E_():                                               # 1995, she and her husband
    w,h,_=pair(False)
    def fr(t):
        k=spring(8.18,t,.5,11);wv=.55*math.sin(15*(t-8.2))*S(8.3,8.5,t)*S(9.2,9.0,t) if False else .5*math.sin(14*(t-8.2))*S(8.25,8.45,t);g=S(8.72,9.02,t);w.act({'head':[((0,0,1),-6),((0,1,0),4*math.sin(2*t))],'spine03':((0,1,0),1.5*math.sin(1.7*t))},(-2.0,-4,0),.10,{'R':dict(at=lerp((-4.5,-4.3,8.2),(-5.0+wv,-5.2,16.1),k),x=lerp((0,-.2,-1),(.30*wv,-.1,1),k),z=lerp((-1,0,0),(0,1,.1),k),pole=(-1,.1,-.6),curl=(.12,.14,.16,.2),spread=.4,thumb=(.1,.1))},gaze=(0,-1,0),extra=w.smile(.7));h.act({'head':[((0,0,1),10*(1-g)-4*g),((0,1,0),-3*math.sin(2*t+1))],'spine03':((0,1,0),-1.5*math.sin(1.7*t+1))},(2.5,-3.4,0),-.10,{'R':dict(at=lerp((.4,-4.6,8.4),(-.95,-3.9,14.75),g),x=lerp((0,-.2,-1),(-.93,-.30,-.2),g),z=lerp((-1,0,0),(-.1,-.35,.93),g),pole=(-.5,1,.1),curl=(.18,.2,.24,.28),thumb=(.2,.1))},gaze=(0,-1,0),extra=h.smile(.75));u=S(6.95,8.4,t);v=S(8.2,9.2,t);look(lerp(lerp((-9.5,-36,10.5),(-4.4,-27,14.5),u),(1.9,-25.5,14.6),v),lerp(lerp((0,2,9.5),(-1.5,-3,13.2),u),(.35,-3,13.1),v),50,t,.004,roll=lerp(.05,-.04,S(6.95,9.2,t)))
    return fr
def F_():                                               # kidnapped
    w,h,M=pair(True);r=light((0,-8,22),(0,-3,12),0,6,(1.,.10,.06))
    def fr(t):
        k=1-(1-S(9.25,9.62,t))**1.5;s=S(9.36,9.56,t);tr=.07*math.sin(48*t)*s;r.data.energy=2600*s;w.act({'head':[((0,0,1),-6*(1-s)),((1,0,0),-6*s)],'spine03':((1,0,0),-7*s),'jaw':((1,0,0),15*s)},(-2.0,-4+1.2*s,0),.10,{'R':dict(at=lerp((-5.,-5.2,13.),(-3.6+tr,-6.6,14.2),s),x=(.1,-.1,1),z=(0,1,.1),pole=(-1,.1,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1)),'L':dict(at=lerp((-.5,-4.5,8.),(-.6+tr,-6.6,14.0),s),x=(-.1,-.1,1),z=(0,1,.1),pole=(1,.1,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1))},gaze=(0,-1,.05),extra=w.smile(1-2*s));h.act({'head':((1,0,0),-6*s),'spine03':((1,0,0),-6*s),'jaw':((1,0,0),13*s)},(2.5,-3.4+1.2*s,0),-.10,{'R':dict(at=lerp((-.95,-3.9,14.75),(1.2+tr,-6.4,14.3),s),x=(-.1,-.1,1),z=(0,1,.1),pole=(-1,.1,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1)),'L':dict(at=lerp((5.4,-3.6,8.2),(4.6+tr,-6.2,14.4),s),x=(.1,-.1,1),z=(0,1,.1),pole=(1,.1,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1))},gaze=(0,-1,.05),extra=h.smile(1-2*s))
        for q,o in zip((-1,1),M):put(o,(q*lerp(12.,4.9,k),-13.5,.25*abs(math.sin(16*t))*(1-k)),(0,0,q*.10+.02*math.sin(5*t+q)),1.04)
        j=shake(t,((9.50,1.),),.12);u=S(9.25,10.0,t);look(lerp((.4,-46,18.),(.1,-41,17.2),u)+V3(j,0,j),lerp((.2,-4,11.6),(.25,-4,12.2),u),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
def G_():                                               # locked in their own trunk
    night((0,-14,8),1.);car=Car('cr',RED,plate='1995');light((-4,-34,28),(0,-16,6),6500,8,(1,.93,.85));w,h=wife(),husband();lamp(1,-19,18,38);R1=RX(-.62)@RY(math.pi/2);T=10.98;pf=Dust(26,5,smoke('exm',(.50,.50,.60),.22,edge=2.6,lit=.05),1.5,'exh');pf.s.o.visible_shadow=False
    def fr(t):
        a=max(t-11.12,0);y=36*a*a;br=S(11.02,11.06,t);k=S(10.2,10.95,t);tr=.06*math.sin(40*t);car.set(Matrix.Translation((0,y,.12*math.sin(9*a)*math.exp(-3*a))),lid=slam(t,10.52,T,1.22),spin=y/3.3,brake=br*(1.-.35*S(11.15,11.3,t)));vis=t<T+.02
        if vis:
            lie(w,curl(80,70,96,86,jaw=((1,0,0),12)),(-13.0,-17.7,5.3),R1,{'R':dict(at=(.2+tr,-21.0,lerp(10.4,7.8,k)),x=(-.05,-.1,1),z=(0,1,.2),pole=(-1,0,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1)),'L':dict(at=(4.6,-20.6,6.9),x=(-.2,-.8,.4),z=(.2,.3,1),pole=(1,0,-.6),curl=(.3,.32,.34,.38),thumb=(.2,.1))},gaze=(0,-1,.05),extra=w.smile(-1.));lie(h,curl(70,62,92,84,jaw=((1,0,0),12)),(-13.6,-12.9,6.0),R1,{'R':dict(at=(1.2-tr,-15.6,lerp(11.2,8.2,k)),x=(-.05,-.1,1),z=(0,1,.2),pole=(-1,0,-.6),curl=(.10,.12,.14,.18),spread=.5,thumb=(.1,.1)),'L':dict(at=(5.0,-15.2,7.4),x=(-.2,-.8,.4),z=(.2,.3,1),pole=(1,0,-.6),curl=(.3,.32,.34,.38),thumb=(.2,.1))},gaze=(0,-1,.05),extra=h.smile(-1.))
        w.visible(vis);h.visible(vis);n=26;ag=np.clip(t-11.10-np.arange(n)*.016,0,None);yy=36*np.clip(t-ag-11.12,0,None)**2;pf.set(np.stack([5.2*np.where(np.arange(n)%2,1,-1),yy-23.4,0*ag+2.6],1),ag,.75,(0,-3,1.6),1.1);j=shake(t,((T,1.),),.45);u=S(10.02,11.0,t);v=S(11.1,11.72,t);look(lerp(lerp((4.5,-45,29),(-1.6,-39.5,23),u),(-5,-46,11.5),v)+V3(j,0,j),lerp(lerp((.4,-17,7.2),(.5,-18,7.6),u),(0,-6,8.5),v),50,t,.003,roll=lerp(-.07,.05,S(10,11.7,t)))
    return fr
def H_():                                               # in the dark
    world(top=(.010,.012,.022),low=(.004,.005,.010),k=.02);w,h=wife(),husband();a=np.linspace(-14,14,160);X,Z=np.meshgrid(a,a+13,indexing='ij');mesh('wall',np.stack([X,0*X+4.4+.5*fbm(X*.3+9,Z*.3+9,3),Z],-1),gridfaces(160,160),mat('carp',CARPET,.95,bump=.9,bscale=7,bdist=.10));light((-7,-11,20),(0,0,14.5),240,3,(.32,.52,1.));light((9,3,19),(0,0,14.5),420,2.5,(1.,.42,.15));sw=light((0,-9,15),(0,0,15),0,.9,(1.,.80,.55))
    def fr(t):
        e=math.sin(4.6*(t-11.7));w.act({'head':[((0,0,1),13*e),((1,0,0),-3)],'neck01':((0,0,1),5*e),'jaw':((1,0,0),3+1.5*math.sin(7*t))},(-.8,-1.2,0),0,{'R':dict(at=(-2.4,-3.6,12.7),x=(.35,-.2,1),z=(-.3,.9,.2),pole=(-1,0,-1),curl=(.3,.34,.38,.42),thumb=(.3,.2)),'L':dict(at=(1.1,-3.7,12.5),x=(-.3,-.2,1),z=(.3,.9,.2),pole=(1,0,-1),curl=(.3,.34,.38,.42),thumb=(.3,.2))},gaze=(.42*e,-1,.06),extra=w.smile(-.5));h.act({'head':[((0,0,1),16-8*e),((1,0,0),2)],'jaw':((1,0,0),5)},(2.7,2.0,.7),-.25,None,gaze=(-.30+.2*e,-1,0),extra=h.smile(-.8));q=((t-11.72)%.46)/.46;sw.location=(lerp(-7,7,q),-10,16.5);sw.data.energy=2300*math.sin(math.pi*q)**2;j=.05*math.sin(31*t)+.03*math.sin(47*t);u=S(11.72,12.62,t);look(lerp((-1.6,-13.6,16.0),(.8,-11.2,15.6),u)+V3(j,0,j),lerp((.3,0,15.2),(-.2,0,15.3),u),50,t,.006,roll=lerp(.62,.42,u))
    return fr
# ---------- behind the carpet ----------
def panel():
    """bare metal of the car, seen when the carpet is gone"""
    n=300;x=np.linspace(-8,8,n);z=np.linspace(-13,13,n);X,Z=np.meshgrid(x,z,indexing='ij');rib=.42*sm(.75,.45,np.abs(X+4.6+.10*Z))+.42*sm(.75,.45,np.abs(X-4.9+.10*Z));hole=sum(sm(.80,.66,np.hypot(X-a,(Z-b)*1.)) for a,b in((-1.9,6.2),(1.9,-8.),(-1.6,-4.4)));Y=-rib+.55*np.minimum(hole,1);C=mix(np.broadcast_to(V3(.40,.055,.05),X.shape+(3,)),[.24,.03,.03],fbm(X*.7+9,Z*.7+9,3));C=mix(C,[.02,.02,.022],np.minimum(hole,1));return mesh('pan',np.stack([X,Y+.6,Z],-1),gridfaces(n,n),mat('panm',rough=.38,metal=.25,coat=.5,attr=True),C)
def cabpath(n=90,p=None,k=0.,top=6.2):
    """the latch cable from the bottom up to the latch; p pulls it out at one place"""
    z=np.linspace(-13,top,n);x=-.9+1.15*np.sin(z*.30+.6)*sm(6.5,2.,z)+.9*sm(2.,6.2,z);y=-.05+0*z;P=np.stack([x,y,z],1)
    if p is not None:w=np.exp(-((z-p[2])/lerp(1.2,3.6,k))**2)*k;P=P+w[:,None]*(np.asarray(p)-np.array([np.interp(p[2],z,x),-.05,p[2]]))
    return P
def cable(p=None,k=0.,g=0.,top=6.2):
    P=cabpath(90,p,k,top);tubes('cabl',[P],[np.full(90,.17)],mat('cabm',(.55,.57,.62),.25,metal=.85,coat=.4,bump=.5,bscale=6,bdist=.03,emit=(1.,.62,.10),es=0.),12);tint(MC['cabm'],es=1.1*g);return P
def sleeve(name,a,d,s=1.):
    """yellow sleeve that runs from the wrist out of the picture"""
    u=np.linspace(0,1,20);d=nrm(V3(*d));P=np.asarray(a)+np.outer(u*15*s,d);return tubes(name,[P],[s*np.interp(u,[0,.03,.3,1],[.46,.60,.74,1.05])],mat('slv',(.86,.40,.03),.8,bump=.3,bscale=2.5,bdist=.03),24)
def dark(k=1.): world(top=(.020,.026,.050),low=(.006,.008,.018),k=.10);light((-8,-13,12),(0,0,0),1900*k,3,(.45,.62,1.));light((9,-9,-6),(0,0,0),700*k,4,(1.,.55,.28));light((2,-12,15),(0,0,4),900*k,3,(.8,.88,1.))
def I_():                                               # she tore back the carpet
    dark(1.1);panel();cable(top=13.);nu,nv=150,220;L=17.;u=np.linspace(-6.6,6.6,nu);v=np.linspace(0,L,nv);U,Vv=np.meshgrid(u,v,indexing='ij');nz=fbm(U*.5+9,Vv*.5+9,3)-.47;jag=.45*fbm(U*1.6+3,0*U+4,8)*sm(L-1.6,L,Vv);F=gridfaces(nu,nv);cm=mat('carpet',rough=.97,bump=1.,bscale=9,bdist=.12,attr=True);hs=[Hand('R',name='hr',sleeve=None),Hand('L',name='hl',sleeve=None)];ds=Dust(140,4,mat('fib',(.55,.56,.62),.8),.05,'fibd');rng=np.random.default_rng(5);n=140;f0=rng.uniform(12.74,13.75,n);fx=rng.uniform(-5,5,n)
    def sheet(vv,p,w):
        r=1.9;tm=2.35;s=np.clip(vv-p,0,None);a=np.minimum(s/r,tm);e=np.clip(s-r*tm,0,None);return -.35-r*(1-np.cos(a))-e*math.sin(tm)+w,np.minimum(vv,p)+r*np.sin(a)+e*math.cos(tm),a
    def fr(t):
        k=S(12.70,13.62,t);k=.5*k+.5*S(12.72,13.05,t)*.55+.225*S(13.2,13.5,t) if False else k;p0=lerp(L+.0,1.2,k);p=np.where(True,p0+.9*np.sin(U*.55+1)*k*(1-k)*2,0);Y,Z,a=sheet(Vv,p,.22*nz);z0=-7.6;C=mix(np.broadcast_to(V3(.085,.088,.105),U.shape+(3,)),[.045,.046,.055],np.clip(fbm(U*2+5,Vv*2+5,6)*1.6-.4,0,1));C=mix(C,[.30,.26,.20],sm(1.35,1.7,a)*0.);mesh('sheet',np.stack([U*(1-.05*k),Y,Z+z0-jag],-1),F,cm,C);o=bpy.data.objects['sheet'];g=max(S(12.62,12.72,t),0)
        for h,q in zip(hs,(-1,1)):
            uu=np.array([q*2.9]);y,z,a=sheet(np.array([L-.5]),p0,0.);T=V3(0,-math.sin(a[0]),math.cos(a[0]));kk=S(12.72,13.3,t);X_=nrm(V3(-q*.16,lerp(.30,.62,kk),lerp(.95,.78,kk)));c_=V3(uu[0],y[0],z[0]+z0)+V3(0,-.62,-.75);h.set(c_,X_,nrm(V3(0,-1,.40)),curl=(.55,.57,.59,.62),thumb=(.75,.6),scale=1.45);sleeve('sl%d'%q,c_-X_*1.55,-X_+V3(q*.10,-.25,0),1.45)
        y,z,_=sheet(np.array([0.+L]),p0,0.);ag=np.clip(t-f0,0,None);pz=np.interp(f0,np.linspace(12.6,13.8,60),[lerp(L,1.2,S(12.70,13.62,q)) for q in np.linspace(12.6,13.8,60)])+z0;ds.set(np.stack([fx,0*fx-1.2,pz],1),ag,.9,(0,-1.4,.6),2.4,3.2);j=shake(t,((12.76,.8),(13.0,.5),(13.2,.6),(13.42,.5)),.14);uq=S(12.62,13.95,t);look(lerp((-2.6,-26,4.5),(1.6,-20.5,2.2),uq)+V3(j,0,j),lerp((0,0,2.6),(0,0,.2),uq),50,t,.005,roll=lerp(-.09,.06,uq))
    return fr
def J_():                                               # found the latch cable
    dark(1.15);panel();h=Hand('R',name='hr');st=mat('steel',(.74,.77,.82),.22,metal=.85,coat=.4);gd=mat('zinc',(.80,.58,.20),.28,metal=.8,coat=.4);T=14.90;bx('lb',(-1.9,3.5),(-.15,.5),(5.0,10.6),st,.25);pv=(1.9,-.45,8.0);arc_=lambda a0,a1,r,n=20:[(r*math.cos(q),r*math.sin(q)) for q in np.linspace(a0,a1,n)];hook=extrude('hook',[arc_(math.radians(20),math.radians(300),1.75,40)+arc_(math.radians(300),math.radians(20),.88,40)],.55,gd,.10);lev=extrude('lev',[[(-2.7,-.36),(.4,-.55),(.4,.55),(-2.7,.36)]],.4,gd,.10);bar=tubes('strk',[np.stack([0*np.linspace(0,1,8)+1.9,np.linspace(-1.6,.6,8),0*np.linspace(0,1,8)+8.05],1)],[np.full(8,.62)],mat('barm',(.62,.65,.70),.2,metal=.9,coat=.5),24);[ball('riv%d'%i,(x,-.2,z),(.32,.2,.32),st,3) for i,(x,z) in enumerate(((-1.4,5.6),(3.0,5.6),(-1.4,10.),(3.0,10.)))];sp=Sparks('spj',50,3,(1.,.72,.20),2.6,.09) if False else None;gr=Dust(60,6,mat('spk',(1.,.8,.3),.4,emit=(1.,.70,.18),es=2.),.05,'spkd')
    def fr(t):
        r=S(14.02,14.42,t);pl=S(14.70,T,t);g=S(14.05,14.3,t)*(1-.6*S(14.5,14.8,t));z=-2.4;base=cabpath()[np.argmin(np.abs(cabpath()[:,2]-z))];pt=base+V3(.25,-2.9,-1.5)*pl;P=cable(pt,pl,g*(.75+.25*math.sin(17*t)));cl=S(14.30,14.52,t);h.set(lerp((6.5,-8.5,-9.5),pt+V3(.45,-.75,-.12),r),lerp((-.7,.7,.7),(-.96,.18,.22),r),(-.12,-.96,.24),curl=(lerp(.18,.80,cl),lerp(.2,.82,cl),lerp(.24,.84,cl),lerp(.28,.86,cl)),thumb=(lerp(.1,.7,cl),lerp(.1,.55,cl)),scale=1.75);xd=nrm(lerp((-.7,.7,.7),(-.96,.18,.22),r));sleeve('slj',lerp((6.5,-8.5,-9.5),pt+V3(.45,-.75,-.12),r)-xd*3.1,-xd,1.75);a=-1.15*S(T-.02,T+.10,t)*(1+.12*math.sin(40*(t-T))*math.exp(-9*max(t-T,0)));hook.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(-a+.0,4,'Z')@Matrix.Rotation(math.radians(200),4,'Z');lev.matrix_world=Matrix.Translation((1.9,-.05,6.2))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(-.42*pl,4,'Z');bar.location=(0,0,2.6*S(T+.06,T+.40,t));ag=np.full(60,max(t-T,0));gr.set(np.tile(V3(1.9,-.9,8.2),(60,1)),ag,.45,(0,-1.6,.8),5.,6.);j=shake(t,((14.44,.4),(T,1.)),.13);u=S(13.95,14.6,t);v=S(14.62,15.2,t);look(lerp(lerp((-3.2,-20,-3.),(1.6,-21,.6),u),(1.2,-23.5,4.4),v)+V3(j,0,j),lerp(lerp((-.6,0,-3.2),(0,0,.2),u),(.6,0,3.3),v),50,t,.005,roll=lerp(.09,-.05,S(13.95,15.3,t)))
    return fr
def K_():                                               # and they got out
    night((0,-16,10),1.15,moon=True);light((2,-40,26),(0,-18,14),9000,9,(1,.92,.84));car=Car('cr',RED,plate='1995');w,h=wife(),husband();T=15.42;cf=Dust(120,3,mat('confm',(1.,.9,.6),.5,emit=(1.,.8,.4),es=.8),.10,'dst')
    def fr(t):
        a=pops(t,T,1.24);car.set(lid=a);k=spring(T+.08,t,.55,8.5);k2=spring(T+.16,t,.55,8.5);b=.35*abs(math.sin(9*(t-T)))*S(T+.6,T+.8,t);J=lambda q:{'upperleg01.L':((1,0,0),-70*(1-min(q,1))),'upperleg01.R':((1,0,0),-70*(1-min(q,1))),'lowerleg01.L':((1,0,0),120*(1-min(q,1))),'lowerleg01.R':((1,0,0),120*(1-min(q,1))),'jaw':((1,0,0),12),'spine03':((1,0,0),20*(1-min(q,1)))};wv=.6*math.sin(13*t)
        for p,x,y,q,s in((w,-2.5,-19.9,k,1),(h,2.8,-19.4,k2,-1)):
            z=3.6-10.5*(1-q)+b*(1 if s>0 else .7);p.act(J(q),(x,y,z),0,{'R':dict(at=(x-3.4+.4*wv,y-1.2,z+lerp(12.,19.6,min(q,1))),x=(-.25,-.1,1),z=(0,1,.1),pole=(-1,.1,-.2),curl=(.08,.1,.12,.15),spread=.5,thumb=(.1,.1)),'L':dict(at=(x+3.4-.4*wv,y-1.2,z+lerp(12.,19.6,min(q,1))),x=(.25,-.1,1),z=(0,1,.1),pole=(1,.1,-.2),curl=(.08,.1,.12,.15),spread=.5,thumb=(.1,.1))},gaze=(0,-1,.05),extra=p.smile(1.));p.visible(t>T+.04)
        n=120;r=np.random.default_rng(2);cf.set(np.stack([r.uniform(-6,6,n),r.uniform(-21,-15,n),0*np.ones(n)+9],1),np.full(n,max(t-T,0)),1.1,(0,-2,9),5.,9.);j=shake(t,((T,1.),),.35);u=S(15.3,16.5,t);look(lerp((5.,-62,8.5),(-3.5,-55,17.),u)+V3(j,0,j),lerp((0,-18,10.2),(0,-18,15.2),S(15.35,15.95,t)),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
# ---------- the fight ----------
WHITE=lambda:mat('stone',(.56,.53,.47),.75,bump=.15,bscale=.6,bdist=.05)
def capitol(y=92.,s=1.):
    m=WHITE();o=[];e=lambda *a:o.append(a);A=lambda n,prof,x=0.:(lathe(n,prof,m,64),x)
    q=lathe('dome',[(0,0),(11.5,0),(11.5,1.2),(9.6,1.4),(9.6,11.),(11.,11.3),(11.,12.8),(9.4,13.)]+[(9.2*math.cos(a),13.4+10.5*math.sin(a)) for a in np.linspace(.0,1.33,16)]+[(2.0,24.),(2.0,28.),(2.4,28.3),(1.2,30.),(.35,31.),(.35,34.5),(0,34.6)][0:],m,96);q.location=(0,y,28);th=np.linspace(0,TAU,28,endpoint=False);tubes('dcol',[np.stack([0*np.linspace(0,1,5)+10.7*math.cos(a),0*np.linspace(0,1,5)+10.7*math.sin(a),np.linspace(1,11.3,5)],1) for a in th],[np.full(5,.52)]*28,m,10).location=(0,y,28);bx('w0',(-19,19),(y-7,y+12),(10,29),m,.2);bx('w1',(-62,62),(y+1,y+16),(10,25),m,.2);p=extrude('ped',[[(-14,0),(14,0),(0,5.4)]],12,m,.1);p.matrix_world=Matrix.Translation((0,y-9,27.6))@Matrix.Rotation(math.pi/2,4,'X');bx('pb',(-14.4,14.4),(y-15,y-6),(25.4,27.8),m,.15)
    xs=[-12.6+3.6*i for i in range(8)];tubes('pcol',[np.stack([0*np.linspace(0,1,7)+x,0*np.linspace(0,1,7)+y-13.5,np.linspace(10,25.6,7)],1) for x in xs],[np.array([1.15,.92,.86,.84,.82,.84,1.1])]*8,m,16);xs=[x*q for q in(-1,1) for x in np.arange(23,61,4.4)];tubes('wcol',[np.stack([0*np.linspace(0,1,5)+x,0*np.linspace(0,1,5)+y+.2,np.linspace(10,24.6,5)],1) for x in xs],[np.full(5,.85)]*len(xs),m,12);[bx('win%d'%i,(x-1.,x+1.),(y+.85,y+1.2),(12.5,21.5),mat('dwin',(.10,.13,.20),.2,coat=.6),.05) for i,x in enumerate([x*q for q in(-1,1) for x in np.arange(25.2,60,4.4)])]
    for i in range(10): bx('st%d'%i,(-24-1.2*i,24+1.2*i),(y-17-2.*i,y+12),(9.-i,10.02-i),m,.06)
class Papers:
    def __init__(s,n=70,seed=3,box=((-15,15),(-14,26),30.)): r=np.random.default_rng(seed);v=np.array([(x,y,z) for x in(-.52,.52) for y in(-.74,.74) for z in(-.012,.012)]);s.n=n;s.w=Swarm('pap',n,mat('paper',(.93,.93,.90),.7,emit=(1,1,1),es=.10),v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);s.p=np.stack([r.uniform(*box[0],n),r.uniform(*box[1],n),r.uniform(0,box[2],n)],1);s.H=box[2];s.a=r.normal(size=(n,3));s.f=r.uniform(2,5,n);s.v=r.uniform(5,8.5,n);s.z=r.uniform(.85,1.3,n)
    def set(s,t):
        z=(s.p[:,2]-s.v*t)%s.H;M=np.stack([np.array(Matrix.Rotation(f*t+i,3,Vector(tuple(a)))) for i,(a,f) in enumerate(zip(s.a,s.f))]);s.w.set(np.stack([s.p[:,0]+1.6*np.sin(1.7*t+s.f*3),s.p[:,1],z],1),s.z,M)
def walk(f,k=1.):
    a=math.sin(f);b=math.cos(f);return {'upperleg01.R':((1,0,0),-24*a*k),'upperleg01.L':((1,0,0),24*a*k),'lowerleg01.R':((1,0,0),k*(8+30*max(0,b)*1.)),'lowerleg01.L':((1,0,0),k*(8+30*max(0,-b))),'spine03':((0,0,1),5*a*k)}
def L_():                                               # she fought for years
    world(top=(.42,.70,.95),low=(.10,.40,.74));daylights((0,0,12),.95);plane((.42,.40,.36),mat('road',rough=.85,bump=.2,bscale=2.5,bdist=.05,attr=True),paintf=lambda X,Y,C:mix(C,[.10,.34,.09],sm(15,15.6,np.abs(X))),n=300);capitol();[tree(i,x,y,s) for i,(x,y,s) in enumerate(((-30,34,1.),(31,30,1.05),(-42,58,1.2),(44,56,1.2)))];w=wife();pp=Papers();sg=[]
    for i,(x,y,z,c) in enumerate(((-6.6,9,19.6,(.96,.80,.10)),(6.8,8,20.2,(.93,.93,.90)),(-11.5,17,20.4,(.93,.93,.90)),(12.,17,20.,(.96,.80,.10)),(.4,17,23.2,(.55,.92,.40)))):
        b=rbox('sb%d'%i,(6.2,.25,4.4),.10,mat('sgn%d'%(int(c[0]*100)),c,.55));p=pictogram('sp%d'%i,mat('ink',(.02,.05,.03),.6),2.35);k=tubes('ss%d'%i,[np.stack([0*np.linspace(0,1,6),0*np.linspace(0,1,6)+.2,np.linspace(-14,1.5,6)],1)],[np.full(6,.18)],mat('stick',(.45,.28,.12),.7),8);sg.append((b,p,k,x,y,z,i))
    st=rbox('stack',(2.5,1.9,1.5),.05,mat('paper',(.93,.93,.90),.7,emit=(1,1,1),es=.10))
    def fr(t):
        f=9.6*(t-16.55);k=S(16.55,18.15,t);y=lerp(2.5,-5.5,k);z=.28*abs(math.cos(f));pu=abs(math.sin(f*.5+.4))
        w.act({**walk(f),'jaw':((1,0,0),9*S(16.8,17.,t)*(.5+.5*math.sin(17*t)))},(0,y,z),0,{'R':dict(at=(-2.7,y-1.0,z+15.6+2.6*pu),x=(.05,-.12,1),z=(0,1,.1),pole=(-1,.2,-.4),curl=(.95,.97,.99,1.),thumb=(.95,.75)),'L':dict(at=(2.0,y-2.9,z+10.2),x=(-.55,-.75,.05),z=(.15,-.12,-1),pole=(1,.4,-.8),curl=(.22,.24,.26,.3),thumb=(.1,.05))},gaze=(0,-1,.04),extra=w.smile(-.25));put(st,(1.55,y-3.35,z+11.25),(0,0,.35));pp.set(t)
        for b,p,q,x,yy,zz,i in sg:
            M=Matrix.Translation((x,yy+lerp(3,-3,k),zz+.55*math.sin(8*t+i*1.7)))@Matrix.Rotation(.07*math.sin(4*t+i),4,'Y');b.matrix_world=M;p.matrix_world=M@Matrix.Translation((.15,-.22,-.05));q.matrix_world=M
        u=S(16.55,18.15,t);look(lerp((5.5,-34,8.5),(-3.6,-32,10.5),u),lerp((0,2,17.5),(0,-3,15.2),u),50,t,.005,roll=lerp(-.06,.05,u))
    return fr
def flag(t,w=60.,h=32.,at=(48,70,37)):
    nu,nv=240,130;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);U,Vv=np.meshgrid(u,v,indexing='ij');C=np.where((np.floor((1-Vv)*13-1e-6).astype(int)%2==0)[...,None],[.62,.02,.05],[.90,.90,.88]);can=(U<.40)&(Vv>6/13);C=np.where(can[...,None],[.02,.05,.24],C);a=(U/.40*6)%1-.5;b=((Vv-6/13)/(7/13)*5)%1-.5;a2=(U/.40*6+.5)%1-.5;b2=((Vv-6/13)/(7/13)*5+.5)%1-.5;dt=np.minimum(np.hypot(a*w*.4/6,b*h*7/13/5),np.hypot(a2*w*.4/6,b2*h*7/13/5)+((U<.03)|(U>.37)|(Vv<6/13+.05)|(Vv>.955))*9);C=np.where((can&(dt<.95))[...,None],[.92,.92,.90],C);q=.35+.65*U;Y=q*(3.4*np.sin(U*8.5-4.6*t+Vv*1.4)+1.3*np.sin(U*17-7.4*t+Vv*3));o=mesh('flag',np.stack([(U-.5)*w,Y,(Vv-.5)*h+.6*np.sin(U*8.5-4.6*t)],-1),gridfaces(nu,nv),mat('flagm',rough=.7,attr=True),C);o.location=at;return o
def M_():                                               # every new car in America
    world(top=(.45,.72,.95),low=(.12,.42,.74));daylights((26,-10,8),1.25);plane((.34,.36,.40),mat('hall',rough=.45,coat=.3,attr=True),n=60);cs=[Car('m%d'%i,c,plate='',handle=True,detail=False) for i,c in enumerate((TEAL,GOLD,RED,SILVER,BLUE))];D=21.5;dk=mat('dk',(.05,.055,.07),.4,metal=.4);yl=mat('ylw',(.95,.62,.04),.35,coat=.4);bx('belt',(-60,160),(-29,27),(0,1.),dk,.2);bx('b1',(-60,160),(-30,-28.6),(0,1.5),yl,.2);T=[18.36+.27*i for i in range(5)]
    def fr(t):
        s=-3.4*(t-18.15)
        for i,(c,h) in enumerate(zip(cs,T)): q=pops(t,h,1.18);c.set(Matrix.Translation((i*D+s,0,1.02)),lid=q,g=.9*S(h,h+.2,t),power=90)
        flag(t);j=shake(t,[(h,.5) for h in T],.10);u=S(18.15,20.25,t);look(lerp((-24,-62,21),(-6.,-64,24),u)+V3(j,0,j),lerp((10,-6,13.5),(26,0,16.5),u),38,t,.003,roll=lerp(-.05,.05,u))
    return fr
def N_():                                               # a handle that glows
    world(top=(1.,.70,.36),low=(.93,.38,.12));w=sc.world.node_tree.nodes;e=[n for n in w if n.type=='VALTORGB'][0].color_ramp.elements;b2=[n for n in w if n.type=='BACKGROUND'][1];c0=[np.array(q.color[:3]) for q in e];Ls=[(q,q.data.energy) for q in(light((-7,-11,9),(0,0,0),1100,4),light((8,-8,1),(0,0,0),380,5,(1,.9,.8)),light((0,9,7),(0,0,0),800,4))];hd=Handle('hn',1.75);T=21.02;hl=ball('hal',(0,2.5,-3.85),(9.,.4,9.),glow('halm',(.20,.9,.16),.5,0.,edge=9.),5);hl.visible_shadow=False;n=60;mo=Dust(n,5,mat('motes',(.6,1.,.5),.5,emit=(.45,1.,.3),es=1.6),.035,'mote');r=np.random.default_rng(3);mp=np.stack([r.uniform(-4,4,n),r.uniform(-3,2,n),r.uniform(-9,2,n)],1)
    def fr(t):
        k=S(T,T+.10,t)
        for q,c in zip(e,c0):q.color=(*lerp(c,V3(.004,.016,.010),k),1)
        b2.inputs[1].default_value=.9*(1-.97*k)
        for q,p in Ls:q.data.energy=p*(1-k)
        a=spring(20.14,t,.7,9);sw=.16*math.sin(4.4*(t-20.3))*math.exp(-.7*(t-20.3));hd.set(Matrix.Translation((0,0,9*(1-a)))@Matrix.Rotation(sw,4,'Y')@Matrix.Rotation(math.pi+.55*math.sin(1.9*(t-20.75)),4,'Z'),k*(1.+.08*math.sin(12*t)),220);setalpha(MC['halm'],.42*k);show(k>0,hl);mo.s.set(mp+np.stack([.3*np.sin(t+mp[:,2]),0*mp[:,0],.5*(t-20)+0*mp[:,0]],1),.04*k*(1+.6*np.sin(5*t+mp[:,0]*9))+1e-5) if hasattr(mo,'s') else None;j=shake(t,((T,.8),),.07);u=S(20.25,22.08,t);look(lerp((-2.4,-13.5,-1.6),(1.1,-9.4,-3.4),u)+V3(j,0,j),lerp((0,0,-3.2),(0,0,-3.75),u),50,t,.005,roll=lerp(-.08,.06,u))
    return fr
def O_():                                               # nobody has ever died
    day((0,-24,9),1.,lines=False);car=Car('co',BLUE,plate='',handle=True);car.set(lid=1.18,g=.75,power=90);w=wife();T=23.62;z0=text('zero','0',11.5,1.6,mat('zerom',(.20,.86,.12),.25,coat=.8,emit=(.15,1.,.08),es=.45),.22);rg=lathe('rgz',[(1+.03*math.cos(q),.03*math.sin(q)) for q in np.linspace(0,TAU,9)],glow('rgzm',GREEN,1.4,1.),96);rg.visible_shadow=False
    def fr(t):
        nd=7*math.sin(6*(t-22.6))*S(22.6,22.8,t)*S(23.6,23.3,t);g=S(23.4,23.7,t);w.act({'head':[((1,0,0),nd*.6),((0,0,1),-14*g+4*math.sin(2*t))],'spine03':((0,0,1),3*math.sin(1.3*t)),'jaw':((1,0,0),5*S(22.6,22.8,t)*S(23.6,23.4,t)*(.5+.5*math.sin(19*t)))},(-3.6,-29.5,0),.06,{'R':dict(at=(-6.5,-29.3,9.5),x=(.55,.45,-.62),z=(-.75,-.45,.2),pole=(-1,.5,.1),curl=(.35,.38,.42,.46),thumb=(.2,.1)),'L':dict(at=lerp((-.75,-29.2,9.5),(1.1,-31.9,13.6),g),x=lerp((-.55,.45,-.62),(.72,-.30,.62),g),z=lerp((.75,-.45,.2),(-.55,.30,.78),g),pole=(1,.5,-.4),curl=(.35-.2*g,.38-.2*g,.42-.2*g,.46-.2*g),thumb=(.2,.1))},gaze=(0,-1,0),extra=w.smile(.7));k=spring(T,t,.5,11);put(z0,(4.7,-31,17.2+.25*math.sin(3*t)),(math.pi/2,0,.18*math.sin(2.1*t)),max(k,.001));show(t>T,z0,rg);a=max(t-T,0)/.45;rg.matrix_world=Matrix.Translation((4.7,-30.4,17.2))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(3+7*a,4);setalpha(MC['rgzm'],max(0,1-a));j=shake(t,((T+.05,.9),),.14);u=S(22.08,23.7,t);look(lerp((-6.8,-46,15.2),(3.0,-70,16.2),u)+V3(j,0,j),lerp((-3.3,-29.5,15.0),(.4,-26,13.4),u),50,t,.004,roll=lerp(.05,-.04,u))
    return fr
def P_():                                               # in a trunk that has one
    day((0,-16,6),1.,back=-1);car=Car('co',BLUE,plate='',handle=True);car.h.k=1.18;inside(26);T=24.52
    def fr(t):
        g=S(T-.06,T+.12,t)*(1.02+.10*math.sin(9*t));car.set(lid=slam(t,24.15,T,1.0),g=g,power=150);j=shake(t,((T,1.),),.12);u=S(24.15,25.5,t);look(lerp((.9,-11.4,6.6),(0,-16.6,7.0),u)+V3(j,0,j),lerp((0,-21.7,7.3),(0,-21.7,6.95),u),30,t,.008,roll=lerp(-.10,.03,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.6,28.50,30.2,follow.pull,off=(.05,.62,.03),on=(.02,.46,.13),dark=True,tz=-2.3)
    run({**dict(zip('ABCDEFGHIJKLMNOP',(A_,B_,C_,D_,E_,F_,G_,H_,I_,J_,K_,L_,M_,N_,O_,P_))),'Z':Z_},CUT+[30.2],exposure=-.05)
