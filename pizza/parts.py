"""Kitchen, pizza, cardboard box with a lid that opens and sags, and the little plastic table. 1 unit = 2 cm; the table top is z=0; people are built at 1 unit = 10 cm and enlarged five times (big)."""
from people import *
from props import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);K5=Matrix.Scale(5,4);H0=2.62
def bx(n,x,y,z,m,b=.05,rz=0.):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,rz));return o
def kitchen(k=1.):
    world(top=(.30,.42,.62),low=(.10,.10,.16),k=.50*k);light((-24,-30,44),(0,0,2),17000*k,11,(1,.93,.84));light((34,-14,22),(0,0,2),5500*k,14,(1,.84,.66));light((0,40,52),(0,6,4),9000*k,12,(.75,.86,1))
    U,V=np.meshgrid(np.linspace(-60,60,420),np.linspace(-26,36,240),indexing='ij');pl=np.floor((V+26)/7.8);g=fbm(U*.045+pl*7.3+20,V*.9+20,3,4);g2=vnoise(U*.35+pl*3+40,V*4.5+40,5);s=np.abs(((V+26)/7.8)%1-.5);C=mix(np.broadcast_to(V3(.42,.20,.085),U.shape+(3,)),[.20,.075,.026],sm(.40,.66,g));C=mix(C,[.55,.30,.14],sm(.6,.8,g2)*.35);C=mix(C,[.10,.035,.014],sm(.475,.495,s));mesh('top',np.stack([U,V,-.12*sm(.47,.5,s)-.02*g2],-1),gridfaces(420,240),mat('topm',rough=.34,coat=.45,bump=.1,bscale=8,bdist=.02,attr=True),C.reshape(-1,3))
    bx('edge',(-60,60),(-27,-26),(-3,.02),mat('edgem',(.26,.10,.04),.4,coat=.4),.3)
    cab=mat('cab',(.035,.10,.24),.42,coat=.35);cr=mat('crm',(.86,.76,.60),.55);br=mat('brass',(.86,.55,.18),.25,metal=.9);y=92
    bx('wall',(-130,130),(y+14,y+16),(-40,140),cr,.1);bx('ctr',(-130,130),(y-10,y+14),(4,8),mat('ctrm',(.72,.70,.66),.3,coat=.5),.6)
    for i in range(-4,5):
        bx('lo%d'%i,(i*27-12.7,i*27+12.7),(y-8,y+12),(-40,3.6),cab,.8);ball('kn%d'%i,(i*27+9,y-9,-4),1.1,br,3)
        if i not in(-1,0,1):bx('up%d'%i,(i*27-12.7,i*27+12.7),(y-2,y+13),(62,112),cab,.8);ball('ku%d'%i,(i*27+9,y-3,67),1.1,br,3)
    bx('win',(-30,30),(y+13,y+14),(40,100),glow('sky',(.98,.72,.42),1.1),.1)
    for i,(a,b) in enumerate(((-31,-28),(28,31),(-1.2,1.2))):bx('wv%d'%i,(a,b),(y+11.5,y+13),(38,102),cr,.4)
    for i,z in enumerate((38,69,100)):bx('wh%d'%i,(-31,31),(y+11.5,y+13),(z,z+3),cr,.4)
    ball('pot0',(-52,y+2,16),9,mat('redp',(.72,.05,.03),.2,coat=.9),4).scale=(1,1,.85);bx('potl',(-61.5,-42.5),(y-7,y+11),(23,24.4),mat('redp',(.72,.05,.03),.2),.6)
    for i,(x,h,c) in enumerate(((46,20,(.90,.55,.08)),(56,15,(.10,.42,.30)),(66,24,(.80,.76,.70)))):o=lathe('jar%d'%i,[(0,0),(4.2,0),(4.4,h*.8),(3,h*.9),(3,h),(0,h)],mat('jm%d'%i,c,.25,coat=.7));o.location=(x,y+2,8)
