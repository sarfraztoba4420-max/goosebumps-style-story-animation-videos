"""Reel: why there is always a normal door beside a revolving door. The fire of 1942 is told without showing anyone hurt. Units: 1 = 10 cm; the street is at -y, the inside of a building at +y."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from bullet.anim import *                                # street, people, puffs, clouds and the little figures of the bullet reel
CUT=[0,1.72,3.58,5.25,6.98,9.28,11.90,13.86,17.10,19.34,21.08,24.90,26.90,29.02,31.75]
rot=lambda ax,a:Matrix.Rotation(a,4,ax)
def T(*p): return Matrix.Translation(p)
D90=math.pi/2
# ---------- things ----------
class Rev:
    """a revolving door with four wings, middle at (0,0). set(M, turn, fold): fold 1 = all four wings lie flat and point to the street"""
    def __init__(s,name='rv',old=False,R=10.5,H=22.,canopy=True,post=True):
        fr=mat('brass',(.80,.50,.16),.25,metal=1.,coat=.3) if old else mat('steel2',(.60,.64,.70),.25,metal=1.,coat=.3);wd=mat('dkwood',(.22,.075,.03),.35,coat=.6,bump=.3,bscale=3,bdist=.03) if old else mat('dkst',(.05,.06,.075),.35,metal=.5,coat=.5);gl=glass('wing',(.80,.95,1.) if not old else (1.,.93,.80),.18,.16);rb=mat('rub',(.02,.02,.022),.6);s.R=R;s.H=H;s.W=[];s.n=name;s.S=[]
        r=R-.35
        for i in range(4):
            P=[]
            def b(n,x,z,m,y=.35):o=bx('%s%d%s'%(name,i,n),x,(-y,y),z,m,.08);P.append((o,o.matrix_world.copy()))
            b('a',(.55,1.35),(.3,H-.3),wd);b('b',(r-1.0,r-.12),(.3,H-.3),wd);b('c',(.6,r-.2),(.3,2.9),wd);b('d',(.6,r-.2),(H-1.7,H-.3),wd);b('e',(1.3,r-.9),(10.2,10.9),fr,.62);b('f',(r-.15,r+.12),(.3,H-.3),rb,.12);b('g',(1.3,r-.9),(2.8,H-1.6),gl,.06);s.W.append(P)
        s.S.append(lathe(name+'sh',[(0,0),(.55,0),(.55,H),(0,H)],fr,32))
        for k,a0 in enumerate((-D90/2,math.pi-D90/2)):
            a=np.linspace(a0,a0+D90,48);v=np.array([[(R*math.cos(q),R*math.sin(q),z) for z in(.6,H)] for q in a]);s.S.append(mesh('%sw%d'%(name,k),v,gridfaces(48,2),glass('drum',(.80,.95,1.) if not old else (1.,.93,.80),.15,.20)));p=lambda z:np.stack([R*np.cos(a),R*np.sin(a),0*a+z],1);s.S.append(tubes('%sr%d'%(name,k),[p(.5),p(H-.2)]+([p(10.5)] if old else []),[np.full(48,.42)]*(3 if old else 2),fr,10));s.S+=[lathe('%sp%d%d'%(name,k,j),[(0,0),(.48,0),(.48,H),(0,H)],fr,24) for j in(0,1)]
            for j,q in enumerate((a0,a0+D90)):s.S[-2+j].location=(R*math.cos(q),R*math.sin(q),0)
        s.S.append(lathe(name+'fl',[(0,.16),(R+.4,.16),(R+.55,.05),(R+.55,0)],mat('mat_',(.075,.07,.075),.85,bump=.6,bscale=6,bdist=.03),96))
        if canopy:s.S.append(lathe(name+'cn',[(0,H),(R+.5,H),(R+.6,H+.15),(R+.6,H+3.1),(R+.45,H+3.3),(0,H+3.3)],fr,128))
        s.B=[(o,o.matrix_world.copy() if o.matrix_world!=Matrix() else Matrix.Translation(o.location)) for o in s.S]
    def set(s,M=Matrix(),a=0.,fold=0.,jig=(0,0,0,0)):
        for o,b in s.B:o.matrix_world=M@b
        to=[math.radians(q) for q in(-84.,252.,264.,276.)];fr0=[a+i*D90 for i in range(4)];off=[1.5,-1.5,-.5,.5]
        for i,P in enumerate(s.W):
            q=fr0[i] if fold<=0 else lerp(fr0[i],to[i] if i<3 else to[3],fold)
            if fold>0:q=lerp(fr0[i],[-D90,-D90+TAU,-D90+TAU,-D90+TAU][i],fold)
            m=M@rot('Z',q+jig[i])@T(0,off[i]*.55*fold*(1 if i in(0,3) else 1),0)
            for o,b in P:o.matrix_world=m@b
        return s
    def visible(s,on): show(on,*[o for o,_ in s.B],*[o for P in s.W for o,_ in P])
class Side:
    """a normal door on a hinge, 10 wide. set(M, open angle, size)"""
    def __init__(s,name='sd',old=False,H=22.,sign=True,col=(.06,.42,.34)):
        fr=mat('steel2',(.60,.64,.70),.25,metal=1.,coat=.3);dm=mat('sdm'+name,col,.35,coat=.5);gl=glass('wing',(.80,.95,1.),.18,.16);s.F=[];s.L=[]
        def b(L,n,x,y,z,m,v=.1):o=bx(name+n,x,y,z,m,v);L.append((o,o.matrix_world.copy()))
        b(s.F,'a',(-5.9,-5.),(-1.1,1.1),(0,H+1),fr);b(s.F,'b',(5.,5.9),(-1.1,1.1),(0,H+1),fr);b(s.F,'c',(-5.9,5.9),(-1.1,1.1),(H,H+1),fr)
        b(s.L,'d',(.05,1.8),(-.4,.4),(.2,H-.1),dm);b(s.L,'e',(8.1,9.9),(-.42,.42),(.2,H-.1),dm);b(s.L,'f',(.1,9.88),(-.37,.37),(.25,4.6),dm);b(s.L,'g',(.1,9.88),(-.37,.37),(H-2.2,H-.15),dm);b(s.L,'h',(1.7,8.2),(-.1,.1),(4.5,H-2.1),gl);b(s.L,'i',(.9,9.),(-1.1,-.6),(9.7,10.5),fr);b(s.L,'j',(8.4,9.),(-1.0,-.3),(9.7,10.5),fr);b(s.L,'k',(.9,9.),(.6,1.1),(9.7,10.5),fr)
        if sign:
            g=mat('exg',(.01,.38,.12),.4,coat=.3,emit=(.02,1.,.30),es=.8);b(s.F,'s',(-3.6,3.6),(-1.5,-.4),(H+1.9,H+5.1),g,.3);o=text(name+'ex','EXIT',2.6,.2,mat('exw',(1,1,1),.4,emit=(1,1,1),es=2.2),.02);s.F.append((o,T(0,-1.62,H+3.45)@rot('X',D90)))
    def set(s,M=Matrix(),a=0.):
        for o,b in s.F:o.matrix_world=M@b
        m=M@T(-5.,0,0)@rot('Z',-a)
        for o,b in s.L:o.matrix_world=m@b
        return s
    def visible(s,on): show(on,*[o for o,_ in s.F+s.L])
def wallrow(n,parts,m,z=(0,60),y=(-.9,.9)): return [bx('%s%d'%(n,i),p,y,z,m,.08) for i,p in enumerate(parts)]
def modern(x0=0.,side=17.6,n='m0',col=(.62,.52,.40),w=(-30,38),trim=(.10,.12,.15),win=True):
    """front of a modern building around a revolving door at x0 and an opening for a normal door"""
    m=mat('st'+n,col,.75,bump=.35,bscale=1.6,bdist=.05);d=mat('tr'+n,trim,.4,coat=.4);O=wallrow(n+'a',[(x0+w[0],x0-10.9),(x0+10.9,x0+side-5.9),(x0+side+5.9,x0+w[1])],m,(0,28.4));O+=wallrow(n+'t',[(x0+w[0],x0+w[1])],m,(28.4,70));O+=wallrow(n+'b',[(x0+w[0],x0+w[1])],d,(27.6,29.),(-1.6,1.));O.append(bx(n+'u',(x0+side-5.9,x0+side+5.9),(-.5,.5),(23,28),m,.05));g=mat('winl',(.95,.72,.40),.3,emit=(1.,.74,.42),es=.75)
    if win:
        for k,(a,b) in enumerate([(x0-26.5,x0-13.5),(x0+26.3,x0+35.3)]):O.append(bx('%sg%d'%(n,k),(a,b),(-1.1,.2),(4,23),g,.05));O.append(bx('%sf%d'%(n,k),(a-.6,b+.6),(-1.0,.2),(3.4,23.6),d,.05));O.append(bx('%sh%d'%(n,k),((a+b)/2-.3,(a+b)/2+.3),(-1.4,-.9),(4,23),d,.05))
        for k in range(5):
            for z in(33,46):x=x0+w[0]+6+13.*k;O.append(bx('%sq%d%d'%(n,k,z),(x-3.6,x+3.6),(-1.1,.2),(z,z+9),g,.05));O.append(bx('%sv%d%d'%(n,k,z),(x-4.1,x+4.1),(-1.0,.2),(z-.5,z+9.5),d,.05))
    return O
def hall(c=(0,16),w=80,warm=(.90,.66,.40),es=.45):
    """bright room behind the doors"""
    bx('hb',(c[0]-w,c[0]+w),(46,47),(0,40),mat('hbk',warm,.8,emit=warm,es=es),.05);bx('hc',(c[0]-w,c[0]+w),(1.2,47),(29,30),mat('hcl',(.85,.82,.76),.8,emit=(1,.9,.75),es=.35),.05)
    for i in range(7):x=c[0]-45+15*i;bx('hp%d'%i,(x-1.2,x+1.2),(38,40),(0,29),mat('hpl',(.55,.30,.14),.6),.1)
def pave(n=300,size=130):
    def f(X,Y,C):
        q=np.minimum(np.abs((X+6)%12-6),np.abs((Y+6)%12-6));C=mix(C,[.30,.29,.28],sm(.28,.12,q));return mix(C,[.62,.50,.38],sm(.6,1.2,Y))
    return plane((.52,.50,.47),mat('pave',rough=.6,coat=.12,bump=.25,bscale=2.,bdist=.04,attr=True),size=size,n=n*2,paintf=f)
def crowd(name,n,cols_,k=1.6):
    """many little figures. set(points (x,y,z), lean angle, lean direction)"""
    o0=pawn(name+'0',mat(name+'m',(.5,.5,.5),.32,coat=.5));V=np.array([v.co[:] for v in o0.data.vertices]);F=[tuple(p.vertices) for p in o0.data.polygons];o0.hide_render=True;tri=[]
    for f in F:tri+=[f] if len(f)==3 else [(f[0],f[1],f[2]),(f[0],f[2],f[3])]
    s=Swarm(name,n,mat(name+'mm',(.5,.5,.5),.32,coat=.5,attr=True),V,tri,col=True);r=np.random.default_rng(len(name)+n);C=np.asarray(cols_)[r.integers(0,len(cols_),n)]
    def put_(P,lean=None,dr=None,sq=None,on=None):
        M=np.repeat(np.eye(3)[None],n,0)
        if lean is not None:
            for i in range(n):M[i]=np.array(Matrix.Rotation(lean[i],3,Vector((-dr[i][1],dr[i][0],0)) if abs(dr[i][0])+abs(dr[i][1])>1e-6 else Vector((1,0,0))))
        S_=np.full((n,3),k)
        if sq is not None:S_[:,2]*=sq;S_[:,:2]*=(2-np.asarray(sq))[:,None]**.5
        if on is not None:S_=S_*np.asarray(on)[:,None]+1e-6
        s.set(np.asarray(P,float),S_,M,C)
    return put_
DAYC=[(.05,.42,.72),(.92,.60,.06),(.85,.20,.14),(.12,.55,.30),(.80,.78,.72),(.45,.22,.62)]
NITE=[(.62,.60,.56),(.42,.46,.56),(.70,.62,.50),(.50,.42,.40)]
class Flames:
    """burning tongues that lick upwards from a set of points: three layers (red, orange, yellow), seen from the -y side"""
    def __init__(s,name,B,h=9.,r=1.5,seed=1,k=4,m=18):
        q=np.random.default_rng(seed);s.B=np.repeat(np.asarray(B,float),k,0);n=s.n=len(s.B);s.B+=q.normal(size=(n,3))*[r*1.0,r*.8,.05];s.k=k;s.m=m;s.name=name;s.h=h*q.uniform(.45,1.1,n);s.r=r*q.uniform(.7,1.2,n);s.w=q.uniform(0,6,n);s.v=q.uniform(7,11,n);s.b=q.uniform(-1,1,n);s.F=[];s.C=np.repeat(np.array([(.90,.055,.002),(1.,.25,.008),(1.,.66,.09)])[None],n,0).repeat(m*2,1).reshape(-1,3);g=gridfaces(m,2);i=0
        for _ in range(n*3):s.F+=[tuple(int(c)+i for c in f) for f in g];i+=m*2
        s.u=np.linspace(0,1,m)**1.25;s.m_=glow('flame',(1,1,1),1.15,.97,attr=True);s.set(0,0)
    def set(s,t,k=1.):
        kk=(np.repeat(k,s.k) if np.size(k)>1 else np.full(s.n,float(k)))[:,None,None];u=s.u[None,None];L=np.arange(3)[None,:,None];lh=np.array([1.,.72,.42])[None,:,None];lw=np.array([1.,.68,.38])[None,:,None];ph=s.w[:,None,None];v=s.v[:,None,None]
        hh=s.h[:,None,None]*lh*(.80+.20*np.sin(v*t+ph)*np.sin(.63*v*t+2*ph))*kk**.8;w=s.r[:,None,None]*lw*(1-u)**.62*np.sqrt(np.clip(u/.16,0,1))*1.05*(.70+1.0*u-.35*u*u)*(1+.10*np.sin(9*u-v*t+ph))*kk**.5;c=s.r[:,None,None]*(.55*u**1.3*np.sin(6.5*u-v*t+ph)+.35*s.b[:,None,None]*u*u);X=s.B[:,0][:,None,None]+c;Y=s.B[:,1][:,None,None]-.12*L-.0*u;Z=s.B[:,2][:,None,None]+u*hh-.25*s.r[:,None,None]
        X,Y,Z,w=np.broadcast_arrays(X,Y,Z,w);V=np.stack([np.stack([X-w,Y,Z],-1),np.stack([X+w,Y,Z],-1)],-2).reshape(-1,3);o=mesh(s.name,V,s.F,s.m_,s.C);o.visible_shadow=False
def palm(i,x,y,h=19.,s=1.):
    """paper palm tree of the old nightclub"""
    u=np.linspace(0,1,14);o=tubes('pt%d'%i,[np.stack([x+.5*np.sin(3*u),0*u+y,u*h],1)],[.85-.25*u+.10*np.sin(u*46)],mat('ptr',(.40,.22,.09),.8,bump=.5,bscale=4,bdist=.05),14);V=[];F=[];m,w=22,7
    for k in range(10):
        a=k*TAU/10+.3*i;l=8.2*s*(1+.12*math.sin(k*3+i));q=np.linspace(0,1,m);X=q*l;Z=2.6*np.sin(q*2.5)*s-q**2*4.2*s;W=1.25*s*np.sin(np.pi*np.clip(q*.93+.07,0,1))**.6
        for j in range(m):
            for e in np.linspace(-1,1,w):V.append((x+.4+X[j]*math.cos(a)-e*W[j]*math.sin(a),y+X[j]*math.sin(a)+e*W[j]*math.cos(a),h+Z[j]-.45*abs(e)*W[j]+.10*math.sin(j*2.4)*abs(e)))
        F+=[(k*m*w+f[0],k*m*w+f[1],k*m*w+f[2],k*m*w+f[3]) for f in gridfaces(m,w)]
    return o,mesh('pl%d'%i,np.array(V),F,mat('plf',(.05,.34,.12),.5,coat=.3))
def drape(z=30.,name='drp',col=(.05,.07,.26),y=(2,80),w=60):
    """satin cloth ceiling"""
    X,Y=np.meshgrid(np.linspace(-w,w,300),np.linspace(*y,240),indexing='ij');return mesh(name,np.stack([X,Y,z+.9*np.sin(X*.55)+.35*np.sin(X*1.1+Y*.1)-2.2*np.abs(np.sin(Y*.13))],-1),gridfaces(300,240,True),mat('satin',col,.30,coat=.5))
def oldwall(side=None):
    m=mat('owl',(.24,.055,.045),.7,bump=.3,bscale=1.2,bdist=.04);d=mat('dkwood',(.22,.075,.03),.35,coat=.6,bump=.3,bscale=3,bdist=.03);O=wallrow('ow',[(-70,-10.9),(10.9,70)],m,(0,32));O+=wallrow('ot',[(-70,70)],m,(25.4,40));O+=wallrow('od',[(-70,-10.9),(10.9,70)],d,(0,9),(-1.3,1.3));O+=wallrow('oe',[(-70,-10.9),(10.9,70)],mat('brass',(.80,.50,.16),.25,metal=1.,coat=.3),(9,9.6),(-1.5,1.5));return O
def sconce(i,x,z=18.,y=1.6): bx('sk%d'%i,(x-.5,x+.5),(y-.8,y+.2),(z-1.6,z+.4),mat('brass',(.80,.50,.16),.25,metal=1.,coat=.3),.1);ball('sl%d'%i,(x,y+.5,z+1.3),(1.0,1.0,1.3),mat('bulb',(1,.85,.6),.4,emit=(1.,.74,.40),es=4.),3)
def club(k=1.):
    world(top=(.12,.05,.05),low=(.05,.02,.02),k=.30);plane((.16,.06,.035),mat('pq',rough=.22,coat=.7,attr=True),size=120,n=260,paintf=lambda X,Y,C:mix(C,[.30,.13,.06],((np.floor(X/3)+np.floor(Y/3))%2)));oldwall();drape()
# ---------- shots ----------
def A_():                                               # there is always a normal door
    world(top=(.30,.62,.92),low=(.75,.85,.92));daylights((8,-6,10),.85);pave();hall();modern();rv=Rev();sd=Side();g=[tubes('gl%d'%k,[np.array([(11.2,-1.7,.4),(11.2,-1.7,23.3),(24.,-1.7,23.3),(24.,-1.7,.4)])],[np.full(4,.22+.35*k)],glow('glo%d'%k,(1.,.80,.08),2.2 if not k else 1.,.95 if not k else .30),10) for k in(0,1)]
    for o in g:o.visible_shadow=False
    def fr(t):
        rv.set(a=.3+1.7*t);sd.set(T(17.6,0,0),.95*S(.55,1.15,t)*(1-.25*S(1.2,1.7,t)));k=S(.62,.72,t)*(.75+.25*math.sin(12*t));[show(t>.62,o) for o in g];setalpha(MC['glo0'],.95*k);setalpha(MC['glo1'],.30*k);b=spring(.70,t,.4,11);arrow('ar',(17.6,-3.2,29.6-.7*math.sin(8*t)),(0,-1),5.4*b+.01,.55*b+.001,(1.,.80,.08));u=S(0,1.72,t);look(lerp((1,-72,19),(12.,-60,15),u),lerp((7.,0,15.),(11.6,0,16.6),u),42,t,.006,roll=lerp(-.05,.04,u))
    return fr
def B_():                                               # right next to a revolving door
    world(top=(.30,.62,.92),low=(.75,.85,.92));daylights((2,-6,10),.85);pave();hall();modern();rv=Rev();sd=Side();p=Person('wk','female',hair='flow',haircol=(.12,.05,.02),shirt=(.85,.12,.10),pants=(.05,.08,.18),sleeve='long')
    def fr(t):
        a=t-1.72;rv.set(a=.10+1.9*a-D90/2);y=lerp(8.,-13.,a/1.86);th=0;x=5.6*math.sin(np.clip((y+8)/16,0,1)*math.pi)*-.75;f=8.2*a;p.act({**walk(f,.9),'head':((1,0,0),-2)},(x,y,.2+.22*abs(math.cos(f))),.10*math.sin(a*3),{'R':dict(at=(x-1.1,y-3.4,12.4),x=(.2,-.5,.85),z=(0,1,.3),pole=(-1,.4,-.8),curl=(.1,.1,.12,.15),thumb=(.2,.1))} if y>-7 else None,gaze=(.2,-1,0),extra=p.smile(.5));sd.set(T(17.6,0,0),0);u=S(1.72,3.58,t);look(lerp((-13,-50,20),(8,-52,14),u),lerp((-.5,0,12.4),(2.6,-2,12.),u),44,t,.006,roll=lerp(.07,-.04,u))
    return fr
def C_():                                               # and the reason is terrible
    world(top=(.02,.02,.05),low=(.02,.015,.02),k=.25);pave();L=[light((-26,-34,30),(0,0,10),9000,10,(.55,.66,1.)),light((0,30,14),(0,0,10),30000,12,(1.,.30,.05)),light((22,-30,14),(0,0,10),2600,10,(.6,.7,1.))];bx('hb',(-80,80),(46,47),(0,40),mat('hot',(.5,.1,.02),.8,emit=(1.,.22,.03),es=1.2),.05);modern(win=False,col=(.34,.31,.30));rv=Rev(old=True);r=np.random.default_rng(2);fl=Flames('fl',[(x,20+r.uniform(-4,8),0) for x in np.linspace(-15,15,11)],17,3.4,2,4);pf=[Puffs('sm%d'%i,20,i,smoke('smd',(.10,.07,.06),.75,edge=1.2,lit=.10),4.5) for i in range(3)]
    def fr(t):
        a=t-3.58;k=S(3.7,4.7,t);rv.set(a=.5+1.5*a*math.exp(-.7*a));fl.set(t,k+.001);L[1].data.energy=34000*k*(.8+.2*math.sin(21*t)*math.sin(13*t));[p.set((-9+9*i,8,20),((t*.8+.33*i)%1)*1.5,(0,-4,5),6,1.5,5) for i,p in enumerate(pf)];u=S(3.58,5.25,t);look(lerp((-6,-46,9),(2,-29,11.5),u),lerp((0,0,12.5),(0,0,11.5),u),44,t,.008,roll=lerp(-.09,.05,u))
    return fr
def D_():                                               # 1942, Boston
    night(row=64,moon=True);m=mat('brk',(.36,.12,.075),.85,bump=.9,bscale=1.1,bdist=.08);wallrow('nb',[(-34,-10.9),(10.9,34)],m,(0,26),(-.9,20));wallrow('nt',[(-34,34)],m,(26,52),(-.9,20));g=mat('winl2',(.95,.62,.26),.3,emit=(1.,.62,.24),es=1.6);f=mat('trim2',(.62,.56,.46),.6)
    for i,x in enumerate((-25,-9,9,25)):bx('nw%d'%i,(x-3.4,x+3.4),(-1.2,0),(36,46),g,.05);bx('nf%d'%i,(x-4,x+4),(-1.1,0),(35.3,46.7),f,.05);bx('nm%d'%i,(x-.25,x+.25),(-1.5,-1),(36,46),f,.03)
    for i,x in enumerate((-22.5,22.5)):bx('nv%d'%i,(x-5,x+5),(-1.2,0),(6,20),g,.05);bx('nu%d'%i,(x-5.7,x+5.7),(-1.1,0),(5.3,20.7),f,.05)
    bx('ho_',(-10,10),(24,25),(0,26),mat('hot2',(.8,.4,.14),.8,emit=(1.,.55,.18),es=1.1),.05);cn=bx('cnp',(-14,14),(-13,-.5),(26,29.4),mat('cnp',(.42,.03,.04),.45,coat=.4),.3);bx('cnb',(-14.3,14.3),(-13.3,-.5),(25.6,26.3),mat('brass',(.80,.50,.16),.25,metal=1.,coat=.3),.1);tx=text('nc','NIGHTCLUB',4.0,.5,mat('neon',(1.,.5,.3),.4,emit=(1.,.30,.12),es=4.),.04);tx.matrix_world=T(0,-13.7,27.6)@rot('X',D90);bl=Swarm('mb',30,glow('mbb',(1,1,1),3.4,1.,attr=True),sub=2,col=True);bp=np.stack([np.linspace(-13.6,13.6,30),np.full(30,-13.5),np.full(30,25.5)],1);rv=Rev(old=True);lamp(5,-27,-14,34);light((0,-8,25),(0,-10,0),2600,6,(1.,.66,.34));pf=[Puffs('fg%d'%i,14,30+i,smoke('fog',(.45,.48,.62),.07,edge=1.6,lit=.12),7.) for i in range(2)]
    def fr(t):
        rv.set(a=1.6*t);w=.55+.45*np.sin(9*t+np.arange(30)*2.09);bl.set(bp,np.full(30,.42),col=np.stack([w,w*.72,w*.34],1));[p.set((-14+28*i,-18,0),1+.5*math.sin(t+i),(6*math.sin(t*.5),0,0),12,6,.5) for i,p in enumerate(pf)];u=S(5.25,6.98,t);look(lerp((-20,-86,9),(-3,-60,12),u),lerp((0,0,24),(0,0,19),u),42,t,.005,roll=lerp(.06,-.04,u))
    return fr
def E_():                                               # a nightclub caught fire
    club();q=[(-11,26,18.),(10.,33,20.),(-15,50,19.),(16,16,17.)];[palm(i,*p) for i,p in enumerate(q)];cl=mat('tcl',(.86,.83,.76),.75,bump=.2,bscale=3,bdist=.05)
    for i,(x,y) in enumerate(((-4.5,15),(5.5,20),(-3.5,33),(13,28),(-17,15),(4,46))):
        th=np.linspace(0,TAU,120,endpoint=False);z=np.linspace(0,1,24);v=np.array([[(x+(3.6+.25*math.sin(a*9)*(1-k)+.5*(1-k))*math.cos(a),y+(3.6+.25*math.sin(a*9)*(1-k)+.5*(1-k))*math.sin(a),7.6*k) for k in z] for a in th]);mesh('tc%d'%i,v,gridfaces(120,24,wrap=True),cl);lathe('tt%d'%i,[(0,7.62),(3.6,7.62)],cl,64).location=(x,y,0);lathe('tl%d'%i,[(0,7.6),(.75,7.6),(.35,8.),(.22,8.3),(.22,10.),(0,10.)],mat('brass',(.80,.50,.16),.25,metal=1.,coat=.3),32).location=(x,y,0);o=lathe('ts%d'%i,[(1.35,10.),(.75,12.)],mat('shd',(1.,.72,.40),.6,emit=(1.,.60,.24),es=2.2),40);o.location=(x,y,0);light((x,y,12.8),(x,y,0),160,1.2,(1.,.66,.34),'POINT')
    light((-14,-20,26),(0,30,6),9000,10,(1.,.60,.36));light((16,60,24),(0,30,6),9000,10,(.45,.50,1.));F=[light((-9,26,22),(0,30,5),1,4,(1.,.42,.08),'POINT'),light((6,34,24),(0,30,5),1,4,(1.,.42,.08),'POINT')];r=np.random.default_rng(4);B=[(-11+4.5*math.cos(a),26+4.5*math.sin(a),17.6) for a in np.linspace(0,TAU,8,endpoint=False)]+[(-11+3.2*i*math.cos(b),26+3.2*i*math.sin(b),25.) for i in range(1,8) for b in(.2,1.3,-.8,2.6)];t0=np.r_[8.34+.03*np.arange(8),8.55+.075*np.repeat(np.arange(1,8),4)];fl=Flames('fl',B,8.5,1.55,3,4);pf=[Puffs('ps%d'%i,16,40+i,smoke('smd',(.09,.07,.065),.72,edge=1.2,lit=.10),4.) for i in range(3)]
    def fr(t):
        k=np.array([S(a,a+.35,t) for a in t0]);fl.set(t,k+1e-4);e=float(k.mean())*(.85+.15*math.sin(23*t)*math.sin(11*t));F[0].data.energy=26000*e;F[1].data.energy=12000*e;[p.set((-11+8*i,28,25),max(t-8.6-.12*i,0),(6,4,-1),8,3.,1.) for i,p in enumerate(pf)];u=S(6.98,9.28,t);v=S(8.2,8.6,t);look(lerp(lerp((9,-6,13),(3,-3,12),u),(4.,-4,11),v),lerp(lerp((2,30,12.5),(0,30,14),u),(-4.5,27,18.5),v),lerp(34,38,v),t,.007,roll=lerp(.07,-.05,u))
    return fr
def F_():                                               # the main entrance was one revolving door
    club();sconce(0,-15);sconce(1,15);rv=Rev(old=True);pl=[palm(0,-20,9,17.),palm(1,20,8,17.5)];L=light((0,52,30),(0,0,8),16000,10,(1.,.40,.10));light((-18,40,26),(0,0,10),6000,10,(1.,.62,.38));bx('out',(-60,60),(-40,-39),(0,60),mat('outm',(.03,.05,.14),.8,emit=(.10,.16,.42),es=.8),.05);light((0,-22,16),(0,0,10),5000,8,(.42,.55,1.));pf=[Puffs('ps%d'%i,18,50+i,smoke('smd',(.09,.07,.065),.72,edge=1.2,lit=.10),4.2) for i in range(4)];n1=[tubes('gl%d'%k,[np.stack([11.3*np.cos(q),11.3*np.sin(q),0*q+22.6],1) for q in(np.linspace(0,TAU,90),)],[np.full(90,.24+.45*k)],glow('glo%d'%k,(1.,.80,.08),2.2 if not k else 1.,.95 if not k else .30),10) for k in(0,1)]
    for o in n1:o.visible_shadow=False
    def fr(t):
        a=t-9.28;rv.set(a=.4+.9*a);L.data.energy=20000*(.8+.2*math.sin(19*t)*math.sin(12*t));[p.set((-18+12*i,24,28),((a*.55+.25*i)%1)*2.4,(0,-10,0),9,2.5,.6) for i,p in enumerate(pf)];k=S(10.30,10.42,t);[show(t>10.3,o) for o in n1];setalpha(MC['glo0'],.95*k*(.7+.3*math.sin(10*t)));setalpha(MC['glo1'],.3*k);u=S(9.28,11.9,t);v=a/2.62;w=.6*u+.4*v;an=lerp(.55,-.20,w);d=lerp(58,37,w);look((d*math.sin(an),d*math.cos(an),lerp(17,13.5,w)),(0,0,lerp(13,12.2,w)),42,t,.007,roll=lerp(-.07,.05,w))
    return fr
def G_():                                               # everyone ran for it at once
    club();sconce(0,-15);sconce(1,15);rv=Rev(old=True);L=light((-4,66,34),(0,8,6),150000,14,(1.,.50,.18));light((0,-22,16),(0,0,10),5000,8,(.42,.55,1.));light((24,34,30),(0,10,8),26000,8,(1.,.7,.45));light((-26,24,28),(0,14,8),20000,8,(.65,.75,1.));bx('out',(-60,60),(-40,-39),(0,60),mat('outm',(.03,.05,.14),.8,emit=(.10,.16,.42),es=.8),.05)
    spec=[('male',(.035,.045,.09),0,30,0.),('female',(.45,.05,.07),-6.5,34,.2),('male',(.09,.075,.06),6.8,35,.45),('female',(.06,.20,.24),13,31,.7),('male',(.06,.06,.065),-13,40,.3),('female',(.50,.36,.10),2.5,43,.6),('male',(.05,.07,.05),-4.5,49,.85)];P=[Person('r%d'%i,sx,hair='short' if sx=='male' else 'flow',haircol=[(.05,.03,.02),(.16,.07,.03),(.03,.02,.02)][i%3],shirt=c,pants=(.035,.035,.05) if sx=='male' else (.045,.035,.045),sleeve='long',sub=1) for i,(sx,c,*_) in enumerate(spec)];r=np.random.default_rng(6);far=[]
    pf=[Puffs('ps%d'%i,18,60+i,smoke('smd',(.09,.07,.065),.70,edge=1.2,lit=.10),4.2) for i in range(4)];C=crowd('cr',2,NITE)
    def fr(t):
        a=t-11.9;rv.set(a=.9+1.2*a);C(np.array([[0,0,-50.],[0,0,-60]]));L.data.energy=150000*(.8+.2*math.sin(19*t)*math.sin(12*t));[p.set((-18+12*i,30,29),((a*.55+.25*i)%1)*2.4,(0,-10,0),9,2.5,.6) for i,p in enumerate(pf)]
        for i,(p,(_,_,x,y,ph)) in enumerate(zip(P,spec)):
            f=11.5*a+TAU*ph;y1=y-lerp(0,20,S(0,1.96,a)*.35+a/1.96*.65);x1=lerp(x,x*.52,a/1.96);z=.55*abs(math.cos(f));s=math.sin(f);rz=math.atan2(-(x*.48),20)*-1.;h={}
            for sd,sg,q in(('R',-1,s),('L',1,-s)):h[sd]=dict(at=(x1+sg*2.5,y1-1.7*q-.4,z+10.6+1.2*q),x=(-sg*.25,-.75,.45+.4*q),z=(sg*1,0,.2),pole=(sg*.35,1.,-.3),curl=(.7,.75,.8,.85),thumb=(.5,.4))
            p.act({**walk(f,1.65),'spine03':((1,0,0),13)},(x1,y1,z),rz,h)
        u=S(11.9,13.86,t);v=a/1.96;look(lerp((8,72,23),(-5,62,21.5),.5*u+.5*v),lerp((0,14,9),(0,6,10),u),42,t,.011,roll=lerp(.08,-.07,u))
    return fr
def topview(old,floor=(.13,.10,.10),wall=(.30,.10,.08),out=(.05,.07,.15)):
    """the door seen from above, without its roof: the crowd comes from the bottom of the picture (+y), the street is at the top"""
    plane(floor,mat('tf',rough=.5,coat=.3,attr=True),size=120,n=300,paintf=lambda X,Y,C:mix(mix(C,np.asarray(floor)*1.35,((np.floor(X/4)+np.floor(Y/4))%2)),out,sm(.3,-.3,Y)));wallrow('tw',[(-60,-10.9),(10.9,60)],mat('twl',wall,.6),(0,14));return Rev(old=old,H=14.,canopy=False)
def packed(n,seed=1,r0=3.2,y0=0.):
    """places in a tight crowd around the inside opening, nearest first"""
    r=np.random.default_rng(seed);P=[]
    for j in range(14):
        for i in range(-9,10):P.append(((i+.5*(j%2))*4.9,11.2+j*4.3))
    P=np.array(P)+r.normal(0,.35,(len(P),2));k=np.argsort(np.hypot(P[:,0]*.80,P[:,1]));return P[k][:n]
def H_():                                               # the crowd pressed on both sides and it jammed
    world(top=(.16,.10,.10),low=(.05,.03,.04),k=.35);rv=topview(True);light((-20,20,50),(0,4,0),20000,14,(1.,.82,.66));L=light((6,60,30),(0,6,0),26000,10,(1.,.42,.12));light((0,-34,24),(0,0,0),7000,12,(.45,.6,1.));N=54;In=np.array([(-3.2,3.4),(3.2,3.4),(-6.6,5.2),(6.6,5.2),(-2.9,8.2),(2.9,8.2)]);Q=np.r_[In,packed(N-6,2,y0=0)];C=crowd('cr',N,NITE,1.55);r=np.random.default_rng(3);ph=r.uniform(0,6,N);d0=np.hypot(Q[:,0],Q[:,1]);t0=13.55+.012*d0+r.uniform(0,.12,N);S0=Q+np.stack([Q[:,0]*.35,16+.45*d0],1);X=[extrude('xx%d'%i,[[(-5.2,-.75),(5.2,-.75),(5.2,.75),(-5.2,.75)]],.7,mat('xred',(.95,.03,.02),.35,coat=.5,emit=(1.,.03,.02),es=.7),.12) for i in(0,1)]
    def fr(t):
        q=np.array([S(a,a+1.0,t) for a in t0]);J=S(15.9,16.3,t);P=S0+(Q-S0)*q[:,None];push=.5+.5*np.sin(9*t+ph);P=P-np.stack([0*ph,(.35+.35*J)*push],1)*q[:,None];w=np.full(N,1.)*(q>.9);C(np.c_[P,.28*np.abs(np.sin(10*t+ph))*(1-q)],lean=.16*q+.06*push*q,dr=np.tile([[0,-1.]],(N,1)));a=lerp(-.95,0.,S(13.86,14.7,t))+.05*math.sin(14*t)*S(14.6,15,t)*(1-J)+.008*math.sin(41*t)*J;rv.set(a=a);L.data.energy=26000*(.8+.2*math.sin(19*t)*math.sin(12*t))
        for i,sg in enumerate((-1,1)):
            k=spring(14.95+.35*i,t,.4,11);y=lerp(8.5,5.2,.5+.5*math.sin(7*t))
            v=np.array([(-.8,3.6,0),(.8,3.6,0),(.8,0,0),(2.,0,0),(0,-3.,0),(-2.,0,0),(-.8,0,0)])*k*1.0+[sg*5.,y,13.];o=mesh('ya%d'%i,v,[(0,1,2),(0,2,6),(5,3,4)],glow('yarr',(1.,.78,.06),1.5),smooth=False);o.visible_shadow=False;show(t>14.95+.35*i,o)
        kx=spring(16.24,t,.5,12);[(setattr(o,'matrix_world',T(0,0,16.5+14*(1-S(16.2,16.36,t)))@rot('Z',(.785 if i else -.785))@Matrix.Scale(max(kx,.001)*1.15,4)),show(t>16.22,o)) for i,o in enumerate(X)];u=S(13.86,17.1,t);v=(t-13.86)/3.24;j=shake(t,((16.34,1.),),.5);look(lerp((8,42,60),(-5,30,52),.5*u+.5*v)+V3(j,0,j),lerp((0,9,0),(0,4.5,3),u),40,t,.006,roll=lerp(-.09,.06,.5*u+.5*v))
    return fr
def I_():                                               # nearly five hundred people died that night: 492 candles
    world(top=(.012,.016,.045),low=(.004,.005,.012),k=.25);N=492;r=np.random.default_rng(9);P=[]
    for j in range(24):
        for i in range(21):P.append(((i-10+.5*(j%2))*3.6,j*4.4))
    P=np.array(P)[:N]+r.normal(0,.35,(N,2));H=r.uniform(1.7,3.3,N);v=[];f=[];n=20;pr=[(.62,0),(.62,.9),(.56,1.),(.40,.94),(0,.92)];v=np.array([[(a*math.cos(q),a*math.sin(q),z) for a,z in pr] for q in np.linspace(0,TAU,n,endpoint=False)]).reshape(-1,3);f=[tuple(q[:3]) for q in gridfaces(n,5,wrap=True)]+[(q[0],q[2],q[3]) for q in gridfaces(n,5,wrap=True)];w=Swarm('wax',N,mat('wax',(.93,.80,.62),.45,coat=.3,emit=(1.,.42,.12),es=.16),v,f);w.set(np.c_[P,0*H],np.stack([0*H+1,0*H+1,H],1));fv,ff=ico(3);z=fv[:,2];fv=fv*np.stack([np.where(z>0,1-z*.9,1)]*2+[np.where(z>0,2.3,.9)],1);fl=Swarm('cfl',N,glow('cfm',(1.,.62,.16),4.2,.95,edge=.5),fv,ff);ha=Swarm('cha',N,glow('chm',(1.,.46,.12),.55,.20,edge=2.2),sub=3)
    for o in(fl.o,ha.o):o.visible_shadow=False
    plane((.020,.018,.026),mat('bk',rough=.18,coat=.8,attr=True),size=150,n=60);[light((x,y,9),(x,y,0),1500,10,(1.,.56,.24)) for x in(-26,0,26) for y in(8,38,70,98)];light((-10,-20,14),(0,2,2),900,6,(.6,.7,1.));ph=r.uniform(0,6,N)
    def fr(t):
        k=.86+.10*np.sin(11*t+ph)+.06*np.sin(23*t+ph*2);dx=.10*np.sin(5*t+ph);T_=np.stack([P[:,0]+dx*.5,P[:,1],H*.95+.62],1);fl.set(T_,np.stack([.26*k,.26*k,.34*k],1));ha.set(T_+[0,0,.35],1.9*k);u=S(17.1,19.2,t);v=(t-17.1)/2.24;w_=.7*u+.3*v;look(lerp((.8,-9.,4.6),(0,-26,33),w_),lerp((0,3,2.6),(0,36,0),w_),lerp(42,34,w_),t,.004,roll=lerp(-.04,.03,u))
    return fr
def dashed(a,b,n=20): u=np.linspace(0,1,n)[:,None];return np.asarray(a,float)*(1-u)+np.asarray(b,float)*u
def J_():                                               # so the rules changed: a normal door is drawn into the plan
    world(top=(.10,.25,.55),low=(.03,.08,.22),k=.8);X,Y=np.meshgrid(np.linspace(-34,34,700),np.linspace(-30,34,660),indexing='ij');g=lambda s,w:np.maximum(sm(w,w*.4,np.abs((X+s/2)%s-s/2)),sm(w,w*.4,np.abs((Y+s/2)%s-s/2)));C=mix(np.broadcast_to(V3(.012,.085,.30),X.shape+(3,)),[.05,.19,.48],.45*g(1.6,.06)+.35*g(8.,.10));Z=.12*(fbm(X*.12+3,Y*.12+3,4)-.5)+1.6*np.clip((np.abs(X)-27)/9,0,1)**2;mesh('bp',np.stack([X,Y,Z],-1),gridfaces(700,660),mat('bpm',rough=.6,attr=True),C);light((-22,-24,40),(0,0,0),24000,12);light((26,14,22),(0,0,0),8000,12,(.8,.9,1));W=glow('wln',(.88,.95,1.),1.25,.96);G=glow('yln',(1.,.80,.08),1.8,.98);R=10.;a=lambda a0,a1,r=R,n=60:np.stack([r*np.cos(np.linspace(a0,a1,n)),r*np.sin(np.linspace(a0,a1,n)),np.full(n,.25)],1);pn=mat('pen',(.95,.62,.05),.35,coat=.6);pc=[lathe('pc0',[(0,0),(.16,.25),(.95,2.6)],mat('pcw',(.80,.60,.38),.6),32),lathe('pc1',[(.95,2.6),(1.05,2.8),(1.05,20),(0,20)],pn,6),lathe('pc2',[(0,-.02),(.17,.27),(.30,.62)],mat('pcg',(.05,.05,.06),.4),24)]
    def part(P,k): n=len(P);q=np.linspace(0,max(k,1e-3)*(n-1),n);i=np.minimum(q.astype(int),n-2);return P[i]+(P[i+1]-P[i])*(q-i)[:,None]
    def fr(t):
        z=.25;sp=lambda t0,t1:S(t0,t1,t);q0=.35*math.sin(t*1.2);L=[(a(-D90/2,D90/2),.0),(a(math.pi-D90/2,math.pi+D90/2),.0)]+[(dashed((0,0,z),(R*math.cos(q0+i*D90)*.97,R*math.sin(q0+i*D90)*.97,z)),.0) for i in range(4)]+[(dashed((-30,0,z),(-10,0,z)),0),(dashed((10,0,z),(12.6,0,z)),0),(dashed((22.4,0,z),(30,0,z)),0)];o=tubes('wl',[p for p,_ in L[:2]],[np.full(60,.24)]*2,W,8);tubes('wl2',[p for p,_ in L[2:]],[np.full(20,.24)]*7,W,8)
        Dn=[dashed((12.6,0,z),(12.6,-9.6,z),60),np.stack([12.6+9.6*np.sin(np.linspace(0,D90,60)),-9.6*np.cos(np.linspace(0,D90,60)),np.full(60,z)],1)];k0,k1=sp(19.86,20.12),sp(20.12,20.46);o1=tubes('yl',[part(Dn[0],k0),part(Dn[1],k1)],[np.full(60,.34),np.full(60,.24 if k1>0 else 1e-4)],G,8);show(t>19.86,o1);tip=(part(Dn[0],k0) if k1<=0 else part(Dn[1],k1))[-1];tip=np.asarray(lerp(tuple(Dn[0][0]+V3(9,-9,12)),tuple(tip),S(19.36,19.84,t)))+V3(6,-4,9)*S(20.55,21.0,t);M=T(*tip)@rot('Z',.5+.06*math.sin(20*t))@rot('Y',.62);[setattr(p,'matrix_world',M) for p in pc];show(True,*pc);u=S(19.34,21.08,t);look(lerp((-3,-36,74),(9,-33,64),u),lerp((4,-1,0),(7.5,-2.,0),u),42,t,.005,roll=lerp(-.10,.06,u))
    return fr
def K_():                                               # now every revolving door needs a normal one beside it
    world(top=(.30,.62,.92),low=(.75,.85,.92));[light((x-20,-44,40),(x,0,8),26000,14,(1,.96,.88)) for x in(0,64,128)];light((60,-60,24),(60,0,10),16000,30,(1,.9,.8));pave(size=190);X=[0,68,136];col=[(.62,.52,.40),(.56,.24,.16),(.32,.46,.56)];rv=[];sd=[];dc=[(.06,.42,.34),(.80,.52,.06),(.72,.10,.08)]
    bx('hb',(-80,240),(46,47),(0,40),mat('hbk',(.90,.66,.40),.8,emit=(.90,.66,.40),es=.45),.05);bx('hc',(-80,240),(1.2,47),(29,30),mat('hcl',(.85,.82,.76),.8,emit=(1,.9,.75),es=.35),.05)
    for i,x in enumerate(X):modern(x,n='m%d'%i,col=col[i],w=(-34,34));rv.append(Rev('rv%d'%i));sd.append(Side('sd%d'%i,col=dc[i]));bx('blk%d'%i,(x+11.7,x+23.5),(.95,1.15),(0,23),mat('blkm%d'%i,tuple(np.array(col[i])*.9),.75),.03)
    TS=[23.10,23.62,24.14];B=[bpy.data.objects['blk%d'%i] for i in range(3)];pf=[Puffs('du%d'%i,16,70+i,smoke('dus2',(.50,.46,.40),.35,edge=1.4,lit=.05),2.6) for i in range(3)]
    def fr(t):
        for i,x in enumerate(X):
            rv[i].set(T(x,0,0),1.5*t+i);a=t-TS[i];h=0. if a>=0 else 1;z=(1-S(TS[i]-.22,TS[i],t)**1.8)*44+(1.4*math.exp(-9*a)*abs(math.sin(17*a)) if a>0 else 0);sd[i].set(T(x+17.6,-.3,z),.75*S(TS[i]+.2,TS[i]+.6,t));sd[i].visible(t>TS[i]-.22);show(a<0,B[i]);pf[i].set((x+17.6,-2,.5),max(a,0),(0,-3,0),6,.8,1.)
        u=S(21.08,23.0,t);v=S(23.2,24.75,t);x=lerp(lerp(2,8,u),144,v);j=shake(t,[(q,1.) for q in TS],.45);look(V3(x+lerp(-12,3,u)*(1-v)-5*math.sin(v*math.pi),-60-13*math.sin(v*math.pi),15)+V3(j,0,j),(x+1+4*math.sin(v*math.pi),0,14.5),43,t,.006,roll=.06*math.sin(v*TAU)+lerp(-.03,.02,u))
    return fr
def M_():                                               # modern ones hide a second trick: the joint at the top lets go
    world(top=(.42,.66,.88),low=(.16,.30,.46));light((-14,-18,44),(0,0,20),4200,6);light((16,-12,30),(0,0,20),2600,6,(1,.85,.7));light((4,18,36),(0,0,20),4800,6,(.7,.85,1));rv=Rev(H=22.,canopy=False);fl=plane((.30,.42,.55),mat('mf',rough=.4,coat=.4,attr=True),size=60,n=60);st=mat('chr',(.72,.75,.80),.16,metal=1.,coat=.5);dk=mat('dkst',(.05,.06,.075),.35,metal=.5,coat=.5);ye=mat('ylp',(1.,.62,.02),.3,coat=.5,emit=(1.,.55,.02),es=.1);hb=[lathe('hb0',[(0,24.6),(1.5,24.6),(1.7,24.4),(1.7,22.3),(0,22.3)],st,96),lathe('hb1',[(1.7,23.9),(1.95,23.8),(1.95,23.4),(1.7,23.3)],dk,96)];A=[]
    for i in range(4):
        P=[];q=[bx('ab%d'%i,(1.6,6.4),(-.62,.62),(22.2,23.1),st,.18),lathe('ap%d'%i,[(0,23.0),(.62,23.0),(.62,24.),(.48,24.2),(0,24.2)],ye,40),bx('ac%d'%i,(4.4,5.6),(-.95,.95),(21.6,23.5),dk,.15)];q[1].matrix_world=T(2.7,0,0);h=np.linspace(0,TAU*5,220);q.append(tubes('as%d'%i,[np.stack([3.4+h/(TAU*5)*1.9,.42*np.cos(h),23.55+.42*np.sin(h)],1)],[np.full(220,.085)],ye,8));A.append([(o,o.matrix_world.copy()) for o in q])
    rg=lathe('trk',[(3.2+.10*math.cos(q),24.6+.10*math.sin(q)) for q in np.linspace(0,TAU,9)],glow('trkm',(1.,.80,.08),2.2,.95),96);rg.visible_shadow=False
    def fr(t):
        k=S(26.2,26.32,t);a=.55*(t-24.9)+.4;w=.20*math.sin(16*(t-26.3))*math.exp(-3.2*max(t-26.3,0))*(t>26.3);jg=(w,-w,w,-w);rv.set(a=a,jig=jg);[setattr(o,'matrix_world',rot('Z',a+i*D90+jg[i])@b) for i,P in enumerate(A) for o,b in P];MC['ylp'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.05+.75*k*(.7+.3*math.sin(14*t));q=S(26.25,26.85,t);rg.matrix_world=Matrix.Diagonal((1+1.6*q,1+1.6*q,1,1));show(26.25<t<26.88,rg);setalpha(MC['trkm'],.95*(1-q));u=S(24.9,26.9,t);v=(t-24.9)/2.;an=lerp(-.9,.35,.6*u+.4*v);d=lerp(27,13.5,u);look((d*math.sin(an),-d*math.cos(an),lerp(38,31.5,u)),(0,0,lerp(17.5,22.6,u)),42,t,.006,roll=lerp(.12,-.06,u))
    return fr
def bright(): world(top=(.36,.66,.94),low=(.70,.84,.94));light((-24,-26,46),(0,0,4),26000,13,(1,.96,.88));light((26,-18,24),(0,0,4),9000,14,(1,.88,.74));light((0,36,34),(0,0,4),14000,14,(.85,.93,1))
def N_():                                               # if a crowd pushes too hard
    bright();rv=topview(False,(.62,.52,.42),(.82,.78,.70),(.50,.50,.50));N=34;In=np.array([(0,3.2),(-3.4,6.4),(3.4,6.4),(0,8.3)]);Q=np.r_[In,packed(N-4,5)];C=crowd('cd',N,DAYC,1.55);r=np.random.default_rng(3);ph=r.uniform(0,6,N);d0=np.hypot(Q[:,0],Q[:,1]);t0=26.55+.014*d0+r.uniform(0,.12,N);S0=Q+np.stack([Q[:,0]*.3,13+.4*d0],1)
    def fr(t):
        q=np.array([S(a,a+.95,t) for a in t0]);P=S0+(Q-S0)*q[:,None];J=S(27.5,28.9,t);push=.5+.5*np.sin(11*t+ph);P=P-np.stack([0*ph,(.3+.5*J)*push],1)*q[:,None];C(np.c_[P,.3*np.abs(np.sin(10*t+ph))*(1-q)],lean=(.14+.14*J)*q+.05*push,dr=np.tile([[0,-1.]],(N,1)));w=.05*J*math.sin(38*t);b=.10*J;rv.set(a=D90/2,jig=(-b+w,b+w,b*.6-w,-b*.6-w));u=S(26.9,29.02,t);v=(t-26.9)/2.12;look(lerp((-36,22,46),(-21,-28,46),.6*u+.4*v),lerp((0,6.5,4),(0,3.,5),u),42,t,.006+.006*J,roll=lerp(.08,-.05,u))
    return fr
def O_():                                               # the wings fold flat and let everyone out
    bright();rv=topview(False,(.62,.52,.42),(.82,.78,.70),(.50,.50,.50));N=46;In=np.array([(0,3.2),(-3.4,6.4),(3.4,6.4),(0,8.3)]);Q=np.r_[In,packed(N-4,5)];C=crowd('cd',N,DAYC,1.55);r=np.random.default_rng(3);ph=r.uniform(0,6,N);sd=np.where(np.abs(Q[:,0])>.5,np.sign(Q[:,0]),np.where(np.arange(N)%2,1,-1));rk=np.zeros(N)
    for g in(-1,1):i=np.where(sd==g)[0];rk[i[np.argsort(np.hypot(Q[i,0]*.8,Q[i,1]))]]=np.arange(len(i))
    ts=29.50+.088*rk;fan=r.uniform(-1,1,N);tk=[tubes('lk%d'%i,[np.array([(sg*4.6,9,.4),(sg*4.6,0,.4),(sg*4.8,-9,.4),(sg*7,-20,.4)])],[np.full(4,.3)],glow('lkm',(.25,1.,.35),1.4,.6),8) for i,sg in enumerate((-1,1))];[show(False,o) for o in tk]
    def fr(t):
        F=S(29.12,29.52,t);w=.05*math.sin(38*t)*(1-S(29.05,29.15,t));rv.set(a=D90/2,fold=F+.05*math.sin(20*(t-29.52))*math.exp(-6*max(t-29.52,0))*(t>29.52)*0,jig=(w,w,-w,-w));P=[];Ln=[];Dr=[]
        for i in range(N):
            s=max(t-ts[i],0)*25.;x0,y0=Q[i];y0-=.4*(.5+.5*math.sin(11*t+ph[i]))*(s<=0);d1=math.hypot(x0-sd[i]*4.7,y0-8.6)
            if s<d1:k=s/max(d1,1e-6);p=(lerp(x0,sd[i]*4.7,k),lerp(y0,8.6,k));dr=(sd[i]*4.7-x0,8.6-y0)
            elif s<d1+17.4:p=(sd[i]*4.7,8.6-(s-d1));dr=(0,-1)
            else:e=s-d1-17.4;p=(sd[i]*4.7+e*(.35*sd[i]+.38*fan[i]),-8.8-e*.92);dr=(.35*sd[i]+.38*fan[i],-.92)
            n=math.hypot(*dr)+1e-9;mv=s>0;P.append((p[0],p[1],.95*abs(math.sin(12*t+ph[i])) if mv else 0));Ln.append(.20);Dr.append((dr[0]/n,dr[1]/n) if mv else (0,-1.))
        C(np.array(P),lean=Ln,dr=Dr);u=S(29.02,31.75,t);v=(t-29.02)/2.73;look(lerp((-10,-40,44),(9,-50,37),.6*u+.4*v),lerp((0,1.5,4),(0,-7,3),u),42,t,.006,roll=lerp(-.07,.05,u))
    return fr
def hop():
    """press of the ending: a little figure hops in, jumps on the button and lands behind it"""
    o=pawn('hop',mat('hopm',(.95,.58,.04),.3,coat=.6));k=.62
    def f(t,B):
        a=t-B.T;n=3;st=.40;A=a+n*st
        if A<0:x,y,h=5.4,4.2,0.
        elif a<0:i=int(A/st);q=(A/st)%1;p=[(5.4,4.2),(4.6,3.5),(3.4,2.9),(0.,.0)];x,y=lerp(p[i],p[i+1],q);h=(1.1 if i<2 else 3.4)*4*q*(1-q)
        elif a<.16:x,y,h=0,0,B.h(t)
        else:q=min((a-.16)/.5,1);x,y=0,3.3*q;h=2.6*4*q*(1-q)+(.55*abs(math.sin(6.5*(a-.66))) if q>=1 else 0)
        ld=max(a,0) if a<.2 else 9;sq=1-.25*math.exp(-9*ld);z=nrm(B.n);u_=nrm(np.cross(B.y,z));o.matrix_world=follow.frame3(u_,np.cross(z,u_),z,B.at(h-(.5 if (a<0 and A/st<n-.5) else 0),x,y),1.)@rot('Z',3*max(a-.16,0))@Matrix.Diagonal((k*(2-sq)**.5,k*(2-sq)**.5,k*sq,1))
    return f
if __name__=='__main__':
    import follow;END=35.75;Z_=lambda:follow.ending(31.75,34.15,END,hop,top=(.30,.62,.88),low=(.05,.30,.62))
    run({**dict(zip('ABCDEFGHIJKMNO',(A_,B_,C_,D_,E_,F_,G_,H_,I_,J_,K_,M_,N_,O_))),'Z':Z_},CUT+[END],exposure=-.05)
