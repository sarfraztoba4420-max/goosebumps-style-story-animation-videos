"""Midline cut through the head and neck (1 unit = 1 cm, face to the left), a view down onto the vocal cords, and a man with a burger.
Heights: hard palate z=0.8, hyoid -6, thyroid cartilage -6.9 to -8.7, vocal cords -8.2, cricoid -9.6, trachea below it in front, food pipe behind it, spine behind that."""
from people import *
from props import *
from scipy.spatial import cKDTree
from scipy.interpolate import splprep,splev,PchipInterpolator
from skimage.measure import points_in_poly
X=(1,0,0);Z=(0,0,1);Y=(0,1,0)
def closed(P,n=260,s=0.):
    P=np.asarray(P,float);tck,_=splprep(np.r_[P,P[:1]].T,s=s,per=1,k=3);return np.stack(splev(np.linspace(0,1,n,endpoint=False),tck),1)
def sdf(P,A,B,m=1.2,smooth=True):
    """signed distance (negative inside) of the points (A,B) to a closed outline; 9 where it is far away"""
    q=closed(P) if smooth else np.asarray(P,float)
    if not smooth:q=np.concatenate([np.linspace(a,b,40,endpoint=False) for a,b in zip(q,np.roll(q,-1,0))])
    lo,hi=q.min(0)-m,q.max(0)+m;k=(A>lo[0])&(A<hi[0])&(B>lo[1])&(B<hi[1]);d=np.full(A.shape,9.)
    if k.any():
        p=np.stack([A[k],B[k]],1);e=cKDTree(q).query(p,workers=1)[0];d[k]=np.where(points_in_poly(p,q),-e,e)
    return d
def seg(A,B,a,b): a,b=np.array(a,float),np.array(b,float);u=np.clip(((A-a[0])*(b-a)[0]+(B-a[1])*(b-a)[1])/((b-a)@(b-a)),0,1);return np.hypot(A-a[0]-u*(b-a)[0],B-a[1]-u*(b-a)[1])
def rbx(A,B,c,h,r=.2,an=0.):
    x,y=A-c[0],B-c[1];x,y=x*math.cos(an)+y*math.sin(an),-x*math.sin(an)+y*math.cos(an);q=np.abs(x)-h[0]+r;w=np.abs(y)-h[1]+r;return np.hypot(np.maximum(q,0),np.maximum(w,0))+np.minimum(np.maximum(q,w),0)-r
