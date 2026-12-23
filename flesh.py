"""Skin block and living cells. 1 unit = about 1 mm. The cut face is at y=0 and looks towards -y; the skin surface is at z=0."""
from kit import *
def layers(u,dep,derm=2.75,epi=.13,seed=0):
    """colour and relief of a cut through skin: u = position along the cut, dep = depth under the surface"""
    X=u+seed*7.3;Z0=0*X
    rete=epi*(1+.31*np.sin(X*17+3*fbm(X*2,Z0,2)))+.03*vnoise(X*9,Z0,4);fatline=derm+.28*(fbm(X*.9,Z0,6)-.5)*2
    wx=dep+.22*np.sin(X*2.1+4*fbm(X*.7,dep*.9,8))+.25*fbm(X*1.1,dep*1.3,9);fib=(1-np.abs(2*fbm(X*1.3,wx*11,12,3)/.875-1))**5;fib=fib*sm(.25,.6,dep)+.25*(1-sm(.25,.6,dep))
    C=mix(np.broadcast_to(V3(.74,.33,.27),X.shape+(3,)),[.86,.52,.42],fbm(X*1.5,dep*5,41));C=mix(C,[.90,.62,.52],fib*.6);H=.045*fib+.02*(fbm(X*6,dep*14,44)-.5)
    f1,f2=worley(X*2.1,dep*2.5,51);g1,g2=worley(X*7,dep*7,53);fat=mix(np.broadcast_to(V3(.90,.58,.16),X.shape+(3,)),[.98,.76,.33],np.clip(1-g1*1.1,0,1));fat=mix(fat,[.93,.66,.42],np.exp(-((f2-f1)/.10)**2)*.6)
    fm=sm(-.05,.05,dep-fatline);C=mix(C,fat,fm);H=H*(1-fm)+fm*(.26*np.clip(1-f1**2*1.3,0,1)+.07*np.sqrt(np.clip(1-(g1*1.15)**2,0,1)))
    em=1-sm(-.012,.012,dep-rete);C=mix(C,[.60,.20,.20],em);C=mix(C,[.42,.11,.13],em*np.exp(-((dep-rete)/.03)**2)*.7);C=mix(C,[.88,.60,.44],1-sm(.02,.035,dep));return C,H*sm(0,.12,dep)
def surface(X,Y):
    """colour and relief of the skin's outside: fine criss-cross lines and blotches"""
    d1,d2=worley(X*3.4+.9*fbm(X*2,Y*2,3),Y*3.4+.9*fbm(X*2,Y*2,9),5);L=np.exp(-((d2-d1)/.16)**2);e1,e2=worley(X*6,Y*6,15);L2=np.exp(-((e2-e1)/.12)**2);ed=sm(0,.06,Y)
    C=np.broadcast_to(V3(.72,.36,.235),X.shape+(3,));C=mix(C,[.80,.47,.33],fbm(X*.8,Y*.8,31)*.9);C=mix(C,[.62,.26,.17],L*.13);return C,-(.007*L+.005*L2)*ed+.05*(fbm(X*.6,Y*.6,21)-.5)*ed
