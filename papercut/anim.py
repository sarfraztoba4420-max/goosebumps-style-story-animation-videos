"""Reel: why a paper cut hurts so much. A camera that swings between the office, the fingertip and the inside of the skin. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from papercut.office import *
from papercut.skin import *
from rail import Rail
CUT=[0,1.50,2.78,4.42,7.98,11.16,13.28,19.20,22.80]
UPF=dict(x=(0.05,-.12,1),curl=(.03,.80,.86,.9),thumb=(.75,.75),pole=(-.9,.2,-.6))       # index finger up, the others closed
def redtip(w):
    """a small red line on the tip of the right index finger"""
    h=w.p.h;o,mv,f,off,u=w.p.parts[0];b='finger2-3.R';c,B,x,y,z=handinfo(h,'R');p=lerp(h.head[b],h.tail[b],.55)-z*.09;a=o.data.color_attributes['Col'].data;C=np.empty(len(a)*4,np.float32);a.foreach_get('color',C);C=C.reshape(-1,4);k=np.exp(-(np.linalg.norm(h.V[u]-p,axis=1)/.085)**2);C[:,:3]=mix(C[:,:3],[.70,.02,.02],np.clip(k*1.3,0,1));a.foreach_set('color',C.astype(np.float32).ravel())
def A_():                                               # the sheet slides over the fingertip and leaves a thin red line
    T=Tip();c=V3(0,-6,ZC)
    R=Rail([(0,1.22,((5.,-47,3.),c+V3(0,0,1.2)),((.505,-26.45,-4.71),c+V3(.257,0,.044)),dict(roll=-.08,lens=50)),(1.60,1.64,((26,-40,14),(60,20,20)),((28,-40,14),(66,20,20)),dict(roll=.1,lens=42))])
    def fr(t): e=T0c(t);T.sheet(e,0.,wob=.2*math.sin(9*t));T.set(e-.1,.10*S(.5,1.,t),.75*S(.35,1.1,t));R(t)
    return fr
T0c=lambda t:1.7-10.5*S(-.35,.80,t)-6*S(.8,1.5,t)       # where the corner of the sheet is
def B_():                                               # he pulls the hand back and yelps
    office();w=Worker();redtip(w);Sh=Sheet();h=w.head
    R=Rail([(1.36,1.40,(h+V3(-9,-10,2),h+V3(-14,0,1)),(h+V3(-9,-10,2),h+V3(-12,0,1)),dict(roll=-.1,lens=45)),(1.74,2.45,(h+V3(-1.0,-12.0,-.2),h+V3(-.95,0,-1.25)),(h+V3(-.8,-9.8,-.1),h+V3(-.95,0,-.95)),dict(roll=.05,lens=45)),(2.72,2.8,(h+V3(-1.9,-7.6,-.7),h+V3(-2.15,-3.4,-.95)),(h+V3(-1.95,-6.8,-.75),h+V3(-2.15,-3.4,-.95)),dict(roll=-.06,lens=50))])
    def fr(t):
        a=t-1.50;k=S(1.5,1.72,t);sh=math.sin(38*a)*math.exp(-2.6*max(a-.12,0))*S(.1,.2,a);q=S(2.12,2.36,t);H={'R':dict(at=h+V3(-2.15+.30*sh,-3.3,-2.0-2.2*(1-k)+.12*abs(sh)),z=(.10,1,.15),**UPF),'L':dict(at=h+V3(3.3,-3.6,-3.4),x=(-.35,-.6,.75),z=(.5,-.4,.75),pole=(1,.3,-.6),curl=(.45,.5,.55,.6),thumb=(.5,.3))};Sh.put(h+V3(2.8,-4.1,-2.9),(1,.25,.1),(.12,-.35,1.),.10,t)
        w.set(t,H,turn=-6-14*q,nod=-9*k*(1-q)+6*q,tilt=-6*k,lean=-4*k*(1-q),gaze=lerp(V3(-.12,-1,.05),V3(-.42,-1,-.22),q),jaw=24*k*(1-q)+7*q,pain=k,squint=.30*k*(1-S(1.95,2.15,t))*(.6+.4*math.sin(31*t)),wide=.55*k*(1-q));R(t)
    return fr
def C_():                                               # it barely even bleeds: one small drop. Then into the edge of the sheet
    T=Tip();c=V3(0,-7,ZC);e=V3(5.6,-13.,-4.6)
    R=Rail([(2.66,2.70,((-9,-52,2),(-34,0,-9)),((-9,-52,2),(-28,0,-9)),dict(roll=-.06,lens=50)),(2.98,3.95,((1.6,-32,-6.5),c),((.9,-22.5,-8.),c+V3(.7,0,0)),dict(roll=.05,lens=50)),(4.36,4.44,((7.,-25,2.),(3.4,-11.4,-9.6)),((5.2,-18.,-4.8),(3.2,-11.4,-9.7)),dict(roll=-.10,lens=50))])
    def fr(t):
        q=snap(3.92,4.28,t);T.sheet(lerp(-26,8.5,q),4.2,wob=.5*math.sin(4*t)*(1-q)+.2);T.set(-9,.12+.05*math.sin(5*t),.80,.72*spring(3.02,t,.42,13)*S(3.0,3.05,t));show(t>3.9,T.o);R(t)
    return fr
def D_():                                               # the edge isn't smooth: jagged, like a saw
    E=Edge()
    R=Rail([(4.40,4.62,((9.,-90,34),(2,0,0)),((8.,-62,24),(1,0,0)),dict(roll=-.10,lens=50)),(5.02,6.35,((-8.,-24,8.5),(-2.,0,-.2)),((3.,-17,5.6),(3.5,0,-.2)),dict(roll=.05,lens=50)),(6.72,7.10,((9.,-19,9.5),(4.,0,-1.4)),((8.,-20,10.),(3.6,0,-1.6)),dict(roll=-.07,lens=46)),(7.24,7.72,((7.4,-21,10.5),(3.2,0,-2.0)),((5.4,-22,11.),(2.,0,-2.2)),dict(roll=-.05,lens=46)),(7.96,8.0,((4.,-24,20),(2,4,-30)),((4.,-24,20),(2,4,-34)),dict(roll=0.,lens=46))])
    def fr(t): q=snap(7.02,7.36,t);x=lerp(-95,0,q)+5.*math.sin(15*(t-7.36))*S(7.36,7.46,t);put(E.saw,(x,.4,-4.6),(0,0,0));show(q>0,E.saw);R(t)
    return fr
def skinlights(): light((0,1.5,10),(0,1.5,0),420,5);world(top=(.10,.50,.62),low=(.03,.28,.40));light((-5,-8,8),(0,0,-1),640,4);light((6,-6,2),(0,0,-1),260,5,(1,.93,.85));light((2,9,6),(0,0,1),420,4)
def E_():                                               # it rips the skin open, right where the nerves are packed tight
    skinlights();s=Slab('E',.95,seed=2,n=34);y=np.linspace(-.75,7.2,900);z=np.r_[0,np.linspace(.02,1,60)**1.5]*8.5;Y,Z=np.meshgrid(y,z,indexing='ij');J=.105*Edge.jag(Y*9)*np.exp(-Z/.35);o=mesh('blade',np.stack([0*Y,Y,Z-J],-1),gridfaces(900,61),mat('bladep',tuple(PAPERC),.75,bump=.35,bscale=6,bdist=.03));q=o.modifiers.new('t','SOLIDIFY');q.thickness=.11;q.offset=0
    bits=Dust(70,5,mat('flk',(.93,.70,.56),.5),.075,'flk');r=np.random.default_rng(1);t0=r.uniform(8.2,9.0,70);yy=r.uniform(-.1,2.5,70)
    R=Rail([(7.90,7.94,((3.6,-9,8.5),(0,1,30)),((3.6,-9,8.5),(0,1,24)),dict(roll=0.,lens=48)),(8.16,8.95,((4.4,-8.2,3.6),(.1,.3,.35)),((3.0,-6.6,2.1),(.0,.1,.05)),dict(roll=-.07,lens=48)),(9.38,10.9,((-1.7,-7.8,.5),(-.1,0,-.95)),((.9,-6.3,-.5),(.1,0,-.95)),dict(roll=.05,lens=48)),(11.26,11.3,((1.2,-7,-.5),(12,0,2)),((1.2,-7,-.5),(14,0,2)),dict(roll=.05,lens=48))])
    def fr(t):
        a=S(8.02,8.30,t);saw=math.sin(21*(t-8.2))*S(8.2,8.3,t)*(1-S(8.95,9.05,t));zb=lerp(2.6,.12,a)-.92*S(8.25,8.95,t)+9*S(9.02,9.45,t)**2;o.location=(.0,.55*saw-3.0*S(9.0,9.4,t)*0,zb);show(t<9.5,o);cut=S(8.28,8.95,t);G=.005+.055*cut+.20*snap(9.0,9.35,t)+.012*math.sin(13*t)*S(9.4,9.6,t);k=S(9.30,9.75,t);hit=S(8.45,8.8,t)
        s.set(G,t,es=.18+.25*hit+1.0*k+.25*k*math.sin(14*t),fire=max(.4*hit,k),ends=max(.5*hit,k),lift=.05+.05*cut,rate=1.9);bits.set(np.stack([r.normal(0,.0,70)+.08*np.sign(yy-1.2),yy-.1,0*yy+.08],1),t-t0,.7,(0,-.5,2.6),.55,5.);R(t)
    return fr
def F_():                                               # follow, because here's the cruel part
    office();w=Worker();redtip(w);h=w.head
    R=Rail([(11.02,11.06,(h+V3(-7,-10,1),h+V3(-16,0,0)),(h+V3(-7,-10,1),h+V3(-14,0,0)),dict(roll=-.08,lens=45)),(11.40,12.95,(h+V3(-1.3,-9.6,-.2),h+V3(-.40,0,-.95)),(h+V3(-.5,-7.6,-.1),h+V3(-.30,0,-.65)),dict(roll=.04,lens=48)),(13.22,13.3,(h+V3(-1.3,-7.4,-1.0),h+V3(-1.45,-3.1,-1.25)),(h+V3(-1.35,-6.6,-1.05),h+V3(-1.45,-3.1,-1.25)),dict(roll=-.04,lens=50))])
    def fr(t):
        q=S(12.20,12.42,t);b=.5+.5*math.sin(9*t);H={'R':dict(at=h+V3(-1.45,-3.0,-2.35+.05*math.sin(5*t)),z=(.05,1,.12),**UPF),'L':dict(at=h+V3(-.55,-2.7,-4.1),x=(-.8,-.45,.35),z=(.3,-.8,.4),pole=(1,.2,-.7),curl=(.5,.55,.6,.6),thumb=(.4,.3))}
        w.set(t,H,turn=lerp(-14,2,q),nod=lerp(12,-1,q),tilt=lerp(4,-7,q),gaze=lerp(V3(-.22,-1,-.32),V3(.02,-1,.0),q),jaw=lerp(5+2*b,2,q),pain=lerp(.65,1.,q),squint=lerp(.22,.0,q),wide=.25*q);R(t)
    return fr
def G_():                                               # a deep cut bleeds and gets covered; the shallow one stays open
    skinlights();light((9.4,-8,8),(9.4,0,-1),640,4);light((15,-6,2),(9.4,0,-1),260,5,(1,.93,.85));d=Slab('D',3.5,0.,seed=5,small=True,n=22);s=Slab('S',.85,9.4,seed=2,small=True,n=30);bl=Blood(d);na=130;r=np.random.default_rng(7);air=Swarm('air',na,glow('airm',(.62,.90,1.),1.25,.9),sub=2);air.o.visible_shadow=False;ax=r.normal(0,1,na);ay=r.uniform(-.25,1.8,na);ap=r.uniform(0,1,na);o=V3(9.4,0,0)
    R=Rail([(13.24,13.52,((1.8,-17,3.),(0,0,-1.2)),((1.2,-13.6,2.4),(0,0,-1.1)),dict(roll=-.05,lens=48)),(13.70,15.42,((-2.2,-11.4,3.2),(0,0,-1.0)),((1.2,-10.2,2.5),(0,0,-.75)),dict(roll=.04,lens=48)),(15.78,16.85,(o+V3(-2.6,-11.2,3.0),o+V3(0,0,-.95)),(o+V3(-1.2,-9.4,2.4),o+V3(0,0,-.85)),dict(roll=-.05,lens=48)),(17.18,18.98,(o+V3(-1.0,-5.4,1.0),o+V3(0,0,-.55)),(o+V3(.9,-4.5,.7),o+V3(0,0,-.50)),dict(roll=.05,lens=48)),(19.34,19.4,(o+V3(1.2,-4.8,.8),o+V3(12,0,3)),(o+V3(1.2,-4.8,.8),o+V3(14,0,3)),dict(roll=.05,lens=48))])
    def fr(t):
        near=t<16.0
        if near:
            G=.80;f=S(13.62,14.38,t);cl=S(14.44,15.05,t);d.set(G,t,es=.75*(1-.75*cl),fire=(1-f)*.9,ends=1-S(13.7,14.3,t),lift=.10,col=lerp(YEL,V3(.60,.42,.10),cl));bl.set(G,lerp(-3.3,.03,f),.42*S(14.1,14.5,t)+.02*math.sin(6*t)*(1-cl),cl,t)
        if t>15.4:
            k=S(17.0,17.5,t);G=.30+.02*math.sin(4*t);s.set(G,t,es=.55+.75*k+.35*k*math.sin(15*t),fire=.6+.5*k,ends=.9+.5*k,lift=.10,rate=1.5+.6*k);u=(ap+t*.85)%1.;x=9.4+ax*(.95*(1-u)**1.2)*.9+.07*np.sin(9*u+ap*20);z=lerp(2.3,-.55,u**.85)+.05*np.sin(7*t+ap*9);x=np.where(z<0,9.4+(x-9.4)*.22,x);air.set(np.stack([x,ay*.7-.28,z],1),.027*S(16.9,17.2,t)*np.sin(math.pi*np.clip(u*1.02,0,1))**.4*(1+.4*np.sin(ap*50)))
        else:show(False,air.o)
        show(near,*[q for q in bpy.data.objects if q.type=='MESH' and (q.name.startswith(('Dtop','Dcut','Dwall')) or q.name in('nvD','veD','puD','knD','bfD','btD'))]);show(t>15.4,*[q for q in bpy.data.objects if q.type=='MESH' and (q.name.startswith(('Stop','Scut','Swall')) or q.name in('nvS','veS','puS','knS','air'))]);R(t)
    return fr
def I_():                                               # every time you use that finger, it opens again. That's why (and the first picture)
    T=Tip();c=V3(0,-6,ZC);b=lambda t:46*(S(19.35,19.62,t)*(1-S(19.86,20.10,t))+S(20.30,20.52,t)*(1-S(20.72,21.05,t)))
    R=Rail([(19.10,19.14,((-14,-44,-8),(-20,0,-9)),((-13.6,-44,-8),(-19,0,-9)),dict(roll=-.06,lens=50)),(19.46,20.95,((13,-44,-19),(0,-5,-12.6)),((9,-39,-14),(0,-5,-11.6)),dict(roll=-.05,lens=50)),(21.18,22.02,((1.8,-25,-7.5),c+V3(.2,0,.1)),((.8,-21.,-8.5),c+V3(.2,0,0)),dict(roll=.05,lens=50)),(22.80,22.9,((5.,-47,3.),c+V3(0,0,1.2)),((4.63,-45.3,2.4),c+V3(.02,0,1.1)),dict(roll=-.08,lens=50))])
    def fr(t):
        o=S(19.86,20.1,t)*(1-S(20.3,20.5,t))*.55+snap(20.98,21.35,t);j=S(22.10,22.75,t);o=o*(1-j)+.0*j;q=S(22.05,22.60,t);x=lerp(-34,1.7+8.8*0+T0c(0)-1.7,q);T.sheet(x,3.5*(1-S(22.35,22.7,t)),wob=.0);show(t>22.05,T.o)
        T.set(-9 if t<22.42 else T0c(0)-.1,o+.06*math.sin(9*t)*(1-j)*S(21.3,21.5,t),lerp(.80+.20*S(21.0,21.3,t),0.,j),.62*spring(21.36,t,.4,13)*S(21.34,21.4,t)*(1-S(22.0,22.3,t)),b(t));R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,I=I_),CUT)
