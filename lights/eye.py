"""The eye up close (1 unit = 1 mm, looks towards -y) and the back of the eye cut open.
Real sizes: eyeball 24 mm, coloured part 11.8 mm, pupil about 2 mm in bright light and about 7 mm in the dark."""
from lights.cabin import *
R0,RI=12.,5.9
class Eye:
    def __init__(s,k=.55):
        world(top=(.05,.06,.09),low=(.01,.015,.03),k=k);s.bg=[q for q in sc.world.node_tree.nodes if q.type=='BACKGROUND'][1];s.key=light((-26,-44,34),(0,-10,0),1.,16,(1,.97,.92));s.fill=light((34,-30,-6),(0,-10,0),1.,24,(.55,.70,1.))
        # white of the eye with fine vessels, open where the coloured part sits
        a0=math.asin(5.75/R0);n,k_=150,300;T,P=np.meshgrid(np.linspace(a0,1.75,n),np.linspace(0,TAU,k_,endpoint=False),indexing='ij');U=np.stack([np.sin(T)*np.cos(P),-np.cos(T),np.sin(T)*np.sin(P)],-1);C=np.broadcast_to(V3(.86,.84,.81),U.shape).copy()
        vs=np.zeros(T.shape);r=np.random.default_rng(5)
        for q in range(46):
            c=r.choice([0,math.pi])+r.normal(0,.55);w=r.uniform(.006,.016);path=c+.10*np.sin(T*r.uniform(6,14)+q)+.05*np.sin(T*r.uniform(18,30)+2*q);vs=np.maximum(vs,np.exp(-((np.angle(np.exp(1j*(P-path)))*np.sin(T))/w)**2)*sm(r.uniform(.62,.95),1.35,T)*r.uniform(.4,1))
        C=mix(C,[.72,.10,.08],vs*.62);C=mix(C,[.80,.52,.46],sm(1.0,1.6,T)*.5);C=mix(C,[.30,.33,.36],sm(a0+.055,a0,T)*.75);mesh('scl',(U*R0).reshape(-1,3),woodf(n,k_)[:,::-1],mat('sclm',rough=.16,coat=.9,attr=True,sss=.0),C.reshape(-1,3))
        # coloured part: fibres run from the pupil edge to the rim, with a wavy ruff around the pupil
        s.n,s.k=110,720;u=np.linspace(0,1,s.n);s.u=u;s.a=np.linspace(0,TAU,s.k,endpoint=False);A,Q=np.meshgrid(s.a,u);c,d=np.cos(A),np.sin(A);f=fbm(c*21+50+Q*.8,d*21+50+Q*.8,3,4);g=fbm(c*52+90+Q*1.5,d*52+90,8,3);h=fbm(c*5+20,d*5+20+Q*2,11,3)
        col=mix(np.broadcast_to(V3(.05,.20,.30),A.shape+(3,)),[.30,.58,.66],np.clip((f-.34)*2.6,0,1));col=mix(col,[.74,.86,.84],np.clip((g-.52)*4,0,1)*.65);cr=.30+.05*(h-.5)+.03*np.sin(A*23);col=mix(col,[.62,.34,.08],sm(cr+.10,cr-.12,Q)*.80);col=mix(col,[.02,.05,.08],np.exp(-((Q-cr)/.02)**2)*.35);col=mix(col,[.012,.03,.05],sm(.80,1.,Q)*.92);col=mix(col,[.03,.012,.005],sm(.045,.0,Q));s.C=col.reshape(-1,3);s.rel=(.55*(f-.47)+.25*(g-.47)-.35*np.exp(-((Q-cr)/.04)**2))*sm(0,.08,Q)*sm(1,.9,Q)
        s.im=mat('irisn',rough=.40,coat=.25,attr=True);lathe('hole',[(0,0),(5.95,0)],glow('holem',(.002,.002,.004),1.,1.),64).matrix_world=Matrix.Translation((0,-8.6,0))@Matrix.Rotation(math.pi/2,4,'X')
        q=np.linspace(0,math.asin(5.95/7.8),30);co=lathe('corn',[(7.8*math.sin(x),7.8*math.cos(x)) for x in q],glass('corng',(.9,.97,1),.0,.36),120);co.matrix_world=Matrix.Translation((0,-5.35,0))@Matrix.Rotation(math.pi/2,4,'X');co.visible_shadow=False
        s.m=240;s.w=np.r_[np.linspace(0,1,8)*.0,np.linspace(0,1,75)**1.5*30.]
        s.skin=mat('lidsk',rough=.46,coat=.18,bump=.35,bscale=1.7,bdist=.12,attr=True);r=np.random.default_rng(3);s.lash=[(x,1,r.uniform(.8,1.12),r.normal(0,.10)) for x in np.linspace(-.86,.92,78)+r.normal(0,.008,78)]+[(x,-1,r.uniform(.75,1.1),r.normal(0,.12)) for x in np.linspace(-.72,.90,50)+r.normal(0,.01,50)]
        ball('cor0',(0,-3.2,0),(19,3.2,9),mat('cor0m',(.62,.22,.19),.35,coat=.6),4);ball('car',(-13.6,-7.6,-.7),(1.7,1.6,1.3),mat('carm',(.72,.28,.24),.2,coat=1.),4,.2,4,1.2);s.set(3.,1.)
    def edge(s,x,up,o):
        """height of the lid edge at x (-1..1)"""
        return (4.75*o*(1-np.abs(x-.06)**2.3)**.85-.35 if up else -5.35*(.45+.55*o)*(1-np.abs(x+.05)**2.5)**.9-.35)+.35*x
    def set(s,p,o=1.):
        """p: pupil radius in mm; o: how far the lids are open"""
        r=p+(5.95-p)*s.u;X=r[:,None]*np.cos(s.a);Zz=r[:,None]*np.sin(s.a);Y=-9.45-.62*(1-s.u[:,None])-1.0*s.rel;mesh('iri',np.stack([X,Y+0*X,Zz],-1).reshape(-1,3),woodf(s.n,s.k)[:,::-1],s.im,s.C)
        m=s.m;h=m//2;xs=np.cos(np.linspace(0,math.pi,h+1));xs=np.sign(xs)*np.abs(xs)**1.0;up=s.edge(np.clip(xs,-.9999,.9999),True,o);dn=s.edge(np.clip(xs[::-1],-.9999,.9999),False,o)
        ex=np.r_[xs[:-1],xs[::-1][:-1]]*14.3+.0;ez_=np.r_[up[:-1],dn[:-1]];E=np.stack([ex,ez_],1);isup=np.r_[np.ones(h,bool),np.zeros(h,bool)];n=E-V3(0,-.3)[None] if False else E-np.array([[0,-.3]]);n=n/np.array([[1.35,1.]]);n/=np.linalg.norm(n,axis=1)[:,None]
        for _ in range(6):n=(np.roll(n,1,0)+2*n+np.roll(n,-1,0))/4
        n/=np.linalg.norm(n,axis=1)[:,None];W=s.w;L=np.arange(len(W));P=E[None]+n[None]*W[:,None,None];rr=np.hypot(P[...,0],P[...,1]);ed=np.hypot(E[:,0],E[:,1]);base=np.sqrt(np.maximum(12.05**2-np.minimum(ed,11.8)**2,.0));lift=np.linspace(0,1,8)
        dome=np.sqrt(np.maximum(13.9**2-np.minimum(rr,13.7)**2,0));far=6.4+3.4*np.exp(-((P[...,1]-17)/6.)**2)*1.+.06*0*rr;k=sm(6.,15.5,rr);y=dome*(1-k)+np.maximum(far,dome)*k*1.+0;y=np.maximum(y,far*sm(9.,15.,rr))
        cre=np.where(isup[None],np.exp(-((W[:,None]-(5.6-2.2*(1-o)))/.55)**2)*sm(1.,.72,np.abs(E[:,0]/14.3))[None],0);y=y-1.0*cre+np.where(isup[None],.75*np.exp(-((W[:,None]-8.2)/1.9)**2),.45*np.exp(-((W[:,None]-6.5)/2.6)**2)-.35*np.exp(-((W[:,None]-10.)/1.1)**2))
        y[:8]=base[None]+(np.maximum(y[8],base+.2)-base)[None]*lift[:,None];V=np.stack([P[...,0],-y,P[...,1]],-1)
        if not hasattr(s,'lc'):
            q=fbm(P[...,0]*.35+50,P[...,1]*.35+50,4);C=mix(np.broadcast_to(V3(.80,.45,.31),V.shape),[.70,.33,.22],q);C=mix(C,[.80,.36,.30],np.exp(-(W[:,None]/2.2)**2)*np.ones((1,m))*.75);C=mix(C,[.50,.20,.13],np.clip(cre,0,1)*.55);C[:8]=[.86,.45,.38];s.lc=C.reshape(-1,3)
        mesh('lid',V.reshape(-1,3),woodf(len(W),m),s.skin,s.lc)
        T=[];R=[];u=np.linspace(0,1,9)
        for x,sg,l,j in s.lash:
            z=float(s.edge(np.float64(x),sg>0,o));e=V3(14.3*x,0,z);q=min(math.hypot(e[0],e[2]),11.8);e[1]=-math.sqrt(12.05**2-q*q)-1.55;e[2]+=sg*1.05;L_=(6.6 if sg>0 else 3.6)*l*(1-.35*abs(x));d=V3(.55*x+j,-1,.10*sg);T.append(e+d*(L_*.62*u)[:,None]+V3(.25*x,-.05,sg)*(L_*(.75 if sg>0 else .55)*u**1.9)[:,None]);R.append((.115 if sg>0 else .075)*(1-u)**.75+.008)
        tubes('lash',T,R,mat('lashn',(.025,.012,.007),.4,coat=.3),6)
    def lamp(s,k,sky=None):
        s.key.data.energy=float(lerp(2600,26000,k));s.fill.data.energy=float(lerp(2600,5200,k));s.bg.inputs[1].default_value=float(lerp(.16,.75,k) if sky is None else sky);s.key.data.color=tuple(lerp(V3(.55,.70,1.),V3(1,.97,.92),k))
