"""Reel: the tongue that wraps around a woodpecker's skull. 1 unit = 1 cm; the bird looks to the right (+x), its right side faces the camera. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from extras import *
CUT=[0,2.20,5.30,7.38,9.80,12.80,15.72,17.14,19.55]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
PV=V3(-5.5,0,-11.);BX=7.55                               # neck pivot; surface of the tree
def bend(p,a):
    """leans the head back by angle a around the neck"""
    w=sm(-13.,-3.,p[:,2])*a;q=p-PV;c,s=np.cos(w),np.sin(w);return np.stack([q[:,0]*c+q[:,2]*s*-1,q[:,1],q[:,0]*s+q[:,2]*c],1)+PV
BM=lambda a:TR(*PV)@RY(-a)@TR(*(-PV))
def feathers(p):
    q=np.stack(p,-1) if isinstance(p,(list,tuple)) else p;return q
def bodyf(p):
    d=ell(p,(-.35,0,.45),(2.75,2.05,2.25));d=smin(d,ell(p,(1.35,0,-.10),(1.55,1.30,1.25)),.8);d=smin(d,seg(p,(-1.2,0,-.6),(-4.6,0,-10.),1.85,2.6),1.6);d=smin(d,ell(p,(-4.3,0,-15.),(4.0,4.1,7.2)),2.2);d=smin(d,seg(p,(-4.0,0,-20.),(-.5,0,-27.),2.9,1.3),1.6);d=smin(d,seg((p[0],p[1]*.62,p[2]),(-1.8,0,-25.),(4.6,0,-35.),1.25,.45),1.0);return d
def crestf(p):
    d=1e9
    for i,(a,b,r) in enumerate((((1.4,0,2.05),(-2.6,0,4.1),.62),((.4,0,2.35),(-3.7,0,4.5),.62),((-.6,0,2.2),(-4.6,0,4.0),.66),((-1.4,0,1.6),(-4.9,0,2.9),.60))):d=np.minimum(d,seg(p,a,b,r,.10)) if i==0 else smin(d,seg(p,a,b,r,.10),.35)
    return d
def birdcol(v):
    x,y,z=v.T;ay=np.abs(y);n=n3(v,1.6,3)-.47;st=np.sin(9*(x*.35+z*.94)+5*n3(v,.8,4));blk=V3(.022,.024,.032);C=mix(np.broadcast_to(blk,v.shape),[.060,.070,.095],np.clip(st,0,1)*.6);wh=V3(.86,.84,.78)
    path=np.interp(x,[-2.6,-1.6,0,2.2,3.0],[-3.2,-1.4,-.55,-.35,-.3]);C=mix(C,wh,sm(.42,.30,np.abs(z-path)+.10*n)*(x>-2.6)*sm(-5,-3,z));nx=-1.55-(z+2.2)*.42;C=mix(C,wh,sm(.75,.55,np.abs(x-nx-.3*0)+.2*n)*sm(-1.7,-2.3,z)*sm(-10.,-8.8,z)*sm(.5,.9,ay));C=mix(C,wh,sm(.16,.10,np.abs(z-(1.52-.10*(x-1.2)**2)))*sm(-1.4,-.8,x)*sm(2.6,2.2,x)*.9);C=mix(C,[.70,.03,.015],sm(1.62,1.80,z+.15*n)*sm(-9,-8,z)*(z>0));C=mix(C,[.72,.03,.015],sm(.30,.20,np.abs(z+1.02+.05*x))*sm(.9,1.3,x)*sm(3.1,2.7,x))
    wg=sm(-9.8,-11.,z)*sm(1.6,2.2,ay)*(x<-1.5);bars=sm(.35,.15,np.abs(((z*.9+x*.3)%3.2)-1.6))*(np.modf(np.abs(np.sin(np.floor((z*.9+x*.3)/3.2)*7.7+np.floor(x*1.4)*3.1)*43.7))[0]>.45);return mix(C,wh,wg*bars*.85*sm(-23,-21,z))
class Bird:
    """solid=True: with feathers; else see-through. set(a) leans the head back"""
    def __init__(s,solid=True,body=True,alpha=.62):
        s.solid=solid;v,f=iso(bodyf,(-9.2,-4.8,-36.5) if body else (-6.5,-3.2,-9.),(3.6,4.8,3.4),.24);m=mat('feath',rough=.52,coat=.18,bump=.45,bscale=3.2,bdist=.06,attr=True) if solid else glow('xr',(.16,.55,1.),1.05,alpha,edge=-1.6);u=v+(0 if not solid else nrm3(v)*(.05*(n3(v,2.2,8)-.47))[:,None]);s.v=u;s.o=blob('bird',u,f,m,birdcol(v) if solid else None);w,g=iso(crestf,(-5.6,-.95,1.),(2.3,.95,5.2),.10);n=n3(w*V3(.8,2.5,2.5),1.3,5)-.47;s.cv=w;s.c=blob('crest',w,g,mat('crest',rough=.5,coat=.2,bump=.5,bscale=4,bdist=.05,attr=True) if solid else glow('xr2',(1.,.22,.18),1.1,alpha*.8,edge=-1.6),mix(np.broadcast_to(V3(.80,.030,.012),w.shape),[.34,.008,.006],np.clip(.5+2.2*n+.4*np.sin(w[:,2]*7+w[:,0]*5),0,1)*.75) if solid else None)
        dk=mat('bill',(.16,.17,.20),.30,coat=.5,bump=.15,bscale=2,bdist=.02) if solid else glow('xr3',(.35,.65,1.),1.0,alpha*.7,edge=-1.6);F=lambda p:np.maximum(seg((p[0],p[1],(p[2]+.02)*1.12),(1.4,0,.05),(7.2,0,-.06),1.02,.20),p[0]-7.42);up=lambda p:smax(F(p),-.10-p[2],.06);lo=lambda p:smax(F(p),p[2]+.16,.06);s.b=[]
        for n_,q in(('bup',up),('blo',lo)):w,g=iso(q,(.6,-1.2,-1.2),(7.7,1.2,1.2),.075);s.b.append(blob(n_,w,g,dk))
        s.e=[]
        if solid:
            for q in(-1,1):s.e+=[ball('eye%d'%q,(1.22,q*1.62,.72),(.47,.34,.47),mat('iris',(.95,.62,.05),.08,coat=1.),4),ball('pup%d'%q,(1.27,q*1.90,.73),(.24,.10,.24),mat('pupil',(.004,.004,.006),.05,coat=1.),4),ball('gl%d'%q,(1.37,q*1.99,.84),(.06,.03,.06),glow('eg',(1,1,1),1.6),2),lathe('ering%d'%q,[(.47+.05*math.cos(a),.05*math.sin(a)) for a in np.linspace(0,TAU,9)],mat('ering',(.03,.03,.035),.5),40)];s.e[-1].matrix_world=TR(1.22,q*1.70,.72)@RX(math.pi/2)
        s.r=[(o,o.matrix_world.copy()) for o in s.b+s.e]
        if body and solid:
            lg=mat('leg',(.20,.22,.25),.5,bump=.3,bscale=4,bdist=.02);P=[]
            for q in(-1,1):
                k=V3(-1.2,q*1.9,-19.);an=V3(4.7,q*1.7,-17.6);P.append(np.array([k,lerp(k,an,.5)+V3(0,0,-.5),an]));
                for a,b in(((2.7,.5,2.1),1),((2.6,-.6,1.7),1),((2.6,.7,-1.9),1),((2.5,-.4,-1.5),1)):P.append(np.array([an,an+V3(a[0]*.75,a[1],a[2]*.55),an+V3(a[0],a[1]*1.2,a[2])]))
            u=np.linspace(0,1,14);Q=[np.stack([np.interp(u,[0,.5,1],p[:,i]) for i in range(3)],1) for p in P];tubes('legs',Q,[np.interp(u,[0,1],(.62,.34) if i%5==0 else (.28,.10)) for i in range(len(Q))],lg,10)
    def set(s,a=0.,gape=0.):
        for o,v in((s.o,s.v),(s.c,s.cv)):o.data.vertices.foreach_set('co',bend(v,a).astype(np.float32).ravel());o.data.update()
        M=BM(a)
        for i,(o,m) in enumerate(s.r):o.matrix_world=M@(TR(1.4,0,-.1)@RY((-.05,.30)[i]*gape)@TR(-1.4,0,.1) if i<2 else Matrix())@m
        return M
def nrm3(v): c=v-V3(-2,0,-6)*sm(2,-4,v[:,2])[:,None];return c/(np.linalg.norm(c,axis=1)[:,None]+1e-6)
class Inside:
    """skull, brain and the tongue with its two long horns"""
    K=np.array([(22,0,-.14),(14,0,-.14),(7.0,0,-.14),(4.2,0,-.22),(2.2,0,-.55),(.9,.22,-1.30),(-.5,.95,-2.05),(-2.0,1.42,-1.85),(-3.05,1.36,-.75),(-3.18,1.05,.75),(-2.45,.62,2.05),(-1.0,.33,2.72),(.45,.12,2.55),(1.55,-.12,1.85),(2.35,-.34,1.02),(2.75,-.42,.62)])
    def __init__(s,skull=True,brain_=True,col=(1.,.12,.22)):
        k=s.K;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))];u=np.linspace(0,d[-1],1600);import numpy.polynomial as _;s.path=[]
        for q in(1,-1):
            p=np.stack([np.interp(u,d,k[:,i]*(1 if i!=1 else 1)) for i in range(3)],1);y=np.interp(u,d,np.where(k[:,0]>-9,k[:,1],0));fin=u>d[12];y=np.where(fin,np.interp(u,[d[12],d[15]],[q*.12*1.,-.42]) if q>0 else np.interp(u,[d[12],d[13],d[15]],[-.12,-.30,-.62]),q*np.abs(y));p[:,1]=y;w=np.exp(-(np.arange(-45,46)/22.)**2);w/=w.sum();s.path.append(np.stack([np.convolve(np.pad(p[:,i],45,'edge'),w,'valid') for i in range(3)],1))
        s.d=d;s.u=u;s.tip=d[2];s.end=d[-1];s.m=mat('tong',col,.25,coat=.8,emit=col,es=.55);s.sp=Swarm('barb',36,mat('barbm',(1.,.62,.55),.3,coat=.5),*cone());s.pu=ball('pulse',(0,0,0),1.,glow('pulm',(1.,.75,.55),2.2,.85,edge=1.4),3);s.pu.visible_shadow=False;s.pu.hide_render=True
        if skull:
            def f(p):
                d_=ell(p,(-.85,0,.42),(2.02,1.42,1.86));d_=smin(d_,seg(p,(1.0,0,.55),(2.4,0,.12),1.02,.72),.5);d_=smin(d_,seg((p[0],p[1],p[2]*1.35),(2.2,0,.22),(6.9,0,.02),.74,.13),.3);d_=smax(d_,-.02-p[2]+.0*p[0]-sm(1.6,.6,p[0])*2.6,.12)
                for q in(-1,1):d_=smax(d_,-ell(p,(1.30,q*1.25,.42),(.88,1.12,.80)),.10);d_=smax(d_,-ell(p,(3.05,q*.62,.34),(.60,.42,.17)),.05)
                return smax(d_,-ell(p,(-.85,0,.45),(1.80,1.22,1.62)),.05) if s.cut else d_
            def jaw(p):
                a=[p[0],np.abs(p[1]),p[2]];return smin(seg(a,(-.55,1.0,-.75),(3.0,.42,-.62),.20,.24),seg(a,(3.0,.42,-.62),(6.7,.03,-.32),.25,.10),.2)
            s.cut=False;b=mat('bonew',rough=.36,coat=.45,bump=.18,bscale=5,bdist=.02,attr=True);v,g=iso(f,(-3.2,-2.,-2.),(7.2,2.,2.7),.065);cl=lambda v:mix(mix(np.broadcast_to(V3(.80,.66,.42),v.shape),[.42,.27,.13],np.clip(fbm(v[:,0]*1.6+20,v[:,2]*1.6+20,3)*1.7-.45,0,1)*.7),[.16,.07,.04],sm(.95,.55,np.sqrt(((v[:,0]-1.30)/.88)**2+((v[:,2]-.42)/.80)**2))*sm(1.05,.75,np.abs(v[:,1]))*(np.abs(v[:,1])<1.1));s.sk=[blob('skull',v,g,b,cl(v))];v,g=iso(jaw,(-1.,-1.5,-1.3),(7.1,1.5,0.1),.06);s.sk.append(blob('jaw',v,g,b,cl(v)))
        else:s.sk=[]
        s.br=[]
        if brain_:s.br=[birdbrain('bb',1.)]
        s.all=s.sk+s.br+[s.sp.o,s.pu]
    def set(s,ext=0.,M=Matrix(),grow=1.,pulse=None,r=.17):
        n=260;a=s.tip-ext;b=a+(s.end-s.tip)*max(grow,.01);t=np.linspace(a,b,n);Q=[];R=[]
        for p in s.path:q=np.stack([np.interp(t,s.u,p[:,i]) for i in range(3)],1);Q.append(q);x=(t-a);R.append(r*np.interp(x,[0,.25,1.2,4.5,9,s.end-s.tip-.8,s.end-s.tip],[.25,.75,1.0,1.15,.95,.80,.45])*np.minimum(1,(b-t)/.4+.25))
        o=tubes('tongue',Q,R,s.m,14);o.matrix_world=M;i=np.arange(36);x=a+.18+1.5*(i/36);q=np.stack([np.interp(x,s.u,s.path[0][:,j]) for j in range(3)],1);an=i*2.4;D=np.stack([-.75+0*an,np.cos(an),np.sin(an)],1);D/=np.linalg.norm(D,axis=1)[:,None];s.sp.set(q+D*.13,np.stack([np.full(36,.17),np.full(36,.045),np.full(36,.045)],1),rotto(D));s.sp.o.matrix_world=M
        for o in s.sk+s.br:o.matrix_world=M
        if pulse is not None:x=a+(b-a)*pulse;p=[np.interp(x,s.u,s.path[1][:,j]) for j in range(3)];s.pu.matrix_world=M@TR(*p)@Matrix.Scale(.42,4);s.pu.hide_render=False
        s.tipp=np.array(M@Vector(q[0]));return s
def cone(): 
    a=np.linspace(0,TAU,8,endpoint=False);v=np.concatenate([np.stack([0*a-1,np.cos(a),np.sin(a)],1),[(1,0,0)]]);return v,np.array([(i,(i+1)%8,8) for i in range(8)])
def birdbrain(name,k=1.,m=None):
    """smooth bird brain: two hemispheres, optic lobes, folded cerebellum, brainstem"""
    v,f=ico(5);P=[];C=[];pk=V3(.88,.42,.40)
    for c,r in(((.05,.52,.62),(1.12,.62,.82)),((.05,-.52,.62),(1.12,.62,.82)),((-.62,.78,-.18),(.42,.32,.36)),((-.62,-.78,-.18),(.42,.32,.36)),((-1.42,0,.32),(.52,.48,.72)),((-1.35,0,-.62),(.36,.32,.55)),((1.22,.20,.42),(.36,.18,.18)),((1.22,-.20,.42),(.36,.18,.18))):
        w=v*V3(*r);g=np.abs(np.sin(v[:,2]*9))**.6 if len(P)==4 else np.ones(len(v));P.append((w*(1-.07*(1-g))[:,None]+V3(*c))+V3(-.75,0,.0));C.append(mix(np.broadcast_to(pk,v.shape),pk*.55,(1-g)*.8+.25*np.clip(n3(v+c[0]*3,2.6,3)*2-.7,0,1)*(len(P)<3)))
    return mesh(name,np.concatenate(P)*k,np.concatenate([f+i*len(v) for i in range(8)]),m or mat('bbm',rough=.28,coat=.7,attr=True),np.concatenate(C))
# ---------- places ----------
def night(k=1.): world(top=(.035,.12,.33),low=(.004,.014,.055),k=.8*k);light((-10,-18,14),(0,0,0),3300*k,6,(1,.97,.93));light((14,-14,-5),(0,0,0),1100*k,8,(1,.72,.45));light((0,15,13),(0,0,0),3400*k,7,(.5,.75,1))
def forest(c=(0,0,-4),k=1.):
    world(top=(.42,.72,.50),low=(.07,.26,.12),k=.75);c=V3(*c);light(c+V3(-16,-26,24),c,8500*k,9,(1,.95,.84));light(c+V3(14,-22,-6),c,1900*k,12,(.8,.95,.8));light(c+V3(-8,20,20),c,8200*k,9,(1.,.92,.62));r=np.random.default_rng(3);n=60;s=Swarm('bok',n,glow('bokm',(1,1,1),1.,.30,attr=True),sub=3,col=True);s.o.visible_shadow=False;s.set(np.stack([r.uniform(-34,34,n),r.uniform(26,46,n),r.uniform(-40,30,n)],1),r.uniform(1.2,3.6,n),col=np.array([(.55,.85,.25),(.95,.85,.35),(.25,.65,.30)])[r.integers(0,3,n)])
    for i,(x,w) in enumerate(((-21,2.6),(-11,1.7),(24,3.),(33,2.))):tubes('ft%d'%i,[np.array([(x,34,-60),(x+1,34,60)])],[np.full(2,w)],mat('ftm',(.10,.12,.07),.9),16)
def tree(hole=(0,),R=13.):
    n,m=560,420;a=np.linspace(-1.9,1.9,n);z=np.linspace(-46,34,m);A,Z=np.meshgrid(a,z,indexing='ij');s_=A*R;w1,w2=worley(s_*.42+40,Z*.13+40,6);cr=np.clip((w2-w1)*2.6,0,1);H=.75*cr+.35*fbm(s_*1.2+30,Z*.5+30,4);C=mix(np.broadcast_to(V3(.060,.036,.024),A.shape+(3,)),[.36,.21,.115],cr*np.clip(.55+.8*fbm(s_*.8+9,Z*.4+9,5),0,1));C=mix(C,[.22,.34,.10],sm(.55,.72,fbm(s_*.25+70,Z*.10+70,8))*.55)
    for h in hole:q=np.hypot(s_/1.15,(Z-h)/1.7)+.10*fbm(s_*3+20,Z*3+20,2);k=sm(1.05,.80,q);H=H*(1-k)-1.5*k*sm(1.05,.2,q);C=mix(C,[.78,.50,.24],k);C=mix(C,[.95,.72,.42],k*sm(.55,.8,q))
    r=R-.75+H;return mesh('tree',np.stack([BX+R-r*np.cos(A),-r*np.sin(A)*1.,Z],-1),gridfaces(n,m,flip=False),mat('bark',rough=.8,coat=.06,attr=True),C)
def cutwood(tun=12.6):
    """tree cut open lengthwise, with the pecked hole and a grub's tunnel"""
    nx,nz=520,620;x=np.linspace(BX-.2,BX+20,nx);z=np.linspace(-21,15,nz);X,Z=np.meshgrid(x,z,indexing='ij');ed=BX+.35*fbm(Z*.9+20,Z*0+3,3)+.25*np.sin(Z*1.7);g=fbm(X*3.2+20,Z*.16+20,2);ring=.5+.5*np.sin(TAU*(X*.62+.55*fbm(X*.3+5,Z*.08+5,4)));C=mix(np.broadcast_to(V3(.86,.58,.30),X.shape+(3,)),[.62,.34,.13],ring**2*.75);C=mix(C,[.95,.74,.46],np.clip(g*1.6-.4,0,1)*.5);b=sm(1.5,1.35,X-BX);C=mix(C,[.15,.08,.045],b);C=mix(C,[.45,.24,.10],sm(.16,.06,np.abs(X-BX-1.62)))
    zc=-.14+.30*np.sin((X-BX)*.42);ht=np.interp(X,[BX,BX+2.0,BX+3.2,tun-2.2,tun-.6,tun+1.9,tun+2.6],[1.35,.95,.55,.55,1.15,1.15,.0]);d=(np.abs(Z-zc)-ht)+.10*(fbm(X*2+5,Z*2+5,7)-.5);k=sm(.06,-.10,d);dep=1.5*np.sqrt(np.clip(1-((Z-zc)/np.maximum(ht,.05))**2,0,1))*k;H=.10*g+.05*ring-dep;C=mix(C,mix(np.broadcast_to(V3(.30,.13,.045),X.shape+(3,)),[.16,.06,.02],np.clip(dep/1.5,0,1)),k);C=mix(C,[1.,.86,.58],sm(.20,.05,d)*(1-k)*.8);H=np.where(X<ed,-6.,H);return mesh('cutw',np.stack([X,-H,Z],-1),gridfaces(nx,nz),mat('cutwm',rough=.5,coat=.25,attr=True),C),(lambda x:-.14+.30*math.sin((x-BX)*.42))
