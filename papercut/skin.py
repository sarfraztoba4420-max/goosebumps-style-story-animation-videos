"""Fingertip, paper and skin close-ups of the paper cut reel. Finger and skin: 1 unit = 1 mm."""
from props import *
from flesh import *
PAPERC=V3(.93,.91,.86);YEL=(1.,.70,.06);ZC=-9.6;EDGE=-7.15
class Tip:
    """the fingertip with a thin cut across the print, and the sheet that makes it"""
    def __init__(s):
        world(top=(.10,.50,.62),low=(.03,.28,.40));light((-28,-46,30),(0,0,-10),46000,24);light((34,-34,-6),(0,0,-10),15000,26,(1,.92,.84));light((10,40,26),(0,0,-6),16000,24,(.8,.9,1))
        F=s.F=Finger(zlo=-52.);P,N=F.P,F.N;s.fr=sm(0,.3,-N[:,1]);s.dz=P[:,2]-ZC-.10*P[:,0]-.10*np.sin(P[:,0]*1.3);s.x=P[:,0]
        U,W=np.meshgrid(np.linspace(0,1,90)**1.0,np.linspace(0,1,60),indexing='ij');s.U,s.W=U,W;C=np.broadcast_to(PAPERC,U.shape+(3,)).copy()
        for i in range(12):C=mix(C,[.16,.19,.30],sm(.010,.006,np.abs(W-.16-.07*i))*sm(.06,.075,U)*(.6 if i%4 else .0))
        s.o=mesh('ps',np.zeros((U.size,3)),gridfaces(90,60),mat('papf',rough=.7,bump=.15,bscale=3,bdist=.03,attr=True),C.reshape(-1,3));q=s.o.modifiers.new('t','SOLIDIFY');q.thickness=.13
        s.b=ball('bead',(0,0,0),(1,1,1),mat('blood',(.50,.008,.012),.10,coat=1.),4)
    def sheet(s,c,lift=0.,L=60.,wob=0.,es=(0,-.82,-.57)):
        """c: x of the corner that slides over the skin; lift: distance from the skin"""
        ex=nrm(V3(1,0,.10));es=nrm(V3(*es));n=np.cross(ex,es);o=V3(c,EDGE-lift,ZC+.10*c);mesh('ps',o-s.U[...,None]*70*ex+s.W[...,None]*L*es+((.9+wob)*np.sin(s.W*3.0)*s.W+.35*np.sin(s.U*7+1)*s.W)[...,None]*n*2.2)
    def set(s,cut=-9.,open_=0.,red=0.,bead=0.,bend=0.,t=0.):
        """cut: the skin is cut from this x on; open_: extra width; bend: degrees in the last joint"""
        F=s.F;P,N=F.P,F.N;L=sm(4.6,3.5,np.abs(s.x+.1))*sm(cut-.15,cut+.35,s.x)*s.fr;w=.13+.42*open_*np.clip(1-(s.x/4.4)**2,0,1);m=np.exp(-(s.dz/w)**4)*L;lip=np.exp(-((np.abs(s.dz)-w-.24)/.20)**2)*L
        C=mix(F.C,[.80,.10,.07],np.clip(np.exp(-(s.dz/(1.5+2.6*red))**2-(s.x/(3.6+2.*red))**2)*red*s.fr*1.15,0,.85));C=mix(C,[.90,.42,.34],lip*.5);C=mix(C,[.42,.008,.012],m*.97);Q=P+N*(-(.40+.5*open_)*m+(.10+.12*open_)*lip)[:,None]
        a=math.radians(bend)*sm(-22.,-13.,P[:,2]);py,pz=-1.0,-17.4;y,z=Q[:,1]-py,Q[:,2]-pz;Q=np.stack([Q[:,0],py+y*np.cos(a)-z*np.sin(a),pz+y*np.sin(a)+z*np.cos(a)],1);F.set(Q,C)
        i=np.argmin((s.x-1.3)**2+s.dz**2+(N[:,1]>0)*99);show(bead>.02,s.b);r=.95*bead;s.b.matrix_world=Matrix.Translation(tuple(Q[i]+V3(0,-.25*r,-.10*r)))@Matrix.Diagonal((r*1.02,r*.80,r*1.0,1))
