"""Teeth for dental lectures. 1 unit = 1 mm. A lower first molar: x = front(-) to back(+) of the jaw, the cheek side faces the camera (-y), z up, crown/root border at z=0.
Sec = a cut through the molar, its two neighbours, gum and bone, drawn as one fine relief whose colours and depth follow the state of the tooth."""
from wet import *
from scipy.interpolate import PchipInterpolator as PI
from scipy.spatial import cKDTree
from skimage.measure import find_contours
from scipy.ndimage import gaussian_filter1d
_z=[-4,-2,0,2,4.4,6.3,7.6,9.5];RX=PI(_z,[4.3,4.45,4.7,5.3,5.62,5.25,4.7,4.1]);RY=PI(_z,[3.9,4.0,4.25,4.85,5.0,4.45,3.75,3.1])
CUSP=[(-2.75,-2.75,2.1),(.75,-3.0,1.9),(3.35,-1.7,1.6),(-2.6,2.75,2.3),(2.4,2.75,2.1),(-4.1,.0,1.25),(4.2,.6,1.2)]
CM=PI([-15,-13.6,-11,-8,-5,-2,0,1],[-3.05,-3.25,-3.75,-3.95,-3.45,-2.6,-2.1,-2.0]);CD=PI([-15,-13.2,-11,-8,-5,-2,0,1],[4.25,4.15,3.95,3.65,3.1,2.4,2.0,1.9])
AM,AD=-13.6,-13.2                                                                    # root tips
RM=PI([-15,-13,-10,-6,-3,0,3],[.75,.95,1.30,1.65,2.0,2.2,2.2]);RD=PI([-15,-13,-10,-6,-3,0,3],[.75,.95,1.30,1.65,2.0,2.2,2.2])
QM=PI([-2.5,-.4,.8],[0,1,1])
def top(x,y):
    h=5.35+sum(a*np.exp(-((x-cx)**2+(y-cy)**2)/(2*1.35**2)) for cx,cy,a in CUSP);g=lambda d,w:np.exp(-(d/w)**2)
    f=np.maximum(g(y+.25*np.sin(x*1.5),.22)*sm(4.0,3.0,np.abs(x)),np.maximum(g(x+.95+.12*np.sin(y*2),.20)*sm(.3,-.6,y),np.maximum(g(x-2.35-.25*(y+1),.2)*sm(.2,-.4,y),g(x+.05+.1*np.sin(y*2),.20)*sm(-.2,.5,y))));return h-.42*f
def crown(p,k=1.):
    x,y,z=p;rx,ry=RX(np.clip(z,-4,9.5)).astype(np.float32),RY(np.clip(z,-4,9.5)).astype(np.float32);q=((np.abs(x)/rx)**2.7+(np.abs(y)/ry)**2.7+1e-9)**(1/2.7);lat=(q-1)*np.minimum(rx,ry);return smax(smax(lat,(z-top(x,y))*.8,.75),-(z+3.0),.8)
def roots(p):
    x,y,z=p;o=None
    for C,R,a,(e1,e0) in((CM,RM,AM,(2.05,1.35)),(CD,RD,AD,(1.75,1.25))):
        zc=np.clip(z,-15,1);r=R(zc).astype(np.float32);e=e0+(e1-e0)*sm(-13,-5,z);cap=np.sqrt(np.clip((z-a)/1.7,1e-4,1));s=np.where(z>a,(np.sqrt((x-C(zc))**2+(y/e)**2)-r*cap),np.sqrt((x-C(a))**2+y**2+(z-a)**2));s=smax(s,z-1.5,.5);o=s if o is None else smin(o,s,.9)
    return o
def tooth(p): return smin(crown(p),roots(p),.9)
def rcan(z,side): return np.interp(z,[-13.8,-12.8,-8,-2,1],[.17,.24,.36,.56,.72])         # radius of a root canal
def pulp2(x,z,wide=0.):
    """2D distance to the pulp space (chamber, two horns, one canal in each root). wide: the shaping by the files"""
    b=boxf((x,0*x,z),(0,0,.75),(2.35,9,1.25),.75);h=np.minimum(seg((x,0*x,z),(-1.75,0,1.3),(-2.35,0,3.35),.62,.16),seg((x,0*x,z),(1.75,0,1.3),(2.35,0,3.25),.62,.16));d=smin(b,h,.35)
    for C,a in((CM,AM),(CD,AD)):
        zc=np.clip(z,a-.02,.9);dx=(C(zc+.05)-C(zc-.05))/.1;w=wide*np.interp(z,[a+.6,a+1.6,-1],[0,.16,.42]);c=np.abs(x-C(zc))/np.sqrt(1+dx**2)-rcan(z,0)-w;c=np.maximum(c,np.maximum(a-.05-z,z-.9));d=smin(d,c,.30)
    return d
def sdist(F,X,Z,h):
    """true distance to the outline F=0 (negative inside)"""
    P=np.concatenate(find_contours(F,0));P=np.c_[X[0,0]+P[:,0]*h,Z[0,0]+P[:,1]*h];P=np.concatenate([P[:-1]+(P[1:]-P[:-1])*k for k in(0,.34,.67)]) if len(P)<60000 else P
    ok=np.ones(len(P),bool);return np.sign(F)*cKDTree(P[ok]).query(np.c_[X.ravel(),Z.ravel()],workers=1,distance_upper_bound=6.)[0].clip(0,6.).reshape(X.shape)