class Grub:
    def __init__(s,x0): s.u=np.linspace(0,1,60);s.m=mat('grub',(.95,.84,.55),.22,coat=.8,sss=.2);s.h=ball('gh',(0,0,0),(.34,.42,.40),mat('grubh',(.42,.14,.03),.2,coat=.8),4);s.e=[ball('ge%d'%i,(0,0,0),.10,mat('pupil2',(.01,.01,.01),.1,coat=1.),3) for i in(0,1)];s.x0=x0
    def set(s,t,p,scared=0.,k=1.):
        x=s.u*2.5;w=.10*np.sin(6*t+s.u*7)*(1+scared);P=np.stack([p[0]+.25+x*(1-.10*math.sin(6*t)),0*x+p[1],p[2]-.05+w+.28*(s.u-.5)**2],1);R=(.44+.055*np.abs(np.sin(s.u*math.pi*8)))*np.minimum(1,np.sqrt(np.clip(1-((np.abs(s.u-.5)-.36)/.14).clip(0,1)**2,0,1))+.02);o=tubes('grub',[P],[R*k],s.m,24);s.h.location=(p[0]+.18,p[1],p[2]+w[0]);[setattr(e,'location',(p[0]-.02,p[1]-.30,p[2]+w[0]+.10+(-.0 if i else .0)+(.02 if i else -.02))) for i,e in enumerate(s.e)];s.e[0].location=(p[0]-.02,p[1]-.33,p[2]+w[0]+.14);s.e[1].location=(p[0]+.20,p[1]-.36,p[2]+w[0]+.14);[e.scale.__setitem__(slice(0,3),(1+.4*scared,)*3) for e in s.e]
