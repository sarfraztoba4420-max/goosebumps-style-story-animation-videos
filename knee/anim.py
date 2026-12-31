"""Vertical reel: why a knee replacement holds without healing. x = side to side, y = front (-) to back (+), z up, joint line z = 0, 1 unit = 1 cm. See kit.py for usage."""
import sys,os;H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_+'/..')
from wet import *
import kit
X_={};exec(open(H_+'/cues.py').read(),X_);CUT=X_['CUT'];NM='ABCDEFGHIJKLMNOPQ'
def dark(): world(top=(.020,.082,.092),low=(.002,.011,.014),k=.42,soft=.85)
def lamps(e=1.,c=(0,0,0)): c=V3(*c);light(c+V3(-12,-20,16),c,3000*e,8,(1,.96,.90));light(c+V3(18,-12,2),c,900*e,8,(.80,.90,1));light(c+V3(4,16,14),c+V3(0,0,3),2200*e,7,(.70,.85,1))
def move(q,t,a,b,ta,tb,lens=50,ease=True): i=NM.index(q);u=(t-CUT[i])/(CUT[i+1]-CUT[i]);u=S(-.12,1.12,u);look(lerp(a,b,u),lerp(ta,tb,u),lens,t,.002)
# ---------- shapes ----------
def femur(p):
    X,Y,Z=p;sh=seg(p,(0,-.1,30),(0,.1,6.5),1.35,1.75);m=ell(p,(0,-.1,5.0),(3.5,2.4,3.6));d=smin(sh,m,1.6)
    for x,w in((-2.25,1.70),(2.25,1.72)):d=smin(d,ell(p,(x,.35,2.95),(w,3.35,2.95)),.75)
    d=smin(d,ell(p,(0,-.9,3.3),(2.4,2.3,2.7)),.7);d=smax(d,-ell(p,(0,-4.1,3.2),(1.25,1.55,4.2)),.55);return smax(d,-ell(p,(0,3.1,1.0),(.95,3.0,2.5)),.35)
def femur_s(p): return femur(p)                          # surface with cartilage on is this shape grown by .20
def tib(p,top=-.55):
    X,Y,Z=p;rx=np.interp(Z,[-14,-9,-6,-3.6,-1.8,-.4],[1.25,1.35,1.65,2.7,3.75,3.95]);ry=np.interp(Z,[-14,-9,-6,-3.6,-1.8,-.4],[1.35,1.5,1.75,2.2,2.6,2.65]);q=((np.abs(X)/rx)**2.5+(np.abs(Y-.15)/ry)**2.5+1e-9)**(1/2.5);d=(q-1)*np.minimum(rx,ry)*.9
    d=smin(d,ell(p,(0,-2.1,-4.6),(1.0,.9,1.7)),.6);d=smax(d,Z-top,.35)
    if top>-.6:
        for x in(-.45,.5):d=smin(d,seg(p,(x,.3,-.9),(x*.9,.3,-.05),.38,.12),.25)
    return np.maximum(d,-13.5-Z)
def fib(p): return seg(p,(3.7,1.5,-2.9),(3.5,1.7,-14),.78,.48)
# cut planes of the thighbone: (point y,z ; outward normal y,z)
PL=[((0,.95),(0,-1)),((-2.42,0),(-1,0)),((2.55,0),(1,0)),((-1.6,.95),(-.707,-.707)),((1.75,.95),(.707,-.707))]
def cutbox(p,k=0.):
    X,Y,Z=p;return np.maximum.reduce([(Y-a[0])*n[0]+(Z-a[1])*n[1]-k for a,n in PL])
def implant(p):
    X,Y,Z=p;o=smax(femur(p)-.10,np.abs(X)-3.75,.25);d=np.maximum(o,-cutbox(p));top=np.where(Y<0,Z-5.2+.10*X*X,Z-4.7);d=np.maximum(d,top);return d
