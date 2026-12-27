"""One blocked pore, cut open, and the person who owns it. Pore scene: 1 unit = about 0.3 mm, the cut face is at y=0 and looks towards -y, the skin surface is at z=0. Room: 1 unit = 10 cm."""
from people import *
from props import *
from flesh import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);CREAM=V3(.93,.86,.62);OILC=V3(.95,.62,.12);W0=9.;BACK=dict(top=(.10,.50,.62),low=(.03,.28,.40))
def base(z): return (.38+.20*np.exp(-((z+8.7)/.6)**2))*sm(-9.5,-8.9,z)
class Pore:
    """skin with one hair follicle, its oil glands and vessels. F: how far the follicle is blown up, A: height of the bump, O: extra width of the opening, W: white head, red: redness, press: squeezed from the sides, leak: contents that broke through the wall into the skin below"""
    def __init__(s,full=False,cells=True):
        s.full=full;r=s.r=np.random.default_rng(5);s.F=1.;s.A=1.;s.O=s.W=s.b2=s.press=0.;s.tm=0.
        # the outside, in rings around the pore
        th=np.linspace(0,TAU if full else math.pi,360 if full else 260);v=np.linspace(0,1,190)**1.7;T,V=np.meshgrid(th,v,indexing='ij');c,q=np.cos(T),np.sin(T);L=np.minimum(W0*1.6/np.maximum(np.abs(c),1e-6),W0*1.6/np.maximum(np.abs(q),1e-6)) if full else np.minimum(W0/np.maximum(np.abs(c),1e-6),W0/np.maximum(q,1e-6));s.rr=.38+(L-.38)*V;s.tx,s.ty=s.rr*c,s.rr*q;C,H=surface(s.tx*.30+4,s.ty*.30+4);s.tC=np.clip(C*V3(1.15,1.22,1.28),0,1);s.tH=H*3.;s.tm_=SKIN();s.tf=gridfaces(len(th),190,True)
        if not full:
            u=np.linspace(0,1,230)**1.5;D=np.r_[np.linspace(0,1.6,110),np.linspace(1.6,11.6,190)[1:]];s.side=[]
            for sd in(-1,1):
                U,DD=np.meshgrid(u,D,indexing='ij');z=-DD;b=base(z);x=sd*(b+(W0-b)*U);C,H=layers(x*.30,DD*.30,2.85,.13,3);s.side.append((sd,x,z,C,H*3.*lerp(1.,sm(0,.25,U*W0),np.clip(b/.38,0,1))))
            s.cf=[gridfaces(230,len(D),sd>0) for sd in(-1,1)];s.cm=CUTM();s.nz=[(fbm(x*.9+40,z*.9+40,5,3)-.44) for _,x,z,_,_ in s.side]
            t=np.linspace(0,math.pi,60);z=np.linspace(-9.45,0,150);s.wT,s.wZ=np.meshgrid(t,z,indexing='ij');n=fbm(s.wT*3+3,s.wZ*2+30,6);s.wC=mix(np.broadcast_to(V3(.62,.24,.20),n.shape+(3,)),[.80,.44,.34],n);s.wm=mat('wallm',rough=.3,coat=.6,bump=.2,bscale=12,attr=True)
            s.vessels();s.glands();s.hair=1
        # what fills it
        s.cs,s.cv=np.meshgrid(np.linspace(-1,1,90),np.linspace(0,1,240),indexing='ij');s.cn=fbm(s.cs*5+9,s.cv*22+9,8);s.cn2=vnoise(s.cs*14+60,s.cv*60+60,4);s.fm=mat('pus',rough=.16,coat=.9,bump=.12,bscale=7,bdist=.05,attr=True)
        P=[];g=np.random.default_rng(2)
        for _ in range(6000):
            z=g.uniform(-7.6,-.75);R=s.rad(np.float64(z))-.30
            if R<.12:continue
            p=V3(g.uniform(-R,R),z,g.integers(0,2))
            if all(np.hypot(*(p-k)[:2])>(.56 if p[2]==k[2] else .30) for k in P):P.append(p)
        P=np.array(P);R=s.rad(P[:,1])-.30;s.pk=np.stack([P[:,0]/R,P[:,1],P[:,2]*.42-.12],1);s.n=len(P);s.cz=g.uniform(.30,.36,s.n)
        if cells:s.C=Cells('wbc',s.n,CELLM('wbcm'),3,7,body=(.96,.94,.90),nuc=(.45,.20,.62),nr=.50,lobes=3,var=.03)
        s.ph=g.uniform(0,1,s.n);s.ord=g.permutation(s.n)/s.n
        v,f=ico(3);rod=v*V3(.42,.42,1.35);rod[:,2]+=np.sign(v[:,2])*.0;s.nb=150;s.B=Swarm('bac',s.nb,mat('bacm',(.10,.62,.42),.25,coat=.8,emit=(.05,.50,.30),es=.25),rod,f);s.bz=g.normal(-3.1,1.35,s.nb).clip(-6.4,-1.0);s.bs=g.uniform(-.92,.92,s.nb);s.ba=g.uniform(0,TAU,s.nb);s.by=g.uniform(-.45,-.05,s.nb)
        v,f=ico(3);fl=v*V3(1.,.75,.16)*(1+.25*(n3(v+2,2.,3)-.45))[:,None];s.nf=64;s.K=Swarm('flake',s.nf,mat('flakem',(.90,.76,.55),.55,coat=.15),fl,f);k=np.linspace(0,1,s.nf);s.kz=-2.5*k**1.2-.02;s.ks=g.uniform(-.8,.8,s.nf);s.kt=g.normal(0,.35,(s.nf,2))
    def rad(s,z): return base(z)+(2.35*s.F*np.exp(-((z+3.05)/1.95)**2)+1.25*s.b2*np.exp(-((z+5.9)/1.2)**2))*sm(-9.3,-7.8,z)+s.O*np.exp(z/.55)
    def lift(s,P):
        """the bump, and the squeeze from both sides"""
        P=np.asarray(P,float).copy();r=np.hypot(P[...,0],P[...,1]);e=np.exp(np.minimum(P[...,2],0)/4.2);P[...,2]=P[...,2]+(s.A*np.exp(-(r/3.5)**2)+.55*s.press*np.exp(-(r/3.)**2)-.75*s.press*np.exp(-((np.abs(P[...,0])-5.4)/2.)**2))*e;P[...,0]=P[...,0]*(1-.24*s.press*e*np.exp(-(P[...,0]/8)**2));return P
    def mv(s,P):
        """from the resting skin to the skin as it is now"""
        P=np.asarray(P,float).copy();r=np.hypot(P[...,0],P[...,1])+1e-9;b=base(np.minimum(P[...,2],0));R=s.rad(np.minimum(P[...,2],0));k=np.where(r<W0,R+(W0-R)*(r-b)/(W0-b),r)/r;P[...,0]*=k;P[...,1]*=k;return s.lift(P)
    def vessels(s):
        x=np.linspace(-8.9,8.9,160);s.VP=[];s.VR=[];s.VC=[]
        for z0,rr,c,p in((-7.9,.20,(.82,.04,.03),0.),(-8.75,.24,(.22,.14,.55),1.3)):s.VP.append(np.stack([x,0*x-.12,z0+.35*np.sin(x*.55+p)+.10*np.sin(x*1.7+p)],1));s.VR.append(np.full(160,rr));s.VC.append(V3(*c))
        for x0 in(-7.4,-5.6,4.9,6.9):
            for k,(dx,c) in enumerate(((-.22,(.82,.04,.03)),(.22,(.30,.14,.50)))):u=np.linspace(0,1,60);s.VP.append(np.stack([x0+dx*(1-u**4)+.16*np.sin(6*u+x0),0*u-.09,-7.8+6.3*u-.0*u],1));s.VR.append(np.full(60,.075));s.VC.append(V3(*c))
        s.vm=mat('vesm',rough=.22,coat=.8,attr=True)
    def glands(s):
        g=np.random.default_rng(8);s.gp=np.array([(sd*(1.75+.62*a+.3*g.normal()),g.uniform(-.05,.35),-4.35-.60*b+.25*a+.12*g.normal()) for sd in(-1,1) for a in range(3) for b in range(3)]);s.gs=g.uniform(.44,.60,len(s.gp));s.G=Cells('gland',len(s.gp),mat('glandm',rough=.3,coat=.6,bump=.5,bscale=5,bdist=.10,attr=True),4,3,body=(.96,.68,.20),nuc=(.9,.5,.1),nr=.0,var=.06)
    def set(s,t,F=1.,A=1.5,O=0.,W=1.,red=.8,press=0.,leak=0.,b2=0.,pus=1.,plug=1.,arrive=1.,bac=0.,hold=1.,crust=0.):
        """pus: 0 yellow oil, 1 cream-coloured pus; arrive: how many white cells are in place; bac: how many bacteria"""
        w=1+.02*math.sin(5*t);s.F,s.A,s.O,s.W,s.press,s.b2=F*w,A*w,O,W,press,b2;g=np.stack([s.tx,s.ty,s.tH*sm(.0,.5,s.rr-.38)],-1);C=mix(s.tC,[.84,.13,.09],np.clip(red*np.exp(-(s.rr/4.2)**2)*1.05,0,.86));rp=np.hypot(*(np.moveaxis(s.mv(g),-1,0)[:2]));C=mix(C,CREAM*[1,.97,.95],np.clip(W*np.exp(-(s.rr/1.05)**2)*.95,0,.95));mesh('top',s.mv(g).reshape(-1,3),s.tf,s.tm_,C.reshape(-1,3))
        zs=np.array(s.rad(np.linspace(-9.4,0,240)));RT=float(s.rad(np.float64(0.)))
        if not s.full:
            for (sd,x,z,C0,H),f,nz in zip(s.side,s.cf,s.nz):
                P=np.stack([x,-H,z],-1);Q=s.mv(np.stack([x,0*x,z],-1));Q[...,1]=-H;R=s.rad(z);b=base(z);d=(np.abs(x)-b)*(W0-R)/(W0-b);lin=np.exp(-(d/.26)**4)*sm(-9.3,-9.0,z);C=mix(C0,[.66,.22,.20],lin*.9);C=mix(C,[.93,.70,.55],np.exp(-(d/.07)**2)*sm(-9.3,-9.0,z)*.8);C=mix(C,[.80,.07,.05],np.clip(red*np.exp(-(d/3.2)**2)*sm(.35,.8,-z)*sm(-9.8,-8.,z)*.62,0,.8))
                if leak>0 and sd>0:
                    e=np.hypot((Q[...,0]-3.0-.25*leak)/1.25,(Q[...,2]+6.25)/.86)/(2.05*leak+1e-3)+1.5*nz;m=sm(1.02,.90,e);C=mix(C,CREAM*.96,m);C=mix(C,[.78,.05,.04],np.exp(-((e-1.12)/.18)**2)*.75);Q[...,1]+=.35*m
                mesh('cut%d'%sd,Q.reshape(-1,3),f,s.cm,C.reshape(-1,3))
            R=s.rad(s.wZ);mesh('wall',s.lift(np.stack([R*np.cos(s.wT),R*np.sin(s.wT)+.02,s.wZ],-1)).reshape(-1,3),gridfaces(60,150,True),s.wm,s.wC.reshape(-1,3));tubes('ves',[s.mv(p-V3(0,p[0,1],0))+V3(0,p[0,1],0) for p in s.VP],[r*(1+.45*red) for r in s.VR],s.vm,10,s.VC);gp=s.mv(s.gp*V3(1,0,1))+s.gp*V3(0,1,0);s.G.set(gp,s.gs,None,0.,.16,2.);d=[]
            for sd in(-1,1):u=np.linspace(0,1,30);p=np.stack([sd*lerp(.42,1.9,u),0*u,-3.3-.95*u-.2*np.sin(3*u)],1);q=s.mv(p);q[:,1]=-.02;d.append(q)
            tubes('duct',d,[np.full(30,.17)]*2,mat('ductm',(.93,.62,.20),.3,coat=.6),12)
        # contents
        a=s.cs;hold_=hold;top=W*.62*np.sqrt(np.clip(1-a*a,0,1))-.35*(1-hold)*9;z=-9.35+(9.35+0)*s.cv;R=s.rad(z)*.995;x=a*R;Q=s.lift(np.stack([x,.16-.16*(1-a*a)+0*x,z],-1));Q[...,2]+=top*sm(.90,1.,s.cv);c1=mix(np.broadcast_to(OILC,x.shape+(3,)),[.80,.42,.05],s.cn);c2=mix(np.broadcast_to(CREAM,x.shape+(3,)),[.80,.68,.34],s.cn*.8);C=mix(c1,c2,np.clip(pus*1.6-(1-s.cv)*.6*(1-pus),0,1));C=mix(C,[.86,.68,.44],sm(.80,.97,s.cv)*plug*.6);show(hold>.02,mesh('fill',Q.reshape(-1,3),gridfaces(90,240,True),s.fm,C.reshape(-1,3)))
        th=np.linspace(0,TAU if s.full else math.pi,60);v=np.linspace(0,1,26);T,V=np.meshgrid(th,v,indexing='ij');r=RT*1.12*V;Q=s.lift(np.stack([r*np.cos(T),r*np.sin(T),0*r],-1));Q[...,2]+=.62*W*np.sqrt(np.clip(1-V**2,0,1))+.03;C=mix(np.broadcast_to(CREAM*[1.02,1.,.95],V.shape+(3,)),[.90,.70,.36],sm(.5,1,V)*.5);show(W>.03,mesh('head',Q.reshape(-1,3),gridfaces(60,26),mat('headm',rough=.12,coat=1.,attr=True),C.reshape(-1,3)))
        if hasattr(s,'C'):
            R=np.maximum(s.rad(s.pk[:,1])-.30,.0);slot=s.lift(np.stack([s.pk[:,0]*R,s.pk[:,2],s.pk[:,1]],1));slot[:,1]=s.pk[:,2];sz=s.cz*np.clip(R/.45,.0,1);ar=np.clip(arrive*1.25-s.ord,0,.25)/.25
            sd=np.sign(s.pk[:,0]+1e-6);o=s.mv(np.stack([sd*(4.3+2.8*s.ph),0*sd,-7.4+.0*sd],1));o[:,1]=-.42;m=s.mv(np.stack([sd*2.4,0*sd,s.pk[:,1]*.5-3.3],1));m[:,1]=-.55;k=ar[:,None];P=(1-k)**2*o+2*k*(1-k)*m+k*k*slot;P=P+.07*np.stack([np.sin(3*t+40*s.ph),0*s.ph,np.cos(2.7*t+31*s.ph)],1);s.C.set(P,sz*np.clip(ar*9,0,1)*np.stack([1+.25*np.sin(math.pi*ar),0*ar+1,1-.1*np.sin(math.pi*ar)],1).T[0]*hold,None,t,.30,1.8,.6)
        R=np.maximum(s.rad(s.bz)-.22,0);P=s.lift(np.stack([s.bs*R,0*R,s.bz],1));P[:,1]=s.by;an=s.ba+.5*np.sin(2.4*t+s.ba*3);M=np.stack([np.stack([np.cos(an),0*an,-np.sin(an)],1),np.stack([0*an,0*an+1,0*an],1),np.stack([np.sin(an),0*an,np.cos(an)],1)],1).transpose(0,2,1);k=np.clip(bac*s.nb-np.arange(s.nb),0,1);s.B.set(P,.155*k*np.clip(R/.3,0,1),M)
        R=s.rad(s.kz)*.86;P=s.lift(np.stack([s.ks*R,0*R,s.kz],1));P[:,1]=-.10;P[:,2]+=W*.45*np.exp(s.kz/.3);M=np.array([np.array(Matrix.Rotation(a_,3,'Y')@Matrix.Rotation(b_,3,'X')) for a_,b_ in s.kt]);s.K.set(P,np.clip(R*.62,.16,.44)*plug,M)
        u=np.linspace(0,1,70);zh=-8.8+(8.8+(1.6 if W<.05 else -.4))*u;q=s.lift(np.stack([.16*np.sin(5*u),0*u-.30,np.minimum(zh,0)],1));q[:,2]+=np.maximum(zh,0);q[:,0]+=.25*np.maximum(zh,0)**2;tubes('hair',[q],[lerp(.075,.035,u)],mat('hairm',(.16,.07,.03),.35,coat=.4),10);return s
