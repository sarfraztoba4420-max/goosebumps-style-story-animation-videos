"""Scenes inside the body, and what pressure does to things. Fronts face -y, so the person's right side is on the left of the picture."""
from long.sink.water import *
from long.everyday7.new import lungf
AIR=lambda n='airm',a=1.:glow(n,(.60,.95,1.),1.9,a)
def night(c=(0,0,0),r=10.,top=(.05,.17,.40),low=(.006,.02,.075),k=1.):
    world(top=top,low=low,k=.75);c=V3(*c);e=r*r*k
    return [light(c+V3(-.6,-1.0,.9)*r,c,e*13,r*.5,(1,.95,.90)),light(c+V3(.9,-.8,-.1)*r,c,e*5,r*.6,(.65,.82,1)),light(c+V3(.1,1.,.8)*r,c,e*12,r*.5,(.55,.85,1))]
# ---------- ear ----------
def ear_():                                              # water pushes the eardrum inwards
    night((0,0,0),11,(.05,.42,.60),(.008,.14,.28),.62);nx,nz=760,430;xs=np.linspace(-15,13,nx);zs=np.linspace(-8,8,nz);X,Z=np.meshgrid(xs,zs,indexing='ij');Q=lambda a,b,ra,rb:seg((X,0*X,Z),(a[0],0,a[1]),(b[0],0,b[1]),ra,rb)
    # canal (outer third in cartilage, inner part in bone), middle ear, its tube to the throat
    can=smin(Q((-16,-.9),(-6.5,.25),1.75,1.45),Q((-6.5,.25),(.0,-.55),1.45,1.42),.8);mid=smin(ell((X,0*X,Z),(2.05,0,.0),(1.55,1,2.5)),ell((X,0*X,Z),(1.9,0,2.55),(1.7,1,1.35)),.6);tub=seg((X,0*X,Z),(2.6,0,-1.9),(12.5,0,-7.6),.55,.75);mid=smin(mid,tub,.7);inn=ell((X,0*X,Z),(7.0,0,.6),(3.3,1,3.0));d=np.minimum(can,mid);w=.25*(fbm(X*.5+20,Z*.5+20,3)-.47)
    bone=sm(-.35,.25,X+6.2+1.5*w);bub=worley(X*1.15+3,Z*1.15+3,5);sp=np.clip(1-bub[0]*1.25,0,1);C=mix(np.broadcast_to(V3(.88,.50,.38),X.shape+(3,)),[.93,.68,.46],fbm(X*.8,Z*.8+9,4));car=np.exp(-((np.abs(can)-1.05)/.42)**4)*(1-bone);C=mix(C,[.76,.88,.93],car*.9);bc=mix(np.broadcast_to(V3(.92,.84,.68),X.shape+(3,)),[.70,.52,.36],sp*.85*sm(.5,1.6,d));C=mix(C,bc,bone);C=mix(C,[.93,.60,.50],np.exp(-(np.clip(d,0,9)/.22)**2));C=mix(C,[.80,.66,.62],sm(.2,-.1,inn))
    dep=np.where(d<0,-1,0)*sm(0,-.5,d);C=mix(C,[.52,.17,.15],sm(-.02,-.6,d)*(d<0));Y=2.0*np.sqrt(np.clip(1-(1+np.clip(d,-1.4,0)/1.4)**2,0,1))+.18*sp*bone*sm(.5,1.6,d)+.10*w;Y=np.where(inn<0,Y+1.6*np.sqrt(np.clip(-inn/2,0,1)),Y)
    mesh('sec',np.stack([X,Y,Z],-1),gridfaces(nx,nz),mat('secm',rough=.42,coat=.35,bump=.12,bscale=5,bdist=.03,attr=True),C)
    R=1.42;r=np.linspace(0,1,26);a=np.linspace(0,math.pi,60);RR,AA=np.meshgrid(r,a,indexing='ij');dm=mat('drum',(.93,.74,.66),.25,coat=.7,alpha=.93);rimo=tubes('annul',[np.stack([.12-.30*np.cos(a),R*np.sin(a),-.52+R*np.cos(a)],1)],[np.full(60,.09)],mat('ann',(.96,.88,.80),.4,coat=.4),8)
    B=mat('oss',(.95,.90,.78),.28,coat=.6);co=mat('cochl',(.55,.50,.86),.28,coat=.7);th=np.linspace(0,2.6*TAU,150);k=1-th/th[-1];rad=.42+1.55*k**1.0;coil=tubes('coch',[np.stack([7.2+rad*np.cos(th+2.6),.1-1.5*(1-k),-.35+rad*np.sin(th+2.6)],1)],[.20+.40*k],co,16);ve=ball('vest',(5.35,.1,1.15),(.95,.8,.95),co,4)
    cc=[]
    for cen,ax1,ax2 in(((5.6,.1,3.1),(1,0,.1),(0,.25,1)),((6.6,.7,2.5),(.8,.6,0),(-.2,.3,1)),((5.9,-.5,2.3),(.9,-.35,.1),(.3,.9,.15))):q=np.linspace(-.35,math.pi+.35,40);cc.append(V3(*cen)-V3(0,0,.55)+1.25*(np.cos(q)[:,None]*nrm(V3(*ax1))+np.sin(q)[:,None]*nrm(V3(*ax2))))
    tubes('semi',cc,[np.full(40,.24)]*3,co,12);ow=V3(4.35,.15,.55)
    wt=[tubes('wat',[np.stack([(x:=np.linspace(-16,-.1,60)),0*x+.75,np.interp(x,[-16,-6.5,0],[-.9,.25,-.5])],1)],[np.interp(np.linspace(-16,-.1,60),[-16,-6.5,0],[1.55,1.27,1.2])],mat('watm',(.10,.55,.95),.1,alpha=.40),30)];wt[0].visible_shadow=False;n=120;sw=Swarm('ws',n,glow('wsm',(.45,.9,1.),1.5,.9),sub=2);sw.o.visible_shadow=False;g=np.random.default_rng(3);ph=g.uniform(0,1,n);an=g.uniform(0,TAU,n);q0=g.uniform(0,1,n)**.5;T=when('pushing');T2=when('pain');ow_=glow('ringm',(1.,.86,.12),1.5,1.);red=glow('pain',(1.,.10,.05),1.2,.75,edge=1.4);pg=ball('pg',(0,0,0),1.,red,4);pg.visible_shadow=False
    def fr(t):
        k=S(T,T+1.1,t);w=.10*math.sin(9*t)*k;push=.10+(.80+w)*k;pr=lambda r:-.50*(r*np.cos(AA) if r is RR else 0)*.6+.30*(1-r)**1.2+push*(1-r**2)
        x=.12-.30*RR*np.cos(AA)*1.+.32*(1-RR)**1.2+push*(1-RR**2);mesh('drm',np.stack([x,R*RR*np.sin(AA),-.52+R*RR*np.cos(AA)],-1).reshape(-1,3),gridfaces(26,60),dm)
        um=V3(.12+.32+push,-.02,-.52);hd=V3(1.35+.22*push,.10,2.35);ne=V3(1.15+.40*push,.05,1.25);inc=V3(2.35+.25*push,.12,2.35);lp=V3(2.75+.45*push,.12,.75);st=V3(3.25+.42*push,.12,.55);u=np.linspace(0,1,24)[:,None];pth=lambda *P:np.stack([np.interp(np.linspace(0,1,24),np.linspace(0,1,len(P)),[p[i] for p in P]) for i in range(3)],1)
        tubes('mal',[pth(um,um*.4+ne*.6,ne,hd),pth(hd+V3(.2,0,.05),inc),pth(inc,inc*.35+lp*.65,lp,st)],[np.interp(u[:,0],[0,.5,.75,1],[.13,.17,.22,.46]),np.interp(u[:,0],[0,.5,1],[.30,.44,.46]),np.interp(u[:,0],[0,.3,.8,1],[.42,.24,.15,.15])],B,14);ball('mh',(0,0,0),(1,1,1),B,3).matrix_world=TR(*hd)@Matrix.Diagonal((.52,.48,.58,1))
        fp=st+V3(.95,0,0);tubes('sta',[np.stack([st[0]+.95*(1-np.cos(v:=np.linspace(0,math.pi/2,20))),0*v+st[1],st[2]+s_*.42*np.sin(v)**.8],1) for s_ in(-1,1)]+[np.stack([0*v+fp[0],0*v+st[1],st[2]+np.linspace(-.55,.55,20)],1)],[np.full(20,.10)]*2+[np.full(20,.16)],B,12)
        zz=(ph+(.10+.35*(1-S(T+1,T+2,t)))*t)%1;px=-15.5+15.4*zz;sw.set(np.stack([px,.6+.9*q0*np.sin(an)-.6,np.interp(px,[-16,-6.5,0],[-.9,.25,-.5])+1.15*q0*np.cos(an)],1),.065*np.minimum(1,(1-zz)*12)*np.minimum(1,zz*8))
        for i in range(2):o=arrow('pa%d'%i,(-1.0+.35*k-2.8*i+.15*math.sin(7*t+i),-.9,-.35),(1,0),2.2*max(spring(T-.3+.15*i,t,.5,12),.01),.24,(1,.80,.10));show(t>T-.3+.15*i,o)
        h=S(T2-.1,T2+.3,t);pg.matrix_world=TR(.6,-.3,-.5)@SC((1.9+.25*math.sin(8*t))*h);show(h>.01,pg);u_=U(t);look(lerp((-5,-33,3),(2.5,-26,2.0),u_),lerp((-1.4,0,.2),(.4,0,.35),u_),lerp(82,70,u_),t,.004,roll=lerp(-.04,.03,u_))
    return fr