def big(p):
    """enlarge a Person after act()"""
    for q in p.parts:q[0].matrix_world=K5
    for q in p.rigid:q[0].matrix_world=K5@q[0].matrix_world
    return p
SAUCE=V3(.62,.035,.012);CHEESE=V3(1.,.47,.06)
class Pizza:
    def __init__(s,R=8.1,seed=3,yc=None):
        nr,na=190,720;r=np.linspace(0,1,nr)**.9*R;a=np.linspace(0,TAU,na,endpoint=False);G,A=np.meshgrid(r,a,indexing='ij');s.R=R;w=1+.018*np.cos(5*A+1)+.012*np.cos(9*A);x=G*np.cos(A)*w;y=G*np.sin(A)*w;s.x,s.y,s.G=x,y,G;e=(G-7.25)/.86;cr=np.sqrt(np.clip(1-e*e,0,1));n1=fbm(x*.9+30,y*.9+30,seed,4);n2=fbm(x*2.6+60,y*2.6+60,seed+3,3)
        q=np.abs(np.sin((A-.2)*4))*G/4;s.cut=np.exp(-(q/.07)**2)*sm(.25,.6,G);z=.52+.20*(n1-.47)+.10*(n2-.47);z=np.maximum(z*sm(8.12,7.2,G),.12+.92*cr*(1+.22*(n1-.47)))-.30*s.cut*sm(.2,.6,z);s.z=z;s.cr=sm(6.35,6.75,G+.5*(n1-.47))
        C=mix(np.broadcast_to(CHEESE,x.shape+(3,)),[1.,.74,.30],sm(.45,.7,n2));C=mix(C,SAUCE,sm(.56,.66,n1)*.85);C=mix(C,[.50,.19,.03],sm(.60,.70,fbm(x*1.7+9,y*1.7+9,8))*.8);K=mix(np.broadcast_to(V3(.78,.39,.11),x.shape+(3,)),[.36,.12,.03],sm(.50,.72,n1)*.8);K=mix(K,[.92,.62,.28],sm(.4,.2,n2)*.5);C=mix(C,K,s.cr);C=mix(C,[.30,.05,.01],s.cut*.8);s.C=C;s.n1=n1;s.F=woodfaces(nr,na);s.m=mat('piz',rough=.30,coat=.55,bump=.25,bscale=7,bdist=.03,attr=True)
        g=np.random.default_rng(5);s.pp=[];pm=mat('pep',(.60,.035,.02),.28,coat=.8,bump=.4,bscale=10,bdist=.02);
        for rr,k,o in((5.1,8,.2),(2.75,4,.55)):
            for i in range(k):
                an=o+TAU*(i+.5*(k==8))/k+g.normal(0,.05);p=V3(rr*math.cos(an),rr*math.sin(an),0);p[2]=s.h(p[0],p[1]);ob=lathe('pep%d'%len(s.pp),[(0,.10),(.62,.12),(.86,.22),(.96,.20),(.98,.08),(.9,-.05),(0,-.05)],pm,60);put(ob,tuple(p),(g.normal(0,.08),g.normal(0,.08),g.uniform(0,6)),1.05);s.pp.append((ob,p))
        ol=mat('olv',(.022,.018,.022),.2,coat=.9);b=np.linspace(0,TAU,40)
        for i in range(11):
            an=g.uniform(0,TAU);rr=g.choice([3.9,6.1,1.75]);p=V3(rr*math.cos(an),rr*math.sin(an),0);o=tubes('olv%d'%i,[np.stack([.30*np.cos(b),.30*np.sin(b),0*b],1)],[np.full(40,.13)],ol,10);put(o,(p[0],p[1],s.h(p[0],p[1])+.10),(g.normal(0,.2),g.normal(0,.2),0));s.pp.append((o,V3(p[0],p[1],s.h(p[0],p[1])+.10)))
        s.set(yc=yc)
    def h(s,x,y): i=np.argmin((s.x-x)**2+(s.y-y)**2);return float(s.z.ravel()[i])
    def set(s,at=(0,0,.12),bald=0.,rad=3.0,yc=None):
        """bald: 0..1 the cheese in the middle is torn off"""
        k=bald*sm(rad+.5,rad-.4,s.G+1.6*(s.n1-.47));z=s.z-.24*k;C=mix(s.C,SAUCE*V3(.9,1.2,1),k*.95) if bald>0 else s.C;o=mesh('pizza',np.stack([s.x,s.y,z],-1).reshape(-1,3),s.F if yc is None else s.F[s.y.ravel()[s.F].mean(1)>yc],s.m,C.reshape(-1,3));o.location=tuple(at);zs=1. if yc is None else 1.45;o.scale=(1,1,zs)
        if yc is not None and not bpy.data.objects.get('pzc'):
            # the cut face: crust, crumb with bubbles, sauce, cheese
            xs=np.linspace(-7.86,7.86,420);w=np.abs(s.y-yc)<.12;xi=s.x[w];zi=z[w];o_=np.argsort(xi);top=np.interp(xs,xi[o_],np.convolve(np.pad(zi[o_],4,'edge'),np.ones(9)/9,'valid'));u=np.linspace(0,1,40);A,B=np.meshgrid(xs,u,indexing='ij');Zc=B*top[:,None];d=top[:,None]-Zc;crs=sm(6.4,6.9,np.abs(A));bub=sm(.60,.72,vnoise(A*4+50,Zc*7+50,3));c=mix(np.broadcast_to(V3(.90,.72,.42),A.shape+(3,)),[.55,.36,.16],bub*.8);c=mix(c,[.42,.17,.05],sm(.10,.03,Zc));c=mix(c,SAUCE*1.1,sm(.24,.20,d)*(1-crs));c=mix(c,CHEESE,sm(.14,.11,d)*(1-crs));c=mix(c,[.50,.22,.06],sm(.08,.02,d)*crs);q=mesh('pzc',np.stack([A,yc-.02-.05*bub*0,Zc],-1),gridfaces(420,40),mat('pzcm',rough=.55,coat=.2,attr=True),c.reshape(-1,3));q.location=tuple(at);q.scale=(1,1,1.45)
        for ob,p in s.pp:ob.location=tuple(np.asarray(at)+p*V3(1,1,zs));show(not(bald>.5 and np.linalg.norm(p[:2])<rad+.3) and (yc is None or p[1]>yc+.75),ob)