FZ=[(12,-4.6),(9,-5.7),(6.6,-6.3),(5.4,-6.0),(3.6,-6.9),(2.1,-7.9),(1.6,-7.8),(1.05,-6.6),(.2,-6.5),(-.6,-6.95),(-1.2,-6.75),(-1.5,-6.25),(-1.8,-6.55),(-2.3,-6.7),(-3.0,-6.1),(-4.2,-6.5),(-5.2,-6.2),(-5.8,-5.4),(-6.3,-3.6),(-6.8,-1.7),(-7.2,-.75),(-7.7,-.62),(-9,-.35),(-12,-.15),(-18,-.1),(-26,-.9)]
fz=np.array(FZ)[::-1];face=PchipInterpolator(fz[:,0],fz[:,1])
PH=[(-5.0,-1.55),(-4.3,-1.2),(-3.9,-.5),(-2.8,.15),(-1.2,.35),(.6,.2),(1.4,.7),(1.9,1.4),(2.2,2.6),(3.0,3.2),(3.7,2.6),(4.0,1.0),(4.05,-1.5),(4.0,-4),(3.95,-6.5),(3.85,-8.3),(3.62,-9.4),(3.3,-9.3),(3.1,-8),(2.9,-6.9),(2.2,-6.8),(1.6,-6.2),(1.4,-5.2),(.5,-3.5),(-2,-3.),(-4,-2.9),(-4.6,-2.4)]
NC=[(-6.5,1.35),(-6.2,2.4),(-4.9,4.1),(-2.5,4.9),(.5,4.8),(2.2,4.1),(3.0,3.0),(2.2,1.7),(1.5,1.15),(-1,1.05),(-4.2,1.05),(-5.7,1.1)]
S0=np.array([(.7,.95),(1.6,.75),(2.4,.0),(2.9,-1.2),(2.75,-2.0),(2.45,-1.9),(2.2,-1.0),(1.5,-.1),(.6,.25)]);S1=np.array([(.7,1.0),(1.6,1.35),(2.7,1.65),(3.9,1.45),(4.02,.7),(3.4,.2),(2.6,.4),(1.6,.4),(.6,.25)])
T0=np.array([(-4.3,-1.9),(-3.6,-1.0),(-2.4,-.45),(-1.0,-.25),(.4,-.5),(1.5,-1.2),(2.2,-2.4),(2.45,-3.8),(2.15,-4.9),(1.5,-5.75),(.6,-5.7),(-.8,-5.5),(-2.6,-5.0),(-4.1,-4.3),(-4.2,-3.2),(-4.2,-2.5)])
T1=np.array([(-4.25,-1.15),(-3.6,-.4),(-2.5,.08),(-1.1,.22),(.3,.02),(1.4,-1.0),(2.1,-2.5),(2.4,-3.9),(2.15,-4.9),(1.5,-5.75),(.6,-5.7),(-.8,-5.5),(-2.6,-5.0),(-4.1,-4.3),(-4.2,-3.2),(-4.3,-2.2)])
T2=np.array([(-4.25,-1.15),(-3.6,-.4),(-2.5,.1),(-1.0,.3),(.6,.2),(2.2,-.1),(3.5,-1.5),(3.85,-3.0),(3.2,-4.3),(1.7,-5.6),(.6,-5.7),(-.8,-5.5),(-2.6,-5.0),(-4.1,-4.3),(-4.2,-3.2),(-4.3,-2.2)])
PATH=np.array([(-2.4,-.15),(-.6,-.1),(1.2,-.35),(2.6,-1.5),(3.05,-3.2),(3.2,-5.0),(3.35,-6.8),(3.45,-8.6),(3.42,-10.6),(3.36,-13.5),(3.32,-18.)]);_pu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PATH,axis=0),axis=1))];path=PchipInterpolator(_pu/_pu[-1],PATH)
WRONG=PchipInterpolator([0,.35,.6,1.],np.array([(2.75,-3.4),(2.55,-5.2),(2.1,-6.6),(1.75,-7.45)]))
AIR=np.array([(-7.6,.6),(-6.4,1.7),(-4,2.2),(0,2.2),(2.4,2.1),(3.35,.6),(3.4,-2),(3.1,-4.2),(2.45,-6.0),(1.75,-7.3),(1.55,-8.6),(1.5,-11),(1.5,-15),(1.5,-20)]);_au=np.r_[0,np.cumsum(np.linalg.norm(np.diff(AIR,axis=0),axis=1))];air=PchipInterpolator(_au/_au[-1],AIR)
MUC=V3(.66,.11,.11);BONE=V3(.90,.76,.52);CART=V3(.52,.72,.80);AIRC=V3(.20,.012,.022)
class Section:
    """w: part shown in full detail (x0,x1,z0,z1)"""
    def __init__(s,w=(-8.2,8.,-14,6),n=(430,760)):
        world(top=(.10,.50,.62),low=(.03,.28,.40),k=.85);light((-22,-34,22),(0,0,-3),11500,9);light((26,-28,-6),(0,0,-6),3000,12,(1,.86,.74));light((2,30,20),(0,4,0),9000,12,(.8,.9,1))
        a,b,c,d=w;gx=np.r_[np.linspace(-8.4,a,max(2,int((a+8.4)*6)+2))[:-1],np.linspace(a,b,n[0]),np.linspace(b,11.6,max(2,int((11.6-b)*7)+2))[1:]];gz=np.r_[np.linspace(-25,c,max(2,int((c+25)*7)+2))[:-1],np.linspace(c,d,n[1]),np.linspace(d,11.5,max(2,int((11.5-d)*7)+2))[1:]]
        f=face(gz);x=np.maximum(gx[:,None],f[None,:]);s.A,s.B=x,np.broadcast_to(gz,x.shape).copy();s.f=gridfaces(len(gx),len(gz),True);s.gz=gz;A,B=s.A,s.B;s.sk=(A-f)/np.sqrt(1+np.gradient(f,gz)**2)
        s.n1=fbm(A*.8+40,B*.8+40,4);s.n2=vnoise(A*5+200,B*5+200,3);s.fib=fbm(A*.8+B*.5+60,B*5-A*3+200,6);s.m=mat('cut',rough=.34,coat=.55,bump=.16,bscale=7,bdist=.03,attr=True)
        # things that never move
        C=mix(np.broadcast_to(V3(.42,.035,.035),A.shape+(3,)),[.66,.13,.10],sm(.25,.75,s.fib));H=.10*(s.fib-.47)
        def lay(d,col,h=0.,w=.035):
            nonlocal C,H
            k=sm(w,-w,d);C=C*(1-k[...,None])+np.asarray(col)*k[...,None];H=H*(1-k)+h*k
        s.fat=mix(np.broadcast_to(V3(.98,.70,.24),A.shape+(3,)),[.86,.48,.12],vnoise(A*3+90,B*3+90,8));lay(A*0+9-9*sm(.75,.60,s.sk+.25*(s.n1-.5)),s.fat);lay(sm(.10,.30,s.sk)*2-1,np.broadcast_to(V3(.93,.60,.44),A.shape+(3,)),w=.9)
        br=sdf([(-5.0,14),(-5.2,8),(-4.6,6.6),(-3,5.9),(-.5,5.7),(1.5,6.0),(2.8,6.9),(4.2,5.7),(5.4,3.6),(6.8,2.4),(8.4,1.4),(9.4,2.2),(12.5,3),(14,14)],A,B,3.,False);lay(br-.42,BONE*(.85+.3*s.n1)[...,None]);g=np.abs(fbm(A*.55+30,B*.55+30,9)-.5);lay(br,mix(np.broadcast_to(V3(.90,.52,.47),A.shape+(3,)),[.55,.17,.17],sm(.05,.0,g)),.25*sm(.05,0,g))
        sp=sdf([(1.7,5.7),(3.0,6.6),(4.3,5.2),(5.6,2.3),(5.0,2.1),(4.2,2.9),(3.1,3.55),(2.3,4.4)],A,B);lay(sp,BONE*(.85+.3*s.n2)[...,None]);lay(sdf([(2.3,5.2),(3.1,5.8),(3.8,4.9),(3.0,4.2)],A,B),MUC*.55,.7)
        cd=np.maximum(np.abs(A-(7.9+.004*(B+8)**2*0))-.75,B-2.6);lay(cd,V3(.55,.10,.10),.3);lay(cd+.28,V3(.98,.86,.62)*np.ones_like(C),.12)
        bn=(BONE*(.80+.4*s.n2)[...,None]);dk=V3(.55,.72,.78)
        lay(rbx(A,B,(4.75,.35),(.28,.45),.25),bn);lay(np.minimum(rbx(A,B,(5.75,-.1),(.42,1.35),.4),rbx(A,B,(5.85,-1.9),(.95,.85),.3)),bn);z=-2.95
        for i in range(13):
            h=1.18+.05*i;x=5.9+.02*i+.28*max(i-4,0)*.6;q=.14*math.sin(min(i,5)/5*math.pi);lay(rbx(A,B,(x-q,z),(.98+.03*i,.16),.12),dk*(.85+.3*s.n1)[...,None],.03);z-=.16;lay(rbx(A,B,(x-q,z-h/2),(1.0+.04*i,h/2-.02),.18),bn,.0);lay(rbx(A,B,(9.7+.1*i,z-h/2-.35),(1.0,.30),.22,.45),bn);z-=h+.12
        lay(sdf([(-5.5,-3.0),(-4.45,-2.9),(-4.25,-4.2),(-4.5,-5.1),(-5.1,-5.3),(-5.75,-4.6)],A,B),BONE*.98*np.ones_like(C));lay(sdf([(-5.25,-3.4),(-4.7,-3.4),(-4.55,-4.3),(-4.8,-4.85),(-5.35,-4.5)],A,B),mix(np.broadcast_to(V3(.86,.42,.22),A.shape+(3,)),[.95,.74,.44],s.n2),.05)
        ap=[(-5.35,1.0),(-5.3,-.4),(-4.55,-.5),(-4.15,.12),(-3.0,.62),(-1.2,.72),(.7,.58),(.85,.85),(-1,.98),(-3.5,.98)];s.jaw=sdf(ap,A,B);s.C0,s.H0=C,H;s.bone=BONE*(.88+.24*s.n2)[...,None]
        s.air=np.minimum(sdf(PH,A,B),sdf(NC,A,B));s.oral=sm(1.,-1.,s.air);s.turb=[seg(A,B,(-4.3,1.75),(1.0,1.68))-.33-.05*np.sin(A*2),seg(A,B,(-3.2,2.85),(1.3,2.7))-.31,seg(A,B,(-1.4,3.85),(1.4,3.6))-.2]
        s.teeth=[sdf([(-4.55,.45),(-4.75,.45),(-5.1,-.5),(-5.12,-1.2),(-4.92,-1.75),(-4.68,-1.3),(-4.5,-.5)],A,B),sdf([(-4.72,-1.62),(-4.5,-2.4),(-4.5,-3.0),(-4.68,-4.0),(-4.85,-4.0),(-4.98,-3.0),(-4.95,-2.4)],A,B)]
        # the skin going back, and the food
        z=np.linspace(-25,11.5,500);y=np.linspace(0,1,40);F_,Y_=np.meshgrid(z,y,indexing='ij');mesh('skb',np.stack([face(F_)+5.5*(1-np.sqrt(1-np.clip(Y_*.98,0,1)**2)),.02+7*Y_,F_],-1).reshape(-1,3),gridfaces(500,40),mat('skinb',(.93,.60,.44),.45,coat=.2))
        v,f=ico(5);v=v*(1+.34*(n3(v*2.2+5,1.,3,3)-.47)*2)[:,None];qn=lambda s_,k:fbm(v[:,0]*s_+v[:,1]*s_*.6+40,v[:,2]*s_-v[:,1]*s_*.7+40,k,2);q=qn(3.4,6);r=qn(3.0,12);c=mix(np.broadcast_to(V3(.30,.12,.035),v.shape),[.90,.62,.28],sm(.34,.42,q));c=mix(c,[.12,.50,.04],sm(.61,.64,r));c=mix(c,[.85,.07,.03],sm(.33,.30,r));s.bv=v*V3(1,.95,1);s.food=mesh('food',s.bv.copy(),f,mat('foodm',rough=.4,coat=.5,bump=.5,bscale=3,bdist=.08,attr=True),c)
    def set(s,push=0.,base=0.,soft=0.,lift=0.,flap=0.,cords=0.,food=None,r=.78,red=0.,ues=0.,glowc=0.):
        """push: tongue up against the palate; base: tongue base back; soft: soft palate up; lift: voice box up and forward; flap: epiglottis folded; cords: closed; food: point (x,z) or None; red: tint of the airway"""
        A,B=s.A,s.B;C,H=s.C0.copy(),s.H0.copy();lit=np.zeros(A.shape)
        def lay(d,col,h=0.,w=.035,edge=0.):
            nonlocal C,H
            k=sm(w,-w,d)
            if edge:h=h+edge*np.clip(1+d/.38,0,1)**2
            C=C*(1-k[...,None])+np.asarray(col)*k[...,None];H=H*(1-k)+h*k
        w=1-sm(-10.,-17.,B)*1.;w=np.where(B>-6.2,1,w);dx,dz=-.75*lift,1.7*lift;LA_,LB=A-dx*w,B-dz*w;off=V3(dx,dz)
        lay(s.air-.16,MUC*(.9+.3*s.n1)[...,None],.02);lay(s.jaw,s.bone);cav=mix(np.broadcast_to(AIRC,A.shape+(3,)),MUC*.6,np.clip(.15+.9*(s.n1-.4),0,1));dp=1.5*(1-np.exp(np.minimum(s.air,0)/.32));lay(s.air,cav,dp)
        for d in s.turb:lay(d,V3(.70,.13,.13)*(.85+.35*s.n1)[...,None],.45,edge=.55)
        # voice box and windpipe, which move together
        lt=sdf([(1.0,-6.5),(2.0,-6.55),(2.7,-6.6),(3.05,-6.85),(3.18,-7.6),(3.22,-9.2),(3.05,-10),(2.95,-13),(2.9,-24),(-.1,-24),(0.,-10),(-.15,-7.2),(.1,-6.5)],LA_,LB,1.2,False);lay(lt,mix(np.broadcast_to(V3(.50,.06,.06),A.shape+(3,)),[.74,.20,.17],s.fib),.02,edge=.35)
        # food pipe: muscle walls and a slit
        ex=3.62-.022*np.clip(-9.4-B,0,14);tp_=sm(-8.7,-10.4,B);es=np.maximum(np.abs(A-ex)-.42*(.35+.65*tp_),B+8.9+.3*np.abs(A-ex));lay(es,mix(np.broadcast_to(V3(.60,.14,.10),A.shape+(3,)),[.88,.40,.30],vnoise(A*9+90,B*1.2+90,4)),.0,.05,edge=.12);sl=np.maximum(np.abs(A-ex)-.055-.05*np.sin(B*2.2)*.5-.22*(1-tp_)-.24*ues*sm(-14,-10.5,B),B+8.75);lay(sl,AIRC*(.75+.25*sm(-10.4,-9.2,B))[...,None],.5+.85*sm(-10.6,-9.0,B),.06)
        la=sdf([(1.2,-6.5),(2.0,-6.45),(2.72,-6.7),(2.55,-7.5),(2.28,-8.1),(2.32,-8.6),(2.22,-9.6),(2.25,-12),(2.28,-24),(.78,-24),(.8,-12),(.76,-9.6),(.86,-8.7),(.76,-8.1),(1.0,-7.3)],LA_,LB,1.2,False)
        lay(la-.13,MUC*(.95+.3*s.n1)[...,None],.02)
        P=lambda p:sdf(p,LA_,LB)
        for p in([(.1,-6.95),(.45,-6.85),(.56,-8.2),(.36,-8.7),(.08,-8.5),(-.14,-7.6)],[(.22,-9.0),(.58,-8.95),(.64,-9.5),(.28,-9.62)],[(2.55,-7.95),(2.85,-7.95),(2.98,-9.5),(2.5,-9.65)],[(2.62,-7.0),(2.84,-6.95),(2.92,-7.7),(2.5,-7.8)]):lay(P(p),CART*(.9+.25*s.n1)[...,None],-.02,edge=.10)
        rg=np.abs(((LB+9.95)/.62)%1-.5)-.33;tr=LB<-9.9;lay(np.where(tr,np.maximum(np.abs(LA_-.52)-.16,rg*.62),9.),CART*(.9+.25*s.n1)[...,None],-.02,edge=.10)
        gl=np.exp(-((LB+8.18)/.17)**2);vb=np.exp(-((LB+7.4)/.20)**2);rib=np.where(tr,sm(.05,-.05,rg),0)*np.exp(-np.maximum(-la-1.2,0));cc=mix(np.broadcast_to(V3(.36,.03,.04),A.shape+(3,)),[.78,.24,.21],.5*s.n1+.45*rib);cc=mix(cc,[.97,.90,.80],sm(.35,.8,gl));cc=mix(cc,[.90,.36,.32],sm(.4,.9,vb)*.8);cc=mix(cc,[1.,.02,.02],np.full(A.shape,float(red)*.75));dh=1.15*(1-np.exp(np.minimum(la,0)/.28))-.16*rib-lerp(.42,1.10,cords)*gl-lerp(.35,.80,cords)*vb;lay(la,cc,np.maximum(dh,.02));lit=np.maximum(lit,red*sm(.05,-.2,la))
        # tongue, hyoid, soft palate, teeth
        tg=(T0*(1-push)+T1*push);tg=tg*(1-base)+T2*base;wt=np.array([0,0,0,0,0,0,0,.25,.6,1,1,.7,.3,0,0,0]);tg=tg+wt[:,None]*off*np.array([1,.9]);d=sdf(tg,A,B);an=np.arctan2(B+4.0,A+4.1);rr=np.hypot(B+4.,A+4.1);st=fbm(an*16+80,rr*.8+30,5);tc=mix(np.broadcast_to(V3(.52,.055,.06),A.shape+(3,)),[.86,.25,.21],sm(.3,.7,st));tc=mix(tc,[.93,.36,.34],sm(-.26,-.12,d)*sm(-5.4,-4.6,B));lay(d,tc,.10*(st-.5),w=.055,edge=.42)
        hy=rbx(A,B,(.42+off[0],-6.05+off[1]),(.24,.46),.2,-.25);lay(hy,BONE*np.ones_like(C),-.03,edge=.12)
        d=sdf(S0*(1-soft)+S1*soft,A,B);lay(d,mix(np.broadcast_to(V3(.78,.20,.18),A.shape+(3,)),[.95,.42,.36],s.n1),0.,edge=.38)
        for d in s.teeth:lay(d,V3(.97,.93,.82)*np.ones_like(C),-.02,edge=.10)
        # epiglottis: a leaf hinged on the thyroid cartilage
        u=np.linspace(0,1,26);a0=math.radians(lerp(77,30,flap));a1=math.radians(lerp(50,-48,flap));an=a0+(a1-a0)*u;c=np.cumsum(np.stack([np.cos(an),np.sin(an)],1)*2.55/26,0)+V3(.95,-6.95)+off;k=(A>c[:,0].min()-1)&(A<c[:,0].max()+1)&(B>c[:,1].min()-1)&(B<c[:,1].max()+1);d=np.full(A.shape,9.);e,i=cKDTree(c).query(np.stack([A[k],B[k]],1));q=u[i];d[k]=e-(.15+.13*np.sin(np.clip(q*1.05,0,1)*math.pi)**.7);s.tip=c[-1];s.epi=c
        lay(d,V3(.93,.36,.32)*(.92+.2*s.n1)[...,None],-.03,edge=.30);lay(d+.13,V3(.96,.88,.60)*np.ones_like(C),-.04)
        # room for the food
        show(food is not None,s.food)
        if food is not None:
            fx,fz_=food;sy=1.+.35*sm(-8.5,-10.5,fz_);d=np.hypot(A-fx,(B-fz_)/sy)-r*1.06;lay(d,AIRC*.8,np.maximum(.75*(1-np.exp(np.minimum(d,0)/.2)),0)+.5);s.food.location=(fx,.55,fz_);s.food.scale=(r,r*.9,r*sy);s.food.rotation_euler=(0,-.55*fx+.4*fz_,0)
        wv=.35*lift*np.exp(-((B+6.2)/.8)**2)*np.exp(-s.sk/.6)-.20*np.exp(-((B-dz+7.75)/.55)**2)*np.exp(-s.sk/.7);mesh('cutf',np.stack([A+wv,H,B],-1).reshape(-1,3),s.f,s.m,C.reshape(-1,3));return s