# ---------- heart ----------
def hf(p,part=None):
    """the heart from the front: tip points down to the right of the picture (the body's left)"""
    x,y,z=p;ax=nrm(V3(.55,-.35,-.78));lv=smin(seg(p,(.35,.25,.55),tuple(V3(.35,.25,.55)+ax*2.35),1.18,.42),ell(p,(.5,.3,.3),(1.2,1.1,1.25)),.4);rv=smin(ell(p,(-.38,-.52,.05),(1.12,.80,1.15)),seg(p,(-.35,-.62,.4),(.80,-.55,-.80),.74,.34),.35);out=seg(p,(-.10,-.72,.7),(.22,-.62,1.75),.62,.44);rv=smin(rv,out,.30);ra=smin(ell(p,(-1.42,.02,.62),(.80,.86,1.02)),ell(p,(-.95,-.45,1.15),(.52,.38,.36)),.25);la=smin(ell(p,(.25,1.0,1.15),(1.25,.62,.72)),ell(p,(1.18,.05,1.32),(.42,.36,.30)),.25);return lv,rv,ra,la
class Heart:
    def __init__(s):
        g=lambda p:(lambda q:smin(smin(q[0],q[1],.10),smin(q[2],q[3],.15),.10))(hf(p))
        def col(v):
            lv,rv,ra,la=hf(v.T);C=np.broadcast_to(V3(.70,.085,.060),v.shape);C=mix(C,[.60,.075,.075],sm(.12,-.12,rv-lv));C=mix(C,[.52,.085,.12],sm(.10,-.10,np.minimum(ra,la)-np.minimum(lv,rv)));gr=np.exp(-((rv-lv)/.10)**2)+np.exp(-((np.minimum(ra,la)-np.minimum(lv,rv))/.16)**2);n=n3(v+9,2.6,4)
            C=mix(C,[.95,.72,.34],np.clip(gr*1.1*sm(.34,.56,n+.12),0,1)*.9);return mix(C,[.86,.20,.15],.35*n3(v+3,5,8))
        M=mat('heartm',rough=.26,coat=.8,bump=.16,bscale=6,bdist=.03,attr=True);s.o=sdf('hrt',g,(-2.6,-1.8,-2.6),(2.6,2.,2.5),.055,M,col);s.v=verts(s.o).copy();ao=mat('aorta',(.80,.10,.07),.28,coat=.7);bl=mat('vena',(.10,.17,.55),.28,coat=.7);a=np.linspace(0,1,50);arch=np.stack([np.interp(a,[0,.25,.45,.7,1],[-.10,-.38,.05,.95,1.10]),np.interp(a,[0,.3,.6,1],[.05,.0,.35,1.15]),np.interp(a,[0,.25,.45,.62,.8,1],[.9,2.45,3.10,3.05,2.3,.2])],1)
        for _ in range(6):arch[1:-1]=(arch[:-2]+2*arch[1:-1]+arch[2:])/4
        L=lambda P,n=24:np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),[p[i] for p in P]) for i in range(3)],1);s.a=tubes('ao',[arch,L([(-.22,.1,2.75),(-.55,.05,3.5),(-.75,0,4.4)]),L([(.20,.25,3.0),(.25,.2,3.8),(.10,.15,4.6)]),L([(.62,.45,3.0),(.95,.45,3.7),(1.15,.4,4.5)])],[np.full(50,.47),np.linspace(.26,.20,24),np.linspace(.20,.16,24),np.linspace(.22,.17,24)],ao,20)
        pt=L([(.20,-.62,1.5),(.42,-.45,2.05),(.72,.10,2.35)],40);
        for _ in range(4):pt[1:-1]=(pt[:-2]+2*pt[1:-1]+pt[2:])/4
        s.p=tubes('pt',[pt,L([(.70,.05,2.32),(1.5,.25,2.3),(2.5,.45,2.1)]),L([(.62,.35,2.25),(-.6,.85,2.05),(-2.3,.75,1.95)]),L([(-1.35,.15,4.5),(-1.35,.12,2.6),(-1.42,.05,1.1)]),L([(-1.35,.35,-2.6),(-1.38,.25,-1.2),(-1.40,.1,-.1)])],[np.full(40,.44),np.linspace(.33,.24,24),np.linspace(.33,.24,24),np.linspace(.40,.44,24),np.full(24,.44)],bl,20)
        # arteries of the heart itself, laid on the surface
        from mathutils.bvhtree import BVHTree
        B=BVHTree.FromPolygons([tuple(q) for q in s.v.tolist()],faces(s.o));P=[];R=[]
        def lay(pts,r0,r1,n=70):
            q=L(pts,n)
            for _ in range(8):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
            o=[]
            for c in q:h=B.ray_cast(Vector((c[0],-6,c[2])),Vector((0,1,0)));o.append(np.array(h[0])+np.array(h[1])*.02 if h[0] is not None else (o[-1] if o else c))
            o=np.array(o)
            for _ in range(3):o[1:-1]=(o[:-2]+2*o[1:-1]+o[2:])/4
            P.append(o);R.append(np.linspace(r0,r1,n))
        lay([(.72,0,1.25),(.85,0,.6),(1.05,0,-.3),(1.25,0,-1.35)],.085,.04);lay([(.95,0,.3),(1.45,0,-.2),(1.6,0,-.8)],.055,.02);lay([(.85,0,.55),(.45,0,.0),(.35,0,-.4)],.045,.015);lay([(-.45,0,1.1),(-.95,0,.6),(-1.15,0,-.2),(-.85,0,-.9)],.080,.04);lay([(-1.05,0,.1),(-.5,0,-.35),(-.1,0,-.55)],.045,.015);lay([(1.02,0,-.35),(.65,0,-.75),(.45,0,-1.0)],.04,.015);s.c=tubes('cor',P,R,mat('corm',(.92,.16,.08),.25,coat=.8),8);s.cv=verts(s.c).copy();s.w=lambda v:sm(1.3,.2,v[:,2]);s.g=group('hg',[s.o,s.a,s.p,s.c])
    def beat(s,b):
        """b: 0 relaxed .. 1 squeezed"""
        for o,v in((s.o,s.v),(s.c,s.cv)):w=s.w(v)[:,None]*b;c=V3(.25,.1,.2);tw=.16*b*s.w(v);q=c+(v-c)*(1-.13*w);x,y=q[:,0]-c[0],q[:,1]-c[1];q[:,0]=c[0]+x*np.cos(tw)-y*np.sin(tw);q[:,1]=c[1]+x*np.sin(tw)+y*np.cos(tw);q[:,2]+=.13*b*s.w(v);mesh(o.name,q)