class Chips:
    def __init__(s,n=60,seed=2): r=np.random.default_rng(seed);s.n=n;s.o=r.uniform(0,1,n);s.v=np.stack([-r.uniform(3,13,n),-r.uniform(0,9,n),r.uniform(-2,9,n)],1);s.z=r.uniform(.10,.32,n);s.w=r.uniform(5,16,n);D=r.normal(size=(n,3));s.D=D/np.linalg.norm(D,axis=1)[:,None];s.M=rotto(r.normal(size=(n,3)));v,f=ico(1);s.s=Swarm('chips',n,mat('chipm',(.90,.60,.28),.6),v,f)
    def set(s,t,c,k=1.,life=.8): u=(t/life+s.o)%1;a=u*life;P=np.asarray(c,float)+s.v*a[:,None];P[:,2]-=17*a*a;s.s.set(P,np.stack([s.z,s.z*.6,s.z*.2],1)*k*np.minimum(1,(1-u)*4)[:,None]+1e-5,np.array([np.array(Matrix.Rotation(w*x,3,Vector(d))) for w,x,d in zip(s.w,a,s.D)])@s.M)
def peck(t,T): 
    """head angle: slow swing back, very fast hit at every time in T"""
    n=min([x-t for x in T if x>=t]+[9]);p=min([t-x for x in T if x<=t]+[9]);
    if p<.04:return .10*(p/.04)*0+.012*math.sin(p*160)
    g=n+p;return .25*math.sin(math.pi*min(max(p/g,0),1)**.72)**1.2 if g<1 else .36*S(0,.35,n)*0+.10*S(0,.3,min(n,p))
