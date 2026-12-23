"""Reel: the saw that can feel your finger. 1 unit = 1 inch (scenes with people: 1 unit = 10 cm). See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from props import *
from people import Person,Hand
CUT=[0,3.1,5.62,7.5,9.0,10.28,12.95,15.75,17.35,18.42,20.45,21.95,23.45,25.5]
R,NT=5.,40;PT=TAU/NT;Z0=-3.2                             # blade radius, number of teeth, blade centre below the table top (z=0)
STEEL=lambda:mat('steel',(.80,.82,.86),.24,metal=.9,coat=.3)
ALU=lambda:mat('alu',(.60,.62,.66),.38,metal=.5,coat=.2,bump=.15,bscale=9,bdist=.01)
ry=lambda a:Matrix.Rotation(-a,4,'Y');FACE=Matrix.Rotation(math.pi/2,4,'X')
outline=lambda th:np.interp((np.asarray(th)/PT)%1.,[0,.05,.10,.20,.32,.45,.60,.80,1],[5.,4.54,4.42,4.37,4.42,4.58,4.76,4.91,5.])   # teeth cut counter-clockwise
def gcol(name,col,s=1.): e=[n for n in MC[name].node_tree.nodes if n.type=='EMISSION'][0];e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s
def bits(name,n,seed,col,size=.06,es=0.):
    d=Dust(n,seed,glow(name+'m',tuple(col),es,1.) if es else mat(name+'m',tuple(col),.45,coat=.2),size,name);d.s.o.visible_shadow=False;return d
def fade(name,**k):
    """painted material whose fourth colour value makes it see-through"""
    m=mat(name,attr=True,**k);n=m.node_tree.nodes;a=n.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs[1],n.get('Principled BSDF').inputs['Alpha']);return m
class Blade:
    """toothed blade standing in the x-z plane, plus a blurred twin for full speed. put(M, angle, fast)"""
    def __init__(s,bad=()):
        nt,nr=NT*36,96;th=np.arange(nt)/nt*TAU;ro=outline(th);rg=np.random.default_rng(3);k=np.floor(th/PT+.5)%NT;bend=lambda a:(.30*np.sin(1.7*np.asarray(a)/PT+1)*sm(min(bad)-.9,min(bad)+.6,np.asarray(a)/PT)*sm(max(bad)+1.6,max(bad)+.1,np.asarray(a)/PT)) if bad else np.asarray(a)*0.;be=bend(th)
        for q in bad:ro=np.where((k==q)&(q%2==0),np.minimum(ro,4.46+.05*np.sin(th*90+q)),ro)
        q=np.linspace(0,1,nr)**.92;r=.3+(ro[:,None]-.3)*q;T=np.repeat(th[:,None],nr,1);y=-.05-be[:,None]*sm(4.15,5.1,r);C=np.broadcast_to(V3(.36,.38,.43),(nt,nr,3))*(1+.30*(vnoise(r*22+5,r*0+3,1)-.5))[...,None];x=(T*3/TAU)%1-.5;ch=np.abs(x*3.2-.55*np.abs(r-2.05)/.7)<.16
        C=mix(C,[.95,.27,.015],sm(1.28,1.32,r)*sm(2.86,2.82,r));C=mix(C,[.92,.92,.92],(ch&(np.abs(r-2.05)<.52))*1.);C=mix(C,[.03,.03,.035],np.exp(-((r-1.28)/.05)**2)+np.exp(-((r-2.86)/.05)**2)*.999)
        for i in range(5):
            a=i*TAU/5+.31;d=np.abs(((T-a-.12*np.clip((4.4-r)/1.05,0,1)**2+math.pi)%TAU)-math.pi)*r;C=mix(C,[.012,.012,.015],np.maximum(sm(.045,.022,d)*(r>3.35),sm(.15,.11,np.hypot((((T-a-.12+math.pi)%TAU)-math.pi)*r,r-3.35))))
        X,Z=r*np.cos(T),r*np.sin(T);f=lambda A,b,c:np.concatenate([A,A[:,-1:],A[:,:1]],1) if c is None else np.concatenate([A,A[:,-1:]+c,A[:,:1]+c],1);P=np.stack([f(X,0,None),f(y,0,.10),f(Z,0,None)],-1);C=np.concatenate([C,C[:,-1:],C[:,:1]],1);m=mat('blade',rough=.48,metal=.32,coat=.06,bump=.30,bscale=1.,bdist=.02,attr=True)
        s.b=sharp(mesh('blade',P,gridfaces(nt,nr+2,True,True),m,C),40);rr=np.concatenate([r,r[:,-1:],r[:,:1]],1);s.b.data.attributes['rest'].data.foreach_set('vector',np.stack([rr*9,np.repeat(th[:,None],nr+2,1)*1.5,rr*0],-1).astype(np.float32).ravel())
        c=[k_ for k_ in range(NT) if not(k_ in bad and k_%2==0)];a=np.array(c)*PT-.011;v=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]);fc=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];s.t=Swarm('tips',len(c),mat('carb',(.86,.70,.42),.25,metal=.8,coat=.3),v,fc).o;M=np.stack([np.stack([np.cos(a),0*a,np.sin(a)],1),np.tile(V3(0,1,0),(len(a),1)),np.stack([-np.sin(a),0*a,np.cos(a)],1)],-1)
        by=-bend(np.array(c)*PT-.011)*.85;b=np.einsum('nij,kj->nki',M,v*V3(.42,.17,.13))+np.stack([4.82*np.cos(a),by,4.82*np.sin(a)],1)[:,None];mesh('tips',b);sharp(s.t,30)
        # blurred twin
        n2,m2=1440,46;T,r=np.meshgrid(np.arange(n2)/n2*TAU,np.r_[np.linspace(.3,4.25,18),np.linspace(4.30,5.04,m2-18)],indexing='ij');u=np.linspace(-.26,.26,60);s.cov=np.array([[(outline((p_/40+u)*PT)>x).mean() for x in r[0]] for p_ in range(40)]);s.T2,s.r2=T,r;C=np.broadcast_to(V3(.34,.36,.41),T.shape+(3,))*(1+.25*(vnoise(r*22+5,r*0+3,1)-.5))[...,None];C=mix(C,[.95,.40,.13],sm(1.28,1.32,r)*sm(2.86,2.82,r));C=mix(C,[.10,.10,.11],.8*np.exp(-((r-1.28)/.05)**2)+.8*np.exp(-((r-2.86)/.05)**2));s.C2=mix(C,[.80,.62,.34],sm(4.55,4.75,r)*.75)
        s.f=mesh('blur',np.stack([r*np.cos(T),0*T-.05,r*np.sin(T)],-1),gridfaces(n2,m2,True,True),fade('blurm',rough=.48,metal=.32,coat=.06),np.concatenate([s.C2,0*T[...,None]+1],-1));s.f.visible_shadow=False
        g=[lathe('fl',[(0,.36),(.80,.36),(.95,.30),(1.0,.05),(1.0,0)][::-1],STEEL(),64),extrude('nut',[[(.52*math.cos(i*TAU/6),.52*math.sin(i*TAU/6)) for i in range(6)]],.40,mat('dark',(.12,.12,.13),.3,metal=.7,coat=.3),.03),lathe('sh',[(0,.95),(.26,.95),(.30,.90),(.30,0)][::-1],STEEL(),32)];g[1].location=(0,0,.50);s.h=group('hub',g)
    def put(s,M,a,fast=False):
        A=M@ry(a);s.b.matrix_world=A;s.t.matrix_world=A;s.h.matrix_world=A@FACE;show(not fast,s.b,s.t);show(fast,s.f)
        if fast:
            s.f.matrix_world=M;T=s.T2;k=.72+.75*np.clip(np.cos(2*(T-.95)),0,1)**4+.55*np.clip(np.cos(2*(T-2.25)),0,1)**10+.10*np.cos(9*(T-a*.21));al=np.take_along_axis(s.cov,(((T-a)/PT%1.)*40).astype(int)%40,0) if False else s.cov[(((T[:,0]-a)/PT%1.)*40).astype(int)%40];mesh('blur',np.stack([s.r2*np.cos(T),0*T-.05,s.r2*np.sin(T)],-1),col=np.concatenate([np.clip(s.C2*k[...,None],0,1),al[...,None]],-1))
CM=Matrix.Translation((0,0,Z0))
# ---------- table and wood ----------
def bx(n,x,y,z,m,b=.04): o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2));return o
IRON=lambda:mat('iron',(.17,.19,.23),.40,metal=.35,coat=.15,bump=.12,bscale=3,bdist=.01)
def table(half=False,ins=(.90,.10,.03)):
    I=IRON();N=mat('insert',ins,.32,coat=.5);D=mat('groove',(.05,.055,.065),.6)
    if not half:
        bx('tf',(-16,16),(-14,-1.12),(-1.2,0),I);bx('tl',(-16,-6.5),(-1.14,1.14),(-1.2,0),I);bx('tr',(6.5,16),(-1.14,1.14),(-1.2,0),I);bx('i1',(-6.48,6.48),(-1.10,-.13),(-.5,-.01),N,.03);bx('i3',(-6.48,-4.35),(-1.10,1.10),(-.5,-.012),N,.03);bx('i4',(4.35,6.48),(-1.10,1.10),(-.5,-.012),N,.03);bx('gr1',(-16,16),(-5.0,-4.25),(-.4,.006),D,.0)
    bx('tb',(-16,16),(1.12,14),(-1.2,0),I);bx('i2',(-6.48,6.48),(.13,1.10),(-.5,-.01),N,.03);bx('gr2',(-16,16),(4.25,5.0),(-.4,.006),D,.0);half or bx('fe',(-16,16),(6.2,7.6),(0,2.6),mat('fence',(.98,.62,.02),.35,coat=.4),.12)
    if half:                                            # the cut face of the table
        c=mat('cutf',(.95,.42,.05),.45,coat=.2);bx('c1',(-16,-6.45),(.10,1.2),(-1.2,-.005),c,.01);bx('c2',(6.45,16),(.10,1.2),(-1.2,-.005),c,.01)
def woodcol(v,seed=1):
    w=np.hypot(v[:,1]*.9+2.3+.8*(fbm(v[:,0]*.30+9,v[:,1]*.4+v[:,2]*.4+9,seed)-.47),v[:,2]*.9+3.1);r=(.5+.5*np.cos(w*13))**1.7;f=vnoise(v[:,0]*.7+30,v[:,1]*17+v[:,2]*17+60,seed+3);return mix(mix(np.broadcast_to(V3(.86,.56,.26),v.shape),[.56,.28,.09],r*.75),[.46,.22,.07],np.clip(f-.55,0,1)*.8)
def plank(name,x,y,z,seed=1,off=0.,n=(90,26,16)):
    """a wooden block with painted grain. x,y,z: from-to"""
    V=[];F=[];o=0;P=[np.linspace(*a,k) for a,k in zip((x,y,z),n)]
    for ax in range(3):
        i,j=[q for q in range(3) if q!=ax]
        for s_ in(0,1):
            A,B=np.meshgrid(P[i],P[j],indexing='ij');v=np.zeros(A.shape+(3,));v[...,i]=A;v[...,j]=B;v[...,ax]=(x,y,z)[ax][s_];V.append(v.reshape(-1,3));F.append(gridfaces(len(P[i]),len(P[j]),(s_==0)!=(ax==1))+o);o+=len(V[-1])
    V=np.concatenate(V);return sharp(mesh(name,V,np.concatenate(F),WOOD(),woodcol(V+V3(off,0,0),seed)),40)
# ---------- the electric signal ----------
class Signal:
    """glowing wave around the blade"""
    def __init__(s): s.m=glow('wv',(.10,.85,1.),1.5,1.);s.u=np.linspace(0,1,721)
    def set(s,t,amp,k=1.,col=(.10,.85,1.),pull=0.,r0=5.75,M=CM):
        th=s.u*TAU;c=np.array(M.translation);r=r0+amp*np.sin(26*th-13*t)*(.75+.25*np.sin(3*th+2*t));d=np.abs((th-2.36+math.pi)%TAU-math.pi);r=r+pull*(.55*np.exp(-(d/.16)**2)-.25*np.exp(-(d/.5)**2));o=tubes('wave',[np.stack([c[0]+r*np.cos(th),0*th-.45,c[2]+r*np.sin(th)],1)],[np.full(721,.058)*k],s.m,8);o.visible_shadow=False;gcol('wv',col,1.5);setalpha(s.m,min(k,1));show(k>.01,o)
def bolts(name,P0,P1,t,r=.035,n=26,jit=.16,col=(.08,.70,1.),es=1.5,k=1.):
    """little lightning lines from every point of P0 to P1"""
    q=int(t*12);Q=[];u=np.linspace(0,1,n)
    for i,(a,b) in enumerate(zip(P0,P1)):
        J=[np.random.default_rng(1000*i+q_).normal(0,jit,(n,3))*V3(1,.3,1) for q_ in(q,q+1)];f=t*12-q;Q.append(np.outer(1-u,a)+np.outer(u,b)+((1-f)*J[0]+f*J[1])*np.sin(math.pi*u)[:,None])
    o=tubes(name,Q,[r*(1-.55*u)]*len(Q),glow(name+'m',col,es,1.),6);o.visible_shadow=False;setalpha(MC[name+'m'],k);show(k>.01,o);return o
class Pointer(Hand):
    """hand with a stretched index finger; tip(target) puts the fingertip there"""
    def __init__(s,**k): super().__init__('L',**k);b='finger2-3.L';s.i=np.argmin(np.linalg.norm(s.h.V-(s.h.tail[b]+.02*s.h.dir(b)),axis=1))
    def tip(s,p,x=(1,0,-.06),z=(.05,0,1),curl=(.03,.72,.80,.85),thumb=(.75,.55),scale=3.94,**k): a=dict(x=x,z=z,curl=curl,thumb=thumb,scale=scale,**k);s.set((0,0,0),**a);return s.set(np.asarray(p)-s.v[s.i],**a)
# ---------- the brake ----------
PV=V3(4.62,0,-4.42)                                      # pin of the brake block, seen from the blade centre
class Brake:
    def __init__(s,M=CM,cast=True):
        s.M=M;s.d=None;D=mat('plast',(.07,.08,.10),.42,coat=.3,bump=.1,bscale=14,bdist=.01);P=lambda n,x,y,z,m,b=.12:bx(n,x,y,z,m,b);s.o=[P('ho',(7.55,9.6),(.05,1.5),(-5.6,2.2),D),P('ho2',(6.9,8.2),(.55,1.5),(-6.3,-4.9),D),P('pl',(7.75,9.4),(-.05,.12),(-4.6,-1.7),mat('lab',(.95,.62,.03),.4,coat=.3),.05)];s.led=ball('led',(8.6,-.05,1.35),.20,mat('ledm',(.10,.02,.02),.2,coat=1.,emit=(1,.05,.02),es=0.),3);s.pin=lathe('pin',[(0,.75),(.34,.75),(.38,.70),(.38,-.3)][::-1],STEEL(),40);s.pin.matrix_world=Matrix.Translation(tuple(PV))@FACE;s.o+=[s.led,s.pin]
        if cast:
            a=mat('cast',(.10,.22,.34),.5,coat=.25,bump=.3,bscale=5,bdist=.03);L=[(-1.6,-1.2),(-.9,-1.9),(3.8,-6.2),(8.6,-6.9),(9.8,-6.2),(9.8,2.6),(8.6,3.0),(7.4,2.2),(6.6,.8),(1.6,1.6),(0,1.9),(-1.3,1.3),(-1.9,0)];o=extrude('arm',[L],.7,a,.12);o.matrix_world=Matrix.Translation((0,1.95,0))@FACE;s.o.append(o)
        for o in s.o:o.matrix_world=M@o.matrix_world
    def pawl(s,dl,ang,h=.05,name='pawl'):
        """aluminium block turned by dl around its pin; the teeth press their own shape into it"""
        c,q=math.cos(-dl),math.sin(-dl)
        def f(Q):
            x,y,z=Q;X=PV[0]+c*(x-PV[0])-q*(z-PV[2]);Z=PV[2]+q*(x-PV[0])+c*(z-PV[2]);r=np.hypot(X,Z);a=np.arctan2(Z,X);d=smax(np.abs(r-6.13)-.85,np.maximum(a-.10,-.86-a)*6.1,.22);d=smax(d,np.abs(y-.20)-.27,.06)
            for k in range(4):e=-.10-.165*k;d=smax(d,.27-np.hypot(X-6.42*math.cos(e),Z-6.42*math.sin(e)),.04)
            R_,A=np.hypot(x,z),np.arctan2(z,x);g=outline(A-ang)+.015-R_;return smax(d,np.minimum(g,.10-y),.02)
        v,fc=iso(f,(3.6,-.12,-5.5),(7.35,.52,1.35),h);return blob(name,v,fc,ALU())
    def set(s,t,dl,ang,fire,k=1.):
        """fire: time at which the wire melts"""
        s.pawl(dl,ang).matrix_world=s.M;u=np.linspace(0,1,150);rot=lambda p:(lambda e:V3(PV[0]+math.cos(dl)*e[0]-math.sin(dl)*e[2],e[1],PV[2]+math.sin(dl)*e[0]+math.cos(dl)*e[2]))(np.asarray(p,float)-V3(PV[0],0,PV[2]));a=rot((6.90,.2,-1.15));b=V3(7.6,.2,-.95);w=lerp(a[None],b[None],u[:,None]);e=TAU*6*u;o=tubes('spr',[w+np.stack([0*u,.30*np.cos(e),.30*np.sin(e)],1)],[np.full(150,.055)],mat('sprm',(.98,.70,.05),.3,metal=.4,coat=.4),8);o.matrix_world=s.M
        top=rot((6.25,.0,.62));en=V3(7.7,.0,1.75);g=S(fire-.30,fire,t);br=S(fire,fire+.12,t);w0=np.linspace(0,1,40);P=[lerp(top[None],lerp(top,en,.5-.35*br)[None],w0[:,None])-V3(0,0,1)*(.5*br*w0**2)[:,None],lerp(en[None],lerp(en,top,.5-.35*br)[None],w0[:,None])-V3(0,0,1)*(.5*br*w0**2)[:,None]];o=tubes('fuse',P,[np.full(40,.045)]*2,mat('fusem',(.75,.50,.25),.3,metal=.6,emit=(1,.30,.04),es=0.),8);o.matrix_world=s.M;tint(MC['fusem'],es=6*g*(1-.8*S(fire+.1,fire+.6,t)));tint(MC['ledm'],es=5*S(fire-.35,fire-.3,t))
W0=.90;HIT,STOP=11.12,15.48;_g=np.arange(9.,18.,.002);_w=W0*(1-sm(HIT,STOP,_g)*.98)*(_g<STOP);_a=np.cumsum(_w)*.002
ANG=lambda t:float(np.interp(t,_g,_a))+(.035*math.exp(-9*(t-STOP))*math.sin(34*(t-STOP)) if t>STOP else 0)
DL=lambda t:.062*S(10.90,HIT,t)**1.6+.052*S(HIT,11.9,t)+.022*S(11.9,STOP,t)
FIRE=10.80;FA=lambda t:t*24*6.37*PT
def dark(k=1.): world(top=(.05,.16,.30),low=(.008,.025,.07),k=.85,soft=.75)
class Chips:
    """aluminium shavings and sparks that hang in the air in slow motion"""
    def __init__(s,n=120,seed=4,size=.085):
        r=np.random.default_rng(seed);v,f=ico(1);s.n=n;s.s=Swarm('chips',n,ALU(),v*V3(1,.55,.22),f);s.a=r.uniform(-.55,.05,n);s.v=np.stack([r.normal(.2,.9,n),-np.abs(r.normal(1.3,.8,n)),r.normal(1.5,.9,n)],1);s.z=size*r.uniform(.4,1.3,n);s.t0=r.uniform(0,1.6,n)**1.3;s.M=rotto(r.normal(size=(n,3)));s.w=r.uniform(-1,1,n);s.s.o.visible_shadow=False
    def set(s,t,hit=HIT,M=CM):
        a=np.clip(t-hit-s.t0,0,None);e=(1-np.exp(-1.3*a))/1.3;c=np.stack([4.95*np.cos(s.a),0*a,4.95*np.sin(s.a)+M.translation[2]],1)+s.v*e[:,None]*1.35+V3(0,0,-.28)*(a*a)[:,None];R=[np.array(Matrix.Rotation(1.5*t*q,3,'X')) for q in(-1,-.5,.5,1)];i=np.digitize(s.w,(-.5,0,.5));s.s.set(c,s.z[:,None]*np.ones(3)*np.clip(a*8,0,1)[:,None]+1e-5,np.stack([R[k]@m for k,m in zip(i,s.M)]))
# ---------- shots ----------
def A_():                                               # it feels the difference between wood and a finger
    world();light((-11,-14,20),(-2,0,0),4200,6);light((9,-12,6),(-2,0,0),1300,8,(1,.92,.84));light((3,13,16),(-2,0,0),2600,7,(.85,.92,1));table();show(False,bpy.data.objects['fe']);CA=Matrix.Translation((0,0,-2.0));b=Blade();H=[plank('w%d'%i,(-3.2,0),y,(.01,.62),2) for i,y in enumerate(((-1.7,-.07),(.07,1.7)))];md=plank('wm',(-1,0),(-.075,.075),(.01,.615),2,n=(40,4,8));h=Pointer();n=170;r=np.random.default_rng(5);d=bits('sd',n,3,(.90,.64,.34),.055);ph=r.uniform(0,.55,n);vx=np.stack([r.normal(-3.4,1.3,n),r.normal(-.3,1.0,n),r.uniform(1.5,6.0,n)],1)
    def fr(t):
        b.put(CA,FA(t),True);p=min(t,1.5);xh=-8.2+2.05*p+.60*S(1.7,2.80,t)-.18*S(1.5,1.75,t);xh+=.016*math.sin(41*t)*S(1.9,2.3,t);x=-8.2+2.05*p+(0 if t<1.5 else 5.6*(t-1.5)+3.5*(t-1.5)**2)
        for o in H:o.location=(x+3.2,0,0)
        e=-4.32;L=max(e-x,.0);md.location=(e,0,0);md.scale=(max(L,.001),1,1);show(L>.01,md);h.tip((xh-.03,0,.40+.012*math.sin(33*t)),x=(1,.04,-.10),z=(.10,0,1));a=(t+ph)%.55;k=L>.05;d.set(np.tile(V3(-4.15,-.05,.66),(n,1))+vx*a[:,None],a*k,.55,(0,0,0),.10,9.);u=S(0,1.6,t);w=S(1.5,2.9,t);look(lerp(lerp((-8.0,-15.5,5.4),(-6.0,-13.0,3.6),u),(-5.2,-9.0,2.1),w)+V3(.02*math.sin(50*t),0,.02*math.sin(61*t)),lerp(lerp((-3.9,0,1.4),(-3.2,0,1.4),u),(-3.95,0,1.15),w),50,t,.004,roll=lerp(-.08,.06,S(0,2.9,t)))
    return fr
def B_():                                               # a tiny signal runs through the blade
    world(top=(.03,.15,.34),low=(.004,.014,.05),k=.55,soft=.75);light((-10,-16,12),(0,0,0),1500,7,(.75,.9,1));light((12,-9,-8),(0,0,0),700,8,(.5,.7,1));b=Blade();s=Signal();I=Matrix();P=[lathe('pu%d'%i,[(1+.018*math.cos(q),.018*math.sin(q)) for q in np.linspace(0,TAU,9)],glow('pum%d'%i,(.25,.92,1.),1.8,1.),128) for i in range(5)];c=ball('co',(0,-1.1,0),1.,glow('com',(.35,.95,1.),1.5,.0,edge=1.7),4);c.visible_shadow=False
    for p in P:p.visible_shadow=False
    def fr(t):
        b.put(I,.9*t);k0=S(3.25,3.7,t);c.scale=(k0*(.95+.12*math.sin(17*t)),)*3;setalpha(MC['com'],.55*k0)
        for i,p in enumerate(P): a=(t-3.75-.34*i)%1.7 if t>3.75+.34*i else -1;q=max(a,0)/1.25;r=lerp(.5,5.7,min(q,1)**.8);p.matrix_world=Matrix.Translation((0,-.42,0))@FACE@Matrix.Scale(r,4);setalpha(MC['pum%d'%i],max(0,1-q)**.5*(0<q<1));show(0<q<1,p)
        k=S(4.55,5.3,t);s.set(t,.30*k,k,M=I);n=7;an=np.arange(n)*TAU/n+.9*t;e=lerp(1.3,4.6,S(4.0,5.0,t));bolts('bo',np.stack([.9*np.cos(an),0*an-.35,.9*np.sin(an)],1),np.stack([e*np.cos(an+.25),0*an-.25,e*np.sin(an+.25)],1),t,.04,k=S(3.9,4.2,t)*.9);u=S(3.1,5.7,t);look(lerp((-6.0,-13.5,-1.5),(3.6,-21.5,2.0),u),lerp((0,0,0),(0,0,0),u),50,t,.005,roll=lerp(-.12,.08,u))
    return fr
def cutset(): dark();L=[light((-12,-17,13),(-2,0,-2),2900,6),light((11,-13,-9),(1,0,-4),1200,8,(1,.88,.76)),light((2,13,13),(0,0,-2),2200,7,(.7,.85,1))];table(True);return L
def C_():                                               # wood barely changes it
    cutset();b=Blade();s=Signal();bk=plank('wb',(-7,0),(.10,2.2),(.01,1.10),2);sec=(60,16);r=np.random.default_rng(4);n=90;d=bits('sd',n,3,(.90,.64,.34),.075);ph=r.uniform(0,.8,n);vx=np.stack([r.normal(-2.6,.8,n),r.normal(-1.2,.8,n),r.uniform(-.5,1.8,n)],1)
    def fr(t):
        b.put(CM,1.5*t);xb=-4.35+.72*(t-5.62);bk.location=(xb,0,0);z=np.linspace(.01,1.10,sec[1]);xr=np.minimum(xb,-np.sqrt(np.maximum(25.3-(z-Z0)**2,0)));U=np.linspace(0,1,sec[0]);X=lerp(-9.,xr[None],U[:,None]);Z=np.broadcast_to(z,X.shape);v=np.stack([X,0*X+.02,Z],-1).reshape(-1,3);mesh('wsec',v,gridfaces(*sec,True),WOOD(),woodcol(v-V3(xb,0,0),2)*V3(1.06,1.03,.95));a=(t+ph)%.8;d.set(np.tile(V3(-3.55,-.05,.7),(n,1))+vx*a[:,None],a*(xb>-3.7),.8,(0,0,0),.1,2.2)
        k=S(6.0,6.35,t);s.set(t,.30-.035*k,1.,(.10+.05*k,.85+.1*k,1.-.45*k));u=S(5.6,7.5,t);look(lerp((-7.0,-24,2.5),(-3.6,-19.0,1.0),u),lerp((-2.3,0,-1.4),(-3.0,0,-.6),u),50,t,.005,roll=lerp(.08,-.05,u))
    return fr
def D_():                                               # but skin does
    cutset();b=Blade();s=Signal();h=Pointer();T=7.86;gl=ball('fg',(0,0,0),1.,glow('fgm',(1.,.16,.05),1.4,.0,edge=1.6),4);gl.visible_shadow=False
    def fr(t):
        k=S(T,T+.12,t);x=lerp(-5.3,-3.72,S(7.4,T,t))-.10*k*(1-S(T+.1,T+.5,t));b.put(CM,1.5*T+.75*(t-T) if t>T else 1.5*t);h.tip((x,0,.42),x=(1,.03,-.12),z=(.12,0,1));j=.05*math.exp(-7*max(t-T,0))*math.sin(70*(t-T))*(t>T);am=lerp(.30,.045,k);s.set(t,am,1.,tuple(lerp((.10,.85,1.),(1.,.10,.05),S(T,T+.18,t))),pull=k);n=5;a=np.array([1.75,2.0,2.36,2.75,3.1]);p0=np.stack([5.5*np.cos(a),0*a-.5,5.5*np.sin(a)+Z0],1);tx=h.v[h.i];p1=np.tile(tx+V3(-.15,-.42,.05),(n,1));p1[:,0]-=np.linspace(0,1.6,n)*S(T+.1,T+.8,t);bolts('bo',p0,p1,t,.055,jit=.22,col=(1.,.42,.06),es=1.6,k=k*(1-.25*math.sin(25*t)**2));gl.location=tuple(tx+V3(-.2,-.3,0));gl.scale=(1.05*k*(1+.12*math.sin(19*t)),)*3;setalpha(MC['fgm'],.60*k);u=S(7.45,9.0,t);look(lerp((-6.4,-18.5,2.4),(-4.6,-13.2,1.6),u)+V3(j,0,j),lerp((-2.4,0,-.6),(-3.4,0,-.1),u),50,t,.005,roll=lerp(-.06,.07,u))
    return fr
def E_():                                               # the moment it touches you (1 unit = 1 mm)
    world(top=(.34,.07,.07),low=(.06,.008,.014),k=.8,soft=.75);light((-32,-46,52),(0,0,0),30000,18);light((38,-36,-16),(0,0,0),12000,20,(1,.80,.66));light((0,40,36),(0,0,0),22000,18,(.75,.85,1));b=Blade();f=Finger(zlo=-62.);MF=Matrix.Rotation(-.12,4,'Y')@Matrix.Rotation(.22,4,'X')@Matrix.Rotation(math.pi/2,4,'Y');IM=np.array(MF.inverted())[:3,:3];T=9.66;sp=Sparks('e',46,3,(.55,.85,1.),6.,.35);gl=ball('eg',(0,0,0),1.,glow('egm',(.45,.85,1.),2.2,.0,edge=1.5),4);gl.visible_shadow=False;a0=2.36;dv=V3(-.60,0,-.80);r0=V3(math.cos(a0),0,math.sin(a0));C0=f.C.copy();W0_=(np.array(MF)[:3,:3]@f.P.T).T;o=-W0_[np.argmax(W0_@V3(.74,0,.67)-(np.abs(W0_[:,1])>1.2)*99)]
    def fr(t):
        g=(T-t)*9.0 if t<T else -1.25*(1-math.exp(-2.2*(t-T)));tp=V3(0,0,0)+V3(1.0,0,1.6)*0-V3(-.72,0,-.70)*g;an=a0+0*g;ce=tp-127*r0;K=round(a0/PT)*PT;b.put(Matrix.Translation(tuple(ce))@Matrix.Scale(25.4,4),a0-K+.0+g*(-1)/127)
        P=f.P.copy();W=(np.array(MF)[:3,:3]@P.T).T+o;q=max(-g,0);dd=np.linalg.norm(W-tp-V3(.2,0,.2),axis=1);P+=(IM@dv)[None]*(q*np.exp(-(dd/3.4)**2)*1.0)[:,None];P-=(f.N*(q*.22*np.exp(-((dd-5.4)/1.9)**2))[:,None])*-1;C=mix(C0,[1.,.72,.62],np.exp(-(dd/3.0)**2)*min(q,1)*.7);f.set(P,C);f.o.matrix_world=Matrix.Translation(tuple(o))@MF;sp.set(tp+V3(-.4,-1.5,.2),(-.6,-.7,.7),t-T,22,20,.5,1.0);k=S(T-.02,T+.05,t);gl.location=tuple(tp+V3(-.4,-2.2,0));gl.scale=(3.0*k*(1+.15*math.sin(31*t)),)*3;setalpha(MC['egm'],.75*k*(1-.75*S(T+.1,T+.5,t)));u=S(9.0,10.3,t);look(lerp((-16,-74,14),(-7,-46,6),u),lerp((1.5,0,-1.),(.0,0,0),u),50,t,.004,roll=lerp(.10,-.06,u))
    return fr
def F_():                                               # a block of aluminium slams into the teeth
    dark();light((-6,-17,9),(5,0,-5),3000,6);light((17,-13,-10),(5,0,-5),1500,8,(1,.86,.72));light((7,12,9),(5,0,-4),2400,7,(.65,.85,1));table(True);b=Blade();br=Brake();c=Chips();sp=Sparks('f',90,5,(1,.70,.25),5.,.10);gl=ball('hg',(5.,-.5,Z0),1.,glow('hgm',(1.,.55,.12),1.8,.0,edge=1.5),4);gl.visible_shadow=False
    def fr(t):
        b.put(CM,ANG(t));br.set(t,DL(t),ANG(t),FIRE);c.set(t);a=t-HIT;sp.set((5.0,-.15,Z0-.6),(.35,-.8,.75),a,6.5,1.5,1.15,.85);k=(a>0)*math.exp(-5*a);gl.scale=(max(1.7*k,1e-3),)*3;setalpha(MC['hgm'],.8*k);show(k>.02,gl);j=.13*math.exp(-5*a)*math.sin(62*a)*(a>0);u=S(10.2,HIT,t);w=S(HIT,13.,t);look(lerp(lerp((9.5,-17,1.5),(5.6,-14.5,-1.2),u),(2.2,-13.2,-2.2),w)+V3(j,0,j*.7),lerp(lerp((6.2,0,-2.4),(5.5,0,-3.1),u),(4.9,0,-3.7),w),50,t,.004,roll=lerp(lerp(-.10,.03,u),.09,w))
    return fr
def G_():                                               # five thousandths of a second
    dark();light((-13,-17,14),(0,0,-3),3600,6);light((15,-13,-8),(2,0,-4),1700,8,(1,.86,.72));light((2,14,13),(0,0,-3),2700,7,(.65,.85,1));table(True);b=Blade();br=Brake();c=Chips(170);h=Pointer();n=260;r=np.random.default_rng(8);d=Swarm('fz',n,mat('fzm',(.92,.68,.38),.5),ico(1)[0]*V3(1,.5,.3),ico(1)[1]);d.o.visible_shadow=False;p=np.stack([-3.4-np.abs(r.normal(0,2.6,n)),r.normal(-.6,1.5,n),.5+np.abs(r.normal(0,2.4,n))],1);p[::3]=np.stack([r.uniform(-7,7,n),r.uniform(-4,3,n),r.uniform(.3,7,n)],1)[::3];sz=r.uniform(.03,.085,n);Rz=rotto(r.normal(size=(n,3)))
    def fr(t):
        b.put(CM,ANG(t));br.set(t,DL(t),ANG(t),FIRE);c.set(t);h.tip((-3.80-.06*(t-13),0,.42+.03*(t-13)),x=(1,.03,-.12),z=(.12,0,1));d.set(p+V3(-.12,-.05,.10)*(t-13)+.05*np.sin(t+p*2),sz,Rz);q=t-STOP;j=.10*math.exp(-8*q)*math.sin(60*q)*(q>0);u=(t-12.9)/2.9;a=lerp(-.72,.62,S(0,1,u*.92+.04));D=lerp(28.5,25.5,u);look(V3(-.2+D*math.sin(a),-D*math.cos(a),lerp(3.5,-.5,u))+V3(j,0,j),(-.2,0,-2.4),50,t,.003,roll=lerp(.06,-.06,u))
    return fr
def H_():                                               # and drops under the table
    world();light((-12,-16,18),(0,0,0),4300,6);light((13,-13,3),(0,0,-2),1700,8,(1,.92,.84));light((2,14,15),(0,0,0),3000,7,(.85,.92,1));table(True);b=Blade();br=Brake();h=Pointer();T=15.98;pv=Matrix.Translation((8.6,0,Z0-4.2));ip=pv.inverted();n=80;d=bits('sd',n,3,(.92,.68,.38),.09);r=np.random.default_rng(2);P=np.stack([r.uniform(-4,4,n),r.uniform(-.4,.4,n),0*r.uniform(size=n)+.05],1)
    def fr(t):
        q=max(t-T,0);k=S(T,T+.15,t)-.10*math.exp(-9*q)*math.sin(26*q)*(q>.15);X=pv@Matrix.Rotation(-.52*k,4,'Y')@ip;b.put(X@CM,ANG(15.7))
        br.pawl(DL(16),ANG(15.7)).matrix_world=X@CM
        for o in br.o:
            if 'm0' not in o:o['m0']=[list(q_) for q_ in o.matrix_world]
            o.matrix_world=X@Matrix([list(q_) for q_ in o['m0']])
        w=S(16.35,16.7,t);h.tip((-3.72+.75*w,0,.42+.55*w+.10*w*math.sin(9*t)),x=(1,.03,-.12),z=(.12,0,1),curl=(.03+.16*w*(1+math.sin(14*t)),.72,.80,.85));d.set(P,np.full(n,q),1.1,(0,-.5,2.6),1.4,2.4);j=.16*math.exp(-7*q)*math.sin(55*q)*(q>0);u=S(15.7,17.35,t);look(lerp((-6.0,-22,4.2),(-3.4,-17.5,2.6),u)+V3(0,0,j),lerp((-.9,0,-1.9),(-1.7,0,-1.5),u),50,t,.005,roll=lerp(-.06,.05,u))
    return fr
def I_():                                               # it wrecks the blade
    world(top=(.96,.58,.12),low=(.80,.28,.02));light((-10,-15,15),(0,0,0),3800,6);light((12,-11,2),(0,0,0),1400,8,(1,.92,.84));light((0,13,14),(0,0,0),3200,7);b=Blade(bad=(2,3,4,5,6));br=Brake(Matrix(),False);show(False,*br.o);lathe('tt',[(0,-5.9),(7.5,-5.9),(7.8,-6.05),(7.8,-6.8),(0,-6.8)][::-1],mat('ttm',(.06,.07,.09),.25,coat=.8),128);p=Puffs('sm',14,3,smoke('smk',(.92,.90,.88),.34,1.6),.75);n=30;r=np.random.default_rng(3);sh=Swarm('shard',n,ALU(),ico(1)[0]*V3(1,.6,.3),ico(1)[1]);q=r.uniform(-1,1,(n,2));SP=np.stack([4.2+1.7*q[:,0],1.9*q[:,1]-.6,0*q[:,0]-5.82],1);sh.set(SP,.14*r.uniform(.5,1.4,n),rotto(r.normal(size=(n,3))))
    def fr(t):
        a=lerp(-.75,.55,S(17.2,18.6,t));d=spring(17.35,t,.35,17);M=Matrix.Translation((0,0,.9*(1-d)*4))@Matrix.Rotation(a,4,'Z');b.put(M,0.);br.pawl(.136,0.).matrix_world=M;sh.o.matrix_world=Matrix.Rotation(a,4,'Z');w=M@Vector((5.4,-.2,.6));p.set(tuple(w),t-17.0,(.2,0,1.6),.8,2.2,1.6);u=S(17.3,18.5,t);look(lerp((1.5,-25,3.5),(4.4,-15.5,1.6),u),lerp((0,0,-.4),(2.9,0,-.2),u),50,t,.005,roll=lerp(.09,-.07,u))
    return fr
def J_():                                               # you walk away with a scratch (1 unit = 1 mm)
    world(top=(.10,.62,.56),low=(.02,.34,.36));light((-34,-48,40),(0,0,-10),30000,18);light((38,-34,-6),(0,0,-10),10000,22,(1,.86,.74));light((0,42,34),(0,0,-10),24000,18,(.8,.9,1));f=Finger(zlo=-66.);X,Z=f.P[:,0],f.P[:,2];w=np.abs(Z+8.2+.30*X+.25*np.sin(X*1.7));k=sm(.42,.12,w)*sm(3.6,2.9,np.abs(X-.2))*(f.N[:,1]<0);ha=sm(1.8,.3,w)*sm(4.6,3.,np.abs(X-.2))*(f.N[:,1]<0);C=mix(mix(f.C,[.92,.34,.26],ha*.55),[.62,.015,.02],k);f.set(f.P-f.N*(.14*k)[:,None],C);n1,n2=150,34;AN,ZZ=np.meshgrid(np.linspace(-1,1,n1),np.linspace(0,1,n2),indexing='ij');pm=mat('plas',(.90,.55,.34),.55,bump=.5,bscale=1.6,bdist=.10);T=19.22;th0=-math.pi/2;sp=bits('st',26,4,(1.,.95,.55),.55,1.8);r=np.random.default_rng(6)
    pr=lambda th,z:(lambda i:f.P[i])(np.argmin((f.P[:,2]-z)**2*4+(np.arctan2(f.P[:,1]/6.6,f.P[:,0]/8.)-th)**2*60))
    G=np.array([[pr(th0+a,-3.0-10.4*z) for z in np.linspace(0,1,7)] for a in np.linspace(-2.6,2.6,46)]);from_=lambda A,B:np.stack([np.array([np.interp(A,np.linspace(-1,1,46),G[:,j,i]) for j in range(7)]) for i in range(3)],-1)
    H=from_(AN[:,0],None);H=np.stack([np.array([np.interp(ZZ[0],np.linspace(0,1,7),H[:,a,i]) for a in range(n1)]) for i in range(3)],-1)
    def fr(t):
        g=S(T-.30,T,t);wr=S(T,T+.34,t);q=np.abs(AN);flat=np.stack([AN*17.,0*AN-lerp(30,8.6,g),-3.0-10.4*ZZ],-1);N=H*V3(1,1,0);N=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-6);on=H+N*(.55+.35*np.exp(-(q/.30)**6)*np.sin(math.pi*ZZ)**.4)[...,None];e=sm(0,.30,wr*1.30-q)[...,None];P=flat*(1-e)+on*e;P[...,1]-=(np.sin(math.pi*e[...,0])*2.);rnd=.9*np.maximum(q-.90,0)/.10;P[...,2]=lerp(P[...,2],-8.2,(rnd**2*.35));o=mesh('strip',P,gridfaces(n1,n2,True),pm);show(t>T-.30,o);sq=.03*math.exp(-9*max(t-T-.34,0))*math.sin(40*(t-T-.34))*(t>T+.34);f.o.scale=o.scale=(1+sq,1+sq,1-sq);n=26;a=r.uniform(0,TAU,n) if False else np.linspace(0,TAU,n,endpoint=False);sp.set(np.stack([11*np.cos(a),0*a-6,-8+11*np.sin(a)],1)*(1+1.2*S(T+.3,T+1,t)),np.full(n,t-T-.32),.75,(0,0,0),.4);wg=.06*math.sin(5*t);f.o.rotation_euler=(0,wg,0);o.rotation_euler=(0,wg,0);u=S(18.4,20.5,t);look(lerp((-13,-64,2),(9,-86,-4),u),lerp((0,0,-9.5),(0,0,-13),u),50,t,.005,roll=lerp(-.09,.06,u))
    return fr
# ---------- workshop with the inventor ----------
class Shop:
    """1 unit = 10 cm. The blade is at x=0, he stands on the left"""
    def __init__(s,wall=True):
        world(top=(.20,.52,.62),low=(.06,.26,.36));n=240;a=np.linspace(-40,40,n);X,Y=np.meshgrid(a,a,indexing='ij');mesh('floor',np.stack([X,Y,0*X],-1),gridfaces(n,n),mat('fl',(.36,.20,.10),.55,coat=.25));T=lambda n,x,y,z,m,b=.05:bx(n,x,y,z,m,b);I=IRON();s.tz=8.6;T('top1',(-4.8,4.8),(-3.4,-.28),(8.28,8.6),I);T('top2',(-4.8,4.8),(.28,3.4),(8.28,8.6),I);T('top3',(-4.8,-1.65),(-.29,.29),(8.28,8.6),I);T('top4',(1.65,4.8),(-.29,.29),(8.28,8.6),I);N=mat('insert',(.90,.10,.03),.32,coat=.5);T('in1',(-1.64,1.64),(-.278,-.035),(8.45,8.597),N,.01);T('in2',(-1.64,1.64),(.035,.278),(8.45,8.597),N,.01);T('cab',(-2.7,2.7),(-2.5,2.5),(.5,8.28),mat('cab',(.05,.30,.36),.4,coat=.4),.15);T('base',(-3,3),(-2.8,2.8),(0,.5),mat('dark',(.12,.12,.13),.3,metal=.7,coat=.3),.05);T('fen',(-4.8,4.8),(2.0,2.4),(8.6,9.35),mat('fence',(.98,.62,.02),.35,coat=.4),.05);T('rail',(-5.15,-4.8),(-4.4,4.4),(8.15,8.5),mat('fence2',(.98,.62,.02),.35,coat=.4),.05)
        q=np.linspace(0,TAU,17);w=lathe('wheel',[(.75+.08*math.cos(x),.08*math.sin(x)) for x in q],STEEL(),48);w.matrix_world=Matrix.Translation((.9,-2.85,5.2))@FACE;tubes('spk',[np.array([(.9,-2.85,5.2),(.9+.75*math.cos(k),-2.85,5.2+.75*math.sin(k))]) for k in(.5,.5+TAU/3,.5+2*TAU/3)]+[np.array([(.9,-2.3,5.2),(.9,-2.95,5.2)])],[np.full(2,.07)]*3+[np.full(2,.16)],STEEL(),12);sw=lathe('stop',[(0,.32),(.42,.30),(.50,.20),(.50,0)][::-1],mat('redb',(.85,.03,.02),.25,coat=.8,emit=(1,.05,.03),es=.2),48);sw.matrix_world=Matrix.Translation((-1.7,-2.55,7.3))@FACE
        light((-9,-17,24),(-1,0,9),3600,7);light((13,-12,12),(-1,0,9),1300,8,(1,.92,.84));light((1,5.5,21),(-1,0,10),1900,6,(.85,.92,1))
        if wall:
            m=np.linspace(-26,26,520);z=np.linspace(0,34,60);M_,Z_=np.meshgrid(m,z,indexing='ij');k=np.floor(M_/2.6);g=np.abs(M_/2.6-k-.0)*2.6;C=np.broadcast_to(V3(.50,.29,.14),M_.shape+(3,))*(.80+.40*np.random.default_rng(3).random(60)[(k+30).astype(int)])[...,None];C=mix(C,C*.70,np.clip(fbm(M_*5+90,Z_*.35+9,4)*1.6-.5,0,1));C=mix(C,[.06,.03,.015],sm(.13,.05,np.minimum(g,2.6-g)));mesh('wall',np.stack([M_,0*M_+7.5,Z_],-1),gridfaces(520,60,True),mat('wallm',rough=.7,attr=True),C);hd=mat('hand',(.80,.42,.12),.45,coat=.3);o=T('hh',(1.05,1.35),(7.0,7.3),(12.6,16.2),hd,.08);T('hm',(.3,2.1),(6.95,7.35),(16.0,16.7),STEEL(),.08);o=extrude('hs',[[(0,0),(5.2,.55),(5.2,.85),(0,1.7)]],.06,STEEL(),.01);o.matrix_world=Matrix.Translation((4.6,7.25,14.6))@Matrix.Rotation(.35,4,'Y')@FACE;T('hsh',(3.6,4.9),(7.1,7.35),(14.4,16.4),hd,.12);sq=extrude('sqr',[[(0,0),(2.6,0),(2.6,.35),(.35,.35),(.35,3.4),(0,3.4)]],.08,mat('red2',(.80,.06,.04),.35,coat=.5),.01);sq.matrix_world=Matrix.Translation((-1.9,7.25,13.6))@FACE
        s.b=Blade();s.p=Person('inv','male',hair='short',haircol=(.10,.055,.03),shirt=(.20,.42,.62),pants=(.10,.11,.16),sleeve='long').specs()
    def blade(s,t,hit): q=max(t-hit,0);k=S(hit,hit+.10,t);s.b.put(Matrix.Translation((0,0,8.02-1.25*k))@Matrix.Scale(.254,4),FA(t) if q<=0 else FA(hit)+.4,q<=0);show(k<.99,s.b.b,s.b.t) if q>0 else None
def hotdog():
    """sausage in a bun along x, tip at the origin, 1 unit = 10 cm"""
    u=np.linspace(0,1,60);e=np.sqrt(np.clip(1-(1-np.clip(np.minimum(u,1-u)/.10,0,1))**2,0.02,1));P=np.stack([-1.72*(1-u),0*u,.17+.05*(2*u-1)**2],1);a=tubes('saus',[P],[.150*e],mat('sausm',(.62,.12,.045),.26,coat=.8,bump=.1,bscale=5,bdist=.01),24);bn=mat('bunm',(.86,.50,.18),.55,coat=.2,bump=.15,bscale=6,bdist=.02,attr=True);O=[a]
    for i,s_ in enumerate((-1,1)): o=ball('bun%d'%i,(-.90,s_*.155,.15),(.74,.150,.165),bn,5,.06,i+3,2.,lambda v:mix(np.broadcast_to(V3(.82,.42,.13),v.shape),[.95,.74,.42],sm(.03,-.09,v[:,2]+.4*0)));O.append(o)
    z=np.linspace(0,1,120);m=tubes('must',[np.stack([-1.55+1.35*z,.075*np.sin(z*34),.325+.05*(2*np.clip((z*1.35+.17)/1.72,0,1)-1)**2],1)],[np.full(120,.030)],mat('mustm',(.98,.66,.02),.25,coat=.8),10);O.append(m);nk=ball('nick',(-.02,-.05,.27),(.030,.035,.020),mat('nickm',(.98,.62,.48),.4,coat=.5),3);O.append(nk);return group('hd',O),nk
def K_():                                               # to test it, the inventor used a hot dog
    s=Shop();hd,nk=hotdog();show(False,nk)
    def fr(t):
        s.blade(t,99);x=lerp(-2.35,-1.22,S(20.6,22.2,t));hd.matrix_world=Matrix.Translation((x,0,8.60));w=.03*math.sin(6*t);s.p.act({'spine03':((1,0,0),7),'neck01':((1,0,0),16),'head':((1,0,0),10+3*math.sin(2*t))},(-5.15,.25,0),math.pi/2,{'R':dict(at=(x-1.55,-.10,8.98+w*.2),x=(1,.05,-.42),z=(.35,-.25,1),pole=(-.4,-1,-.6),curl=(.36,.40,.44,.48),thumb=(.55,.35)),'L':dict(at=(-3.55,1.6,8.82),x=(.8,-.35,-.05),z=(0,.1,1),pole=(-.5,1,-.4),curl=(.12,.14,.16,.2))},gaze=(1.,0,-.75));u=S(20.4,22.0,t);look(lerp((5.5,-27.5,15.5),(1.8,-17.0,12.8),u),lerp((-1.9,0,10.2),(-2.2,0,10.6),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def L_():                                               # bang: only a nick
    s=Shop();hd,nk=hotdog();T=22.60;n=60;d=bits('sd',n,3,(.92,.68,.38),.022);r=np.random.default_rng(2);P=np.stack([r.uniform(-1,1,n),r.uniform(-.06,.06,n),0*r.uniform(size=n)+8.62],1);gl=ball('bg',(-.8,-.2,8.8),1.,glow('bgm',(1.,.85,.45),2.2,.0,edge=1.5),4);gl.visible_shadow=False;ha=Hand('R',tone=(.78,.43,.30),name='hx',sleeve=None) if False else None
    def fr(t):
        q=max(t-T,0);s.blade(t,T);x=lerp(-1.62,-.90,S(21.9,T,t))-.10*S(T,T+.12,t)-.10*S(22.9,23.4,t);j=.06*math.exp(-7*q)*math.sin(48*q)*(q>0);l=.55*S(22.85,23.2,t);hd.matrix_world=Matrix.Translation((x,0,8.60+abs(j)+l))@Matrix.Rotation(-.55*S(22.85,23.2,t),4,'Y');show(q>0,nk);up=V3(-.10,0,l*.75);s.p.act({'spine03':((1,0,0),7),'neck01':((1,0,0),16),'head':((1,0,0),10)},(-5.15,.25,0),math.pi/2,{'R':dict(at=V3(x-1.55,-.10,8.98+abs(j))+up,x=(1,.05,-.42+.55*S(22.85,23.2,t)),z=(.35,-.25,1),pole=(-.4,-1,-.6),curl=(.36,.40,.44,.48),thumb=(.55,.35))},gaze=(1.,0,-.75));d.set(P,np.full(n,q),.9,(0,-.3,1.4),.5,2.2);k=math.exp(-7*q)*(q>0);gl.scale=(max(.62*k,1e-3),)*3;setalpha(MC['bgm'],.62*k);show(k>.02,gl);u=S(21.9,T,t);w=S(22.8,23.4,t);look(lerp(lerp((1.2,-6.6,10.7),(.5,-5.2,9.9),u),(.3,-4.6,10.2),w)+V3(0,0,j),lerp(lerp((-.9,0,8.85),(-.75,0,8.8),u),(-.95,0,9.05),w),50,t,.004,roll=lerp(-.08,.06,u))
    return fr
def M_():                                               # and then, his own finger
    s=Shop();T=24.90;n=60;d=bits('sd',n,3,(.92,.68,.38),.022);r=np.random.default_rng(2);P=np.stack([r.uniform(-1,1,n),r.uniform(-.06,.06,n),0*r.uniform(size=n)+8.62],1);gl=ball('bg',(-.86,-.2,8.8),1.,glow('bgm',(1.,.85,.45),2.2,.0,edge=1.5),4);gl.visible_shadow=False;i=np.argmin(np.linalg.norm(s.p.h.V-s.p.h.tail['finger2-3.R'],axis=1))
    def fr(t):
        q=max(t-T,0);s.blade(t,T);sh=(1-S(T,T+.1,t));x=lerp(-2.75,-2.02,S(23.4,T,t))-.35*S(T+.02,T+.2,t);z=8.92+.012*math.sin(37*t)*sh+.35*S(T+.05,T+.3,t);hp=S(T+.12,T+.34,t);s.p.act({'spine03':((1,0,0),9),'neck01':[((1,0,0),4),((0,0,1),-22*hp-4)],'head':[((1,0,0),6*(1-hp)),((0,0,1),-20*hp-6)],'jaw':((1,0,0),(3.5+1.2*math.sin(21*t))*sh)},(-4.55,.42,-3.75),math.pi/2,{'R':dict(at=(x,-.16,z),x=(1,.10,-.10),z=(.10,-.10,1),pole=(-.3,-1,-.5),curl=(.03,.72,.80,.85),thumb=(.70,.5))},gaze=lerp((1.,-.12,-.75),(.55,-1,-.05),hp),extra=s.p.smile(lerp(-.55,1.,hp)));d.set(P,np.full(n,q),.9,(0,-.3,1.4),.5,2.2);k=math.exp(-7*q)*(q>0);gl.scale=(max(.62*k,1e-3),)*3;setalpha(MC['bgm'],.62*k);show(k>.02,gl);j=.05*math.exp(-7*q)*math.sin(48*q)*(q>0);u=S(23.4,T,t);look(lerp((3.3,-10.2,12.0),(2.6,-8.3,11.3),u)+V3(0,0,j),lerp((-1.75,0,10.75),(-1.70,0,10.7),u),50,t,.004,roll=lerp(.07,-.05,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.5,26.98,27.95,follow.finger(name='fo'))
    run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,M=M_,Z=Z_),CUT+[27.95],exposure=-.05)