gumtop=lambda X:1.05+1.9*np.exp(-((np.abs(np.abs(X)-11.3)-5.65)/.62)**2)+.10*np.sin(X*1.1)
WHITE=V3(.86,.82,.72);DENT=V3(.78,.56,.29)
class Sec:
    """set(state) with: decay 0..1, red (inflammation) 0..1, dead 0..1, pus 0..1, open 0..1 (drilled opening), wide 0..1 (canals shaped), and height levels:
    clean_m / clean_d = the canals are empty above this z; gone = the chamber is empty; gp_m / gp_d = root filling present below this z; fill 0..1 = filling in the crown; bleach = fluid level"""
    def __init__(s,lo=(-15.5,-20.),hi=(15.5,9.6),h=.055,name='sec'):
        s.name=name;s.h=h;x=np.arange(lo[0],hi[0],h);z=np.arange(lo[1],hi[1],h);s.X,s.Z=X,Z=np.meshgrid(x,z,indexing='ij');Y=0*X;s.nx,s.nz=X.shape
        o=tooth((X,Y,Z));nb=np.minimum(tooth((-(X+11.35),Y,Z)),tooth((X-11.2,Y,Z*1.02)));wd=max(abs(lo[0]),hi[0])>16;nb=np.minimum(nb,np.minimum(tooth((X+22.6,Y,Z*1.03)),tooth((-(X-22.4),Y,Z)))) if wd else nb;s.o=sdist(o,X,Z,h);s.nb=sdist(nb,X,Z,h) if (nb<0).any() else nb;s.a=np.minimum(s.o,s.nb);Xn=np.where(X<0,-(X+11.35),X-11.2);Xn=np.where(X<-17,X+22.6,np.where(X>16.8,-(X-22.4),Xn));far=np.abs(X)>5.7;s.far=far;s.Xl=Xl=np.where(far,Xn,X)
        gt=gumtop(X);s.gt=gt;s.air=(s.a>0)&(Z>gt);s.gd=gt-Z
        # colours of the healthy parts
        th=2.05*sm(-.15,3.2,Z)+.03;s.en=(-s.a<th)&(Z>-.12)&(s.a<=0);e=np.clip(-s.a/th,0,1);n1=fbm(X*1.7+30,Z*1.7+30,3);n2=fbm(X*6+30,Z*6+30,5)
        C=np.broadcast_to(V3(.74,.52,.27),X.shape+(3,)).copy();s.pd=pulp2(Xl,Z);ang=np.arctan2(Z-1.,Xl*1.);ang2=np.where(Z<-1.5,Z*2.2+np.abs(Xl-np.where(Xl<0,CM(np.clip(Z,-15,1)),CD(np.clip(Z,-15,1))))*.9,ang*9);tub=.5+.5*np.sin(ang2*9+3*n1);C=mix(C,[.90,.72,.46],np.clip(.15+.55*tub*.6+.5*(n1-.4),0,1));C=mix(C,[.95,.80,.56],np.exp(-(s.pd/.35)**2)*.5)
        pr=.5+.5*np.sin(np.arctan2(Z-1.5,Xl)*75+4*n1);E=mix(np.broadcast_to(V3(.80,.79,.74),X.shape+(3,)),[.95,.95,.92],np.clip(.35*pr+.7*e+.3*(n1-.4),0,1));C=mix(C,E,sm(-.03,.03,th+s.a)*sm(-.18,-.05,Z));C=mix(C,[.62,.42,.20],np.exp(-((th+s.a)/.05)**2)*(Z>0)*.45)
        cem=(s.a>-.22)&(Z<-.1);C=mix(C,[.70,.50,.28],cem*.8)
        # around the teeth: ligament, bone, gum
        crest=-1.9+.9*np.exp(-((np.abs(np.abs(X)-11.3)-5.65)/.9)**2);s.pl=(s.a>0)&(s.a<.34)&(Z<crest+.4);fib=.5+.5*np.sin((Z*1.0+s.a*2.+.5*n1)*26);L=mix(np.broadcast_to(V3(.62,.15,.12),X.shape+(3,)),[.90,.55,.44],fib*.8)
        w1,w2=worley(X*1.25+40+.5*n1,Z*1.25+40,7);tr=w2-w1;cort=sm(-19.9,-20.3,Z+.25*np.sin(X*.5));s.hole=(1-cort)*sm(.17,.30,tr)*sm(.55,.85,s.a)*sm(-.35,-.95,Z-crest);B=mix(np.broadcast_to(V3(.88,.74,.52),X.shape+(3,)),[.95,.86,.68],n2);mar=mix(np.broadcast_to(V3(.40,.055,.04),X.shape+(3,)),[.74,.30,.12],np.clip((n2-.3)*2.2,0,1));B=mix(B,mar,s.hole);B=mix(B,[.93,.85,.68],np.exp(-((s.a-.46)/.10)**2)*.8)
        G=mix(np.broadcast_to(V3(.62,.17,.15),X.shape+(3,)),[.80,.34,.29],np.clip((n1-.3)*2.,0,1));G=mix(G,[.90,.52,.46],sm(.42,.10,np.minimum(s.gd,s.a+.0)));G=mix(G,[.52,.09,.09],np.exp(-((s.gd-.50)/.09)**2)*.35)
        k=sm(-.10,.10,Z-crest);O=mix(B,G,k);O=mix(O,L,s.pl*1.);C=np.where((s.a>0)[...,None],O,C);s.bone=(s.a>.34)&(Z<crest);s.crest=crest
        s.H=np.where(s.a>0,.38*s.hole*(1-k)-.05*k*(n1-.4)*4+.05*s.pl,.018*(tub-.5)*(~s.en));s.C0=C
        # inferior alveolar canal under the roots
        s.iz=-17.2+.25*np.sin(X*.22);q=np.abs(Z-s.iz);g=sm(1.25,1.12,q);s.C0=mix(s.C0,[.45,.12,.09],g);s.C0=mix(s.C0,[.95,.86,.68],np.exp(-((q-1.28)/.10)**2)*.9);s.H=s.H*(1-g)+g*np.sqrt(np.clip(1.25**2-q**2,0,None))*.9
        # pull the points just outside the free edge onto it, so the outline is smooth
        d=np.minimum(np.where(s.gd<0,-s.gd,1e3)*0+np.where(s.air,np.minimum(s.a,-s.gd),0),9);gx,gz=np.gradient(d,h);nr=(d>0)&(d<h*1.6);s.PX=X-np.where(nr,d*gx,0);s.PZ=Z-np.where(nr,d*gz,0);keep=(~s.air)|nr
        f=gridfaces(s.nx,s.nz);kf=keep.ravel()[f].all(1);hard=(s.a<=.0);hf=(hard&(s.pd>-.02)|(nr&(s.a<h*1.7))).ravel()[f].any(1);tf=(hard|(nr&(s.a<h*1.7))).ravel()[f].sum(1)>=2;s.fh=f[kf&tf];s.fs=f[kf&~tf]
        s.mh=wet('hardm',sss=.12,scale=.10,rough=.34,cap=0,cscale=2.,fine=16,bump=.10,bdist=.02,coat=.35,var=.06);s.ms=wet('softm',sss=.22,scale=.12,rough=.36,cap=.10,cscale=1.6,fine=9,bump=.30,bdist=.05,coat=.55,var=.14)
        s.nz2=n2;s.nz1=n1;s.idx=np.arange(X.size)
        s.dec=None
    def part(s,nm,f,m,P,C):
        o=bpy.data.objects.get(nm)
        if o is None: u=np.unique(f);r=np.zeros(P.shape[0],int);r[u]=np.arange(len(u));setattr(s,nm+'_u',u);return mesh(nm,P[u],r[f],m,C[u])
        u=getattr(s,nm+'_u');return mesh(nm,P[u],col=C[u])
    def lesion(s,q,rough=1.):
        """distance to the decay for progress q (0..1): narrow in enamel, wide in dentin"""
        X,Z=s.X,s.Z;n=.42*(s.nz1-.47)*2+.16*(s.nz2-.47)*2;z0=7.1;z1=z0-4.0*q;r=.25+1.5*sm(.25,.95,q);return np.minimum(seg((X,0*X,Z),(2.95,0,z0),(2.6,0,max(z1,5.0)),.20+.75*q,.18+.55*q),seg((X,0*X,Z),(2.7,0,max(min(z1+1.5,5.2),3.4)),(2.45,0,max(z1,3.1)),r*.75,r) if q>.3 else 9.)+n*(.25+q)*rough
    def access(s,q):
        """distance to the drilled opening, q = depth 0..1; it takes the decay with it"""
        X,Z=s.X,s.Z;zb=8.2-(8.2-.2)*q;w=1.95+.10*(Z-1);c=smax(np.abs(X-.25)-w,zb-Z,.35);return np.minimum(c,np.where(q>.55,s.lesion(1.,.12)-.62,9.)+max(0,(.75-q))*2.) if q>0 else X*0+9
    def set(s,decay=0.,red=0.,dead=0.,pus=0.,open=0.,wide=0.,clean_m=9.,clean_d=9.,gone=0.,gp_m=-99.,gp_d=-99.,fill=0.,bleach=-99.,t=0.,beat=0.,infl=0.,hl=None,hlk=0.,film=0.,pus_m=1.):
        X,Z=s.X,s.Z;C=s.C0.copy();H=s.H.copy();me=~s.far;pd=pulp2(s.Xl,Z,0.) if wide<=0 else np.where(me,pulp2(X,Z,wide),s.pd);inp=sm(.03,-.03,pd)*(s.a<=0)
        # decay: brown rot with a hole
        if decay>0:
            L=s.lesion(decay);k=sm(.35,-.25,L)*(s.o<=.12)*me*(1-sm(.75,1.,open)*(Z<6.2));C=mix(C,mix(np.broadcast_to(V3(.36,.17,.05),C.shape),[.10,.035,.012],np.clip((s.nz2-.25)*2,0,1)),k*.95);hole=sm(-.10,-.55,L)*(s.o<=.12)*me;H=H+hole*(1.1+.8*s.nz2)*sm(.15,.5,decay);C=mix(C,[.045,.018,.008],hole*.75)
        # pulp tissue
        side=np.where(X<0,0,1);r=np.where(Z<.0,rcan(Z,0),1.15);e=np.clip(-pd,0,None);bul=np.sqrt(np.clip(e*(2*r-e),0,None));up=Z>-.15;cl=np.where(X<0,clean_m,clean_d);pres=np.where(up,1-gone,sm(.12,-.12,Z-cl+.25*(s.nz2-.47)))*inp;pres=np.where(s.far,inp,pres)
        P=mix(np.broadcast_to(V3(.70,.16,.15),C.shape),[.92,.46,.40],np.clip((s.nz1-.3)*2,0,1));P=mix(P,[.90,.02,.015],np.clip(red*(.8+.35*beat)*np.where(s.far,0,1),0,1)[...,None][...,0]);dk=mix(np.broadcast_to(V3(.20,.15,.10),C.shape),[.40,.33,.16],s.nz2);dz=np.clip((dead*1.35-.35*(s.nz1))*1.3,0,1)*(~s.far);P=mix(P,dk,np.clip(dz,0,1))
        W=mix(np.broadcast_to(V3(.72,.50,.26),C.shape),[.40,.22,.08],np.clip((s.nz2-.35)*1.6,0,1)*(1-.8*min(wide*1.3,1))+.15);W=W*(1-.55*np.clip(bul/1.2,0,1))[...,None]
        base=mix(W,P,pres);hp=np.where(pres>.5,-(.30+.20*infl)*bul*(1-.35*dz),bul*1.05);C=mix(C,base,inp);H=H*(1-inp)+hp*inp
        # drilled opening
        if open>0:
            A=s.access(open);k=sm(.03,-.03,A)*(s.o<=.12)*me*(Z>-.2);dA=np.clip(-A,0,None);w=2.2*np.sqrt(np.clip(1-(1-np.clip(dA/1.0,0,1))**2,0,1));wc=mix(np.broadcast_to(V3(.70,.49,.25),C.shape),[.84,.80,.70],s.en*1.)*(1-.62*np.clip(w/2.2,0,1))[...,None]
            keep=pres*(Z<2.6);kk=k*(1-keep);C=mix(C,wc,kk);H=H*(1-kk)+w*kk
            if fill>0: zf=.0+8.*fill;f=sm(.05,-.05,Z-zf)*np.maximum(k,inp*(Z>-.2))*me;C=mix(C,mix(np.broadcast_to(V3(.80,.80,.80),C.shape),[.93,.93,.94],s.nz1),f);H=H*(1-f)-.02*f
        # root filling
        for side_,g in((X<0,gp_m),(X>=0,gp_d)):
            if g>-20: f=inp*side_*me*sm(.05,-.05,Z-g)*(Z<.35)*(Z>-12.95);C=mix(C,mix(np.broadcast_to(V3(.92,.30,.17),C.shape),[.98,.86,.70],np.exp(-(pd/.07)**2)),f);H=H*(1-f)-.18*bul*f
        if bleach>-20: f=np.maximum(inp,(sm(.03,-.03,s.access(open)) if open>0 else 0)*(Z>-.2))*(1-pres)*me*(s.a<=0)*sm(.05,-.05,Z-bleach-.05*np.sin(X*4+6*t));C=mix(C,V3(.42,.78,.86)*(.75+.5*s.nz1)[...,None],f*.75);H=H*(1-f*.75)
        # infection at the root tips
        if pus>0:
            for (cx,cz),sz in(((CM(AM),AM-.5),.78*pus_m),((CD(AD),AD-.6),1.)):
                if sz<=0:continue
                D=np.hypot(X-cx,(Z-cz)*1.05)-2.75*sz*pus-.9*(s.nz1-.47)*pus;k=sm(.10,-.10,D)*(s.a>0);C=mix(C,mix(np.broadcast_to(V3(.70,.60,.16),C.shape),[.90,.82,.42],np.clip((s.nz2-.3)*2,0,1)),k);H=H*(1-k)-k*(.25+.25*np.sqrt(np.clip(-D,0,2)));rr=np.exp(-((D-.22)/.30)**2)*(s.a>0)*min(1,pus*3);C=mix(C,[.72,.02,.02],rr*(.75+.25*beat))
        if red>0 and pus<=0: rr=np.exp(-(np.clip(s.o,0,None)/.5)**2)*(s.o>0)*sm(-9,-13,Z);C=mix(C,[.80,.05,.04],rr*red*.5)
        if hl is not None and hlk>0:                                                  # teach one layer: the rest steps back
            m={'enamel':s.en&me,'dentin':(s.a<=0)&~s.en&(pd>0)&me,'pulp':(inp>.5)&me,'canal':(inp>.5)&me&(Z<-.1),'pdl':s.pl&(s.o<.36)}[hl];l=C.mean(-1,keepdims=True);C=C*(1-hlk*(~m)[...,None]*.72)+l*.10*hlk*(~m)[...,None];C=mix(C,np.clip(C*1.18+.03,0,1),m*hlk)
        Pt=np.stack([s.PX,H,s.PZ],-1).reshape(-1,3);C=C.reshape(-1,3);s.pres=pres;s.part(s.name+'h',s.fh,s.mh,Pt,C);s.part(s.name+'s',s.fs,s.ms,Pt,C);return s