NEW,OLDB=V3(.86,.77,.60),V3(.80,.66,.46)
def bcol(cutd=None,worn=None,f=femur):
    """bone colour; cutd(p)>-.02 marks a sawn face with its spongy inside"""
    def c(v):
        q=n3(v+20,.7,3,4);C=mix(np.broadcast_to(NEW,v.shape),NEW*V3(.80,.68,.52),np.clip(q*1.5-.35,0,1))
        if cutd is not None:
            on=np.abs(cutd(v.T))<.07;dp=-f(v.T);a,b=worley(v[:,0]*2.3+v[:,1]*1.2+40,v[:,2]*2.3+v[:,1]*1.6+40,3);por=sm(.10,.24,b-a)*sm(.10,.30,dp);S_=mix(np.broadcast_to(V3(.93,.83,.62),v.shape),mix(np.broadcast_to(V3(.50,.09,.05),v.shape),[.78,.36,.16],np.clip((q-.3)*2,0,1)),por);C=np.where(on[:,None],S_,C)
        return C
    return c
def bm(): return wet('bonem',sss=.12,scale=.10,rough=.42,cap=0,cscale=1.5,fine=7,bump=.18,bdist=.03,coat=.25,var=.10)
def steel(): return mat('cocr',(.80,.82,.85),.24,metal=.72,coat=.55)
def poly(): return mat('uhmw',(.90,.93,.95),.28,coat=.5,sss=.4)
def cemm(): return mat('cem',(.62,.86,.72),.42,coat=.35,sss=.25,bump=.12,bscale=6.,bdist=.03)
LO,HI=(-4.6,-4.4,-.4),(4.6,4.4,15.)
def thigh(name='fe',cut=False,hi=15.,h=.11):
    f=(lambda p:np.maximum(femur(p),cutbox(p))) if cut else femur;return sdf(name,lambda p:np.maximum(f(p),p[2]-hi+.3),LO,(4.6,4.4,hi),h,bm(),bcol(cutbox if cut else None))
def shin(name='ti',cut=False,h=.11): f=(lambda p:tib(p,-1.45)) if cut else tib;return sdf(name,f,(-4.5,-3.6,-13.8),(4.5,3.6,.4),h,bm(),bcol((lambda p:np.minimum(p[2]+1.45,0)) if cut else None,f=lambda p:tib(p)))
def fibula(): return sdf('fi',fib,(2.6,.4,-14.6),(4.8,2.8,-1.9),.11,bm(),bcol())
def cart(name='ca',wear=0.):
    m=mat('carm',(.72,.86,.92),.10,coat=1.,sss=.35);
    def f(p):
        X,Y,Z=p;e=np.where(Y<0,5.0,4.6);k=.20 if not wear else .20*sm(.60,.42,n3(np.stack([X,Y,Z],-1).astype(np.float32)+7,.55,5,3))-.05;return np.maximum(np.maximum(femur(p)-k,-(femur(p)-.015)),Z-e+.12*X*X*.4)
    return sdf(name,f,(-4.7,-4.6,-.5),(4.7,4.6,5.2),.06,m)
def tcart(name='tc',wear=0.):
    m=mat('carm',(.72,.86,.92),.10,coat=1.,sss=.35)
    def f(p):
        X,Y,Z=p;d=None
        for x in(-2.15,2.15): q=np.maximum(np.maximum(ell(p,(x,.15,-.55),(1.55,2.1,.62)),-.56-Z),-(femur(p)-.24));d=q if d is None else np.minimum(d,q)
        return d
    return sdf(name,f,(-4,-2.6,-.7),(4,2.8,.3),.07,m)
def cap(name='im',h=.075,m=None): return sdf(name,implant,(-4.2,-4.2,-.4),(4.2,4.4,5.6),h,m or steel())
def tray(name='tr',m=None):
    def f(p):
        X,Y,Z=p;o=np.maximum(tib(p,9.)+.10,np.abs(Z+1.15)-.20);d=smin(o,np.maximum(np.hypot(X,Y-.3)-.62*np.interp(Z,[-5.,-1.3],[.75,1.]),np.maximum(Z+1.1,-4.8-Z)),.15);w=np.maximum(np.abs(np.abs(X)*.55+(Y-.3)*-.0-(0))-9,0);fin=np.maximum(np.maximum(np.abs(Y-.3-.35*np.abs(X))-.13,np.abs(X)-2.1*np.interp(Z,[-3.4,-1.3],[.25,1.])),np.maximum(Z+1.1,-3.4-Z));return np.minimum(d,fin)
    return sdf(name,f,(-4.3,-3.2,-5.1),(4.3,3.3,-.8),.07,m or steel())
