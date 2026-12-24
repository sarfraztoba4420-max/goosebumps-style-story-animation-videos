"""Reel: the doctor who cracked the knuckles of one hand for 50 years. People: 1 unit = 10 cm; joint: 1 unit = 2 mm. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from saw.anim import bolts,gcol,bx
from extras import *
CUT=[0,2.72,3.80,6.26,7.82,9.84,13.60,15.40,19.32,20.25]
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TR=lambda *p:Matrix.Translation(p)
def shake(t,hits,a=.12): return sum(a*k*math.exp(-9*(t-h))*math.sin(62*(t-h)) for h,k in hits if t>h)
JAW=lambda a:{'jaw':((1,0,0),a)}
class Doc(Person):
    """the doctor; age 0..1 turns the hair grey"""
    def __init__(s):
        super().__init__('doc','male',hair='short',haircol=(.10,.05,.025),shirt=(.90,.92,.94),pants=(.10,.12,.18),sleeve='long');labcoat(s);s.specs();s.ho=[o for o,_,b in s.rigid if o.name in('dochair','docbrow')];s.hc=[cols(o).copy() if o.data.color_attributes.get('Col') else None for o in s.ho]
    def age(s,k):
        for o,c in zip(s.ho,s.hc):
            if c is None:tint(o.data.materials[0],tuple(lerp((.08,.04,.02),(.62,.62,.62),k)));continue
            q=c.copy();g=c[:,:3].mean(1,keepdims=True);g=.30+.55*(g-g.min())/(g.max()-g.min()+1e-6);q[:,:3]=c[:,:3]*(1-k)+g*k;o.data.color_attributes['Col'].data.foreach_set('color',q.ravel())
        return s
def room(col=(.03,.36,.42),top=(.42,.70,.74),low=(.08,.26,.30),k=.7):
    world(top=top,low=low,k=k);L=[light((-13,-24,26),(0,0,13),8200,9,(1,.95,.88)),light((16,-20,14),(0,0,12),2600,12,(1,.86,.72)),light((6,9,26),(0,0,13),5200,9,(.75,.92,1))];bx('wall',(-40,40),(9,9.6),(-6,44),mat('wall',col,.75,bump=.2,bscale=3,bdist=.03),0);bx('wbase',(-40,40),(8.7,9.2),(-6,7.6),mat('wbase',tuple(np.array(col)*.45),.5,coat=.3),.05);bx('wrail',(-40,40),(8.4,9.2),(7.6,8.3),mat('wrail',(.85,.80,.68),.4,coat=.3),.12);return L
def clock(c,r=2.6):
    o=[lathe('ck0',[(0,-.2),(r,-.2),(r+.35,.0),(r+.30,.45),(r,.5),(r-.02,.12),(0,.12)][::-1],mat('ckr',(.80,.12,.05),.3,coat=.6),96),lathe('ck1',[(0,.14),(r,.14)],mat('ckf',(.95,.94,.90),.5),96)]
    for q in o:q.matrix_world=TR(*c)@RX(math.pi/2)
    for i in range(12):a=i*TAU/12;b=bx('ckt%d'%i,(-.07,.07),(-.03,.03),(-.24,.24),mat('ckd',(.03,.03,.04),.4),0);b.matrix_world=TR(c[0],c[1]-.2,c[2])@RY(a)@TR(0,0,r*.84)
    return [bx('ckh%d'%i,(-w,w),(-.03,.03),(-.3,l),mat('ckd',(.03,.03,.04),.4),0) for i,(w,l) in enumerate(((.11,1.3),(.075,2.0)))]
def setclock(h,c,a):
    for o,q,i in zip(h,(a,a*12),(0,1)):o.matrix_world=TR(c[0],c[1]-.24-.04*i,c[2])@RY(q)
def pop3(name,c,t,T,s=1.,col=(1.,.86,.15)):
    """little lines that burst out of a cracking joint"""
    a=max((t-x) if t>x else 9 for x in [T[0]]) if False else min([t-x for x in T if t>=x]+[9]);k=max(0,1-a/.22);P=[]
    for i in range(7):q=-1.35+2.7*i/6;d=V3(math.sin(q),-.15,math.cos(q));r=s*(.55+1.5*(1-k));P.append(np.stack([np.asarray(c)+d*(r+x*s*.55*k) for x in np.linspace(0,1,6)]))
    o=tubes(name,P,[np.full(6,.055*s*(k>0)+1e-5)]*7,glow(name+'m',col,2.2,1.),6);o.visible_shadow=False;show(k>.02,o)
def crackpose(p,t,T,loc=(0,0,0),rz=0.,gaze=(0,-1,0),jaw=0,smile=1.,head=0):
    """one hand squeezes the bent fingers of the other"""
    a=min([t-x for x in T if t>=x]+[9]);q=math.exp(-7*a)*math.cos(16*a) if a<9 else 0;b=min([x-t for x in T if x>t]+[9]);pr=S(.28,0,b);y=-3.5-.10*pr;c=V3(.0,y,12.5+.12*q+.10*pr);H={'L':dict(at=c+V3(.42,.10,-.12),x=(-.88,-.30,.30),z=(.36,-.78,.45),pole=(1,.35,-.8),curl=(.62+.14*pr,.62+.14*pr,.62+.14*pr,.62+.14*pr),spread=0,thumb=(.35,.35)),'R':dict(at=c+V3(-.42-.06*pr,-.62,.18),x=(.92,.12,.05),z=(-.05,-.86,.50),pole=(-1,.35,-.8),curl=(.42,.44,.46,.50),spread=.05,thumb=(.10,.20))}
    return p.act({'neck01':((1,0,0),head),**JAW(jaw)},loc,rz,H,gaze=gaze,extra=p.smile(smile)),c
# ---------- the hand from inside ----------
class Glass(Hand):
    """see-through hand with its bones"""
    def __init__(s,sd='R',name='gh',col=(.20,.62,1.),bone=(.95,.88,.72)): super().__init__(sd,name=name,m=glow(name+'m',col,1.15,.62,edge=-1.5));s.o.visible_shadow=False;s.b=Bones(name+'b',col=bone)
    def put(s,o,x,z,scale,hot=None,**k): s.set(o,x,z,scale=scale,**k);s.b.follow(s,scale,hot);return s
def dark(k=1.): world(top=(.035,.13,.34),low=(.004,.015,.06),k=.8*k);light((-12,-17,15),(0,0,0),3600*k,6,(1,.97,.93));light((13,-13,-6),(0,0,0),1300*k,8,(1,.75,.5));light((3,15,13),(0,0,0),3600*k,7,(.5,.75,1))
# ---------- the joint, cut open ----------
class Joint:
    """knuckle joint cut in half: palm bone below, finger bone above, cartilage, capsule and joint fluid between them"""
    def __init__(s,W=10.,H=15.,n=(430,640)):
        x=np.linspace(-W,W,n[0]);z=np.linspace(-H,H,n[1]);s.X,s.Z=np.meshgrid(x,z,indexing='ij');s.F=gridfaces(*n);w1,w2=worley(s.X*1.55+40,s.Z*1.55+40,3);s.net=np.clip((w2-w1)*2.4,0,1);s.no=fbm(s.X*.9+40,s.Z*.9+40,2);s.fi=fbm(s.X*2.4+50,s.Z*.35+50,5);s.ti=fbm(s.X*.7+70,s.Z*.5+70,6);s.m=mat('jm',rough=.26,coat=.75,attr=True);s.r1=np.hypot(s.X,s.Z+3.6)
        r=np.random.default_rng(4);s.n=130;s.q=r.uniform(-1,1,(s.n,2));s.o=r.uniform(0,9,s.n);s.sp=Swarm('syn',s.n,glow('synm',(1.,.93,.55),1.4,.8),sub=2);s.sp.o.visible_shadow=False;s.sz=r.uniform(.03,.085,s.n);s.bu=ball('gas',(0,0,0),1.,glass('gasm',(.80,.96,1.),.25,.75),5);s.bi=ball('gasi',(0,0,0),1.,glow('gasg',(.55,.88,1.),1.1,.45,edge=1.3),4);s.bi.visible_shadow=False;s.mb=Swarm('mb',26,glass('gasm'),sub=3);s.mq=np.stack([r.uniform(-3.4,3.4,26),r.uniform(-.35,.35,26)],1);s.mr=r.uniform(.08,.24,26)
    def set(s,t,dz=0.,gas=0.,wob=0.):
        X,Z=s.X,s.Z;ax=np.abs(X);zz=Z-dz;inb=lambda d,e=.07:sm(e,-e,d)
        sh=np.interp(Z,[-15,-9,-6.,-4.2],[2.05,2.05,2.4,3.0]);mc=smin(s.r1-3.6,np.maximum(ax-sh,Z+3.4),.5);c1=np.maximum(np.maximum(s.r1-4.0,3.6-s.r1),-3.0-Z+.25*(ax-3.));r2=np.hypot(X,zz+3.6);w=np.interp(zz,[-1.2,.2,2.2,4.6,7.5,15],[3.55,3.75,3.45,2.35,1.95,1.9]);ph=np.maximum(np.maximum(ax-w,4.5-r2),-1.15-zz);c2=np.maximum(np.maximum(4.12-r2,r2-4.5),np.maximum(ax-3.6,-1.3-zz))
        zt_=np.linspace(-15,15,601);ct=np.interp(zt_,[-15,-6.6,-5.6,-3.8,-1.8+.3*dz,.4+.6*dz,2.6+dz,4.0+dz,15],[2.0,2.25,3.4,4.85,5.05-.42*dz,4.85-.42*dz,4.15,2.75,1.6]);kk=np.exp(-(np.arange(-24,25)/11.)**2);ct=np.convolve(np.pad(ct,24,'edge'),kk/kk.sum(),'valid');cap=np.interp(Z,zt_,ct);d=ax-cap;inside=(d<-.0)&(Z>-6.6)&(Z<4.1+dz)
        C=mix(np.broadcast_to(V3(.62,.10,.075),X.shape+(3,)),[.86,.30,.20],np.clip(s.fi*1.9-.5,0,1));C=mix(C,[.96,.72,.30],sm(6.6,7.6,ax+1.2*(s.ti-.5)));H=.10*s.fi
        f=sm(.0,-.05,d)*((Z>-6.6)&(Z<4.1+dz));C=mix(C,[.95,.62,.10],f);C=mix(C,[1.,.86,.36],f*sm(.45,.75,fbm(X*.8+20+.5*t,Z*.8+20-.3*t,3))*.8);H=H*(1-f)-.55*f
        tk=.60*sm(-7.6,-5.6,Z)*sm(5.2+dz,3.4+dz,Z);a=sm(tk+.02,tk-.05,d)*sm(-.06,.0,d)*(tk>.05);C=mix(C,mix(np.broadcast_to(V3(.90,.84,.74),X.shape+(3,)),[.70,.58,.46],np.clip(s.fi*2-.6,0,1)),a);H=H+.38*a;b=sm(-.24,-.18,d)*sm(.03,-.02,d)*((Z>-6.4)&(Z<3.9+dz));C=mix(C,[.95,.30,.28],b);H=H+.30*b
        for bo,ca,sh_ in((mc,c1,0.),(ph,c2,dz)):
            i=inb(bo);net=s.net if sh_==0 else np.stack([np.interp(s.Z[0]-dz,s.Z[0],row) for row in s.net]) if dz>1e-3 else s.net;cor=sm(-.55,-.35,bo);mar=sm(6.,9.,np.abs(zz))*sm(-.7,-1.0,bo);B=mix(np.broadcast_to(V3(.66,.22,.10),X.shape+(3,)),[.95,.76,.50],1-sm(.12,.42,net));B=mix(B,[.88,.52,.14],mar*.85);B=mix(B,[.97,.90,.72],cor);C=mix(C,B,i);H=H*(1-i)+i*(.30+.12*(1-sm(.12,.42,net))*(1-cor)+.10*cor);j=inb(ca,.05);C=mix(C,mix(np.broadcast_to(V3(.42,.72,.86),X.shape+(3,)),[.72,.90,.97],s.no),j);H=H*(1-j)+.44*j
        gap=.12+dz;zc=.40+gap*.5+dz*0
        s.o_=mesh('joint',np.stack([X,-H,Z],-1).reshape(-1,3),s.F,s.m,C.reshape(-1,3))
        u=s.q[:,0]*3.7;zt=lambda u,k:-3.6+np.sqrt(4.0**2-u**2)+k*gap*.92;wb=.10*np.sin(2*t+s.o);P=np.stack([u+.25*np.sin(1.3*t+s.o),0*u+.15,zt(np.clip(u,-3.8,3.8),.08+.84*(s.q[:,1]*.5+.5))+wb*gap],1);e=np.arange(s.n)%2==0;sd=np.sign(s.q[:,0]);P[e]=np.stack([sd*(4.35+.28*s.q[:,1]-.2*dz)+.06*np.sin(1.7*t+s.o),0*u+.15,-2.6+2.6*s.q[:,1]*1.2+.15*np.cos(1.5*t+s.o)],1)[e];s.sp.set(P,s.sz*(1-.0*gas))
        g=max(gas,0.);wv=1+.05*math.sin(17*t)*wob;s.bu.location=(0,-.10,.40+gap*.5-.18*g);s.bu.scale=(2.55*g*wv+1e-3,.55*g+1e-3,max(gap*.60*g/wv,1e-3));s.bi.location=s.bu.location;s.bi.scale=tuple(np.array(s.bu.scale)*.96);show(g>.01,s.bu,s.bi);m=np.clip(g*1.4-.2,0,1);s.mb.set(np.stack([s.mq[:,0],0*s.mr-.15,zt(s.mq[:,0],.5+s.mq[:,1])],1),s.mr*m*(.8+.3*np.sin(6*t+s.mr*40))+1e-4)
def jointlight(): world(top=(.70,.28,.20),low=(.26,.05,.05),k=.75);light((-9,-17,13),(0,0,0),2700,6,(1,.97,.93));light((11,-14,-7),(0,0,0),900,8,(1,.85,.75))
# ---------- shots ----------
TA=[.42,.92,1.38,1.80,2.20]
def A_():                                               # this doctor cracked one hand, every day, for 50 years
    L=room();p=Doc();cc=(7.6,8.3,20.6);h=clock(cc,2.3);bx('win',(-13.2,-5.4),(8.5,8.9),(13.,24.),mat('winf',(.88,.84,.74),.4,coat=.3),.1);bx('wing',(-12.6,-6.),(8.3,8.7),(13.6,23.4),mat('wing',(.4,.7,1.),.5,emit=(.4,.7,1.),es=1.),0);bx('wm',(-9.45,-9.15),(8.1,8.6),(13.6,23.4),mat('winf'),.03);sun=ball('sun',(0,0,0),.75,mat('sunm',(1,.8,.3),.5,emit=(1.,.80,.25),es=3.),3);e0=[l.data.energy for l in L]
    def fr(t):
        k=S(.35,2.5,t);p.age(k);_,c=crackpose(p,t,TA,gaze=(0,-1,-.03),smile=.45,head=2);w=TAU*(t*1.65);d=.5+.5*math.cos(w*.85-.6);tint(MC['wing'],None,tuple(lerp((.02,.05,.20),(.32,.68,1.),d)),lerp(.5,1.3,d));setclock(h,cc,w*1.2)
        for l,e in zip(L,e0):l.data.energy=e*lerp(.72,1.05,d)
        L[0].data.color=tuple(lerp((.72,.82,1.),(1.,.94,.86),d));sun.location=(-9.3-3.*math.sin(w*.85-.6),8.1,16.+5.5*d);pop3('pl',c+V3(-.1,-1.4,.5),t,TA,1.15);u=S(0,2.72,t);j=sum(shake(t,[(x,.5)],.22) for x in TA);look(lerp((-1.6,-15.5,13.6),(1.6,-20.,14.6),u)+V3(j,0,j),lerp((0,-1.5,13.7),(0,0,14.0),u),50,t,.004,roll=lerp(-.09,.05,u))
    return fr
def B_():                                               # and never the other
    room();p=Doc().age(1.)
    def fr(t):
        k=snap(2.66,3.15,t);w=.12*math.sin(9*t);H={'R':dict(at=(-2.7+w,-3.6,lerp(10.,14.6,k)),x=(-.05+.12*math.sin(9*t),-.10,1),z=(.10,1,.1),pole=(-.8,.4,-1),curl=(.03,.02,.03,.05),spread=.55,thumb=(.05,.05))};p.act({'neck01':((0,1,0),-4),**JAW(3)},(0,0,0),0.,H,gaze=(-.18,-1,-.02),extra=p.smile(.6));u=S(2.72,3.8,t);look(lerp((2.0,-19.5,14.6),(-1.6,-15.2,14.8),u),lerp((-.2,0,13.9),(-1.1,-1,14.5),u),50,t,.004,roll=lerp(.07,-.05,u))
    return fr
def C_():                                               # because his mom said he'd get arthritis
    room((.62,.30,.05),(.98,.82,.52),(.42,.22,.08));m=Person('mom','female',hair='bob',haircol=(.22,.09,.03),shirt=(.10,.42,.36),pants=(.2,.12,.1),sleeve='long');[bx('st%d'%i,(-18+3.6*i,-16.4+3.6*i),(8.8,8.95),(8.3,44),mat('strp',(.86,.52,.14),.7),0) for i in range(11)]
    sh=bx('shelf',(-10,10),(6.2,8.9),(20.2,20.8),mat('shlf',(.32,.13,.04),.45,coat=.4),.08);[lathe('jar%d'%i,[(0,0),(1.,0),(1.1,.2),(1.1,1.8),(.8,2.1),(.85,2.5),(0,2.5)][::-1],mat('jar%d'%(i%3),((.80,.10,.05),(.04,.40,.44),(.92,.86,.70))[i%3],.25,coat=.7),40).__setattr__('location',(-7.6+3.8*i,7.4,20.8)) for i in range(5)]
    def fr(t):
        w=math.sin(11.5*t);H={'R':dict(at=(-2.5+.55*w,-4.2,14.3-.15*abs(w)),x=(.30*w,-.32,1),z=(.35,.95,.1),pole=(-1,.4,-.9),curl=(.02,.95,1.0,1.0),spread=0,thumb=(.55,.65)),'L':dict(at=(2.9,-.9,9.6),x=(-.75,.3,-.45),z=(.5,-.75,.3),pole=(1.,.5,.1),curl=(.3,.35,.4,.45),thumb=(.2,.2))};m.act({'neck01':((0,1,0),5*math.sin(5.7*t)),'spine03':((1,0,0),7),**JAW(6+6*math.sin(17*t)*math.sin(3*t))},(0,0,0),0.,H,gaze=(0,-1,-.05),extra=m.smile(-1.1));u=S(3.8,6.26,t);look(lerp((2.6,-20.5,12.6),(-1.4,-14.4,13.8),u),lerp((-.2,0,13.9),(-.4,-1,14.7),u),50,t,.004,roll=lerp(-.07,.06,u))
    return fr
def D_():                                               # but that crack isn't bone
    dark();g=Glass('R');T=6.42
    def fr(t):
        a=.55*math.sin(.9*(t-7.0));k=math.exp(-3.5*max(t-T,0))*(t>T);g.put((.35,0,-.6+.10*math.sin(2*t)),(.05,0,1),(math.sin(a),math.cos(a),0),6.4,{(i,1):.9*k+.35 for i in(2,3,4,5)},curl=(.05,.03,.05,.08),spread=.30,thumb=(.05,.05));pop3('pl',g.b.j[(3,1)]+V3(0,-1.2,0),t,[T],1.6);cross('xx',(0,-3.4,-.5),1.75*spring(6.90,t,.5,13) if t>6.9 else 1e-3,1.);u=S(6.26,7.82,t);j=shake(t,[(T,.8)],.3);look(lerp((-3.5,-34,-3.),(3.,-27.5,2.4),u)+V3(j,0,j),(0,0,.5),50,t,.004,roll=lerp(.07,-.05,u))
    return fr
def E_():                                               # your joint is full of slippery fluid
    jointlight();J=Joint()
    def fr(t):
        s=.10*math.sin(5*t);J.set(t,.10+.08*math.sin(3.1*t));u=S(7.82,9.84,t);look(lerp((-4.,-29,6.),(2.6,-17.5,1.),u),lerp((0,0,0),(.3,0,.1),u),50,t,.004,roll=lerp(-.08,.06,u))
    return fr
def F_():                                               # pull it fast, and a gas bubble snaps open: that's the pop
    jointlight();J=Joint();T=11.52;R=[lathe('wv%d'%i,[(1+.012*math.cos(a),.012*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('wvm%d'%i,(1.,.95,.80),2.,1.),96) for i in range(4)];sp=Sparks('bs',50,3,(.7,.93,1.),3.,.10)
    def fr(t):
        a=t-T;st=.38*S(10.1,T,t);tr=.03*math.sin(60*t)*S(10.6,T,t)*(a<0);dz=st+tr+(1.02*(1-math.exp(-16*a)*math.cos(22*a)) if a>0 else 0);J.set(t,.02+dz,(1-math.exp(-13*a)*math.cos(19*a)) if a>0 else 0.,math.exp(-1.2*max(a,0)));k=S(10.0,10.35,t);y=.35*abs(math.sin(5*t))
        arrow('up',(0,-2.2,9.4+dz*1.2+y),(0,1),3.8*k+.01,.62*k+.01,(1,.86,.12));arrow('dn',(0,-2.2,-10.4-y),(0,-1),3.4*k+.01,.62*k+.01,(1,.86,.12));sp.set((0,-1,.8),(0,-.6,.1),a,16,3,.45,1.4)
        for i,o in enumerate(R):b=min([t-x for x in(T+.05*i,12.68+.09*i,13.05+.09*i) if t>=x]+[9]);o.matrix_world=TR(0,-1.6,.7)@RX(math.pi/2)@Matrix.Scale(1.8+11*(1-math.exp(-2.6*b)),4);o.visible_shadow=False;show(b<.55,o);setalpha(MC['wvm%d'%i],.9*max(0,1-b/.55))
        u=S(9.84,T,t);v=S(T,12.5,t);w=S(12.5,13.6,t);j=shake(t,[(T,1.)],.55)+shake(t,[(12.68,.4)],.4);look(lerp((-3.5,-33,-3.),(2.8,-25,2.),u)+V3(-3.6*v,7.5*v,-1.*v)+V3(3.*w,-4.5*w,1.5*w)+V3(j,0,j),lerp((0,0,0),(0,0,.4),u)+V3(0,0,.4*v),50,t,.003,roll=lerp(-.06,.05,u)-.08*v+.07*w)
    return fr
def H_():                                               # follow, before he checks his hands
    room();p=Doc().age(1.)
    def fr(t):
        k=snap(13.5,14.3,t);w=lambda f:.10*math.sin(f*t);z=lerp(9.5,14.1,k);r=.35*math.sin(3.2*t);H={sd:dict(at=(q*1.75+w(3+q)*.6,-4.3,z+w(4+q)),x=(q*.10,-.12,1),z=(q*(.25+r),-1,.05),pole=(q,.4,-.9),curl=(.08+.08*math.sin(6*t),.08+.08*math.sin(6*t+1),.10+.08*math.sin(6*t+2),.12+.08*math.sin(6*t+3)),spread=.35,thumb=(.1,.1)) for sd,q in(('R',-1),('L',1))};p.act({'neck01':((1,0,0),7),**JAW(5)},(0,0,0),0.,H,gaze=(.35*math.sin(2.6*t),-1,-.22),extra=p.smile(-.4));u=S(13.6,15.4,t);look(lerp((-2.4,-18.8,16.4),(2.0,-15.6,14.4),u),lerp((0,-1,14.1),(0,-1,14.4),u),50,t,.004,roll=lerp(-.07,.05,u))
    return fr
def pair(t,g,z=0.,yaw=.5,x=3.45,scale=4.3,hot=0.,op=0.):
    for q,h in zip((-1,1),g):
        a=yaw*math.sin(1.15*t+.3)+q*.06;h.put((q*x,0,-1.+z+.12*math.sin(2.1*t+q)),(q*.03,0,1),(math.sin(a)*1.,math.cos(a),0),scale,{(i,j):hot*(.5+.5*math.sin(22*t-i*1.3+j)) for i in(2,3,4,5) for j in(1,2)} if q<0 and hot>.01 else None,curl=(.04+op,.03+op,.04+op,.07+op),spread=.28,thumb=(.05,.05))
def I_():                                               # after 36,000 cracks he had no arthritis, in either hand
    dark();g=[Glass('R','g1',(.20,.62,1.)),Glass('L','g2',(.20,.62,1.))];sc=glow('scan',(.25,1.,.55),2.2,.9);b=bx('sb',(-6.2,6.2),(-2.8,-2.7),(-.06,.06),sc,0);b.visible_shadow=False;ck=[tubes('tk%d'%i,[np.array([(q-1.1,0,.1),(q-.35,0,-.75),(q-.33,0,-.75),(q+1.25,0,1.15)])],[np.full(4,.24)],mat('tkm',(.05,.80,.22),.3,coat=.5,emit=(.05,.9,.25),es=.8),12) for i,q in enumerate((-2.9,2.9))];T=(18.46,18.72)
    def fr(t):
        hot=S(15.4,15.7,t)*(1-S(16.75,17.0,t));pair(t,g,0.,.45 if t<17 else .45,2.9,4.3,hot,.10*hot*math.sin(22*t)**2);s=S(17.0,18.2,t);b.location=(0,0,lerp(7.,-5.6,s));show(.01<s<.99,b)
        for i,(o,x) in enumerate(zip(ck,T)):k=spring(x,t,.5,14) if t>x else 0;c=(-2.9,2.9)[i];o.matrix_world=TR(c,-3.4,-.6)@Matrix.Scale(max(k,1e-3)*1.25,4)@TR(-c,0,0);show(k>.01,o)
        u=S(15.4,18.42,t);v=S(18.42,19.32,t);j=shake(t,[(x,.5) for x in T],.3);look(lerp((3.,-40,5.),(-2.5,-35,0.),u)+V3(3*v,2.5*v,-1.*v)+V3(j,0,j),lerp((0,0,.8),(0,0,.4),u),50,t,.003,roll=lerp(.07,-.05,u)+.05*v)
    return fr
def K_():                                               # sorry, mom
    room();p=Doc().age(1.);m=Person('mom','female',hair='bob',haircol=(.52,.50,.50),shirt=(.10,.42,.36),pants=(.2,.12,.1),sleeve='long')
    def fr(t):
        k=spring(19.36,t,.5,9) if t>19.36 else 0;H={sd:dict(at=(-2.7+q*lerp(3.2,3.6 if q>0 else 4.0,k),-2.6,lerp(9.2,12.6,k)),x=(q*.85,-.45,.25),z=(q*.1,.25,-1),pole=(q*.4,.6,-1),curl=(.12,.12,.16,.2),spread=.35,thumb=(.05,.05)) for sd,q in(('R',-1),('L',1))};p.act({'neck01':((0,1,0),-9*k),'clavicle.L':((0,1,0),-9*k),'clavicle.R':((0,1,0),9*k),**JAW(4)},(-2.7,-1.5,0),.12,H,gaze=(.25,-1,0),extra=p.smile(.7))
        n=math.sin(5*t);H={'R':dict(at=(1.6,-1.2,9.9),x=(.75,.3,-.45),z=(-.5,-.75,.3),pole=(-1.,.5,.1),curl=(.3,.35,.4,.45),thumb=(.2,.2)),'L':dict(at=(6.9,-1.2,9.9),x=(-.75,.3,-.45),z=(.5,-.75,.3),pole=(1.,.5,.1),curl=(.3,.35,.4,.45),thumb=(.2,.2))};m.act({'neck01':[((0,0,1),7*n),((1,0,0),4)]},(4.2,2.6,-.9),-.22,H,gaze=(-.55,-1,-.05),extra=m.smile(-1.2));u=S(19.32,20.25,t);look(lerp((3.4,-31,13.4),(-.8,-26,13.8),u),lerp((.9,0,12.9),(.6,0,13.3),u),50,t,.004,roll=lerp(.05,-.06,u))
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,H=H_,I=I_,K=K_),CUT)