def beats(t,T0=None):
    """when the heart beats: quick at first, then slower and slower"""
    a=0.;d=.42;o=[]
    while a<12:o.append(a);d=min(d*1.32,1.25);a+=d
    return o
def heart_():                                            # and your heart slowed down
    night((0,0,.6),9,(.05,.20,.46),(.006,.03,.10));H=Heart();T=beats(0);first=A0<2;n=170;sw=Swarm('o2',n,glow('o2m',(1.,.35,.22),1.6,.9),sub=2);sw.o.visible_shadow=False;g=np.random.default_rng(2);ph=g.uniform(0,1,n);d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];rg=ball('pul',(0,0,0),1.,glow('pulm',(1.,.25,.15),.9,.35,edge=-2.4),5);rg.visible_shadow=False
    def fr(t):
        q=t-A0;Tq=T if first else [.25+1.3*i for i in range(9)];a=q-max([x for x in Tq if x<=q]+[-9]);b=(math.sin(min(a/.34,1)*math.pi)**1.2 if a<.34 else 0.);H.beat(b);H.g.matrix_world=RZ(.12*math.sin(.8*t))@SC(1+.02*b);rg.matrix_world=TR(.1,0,.3)@SC(2.4+3.2*a);setalpha(MC['pulm'],.45*max(0,1-a/.8));show(a<.8,rg);r=3.1+2.2*ph+.35*np.sin(1.4*t+ph*40);an=.25*t;R=np.array([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0],[0,0,1]]);sw.set((d@R.T)*r[:,None]*V3(1.5,1,1)+V3(0,.6,.6),(.045+.03*np.sin(3*t+ph*30))*(1. if not first else .6));u=LU(t);look(lerp((-3.5,-15.5,2.2),(2.6,-12.6,1.4),u),lerp((.0,0,.85),(.05,0,.6),u),62,t,.004,roll=lerp(-.05,.05,u))
    return fr