class Vessels:
    """artery, vein and nerve that climb from the jaw canal into the pulp; and the big ones that run along the jaw"""
    def __init__(s,x0=-16,x1=16):
        s.main=[];x=np.linspace(x0,x1,90);iz=-17.2+.25*np.sin(x*.22)
        for dz,r,c in((.42,.34,(.70,.02,.02)),(-.55,.36,(.10,.14,.55)),(-.05,.44,(.95,.76,.22))):s.main.append((np.c_[x,np.full(90,.05),iz+dz+.05*np.sin(x*1.3+dz*9)],r,c))
        tubes('mainv',[m[0] for m in s.main],[m[1] for m in s.main],mat('vesm',rough=.28,coat=.7,sss=.1,attr=True),14,[m[2] for m in s.main]);s.P=[];s.c=[];s.r=[];rg=np.random.default_rng(4)
        for C,a,hx,sg in((CM,AM,-2.35,-1),(CD,AD,2.35,1)):
            for off,c,r,w in((-.40,(.78,.02,.02),.085,0.),(.38,(.10,.16,.62),.090,2.),(.02,(.98,.80,.25),.105,4.)):
                z=np.linspace(-17.1,-.2,120);x=np.interp(z,[-17.1,a-1.2,a-.2],[C(a)+sg*1.6,C(a)+.5*sg,C(a)]);x=np.where(z>a-.2,C(np.clip(z,a,1)),x);x=np.where(z<a+1.2,gaussian_filter1d(x,5,mode='nearest'),x)+off*np.where(z>a,rcan(z,0),.35)*1.25+.03*np.sin(z*3+w)
                q=np.linspace(0,1,40)[1:];xe=x[-1]+(hx*.95-x[-1])*q+.18*np.sin(q*5+w)*(1-q);ze=-.2+3.1*q;X_=np.r_[x,xe];Z_=np.r_[z,ze];Y_=-.10-.34*np.where(Z_>a,rcan(Z_,0),.3)-.16*sm(-1.5,.5,Z_);s.P.append(np.c_[X_,Y_,Z_]);s.c.append(c);s.r.append(np.full(len(X_),r)*(1-.35*np.r_[z*0,q]));main=s.P[-1]
                for j in range(4):                                                    # branches that climb to the roof of the chamber
                    k=122+int(j*6.5);d=V3(-sg*rg.uniform(.55,1.),0,rg.uniform(.35,.9));p=main[k].copy();b=[p.copy()]
                    for i in range(30): d=d+V3(rg.normal()*.20,0,rg.normal()*.20);d/=np.linalg.norm(d);p=p+d*rg.uniform(.055,.085);p[0]=np.clip(p[0],-2.0,2.0);p[2]=np.clip(p[2],-.2,1.78);b.append(p.copy())
                    b=gaussian_filter1d(np.array(b),1.8,axis=0,mode='nearest');s.P.append(b);s.c.append(c);s.r.append(np.linspace(r*.62,r*.18,31))
        s.m=mat('twigm',rough=.28,coat=.8,sss=.08,attr=True)
    def set(s,k=1.,clean_m=9.,clean_d=9.,gone=0.,squeeze=0.,dead=0.,fire=None,main=1.):
        """k: thickness; squeeze pinches the blood vessels; fire: phase of a nerve signal (None = off)"""
        R=[];C=[]
        for P,c,r in zip(s.P,s.c,s.r):
            z=P[:,2];cl=np.where(P[:,0]<0,clean_m,clean_d);on=np.where(z>-.15,1-gone,sm(.1,-.1,z-cl));on=np.where(z<-13.4,1.,on);nerve=c[0]>.9;q=r*k*on*(1 if nerve else 1-.62*squeeze*sm(-13.6,-12.5,z));R.append(np.maximum(q,1e-4))
            cc=np.broadcast_to(np.asarray(c,float),(len(z),3));cc=mix(cc,[.16,.12,.08],np.full(len(z),dead)*sm(-14.2,-13.2,z))
            if fire is not None and nerve: u=(3.5-z)/21;cc=mix(cc,[8.,5.5,1.2],np.exp(-((((u-fire)%1.+.5)%1.-.5)/.045)**2))
            C.append(cc)
        tubes('twigs',s.P,R,s.m,9,C);show(main>0,bpy.data.objects['mainv']);return s
