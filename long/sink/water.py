"""Water, light and the person of long video 2. 1 unit = 10 cm in the scenes with the person."""
from people import *
from props import *
from follow import finger
import kit,follow,json
from long.sink.depth import depth
TL=json.load(open(ROOT+'/long/sink/timeline.json'));WORDS=json.load(open(ROOT+'/long/sink/words.json'));SHOT=next((s for s in TL['shots'] if s['id']==os.environ.get('SHOT')),TL['shots'][0]);A0=SHOT['a'];DUR=SHOT['n']/24;NT=SHOT['f0']/24;SEC=SHOT['sec']
FT=lambda t:depth(NT+t-A0)                               # depth at a scene's own time
def look(l,g,f=50,*a,**k): kit.look(l,g,f,*a,**k)        # wide.py replaces the camera
U=lambda t:S(0,1,(t-A0)/DUR);LU=lambda t:(t-A0)/DUR      # 0..1 through the shot
def when(word,nth=0):
    """scene time at which a word of this line is said"""
    i=TL['shots'].index(SHOT);j=i
    while not TL['shots'][j]['text']:j-=1
    k=i+1
    while k<len(TL['shots']) and not TL['shots'][k]['text']:k+=1
    q=TL['shots'][k-1];a,b=TL['shots'][j]['f0']/24,(q['f0']+q['n'])/24;return A0+[w[0] for w in WORDS if a-.01<=w[0]<b and w[2].lower().strip('.,?!')==word][nth]-NT
TR=lambda x,y,z:Matrix.Translation((x,y,z));RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');SC=lambda k:Matrix.Scale(max(k,1e-3),4)
r3=lambda M:np.array(M.to_3x3())
# colour of the water: middle of the picture, edges; colour and strength of the light from above
DK=[0,33,130,400,656,1700,3280,36000];TOP=[(.20,.78,.86),(.09,.56,.78),(.025,.33,.62),(.012,.18,.46),(.008,.11,.36),(.006,.050,.19),(.005,.026,.095),(.005,.022,.082)];LOW=[(.02,.36,.58),(.008,.20,.42),(.003,.08,.25),(.0015,.035,.14),(.001,.018,.085),(.0006,.006,.030),(.0004,.0025,.014),(.0004,.002,.012)];SUN=[(1,1,.95),(.75,.97,1),(.45,.82,1),(.30,.65,1),(.22,.52,1),(.2,.45,1),(.2,.45,1),(.2,.45,1)];SK=[1.,.9,.75,.6,.5,.22,.10,.09]
def tone(ft): x=math.log(max(ft,0)+12);q=[math.log(d+12) for d in DK];g=lambda T:np.array([np.interp(x,q,[c[i] for c in T]) for i in range(3)]);return g(TOP),g(LOW),g(SUN),float(np.interp(x,q,SK))
class Sea:
    """water at a depth. set(ft) can change it during a shot; c, r: middle and size of the subject; key: strength of the picture light"""
    def __init__(s,ft,c=(0,0,0),r=10.,key=1.,cy=.95,soft=1.05,fill=1.):
        t,l,q,k=tone(ft);world(top=tuple(t),low=tuple(l),k=.5,cy=cy,soft=soft);w=sc.world.node_tree.nodes;s.e=[n for n in w if n.type=='VALTORGB'][0].color_ramp.elements;s.b=[n for n in w if n.type=='BACKGROUND'][1];c=V3(*c);s.key=key;s.f=fill;e=r*r*.9;s.r=r
        s.L=[light(c+V3(-.35,-.55,1.25)*r,c,e*9,r*.7),light(c+V3(.75,-.85,.15)*r,c,e*3,r*.6),light(c+V3(.25,1.0,.55)*r,c,e*7,r*.6)];s.E=e;s.set(ft)
    def set(s,ft):
        t,l,q,k=tone(ft);dp=1-k
        for e,c in zip(s.e,(t,l)):e.color=(*map(float,c),1)
        s.b.inputs[1].default_value=float(.42*k+.02);K=s.key
        for o,m,c in zip(s.L,(9*(.62+.38*k),2.6*(1.25-.25*k),7.5*(2.1-1.1*k)),(q,lerp(q,(.62,.86,1),.6),lerp((.8,.97,1),(.12,.55,1),dp))):o.data.energy=float(s.E*m*K*(s.f if m<3 else 1));o.data.color=tuple(map(float,c))
        return s