# ---------- lungs and ribs ----------
class Lungs:
    """both lungs with windpipe and branches (3 lobes on the right, 2 on the left). set(k): size compared with a full breath, by volume; blood: how full the vessels around them are"""
    def __init__(s,tr=True,fine=6,al=.90):
        rg=np.random.default_rng(8);PA=[];TB=[];RB=[];B=lambda a,b,m,k=.10:(lambda q:a+(b-a)*q[:,None]+np.sin(q*math.pi)[:,None]*np.asarray(m)*k)(np.linspace(0,1,12))
        def grow(p,pts,r,path,dep):
            c=pts.mean(0);e=p+(c-p)*(.42 if dep else .5);b=B(p,e,rg.normal(0,1,3),.05*np.linalg.norm(e-p));TB.append(b);RB.append(np.linspace(r,r*.80,12));path=path+[b]
            if dep>=fine or len(pts)<4:PA.append(np.concatenate(path));return
            q=pts-c;ax=np.linalg.svd(q,full_matrices=False)[2][0];z=q@ax>np.median(q@ax);[grow(e,pts[k],r*.76,path,dep+1) for k in(z,~z) if k.sum()>0]
        s.car=car=V3(-.10,.15,1.75);top=V3(0,.1,6.6);s.L=[]
        for sd in(-1,1):
            f=lungf(sd);g=rg.uniform((-3.8,-1.5,-3.6),(3.8,1.5,3.4),(30000,3));g=g[f(g.T)<-.16][:900];lo=g[:,2]-(1.15*g[:,1]-.55)<0;up=~lo&(g[:,2]>.35) if sd<0 else ~lo;mi=~lo&~up
            if sd<0:m=V3(-.62,.12,1.02);b0=B(car,m,(0,0,0));TB.append(b0);RB.append(np.linspace(.25,.23,12));grow(m,g[up],.15,[b0],1);i=V3(-.98,.12,.28);b1=B(m,i,(0,0,0));TB.append(b1);RB.append(np.full(12,.185));grow(i,g[mi],.13,[b0,b1],1);grow(i,g[lo],.16,[b0,b1],1)
            else:m=V3(1.12,.16,.72);b0=B(car,m,(0,0,1),.06);TB.append(b0);RB.append(np.linspace(.20,.185,12));grow(m,g[up],.145,[b0],1);grow(m,g[lo],.15,[b0],1)
            s.L.append(sdf('lung%d'%sd,f,(sd*2-2.2,-1.8,-4.2),(sd*2+2.2,1.8,3.8),.07,glow('lungm',(1.,.40,.38),1.15,al,edge=-.8)));ln=[];xs=np.linspace(.35,3.7,90)
            def front(x,zf):
                ys=np.linspace(-1.7,1.4,400);Q=np.stack([np.full(400,x),ys,zf(ys)]);i=np.where(f(Q)<0)[0];return None if len(i)==0 else Q[:,i[0]]
            q=[front(sd*x,lambda y:1.15*y-.55) for x in xs];ln.append(np.array([k for k in q if k is not None]))
            if sd<0:q=[front(sd*x,lambda y:0*y+.35) for x in xs];ln.append(np.array([k for k in q if k is not None]))
            s.L.append(tubes('fis%d'%sd,ln,[np.full(len(q),.028) for q in ln],glow('fism',(1.,.72,.66),1.1,.9),6))
        for o in s.L:o.visible_shadow=False
        s.tree=tubes('tree',TB,RB,mat('tree',(.93,.62,.55),.35,coat=.4),12);tubes('trac',[B(top,car,(0,0,0))],[np.full(12,.30)],MC['tree'],16);tubes('rings',[np.stack([.315*np.cos(a:=np.linspace(-math.pi*1.22,math.pi*.22,24)),.1+.315*np.sin(a),0*a+z],1) for z in np.arange(2.05,6.6,.30)],[np.full(24,.055)]*16,mat('cart',(.80,.90,.95),.3,coat=.5),8);s.PA=PA
        n=s.n=520;s.sw=Swarm('air',n,AIR(),sub=2);s.sw.o.visible_shadow=False;s.pi=rg.integers(0,len(PA),n);s.ph=rg.uniform(.35,1,n);s.ds=[np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))] for p in PA];s.P=np.array([[np.interp(s.ph[k]*s.ds[i][-1],s.ds[i],PA[i][:,a]) for a in range(3)] for k,i in enumerate(s.pi)]);s.q=rg.uniform(0,TAU,n)
    def set(s,t,k=1.,air=1.,col=None):
        q=max(k,.02)**(1/3);M=TR(*s.car)@Matrix.Diagonal((q,q,q,1))@TR(*-s.car)
        for o in s.L+[s.tree]:o.matrix_world=M
        A=np.array(M);P=(s.P+.05*np.stack([np.sin(2*t+s.q),np.cos(2.3*t+s.q)*.6-3,np.sin(1.7*t+2*s.q)],1))@A[:3,:3].T+A[:3,3];s.sw.set(P,np.full(s.n,.062)*(.75+.25*q)*air*(np.arange(s.n)<s.n*max(air,0))+1e-5)