class Edge:
    """the edge of a sheet of paper, enormously enlarged: x along the edge, the edge looks towards -y"""
    @staticmethod
    def jag(x): x=np.asarray(x,float);k=x/3.1+.35*np.sin(x*.41);f=k-np.floor(k);return 1.55*np.where(f<.62,f/.62,(1-f)/.38)*(.55+.9*vnoise(np.floor(k)*.77+7,0*x+2,3))+.75*(fbm(x*1.1+9,0*x+4,5)-.47)
    def __init__(s):
        world(top=(.10,.50,.62),low=(.03,.28,.40),k=.75);light((-16,-18,20),(0,0,0),5600,9);light((20,-14,4),(0,0,0),2000,10,(1,.88,.74));light((0,22,16),(0,4,0),3000,12,(.75,.88,1));light((0,-12,-16),(0,0,0),700,10,(.6,.8,1))
        x=np.linspace(-42,42,1300);q=np.r_[np.linspace(0,1,150)**2.2];y0=q[::-1]*30;Y=np.r_[y0,np.zeros(22),y0[::-1]];Z=np.r_[0*y0-1.3,np.linspace(-1.3,1.3,22),0*y0+1.3];X,Yg=np.meshgrid(x,Y,indexing='ij');Zg=np.broadcast_to(Z,X.shape);J=s.jag(X);k=np.exp(-Yg/1.9);r=1-np.clip(1-np.abs(Zg)/1.3,0,1)
        fib=(1-np.abs(2*fbm(X*.32+.8*fbm(X*.2,Yg*.2,3),Yg*.9+Zg*.5+40,12,4)/.92-1))**4;ny=Yg-J*k-(.55*(1-(Zg/1.3)**2)+.55*(fbm(X*2.2+5,Zg*2.2+Yg+9,8)-.47))*np.exp(-Yg/.8);nz=Zg*(1-.28*k*np.clip(J,0,2)/2)+np.sign(Zg)*(np.abs(Zg)>1.29)*(.34*fib+.20*(fbm(X*.5,Yg*.5,4)-.47))
        C=mix(np.broadcast_to(PAPERC*.93,X.shape+(3,)),[.99,.98,.95],fib);C=mix(C,PAPERC*[.80,.74,.62],np.exp(-Yg/1.2)*.35*(1-fib));mesh('edge',np.stack([X,ny,nz],-1),gridfaces(1300,len(Y)),mat('edgem',rough=.8,bump=.3,bscale=3,bdist=.05,attr=True),C.reshape(-1,3))
        r=np.random.default_rng(4);P=[];R=[];K=[];u=np.linspace(0,1,14)
        for i in range(330):
            a=r.uniform(-40,40);on=i%3==0;l=r.uniform(1.2,3.6);h=r.uniform(-1.1,1.1);d=nrm(V3(r.normal(0,1.1),-1.,r.normal(0,.55)));b=V3(a,-float(s.jag(a))+.5,h)
            if on:b=V3(a,r.uniform(.5,14),1.42);d=nrm(V3(r.normal(0,1),r.normal(0,.6),.02));l*=1.8
            c=r.normal(0,.5,3)*(1 if not on else V3(1,1,0));P.append(b+np.outer(u,d)*l+np.outer(u**2,c)*l*.5);R.append((.13 if not on else .17)*r.uniform(.6,1.2)*np.clip((1-u)*4+.15,0,1));K.append(PAPERC*r.uniform(.9,1.07))
        tubes('fib',P,R,mat('fibm',rough=.6,coat=.1,attr=True),7,K)
        n=30;T=3.1;pts=[(-48,-2.4)]
        for i in range(n):pts+=[(-48+T*i,-2.4),(-48+T*(i+.62),-5.1)]
        pts+=[(-48+T*n,-2.4),(-48+T*n,9),(-48,9)];s.saw=extrude('saw',[pts[1:]],.7,mat('sawm',(.80,.84,.90),.32,metal=.55,coat=.4,bump=.10,bscale=1.5,bdist=.02),.10,2)