class Retina:
    """block out of the back of the eye. From the bottom: vessels, brown layer, light-catching ends of the rods, inner parts, cell bodies. Light arrives from above.
    Rods are far more common than cones; their purple pigment fades in bright light and is rebuilt in the dark."""
    def __init__(s):
        world(top=(.05,.12,.30),low=(.01,.02,.08),k=.55);light((-14,-26,24),(0,0,4),5200,9,(1,.95,.90));light((22,-16,6),(0,0,3),1500,10,(1,.75,.60));light((0,24,22),(0,4,4),3600,10,(.65,.75,1.))
        r=np.random.default_rng(7);d=.98;ii,jj=np.meshgrid(np.arange(-24,25),np.arange(0,19),indexing='ij');X=(ii+.5*(jj%2))*d;Y=jj*d*.87+.5;P=np.stack([X.ravel(),Y.ravel()],1)+r.normal(0,.05,(X.size,2));n=s.n=len(P);s.P=P;cone=r.random(n)<.055;s.cone=cone;s.on=r.uniform(0,1,n)
        th=12;a=np.linspace(0,TAU,th,endpoint=False)
        def spin(pr):q=np.array([(R_*math.cos(b),R_*math.sin(b),z) for R_,z in pr for b in a]);return q,woodfaces_(len(pr),th)
        O=spin([(0,.10),(.36,.16),(.40,.4),(.40,4.5),(.36,4.7),(.10,4.8),(.10,5.0)]);I=spin([(.10,4.95),(.34,5.15),(.37,5.6),(.35,7.2),(.24,7.8),(.12,8.4),(.12,9.4),(.44,9.8),(.56,10.4),(.44,11.0),(.12,11.4),(.10,12.6),(.26,12.9),(.0,13.2)]);CO=spin([(0,1.6),(.12,1.7),(.36,4.2),(.38,4.7),(.10,4.8),(.10,5.0)]);CI=spin([(.10,4.95),(.42,5.2),(.52,5.9),(.46,7.4),(.26,8.0),(.14,8.5),(.14,8.8),(.52,9.2),(.62,9.8),(.5,10.4),(.12,10.8),(.12,12.6),(.34,12.9),(.0,13.2)])
        R_=P[~cone];K=P[cone];s.nr,s.nc=len(R_),len(K);m=mat('rodm',rough=.28,coat=.7,attr=True);m2=mat('inm',rough=.32,coat=.6,attr=True);s.O=Swarm('ro',s.nr,m,*O,col=True);jz=r.normal(0,.25,s.nr);s.R_=R_;s.jz=jz
        Swarm('ri',s.nr,m2,*I,col=True).set(np.c_[R_,0*jz],np.ones(s.nr),col=mix(np.broadcast_to(V3(.88,.62,.50),(s.nr,3)),[.70,.40,.38],r.random(s.nr)));pal=np.array([(.10,.55,.25),(.80,.12,.10),(.10,.30,.85)]);cc=pal[r.choice(3,s.nc,p=[.33,.60,.07])];Swarm('co',s.nc,m2,*CO,col=True).set(np.c_[K,0*K[:,0]],np.ones(s.nc),col=cc);Swarm('ci',s.nc,m2,*CI,col=True).set(np.c_[K,0*K[:,0]],np.ones(s.nc),col=lerp(cc,V3(.85,.75,.62),.62))
        q=P[::2]*1.;g=Swarm('rpe',len(q),mat('rpem',(.20,.085,.035),.4,coat=.5,bump=.3,bscale=3,bdist=.05),sub=2);g.set(np.c_[q,0*q[:,0]-.75],np.c_[0*q[:,0]+.95,0*q[:,0]+.95,0*q[:,0]+.80])
        put(rbox('bru',(50,18,.35),.1,mat('brum',(.75,.55,.42),.5)),(0,8.8,-1.7));T=[];R=[];u=np.linspace(-26,26,70)
        for i in range(12):T.append(np.stack([u,0*u+.7+1.45*(i%6)*1.+.4*np.sin(u*.5+i),-3.2-1.7*(i//6)+.35*np.sin(u*.4+2*i)],1));R.append(np.full(70,.80))
        tubes('chv',T,R,mat('chvm',(.62,.05,.04),.25,coat=.8),16);put(rbox('chb',(56,17,6),.3,mat('chbm',(.30,.06,.05),.6)),(0,10.5,-4.6))
        w=s.ph=Swarm('phot',70,glow('photm',(.75,.85,1.),2.6,1.),sub=1);w.o.visible_shadow=False;s.q=r.uniform(0,1,(70,3))
    def set(s,t,k,light_=0.):
        """k: 0 = bleached by bright light, 1 = pigment rebuilt; light_: how many bits of light rain down"""
        on=s.on[~s.cone];g=np.clip((k*1.25-on)/.25,0,1);g=g*g*(3-2*g);pul=.5+.5*np.sin(5*t+on*30);C=mix(np.broadcast_to(V3(.80,.72,.56),(s.nr,3)),[.34,.022,.11],g);C=C+(g*(1-g)*4*.9)[:,None]*V3(1.,.42,.75)+(g*.05*pul)[:,None]*V3(1,.2,.4);s.O.set(np.c_[s.R_,0*s.jz],np.ones(s.nr),col=C)
        f=(s.q[:,2]+t*1.3)%1;s.ph.set(np.c_[(s.q[:,0]-.5)*30,.3+s.q[:,1]*10-1.5,22-19*f],np.c_[0*f+.07,0*f+.07,0*f+.55]*light_+1e-4)
def woodfaces_(n,k): i=np.arange(n*k).reshape(n,k);j=np.roll(i,-1,1);return np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