def insert(name='pe',m=None):
    def f(p):
        X,Y,Z=p;o=smax(tib(p,9.)+.14,np.abs(Z+.42)-.53,.12);return smax(o,-(femur(p)-.13),.06)
    return sdf(name,f,(-4.3,-3.2,-1.1),(4.3,3.3,.4),.07,m or poly())
def flex(a,*obs):                                        # bend: the shin turns about the centre of the round thighbone ends
    M=Matrix.Translation((0,.35,2.95))@Matrix.Rotation(a,4,'X')@Matrix.Translation((0,-.35,-2.95))
    for o in obs:o.matrix_world=M
    return M
def soft(): 
    pm=bm();o=[sdf('pat',lambda p:smin(ell(p,(0,-4.75,3.6),(1.95,.85,2.0)),ell(p,(0,-4.6,2.5),(1.0,.6,1.2)),.4),(-2.2,-5.8,1.),(2.2,-3.7,5.8),.09,pm,bcol())]
    tm=wet('tend',sss=.25,scale=.12,rough=.34,cap=.05,cscale=1.2,fine=10,bump=.35,bdist=.04,coat=.5,var=.12);P=[];R=[]
    for x in np.linspace(-.9,.9,11): P.append(bez((x*1.1,-5.25,2.2),(x,-5.2,-.6),(x*.7,-3.05,-4.3)));R.append(np.full(120,.17))
    TC=lambda P:[np.broadcast_to(V3(.86,.72,.60)*(.88+.10*(i%3)),(len(q),3)) for i,q in enumerate(P)];o.append(tubes('pt',P,R,tm,8,TC(P)));P=[];R=[]
    for x in np.linspace(-1.5,1.5,15): P.append(bez((x*1.,-5.3,5.0),(x*1.1,-4.4,8.5),(x*1.3,-2.6,15.)));R.append(np.full(120,.19))
    o.append(tubes('qt',P,R,tm,8,TC(P)));return o,tm
def bez(a,b,c,n=120): t=np.linspace(0,1,n)[:,None];a,b,c=V3(*a),V3(*b),V3(*c);return a*(1-t)**2+2*b*t*(1-t)+c*t*t
def sawblade():
    e=bpy.data.objects.new('saw',None);link(e);n=26;w=1.25;T=[(x,.0 if i%2 else -.16) for i,x in enumerate(np.linspace(-w,w,n))];L=[(-w*.8,9.),(-w*.8,5.5),(-w,1.)]+T+[(w,1.),(w*.8,5.5),(w*.8,9.)];b=extrude('bl',[L],.09,mat('bld',(.62,.64,.68),.18,metal=1.));h=rbox('sh',(3.0,3.2,2.6),.5,mat('shm',(.10,.12,.14),.35,coat=.6),5);g=rbox('sh2',(2.6,6.,2.2),.6,mat('shm2',(.55,.57,.60),.25,metal=1.),5);h.location=(0,10.2,0);g.location=(0,14.4,0)
    for o in(b,h,g):o.parent=e
    return e,b