# ---------- shots ----------
def A_():                                               # this bird's tongue is wrapped around its skull
    night();b=Bird(False);i=Inside(brain_=False);tree((-.1,));T=[.42,.74,1.06,1.38,1.70,2.02];c=Chips(50)
    def fr(t):
        a=peck(t,T);M=b.set(a);i.set(0.,M,1.,(t*.9)%1);c.set(t,(BX+.2,-.4,0),1.);u=S(0,2.2,t);j=sum(shake(t,[(x,.35)],.2) for x in T);look(lerp((-1.8,-27.5,3.4),(2.2,-31,1.),u)+V3(j,0,j),lerp((.15,0,.2),(-.2,0,-.4),u),50,t,.004,roll=lerp(-.10,.06,u))
    return fr
def B_():                                               # it splits in two, goes behind the head, and over the top
    night();i=Inside(brain_=False)
    def fr(t):
        g=tween(t,(2.2,.30),(2.95,.40),(3.45,.44),(4.15,.70),(4.45,.74),(5.0,1.));a=tween(t,(2.2,-.25),(3.2,.55),(4.2,1.75),(5.3,.25));z=tween(t,(2.2,-6.),(3.3,-3.5),(4.2,3.),(5.3,7.));r=25.-3.*S(2.2,4.2,t);i.set(0.,Matrix(),float(g),float(g)*.0+.985,.20);look((1.3-r*math.sin(a),-r*math.cos(a),float(z)),lerp((1.9,0,.1),(.6,0,.4),S(2.2,3.6,t)),50,t,.003,roll=.05*math.sin(1.4*t))
    return fr