class Snow:
    """little specks in the water that stream past (up, when you sink)"""
    def __init__(s,n=420,box=(34,30,30),c=(0,4,0),size=.05,seed=3,col=(.75,.93,1.),es=.9,a=.55,name='snow',near=None):
        g=np.random.default_rng(seed);s.B=V3(*box);s.c=V3(*c);s.p=g.uniform(0,1,(n,3))*s.B;s.z=size*g.uniform(.25,1,n)**1.6;s.q=g.uniform(0,TAU,n);s.s=Swarm(name,n,glow(name+'m',col,es,a),sub=1);s.s.o.visible_shadow=False;s.near=near
    def set(s,t,v=6.,x=0.):
        P=s.p+np.stack([.5*np.sin(.7*t+s.q)+x*t,.4*np.cos(.6*t+s.q),v*t+0*s.q],1);P=P%s.B-s.B/2+s.c;e=np.minimum(1,(s.B[2]/2-np.abs(P[:,2]-s.c[2]))/2.);k=s.z*np.clip(e,0,1);s.s.set(P,np.stack([k,k,k*(1+.05*abs(v))],1))
class Bubs:
    """air bubbles that rise, wobble and stay close to a point; rate: how many are there"""
    def __init__(s,n=60,seed=5,size=.28,name='bub',rim=.62):
        g=np.random.default_rng(seed);s.n=n;s.p=g.uniform(0,1,(n,4));s.z=size*g.uniform(.18,1,n)**1.5;m=glass(name+'m',(.7,.95,1),.10,rim);s.s=Swarm(name,n,m,sub=3);s.s.o.visible_shadow=False;s.h=Swarm(name+'h',n,glow(name+'hm',(1,1,1),1.4,.95),sub=1);s.h.o.visible_shadow=False
    def set(s,c,t,H=14.,v=9.,sp=1.2,k=1.,t0=-99):
        u=(s.p[:,0]+t*v/H)%1;a=s.p[:,1]*TAU;r=sp*(.25+1.1*u)*s.p[:,2]**.5;b=t-u*H/v;on=(b>t0)*k;C=np.asarray(c,float)+np.stack([r*np.cos(a)+.35*u*np.sin(6*t+a*3),r*np.sin(a),u*H],1);z=s.z*np.minimum(1,u*9)*np.minimum(1,(1-u)*6)*(.7+.7*u)*on+1e-5;w=.13*np.sin(11*t+a*5);s.s.set(C,np.stack([z*(1+w),z*(1+w),z*(1-1.4*w)],1));s.h.set(C+np.stack([-.38*z,-.62*z,.62*z],1),z*.13)
class Rays:
    """soft shafts of sunlight from above"""
    def __init__(s,n=9,H=34.,W=26.,y=9.,seed=2,a=.20,col=(.80,.98,1.),z=17.):
        g=np.random.default_rng(seed);s.n=n;s.a=a;s.H=H;s.z=z;s.x=np.linspace(-W,W,n)+g.normal(0,1.5,n);s.y=y+g.uniform(-3,5,n);s.w=g.uniform(1.2,3.6,n);s.q=g.uniform(0,TAU,n);s.k=g.uniform(.4,1,n);u=np.linspace(0,1,13);v=np.linspace(0,1,14);s.Ug,s.Vg=np.meshgrid(u,v,indexing='ij');s.F=np.concatenate([gridfaces(13,14)+i*182 for i in range(n)]);s.m=glow('ray',tuple(col),1.,1.,attr=True);s.c=np.asarray(col)
    def set(s,t,k=1.):
        P=[];C=[]
        for i in range(s.n):
            w=s.w[i]*(.5+1.3*s.Vg)*(1+.15*math.sin(.9*t+s.q[i]));x=s.x[i]*(.45+.55*s.Vg)+w*(s.Ug-.5)+.7*math.sin(.5*t+s.q[i])*s.Vg;P.append(np.stack([x,0*x+s.y[i],s.z-s.H*s.Vg],-1).reshape(-1,3));al=np.sin(s.Ug*math.pi)**2*(1-s.Vg)**1.1*np.minimum(1,s.Vg*6+.4)*s.a*s.k[i]*(.65+.35*math.sin(1.7*t+2*s.q[i]))*k;C.append(np.dstack([np.broadcast_to(s.c,al.shape+(3,)),al]).reshape(-1,4))
        o=mesh('rays',np.concatenate(P),s.F,s.m,np.concatenate(C));o.visible_shadow=False;show(k>.01,o)