def dust(n=160,seed=2): return Swarm('dst',n,mat('dstm',(.93,.86,.70),.6),sub=1),np.random.default_rng(seed)
# ---------- shots ----------
def A_():                                               # the saw takes the ends off
    dark();lamps(1.05,(0,0,2));z0=.95;up=sdf('up',lambda p:np.maximum(femur(p),z0-p[2]),LO,HI,.11,bm(),bcol(lambda p:z0-p[2]));dn=sdf('dn',lambda p:np.maximum(femur(p),p[2]-z0+.02),LO,(4.6,4.4,2.),.08,bm(),bcol(lambda p:p[2]-z0+.02));ti=shin();fi=fibula();e,b=sawblade();D,r=dust();N=160;ph=r.uniform(0,1,N);v=r.normal(size=(N,3))
    def fr(t):
        k=S(-.5,1.35,t);y=lerp(-4.6,4.2,k)-9.*S(1.45,2.0,t)*0;osc=.10*math.sin(2*math.pi*11.3*t);out=S(1.5,2.2,t);yy=y-10*out;e.matrix_world=Matrix.Translation((0,yy,z0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(osc,4,'Z')
        f=max(t-1.42,0);put(dn,(0,-3.2*f,-2.6*f-1.*f*f),(.9*f,0,.2*f));q=(t*1.6+ph)%1.;on=k<.97;D.set(np.c_[v[:,0]*2.2,y-1.6*q-.3+.5*v[:,1]*q,z0+(v[:,2]*.9+.8)*q-2.2*q*q],.075*np.sin(np.pi*q)*(.6+.4*np.abs(v[:,1]))*(1. if on else max(0,1-(t-1.35)*4))+1e-4);T=Matrix.Translation((0,0,-2.4-1.0*S(.0,1.5,t)))
        for o in(ti,fi):o.matrix_world=T
        move('A',t,(-13,-24,6),(-9,-22,4.5),(0,-.6,1.2),(0,-.6,1.0))
    return fr
class Knee:
    """the finished new knee"""
    def __init__(s,**k): s.f=thigh(cut=True);s.i=cap();s.t=shin(cut=True);s.fi=fibula();s.tr=tray();s.pe=insert();s.low=[s.t,s.fi,s.tr,s.pe];s.up=[s.f,s.i]
    def bend(s,a): return flex(a,*s.low)
def B_():                                               # and it carries you
    dark();lamps(1.1,(0,0,0));K=Knee();e=bpy.data.objects.new('leg',None);link(e)
    def fr(t):
        w=2*math.pi*.95*(t-2.25);a=.10+.75*max(math.sin(w),0)**1.3;sw=.30*math.sin(w+.9);M=Matrix.Translation((0,0,14))@Matrix.Rotation(-sw,4,'X')@Matrix.Translation((0,0,-14));B=K.bend(-a)
        for o in K.up:o.matrix_world=M
        for o in K.low:o.matrix_world=M@B
        move('B',t,(-30,-26,5),(-27,-29,3),(0,.3,0),(0,.3,0))
    return fr
def C_():                                               # a broken bone needs weeks
    dark();lamps(1.,(0,0,0));g=lambda p:.28*np.sin(p[0]*2.1+.5)+.18*np.sin(p[1]*3.3)+.5*p[0]*.5+.25*(n3(np.stack(p,-1).astype(np.float32)+9,1.6,3,3)-.5);sh=lambda p:np.maximum(seg(p,(0,0,-12),(0,0,12),1.55,1.55)+.12*np.sin(p[2]*.3),-(np.hypot(p[0],p[1])-.72));o=[]
    for i,s_ in enumerate((1,-1)): f=lambda p,s_=s_:np.maximum(np.maximum(sh(p),s_*(g(p)-p[2])),np.abs(p[2])-10);o.append(sdf('br%d'%i,f,(-2,-2,-10.2),(2,2,10.2),.075,bm(),bcol(lambda p:np.where(np.abs(p[2]-g(p))<.09,0,9.),f=lambda p:-np.ones_like(p[0])*0-.05)))
    cm=wet('calm',sss=.3,scale=.15,rough=.42,cap=.25,cscale=1.,fine=6,bump=.3,bdist=.05,coat=.45,var=.2)
    def cf(p):
        X,Y,Z=p;z=Z-.5*X*.5;n=n3(np.stack(p,-1).astype(np.float32)+15,.9,8,4);return np.maximum(np.hypot(X,Y)-(1.30+.95*np.exp(-(z/1.15)**2)+.75*(n-.47)),np.abs(z)-2.6)
    ca=sdf('cal',cf,(-2.9,-2.9,-3.6),(2.9,2.9,3.6),.08,cm,lambda v:mix(np.broadcast_to(V3(.78,.34,.24),v.shape),[.88,.70,.50],np.clip((n3(v+5,1.2,3,3)-.3)*2,0,1)));cv=verts(ca).copy();c1=bcol()(cv);c0=mix(np.broadcast_to(V3(.74,.20,.14),cv.shape),[.86,.50,.36],np.clip((n3(cv+5,1.2,3,3)-.3)*2,0,1))
    def fr(t):
        k=S(5.2,7.0,t);x=.55*(1-S(4.5,5.0,t))
        for q,s_ in zip(o,(1,-1)):put(q,(.22*s_*(1-k*.6),0,(.24+x)*s_*(1-.7*k)),(0,.05*s_*(1-k),0))
        g_=.62+.38*k;mesh('cal',cv*V3(g_,g_,.45+.55*k),col=mix(c0,c1,np.full(len(cv),S(6.1,7.,t))));show(k>.03,ca);move('C',t,(-7,-19,4),(-3,-16,1.5),(0,0,.2),(0,0,0))
    return fr
def D_():                                               # so how does this hold?
    dark();lamps(1.05,(0,0,2));f=thigh(cut=True);i=cap()
    def fr(t): k=.5-.5*math.cos(2*math.pi*(t-7.1)/1.7);put(i,(0,0,-3.6+1.6*k));move('D',t,(-13,-22,4),(-8,-24,1),(0,0,1.6),(0,0,1.8))
    return fr
def E_():                                               # the knee
    dark();lamps(1.05,(0,0,1));f=thigh();ti=shin();fi=fibula();c=cart();tc=tcart();s,_=soft()
    def fr(t): move('E',t,(-17,-36,7),(-10,-37,4),(0,-.8,1.5),(0,-.8,.8))
    return fr
def F_():                                               # smooth gliding
    dark();lamps(1.05,(0,0,1));f=thigh();ti=shin();fi=fibula();c=cart();tc=tcart()
    def fr(t): a=.15+.85*(.5-.5*math.cos(2*math.pi*(t-10.2)/2.6));flex(-a,ti,fi,tc);pin('cart',(-2.6,-2.75,2.0));move('F',t,(-17,-20,3),(-13,-17,1),(0,-.3,.9),(0,-.3,.7))
    return fr
def G_():                                               # worn away: bone on bone
    dark();lamps(1.05,(0,0,1));f=thigh();ti=shin();fi=fibula();c=cart();cw=cart('cw',1.);tc=tcart();hot=ball('hot',(0,0,0),1.,glow('hotm',(1.,.16,.06),1.8,.9,edge=2.6),4);h2=ball('hot2',(0,0,0),1.,MC['hotm'],4);D,r=dust(120,4);N=120;ph=r.uniform(0,1,N);v=r.normal(size=(N,3))
    for o in(hot,h2):o.visible_shadow=False
    def fr(t):
        w=S(13.5,14.5,t);show(w<.5,c);show(w>=.5,cw);a=.10+.45*(.5-.5*math.cos(2*math.pi*(t-13.2)/1.1));M=flex(-a,ti,fi,tc);dz=.42*w
        for o in(ti,fi,tc):o.matrix_world=Matrix.Translation((0,0,dz))@M
        tc.scale=(1,1,max(1-w,.02)) if 0 else tc.scale;show(w<.5,tc);b=S(14.5,15.,t)*(.6+.4*math.sin(2*math.pi*(t-14.5)/.55));put(hot,(-2.2,-2.7,.75),(0,0,0),(1.9*b+1e-4,1.5*b+1e-4,1.0*b+1e-4));put(h2,(2.2,-2.7,.75),(0,0,0),(1.9*b+1e-4,1.5*b+1e-4,1.0*b+1e-4))
        q=(t*1.1+ph)%1.;D.set(np.c_[np.where(v[:,0]>0,2.2,-2.2)+v[:,0]*.8,-2.0-1.1*q,.1+(.5*v[:,2]+.3)*q-1.5*q*q],.06*np.sin(np.pi*q)*S(14.4,14.9,t)+1e-4);pin('bb',(-2.2,-2.6,.62));move('G',t,(-13,-22,2.5),(-7,-20,.6),(0,-.3,.9),(-.3,-.3,.5))
    return fr
def H_():                                               # cut away the damaged surfaces
    dark();lamps(1.05,(0,0,2));f=thigh(cut=True);P=[]
    for i,(a,n) in enumerate(PL):                           # each slice is what lies outside its plane and inside the planes before it
        def g(p,i=i):
            X,Y,Z=p;d=femur(p)
            for j,(b,m) in enumerate(PL[:i+1]): s_=(Y-b[0])*m[0]+(Z-b[1])*m[1];d=np.maximum(d,-s_+.02 if j==i else s_)
            return d
        P.append(sdf('sl%d'%i,g,(-4.6,-4.4,-.4),(4.6,4.6,9.),.08,bm(),bcol(lambda p,a=a,n=n:(p[1]-a[0])*n[0]+(p[2]-a[1])*n[1]-.02)))
    e,b=sawblade();T0=[16.35,17.0,17.5,17.95,18.3]
    def fr(t):
        for i,(o,(a,n)) in enumerate(zip(P,PL)): k=max(t-T0[i]-.30,0);put(o,(0,n[0]*4.5*k,n[1]*3*k-9*k*k),(n[0]*-2.4*k,0,0));show(k<1.1,o)
        i=max(j for j in range(5) if t>=T0[j]);a,n=PL[i];tg=V3(0,-n[1],n[0]);tg=tg if i in(1,2) and tg[2]<0 or i in(0,) and tg[1]>0 else -tg;tg=(V3(0,1,0),V3(0,0,-1),V3(0,0,-1),V3(0,.707,-.707),V3(0,.707,.707))[i];u=S(T0[i]-.05,T0[i]+.32,t);c=V3(0,a[0],a[1]);c=c+tg*(lerp(-4.2,3.2,u)-float(np.dot(c-V3(0,0,2.),tg)));q=-V3(*tg);nn=V3(0,n[0],n[1]);X=np.cross(q,nn);R=Matrix(np.stack([X,q,nn],1).tolist()).to_4x4();e.matrix_world=Matrix.Translation(tuple(c))@R@Matrix.Rotation(.09*math.sin(70*t),4,'Z')
        move('H',t,(-24,-13,3),(-22,-15,4),(0,0,1.8),(0,0,2.2))
    return fr
def I_():                                               # the cap
    dark();lamps(1.1,(0,0,2));f=thigh(cut=True);i=cap();R=glow('rgm',(1.,.85,.45),1.4,.0,edge=-2.4)
    def fr(t): k=S(19.6,20.95,t);put(i,(0,0,-8.5*(1-k)),(0,0,0));move('I',t,(-20,-19,2),(-12,-20,0),(0,0,1.8),(0,0,2.0))
    return fr
def J_():                                               # the plate
    dark();lamps(1.1,(0,0,-1));t_=shin(cut=True);fi=fibula();tr=tray()
    def fr(t): k=S(21.7,22.95,t);put(tr,(0,0,7.8*(1-k)));move('J',t,(-15,-22,13),(-10,-22,10),(0,0,-.9),(0,0,-1.8))
    return fr
def K_():                                               # the spacer
    dark();lamps(1.1,(0,0,0));t_=shin(cut=True);fi=fibula();tr=tray();pe=insert();f=thigh(cut=True);i=cap()
    def fr(t):
        k=S(24.1,25.1,t);put(pe,(0,-8.*(1-k),.9*(1-S(24.7,25.15,t))));u=S(25.1,26.1,t)
        for o in(f,i):put(o,(0,0,7.*(1-u)))
        pin('pe',(-3.3,-1.6,-.55));move('K',t,(-14,-22,8),(-10,-23,4),(0,-.4,.6),(0,0,.8))
    return fr
# ---------- cement and spongy bone, 1 unit = 1 mm here ----------
def spong(p):                                           # >0 in the holes
    X,Y,Z=p;k=2.05;w=.9*np.stack([n3(np.stack([X,Y,Z],-1).astype(np.float32)*.5+a,1.,7+i,2) for i,a in enumerate((3,13,23))],0);x,y,z=X*k+w[0]*2.2,Y*k+w[1]*2.2,Z*k+w[2]*2.2;return (np.sin(x)*np.cos(y)+np.sin(y)*np.cos(z)+np.sin(z)*np.cos(x)+.36)/k*.62
BX=(4.2,2.4)
def boneblock(h=.065,zb=-7.5):
    m=wet('spm',sss=.18,scale=.15,rough=.40,cap=0,cscale=1.2,fine=6,bump=.2,bdist=.03,coat=.4,var=.08)
    def col(v): q=n3(v+20,.8,3,4);C=mix(np.broadcast_to(V3(.93,.83,.62),v.shape),[.80,.58,.36],np.clip(q*1.5-.4,0,1));return mix(C,[.62,.16,.09],sm(-1.4,.9,v[:,1])*.75)
    return sdf('spb',lambda p:np.maximum(smax(spong(p),np.maximum(np.abs(p[0])-BX[0],np.abs(p[1])-BX[1]),.06),np.maximum(p[2],zb-p[2])),(-4.4,-2.6,zb-.2),(4.4,2.6,.2),h,m,col)
class Dough:
    """cement that flows into the holes down to a depth"""
    def __init__(s,h=.085): s.h=h;s.lo=(-4.4,-2.6,-5.);s.hi=(4.4,2.6,1.6);ax=[np.arange(s.lo[i],s.hi[i]+h,h) for i in range(3)];s.P=np.meshgrid(*ax,indexing='ij');X,Y,Z=s.P;s.g=-spong(s.P)+.02;s.sd=np.maximum(np.abs(X)-BX[0]+.02,np.abs(Y)-BX[1]+.02);s.n=n3(np.stack([X,Y,0*X],-1).astype(np.float32)+4,.55,3,3);s.m=cemm();s.key=None
    def set(s,depth,top):
        k=(round(depth,3),round(top,3))
        if k==s.key:return
        s.key=k;X,Y,Z=s.P;dn=np.maximum(smax(s.g,s.sd,.05),np.maximum(Z-.02,-Z-depth*(.55+.9*s.n)));up=np.maximum(s.sd,np.maximum(Z-top,-.03-Z));d=np.minimum(dn,up) if top>.02 else dn;v,f,_,_=marching_cubes(np.pad(d.astype(np.float32),1,constant_values=1.),0,spacing=(s.h,)*3);v=v+np.array(s.lo)-s.h
        o=bpy.data.objects.get('dgh')
        if o is not None:me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
        s.o=mesh('dgh',v,f[:,::-1],s.m)
def plate(z=1.): 
    o=rbox('plt',(8.7,5.1,1.5),.12,steel(),3);return o
def L_():                                               # what holds it all? cement
    dark();lamps(1.05,(0,0,0));t_=shin(cut=True);fi=fibula();tr=tray();cm=cemm();c=sdf('cl',lambda p:smax(tib(p,9.)+.28+.18*(n3(np.stack(p,-1).astype(np.float32)+3,1.1,5,2)-.5),np.abs(p[2]+1.30)-.20+.10*(n3(np.stack([p[0],p[1],p[2]*0],-1).astype(np.float32)+8,1.4,2,2)-.5)*2,.16),(-4.3,-3.2,-1.8),(4.3,3.3,-.8),.07,cm)
    def fr(t): k=S(27.0,27.8,t);put(tr,(0,0,4.6-.6*k));put(c,(0,0,1.35*(1-k)+.12),(0,0,0),(1,1,max(k,.02)));show(t>27.9,c) if 0 else None;c.location=(0,0,.10+3.4*(1-k));pin('cem',(-2.9,-1.9,-1.1+3.4*(1-k)));move('L',t,(-13,-22,8),(-8,-20,5),(0,0,.4),(0,0,.4))
    return fr
def M_():                                               # it is not glue: on smooth bone it lets go
    dark();lamps(.62,(0,0,0));bk=rbox('smb',(8.6,5.,6.),.35,wet('smbm',sss=.15,scale=.15,rough=.22,cap=0,cscale=1.2,fine=6,bump=.08,bdist=.02,coat=.8,var=.10),5);v=verts(bk);bk.data.attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.broadcast_to(NEW,(len(v),3)),np.ones(len(v))].astype(np.float32).ravel());bk.location=(0,0,-3.);p=plate();c=rbox('cml',(8.3,4.7,.7),.18,cemm(),4)
    def fr(t):
        k=S(29.0,29.7,t);u=S(30.7,31.7,t);x=V3(-1.6*u,-.8*u,3.4*u)+V3(0,0,3.*(1-k));r=(-.06*u,-.22*u,0);put(c,tuple(x+V3(0,0,.36)),r);put(p,tuple(x+V3(0,0,1.46)),r);pin('gap',(1.,-2.6,.6));move('M',t,(-10,-22,7),(-6,-21,4.5),(0,0,.4),(0,0,.8))
    return fr