def C_():                                               # so when it finds a bug deep in the wood
    forest((4,0,-2));b=Bird();cut,zc=cutwood();g=Grub(12.6)
    def fr(t):
        a=.05+.05*math.sin(3*t)-.05*S(6.0,6.8,t);b.set(a,.4*S(6.2,6.8,t));x=12.6;g.set(t,(x,-.35+.9,zc(x)));u=S(5.3,7.38,t);look(lerp((1.,-42,5.),(8.6,-22.5,1.6),u),lerp((3.6,0,-1.2),(9.8,0,-.1),u),50,t,.004,roll=lerp(-.07,.05,u))
    return fr
def D_():                                               # the whole thing slides forward, and shoots out
    night(1.15);b=Bird(False,alpha=.55);i=Inside(brain_=False);cut,zc=cutwood();g=Grub(12.6);T=8.86;sp=Sparks('cs',40,3,(1.,.85,.4),3.,.10)
    P=i.path
    for p in P:
        k=p[:,0]>7.;p[k,2]=[zc(max(x,BX))*sm(7.,9.,np.array(x))+(-.14)*(1-sm(7.,9.,np.array(x))) for x in p[k,0]];p[k,1]=.35*sm(7.,9.,p[k,0])
    def ext(t): return float(tween(t,(7.42,0),(7.7,-.5),(8.35,2.4),(8.62,2.2),(T,5.75),(9.12,5.6),(9.72,1.0)))
    def fr(t):
        M=b.set(0.,.75);e=max(ext(t),0) if t>7.7 else 0.;i.set(e,M,1.,None,.20);x=12.6 if t<T else i.tipp[0]-.15;w=t>T;g.set(t*(2.2 if w else 1),(x,.55 if not w else .35,zc(max(x,BX)) if x>BX else -.14),1.5*(t>8.5));sp.set((12.6,-.6,0),(-.4,-.6,.3),t-T,11,8,.5,1.3);u=S(7.38,8.4,t);v=S(8.5,9.,t);j=shake(t,[(T,1.)],.3);look(lerp((1.5,-30,3.),(4.9,-39.5,2.),u)+V3(.6*v,2.*v,-.6*v)+V3(j,0,j),lerp((1.8,0,.3),(5.0,0,-.1),u)+V3(.4*v,0,0),50,t,.003,roll=lerp(.08,.62,S(7.45,8.4,t)))
    return fr
