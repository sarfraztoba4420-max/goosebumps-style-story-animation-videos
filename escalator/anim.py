"""Reel: what the brushes on an escalator are for. 1 unit = 1 cm; the camera rides along: the steps stand still, the wall (at x=51), the brushes and the mall slide past. The escalator goes up towards +y, the person looks to +y. The gap is drawn wider than in life. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
from functools import partial
Rail=partial(Rail,keep=.4)                                                      # shorter swings in and out, so that no frame shows only the background
from mathutils.bvhtree import BVHTree
T=21.45;CUT=[0,2.44,5.90,7.56,9.06,10.92,12.44,14.60,16.50,18.14,20.38,T]
DV=nrm((0,40,20));V_=42.;WX=51.;STEP=48.6;TOE=27
SHE=dict(sex='female',hair='flow',haircol=(.10,.030,.010),shirt=(.10,.52,.62),pants=(.80,.76,.66),shoes=(.96,.10,.04),tone=(.72,.42,.28),eye=(.06,.16,.08),sleeve='long',fineeye=True)
def slab(n,x,a,b,y,m,bev=.0):
    """a long bar that follows the slope: a, b = heights above the line of the step edges"""
    (x0,x1),(y0,y1)=x,y;v=[(X_,Y_,.5*Y_+h) for X_ in(x0,x1) for Y_,h in((y0,a),(y1,a),(y1,b),(y0,b))];return mesh(n,np.array(v,float),[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,smooth=False)
class Bristles:
    """two rows of stiff hairs along the wall; they bend away from anything in the way"""
    def __init__(s,name='bri',y=(-46,62),ds=.30,L=5.2,k=6):
        s.n=int((y[1]-y[0])/ds);s.y0=y[0];s.ds=ds;s.L=L;s.k=k;s.name=name;r=np.random.default_rng(4);s.j=r.normal(0,1,(4096,4));s.LL=(y[1]-y[0])
        a=np.arange(k)[:,None]*4+np.arange(4)[None];F=[]
        for i in range(k-1):
            for q in range(4):F.append((i*4+q,(i+1)*4+q,(i+1)*4+(q+1)%4,i*4+(q+1)%4))
        F.append(tuple((k-1)*4+q for q in(3,2,1,0)));F=np.array(F);N=s.n*2;s.F=np.concatenate([F+i*4*k for i in range(N)]);s.m=mat('brm',rough=.45,coat=.35,attr=True);s.tree=None
    def set(s,ph,scale=1.,push=None,tree=None):
        """ph: how far the wall has moved; tree: what the hairs may not go through"""
        sh=ph/s.ds;i0=int(math.floor(sh));fr=sh-i0;idx=np.arange(s.n);P=[];C=[]
        for row in(0,1):
            h=(idx+i0+row*777)%4096;j=s.j[h];y=s.y0+(idx+1-fr+.5*row)*s.ds;b=np.stack([np.full(s.n,WX-1.2),y,.5*y+6.6-row*1.0],1);L=s.L*scale*(1+.05*j[:,0]);tip=b+np.stack([-L*.93,.06*L*j[:,1]-.05*L,-L*(.34+.10*row)+.05*L*j[:,2]],1)
            mid=(b+tip)/2+V3(0,0,.35*scale)
            if tree is not None:
                for q in range(s.n):
                    t=tip[q];h_=tree.ray_cast(Vector((WX-.9,t[1],(t[2]+b[q,2])/2)),Vector((-1,0,0)))
                    if h_[0] is not None and h_[0][0]>t[0]-.05:
                        x=h_[0][0]+.12;d=max(WX-1.2-x,.3);e=math.sqrt(max((L[q]*.96)**2-d*d,0));tip[q]=(x,t[1]-e*.80,t[2]-e*.42);mid[q]=(lerp(b[q,0],x,.62),b[q,1]-e*.20,(b[q,2]+tip[q,2])/2+.15)
            u=np.linspace(0,1,s.k);c=((1-u)**2)[None,:,None]*b[:,None]+(2*u*(1-u))[None,:,None]*mid[:,None]+(u*u)[None,:,None]*tip[:,None];P.append(c);cc=np.where((h%7==0)[:,None],V3(.30,.31,.34),V3(.055,.058,.07));C.append(cc)
        c=np.concatenate(P);col=np.concatenate(C);r=np.interp(np.linspace(0,1,s.k),[0,.8,1],[.125,.10,.05])*max(scale,.02);t=nrm_(np.gradient(c,axis=1).reshape(-1,3)).reshape(c.shape);u1=nrm_(np.cross(t,V3(0,1,.2)).reshape(-1,3)).reshape(c.shape);u2=np.cross(t,u1);a=np.array([0,.5,1,1.5])*math.pi;G=c[:,:,None]+r[None,:,None,None]*(u1[:,:,None]*np.cos(a)[None,None,:,None]+u2[:,:,None]*np.sin(a)[None,None,:,None]);s.o=mesh(s.name,G.reshape(-1,3),s.F,s.m,np.repeat(col,s.k*4,0));return s.o
def nrm_(v): return v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]
class Esc:
    def __init__(s,brush=True,k=1.,mall=True,y=(-46,62)):
        world(top=(.62,.60,.66),low=(.24,.22,.26),k=.62*k);al=mat('alu',(.52,.54,.58),.36,metal=.65,coat=.2);dk=mat('dks',(.025,.027,.034),.45,coat=.3);ye=mat('yel',(1.,.62,.02),.4,coat=.4);sk=mat('skr',(.62,.64,.68),.30,metal=.6,coat=.35);rb_=mat('rub',(.018,.018,.022),.38,coat=.6);gl=glass('glp',(.86,.95,1.),0.,.16);s.sk=[]
        for i in range(-6,9):                              # steps with grooves
            y0,z0=i*40.,i*20.;V=[];x=np.linspace(-STEP,STEP,325);g=np.where((np.arange(325)//2)%2==0,0.,-.75);n=len(x)
            v=np.concatenate([np.stack([x,np.full(n,y0+.25),z0+g-.0],1),np.stack([x,np.full(n,y0+40.),z0+g],1),np.stack([x,np.full(n,y0+0.-g*.0),z0+g-.7],1),np.stack([x,np.full(n,y0+2.5),np.full(n,z0-20.)],1)]);f=[]
            for a,b in((0,1),(2,0),(3,2)):f+=[(a*n+q,a*n+q+1,b*n+q+1,b*n+q) for q in range(n-1)]
            mesh('st%d'%i,v,f,al,smooth=False)
            bx('ye%d'%i,(-STEP,STEP),(y0+.1,y0+3.0),(z0-.5,z0+.06),ye,.02);[bx('ys%d%d'%(i,q),sorted((q*STEP,q*(STEP-3.4))),(y0+.1,y0+40),(z0-.5,z0+.07),ye,.02) for q in(-1,1)]
        Y_=(-300,420)
        for q,n in((1,'R'),(-1,'L')):
            w=lambda a,b:sorted((q*a,q*b));slab('sk'+n,w(WX,WX+3),-34,13,Y_,sk);slab('dk'+n,w(WX,WX+16),13,16,Y_,al);slab('gl'+n,w(WX+7,WX+8.2),16,86,Y_,gl);slab('hb'+n,w(WX+4,WX+11.5),86,89,Y_,al);tubes('hr'+n,[np.array([(q*(WX+7.7),a,.5*a+91.5) for a in np.linspace(*Y_,30)])],[np.full(30,3.7)],rb_,20)
            if brush:s.bar=slab('ba'+n,w(WX-1.3,WX),4.6,8.4,Y_,rb_)
        s.br=Bristles(y=y) if brush else None;s.mv=group('mvg',[slab('jn%d%s'%(i,q),sorted((q*(WX-.06),q*(WX+.4))),-34,13,(i*90.,i*90.+.5),dk) for i in range(-4,7) for q in(-1,1)]+[ball('sc%d%s%d'%(i,q,h),(q*(WX-.02),i*90+8,.5*(i*90+8)+h),.55,mat('stl',(.62,.65,.70),.28,metal=.75,coat=.3),3) for i in range(-4,7) for q in(-1,1) for h in(-3,)])
        s.ml=None
        if mall:
            r=np.random.default_rng(3);P=[bx('mfl',(-900,900),(-900,1500),(-330,-326),mat('mfl',(.74,.68,.58),.25,coat=.5),0),bx('mbk',(-900,900),(1100,1110),(-330,900),mat('mbk',(.80,.72,.62),.8),0),bx('mbf',(-900,900),(-820,-810),(-330,900),mat('mbf',(.66,.72,.78),.8),0)]
            for q in(-1,1):
                for lv in(-1,0,1):
                    P.append(bx('fl%d%d'%(q,lv),sorted((q*330,q*900)),(-800,1100),(lv*300-10,lv*300+14),mat('flm',(.88,.86,.82),.5,coat=.2),0))
                    for i in range(6):c=[(.95,.32,.16),(.10,.55,.60),(.98,.72,.20),(.42,.22,.62),(.20,.50,.90),(.90,.25,.45)][(i+lv*2+(q>0)*3)%6];y0=-780+i*310;P+=[bx('sh%d%d%d'%(q,lv,i),sorted((q*420,q*440)),(y0,y0+280),(lv*300+14,lv*300+230),mat('shm%d'%((i+lv*2+(q>0)*3)%6),c,.5,coat=.3),2.),bx('sw%d%d%d'%(q,lv,i),sorted((q*414,q*420)),(y0+30,y0+250),(lv*300+30,lv*300+190),mat('swm',(1,.93,.78),.4,emit=(1.,.86,.62),es=.95),2.)]
            s.ml=group('mallg',P)
        light((-150,-60,330),(0,30,20),980000*k,110,(1,.96,.90));light((60,240,200),(0,20,60),170000*k,90,(1,.88,.74));s.k=light((-10,-30,52),(48,14,6),15000*k,22,(1,.96,.90))
    def set(s,t,t0=0.,scale=1.,tree=None):
        d=V_*t;s.mv.location=tuple(-DV*(d%(90/DV[1])));
        if s.ml:s.ml.location=tuple(-DV*V_*(t-t0))
        if s.br:s.br.set(d*DV[1],scale,None,tree)
def tree_of(*o):
    V=[];F=[];n=0
    for q in o:
        me=q.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(q.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];V.append(v);F+=[tuple(i+n for i in p.vertices) for p in me.polygons];n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
def part(p,k): return [q[0] for q in p.parts if k in q[0].name][0]
class Rider:
    def __init__(s,**k): s.p=Person('her',**{**SHE,**k})
    def set(s,t,edge=42.,**k):
        """edge: how far to the wall (x) the outside of the right shoe reaches"""
        d=getattr(s,'d',4.);
        for i in range(4 if not hasattr(s,'d') else 3):
            p=s.pose(t,drift=d,**k);o=part(p,'shoes');v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);M=np.array(o.matrix_world);w=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];w=w[w[:,0]>w[:,0].mean()];e=edge+1.5-w[w[:,1]<w[:,1].min()+6.5,0].max();s.d=d
            if abs(e)<.12:break
            d+=e
        return p
    def pose(s,t,drift=0.,x=22.,look_=(0,0),hands=None,gaze=(0,-1,0),jaw=0.,y=8.5,lift=0.,pull=0.,lean=0.,turn=0.,**m):
        """drift: how far (cm) the right foot has gone to the wall"""
        a=math.degrees(math.asin(np.clip(drift/88.,-.3,.3)));P={};P['upperleg01.R']=[(Y,a),(X,-24*lift-6*pull)];P['lowerleg01.R']=(X,44*lift+6*pull);P['foot.R']=[(X,-14*lift),(Y,-a),(Z,TOE)];P['upperleg01.L']=(X,-20*pull);P['lowerleg01.L']=(X,38*pull);P['foot.L']=(X,-18*pull)
        P.update({'neck01':[(X,look_[1]*.4),(Z,look_[0]*.45)],'head':[(X,look_[1]*.6),(Z,look_[0]*.55)],'spine05':[(X,3+.8*math.sin(2.1*t)+lean),(Z,turn)]});P,e=s.p.mood(P=P,**m)
        if jaw:P['jaw']=(X,jaw)
        posed(s.p,P,TR(x,y,0)@RZ(math.pi)@Matrix.Scale(10,4),hands,0.,gaze=gaze,extra=e);return s.p
FX=27.                                                   # she stands here; her right shoe reaches the brush
START=((-9,-7,16),(43,10,6.5)),((-3,-6,14.5),(43,11,6.8)),dict(roll=.05,lens=32)
def relax(q=0.): return {'L':dict(at=(4,16,74),x=(.1,.12,-1),z=(-1,0,-.1),pole=(-.6,-.8,0),curl=(.35,.38,.42,.46),thumb=(.2,.2)),'R':dict(at=(52,38,106+q),x=(.18,.95,.45),z=(0,-.42,.9),pole=(.7,-.7,-.3),curl=(.35,.38,.4,.42),thumb=(.2,.25))}
def A_(end=False):                                      # not for cleaning your shoes
    s=Esc();h=Rider();R=Rail([(20.34,20.38,((-20,-16,30),(-80,30,30)),((-20,-16,30),(-72,30,30)),dict(roll=0.,lens=32)),(20.78,T,*[START[0],START[0],START[2]]),(T,T+.9,*START)]) if end else Rail([(0,.86,*START),(1.26,2.10,((-8,98,112),(24,20,136)),((-4,90,114),(25,20,137)),dict(roll=-.05,lens=32)),(2.44,2.48,((-4,90,114),(80,10,20)),((-4,90,114),(88,10,14)),dict(roll=0.,lens=32))])
    def fr(t):
        a=t-T if end else t;p=h.set(a,edge=48.2+.9*math.sin(a*TAU*1.6),x=FX,look_=(-10,16),grin=.9,squint=.25,gaze=(-.12,-1,-.25),hands=relax(),y=8.5+2.2*math.sin(a*TAU*1.6+1.2));s.set(a+20,20.,1.,tree_of(part(p,'shoes'),part(p,'pants')));R(t)
    return fr
def B_():                                               # the gap behind them
    s=Esc();R=Rail([(2.40,2.44,((-8,-6,16),(60,6,60)),((-8,-6,16),(58,6,52)),dict(roll=0.,lens=34)),(2.76,3.46,((8,-12,17),(49,6,4.)),((20,-9,13),(49.5,6,3.)),dict(roll=.06,lens=34)),(3.86,5.56,((40,-13,13.5),(50.0,9,1.2)),((43,-6,10.5),(50.1,12,3.2)),dict(roll=-.05,lens=34)),(5.90,5.94,((43,-6,10.5),(0,60,60)),((43,-6,10.5),(-6,60,68)),dict(roll=0.,lens=34))])
    def fr(t): s.set(t+20,24.,1.);R(t)
    return fr
def D_():                                               # imagine the brushes were not there
    s=Esc();h=Rider();r=np.random.default_rng(3);R=Rail([(5.86,5.90,((-10,-14,20),(46,-40,-20)),((-10,-14,20),(46,-34,-16)),dict(roll=0.,lens=32)),(6.24,7.22,((-8,-14,19),(46,12,7)),((2,-10,16),(46,13,6)),dict(roll=.05,lens=32)),(7.56,7.60,((2,-10,16),(46,60,50)),((2,-10,16),(46,66,56)),dict(roll=0.,lens=32))]);b=[o for o in bpy.data.objects if o.name.startswith('ba')]
    def fr(t):
        p=h.set(t,edge=42.,x=FX,hands=relax());k=1-S(6.50,6.86,t);s.set(t+20,26.,max(k,.01));show(k>.02,*b,s.br.o)
        for o in b:o.scale=(1,1,1);o.location=(0,0,-0*(1-k))
        R(t)
    return fr
def soften(p,g,pull):
    """the soft edge of her right shoe is drawn into the gap; g: how much, pull: how far down"""
    o=part(p,'shoes');me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);w=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.exp(-(((w[:,1]-7.5)/5.2)**2))*np.exp(-np.clip(w[:,2]-1.2,0,99)/2.4)*sm(FX+13,FX+21.5,w[:,0])*(w[:,0]>FX+5);k=(f*g)[:,None];e=np.stack([np.clip(w[:,0]+3.2*0,0,WX-.35),w[:,1]-1.6*pull*f,w[:,2]],1);tx=lerp(w[:,0],np.minimum(np.maximum(w[:,0],49.2+.9*f),WX-.25),np.clip(f*g*1.5,0,1));w[:,2]-=4.6*pull*(f**2.2);w[:,1]-=2.4*pull*f;w[:,0]=np.minimum(tx,np.where(w[:,2]<.4,WX-.25,WX-.1));I=np.linalg.inv(M);v=w@I[:3,:3].T+I[:3,3];me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.update()
def E_():                                               # your foot drifts to the side
    s=Esc(brush=False);h=Rider();R=Rail([(7.52,7.56,((-14,-26,18),(40,-60,-30)),((-14,-26,18),(40,-52,-26)),dict(roll=0.,lens=32)),(7.90,8.72,((-6,-30,20),(40,12,7)),((2,-24,17),(42,12,6)),dict(roll=.05,lens=32)),(9.06,9.10,((2,-24,17),(100,20,6)),((2,-24,17),(108,20,6)),dict(roll=0.,lens=32))])
    def fr(t): h.set(t,edge=40.+10.6*S(7.75,8.7,t),x=FX,hands=relax());s.set(t+20,28.);R(t)
    return fr
def F_():                                               # rubs, grips
    s=Esc(brush=False);h=Rider();R=Rail([(9.02,9.06,((22,-14,9),(20,60,6)),((22,-14,9),(24,54,6)),dict(roll=0.,lens=36)),(9.38,10.58,((24,-17,11),(48.5,8,3.2)),((30,-14,9),(49.5,8,2.2)),dict(roll=-.06,lens=36)),(10.92,10.96,((30,-14,9),(20,20,70)),((30,-14,9),(20,20,78)),dict(roll=0.,lens=36))],lambda t:(0,.07*math.sin(70*t)*S(9.6,10.6,t),.05*math.sin(83*t)*S(9.6,10.6,t),0))
    def fr(t): g=S(9.5,10.4,t);p=h.set(t,edge=50.9+.2*g,x=FX,hands=relax());soften(p,g,.42*S(10.2,10.9,t)+.03*math.sin(60*t)*g);s.set(t+20,29.);R(t)
    return fr
def G_():                                               # and gets dragged in
    s=Esc(brush=False);h=Rider();R=Rail([(10.88,10.92,((2,152,138),(30,20,0)),((2,152,138),(30,20,14)),dict(roll=0.,lens=30)),(11.24,12.10,((2,152,138),(30,20,92)),((8,140,136),(31,20,94)),dict(roll=.06,lens=30)),(12.44,12.48,((8,140,136),(100,20,60)),((8,140,136),(110,20,54)),dict(roll=0.,lens=30))],lambda t:(.3*math.sin(41*t),0,.3*math.sin(53*t),0))
    def fr(t):
        k=S(10.9,11.3,t);j=math.sin(24*t);p=h.set(t,edge=50.7,x=FX-3*k+.6*j,look_=(-8,20),wide=1.,pain=.6,jaw=15,gaze=(-.15,-1,-.3),pull=.45*k+.05*j,lean=10*k,turn=6*k,y=11+4*k,hands={'R':dict(at=(48,40+j,100),x=(.3,.6,-.75),z=(.3,.6,.7),pole=(.8,-.5,.2),curl=(.65,.7,.72,.75),thumb=(.4,.4)),'L':dict(at=(8,44+j*.8,82),x=(.55,.45,-.7),z=(-.6,.7,0),pole=(-.9,-.3,.2),curl=(.12,.1,.14,.18),spread=.5,thumb=(.1,.1))});soften(p,1.,.9);s.set(t+20,31.);R(t)
    return fr
def H_():                                               # the fix just tickles you
    s=Esc();h=Rider();R=Rail([(12.40,12.44,((0,-16,14),(-30,50,8)),((0,-16,14),(-24,50,8)),dict(roll=0.,lens=34)),(12.78,14.26,((4,-18,15),(45,9,6.5)),((14,-14,13),(46,10,7)),dict(roll=-.05,lens=34)),(14.60,14.64,((14,-14,13),(47,10,-40)),((14,-14,13),(47,10,-34)),dict(roll=0.,lens=34))]);b=[o for o in bpy.data.objects if o.name.startswith('ba')]
    def fr(t): k=spring(12.70,t,.42,16);p=h.set(t,edge=47.6+.7*math.sin(9*t)*S(13.3,13.6,t),x=FX,hands=relax());s.set(t+20,33.,max(k,.02),tree_of(part(p,'shoes'),part(p,'pants')));show(k>.02,*b);R(t)
    return fr
def I_():                                               # the bristles touch your shoe first
    s=Esc();h=Rider();R=Rail([(14.56,14.60,((26,-20,14),(47,8,46)),((26,-20,14),(47,8,38)),dict(roll=0.,lens=38)),(14.94,16.16,((28,-16,13),(47.6,8,6.4)),((33,-11,11.5),(47.6,8.5,6.6)),dict(roll=.06,lens=38)),(16.50,16.54,((33,-11,11.5),(100,12,7)),((33,-11,11.5),(108,12,7)),dict(roll=0.,lens=38))])
    def fr(t): p=h.set(t,edge=43.+4.4*S(14.75,15.35,t)+.3*math.sin(8*t),x=FX,hands=relax());s.set(t+20,35.,1.,tree_of(part(p,'shoes'),part(p,'pants')));R(t)
    return fr
def J_():                                               # you feel it, and you move your foot away
    s=Esc();h=Rider();R=Rail([(16.46,16.50,((-34,-52,34),(-90,10,18)),((-34,-52,34),(-80,10,18)),dict(roll=0.,lens=30)),(16.84,17.80,((-30,-56,36),(34,14,14)),((-24,-50,33),(32,14,12)),dict(roll=-.05,lens=30)),(18.14,18.18,((-24,-50,33),(30,20,90)),((-24,-50,33),(30,20,100)),dict(roll=0.,lens=30))])
    def fr(t): q=S(17.20,17.66,t);p=h.set(t,edge=47.5-10.*q+.3*math.sin(17*t)*(1-q),lift=.55*math.sin(math.pi*np.clip((t-17.2)/.46,0,1)),x=FX,hands=relax());s.set(t+20,37.,1.,tree_of(part(p,'shoes'),part(p,'pants')));R(t)
    return fr
def L_():                                               # without even thinking; it is a warning
    s=Esc();h=Rider();ph=bx('phn',(-3.6,3.6),(-.45,.45),(-7.5,7.5),mat('scr',(.02,.03,.05),.1,coat=1.),.4);sc_=bx('phs',(-3.2,3.2),(-.52,-.44),(-7.,7.),mat('phl',(.3,.6,1.),.3,emit=(.4,.7,1.),es=1.2),.2);g=group('phg',[ph,sc_])
    R=Rail([(18.10,18.14,((-4,118,150),(28,20,80)),((-4,118,150),(28,20,92)),dict(roll=0.,lens=34)),(18.48,19.24,((-8,116,140),(26,20,134)),((-2,106,141),(26,20,135)),dict(roll=.05,lens=34)),(19.58,20.04,((8,-22,20),(46,9,6.5)),((14,-19,17),(46.5,10,6.8)),dict(roll=-.05,lens=34)),(20.38,20.42,((14,-19,17),(100,30,12)),((14,-19,17),(108,30,12)),dict(roll=0.,lens=34))])
    def fr(t):
        H=relax();H['L']=dict(at=(17,53,121),x=(.55,.15,.85),z=(-.25,-.9,.25),pole=(-.8,-.3,-.7),curl=(.5,.52,.55,.6),thumb=(.45,.4));p=h.set(t,edge=38.,x=FX,look_=(4,10),grin=.55,gaze=(.05,-1,-.35),hands=H);g.matrix_world=TR(20.5,53,127.5)@RZ(.05)@RX(.45);s.set(t+20,38.5,1.,tree_of(part(p,'shoes'),part(p,'pants')) if t>19.2 else None);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=D_,D=E_,E=F_,F=G_,G=H_,H=I_,I=J_,J=L_,K=lambda:A_(True)),CUT)
