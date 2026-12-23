"""Reel: what is inside a skin tag. 1 unit = 1 mm in the close-ups; vessels and blood cells are drawn larger than life so they can be seen. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *;from props import Dust,Sparks,blob,iso,cross;from flesh import surface,layers,SKIN,CUTM
CUT=[0,2.9,5.5,7.4,10.0,12.45,13.5,15.1,16.2,18.2,20.5,22.2,23.6,26.4]
STEEL=lambda:mat('steel',(.80,.83,.88),.30,metal=.9);R0=12.
def tagd(p,cut=False):
    """distance to the skin tag: a grooved stalk with a soft lumpy bag at the end; cut keeps only the back half"""
    x,y,z=p;a=np.arctan2(y,x);st=seg(p,(0,0,.6),(0,0,-2.9),.40,.36)-.05*np.cos(5*a)*sm(.05,-.7,z);b=ell(p,(.05,0,-4.25),(1.50,1.38,1.80))
    for c,r in(((.75,-.45,-4.9),.95),((-.80,-.35,-4.6),.95),((.1,-.75,-3.8),.90),((-.25,.4,-5.2),.95),((.70,.3,-3.7),.8)):b=smin(b,np.sqrt((x-c[0])**2+(y-c[1])**2+(z-c[2])**2)-r,.35)
    d=smin(st,b,.75);return np.maximum(d,-y) if cut else d
def tagcol(v,d=None):
    q=fbm(v[:,0]*1.4+20,v[:,2]*1.4+v[:,1]*.8+20,5);C=mix(np.broadcast_to(V3(.66,.31,.20),v.shape),[.80,.45,.33],q);C=mix(C,[.50,.20,.13],np.clip(fbm(v[:,0]*4+9,v[:,2]*4+v[:,1]*3+30,6)*2-1.05,0,1)*.6);return C
def tagcut(v):
    """colours of the cut face: thin skin layer outside, pale loose tissue inside"""
    d=-tagd((v[:,0],v[:,1]*0+.0,v[:,2]));C0=tagcol(v);f=(v[:,1]<.03)&(d>.012);w=(1-np.abs(2*fbm(v[:,0]*1.2+3,v[:,2]*3.+1.5*fbm(v[:,0],v[:,2],4),12)-1))**3;C=mix(np.broadcast_to(V3(.84,.52,.46),v.shape),[.95,.76,.70],w);C=mix(C,[.50,.13,.20],1-sm(.10,.135,d));C=mix(C,[.86,.56,.42],1-sm(.03,.045,d));return np.where(f[:,None],C,C0)
class Tag:
    """a skin tag that can swing, twist, grow, shrivel and turn see-through"""
    def __init__(s,name='tg',h=.045,cut=False,col=None,flip=False):
        s.n=name;s.V,f=iso(lambda p:tagd(p,cut),(-2.3,-2.2,-6.7),(2.4,2.1,1.15),h);s.m=mat('tagm_'+name,rough=.36,coat=.38,bump=.30,bscale=7,bdist=.05,attr=True);s.C=(tagcut if cut else tagcol)(s.V) if col is None else col(s.V);s.f=f;s.o=mesh(name,s.V*V3(1,-1,-1) if flip else s.V,f,s.m,s.C);s.a=dict()
    def warp(s,P,sw=(0,0),tw=0.,g=1.,sq=0.,dry=0.,at=(0,0,0)):
        """moves any points of the tag. sw: swing sideways / to the front (radians), tw: twist (radians), sq: squash, dry: shrivelled"""
        P=np.array(P,float);z=P[:,2].copy();k=np.exp(-((z+1.45)/.80)**2);b=sm(-2.3,-3.4,z)
        if dry:q=.30*dry*b;P*=(1-q)[:,None];P[:,2]-=2.9*q;w=1-.16*dry*b*(.5+.5*np.sin(9*np.arctan2(P[:,1],P[:,0])+5*z+3*np.sin(3*z)));P[:,0]*=w;P[:,1]*=w
        if tw: r=1-.40*min(abs(tw)/7,1)*k;a=tw*sm(-.30,-2.7,z);c,q=np.cos(a),np.sin(a);x,y=P[:,0]*r,P[:,1]*r;P[:,0],P[:,1]=x*c-y*q,x*q+y*c
        if sq: P[:,:2]*=(1+.55*sq*b)[:,None];P[:,2]=np.where(z<-2.4,-2.4+(z+2.4)*(1-sq),z)
        P*=g;w=sm(-.15*g,-2.6*g,P[:,2])**.8
        for i,a in((0,sw[0]),(1,sw[1])):
            if a:A=a*w;c,q=np.cos(A),np.sin(A);x,z_=P[:,i].copy(),P[:,2].copy();P[:,i]=x*c-z_*q;P[:,2]=x*q+z_*c
        return P+np.asarray(at)
    def set(s,col=None,alpha=None,**k):
        s.a=k;mesh(s.n,s.warp(s.V,**k),col=col)
        if alpha is not None:tint(s.m,alpha=alpha);s.o.visible_shadow=alpha>.6
        return s
def tree(sd=1,seed=2,n=9,off=.13):
    """one supply line down the stalk that branches inside the bag; returns paths (n,70,3)"""
    r=np.random.default_rng(seed);u=np.linspace(0,1,70);P=[]
    for i in range(n):
        a=TAU*(i+.5*r.random())/n;e=r.uniform(-1.0,.95);q=math.sqrt(1-min(e*e,.9));end=V3(.05+1.05*q*math.cos(a),.95*q*math.sin(a)*(1 if math.sin(a)<0 else .8),-4.35+1.35*e);p0=V3(sd*off,-.05,1.2);p1=V3(sd*off,-.05,-2.6);m=V3(sd*off*.8,0,-3.3)+.25*(end-V3(0,0,-4.3))*V3(1,1,.2);k=np.interp(u,[0,.50,.62,1],[0,1,1.35,2.35])
        A=np.stack([lerp(p0,p1,min(q_,1)) if q_<=1 else (lambda v:(1-v)**2*p1+2*v*(1-v)*m+v*v*end)((q_-1)/1.35) for q_ in k]);w=np.clip((k-1)/1.35,0,1)
        A+=np.stack([.05*np.sin(5*k*2+sd),.03*np.cos(4*k*2),0*k],1)*np.clip(k,0,1)[:,None]*np.clip(3-k,0,1)[:,None];A+=(np.stack([np.sin(9*w+i),np.cos(8*w+2*i),np.sin(7*w+3*i)],1)*.07*np.sin(np.pi*w)[:,None]);P.append(A)
    return np.array(P),np.interp(u,[0,.5,.62,1],[.105,.095,.070,.028])
class Vessels:
    """red supply and blue return with cells that stream along"""
    def __init__(s,n=150):
        s.A=tree(1,2);s.B=tree(-1,5);s.ma=mat('art',(.78,.02,.025),.25,coat=.7,emit=(1.,.03,.02),es=.12);s.mv=mat('vein',(.10,.10,.62),.25,coat=.7,emit=(.08,.10,1.),es=.10);r=np.random.default_rng(3);s.n=n;s.k=r.integers(0,9,n);s.ph=r.random(n);s.of=r.uniform(-.42,.42,(n,2));s.c=Swarm('cel',n,mat('celm',(.95,.16,.10),.3,coat=.5,emit=(1.,.20,.10),es=.42),sub=2);s.c.o.visible_shadow=False
    def set(s,tag,t,fill=1.,flow=1.,back=None,dark=0.,ph=None,cs=1.,**k):
        """fill 0..1: how far the blood has come; flow: speed of the cells (or give ph, the distance they have moved); dark: blood below the twist turns dark"""
        k=k or tag.a;back=fill if back is None else back;u=np.linspace(0,1,70)
        for nm,(P,R),m,f in(('va',s.A,s.ma,fill),('vb',s.B,s.mv,back)): Q=[tag.warp(p,**k) for p in P];g=sm(0,-.06,u-f*1.08);tubes(nm,Q,[R*g+1e-4]*len(P),m,10)
        a=(s.ph+(t*flow*.42 if ph is None else ph))%1.;dn=np.arange(s.n)%2==0;v=np.where(dn,a,1-a);Pa=np.where(dn[:,None],s.A[0][s.k,(v*68.9).astype(int)],s.B[0][s.k,(v*68.9).astype(int)]);Pb=np.where(dn[:,None],s.A[0][s.k,(v*68.9).astype(int)+1],s.B[0][s.k,(v*68.9).astype(int)+1]);C=Pa+(Pb-Pa)*((v*68.9)%1)[:,None];rr=np.interp(v,u,s.A[1]);C[:,0]+=s.of[:,0]*rr;C[:,1]+=-abs(s.of[:,1])*rr-rr*.55;on=sm(0,-.05,v-np.where(dn,fill,back));s.c.set(tag.warp(C,**k),(rr*.62*cs*on*sm(0,.04,v)*sm(1,.96,v))[:,None]*V3(1.,1.,1.)+1e-5)
def roof(name='roof',flush=0.,root=True,cx=0.,R=R0,span=(-1.35,.62),w=9.5,cut=False,at=(0,0,0),hole=.62):
    """the underside of a fold of skin (part of a wide roll along x); a small cone in the middle carries the stalk"""
    u=np.linspace(-1,1,300);x=np.sign(u)*np.abs(u)**1.5*w;v=np.linspace(0,1,330);k=-span[0]/(span[1]-span[0]);a=np.where(v<k,span[0]*(np.abs(v-k)/k)**1.4,span[1]*(np.abs(v-k)/(1-k))**1.4)
    if cut:a=np.linspace(0,1,200)**1.4*span[1]
    X,A=np.meshgrid(x,a,indexing='ij');C,H=surface(X+30,R*A+30);r=np.hypot(X,R*A);dn=.55*np.exp(-(r/hole)**2)*root;q=R+dn-H*1.0
    C=mix(C,[.72,.13,.09],(np.exp(-(r/1.6)**2)*.35*root+flush)*.8) if (root or np.any(flush)) else C;P=np.stack([X+cx,q*np.sin(A),R-q*np.cos(A)],-1)+np.asarray(at);return mesh(name,P.reshape(-1,3),gridfaces(*X.shape),SKIN(),C.reshape(-1,3))
def lightsT(k=1.): return [light((-9,-13,3),(0,0,-3),1250*k,5),light((9,-9,-9),(0,0,-3),520*k,6,(1,.86,.78)),light((3,8,-9),(0,0,-3),560*k,5,(.82,.90,1))]
def swing(t,t0,a=.55,w=5.2,d=1.0): return 0. if t<t0 else a*math.sin(w*(t-t0))*math.exp(-d*(t-t0))
class Poke(Hand):
    def __init__(s,sd='R',**k): super().__init__(sd,**k);b='finger2-3.'+sd;s.i=np.argmin(np.linalg.norm(s.h.V-(s.h.tail[b]+.02*s.h.dir(b)),axis=1))
    def tip(s,p,x,z,curl=(.05,.74,.82,.86),thumb=(.75,.55),scale=10.): a=dict(x=x,z=z,curl=curl,thumb=thumb,scale=scale);s.set((0,0,0),**a);return s.set(np.asarray(p)-s.v[s.i],**a)
def tick(name,s=1.,m=None):
    q=[(-.62,.02),(-.40,.24),(-.16,-.02),(.42,.60),(.64,.38),(-.16,-.46)];return extrude(name,[[(a*s,b*s) for a,b in q]],.22*s,m or mat('tickm',(.02,.55,.13),.25,coat=.7,emit=(.05,1.,.2),es=.25),.05*s)
# ---------- shots ----------
def A_():                                               # this little flap of skin has its own blood supply
    world();lightsT();roof();T=Tag();v=Vessels();h=Poke('R',name='fa');G=.42
    def fr(t):
        k=S(1.12,1.62,t);a=swing(t,G,.62,5.0,.95)+.05*math.sin(2.1*t);T.set(sw=(a,.06*math.sin(1.7*t)),alpha=1-.74*k);v.set(T,t,fill=S(1.30,2.45,t)*1.02,back=S(1.75,2.85,t)*1.02);show(k>.02,*[bpy.data.objects[n] for n in('va','vb')],v.c.o)
        x=-4.6+2.9*S(-.1,G,t)-6*S(G+.06,1.1,t);h.tip((x,-.55,-4.6),(1,.10,-.04),(0,-.35,1),scale=11.);show(t<1.15,h.o);u=S(0,2.9,t);w=S(.9,2.5,t);look(lerp((-2.6,-16.5,-6.6),(1.9,-11.6,-4.4),.5*u+.5*w),lerp((0,0,-2.9),(0,0,-3.0),u),50,t,.005,roll=lerp(-.06,.05,u))
    return fr
def B_():                                               # they grow where skin rubs together
    world();light((-9,-15,9),(0,0,0),2300,6);light((11,-11,-7),(0,0,0),620,7,(1,.88,.80));light((2,-3,13),(0,0,0),500,5);R=6.4;T=Tag('tg',.055)
    X,A=np.meshgrid(np.linspace(-11,11,300),np.linspace(-2.5,.45,330),indexing='ij');Cs=[surface(X+p,R*A+30) for p in(20,55)]
    def fr(t):
        op=S(4.55,5.35,t);sl=1.25*math.sin(6.6*(t-2.9))*(1-.8*op);gl=(.45+.55*math.sin(6.6*(t-2.9)+1.57)**2)*(1-.7*op);dz=1.15*op;sqz=.10*math.sin(13.2*(t-2.9))*(1-op)
        for i,(s_,(C,H)) in enumerate(zip((1,-1),Cs)):
            fl=np.exp(-((A+.42)/.42)**2)*gl*.85;C=mix(C,[.80,.10,.07],np.clip(fl,0,.9));q=R-H;z=(R-.22+sqz)*s_+dz*s_-s_*q*np.cos(A);y=q*np.sin(A);mesh('ro%d'%i,np.stack([X+sl*s_,y,z],-1).reshape(-1,3),gridfaces(*X.shape,flip=i==1),SKIN(),C.reshape(-1,3))
        g=.06+.50*S(3.42,5.0,t)+.03*math.sin(5*t)*S(4.6,5,t);a0=-.80;T.set(sw=(-.26*math.cos(6.6*(t-2.9))*(1-.7*op),-.62+.25*op),g=g,at=(sl+.2,R*math.sin(a0)+.10,R-.22+dz-R*math.cos(a0)+.10));u=S(2.9,5.5,t);look(lerp((-4.8,-20.5,2.6),(2.4,-15.5,-1.0),u),lerp((0,-2,.4),(.2,-4,-.1),u),50,t,.005,roll=lerp(.05,-.05,u))
    return fr
def C_():                                               # like your neck, and your armpits (1 unit = 10 cm)
    world();light((-13,-17,26),(0,0,14),4600,7);light((14,-13,14),(0,0,14),1300,8,(1,.92,.84));light((4,14,22),(0,0,14),3300,7,(.82,.9,1));p=Person('pc','male',hair='short',shirt=None,pants=(.05,.08,.20),shoes=(.7,.7,.7),chest=True);rg=[lathe('cr%d'%i,[(1+.075*math.cos(a),.075*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('crm%d'%i,(1.,.80,.12),1.35,1.),80) for i in(0,1)]
    vt,f=iso(tagd,(-2.3,-2.2,-6.7),(2.4,2.1,.55),.22);sw=[Swarm('ts%d'%i,9,mat('tsm',(.50,.20,.13),.4,coat=.3),vt*.16+V3(0,0,.03),f) for i in(0,1)];g=np.random.default_rng(4);of=g.normal(size=(9,3));sk=p.parts[0][0]
    for o in rg:o.visible_shadow=False
    cam=lambda t:lerp(lerp((-4.6,-9.6,14.9),(-3.6,-8.4,15.0),S(5.5,6.2,t)),(-3.4,-9.6,13.0),S(6.05,6.75,t))+V3(.5*S(5.5,7.4,t),0,0)
    def fr(t):
        up=S(6.10,6.62,t);H={'R':dict(at=lerp((-3.3,-.6,9.4),(-3.05,-.35,18.6),up)+V3(-1.6,-.6,0)*math.sin(math.pi*up),x=lerp((0,-.25,-1),(.85,.1,.25),up),z=lerp((-1,-.1,0),(-.1,.55,.85),up),pole=lerp((-1,.4,-.4),(-1,-.15,.6),up),curl=(.35,.4,.45,.5),thumb=(.3,.3))};p.act({'head':[((0,1,0),14*S(5.5,6.0,t)-8*up),((0,0,1),12*S(5.5,6.0,t)-6*up)],'spine03':((0,1,0),-5*up)},(0,0,0),.25-.15*up,H,gaze=(-.25,-1,.05),extra=p.smile(.25));bpy.context.view_layer.update()
        vv=verts(sk)@np.array(sk.matrix_world)[:3,:3].T+np.array(sk.matrix_world.translation);n0,n1=p.bone('neck01'),p.bone('head');sh=p.bone('upperarm01.R');T0=lerp(n0,n1,.22)+V3(-.55,-.35,.0);T1=sh+V3(.10,-.55,-.62)
        for i,(c,t0,o) in enumerate(((T0,5.62,rg[0]),(T1,6.72,rg[1]))):
            i0=np.argmin(np.linalg.norm(vv-c,axis=1));q=[vv[np.argmin(np.linalg.norm(vv-(vv[i0]+of[j]*(V3(.30,.24,.17) if i==0 else V3(.26,.2,.26))),axis=1))] for j in range(9)];k=np.array([max(spring(t0+.05*j,t,.4,14),0) for j in range(9)]);D=np.array(q)-lerp(n0,n1,.4) if i==0 else np.array(q)-(sh+V3(0,.3,.4));D/=np.linalg.norm(D,axis=1)[:,None]+1e-9;x=np.cross(D,V3(0,0,-1.));x/=np.linalg.norm(x,axis=1)[:,None]+1e-9;zz=-(D*.75+V3(0,0,-.65));zz/=np.linalg.norm(zz,axis=1)[:,None];y=np.cross(zz,x);sw[i].set(np.array(q),k*(.25+.06*of[:,0].clip(-1,1))+1e-5,np.stack([x,y,zz],-1))
            z=spring(t0,t,.5,11);d=nrm(cam(t)-c);o.matrix_world=Matrix.Translation(tuple(c+d*1.0))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Scale(max((.95+.05*math.sin(9*t))*z,.001),4);show(t>=t0 and (i==1 or t<6.45),o)
        u=S(6.05,6.75,t);v=S(5.5,7.4,t);look(cam(t),lerp((-.25,-.2,14.75),(-1.75,-.2,13.7),u),50,t,.005,roll=lerp(-.05,.05,v))
    return fr
def section(name='sec',w=9.5,dep=8.):
    X,D=np.meshgrid(np.linspace(-w,w,420),np.linspace(0,1,300)**1.2*dep,indexing='ij');C,H=layers(X*.8,D*.62,2.4,.16,3);C=mix(C,[.95,.72,.64],.18*np.ones(X.shape));return mesh(name,np.stack([X,-H*.8,D],-1).reshape(-1,3),gridfaces(*X.shape),CUTM(),C.reshape(-1,3))
def fibres(n=170,seed=3):
    """loose wavy strands inside the cut bag"""
    g=np.random.default_rng(seed);u=np.linspace(-1,1,34);P=[];R=[];C=[]
    while len(P)<n:
        c=V3(g.uniform(-1.6,1.6),g.uniform(-.10,.30),g.uniform(-6.,-2.5));a=g.uniform(0,TAU);L=g.uniform(.5,1.35);e=V3(math.cos(a),0,math.sin(a));p=c+e*(u*L)[:,None]+np.stack([0*u,.05*np.sin(5*u+len(P)),0*u],1)+np.cross(e,V3(0,1,0))*(.13*np.sin(g.uniform(3,6)*u+g.uniform(0,6)))[:,None]
        if np.max(tagd((p[:,0],0*u,p[:,2])))>-.20:continue
        P.append(p);R.append(g.uniform(.014,.042)*np.clip((1-np.abs(u))*6,.1,1));C.append(lerp((.86,.46,.42),(.98,.84,.78),g.random()))
    return P,R,C
def D_():                                               # inside it is just loose collagen
    world();L=lightsT();roof(cut=True,root=False,span=(-1.35,.62));section();T=Tag('tc',.04,cut=True);P,R,C=fibres();m=mat('fib',rough=.34,coat=.5,bump=.3,bscale=9,bdist=.03,attr=True);F=Tag('tf',.045);d0=-1.
    def fr(t):
        a=.05*math.sin(2.3*t)+.10*math.sin(5*(t-7.4))*math.exp(-2*(t-7.4));k=dict(sw=(a,0.));T.set(**k);o=S(7.62,8.35,t);F.set(sw=(a+.0,-1.35*o),alpha=1-o,at=(0,-2.2*o,.4*o));show(o<.98,F.o);Q=[T.warp(p+np.stack([.05*np.sin(2.5*t+i+6*p[:,2]),-.05+.05*np.sin(1.9*t+2*i)+0*p[:,0],.05*np.cos(2.2*t+i+5*p[:,0])],1),**k) for i,p in enumerate(P)];tubes('fibs',Q,R,m,9,C);show(o>.2,bpy.data.objects['fibs']);u=S(7.4,10.0,t);w=S(8.2,9.9,t);look(lerp((3.0,-17.0,-5.6),(-1.5,-10.2,-4.6),.45*u+.55*w),lerp((0,0,-2.8),(0,0,-3.7),w),50,t,.005,roll=lerp(.05,-.05,u))
    return fr
def E_():                                               # a thin stalk with tiny blood vessels
    world();lightsT();roof();T=Tag();v=Vessels(220)
    def fr(t):
        k=S(10.75,11.30,t);T.set(sw=(.07*math.sin(2.1*t),.04*math.sin(1.7*t)),alpha=1-.76*k);v.set(T,t,flow=.55,cs=1.1);show(k>.02,*[bpy.data.objects[n] for n in('va','vb')],v.c.o);u=S(10.0,12.45,t);w=S(10.0,10.7,t);z=S(11.0,12.4,t);look(lerp(lerp((-4.5,-12.5,-5.2),(-3.0,-8.2,-2.6),w),(1.6,-5.4,-1.9),z),lerp(lerp((0,0,-3.2),(0,0,-1.7),w),(0,0,-1.55),z),50,t,.005,roll=lerp(-.06,.06,u))
    return fr
def F_():                                               # it is harmless
    world(top=(.30,.74,.50),low=(.06,.42,.26));lightsT();roof();T=Tag();o=tick('tk',1.25)
    def fr(t):
        q=.16*math.sin(15*(t-12.55))*math.exp(-2.6*(t-12.55)) if t>12.55 else 0.;T.set(sw=(.20*math.sin(4.3*(t-12.4)),.0),sq=q);k=spring(12.84,t,.45,13);put(o,(1.32,-2.2,-1.95),(math.pi/2,0,.12*math.sin(3*t)),max(k,.001));show(k>.01,o);u=S(12.45,13.5,t);look(lerp((-2.6,-14.6,-4.8),(1.6,-13.4,-4.2),u),(0.2,0,-3.3),50,t,.005,roll=lerp(-.05,.04,u))
    return fr
def G_():                                               # but if the stalk gets twisted
    world();lightsT();roof();T=Tag();v=Vessels(170)
    def fr(t):
        k=S(13.55,14.0,t);tw=11.0*S(14.02,14.98,t)+.5*math.sin(9*t)*S(14.9,15.1,t);T.set(sw=(.05*math.sin(6*t),.03*math.sin(2*t)),tw=tw,alpha=1-.62*k);v.set(T,t,flow=.55*(1-.8*S(14.4,15.,t)),ph=.23*(min(t,14.5)-13.5)+.05*S(14.5,15.1,t));u=S(13.5,15.1,t);look(lerp((-3.6,-13.8,-5.0),(2.2,-8.6,-2.8),u),lerp((0,0,-3.0),(0,0,-2.0),u),50,t,.005,roll=lerp(.05,-.07,u))
    return fr
def H_():                                               # the blood is cut off
    world(top=(.42,.10,.12),low=(.10,.012,.03));lightsT(.9);roof();T=Tag();n=90;v=Vessels(60);r=np.random.default_rng(6);c=Swarm('jam',n,mat('celm',(.95,.16,.10),.3,coat=.5,emit=(1.,.20,.10),es=.42),sub=2);c.o.visible_shadow=False;z1=np.sort(r.uniform(-1.30,.25,n));an=r.uniform(0,TAU,n);rd=np.sqrt(r.random(n))*.12;sp=r.uniform(.6,2.0,n)
    def fr(t):
        T.set(sw=(.03*math.sin(3*t),0.),tw=11.+.25*math.sin(8*t),alpha=.30);v.set(T,t,flow=0.,ph=.01*math.sin(9*t),cs=.6);z=np.maximum(z1+1.6-sp*2.2*(t-14.95),z1)+.018*np.sin(16*t+an);C=np.stack([.09+rd*np.cos(an),-.05+rd*np.sin(an)-.05,z],1);c.set(T.warp(C,sw=(.03*math.sin(3*t),0.)),np.full(n,.062));q=S(15.3,16.0,t);tint(v.ma,col=lerp((.78,.02,.025),(.26,.015,.05),q),es=.12*(1-q));tint(v.mv,col=lerp((.10,.10,.62),(.07,.05,.22),q),es=.10*(1-q));cross('xx',(.25,-1.6,-2.05),.10,S(15.80,15.90,t));u=S(15.1,16.2,t);j=.05*math.exp(-9*max(t-15.86,0))*math.sin(60*t)*(t>15.86);look(lerp((-2.4,-7.6,-2.4),(1.0,-6.3,-1.5),u)+V3(j,0,j),lerp((0,0,-1.0),(0,0,-1.15),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
def I_():                                               # it turns black and falls off
    world();lightsT();roof();T=Tag();C0=T.C.copy();st=T.V[:,2];d=Dust(26,4,mat('crumb',(.05,.02,.02),.7),.10,'crumb');TF=17.50;up=st>-1.40;show(False,T.o);F=np.asarray(T.f);nu=up[F].sum(1);O=[mesh('iu',T.V,F[nu==3],T.m,C0),mesh('il',T.V,F[nu<3],T.m,C0)];BI=T.m.node_tree.nodes['Principled BSDF'].inputs
    def fr(t):
        a=S(16.2,16.75,t);b=S(16.55,17.15,t);w=sm(-1.0-1.*(1-a),-1.9-1.*(1-a)*0,st)*.0+sm(-.95,-1.9,st);C=mix(C0,[.30,.035,.16],w*a);C=mix(C,[.020,.011,.013],w*b);f=max(t-TF,0);BI['Roughness'].default_value=.36+.34*b;BI['Coat Weight'].default_value=.38*(1-.9*b)
        P=T.warp(T.V,sw=((.10*math.sin(3*t)+.16*math.sin(9*t)*S(17.0,17.5,t))*(1-S(TF,TF+.1,t)),0.),tw=11.*(1-0*b),dry=.85*b);Pl=P.copy()
        if f>0:
            c=P[~up].mean(0);A=np.array(Matrix.Rotation(2.6*f,3,(.35,.2,1.)))@np.array(Matrix.Rotation(1.2*f,3,'Y'));Pl=(P-c)@A.T+c+V3(.7*f,-1.2*f,-13*f*f);q=S(0,.35,f);P=P*V3(1,1,1-.35*q)
        mesh('iu',P,col=C);mesh('il',Pl,col=C);d.set(np.tile(V3(0,-.1,-1.5),(26,1)),np.full(26,f),.7,(0,-.4,-1.2),.8,5.);u=S(16.2,18.2,t);v=S(TF,TF+.55,t);look(lerp((-2.8,-14.2,-4.9),(1.9,-11.4,-3.6),u),lerp((0,0,-2.9),(0,0,-3.5),v)-V3(0,0,-1.3)*S(17.75,18.2,t),50,t,.005,roll=lerp(.05,-.05,u))
    return fr
def tweezers(name,c,d,g=.05,s=.30):
    u=np.linspace(0,1,40);R=rotto(d,(0,.2,1))[0];Q=[]
    for sg in(1,-1):
        p=np.stack([lerp(-34*s,.12,u),0*u,sg*np.interp(u,[0,.45,.8,.95,1],[.05,.75,.72,g+.08,g])],1)
        for _ in range(8):p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
        Q.append(np.asarray(c)+p@R.T)
    return tubes(name,Q,[np.interp(u,[0,.1,.6,1],[.30,.42,.30,.10])]*2,STEEL(),14)
def J_():                                               # doctors do the same thing on purpose
    world(top=(.30,.72,.74),low=(.05,.38,.44));lightsT();roof();T=Tag();th=mat('thr',(.02,.12,.62),.45,coat=.3);C0=T.C.copy();st=T.V[:,2]
    def fr(t):
        k=S(19.05,19.75,t);r=lerp(1.35,.27,k);j=.03*math.sin(26*t)*S(19.6,19.9,t);pn=.45*np.exp(-((T.V[:,2]+1.35)/.28)**2)*S(19.45,19.8,t);V=T.V.copy();V[:,:2]*=(1-pn)[:,None];C=mix(C0,[.40,.06,.18],sm(-1.2,-2.2,st)*.75*S(19.75,20.4,t));mesh('tg',T.warp(V,sw=(.05*math.sin(2.4*t),.0)),col=C)
        a=np.linspace(-.5*math.pi+.12,1.5*math.pi-.12,70);z=-1.35;K=V3(0,-r-.05,z);lp=np.stack([r*np.cos(a),r*np.sin(a),z+.10*np.sin(a)*(1-k)],1);u=np.linspace(0,1,40)[:,None];e=lerp(1.15,1.72,S(18.9,19.8,t));E1=K+V3(e+j,-1.0,.55+.2*math.sin(2*t));E2=K+V3(-e-j,-1.0,.35-.2*math.sin(2*t));sg=.6*(1-k);q1=K+(E1-K)*u+V3(0,0,-sg)*np.sin(np.pi*u);q2=K+(E2-K)*u+V3(0,0,-sg)*np.sin(np.pi*u);kn=np.linspace(0,1,50);kr=.15;kk=K+np.stack([kr*np.sin(TAU*2*kn),-.04+kr*.7*np.cos(TAU*3*kn),kr*np.cos(TAU*2*kn)],1)
        tubes('th',[lp,q1,q2,kk],[np.full(70,.075),np.full(40,.07),np.full(40,.07),np.full(50,.07)],th,12);tweezers('t1',E1,(-1,.30,-.22));tweezers('t2',E2,(1,.30,-.10));v=S(18.2,20.5,t);look(lerp((-3.0,-14.8,-5.0),(2.0,-10.2,-2.9),v),lerp((0,0,-2.6),(0,0,-2.0),v),50,t,.005,roll=lerp(-.05,.05,v))
    return fr
def K_():                                               # if you suddenly get a lot of them
    world();light((-22,-34,22),(0,0,0),15000,14);light((24,-28,-8),(0,0,0),4200,16,(1,.88,.80));light((4,20,26),(0,0,0),9000,14,(.82,.9,1));R=17.;X,A=np.meshgrid(np.linspace(-30,30,420),np.linspace(-1.75,1.75,360),indexing='ij');C,H=surface(X*.55+40,R*A*.55+40);cr=sum(np.exp(-((X-c-1.1*np.cos(A*1.6+c))/.55)**2) for c in(-13,1.5,15));q=R-H*1.6-.55*cr;C=mix(C,[.55,.21,.14],np.clip(cr,0,1)*.45);mesh('neck',np.stack([q*np.sin(A),-q*np.cos(A),X],-1).reshape(-1,3),gridfaces(*X.shape,flip=True),SKIN(),C.reshape(-1,3))
    n=46;vt,f=iso(tagd,(-2.3,-2.2,-6.7),(2.4,2.1,.55),.16);r=np.random.default_rng(12);Q=[]
    while len(Q)<n:
        a,z=r.uniform(-1.0,1.0),r.uniform(-18,17)
        if all((R*(a-b))**2+(z-y)**2>9. for b,y in Q):Q.append((a,z))
    Q=np.array(sorted(Q,key=lambda p:(p[0]*R)**2+p[1]**2));sz=r.uniform(.38,.80,n);T0=20.62+1.30*(np.arange(n)/n)**.75;sw=Swarm('many',n,mat('manym',rough=.38,coat=.35,bump=.3,bscale=7,bdist=.05,attr=True),vt,f,col=True);cs=np.stack([mix(V3(.62,.28,.18)[None],[.42,.16,.10],r.random(1))[0] for _ in range(n)]);pw=r.uniform(0,6,n)
    def fr(t):
        k=np.array([max(spring(a,t,.38,15),0) for a in T0]);N=np.stack([np.sin(Q[:,0]),-np.cos(Q[:,0]),0*Q[:,0]],1);w=.10*np.sin(4*t+pw);D=N*.62+V3(0,0,-.78)+np.stack([w,0*w,0*w],1);D/=np.linalg.norm(D,axis=1)[:,None];x=np.cross(V3(0,0,1.),N);x-=D*np.sum(x*D,1)[:,None];x/=np.linalg.norm(x,axis=1)[:,None];zz=-D;M=np.stack([x,np.cross(zz,x),zz],-1);sw.set(N*(R-.15)+np.c_[0*Q[:,1],0*Q[:,1],Q[:,1]],sz*k+1e-5,M,cs);u=S(20.5,22.2,t);v=(t-20.5)/1.7;look(lerp((-12,-52,-5),(12,-66,3),.4*u+.6*v),(0,-8,-1.2),50,t,.004,roll=lerp(-.07,.06,u))
    return fr
def L_():                                               # check your blood sugar (1 unit = 1 cm)
    world();light((-12,-18,14),(0,0,0),2600,6);light((13,-13,-2),(0,0,0),700,7,(1,.92,.84));light((3,12,13),(0,0,0),1700,7,(.82,.9,1));W=mat('mbody',(.86,.88,.92),.28,coat=.6);b=rbox('mb',(6.2,1.6,9.6),.75,W,6);sc_=rbox('ms',(4.7,.2,3.6),.09,mat('mscr',(.42,.62,.50),.25,coat=.8,emit=(.45,.80,.55),es=.35));bt=[rbox('bt%d'%i,(1.25,.3,.62),.14,mat('mbtn',(.05,.30,.62),.35,coat=.4)) for i in range(2)];dk=mat('mdig',(.01,.03,.02),.5);N=[92,101,110,118,127,138];dg=[text('dg%d'%i,str(k),2.35,.06,dk) for i,k in enumerate(N)];un=text('un','mg/dL',.62,.06,dk);ar=mesh('mup',[(-.5,0,0),(.5,0,0),(0,0,.8)],[(0,1,2)],dk,smooth=False);st=rbox('mst',(1.05,.10,3.3),.03,mat('mstr',(.93,.93,.90),.4,coat=.2));se=rbox('mse',(.62,.12,.8),.03,mat('mse',(.80,.10,.08),.3,coat=.4));P=[(b,(0,0,0)),(sc_,(0,-.78,2.1)),(bt[0],(-1.2,-.80,-1.1)),(bt[1],(1.2,-.80,-1.1)),(un,(.9,-.93,.95)),(ar,(-1.55,-.93,.68)),(st,(0,-.25,-6.1)),(se,(0,-.30,-7.35))]+[(o,(0,-.93,2.5)) for o in dg];h=Poke('R',name='fl');dr=ball('bd',(0,0,0),1.,mat('blood',(.42,.006,.010),.12,coat=1.),4);T=22.55
    def fr(t):
        M=Matrix.Rotation(.10*math.sin(1.6*(t-22.2))-.05,4,'Z')@Matrix.Rotation(-.12+.05*math.sin(1.9*t),4,'X')
        for o,p in P:o.matrix_world=M@Matrix.Translation(p)@(Matrix.Rotation(math.pi/2,4,'X') if o in dg or o is un else Matrix())
        i=int(np.clip((t-T-.08)/.075,-1,5));[show(j==i,o) for j,o in enumerate(dg)];show(i>=0,un);hi=S(23.02,23.10,t);show(i==5 and (t*7)%1<.72,ar);tint(MC['mscr'],col=lerp((.42,.62,.50),(.95,.36,.22),hi),emit=lerp((.45,.80,.55),(1.,.30,.15),hi),es=.35+.55*hi*(.6+.4*math.sin(22*t)));tp=np.array(M@Vector((0,-.45,-7.75)));a=1-S(22.2,T,t);b_=S(T+.30,T+.75,t);p=tp+V3(2.4,-1.8,-2.6)*a+V3(1.8,-2.0,-2.4)*b_+V3(.45,-.35,-.40);h.tip(p,(-.72,.35,.60),(.35,-.75,.55),scale=8.6);k=1-S(T,T+.16,t);dr.matrix_world=Matrix.Translation(tuple(p+V3(-.28,-.05,.30)))@Matrix.Scale(max(.30*k,.001),4);show(k>.02,dr);u=S(22.2,23.6,t);look(lerp((-6.5,-25.5,1.5),(3.6,-21.5,3.2),u),lerp((0,0,-1.6),(0,0,-.3),u),50,t,.005,roll=lerp(-.05,.05,u))
    return fr
def M_():                                               # an early sign of insulin problems
    world(top=(.40,.16,.52),low=(.08,.02,.16));light((-12,-18,16),(0,0,0),3000,6);light((13,-14,2),(0,0,0),900,7,(1,.85,.9));light((3,-6,-12),(0,0,-4),300,6);X,Z=np.meshgrid(np.linspace(-15,15,300),np.linspace(-15,15,300),indexing='ij');q=fbm(X*.35+20,Z*.35+20,3);w1,w2=worley(X*.55,Z*.55,8);Y=.045*(X**2+Z**2)-1.1*q-.35*np.clip(1-w1,0,1);C=mix(np.broadcast_to(V3(.62,.20,.42),X.shape+(3,)),[.86,.42,.60],q*1.1);C=mix(C,[.45,.10,.32],np.exp(-((w2-w1)/.12)**2)*.5);mesh('wall',np.stack([X,Y+1.6,Z],-1).reshape(-1,3),gridfaces(*X.shape),mat('wallm',rough=.35,coat=.5,bump=.2,bscale=3,attr=True),C.reshape(-1,3))
    a=np.linspace(0,math.pi,40);ar=lambda w,h:[(w*math.cos(b),h+w*math.sin(b)) for b in a]+[(-w,-3.6),(w,-3.6)];fm=extrude('dfr',[ar(3.1,1.4),ar(2.45,1.4)[::-1]],1.4,mat('dfr',(.95,.80,.30),.3,coat=.6),.16);dr=extrude('dor',[ar(2.42,1.4)],.6,mat('dor',(.20,.42,.80),.32,coat=.6),.10);[setattr(o,'matrix_world',Matrix.Translation((0,y,0))@Matrix.Rotation(math.pi/2,4,'X')) for o,y in((fm,.2),(dr,.45))];pl=lathe('lkp',[(0,.2),(.80,.2),(.85,.12),(.85,-.1)],mat('lkp',(.92,.72,.22),.32,metal=.6,coat=.4),48);pl.matrix_world=Matrix.Translation((0,0,0))@Matrix.Rotation(math.pi/2,4,'X');G=mat('gold',(.98,.74,.16),.28,metal=.55,coat=.5)
    kp=[lathe('kb',[(1.05+.30*math.cos(b),.30*math.sin(b)) for b in np.linspace(0,TAU,24)],G,64),lathe('ks',[(0,0),(.24,0),(.24,3.6),(.17,3.7),(0,3.7)],G,32),rbox('k1',(.72,.20,.30),.05,G),rbox('k2',(.55,.20,.30),.05,G)];n=34;r=np.random.default_rng(9);pos=[]
    for l,c in((0,11),(1,9),(2,8),(3,6)):
        for i in range(c): pos.append(((i-(c-1)/2)*1.16+r.normal(0,.05),-1.7-.3*l*.3+r.normal(0,.16),-6.6+1.10*l))
    pos=np.array(pos)[:n];b0=rbox('cb0',(1,1,1),.12,mat('sug',(.95,.94,.92),.45,coat=.3,bump=.35,bscale=14,bdist=.03));V0,F0=verts(b0),faces(b0);show(False,b0);su=Swarm('sugar',n,MC['sug'],V0,F0);T0=23.62+1.75*np.arange(n)/n;ro=r.normal(0,.13,n);v0=r.uniform(-1.4,1.4,n)
    def fr(t):
        tw=.34*math.sin(15*(t-24.2))*S(24.2,24.35,t)*(1-.35*S(25.2,26.2,t));y=-6.6+2.7*S(23.65,24.2,t);K=Matrix.Translation((0,y,0))@Matrix.Rotation(tw,4,'Y');kp[0].matrix_world=K@Matrix.Translation((0,-1.25,0));kp[1].matrix_world=K@Matrix.Rotation(-math.pi/2,4,'X');kp[2].matrix_world=K@Matrix.Translation((.45,3.25,0));kp[3].matrix_world=K@Matrix.Translation((.40,2.75,0))
        e=np.clip((t-T0)/.42,0,1);f=1-(1-e)**1;C=pos+np.stack([v0*(1-e),-1.2*(1-e),11*(1-e*e)],1);C[:,2]+=.25*np.sin(np.clip((t-T0-.42)/.18,0,1)*np.pi);b=ro+(1-e)*4*v0;M=np.zeros((n,3,3));M[:,0,0]=M[:,2,2]=np.cos(b);M[:,0,2]=np.sin(b);M[:,2,0]=-np.sin(b);M[:,1,1]=1;su.set(C,np.where(t>T0-.02,1.02,1e-5),M);rd=S(24.3,24.6,t)*(.5+.5*math.sin(11*t));tint(MC['lkp'],emit=(1.,.05,.03),es=.9*rd);u=S(23.6,26.4,t);v=(t-23.6)/2.8;look(lerp((-14.0,-17.0,5.6),(-7.5,-20.5,2.0),.4*u+.6*v),lerp((-.2,-1.2,-.6),(0,-.8,-1.5),u),50,t,.005,roll=lerp(-.05,.05,u))
    return fr
class Cube:
    """a sugar cube"""
    def __init__(s): s.o=rbox('zucker',(2,2,2),.22,mat('sug',(.95,.94,.92),.45,coat=.3,bump=.35,bscale=8,bdist=.06))
    def put(s,M): s.o.matrix_world=M
if __name__=='__main__':
    import follow
    Z_=lambda:follow.ending(26.4,29.16,30.85,follow.die(Cube),top=(.98,.62,.45),low=(.62,.20,.16))
    run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,M=M_,Z=Z_),CUT+[30.85],exposure=-.05)