def porelights(k=1.): world(**BACK,k=.85);light((-14,-22,17),(0,0,-2),6800*k,8);light((16,-18,1),(0,0,-3),2300*k,9,(1,.90,.80));light((3,17,14),(0,2,0),3200*k,8,(.8,.9,1))
class Tips:
    """two fingertips that squeeze from both sides"""
    def __init__(s):
        f=Finger(nt=300,dz=.16,zlo=-40.,tone=(.80,.47,.34));s.a=f.o;s.b=s.a.copy();link(s.b)
    def set(s,p,on=True,z=1.2,sc=.36):
        for o,sd in((s.a,-1),(s.b,1)):d=nrm(V3(-sd*.55,.25,-1.));n=V3(-sd,0,0);n=nrm(n-d*(n@d));y=-n;x=np.cross(y,d*-1)*-1;x=np.cross(y,d);M=np.eye(4);M[:3,0],M[:3,1],M[:3,2]=x*sc,y*sc,d*sc;M[:3,3]=V3(sd*(7.2-3.1*p),1.6,z+2.*(1-p)-1.1*p);o.matrix_world=Matrix(M.tolist())
        show(on,s.a,s.b)
class Eater:
    """a macrophage that swallows dead cells, bacteria and scraps, one after another"""
    def __init__(s,times,seed=3):
        world(top=(.50,.18,.15),low=(.16,.03,.04),k=.95);light((-10,-15,13),(0,0,0),2100,6);light((13,-10,-3),(0,0,0),900,8,(1,.86,.72));light((0,8,12),(0,2,0),1300,7,(1,.8,.75));wallback((.56,.17,.14),y=8.5,sx=20,sz=24);strands('col',34,4,((-11,2.5,-13),(11,7,13)),(.08,.22),(.80,.36,.31),L=13.);g=np.random.default_rng(seed);s.v,s.f=ico(6);s.t0=np.array(times);n=s.n=len(times);a=np.array([(.75,-.45,.35),(-.80,-.40,.30),(.15,-.55,-.85),(-.55,-.50,-.60),(.65,-.62,-.45),(-.20,-.55,.85),(.90,-.35,-.05),(-.95,-.25,-.10)])[:n];s.d=a/np.linalg.norm(a,axis=1)[:,None]
        s.m=mat('macm',(.66,.50,.90),.22,coat=.9,alpha=.62,bump=.12,bscale=5,bdist=.05);s.N=ball('macn',(0,0,0),(1,1,1),mat('macnm',(.36,.10,.55),.3,coat=.6),5);v=verts(s.N).copy() if False else None
        s.T=Cells('dead',n,CELLM('deadm'),4,9,body=(.90,.86,.70),nuc=(.46,.26,.52),nr=.55,lobes=3,var=.05);k=60;s.fp=np.stack([g.uniform(-7,7,k),g.uniform(-2.5,4,k),g.uniform(-11,11,k)],1);s.fp=s.fp[np.linalg.norm(s.fp*V3(1,.4,1),axis=1)>3.6];s.fk=len(s.fp);v,f=ico(3);s.B=Swarm('bac2',s.fk,mat('bacm',(.10,.62,.42),.25,coat=.8,emit=(.05,.50,.30),es=.25),v*V3(.42,.42,1.35),f);an=g.uniform(0,TAU,s.fk);s.M=np.array([np.array(Matrix.Rotation(q,3,'Y')) for q in an]);s.fo=np.argsort(np.linalg.norm(s.fp,axis=1)).argsort()/s.fk;s.fz=g.uniform(.20,.32,s.fk);s.bg=Cells('dead2',14,CELLM('deadm'),4,19,body=(.90,.86,.70),nuc=(.46,.26,.52),nr=.55,lobes=3,var=.05);b=g.uniform(-1,1,(14,3));s.bp=np.stack([b[:,0]*8.5,3.2+1.5*b[:,1],b[:,2]*12],1);s.vs=Swarm('vac',26,mat('vacm',(.92,.80,.98),.12,coat=1.,alpha=.75),sub=3);q=g.normal(0,1,(26,3));q/=np.linalg.norm(q,axis=1)[:,None];s.vp=q*g.uniform(.9,1.9,26)[:,None];s.vz=g.uniform(.12,.30,26)
    def set(s,t,clean=0.):
        v=s.v;k=1+.20*(n3(v*1.25+V3(3,t*.5,1),1.,3,3)-.44)+.06*(n3(v*4+V3(9,0,t*.7),1.,5,2)-.4);P=[];R=[]
        for d,t0 in zip(s.d,s.t0):
            q=t-t0;c=np.arccos(np.clip(v@d,-1,1));e=S(-.75,-.10,q)*(1-S(.05,.55,q));k=k+.55*e*np.exp(-((c-.50)/.17)**2)-.22*e*np.exp(-(c/.32)**2);x=lerp(lerp(6.2,3.7,S(-1.6,-.75,q)),1.35,S(-.45,.25,q));P.append(d*x+.12*V3(math.sin(4*t+t0*9),0,math.cos(3*t+t0*7)));R.append(.80*(1-.92*S(.35,1.5,q)))
        Q=v*(2.55*k)[:,None]*V3(1.,.95,1.);o=mesh('mac',Q,s.f,s.m);s.T.set(np.array(P),np.array(R),None,t,.30,1.6,.3);s.N.matrix_world=Matrix.Translation((-.45,.55,.55))@Matrix.Rotation(.4+.1*math.sin(t),4,'Y')@Matrix.Diagonal((1.25,.75,.85,1));j=np.clip((clean*1.2-s.fo)*6,0,1);C=lerp(s.fp,s.fp*.25,j[:,None])+.10*np.stack([np.sin(3*t+s.fp[:,0]*9),0*s.fo,np.cos(2.6*t+s.fp[:,2]*7)],1);s.B.set(C,s.fz*(1-j),s.M);s.bg.set(s.bp+.1*np.sin(t+s.bp),np.full(14,.85),None,t,.3,1.6,.3);s.vs.set(s.vp*(1+.04*np.sin(3*t+s.vz*40))[:,None],s.vz)
