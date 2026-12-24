"""Reel: the blind spot test. The viewer closes the left eye, looks at the cross and the ghost disappears. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from dog.anim import *
from extras import *
CUT=[0,1.22,7.38,9.62,11.36,12.98,14.50,17.58,19.76,21.0]
HERE=os.path.dirname(os.path.abspath(__file__));BG=(.045,.36,.74)
def lids(sd,k):                                          # one eye closes (k: 0..1)
    return {'orbicularis03.'+sd:((1,0,0),26*k),'orbicularis04.'+sd:((1,0,0),-9*k)}
def A_():                                               # close your left eye
    world(top=(.16,.62,.92),low=(.03,.30,.66));p=Person('w','female',hair='flow',haircol=(.20,.08,.03),shirt=(.92,.40,.05),eye=(.06,.22,.34),sleeve='long');e=lerp(p.h.head['eye.L'],p.h.head['eye.R'],.5);c=p.tf(e);light(c+V3(-6,-10,7),c,900,4,(1,.96,.9));light(c+V3(8,-7,1),c,260,5,(1,.85,.72));light(c+V3(2,8,6),c,700,4,(.75,.9,1))
    from mathutils.bvhtree import BVHTree
    p.act(lids('R',1.),extra=p.smile(.9));bpy.context.view_layer.update();ob=bpy.data.objects['wskin'];bv=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get());Hi=np.linalg.inv(p.Hm);u=np.linspace(0,1,24);q=p.h.head['eye.R'];L=[]          # lash line on the closed lid
    for w in u:c0=p.Hm@np.r_[q[0]+.25*(2*w-1),-6,q[2]-.085-.070*math.sin(math.pi*w),1];h=bv.ray_cast(Vector(c0[:3]),Vector((0,1,0)));L.append((Hi@np.r_[np.array(h[0])+np.array(h[1])*.012,1])[:3])
    L=np.array(L);ls=[L]+[np.array([L[i],L[i]+V3((u[i]-.5)*.12,-.05,-.07)]) for i in(2,6,10,13,17,21)];o=tubes('lash',ls,[.022*np.sin(math.pi*np.clip(u,.06,.94))**.5]+[np.array([.015,.004])]*6,mat('lashm',(.05,.02,.012),.6),8);p.wear(o)
    def fr(t):
        k=S(.10,.34,t);show(k>.85,o);P={'head':[((0,0,1),4*math.sin(1.4*t)),((0,1,0),5*k)],**lids('R',k),'levator04.R':((1,0,0),0)};b=1. if .0<t<0. else 0;p.act(P,gaze=(0,-1,-.02),extra=p.smile(.9*k));u=S(0,1.22,t);look(c+lerp(V3(.5,-9.8,.35),V3(-.25,-6.6,.10),u),c+lerp(V3(0,0,-.25),V3(-.05,0,-.12),u),50,t,.004,roll=lerp(-.04,.05,u))
    return fr
def stage(): world(top=BG,low=tuple(.86*np.array(BG)),soft=.95);light((-9,-14,13),(0,0,0),1700,6);light((11,-11,-2),(0,0,0),500,8,(.9,.95,1))
class Test:
    """cross on the left, ghost on the right: with the right eye on the cross the ghost lands on the blind spot, about 15 degrees to the outside and a little lower"""
    def __init__(s): stage();s.x=plus('cr',mat('crm',(.95,.10,.06),.25,coat=.8,emit=(1,.10,.04),es=.25),.72);s.g=Ghost();s.r=[lathe('rr%d'%i,[(1+.035*math.cos(a),.035*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('rrm%d'%i,(1,.93,.55),1.3,1.),96) for i in(0,1)]
    def set(s,t,mood=0.):
        b=1+.07*math.sin(5.2*t);s.x.matrix_world=Matrix.Translation((-4.45,0,.9))@Matrix.Rotation(.10*math.sin(1.7*t),4,'Y')@FACE4@Matrix.Scale(b,4)
        for i,o in enumerate(s.r):q=(t*.75+.5*i)%1;o.matrix_world=Matrix.Translation((-4.45,.3,.9))@FACE4@Matrix.Scale(1.05+.55*q,4);o.visible_shadow=False;setalpha(MC['rrm%d'%i],.8*(1-q)*S(0,.15,q))
        s.g.set((4.40,0,.12+.06*math.sin(3*t)),t,.92,mood);look((0,-30,0),(0,0,0),50)
def B_():                                               # stare at the cross, come closer
    T=Test()
    return lambda t:T.set(t)
def view(who=True):
    street(walkw=18);p=wife() if who else None;return p
def wave(p,t): p.act({'spine03':((0,1,0),3*math.sin(2*t)),'head':((0,1,0),6*math.sin(2*t+.5))},(0,0,0),0,{'R':dict(at=(-3.6+.55*math.sin(8*t),-1.4,17.3),x=(.25*math.sin(8*t),-.05,1),z=(0,1,.05),pole=(-1,.2,-.6),curl=(.05,.05,.07,.1),spread=.8,thumb=(.0,.0))},extra=p.smile(1.))
VIEW=lambda u:look(lerp((.6,-34,15.2),(-.3,-26,15.2),u),(0,0,13.4),50)
def V_():                                               # stills for the painting: with and without the friend
    p=view();a=CUT[-1]
    def fr(t):
        if t<a+.02:wave(p,.62)
        else:p.visible(False);show(False,*[r[0] for r in p.rigid])
        VIEW(.7)
    return fr
def hole(name='hl'):
    n=260;a=np.linspace(0,TAU,n,endpoint=False);r=np.r_[np.linspace(0,1,30),np.linspace(1.004,1.10,10)];R,T=np.meshgrid(r,a,indexing='ij');w=1+.045*np.sin(5*T+1)+.03*np.sin(9*T+2)+.02*np.sin(17*T);C=np.zeros(R.shape+(4,));C[...,:3]=mix(np.broadcast_to(V3(.004,.006,.015),R.shape+(3,)),[.25,.75,1.],sm(.93,1.0,R));C[...,3]=np.where(R<=1,1,np.clip(1-(R-1)/.1,0,1)**2);o=mesh(name,np.stack([R*w*np.cos(T),0*R,R*w*np.sin(T)],-1).reshape(-1,3),woodfaces(40,n),glow(name+'m',(1,1,1),1.,1.,attr=True),C.reshape(-1,4));o.visible_shadow=False;return o
def C_():                                               # there is a hole in your vision
    p=view();h=hole()
    def fr(t):
        wave(p,t);k=spring(7.52,t,.55,13);VIEW(S(7.38,9.7,t));c=np.array(CAM.matrix_world.translation);g=V3(0,-1.2,16.4);q=c+(g-c)*.62;h.matrix_world=Matrix.Translation(tuple(q))@Matrix.Rotation(.5*(t-7.4),4,'Y')@Matrix.Scale(max(2.35*k,1e-3)*.62*(1+.03*math.sin(7*t)),4);show(k>.01,h)
    return fr
# ---------- the eye, cut open: horizontal section of the right eye from above; 1 unit = 3 mm; front = -x, nose side = -z ----------
AX=lambda deg:V3(math.cos(math.radians(deg)),0,-math.sin(math.radians(deg)))
class Eye:
    def __init__(s,nd=21.):
        s.nd=nd;R=4.;d=AX(nd);n=260;th=np.linspace(0,math.pi,n);ph=np.linspace(-math.pi/2,math.pi/2,160);T,P=np.meshgrid(np.linspace(.0,math.pi*.70,n),np.linspace(0,math.pi,200),indexing='ij')
        U=np.stack([np.cos(T),np.sin(T)*np.sin(P),np.sin(T)*np.cos(P)],-1);a=np.degrees(np.arccos(np.clip(U@d,-1,1)));fv=np.degrees(np.arccos(np.clip(U@AX(-1),-1,1)));C=mix(np.broadcast_to(V3(.86,.30,.12),U.shape),[.95,.45,.20],n3(U,3.,4,3));C=mix(C,[.50,.10,.05],np.exp(-(fv/7)**2)*.8);C=mix(C,[1.,.80,.45],sm(8.0,6.4,a));vs=np.zeros(a.shape)
        e1=nrm(np.cross(d,V3(0,1,0)));e2=np.cross(d,e1);an=np.arctan2(U@e2,U@e1)
        for q in(-2.35,-1.75,-1.2,1.2,1.75,2.35,-.5,.5): vs=np.maximum(vs,np.exp(-((np.angle(np.exp(1j*(an-q-.30*np.sin(a*.09+q)-np.sign(q)*.004*a)))*np.sin(np.radians(a))*4)/(.085*np.clip(1.2-a/95,.3,1)))**2)*sm(100,60,a))
        C=mix(C,[.55,.02,.02],vs*.9);cup=.30*np.exp(-(a/4.)**2);mesh('ret',(U*(R*.90+cup[...,None])).reshape(-1,3),gridfaces(n,200),mat('retm',rough=.35,coat=.5,attr=True),C.reshape(-1,3))
        def ring(name,r0,r1,m,y,a0,a1,gap=None):          # flat cut edge between two radii
            q=np.linspace(math.radians(a0),math.radians(a1),420);
            V=np.stack([np.stack([r*np.cos(q),0*q+y,r*np.sin(q)],1) for r in(r0,r1)],1);F=gridfaces(420,2);F=[f for f in F if gap is None or not(gap[0]<math.degrees(q[f[0]//2])<gap[1])];return mesh(name,V.reshape(-1,3),F,m)
        g=(-nd-6.6,-nd+6.6);ring('sc',3.78,4.10,mat('scm',(.93,.92,.89),.35,coat=.4),0,-151,151,g);ring('ch',3.68,3.80,mat('chm',(.35,.03,.03),.4,coat=.3),-.004,-141,141,g);ring('rc',3.50,3.69,mat('rcm',(1.,.56,.26),.35,coat=.4),-.008,-112,112,(-nd-4,-nd+4))
        o=mesh('scb',(U*4.10).reshape(-1,3),gridfaces(n,200,True),mat('scm'));T2,P2=np.meshgrid(np.linspace(0,math.pi*.272,60),np.linspace(0,math.pi,80),indexing='ij');
        cr=2.62;cc=V3(-1.76,0,0);U2=np.stack([-np.cos(T2),np.sin(T2)*np.sin(P2),np.sin(T2)*np.cos(P2)],-1);mesh('cor',(cc+U2*cr*1.0).reshape(-1,3),gridfaces(60,80),glass('corm',(.75,.92,1),.25,.55));q=np.linspace(-math.pi*.275,math.pi*.275,80);mesh('core',np.stack([np.stack([cc[0]-r*np.cos(q),0*q-.004,r*np.sin(q)],1) for r in(cr-.16,cr+.03)],1).reshape(-1,3),gridfaces(80,2),mat('corem',(.62,.86,.98),.15,coat=.8))
        ir=mat('irm',(.10,.38,.62),.4,coat=.5);cy=mat('cym',(.50,.10,.07),.45,coat=.4)
        for sg in(-1,1):mesh('iri%d'%sg,[(-3.36+.10*k_,y,sg*z) for (z,k_) in((.62,0),(1.98,1)) for y in(-.02,.9)],[(0,1,3,2)],ir);tubes('irc%d'%sg,[np.stack([np.linspace(-3.38,-3.26,20),np.zeros(20)-.02,sg*np.linspace(.62,2.0,20)],1)],[np.linspace(.07,.13,20)],ir,12);ball('cil%d'%sg,(-2.98,.05,sg*2.18),(.44,.40,.30),cy,4,.25,3,4.);tubes('zon%d'%sg,[np.array([(-2.85+.08*i,.0,sg*2.05),(-2.68+.12*i,.0,sg*1.46)]) for i in(-1,0,1)],[np.full(2,.018)]*3,mat('zom',(.9,.9,.95),.4),6)
        ball('lens',(-2.68,.35,0),(.60,1.30,1.50),mat('lensm',(.72,.90,1.),.08,coat=1.,emit=(.5,.8,1),es=.12),5)
        p0=d*3.75;u=np.linspace(0,1,40)[:,None];s.path=p0+d*(5.2*u)+V3(0,0,-1.1)*u**2;k=np.random.default_rng(3);nf=80;off=k.normal(size=(nf,2));off=off/np.linalg.norm(off,axis=1)[:,None]*(.40*np.sqrt(k.uniform(0,1,nf)))[:,None];m=mat('nrv',rough=.35,coat=.5,attr=True)
        tubes('nerve',[s.path+np.outer(1+0*u[:,0],e1*x+e2*y*.6+V3(0,.25,0)) for x,y in off],[np.full(40,.052)]*nf,m,8,[V3(1.,.80,.42)*k.uniform(.8,1.1) for _ in range(nf)]);tubes('nsh',[s.path+V3(0,.42,0)],[np.full(40,.56)],mat('nshm',(.90,.86,.80),.4,coat=.3),24)
def lab(): world(top=(.06,.30,.52),low=(.012,.06,.18),k=.8);light((-9,-16,13),(0,0,0),2600,7,(1,.96,.9));light((12,-12,-5),(0,0,0),800,8,(1,.85,.72));light((2,12,12),(0,0,0),1500,7,(.75,.9,1))
def D_():                                               # it is where the eye plugs into the brain
    lab();E=Eye();g=Ghost();n0=V3(-1.95,0,0);g0=V3(-7.35,0,1.36);d=AX(E.nd)*3.62
    def fr(t):
        g.set(g0+V3(0,0,.1*math.sin(3*t)),t,.62);q=S(9.75,10.35,t);u=np.linspace(0,1,80)[:,None];A=lerp(g0+V3(.75,0,-.19),n0,u);B=lerp(n0,d,u);P=np.concatenate([A,B[1:]])+V3(0,-.12,0);k=min(int(q*158)+2,159);I=np.linspace(0,k-1,159);P=np.stack([np.interp(I,np.arange(159),P[:,i]) for i in range(3)],1);tubes('ray',[P],[np.full(159,.075)],glow('raym',(1.,.95,.45),3.2,.95),10).visible_shadow=False
        a=(t-10.3)*1.6;b=[(a+i/3)%1 for i in range(3)]
        for i,x in enumerate(b):o=ball('pl%d'%i,(0,0,0),.20,glow('plm',(1.,.9,.35),4.,.95,edge=.8),3);j=x*39;z=E.path[int(j)]*(1-j%1)+E.path[min(int(j)+1,39)]*(j%1);o.location=tuple(z+V3(0,-.55,0));show(t>10.4+.05,o);o.visible_shadow=False
        w=tween(t,(9.62,0),(10.4,.25),(11.4,1));look(lerp((-3.2,-33,3.6),(3.6,-12.5,.2),w),lerp((-1.9,0,.2),(3.5,0,-1.55),w),50,t,.003,roll=lerp(-.05,.06,w))
    return fr
def E_():                                               # nothing there can see: a carpet of light sensors with a bare patch
    lab();r=np.random.default_rng(4);n=5200;P=r.uniform(-11,11,(9000,2));P=np.array([p for i,p in enumerate(P)]);h=.5;ii,jj=np.meshgrid(np.arange(-26,27),np.arange(-30,31),indexing='ij');X=(ii+.5*(jj%2))*.44;Y=jj*.38;P=np.stack([X.ravel(),Y.ravel()],1)+r.normal(0,.035,(X.size,2));R=np.hypot(*P.T);P=P[(R>2.55+.10*np.sin(7*np.arctan2(P[:,1],P[:,0])))];n=len(P);cn=r.random(n)<.12
    z=np.linspace(0,1,9);prof=np.array([(.0,0),(.15,0),(.17,.5),(.17,1.05),(.12,1.12),(.115,1.7),(.10,1.95),(.05,2.05),(0,2.07)]);a=np.linspace(0,TAU,12,endpoint=False);v=np.array([(q*math.cos(b),q*math.sin(b),y) for q,y in prof for b in a]);f=woodfaces(9,12)[:,::-1];C=np.where(cn[:,None],V3(.98,.70,.08)[None],V3(.16,.55,.95)[None])*r.uniform(.8,1.1,n)[:,None];sw=Swarm('cone',n,mat('conem',rough=.25,coat=.7,attr=True),v,f,col=True);lathe('base',[(2.36,0),(8,0),(45,0)],mat('base',(.72,.17,.09),.45,coat=.4),120);nf=90;an=r.uniform(0,TAU,nf);T=[]
    u=np.linspace(0,1,40)
    for q in an:rr=np.clip(1-u*1.25,0,1)*r.uniform(3.2,9)+r.uniform(.1,1.2)*np.clip(u*2,0,1);T.append(np.stack([rr*np.cos(q),rr*np.sin(q),.18-3.2*np.clip((u-.62)/.38,0,1)**1.6+.02*rr],1))
    lathe('rim',[(2.35,.02),(2.2,.10),(1.95,.02),(1.7,-.4),(1.55,-1.4),(1.5,-4)],mat('rimm',(1.,.70,.40),.35,coat=.6),120);tubes('fib',T,[np.full(40,.045)]*nf,mat('fibm',(1.,.82,.50),.35,coat=.5),8)
    ph=60;q0=r.uniform(-4.5,4.5,(ph,2));sp=r.uniform(.7,1.3,ph);de=r.uniform(0,1,ph);drop=Swarm('pho',ph,glow('phom',(1.,.95,.5),3.5,1.),sub=1);drop.o.visible_shadow=False
    def fr(t):
        s=1+.05*np.sin(4*t+P[:,0]*1.3+P[:,1]);a=((t*1.5*sp+de)%1);hit=np.exp(-(((P[:,None]-q0[None])**2).sum(-1))/.12)*np.clip(1-((a[None]))/.35,0,1)*(t*1.5*sp+de>1)[None];g=hit.max(1);sw.set(np.c_[P,0*P[:,0]],np.stack([1+0*s,1+0*s,s],1),col=mix(C,[1.6,1.6,1.1],g));drop.set(np.c_[q0,9.5*(1-a)+1.6*(np.hypot(*q0.T)>2.4)-3*(np.hypot(*q0.T)<=2.4)*a],np.stack([0*a+.05,0*a+.05,0*a+.32],1));w=S(11.36,13.0,t);look(lerp((3.5,-11.5,9.5),(-1.8,-7.6,10.4),w),lerp((0,.6,.3),(0,.1,-.3),w),50,t,.003,roll=lerp(-.08,.06,w))
    return fr
def F_():                                               # follow, if your ghost disappeared
    stage();g=Ghost();pf=Puffs('gpf',26,3,smoke('gps',(.92,.95,1.),.9,.9,.6),1.1);sp=Sparks('gsp',50,4,(1.,.92,.5),4.,.09);T=14.12
    def fr(t):
        k=spring(12.75,t,.6,11)*(1-S(T,T+.09,t));g.set((.0+.3*math.sin(2*t),0,2.2+.25*math.sin(3.3*t)),t,2.1*k,mood=S(13.75,14.0,t),wave=1.6,tilt=.10*math.sin(2.7*t));g.show(k>.01);pf.set((0,0,2.2),t-T,(0,-.5,.4),2.6,.7,.8);sp.set((0,-.5,2.2),(0,-.4,.3),t-T,12,6,.5,1.3);u=S(12.98,14.5,t);look(lerp((-2.4,-24,.4),(2.0,-20.5,1.6),u),(0,0,.35),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
# ---------- the brain paints ----------
class Painter:
    def __init__(s):
        from PIL import Image
        world(top=(.98,.70,.30),low=(.80,.34,.10));light((-12,-18,18),(0,0,8),4200,7,(1,.97,.92));light((14,-14,6),(0,0,8),1300,8,(1,.9,.8));light((3,14,20),(0,0,8),2600,8,(.85,.93,1));plane((.80,.42,.16),mat('pfl',(.78,.40,.15),.4,coat=.35),n=60,size=120)
        im=[np.asarray(Image.open(HERE+'/view_%s.png'%k).convert('RGB'),np.float32)/255 for k in('with','without')];h,w=im[0].shape[:2];s.nx,s.nz=300,420;x=np.linspace(0,1,s.nx);z=np.linspace(0,1,s.nz);U,W_=np.meshgrid(x,z,indexing='ij');y0,y1=.06,.94;I=np.clip(((1-(y0+(y1-y0)*0-0*W_))*0+(1-W_)*(h-1)*.80+h*.03),0,h-1).astype(int);J=np.clip(U*(w-1),0,w-1).astype(int);s.a,s.b=[(q[I,J]**2.2) for q in im];s.X=(U-.5)*9.;s.Z=W_*12.8+3.6;s.m=mat('cvm',rough=.55,attr=True);s.F=gridfaces(s.nx,s.nz)
        wd=mat('esl',(.45,.22,.09),.45,coat=.3,bump=.3,bscale=4);bx('fr0',(-4.9,-4.45),(-.2,.45),(3.2,16.8),wd,.1);bx('fr1',(4.45,4.9),(-.2,.45),(3.2,16.8),wd,.1);bx('fr2',(-4.92,4.92),(-.24,.5),(3.15,3.62),wd,.1);bx('fr3',(-4.92,4.92),(-.24,.5),(16.38,16.87),wd,.1);bx('eb',(-5.4,5.4),(-.7,.8),(2.5,3.1),wd,.1);tubes('el',[np.array([(-3.4,.6,18.5),(-5.,1.,0)]),np.array([(3.4,.6,18.5),(5.,1.,0)]),np.array([(0,.8,18.5),(0,7.,0)])],[np.full(2,.28)]*3,wd,12)
        s.br=brain('br',sub=7);s.be=ball('beret',(0,0,0),(1.,1.,.34),mat('berm',(.75,.03,.05),.8,bump=.3,bscale=30),5);s.bs=ball('bst',(0,0,0),(.05,.05,.16),mat('berm'),3);s.h=Hand('R',arm=(),glove=(.95,.95,.96),name='pg');s.hc=V3(.28,-.06,10.15)
        s.st=tubes('bh',[np.stack([0*np.linspace(0,1,30),0*np.linspace(0,1,30),np.linspace(0,5.2,30)],1)],[.15*(1-.45*np.linspace(0,1,30))],mat('bhm',(.06,.18,.55),.25,coat=.8),16);s.fe=lathe('bf',[(0,-.75),(.20,-.75),(.23,.05),(0,.05)],mat('bfm',(.85,.72,.35),.22,metal=1.),32);s.ti=ball('bt',(0,0,-1.15),(.26,.17,.62),mat('btp',(.45,.70,.95),.35,coat=.6),4)
    def paint(s,q,t):
        """q 0..1: how much of the hole has been painted over"""
        d=np.hypot(s.X-s.hc[0],s.Z-s.hc[2]);w=1+.05*np.sin(5*np.arctan2(s.Z-s.hc[2],s.X-s.hc[0]));R=1.75*w;ins=sm(.02,-.02,d-R);C=s.a.copy();C=mix(C,[.10,.45,.85],sm(.14,.0,np.abs(d-R)-.02)*(1-S(.92,1.,q)));C=mix(C,[.004,.005,.012],ins);P,pr=s.path();k=int(q*(len(P)-1));m=np.zeros(d.shape)
        if k>1:
            for p in P[:k+1:3]:m=np.maximum(m,sm(.62,.50,np.hypot(s.X-p[0],(s.Z-p[2]))+.10*vnoise(s.X*9+40,s.Z*2+40,3)))
        C=mix(C,s.b,m*sm(.10,.0,d-R-.05)) ;mesh('canvas',np.stack([s.X,0*s.X-.02-.04*m*ins,s.Z],-1).reshape(-1,3),s.F,s.m,C.reshape(-1,3));return P[k]
    def path(s):
        u=np.linspace(0,1,240);z=s.hc[2]+1.75-3.5*u;hw=np.sqrt(np.clip(1.9**2-(z-s.hc[2])**2,.05,9));x=s.hc[0]+hw*(2*np.abs(((u*4.5)%1)*2-1)-1);return np.stack([x,0*x-.1,z],1),0
    def set(s,t,q,at=None):
        tip=s.paint(q,t) if at is None else (s.paint(q,t)*0+np.asarray(at));d=nrm(V3(.42,-.80,.10+.06*math.sin(9*t)));M=Matrix.Translation(tuple(tip))@Vector(tuple(d)).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Translation((0,0,1.75))
        for o in(s.st,s.fe,s.ti):o.matrix_world=M
        g=np.array(M@Vector((0,0,1.5)));up=nrm(np.cross(d,V3(-1,0,.2)));s.h.set(g+V3(.35,.05,-.55),nrm(V3(-.75,.35,.45)),nrm(V3(.45,-.75,.45)),curl=(.42,.52,.62,.66),thumb=(.75,.45),scale=1.55)
        bc=V3(3.0+.1*math.sin(2*t),-6.2,5.6+.18*math.sin(3.4*t));B=Matrix.Translation(tuple(bc))@Matrix.Rotation(-2.45+.08*math.sin(1.7*t),4,'Z')@Matrix.Rotation(.08*math.sin(3.4*t),4,'Y')@Matrix.Scale(2.25,4);s.br.matrix_world=B;s.be.matrix_world=B@Matrix.Translation((.28,-.15,.86))@Matrix.Rotation(.32,4,'Y')@Matrix.Scale(.72,4);s.bs.matrix_world=B@Matrix.Translation((.38,-.15,1.12))@Matrix.Rotation(.32,4,'Y')
        w=g+V3(.55,-.25,-1.05);a=bc+V3(-.9,.4,-1.0);u=np.linspace(0,1,30)[:,None];tubes('parm',[a*(1-u)+w*u+np.sin(math.pi*u)*V3(.5,-.4,-1.5)],[np.full(30,.17)],mat('armb',(.03,.03,.035),.35,coat=.6),12)
def G_():                                               # your brain painted over it
    s=Painter()
    def fr(t): s.set(t,S(14.95,17.35,t)**.9);u=S(14.5,17.6,t);look(lerp((-6.0,-27,11.5),(-1.5,-22.5,11.8),u),lerp((1.2,0,9.4),(1.0,0,9.6),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def H_():                                               # it has been faking that spot your whole life
    s=Painter()
    def fr(t): s.set(t,1.,at=lerp((2.6,-1.6,8.9),(3.2,-2.2,9.6),S(17.5,17.9,t))+V3(.25*math.sin(5*t),0,.35*math.sin(7*t)));u=S(17.58,19.8,t);look(lerp((-3.,-14.5,11.0),(-6.5,-28,11.5),u),lerp((.4,0,10.2),(1.2,0,9.2),u),50,t,.004,roll=lerp(.05,-.05,u))
    return fr
def I_():                                               # did not work? go again
    T=Test()
    def fr(t):T.set(t,mood=.6*S(19.9,20.2,t))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,V=V_),CUT+[CUT[-1]+.09])