KRAFT=V3(.46,.25,.105)
class Box:
    """square pizza box; hinge at the back. set(open angle in degrees, sag, wet, cut away front)"""
    def __init__(s,n='bx',at=(0,0,0),lid=True):
        s.n=n;s.at=V3(*at);k=mat('kraft',tuple(KRAFT),.85,bump=.3,bscale=6,bdist=.02);w=mat('whtc',(.88,.86,.82),.6);s.w=w;W=9.1;a=s.at
        T=lambda q:[(a[i]+q[i][0],a[i]+q[i][1]) for i in range(3)]
        s.base=[bx(n+'fl',*T(((-W,W),(-W,W),(0,.12))),k,.03),bx(n+'bk',*T(((-W,W),(W-.12,W),(0,2.4))),k,.03),bx(n+'lf',*T(((-W,-W+.12),(-W,W),(0,2.4))),k,.03),bx(n+'rt',*T(((W-.12,W),(-W,W),(0,2.4))),k,.03)];s.front=[bx(n+'fr',*T(((-W,W),(-W,-W+.12),(0,2.4))),k,.03)]
        u=np.linspace(-9.25,9.25,120);v=np.linspace(0,18.5,120);s.U,s.V=np.meshgrid(u,v,indexing='ij');s.nz=fbm(s.U*.8+30,s.V*.8+30,4);s.mi=mat('lidin',rough=.8,bump=.3,bscale=6,bdist=.02,attr=True);s.mo=mat('lidout',rough=.5,coat=.15,attr=True)
        r=np.hypot(s.U,s.V-9.25);red=V3(.70,.03,.02);C=np.broadcast_to(V3(.88,.86,.82),s.U.shape+(3,));chk=((np.floor((s.U+9.25)/1.0)+np.floor(s.V/1.0))%2)*((np.maximum(np.abs(s.U),np.abs(s.V-9.25))>8.2)*1.);C=mix(C,red,chk);C=mix(C,red,sm(5.6,5.5,r)*sm(5.15,5.25,r));s.Co=C
        t=text(n+'tx','PIZZA',2.6,.06,mat('redc',tuple(red),.5),.0);s.tx=t;s.lidon=lid
    def set(s,op=0.,sag=0.,wet=0.,cut=False,on=True,dz=0.,cheese=0.,w=3.4,yc=None):
        a=math.radians(op);d=V3(0,-math.cos(a),math.sin(a));n=V3(0,math.sin(a),math.cos(a));o=s.at+V3(0,9.25,H0);ex=np.clip(1-(s.U/9.25)**4,0,1)*np.clip(1-((s.V-9.25)/9.25)**4,0,1);q=np.exp(-(s.U**2+(s.V-9.25)**2)/(2*w*w))*ex;h=-sag*q+dz*0;P=lambda e:o+s.U[...,None]*V3(1,0,0)+s.V[...,None]*d+(h+e)[...,None]*n;s.f=lambda x,v:o+x*V3(1,0,0)+v*d+(-sag*math.exp(-(x*x+(v-9.25)**2)/(2*w*w))-.09)*n;s.nn=n
        k=np.clip(wet*1.6*q+wet*(s.nz-.35)*1.2*q**.3,0,1);Ci=mix(np.broadcast_to(KRAFT,s.U.shape+(3,)),KRAFT*V3(.42,.36,.34),k)
        if cheese>0:
            r=np.hypot(s.U,s.V-9.25)+2.4*(s.nz-.47);c=cheese*sm(2.9,2.5,r);Ci=mix(Ci,mix(np.broadcast_to(CHEESE,s.U.shape+(3,)),[.95,.70,.30],s.nz),c);bump=c*(.16+.30*s.nz)
        else:bump=0.
        def G(fl):
            f=gridfaces(120,120,fl);return f if yc is None else f[s.V.ravel()[f].mean(1)<9.25-yc]
        if yc is not None:
            x=np.linspace(-9.25,9.25,300);e=np.array([s.f(q,9.25-yc) for q in x])+.09*n;W=.13;e=e-V3(0,.03,0);tubes(s.n+'ce',[e+V3(0,0,W),e-V3(0,0,W),e+V3(0,0,1)*(W*.8*np.sin(x*9))[:,None]],[np.full(300,.045),np.full(300,.045),np.full(300,.04)],mat('corr',(.62,.38,.18),.8),8)
        if yc is not None:
            for o_ in(s.base[0],s.base[2],s.base[3]):
                c=o_.location;L_=9.1-yc;o_.scale=(1,L_/18.2,1);o_.location=(c[0],(9.1+yc)/2,c[2])
            x=np.linspace(-9.1,9.1,300);q0=np.stack([x,0*x+yc-.02,0*x+.06],1);tubes(s.n+'cf',[q0+V3(0,0,.07),q0-V3(0,0,.05),q0+V3(0,0,1)*(.05*np.sin(x*9))[:,None]],[np.full(300,.03)]*3,mat('corr',(.62,.38,.18),.8),8)
        A=mesh(s.n+'li',P(-.07-bump*1.),G(True),s.mi,Ci.reshape(-1,3));B=mesh(s.n+'lo',P(.07+0*s.U),G(False),s.mo,mix(s.Co,s.Co*V3(.78,.70,.62),(k*.6)).reshape(-1,3));L=[A,B]
        M=Matrix(((1,0,0,0),(0,-d[1],n[1],0),(0,-d[2],n[2],0),(0,0,0,1)))
        for i,(sx,c) in enumerate(((((18.5,.14,2.3)),(0,18.5)),((.14,18.5,2.3),(-9.25,9.25)),((.14,18.5,2.3),(9.25,9.25)))):
            nm=s.n+'fp%d'%i;b=bpy.data.objects.get(nm) or rbox(nm,sx,.04,s.w);b.matrix_world=Matrix.Translation(tuple(o+c[0]*V3(1,0,0)+c[1]*d-1.1*n))@M;L.append(b)
        p=o+9.25*d+(.09-sag)*n;s.tx.matrix_world=Matrix.Translation(tuple(p))@M@(Matrix.Rotation(-math.pi/2,4,'X') if False else Matrix.Identity(4))
        show(on,*s.base,*s.front,*L,s.tx);show(on and not cut,*s.front,L[2]);show(on and s.lidon,L[0],L[1],L[3],L[4]);return s