def pathpt(u): return tuple(path(np.clip(u,0,1)))
class Breath:
    """air shown as small glowing beads that stream through the nose to the windpipe"""
    def __init__(s,n=170,seed=2): r=np.random.default_rng(seed);s.p=r.uniform(0,1,n);s.o=r.normal(0,1,(n,2))*[.24,.24];s.y=r.uniform(.25,.8,n);s.z=r.uniform(.05,.12,n);s.s=Swarm('air',n,mat('airm',(.45,.85,1.),.1,emit=(.30,.75,1.),es=2.2),sub=2)
    def set(s,ph,on=1.,lift=0.): u=(s.p+ph)%1.;c=air(u);w=sm(-5,-6.5,c[:,1])*(1-sm(-10,-17,c[:,1]));s.s.set(np.stack([c[:,0]+s.o[:,0]-.75*lift*w,s.y,c[:,1]+s.o[:,1]+1.7*lift*w],1),s.z*on*np.clip(u*20,0,1)*np.clip((1-u)*20,0,1)+1e-5)
class Glottis:
    """looking down on the vocal cords: front of the neck at the top (+y). 1 unit = 1 cm, heights go down to the windpipe"""
    def __init__(s):
        world(top=(.55,.12,.12),low=(.30,.04,.05),k=.75);light((-5,6,16),(0,0,-1),1100,2.4);light((6,-8,14),(0,0,-1),700,3.,(1,.86,.76));q=ball('lamp',(0,0,0),.01,mat('lm',(0,0,0)),1);light((0,.2,8),(0,0,-6),160,.8)
        a=np.linspace(-1,1,520);gx=3.6*(.62*a+.38*a**3);gy=np.linspace(-3.4,3.6,620);s.A,s.B=np.meshgrid(gx,gy,indexing='ij');s.f=gridfaces(520,620);s.m=mat('glm',rough=.22,coat=.9,bump=.12,bscale=6,bdist=.03,attr=True);s.n=fbm(s.A*1.3+40,s.B*1.3+40,4);v=np.abs(fbm(s.A*1.5+70,s.B*1.5+70,11,5)-.5);s.v=sm(.018,.004,v)
        th=np.linspace(0,TAU,120,endpoint=False);z=np.linspace(-1.0,-13,260);T,Z_=np.meshgrid(th,z,indexing='ij');k=np.abs((Z_/.75)%1-.5);rg=sm(.40,.30,k)*sm(-.92,-.78,np.sin(T)*1.);C=mix(np.broadcast_to(V3(.72,.18,.16),T.shape+(3,)),[.98,.78,.70],rg)*np.clip(1+(Z_+1)/13,.06,1)[...,None];R=1.12-.07*rg;mesh('trt',np.stack([R*np.cos(T),R*np.sin(T)-.05,Z_],-1).reshape(-1,3),gridfaces(120,260,wrap=True),mat('trm',rough=.3,coat=.7,attr=True),C.reshape(-1,3))
    def set(s,k,t=0.,squeeze=0.):
        """k: 0 open, 1 closed"""
        A,B=s.A,s.B;x=np.abs(A);yf,yb=1.05,-1.05;u=np.clip((yf-B)/(yf-yb),0,1);g=lerp(.70,.0,k)*u**.9*(1+.0*t)-.02*k;out=np.maximum(B-yf,yb-B)
        w=.40+.10*np.sin(u*math.pi);vf=(x>g)*sm(g+w+.10,g+w-.06,x)*sm(.10,-.05,out);hole=sm(.03,-.03,x-g)*sm(.05,-.05,out)
        back=(1-k)*sm(.06,-.06,np.hypot(x/max(lerp(.60,.03,k),.02),(B-yb)/.42)-1.)*sm(yb+.06,yb-.02,B)
        rad=np.hypot(A/1.02,(B+.05)/1.28);H=-1.0+2.4*sm(.95,2.05,rad)-.15*np.clip(rad-2.1,0,3)*4;vb=np.exp(-((x-g-w-.34+.16*k)/.20)**2)*sm(.35,-.1,out);H=H+.42*vb-.20*np.exp(-((x-g-w-.06)/.07)**2)*sm(.1,-.1,out)
        for q in(-1,1):H=H+(.85*np.exp(-(((A-q*lerp(.92,.40,k))/.36)**2+((B+1.62)/.40)**2)))
        ep=np.exp(-((B-2.30-.32*A*A*-.5)/.24)**2)*sm(2.1,1.2,x);H=H+1.25*ep;C=mix(np.broadcast_to(V3(.80,.24,.21),A.shape+(3,)),[.95,.48,.42],s.n);C=mix(C,[.96,.60,.52],np.clip(ep,0,1)*.8);C=mix(C,[.62,.05,.06],s.v*.6);C=mix(C,[.90,.36,.33],vb*.6);H=H*(1-vf)+(-1.0+.10*np.sin(np.clip((x-g)/w,0,1)*math.pi))*vf;C=mix(C,[.98,.94,.88],np.clip(vf*1.1,0,1)*(1-.12*s.v));hd=np.clip(hole+back,0,1);H=H-9*hd*(hd>.5);C=mix(C,[.45,.05,.06],hd);keep=(hd<.5);C=C*np.clip(1+.28*(H+.3),.55,1.08)[...,None]
        fa=np.asarray(s.f);kv=keep.reshape(-1);key='glo';P=np.stack([A,B,np.maximum(H,-1.6)],-1).reshape(-1,3);P[~kv]=[0,0,-40];mesh(key,P,s.f,s.m,C.reshape(-1,3));return s
