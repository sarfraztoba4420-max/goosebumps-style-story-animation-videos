"""Reel: the bone your body eats. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from props import *
from people import Person,Human
CUT=[0,1.95,3.95,6.05,8.25,10.95,12.45,15.80,19.45,22.1,24.15,25.95]
OLD,NEW=V3(.36,.60,.86),V3(.86,.64,.35)              # donor bone is pale blue, your own bone is warm
STEEL=lambda:mat('steel',(.80,.82,.86),.24,metal=.9,coat=.3)
# ---------- shapes ----------
def fshape(Q):
    """thigh bone along z, about 9 long, the ball of the hip joint towards -x"""
    x,y,z=Q;P=(x,y+.16*(1-(z/4.6)**2),z);d=seg(P,(0,0,-3.6),(0,0,3.3),.43,.41);d=smin(d,seg(P,(.02,0,3.2),(-.92,0,4.42),.40,.33),.30);d=smin(d,ell(P,(-1.08,-.02,4.58),(.58,.58,.58)),.10);d=smin(d,ell(P,(.28,.05,3.95),(.42,.44,.62)),.22);d=smin(d,ell(P,(-.30,.24,2.95),(.22,.22,.30)),.22);d=smin(d,ell(P,(-.47,.06,-4.3),(.46,.66,.56)),.45);d=smin(d,ell(P,(.47,.06,-4.3),(.46,.64,.54)),.30);return smax(d,-ell(P,(0,-.80,-4.75),(.24,.55,.50)),.12)
canal=lambda Q:seg((Q[0],Q[1]+.16*(1-(Q[2]/4.6)**2),Q[2]),(0,0,-2.9),(0,0,2.7),.20,.20)
jag=lambda x,y,k=0:.17*np.sin(6.3*x+1+k)+.12*np.sin(8.7*y+2+2*k)+.08*np.sin(14*x-6*y+k)
def fcol(v,base=NEW):
    q=fbm(v[:,0]*1.6+v[:,1]*.9+20,v[:,2]*1.6+20,3);C=mix(np.broadcast_to(base,v.shape),base*V3(.74,.68,.60),np.clip(q*1.5-.35,0,1)*.7);cap=np.maximum(sm(.64,.52,np.linalg.norm(v-V3(-1.14,-.02,4.66),axis=1)),sm(-4.35,-4.60,v[:,2]));C=mix(C,base*.45+V3(.45,.46,.47),cap*.8);return mix(C,[.50,.045,.035],sm(.27,.20,np.hypot(v[:,0],v[:,1]+.16))*(np.abs(v[:,2])<3.))
BONE=lambda n='bone':mat(n,rough=.34,coat=.45,bump=.22,bscale=7,bdist=.03,attr=True)
def femur(name,base=NEW,part=0,gap=.95,h=.045,bite=None):
    """part 0 whole, 1 above the break, -1 below it, 2 the piece in between; bite: extra shape that is taken away"""
    def f(Q):
        x,y,z=Q;d=fshape(Q)
        if part or bite is not None:d=smax(d,-canal(Q),.03)
        if part==1:d=smax(d,gap+jag(x,y)-z,.02)
        if part==-1:d=smax(d,z+gap+jag(x,y,2.),.02)
        if part==2:d=np.maximum(smax(d,z-gap-jag(x,y),.02),-gap-jag(x,y,2.)-z)
        return d if bite is None else smax(d,-bite(Q),.02)
    lo,hi={0:((-1.8,-.95,-5.1),(1.05,.85,5.3)),1:((-1.8,-.85,.5),(1.05,.85,5.3)),-1:((-1.05,-.95,-5.1),(1.05,.85,-.4)),2:((-.7,-.8,-1.5),(.7,.6,1.5))}[part];v,fc=iso(f,lo,hi,h);return blob(name,v,fc,BONE(),fcol(v,base))
def spongy(Q,per,t=-.15,w=0.):
    x,y,z=Q;k=TAU/per
    if w: x=x+w*np.sin(z*.9+1);z=z+w*np.sin(x*.8+y*.6);y=y+w*np.cos(z*.7)
    return (t-(np.sin(k*x)*np.cos(k*y)+np.sin(k*y)*np.cos(k*z)+np.sin(k*z)*np.cos(k*x)))/k
def graft(name='gr',r=.50,L=.92,h=.020,per=.36):
    v,f=iso(lambda Q:smax(cylf(Q,(0,-.15,0),r,L,2,.05),spongy(Q,per),.02),(-.62,-.76,-1.02),(.62,.46,1.02),h);q=fbm(v[:,0]*3+20,v[:,2]*3+v[:,1]*2+20,4);return blob(name,v,f,BONE(),mix(np.broadcast_to(OLD,v.shape),OLD*.62,np.clip(q*1.4-.3,0,1)*.6))
def night(): world(top=(.035,.16,.34),low=(.006,.02,.07),k=.75,soft=.75)
class Ghost:
    """see-through person with a halo; the points stand like Human does (feet at z -8.2, facing -y)"""
    def __init__(s,name='gh',col=(.42,.80,1.),a=.85,es=1.1,edge=-1.6):
        h=s.h=Human('male',name);o,mv=h.build(name,[f for f,g in zip(h.F,h.G) if g=='body'],glow(name+'m',col,es,a,edge=edge),None,2);mv(h.pose({'upperarm01.R':((0,1,0),-16),'upperarm01.L':((0,1,0),16),'head':((1,0,0),6)}));o.visible_shadow=False;s.o=o;s.m=MC[name+'m'];s.a=a;q=np.linspace(0,TAU,17);s.hl=lathe(name+'h',[(1.05+.10*math.cos(x),.10*math.sin(x)) for x in q],glow(name+'hm',(1.,.80,.25),1.6,1.),72);s.hl.visible_shadow=False
    def J(s,b): return (np.array(s.h.M[b])@np.r_[s.h.head[b],1])[:3]
    def set(s,loc,t,k=1.): b=.18*math.sin(2.4*t);s.o.location=(loc[0],loc[1],loc[2]+b);put(s.hl,(loc[0],loc[1]-.25,loc[2]+b+10.15+.08*math.sin(3*t)),(.30,.05,0));setalpha(s.m,s.a*k);setalpha(MC[s.hl.data.materials[0].name],k);show(k>.01,s.o,s.hl)
def bits(name,n,seed,col,size=.06,es=0.): m=glow(name+'m',tuple(col),es,1.) if es else mat(name+'m',tuple(col),.4,coat=.3);d=Dust(n,seed,m,size,name);d.s.o.visible_shadow=False;return d
# ---------- shots ----------
def A_():                                               # it came from someone who died
    night();light((-8,-16,14),(0,-4,3),1500,5);light((9,-12,2),(0,-3,2),500,7,(1,.9,.8));light((0,9,10),(0,0,4),1500,6,(.6,.8,1));g=Ghost();fe=femur('fe',OLD*.8+NEW*.2);a,b=g.J('upperleg01.R'),g.J('lowerleg01.R');k=np.linalg.norm(a-b)/8.9;d0=nrm(a-b);n=70;r=np.random.default_rng(3);sp=bits('spk',n,5,(.55,.88,1.),.07,1.6);t0=r.uniform(.2,1.7,n)
    def fr(t):
        g.set((0,.6*S(.4,1.4,t),1.1*S(.9,1.9,t)),t,1-.35*S(.9,1.9,t));bz=.18*math.sin(2.4*t);u=S(.12,.98,t);c=lerp((a+b)/2+V3(0,0,bz),V3(.10,-7.2,3.6),u)+V3(0,0,1.3*math.sin(math.pi*u)*.35);an=lerp(math.atan2(d0[0],d0[2]),-.62,u)+.05*math.sin(2*t);M=Matrix.Translation(tuple(c))@Matrix.Rotation(an,4,'Y')@Matrix.Rotation(lerp(math.pi,math.pi+2.3+.9*max(t-.9,0),u),4,'Z')@Matrix.Scale(k*lerp(1,1.08,u),4);fe.matrix_world=M
        p=np.stack([c+V3(*(Matrix.Rotation(an,3,'Y')@Vector((0,0,z)))) for z in np.linspace(-2.,2.,n)]);sp.set(p,t-t0,.7,(0,-.2,.9),.5);w=S(.15,1.35,t);look(lerp((1.2,-22.5,5.4),(.9,-14.4,4.3),w),lerp((0,0,4.1),(.05,-7.2,3.65),S(.1,.9,t)),50,t,.005,roll=lerp(-.08,.07,S(0,1.9,t)))
    return fr
def B_():                                               # and your body is about to eat it
    world(top=(.10,.50,.80),low=(.03,.30,.55));light((-9,-10,18),(0,0,0),2600,5);light((9,-4,12),(0,0,0),900,6,(1,.92,.84));light((0,12,14),(0,0,0),1100,6,(.85,.92,1));n=420;g=np.linspace(-16,16,n);X,Y=np.meshgrid(g,g,indexing='ij');ck=lambda q:sm(-.08,.08,np.sin(q*math.pi/1.6));a=(ck(X)+ck(Y))/2;C=mix(np.broadcast_to(V3(.88,.87,.84),X.shape+(3,)),[.62,.035,.045],a);mesh('cloth',np.stack([X,Y,-.06+.04*fbm(X*.4+9,Y*.4+9,2)],-1),gridfaces(n,n),mat('clothm',rough=.85,bump=.35,bscale=26,bdist=.02,attr=True),C)
    lathe('plate',[(0,.10),(2.35,.10),(2.7,.16),(3.65,.46),(3.78,.52),(3.74,.60),(3.6,.58),(2.72,.30),(2.40,.24),(0,.24)][::-1],mat('china',(.030,.045,.075),.12,coat=1.),128);lathe('rim',[(3.30,.505),(3.42,.545),(3.42,.555),(3.30,.515)],mat('gold',(.90,.62,.16),.2,metal=.7),128)
    u=np.linspace(0,1,24);P=[np.stack([0*u,lerp(-3.6,1.3,u),.12+.16*np.sin(math.pi*u)*0+.10*u],1)]+[np.stack([x*np.clip(u*3,0,1)**.7,lerp(1.2,3.5,u),.22+.16*np.sin(math.pi*u)],1) for x in(-.42,-.14,.14,.42)];fk=tubes('fork',P,[lerp(.24,.13,np.sin(math.pi*np.clip(u*1.0,0,1))**.6)]+[np.interp(u,[0,.85,1],[.085,.07,.03])]*4,STEEL(),14);kn=extrude('knife',[[(-.30,-.1),(.26,-.1),(.30,2.6),(.18,3.4),(-.05,3.75),(-.24,3.3),(-.30,2.4)]],.07,STEEL(),.02);kh=tubes('kh',[np.stack([-.02+0*u,lerp(-3.6,0,u),.06+0*u],1)],[np.interp(u,[0,.06,.5,1],[.10,.24,.20,.16])],STEEL(),16);kg=group('kg',[kn,kh])
    def bite(z0,x0,s_=1.): return lambda Q:np.minimum.reduce([ell(Q,(x0+.62*math.cos(q),-.1,z0+.72*math.sin(q)),(.33,.9,.30)) for q in np.linspace(math.pi*.62,math.pi*1.38,5)]+[ell(Q,(x0+.25,-.1,z0),(.62,.9,.62))])
    b1,b2=bite(.55,.62),bite(-.35,.50);both=lambda Q:np.minimum(np.minimum(b1(Q),b2(Q)),ell(Q,(.0,0,-.3),(.75,.9,.55)));base=OLD*1.05;F=[femur('f0',base,bite=lambda Q:Q[0]*0+9.),femur('f1',base,bite=b1),femur('f2',base,bite=both)];cr=[bits('cr%d'%i,46,8+i,tuple(base),.13) for i in(0,1)];T=(3.24,3.58);an=.50
    def fr(t):
        k=sum(t>=x for x in T);q=[max(t-x,0) for x in T];j=sum(.10*math.exp(-11*x)*math.sin(70*x) for x in q if x>0);h=.86+.55*abs(math.sin(9*(t-T[0])))*math.exp(-6*(t-T[0]))*(t>T[0]);M=Matrix.Translation((0,0,h))@Matrix.Rotation(-an+j*.6,4,'Z')@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Rotation(.35+math.pi,4,'Z')@Matrix.Scale(.80,4)
        for i,o in enumerate(F):o.matrix_world=M;show(i==k,o)
        for i,d in enumerate(cr): p=np.array(M@Vector((-.2,-.1,(.5,-.3)[i])));d.set(np.repeat(p[None],46,0),np.full(46,q[i]) if q[i]>0 else np.zeros(46),.75,(0,-.6,4.2),1.9,9.)
        a=S(1.95,2.45,t);put(fk,(lerp(-9,-4.62,a),0,.02),(0,0,.04),1.1);kg.matrix_world=Matrix.Translation((lerp(9,4.55,S(2.05,2.6,t)),0,.02))@Matrix.Rotation(-.04,4,'Z')@Matrix.Scale(1.05,4);u=S(1.9,4.0,t);look(lerp((-1.6,-13.5,20),(1.7,-11.8,14.6),u)+V3(j,0,j),(0,-.1,.3),50,t,.004,roll=lerp(-.10,.06,u))
    return fr
class Leg:
    """see-through thigh with the broken bone"""
    def __init__(s,parts=(1,-1)):
        night();light((-7,-12,9),(0,0,0),1500,5);light((8,-9,-3),(0,0,0),600,6,(1,.9,.8));light((0,8,8),(0,0,0),1300,5,(.6,.8,1));z=np.linspace(-9,9,90);r=np.interp(z,[-9,-6.4,-4.6,-3.2,0,3.5,9],[1.35,1.75,1.62,1.75,2.25,2.75,3.0]);r=np.convolve(np.pad(r,6,'edge'),np.ones(13)/13,'valid');s.sk=lathe('thigh',np.c_[r,z],glow('thm',(.22,.62,1.),1.0,.78,edge=-1.9),96);s.sk.scale=(1,.86,1);s.sk.visible_shadow=False;s.up,s.lo=[femur('fem_u' if p>0 else 'fem_l',NEW,p) for p in parts];s.gl=[ball('rg%d'%i,(0,-.16,q),(.62,.62,.42),glow('rgm%d'%i,(1.,.10,.04),1.3,.0,edge=1.5),4) for i,q in enumerate((.98,-.98))]
        for o in s.gl:o.visible_shadow=False
    def red(s,k):
        for i,o in enumerate(s.gl):setalpha(MC['rgm%d'%i],k);show(k>.01,o)
def C_():                                               # a gap too big to heal
    L=Leg();mid=femur('m',NEW,2);n=30;r=np.random.default_rng(6);v,f=ico(1);v=v*(1+.45*r.uniform(-1,1,len(v)))[:,None];fr_=Swarm('frag',n,BONE(),v,f,col=True);c0=np.stack([r.uniform(-.28,.28,n),r.uniform(-.45,.12,n),r.uniform(-.85,.85,n)],1);vl=c0*V3(5,5,1.4)+r.normal(0,1.,(n,3))*V3(1,.7,1);sz=r.uniform(.10,.24,n)[:,None]*r.uniform(.6,1.4,(n,3));M=rotto(r.normal(size=(n,3)));T=4.44;fc=np.tile(NEW,(n,1))
    def fr(t):
        a=max(t-T,0);show(a<=0,mid);e=1-math.exp(-3.2*a);w=[np.array(Matrix.Rotation(3.*e*(1+i%3),3,'X')) for i in range(3)];fr_.set(c0+vl*e*.62,sz*(a>0)*(1-S(.45,1.05,a)),np.stack([w[i%3]@M[i] for i in range(n)]),fc);show(a>0,fr_.s.o if hasattr(fr_,'s') else fr_.o);sh=.09*math.exp(-8*a)*math.sin(75*a)*(a>0);s_=.05*math.exp(-6*a)*(a>0);L.up.location=(sh,0,s_);L.lo.location=(-sh*.7,0,-s_)
        L.red((a>0)*(.55+.25*math.sin(9*t))*S(0,.15,a));z=spring(4.95,t,.4,14);k=z*(.86+.05*math.sin(8*t))
        for i,sg in enumerate((1,-1)): o=arrow('ga%d'%i,(0,-1.25,sg*max(k,.01)),(0,sg),.80*max(k,.01),.10*max(z,.01));show(t>4.95,o)
        u=S(3.85,6.1,t);look(lerp((-4.5,-19,3.0),(2.2,-10.8,.7),u)+V3(sh,0,sh),lerp((0,0,.6),(0,-.1,0),u),50,t,.005,roll=lerp(.09,-.07,u))
    return fr
def forceps(g):
    """two steel arms; tips at the origin, handle along -x, tips open along z"""
    u=np.linspace(0,1,40);P=[]
    for sg in(1,-1): P.append(np.stack([lerp(-10,.25,u),0*u,sg*np.interp(u,[0,.35,.75,.93,1],[.05,1.05,1.15,g+.10,g])],1))
    for p in P:
        for _ in range(8):p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
    return P,np.interp(u,[0,.1,.6,1],[.16,.24,.19,.09])
def D_():                                               # filled with donor bone
    L=Leg();gr=graft();rg=lathe('rg',[(1.0+.05*math.cos(q),.05*math.sin(q)) for q in np.linspace(0,TAU,13)],glow('rgm',(.55,.85,1.),1.6,1.),96);rg.visible_shadow=False;m=STEEL();T=7.24
    def fr(t):
        a=S(6.0,6.85,t);b=S(6.80,T,t);c=lerp(lerp(V3(3.6,-7.2,4.4),V3(.25,-2.6,.55),a),V3(0,0,0),b);an=lerp(.9,0,S(6.1,7.15,t));M=Matrix.Translation(tuple(c))@Matrix.Rotation(an,4,'Y')@Matrix.Rotation(1.3*an,4,'Z');gr.matrix_world=M;out=S(7.42,8.1,t);g=.52+.30*S(7.34,7.5,t);P,R=forceps(g);d=nrm(V3(-.42,.86,-.30));ax=rotto(d,(1,0,.25))[0];w=c+V3(0,-.15,0)-d*(.0+9*out**1.5);Q=[w+p@ax.T for p in P];tubes('fcp',Q,[R,R],m,14)
        L.red(.6*(1-S(7.1,7.4,t))+.05);k=max(t-T,0);z=1+3.2*(1-math.exp(-6*k));put(rg,(0,-.16,0),(0,0,0),(z*.7,z*.7,z*.7));setalpha(MC['rgm'],.9*max(0,1-k/.45));show(0<k<.45,rg);j=.05*math.exp(-9*k)*math.sin(60*k);u=S(5.9,8.3,t);look(lerp((3.5,-13.5,2.6),(-2.4,-10.2,1.2),u)+V3(j,0,j),lerp((.4,-1.,.8),(0,0,.05),S(6.0,7.3,t)),50,t,.005,roll=lerp(-.08,.06,u))
    return fr
def E_():                                               # it is not alive, it is just a bridge
    world(top=(.42,.09,.085),low=(.10,.012,.02),k=.95);light((-12,-18,20),(0,0,0),5200,7);light((12,-14,2),(0,0,0),1600,8,(1,.88,.78));light((4,14,14),(0,0,0),2600,7,(.8,.88,1));v0=lambda s:iso(lambda Q:boxf(Q,(s*10.3,.2,-6.2),(6.,3.6,8.2),.5)+.42*(n3(np.stack([q.ravel() for q in Q],1)+7,.55,4).reshape(Q[0].shape)-.47)+np.maximum(0,.10*np.sin(3.1*Q[2]+2*Q[0]))*0,(min(s*4,s*16.6),-4.,-14.8),(max(s*4,s*16.6),4.4,2.6),.17)
    for i,s in enumerate((-1,1)):
        v,f=v0(s);d=np.clip((np.abs(v[:,0])-4.3)/3.,0,1);q=fbm(v[:,0]*.9+v[:,1]*.5+30,v[:,2]*.9+30,5);por=sm(.17,.08,worley(v[:,0]*1.1+v[:,1]*1.1+40,v[:,2]*1.1+40,3)[0] if isinstance(worley(np.zeros(2),np.zeros(2),3),tuple) else worley(v[:,0]*1.1+v[:,1]*1.1+40,v[:,2]*1.1+40,3));C=mix(np.broadcast_to(NEW,v.shape),NEW*V3(.72,.62,.52),np.clip(q*1.6-.4,0,1)*.8);C=mix(C,[.62,.07,.05],por*.85);blob('cl%d'%i,v,f,BONE(),C)
    def slab(Q): x,y,z=Q;lo=-1.7+2.3*np.clip(1-(x/4.6)**2,0,1)**.8;return smax(np.maximum(np.maximum(np.abs(x)-4.75,np.abs(y-.1)-2.35),np.maximum(z-2.0,lo-z)),spongy(Q,1.42,-.22,.10),.05)
    v,f=iso(slab,(-4.9,-2.5,-1.9),(4.9,2.6,2.15),.082);q=fbm(v[:,0]*1.3+20,v[:,2]*1.3+v[:,1]*.8+20,4);blob('slab',v,f,BONE(),mix(np.broadcast_to(OLD,v.shape),OLD*.58,np.clip(q*1.5-.35,0,1)*.65))
    n=6;ce=Cells('cel',n,CELLM(),4,3,(.16,.70,.68),(.42,.14,.62),.5);off=np.array([0,1.75,3.3,5.1,6.6,8.4]);yy=np.array([-.7,.9,-.3,1.1,-.9,.4]);X=np.linspace(-9.5,9.5,520);bl=lambda x0:1.55*np.exp(-((X-x0)/.12)**2)-.55*np.exp(-((X-x0-.24)/.11)**2)-.22*np.exp(-((X-x0+.24)/.10)**2)+.30*np.exp(-((X-x0-.85)/.24)**2);ez=bl(-8.1)+bl(-5.9);eg=glow('ecg',(.16,1.,.36),1.35,1.);hd=ball('hd',(0,0,0),.20,glow('ehd',(.75,1.,.8),2.2,1.),3)
    def fr(t):
        h=lerp(-8.9,9.2,min(max((t-8.28)/1.42,0),1));x=np.minimum(X,h);z=np.interp(x,X,ez)+3.75;P=np.stack([x,0*x-3.3,z],1);fo=1-S(9.60,9.85,t);o=tubes('ecgl',[P],[np.full(520,.085)],eg,10);o.visible_shadow=False;setalpha(eg,fo);setalpha(MC['ehd'],fo);hd.location=tuple(P[-1]);show(fo>.01,o,hd);k=t-9.45;x=-6.2-off+4.6*np.clip(k,0,None);b=np.abs(np.sin(5.2*t+off*1.7));top=np.where(np.abs(x)<4.6,2.0,2.15);R=np.stack([.74*(1+.10*(1-b)),.74*(1+.10*(1-b)),.74*(1-.14*(1-b)**3)],1);ce.set(np.stack([x,yy,top+.62+.62*b],1),R,None,t,.22,1.7,.8)
        u=S(9.30,10.5,t);v_=S(8.2,9.4,t);look(lerp(lerp((-7.8,-21,5.4),(.2,-20,4.6),v_),(-14.0,-7.6,9.2),u),lerp(lerp((-5.4,0,2.4),(.6,0,1.7),v_),(1.6,.2,.4),u),50,t,.005,roll=lerp(-.05,.07,u))
    return fr
def grown(P,g):
    """path that only exists up to the share g of its length"""
    u=np.linspace(0,1,len(P));q=np.minimum(u,g);return np.stack([np.interp(q,u,P[:,i]) for i in range(3)],1)
def smooth(P,n=90,it=6):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,d[-1],n);Q=np.stack([np.interp(u,d,P[:,i]) for i in range(3)],1)
    for _ in range(it*3):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    return Q
def F_():                                               # blood vessels grow in
    world(top=(.30,.10,.14),low=(.06,.015,.04),k=.95);light((-7,-13,10),(0,0,0),2100,5);light((8,-9,-4),(0,0,0),800,6,(1,.88,.78));light((0,9,9),(0,0,0),1500,6,(.7,.85,1));v,f=iso(lambda Q:np.maximum(spongy(Q,3.7,.52,.35),-1.3-Q[1]),(-6,-1.5,-9.5),(6,6,9.5),.135);q=fbm(v[:,0]*.9+20,v[:,2]*.9+v[:,1]*.6+20,4);dp=np.clip((v[:,1]+1)/7,0,1);C=mix(np.broadcast_to(OLD,v.shape),OLD*.55,np.clip(q*1.5-.35,0,1)*.6);blob('lat',v,f,BONE(),mix(C,[.05,.03,.10],dp*.75));r=np.random.default_rng(12);P=[];R=[];T0=[]
    for i,(x0,z0,x1,z1) in enumerate(((-4.6,-9,1.2,8.6),(-1.0,-9,3.6,7.6),(-6.2,-4,-2.2,8.8),(2.6,-9,-3.2,5.2),(4.8,-9,4.4,3.6),(-6.2,1.5,2.6,8.4),(6.2,-3,.2,4.4))):
        k=7;u=np.linspace(0,1,k);p=smooth(np.stack([lerp(x0,x1,u)+r.normal(0,.95,k)*np.sin(math.pi*u),-1.6+.95*np.sin(u*9+i*1.7),lerp(z0,z1,u)+r.normal(0,.35,k)],1),120,14);P.append(p);R.append(np.linspace(.40,.20,120));T0.append(.02+.05*i)
        for j in range(2): s=int(r.uniform(35,80));d=V3(r.choice([-1,1])*r.uniform(1.2,2.3),r.uniform(-.4,.5),r.uniform(1.0,2.4));P.append(smooth(np.stack([p[s],p[s]+d*V3(.35,1,.6),p[s]+d]),120,1));R.append(np.linspace(.20,.09,120));T0.append(T0[-1-j]+.75*s/120)
    m=mat('ves',(.74,.018,.022),.20,coat=.9,bump=.12,bscale=4,bdist=.04)
    def fr(t):
        k=(t-10.90)/1.45;Q=[];W=[]
        for p,r_,a in zip(P,R,T0): g=min(max((k-a)/.62,1e-3),1);g=1-(1-g)**1.6;q=grown(p,g);u=np.linspace(0,1,120);w=np.where(u<g,r_*np.sqrt(np.clip(1-(1-np.clip((g-u)/.045,0,1))**2,.0004,1)),.003)*(1+.10*np.sin(9*t-14*u));Q.append(q);W.append(w)
        tubes('vess',Q,W,m,14);u=S(10.8,12.6,t);look(lerp((-3.2,-16.5,-4.5),(1.6,-14.2,2.6),u),lerp((-.8,0,-2.4),(.3,0,1.8),u),50,t,.005,roll=lerp(.12,-.06,u))
    return fr
class Dig:
    """cut through a tunnel in the bone: eaters at the bottom, builders behind them. s = height above the front"""
    R0,R1=2.0,.62
    def __init__(s):
        world(top=(.30,.10,.14),low=(.08,.02,.05),k=.95);s.L=[light((-7,-13,9),(0,0,0),1550,5),light((8,-9,-4),(0,0,0),700,6,(1,.88,.78)),light((0,-4,12),(0,0,0),500,5,(.8,.9,1))];s.nx,s.nz=340,960;X,Z=np.meshgrid(np.linspace(-5.8,5.8,s.nx),np.linspace(-17,17,s.nz),indexing='ij');s.X,s.Z=X,Z;ln=.5+.5*np.sin(X*15+3.2*fbm(X*.5+9,Z*.22+9,3)*TAU*.6);q=fbm(X*.8+20,Z*.5+20,4);w=worley(X*1.9+30,Z*.95+30,5);w=w[0] if isinstance(w,tuple) else w;la=sm(.15,.07,w)
        s.old=mix(mix(np.broadcast_to(OLD,X.shape+(3,)),OLD*.62,np.clip(q*1.5-.4,0,1)*.7),OLD*.62,ln*.5);s.old=mix(s.old,[.05,.12,.24],la*.85);s.lac=la;s.fbn=q;s.F=gridfaces(s.nx,s.nz);s.m=mat('cutbone',rough=.36,coat=.35,bump=.18,bscale=8,bdist=.03,attr=True);s.wob=.13*np.sin(Z*2.3+np.sign(X)*1.3)+.08*np.sin(Z*4.7+np.sign(X)*2.);s.hw=.16*(worley(X*1.0+50,Z*1.0+50,8)[0] if isinstance(worley(np.zeros(2),np.zeros(2),3),tuple) else worley(X*1.0+50,Z*1.0+50,8))
        s.zj=-14+.66*np.arange(46);s.col=np.array([(sx,0) for sx in(-1,1)]+[(sx,1) for sx in(-.62,0,.62)],float);nb=len(s.zj)*5;s.ob=Cells('ob',nb,CELLM('obm'),3,4,(.12,.70,.68),(.40,.12,.62),.48);s.eat=CELLM('oc');s.cap=mat('capil',(.74,.018,.022),.2,coat=.9);n=150;r=np.random.default_rng(9);s.t0=r.uniform(12.2,19.4,n);s.cx=r.uniform(-1.3,1.3,n);s.du=bits('chip',n,3,tuple(OLD*1.05),.13)
    tip=staticmethod(lambda t:4.3-1.32*(t-12.4))
    def R(s,z,t):
        q=z-s.tip(t);fr=np.sqrt(np.clip(1-(1-np.clip(q/s.R0,0,1))**2,0,1));k=np.clip((q-4.4)/6.0+.62*S(17.1,19.3,t)*(q>3.6)*np.clip((q-3.6)/1.2,0,1),0,1);k=k*k*(3-2*k);return s.R0*fr-(s.R0-s.R1)*k*(q>0),q,k
    def set(s,t):
        R,q,k=s.R(s.Z,t);W=s.wob*np.clip(q,0,1)*(q>0);Ro=np.where(q>0,s.R0*np.sqrt(np.clip(1-(1-np.clip(q/s.R0,0,1))**2,0,1)),0)+W;Ri=np.maximum(R+W*(1-k),0);ax=np.abs(s.X);ins=sm(Ri+.02,Ri-.05,ax)*(Ri>.03);Y=np.sqrt(np.clip(Ri**2-ax**2,0,None))+.10*ins+(s.hw*(1-k)*ins*np.clip(Ri-ax,0,1));nw=np.maximum(sm(.02,.10,k)*(ax<Ro+.02)*(q>0),0);ln=.5+.5*np.sin((ax-Ro)*17);N=mix(mix(np.broadcast_to(NEW,s.X.shape+(3,)),NEW*V3(.74,.64,.52),np.clip(s.fbn*1.5-.4,0,1)*.6),NEW*V3(.80,.72,.62),ln*.5);N=mix(N,[.10,.55,.55],s.lac*.9*(1-ins));C=mix(s.old,N,nw);C=mix(C,C*.62,ins*np.clip(Y/1.8,0,1));C=mix(C,[.95,.86,.60],np.exp(-((ax-Ri)/.07)**2)*nw*.6*(1-ins));mesh('cut',np.stack([s.X,Y,s.Z],-1),s.F,s.m,C)
        z=np.repeat(s.zj,5);c=np.tile(s.col,(len(s.zj),1));Rz,qz,kz=s.R(z,t);sz=sm(3.3,4.5,qz)*np.where(kz>.97,.55,1.);rr=np.maximum(Rz-.24,.12);x=np.where(c[:,1]<.5,c[:,0]*rr,c[:,0]*rr*.95);y=np.where(c[:,1]<.5,.10,np.sqrt(np.clip(rr**2-x**2,0,None))-.05);jt=.08*np.sin(3*t+z*5+c[:,0]*3);rad=np.stack([.30+0*z,.30+0*z,.36+0*z],1)*(sz*np.clip(Rz/1.1,.62,1))[:,None];s.ob.set(np.stack([x,y,z+jt+.3*(np.tile(np.arange(5),len(s.zj))%2)],1),rad+1e-4,None,t,.30,1.6,.7)
        tp=s.tip(t);u=np.linspace(0,1,80);zc=lerp(17,tp+3.3+.2*math.sin(3*t),u);tubes('capl',[np.stack([.12*np.sin(zc*.9+t),.45+.10*np.cos(zc*.7),zc],1)],[.27*np.sqrt(np.clip((1-u)/.012,.03,1))*(1+.09*np.sin(9*t-zc*2))],s.cap,18)
        c0=V3(.10*math.sin(2.3*t),-.12,tp+1.34+.07*math.sin(4.2*t));cs=((c0,(1.72,1.25,1.02),1.),(V3(-1.12,-.05,tp+2.72+.08*math.sin(3.1*t)),(.80,.80,.78),0.),(V3(1.10,-.02,tp+3.05+.08*math.sin(2.7*t+1)),(.78,.80,.86),0.))
        def f(Q):
            x,y,z_=Q;d=None
            for c,r_,big in cs:
                e=ell(Q,c,r_)+.07*np.sin(2.7*x+1.3*t+c[2]*0)*np.sin(2.3*(z_-tp)+t);lo=np.clip((c[2]-.25*r_[2]-z_)/(.6*r_[2]),0,1)*big;e=e-lo*(.15*np.abs(np.sin(5.2*x+1.7*math.sin(2.2*t)))*np.abs(np.cos(4.1*y+.6))+.03);d=e if d is None else smin(d,e,.10)
            return np.maximum(d,np.sqrt(x*x+y*y+(np.minimum(z_-tp-s.R0,0))**2)-s.R0+.02)
        v,fc=iso(f,(-2.1,-1.6,tp-.05),(2.1,2.05,tp+4.2),.075);nu=np.zeros(len(v));NC=[(c0[0]+a,c0[2]+b) for a,b in((-1.05,.12),(-.55,.42),(-.42,-.18),(.05,.20),(.45,-.15),(.62,.42),(1.08,.10))]+[(cs[1][0][0]+a,cs[1][0][2]+b) for a,b in((-.22,.10),(.22,-.10))]+[(cs[2][0][0]+a,cs[2][0][2]+b) for a,b in((-.18,-.14),(.20,.16))]
        for a,b in NC:nu=np.maximum(nu,sm(.235,.185,np.hypot(v[:,0]-a,v[:,2]-b)))
        nu*=v[:,1]<.05;B=mix(np.broadcast_to(V3(.86,.20,.24),v.shape),[.98,.46,.34],np.clip(n3(v-V3(0,0,tp)+5,1.7,4)*1.5-.3,0,1));B=mix(B,[1.,.72,.50],sm(tp+.95,tp+.25,v[:,2])*.55);blob('ocl',v,fc,s.eat,mix(B,[.30,.06,.46],nu));a=t-s.t0;s.du.set(np.stack([s.cx,-.35-.3*np.abs(np.sin(s.cx*9)),np.where(a>0,s.tip(s.t0),-30)+.35],1),a,.8,(0,-.5,2.1),.55,0.)
        s.L[0].location=(-7,-13,tp+11);s.L[1].location=(8,-9,tp);s.L[2].location=(0,-4,tp+13)
def G_():                                               # bone-eating cells dig a tunnel
    s=Dig()
    def fr(t):
        s.set(t);tp=s.tip(t);u=S(12.3,15.9,t);look(lerp((4.6,-15.5,tp-2.4),(-2.6,-13.4,tp+3.4),u),lerp((0,0,tp+1.3),(0,.2,tp+1.5),u),50,t,.005,roll=lerp(-.13,.07,u))
    return fr
def H_():                                               # builder cells fill it with new bone
    s=Dig()
    def fr(t):
        s.set(t);tp=s.tip(t);u=S(15.7,17.3,t);w=S(17.0,19.5,t);look(lerp(lerp((-2.4,-14.5,tp+3.),(1.2,-15.6,tp+6.8),u),(-1.6,-13.0,tp+8.8),w),lerp((0,.2,tp+2.6),lerp((0,.1,tp+6.4),(0,.1,tp+8.4),w),u),50,t,.005,roll=lerp(.08,-.07,u))
    return fr
def I_():                                               # month after month
    world(top=(.30,.10,.14),low=(.08,.02,.05),k=.95);light((-8,-15,12),(0,0,0),2200,6);light((9,-10,-5),(0,0,0),1000,7,(1,.88,.78));light((0,-5,15),(0,0,0),700,6,(.8,.9,1));nx,nz=520,900;X,Z=np.meshgrid(np.linspace(-6.4,6.4,nx),np.linspace(-11,11,nz),indexing='ij');r=np.random.default_rng(21);P=[]
    for _ in range(9000):
        p=r.uniform((-6.6,-11),(6.6,11));q=r.uniform(.72,1.22)
        if all(np.hypot(*(p-a[:2]))>.74*(q+a[2]) for a in P):P.append((*p,q))
    P=np.array(P);n=len(P);ed=np.abs(P[:,1])/11+.35*r.uniform(-1,1,n);od=np.argsort(-ed);T=np.empty(n);T[od]=np.linspace(18.95,21.45,n);keep=r.permutation(n)[:int(.12*n)];T[keep]=99;D=np.stack([np.hypot(X-a,Z-b)*(1+.045*np.sin(3*np.arctan2(Z-b,X-a)+i)+.025*np.sin(5*np.arctan2(Z-b,X-a)+2*i)) for i,(a,b,c) in enumerate(P)]).astype(np.float32);near=np.argsort(D-P[:,2][:,None,None],axis=0)[:2];O=mix(np.broadcast_to(OLD,X.shape+(3,)),OLD*.60,np.clip(fbm(X*.9+20,Z*.9+20,4)*1.5-.4,0,1)*.7);w=worley(X*2.1+30,Z*2.1+30,5);w=w[0] if isinstance(w,tuple) else w;la=sm(.15,.07,w);r2=worley(X*.55+60,Z*.55+60,9);r2=r2[0] if isinstance(r2,tuple) else r2;O=mix(O,OLD*.74,(.5+.5*np.sin(r2*34))*.5);O=mix(O,[.05,.12,.24],la*.8);m=mat('cutbone',rough=.36,coat=.35,bump=.18,bscale=8,bdist=.03,attr=True);q=fbm(X*.9+9,Z*.9+9,7);ves=Swarm('vs',n,mat('capil',(.80,.02,.025),.2,coat=.9),sub=3)
    Da=np.take_along_axis(D,near,0);Rn=P[:,2][near];Tn=T[near]
    def fr(t):
        C=O.copy();Y=np.zeros(X.shape)
        for a in(1,0):
            d,R,t0=Da[a],Rn[a],Tn[a];g=sm(t0,t0+.22,t);f=sm(t0+.24,t0+.85,t);ro=R*g;ri=np.where(f>0,R*(1-.80*f),ro);hole=sm(ri+.02,ri-.06,d)*(ro>.04);ring=(d<ro)*(1-hole)*(f>0);N=mix(np.broadcast_to(NEW,C.shape),NEW*V3(.70,.60,.48),(.5+.5*np.sin(d*22))*.6*.8+.3*np.clip(q*1.5-.4,0,1));N=mix(N,[.10,.55,.55],la*.9);C=mix(C,N,ring);C=mix(C,[.17,.02,.04],hole);Y=np.where(d<ro,hole*.75,Y);C=mix(C,NEW*V3(.55,.42,.30),np.exp(-((d-R)/.035)**2)*(f>0)*.8)
        mesh('sec',np.stack([X,Y,Z],-1),gridfaces(nx,nz),m,C);k=sm(T+.5,T+.9,t);ves.set(np.stack([P[:,0],.30+0*k,P[:,1]],1),P[:,2]*.15*k*(1+.12*np.sin(9*t+P[:,0]))+1e-5);u=S(19.3,22.2,t);look(lerp((-3.4,-22.5,3.6),(2.4,-17.0,-1.6),u),lerp((0,0,.8),(.2,0,-.4),u),50,t,.005,roll=lerp(-.12,.08,u))
    return fr
def J_():                                               # most of the donor bone is gone
    L=Leg();L.red(0);v,f=iso(lambda Q:smin(fshape(Q),seg((Q[0],Q[1]+.16,Q[2]),(0,0,-.75),(0,0,.75),.47,.47),.25),(-.8,-.9,-1.45),(.8,.6,1.45),.028);q=(n3(v+7,2.6,5)+.35*n3(v+3,6.,6))/1.35;e=np.abs(v[:,2])/1.4;base=fcol(np.stack([np.sign(v[:,0])*np.maximum(np.abs(v[:,0]),.35),v[:,1],v[:,2]],1),NEW);o_=mix(np.broadcast_to(OLD*1.05,v.shape),OLD*.6,np.clip(fbm(v[:,0]*4+9,v[:,2]*4+9,3)*1.5-.4,0,1)*.6);n=150;r=np.random.default_rng(8);sp=bits('gone',n,4,(.45,.80,1.),.062,1.7);t0=r.uniform(21.9,24.0,n);an=r.uniform(0,TAU,n);c=np.stack([.5*np.cos(an),-.16+.5*np.sin(an),r.uniform(-1.1,1.1,n)],1);lq=np.quantile(q-.20*e,[0.,1.])
    def fr(t):
        th=lerp(.62,.075,S(22.0,23.75,t));k=sm(-.012,.012,np.quantile(q-.12*e,th)-(q-.12*e))*sm(1.22,1.10,np.abs(v[:,2])+.10*np.sin(9*v[:,0]+7*v[:,1]));blob('mid',v,f,BONE(),mix(base,o_,k));sp.set(c,t-t0,.95,(0,-.3,2.3),.62);u=S(22.0,24.3,t);look(lerp((2.6,-8.6,1.0),(-3.4,-15.5,1.6),u),lerp((0,0,.1),(0,0,.5),u),50,t,.005,roll=lerp(.09,-.05,u))
    return fr
def K_():                                               # what is left is you
    world();light((-9,-17,24),(0,0,9),3300,7);light((11,-14,12),(0,0,9),1100,8,(1,.92,.84));light((3,14,22),(0,0,10),2300,7,(.85,.92,1));p=Person('p','male',shirt=(.92,.62,.06),pants=(.05,.09,.25),shoes=(.85,.85,.85));g=Ghost(col=(.80,.95,1.),a=.80,es=1.25,edge=-1.15);n=110;r=np.random.default_rng(5);sp=bits('bye',n,7,(.80,.95,1.),.13,1.7);c=np.stack([-3.3+r.uniform(-1.7,1.7,n),r.uniform(.4,1.6,n),r.uniform(1,17,n)],1);t0=24.35+.8*r.uniform(0,1,n);nx=360;a=np.linspace(-60,60,nx);X,Y=np.meshgrid(a,a,indexing='ij');mesh('floor',np.stack([X,Y,0*X],-1),gridfaces(nx,nx),mat('fl',(.07,.42,.66),.55,coat=.2))
    def fr(t):
        k=S(24.92,25.24,t);hop=max(0,math.sin(min(max((t-25.02)/.42,0),1)*math.pi))*1.15;sq=.35*S(24.86,24.98,t)*(1-S(24.98,25.08,t));H={}
        for sd,sg in(('R',-1),('L',1)): H[sd]=dict(at=lerp(V3(1.9+sg*2.7,-.4,8.6),V3(1.9+sg*3.9,-1.3,18.6),k)+V3(0,0,hop-sq),x=lerp((-.05*sg,-.12,-1),(.30*sg,-.18,1),k),z=lerp((sg,-.25,0),(.1*sg,1,.15),k),pole=(sg*1.,.5,-.7),curl=tuple(lerp(np.array([.22,.28,.32,.36]),np.array([.75,.78,.8,.8]),k)),thumb=(.5*k+.1,.4*k+.1))
        lk=1-S(24.70,24.95,t);p.act({'head':[((0,0,1),-24*lk),((1,0,0),-5*lk-6*k)],'neck01':((0,0,1),-10*lk),'upperleg01.R':((1,0,0),-24*hop),'lowerleg01.R':((1,0,0),46*hop),'upperleg01.L':((1,0,0),-10*hop),'lowerleg01.L':((1,0,0),24*hop)},(1.9,0,hop),0,H,extra=p.smile(S(24.60,24.95,t)),gaze=lerp((-.45*0-.3,-1,.1),(0,-1,0),1-lk))
        f=1-S(24.35,25.15,t);g.set((-3.3,1.2,8.6+2.6*S(24.2,25.3,t)**1.5),t,f);sp.set(c+V3(0,0,1.5*S(24.2,25.3,t)),t-t0,.75,(0,0,3.0),.7);u=S(24.1,26,t);look(lerp((-4.5,-41,13.5),(2.2,-34,11.0),u),lerp((-.9,0,10.4),(1.2,0,10.6),S(24.4,25.4,t)),50,t,.004,roll=lerp(-.04,.04,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.95,29.25,30.4,follow.stamp(lambda:femur('ff'),5.05,.80,0.,lean=.35),top=(.10,.42,.70),low=(.012,.10,.26))
    run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,Z=Z_),CUT+[30.4],exposure=-.05)