def N_():                                               # soft dough goes into the holes
    dark();lamps(.62,(0,0,-2));B=boneblock();D=Dough();p=plate()
    def fr(t): k=S(33.0,34.4,t);u=S(34.6,37.2,t);D.set(3.7*u,1.35-.75*u);top=1.35-.75*u;put(p,(0,0,top+.75+4.5*(1-k)));pin('hole',(1.4,-2.45,-2.2));move('N',t,(-8,-21,4.5),(-4,-15,-.5),(0,0,-1.6),(0,0,-1.5))
    return fr
def O_():                                               # hard: every hole is an anchor
    dark();lamps(.62,(0,0,-2));B=boneblock();D=Dough(.065);p=plate();D.set(3.7,.6);m=B.data.materials[0];m2=mat('spg',(.93,.83,.62),.4,sss=.1);B.data.materials.clear();gm=glow('spgl',(.55,.80,.95),.55,.5,edge=-1.2);E=B.copy();link(E);B.data.materials.append(m);E.data=B.data.copy();E.data.materials.clear();E.data.materials.append(gm);E.visible_shadow=False
    def fr(t):
        k=S(38.9,39.5,t);show(k<.5,B);show(k>=.5,E);setalpha(gm,.55*(1-.75*S(39.5,40.4,t)));u=S(39.6,41.4,t);a=-.55*u
        M=Matrix.Rotation(a,4,'Z');jolt=.05*math.sin(40*t)*S(37.6,37.8,t)*(1-S(38.6,38.8,t));
        for o in(B,E,D.o,p):o.matrix_world=Matrix.Translation((0,0,jolt))@M
        p.matrix_world=Matrix.Translation((0,0,jolt))@M@Matrix.Translation((0,0,1.35));pin('anc',M@Vector((-1.2,-2.4,-1.9)));move('O',t,(-4,-15,-.5),(-3,-17.5,-9.5),(0,0,-1.5),(0,0,-1.5))
    return fr