class Ribs:
    """rib cage: 12 pairs from the spine around to the front; 1-7 reach the breastbone through their own cartilage, 8-10 join the one above, 11-12 end free. set(squeeze)"""
    def __init__(s,a=1.,only=None):
        s.bm=mat('bonem',(.93,.88,.74),.38,coat=.35,bump=.10,bscale=4,bdist=.03,alpha=a);s.cm=mat('cartm',(.62,.80,.90),.35,coat=.4,alpha=a);W=[2.05,2.85,3.35,3.7,3.95,4.12,4.22,4.2,4.05,3.75,3.2,2.6];D=[1.25,1.65,1.95,2.15,2.3,2.4,2.42,2.38,2.25,2.05,1.7,1.4];ZB=[4.55-.80*i for i in range(12)];DR=[1.0,1.35,1.65,1.95,2.2,2.45,2.65,2.75,2.75,2.6,1.6,1.1];EN=[.86,.86,.86,.855,.85,.84,.82,.775,.72,.655,.50,.36];s.P=[];s.K=[];s.R=[];s.KR=[];ends=[]
        for i in range(12):
            u=np.linspace(0,EN[i],46);ph=u*math.pi;x=.42+(W[i]-.42)*np.sin(ph)**.80*1.0;x=np.where(ph<.35,.42+(W[i]*np.sin(.35)**.8-.42)*(ph/.35),W[i]*np.sin(ph)**.80);y=.25+D[i]*np.cos(ph)*np.where(ph<math.pi/2,1.0,.92);y=np.where(ph<.5,np.minimum(y,.25+D[i]*np.cos(.0)*(.80+.40*ph)),y);z=ZB[i]-DR[i]*(u**1.15)
            q=np.stack([x,y,z],1)
            for _ in range(3):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
            ends.append(q[-1])
            for sd in(-1,1):s.P.append(q*[sd,1,1]);s.R.append(np.interp(u/EN[i],[0,.08,.9,1],[.13,.17,.17,.19]))
        zs=[3.55,2.75,2.05,1.40,.85,.35,-.02];pv=None
        for i in range(10):
            e=ends[i];b=V3(.36,-1.98-.05*min(i,6),zs[i]) if i<7 else pv;m=.5*(e+b)+V3(0,-.18,-.10 if i<5 else -.42);v=np.linspace(0,1,20)[:,None];c=(1-v)**2*e+2*v*(1-v)*m+v*v*b;pv=c[7]
            for sd in(-1,1):s.K.append(c*[sd,1,1]);s.KR.append(np.linspace(.18,.15,20))
        st=[(-.62,4.05),(-.30,4.18),(.30,4.18),(.62,4.05),(.44,3.35),(.30,3.0),(.44,1.2),(.42,.35),(.22,-.15),(.10,-.75),(-.10,-.75),(-.22,-.15),(-.42,.35),(-.44,1.2),(-.30,3.0),(-.44,3.35)];s.st=extrude('stern',[st],.26,s.bm,.09);n=13;V=[];F=[];o=0;cy=lathe('vtmp',[(0,-.5),(.80,-.5),(.92,-.42),(.80,0),(.92,.42),(.80,.5),(0,.5)],s.bm,28);v,f=verts(cy).copy(),faces(cy);bpy.data.objects.remove(cy);s.sp=Swarm('spine',n,s.bm,v,f);s.sp.set(np.stack([0*(k:=np.arange(n)),1.75+0*k,3.92-.68*k],1),np.tile([[.62,.52,.56]],(n,1)));dk=Swarm('disc',n-1,s.cm,v,f);dk.set(np.stack([0*(k:=np.arange(n-1)),1.75+0*k,3.58-.68*k],1),np.tile([[.56,.46,.14]],(n-1,1)));s.o=None
    def set(s,k=0.,t=0.):
        """k: 0 normal .. 1 pressed in"""
        f=lambda P:[q*V3(1-.13*k,1-.16*k,.85)+V3(0,.10*k,-.12) for q in P];a=tubes('ribs',f(s.P),s.R,s.bm,12);b=tubes('cost',f(s.K),s.KR,s.cm,12);s.st.matrix_world=TR(0,-2.05*(1-.16*k)+.10*k-.03,-.12)@Matrix.Diagonal((1,1,.85,1))@RX(math.pi/2-.10);return a,b