class Back:
    """the half of the jaw block and teeth behind the cut"""
    def __init__(s,y1=8.,x=15.4,gum=True):
        s.m=wet('backgum',sss=.25,scale=.15,rough=.34,cap=.25,cscale=1.1,fine=7,bump=.30,bdist=.06,coat=.7,var=.18);s.e=mat('backen',(.90,.88,.82),.16,coat=.9,sss=.18,attr=True)
        def g(p):
            X,Y,Z=p;gt=gumtop(X);gt=gt-.035*np.clip(Y-3.6,0,9)**2.2;return np.maximum(smax(smax((Z-gt)*.8,-(Y-.03),.03),Y-y1,.6),-(tooth(p)+.12))
        if gum:
            v,f=iso(g,(-x,-.1,-.85),(x,y1+.3,4),.16);k=fbm(v[:,0]*.8+30,v[:,1]*.8+v[:,2]*.5+30,3);mesh('gumb',v,f,s.m,mix(np.broadcast_to(V3(.66,.20,.18),v.shape),[.86,.42,.37],np.clip((k-.3)*2,0,1)))
        for i,(sx,dx) in enumerate(((-1,-11.35),(1,11.2),(1,-22.6),(-1,22.4))[:4 if x>16 else 2]):
            v,f=iso(lambda p:smax(tooth(((p[0]-dx)*sx,p[1],p[2])),-(p[1]-.02),.02),(dx-6,-.05,-.6),(dx+6,5.6,8.6),.13);mesh('nbr%d'%i,v,f,s.e,s.col(v,dx))
    def col(s,v,dx=0): 
        g=top(np.clip(v[:,0]-dx,-6,6),v[:,1]);return mix(mix(np.broadcast_to(V3(.88,.85,.76),v.shape),[.80,.66,.42],sm(1.6,-.3,v[:,2])),[.62,.52,.36],np.exp(-((v[:,2]-5.2)/.5)**2)*.35)
    def crown(s,open=0.,decay=0.,fill=0.,h=.13):
        """the back half of the crown, with its drilled opening"""
        def f(p):
            X,Y,Z=p;q=tooth(p);d=np.maximum(smax(q,-(Y-.02),.02),-(q+.85))
            if decay>.3: d=smax(d,-(ell(p,(2.9,.2,7.0),(1.1*decay,1.5*decay,2.4*decay))),.12)
            if open>0 and fill<1: zb=8.2-8.0*open+8.*fill;c=smax(((np.abs(X-.25)/(1.95+.10*(Z-1)))**3+(np.abs(Y)/2.3)**3)**(1/3)*2-2,zb-Z,.2);d=smax(d,-c,.08)
            return d
        v,fc=iso(f,(-6.2,-.05,-.6),(6.2,5.6,8.8),h);C=s.col(v);ins=(tooth((v[:,0],v[:,1],v[:,2]))<-.12)&(v[:,1]>.03);C=mix(C,[.72,.50,.26],ins*sm(5.6,4.6,v[:,2]))
        if decay>.3 and open<=0:C=mix(C,[.10,.04,.015],np.maximum(ins*1.,sm(.9,.3,ell((v[:,0],v[:,1],v[:,2]),(2.9,.2,7.0),(1.1*decay,1.5*decay,2.4*decay)))))
        return blob('crownb',v,fc,s.e,C)