class Fight:
    """white blood cells, very close, packed in yellow fluid"""
    def __init__(s,seed=6):
        world(top=(.75,.60,.30),low=(.40,.24,.08),k=.95);light((-9,-14,13),(0,0,0),1900,6);light((12,-10,-3),(0,0,0),800,8,(1,.90,.72));light((0,8,12),(0,2,0),900,7,(1,.9,.7));wallback((.80,.62,.26),y=8.,sx=20,sz=24,dark=.7);g=np.random.default_rng(seed);P=[(a*2.75+(b%2)*1.37+.5*j,y,b*2.4+.6*j) for j,y in enumerate((0.,2.6,5.)) for a in range(-4,5) for b in range(-6,7)];s.P=np.array(P)+g.normal(0,.22,(len(P),3))*V3(1,.6,1);n=len(P);s.R=g.uniform(1.10,1.36,n);s.ph=g.uniform(0,6,n);s.C=Cells('nf',n,CELLM('nfm'),4,seed,body=(.96,.94,.90),nuc=(.45,.18,.64),nr=.62,lobes=3,var=.03);v,f=ico(3);k=90;s.b=np.stack([g.uniform(-9,9,k),g.uniform(-1.6,1.,k),g.uniform(-13,13,k)],1);s.M=np.array([np.array(Matrix.Rotation(q,3,'Y')) for q in g.uniform(0,TAU,k)]);s.B=Swarm('bac3',k,mat('bacm',(.10,.62,.42),.25,coat=.8,emit=(.05,.50,.30),es=.25),v*V3(.42,.42,1.35),f)
    def set(s,t): s.C.set(s.P+.16*np.stack([np.sin(2.2*t+s.ph),0*s.ph,np.cos(1.9*t+s.ph*2)],1),s.R*(1+.04*np.sin(4*t+s.ph)),None,t,.34,1.5,.7);s.B.set(s.b+.12*np.sin(3*t+s.b*5),.25,s.M)