# ---------- the person ----------
RED=V3(.80,.020,.015)
def you(suit=False,**k):
    p=Person('you','male',hair='short',haircol=(.10,.045,.018),shirt=(.012,.014,.022) if suit else tuple(RED),pants=(.012,.014,.022) if suit else (.03,.07,.20),shoes=(.85,.86,.88) if not suit else (.03,.03,.035),sleeve='long' if suit else 'short',eye=(.10,.05,.02),**k);p.b0=V3(0,0,8.8);return p
def shirtcol(ft): k=1-math.exp(-(max(ft,0)/62)**2.2);return lerp(RED,V3(.020,.020,.026),k)
JAW=lambda a:{'jaw':((1,0,0),a)}
def body(p,c,R,H=None,P=None,**k):
    """put the person with the middle of the body at c, turned by the matrix R; hands are given in the person's own directions"""
    R=r3(R);loc=np.asarray(c,float)-R@p.b0;H={sd:{**q,'at':np.asarray(q['at'],float)+loc} for sd,q in (H or {}).items()};return p.act(dict(P or {}),tuple(loc),0.,H or None,rot=R,**k)
def arms(t,f=0.,w=1.,x=4.3,y=-4.6,z=13.6):
    """arms that float in front of a body that sinks on its back"""
    return {sd:dict(at=(q*(x+.35*w*math.sin(1.7*t+q+f)),y+.45*w*math.sin(1.4*t+2*q+f),z+.5*w*math.sin(1.2*t+1.3*q+f)),x=(q*.45,-.85,.25),z=(q*.35,.25,1),pole=(q*.9,.3,-.5),curl=(.16,.22,.28,.34),thumb=(.12,.12),spread=.15) for sd,q in(('R',-1),('L',1))}
def legs(t,a=34,b=46,f=0.): return {'upperleg01.L':((1,0,0),-a-6*math.sin(1.3*t+f)),'upperleg01.R':((1,0,0),-a*.6-6*math.sin(1.5*t+1+f)),'lowerleg01.L':((1,0,0),b+7*math.sin(1.4*t+f)),'lowerleg01.R':((1,0,0),b*.8+7*math.sin(1.2*t+2+f)),'foot.L':((1,0,0),24),'foot.R':((1,0,0),24)}
def kick(t,k=1.,w=9.,phase=0.): return {'upperleg01.L':((1,0,0),-8-26*k*math.sin(w*t+phase)),'upperleg01.R':((1,0,0),-8+26*k*math.sin(w*t+phase)),'lowerleg01.L':((1,0,0),14+14*k*(1+math.sin(w*t+phase-1.1))),'lowerleg01.R':((1,0,0),14+14*k*(1-math.sin(w*t+phase-1.1))),'foot.L':((1,0,0),24),'foot.R':((1,0,0),24)}
def sinkpose(p,t,c=(0,0,0),rz=1.45,rx=-1.02,f=0.,gaze=(0,-1,0),**k):
    """the picture of the video: sinking on the back, arms and legs trailing upwards"""
    R=RZ(rz+.10*math.sin(.5*t+f))@RX(rx+.08*math.sin(.8*t+f))@RY(.10*math.sin(.7*t+1+f));P=legs(t,f=f);P['head']=((1,0,0),6+5*math.sin(.9*t));P['spine03']=((1,0,0),7);P.update(JAW(k.pop('jaw',2.)));return body(p,np.asarray(c,float)+V3(0,0,.25*math.sin(1.1*t)),R,arms(t,f),P,gaze=gaze,**k)