def bez(P,n=120,sg=.05):
    """smooth line through the points of a control polygon"""
    P=np.asarray(P,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,k[-1],n);return gaussian_filter1d(np.stack([PI(k,P[:,i])(u) for i in range(3)],-1),max(sg*n,.1),axis=0,mode='nearest')
# ---------- instruments: everything that goes down a canal bends along it ----------
def canalx(z,side):
    """x of a tool that comes in from above the crown and follows the front (0) or back (1) canal"""
    C=CD if side else CM;s=1 if side else -1;q=PI([-15,-13.3,-11,-8,-5,-2,-.6,1.2,4,8,14,40],[*[float(C(v)) for v in(-14.9,-13.3,-11,-8,-5,-2,-.6)],s*1.55,s*1.15,s*1.0,s*1.2,s*2.0]);return q(z)
def toolpath(tip,L,side,n=260,y=-.02): z=np.linspace(tip,tip+L,n);return np.stack([canalx(np.clip(z,-14.9,40),side),np.full(n,y)-.05*sm(2,8,z),z],-1)
def ring(P,th,R):
    t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];a=np.cross(t,V3(0,1,0));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(t,a);return (P[:,None]+R[...,None]*(np.cos(th)[...,None]*a[:,None]+np.sin(th)[...,None]*b[:,None])).reshape(-1,3)