def E_():                                               # for years, people said it was a seat belt for the brain
    night();b=Bird(False);i=Inside(col=(.10,.12,.15));tree((-.1,));T=list(np.arange(9.95,13.2,.36));c=Chips(50);[show(False,o) for o in i.sk]
    bt=mat('belt',(.03,.035,.045),.55,coat=.2,bump=.3,bscale=9,bdist=.02);bk=[rbox('bk1',(1.05,.34,.80),.10,mat('buck',(.75,.77,.80),.25,metal=.8,coat=.3)),rbox('bk2',(.62,.40,.40),.08,mat('press',(.92,.04,.02),.3,coat=.6,emit=(1,.05,.02),es=.4))]
    def fr(t):
        a=peck(t,T);M=b.set(a);i.set(0.,M,1.,None,.30);k=spring(11.55,t,.5,11) if t>11.55 else 0
        for o,d in zip(bk,((0,0,0),(0,-.06,0))):o.matrix_world=M@TR(-1.15+d[0],-1.72+d[1],.55)@RY(-.5)@Matrix.Scale(max(k,1e-3)*1.1,4);show(k>.01,o)
        w=np.linspace(0,1,60);p=lambda u:np.stack([lerp(-3.0,2.0,u),-1.05-.62*np.sin(math.pi*u),lerp(-1.4,1.55,u)+.25*np.sin(math.pi*u)],1);g=S(11.05,11.6,t);U,V_=np.meshgrid(w*max(g,.02),np.linspace(-.5,.5,9),indexing='ij');q=np.stack([lerp(-3.0,2.0,U[...,None])[...,0],-1.12-.62*np.sin(math.pi*U)-.03*np.cos(V_*3),lerp(-1.4,1.55,U[...,None])[...,0]+.25*np.sin(math.pi*U)],-1)+V_[...,None]*V3(-.35,0,.62);o=mesh('beltm',q.reshape(-1,3),gridfaces(60,9),bt);o.matrix_world=M;show(g>.03,o);c.set(t,(BX+.2,-.4,0),1.)
        u=S(9.8,12.8,t);j=sum(shake(t,[(x,.35)],.2) for x in T);look(lerp((-3.,-31,-1.),(1.2,-23.5,2.4),u)+V3(j,0,j),lerp((.3,0,-.2),(.0,0,.35),u),50,t,.004,roll=lerp(.09,-.06,u))
    return fr