def burger(name='bg',k=1.):
    """a burger with one bite taken; unit: 10 cm like the people"""
    G=[];bun=mat('bun',(.80,.38,.08),.35,coat=.5,bump=.1,bscale=8,bdist=.02);cr=mat('crumb',(.95,.80,.50),.8)
    G.append(lathe(name+'b',[(0,0),(.50,0),(.58,.08),(.56,.17),(0,.17)],bun,60));G.append(lathe(name+'p',[(0,.17),(.60,.17),(.63,.25),(.60,.33),(0,.33)],mat('patty',(.16,.055,.02),.7,bump=.5,bscale=12,bdist=.03),60));a=np.linspace(-.52,.52,2)
    c=rbox(name+'c',(1.04,1.04,.035),.015,mat('chz',(1.,.60,.04),.3,coat=.4));c.location=(0,0,.35);c.rotation_euler=(0,0,.5);G.append(c);G.append(lathe(name+'t',[(0,.37),(.52,.37),(.54,.41),(.52,.45),(0,.45)],mat('tom',(.82,.05,.02),.2,coat=.8),50));th=np.linspace(0,TAU,240,endpoint=False);rr=np.linspace(0,1,14);T,R=np.meshgrid(th,rr,indexing='ij');L=mesh(name+'l',np.stack([.68*R*np.cos(T),.68*R*np.sin(T),.47+.05*R**3*np.sin(13*T)],-1).reshape(-1,3),gridfaces(240,14,wrap=True),mat('let',(.20,.62,.05),.4,coat=.4));G.append(L)
    G.append(lathe(name+'u',[(0,.50),(.56,.50),(.61,.58)]+[(.61*math.cos(q),.58+.36*math.sin(q)) for q in np.linspace(.05,math.pi/2-.02,16)]+[(0,.94)],bun,60));r=np.random.default_rng(1);n=60;q=r.uniform(.25,1.45,n);b=r.uniform(0,TAU,n);sd=Swarm(name+'s',n,mat('ses',(.98,.90,.66),.5),sub=2);sd.set(np.stack([.61*np.cos(q)*np.cos(b),.61*np.cos(q)*np.sin(b),.585+.362*np.sin(q)],1),np.full(n,.028));G.append(sd.o);g=group(name+'g',G);g.scale=(k,)*3;return g