class File:
    """a flexible nickel-titanium file with cutting edges, and its coloured handle"""
    def __init__(s,name='file',col=(.95,.62,.05),L=34.,r=(.10,.34)): s.n=name;s.L=L;s.r=r;s.m=mat('niti',(.55,.57,.60),.22,metal=1.);s.h=lathe(name+'h',[(0,0),(1.0,0),(1.15,.25),(1.15,1.4),(.95,1.7),(.95,2.6),(1.15,2.9),(1.15,5.2),(.9,5.6),(0,5.6)],mat(name+'hm',col,.35,coat=.6),48);s.st=lathe(name+'s',[(0,0),(.85,0),(.9,.1),(.9,.7),(.8,.8),(0,.8)],mat('stopm',(.85,.06,.05),.5),40)
    def set(s,tip,side,rot=0.,on=True,stop=None):
        P=toolpath(tip,s.L,side,420);u=np.linspace(0,s.L,420);R=np.interp(u,[0,.6,16,17,s.L],[.02,s.r[0],s.r[1],s.r[1]*.85,s.r[1]*.85]);th=np.linspace(0,TAU,20,endpoint=False)[None];cut=sm(17.,15.,u)[:,None];tw=u[:,None]*3.4+rot
        RR=R[:,None]*(1+cut*.24*np.cos(3*(th-tw)));o=mesh(s.n,ring(P,np.broadcast_to(th,RR.shape),RR),woodfaces(420,20),s.m);d=P[-1]-P[-40];d/=np.linalg.norm(d);q=Vector((0,0,1)).rotation_difference(Vector(d)).to_matrix().to_4x4();s.h.matrix_world=Matrix.Translation(P[-1])@q
        i=int(np.argmin(np.abs(P[:,2]-(9.2 if stop is None else stop))));d=P[i+4]-P[i-4];q=Vector((0,0,1)).rotation_difference(Vector(d/np.linalg.norm(d))).to_matrix().to_4x4();s.st.matrix_world=Matrix.Translation(P[i])@q;show(on,o,s.h,s.st);return s