def saver(name='sv',m=None):
    """the little white plastic table with three legs; its feet at z=0, top at z=1.96"""
    m=m or mat('plast',(.93,.93,.92),.16,coat=.9);P=[];o=lathe(name+'t',[(0,1.96),(1.30,1.96),(1.38,1.90),(1.38,1.80),(1.30,1.74),(.5,1.74),(0,1.74)],m,80);P.append(o);u=np.linspace(0,1,24)
    for i in range(3):
        a=TAU*i/3+.5;c=V3(math.cos(a),math.sin(a),0);p=c*(1.02+.10*u)[:,None]+V3(0,0,1)*(1.78*(1-u))[:,None];P.append(tubes(name+'l%d'%i,[p],[.15*(1-.55*u)],m,16))
    g=group(name,P);return g
def bear(n,col):
    m=mat('br'+n,col,.95,bump=.9,bscale=26,bdist=.03);k=mat('brk',(.01,.01,.012),.1,coat=1.);l=mat('brl',(.90,.70,.46),.9);P=[ball(n+'b',(0,0,.62),1,m,4),ball(n+'h',(0,-.02,1.45),1,m,4),ball(n+'t',(0,-.30,.60),1,l,3),ball(n+'m',(0,-.40,1.34),1,l,3),ball(n+'n',(0,-.60,1.42),.07,k,2)];P[0].scale=(.50,.44,.58);P[1].scale=(.46,.43,.43);P[2].scale=(.33,.2,.40);P[3].scale=(.20,.17,.15)
    for q in(-1,1):
        P+=[ball(n+'e%d'%q,(q*.34,.02,1.82),.17,m,3),ball(n+'i%d'%q,(q*.17,-.395,1.56),.062,k,2)];a=ball(n+'a%d'%q,(q*.46,-.24,.82),1,m,3);a.scale=(.16,.34,.16);a.rotation_euler=(.4,0,0);f=ball(n+'f%d'%q,(q*.30,-.46,.20),1,m,3);f.scale=(.19,.36,.19);P+=[a,f]
    return group(n,P)