class HeartIn:
    """a small heart in its place between the lungs, tip to the body's left"""
    def __init__(s,k=.62):
        s.H=Heart();s.k=k
    def set(s,t,grow=1.):
        a=(t%1.15);b=math.sin(min(a/.34,1)*math.pi)**1.2 if a<.34 else 0.;s.H.beat(b);s.H.g.matrix_world=TR(.35,-.75,-1.05)@SC(s.k*grow)
def lungs_():                                            # half the size, a fifth of the size, folded flat
    st=0 if A0<9 else 1 if A0<19 else 2 if A0<29 else 3;night((0,0,.5),14,(.10,.10,.34) if st<2 else (.03,.10,.26),(.014,.013,.09) if st<2 else (.004,.012,.05));L=Lungs();rb=Ribs(.13);rb.set(0);n=420;sw=Swarm('sea',n,glow('seam',(.10,.45,1.),1.4,.9),sub=2);sw.o.visible_shadow=False;g=np.random.default_rng(5);wi=g.integers(0,len(L.PA),n);wp=g.uniform(0,1,n)
    pr=[arrow('pq%d'%i,(0,0,0),(1,0),.01,.01,(.25,.75,1.)) for i in range(6)];ds=[(1,0,2.4),(1,0,-.2),(1,0,-2.8),(-1,0,2.4),(-1,0,-.2),(-1,0,-2.8)]
    if st==0:T=when('squeezed') if A0<1 else -9
    def fr(t):
        k=lerp(1.,.5,S(T-.4,T+.9,t)) if st==0 and A0<1 else .5 if st==0 else lerp(.5,.2,S(A0+1.1,A0+2.4,t)) if st==1 else lerp(.07,.60,S(A0+.5,A0+2.6,t)) if st==2 else lerp(.35,.05,S(A0+.5,A0+2.4,t));k*=1+.02*math.sin(3*t);w=1. if st<2 else 0. if st==2 else 1-S(A0+.6,A0+2.6,t);L.set(t,k,w if st!=1 else .75)
        if st==2:                                        # water has filled every airway
            u=((wp+.16*t)%1)*S(A0-.2,A0+2.4,t);P=np.array([[np.interp(u[j]*L.ds[i][-1],L.ds[i],L.PA[i][:,a]) for a in range(3)] for j,i in enumerate(wi)]);q=k**(1/3);P=L.car+(P-L.car)*q;zt=wp*4.8+1.75;top=np.arange(n)%3==0;P[top]=np.stack([.18*np.cos(wi+3*t),-.25+.1*np.sin(wi+3*t),1.75+((wp-.2*t)%1)*4.8],1)[top];sw.set(P+V3(0,-.15,0),np.full(n,.06))
        else:sw.set(np.zeros((n,3)),np.full(n,1e-5))
        pp=S(A0+.4,A0+1.,t) if st in(0,1,3) else 0
        for i,(d,_,z) in enumerate(ds):o=arrow('pq%d'%i,(-d*(4.75-.35*math.sin(5*t+i)),-1.2,z),(d,0),1.9*max(pp,.01),.26*max(pp,.01),(.25,.75,1.));show(pp>.02 and st!=3,o)
        u=U(t);look(lerp((-6.5,-30,3.4),(5.,-25,1.4),u),lerp((0,0,1.0),(0,0,.4),u),64,t,.004,roll=lerp(-.04,.03,u))
    return fr