def rod(name,tip,side,L,r0,r1,m,on=True,col=None,y=-.05,cut=99.):
    """tapered cone (paper point, gutta-percha, needle) along a canal; cut = nothing above this height"""
    P=toolpath(tip,L,side,200,y);P[:,2]=np.minimum(P[:,2],cut);u=np.linspace(0,1,200);R=(r0+(r1-r0)*u)*np.sqrt(np.clip(u*L/.25,0,1));R=np.where(tip+u*L>cut,1e-4,R);i=np.searchsorted(tip+u*L,cut);P[i:]=P[max(i-1,0)]
    o=mesh(name,ring(P,np.broadcast_to(np.linspace(0,TAU,18,endpoint=False)[None],(200,18)),np.broadcast_to(R[:,None],(200,18))),woodfaces(200,18),m);show(on,o);return o
class Drill:
    """high-speed handpiece with a round diamond bur; its tip is at the origin"""
    def __init__(s):
        me=mat('steelh',(.62,.64,.67),.20,metal=1.);s.e=bpy.data.objects.new('drill',None);link(s.e);b=[lathe('bur',[(0,0),(.45,.12),(.72,.45),(.72,.75),(.5,1.1),(.28,1.35),(.28,6.5),(0,6.5)],mat('diam',(.40,.38,.34),.55,metal=.8,bump=.8,bscale=9,bdist=.06),40),lathe('dhead',[(0,6),(1.6,6),(2.5,6.5),(2.7,7.2),(2.7,11.2),(2.4,12),(1.2,12.4),(0,12.4)],me,64)]
        c=lathe('dbody',[(0,0),(1.7,0),(1.9,1),(2.3,6),(2.9,14),(3.1,20),(2.9,21),(3.3,22),(3.3,46),(0,46)],me,64);c.matrix_world=Matrix.Translation((.6,1.2,9.4))@Matrix.Rotation(math.radians(78),4,V3(-.75,1.,0));sharp(c,30);s.bur=b[0]
        for o in b+[c]:o.parent=s.e
        s.a=b+[c]
    def set(s,tip,rot,on=True): s.e.matrix_world=Matrix.Translation(tuple(tip));s.bur.rotation_euler=(0,0,rot);show(on,*s.a);return s
class Row:
    """a whole piece of the lower jaw with five teeth, seen from outside. mode of the middle tooth: normal, open or prep (ground down for a crown)"""
    def __init__(s,x=26.,y1=8.,mode='normal',hole=True,half=0,h=.13):
        b=Back.__new__(Back);s.b=b;s.e=mat('backen',(.90,.88,.82),.16,coat=.9,sss=.18,attr=True);s.g=wet('backgum',sss=.25,scale=.15,rough=.34,cap=.25,cscale=1.1,fine=7,bump=.30,bdist=.06,coat=.7,var=.18);s.o=[]
        def g(p):
            X,Y,Z=p;q=np.clip(np.abs(Y)-3.4,0,9);gt=gumtop(X)*np.exp(-(np.abs(Y)/5.4)**6)+.9*(1-np.exp(-(np.abs(Y)/5.4)**6))-.075*q**2.05+.22*np.exp(-((np.abs(Y)-5.3)/.7)**2);d=smax((Z-gt)*.75,np.abs(Y)-y1,1.5);d=np.maximum(d,-(tooth(p)+.10));return d if not half else np.maximum(d,-half*Y+.03)
        v,f=iso(g,(-x,-y1-.3 if half>=0*1 and half!=1 else -.1,-8),(x,y1+.3 if half!=-1 else .1,4),.20);k=fbm(v[:,0]*.7+30,v[:,1]*.7+v[:,2]*.5+30,3);C=mix(np.broadcast_to(V3(.64,.19,.17),v.shape),[.88,.44,.39],np.clip((k-.3)*2,0,1));C=mix(C,[.90,.50,.45],sm(-.6,.8,v[:,2])*.5);s.gum=mesh('rgum%d'%half,v,f,s.g,C);s.o.append(s.gum)
        for i,(sx,dx) in enumerate(((1,0.),(-1,-11.35),(1,11.2),(1,-22.6),(-1,22.4))):
            if i==0 and mode=='none':continue
            def fn(p,i=i,sx=sx,dx=dx):
                q=((p[0]-dx)*sx,p[1],p[2]);d=tooth(q)
                if i==0 and mode=='prep': d=smax(d+1.05,smax(d,p[2]-1.7,.1)*0+q[2]-5.4,.5);d=np.minimum(d,smax(tooth(q),p[2]-1.55,.15))
                if i==0 and mode=='open': c=smax(((np.abs(p[0]-.25)/(1.95+.10*(p[2]-1)))**3+(np.abs(p[1])/2.3)**3)**(1/3)*2-2,.6-p[2],.3);d=smax(d,-c,.08)
                return d if not half else np.maximum(d,-half*p[1]+.02)
            v,f=iso(fn,(dx-6.1,-5.7,-1.2 if i or not half else -14.9),(dx+6.1,5.7,8.8),h);C=b.col(v,dx) if sx>0 else Back.col(b,v*[-1,1,1],-dx)
            if i==0 and mode=='open': ins=tooth((v[:,0],v[:,1],v[:,2]))<-.15;C=mix(C,[.72,.50,.26],ins*sm(5.7,4.6,v[:,2]));C=mix(C,[.30,.06,.05],ins*sm(1.3,.7,v[:,2]))
            if i==0 and mode=='prep': C=mix(C,[.86,.68,.42],sm(1.6,1.8,v[:,2]))
            s.o.append(mesh('rt%d_%d'%(i,half),v,f,s.e,C))
        s.t=s.o[1]
