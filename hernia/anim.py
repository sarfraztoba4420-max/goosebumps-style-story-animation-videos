"""Reel: what a hernia is and why a trapped one is an emergency. See kit.py for usage. 1 unit = about 1 cm in the cutaway (inside of the belly on top, skin at the bottom), 10 cm on the body"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from wet import *
from scipy.ndimage import gaussian_filter1d
_look=look
def look(*a,fstop=2.,**k): _look(*a,fstop=fstop*.075,**k)
CUT=[0,3.85,5.65,12.05,18.85,20.95,25.62,29.0,32.85,38.0]
def dark(top=(.20,.035,.03),low=(.022,.004,.006),k=.15,soft=.8): world(top=top,low=low,k=k,soft=soft)
def shake(t,f=60): return V3(math.sin(f*t),0,math.cos(.88*f*t))
# ---------- bowel ----------
PINK=V3(.74,.25,.19)
def gut(name,P,R,sides=72,col=PINK,side=1,seed=0,k=1.5,sick=None,dead=None):
    """a length of small bowel: soft folds, and straight vessels that wrap round it from the mesenteric side. sick/dead: 0..1 at every point"""
    P=np.asarray(P,float);n=len(P);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=s/s[-1]*gut.L.setdefault(name,s[-1]);S_,Q=np.meshgrid(s,np.linspace(0,TAU,sides,endpoint=False),indexing='ij');cq,sq=np.cos(Q),np.sin(Q)
    w=fbm(S_*.7+30,cq*1.1+20+sq*.6,seed,3)-.47;rr=np.asarray(R)[:,None]*(1+.035*np.sin(S_*3.1+2*w*4+cq)+.16*w);tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;a=np.cross(tg,V3(0,1,0));a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(tg,a)
    V=P[:,None]+rr[...,None]*(cq[...,None]*a[:,None]+sq[...,None]*b[:,None]);h=.5+.5*side*cq                       # h: 1 on the mesenteric side
    f=(S_*k+.35*(fbm(S_*1.3+9,h*3+9,seed+3,3)-.47)*2)%1.;wd=.030+.055*h**2;ves=np.exp(-((f-.5)/wd)**2)*sm(.12,.55,h);f2=(S_*k*2.6+.9*(fbm(S_*2+19,h*5+9,seed+5,3)-.47)*2)%1.;ves=np.maximum(ves,.6*np.exp(-((f2-.5)/.07)**2)*sm(.05,.3,h)*sm(.95,.6,h))
    C=mix(np.broadcast_to(np.asarray(col,float),V.shape),np.asarray(col)*[1.10,1.45,1.45],np.clip(.5+w*2.2,0,1)*.6);vc=np.broadcast_to(V3(.46,.02,.03),V.shape)
    if sick is not None: q=np.asarray(sick)[:,None]*np.clip(.85+w*1.2,0,1);C=mix(C,[.34,.030,.085],q);vc=mix(vc,[.12,.005,.05],q)
    if dead is not None: q=np.asarray(dead)[:,None]*np.clip(.90+w*1.6,0,1);C=mix(C,[.050,.026,.032],np.clip(q,0,1)*.95);C=mix(C,[.10,.10,.045],np.clip(w*4,0,1)*np.asarray(dead)[:,None]*.55);vc=mix(vc,[.01,.004,.008],q)
    C=mix(C,vc,ves*.85);return mesh(name,V,gridfaces(n,sides+1)%1 if False else GF(n,sides),wet('bowel',cap=.28,cscale=1.7,fine=5.5,sss=.38,scale=.16,coat=.85,bump=.30,bdist=.045,rough=.27),C)
gut.L={}
def GF(n,k): i=np.arange(n*k).reshape(n,k);j=np.roll(i,-1,1);return np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
def smoothpath(C,n=360,sg=.045):
    C=np.asarray(C,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];u=np.linspace(0,d[-1],n);P=np.stack([np.interp(u,d,C[:,i]) for i in range(3)],1);e0,e1=P[0],P[-1];return gaussian_filter1d(P,n*sg,axis=0,mode='nearest')
# ---------- the cutaway: coils above, muscle wall with a gap, fat and skin below ----------
HW=.95
class Belly:
    def __init__(s,skin=True,sx=12.):
        s.skin=skin;s.sx=sx;r=np.random.default_rng(4);s.rho=np.linspace(0,1,300);s.v=np.linspace(0,1,90);s.m=wet('wallm',cap=.18,cscale=.8,fine=6,sss=.25,scale=.10,bump=.35,bdist=.05,coat=.55);s.fm=wet('fatm',cap=.20,cscale=.7,fine=4.5,sss=.45,scale=.20,bump=.22,bdist=.05,coat=.5,var=.12)
        s.co=[]
        for i,(z,y,a,ph,R) in enumerate([(4.0,2.6,.5,0,1.25),(6.0,.9,.7,1.6,1.3),(8.4,1.7,.8,3.4,1.35),(10.8,.8,.7,.6,1.3),(6.9,4.3,.6,2.6,1.3),(13.2,1.6,.7,2.,1.3)]):
            x=np.linspace(-14,14,260);s.co.append((x,y+.5*np.sin(x*.5+ph),z+a*np.sin(x*.62+ph)+.25*np.sin(x*1.5+2*ph),R,i))
        X,Z=np.meshgrid(np.linspace(-20,20,240),np.linspace(-16,22,240),indexing='ij');f,_=worley(X*.55+20,Z*.55+20,6);h=fbm(X*.35+20,Z*.35+20,3);C=mix(np.broadcast_to(V3(.17,.026,.024),X.shape+(3,)),[.34,.13,.05],np.clip((h-.45)*3,0,1)*.6);mesh('backd',np.stack([X,7.5-1.6*h-.9*np.sqrt(np.clip(1-f**2,0,1)),Z],-1),gridfaces(240,240),wet('backm',cscale=.45,fine=2.2,cap=0,bdist=.10,coat=.15,rough=.5,sss=0),C)
    def wall(s,g,sag=0.,red=0.):
        """half of a round-lipped hole through the wall, plus the two cut faces. g: half width of the gap"""
        rho=s.rho;r=g+(s.sx-g)*rho**1.8;q=np.clip((r-g)/(HW*1.05),0,1);h=HW*np.sqrt(1-(1-q)**2)+1e-3;zb=lambda x:sag*np.exp(-(x/4.)**2)
        V_,R_=np.meshgrid(s.v,r,indexing='ij');H=np.broadcast_to(h,V_.shape);z=H*(1-2*V_);lay=z/HW
        def colour(x,lay,y,cut):
            f1=fbm(x*.55+40,lay*17+30+y,5,4);f2=fbm(x*3.2+10,lay*13+9+y,8,4);f=np.where(np.abs(lay-.02)<.30,f2,f1);C=mix(np.broadcast_to(V3(.30,.022,.022),x.shape+(3,)),[.68,.13,.10],np.clip((f-.25)*2.1,0,1))
            C=mix(C,[.86,.60,.48],np.exp(-((lay-.34)/.030)**2)*.75+np.exp(-((lay+.30)/.030)**2)*.75);C=mix(C,[.93,.80,.72],sm(-.70,-.78,lay));C=mix(C,[.88,.56,.26],sm(.74,.80,lay)*sm(.95,.90,lay));C=mix(C,[.90,.55,.48],sm(.93,.97,lay));return C,(f-.47)*.10*sm(-.75,-.65,lay)*sm(.8,.7,lay)
        fc=gridfaces(len(s.v),len(r));lip=np.exp(-((r-g)/.40)**2)[None]*np.ones_like(V_)
        for sg,nm in((-1,'wl'),(1,'wr')):
            C,b=colour(sg*R_+50,lay,0,1);C=mix(C,[.95,.82,.74],lip*.85);C=mix(C,[.62,.03,.03],lip*red);x=sg*R_;P=np.stack([x,-b,z+zb(x)],-1);mesh(nm,P,fc if sg<0 else fc[:,::-1],s.m,C)
        ph=np.linspace(0,math.pi,120);pr=np.r_[r[::-1][:-1],r];pz=np.r_[h[::-1][:-1],-h];PH,PR=np.meshgrid(ph,pr,indexing='ij');PZ=np.broadcast_to(pz,PR.shape);x=PR*np.cos(PH);y=PR*np.sin(PH)*.8;f=fbm(x*.6+40,y*5+30,7,4);C=mix(np.broadcast_to(V3(.62,.30,.24),x.shape+(3,)),[.95,.80,.70],np.clip((f-.25)*2,0,1));C=mix(C,[.90,.50,.42],sm(0,.4,PZ)*.6)
        lp=np.exp(-((PR-g)/.45)**2);C=mix(C,[.95,.80,.72],lp*.6);C=mix(C,[.62,.03,.03],lp*red);mesh('wring',np.stack([x,y,PZ+zb(x)+.05*(f-.47)*2],-1),gridfaces(120,len(pr)),s.m,C)
    def under(s,p,sw=0.,red=0.):
        """fat with a pocket for the loop, and skin that bulges"""
        nx,nv=420,260;p=float(np.clip((p-.28)/.72,0,1));X,V_=np.meshgrid(np.linspace(-s.sx,s.sx,nx),np.linspace(0,1,nv),indexing='ij');zs=-6.4-(1.5*p+.5*sw)*np.exp(-(X/3.6)**2);z0=-HW+.02;Z=z0+(zs-z0)*V_;dep=Z-zs
        cz=-HW-(2.35+.25*sw)*p;rx,rz=(2.95+.75*sw)*max(p,.02)**.6,(2.55+.45*sw)*max(p,.02);e=np.sqrt((X/rx)**2+((Z-cz)/rz)**2);e=np.minimum(e,np.sqrt((X/1.5)**2+(np.clip(-HW-1.-Z,0,None)/.8)**2)+(1-p)*3);pk=sm(1.06,.80,e)*min(p*3,1)
        f,_=worley(X*1.05+30,Z*1.05+30,21);dm=np.sqrt(np.clip(1-f**2,0,1));w=fbm(X*1.4+9,Z*1.4+9,3);C=mix(np.broadcast_to(V3(.62,.27,.05),X.shape+(3,)),[.95,.64,.22],np.clip(dm*.9+(w-.45),0,1));sk=sm(.62,.50,dep+.10*(w-.47));C=mix(C,[.88,.50,.42],sk);C=mix(C,[.60,.27,.17],sm(.13,.09,dep))
        C=mix(C,[.80,.36,.32],pk);C=mix(C,[.96,.74,.66],np.exp(-((e-1.0)/.055)**2)*min(p*3,1)*.9);C=mix(C,[.60,.05,.05],red*np.exp(-((e-1.05)/.35)**2)*.75);Y=2.3*pk-.28*dm*(1-pk)*(1-sk);mesh('fat',np.stack([X,Y,Z],-1),gridfaces(nx,nv),s.fm,C)
        yy=np.linspace(0,7,60);X2,Y2=np.meshgrid(np.linspace(-s.sx,s.sx,nx),yy,indexing='ij');mesh('skinb',np.stack([X2,Y2,-6.4-(1.5*p+.5*sw)*np.exp(-(X2/3.6)**2-(Y2/3.6)**2)],-1),gridfaces(nx,60),mat('skb',rough=.45,coat=.25,sss=.2,bump=.15,bscale=6,bdist=.02,attr=True),np.broadcast_to(V3(.66,.34,.22),X2.shape+(3,)))
    def loop(s,p,sw=0.,tight=0.,t=0.,sick=0.,dead=0.):
        """the loop of bowel: p 0 = resting on the wall, 1 = hanging through the gap; sw: swollen; tight: neck squeezed"""
        nk=lerp(.80,.60,tight);zb=-HW-3.35-.35*sw;w=1.62+.42*sw;top=2.45
        dn=np.array([(-14,.9,3.6),(-8,.6,2.9),(-4.2,.2,2.75),(-1.6,0,2.35),(-nk,0,1.0),(-nk,0,-1.0),(-w,0,-2.3),(-w-.05,0,-3.35),(-w*.55,0,zb),(0,0,zb-.18)]);u0=np.array([(-14,.9,3.6),(-8,.6,2.9),(-5.2,.2,2.6),(-3.6,0,2.35),(-2.6,0,2.25),(-1.9,0,2.2),(-1.3,0,2.15),(-.8,0,2.12),(-.4,0,2.1),(0,0,2.1)])
        q=lerp(u0,dn,p);q=np.concatenate([q,(q*[-1,1,1])[::-1][1:]]);P=smoothpath(q,520,.016+.02*(1-p));P[:,2]+=.03*np.sin(P[:,0]*1.2+2*t)
        z=P[:,2];mid=np.abs(np.linspace(-1,1,len(P)))<.62;nek=np.exp(-((z)/1.15)**4)*mid*p;R=1.0+.06*np.sin(np.arange(520)*.045-2.2*t);below=sm(-.6,-1.7,z)*mid;R=R*(1+.36*sw*below);R=R*(1-nek)+lerp(.52,.27,tight)*nek
        s.P=P;s.R=R;s.below=below;gut('loop',P,R,84,side=s.side,seed=2,sick=sick*sm(-.2,-1.0,z)*mid,dead=dead*sm(-.2,-1.0,z)*mid);return P,R
    side=1
    def mes(s,p,sick=0.,dead=0.,va=1.,vv=1.,bulge=0.,flowA=0.,flowV=0.,t=0.):
        """the mesentery between the two limbs with its artery (red) and vein (blue). va, vv: how open they are in the neck; flow: how far the blood has moved"""
        P,R=s.P,s.R;n=len(P);i0=int(n*.27);I=np.linspace(i0,n//2-1,90).astype(int);L,Q=P[I],P[n-1-I];u=np.linspace(-1,1,50);T=.5*(L[:,None]*(1-u)[None,:,None]+Q[:,None]*(1+u)[None,:,None]);zz=T[...,2];X=T[...,0]
        w,_=worley(X*1.5+30,zz*1.5+30,8);C=mix(np.broadcast_to(V3(.70,.32,.09),X.shape+(3,)),[.95,.62,.28],np.sqrt(np.clip(1-w**2,0,1)));k=sm(-.4,-1.2,zz);C=mix(C,[.40,.06,.10],k*sick*.8);C=mix(C,[.07,.03,.03],k*dead*.9);T=T.copy();T[...,0]*=sm(.12,.5,np.array(p));T[...,1]=-.10-.10*np.sqrt(np.clip(1-w**2,0,1));mesh('mesn',T,gridfaces(90,50),s.fm,C)
        zt,zl=2.6 if p>.5 else 2.0,P[n//2,2]+R[n//2]*1.02
        pa,ra,ca,pv,rv,cv=[],[],[],[],[],[]
        def tr(x,o): z=np.linspace(4.0,zl+.35,80);return np.stack([x*(1+.5*np.sin(z*1.1+o)*sm(-1,-2,z)),np.full(80,-.40),z],1)
        A_,V_=tr(-.13,0),tr(.15,1.2)
        def add(pp,rr,base,neck,out): z=pp[:,2];q=np.exp(-(z/.95)**4);sw=(1+bulge*sm(-.7,-1.4,z))*float(sm(.15,.5,np.array(p)));out[0].append(pp);out[1].append(np.maximum(base*sw*(1-q*(1-neck))*np.sqrt(sm(4.0,3.0,z)),.004))
        oa,ov=(pa,ra),(pv,rv);add(A_,0,np.linspace(.105,.05,80),va,oa);add(V_,0,np.linspace(.135,.06,80),vv,ov)
        for j,f in enumerate((.34,.50,.66,.82)):
            zc=lerp(-1.0,zl+.4,f)
            for sg in(-1,1):
                tgt=I[int(lerp(48,86,f))];e=P[tgt] if sg<0 else P[n-1-tgt];c=np.array([0,-.40,e[2]]);e=e+(c-e)*0;d=c-e;d/=np.linalg.norm(d);e=e+d*R[tgt]*.55+V3(0,-R[tgt]*.75,0)
                for T_,o,b,dx in((A_,oa,.050,0.),(V_,ov,.066,.13)):
                    k0=np.argmin(np.abs(T_[:,2]-(e[2]+.55+dx)));a=T_[k0];m_=(a+e)/2+V3(0,-.10,.16);q=np.linspace(0,1,40)[:,None];pp=(1-q)**2*a+2*q*(1-q)*m_+q*q*(e+V3(0,0,dx));o[0].append(pp);o[1].append(np.linspace(b,b*.35,40)*(1+(bulge*.8 if o is ov else 0))*float(sm(.15,.5,np.array(p)))+1e-4)
        ac=mix(np.broadcast_to(V3(.78,.03,.025),(1,3)),[.10,.015,.02],np.array([dead]))[0];vc=mix(np.broadcast_to(V3(.07,.09,.42),(1,3)),[.03,.012,.05],np.array([dead]))[0]
        m=mat('vesm',rough=.22,coat=.8,sss=.12,attr=True);tubes('mart',pa,ra,m,14,[ac]*len(pa));tubes('mvei',pv,rv,m,14,[vc]*len(pv))
        for nm,PP,RR,fl,col,k in(('ba',pa,ra,flowA,(1.,.42,.26),1),('bv',pv,rv,-flowV,(.35,.62,1.),1)):       # bright beads: blood on the move
            C_,S_=[],[]
            for j,(pp,rr) in enumerate(zip(PP,RR)):
                m_=13 if j==0 else 2
                for i in range(m_): h=((i+.37*j)/m_+fl*(1. if j==0 else 2.2)/ (1 if j==0 else 1))%1.;x=h*(len(pp)-1);a=int(x);b=min(a+1,len(pp)-1);c=pp[a]*(1-x+a)+pp[b]*(x-a);r_=rr[a];C_.append(c+V3(0,-r_*.95,0));S_.append(min(r_*.42,.045)*sm(0,.06,h)*sm(1,.94,h)*(p>.02 or 0)*(1-dead))
            if not hasattr(s,nm):setattr(s,nm,Swarm(nm,len(C_),glow(nm+'m',col,1.5,.95),sub=2));
            o=getattr(s,nm);o.set(np.array(C_),np.maximum(np.array(S_),1e-5));o.o.visible_shadow=False
    def coils(s,t,push=0.):
        for x,y,z,R,i in s.co: gut('coil%d'%i,np.stack([x,y,z+.07*np.sin(x*.8+1.3*t+i)-push*(.5+.1*i)*np.exp(-(x/7)**2)],1),R*(1+.045*np.sin(x*1.1-2.0*t+i)),60,side=(-1)**i,seed=10+i,k=1.1,col=PINK*[.95,.92,.92])
def lamps(z=0.,k=1.): return [light((-8,-10,z+8),(0,0,z),1350*k,1.7,(1,.94,.86)),light((10,-3.5,z+2),(0,0,z),620*k,2.5,(1,.58,.38)),light((-8,-4,z-9),(0,0,z),260*k,3.5,(.58,.74,1))]
def D_():                                               # pressure pushes a loop through the gap
    dark();lamps(-1.);b=Belly();js=[12.20,12.86,13.70]
    def fr(t):
        k=sum(math.exp(-6*(t-a))*(t>a)*min(1,(t-a)*20) for a in js);q=S(14.75,16.55,t);p=.10*S(12.16,12.4,t)+.10*S(12.8,13.0,t)+.10*S(13.6,13.9,t)+.10*k*(t<14.8)+.70*q+.04*math.sin(9*(t-16.5))*math.exp(-4*(t-16.5))*(t>16.5);g=1.02+.38*S(.15,.6,p);b.wall(g,-.25*k-.18*q);b.under(p);b.coils(t,k*.8+.6*q);b.loop(p,0,0,t);b.mes(p,flowA=.16*(t-12),flowV=.16*(t-12))
        c=S(12.0,18.9,t);look(lerp((-4.0,-17.5,6.5),(2.6,-20.5,-1.5),c)+.10*k*shake(t),lerp((0,0,1.6),(0,0,-2.5),S(12.3,16.6,t)),50,t,.004,roll=lerp(-.10,.05,c),focus=(0,-.8,-.5),fstop=2.6)
    return fr
def E_():                                               # and slides back
    dark();lamps(-1.);b=Belly()
    def fr(t):
        p=1-S(19.35,20.45,t);b.wall(1.05+.35*S(.1,.6,p));b.under(p);b.coils(t,.6*p);b.loop(p,0,0,t);b.mes(p,flowA=.16*(t-12),flowV=.16*(t-12));q=S(18.8,21,t);look(lerp((3.6,-20.5,-3.5),(-1.5,-18.0,2.5),q),lerp((0,0,-2.4),(0,0,-.2),q),50,t,.004,roll=lerp(.06,-.05,q),focus=(0,-.8,-.5),fstop=2.6)
    return fr
def F_():                                               # trapped: the veins close first, the loop swells
    dark(top=(.24,.03,.03));lamps(-1.5);b=Belly();gl=light((0,-3.4,0),(0,0,0),0,.8,(1,.07,.03),'POINT')
    def fr(t):
        ti=S(21.3,22.5,t);vv=1-.93*S(22.4,23.4,t);sw=S(23.5,25.5,t);si=S(23.2,25.4,t)*.85;pu=.5+.5*math.sin(TAU*1.6*t);fv=.16*(min(t,22.6)-12)+.05*S(22.6,23.4,t);b.wall(1.38-.28*ti-.02*pu*ti,0,.75*ti);b.under(1,sw,.5*sw);b.coils(t,.6);b.loop(1,sw,ti,t*(1-.7*ti),si);b.mes(1,si,0,1-.35*ti,vv,1.0*sw+.5*S(22.8,23.6,t),.16*(t-12),fv);gl.data.energy=90*ti*(.5+.5*pu)*(1-sw*.5)
        c=S(20.9,22.6,t);d=S(23.2,25.7,t);look(lerp(lerp((-3.2,-17,-3.8),(1.0,-9.8,-.2),c),(3.0,-17.,-4.2),d),lerp(lerp((0,0,-2.),(0,0,-.75),c),(0,0,-2.7),d),50,t,.004,roll=lerp(lerp(-.08,.05,c),-.04,d),focus=(0,-.6,-.6 if d<.5 else -2),fstop=2.6)
    return fr
def G_():                                               # no blood: the tissue dies
    dark(top=(.14,.02,.03),low=(.012,.003,.006));L=lamps(-1.5,.92);b=Belly()
    def fr(t):
        de=S(26.3,28.7,t);fa=.16*(min(t,25.95)-12)+.05*S(25.95,26.6,t);b.wall(1.08,0,.75);b.under(1,1+.08*de,.6+.3*de);b.coils(t,.6);b.loop(1,1+.08*de,1,20,.85+.15*de,de);b.mes(1,.85,de,.65-.6*S(25.8,26.4,t),.07,1.5,fa,1.75);q=S(25.5,29.1,t);look(lerp((-1.6,-11.5,-1.6),(2.6,-16.0,-5.0),q),lerp((0,0,-1.5),(0,0,-3.0),q),50,t,.004,roll=lerp(.06,-.06,q),focus=(0,-1.,-2.5),fstop=2.6)
    return fr
def I_():                                               # repair: bowel back, mesh over the gap
    dark(top=(.10,.16,.20),low=(.012,.02,.03),k=.22);lamps(-1.,1.05);light((3,-9,-9),(0,0,-1),700,3,(.8,.92,1));b=Belly();n=34;m=mat('meshm',(.90,.94,.98),.35,coat=.5,sss=.1,emit=(.6,.8,1.),es=.10)
    x=np.linspace(-4.6,4.6,n);y=np.linspace(-2.0,3.6,21);fine=np.linspace(0,1,120);wv=.045
    P0=[np.stack([-4.6+9.2*fine,np.full(120,v),wv*np.cos(np.pi*(n-1)*fine+np.pi*j)],1) for j,v in enumerate(y)]+[np.stack([np.full(120,v),-2.0+5.6*fine,-wv*np.cos(np.pi*20*fine+np.pi*j)],1) for j,v in enumerate(x)]
    st=[(sx,sy) for sx in(-4.1,-2.6,2.6,4.1) for sy in(-1.3,.6)]
    def fr(t):
        p=1-S(33.85,35.15,t);g=1.05+.35*S(.1,.6,p)-.35*S(35.2,35.8,t);b.wall(g);b.coils(t,.6*p);b.loop(p,0,0,t);b.mes(p,flowA=.2*(t-32),flowV=.2*(t-32));a=S(35.45,36.45,t);on=t>35.3;Q=[]
        for q in P0:
            e=np.clip(a*1.7-(q[:,0]+4.6)/9.2*.7,0,1)[:,None];e=e*e*(3-2*e);z=-HW-.12;Q.append(q*[1,1,1]+np.stack([(1-e[:,0])*9.,-(1-e[:,0])*2.0,z-(1-e[:,0])*3.2+.10*np.sin(q[:,0]*2+7*t)*(1-e[:,0])],1))
        tubes('mesh',Q,[np.full(120,.034)]*len(Q),m,6);show(on,bpy.data.objects['mesh'])
        for i,(sx,sy) in enumerate(st): o=ball('st%d'%i,(sx,sy,-HW-.16),.10,mat('stm',(.12,.25,.75),.3,coat=.6),3);put(o,(sx,sy,-HW-.16),(0,0,0),max(spring(36.5+.05*i,t,.4,16),1e-3))
        c=S(32.8,35.2,t);d=S(35.1,37.6,t);look(lerp(lerp((-3.6,-20,-2.5),(-1.5,-18.5,-3.5),c),(3.4,-12.0,-13.5),d),lerp(lerp((0,0,-1.8),(0,0,-.4),c),(0,.6,-.6),d),50,t,.004,roll=lerp(-.06,.05,S(32.8,38,t)),focus=(0,-.8,-.8),fstop=2.8)
    return fr
# ---------- the muscle sheet from the front, with its natural opening ----------
def C_():
    dark();L=[light((-10,-7,9),(0,0,-1),1300,1.6,(1,.94,.86)),light((10,-3,2),(0,0,-2),700,3,(1,.62,.42)),light((-6,-5,-14),(0,0,-6),500,3,(.62,.76,1))];nx,nz=620,980;X,Z=np.meshgrid(np.linspace(-10,10,nx),np.linspace(-15,12,nz),indexing='ij');an=math.radians(-52);u=X*math.cos(an)+Z*math.sin(an);v=-X*math.sin(an)+Z*math.cos(an);vw=v+.5*(fbm(u*.12+9,v*.2+9,3)-.47)*2
    c0=V3(1.6,-7.0);du,dv=(X-c0[0])*math.cos(an)+(Z-c0[1])*math.sin(an),-(X-c0[0])*math.sin(an)+(Z-c0[1])*math.cos(an);tr=.95+.28*np.clip(du,-2.5,2.5);e=np.sqrt((du/2.3)**2+(dv/np.maximum(tr,.2))**2)
    bun,_=worley(vw*1.35+20,u*.10+20,5);b=np.sqrt(np.clip(1-(bun*1.05)**2,0,1));fi=fbm(u*.35+30,vw*9+30,7,4);ap=sm(-1.8,.6,X*.55-Z*.40-2.0+.9*(fbm(vw*1.6+9,u*.2+9,11)-.47)*2)                            # ap: where red muscle turns into the white tendon sheet
    C=mix(np.broadcast_to(V3(.26,.018,.018),X.shape+(3,)),[.70,.13,.095],np.clip(b*.6+(fi-.3)*1.2,0,1));W=mix(np.broadcast_to(V3(.62,.40,.34),X.shape+(3,)),[.96,.88,.82],np.clip((fi-.22)*2.2,0,1));C0=mix(C,W,ap);H=.55*b*(1-.8*ap)+.16*(fi-.47)*2
    k=wet('sheetm',cap=.22,cscale=.55,fine=5,sss=.28,scale=.12,bump=.35,bdist=.05,coat=.6);f=gridfaces(nx,nz)
    cord=smoothpath([(-2.6,3.0,-3.0),(-.6,2.4,-5.0),(1.2,.6,-6.8),(2.1,-.55,-8.3),(2.5,-.8,-10.5),(2.7,-.7,-16)],200,.05);gl=light((1.6,-2.5,-7),(1.6,1,-7),0,.6,(1,.55,.25),'POINT')
    def fr(t):
        br=.5+.5*math.sin(2.0*t);on=S(9.7,10.5,t);pr=.35*br*np.exp(-((X+1)/7)**2-((Z-1)/6)**2);op=lerp(.62,1.,S(9.6,10.9,t));ee=e/op;hole=sm(1.0,.72,ee);rim=np.exp(-((ee-1.08)/.13)**2);Y=.018*X**2-H-pr*1.2-.16*rim+3.0*hole;Cc=mix(C0,[.99,.92,.86],rim*.7);Cc=mix(Cc,[.10,.012,.012],hole);mesh('sheet',np.stack([X,Y,Z],-1),f,k,Cc)
        tubes('cord',[cord,cord+V3(.16,-.40,0)+.10*np.stack([np.sin(cord[:,2]*2),0*cord[:,2],0*cord[:,2]],1),cord+V3(-.22,-.36,0)],[np.full(200,.50),np.full(200,.10),np.full(200,.13)],wet('cordm',cap=.4,cscale=1.6,fine=7),24,[(.86,.52,.42),(.70,.04,.03),(.12,.10,.36)]);gl.data.energy=60*on*(.8+.2*math.sin(6*t))
        q=S(5.5,9.6,t);d=S(9.1,12.1,t);look(lerp(lerp((-7.5,-14.5,7.0),(-3.0,-17.,1.5),q),(3.6,-12.0,-9.2),d),lerp(lerp((-1.,0,1.5),(-.4,0,-.8),q),(1.5,0,-7.0),d),46,t,.004,roll=lerp(.14,-.06,S(5.5,12.1,t)),focus=(0,0,0) if d<.4 else (1.6,0,-7),fstop=3.)
    return fr
# ---------- the body ----------
GR=V3(-.98,-1.10,1.12);GB=V3(-.80,-1.0,.95)                                     # the groin lump on the body (patient's right side)
def solid(o):
    """the finished, smoothed points of an object as plain arrays"""
    d=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=d.to_mesh();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);n=np.empty_like(v);me.vertices.foreach_get('normal',n);f=[tuple(p.vertices) for p in me.polygons];d.to_mesh_clear();return v.reshape(-1,3).astype(float),n.reshape(-1,3).astype(float),f
def A_():                                               # hook: a lump in the groin that sinks away when lying down
    from people import Person,skincol,cloth
    world(top=(.10,.30,.42),low=(.012,.045,.075),k=.45,soft=.85);light((-7,-6,7),(0,0,1),620,1.6,(1,.94,.86));light((7,-2,4),(0,0,1),320,2.5,(1,.72,.52));light((-4,7,5),(0,0,1),700,4,(.55,.78,1))
    p=Person('pt',head=False,shirt=None,pants=(.05,.09,.16),shoes=None,chest=True,sub=3);bpy.context.view_layer.update();O=[]
    for o in [q for q in sc.objects if q.type=='MESH']: 
        v,n,f=solid(o);v=v+V3(0,0,p.h.V[np.unique(np.concatenate([np.asarray(q) for q,g in zip(p.h.F,p.h.G) if g=='body'])),2].min());O.append((o,v,n,f))
    B=[]
    for o,v,n,f in O:
        o.hide_render=True;C=None;a=o.data.color_attributes.get('Col');nm='S'+o.name
        w=v+0.;is_sh='pants' in o.name
        if is_sh:
            wb=cloth('shorts',(.03,.06,.13),(('plane',(0,0,.80),(0,0,1)),),.8,.3,60);bd=cloth('band',(.62,.66,.70),(('plane',(0,0,.80),(0,0,1)),('plane',(0,0,.62),(0,0,-1))),.7,.5,90);k=(v[:,2]>.4)&(v[:,2]<1.1);fb=[q for q in f if all(k[i] for i in q)];B.append(('band',v+n*.028,n,fb,None,bd))
        c=mix(np.broadcast_to(V3(.50,.245,.15),v.shape),[.38,.155,.09],np.clip((n3(v,2.2,3)-.35)*1.6,0,1)) if not is_sh else None;B.append((nm,v,n,f,c,wb if is_sh else mat('skA',rough=.50,coat=.10,sss=.15,bump=.22,bscale=26,bdist=.010,attr=True)))
    rbox('bed',(6.,18.,.5),.15,mat('bedm',(.72,.80,.84),.7)).location=(0,0,-1.95)
    def fr(t):
        k=S(1.05,2.25,t);u=1-S(1.55,2.75,t);u=u*(1+.05*math.sin(TAU*1.2*t));T=Matrix.Rotation(-math.pi/2*k,4,'X')
        for nm,v,n,f,c,m in B:
            d=np.linalg.norm((v-GR)*[1,.6,1],axis=1);h=.64*np.exp(-(d/.44)**2.5)*u;P=v+n*h[:,None]*.35+V3(0,-1,-.12)*h[:,None]*.75;o=mesh(nm,P,f,m,None if c is None else mix(c,[.62,.17,.11],np.exp(-(d/.5)**2)*u*.45));o.matrix_world=T
        bpy.data.objects['bed'].hide_render=t<1.15;bpy.data.objects['bed'].location=(0,0,-1.55-11*(1-S(1.1,2.25,t)))
        g=np.array(T.to_3x3())@GR;q=S(-.3,3.9,t);look(g+lerp((-3.2,-5.6,1.3),(-4.2,-5.2,4.6),k)*lerp(.95,1.12,q),g+V3(.35,.0,.15),50,t,.005,roll=lerp(-.07,.04,q),focus=tuple(g),fstop=9.)
    return fr
def holo(alarm=False):
    from human import Human
    world(top=(.03,.09,.18) if not alarm else (.16,.02,.02),low=(.003,.007,.022) if not alarm else (.018,.003,.005),k=.5,soft=.8);light((-8,-10,10),(0,0,2),800,2.2);light((8,-4,2),(0,0,2),420,3,(1,.8,.7));light((0,9,9),(0,0,3),2200,6,(.5,.75,1));h=Human('male','hb');P={'upperarm01.R':((0,1,0),14),'upperarm01.L':((0,1,0),-14)};o,mv=h.build('hb',[f for f,g in zip(h.F,h.G) if g=='body'],glow('hbm',(.25,.60,1.) if not alarm else (1.,.32,.25),.95,.75,edge=-1.9),None,2);mv(h.pose(P));o.visible_shadow=False
    r=np.random.default_rng(5);C=[]
    for z0,y0,am in((3.35,.05,1.0),(2.95,-.38,1.02),(2.55,.08,1.0),(2.15,-.46,.95),(1.80,-.02,.85),(1.45,-.48,.66),(1.16,-.18,.45)):
        x=np.linspace(-am,am,6)*(1 if len(C)%12==0 else -1);C+=[(q+r.uniform(-.07,.07),y0+r.uniform(-.16,.16),z0+r.uniform(-.17,.17)) for q in x]
    C+=[(-.62,-.62,1.0),(-.80,-.92,.90),(-.93,-1.0,.64),(-.76,-1.0,.52),(-.64,-.84,.76),(-.42,-.50,.86),(-.1,-.2,.80)];return smoothpath(C,1100,.0045)
def B_():                                               # what is inside: bowel
    P=holo();n=len(P)
    def fr(t):
        on=S(3.9,4.5,t);R=.205*(1+.07*np.sin(np.arange(n)*.10-7*t))*np.sqrt(sm(0,14,np.arange(n)+.3))*np.ones(n);gut('hg',P,R,28,seed=3,k=5);q=S(3.8,5.8,t);b=ball('hl',GB+V3(.02,-.0,-.22),.46*(1+.05*math.sin(9*t)),glow('hlm',(1.,.55,.15),1.2,.30,edge=-2.2),4);b.visible_shadow=False;look(lerp((-5.5,-12.5,3.4),(-2.6,-6.6,1.4),q),lerp((0,0,1.9),(-.45,-.3,1.15),q),50,t,.004,roll=lerp(-.05,.05,q))
    return fr
def H_():                                               # hard, painful, vomiting: emergency
    P=holo(True);n=len(P);u=np.linspace(0,1,n);d=np.linalg.norm(P-V3(-.80,-.98,.70),axis=1);k=sm(.60,.40,d);b=ball('hl',(0,0,0),1.,glow('hlm',(1.,.05,.02),1.8,.75,edge=-1.8),4);b.visible_shadow=False;rg=[ball('rg%d'%i,(0,0,0),1.,glow('rgm%d'%i,(1.,.10,.05),1.2,.5,edge=-3.),4) for i in range(3)]
    for o in rg:o.visible_shadow=False
    def fr(t):
        bt=(t-29.0)*1.6%1.;pu=math.exp(-5*bt);R=.205*(1+.12*k)*np.sqrt(sm(0,14,np.arange(n)+.3))*(1+.03*np.sin(np.arange(n)*.12-3*t));gut('hg',P,R,28,seed=3,k=5,sick=k,dead=k*.8);c=GB+V3(.02,-.0,-.22);put(b,tuple(c),(0,0,0),.50+.10*pu)
        for i,o in enumerate(rg): q=((t-29.)*.8+i/3)%1.;put(o,tuple(c),(0,0,0),.3+1.5*q);setalpha(o.data.materials[0],.55*(1-q)**1.5)
        q=S(28.9,33,t);look(lerp((-3.4,-7.6,1.6),(1.8,-12.5,3.2),q)+.05*pu*shake(t),lerp((-.55,0,1.0),(-.1,0,2.1),q),50,t,.004,roll=lerp(.07,-.05,q))
    return fr
if __name__=='__main__':run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_),CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4)