SKIN=lambda:mat('skin',rough=.42,coat=.18,bump=.22,bscale=16,attr=True)
CUTM=lambda:mat('cut',rough=.38,coat=.4,bump=.2,bscale=30,attr=True)
class Block:
    """a block of skin. split: depth of a cut at x=0 that runs along y up to length wlen (left and right halves can then move apart)"""
    def __init__(s,x=(-6,6),y1=8.,depth=5.2,split=None,wlen=99.,nx=520,ny=300,nz=300,derm=2.75,epi=.13,seed=0,name='b'):
        s.P=[];s.split=split;s.wlen=wlen
        for sd in((-1,1) if split else (0,)):
            a,b=(x if sd==0 else ((x[0],0.) if sd<0 else (0.,x[1])));k=nx if sd==0 else int(nx*(b-a)/(x[1]-x[0]));u=np.linspace(0,1,k)
            if sd: u=(u**1.35 if sd>0 else 1-(1-u)**1.35)                    # finer mesh next to the cut
            xs=a+(b-a)*u;X,Y=np.meshgrid(xs,np.linspace(0,1,ny)**1.4*y1,indexing='ij');C,Z=surface(X,Y);s.add(name+'top%d'%sd,np.stack([X,Y,Z],-1),gridfaces(k,ny),SKIN(),C,sd)
            X,D=np.meshgrid(xs,np.linspace(0,1,nz)**1.25*depth,indexing='ij');C,H=layers(X,D,derm,epi,seed);z=-D;s.add(name+'cut%d'%sd,np.stack([X,-H,z],-1),gridfaces(k,nz,True),CUTM(),C,sd)
            if sd:
                Y,D=np.meshgrid(np.linspace(0,1,160)**1.3*min(wlen,y1),np.linspace(0,1,170)*split,indexing='ij');C,H=layers(Y+31*sd,D,derm,epi,seed+3);C=mix(C,[.55,.05,.04],.45*sm(.05,.4,D)+.0*D);s.add(name+'wall%d'%sd,np.stack([-sd*H*.7*sm(0,.3,Y),Y,-D],-1),gridfaces(160,170,sd>0),mat('wall',rough=.22,coat=.9,bump=.25,bscale=20,attr=True),C,sd)
    def add(s,n,v,f,m,C,sd): v=v.reshape(-1,3).astype(float);mesh(n,v,f,m,C.reshape(-1,3));s.P.append((n,v,sd,C.reshape(-1,3).astype(np.float32)))
    def set(s,f,col=None):
        """f(points,side)->points moves the block; col(name,points,colours)->colours repaints it"""
        for n,v,sd,C in s.P: mesh(n,f(v,sd),col=None if col is None else col(n,v,C))
def gape(G,Dw,wlen=99.,reach=2.6,lift=0.):
    """deformation that opens a cut at x=0 by G (half width at the surface); lift raises the edges a little"""
    def f(v,sd):
        o=v.copy();d=np.clip(1+v[:,2]/Dw,0,1);k=np.exp(-np.abs(v[:,0])/reach)*np.clip(1-(np.maximum(v[:,1],0)/wlen)**4,0,1);o[:,0]+=sd*G*d**.75*k;o[:,2]+=lift*np.exp(-(v[:,0]/.55)**2)*np.exp(v[:,2]/.8)*np.clip(1-(np.maximum(v[:,1],0)/wlen)**4,0,1);return o
    return f
class Cells:
    """living cells: soft lumpy bodies that keep changing shape, with a darker nucleus showing on the side facing the camera"""
    def __init__(s,name,n,m,sub=3,seed=0,body=(.93,.86,.80),nuc=(.42,.16,.52),nr=.45,lobes=1,var=.10,taper=0.):
        v,f=ico(sub);r=np.random.default_rng(seed);s.v=v*np.c_[np.ones(len(v)),1-taper*np.abs(v[:,0])**1.4,1-taper*np.abs(v[:,0])**1.4];s.n=n;s.name=name;s.off=r.uniform(0,60,(n,3));k=len(v);C=[]
        for i in range(n):
            q=np.zeros(k)
            for j in range(lobes): d=V3(r.normal(0,.42 if lobes==1 else .55),-1,r.normal(0,.42 if lobes==1 else .55));d/=np.linalg.norm(d);q=np.maximum(q,sm(math.cos(nr/(1 if lobes==1 else 1.5))-.05,math.cos(nr/(1 if lobes==1 else 1.5))+.03,v@d))
            C.append(mix(np.broadcast_to(np.asarray(body)*(1+var*r.normal()),(k,3)),nuc,q))
        s.C=np.concatenate(C);s.f=np.concatenate([f+i*k for i in range(n)]);s.m=m;s.nq=None
    def set(s,C,R,M=None,t=0.,lump=.35,freq=1.7,sp=.5,col=None):
        R=np.asarray(R,float);R=np.repeat(R[:,None],3,1) if R.ndim==1 else R;p=s.v[None]*freq+s.off[:,None]+V3(0,t*sp,t*sp*.6);k=1+lump*(n3(p,1.,3,3)-.44);b=s.v[None]*k[...,None]*np.maximum(R,1e-5)[:,None]
        if M is not None:b=np.einsum('nij,nkj->nki',M,b)
        mesh(s.name,np.asarray(C)[:,None]+b,s.f,s.m,s.C if col is None else col);return s
CELLM=lambda n='cell':mat(n,rough=.28,coat=.7,bump=.18,bscale=5,bdist=.05,attr=True)