def ribs_():                                             # the ribs should be in trouble; the blood holds the chest open
    sec=A0>3;night((0,0,.5),14,(.22,.06,.16),(.035,.006,.035)) if not sec else night((0,0,.5),14,(.05,.17,.40),(.006,.02,.075));rb=Ribs();L=Lungs(fine=4);h=HeartIn();bl=[ball('bf%d'%i,(0,0,0),1.,glow('bfm',(.95,.05,.04),.9,.62,edge=1.1),4) for i in(0,1)]
    for o in bl:o.visible_shadow=False
    ds=[(1,2.9),(1,.2),(1,-2.4),(-1,2.9),(-1,.2),(-1,-2.4)]
    def fr(t):
        q=t-A0;k=S(.4,1.5,q)*(.85+.10*math.sin(17*t)) if not sec else .85*(1-S(.3,1.1,q));rb.set(k);L.set(t,.2,.6);h.set(t,1.+(.12 if sec else 0));g=1. if sec else .0
        for i,o in enumerate(bl):o.matrix_world=TR((-1.75,1.95)[i],.15,-.4)@Matrix.Diagonal((1.6*g+1e-3,1.4*g+1e-3,2.9*g+1e-3,1))
        show(sec,*bl);j=.05*k*math.sin(43*t) if not sec else 0.
        for i,(d,z) in enumerate(ds):
            o=arrow('ra%d'%i,(-d*(4.9-.5*k),-1.4,z),(d,0),2.1,.30,(.25,.75,1.)) if not sec else arrow('ra%d'%i,(d*(4.9+.5*S(.3,1.1,q)),-1.4,z),(d,0),1.7*max(S(.3,.8,q),.01),.28,(1.,.20,.12))
        u=U(t);look(lerp((-9,-30,5.),(5.5,-26,2.6),u)+V3(j,0,j),lerp((0,0,.2),(0,0,.0),u),62,t,.004,roll=lerp(-.06,.04,u))
    return fr
