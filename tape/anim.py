"""Reel: why the hook of a tape measure is loose. 1 unit = 1 cm; the workbench top is z=0, the tape runs along +x, its zero is x=0. The hook is drawn thicker than in life. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
from functools import partial
Rail=partial(Rail,keep=.3)                                                      # shorter swings in and out, so that no frame shows only the background
T=23.08;CUT=[0,1.92,4.02,5.22,8.50,10.90,12.70,15.36,17.00,20.24,T]
HK=.36;IN=2.54;TOP=4.0;RZ_=math.pi
HIM=dict(sex='male',hair='short',haircol=(.10,.045,.015),shirt=(.55,.07,.05),pants=(.05,.08,.16),shoes=(.2,.12,.06),tone=(.74,.44,.31),eye=(.06,.17,.28),sleeve='long',fineeye=True)
def wood(name,x,y,z,col=(.66,.38,.15),seed=1,b=.12,k=1.):
    """plank with grain along x"""
    n=(170,60,22);V=[];F=[];C=[];o=0;L=[np.linspace(a,c,q) for (a,c),q in zip((x,y,z),n)]
    for ax in range(3):
        i,j=[q for q in range(3) if q!=ax]
        for e,w in enumerate((L[ax][0],L[ax][-1])):
            A,B=np.meshgrid(L[i],L[j],indexing='ij');p=np.zeros(A.shape+(3,));p[...,i]=A;p[...,j]=B;p[...,ax]=w;f=gridfaces(*A.shape,flip=(e==0)!=(ax==1));V.append(p.reshape(-1,3));F.append(f+o);o+=A.size
    v=np.concatenate(V);w=v[:,1]/k*.55+v[:,2]/k*.8+1.3*fbm(v[:,0]/k*.05+9+seed,v[:,1]/k*.12+v[:,2]/k*.1+9,seed);g=.5+.5*np.sin(w*5.5);g=.6*g+.4*fbm(v[:,0]/k*.12+40,(v[:,1]+v[:,2]*.7)/k*2.6+40,seed+3);C=mix(np.broadcast_to(np.asarray(col)*1.25,v.shape),np.asarray(col)*.62,np.clip(g,0,1));return sharp(mesh(name,v,np.concatenate(F),mat('woodp',rough=.5,coat=.25,attr=True),C),40)
def STEEL(): return mat('stl',(.70,.73,.78),.22,metal=.85,coat=.4)
def stadium(c,l,r,n=14):
    a=np.linspace(-math.pi/2,math.pi/2,n);return np.r_[np.stack([c[0]+l/2+r*np.cos(a),c[1]+r*np.sin(a)],1),np.stack([c[0]-l/2-r*np.cos(a),c[1]-r*np.sin(a)],1)]
class Tape:
    """set(x0, s): x0 = where the zero of the blade is, s = hook position (0 = pulled out, HK = pushed in)"""
    def __init__(s,L=34.,fine=False,tight=False):
        nx=int(L/(.03 if not fine else .02));x=np.linspace(HK+.03,L,nx);y=np.linspace(-1.27,1.27,64);X_,Y_=np.meshgrid(x,y,indexing='ij');Z_=.24*(Y_/1.27)**2;C=np.broadcast_to(V3(1.,.70,.04),X_.shape+(3,)).copy();u=X_/IN*16;i=np.round(u);d=np.abs(u-i)*IN/16;ln=np.select([i%16==0,i%8==0,i%4==0,i%2==0],[2.6,1.0,.72,.5],.32);k=(d<.026)&(Y_>1.27-ln*.92)|((d<.026)&(Y_<-1.27+ln*.55)&(i%2==0));C[k&(i>0)]=(.02,.02,.02);C[np.abs(Y_)>1.235]=(.9,.6,.03)
        s.bl=mesh('blade',np.stack([X_,Y_,Z_],-1).reshape(-1,3),gridfaces(nx,64).tolist(),mat('bladem',rough=.28,coat=.8,attr=True),C.reshape(-1,3));P=[s.bl];ink=mat('ink',(.015,.015,.015),.5)
        for q in range(1,int(L/IN)+1):
            o=text('n%d'%q,str(q),1.05,.01,ink);o.location=(q*IN+.42*(1 if q<10 else 1.45),-.12,.045);P.append(o)
        cs=rbox('case',(7.4,4.0,7.2),1.1,mat('casem',(.98,.62,.02),.3,coat=.8),6);cs.location=(L+3.0,0,2.7);cb=rbox('caseb',(5.0,4.3,4.8),1.6,mat('caseb',(.03,.03,.035),.5,coat=.3),6);cb.location=(L+3.2,0,2.7);P+=[cs,cb];bt=rbox('btn',(1.6,1.6,.7),.3,mat('btn',(.9,.05,.03),.35,coat=.6),4);bt.location=(L+1.4,0,6.3);P.append(bt);s.g=group('tape',P)
        st=STEEL();r=.25;ys=(-.55,.55,0.);xs=(1.35,1.35,2.75);sl=0. if tight else HK;top=extrude('htop',[np.array([(-HK+.05,-1.05),(2.6,-1.05),(3.6,-.45),(3.6,.45),(2.6,1.05),(-HK+.05,1.05)])]+[stadium((a-sl/2,b),sl,r+.03) for a,b in zip(xs,ys)],.16,st,.03);top.location=(0,0,.36);dn=rbox('hdn',(HK,2.1,2.3),.07,st,3);dn.location=(-HK/2,0,-.72);s.h=group('hook',[top,dn]);s.rv=[]
        for i,(a,b) in enumerate(zip(xs,ys)):o=lathe('rv%d'%i,[(0,.62),(r*.7,.60),(r,.52),(r,0),(0,0)],mat('rvm',(.85,.42,.10),.25,metal=.7,coat=.5),32);o.location=(a,b,.02);s.rv.append(o)
        s.r=group('riv',s.rv);s.P=P+[top,dn]+s.rv
    def set(s,x0=0.,sl=0.,z=TOP,y=0.): s.g.location=(x0,y,z);s.r.location=(x0,y,z);s.h.location=(x0+sl,y,z);return s
def shop(k=1.):
    world(top=(.42,.55,.66),low=(.10,.17,.26),k=.65);wood('bench',(-60,110),(-26,17),(-5,0),(.50,.27,.11),4,k=2.2);w=mat('gw',(.24,.36,.42),.8,bump=.1,bscale=.4,bdist=.05);bx('back',(-200,240),(118,120),(-90,200),w,0);bx('flo',(-200,240),(-120,120),(-92,-90),mat('flo',(.30,.29,.28),.7),0);bx('leg',(-55,-47),(-20,-12),(-90,-5),mat('legm',(.35,.18,.07),.6),.5);pb=bx('peg',(-70,130),(116,118),(28,120),mat('pegm',(.72,.50,.28),.7),.5);st=mat('tl',(.55,.58,.62),.3,metal=.7);rd=mat('tlr',(.80,.06,.04),.35,coat=.6);bl=mat('tlb',(.03,.12,.45),.35,coat=.6)
    for i,x in enumerate((-50,-28,-8,14,38,62,88,112)):
        h=16+7*((i*3)%4);bx('ts%d'%i,(x-1.6,x+1.6),(113,115),(70,70+h),st,.8);bx('th%d'%i,(x-2.6,x+2.6),(112,115.6),(52,71),(rd,bl)[i%2],1.4);i%3==0 and bx('tk%d'%i,(x-7,x+7),(112,115),(68+h,73+h),st,1.)
    light((-60,-90,120),(0,0,5),170000*k,70);light((90,-40,70),(10,0,5),50000*k,50,(1,.86,.70));light((20,70,90),(5,10,10),60000*k,40,(.8,.9,1))
def man(): return Person('him',**HIM)
def bench(p,t,x=20.,look_=(0,24),H=None,y=50.,z=-90.,**m):
    """he stands behind the bench, 10 times enlarged, and leans over it"""
    P={'neck01':[(X,look_[1]*.4),(Z,look_[0]*.4)],'head':[(X,look_[1]*.6),(Z,look_[0]*.6)],'spine05':(X,9+.8*math.sin(2.1*t)),'spine04':(X,5)};gz=m.pop('gaze',(0,-1,-.1));P,e=p.mood(P=P,**m);return posed(p,P,TR(x,y,z)@Matrix.Scale(10,4),H,gaze=gz,extra=e)
def grip(x=38.5,z=7.5): return dict(at=(x,2.2,z+1.6),x=(-.55,-.8,-.25),z=(.05,.25,1),pole=(1,.3,-.4),curl=(.55,.6,.62,.66),thumb=(.5,.4))
START=((-9.5,-23.5,11.6),(3.4,8,11.0)),((-8.0,-20.5,11.4),(3.4,8,10.6)),dict(roll=-.05,lens=31)
def wig(t): return HK*(.5+.5*math.sin(t*TAU/.52-math.pi/2))
def A_(end=False):
    shop();T_=Tape();wood('brd',(HK+.01,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);p=man();h=Hand('L',name='hnd',tone=HIM['tone'],arm=('lowerarm01','lowerarm02'));h.k=10
    R=Rail([(21.66,21.76,((-10,-26,7),(-34,0,5)),((-10,-26,7),(-32,0,5)),dict(roll=0.,lens=36)),(22.10,T,*[START[0],START[0],START[2]]),(T,T+1.6,*START)]) if end else Rail([(0,1.62,*START),(1.92,1.98,((-8.6,-18.,12.0),(26,2,10)),((-8.6,-18.,12.0),(28,2,10)),dict(roll=0.,lens=36))])
    def fr(t):
        a=t-T if end else t;s=wig(a);T_.set(0,s);bench(p,a,13.,(-14,-2+2*math.sin(1.3*a)),{'R':grip()},y=35.,z=-139.,wide=.45,pain=.25,gaze=(-.12,-1,-.22));w=V3(s-HK-.75,-.35,TOP-1.0);tipto(h,w,(.55,.55,-.62),(-.62,.30,.72),scale=10,curl=((.20,.45,.30),(.30,.55,.4),.75,.8),thumb=(.75,.55));cuffon(h,'cufl',HIM['shirt'],7.);R(t,focus=(0,0,TOP),fstop=2.2)
    return fr
def B_():                                               # do not fix it
    shop();T_=Tape();wood('brd',(0,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);p=man();hm=group('ham',[tubes('hh',[np.array([(0,0,-22.),(0,0,-8),(0,0,2.)])],[np.array([1.6,1.35,1.2])],mat('hhm',(.75,.42,.14),.4,coat=.5),20),bx('hd1',(-5.2,3.2),(-1.5,1.5),(.2,3.4),STEEL(),.5)]+[(lambda o:(setattr(o,'matrix_world',TR(-5.2,0,1.8)@RY(-math.pi/2)),o)[1])(lathe('hd2',[(0,1.6),(1.7,1.5),(1.9,1.2),(1.9,0),(0,0)],STEEL(),40))])
    R=Rail([(1.88,1.92,((-8,-40,18),(-30,20,14)),((-8,-40,18),(-26,20,14)),dict(roll=0.,lens=34)),(2.24,4.02,((-26,-72,28),(9,24,33)),((-20,-60,29),(10,26,37)),dict(roll=.05,lens=36)),(4.02,4.4,((-20,-60,29),(60,26,20)),((-20,-60,29),(70,26,20)),dict(roll=0.,lens=36))])
    def fr(t):
        s=HK;T_.set(0,s);u=S(2.30,2.62,t);an=lerp(-1.15,-.30,u)-.25*S(2.7,3.2,t);piv=V3(2+13.,2.,TOP+21);d=V3(-math.cos(an+.35),0,math.sin(-an-.15)*0-math.sin(an+.35)) if False else None
        g=V3(17.,5.,24.);M=TR(*g)@RZ(.15)@RY(-lerp(.35,1.18,u)+.35*S(2.72,3.1,t));hm.matrix_world=M@TR(0,0,15.);w=np.array(M.to_3x3());hx=-w[:,1];
        bench(p,t,18.,(10-14*S(2.75,3.2,t),20-16*S(2.7,3.1,t)),{'R':dict(at=g+w@V3(.3,2.0,0),x=w@V3(-.35,-.9,-.25),z=w@V3(.3,.6,.0)+V3(0,0,.35),pole=(1,.5,-.5),curl=(.72,.76,.78,.8),thumb=(.6,.55)),'L':dict(at=(36,3.5,10.),x=(.1,-1,-.3),z=(0,.25,1),pole=(-1,.4,-.4),curl=(.55,.6,.62,.66),thumb=(.5,.4))} if False else {'L':dict(at=g+w@V3(.3,2.0,0),x=w@V3(-.35,-.9,-.25),z=w@V3(.3,.6,.0)+V3(0,0,.35),pole=(1,.5,-.5),curl=(.72,.76,.78,.8),thumb=(.6,.55)),'R':dict(at=(-6.5,6.5,5.5),x=(.75,-.55,-.35),z=(-.2,.1,1),pole=(-1,.5,-.3),curl=(.3,.35,.4,.45),thumb=(.4,.3))},wide=.3+.6*S(2.65,2.9,t),pain=.2+.3*S(2.65,2.9,t),gaze=(0,-1,-.1+.12*S(2.7,3.1,t)));R(t)
    return fr
def wall(): bx('wal',(-14,0),(-40,60),(0,60),mat('walm',(.84,.86,.88),.6,bump=.08,bscale=3,bdist=.02),0);bx('skt',(-.0,1.2),(-40,60),(-.2,.0),mat('walm',(.84,.86,.88),.6),0)
def flag(x0,x1,z,name='gap',y=(-1.3,1.3),h=2.6): 
    o=bx(name,(x0,x1),y,(z-h/2,z+h/2),glow('gapm',(1.,.05,.03),1.15),.02);o.visible_shadow=False;return o
def C_():                                               # imagine it was tight
    shop();T_=Tape(fine=True,tight=True);wood('brd',(0,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);h=Hand('L',name='hnd',tone=HIM['tone'],arm=('lowerarm01','lowerarm02'));h.k=10
    R=Rail([(3.98,4.02,((-9,-14,13),(-20,0,5)),((-9,-14,13),(-18,0,5)),dict(roll=0.,lens=40)),(4.30,4.94,((-5.6,-9.4,11.5),(1.0,0,3.9)),((-4.2,-7.6,10.4),(1.1,0,3.9)),dict(roll=-.07,lens=40)),(5.22,5.28,((-4.2,-7.6,10.4),(-20,0,4)),((-4.2,-7.6,10.4),(-22,0,4)),dict(roll=0.,lens=40))])
    def fr(t): j=.03*math.sin(60*t)*S(4.4,4.5,t);T_.set(0,0);tipto(h,V3(-HK-.72+j,-.35,TOP-1.0),(.55,.55,-.62),(-.62,.30,.72),scale=10,curl=((.20,.45,.30),(.30,.55,.4),.75,.8),thumb=(.75,.55));cuffon(h,'cufl',HIM['shirt'],7.);R(t)
    return fr
def D_():                                               # pushed against a wall: the thickness of the hook gets in the way
    shop();wall();T_=Tape(fine=True,tight=True);g=flag(-HK,0,TOP+1.35,h=1.2);R=Rail([(5.18,5.24,((14,-16,13),(26,0,5)),((14,-16,13),(24,0,5)),dict(roll=0.,lens=38)),(5.56,6.42,((10.5,-15,13.5),(3.4,0,4.0)),((8.2,-12.6,12),(2.4,0,3.9)),dict(roll=.06,lens=38)),(6.78,8.18,((3.4,-7.8,9.),(.55,0,4.2)),((2.5,-6.3,8.),(.3,0,4.3)),dict(roll=-.05,lens=42)),(8.50,8.54,((2.5,-6.3,8.),(20,0,8)),((2.5,-6.3,8.),(22,0,9)),dict(roll=0.,lens=42))],lambda t:(-.05*bump(t,(5.72,1.)),0,.05*bump(t,(5.72,1.)),0))
    def fr(t):
        x=HK+7.*(1-S(5.2,5.72,t));T_.set(x,0);k=S(6.75,6.95,t);show(k>.02,g);g.location=(HK/2+.0,0,TOP+1.12);g.scale=(1,1,max(k*(1+.10*math.sin(9*t)),.01));R(t)
    return fr
def E_():                                               # so every shelf is too short
    world(top=(.42,.55,.66),low=(.10,.17,.26),k=.65);w=mat('walm2',(.36,.52,.56),.7,bump=.08,bscale=.5,bdist=.03);wh=mat('whm',(.90,.89,.86),.4,coat=.4);A2=24.
    bx('bk2',(-140,160),(24,26),(-90,130),w,0);[bx('sd%d'%q,(q*(A2+2)-2,q*(A2+2)+2),(-8,24),(-60,64),wh,.3) for q in(-1,1)];[bx('cl%d'%q,sorted((q*A2,q*(A2-2.0))),(-6,22),(-2.4,-.0),wh,.2) for q in(-1,1)];bx('tp',(-A2-4.1,A2+4.1),(-8.2,24),(60,64),wh,.3);bx('fl2',(-140,160),(-120,26),(-92,-90),mat('flo',(.40,.30,.22),.6),0);bx('sh0',(-A2,A2),(-6,24),(-36,-33),wh,.3)
    for i,(x,h_,c) in enumerate(((-18,17,(.8,.1,.06)),(-14.2,20,(.02,.35,.42)),(-10,15,(.95,.6,.05)),(-6,18,(.15,.1,.35)))):bx('bo%d'%i,(x-1.7,x+1.7),(0,14),(-33,-33+h_),mat('bom%d'%i,c,.5,coat=.3),.3)
    sh=wood('shelf',(-A2+.2,A2-2.3),(-6,20),(0,2.4),(.70,.42,.17),3,k=1.6);pot=group('pot',[lathe('po1',[(0,0),(4,0),(5.6,9),(6.2,9),(6.2,11),(5.2,11),(5.0,9.6),(0,9.6)],mat('pom',(.85,.32,.12),.5,coat=.3),48)]+[tubes('lf',[np.array([(0,0,9.)])+np.linspace(0,1,14)[:,None]*V3(7*math.cos(a),7*math.sin(a),13+3*math.sin(3*a))+np.stack([0*np.linspace(0,1,14)]*2+[-7*np.linspace(0,1,14)**2*abs(math.cos(a))],1) for a in np.linspace(0,TAU,13)[:-1]],[1.35*np.sin(np.linspace(.12,math.pi-.03,14))+.05 for _ in range(12)],mat('lfm',(.06,.42,.10),.4,coat=.5),8)]);g=flag(A2-2.3,A2,1.2,'gp2',(-6.2,-5.6),3.);p=man();light((-60,-110,120),(0,0,5),230000,70);light((90,-80,40),(10,0,5),80000,50,(1,.86,.70))
    R=Rail([(8.46,8.52,((-30,-120,10),(-120,0,10)),((-30,-120,10),(-110,0,10)),dict(roll=0.,lens=40)),(8.86,9.62,((2,-74,16),(17,0,4)),((6,-62,13),(18,0,3)),dict(roll=.05,lens=40)),(9.92,10.60,((10,-172,18),(21,0,2)),((12,-158,16),(22,0,3)),dict(roll=-.05,lens=38)),(10.90,10.94,((12,-158,16),(120,0,-5)),((12,-158,16),(140,0,-5)),dict(roll=0.,lens=38))])
    def fr(t):
        u=max(t-9.98,0);a=min(1.2*u+2.6*u*u,.66)+.03*math.exp(-9*max(u-.33,0))*math.sin(40*(u-.33))*(u>.33);M=TR(-A2+.2,0,0)@RY(a)@TR(A2-.2,0,0);sh.matrix_world=M;sl=min(9.*u*u*6,40);q=S(10.33,10.52,t);pot.matrix_world=M@TR(6+sl,6,2.4)@RY(.4*u) if t<10.33 else TR(lerp(7.,17.5,q),lerp(6.,13.,q),lerp(-21.,-27.,q))@RY(lerp(.8,.15,q))@RX(1.55*q);k=S(8.95,9.15,t)*(1-S(9.95,10.05,t));show(k>.02,g);g.scale=(1,1,max(k*(1+.1*math.sin(9*t)),.01))
        P={'neck01':(X,8*S(9.9,10.2,t)),'head':[(X,8*S(9.9,10.2,t)),(Z,0)]};P,e=p.mood(P=P,wide=.3+.7*S(9.95,10.15,t),pain=.1+.8*S(9.95,10.2,t),grin=.3*(1-S(9.0,9.3,t)));P['jaw']=(X,11*S(10.0,10.2,t));q=S(9.95,10.25,t);posed(p,P,TR(51,-27,-128)@RZ(-.75)@Matrix.Scale(10,4),{sd:dict(at=(51+z_*lerp(10.,12.,q)-1,-35+4*z_,lerp(-38.,36.,q)),x=(-.1*z_,-.2,1),z=(z_*.8,.5,.1),pole=(z_,.4,-.6),curl=(.3,.32,.35,.4),spread=.4,thumb=(.2,.1)) for sd,z_ in(('L',1),('R',-1))},gaze=(-.25,-1,-.05),extra=e);R(t)
    return fr
def F_():                                               # the slots, close
    shop();T_=Tape(fine=True);wood('brd',(HK+.01,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);R=Rail([(10.86,10.90,((3,-14,10),(-30,0,4)),((3,-14,10),(-27,0,4)),dict(roll=0.,lens=40)),(11.24,12.40,((-6.2,-13,12.6),(1.0,0,3.3)),((-4.6,-10.8,11.5),(1.2,0,3.4)),dict(roll=-.06,lens=40)),(12.70,12.76,((-4.6,-10.8,11.5),(12,0,-4)),((-4.6,-10.8,11.5),(13,0,-5)),dict(roll=0.,lens=40))])
    def fr(t): T_.set(0,wig(t));R(t)
    return fr
def G_():                                               # the holes are too long
    shop();T_=Tape(fine=True);wood('brd',(HK+.01,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);R=Rail([(12.66,12.70,((2,-5,13),(-14,0,14)),((2,-5,13),(-11,0,13)),dict(roll=0.,lens=42)),(13.02,14.10,((2.0,-5.2,10.8),(1.55,0,4.2)),((1.6,-3.9,9.6),(1.5,0,4.3)),dict(roll=.06,lens=42)),(14.44,15.06,((-1.4,-3.6,8.2),(1.15,-.1,4.3)),((-1.0,-3.2,7.7),(1.2,-.1,4.3)),dict(roll=-.08,lens=42)),(15.36,15.42,((-1.0,-3.2,7.7),(12,0,2)),((-1.0,-3.2,7.7),(13,0,2)),dict(roll=0.,lens=42))]);ar=[tubes('ax%d'%i,[np.array([(0,0,0),(1,0,0)])],[np.full(2,.05)],glow('arg',(1.,.06,.03),2.6),8) for i in range(1)]
    def fr(t): T_.set(0,HK*(.5+.5*math.sin((t-14.75)*TAU/.62)) if t>14.44 else 0.);show(False,*ar);R(t)
    return fr
def H_():                                               # push: it slides in
    shop();wall();T_=Tape(fine=True);z0=flag(-.03,.03,TOP+.75,'zl',(-1.35,1.35),1.7);z0.data.materials[0]=glow('zg',(.10,1.,.25),.85);R=Rail([(15.32,15.38,((12,-14,10),(24,0,3)),((12,-14,10),(22,0,3)),dict(roll=0.,lens=40)),(15.68,16.70,((6.2,-10.4,10.2),(1.3,0,4.0)),((4.4,-8.2,9.),(1.0,0,4.1)),dict(roll=.05,lens=40)),(17.0,17.06,((4.4,-8.2,9.),(-14,0,4)),((4.4,-8.2,9.),(-16,0,4)),dict(roll=0.,lens=40))],lambda t:(-.03*bump(t,(16.36,1.)),0,0,0))
    def fr(t): x=HK*(1-S(15.98,16.36,t))+4.*(1-S(15.3,15.72,t));T_.set(x,HK-min(x,HK));k=S(16.32,16.44,t);show(k>.02,z0);z0.scale=(1,1,max(k,.01));R(t)
    return fr
def I_():                                               # pull: it slides out
    shop();T_=Tape(fine=True);wood('brd',(0,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);z0=flag(-.03,.03,TOP+.75,'zl',(-1.35,1.35),1.7);z0.data.materials[0]=glow('zg',(.10,1.,.25),.85);g=flag(-HK,0,TOP-1.1,'th',(-1.12,-1.06),2.2);g.data.materials[0]=glow('thg',(1.,.70,.03),.9);R=Rail([(16.96,17.02,((-10,-12,9),(-26,0,4)),((-10,-12,9),(-23,0,4)),dict(roll=0.,lens=40)),(17.34,18.10,((-6.8,-11.2,8.6),(.9,0,3.4)),((-5.6,-9.6,8.),(.7,0,3.5)),dict(roll=-.06,lens=40)),(18.46,19.94,((-3.0,-7.4,5.4),(-.1,0,3.3)),((-2.0,-6.4,4.9),(-.1,0,3.4)),dict(roll=.05,lens=42)),(20.24,20.3,((-2.0,-6.4,4.9),(-3,0,20)),((-2.0,-6.4,4.9),(-3,0,22)),dict(roll=0.,lens=42))])
    def fr(t): u=S(17.36,17.80,t);T_.set(-HK*(1-u),HK*(1-u));k=S(17.78,17.9,t);show(k>.02,z0);z0.scale=(1,1,max(k,.01));q=S(18.7,18.9,t);show(q>.02,g);g.scale=(1,1,max(q*(1+.06*math.sin(9*t)),.01));R(t)
    return fr
def J_():                                               # zero is always zero
    shop();T_=Tape();wood('brd',(0,60),(-4.6,4.6),(0,TOP-.02),(.80,.52,.24),2);p=man();z0=flag(-.05,.05,TOP+.9,'zl',(-1.6,1.6),3.2);z0.data.materials[0]=glow('zg',(.10,1.,.25),.85);R=Rail([(20.20,20.24,((-12,-30,8),(-14,0,-20)),((-12,-30,8),(-14,0,-17)),dict(roll=0.,lens=37)),(20.56,21.36,((-8,-30,12),(5,8,12)),((-6,-25,12),(5,8,11.5)),dict(roll=.05,lens=32)),(21.66,21.70,((-6,-25,12),(40,14,12)),((-6,-25,12),(44,14,12)),dict(roll=0.,lens=32))])
    def fr(t): T_.set(0,0);bench(p,t,13.,(-12,-4+4*math.sin(6*t)),{'R':grip()},y=35.,z=-139.,grin=1.,wide=.25,gaze=(-.08,-1,0));R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=lambda:A_(True)),CUT[:-1]+[21.66,T])
