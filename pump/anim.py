"""Reel: how a gas pump knows that the tank is full. Station: 1 unit = 10 cm; cutaway of the nozzle: 1 unit = 1 cm. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
import car as carmod
T=22.75;CUT=[0,2.96,5.10,8.32,11.10,12.66,17.96,21.24,T]
GAS=lambda:mat('gas',(1.,.50,.03),.10,coat=1.,emit=(1.,.42,.02),es=.22);RED=(.80,.03,.03);STL=lambda:mat('steelp',rough=.24,metal=.8,coat=.3,attr=True)
HER=dict(sex='female',hair='flow',haircol=(.16,.06,.02),shirt=(.02,.42,.45),pants=(.62,.58,.50),shoes=(.86,.85,.82),tone=(.80,.47,.34),eye=(.05,.16,.10),sleeve='long',fineeye=True)
# ---------- the station ----------
class Nozzle:
    """tip along +x, grip at the origin"""
    def __init__(s,k=1.35):
        bl=mat('nbl',(.03,.03,.035),.45,coat=.4);rd=mat('nrd',RED,.30,coat=.8);st=STL();sp=path((.9,.28),(2.0,.28),(2.75,.02),(3.3,-.36),n=40,k=2);s.sp=sp;P=[]
        P.append(tubes('nz1',[path((-1.9,.30),(-1.1,.34),(.4,.34),(1.0,.28),n=24,k=1)],[np.interp(np.linspace(0,1,24),[0,.1,.5,.9,1],[.24,.30,.29,.40,.34])],rd,24));P.append(tubes('nz2',[path((-1.5,.1),(-1.45,-.75),(.1,-.85),(.65,-.05),n=40,k=2)],[np.full(40,.10)],bl,14));P.append(tubes('nz3',[path((-1.05,-.42),(-.2,-.42),(.45,-.05),n=20,k=1)],[np.full(20,.09)],mat('trg',(.75,.76,.78),.25,metal=.8),12));P.append(tubes('nz4',[path((-2.35,.27),(-1.8,.30),n=6)],[np.full(6,.34)],bl,20))
        P.append(pipe('nz5',sp,.145,.112,st,(.72,.74,.78),(.10,.10,.11),(.85,.86,.88),full=True,ns=20));a=np.linspace(0,TAU*7,220);P.append(tubes('nz6',[np.stack([lerp(1.0,1.75,a/a[-1]),.20*np.cos(a),.28+.20*np.sin(a)],1)],[np.full(220,.032)],mat('trg',(.75,.76,.78),.25,metal=.8),8))
        q,d=along(sp,np.array([.93]));d=nrm(d[0]);n=V3(0,.93,0)+.37*V3(-d[2],0,d[0]);s.hole=q[0]+nrm(n)*.145;h=lathe('nzh',[(0,.004),(.044,.004),(.044,0)],mat('blk',(.003,.003,.004),.9),24);h.matrix_world=TR(*s.hole)@Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4();r=tubes('nzr',[np.stack([.050*np.cos(np.linspace(0,TAU,30)),.050*np.sin(np.linspace(0,TAU,30)),0*np.linspace(0,1,30)],1)],[np.full(30,.007)],mat('trg',(.75,.76,.78),.25,metal=.8),6);r.matrix_world=h.matrix_world.copy();P+=[h,r];s.g=group('nozzle',P);s.k=k;s.P=P
    def set(s,at,d,roll=0.):
        x=nrm(np.asarray(d,float));z=nrm(V3(0,0,1)-x*x[2]);y=np.cross(z,x);s.M=TR(*at)@Matrix(np.stack([x,y,z],1).tolist()).to_4x4()@RX(roll)@Matrix.Scale(s.k,4);s.g.matrix_world=s.M;return s
    def at(s,p): return np.array(s.M@Vector(p))
FY,FZ=-17.2,8.05
class Station:
    def __init__(s):
        world(top=(1.,.60,.36),low=(.16,.24,.48),k=.75,cy=.45,soft=.75);gr=mat('grd',(.30,.31,.33),.7,bump=.35,bscale=1.4,bdist=.05,coat=.15);wh=mat('white',(.90,.90,.88),.35,coat=.5);rd=mat('prd',RED,.3,coat=.7);dk=mat('pdk',(.05,.055,.07),.4,coat=.4);lm=mat('plm',(1,.95,.85),.4,emit=(1,.90,.74),es=4.)
        bx('gr',(-160,160),(-120,200),(-1,0),gr,0);bx('isl',(21,33),(-30,30),(0,1.4),mat('isl',(.80,.80,.76),.6),.3);bx('ply',(20.7,33.3),(-30.3,30.3),(0,.7),mat('yel',(.95,.60,.02),.45,coat=.3),.1)
        for n,y in enumerate((-2,24)):
            bx('pb%d'%n,(23,31),(y-3,y+3),(1.4,19),wh,.5);bx('pt%d'%n,(22.7,31.3),(y-3.3,y+3.3),(18.6,22.6),rd,.5);bx('ps%d'%n,(24.4,29.6),(y-3.15,y-2.9),(12.2,17.4),dk,.1);bx('pg%d'%n,(25,29),(y-3.25,y-3.1),(14.6,16.8),mat('scr',(.1,.5,.6),.3,emit=(.25,.95,1.),es=1.6),.05);bx('pq%d'%n,(22.6,23.1),(y-1.6,y+1.6),(9,13),dk,.1)
        bx('can',(-30,60),(-60,70),(48,52),wh,.4);bx('cae',(-30.4,60.4),(-60.4,70.4),(49,51),rd,.3)
        for x in(4,34):
            for y in(-34,-6,22):bx('cl%d%d'%(x,y),(x-5,x+5),(y-3,y+3),(47.7,48.1),lm,.1)
        for y in(12,60):bx('pil%d'%y,(25,29),(y-2,y+2),(0,48),wh,.3)
        bx('shop',(-70,70),(110,130),(0,34),mat('shp',(.55,.36,.24),.7),.3);[bx('shw%d'%i,(-60+i*24,-40+i*24),(109.2,110),(5,24),mat('shl',(1,.85,.6),.4,emit=(1,.75,.42),es=1.5),.2) for i in range(5)];bx('shs',(-70,70),(108,112),(27,31),rd,.3)
        s.car=carmod.Car('car',col=(.02,.16,.50));s.car.set();x=float(np.max(carmod.surfx(np.array([FY]),np.array([FZ]))));s.f=V3(x,FY,FZ);bl=mat('nbl',(.03,.03,.035),.45,coat=.4)
        c=lathe('fc',[(0,-.1),(.95,-.1),(.95,.03),(1.12,.06),(1.12,-.1)],bl,48);c.matrix_world=TR(*s.f)@RY(math.pi/2);c=lathe('fc2',[(.0,.05),(.36,.05),(.42,.12),(.36,.18),(.30,.10)],mat('blk',(.003,.003,.004),.9),32);c.matrix_world=TR(*s.f)@RY(math.pi/2);d=lathe('fd',[(0,-.06),(1.0,-.06),(1.05,0),(1.0,.06),(0,.06)],mat('paintd',(.02,.16,.50),.22,coat=1.),48);d.matrix_world=TR(*(s.f+V3(.95,1.35,.0)))@RZ(-.5)@RY(math.pi/2)@RX(math.pi/2)
        light((34,-46,40),(10,-14,8),9500,14,(1,.93,.84));light((-6,-40,20),(10,-14,8),2600,12,(.7,.82,1));light((30,20,40),(12,-10,10),5200,12,(1,.72,.45));s.n=Nozzle();s.p=Person('her',**HER)
        s.hose=None
    def hoseto(s):
        a=s.n.at((-2.3,0,.27));b=V3(22.8,-3.4,11.);q=nrm(a-s.n.at((0,0,.3)));u=np.linspace(0,1,60)[:,None];c1=a+q*5+V3(0,0,-3.5);c2=b+V3(-3,-1,-9);tubes('hose',[(1-u)**3*a+3*u*(1-u)**2*c1+3*u*u*(1-u)*c2+u**3*b],[np.full(60,.24)],mat('hos',(.02,.02,.022),.5,coat=.3),14)
    def pump(s,t,j=0.,**m):
        """she stands at the car with the nozzle in the filler"""
        d=V3(-.90,-.05,-.12);tip=s.f+V3(.12,0,.0);s.n.set((0,0,0),d);o=tip-s.n.at((2.72,0,.05));o=o+V3(.05*j,0,.03*j);s.n.set(o,d);s.hoseto();g=s.n.at((-.55,0,.05));look_=m.pop('head',(0,0));P={'neck01':[(X,8+look_[1]*.4),(Z,look_[0]*.4)],'head':[(X,look_[1]*.6+2),(Z,look_[0]*.6)],'spine05':(X,3+.8*math.sin(2.2*t))};gz=m.pop('gaze',(0,-1,0));P,e=s.p.mood(P=P,**m)
        s.p.act(P,(g[0]+2.9,g[1]+2.7,0),-1.02,{'R':dict(at=g+V3(.0,.42,.26),x=(-.10,-.80,-.35),z=(.10,.42,.90),pole=(.4,.9,-.8),curl=(.62,.70,.72,.72),thumb=(.55,.45))},gaze=gz,extra=e)
START=((21.5,-33.,11.6),(12.6,-15.4,9.9)),((20.6,-30.5,11.3),(12.4,-15.4,9.9)),dict(roll=.04,lens=37)
def A_():
    s=Station();R=Rail([(0,1.52,*START),(1.92,2.62,((15.4,-24.5,9.3),(9.6,FY,8.2)),((14.4,-22.9,9.0),(9.4,FY,8.1)),dict(roll=-.06,lens=40)),(2.96,3.0,((13.6,-21,8.9),(-6,FY+4,7.)),((13.6,-21,8.9),(-8,FY+4,7.)),dict(roll=.0,lens=40))])
    def fr(t): s.pump(t,math.sin(40*t)*.25,wide=.35,pain=.1,head=(48-20*S(1.1,1.6,t),4*math.sin(1.2*t)),gaze=(.3,-1,-.05));R(t)
    return fr
def B_():                                               # she holds the tip up to the camera
    s=Station();ar=None;R=Rail([(2.92,2.94,((30,-26,14),(14,-24,13)),((30,-26,14),(15,-24,13)),dict(roll=0.,lens=44)),(3.24,4.02,((14.6,-30.5,14.2),(13.1,-19,13.6)),((13.8,-28.6,14.1),(12.9,-19,13.5)),dict(roll=-.05,lens=44)),(4.36,4.80,((13.0,-23.7,13.5),(12.45,-20.95,13.14)),((12.9,-23.3,13.45),(12.45,-20.95,13.14)),dict(roll=.06,lens=56)),(5.10,5.14,((12.9,-23.3,13.45),(12.9,-21,10.)),((12.9,-23.3,13.45),(12.9,-21,9.5)),dict(roll=0.,lens=56))])
    def fr(t):
        d=nrm(V3(-.62,-.70,.16));tip=V3(12.3+.03*math.sin(2*t),-21.2,13.2);s.n.set((0,0,0),d,0.);o=tip-s.n.at((3.1,0,-.25));s.n.set(o,d,0.);s.hoseto();g=s.n.at((-.55,0,.05));P={'neck01':(X,6),'head':[(X,6),(Z,-4)]};P,e=s.p.mood(P=P,wide=.5,grin=.2)
        s.p.act(P,(g[0]-1.3,g[1]+4.1,0),.12,{'R':dict(at=g+V3(.10,.42,.18),x=(.35,-.80,-.30),z=(.1,.45,.88),pole=(-.6,.5,-1),curl=(.62,.70,.72,.72),thumb=(.55,.45))},gaze=(.12,-1,-.15),extra=e);R(t,focus=s.n.at(s.n.hole),fstop=.35 if t>4.1 else .8)
    return fr
def splash(name,n,seed=3,size=.16): 
    r=np.random.default_rng(seed);S_=Swarm(name,n,GAS(),sub=1);o=r.uniform(0,1,n);d=r.normal(size=(n,3));q=r.uniform(.4,1.,n);z=size*r.uniform(.4,1.2,n)
    def st(t,c,k,sp=11.,g=30.,life=.6,d0=(0,0,1.),cone=.6):
        u=(t/life+o)%1;a=u*life;v=d*cone+np.asarray(d0,float);v=v/np.linalg.norm(v,axis=1)[:,None]*(sp*q)[:,None];p=np.asarray(c,float)+v*a[:,None];p[:,2]=np.maximum(p[:,2]-.5*g*a*a,.05);S_.set(p,z*(1-u*.5)*k+1e-5)
    return st
def E_():                                               # without the hole: all over the shoes
    s=Station();sp=splash('sp',160);sp2=splash('sp2',90,5,.13);pud=ball('pud',(0,0,0),1.,GAS(),5);R=Rail([(11.08,11.12,((25,-32,20),(12,-14,24)),((25,-32,20),(12,-14,23)),dict(roll=0.,lens=26)),(11.38,12.34,((21.2,-28.6,1.6),(13.9,-14,7.3)),((19.8,-26.2,1.5),(13.7,-14,7.4)),dict(roll=.07,lens=25)),(12.66,12.7,((19.8,-26.2,1.5),(-6,-14,7.4)),((19.8,-26.2,1.5),(-8,-14,7.4)),dict(roll=0.,lens=25))])
    def fr(t):
        k=max(math.sin(11*t),0);s.pump(t,0,wide=1.,pain=.8,head=(10+5*math.sin(9*t),16),gaze=(.05,-1,-.12));m=s.f+V3(.1,0,-.05);u=np.linspace(0,1,40);Q=[];W_=[]
        for i in range(7):
            e=V3(14.3+.7*math.sin(i*2.3),-16.4+.8*math.cos(i*1.7),.1);w=np.stack([m[0]+(e[0]-m[0])*u**.75+.06*np.sin(9*u-30*t+i),m[1]+(e[1]-m[1])*u+.10*np.sin(7*u-26*t+2*i),m[2]+.55*np.sin(np.minimum(u*5,1)*math.pi)*.6+(e[2]-m[2])*u**1.7],1);Q.append(w);W_.append((.20+.05*np.sin(12*u-34*t+i*1.3))*(1-.25*u))
        tubes('strm',Q,W_,GAS(),10);r=lerp(2.0,5.2,S(11.0,12.6,t));pud.matrix_world=TR(14.4,-15.6,0)@Matrix.Diagonal((r,r*.8,.12,1));sp(t,(14.2,-16.2,.2),1.,12.);sp2(t,m,1.,7.,22.,.5,(1.,0,.5));R(t)
    return fr
def H_():
    s=Station();R=Rail([(21.0,21.2,((30,-14,14),(-4,-12,14)),((30,-14,14),(-2,-12,14)),dict(roll=0.,lens=37)),(21.62,T,*[START[0],START[0],START[2]]),(T,T+1.5,*START)])
    def fr(t):
        a=t-T;s.pump(a,math.sin(40*a)*.25*S(22.3,22.6,t),wide=.35*S(22.3,22.7,t),pain=.1*S(22.3,22.7,t),grin=.6*(1-S(22.2,22.7,t)),head=(48,4*math.sin(1.2*a)),gaze=(.3,-1,-.05));R(t)
    return fr
# ---------- the cutaway ----------
SP=path((-26,19),(-12,14.6),(-3.6,11.2),(-.2,5.8),(0,-5.),n=120,k=3);TIP=-5.;HZ=-3.3
class Cut:
    def __init__(s,hole=True):
        world(top=(.10,.34,.46),low=(.015,.07,.13),k=.65);m=mat('sect',rough=.35,coat=.4,attr=True);st=STL();s.sp=pipe('spo',SP,1.30,1.08,st,(.62,.65,.70),(.30,.33,.38),(.93,.94,.96));N=normals(SP)
        i=int(np.argmin(np.abs(SP[:,2]-HZ)+(SP[:,2]>5)*99));V=SP[:i+1]+N[:i+1]*.70;V=np.r_[V,[V[-1]+(-.06,0,-.22)],[V[-1]+(-.35,0,-.32)],[V[-1]+(-.85,0,-.32)]];s.V=V;s.H=V[-1];s.v=pipe('ven',path(*V,n=150,k=.25),.30,.19,st,(.10,.55,.70),(.02,.10,.14),(.45,.92,1.),y=-.12,ns=14)
        s.hx=[bx('hx',(-1.34,-1.04),(-.16,.0),(HZ-.55,HZ-.09),mat('blk',(.003,.003,.004),.9),0)]
        if not hole:show(False,s.v,*s.hx)
        pipe('fil',[(0,0,z) for z in np.linspace(6,-40,60)],4.1,3.7,m,(.10,.11,.13),(.055,.06,.075),(.30,.32,.36));P=mat('paint',(.02,.16,.50),.22,coat=1.);[bx('pn%d'%q,(q*4.15 if q>0 else -40,40 if q>0 else -4.15),(0,14),(5.4,6.),P,.12) for q in(-1,1)];lathe('fbk',[(3.7,6.0),(4.5,6.0),(4.5,6.5),(3.7,6.5)],mat('nbl',(.03,.03,.035),.45,coat=.4),64)
        pipe('mth',[(0,0,6.6),(0,0,6.0)],4.6,3.7,m,(.05,.05,.055),(.03,.03,.03),(.12,.12,.13));s.Q=path(*SP[:-1],SP[-1],n=120,k=.2)
        r=np.random.default_rng(4);s.n=150;s.o=r.uniform(0,1,s.n);s.w=r.uniform(-.75,.45,s.n);s.sk=Swarm('sk',s.n,mat('gasl',(1.,.72,.20),.2,coat=1.,emit=(1.,.62,.12),es=.5),sub=2)
        s.na=90;s.ao=r.uniform(0,1,s.na);a=r.uniform(.6*math.pi,1.5*math.pi,s.na);d=r.uniform(3.,8.,s.na);s.a0=np.stack([np.maximum(-1.4-1.9*np.abs(np.cos(a)),-3.4),r.uniform(-.7,.4,s.na),HZ+d*np.sin(a)*.8+1.2],1);s.az=r.uniform(.6,1.15,s.na);s.air=Swarm('air',s.na,mat('airm',(.75,.95,1.),.25,coat=1.,emit=(.55,.90,1.),es=.9),sub=2)
        s.nf=140;s.fr=r.uniform(-1,1,s.nf);s.fp=r.uniform(0,TAU,s.nf);s.fz=r.uniform(.10,.36,s.nf);s.fm=Swarm('foam',s.nf,mat('gasl',(1.,.72,.20),.2),sub=2);light((-16,-30,20),(0,0,-2),7000,10);light((18,-24,-4),(0,0,-2),2600,10,(1,.8,.6));light((0,-14,-26),(0,0,-10),1500,8,(.6,.85,1.));s.u0=(np.abs(SP[:,2]-6).argmin())/119
    def set(s,t,lev,flow=1.,air=1.):
        ph=np.linspace(-1,1,40);z=lev+.16*np.sin(5*ph-9*t)*flow+.10*np.sin(11*ph+13*t)*flow
        x=3.68*np.sin(ph*math.pi/2);n=40;y=np.linspace(0,1,8);X_,Y_=np.meshgrid(x,y,indexing='ij');Yb=.42+Y_*(np.sqrt(np.maximum(3.68**2-X_**2,0))-.42).clip(0);top=np.stack([X_,Yb,z[:,None]+0*Y_],-1);bot=top.copy();bot[...,2]=-41;v=np.concatenate([top.reshape(-1,3),bot[:,:1].reshape(-1,3),top[:,:1].reshape(-1,3)]);f=gridfaces(n,8).tolist();o=n*8;f+=[[o+i,o+i+1,o+n+i+1,o+n+i] for i in range(n-1)];mesh('lev',v,f,GAS())
        k=max(flow,0.);show(k>.02,s.sk.o)
        if k>.02:
            core('flw',s.Q,.98*math.sqrt(k),GAS(),.14);L=max(-5-lev,.01);zz=np.linspace(-4.95,min(lev-.2,-5.),14);core('fal',[(0,0,q) for q in zz],np.linspace(.98,.80,14)*math.sqrt(k)*(1+.05*np.sin(np.arange(14)*1.3-22*t)),GAS(),.12);show(lev<-5.,bpy.data.objects['fal'])
            u=(s.o+t*.95)%1;p,d=along(np.r_[s.Q,[(0,0,q) for q in np.linspace(-5.2,min(lev,-5.3),20)]],u);N=np.stack([d[:,2],0*d[:,0],-d[:,0]],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;s.sk.set(p+N*(s.w*.9)[:,None]+V3(0,.06,0),np.c_[np.full(s.n,.75),np.full(s.n,.05),np.full(s.n,.07)]*k,rotto(d))
        elif bpy.data.objects.get('flw'):show(False,bpy.data.objects['flw'],bpy.data.objects['fal'])
        show(air>.02,s.air.o)
        if air>.02:
            u=(s.ao+t*.62)%1;q=u<.42;w=np.clip(u/.42,0,1)[:,None]**1.6;b=np.array(s.H)+V3(0,-.12,0);p=s.a0*(1-w)+b*w+np.sin(w*math.pi)*V3(0,0,.4);z_=s.az*lerp(.26,.15,w[:,0]);r,_=along(s.V[::-1],np.clip((u-.42)/.58,0,1)*.62);p[~q]=(r+V3(0,-.16,0))[~q];z_[~q]=.155;z_*=S(0,.08,1)*np.clip(u/.06,0,1);up=p[:,2]<lev+.2;z_[up&q]=0;s.air.set(p,z_*air+1e-5)
        a=.5+.5*np.sin(3.1*t+s.fp);s.fm.set(np.stack([3.4*s.fr*(.75+.25*a),np.full(s.nf,.40),lev+.10-.9*a*np.abs(np.cos(s.fp))*flow],1),s.fz*max(flow,.25)*(.6+.4*a))
def C_():
    c=Cut();R=Rail([(5.06,5.12,((-4,-22,30),(0,0,20)),((-4,-22,29),(0,0,17)),dict(roll=0.,lens=40)),(5.40,6.26,((-7,-25,8),(-1.4,0,1.)),((-5.,-21,5.5),(-1.2,0,-.6)),dict(roll=-.06,lens=40)),(6.62,8.02,((-5.6,-11.6,-.5),(-1.7,0,-1.9)),((-4.2,-9.8,.8),(-1.55,0,-1.2)),dict(roll=.08,lens=42)),(8.32,8.36,((-4.2,-9.8,.8),(-10,0,4)),((-4.2,-9.8,.8),(-12,0,4)),dict(roll=0.,lens=42))])
    def fr(t): c.set(t,lerp(-13.5,-11.,S(5.1,8.3,t)),1.,S(6.35,6.7,t));R(t)
    return fr
def D_():                                               # imagine it was not there
    c=Cut(False);sp=splash('spd',200,7,.34);R=Rail([(8.28,8.34,((14,-20,-6),(12,0,-5)),((14,-20,-6),(10,0,-5)),dict(roll=0.,lens=40)),(8.66,9.60,((5.2,-14.5,-1),(-.2,0,-3.4)),((4.2,-16.5,.5),(0,0,-2.4)),dict(roll=-.07,lens=40)),(9.96,10.80,((6.8,-25,8),(0,0,1.5)),((5.2,-26,13),(0,0,5.0)),dict(roll=.05,lens=38)),(11.10,11.14,((5.2,-26,13),(4,0,-14)),((5.2,-26,13),(4,0,-16)),dict(roll=0.,lens=38))])
    G=[ball('gh%d'%i,(0,0,0),1.,GAS(),4) for i in range(3)];pl=bx('plug',(-1.4,-1.0),(-.14,.02),(HZ-1.0,HZ+.4),mat('plg',(1.,.10,.06),.3,emit=(1.,.05,.03),es=.8),.08)
    def fr(t):
        lev=float(keys(t,(8.3,-11.),(9.0,-9.),(10.70,6.6)));o=S(10.45,10.8,t);c.set(t,lev,1.,0.);pl.scale=(1,1,max(1-S(9.1,9.3,t),1e-3) if False else 1)
        for i,(b,x) in enumerate(zip(G,(-3.6,0,3.6))):b.matrix_world=TR(x*(1+.5*o),3.,6.2)@Matrix.Diagonal((3.2*max(o,.01),3.4*max(o,.01),1.5*o*(1+.15*math.sin(20*t+i))+.01,1))
        sp(t,(3.2*math.sin(31*t),1.,6.8),o,26.,60.,.7,(.0,-.25,1.),.75);R(t)
    return fr
def F_():                                               # with the hole: the gas climbs and covers it
    c=Cut();R=Rail([(12.62,12.68,((22,-20,2),(20,0,2)),((22,-20,2),(18,0,2)),dict(roll=0.,lens=40)),(13.02,14.66,((-7.5,-23,7),(-.8,0,-1.6)),((-6.,-19.5,4.5),(-1.,0,-2.4)),dict(roll=-.06,lens=40)),(15.06,16.92,((-3.8,-14.,-3.8),(-1.1,0,-4.6)),((-4.6,-11.4,-1.2),(-1.4,0,-3.3)),dict(roll=.07,lens=40)),(17.18,17.68,((-3.6,-7.2,-1.8),(-1.75,0,-3.1)),((-3.3,-6.6,-1.4),(-1.7,0,-2.9)),dict(roll=-.06,lens=40)),(17.96,18.0,((-3.3,-6.6,-1.4),(-6,0,8)),((-3.3,-6.6,-1.4),(-7,0,10)),dict(roll=0.,lens=40))])
    def fr(t): c.set(t,float(keys(t,(12.6,-13.),(15.0,-10.),(16.35,-2.6),(17.9,-2.2))),1.,1-S(16.05,16.3,t));R(t)
    return fr
# ---------- the shut-off ----------
def G_():
    world(top=(.10,.34,.46),low=(.015,.07,.13),k=.65);rd=mat('nrd',RED,.30,coat=.8);rl=mat('nrl',(.95,.16,.12),.35,coat=.6);st=mat('trg',(.75,.76,.78),.25,metal=.8);bl=mat('rub',(.03,.03,.035),.5,coat=.5);cy=mat('cyv',(.45,.92,1.),.3,coat=.6);sect=mat('sect',rough=.35,coat=.4,attr=True)
    bx('bk',(-15,13),(4.2,5.2),(-9,12.5),mat('bkd',(.10,.13,.20),.5,coat=.3),1.2);[bx('ed%d'%i,a,(-.3,5),b,rl,.3) for i,(a,b) in enumerate((((-15,13),(11.6,12.8)),((-15.2,-14),(-3,12.6)),((12,13.2),(2,12.6)),((12,13.2),(-6,-1.6))))]
    [bx('ch%d'%i,a,(0,4.4),b,mat('chm',(.58,.61,.66),.3,metal=.5,coat=.4),.15) for i,(a,b) in enumerate((((-8.6,6.6),(9.6,10.4)),((-8.6,-7.8),(1.6,10)),((5.8,6.6),(1.6,7.0)),((5.8,6.6),(8.2,10)),((-8.6,-1.9),(1.2,2.0)),((-.1,6.6),(1.2,2.0))))]
    pipe('vin',path((24,4.),(14,6.2),(9.5,7.6),(5.8,7.6),n=60),.62,.42,STL(),(.10,.55,.70),(.02,.10,.14),(.45,.92,1.),y=0.);pin=lathe('pin',[(0,-7.2),(.35,-7.2),(.62,-6.6),(.62,0),(0,0)],st,40);tri=group('lev',[bx('l1',(-19,8.4),(.2,2.4),(-.75,.55),mat('levm',(1.,.62,.06),.3,coat=.8),.3),ball('l2',(7.4,1.3,0),1.3,st,4),bx('l3',(-3.0,1.0),(.1,2.5),(-.8,.8),mat('levm',(1.,.62,.06),.3,coat=.8),.2),bx('l4',(-1.75,-.25),(.0,2.6),(-.2,.86),mat('blk',(.003,.003,.004),.9),0)])
    r=np.random.default_rng(2);n=60;ao=r.uniform(0,1,n);a0=np.stack([r.uniform(-7,5,n),r.uniform(.2,2.5,n),r.uniform(5.2,9.2,n)],1);air=Swarm('airg',n,mat('airm',(.75,.95,1.),.25,coat=1.,emit=(.55,.90,1.),es=.9),sub=2);light((-14,-30,24),(0,0,2),8200,10);light((20,-22,0),(0,0,0),3000,10,(1,.8,.6));V=path((5.8,7.6),(9.5,7.6),(14,6.2),(24,4.),n=40)
    R=Rail([(17.9,17.98,((16,-24,-6),(18,0,-2)),((16,-24,-6),(16,0,-1)),dict(roll=0.,lens=40)),(18.34,19.56,((8,-27,9),(-.6,0,5.2)),((4,-22,7.5),(-1.,0,4.6)),dict(roll=-.06,lens=38)),(19.90,20.94,((3.5,-29,-5),(-3.0,0,-1.4)),((1,-26,-3),(-3.6,0,-2.6)),dict(roll=.07,lens=37)),(21.24,21.28,((1,-26,-3),(20,0,-2)),((1,-26,-3),(22,0,-2)),dict(roll=0.,lens=37))],lambda t:(0,.0,.35*bump(t,(20.90,1.)),.012*bump(t,(20.90,1.))))
    def fr(t):
        k=S(18.55,19.35,t)+.05*math.sin(26*t)*S(18.3,18.5,t)*(1-S(19.4,19.8,t));k=max(k,0.);x=np.linspace(-7.8,5.8,70);c=-1.;w=np.sin((x+7.8)/13.6*math.pi)**1.3;z=3.3-.9*w+3.9*w*k;P=np.stack([x,0*x,z],1);y=np.linspace(0,4.2,6);V_=np.concatenate([np.stack([np.repeat(x,6),np.tile(y,70),np.repeat(z+s_,6)],1) for s_ in(.28,-.28)]);G0=gridfaces(70,6);f=G0.tolist()+(G0[:,::-1]+420).tolist()+[[i*6,(i+1)*6,(i+1)*6+420,i*6+420][::-1] for i in range(69)];sharp(mesh('disc',V_,f,mat('rubr',(.95,.10,.05),.35,coat=.8)),40)
        zc=2.4+3.9*k;pin.location=(-1.,1.3,zc-.1);a=np.linspace(0,TAU*5,160);tubes('spg',[np.stack([-1.+1.5*np.cos(a),1.8+1.2*np.sin(a),lerp(zc+.4,9.5,a/a[-1])],1)],[np.full(160,.17)],st,8)
        u=S(19.98,20.55,t);q=.42*u*u+.03*bump(t,(20.55,1.),f=40,d=9);tri.matrix_world=TR(7.4,0,-5.0)@RY(-q)@TR(-7.4,0,0) if False else TR(7.4,0,-4.6)@RY(-q)@TR(-7.4,0,0)
        w=((ao+t*.8)%1);on=S(18.1,18.4,t)*(1-S(19.5,19.9,t));b=np.clip(w/.55,0,1)[:,None]**1.5;p=a0*(1-b)+V3(5.8,-.1,7.6)*b;h=w>.55;p[h]=(along(V,(w-.55)/.45)[0]+V3(0,-.1,0))[h];air.set(p,(.24-.04*h)*on*np.clip(w/.08,0,1)+1e-5);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_),CUT)