# ---------- the person at the mirror ----------
GIRL=dict(sex='female',hair='flow',haircol=(.10,.042,.018),shirt=(.90,.88,.84),pants=(.06,.14,.30),sleeve='long',eye=(.12,.055,.02),fineeye=True)
class Girl:
    """she looks into the mirror, which is the camera. k: size of the pimple"""
    def __init__(s):
        s.p=Person('girl',**GIRL);p=s.p;s.at=V3(0,0,0);L=p.lips;q=p.cast((L[0]-.40,-6,L[2]+.20),(0,1,0));s.c,s.nn=q[0],nrm(q[1]);u,f=ico(4);sk=mat('pmp',rough=.32,coat=.5,attr=True);C=mix(np.broadcast_to(V3(.80,.24,.17),u.shape),[.96,.90,.70],sm(.82,.93,u[:,2]));s.o=mesh('pimple',u*V3(1,1,.72),f,sk,C);o,mv,f,off,ui=p.parts[0];s.d=np.linalg.norm(p.h.V[ui]-s.c,axis=1);a=o.data.color_attributes['Col'].data;s.C=np.empty(len(a)*4,np.float32);a.foreach_get('color',s.C);s.C=s.C.reshape(-1,4)
    def set(s,t,hands=None,k=1.,red=1.,turn=0.,nod=0.,tilt=0.,lean=0.,gaze=(0,-1,0),jaw=0.,**mood):
        p=s.p;P={'neck01':[(Z,turn*.4),(X,nod*.4)],'head':[(Z,turn*.6),(X,nod*.6),(Y,tilt)],'spine05':(X,2+lean+.5*math.sin(2.1*t)),'jaw':(X,jaw)};P,e=p.mood(P=P,**mood);p.act(P,s.at,0,hands or {},gaze=gaze,extra=e);H=p.Hm;s.w=(H@np.r_[s.c,1])[:3];n=nrm(H[:3,:3]@s.nn);n=n if n[1]<0 else -n;x=nrm(np.cross(V3(0,0,1),n));y=np.cross(n,x);r=.105*k;M=np.eye(4);M[:3,0],M[:3,1],M[:3,2]=x*r,y*r,n*r;M[:3,3]=s.w-n*r*.30;s.o.matrix_world=Matrix(M.tolist());show(k>.05,s.o)
        C=s.C.copy();q=np.clip(np.exp(-(s.d/.21)**2)*red*.85,0,1);C[:,:3]=mix(C[:,:3],[.78,.13,.09],q);p.parts[0][0].data.color_attributes['Col'].data.foreach_set('color',C.astype(np.float32).ravel());return s