def P_():                                               # it stands at once
    dark();lamps(1.1,(0,0,0));K=Knee()
    def fr(t): K.bend(-.9*(1-S(41.4,43.0,t)));move('P',t,(-26,-24,2),(-15,-31,3),(0,.4,0),(0,0,.4))
    return fr
def Q_():                                               # eight in ten after 25 years
    dark();lamps(1.9,(0,0,0));light((0,-40,6),(0,0,0),3500,16);K=[cap(h=.12),insert(),tray()];g=mat('dead',(.10,.12,.13),.6);G=[]
    for i in range(10):
        e=bpy.data.objects.new('e%d'%i,None);link(e);o=[]
        for k in K: c=bpy.data.objects.new('q',k.data.copy());link(c);c.parent=e;o.append(c)
        G.append((e,o))
    for k in K:k.hide_render=True
    def fr(t):
        for i,(e,o) in enumerate(G):
            a=spring(44.0+.07*i,t,1.2,9);bad=i in(7,9);d=S(45.9,46.5,t) if bad else 0.;x=-7.2+14.4*(i%2);z=21.5-9.4*(i//2);put(e,(x,0,z-1.2*d),(.05,.35*d,-.55+.10*math.sin(1.2*t+i)),max(a,1e-3)*1.08)
            for q in o:
                if bad and d>.5 and q.data.materials[0].name!='dead':q.data.materials.clear();q.data.materials.append(g)
        move('Q',t,(-11,-104,8),(4,-100,2),(0,0,0),(0,0,0))
    return fr
SH_={k:globals()[k+'_'] for k in NM}
if __name__=='__main__':run(SH_,CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4)
