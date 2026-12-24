"""Reel: the dog that walks upright, and the goat whose bones changed. Units: 1 = 10 cm."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from trunk.anim import *                                 # car, people, trees, clouds and houses of the trunk reel
from props import Puffs
from beast import *
CUT=[0,1.92,3.34,5.46,8.62,9.98,12.20,13.88,17.38,19.02,22.96,24.90,27.70]
D90=math.pi/2
# ---------- places ----------
def peaks(y=150.,n=300):
    """snowy mountains behind the town"""
    X,Y=np.meshgrid(np.linspace(-190,190,n),np.linspace(0,120,130),indexing='ij');r=1-np.abs(2*fbm(X*.022+4,Y*.022+2,5)/.9-1);H=(26+66*r**1.6*(.55+.45*np.sin(X*.035+1)))*np.clip(Y/52,0,1)**.8*np.clip((120-Y)/30,0,1)+5*fbm(X*.12,Y*.12,8)*np.clip(Y/30,0,1);C=mix(np.broadcast_to(V3(.09,.24,.13),X.shape+(3,)),[.30,.30,.36],sm(24,38,H+8*fbm(X*.08,Y*.08,3)));C=mix(C,[.92,.95,1.],sm(50,60,H+10*fbm(X*.1,Y*.1,9)));return mesh('pks',np.stack([X,Y+y,H-2],-1),gridfaces(n,130),mat('pkm',rough=.9,attr=True),C)
def street(c=(0,0,5),k=1.,walkw=16.,houses=True):
    """sunny street of a small mountain town: a sidewalk along y"""
    world(top=(.22,.55,.92),low=(.62,.82,.95));c=V3(*c);light(c+V3(-16,-28,26),c,9000*k,9,(1,.95,.86));light(c+V3(20,-20,10),c,2800*k,12,(1,.9,.8));light(c+V3(0,28,22),c,6500*k,11,(.85,.93,1))
    def f(X,Y,C): q=np.abs((Y+4)%8-4);S_=mix(np.broadcast_to(V3(.60,.57,.52),X.shape+(3,)),[.36,.34,.32],sm(.22,.08,q));C=mix(C,S_,sm(walkw/2+.1,walkw/2-.1,np.abs(X)));return mix(C,[.13,.135,.15],sm(-walkw/2-3.9,-walkw/2-4.1,X))
    plane((.10,.36,.085),mat('road',rough=.85,bump=.3,bscale=2.5,bdist=.05,attr=True),paintf=f,n=700,size=130);peaks();[tree(i,x,y,s) for i,(x,y,s) in enumerate(((17,26,.9),(19,58,1.1),(-40,64,1.1),(44,50,1.2),(-58,96,1.3)))];[cloud(i,x,170,z,s) for i,(x,z,s) in enumerate(((-46,96,1.2),(34,112,1.4),(-4,126,1.)))]
    if houses:[house(i,x,y,w,h,q,lit=False) for i,(x,y,w,h,q) in enumerate(((34,74,22,18,(.62,.30,.20)),(-36,88,24,18,(.80,.62,.30)),(4,112,24,20,(.32,.46,.56))))]
def meadow(c=(0,0,5),k=1.):
    """green farm meadow with a wooden fence"""
    world(top=(.22,.55,.92),low=(.70,.86,.95));c=V3(*c);light(c+V3(-16,-28,26),c,9000*k,9,(1,.93,.80));light(c+V3(20,-20,10),c,2800*k,12,(1,.86,.72));light(c+V3(0,28,22),c,6500*k,11,(.9,.95,1));plane((.13,.40,.075),mat('gras',rough=.85,bump=.6,bscale=3.5,bdist=.08,attr=True),n=400,size=130);peaks(130)
    r=np.random.default_rng(5);n=5200;P=np.stack([r.uniform(-34,34,n),r.uniform(-16,38,n)],1);v=np.array([(-.07,0,0),(.07,0,0),(.05,.16,.62),(-.05,.16,.62),(0,.42,1.)]);a=r.uniform(0,TAU,n);M=np.array([np.array(Matrix.Rotation(q,3,'Z')) for q in a]);C=np.array([(.12,.42,.07),(.20,.50,.09),(.08,.32,.06)])[r.integers(0,3,n)];Swarm('grs',n,mat('blade',rough=.6,attr=True),v,[(0,1,2),(0,2,3),(3,2,4)],col=True).set(np.c_[P,0*a],np.stack([1+0*a,1+0*a,r.uniform(.45,1.15,n)],1),M,C)
    w=mat('fen',(.46,.25,.11),.8,bump=.8,bscale=3,bdist=.06)
    for i in range(9):x=-56+14*i;bx('fp%d'%i,(x-.7,x+.7),(33,34.4),(0,9.5),w,.15)
    for z in(3.4,7.0):bx('fr%d'%z,(-60,60),(32.5,33.1),(z-.6,z+.6),w,.15)
    [tree(i,x,y,s) for i,(x,y,s) in enumerate(((-30,58,1.1),(26,66,1.2),(52,58,1.)))];[cloud(i,x,160,z,s) for i,(x,z,s) in enumerate(((-40,92,1.3),(30,108,1.4)))]
def studio(top=(.55,.80,.84),low=(.12,.42,.50),floor=(.30,.56,.60)):
    world(top=top,low=low);light((-10,-16,15),(0,0,4),1900,5,(1,.95,.88));light((12,-10,6),(0,0,4),620,6,(1,.88,.76));light((0,14,13),(0,0,4),1500,6,(.82,.93,1));n=60;a=np.linspace(-80,80,n);X,Y=np.meshgrid(a,a,indexing='ij');mesh('sfl',np.stack([X,Y,0*X],-1),gridfaces(n,n),mat('sflm',floor,.45,coat=.2))
def dogup(name='d',**k): g=Rig(DOGJ);return g,Dog(name,upright(g,0,stand=True),g,**k)
class Cart:
    """wheelchair that carries the front of a dog. set(M, spin)"""
    def __init__(s):
        al=mat('alu',(.15,.45,.85),.25,metal=.7,coat=.5);rb=mat('rub',(.02,.02,.022),.6);st=mat('chr',(.72,.75,.80),.16,metal=1.,coat=.5);O=[]
        for sg in(-1,1):O.append(tubes('cr%d'%sg,[np.array([(sg*1.35,-2.6,3.6),(sg*1.35,-1.,3.6),(sg*1.30,.8,3.75),(sg*1.05,2.6,4.6)])],[np.full(4,.10)],al,12));O.append(tubes('cs%d'%sg,[np.array([(sg*1.35,-1.35,3.6),(sg*1.42,-1.35,2.6),(sg*1.5,-1.35,1.5)])],[np.full(3,.10)],al,12))
        a=np.linspace(0,math.pi,30);O.append(tubes('cb',[np.stack([1.35*np.cos(a),0*a-1.0,3.6-.86*np.sin(a)],1),np.stack([1.35*np.cos(a),0*a-2.2,3.6-.55*np.sin(a)],1)],[np.full(30,.10)]*2,al,12));X,Y=np.meshgrid(np.linspace(0,math.pi,40),np.linspace(-2.2,-.6,14),indexing='ij');O.append(mesh('csl',np.stack([1.28*np.cos(X),Y,3.62-(.80+.0*Y)*np.sin(X)],-1),gridfaces(40,14),mat('sling',(.95,.42,.04),.6)));s.O=O;s.W=[]
        for sg in(-1,1):
            q=np.linspace(0,TAU,17);w=[lathe('cw%d'%sg,[(1.32+.17*math.cos(u),.17*math.sin(u)) for u in q],rb,80),lathe('cv%d'%sg,[(1.14+.06*math.cos(u),.10*math.sin(u)) for u in q],st,80),lathe('ch%d'%sg,[(0,-.2),(.2,-.2),(.2,.2),(0,.2)],st,32),tubes('cp%d'%sg,[np.array([(.1*math.cos(u),.1*math.sin(u),0),(1.16*math.cos(u),1.16*math.sin(u),0)]) for u in np.linspace(0,TAU,12,endpoint=False)],[np.full(2,.032)]*12,st,8)];s.W.append((sg,w))
    def set(s,M=Matrix(),spin=0.):
        for o in s.O:o.matrix_world=M
        for sg,w in s.W:
            for o in w:o.matrix_world=M@Matrix.Translation((sg*1.68,-1.35,1.49))@Matrix.Rotation(D90,4,'Y')@Matrix.Rotation(spin,4,'Z')
# ---------- shots ----------
def A_():                                               # this dog walks like a human
    street();g,d=dogup()
    def fr(t):
        y=5.5-3.4*t;d.set(upright(g,t,0,y,3.4,.50,head=(9*math.sin(1.6*t),4*math.sin(3*t),2)),15+4*math.sin(8*t),(12+10*math.sin(12.6*t),12-10*math.sin(12.6*t)));u=S(0,1.92,t);look((lerp(-5.,2.6,u),y-lerp(16.5,14.6,u),lerp(3.4,7.4,u)),(0,y,lerp(5.6,5.9,u)),44,t,.007,roll=lerp(-.07,.05,u))
    return fr
def B_():                                               # nobody taught him
    street((0,-4,6));g,d=dogup();m=Person('mn','male',hair='short',haircol=(.09,.045,.02),shirt=(.05,.30,.52),pants=(.10,.10,.13),sleeve='long')
    def fr(t):
        a=t-1.92;y=7.0-7.2*a;d.set(upright(g,t,-2.2,y,7.2,.42,head=(-6+4*math.sin(3*t),0,2)),17,(10+10*math.sin(15*t),10-10*math.sin(15*t)));k=S(2.2,2.7,t);rz=-1.05-.35*k-.10*math.sin(2*t);gz=RX(-13)@RZ(-math.degrees(rz))@nrm(V3(-2.2-5.4,y-1.-1.,8.7-16.4));gz=nrm(V3(np.clip(gz[0],-.36,.36),-1,np.clip(gz[2],-.24,.10)));m.act({'jaw':((1,0,0),17*S(2.35,2.65,t)),'head':((1,0,0),13)},(5.4,1.0,0),rz,{'R':dict(at=(3.6,-1.3,12.0+2.6*k),x=(-.35,.25,.9),z=(-.6,-.6,.1),pole=(-1,.3,-1),curl=(.15,.15,.2,.25),thumb=(.1,.1))},gaze=tuple(gz));u=S(1.92,3.34,t);look((lerp(-17,-11,u),lerp(-21,-26.,u),lerp(6.4,8.0,u)),(lerp(1.6,1.0,u),lerp(2.2,-1.2,u),8.6),45,t,.007,roll=lerp(.06,-.04,u))
    return fr
def C_():                                               # as a puppy he was hit by a car (it cuts away before that)
    world(top=(.16,.22,.46),low=(.62,.42,.42),cy=1.1);light((-14,-24,20),(0,-4,3),4200,8,(1,.88,.78));light((14,-14,8),(0,-4,3),1500,8,(.75,.82,1));light((-4,20,16),(0,-4,3),3000,8,(1,.75,.6));plane((.13,.135,.15),mat('road',rough=.6,coat=.2,bump=.35,bscale=2.5,bdist=.05,attr=True),paintf=lambda X,Y,C:mix(mix(C,[.75,.68,.40],sm(.45,.38,np.abs(X+7))*(((Y+5)%14)<8)),[.10,.32,.08],sm(16,17,np.abs(X))),n=520,size=130);peaks(170);[tree(i,x,y,s) for i,(x,y,s) in enumerate(((-26,40,1.),(25,30,1.),(-28,84,1.2),(30,76,1.1)))]
    g=Rig(DOGJ);p=Dog('pp',fours(g),g,True,True);bl=ball('bal',(0,0,0),.62,mat('balm',(.92,.08,.05),.25,coat=.8),4);cs=[ball('bs',(0,0,0),(.64,.64,.12),mat('bals',(.95,.90,.80),.3,coat=.8),4)];car=Car('cc',(.10,.12,.15),plate='');L=[light((x,60,6.5),(0,-10,2),0,.5,(1.,.93,.78),'POINT') for x in(-6.4,6.4)];H=[ball('hl%d'%i,(0,0,0),3.4,glow('hla',(1.,.92,.74),2.4,.9,edge=2.4),4) for i in(0,1)];hc=[ball('hk%d'%i,(0,0,0),1.05,glow('hlc',(1.,.98,.92),5.,1.),4) for i in(0,1)]
    for o in H+hc:o.visible_shadow=False
    def fr(t):
        a=t-3.34;k=S(4.55,4.85,t);hop=.32*abs(math.sin(7.5*a))*(1-k);bx_=-1.8+1.2*math.sin(1.3*a);put(bl,(1.9,-8.6-.2*math.sin(3*a),.62+.0),(2.4*a,0,.4));put(cs[0],(1.9,-8.6-.2*math.sin(3*a),.62),(2.4*a+.6,0,.4));M=fours(g,0,0,0,0,(6*(1-k)*math.sin(7.5*a),4*(1-k)*math.sin(7.5*a),0,-6-12*k,-6-6*k),tail=(20,34*math.sin(22*t)*(1-k)),head=(lerp(10,150,k)*1. if False else lerp(12*math.sin(4*a),-62,k),lerp(6,0,k)));M=scaled(M,.60,1.28,rig=g);M=moved(M,M4(RZ(lerp(-28,-46,k)),(-.6,-5.,hop)));p.set(M,lerp(20,6,k),(14*math.sin(14*t)*(1-k)+4,14*math.sin(14*t+1)*(1-k)+4));q=np.clip((t-3.9)/1.62,0,1);y=78-64*q**1.35;car.set(Matrix.Translation((-1.5,y+22,0))@Matrix.Rotation(math.pi,4,'Z'),0,-30*t);e=S(3.9,4.6,t)
        for i,(l,x) in enumerate(zip(L,(-6.6,6.6))):l.data.energy=20000*e*(.4+q);l.location=(x-1.5,y-2.5,6.6);put(H[i],(x-1.5,y-1.6,6.6),(0,0,0),.35+.9*e+.8*q);put(hc[i],(x-1.5,y-1.8,6.6),(0,0,0),.6+.7*e)
        car.hl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.2+6*e;u=S(3.34,5.46,t);v=S(4.9,5.46,t);look(lerp((-3.4,-17,2.6),(2.0,-14.2,2.0),u),lerp((0,-4.6,2.3),(-.7,-2,3.1),S(4.2,5.3,t)),lerp(46,42,v),t,.007+.010*v,roll=lerp(-.06,.07,u))
    return fr
def ghostleg(name,rig,M0,m):
    """shape of the missing front leg"""
    P=[q for q in dogparts(True,True) if q[0] in('hum.R','rad.R','mtc.R','fto.R')]+[('fto.R','s',((-.62+dx*.8,-1.74+b,.25),(-.62+dx,-1.74+f,.125),.11,.10),.03) for dx,b,f in((-.235,.02,-.20),(-.085,-.10,-.40),(.085,-.10,-.40),(.235,.02,-.20))];return Beast(name,rig,P,M0,lambda c,d,N:np.ones((len(c),3)),.05,m=m)
def D_():                                               # he lost one front leg, the other was badly hurt
    studio();g=Rig(DOGJ);M0=fours(g);d=Dog('d',M0,g,False,True);gm=glow('ghl',(.10,.62,1.),1.6,.95,edge=-.8);gl=ghostleg('gl',g,M0,gm);R=Rigid();wt=mat('band',(.93,.90,.84),.8,bump=.4,bscale=20,bdist=.02);J=g.J;A,B=J['elb.L']+V3(0,-.03,-.22),J['car.L']+V3(0,.0,-.10);u=np.linspace(0,1,260);w=u*TAU*9;c=A+(B-A)*u[:,None];rr=.30-.085*u;R.add('rad.L',tubes('bnd',[np.stack([c[:,0]+rr*np.cos(w),c[:,1]+rr*np.sin(w),c[:,2]],1)],[np.full(260,.105)],wt,8));R.add('rad.L',sdf('bn2',lambda p:seg(p,A,B,.30,.215),V3(.1,-2.1,.6),V3(1.2,-.7,3.0),.04,wt));red=[ball('rd%d'%i,(0,0,0),r,glow('rdm%d'%i,(1.,.06,.03),1.4,a,edge=2.),4) for i,(r,a) in enumerate(((1.15,.55),(.62,.7)))]
    for o in red+[gl.o]:o.visible_shadow=False
    def fr(t):
        b=math.sin(2.4*t);lift=S(7.0,7.35,t);F=dict(pitch=(0,0,-1.5*b*.4,-2+2*b,lerp(-4,-16,lift)),tail=(-26,10*math.sin(3*t)),head=(lerp(14,34,lift)+5*math.sin(1.7*t),8*math.sin(1.3*t)));M=fours(g,**F);M['x']=None;M.pop('x');J2=g.p;ang=lift*(1.+.12*math.sin(9*t))
        if lift>0:M=g.pose(V3(0,2.05,4.2),(1.5*lift,1.5*lift,3*lift,-2+2*b,lerp(-4,-16,lift)),0,0,{q:(V3(0,0,0)+g.J['mtp.'+q],10,0,3) for q in'LR'},{'L':(-6*ang,-30*ang,34*ang,30*ang),'R':(0,0,0,0)},(-26,10*math.sin(3*t)),F['head'][0],F['head'][1])
        d.set(M,5,(4*math.sin(2*t),-4*math.sin(2*t)));gl.set(M);k=S(5.5,5.7,t);fd=1-S(6.25,6.95,t);show(fd>.02,gl.o);setalpha(gm,.95*k*fd*(.8+.2*math.sin(16*t)));R.set(M);p=ap(M['rad.L'],(A+B)/2);[put(o,p,(0,0,0),1+.12*math.sin(10*t)) for o in red];[setalpha(MC['rdm%d'%i],a*S(7.25,7.45,t)*(.72+.28*math.sin(10*t))) for i,a in enumerate((.42,.5))];[show(t>7.25,o) for o in red];u=S(6.55,7.25,t);v=(t-5.46)/3.16;an=lerp(-.86,.80,u)+lerp(-.10,.14,v);D=lerp(13.4,10.8,.5*u+.5*v);look((D*math.sin(an),-1.2-D*math.cos(an),lerp(4.6,3.6,u)),(0,-1.2,lerp(3.5,3.1,u)),45,t,.006,roll=lerp(-.05,.05,v))
    return fr
def E_():                                               # so he got a wheelchair
    street((0,0,4));g=Rig(DOGJ);d=Dog('d',rise(g,0),g);c=Cart()
    def fr(t):
        a=t-8.62;y=5.-6.2*a;f=(a/.36);F={}
        for q,o,sg in(('L',0.,1),('R',.5,-1)):
            u=(f+o)%1
            if u<.55:k=u/.55;dy=lerp(-.62,.62,k);dz=0;m=lerp(0,26,k)
            else:k=(u-.55)/.45;dy=lerp(.62,-.62,k*k*(3-2*k));dz=.5*math.sin(math.pi*k);m=lerp(26,0,k)+26*math.sin(math.pi*k)
            F[q]=(V3(.50*sg,y+2.05+dy,.34+dz),m,0,3)
        b=math.cos(2*TAU*f);arm={'L':(-25,-78+5*b,-45,-30),'R':(-62,-88,-60,-30)};M=g.pose(V3(0,y+2.05,4.12+.07*b),(-2+b,-2,-2,-6+2*b,-2),0,0,F,arm,(-18,26*math.sin(20*t)),14*math.sin(3*t),0);d.set(M,20,(10+12*math.sin(17*t),10-12*math.sin(17*t)));c.set(Matrix.Translation((0,y,.03*abs(math.sin(9*t)))),y/1.49);u=S(8.62,9.98,t);look((lerp(-12.,-8.,u),y-lerp(12.,14.5,u),lerp(3.6,5.4,u)),(0,y-1.1,3.7),46,t,.008,roll=lerp(.06,-.05,u))
    return fr
def F_():                                               # one day he just stood up, and walked
    street((0,-2,5));g=Rig(DOGJ);d=Dog('d',rise(g,.55),g);c=Cart();T0,T1,T2=10.12,10.92,11.36
    def fr(t):
        k=S(T0,T1,t)+.045*math.sin(14*(t-T1))*math.exp(-6*max(t-T1,0))*(t>T1);hd=(10*math.sin(2.4*t),0,4)
        if t<T2:M=rise(g,k,head=hd)
        else:
            a=t-T2;y=2.05+.02-3.7*a*min(1,.5+a);W=upright(g,a,0,y,3.4,.50,phase=.29,head=hd);R0=rise(g,1.,head=hd);w=S(0,.28,a);M=W if w>=1 else {b:R0[b]*(1-w)+W[b]*w for b in W}
        d.set(M,lerp(8,16,k),(6*math.sin(9*t),-6*math.sin(9*t)));s=max(t-10.35,0);e=1-math.exp(-1.6*s);c.set(Matrix.Translation((-5.0*e,-1.2*e,0))@Matrix.Rotation(-1.0*e,4,'Z'),-5*e);u=S(9.98,11.0,t);v=S(11.2,12.2,t);look(lerp(lerp((9.4,-12.4,3.4),(5.4,-14.6,4.4),u),(1.6,-17.4,6.8),v),lerp(lerp((0,-.5,3.8),(0,1.2,5.8),u),(0,-.6,6.3),v),46,t,.006,roll=lerp(-.05,.05,(t-9.98)/2.22))
    return fr
def G_():                                               # here is the strange part
    street((0,0,8));g,d=dogup(fine=True)
    def fr(t):
        k=S(12.5,12.85,t);M=upright(g,t,0,0,0,.6,head=(lerp(-26,4,S(12.25,12.6,t)),18*k*(1-.25*S(13.3,13.6,t)),2+2*math.sin(2*t)),stand=True);M=moved(M,M4(np.eye(3),(0,0,.03*math.sin(9*t))));d.set(M,14+4*math.sin(12*t),(7*math.sin(5*t)+20*k,7*math.sin(5*t+1)-8*k));u=S(12.2,13.88,t);look(lerp((-4.6,-8.4,8.0),(1.0,-6.0,8.7),u),lerp((0,-.6,7.9),(0,-.9,8.35),u),44,t,.006,roll=lerp(-.06,.04,u))
    return fr
def lying(g,t,k=0.):
    """a goat that cannot use its front legs: chest on the ground. k: how far the hind legs push it up"""
    w=math.sin(7*t);F={q:(V3(.55*sg,2.0,.72),lerp(30,10,k),0,14) for q,sg in(('L',1),('R',-1))};return g.pose(V3(0,2.0,lerp(2.55,4.0,k)),(lerp(10,31,k)+w*k,lerp(10,30,k),lerp(7,26,k),lerp(4,10,k)+2*w*k,lerp(0,4,k)),0,0,F,{'L':(34,-86,78,92),'R':(28,-82,82,96)},(20,16*math.sin(9*t)),16*math.sin(1.5*t),6*math.sin(1.9*t))
def H_():                                               # a goat that could not use its front legs
    meadow((0,0,3));g=Rig(GOATJ);d=Goat('g',lying(g,0,.45),g);R=[ball('rg%d'%i,(0,0,0),r,glow('rgm%d'%i,(1.,.08,.03),1.3,a,edge=2.),4) for i,(r,a) in enumerate(((1.0,.5),(1.0,.5)))]
    for o in R:o.visible_shadow=False
    def fr(t):
        k=S(14.8,15.35,t)*(1-S(15.75,16.0,t))+.75*S(16.35,16.75,t)*(1-S(17.0,17.25,t));M=lying(g,t,k);d.set(M)
        for i,q in enumerate('LR'):put(R[i],(ap(M['rad.'+q],g.J['elb.'+q])+ap(M['rad.'+q],g.J['car.'+q]))/2,(0,0,0),.9+.08*math.sin(10*t));setalpha(MC['rgm%d'%i],.45*S(16.2,16.4,t)*(.7+.3*math.sin(10*t)));show(t>16.2,R[i])
        u=S(13.88,17.38,t);v=(t-13.88)/3.5;w=.5*u+.5*v;an=lerp(-.95,.55,w);D=lerp(17.5,11.5,w);look((D*math.sin(an),-.5-D*math.cos(an),lerp(4.6,3.0,w)),(0,-.4,lerp(2.6,2.3,w)),46,t,.006,roll=lerp(-.06,.05,w))
    return fr
def I_():                                               # so it learned to hop on two
    meadow((0,0,5));g=Rig(GOATJ);d=Goat('g',goatup(g,0,still=True),g);hp=1.75
    def fr(t):
        a=t-17.38;y=5.2-5.6*a;d.set(goatup(g,a,0,y,0,0,hp,1.5,head=(12*math.sin(2*t),0,4)))
        u=S(17.38,19.02,t);look((lerp(-14.5,-9.4,u),y-lerp(11,15.5,u),lerp(2.6,5.0,u)),(0,y-.3,lerp(5.7,6.2,u)),47,t,.008,roll=lerp(.07,-.05,u))
    return fr
def lab(): world(top=(.015,.06,.15),low=(.006,.018,.05),k=.7);light((-10,-16,16),(0,0,5),2400,5,(1,.93,.85));light((12,-10,5),(0,0,5),800,6,(.6,.8,1));light((0,14,14),(0,0,6),2600,6,(.45,.75,1.));mesh('lf',[(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[(0,1,2,3)],mat('lfm',(.012,.035,.075),.6,coat=.12))
def glassgoat(g,M0,a=.42): b=Beast('gg',g,goatparts(),M0,lambda c,d,N:np.ones((len(c),3)),.05,m=glow('xray',(.30,.72,1.),1.25,a,edge=-2.0));b.o.visible_shadow=False;return b
def ring(name,r,col): o=lathe(name,[(r+.05*math.cos(q),.05*math.sin(q)) for q in np.linspace(0,TAU,9)],glow(name+'m',col,2.6,.95),128);o.visible_shadow=False;return o
SKG=[('pelvis','femur','tibia','shank','spine','loin','ribs','front','skull')]
def J_():                                               # a scientist looked inside: the bones had changed shape
    lab();g=Rig(GOATJ);M0=goatup(g,0,still=True);B=GoatBones(g);G=glassgoat(g,M0);d=Goat('g',M0,g);r1=ring('scn',2.9,(.25,1.,.85));T0,T1=19.95,20.95
    pt=d.b;co=np.einsum('i,ni->n',V3(0,0,1),pt.pv);hz=np.repeat(co[pt.hi],3) if pt.hair else None
    def fr(t):
        sw=1.2*math.sin(1.5*(t-19));M=goatup(g,0,still=True,head=(6*math.sin(1.4*t),0,6+2*math.sin(2*t)));B.set(M);G.set(M);d.set(M);z=lerp(12.2,-.3,S(T0,T1,t));show(T0-.12<t<T1+.1,r1);r1.matrix_world=Matrix.Translation((0,-.4,z));o=d.b.o;v=d.b.pv.copy();on=t<T1
        d.visible(on);B.visible(t>T0)
        if t>T0 and on:
            for b,o in B.r.O:show(min((o.matrix_world@Vector(c))[2] for c in o.bound_box)>z-.25,o)
        G.set(M);show(t>T0,G.o)
        if on and t>T0:                                  # the glass body only above the ring, the skin only below it
            q=G.pv.copy()
            for sg in(-1,1):
                m_=q[:,0]*sg>=0;lo=m_&(q[:,2]<z);nr=q[m_&(np.abs(q[:,2]-z)<.12)];hi=q[m_&(q[:,2]>=z)];c=nr if len(nr) else hi
                q[lo]=(*c.mean(0)[:2],z) if len(c) else (0,0,-60)
            mesh('gg',q)
            up=v[:,2]>z;nr=np.abs(v[:,2]-z)<.12
            for sg in(-1,1):
                sd=(v[:,0]*sg>=0)&up;c0=v[nr&(v[:,0]*sg>=0)];v[sd]=(*(c0.mean(0)[:2] if len(c0) else v[~up].mean(0)[:2]),z)
            mesh('g',v);h=np.zeros(len(d.b.ho.data.vertices)*3,np.float32);d.b.ho.data.vertices.foreach_get('co',h);h=h.reshape(-1,3);H3=h.reshape(-1,3,3);q=H3[:,:,2].max(1)>z;H3[q]=np.minimum(H3[q][:,:1],[9e9,9e9,z]);mesh('gh',h)
            for b,o in d.r.O:p=ap(np.array(o.matrix_world),np.array([c[:] for c in o.bound_box]).mean(0));show(p[2]<z,o)
        k=S(21.15,21.4,t);pu=.75+.25*math.sin(9*t);B.light(('pelvis','femur','tibia','shank','loin'),.42*k*pu,(1.,.30,.015));u=S(19.02,21.0,t);w=S(20.95,22.3,t);an=lerp(-1.25,-.55,u)+.62*w+.05*(t-19);D=lerp(18.5,12.5,w);look((D*math.sin(an),-D*math.cos(an),lerp(6.6,5.2,w)),(0,-.2,lerp(6.0,4.4,w)),45,t,.005,roll=lerp(-.06,.05,(t-19.02)/3.94))
    return fr
def K_():                                               # its hips, its legs
    lab();g=Rig(GOATJ);M0=goatup(g,0,still=True);B=GoatBones(g);G=glassgoat(g,M0,.26)
    def fr(t):
        M=goatup(g,0,still=True,head=(6*math.sin(1.4*t),0,8));B.set(M);G.set(M);pu=.78+.22*math.sin(9*t);a=S(23.0,23.14,t);b=S(23.88,24.02,t);B.light('pelvis',.55*a*(1-.85*b)*pu,(1.,.30,.015));B.light(('femur','tibia','shank'),.55*b*pu,(.02,.55,1.));u=S(22.96,23.8,t);w=S(23.75,24.4,t);an=lerp(-.35,-1.15,u)+.55*w+.06*(t-23);D=lerp(8.8,10.8,w);look((D*math.sin(an),-D*math.cos(an),lerp(5.8,3.4,w)),(0,.35,lerp(5.0,3.0,w)),43,t,.005,roll=lerp(.05,-.06,(t-22.96)/1.94))
    return fr
def L_():                                               # even its muscles had rebuilt themselves for standing
    lab();g=Rig(GOATJ);M0=goatup(g,0,still=True);B=GoatBones(g);G=glassgoat(g,M0,.20);m=goatmuscles(g,M0);v0=m.v.copy();N=m.N.copy();rl=glow('mrim',(1.,.16,.06),1.1,.30,edge=-2.4);n0=m.W@np.array([1. if b=='pel' or b.startswith('fem') else .55 for b in m.b])
    def fr(t):
        M=goatup(g,0,still=True,head=(6*math.sin(1.4*t),0,6));B.set(M);G.set(M);k=S(24.98,25.55,t)+.10*math.sin(13*(t-25.55))*math.exp(-5*max(t-25.55,0))*(t>25.55);pul=.035*math.sin(7*t)*S(25.6,26,t);m.v=v0-N*(.26*(1-k))[...,None] if np.ndim(k) else v0-N*(.24*(1-k)-pul*n0[:,None]);m.set(M);show(k>.05,m.o);u=S(24.9,26.6,t);w=(t-24.9)/2.8;an=lerp(-2.15,-.95,.6*u+.4*w);D=lerp(9.6,16.4,S(25.6,27.4,t));look((D*math.sin(an),-D*math.cos(an),lerp(5.4,6.4,u)),(0,.1,lerp(4.3,5.8,S(25.6,27.4,t))),44,t,.005,roll=lerp(-.06,.05,w))
    return fr
def boop():
    """press of the ending: the dog leans in from above and presses the button with his nose"""
    g=Rig(DOGJ);M0=fours(g,pitch=(0,0,0,-10,0));d=Dog('bd',M0,g,h=.06,fur=30000);nose=V3(0,-4.82,6.03);k=1.05
    def f(t,B):
        a=t-B.T;w=math.sin(2.1*(t-B.T0));hd=8*w*(1-S(-.35,-.1,a))+13*math.sin(5*max(a-.45,0))*S(.45,.7,a);M=fours(g,pitch=(0,0,0,-10+3*w,0),head=(0,hd),tail=(30,30*math.sin(18*t)));F=nrm(-B.n*.50-B.y*.86);U=nrm(B.n-F*(B.n@F));X=nrm(np.cross(-F,U))
        R=np.stack([X,-F,U],1)*k;p=ap(M['head'],nose);h=B.h(t,2.6,.5)+.03;q=S(.16,.62,a);tgt=B.at(h+.9*q,.2*w*(1-S(-.3,0,a)),.1+2.05*q);G=M4(R,tgt-R@p);d.set(moved(M,G),lerp(3,17,S(.2,.5,a)),(8*math.sin(6*t),-8*math.sin(6*t)))
    return f
if __name__=='__main__':
    import follow;END=30.6;Z_=lambda:follow.ending(27.70,29.18,END,boop)
    run({**dict(zip('ABCDEFGHIJKL',(A_,B_,C_,D_,E_,F_,G_,H_,I_,J_,K_,L_))),'Z':Z_},CUT+[END],exposure=-.05)