# ---------- blood moves to the chest ----------
def shift_():                                            # blood leaves the arms and legs and rushes into the chest
    night((0,0,9),17,(.05,.12,.34),(.006,.014,.07));h=Human('male','gh');f=[q for q,g in zip(h.F,h.G) if g=='body'];o,mv=h.build('gh',f,glow('ghm',(.35,.75,1.),1.0,.80,edge=-1.7),None,2);P={'upperarm01.R':((0,1,0),-12),'upperarm01.L':((0,1,0),12)};b0=V3(0,0,8.45);mv(h.pose(P)+b0);o.visible_shadow=False;J=lambda b,e=False:(np.array(h.M[b])@np.r_[h.tail[b] if e else h.head[b],1])[:3]+b0;ch=V3(0,J('spine02')[1]-.35,J('upperarm01.L')[2]-1.35);LN=[]
    for sd in'LR':
        sg=1 if sd=='L' else -1
        for i in(2,3,4,5):LN.append([J('finger%d-3.%s'%(i,sd)),J('finger%d-1.%s'%(i,sd)),J('wrist.'+sd),J('lowerarm01.'+sd),J('upperarm01.'+sd),ch+V3(sg*.9,0,.9),ch+V3(sg*.6,0,0)])
        for i in(0,1,2):LN.append([J('foot.'+sd,True),J('foot.'+sd),J('lowerleg01.'+sd)+V3(.12*(i-1),.1,0),J('upperleg01.'+sd)+V3(.2*(i-1),0,-.3),V3(sg*.22,.1,J('upperleg01.L')[2]+1.2),V3(sg*.18,.1,ch[2]-1.6),ch+V3(sg*.5,0,-.4)])
    rs=[]
    for q in LN:
        q=np.array(q);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,d[-1],80);c=np.stack([np.interp(u,d,q[:,a]) for a in range(3)],1)
        for _ in range(12):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
        rs.append(c)
    vs=tubes('ves',rs,[np.linspace(.03,.09,80) for _ in rs],glow('vesm',(.75,.03,.05),.8,.55),8);vs.visible_shadow=False;n=900;sw=Swarm('bld',n,glow('bldm',(1.,.10,.07),1.5,1.),sub=2);sw.o.visible_shadow=False;g=np.random.default_rng(3);li=g.integers(0,len(rs),n);ph=g.uniform(0,1,n);of=g.normal(0,.10,(n,3));D=g.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];D*=g.uniform(.2,1,n)[:,None]**(1/3);sd=np.where(g.random(n)<.5,-1,1);end=ch+np.stack([sd*.72,0*sd-.05,0*sd-.35],1)+D*V3(.56,.50,1.05);T=when('rushes')-1.2 if A0<1 else -9;co=ball('core',(0,0,0),1.,glow('corem',(1.,.10,.05),1.0,.7,edge=1.5),5);co.visible_shadow=False;sp=g.uniform(.75,1.25,n)
    lg=[ball('lg%d'%i,(0,0,0),1.,glow('lgm',(.55,.95,1.),1.0,.55,edge=-1.6),4) for i in(0,1)]
    for q in lg:q.visible_shadow=False
    def fr(t):
        a=np.clip((t-T)*.55*sp,0,None);u=np.clip(ph*.98+a,0,1.);inn=ph*.98+a>=1;Q=np.array([rs[i][min(int(x*79),79)] for i,x in zip(li,u)])+of*np.where(inn,0,1)[:,None];w=np.clip(ph*.98+a-1,0,.4)/.4;Q=Q*(1-w[:,None])+(end+.05*np.stack([np.sin(3*t+ph*50),0*ph,np.cos(3*t+ph*70)],1))*w[:,None];sw.set(Q,.085*(.8+.2*np.sin(5*t+ph*40)));k=float(inn.mean());co.matrix_world=TR(*(ch+V3(0,.1,-.3)))@SC((1.55+.08*math.sin(6*t))*k)
        for i,q in enumerate(lg):q.matrix_world=TR(*(ch+V3((-.72,.72)[i],-.1,-.3)))@Matrix.Diagonal((.36,.40,.72,1))
        u=U(t);look(lerp((-7,-38,11),(6,-33,12),u),lerp((0,0,9.0),(0,0,9.8),u) if A0<1 else ch+lerp((0,0,-.3),(0,0,-.4),u),64,t,.004,roll=lerp(-.05,.05,u))
    return fr
def bubbles_():                                          # on the way up, bubbles formed in the blood
    night((0,0,0),13,(.40,.05,.07),(.09,.006,.02));X=np.linspace(-24,24,220);halftube('vsl',X,5.2+.12*np.sin(X*.4),6.3,-math.pi/2-.15,math.pi/2+.15,mat('wall',rough=.3,coat=.6,bump=.12,bscale=2,bdist=.05,attr=True),(.80,.22,.20),(.93,.52,.46),90,nuc=22,seed=3);n=64;R=RBC(n);g=np.random.default_rng(4);x0=g.uniform(0,48,n);an=g.uniform(-1.2,math.pi+1.2,n);r=4.*g.uniform(0,1,n)**.5;D=g.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];m=13;bx=g.uniform(0,40,m);ba=g.uniform(.2,2.9,m);br=2.6*g.uniform(0,1,m)**.5;bt=g.uniform(0,2.8,m);bz=g.uniform(.7,2.,m);bs=Swarm('gas',m,glass('gasm',(.85,.97,1.),.05,.62),sub=4);hl=Swarm('gash',m,glow('gashm',(1,1,1),1.6,.95),sub=2)
    for o in(bs.o,hl.o):o.visible_shadow=False
    def fr(t):
        slow=lerp(9.,4.,S(1,5,t));q=t*7;x=(x0+q)%48-24;k=.7;R.set(np.stack([x,.6-r*np.sin(an)*-1*.55-.2,r*np.cos(an)],1),D+np.stack([.4*np.sin(t+an),.4*np.cos(t*1.2+an),0*an],1),size=.42,wob=.04,t=t);X_=(bx+5.2*t)%44-22;gr=bz*np.clip((t+1.4-bt)/3.2,.05,1.)**.6;w=.06*np.sin(7*t+ba*5);C=np.stack([X_,-.6-br*np.sin(ba)*.4,br*np.cos(ba)+.3],1);bs.set(C,np.stack([gr*(1+w),gr*(1-w),gr*(1-w)],1));hl.set(C+np.stack([-.36*gr,-.72*gr,.52*gr],1),gr*.11);u=U(t);look(lerp((-9,-23,4),(5,-17,1.6),u),lerp((-1,0,.2),(.5,0,0),u),50,t,.005,roll=lerp(-.07,.06,u))
    return fr