class Slab:
    """a block of fingertip skin with a cut at x=0, moved to x=ox, with its nerves"""
    def __init__(s,name,deep,ox=0.,x=(-4.,4.),seed=0,wall=1.5,n=26,depth=5.6,small=False):
        s.n=name;s.d=deep;s.ox=ox;s.B=Block(x,7.,depth,deep,99.,*((400,130,300) if not small else (300,90,240)),derm=3.3,epi=.42,seed=seed,name=name);r=np.random.default_rng(seed+3);s.g=.0
        t=np.r_[np.linspace(x[0]+.35,x[1]-.35,n)+r.normal(0,.07,n)];z=-r.uniform(.17,.40,n);ne=9;t=np.r_[t,np.where(np.arange(ne)%2,.012,-.012)];z=np.r_[z,-np.linspace(.22,min(deep,2.4)*.93,ne)];s.end=np.r_[np.zeros(n,bool),np.ones(ne,bool)]
        s.end|=(np.abs(t)<.02);u=np.linspace(0,1,46);roots=np.array([-2.7,-1.0,.95,2.8])*(x[1]/4.);s.P=[]
        for a,b,e in zip(t,z,s.end):
            q=roots[np.argmin(np.abs(roots-a)+(roots*a<0)*9)];z0=-depth+.02;mid=lerp(-2.3,-1.15,r.random()) if not e else b-.55-.2*r.random();P0=V3(q,0,z0);P1=V3(q+.10*(a-q),0,-3.1);P2=V3(lerp(q,a,.85),0,mid);P3=V3(a if not e else a,0,b)
            if e:P2=V3(a+np.sign(a)*(.45+.25*r.random()),0,b-.45)
            c=(1-u)[:,None]**3*P0+3*((1-u)**2*u)[:,None]*P1+3*((1-u)*u*u)[:,None]*P2+(u**3)[:,None]*P3;w=.05*np.sin(u*19+a*7)*np.sin(math.pi*u);c[:,0]+=w*(1-.5*e);c[:,2]+=.03*np.sin(u*23+a*5)*np.sin(math.pi*u);c[:,1]=-(.12+.26*sm(2.6,3.4,-c[:,2]));s.P.append(c)
        s.R=[lerp(.052,.022,u) if not e else lerp(.052,.040,u) for e in s.end];s.nm=mat('nerve_'+name,YEL,.28,coat=.6,emit=YEL,es=.25);s.pu=Swarm('pu'+name,len(s.P),glow('pum_'+name,(1.,.95,.62),1.6,1.),sub=2);s.pu.o.visible_shadow=False;s.kn=Swarm('kn'+name,int(s.end.sum()),mat('knm_'+name,(.95,.10,.05),.25,coat=.6,emit=(1.,.12,.04),es=1.),sub=3);s.ph=r.uniform(0,1,len(s.P));s.vessels();s.tone=lambda n,v,C:np.clip(C*V3(1.17,1.30,1.42),0,1) if 'top' in n else C
    def vessels(s):
        r=np.random.default_rng(11);s.VP=[];s.VR=[];C=[]
        for z0,rad,c in((-1.75,.050,(.80,.03,.03)),(-2.25,.075,(.72,.02,.03)),(-2.85,.085,(.16,.12,.50))):
            for sd in(-1,1):
                x=np.linspace(.0,4.,50);s.VP.append(np.stack([sd*x,0*x-.16-.10*(z0>-2),z0+.16*np.sin(x*2.1+z0*3)*sm(0,.6,x)+.05*np.sin(x*5)*sd*sm(0,.8,x)],1));s.VR.append(np.full(50,rad));C.append(V3(*c))
        for sd in(-1,1):
            for x0 in(.55,1.35,2.2,3.1):                     # little loops that rise towards the ridges
                u=np.linspace(0,1,30);h=1.05+.12*r.random();s.VP.append(np.stack([sd*x0+.10*np.sin(u*math.pi*2)*.6+.09*(u-.5)*2,0*u-.10,-1.75+h*np.sin(u*math.pi)**.6],1));s.VR.append(np.full(30,.024));C.append(V3(.85,.05,.05))
        s.VC=C;s.vm=mat('ves_'+s.n,rough=.25,coat=.7,attr=True)
    def move(s,G,lift=0.,bend=0.):
        f=gape(G,s.d*1.02,99.,1.9,lift)
        def g(v,sd): o=f(v,sd);o[:,2]+=.045*np.cos(TAU*(v[:,0]+.25*np.sin(v[:,1]*.8))/.52)*np.exp(v[:,2]/.12);o[:,0]+=s.ox;return o
        return g
    def set(s,G,t,es=.25,fire=0.,ends=0.,lift=.06,rate=1.4,col=YEL):
        g=s.move(G,lift);s.B.set(g,s.tone);tubes('ve'+s.n,[g(p,1. if p[-1,0]>0 else -1.) for p in s.VP],s.VR,s.vm,8,s.VC);Q=[g(p,1. if p[-1,0]>=0 else -1.)-V3(0,.03,0) for p in s.P];s.Q=Q;tubes('nv'+s.n,Q,s.R,s.nm,8);tint(s.nm,col=col,emit=col,es=es)
        a=(t*rate+s.ph)%1.;k=(1-a)*45;i=k.astype(int).clip(0,44);f=k-i;C=np.array([lerp(q[j],q[min(j+1,45)],h) for q,j,h in zip(Q,i,f)])-V3(0,.05,0);s.pu.set(C,.052*fire*np.sin(math.pi*a)**.5*(1+.6*s.end));E=np.array([q[-1] for q,e in zip(Q,s.end) if e])-V3(0,.03,0);s.kn.set(E,np.full(len(E),.052*ends*(1+.22*math.sin(17*t))))
