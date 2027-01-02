"""A detailed human heart for medical videos. 1 unit = 1 cm, seen from the front (-y), z up; +x is the person's left side.
Heart: outside with great vessels, fat, coronary arteries, beating, an area without blood. (slice and artery: see the classes below)"""
from wet import *
def catm(W,n=90):
    """smooth curve through points"""
    W=np.asarray(W,float);P=np.r_[[2*W[0]-W[1]],W,[2*W[-1]-W[-2]]];o=[]
    for i in range(len(W)-1):
        t=np.linspace(0,1,40,endpoint=False)[:,None];a,b,c,d=P[i:i+4];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.concatenate(o+[W[-1:]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];q=np.linspace(0,L[-1],n);return np.stack([np.interp(q,L,o[:,k]) for k in range(3)],1)
def ellr(p,c,r,d):
    """ellipsoid whose long axis (r[2]) points along d"""
    d=nrm(V3(*d));a=nrm(np.cross(V3(0,1,0),d));b=np.cross(d,a);q=[p[i]-c[i] for i in range(3)];u=[sum(q[i]*e[i] for i in range(3)) for e in(a,b,d)];return ell(u,(0,0,0),r)
BASE,APEX=V3(.9,.7,1.5),V3(3.6,-1.75,-5.3);LAX=nrm(APEX-BASE)
def lv(p): return smin(ellr(p,(1.95,-.15,-1.5),(2.75,2.75,4.35),LAX),seg(p,(2.3,-.6,-2.6),(3.35,-1.55,-4.75),2.0,.85),1.1)
def rv(p):
    d=seg(p,(-2.7,-.55,-2.0),(2.5,-1.75,-4.15),1.55,.75);d=smin(d,seg(p,(-2.5,-.6,-.9),(.62,-1.86,2.35),1.75,1.22),1.);return smin(d,seg(p,(-2.3,-.7,-1.6),(1.1,-1.55,-1.3),1.9,1.65),1.)
def atria(p):
    X,Y,Z=p;d=ell(p,(-3.35,.65,1.5),(1.85,2.1,2.45));w=.10*np.sin(4.2*X+1)*np.sin(3.9*Z);d=smin(d,ellr(p,(-1.95,-1.35,2.75),(.75,.85,1.5),(.9,-.2,.45))+w,.45)
    e=smin(ell(p,(.5,2.9,2.2),(3.3,1.75,1.9)),smin(seg(p,(2.9,1.3,2.5),(2.75,-.35,2.85),.85,.5),ellr(p,(2.65,-.75,2.65),(.48,.5,.8),(-.3,-.3,-.9)),.3)+w*.8,.5);d=np.minimum(d,e);return d
def body(p): return smin(smin(lv(p),rv(p),.28),atria(p),.16)
AO=catm([(-.15,-.1,1.6),(-.45,-.45,2.9),(-1.15,-.55,4.4),(-1.2,-.1,5.9),(-.35,.9,7.1),(.95,2.1,7.0),(1.75,3.1,5.8),(1.9,3.5,4.),(1.9,3.6,0.)],150)
PT=catm([(.55,-1.55,1.7),(.80,-1.90,2.9),(1.15,-1.6,3.9),(1.35,-.5,4.95),(1.3,.6,5.25)],90)
ROOTS=dict(rca=V3(-.95,-1.55,2.25),lca=V3(1.75,-.95,2.3))
def grad(f,P,h=.02):
    P=np.asarray(P,float);g=np.stack([(f(tuple((P+h*V3(*e)).T))-f(tuple((P-h*V3(*e)).T)))/(2*h) for e in np.eye(3)],1);return g/(np.linalg.norm(g,axis=1)[:,None]+1e-9)
def proj(P,off=0.,it=8):
    P=np.array(P,float)
    for _ in range(it):P=P-(body(tuple(P.T))*.9)[:,None]*grad(body,P)
    return P+off*grad(body,P)
def shoot(p,d,L,seed,bend=.35,step=.14):
    """a small branch that walks over the surface of the heart"""
    r=np.random.default_rng(seed);o=[np.asarray(p,float)];d=nrm(np.asarray(d,float));w=r.normal()*bend
    for i in range(max(int(L/step),6)):
        n=grad(body,o[-1][None])[0];d=nrm(d-(d@n)*n);s=np.cross(n,d);w=.8*w+r.normal()*bend*.5;d=nrm(d+s*w*.28);o.append(proj((o[-1]+d*step)[None],it=3)[0])
    return np.array(o)
RCA=[(-.95,-1.5,2.2),(-1.45,-2.1,1.45),(-2.2,-2.1,.75),(-3.3,-1.75,-.1),(-4.0,-1.0,-1.1),(-4.1,-.1,-2.0),(-3.6,.9,-2.4),(-2.2,1.9,-2.4)]
LAD=[(1.75,-1.0,2.25),(1.72,-1.75,1.55),(1.72,-2.55,.6),(1.85,-2.9,-.7),(2.15,-3.0,-2.1),(2.55,-2.85,-3.5),(3.0,-2.5,-4.7),(3.45,-1.8,-5.7),(3.3,-.9,-5.8)]
LCX=[(1.75,-1.0,2.25),(2.7,-1.0,1.55),(3.65,-.35,1.15),(4.2,.7,.85),(4.1,1.8,.5),(3.3,2.9,.2)]
BR=[('LAD',.20,(4.1,-1.9,-1.3),.105),('LAD',.36,(4.35,-1.55,-2.9),.095),('LAD',.54,(4.2,-1.5,-4.1),.075),('LCX',.42,(4.75,-.1,-1.9),.10),('LCX',.62,(4.7,.9,-2.6),.09),('RCA',.20,(-.3,-3.2,.5),.07),('RCA',.60,(-1.6,-2.3,-3.6),.10),('RCA',.44,(-1.9,-2.7,-1.7),.075)]
MUS,FAT=V3(.50,.085,.060),V3(.86,.56,.22)
class Heart:
    """set(t) moves it. amp: strength of the beat; isch: 0..1 muscle beyond the clot turns pale and stops; dead: 0..1; scar: 0..1"""
    def __init__(s,h=.085,clot=.40,vessels=True,small=True):
        v,f=iso(lambda p:body(p),(-6.2,-4.6,-7.),(6.2,5.6,5.8),h);v=v.astype(float);p=tuple(v.T);N=grad(body,v);a,b,c=lv(p),rv(p),atria(p);vn=np.minimum(a,b);s.P0={k:proj(catm(w,110)) for k,w in(('RCA',RCA),('LAD',LAD),('LCX',LCX))}
        from scipy.spatial import cKDTree
        n=n3(v+20,.9,3,4);iv=np.exp(-((a-b)/.85)**2)*sm(1.1,.3,np.maximum(a,b))*(vn<c+.3)*sm(-5.6,-2.,v[:,2]);av=np.exp(-((vn-c)/.50)**2)*sm(.9,.2,np.maximum(vn,c));cor=np.concatenate(list(s.P0.values()));dc=cKDTree(cor).query(v)[0];fk=np.clip(np.maximum(np.maximum(iv*.95,av),np.exp(-(dc/.55)**2)*1.05)*1.25+(n-.5)*1.5-.12,0,1)*(c-.05<vn+.9)
        fk=sm(.25,.62,fk);lob=n3(v*3.1+5,1.,7,2);at=sm(.12,-.12,c-vn);v=v+N*(fk*(.07+.16*lob)+.012*(1-fk)*np.sin(9*(v[:,0]*.75+v[:,2]*.55+1.2*n)))[:,None]
        C=mix(np.broadcast_to(MUS,v.shape),MUS*V3(1.35,1.9,1.9),np.clip((n-.42)*2.2,0,1));C=mix(C,[.50,.13,.105],at*.75);C=mix(C,[.34,.045,.05],np.exp(-(np.minimum(np.abs(a-b),9)/.16)**2)*.0);C=mix(C,mix(np.broadcast_to(FAT,v.shape),[.95,.74,.42],np.clip(lob*1.6-.4,0,1)),fk*.94)
        s.v,s.f,s.C,s.N,s.fk=v,f,C,N,fk;s.atr=at;s.m=wet('heartm',sss=.22,scale=.10,rough=.34,cap=.55,cscale=1.5,fine=7.,bump=.30,bdist=.035,coat=.45,var=.25);s.iclot=int(clot*109)
        L=s.P0['LAD'];near=np.concatenate([L[s.iclot:],shoot(L[38],(1.,.3,-.9),3.0,2),shoot(L[58],(1.,.5,-.6),2.4,3)]);far=np.concatenate([L[:max(s.iclot-6,2)],s.P0['RCA'],s.P0['LCX'],shoot(s.P0['LCX'][46],(.3,.2,-1),3.5,4),s.P0['RCA']+V3(1.4,-.6,-1.4)]);dn=cKDTree(near).query(v)[0];df=cKDTree(far).query(v)[0];s.isch=sm(.55,-.55,dn-df*.95+(n-.48)*1.2)*sm(-.4,.35,b-a+.55)*(1-at);s.T=cKDTree(v)
        s.paths=[];s.rad=[];s.kind=[];g=np.random.default_rng(3)
        for k,r0,r1 in(('RCA',.19,.10),('LAD',.19,.065),('LCX',.17,.08)):
            P=s.P0[k];s.paths.append(P);s.rad.append(np.linspace(r0,r1,len(P)));s.kind.append((k,np.arange(len(P))))
        for k,u,e,r in BR:
            P=s.P0[k];i=int(u*109);q=proj(catm([P[i],P[i]*.55+V3(*e)*.45+grad(body,P[i:i+1])[0]*.5,V3(*e)],60));s.paths.append(q);s.rad.append(np.linspace(r,r*.45,60));s.kind.append((k,np.full(60,i)))
        if small:
            for j in range(74):
                q=int(g.integers(0,11));P=s.paths[q];i=int(g.integers(int(.10*len(P)),len(P)-4));d=nrm(P[i+2]-P[i-2]);nn=grad(body,P[i:i+1])[0];sd=np.cross(nn,d)*(1 if g.random()<.5 else -1);w=shoot(P[i],d*.75+sd*.8,g.uniform(.9,2.1),j+10);r=min(s.rad[q][i]*.5,.05);s.paths.append(w);s.rad.append(np.linspace(r,.014,len(w)));s.kind.append((s.kind[q][0],np.full(len(w),s.kind[q][1][i])))
        s.paths=[p+grad(body,p)*(r*.55+.07)[:,None] for p,r in zip(s.paths,s.rad)]
        V=proj(s.P0['LAD'][8:-6]+V3(.34,0,0));s.vein=[V+grad(body,V)*.11,(lambda w:w+grad(body,w)*.07)(shoot(V[30],(1.,.3,-.3),2.2,91)),(lambda w:w+grad(body,w)*.07)(shoot(V[52],(1.,.4,-.5),1.8,92))]
        s.ps=[s.isch[s.T.query(p)[1]] for p in s.paths];s.pn=[grad(body,p) for p in s.paths];s.vs=[s.isch[s.T.query(p)[1]] for p in s.vein];s.vn=[grad(body,p) for p in s.vein];s.ma=mat('corA',rough=.28,coat=.6,sss=.12,attr=True);s.mv=mat('corV',(.16,.13,.34),.3,coat=.6,sss=.1)
        if vessels:s.great()
        s.cut=s.T.query(s.P0['LAD'][s.iclot])[1]
    def great(s):
        A=wet('aom',sss=.25,scale=.10,rough=.3,cap=.30,cscale=1.6,fine=8,bump=.2,bdist=.03,coat=.55,var=.12);red,blu=V3(.74,.20,.15),V3(.24,.25,.48);R=lambda P,a,b:np.linspace(a,b,len(P));g=[]
        def tb(n,P,r,c,sides=56):
            k=len(P);V=tubeverts(P,r,sides);q=n3(V+9,1.2,4,3);rg=1+.008*np.sin(np.repeat(np.arange(k),sides)*.9);cc=np.repeat(P,sides,0);o=mesh(n,cc+(V-cc)*rg[:,None],np.concatenate([gridfaces(k,sides)]+[np.stack([np.arange(k-1)*sides+sides-1,np.arange(1,k)*sides+sides-1,np.arange(1,k)*sides,np.arange(k-1)*sides],1)]),A,mix(np.broadcast_to(c,V.shape),c*V3(1.25,1.5,1.5),np.clip((q-.4)*2,0,1)));return o
        ra=R(AO,1.28,1.02);ra[:22]+=.22*np.exp(-((np.arange(22)-9)/6.)**2);g+=[tb('aorta',AO,ra,red)]
        for i,(a,b,c,r) in enumerate([((-.95,.25,6.6),(-1.6,-.1,7.8),(-2.3,-.3,9.6),.58),((-.05,1.15,7.3),(.0,.85,8.4),(.1,.6,9.8),.40),((.75,1.85,7.2),(1.3,1.6,8.3),(2.1,1.3,9.5),.48)]):g.append(tb('br%d'%i,catm([a,b,c],50),np.full(50,r),red,32))
        g+=[tb('pulm',PT,np.interp(np.arange(90),[0,14,30,89],[.9,1.10,1.13,1.08]),blu),tb('rpa',catm([(1.3,.4,5.2),(-.6,1.1,5.1),(-3.3,1.3,4.7),(-4.9,1.4,4.5)],60),np.linspace(.95,.7,60),blu),tb('lpa',catm([(1.25,.4,5.2),(2.6,1.4,5.5),(4.5,2.0,4.9)],50),np.linspace(.95,.7,50),blu),tb('svc',catm([(-3.1,.45,2.6),(-3.0,.25,4.4),(-2.9,.2,6.2),(-2.75,.2,8.6)],60),np.linspace(1.05,.88,60),blu),tb('ivc',catm([(-3.25,1.2,-.2),(-3.2,1.35,-2.6),(-3.05,1.4,-5.6)],50),np.full(50,1.02),blu),tb('bcv',catm([(-2.85,.1,7.4),(-1.2,-.75,8.1),(1.2,-.45,8.9),(2.9,-.1,9.5)],50),np.full(50,.55),blu,36)]
        for i,(a,b) in enumerate([((2.8,2.5,3.2),(5.3,2.7,3.7)),((2.8,2.7,1.7),(5.3,2.9,1.5)),((-3.6,2.4,2.9),(-5.5,2.4,3.3)),((-3.6,2.5,1.5),(-5.4,2.6,1.2))]):g.append(tb('pv%d'%i,catm([a,(np.add(a,b)/2+V3(0,0,.08)),b],24),np.linspace(.62,.52,24),V3(.66,.20,.18),36))
        s.g=g;s.gv=[verts(o) for o in g]
    def beatk(s,t,f=1.15):
        x=(t*f)%1.;return S(.10,.24,x)*(1-S(.36,.60,x)),S(0.,.08,x)*(1-S(.10,.22,x))
    def warp(s,P,kv,ka,loc=0.,stiff=None):
        """contraction: the ventricles shorten, get thinner and twist a little; the atria squeeze before them"""
        P=np.asarray(P,float);u=np.clip((P-BASE)@LAX/6.9,-.3,1.);w=sm(-.12,.22,u);ax=BASE+np.outer(u*6.9,LAX);d=P-ax;k=kv*w*(1 if stiff is None else 1-stiff);an=.10*k*(u-.2);r=d*(1-.105*k)[:,None] if np.ndim(k) else d*(1-.105*k);r=r+np.cross(np.broadcast_to(LAX,r.shape),r)*np.reshape(an,(-1,1))-np.outer(.42*k*np.clip(u,0,1),LAX)
        wa=sm(.02,-.14,u)*sm(4.6,3.4,P[:,2]);c=V3(-1.2,1.2,1.8);return ax+r-(P-c)*(.045*(ka-.5*kv)*wa)[:,None]
    def set(s,t,amp=1.,isch=0.,dead=0.,scar=0.,hl=None,hlk=0.,block=0.,f=1.15,stiff=None):
        kv,ka=s.beatk(t,f);kv*=amp;ka*=amp;q=s.isch;st=q*(max(isch,dead,scar) if stiff is None else stiff);sk=max(isch,dead,scar) if stiff is None else stiff;v=s.warp(s.v,kv,ka,stiff=st);v=v+s.N*(st*kv*.10)[:,None]
        C=s.C;mu=(1-.85*s.fk)
        if isch:C=mix(C,mix(np.broadcast_to(V3(.36,.15,.20),C.shape),[.25,.10,.16],np.clip(s.C[:,0],0,1)),q*mu*isch*.85)
        if dead:C=mix(C,[.13,.045,.055],q*mu*dead*.88)
        if scar:C=mix(C,[.80,.66,.58],sm(.45,.8,q)*mu*scar*.92)
        mesh('heart',v,s.f,s.m,C);B=[];K=[]
        for P,r,(k,i),ps,pn in zip(s.paths,s.rad,s.kind,s.ps,s.pn):
            pq=s.warp(P,kv,ka,stiff=ps*sk)+pn*(ps*sk*kv*.10)[:,None];B.append(pq);c=np.broadcast_to(V3(.62,.055,.04),(len(P),3));
            if hl:c=mix(c,(1.,.16,.07) if k==hl else (.36,.06,.05),np.full(len(P),hlk))
            if block and k=='LAD':c=mix(c,(.16,.05,.10),sm(s.iclot-.5,s.iclot+1.5,i.astype(float))*block)
            K.append(c)
        tubes('cora',B,s.rad,s.ma,14,K);tubes('corv',[s.warp(p,kv,ka,stiff=a*sk)+n*(a*sk*kv*.10)[:,None] for p,a,n in zip(s.vein,s.vs,s.vn)],[np.linspace(.11,.07,len(s.vein[0])),np.linspace(.055,.02,len(s.vein[1])),np.linspace(.055,.02,len(s.vein[2]))],s.mv,12)
        for o,g in zip(getattr(s,'g',[]),getattr(s,'gv',[])):
            w=sm(5.,2.,g[:,2]);mesh(o.name,g+np.outer(w*kv*.16,LAX))
        s.B=B;s.kv=kv
    def at(s,i,u):
        """point on coronary i (0 right, 1 front, 2 side) at u 0..1, as it is now"""
        return s.B[i][int(u*(len(s.B[i])-1))]

# ---------- slice through both ventricles, seen from below: the right ventricle is on the picture's left, the front of the heart on top. 1 unit = 1 cm ----------
class Slice:
    """set(w): w 0..1 how far the dead zone has crossed the wall (inner layer first); isch: muscle without oxygen; scar: 0..1; k: squeeze 0..1"""
    T0=math.radians(104);DEP=1.5
    def __init__(s,nt=900,nu=130):
        s.nt,s.nu=nt,nu;s.th=np.linspace(0,TAU,nt,endpoint=False);s.u=np.linspace(0,1,nu);a=s.th;dz=np.abs(np.angle(np.exp(1j*(a-s.T0))));s.terr=sm(math.radians(50),math.radians(36),dz);s.terr2=s.terr*(.75+.25*np.cos(dz*2))
        s.m=wet('slicem',sss=.16,scale=.08,rough=.34,cap=.28,cscale=2.4,fine=9.,bump=.32,bdist=.03,coat=.5,var=.16);s.mi=wet('slicei',sss=.25,scale=.1,rough=.25,cap=.3,cscale=2.,fine=6,bump=.25,bdist=.03,coat=.8,var=.2);s.n1=fbm(s.th*9+3,s.th*0+5,2,4)
        g=np.random.default_rng(4);s.tr=sum(np.cos(k*a+g.uniform(0,6))*m for k,m in((11,.5),(17,.45),(26,.35)))
        s.art=mat('slart',(.62,.05,.035),.28,coat=.6,sss=.1);s.clm=mat('slclot',(.10,.012,.02),.35,coat=.5)
    def rim(s,k,scar): 
        a=s.th;q=s.terr*scar;ro=(2.95+.10*np.cos(2*a+.4)+.05*np.sin(3*a))*(1-.045*k*(1-q))+.16*q;pap=sum(h*np.exp(-(np.angle(np.exp(1j*(a-c)))/w)**2) for c,h,w in((math.radians(-28),.62,.17),(math.radians(-118),.66,.18)));ri=1.72*(1-.30*k*(1-s.terr*max(scar,s.q)))+.38*q-(pap*(1+.2*k)+.075*s.tr*(1-.7*q));return ri,ro
    def xy(s,t,r,d=0.): return np.stack([r*np.cos(t),np.broadcast_to(d,np.shape(r)),r*np.sin(t)],-1)
    def set(s,w=0.,isch=0.,scar=0.,k=0.,clot=1.,hl=0.):
        s.q=max(isch,min(w*2,1.));ri,ro=s.rim(k,scar);s.ri,s.ro=ri,ro;A,U=np.meshgrid(s.th,s.u,indexing='ij');R=ri[:,None]*(1-U)+ro[:,None]*U;P=s.xy(A,R);X,Z=P[...,0],P[...,2]
        lay=.5+.5*np.sin(R*(30+6*U)+9.*fbm(X*1.5+20,Z*1.5+20,3)+A*(1.5-3*U))*(.25+.75*fbm(X*3+50,Z*3+50,8));fl=fbm(A*26,U*7+4,5,4);n=fbm(X*2.2+30,Z*2.2+30,6,4);C=mix(np.broadcast_to(V3(.56,.095,.065),P.shape),[.78,.23,.17],np.clip(lay*.30+(fl-.42)*1.3,0,1));C=mix(C,[.90,.55,.46],np.exp(-(U/.018)**2)*.8);epi=sm(.955,.985,U+.02*(n-.5));C=mix(C,mix(np.broadcast_to(FAT,P.shape),[.95,.76,.45],n),epi)
        T=s.terr[:,None];mus=1-epi
        if isch:C=mix(C,mix(np.broadcast_to(V3(.50,.24,.27),P.shape),[.62,.36,.38],lay),T*mus*isch*.85)
        fr=w*1.12*(.80+.20*s.terr2[:,None])+.10*(n-.5)*(w>0);ed=sm(.035,-.035,U-fr)*T*(w>.001);C=mix(C,mix(np.broadcast_to(V3(.13,.045,.06),P.shape),[.20,.075,.085],lay),ed*mus*.96);rim_=np.exp(-((U-fr)/.030)**2)*T*(w>.001)*(w<.97);C=mix(C,[1.,.36,.10],rim_*mus*.75)
        if scar:C=mix(C,mix(np.broadcast_to(V3(.80,.70,.62),P.shape),[.92,.86,.79],np.clip(fl*1.5-.2,0,1)),sm(.35,.7,s.terr[:,None]+.25*(n-.5))*mus*scar)
        P[...,1]=-.022*lay*(.4+fl)+.05*(n-.5)-.02+.30*np.maximum(0,.06-np.minimum(U,1-U))*2;f=gridfaces(s.nt,s.nu,wrap=True);mesh('sl',P,f[:,::-1],s.m,C)
        D,Ai=np.linspace(0,s.DEP,26),s.th[:,None];H=.10*np.sin(Ai*23+D*5)*np.sin(D*4+Ai*3);inn=s.xy(np.repeat(Ai,26,1),ri[:,None]*(1-.10*D)+H*(D>0),D[None]*np.ones((s.nt,1)));ci=mix(np.broadcast_to(V3(.50,.10,.08),inn.shape),[.80,.40,.33],np.clip(H*5+.35,0,1));ci=mix(ci,[.14,.05,.06],s.terr[:,None]*(w>.02)*.85*min(w*8,1)*(1-scar)*np.ones((1,26)));ci=mix(ci,[.85,.76,.68],s.terr[:,None]*scar*np.ones((1,26)));mesh('sli',inn,gridfaces(s.nt,26,wrap=True),s.mi,ci)
        out=s.xy(np.repeat(Ai,26,1),ro[:,None]*(1+.02*np.sin(D*3)),D[None]*np.ones((s.nt,1)));mesh('slo',out,gridfaces(s.nt,26,True,True),s.m,mix(np.broadcast_to(V3(.52,.09,.06),out.shape),FAT,np.full(out.shape[:2],.8)));mesh('slb',s.xy(np.repeat(Ai,8,1),np.linspace(0,1,8)[None]*(ri*(1-.10*s.DEP))[:,None]+1e-3,s.DEP-.02+0*np.ones((s.nt,8))),gridfaces(s.nt,8,wrap=True),s.mi,np.broadcast_to(V3(.20,.03,.03),(s.nt,8,3)))
        a1,a2=math.radians(122),math.radians(238);r1,r2=np.interp([a1,a2],s.th,ro)*.985;kk=1-.10*k;W=catm([(r1*math.cos(a1),0,r1*math.sin(a1)),(-3.1*kk,0,3.05*kk),(-4.75*kk,0,1.55*kk),(-5.15*kk,0,-.3*kk),(-4.45*kk,0,-2.0*kk),(-2.95,0,-2.95*kk),(r2*math.cos(a2),0,r2*math.sin(a2))],500);tg=np.gradient(W,axis=0);nn=np.stack([-tg[:,2],0*tg[:,0],tg[:,0]],1);nn/=np.linalg.norm(nn,axis=1)[:,None];i=np.linspace(0,1,500);th=.44+.05*np.sin(i*31)+.05*np.sin(i*57+1);uu=np.linspace(0,1,40);side=1 if (nn[250]@V3(1,0,0))>0 else -1;Q=W[:,None]+side*nn[:,None]*(uu[None]*th[:,None])[...,None]
        n2=fbm(Q[...,0]*2.2+30,Q[...,2]*2.2+30,6,4);l2=.5+.5*np.sin(uu[None]*22+4*n2+i[:,None]*9);c=mix(np.broadcast_to(V3(.56,.095,.065),Q.shape),[.78,.23,.17],l2*.5);c=mix(c,[.93,.68,.36],sm(.16,.05,uu[None]+.06*(n2-.5))*np.ones((500,1)));Q[...,1]=-.04*l2;f=gridfaces(500,40);mesh('slr',Q,f if side<0 else f[:,::-1],s.m,c)
        for nme,e,fl_ in(('slri',Q[:,-1],True),('slro',Q[:,0],False)):
            z=np.linspace(0,s.DEP,20);B=e[:,None]*np.ones((1,20,1));B[...,1]=z;B[:,:,0]+=.07*np.sin(i[:,None]*70)*np.sin(z*5)*(nme=='slri')*(z>0);mesh(nme,B,gridfaces(500,20,(side>0)==fl_),s.mi if nme=='slri' else s.m,mix(np.broadcast_to(V3(.50,.10,.08) if nme=='slri' else FAT,B.shape),[.75,.33,.27],.5*np.ones(B.shape[:2])*(nme=='slri')))
        t=math.radians(112);r=np.interp(t,s.th,ro)+.10;c=V3(r*math.cos(t),-.06,r*math.sin(t));s.lad=c;q=np.linspace(0,TAU,40);ring=np.stack([c[0]+.15*np.cos(q),0*q-.06,c[2]+.15*np.sin(q)],1);tubes('slla',[ring],[.045],s.art,10);o=ball('slcl',(0,0,0),1.,s.clm,3);put(o,tuple(c),(0,0,0),(.135,.05,.135));o.hide_render=clot<.5
        pp=[]
        for j,dg in enumerate((72,88,104,120,136)):
            b=math.radians(dg);x=np.linspace(0,1,40);ba=b+.05*np.sin(x*7+j);R0=np.interp(ba,s.th,ro);R1=np.interp(ba,s.th,ri);start=math.radians(112);a_=np.where(x<.35,start+(ba-start)*(x/.35),ba);r_=np.where(x<.35,np.interp(a_,s.th,ro)+.03,R0+(R1-R0)*((x-.35)/.65)*.93);q=s.xy(a_,r_);q[:,1]=-.075;pp.append(q)
        tubes('slp',pp,[np.linspace(.050,.014,40)]*5,s.art,10);tint(s.art,col=mix(np.array([[.62,.05,.035]]),[.16,.05,.10],np.array([float(clot>.5)*max(isch,min(w*4,1),scar)]))[0])
# ---------- a coronary artery cut open lengthwise. 1 unit = 1 mm, x along the vessel, blood flows to +x ----------
class Artery:
    """set(g plaque 0..1, tear 0..1, ex widened by balloon 0..1, tight extra narrowing)"""
    R0=1.7;XR=.95
    def __init__(s,L=11.,nx=560,na=150,pre='a'):
        s.pre=pre
        s.x=np.linspace(-L,L,nx);s.na=na;s.mi=wet('arti',sss=.30,scale=.10,rough=.24,cap=.0,fine=5.,bump=.18,bdist=.03,coat=.8,var=.10);s.mf=wet('artf',sss=.22,scale=.07,rough=.32,cap=0,fine=8.,bump=.30,bdist=.03,coat=.55,var=.12);s.g=0
    def prof(s,x,g,tight=0.,ex=0.):
        h=g*(1.02+1.15*tight)*np.exp(-np.abs((x-.1)/3.4)**2.6)*(1+.06*np.sin(x*1.9+.6));return h*(1-.74*ex*np.exp(-np.abs(x/4.6)**6)),h
    def set(s,g=0.,tear=0.,ex=0.,tight=0.,cap=.16,pulse=0.,foam=None):
        x=s.x;h,h0=s.prof(x,g,tight,ex);R=s.R0*(1+.03*pulse)+.16*ex*np.exp(-np.abs(x/4.4)**6);rem=.34*h0+.30*(h0-h);bot=R-h;notch=tear*np.minimum(.95,h*.9+.01)*np.exp(-np.abs((x-s.XR)/.34)**3)+0*x;lip=.16*tear*(np.exp(-((x-s.XR+.52)/.15)**2)+np.exp(-((x-s.XR-.50)/.15)**2));lb=bot+notch-lip;med,adv=.38,.34;s.lb=lambda q:np.interp(q,x,lb);s.top=R
        a=np.linspace(-math.pi/2,math.pi/2,s.na);G,A=np.meshgrid(x,a,indexing='ij');w=np.clip(.5-.5*np.sin(A),0,1)**1.5;zone=np.exp(-((np.abs(A+math.pi/2))/.75)**4);RR=R[:,None]-h[:,None]*w+(notch-lip)[:,None]*zone;n=fbm(G*1.1+30,A*2.2+30,3,4);RR=RR-.035*(n-.5)-.02*np.sin(A*20+2*n)*1.;P=np.stack([G,RR*np.cos(A),RR*np.sin(A)],-1);pl=np.clip(h0[:,None]*w,0,1)
        C=mix(np.broadcast_to(V3(.78,.27,.20),P.shape),[.93,.50,.40],np.clip(n*1.6-.3,0,1));C=mix(C,mix(np.broadcast_to(V3(.90,.62,.36),P.shape),[.96,.80,.55],n),sm(.12,.7,pl)*.85);C=mix(C,[.97,.80,.36],np.clip(notch[:,None]*zone*2.2,0,1)*(tear>.02));C=mix(C,[.70,.05,.04],np.clip((lip*5)[:,None]*zone,0,1)*.55);mesh(s.pre+'i',P,gridfaces(len(x),s.na),s.mi,C)
        for nme,sg in((s.pre+'t',1),(s.pre+'b',-1)):
            nz=90;u=np.linspace(0,1,nz);r0=R if sg>0 else lb;ie=.10+(h0-h)*.0;tin=(.10+0*x) if sg>0 else .10+np.maximum(h-notch+lip,0);ro=R+.10+med+adv+(rem if sg<0 else 0);ri_=r0;ro_=ro;r=ri_[:,None]*(1-u)+ro_[:,None]*u;d=r-ri_[:,None];Gx=x[:,None]*np.ones((1,nz));Q=np.stack([Gx,0*r,sg*r],-1);n=fbm(Gx*2.3+40,r*2.3+40,7,4);n2=fbm(Gx*6+40,r*6+40,8,3)
            e1=tin[:,None];medm=sm(-.02,.02,d-e1)*sm(.03,-.03,d-e1-med);lay=.5+.5*np.sin((d-e1)*48+n*5);c=mix(np.broadcast_to(V3(.93,.66,.55),r.shape+(3,)),[.98,.82,.72],n);c=mix(c,mix(np.broadcast_to(V3(.60,.11,.09),r.shape+(3,)),[.80,.27,.20],lay),medm);adm=sm(-.03,.03,d-e1-med);c=mix(c,mix(np.broadcast_to(V3(.80,.50,.28),r.shape+(3,)),[.90,.66,.42],n2),adm);Y=-.03*lay*medm-.05*n2*adm
            if sg<0:
                ct=cap+.0*x;core=sm(-.03,.03,d-ct[:,None]*(1-tear*np.exp(-((x-s.XR)/.5)**2))[:,None])*sm(.03,-.03,d-e1+.07)*sm(.30,.52,(h/(g+1e-6))[:,None]*g+(0 if g<1 else 0));cell=worley(Gx*2.6+40,r*2.6+40,5);lump=np.clip(1-cell[0]*1.25,0,1);cc=mix(np.broadcast_to(V3(.72,.36,.04),r.shape+(3,)),[.95,.68,.18],lump);cc=mix(cc,[1.,.90,.60],np.exp(-((n2-.62)/.05)**2)*.7);c=mix(c,cc,core);Y=Y*(1-core)-core*(.02+.16*lump);capm=sm(.03,-.03,d-ct[:,None])*sm(.25,.5,h[:,None]);c=mix(c,[.93,.70,.60],capm*.8);s.core=core
            Q[...,1]=Y;f=gridfaces(len(x),nz,sg>0);mesh(nme,Q,f,s.mf,c)
        ao=np.linspace(-math.pi/2,math.pi/2,70);G,A=np.meshgrid(x,ao,indexing='ij');w=np.clip(.5-.5*np.sin(A),0,1);ro=R[:,None]+.10+med+adv+rem[:,None]*w;mesh(s.pre+'o',np.stack([G,ro*np.cos(A),ro*np.sin(A)],-1),gridfaces(len(x),70,True),s.mf,np.broadcast_to(V3(.92,.74,.54),ro.shape+(3,)))
        s.Rv,s.bot=R,lb;return s
    def objs(s): return [bpy.data.objects[s.pre+q] for q in 'itbo']
    def span(s,x): return -np.interp(x,s.x,s.bot),np.interp(x,s.x,s.Rv)
class Flow:
    """red cells carried along an Artery. speed(x) is not needed: they keep their lane between the two walls"""
    def __init__(s,n=150,seed=1,L=11.,d=.50): g=np.random.default_rng(seed);s.n=n;s.p=g.uniform(0,1,n);s.q=g.uniform(-1,1,n);s.y=g.uniform(0,1,n);s.ax=g.normal(size=(n,3));s.L=L;s.r=RBC(n,'flow%d'%seed);s.d=d;s.sp=g.uniform(.8,1.15,n)
    def set(s,A,dist,stop=None,dens=1.,t=0.):
        """dist: how far the blood has moved (mm); stop: x where the clot blocks; cells pile up before it"""
        x=-s.L+((s.p*2*s.L+dist*s.sp)%(2*s.L));
        sz=np.full(s.n,s.d/7.8);
        if stop is not None:sz=sz*np.where(x>stop,0.,1.)
        lo,hi=A.span(x);m=.24;lo,hi=lo+m,hi-m;half=np.maximum((hi-lo)/2,.02);z=(lo+hi)/2+s.q*half;yy=np.sqrt(np.maximum(1-s.q**2,0))*half*1.;y=-.12+s.y*np.maximum(yy,0);sz=sz*(np.arange(s.n)<dens*s.n)*np.clip(np.minimum(x+s.L,s.L-x)*2,0,1);a=s.ax+np.stack([0*x,.4*np.sin(t+s.p*9),.4*np.cos(t*.8+s.q*9)],-1);s.r.set(np.stack([x,y,z],-1),a,size=np.maximum(sz,1e-5),thin=.55);s.x=x;return s
class Clot:
    """platelets, trapped red cells and fibrin threads that grow from the tear until they fill the vessel"""
    def __init__(s,A,n=950,seed=5,x0=-.7,x1=2.9):
        g=np.random.default_rng(seed);x=g.uniform(x0,x1,n*3);lo,hi=A.span(x);q=g.uniform(0,1,n*3);z=lo+(hi-lo)*q;hw=np.sqrt(np.maximum(1-(2*q-1)**2,0))*(hi-lo)/2;y=-.25+g.uniform(0,1,n*3)*np.maximum(hw,.1);src=V3(A.XR,0,float(A.span(A.XR)[0]));P=np.stack([x,y,z],1);d=np.linalg.norm((P-src)*V3(1.05,.55,.50),axis=1)+.15*g.normal(size=n*3);i=np.argsort(d)[:n];s.P=P[i];s.o=np.linspace(0,1,n);s.red=g.random(n)<.50*np.clip(s.o*1.4,0,1);s.src=src;s.g=g;v,f=ico(3);sp=1+.45*np.maximum(n3(v*2.2+4,1.,3,2)-.5,0)*3;s.pl=Swarm('plt',n,mat('pltm',rough=.32,coat=.5,sss=.15,attr=True),v*sp[:,None],f,col=True);c=mix(np.broadcast_to(V3(.80,.50,.26),(n,3)),[.90,.66,.40],g.random(n));s.c=c;s.rb=RBC(n,'clr');s.ax=g.normal(size=(n,3));s.M=rots(n,g);s.R=g.uniform(.13,.19,n);F=[];
        for j in range(300):
            a=s.P[g.integers(0,n)];k=np.argsort(np.linalg.norm(s.P-a,axis=1))[g.integers(8,70)];b=s.P[k];q=np.linspace(0,1,14)[:,None];F.append(a+(b-a)*q*1.25+V3(*g.normal(size=3)*.12)*np.sin(q*math.pi)+V3(0,-.22,0))
        s.F=F;s.Fo=np.array([np.min(np.linalg.norm(s.P-f[7],axis=1).argmin())/n for f in F]);s.fm=mat('fibm',(.97,.90,.74),.4,coat=.3,sss=.1)
    def set(s,k,t=0.,fib=None,fly=True,squash=0.,A=None):
        """k: how much has grown; fib: threads (default follows k); squash: pressed to the wall and washed away"""
        kk=np.clip((k*1.10-s.o)/.10,0,1);P=s.P.copy()
        if fly:P=P+((1-kk)**2)[:,None]*(V3(-2.6,-.3,.4)+.5*np.sin(s.P*7))
        e=kk*(1-squash);r=s.R*np.where(kk>0,.35+.65*kk,0)*(1-squash);s.pl.set(P,np.where(s.red,1e-5,np.maximum(r,1e-5)),s.M,s.c);s.rb.set(P,s.ax,size=np.maximum(np.where(s.red,.50/7.8*(kk>0)*(1-squash),1e-5),1e-5),thin=.6);f=k if fib is None else fib;g=np.clip((f*1.1-s.Fo)/.1,0,1)*(1-squash);tubes('fib',[a if q>=1 else a[:1]+(a-a[:1])*max(q,1e-3) for a,q in zip(s.F,g)],[np.full(14,max(.026*q,1e-5)) for q in g],s.fm,6)
def stent(A,r,k=1.,x0=-4.2,x1=4.2,rings=13,waves=9,m=None):
    """metal mesh tube; r: its radius; only the half behind the cut (y>0) plus a little is kept so the inside stays visible"""
    P=[];X=np.linspace(x0,x1,rings);a=np.linspace(-.30,math.pi+.30,120);dx=(x1-x0)/(rings-1)
    for i,x in enumerate(X):P.append(np.stack([x+.36*dx*np.sin(a*waves*(1)+math.pi*(i%2)),r*np.sin(a)*1.,r*np.cos(a)],1))
    for i,x in enumerate(X[:-1]):
        for j in range(1,waves,2):
            b=(j+.5)*math.pi/waves+(.0 if i%2 else math.pi/waves);q=np.linspace(0,1,12);P.append(np.stack([x+dx*q,r*np.sin(b)*np.ones(12),r*np.cos(b)*np.ones(12)],1))
    c=A.cen if hasattr(A,'cen') else 0.;P=[p+V3(0,0,c) for p in P];return tubes('stent',P,[.050*k]*len(P),m or mat('stm',(.80,.84,.90),.20,metal=1.,coat=.3),8)
def balloon(A,r,x0=-3.9,x1=3.9,c=0.):
    x=np.linspace(x0-1.3,x1+1.3,120);q=sm(x0-1.1,x0,x)*sm(x1+1.1,x1,x);R=.13+(r-.13)*q;return mesh('ball',tubeverts(np.stack([x,0*x,0*x+c],1),R,64),np.concatenate([gridfaces(120,64),np.stack([np.arange(119)*64+63,np.arange(1,120)*64+63,np.arange(1,120)*64,np.arange(119)*64],1)]),glass('blm',(.45,.75,1.),.45,.55))
