"""New scenes of the long video: the pen cap, the windpipe, the lungs, the ropes and the button. 1 unit = 1 cm for the cap (lungs: 1 unit = 3 cm). See long/wide.py."""
from props import *
from people import Person,Hand
import kit,follow,json
from kit import look as _l
Z=[1.]                                                   # zoom of the scene
def look(l,g,f=50,*a,**k): kit.look(l,g,f*Z[0],*a,**k)   # wide.py replaces the camera
TL=json.load(open(ROOT+'/long/everyday7/timeline.json'));DUR={s['src'][4:]:s['n']/24 for s in TL['shots'] if s['src'][:4]=='new:'};BLUE=(.012,.09,.62);INK=(.02,.03,.05)
WORDS=json.load(open(ROOT+'/long/everyday7/words.json'))
def when(src,word,nth=0):
    """seconds after the start of a shot at which a word of its line is said"""
    s=next(q for q in TL['shots'] if q['src']==src and q['text']);a,b=s['f0']/24,(s['f0']+s['n'])/24;return [w[0]-a for w in WORDS if a-.01<=w[0]<b and w[2].lower().strip('.,?!')==word][nth]
TR=lambda x,y,z:Matrix.Translation((x,y,z));RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z')
def capprof(L=5.6,ro=.56,rt=.50,w=.085,hole=.15,n=9):
    """outline of a cap standing on its open end: outside up, over the rounded end, down the hole, back down the inside"""
    a=np.linspace(0,math.pi/2,n);e=.16;P=[(ro-.03,0),(ro,.04),(ro,.5),(ro-.02,.55),(rt,L-e)]+[(rt-e+e*math.cos(q),L-e+e*math.sin(q)) for q in a[1:]];P+=[(hole+.03,L),(hole,L-.03),(hole,L-.24)] if hole else [(0,L),(0,L-.24)];return P+[(rt-w-.05,L-.24),(rt-w,L-.34),(ro-w,.03),(ro-w+.03,0)]
def cap(name='cap',hole=.15,m=None,clip=True,**k):
    m=m or mat('capm',BLUE,.20,coat=.9);P=capprof(hole=hole,**k);o=[sharp(lathe(name,P+[P[0]],m,128),28)]
    if clip:L=k.get('L',5.6);a=rbox(name+'c',(.30,.12,L*.70),.05,m);b=rbox(name+'d',(.30,.40,.30),.05,m);a.matrix_world=TR(0,-.80,L*.55);b.matrix_world=TR(0,-.64,L*.86);o+=[a,b]
    return group(name+'g',o)
def pen(name='pen'):
    """pen standing on its back end, tip up (the cap goes over the tip)"""
    B=mat('barrel',(.93,.94,.96),.22,coat=.8);n=lathe(name+'n',[(0,4.0),(.045,4.0),(.07,3.8),(.10,3.75),(.30,2.4),(.36,2.35),(.36,2.2),(0,2.2)][::-1],mat('brass',(.86,.60,.25),.25,metal=.9),64)
    b=lathe(name+'b',[(0,2.3),(.40,2.3),(.42,2.25),(.42,-9.),(.36,-9.1),(0,-9.1)][::-1],B,6 if False else 96);e=lathe(name+'e',[(0,-9.05),(.40,-9.05),(.43,-9.15),(.43,-9.9),(.36,-10.),(0,-10.)][::-1],mat('capm',BLUE,.20,coat=.9),96);return group(name+'g',[n,b,e])