def F_():                                               # follow, because scientists filmed it, and they were wrong
    forest((0,0,-6));b=Bird();tree((-.1,));T=list(np.arange(12.95,15.9,.46));c=Chips(70);dk=mat('cam',(.035,.04,.05),.35,coat=.5);P=[rbox('c1',(4.2,3.2,3.),.35,dk),rbox('c2',(1.6,1.2,.9),.2,dk),rbox('c3',(.12,2.3,1.6),.05,glow('scr',(.30,.85,1.),1.1))];put(P[1],(-.3,0,1.8));put(P[2],(-2.15,0,0));ln=lathe('c4',[(0,1.9),(.95,1.9),(1.15,2.5),(1.15,4.2),(1.0,4.3),(.92,3.9),(0,3.8)][::-1],dk,48);ln.matrix_world=RY(math.pi/2);gl=lathe('c5',[(0,3.95),(.9,3.95)],mat('lens',(.05,.12,.30),.04,coat=1.),40);gl.matrix_world=RY(math.pi/2);rd=ball('rec',(-1.2,-1.65,1.0),.24,glow('recm',(1.,.05,.03),2.2),3);bpy.context.view_layer.update();g=group('camg',P+[ln,gl,rd]);tr=[tubes('leg%d'%i,[np.array([(0,0,-1.5),(3.5*math.cos(a),3.5*math.sin(a),-24)])],[np.full(2,.22)],dk,10) for i,a in enumerate((.4,2.5,4.6))]
    for o in tr:o.parent=g
    mk=[plus('mk%d'%i,glow('mkm',(.15,1.,.55),2.,1.),.30,.09,.06) for i in(0,1)]
    for o in mk:o.visible_shadow=False
    def fr(t):
        a=peck(t,T);M=b.set(a);c.set(t,(BX+.2,-1.4,0),1.);k=spring(12.85,t,.55,9);g.matrix_world=TR(-10.5-9*(1-k),-9.5,-4.6)@RZ(.62)@RY(-.22);rd.scale=(1+.35*(math.sin(9*t)>0),)*3
        for o,p,x in zip(mk,((1.22,-2.35,.72),(6.3,-.7,.0)),(13.3,13.5)):q=spring(x,t,.5,13) if t>x else 1e-3;o.matrix_world=M@TR(*p)@FACE4@Matrix.Scale(max(q,1e-3),4)
        u=S(12.8,15.72,t);j=sum(shake(t,[(x,.3)],.2) for x in T);look(lerp((-8.,-52,3.),(-1.,-36,-1.),u)+V3(j,0,j),lerp((-1.6,0,-5.5),(1.6,0,-3.2),u),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
def G_():                                               # there's no cushion at all
    night();b=Bird(False,alpha=.5);i=Inside();tree((-.1,));T=[15.98,16.42,16.86];[tint(MC['bonew'],alpha=1.) for _ in(0,)];show(False,i.sk[0]);sp=Sparks('hs',40,5,(1.,.85,.5),3.,.09)
    def fr(t):
        a=peck(t,T);M=b.set(a);i.set(0.,M,1.,None,.15);p=min([t-x for x in T if t>=x]+[9]);k=max(0,1-p/.3)
        sp.set((BX,-.6,0),(-.8,-.4,.3),p,12,9,.4,1.);u=S(15.72,17.14,t);j=sum(shake(t,[(x,.6)],.22) for x in T);look(lerp((3.,-30.,2.),(-.4,-25.5,1.2),u)+V3(j,0,j),lerp((.4,0,.2),(.7,0,.3),u),50,t,.003,roll=lerp(.06,-.05,u))
    return fr
def H_():                                               # its brain is just too tiny to get hurt
    world(top=(.98,.62,.20),low=(.72,.26,.05),k=.8);light((-13,-22,20),(0,0,0),7000,8,(1,.97,.93));light((15,-16,0),(0,0,0),1900,10,(1,.85,.7));light((0,18,17),(0,0,0),5200,9,(1,.92,.8));a_=np.linspace(-70,70,40);X,Y=np.meshgrid(a_,a_,indexing='ij');mesh('fl',np.stack([X,Y,0*X-6.2],-1),gridfaces(40,40),mat('flm',(.85,.36,.06),.25,coat=.6));hb=brain('hb',k=6.4);bb=birdbrain('bb2',1.25);T=17.62;rg=lathe('rg',[(1+.03*math.cos(a),.03*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('rgm',(1,1,1),2.,1.),72);rg.visible_shadow=False
    def fr(t):
        a=max(T-t,0);y=26*a*(1+2*a);sq=1-.10*math.exp(-9*max(t-T,0))*math.cos(24*(t-T))*(t>=T);hb.matrix_world=TR(1.9,3.,.45+y)@Matrix.Diagonal((1/math.sqrt(sq),1/math.sqrt(sq),sq,1))@RZ(-.75+.25*(t-17.2));k=1+.35*math.exp(-5*max(t-18.3,0))*(t>18.3);bb.matrix_world=TR(-4.6,-6.2,-4.6+.7*abs(math.sin(4.2*t))*S(17.6,18.,t))@RZ(-.6+.7*math.sin(1.4*t))@Matrix.Scale(k,4);q=min([t-x for x in(18.32,18.70) if t>=x]+[9]);rg.matrix_world=TR(-5.5,-8.4,-3.9)@RX(math.pi/2)@Matrix.Scale(1.4+5*(1-math.exp(-4*q)),4);show(q<.5,rg);setalpha(MC['rgm'],max(0,1-q/.5))
        u=S(17.14,18.3,t);v=S(18.3,19.55,t);j=shake(t,[(T,1.)],.6);look(lerp((3.,-48,5.),(-1.5,-44,2.5),u)+V3(-2.2*v,7*v,-2.2*v)+V3(j,0,j),lerp((-.4,0,1.2),(-1.2,0,.2),u)+V3(-1.4*v,0,-1.9*v),50,t,.003,roll=lerp(-.07,.05,u))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_),CUT)