class Diner:
    """table by a window"""
    def __init__(s,man=True):
        world(top=(.95,.80,.62),low=(.55,.30,.20),k=.7);light((-16,-24,30),(0,0,15),9000,7);light((22,-16,20),(0,0,14),4200,9,(1,.80,.60));light((0,20,30),(0,0,16),5000,8,(.7,.86,1.))
        A,B=np.meshgrid(np.linspace(-60,60,240),np.linspace(-2,60,130),indexing='ij');mesh('wal',np.stack([A,0*A+34,B],-1).reshape(-1,3),gridfaces(240,130),mat('walm',rough=.7,attr=True),mix(np.broadcast_to(V3(.86,.20,.10),A.shape+(3,)),[.98,.88,.70],sm(.02,-.02,np.abs(((A/9)%1)-.5)-.25)).reshape(-1,3))
        for i,x in enumerate((-22,4,30)):bx_('wf%d'%i,(x-9,x+9),(32.6,33.6),(13,33),mat('wfm',(.95,.93,.88),.4),.3);bx_('wg%d'%i,(x-8,x+8),(32.3,32.7),(14,32),mat('wgm',(.35,.72,.98),.1,emit=(.35,.72,1.),es=.7),.1)
        for i,x in enumerate((-9,9)):tubes('cord%d'%i,[np.array([(x,16,60),(x,16,27)],float)],[np.full(2,.12)],mat('crd',(.02,.02,.02),.5),8);o=lathe('shd%d'%i,[(.4,2.4),(2.8,.0),(2.7,-.05),(.3,2.3)],mat('shdm',(.10,.42,.40),.3,coat=.8),50);o.location=(x,16,25);ball('blb%d'%i,(x,16,25.4),.9,mat('blbm',(1,.9,.6),.3,emit=(1.,.82,.45),es=6.),3)
        s.p=Person('mn',sex='male',shirt=(.05,.30,.62),haircol=(.10,.045,.018),eye=(.10,.24,.42),tone=(.90,.56,.42),fineeye=True)
def bx_(n,x,y,z,m,b=.05):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,0));return o