def teaset():
    m=mat('china',(.95,.62,.70),.12,coat=1.);P=[lathe('tpot',[(0,0),(.26,0),(.38,.16),(.34,.36),(.16,.44),(.17,.48),(.06,.54),(.07,.60),(0,.63)],m,50)];u=np.linspace(0,1,20);P.append(tubes('tsp',[np.stack([.30+.26*u,0*u,.14+.30*u**1.4],1)],[.07-.03*u],m,10));P.append(tubes('thd',[np.stack([-.33-.18*np.sin(u*math.pi),0*u,.10+.28*u],1)],[np.full(20,.035)],m,8))
    for i,(x,y) in enumerate(((-.72,-.35),(.80,-.35))):o=lathe('cup%d'%i,[(0,0),(.10,0),(.17,.20),(.15,.20),(.09,.03),(0,.03)],m,40);o.location=(x,y,0);P.append(o)
    return group('tea',P)
def pinch(h,curl,thumb,x,z,scale=5.):
    """where the gap between thumb and first finger is, measured from the hand's own place"""
    h.set((0,0,0),x,z,curl=curl,thumb=thumb,scale=scale);H=h.h;f=lambda b:((np.array(H.M[b])@np.r_[H.tail[b],1])[:3]-h.c)@h.B.T@h.T*scale;return (f('finger1-3.'+h.sd)+f('finger2-3.'+h.sd))/2
