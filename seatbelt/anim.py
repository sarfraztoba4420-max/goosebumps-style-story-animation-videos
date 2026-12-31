"""Reel: how a seat belt knows when to lock. 1 unit = 1 cm; the car drives towards -y, the driver sits at x=0, the belt reel is inside the pillar at x=32, y=22, z=32. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
from functools import partial
Rail=partial(Rail,keep=.4)                                                      # shorter swings in and out, so that no frame shows only the background
from mathutils.bvhtree import BVHTree
T=23.08;CUT=[0,2.40,4.56,7.30,9.46,12.50,14.24,17.10,20.50,21.90,T]
HE=dict(sex='male',hair='short',haircol=(.16,.07,.025),shirt=(.90,.36,.03),pants=(.07,.12,.28),shoes=(.8,.8,.8),tone=(.70,.40,.26),eye=(.10,.22,.30),sleeve='long',fineeye=True)
C0=V3(32,22,34);DR=V3(31,20,109);PF=Matrix(((0,0,-1,C0[0]),(-1,0,0,C0[1]),(0,1,0,C0[2]),(0,0,0,1)))  # shape x = forward, shape y = up, shape z = towards the seat
def W3(u,v,w): return np.array(PF@Vector((u,v,w)))
def ribbon(name,P,W,ph=0.,w=2.35,th=.16):
    """seat belt along a path; W: width direction for each point; ph moves the weave"""
    P=np.asarray(P,float);t=nrm_(np.gradient(P,axis=0));W=np.asarray(W,float);W=nrm_(W-t*(W*t).sum(1)[:,None]);N=np.cross(t,W);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=np.array([-1,-.86,-.72,-.4,0,.4,.72,.86,1.]);n=len(P);A=P[:,None]+W[:,None]*(k*w)[None,:,None];V=np.concatenate([A+N[:,None]*th,A-N[:,None]*th]);f=gridfaces(n,9);e=[];q=n*9
    for i in range(n-1):e+=[[i*9,(i+1)*9,q+(i+1)*9,q+i*9],[i*9+8,q+i*9+8,q+(i+1)*9+8,(i+1)*9+8]]
    for i in(0,n-1):e.append([i*9+j for j in range(9)]+[q+i*9+j for j in range(8,-1,-1)])
    S_=s[:,None]-ph;wv=.5+.5*np.sin(S_*TAU/1.5+k[None]*3);C=np.empty((n,9,3));C[:]=V3(.030,.034,.050);C+=wv[...,None]*V3(.03,.033,.045);C[:,[1,7]]=V3(.50,.52,.58);m=(np.mod(S_[:,0],9.)<.75);C[m]=V3(.42,.44,.50);C=C.reshape(-1,3)
    return sharp(mesh(name,V.reshape(-1,3),f[:,::-1].tolist()+(f+q).tolist()+e,mat('belt',rough=.55,coat=.25,attr=True),np.concatenate([C,C])),40)
def nrm_(v): return v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]
NI=18;NO=24;TIP=math.radians(48.3)
def saw(n,a_,b_,inn):
    """toothed ring outline"""
    P=[]
    for k in range(n):
        a0=TAU*k/n;w=TAU/n
        for f in(0,.5,.999):r=lerp(a_,b_,f/.999);P.append((r*math.cos(a0+f*w),r*math.sin(a0+f*w)))
    return P
circ=lambda r,n=72,c=(0,0):[(c[0]+r*math.cos(TAU*i/n),c[1]+r*math.sin(TAU*i/n)) for i in range(n)]
class Reel:
    """the belt reel with both locks. Belt pulled out = the reel turns left round"""
    def __init__(s):
        st=mat('stl',(.62,.65,.70),.28,metal=.75,coat=.3);dk=mat('dkm',(.05,.06,.08),.4,metal=.4,coat=.4);go=mat('gold',(1.,.62,.10),.25,metal=.55,coat=.6);bl=mat('blu',(.03,.28,.78),.28,coat=.9);re=mat('redw',(.92,.045,.03),.25,coat=.9);bk=mat('blk',(.10,.105,.13),.6,coat=.3)
        def pl(n,L,z,d,m,b=.06):o=extrude(n,L,d,m,b);o.data.transform(Matrix.Translation((0,0,z)));o.data.update();return o
        s.f=group('rf',[pl('hb',[[(-8,-13),(9.6,-13),(9.6,8),(7,10),(-6,10),(-8,8)]],-7.6,.6,dk,.15),pl('hr',[circ(5.75,90),saw(NI,4.15,4.8,1)],.55,.8,st,.05),pl('hs1',[[(-1.1,5.5),(1.1,5.5),(1.1,10),(-1.1,10)]],.55,.7,st),pl('hs2',[[(-1.1,9.2),(1.1,9.2),(1.1,10),(-1.1,10)]],-3.3,7.,st)])
        o=pl('rol',[circ(4.5,80)],-3.7,4.6,bk,.1);cl=pl('fl2',[circ(5.3,80)],-6.3,.35,st,.05)
        R=[o,cl,pl('rat',[saw(NO,5.4,6.35,0)],-.55,.6,go,.05),pl('dsc',[circ(3.75,80)],.15,.4,bl,.08),pl('hub',[circ(1.05,40)],.75,1.0,st,.12)]+[pl('sp%d'%i,[circ(.34,24,(1.75*math.cos(a),1.75*math.sin(a)))],.42,.3,st,.05) for i,a in enumerate((2.4,3.5,4.6))]
        t=np.linspace(0,TAU,40);R.append(tubes('spr',[np.stack([1.95+.05*t/6+.22*np.cos(t*5),.9+1.0*t/TAU*1.,.55+.22*np.sin(t*5)],1)],[np.full(40,.05)],st,8));s.r=group('rr',R)
        # the weight: heavy end, pin and a tooth that catches the ring
        p=[(-.42,-.35),(.30,-.42),(.52,.1),(.42,1.0),(.36,2.0),(.10,2.75),(.05,3.42),(-.32,3.52),(-1.12,3.18),(-1.62,2.30),(-1.55,1.35),(-.95,.55)];s.w=group('rw',[pl('wt',[p],.85,.75,re,.14),pl('wp',[circ(.30,30)],1.0,.9,st,.08)]);s.w.parent=s.r
        s.lv=group('rl',[pl('lv',[[(.55,-.45),(.55,.5),(-.4,.45),(-6.0,.30),(-6.45,1.35),(-6.85,1.75),(-7.05,1.65),(-7.05,-.05),(-5.5,-.42),(-2.0,-.42)]],-.55,.9,re,.12),pl('lp',[circ(.38,30)],-.55,1.5,st,.08)]);a=np.linspace(math.radians(200),math.radians(340),30);cup=[(4.+2.9*math.cos(q)-.9,-7.9+2.9*math.sin(q)+.0) for q in a];s.cu=pl('cup',[cup+[(6.6,-9.1),(6.6,-12.2),(-.4,-12.2),(-.4,-9.1)]],-.75,2.4,bl,.12);s.cu.parent=s.f
        s.b=ball('bal',(0,0,0),1.28,mat('chrb',(.92,.94,.97),.06,metal=1.),5)
        for o in(s.f,s.r):o.matrix_world=PF
    def set(s,th=0.,w=0.,k=0.,j=0.):
        """th: turn, w: weight out 0..1, k: ball rolled forward 0..1"""
        s.r.matrix_world=PF@RZ(th);s.w.matrix_basis=TR(2.6,0,0)@RZ(-math.radians(26)*w);s.lv.matrix_world=PF@TR(7.1,-7.75,0)@RZ(-math.radians(9.)*k);a=.52*k;c=V3(3.1+1.62*math.sin(a*1.25),-7.9-1.62*math.cos(a*1.25)+.10,-.35);s.b.matrix_world=PF@TR(*(c+V3(j,abs(j)*.2,0)))@RZ(-1.5*k)
def lockth(th,n,at):
    """the next turn (>= th) where a tooth face is at angle at"""
    w=TAU/n;q=(at-th)%w;return th+q
class Cabin:
    def __init__(s,seat=True,panel=True,dash=True,k=1.):
        world(top=(.50,.72,.92),low=(.25,.28,.32),k=.75*k);tr=mat('trim',(.74,.62,.46),.6,coat=.12,bump=.15,bscale=3,bdist=.03);dk=mat('dkt',(.075,.085,.11),.5,coat=.2,bump=.15,bscale=3,bdist=.03);se=mat('seat',(.62,.30,.13),.42,coat=.35,bump=.25,bscale=1.2,bdist=.04);me=mat('bdm',(.10,.22,.42),.4,metal=.3,coat=.5)
        bx('flr',(-90,46),(-110,120),(-2,2),dk,0);bx('rof',(-90,46),(-34,130),(141,146),tr,2);[bx('dor%d'%i,(41,47),(a,b),(2,78),tr,2.) for i,(a,b) in enumerate(((-90,6),(38,120)))];bx('arm',(35,42),(-46,-4),(54,60),dk,2.);bx('sil',(40,48),(-90,120),(77,81),dk,1.4)
        bx('pi0',(36,46),(8,38),(57,142),tr,2.);bx('pi1',(39.8,46),(6,40),(2,58),me,.3);s.pn=group('pnl',[bx('pn',(28.4,29.4),(8,38),(14,56),tr,.45),bx('pt',(28.4,38),(8,38),(55.4,56.4),tr,.4),bx('pslt',(29.8,37),(16.2,18.6),(56.2,56.7),dk,.1)]);show(panel,*s.pn.children)
        bx('hw',(-92,-88),(-110,120),(2,80),tr,1);bx('rw',(-90,46),(118,122),(2,92),dk,2);bx('bs',(-84,40),(78,116),(18,46),se,6.);bx('bb',(-84,40),(100,118),(40,98),se,6.)
        s.sun=light((-120,-190,190),(0,0,90),430000*k,70,(1,.95,.86));light((-60,-60,120),(10,0,80),30000*k,50,(1,.93,.84));light((30,-10,136),(20,20,40),16000*k,20,(.9,.95,1))
        ring=lathe('dri',[(1.0,-.5),(1.9,-.5),(2.1,0),(1.9,.5),(1.0,.5),(1.0,-.5)],mat('stl',(.62,.65,.70),.28,metal=.75,coat=.3),40);ring.matrix_world=TR(*(DR+V3(3.2,0,0)))@RY(math.pi/2)@Matrix.Diagonal((1.,2.,1.,1));bx('drb',(33.6,36.4),(17,23),(107,116),dk,1.)
        if seat:s.seat(0,se,dk)
        s.seat(-62,se,dk,'p')
        if dash:
            bx('dsh',(-88,44),(-104,-64),(54,82-DROP),dk,7.);bx('ds2',(-88,44),(-100,-66),(30,60),tr,4.);M=TR(0,-47,74)@RX(math.radians(-62));t=np.linspace(0,TAU,72,endpoint=False);g=[tubes('stw',[np.stack([18*np.cos(np.linspace(0,TAU,80)),18*np.sin(np.linspace(0,TAU,80)),0*np.linspace(0,1,80)],1)],[np.full(80,1.45)],dk,16),lathe('sth',[(0,1.2),(5,1.0),(6.2,0),(5.5,-3),(0,-3)],dk,48)]+[tubes('sts%d'%i,[np.stack([np.linspace(4,17.5,8)*math.cos(a),np.linspace(4,17.5,8)*math.sin(a),0*np.linspace(0,1,8)],1)],[np.full(8,1.)],dk,10) for i,a in enumerate((0,math.pi,-math.pi/2))];s.wh=group('whl',g);s.wh.matrix_world=M
    def seat(s,x,se,dk,n=''):
        bx('sc'+n,(x-26,x+26),(-34,20),(24,43),se,6.);b=bx('sb'+n,(-25,25),(-7,7),(0,70),se,6.);b.matrix_world=TR(x,22,40)@RX(-.20)@TR(0,0,35);h=bx('hr'+n,(-14,14),(-5,5),(0,20),se,4.5);h.matrix_world=TR(x,38,112)@RX(-.16)@TR(0,0,10);tubes('hp'+n,[np.array([(x+q*6,35.5,104),(x+q*6,38,114.)]) for q in(-1,1)],[np.full(2,.7)]*2,mat('stl',(.62,.65,.70),.28,metal=.75,coat=.3),10);bx('sx'+n,(x-22,x+22),(-30,22),(4,24),dk,2.)
PZ=-51.;DROP=0
def him(p,t,lean=0.,look_=(0,0),hands=None,gaze=(0,-1,0),jaw=0.,y=4.,head=0.,side=0.,**m):
    """seated driver"""
    P=legs((80+lean,80+lean),(66,66),7,8);P.update({'neck01':[(X,look_[1]*.4+head*.5),(Z,look_[0]*.45)],'head':[(X,look_[1]*.6+head*.5),(Z,look_[0]*.55)],'spine05':[(X,4+.8*math.sin(2.1*t)+lean*.35),(Y,side)]});P,e=p.mood(P=P,**m)
    if jaw:P['jaw']=(X,jaw)
    q=math.radians(lean*.65-9);M=TR(0,y,46)@RX(q)@TR(0,0,-46)@TR(0,0,PZ)@Matrix.Scale(10,4);return posed(p,P,M,hands,gaze=gaze,extra=e)
def rest(l=1,r=1):
    """hands on the wheel"""
    H={}
    for sd,q,on in(('L',1,l),('R',-1,r)):
        if on:H[sd]=dict(at=(q*17,-39,82),x=(-.2*q,-.85,.5),z=(q*.75,.05,.65),pole=(q*.8,.3,-.8),curl=(.62,.66,.7,.72),thumb=(.35,.4))
    return H
class Belt:
    """the belt on the driver (worn) or held in a hand"""
    def __init__(s): s.tg=group('tng',[bx('tn0',(-2.6,2.6),(-.45,.45),(-1.5,1.5),mat('blk2',(.03,.032,.04),.4,coat=.5),.35),bx('tn1',(-1.2,1.2),(-.16,.16),(-6.2,-1.),mat('stl',(.62,.65,.70),.28,metal=.75,coat=.3),.1)]);bx('bck',(-22.4,-17.4),(2,7),(38,49),mat('blk2',(.03,.032,.04),.4,coat=.5),.8);bx('bcr',(-21.6,-18.2),(1.6,4),(47.6,49.4),mat('redw',(.92,.045,.03),.25,coat=.9),.4)
    def down(s,ph): P=np.linspace(DR+V3(-.4,-.6,0),W3(4.62,6,-3.6),30);P=np.concatenate([P,W3(4.62,3,-3.6)[None],W3(4.60,.0,-3.6)[None]]);ribbon('bl0',P[::-1],np.tile(V3(1,0,0),(len(P),1)),-ph)
    def held(s,h,ph,sag=2.):
        """from the ring to the hand and back to the floor"""
        h=np.asarray(h,float);u=np.linspace(0,1,40)[:,None];A=lerp(DR+V3(-1.,-1.2,0),h,u)-V3(0,0,1)*sag*np.sin(u*math.pi);ribbon('bl1',A,np.tile(V3(.35,-.15,1),(40,1)),ph);B=lerp(h,V3(30,8,30),u)-V3(0,0,1)*4*np.sin(u*math.pi)+V3(0,-6,0)*np.sin(u*math.pi);ribbon('bl2',B,np.tile(V3(.8,0,.6),(40,1)),0.);d=nrm(h-DR);s.tg.matrix_world=Matrix.LocRotScale(Vector(h),Matrix(((0,.35,d[0]),(0,-.9,d[1]),(1,-.15,d[2]))).to_quaternion(),None) if False else TR(*h)@RY(-.9)@RX(.3)
    def worn(s,p,ph,off=.5):
        o=[q[0] for q in p.parts if 'shirt' in q[0].name][0];me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];T_=BVHTree.FromPolygons(v.tolist(),[tuple(q.vertices) for q in me.polygons]);sh=np.asarray((p.M@Vector(p.bone('upperarm01.L'))),float);a=V3(sh[0]-5.5,0,sh[2]+4.5);b=V3(-16,0,52);n=60;Q=[]
        for i in range(n):
            q=lerp(a,b,i/(n-1));hits=[]
            for dx in(-1.5,1.5):
                h=T_.ray_cast(Vector((q[0]+dx*.75,-70,q[2]+dx*.7)),Vector((0,1,0)))
                if h[0]:hits.append(h[0][1])
            Q.append((q[0],min(hits) if hits else np.nan,q[2]))
        Q=np.array(Q);g=~np.isnan(Q[:,1]);Q[:,1]=np.interp(np.arange(n),np.where(g)[0],Q[g,1]);y=np.pad(Q[:,1],6,'edge');y=np.array([y[i:i+13].min() for i in range(n)]);y=np.convolve(np.pad(y,4,'edge'),np.ones(9)/9,'valid');Q[:,1]=y-off;P=np.concatenate([[DR+V3(-1.,-1.2,0)],lerp(DR+V3(-1.,-1.2,0),Q[0]+V3(1.5,1.5,1.2),np.linspace(.15,.92,8)[:,None]),Q,[V3(-19,3,50)]]);P=path(*P,n=90,k=1.2);t=np.gradient(P,axis=0);W=np.cross(t,np.tile(V3(0,-1,.25),(90,1)));W[:10]=lerp(np.tile(V3(.45,.55,.0),(10,1))*-np.linalg.norm(W[10]),W[10],np.linspace(0,1,10)[:,None]);ribbon('bl1',P,W,ph);s.tg.matrix_world=TR(-19.6,3.4,51)@RY(-.25)
        if p.sex:                                      # lap part
            L=path((-19,1,50),(-14,-9,50),(0,-13,50.5),(14,-9,50),(26,6,40),n=50,k=2);ribbon('bl2',L,np.tile(V3(0,.25,1),(50,1)),0.)
H0=V3(12,-13,96);H1=V3(-6,-29,86)
def grip(h): return dict(at=np.asarray(h,float)+V3(-1.5,-1.5,-1.0),x=(.75,-.15,.55),z=(-.25,-.95,.1),pole=(-.9,.1,-.5),curl=(.78,.8,.82,.85),thumb=(.5,.55))
START=((-52,-50,108),(8,-3,98)),((-47,-46,107),(7,-5,97)),dict(roll=.04,lens=34)
def A_(end=False):                                      # slowly: it comes
    Cabin(dash=False);p=Person('him',**HE);b=Belt();R=Rail([(21.86,21.90,((-10,-60,96),(80,0,90)),((-10,-60,96),(72,0,90)),dict(roll=0.,lens=34)),(22.32,T,*[START[0],START[0],START[2]]),(T,T+2.4,*START)]) if end else Rail([(0,2.10,*START),(2.40,2.44,((-47,-46,107),(-110,20,95)),((-47,-46,107),(-120,20,95)),dict(roll=0.,lens=34))])
    def fr(t):
        a=t-T if end else t;k=S(.25,2.0,a) if not end else 1-S(21.95,22.9,t);h=lerp(H0,H1,k);him(p,t,look_=(4,8*k),hands={'R':grip(h),**rest(1,0)},gaze=(.05+.1*(1-k),-1,-.30),grin=.35 if not end else .6,wide=.2);b.held(h,30*k);b.down(30*k);R(t)
    return fr
def B_():                                               # yank: it locks
    Cabin(dash=False);p=Person('him',**HE);b=Belt();H=2.96;R=Rail([(2.36,2.40,((-22,-64,104),(80,0,100)),((-22,-64,104),(72,0,100)),dict(roll=0.,lens=34)),(2.70,3.42,((-46,-52,101),(6,-4,97)),((-42,-48,101),(7,-4,97)),dict(roll=-.05,lens=34)),(3.74,4.24,((-26,-54,104),(12,2,101)),((-23,-50,104),(13,3,101)),dict(roll=.04,lens=36)),(4.56,4.60,((-23,-50,104),(90,20,40)),((-23,-50,104),(98,20,34)),dict(roll=0.,lens=36))],lambda t:(lambda q:(.5*q,0,.6*q,.012*q))(bump(t,(H,1.),(3.22,.5))))
    def fr(t):
        k=.30*S(2.80,H,t)-.12*math.exp(-9*max(t-H,0))*(t>H)*math.sin(22*(t-H))-.12*S(3.02,3.14,t)+.12*S(3.16,3.22,t);h=lerp(H0,H1,.25+k);q=S(3.55,3.85,t);j=bump(t,(H,1.),(3.22,.6),f=40,d=9)
        him(p,t,lean=5*S(2.8,H,t)-4*q+1.5*j,look_=(24*q,5-3*q),hands={'R':grip(h),**rest(1,0)},gaze=(.05+.30*q,-1,-.22*(1-q)-.05),pain=.75*S(2.85,2.95,t)*(1-q),wide=.9*q,squint=.5*S(2.8,2.95,t)*(1-q));b.held(h,30*(.25+min(k,.3)),sag=2.-1.9*S(2.8,2.95,t));b.down(30*(.25+min(k,.3)));R(t)
    return fr
def macro(k=1.):
    c=Cabin(seat=False,panel=False,dash=False,k=.8*k);light((2,2,52),(32,22,33),5200*k,12,(1,.95,.88));return c,Reel(),Belt()
Q=lambda u,v,w:tuple(W3(u,v,w))                         # camera places in reel coordinates
def C_():                                               # behind the panel there is a spool
    c,r,b=macro();show(True,*c.pn.children);R=Rail([(4.52,4.56,((-22,-30,70),(20,-80,50)),((-22,-30,70),(24,-70,48)),dict(roll=0.,lens=36)),(4.90,5.72,(Q(9,16,46),Q(0,6,-1)),(Q(6,10,36),Q(0,2,-1)),dict(roll=-.05,lens=36)),(6.10,6.98,(Q(6,5,17),Q(1.2,1.0,0)),(Q(4.6,4,13.5),Q(1.4,1.2,0)),dict(roll=.05,lens=38)),(7.30,7.34,(Q(4.6,4,13.5),Q(30,0,0)),(Q(4.6,4,13.5),Q(34,0,0)),dict(roll=0.,lens=38))])
    def fr(t): k=S(4.82,5.22,t);c.pn.matrix_world=TR(-9*S(4.80,4.94,t),0,-64*k*k)@RY(-.25*k);show(k<.98,*c.pn.children);r.set(.0);b.down(0.);R(t)
    return fr
RT=4.6
def D_():                                               # slowly: nothing happens
    c,r,b=macro();R=Rail([(7.26,7.30,(Q(-4,3,18),Q(-34,0,0)),(Q(-4,3,18),Q(-30,0,0)),dict(roll=0.,lens=36)),(7.64,9.14,(Q(-5,4,20),Q(0,.6,0)),(Q(-2.5,2.5,16.5),Q(0,.3,0)),dict(roll=-.05,lens=36)),(9.46,9.50,(Q(-2.5,2.5,16.5),Q(30,2,0)),(Q(-2.5,2.5,16.5),Q(36,2,0)),dict(roll=0.,lens=36))])
    def fr(t): th=1.25*(t-7.3);r.set(th);b.down(RT*th);R(t)
    return fr
HE_=11.42
def spin(t):
    """turn of the reel in shot E: faster and faster until the tooth hits"""
    f=lambda q:3.*(q-9.46)+(11.*(q-9.9)**2/1.4 if q<10.6 else 11.*.49/1.4+11.*(q-10.6)) if q>9.9 else 3.*(q-9.46)
    e=lockth(f(HE_),NI,TIP+.02);o=e-f(HE_);o=0 if False else o;return (f(min(t,HE_))+o-(TIP)*0)-0. if t<HE_ else e-.05*math.exp(-14*(t-HE_))*math.sin(60*(t-HE_))
def E_():                                               # fast: the weight swings out and jams the teeth
    c,r,b=macro();R=Rail([(9.42,9.46,(Q(3,4,17),Q(-34,0,0)),(Q(3,4,17),Q(-28,0,0)),dict(roll=0.,lens=36)),(9.80,10.44,(Q(5,5,19),Q(0,.4,0)),(Q(3,4,16),Q(0,.4,0)),dict(roll=.06,lens=36)),(10.80,12.16,(Q(4.2,6.4,12.5),Q(1.6,2.2,.4)),(Q(3.6,5.0,9.6),Q(2.0,2.6,.5)),dict(roll=-.05,lens=38)),(12.50,12.54,(Q(3.6,5.0,9.6),Q(3,40,0)),(Q(3.6,5.0,9.6),Q(3,46,0)),dict(roll=0.,lens=38))],lambda t:(lambda q:(.10*q,.10*q,.14*q,.02*q))(bump(t,(HE_,1.),d=7.)))
    e=spin(HE_)
    def fr(t):
        th=spin(t)
        if t<HE_-.0:                                    # turn so that the tooth arrives at a tooth of the ring
            pass
        r.set(th-0.,S(10.62,11.24,t)*(1+.05*math.sin(30*t)*(t<HE_)));b.down(RT*th);R(t)
    return fr
def F_():                                               # imagine a crash
    from car import Car
    for q in bpy.data.cameras:q.clip_end=20000
    c=Cabin(k=.9);p=Person('him',**HE);b=Belt();show(False,*[o for o in bpy.data.objects if o.name in('rof',)]);bx('road',(-700,700),(-6000,60),(-34,-30),mat('road',(.075,.08,.09),.8,bump=.3,bscale=.3,bdist=.2),0);bx('grl',(-6000,-420),(-9000,60),(-36,-29),mat('grs',(.10,.34,.06),.9),0);bx('grr',(480,6000),(-9000,60),(-36,-29),mat('grs',(.10,.34,.06),.9),0);[bx('ln%d'%i,(-190,-178),(-300-i*420,-120-i*420),(-30.5,-29.6),mat('lin',(.95,.93,.85),.6),0) for i in range(8)]
    k=Car('ca',(.10,.32,.70),plate='');G=group('cg',[o for o in bpy.data.objects if o.parent is None and (o.name.startswith('ca'))]);tl=glow('brk',(1.,.05,.02),2.);L=[ball('bk%d'%q,(q*68,-9,80),13,tl,3) for q in(-1,1)]
    R=Rail([(12.46,12.50,((-30,74,128),(-120,-60,110)),((-30,74,128),(-110,-60,110)),dict(roll=0.,lens=26)),(12.80,13.92,((-36,56,124),(8,-60,96)),((-31,40,122),(12,-60,94)),dict(roll=.05,lens=26)),(14.24,14.28,((-31,40,122),(90,-10,60)),((-31,40,122),(98,-10,54)),dict(roll=0.,lens=26))],lambda t:(lambda q:(.6*q,0,.9*q,.012*q))(bump(t,(13.3,.6),(13.95,1.4),d=5.)))
    def fr(t):
        y=lerp(-1100,-120,S(12.3,14.05,t)**1.15);G.matrix_world=TR(14,y-230,-30)@RZ(math.pi)@Matrix.Scale(10,4)
        for i,o in enumerate(L):o.matrix_world=TR(14+(i*2-1)*62,y+4,47)@Matrix.Diagonal((1.3,.35,.6,1))
        him(p,t,lean=3-5*S(13.3,13.5,t),look_=(0,0),wide=1.,pain=.5,jaw=10,hands=rest());b.worn(p,0.);b.down(0.);R(t)
    return fr
def G_():                                               # a second lock: a little steel ball
    c,r,b=macro();R=Rail([(14.20,14.24,(Q(0,3,16),Q(-34,0,0)),(Q(0,3,16),Q(-28,0,0)),dict(roll=0.,lens=36)),(14.58,15.60,(Q(-1,-1,20),Q(.6,-2.8,0)),(Q(0,-3,16),Q(1.4,-4.6,0)),dict(roll=.05,lens=36)),(15.94,16.80,(Q(6.2,-4.6,10.5),Q(2.9,-8.6,-.2)),(Q(4.8,-6.0,7.6),Q(3.0,-9.0,-.2)),dict(roll=-.05,lens=38)),(17.10,17.14,(Q(4.8,-6.0,7.6),Q(-30,-9,0)),(Q(4.8,-6.0,7.6),Q(-36,-9,0)),dict(roll=0.,lens=38))])
    def fr(t): r.set(.3,0,0,.16*math.sin(7*t)*math.exp(-1.1*max(t-15.3,0)));b.down(RT*.3);R(t)
    return fr
STOP=17.72;LK=19.66
def H_():                                               # the car stops hard, the ball rolls forward
    c,r,b=macro();R=Rail([(17.06,17.10,(Q(-2,-4,19),Q(34,-6,0)),(Q(-2,-4,19),Q(28,-6,0)),dict(roll=0.,lens=36)),(17.44,18.36,(Q(-3,-3,21),Q(1.6,-5.0,0)),(Q(-1,-4,18),Q(1.8,-5.6,0)),dict(roll=.05,lens=36)),(18.70,20.18,(Q(-3.4,-4.6,14.5),Q(1.7,-7.4,-.2)),(Q(-2.2,-5.0,11.),Q(1.4,-7.2,-.2)),dict(roll=-.05,lens=38)),(20.50,20.54,(Q(-2.2,-5.0,11.),Q(2,34,0)),(Q(-2.2,-5.0,11.),Q(2,40,0)),dict(roll=0.,lens=38))],lambda t:(lambda q:(0,.45*q,.12*q,.02*q))(bump(t,(STOP,1.),(LK,.45),f=34,d=5.)))
    f=lambda t:.3+1.6*max(t-17.9,0)+0.;e=lockth(f(LK),NO,math.radians(-91.3));o=e-f(LK)
    def fr(t):
        th=f(min(t,LK))+o-(0 if t<LK else .03*math.exp(-14*(t-LK))*math.sin(60*(t-LK)));k=S(18.50,19.02,t);r.set(th,0,k+.05*math.sin(26*(t-19.02))*math.exp(-9*max(t-19.02,0))*(t>19.02),.10*math.sin(9*t)*(1-k));b.down(RT*th);R(t)
    return fr
def I_():                                               # before you fly forward
    Cabin(dash=False);p=Person('him',**HE);b=Belt();H=20.86;R=Rail([(20.46,20.50,((-44,-74,100),(-120,0,92)),((-44,-74,100),(-112,0,92)),dict(roll=0.,lens=32)),(20.80,21.58,((-38,-88,104),(2,-10,88)),((-32,-80,103),(2,-12,88)),dict(roll=-.05,lens=32)),(21.90,21.94,((-32,-80,103),(-110,0,90)),((-32,-80,103),(-118,0,90)),dict(roll=0.,lens=32))],lambda t:(lambda q:(.5*q,1.2*q,.8*q,.012*q))(bump(t,(H,1.),d=6.)));cu=group('cup_',[lathe('cp',[(0,0),(3.0,0),(3.9,10.5),(3.6,10.5),(2.8,.4),(0,.4)],mat('cpm',(.95,.93,.88),.5,coat=.4),40),lathe('cl',[(0,10.4),(4.1,10.4),(4.0,11.3),(3.2,11.9),(0,11.9)],mat('clm',(.10,.55,.40),.4,coat=.5),40)]);ph=bx('phn',(-3.6,3.6),(-.45,.45),(-7.5,7.5),mat('scr',(.02,.03,.05),.1,coat=1.),.4)
    def fr(t):
        a=t-H;k=S(20.62,H,t);l=17*k-3*(1-math.exp(-5*max(a,0)))+2*bump(t,(H,1.),f=26,d=7);him(p,t,lean=l,head=20*k*math.exp(-2.2*max(a,0))-4*S(H+.1,H+.6,t),wide=1.,pain=.6,jaw=13*S(20.6,20.8,t),gaze=(0,-1,-.05),hands={sd:dict(at=(q*31+2*math.sin(9*t+q),-27-12*k,68+4*k),x=(-.1*q,-1,.25),z=(-.1*q,.3,1),pole=(q,.2,-.5),curl=(.15,.12,.16,.2),spread=.5,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))});b.worn(p,0.);b.down(0.);q=max(t-20.6,0)*.55;cu.matrix_world=TR(-31,-20-90*q,68+26*q-20*q*q)@RX(3.2*q)@RY(1.2*q);ph.matrix_world=TR(33,-34-80*q,74+20*q-14*q*q)@RX(2.2+4*q)@RZ(1.5*q);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,K=lambda:A_(True)),CUT)