def tiphands(g,gap,t,up=0.):
    """both index fingers at the two sides of the pimple; gap: distance of each fingertip from its middle"""
    w=g.w;H={};H4=g.p.Hm
    for sd,q in(('R',-1),('L',1)):u=g.c[0]+q*(gap*(1. if q<0 else .62)+.05);h=g.p.cast((float(np.clip(u,-.72,.72)),-6,g.c[2]-.07),(0,1,0));h=g.c if h is None else h[0];k=(H4@np.r_[h,1])[:3];k=k+V3(u-np.clip(u,-.72,.72),-.085-.25*max(gap-.2,0),up);H[sd]=dict(tip=k,x=(q*.22,.10,1.) if sd=='R' else (q*.42,.05,.95),z=(q*1.,.55,.12),pole=(q*.8,.1,-.8),curl=(.10,.80,.88,.92),thumb=(.75,.75))
    return H
def solve(g,t,hands,**k):
    """puts the hands so that the tip of each index finger lands on its 'tip'"""
    H={sd:dict({a:b for a,b in q.items() if a!='tip'},at=q['tip']-1.7*nrm(V3(*q['x']))) for sd,q in hands.items()}
    for _ in range(3):
        g.set(t,H,**k)
        for sd,q in hands.items():H[sd]['at']=H[sd]['at']+(q['tip']-g.p.bone('finger2-3.'+sd,True))
    return g.set(t,H,**k)