class Blood:
    """blood that fills the open cut of a slab, rounds over the top and dries"""
    def __init__(s,sl):
        s.s=sl;s.m=mat('bl_'+sl.n,rough=.12,coat=1.,bump=.25,bscale=5,bdist=.04,attr=True);s.u,s.v=np.meshgrid(np.linspace(-1,1,60),np.linspace(0,1,120),indexing='ij');s.a,s.y=np.meshgrid(np.linspace(-1,1,70),np.linspace(0,1,120)*7,indexing='ij')
    def set(s,G,L,dome,dry,t):
        d=s.s.d;hw=lambda z:G*np.clip(1+z/(d*1.02),0,1)**.75;u,v=s.u,s.v;z=-d*.985+(L+d*.985)*v;w0=(hw(L)*1.03+.015)+.30*sm(.0,.25,np.float64(dome))*(L>-.05);x=u*lerp(hw(z)*1.03+.015,w0,v**14);n=fbm(x*3+20,z*3+20,5);top=dome*(1-np.clip(np.abs(u),0,1)**2.4)*v**6;y=-.075-(.10*(1-u**2)*(1-.3*dry)+.10*dry*(n-.4))*(1-v**10)
        wet=mix(np.broadcast_to(V3(.60,.012,.018),x.shape+(3,)),[.36,.004,.010],n);sc=mix(np.broadcast_to(V3(.20,.030,.022),x.shape+(3,)),[.09,.012,.012],n);C=wet*(1-dry*v[...,None]**.5)+sc*(dry*v[...,None]**.5);mesh('bf'+s.s.n,np.stack([x+s.s.ox,y,z+top],-1),gridfaces(60,120),s.m,C.reshape(-1,3))
        w=(hw(L)*1.03+.015)+.30*sm(.0,.25,np.float64(dome))*(L>-.05);n=fbm(s.a*2+30,s.y*1.6+30,7);z=L+dome*(1-np.abs(s.a)**2.4)+.12*dry*(n-.45)+.02*np.sin(3*s.y+4*t)*(1-dry)*(1-s.a**2);wet=mix(np.broadcast_to(V3(.60,.012,.018),n.shape+(3,)),[.36,.004,.010],n);sc=mix(np.broadcast_to(V3(.22,.034,.024),n.shape+(3,)),[.09,.012,.012],n);mesh('bt'+s.s.n,np.stack([s.a*w+s.s.ox,s.y-.07,z],-1),gridfaces(70,120),s.m,(wet*(1-dry)+sc*dry).reshape(-1,3))
        tint_=s.m.node_tree.nodes.get('Principled BSDF').inputs;tint_['Roughness'].default_value=.12+.45*dry;tint_['Coat Weight'].default_value=1-.8*dry