def damsheet(name,m,x=30.,y=22.,h=.22,back=False):
    """rubber sheet lying over the neighbours with the molar poking through its hole; returns f(k): k 0 = flat and high above, 1 = in place"""
    X,Y=np.meshgrid(np.arange(-x,x+h,h),np.arange(.05 if back else -y,y+h,h),indexing='ij');from scipy.ndimage import gaussian_filter
    N=np.full(X.shape,.2)
    for sx,dx in((-1,-11.35),(1,11.2),(1,-22.6),(-1,22.4)):
        x_=(X-dx)*sx;q=np.maximum(np.abs(x_)/5.7,np.abs(Y)/5.7)<1;N=np.where(q,np.maximum(N,top(np.clip(x_,-4.6,4.6),np.clip(Y,-3.9,3.9))),N)
    N=gaussian_filter(N,.8/h)+.95;r=((np.abs(X)/4.95)**2.7+(np.abs(Y)/4.55)**2.7)**(1/2.7);N=N*sm(1.0,1.5,r)+2.7*(1-sm(1.0,1.5,r));N=N-.012*np.clip(np.abs(Y)-6,0,99)**2+.05*np.sin(X*.7+Y*.3)*sm(1.5,3,r)
    F=gridfaces(*X.shape);keep=(r>=.93);R0=r
    def fr(k,open_=1.):
        """the hole is small at first (radius ~1.5) and stretches over the tooth"""
        s=np.clip(R0,1e-3,None);grow=.30+.70*open_;rr=np.where(s<4,.93+(s-.93)*1.,s);sc=np.where(s<4,(grow+(4-grow)*(np.clip(s,.93,4)-.93)/3.07)/np.clip(s,.93,4),1.);Z=N*k+(1-k)*(15.+.4*np.sin(X*.25)*np.cos(Y*.3));bulge=(1-open_)*3.0*np.exp(-(s/1.6)**2)*k;P=np.stack([X*sc,Y*(sc if not back else 1),Z+bulge],-1);return mesh(name,P,F[keep.ravel()[F].all(1)],m)
    return fr
class Bugs:
    """rod and round bacteria. set(points, size): each one wriggles around its place"""
    def __init__(s,n,seed=1,name='bug',size=.13,col=((.32,.62,.16),(.52,.70,.20),(.30,.50,.42))):
        r=np.random.default_rng(seed);s.n=n;v,f=ico(2);k=np.r_[v];rd=v*[1,.5,.5]+np.sign(v[:,:1])*[.55,0,0];s.a=Swarm(name+'a',n,mat(name+'m',rough=.34,coat=.6,sss=.15,attr=True),rd,f,col=True);s.sz=size*r.uniform(.6,1.15,n);s.p=r.uniform(0,TAU,(n,3));s.d=r.normal(size=(n,3))*[1,.35,1];s.c=np.asarray(col)[r.integers(0,len(col),n)]*r.uniform(.75,1.2,(n,1))
    def set(s,P,k=1.,t=0.,amp=.10,col=None,sc=None):
        w=np.stack([np.sin(2.1*t+s.p[:,0]),.4*np.sin(1.7*t+s.p[:,1]),np.cos(1.9*t+s.p[:,2])],-1)*amp;D=s.d+.5*np.stack([np.sin(1.5*t+s.p[:,1]),0*s.p[:,0],np.cos(1.3*t+s.p[:,0])],-1);s.a.set(np.asarray(P)+w,s.sz*np.broadcast_to(k,(s.n,)),rotto(D),s.c if col is None else col);return s
def canalpts(n,seed=3,zlo=-13.2,zhi=-.2,off=-.12,edge=False):
    """points inside both canals"""
    r=np.random.default_rng(seed);sd=r.integers(0,2,n);z=r.uniform(0,1,n)*np.where(sd,zhi-(zlo+.4),zhi-zlo)+np.where(sd,zlo+.4,zlo);u=r.uniform(-1,1,n) if not edge else np.sign(r.uniform(-1,1,n))*r.uniform(.8,.98,n);x=np.where(sd,CD(z),CM(z))+u*rcan(z,0)*.8;return np.stack([x,off+.0*x+.3*rcan(z,0)*(u**2),z],-1),sd