def bright(c=(0,0,0),k=1.,top=(.98,.62,.10),low=(.88,.36,.03)): world(top=top,low=low);c=V3(*c);return [light(c+V3(-8,-13,13),c,2500*k,6),light(c+V3(10,-10,2),c,750*k,7,(1,.93,.86)),light(c+V3(2,12,12),c,1700*k,7,(.85,.92,1))]
def pen_():                                              # number five: the pen cap
    Z[0]=1.25;bright();p=pen();c=cap(hole=.15);T=when('new:pen','cap') if False else 1.05
    def fr(t):
        k=S(T,T+.75,t);M=RZ(.10*math.sin(1.4*t))@RY(math.radians(62)-.10*t)@RZ(1.1*t+.6);p.matrix_world=TR(-1.2,0,-1.2)@M@TR(0,0,-.2);c.matrix_world=TR(-1.2,0,-1.2)@M@TR(0,0,-.35+3.4*k+.35*k*math.sin(2.2*(t-T)))@RZ(2.2*k*(t-T));u=S(0,DUR['pen'],t);look(lerp((-3.5,-21,4.5),(3.2,-17,3.2),u),lerp((-.6,0,-.4),(1.6,0,.6),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def hole_():                                             # the little hole in the end
    Z[0]=2.7;bright();c=cap(hole=.15);R=lathe('ring',[(.34+.030*math.cos(a),.030*math.sin(a)) for a in np.linspace(0,TAU,13)],glow('ringm',(1.,.86,.12),1.5,1.),96);R.visible_shadow=False;gl=ball('hg',(0,0,5.2),.13,glow('hgm',(1.,.95,.75),2.6,1.),3);gl.visible_shadow=False;n=46;sw=Swarm('air',n,glow('airm',(.80,.95,1.),1.5,.85),sub=2);sw.o.visible_shadow=False;r=np.random.default_rng(4);ph=r.uniform(0,1,n);an=r.uniform(0,TAU,n);q=r.uniform(.1,1,n)**.5
    def fr(t):
        M=RX(math.radians(48)+.12*math.sin(1.3*t+.4))@RY(.16*math.sin(1.1*t));c.matrix_world=M@TR(0,0,-5.0)@RZ(.55+.12*t);b=1+.10*math.sin(7*t);R.matrix_world=M@TR(0,0,.72)@Matrix.Scale(max(spring(.12,t,.5,13)*b,.01),4) if False else M@TR(0,0,.66)@Matrix.Scale(max(spring(.12,t,.5,13)*b,.01),4);gl.matrix_world=M@TR(0,0,.30-5.2+4.9);u=(ph+t*.62)%1;z=-.1+3.4*u;w=.10+.95*sm(.12,1.,u);P=np.stack([q*w*np.cos(an+t*.6),q*w*np.sin(an+t*.6),z],1);A=np.array(M);sw.set(P@A[:3,:3].T+A[:3,3],.027*sm(.02,.16,u)*sm(1.,.6,u));v=1-math.exp(-.55*t);look(lerp((-4.4,-12.5,7.6),(1.2,-7.4,6.0),v),lerp((0,0,-1.0),(0,-.05,.05),v),50,t,.004,roll=lerp(-.07,.05,v))
    return fr
def chew_():                                             # people chew on them all the time
    world(top=(.10,.62,.60),low=(.02,.36,.38));Z[0]=1.75;p=Person('w','female',hair='flow',haircol=(.10,.04,.018),shirt=(.92,.40,.05),eye=(.07,.05,.03),sleeve='long');p.specs();c=cap(hole=.15);pn=pen();h=p.h;e=h.head['eye.L'];C=np.array(p.lips);light(C+V3(-6,-10,7),C,900,4,(1,.96,.9));light(C+V3(8,-7,1),C,260,5,(1,.85,.72));light(C+V3(2,8,6),C,700,4,(.75,.9,1))
    def fr(t):
        b=max(math.sin(8.5*t),0)**.8;sh=math.sin(8.5*t)
        def warp(v):
            for q in(-1,1):k=h.near(np.array(e)*[q,1,1]+[q*.16,-.02,-.62],.36);v=v+np.outer(k*.05*b,[q,-.4,.1])
            k=h.near(C+[0,0,.02],.20);return v+np.stack([0*k,-.035*k,(v[:,2]>C[2])*k*.035-(v[:,2]<=C[2])*k*.045],1)
        g=S(1.4,1.7,t)*(1-S(3.0,3.3,t));p.pose({'jaw':((1,0,0),2.+4.*b),'head':[((0,0,1),5*math.sin(1.1*t)),((0,1,0),-5+3*math.sin(1.6*t))]},gaze=(lerp(.25,-.35,g),-1,lerp(.32,.12,g)),warp=warp)
        L=(np.array(p.Hm)@np.r_[C,1])[:3];d=nrm(V3(.62+.03*sh,-.70,-.36+.07*sh));M=Matrix.Translation(tuple(L+V3(.02,.10,-.01)))@Matrix(rotto(-d)[0].tolist()).to_4x4()@RY(math.pi/2)@RX(.0)@RZ(math.pi)@Matrix.Scale(.115,4)@TR(0,0,-5.4);c.matrix_world=M;pn.matrix_world=M@TR(0,0,.7);u=S(0,DUR['chew'],t);look(L+lerp(V3(-2.4,-8.2,.6),V3(1.6,-6.0,.35),u),L+lerp(V3(.1,0,.10),V3(.15,-.2,.05),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
# ---------- a small windpipe, cut open from the side ----------
class Windpipe:
    """seen from the side with the near half taken away: front of the neck on the left. C-shaped rings of cartilage run through the front and the sides; the back wall has none, only muscle, and the food pipe lies behind it"""
    def __init__(s,R=.66,zlo=-9.,zhi=9.,step=.52):
        s.R=R;s.st=step;z=np.linspace(zlo,zhi,900);a=np.linspace(0,math.pi,90);s.z,s.a=z,a;Z,A=np.meshgrid(z,a,indexing='ij');s.Z,s.A=Z,A;ring=np.exp(-(((Z/step)%1-.5)/.27)**4);s.ring=ring;fr=sm(.62,.95,A);fold=(vnoise(Z*2.2+40,A*7+9,3)-.5)
        C=mix(np.broadcast_to(V3(.80,.33,.29),Z.shape+(3,)),[.93,.66,.58],ring*fr*.75);C=mix(C,[.60,.15,.13],(1-fr)*.55);C=mix(C,[.60,.14,.13],np.clip(fold*1.6,0,1)*.5);s.C=C;s.h=-.055*ring*fr+.035*fold*(1-fr);s.m=mat('muc',rough=.26,coat=.75,bump=.15,bscale=9,bdist=.02,attr=True);s.mc=mat('cutw',rough=.42,coat=.35,bump=.2,bscale=8,bdist=.02,attr=True);s.F=gridfaces(len(z),len(a))
        s.K=[]                                           # the cut faces: distance from the inner wall outwards, colours of the layers
        for q,W in((-1,.62),(1,1.25)):
            u=np.linspace(0,1,70);Zc,U=np.meshgrid(z,u,indexing='ij');d=U*W;c=np.broadcast_to(V3(.90,.45,.40),Zc.shape+(3,));c=mix(c,[.84,.42,.36],sm(.05,.10,d))
            if q<0:cy=((Zc/step)%1-.5)*step;e=np.maximum(np.abs(cy)/.175,np.abs(d-.27)/.135);e=((np.abs(cy)/.185)**2.6+(np.abs(d-.27)/.145)**2.6);k=sm(1.15,.85,e);c=mix(c,[.80,.89,.93],k);c=mix(c,[.55,.72,.82],np.exp(-((e-1)/.16)**2)*.7);c=mix(c,[.70,.20,.16],sm(.48,.56,d));hh=.05*k
            else:c=mix(c,[.60,.10,.08],sm(.08,.11,d)*sm(.27,.23,d)*(.75+.25*np.sin(Zc*46)));c=mix(c,[.90,.62,.52],np.exp(-((d-.31)/.05)**2));o=sm(.35,.39,d);c=mix(c,[.66,.16,.13],o*(.8+.2*np.sin(Zc*30+d*20)));c=mix(c,[.93,.60,.54],np.exp(-((d-.76)/.09)**2)*o);c=mix(c,[.22,.02,.03],np.exp(-((d-.76)/.018)**2)*o);hh=-.05*np.exp(-((d-.76)/.03)**2)
            s.K.append((q,Zc,d,c,hh))
    def set(s,rad=None):
        """rad(z): how far the lining is pushed in or out"""
        r=lambda z:0*z if rad is None else rad(z);R=s.R+s.h+r(s.Z);X=R*np.cos(s.A);X=np.minimum(X,s.R*.80+r(s.Z)+.10*(X-s.R*.8)*(X>s.R*.8));s.o=mesh('wp',np.stack([X,R*np.sin(s.A)*1.06,s.Z],-1).reshape(-1,3),s.F,s.m,s.C.reshape(-1,3))
        for q,Zc,d,c,hh in s.K:
            b=(s.R+r(Zc)) if q<0 else (s.R*.80+.02+r(Zc));b=b+(s.h[:,-1] if q<0 else s.h[:,0])[:,None];mesh('wc%d'%q,np.stack([q*(b+d),-hh-.0*d,Zc],-1).reshape(-1,3),gridfaces(len(s.z),d.shape[1],q>0),s.mc,c.reshape(-1,3))
class HalfCap:
    """clear picture of the inside: the same cap cut lengthwise, closed end down"""
    def __init__(s,hole,L=3.4):
        P=np.array(capprof(L=L,ro=.56,rt=.49,hole=hole,w=.10));P=np.r_[P,P[:1]];a=np.linspace(0,math.pi,80);A,I=np.meshgrid(a,np.arange(len(P)),indexing='ij');m=mat('capm',BLUE,.20,coat=.9);o=sharp(mesh('hc',np.stack([P[I,0]*np.cos(A),P[I,0]*np.sin(A),P[I,1]],-1).reshape(-1,3),gridfaces(80,len(P)),m),28);mc=mat('capcut',(.10,.32,.92),.35,coat=.4);g=[o]
        for q in(-1,1):e=extrude('hcc%d'%q,[[(q*x,y) for x,y in P[:-1]]],.012,mc);e.data.transform(RX(math.pi/2));g.append(e)
        s.g=group('hcg',g);s.L=L
def neckworld(): world(top=(.10,.46,.62),low=(.012,.17,.30));light((-7,-12,8),(0,0,0),1500,5,(1,.96,.92));light((8,-9,-3),(0,0,0),500,6,(1,.85,.75));light((1,-7,9),(0,0,0),420,3);light((-3,8,7),(0,0,0),700,6,(.75,.9,1))
def stream(n,seed,area,z0,z1):
    """little dots of air that move faster where the way is narrow; returns f(phase 0..1) -> height"""
    z=np.linspace(z0,z1,600);w=np.cumsum(np.clip(area(z),.06,None));w=(w-w[0])/(w[-1]-w[0]);return lambda u:np.interp(u,w,z)
def block_():                                            # a kid breathes one in: solid cap, no air gets past
    Z[0]=1.75;neckworld();w=Windpipe();h=HalfCap(0.);n=240;sw=Swarm('air',n,glow('airm',(.72,.93,1.),1.35,.92),sub=2);sw.o.visible_shadow=False;r=np.random.default_rng(5);ph=r.uniform(0,1,n);an=r.uniform(0,TAU,n);q=r.uniform(0,1,n)**.5;TW=max(when('new:block','solid')-.15,1.2);TX=when('new:block','no');D=DUR['block']
    def fr(t):
        k=min(max((t-.35)/(TW-.35),0),1);z=11.*(1-k**1.7) if k<1 else -.05*spring(TW,t,.35,16)+.02*math.sin(9*t)*math.exp(-(t-TW));wob=(1-k)*.09*math.sin(9*t);h.g.matrix_world=TR(wob,0,z+1.7)@RY(math.pi+wob*.8);cz=z
        gr=S(TW-.05,TW+.25,t);w.set(lambda Z:-.085*gr*np.exp(-((Z-cz)/2.0)**6)-.02*gr*np.exp(-((np.abs(Z-cz)-2.0)/.3)**2));fl=1-S(TW-.1,TW+.35,t);bot=z-1.35
        u=(ph+np.where(ph<9,1,1)*.55*t)%1;Z=9-18*u;up=Z>cz+1.0;jam=S(TW,TW+.3,t);rho=q*np.where(np.abs(Z-cz)<1.75,.38,.56);
        if jam>0:                                        # above: the air crowds into the cap and swirls; below: nothing
            zz=bot+.10+(9-bot)*((ph*7.13)%1)**1.7+.16*np.sin(5*t+ph*40);Z=lerp(Z,zz,jam);rho=q*np.where(Z<bot+3.0,.36,.55);an2=an+2.2*t*np.where(ph>.5,1,-1)*jam
        else:an2=an+.5*t
        sz=.042*np.where((Z<bot)&(k>=1),1-jam,1)*np.where(np.abs(Z)>8.8,0,1);sw.set(np.stack([rho*np.cos(an2),np.abs(rho*np.sin(an2))*.9-.12*(ph>.6),Z],1),sz)
        kx=spring(TX,t,.4,16) if t>TX else 0;cross('x',(0,-2.0,-2.45),.13,min(kx,1.3));u=S(0,D,t);v=S(0,TW,t);j=.07*math.exp(-9*max(t-TX,0))*math.sin(60*t)*(t>TX);look(lerp((-3.4,-14.5,4.6),(2.0,-12.6,1.4),u)+V3(j,0,j),lerp((0,0,1.4),(0,0,-.55),v),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def flow_():                                             # with a hole, some air still gets through
    Z[0]=1.55;neckworld();w=Windpipe();h=HalfCap(.15);n=300;sw=Swarm('air',n,glow('airm',(.72,.93,1.),1.5,.95),sub=2);sw.o.visible_shadow=False;r=np.random.default_rng(6);ph=r.uniform(0,1,n);an=r.uniform(0,TAU,n);q=r.uniform(0,1,n)**.5;w.set(lambda Z:-.085*np.exp(-(Z/2.0)**6)-.02*np.exp(-((np.abs(Z)-2.0)/.3)**2));h.g.matrix_world=TR(0,0,1.7)@RY(math.pi);R=lathe('ring',[(.33+.026*math.cos(a),.026*math.sin(a)) for a in np.linspace(0,TAU,13)],glow('ringm',(1.,.86,.12),1.5,1.),96);R.visible_shadow=False
    prof=lambda z:np.interp(z,[-9,-4.2,-2.4,-1.72,-1.44,-1.2,1.6,2.0,9],[.52,.50,.24,.085,.085,.36,.38,.52,.54]);H=stream(n,1,lambda z:prof(z)**.7,9.,-9.)
    def fr(t):
        u=(ph+.36*t)%1;Z=H(u);rho=q*prof(Z);a=an+.6*t;sw.set(np.stack([rho*np.cos(a),np.abs(rho*np.sin(a))*.9-.10*(ph>.6),Z],1),.036*np.where(np.abs(Z)>8.7,0,1));R.matrix_world=TR(0,-.02,-1.62)@Matrix.Scale(max(spring(.45,t,.5,13)*(1+.08*math.sin(8*t)),.01),4);u=S(0,DUR['flow'],t);look(lerp((2.6,-11.5,-.2),(-2.2,-8.6,-1.8),u),lerp((0,0,-.4),(0,0,-1.7),u),50,t,.004,roll=lerp(.05,-.04,u))
    return fr
# ---------- lungs ----------
def lungf(sd):
    """distance function of one lung. sd=-1: right lung (left in the picture): shorter and wider, three lobes; sd=1: left lung with room for the heart, two lobes"""
    def f(p):
        x,y,z=p;d=ell(p,(sd*1.95,0,-.1),(1.62,1.35,3.35));d=smax(d,-(x*sd-.52),.35);r=3.1;c=(sd*1.9,.1,-5.05 if sd<0 else -5.35);d=smax(d,r-np.sqrt(sum((p[i]-c[i])**2 for i in range(3))),.22)
        if sd>0:d=smax(d,1.42-np.sqrt((x-.75)**2+(y+.95)**2+((z+1.25)/1.15)**2),.30)
        return d
    return f
def lungs_():                                            # enough air to keep someone breathing
    world(top=(.13,.10,.34),low=(.02,.015,.10),k=.8);Z[0]=1.75;light((-7,-12,9),(0,0,0),1500,6,(1,.93,.88));light((9,-9,-2),(0,0,0),700,6,(.6,.75,1));light((0,9,8),(0,0,0),1300,6,(1,.7,.6));rg=np.random.default_rng(8);PA=[];TB=[];RB=[]
    B=lambda a,b,m,k=.10:(lambda s:a+(b-a)*s[:,None]+np.sin(s*math.pi)[:,None]*np.asarray(m)*k)(np.linspace(0,1,12))
    def grow(p,d,pts,r,path,dep):                        # a branch runs to the middle of its share of the lung, then splits
        c=pts.mean(0);e=p+(c-p)*(.42 if dep else .5);b=B(p,e,rg.normal(0,1,3),.05*np.linalg.norm(e-p));TB.append(b);RB.append(np.linspace(r,r*.80,12));path=path+[b]
        if dep>=6 or len(pts)<4:PA.append(np.concatenate(path));return
        q=pts-c;ax=np.linalg.svd(q,full_matrices=False)[2][0];s=q@ax>np.median(q@ax);[grow(e,None,pts[k],r*.76,path,dep+1) for k in(s,~s) if k.sum()>0]
    top=V3(0,.1,6.6);car=V3(-.10,.15,1.75);tr=B(top,car,(0,0,0));TB.append(tr);RB.append(np.full(12,.30));LU=[]
    def fr_(P,sd):x,y,z=P.T;return z-(.55-.95*(-y))*1.  # oblique fissure: high at the back, low at the front
    for sd in(-1,1):
        f=lungf(sd);g=rg.uniform((-3.8,-1.5,-3.6),(3.8,1.5,3.4),(30000,3));g=g[f(g.T)<-.16][:900];ob=g[:,2]-(1.15*g[:,1]-.55);lo=ob<0;up=~lo&(g[:,2]>.35) if sd<0 else ~lo;mi=~lo&~up
        if sd<0:
            m=V3(-.62,.12,1.02);b0=B(car,m,(0,0,0));TB.append(b0);RB.append(np.linspace(.25,.23,12));grow(m,None,g[up],.15,[tr,b0],1);i=V3(-.98,.12,.28);b1=B(m,i,(0,0,0));TB.append(b1);RB.append(np.full(12,.185));grow(i,None,g[mi],.13,[tr,b0,b1],1);grow(i,None,g[lo],.16,[tr,b0,b1],1)
        else:m=V3(1.12,.16,.72);b0=B(car,m,(0,0,1),.06);TB.append(b0);RB.append(np.linspace(.20,.185,12));grow(m,None,g[up],.145,[tr,b0],1);grow(m,None,g[lo],.15,[tr,b0],1)
        LU.append(sdf('lung%d'%sd,f,(sd*2-2.2,-1.8,-4.2),(sd*2+2.2,1.8,3.8),.07,glow('lungm',(1.,.42,.40),.85,.62,edge=-1.6)));LU[-1].visible_shadow=False
        # the lines between the lobes, on the front surface
        ln=[];xs=np.linspace(.35,3.7,90)
        def front(x,zf):
            ys=np.linspace(-1.7,1.4,400);Q=np.stack([np.full(400,x),ys,zf(ys)]);v=f(Q);i=np.where(v<0)[0];return None if len(i)==0 else Q[:,i[0]]
        L=[front(sd*x,lambda y:1.15*y-.55) for x in xs];ln.append(np.array([q for q in L if q is not None]))
        if sd<0:
            L=[front(sd*x,lambda y:0*y+.35) for x in xs];L=[q for q in L if q is not None];ln.append(np.array(L))
        LU.append(tubes('fis%d'%sd,ln,[np.full(len(q),.028) for q in ln],glow('fism',(1.,.72,.66),1.1,.9),6));LU[-1].visible_shadow=False
    tree=tubes('tree',TB,RB,mat('tree',(.93,.62,.55),.35,coat=.4),12);zr=np.arange(2.05,6.6,.30);rings=tubes('rings',[np.stack([.315*np.cos(a:=np.linspace(-math.pi*1.22,math.pi*.22,24)),.1+.315*np.sin(a),0*a+z],1) for z in zr],[np.full(24,.055)]*len(zr),mat('cart',(.80,.90,.95),.3,coat=.5),8);c=cap('mc',.15,clip=False,L=3.2);c.matrix_world=TR(0,.1,5.35)@RY(math.pi)@Matrix.Scale(.40,4)
    n=420;sw=Swarm('air',n,glow('airm',(.55,.95,1.),2.0,1.),sub=2);sw.o.visible_shadow=False;pi=rg.integers(0,len(PA),n);ph=rg.uniform(0,1,n);Ls=[np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))] for p in PA]
    def fr(t):
        b=1+.030*math.sin(2.4*t-.6);X=TR(0,0,.6)@Matrix.Diagonal((b,b,1+.5*(b-1),1))@TR(0,0,-.6)
        for o in LU+[tree]:o.matrix_world=X
        rings.matrix_world=X;P=np.zeros((n,3))
        for k in range(n):
            i=pi[k];s=(((ph[k]+.34*t)%1)**.8)*Ls[i][-1];P[k]=[np.interp(s,Ls[i],PA[i][:,a]) for a in range(3)]
        P[:,1]-=.34*(P[:,2]>1.7)+.10;sw.set(P,np.full(n,.050));u=S(0,DUR['lungs'],t);look(lerp((-5.5,-26,3.4),(4.5,-21,1.0),u),lerp((0,0,1.7),(0,0,-.1),u),50,t,.004,roll=lerp(-.04,.03,u))
    return fr
def rule_():                                             # there is a safety rule for it
    Z[0]=1.6;bright((0,0,2),1.,(.16,.62,.92),(.03,.36,.68));cs=[cap('k%d'%i,.15,mat('capc%d'%i,c,.20,coat=.9)) for i,c in enumerate([BLUE,(.72,.02,.03),(.02,.40,.14)])];G=mat('tickm',(.03,.72,.16),.25,coat=.8,emit=(.03,.8,.15),es=.35);q=[(-.62,.02),(-.40,.24),(-.16,-.02),(.42,.60),(.64,.38),(-.16,-.46)];tk=[extrude('tk%d'%i,[q],.22,G,.04) for i in range(3)];f=rbox('flo',(400,200,.4),.05,mat('flo',(.04,.36,.62),.35,coat=.4));put(f,(0,60,-.2))
    def fr(t):
        for i,c in enumerate(cs):k=spring(.05+.16*i,t,.5,12);c.matrix_world=TR((i-1)*3.1,0,5.6*(k-1)*(k<1)+.05)@RZ(.5*math.sin(1.7*t+i)+.3);a=t-(.75+.30*i);p=spring(0,a,.4,15) if a>0 else 0;tk[i].matrix_world=TR((i-1)*3.1+.9,-1.3,1.6)@RX(math.pi/2-.15)@Matrix.Scale(max(1.35*min(p,1.3),.001),4);show(a>0,tk[i])
        u=S(0,DUR['rule'],t);look(lerp((-5.5,-20,10.5),(3.5,-16,8.6),u),lerp((0,0,3.0),(0,0,2.9),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def ropes_():                                            # there are several, and each one can hold the car
    from elevator.anim import Shaft,Car as Cab,shaftlight,ropeset
    shaftlight(1.,(0,0,6));sh=Shaft();c=Cab();st=ropeset([-4.2,-2.5,-.85,.85,2.5,4.2],[99]*6,r=.42,zb=[30]*6)
    def fr(t):
        z=7*t;c.set(-26,0,.004*math.sin(9*t));sh.set(-z);st(t,-1.6);u=S(0,DUR['ropes'],t);look(lerp((-9,-30,16),(5,-24,10.5),u),lerp((0,0,4.5),(0,0,6.5),u),46,t,.004,roll=lerp(-.09,.05,u))
    return fr
def button_():                                           # hit this button
    s=os.environ.get('BTN','SUBSCRIBE');tx=follow.text;follow.text=lambda n,w,*a,**k:tx(n,{'FOLLOW':s,'FOLLOWING':s+'D' if s[-1]=='E' else s+'ING'}[w],*a,**k);T=when('new:button','button');return follow.ending(0,T,DUR['button'],follow.stamp(lambda:cap('fc',.15),5.6,.72,.8,lean=.30),top=(.98,.62,.10),low=(.88,.36,.03),wide=.66)