class Steam:
    def __init__(s,n=54,name='stm',a=.20,seed=2,yc=-99):
        sc.cycles.transparent_max_bounces=64
        r=np.random.default_rng(seed);s.n=n;s.p=r.uniform(0,1,n);R=6.2*np.sqrt(r.uniform(0,1,n));A=r.uniform(0,TAU,n);s.x=R*np.cos(A);s.y=np.maximum(R*np.sin(A),yc+.8);s.sz=r.uniform(.5,1.15,n);v,f=ico(4);v=v*(1+.4*(n3(v+3,2.,4)-.47))[:,None];s.s=Swarm(name,n,smoke(name+'m',(.96,.97,1.),a,2.6,.75),v,f);s.s.o.visible_shadow=False
    def set(s,t,k=1.,top=2.4,free=False,z0=.6):
        u=(s.p+t*.62)%1.;H=(9. if free else top-z0);z=z0+H*np.clip(u*1.35,0,1);o=np.clip(u-.62,0,1)*(5. if not free else 1.5);an=np.arctan2(s.y,s.x)+.5*np.sin(3*t+s.p*9);C=np.stack([s.x+o*np.cos(an)+.25*np.sin(4*t+s.p*20),s.y+o*np.sin(an),z],1);q=1.9*s.sz*np.clip(u*5,0,1)*np.clip((1-u)*3.2,0,1)*k*(1+(1.2*u if free else 0));s.s.set(C,np.stack([q,q,q*(1. if free else .62)],1)+1e-4);show(k>.01,s.s.o)
class Drops:
    """water beads under the lid"""
    def __init__(s,n=90): r=np.random.default_rng(7);s.n=n;R=6.5*np.sqrt(r.uniform(0,1,n));A=r.uniform(0,TAU,n);s.x=R*np.cos(A);s.y=R*np.sin(A);s.sz=r.uniform(.05,.15,n);s.t=r.uniform(0,1,n);s.s=Swarm('drp',n,mat('water',(.75,.90,1.),.02,coat=1.,trans=.9,ior=1.33),sub=3)
    def set(s,b,k,yc=-99): C=np.array([b.f(x,9.25-y) for x,y in zip(s.x,s.y)]);q=s.sz*np.clip(k*3-2*s.t,0,1)*(s.y>yc);s.s.set(C-V3(0,0,.03),np.stack([q,q,q*1.15],1)+1e-5)
class Strings:
    """melted cheese pulled between the pizza and the lid"""
    def __init__(s,n=16): r=np.random.default_rng(3);R=2.5*np.sqrt(r.uniform(.02,1,n));A=r.uniform(0,TAU,n);s.x=R*np.cos(A);s.y=R*np.sin(A);s.L=r.uniform(5,11,n);s.r=r.uniform(.12,.26,n);s.n=n;s.m=mat('chs',(1.,.60,.16),.22,coat=.7)
    def set(s,b,z=.62,on=True,yc=-99):
        P=[];Q=[];u=np.linspace(0,1,24)
        for i in range(s.n):
            a=V3(s.x[i],s.y[i],z);c=b.f(s.x[i]*.8,9.25-s.y[i]*.8);l=np.linalg.norm(c-a);k=np.clip((s.L[i]-l)/1.2,0,1);p=lerp(a,c,u[:,None])-V3(0,0,1)*(.10*l*np.sin(u*math.pi)*(1-.3*k))[:,None];th=s.r[i]*(.35+.65*np.abs(2*u-1)**2.2)*(2./(1.4+l*.35));g=np.where(np.abs(u-.5)<.5*(1-k),0,1);P.append(p);Q.append(th*g*(s.y[i]>yc)+1e-4)
        o=tubes('strg',P,Q,s.m,10);show(on,o)
