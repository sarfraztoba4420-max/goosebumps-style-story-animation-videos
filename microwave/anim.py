"""Reel: why a microwave door is full of tiny holes. 1 unit = 1 cm; the inside of the oven is x -17..17, y 0..33, z 0..21 and the door is at y=0. The holes are drawn bigger than in life. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
from functools import partial
Rail=partial(Rail,keep=.5)                                                      # shorter swings in and out, so that no frame shows only the background
from pizza.parts import Pizza
T=23.80;CUT=[0,2.78,4.66,7.84,9.58,12.02,13.92,15.86,17.66,20.96,22.40,T]
LAM=12.2;SHE=dict(sex='female',hair='bob',haircol=(.018,.012,.012),shirt=(.92,.30,.42),pants=(.10,.13,.24),shoes=(.8,.8,.8),tone=(.50,.27,.16),eye=(.06,.03,.015),sleeve='long',fineeye=True)
WL=lambda:glow('wavem',(1.,.16,.02),1.25)
def meshmat(p=.62,r=.235):
    """black metal with a pattern of round holes in the x-z plane"""
    if 'holes' in MC:return MC['holes']
    m=mat('holes',(.012,.012,.015),.38,metal=.3,coat=.25);n=m.node_tree.nodes;L=m.node_tree.links.new;b=n.get('Principled BSDF');a=n.new('ShaderNodeAttribute');a.attribute_name='rest';s=n.new('ShaderNodeSeparateXYZ');L(a.outputs['Vector'],s.inputs[0])
    def M(op,x,y=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((x,y)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L(v,q.inputs[i])
        return q.outputs[0]
    h=p*.866;row=M('FLOOR',M('DIVIDE',s.outputs[2],h));odd=M('MULTIPLY',M('FLOORED_MODULO',row,2.),.5);u=M('SUBTRACT',M('FLOORED_MODULO',M('ADD',M('DIVIDE',s.outputs[0],p),odd),1.),.5);v=M('SUBTRACT',M('FLOORED_MODULO',M('DIVIDE',s.outputs[2],h),1.),.5);d=M('SQRT',M('ADD',M('POWER',M('MULTIPLY',u,p),2.),M('POWER',M('MULTIPLY',v,h),2.)));L(M('GREATER_THAN',d,r),b.inputs['Alpha']);return m
class Oven:
    def __init__(s,holes=True,cut=False,lamp=1.):
        wh=mat('ovw',(.86,.87,.88),.30,coat=.6);dk=mat('ovd',(.025,.027,.032),.25,coat=.9);inn=mat('ovi',(.80,.79,.76),.35,coat=.4);s.P=[]
        for n,x,y,z in(('b',(-17,17),(33,33.6),(0,21)),('f',(-17.6,17.6),(0,33.6),(-.6,0)),('t',(-17.6,17.6),(0,33.6),(21,21.6)),('r',(17,17.6),(0,33),(0,21)),('l',(-17.6,-17),(0,33),(0,21))):
            o=bx('oi'+n,x,y,z,inn,.02)
            if cut and n=='l':show(False,o)
        for n,x,y,z in(('b',(-20,31),(34,35),(-3,24)),('f',(-20,31),(0,35),(-3,-1.6)),('t',(-20,31),(0,35),(22.6,24)),('r',(29.6,31),(0,35),(-3,24)),('l',(-20,-18.6),(0,35),(-3,24))):
            o=bx('oo'+n,x,y,z,wh,.4)
            if cut and n=='l':show(False,o)
        pn=bx('pan',(18.4,31),(-1.8,0),(-3,24),dk,.4);d=[bx('dl',(-20,-14.2),(-1.9,0),(-3,24),wh,.35),bx('dr',(14.2,18.2),(-1.9,0),(-3,24),wh,.35),bx('dt',(-14.3,14.3),(-1.9,0),(19.2,24),wh,.3),bx('db',(-14.3,14.3),(-1.9,0),(-3,2.0),wh,.3)]
        hd=tubes('hdl',[path((0,0,0),(0,-3,0),(0,-3,16),(0,0,16),n=40,k=2)],[np.full(40,.75)],mat('trg',(.75,.76,.78),.25,metal=.8),16);hd.location=(16.4,-1.7,2.6);d.append(hd)
        if holes:X_=np.array([(-14.3,-.9,1.9),(14.3,-.9,1.9),(14.3,-.9,19.3),(-14.3,-.9,19.3)]);s.m=mesh('mesh',X_,[(0,1,2,3)],meshmat(),smooth=False);d.append(s.m)
        g=mesh('glass',np.array([(-14.3,-1.6,1.9),(14.3,-1.6,1.9),(14.3,-1.6,19.3),(-14.3,-1.6,19.3)]),[(0,1,2,3)],glass('gl',(.92,.97,1.),0.,.12),smooth=False);d.append(g);s.d=group('door',d)
        bx('dsp',(20,29.4),(-1.95,-1.7),(17,21.4),mat('dsb',(.01,.05,.05),.3,coat=.8),.1);q=text('clk','1:23',3.2,.02,mat('lcd',(.1,.9,.6),.4,emit=(.15,1.,.6),es=2.2));q.matrix_world=TR(24.7,-2.0,19.2)@RX(math.pi/2)
        for i in range(12):bx('kb%d'%i,(20.2+3.2*(i%3),22.8+3.2*(i%3)),(-2.05,-1.7),(13.4-2.9*(i//3),15.6-2.9*(i//3)),mat('kbm',(.16,.17,.19),.4,coat=.4),.3)
        bx('kgo',(20.2,29.2),(-2.05,-1.7),(.2,2.8),mat('kgm',(.05,.62,.22),.35,coat=.6),.4)
        lathe('tur',[(0,.9),(14.4,.9),(14.8,1.6),(15.1,1.6),(14.9,.6),(0,.6)],glass('gl2',(.8,.95,1.),.25,.35),72).location=(0,16.5,0);lathe('trk',[(0,.6),(3,.6),(3.4,0),(0,0)],mat('trm',(.7,.7,.7),.4),32).location=(0,16.5,0);s.pz=Pizza();s.pg=group('pzg',[bpy.data.objects['pizza']]+[o for o,_ in s.pz.pp])
        s.l=[light((13,24,19.5),(0,12,2),3000*lamp,7,(1,.78,.46)),light((-9,8,20.6),(0,14,2),1500*lamp,8,(1,.86,.62))]
        for o in s.l:o.data.shape='DISK'
    def set(s,t,rattle=0.,spin=True):
        s.pg.matrix_world=TR(0,16.5,1.5)@RZ(.6*t if spin else 0)@Matrix.Scale(1.42,4);j=rattle;s.d.matrix_world=TR(.12*j*math.sin(71*t),-.35*j*abs(math.sin(38*t)),.10*j*math.sin(53*t))
class Room:
    """kitchen in front of the oven (y<0) and around it"""
    def __init__(s,k=1.,front=True):
        world(top=(.55,.50,.42),low=(.18,.22,.30),k=.62*k);cb=mat('cabm',(.06,.26,.24),.42,coat=.35);tl=mat('tile',(.86,.83,.76),.35,coat=.4);wo=mat('wo',(.52,.29,.12),.5,coat=.25)
        bx('wal2',(-260,260),(36,40),(-150,140),tl,0);[bx('up%d'%i,x,(6,36),(-3,92),cb,1.) for i,x in enumerate(((-74,-21.5),(-130,-76),(32.5,86),(88,142)))];bx('upt',(-20.5,31.5),(6,36),(26,92),cb,1.);bx('cnt',(-200,200),(-24,36),(-64,-60),wo,1.);bx('lo',(-200,200),(-18,36),(-148,-64.5),cb,1.);[ball('kn%d'%i,(x,4.6,4),1.6,mat('brs',(.86,.55,.16),.25,metal=.9),3) for i,x in enumerate((-27,-82,38,94))]
        for i in range(9):bx('gr%d'%i,(-260,260),(35.6,36.02),(-59+i*7.2,-58.6+i*7.2),mat('grt',(.60,.56,.50),.8),0)
        bx('flr',(-300,300),(-420,40),(-152,-150),mat('flw',(.42,.25,.12),.5,coat=.2),0)
        if front:                                          # what you see when you look out of the oven
            bx('fw',(-300,300),(-404,-400),(-150,160),mat('fwm',(.80,.60,.36),.8),0);bx('win',(-150,-40),(-400,-398),(-30,100),mat('winm',(.7,.9,1),.5,emit=(.65,.85,1.),es=1.6),1.);bx('fr',(60,160),(-398,-330),(-150,70),mat('frm',(.80,.12,.10),.3,coat=.7),6.);lathe('lp',[(0,30),(8,30),(26,0),(25,0),(0,24)],mat('lpm',(1,.8,.45),.4,emit=(1,.68,.3),es=2.4),48).location=(30,-300,80)
        light((-90,-150,120),(0,-10,0),330000*k,80,(1,.94,.86));light((110,-120,30),(0,-10,0),110000*k,70,(1,.80,.60))
class Wave:
    """a microwave: a thick glowing wiggle that travels along a line"""
    def __init__(s,n): s.n=n;s.nm='wave'
    def set(s,L,r=.42,a=2.6,n=130):
        """L: list of (start, end, phase, up, how much 0..1)"""
        Q=[];W_=[]
        for i in range(s.n):
            A,B,ph,up,k=L[i] if i<len(L) else ((0,0,0),(1,0,0),0,(0,0,1),0);A=np.asarray(A,float);B=np.asarray(B,float);d=B-A;l=np.linalg.norm(d);u=np.linspace(0,1,n);Q.append(A+d*u[:,None]+np.asarray(up,float)*(a*np.sin(TAU*u*l/LAM-ph)*np.clip(np.minimum(u,1-u)*l/2.,0,1))[:,None]);W_.append(np.full(n,r*k+1e-4)*np.clip(np.minimum(u,1-u)*l*1.2+.15,0,1))
        o=tubes(s.nm,Q,W_,WL(),10);o.visible_shadow=False;return o
def bounce(t,i,box=((-14,14),(4,30),(5,18)),sp=62.,L=17.):
    """a wave that flies around in the oven and bounces off its walls"""
    r=np.random.default_rng(i+3);o=r.uniform(0,1,3);d=nrm(r.normal(size=3)*V3(1,1,.55));f=lambda q:np.array([b[0]+(b[1]-b[0])*(1-abs(((o[k]*2+d[k]*sp*q/(b[1]-b[0]))%2)-1)) for k,b in enumerate(box)]);c=f(t);e=f(t+.02);v=nrm(e-c);return c-v*L/2,c+v*L/2,t*22+i,nrm(np.cross(v,V3(.3,.2,1)) if abs(v[2])<.8 else np.cross(v,V3(1,0,0)))
def her(p,t,y=-34.,x=2.,rz=math.pi,z=-145.,look_=(0,0),hands=None,gaze=(0,-1,0),jaw=0.,lean=0.,**m):
    P={'neck01':[(X,look_[1]*.4+4),(Z,look_[0]*.4)],'head':[(X,look_[1]*.6),(Z,look_[0]*.6)],'spine05':(X,6+.8*math.sin(2.1*t)+lean)};P,e=p.mood(P=P,**m)
    if jaw:P['jaw']=(X,jaw)
    return posed(p,P,TR(x,y,z)@RZ(rz)@Matrix.Scale(10,4),hands,gaze=gaze,extra=e)
START=((-6.5,20.5,15.2),(1.2,-8,10.4)),((-4.,16.5,13.6),(1.4,-8,10.6)),dict(roll=.05,lens=27)
def A_(end=False):
    Room();s=Oven();p=Person('her',**SHE);s.set(0);light((-6,-3.5,17),(1,-34,11),9000,12,(1,.86,.66))
    R=Rail([(22.36,22.40,((-2,-9,11),(-60,-34,10)),((-2,-9,11),(-56,-34,10)),dict(roll=0.,lens=27)),(22.40,22.44,((5,10,12),(60,-8,11)),((5,10,12),(56,-8,11)),dict(roll=0.,lens=27)),(22.84,T,*[START[0],START[0],START[2]]),(T,T+1.2,*START)][1:]) if end else Rail([(0,1.12,*START),(1.50,2.48,((3.6,6.2,11.8),(1.0,-1.2,10.6)),((2.6,4.4,11.4),(1.1,-1.2,10.7)),dict(roll=-.07,lens=36)),(2.78,2.82,((2.6,4.4,11.4),(20,3,14)),((2.6,4.4,11.4),(22,3,14)),dict(roll=0.,lens=36))])
    def fr(t): a=t-T if end else t;s.set(a);her(p,a,y=-31.,look_=(8*math.sin(1.1*a),-2),wide=.55,grin=.25,gaze=(.10*math.sin(1.7*a),-1,-.12));R(t)
    return fr
def B_():                                               # something in there wants to get out
    Room(front=False);s=Oven();p=Person('her',**SHE);w=Wave(9);R=Rail([(2.74,2.78,((-20,-60,20),(-70,0,10)),((-20,-60,20),(-64,0,10)),dict(roll=0.,lens=36)),(3.08,4.34,((-22,-104,17),(15,-14,7)),((-15,-88,15),(15,-14,8)),dict(roll=-.06,lens=36)),(4.66,4.70,((-15,-88,15),(-60,30,10)),((-15,-88,15),(-70,30,10)),dict(roll=0.,lens=36))],lambda t:(.16*math.sin(47*t),0,.16*math.sin(61*t),0))
    def fr(t):
        k=S(3.05,3.3,t);s.set(t,.7+.5*math.sin(9*t)**2);w.set([bounce(t,i)+(k,) for i in range(9)],r=.36);q=S(3.2,3.6,t);her(p,t,y=-30.-5*q,x=33.+2*q,rz=math.pi+.72,look_=(8,3),wide=.95,pain=.55*q,lean=-7*q,hands={sd:dict(at=(33+2*q+z_*9,-26-3*q,lerp(-24,-8,q)+z_),x=(-.15,.3,1),z=(-.5,-.8,.1),pole=(-z_,-.4,-.7),curl=(.15,.12,.16,.2),spread=.5,thumb=(.1,.1)) for sd,z_ in(('L',-1),('R',1))},gaze=(-.1,-1,-.05));R(t)
    return fr
def C_():                                               # one wave is almost five inches long
    world(top=(.32,.30,.30),low=(.05,.06,.09),k=.6);s=Oven(cut=True);light((-60,-20,40),(0,14,8),48000,40,(.9,.95,1));w=Wave(1);y=mat('rul',(1.,.72,.05),.35,coat=.6);a=16.5-LAM/2;b=a+LAM;g=[]
    ru=[bx('rb',(-14.6,-14.2),(a,b),(4.6,6.4),y,.1)]
    for i in range(6 if False else 5):
        o=text('rn%d'%i,str(i+1) if i<4 else '',1.1,.02,mat('ink',(.015,.015,.015),.5)) if i<4 else None
        if o:o.matrix_world=TR(-14.66,b-(i+1)*2.54+.0,5.25)@RZ(-math.pi/2)@RX(math.pi/2);ru.append(o)
        ru.append(bx('rt%d'%i,(-14.66,-14.55),(b-i*2.54-.05,b-i*2.54+.05),(5.8,6.4),mat('ink',(.015,.015,.015),.5),0))
    ed=[bx('ed%d'%i,(-14.75,-14.45),(q-.12,q+.12),(4.6,15.6),glow('edg',(1.,.9,.4),1.1),0) for i,q in enumerate((a,b))];rg=group('rulg',ru+ed)
    R=Rail([(4.62,4.66,((-40,2,14),(0,-70,10)),((-40,2,14),(0,-60,10)),dict(roll=0.,lens=40)),(5.02,5.72,((-58,4,15),(0,16.5,10.)),((-52,7,14),(0,16.5,10.)),dict(roll=.05,lens=42)),(6.10,7.52,((-52,17,13),(-8,16.5,9.8)),((-45,16.6,12.5),(-8,16.5,9.9)),dict(roll=-.05,lens=42)),(7.84,7.88,((-45,16.6,12.5),(0,-60,10)),((-45,16.6,12.5),(0,-70,10)),dict(roll=0.,lens=42))])
    def fr(t): s.set(t);u=S(4.7,5.2,t);z=10.6;f=TAU*(t-6.2)*1.6 if t<6.2 else 0.;st=16.5-LAM*1.25+(1-u)*12;w.set([((-14.2,st,z),(-14.2,16.5+LAM*1.25,z),f+TAU*.25*0+math.pi*.5,(0,0,1),1.)],r=.62,a=3.9);k=spring(6.3,t,.35,15);show(k>.02,*ru,*ed);rg.matrix_world=TR(0,16.5,4.6)@Matrix.Scale(max(k,1e-3),4)@TR(0,-16.5,-4.6);R(t)
    return fr
def D_():                                               # only glass
    Room(front=False);s=Oven(holes=True);p=Person('her',**SHE);R=Rail([(7.80,7.84,((-10,-60,14),(-80,0,10)),((-10,-60,14),(-74,0,10)),dict(roll=0.,lens=36)),(8.18,9.26,((-22,-52,15),(-1,0,10)),((-17,-44,14),(0,0,10.3)),dict(roll=.06,lens=38)),(9.58,9.62,((-17,-44,14),(-70,-30,12)),((-17,-44,14),(-76,-30,12)),dict(roll=0.,lens=38))]);sh=mat('holes');b=sh.node_tree.nodes.get('Principled BSDF')
    def fr(t): s.set(t);u=S(8.45,8.75,t);s.m.location=(0,0,-22.*u);show(u<.98,s.m);R(t);her(p,t,y=-95,x=60)
    return fr
def E_():                                               # the waves come straight through and heat you
    Room(front=False);s=Oven(holes=False);p=Person('her',**SHE);w=Wave(7);R=Rail([(9.54,9.58,((-66,-22,15),(0,60,10)),((-66,-22,15),(0,52,10)),dict(roll=0.,lens=36)),(9.92,11.00,((-74,-26,17),(0,-17,6)),((-66,-28,16),(0,-20,8)),dict(roll=-.05,lens=36)),(11.32,11.72,((-48,-17,18),(1,-31,12)),((-43,-16,17),(1,-32,12.5)),dict(roll=.06,lens=38)),(12.02,12.06,((-43,-16,17),(-20,-90,10)),((-43,-16,17),(-26,-90,10)),dict(roll=0.,lens=38))]);C0=None;red=p.parts[0];o=red[0];ca=o.data.color_attributes['Col'];n=len(ca.data);base=np.empty(n*4,np.float32);ca.data.foreach_get('color',base);base=base.reshape(-1,4)
    lp=light((-14,-22,8),(1,-40,14),1,8,(1,.12,.03))
    def fr(t):
        s.set(t);L=[]
        for i in range(7):
            q=(t-9.62)*46+i*9.5;f=(q%66);zz=(5.,14.,9.5,17.,7.,12.,3.)[i];xx=(-7,5,-1,-4,8,2,-9)[i];y1=26-f;y0=y1+17;y1=max(y1,-32+abs(xx)*.25);L.append(((xx,y0,zz),(xx*.8,y1,zz),t*20+i,(0,0,1),1. if y0>y1+2 else 0.))
        w.set(L,r=.46,a=2.6);h=S(10.2,11.7,t);c=base.copy();c[:,:3]=c[:,:3]*(1-h*.75)+c[:,:3]*np.float32([1.9,.45,.35])*h*.75;ca.data.foreach_set('color',c.ravel());o.data.update();lp.data.energy=1+5200*h*(.8+.2*math.sin(13*t));q=S(10.0,10.5,t);her(p,t,y=-37.-3*q,x=1.,look_=(0,4),wide=1.,pain=.9*q,lean=-5*q,jaw=9*S(10.9,11.4,t),hands={sd:dict(at=(1+z_*10,-24-2*q,lerp(-26,-9,q)+z_),x=(-.25*z_,.35,1),z=(.2*z_,-1,.2),pole=(z_,-.4,-.7),curl=(.15,.12,.16,.2),spread=.5,thumb=(.1,.1)) for sd,z_ in(('L',-1),('R',1))},gaze=(0,-1,-.05));R(t)
    return fr
def F_():                                               # the holes are the trick
    Room(front=False);s=Oven();R=Rail([(11.98,12.02,((-18,-20,12),(-20,60,10)),((-18,-20,12),(-16,60,10)),dict(roll=0.,lens=40)),(12.36,13.62,((-9,-15,13.5),(0,0,10.4)),((-6,-10.5,12.6),(.4,0,10.5)),dict(roll=-.06,lens=40)),(13.92,13.96,((-6,-10.5,12.6),(-40,2,10)),((-6,-10.5,12.6),(-44,2,10)),dict(roll=0.,lens=40))])
    def fr(t): s.set(t);R(t)
    return fr
def meshview(cam=True):
    """the door from the side: inside is on the right"""
    world(top=(.16,.18,.26),low=(.02,.03,.06),k=.6);s=Oven(cut=True,lamp=.8);s.m.data.materials[0]=meshmat();show(False,bpy.data.objects['dl'],bpy.data.objects['glass']);light((-40,-30,40),(0,0,8),34000,30,(.9,.95,1));light((-20,-60,10),(0,0,8),26000,30,(.6,.8,1));return s
def G_():                                               # much too small for this wave
    s=meshview();w=Wave(3);w2=Wave(3);w2.nm='wave2';fl=ball('fls',(0,0,0),1.,glow('flm',(1.,.55,.2),1.5,.8,edge=2.),4);fl.visible_shadow=False;R=Rail([(13.88,13.92,((-40,-9,13),(0,60,10)),((-40,-9,13),(0,54,10)),dict(roll=0.,lens=42)),(14.24,15.54,((-31,-13.5,15),(-7,5.5,10.2)),((-26.,-12,14.2),(-7,5.,10.3)),dict(roll=.06,lens=40)),(15.86,15.90,((-26.,-12,14.2),(0,30,2)),((-26.,-12,14.2),(0,34,2)),dict(roll=0.,lens=40))],lambda t:(0,.10*bump(t,(14.72,1.),(15.30,1.)),0,0))
    def fr(t):
        s.set(t);L=[];Q=[];e=0
        for i,(h_,x,z) in enumerate(((14.72,-10.,10.6),(15.30,-7.,7.4),(15.86,-4.,14))):
            y=.2+(h_-t)*44;L.append(((x,max(y,-.2)+20,z),(x,max(y,-.2),z),-t*24,(0,0,1),1. if y+20>max(y,-.2)+1 and t<h_ else max(1-(t-h_)*5,0)));q=(t-h_)*44
            Q.append(((x,.2+max(q-20,0),z),(x,max(q,.4),z+.0),t*24,(0,0,1),1. if q>.6 else 0.))
            if t>h_:g=math.exp(-7*(t-h_));e=max(e,g);fl.location=(x,0,z);
        w.set(L,r=.62,a=3.6);w2.set(Q,r=.62,a=3.6);show(e>.03,fl);fl.scale=(3.8*e+.01,.7*e+.01,3.8*e+.01);R(t)
    return fr
def H_():                                               # back into your food
    world(top=(.32,.30,.30),low=(.05,.06,.09),k=.6);s=Oven(cut=True,lamp=1.1);w=Wave(6);r=np.random.default_rng(3);st=Swarm('stm',60,smoke('stmm',(1.,.95,.88),.35),sub=2);so=r.uniform(0,1,60);sx=r.uniform(-9,9,(60,2));light((-60,-10,40),(0,14,8),30000,40,(1,.92,.85))
    R=Rail([(15.82,15.86,((-36,6,14),(0,-50,8)),((-36,6,14),(0,-44,8)),dict(roll=0.,lens=40)),(16.20,17.36,((-29,3.5,16),(0,16,3.6)),((-22.5,6,14.),(0,16,3.4)),dict(roll=-.06,lens=38)),(17.66,17.70,((-22.5,6,14.),(0,-60,12)),((-22.5,6,14.),(0,-66,12)),dict(roll=0.,lens=38))])
    def fr(t):
        s.set(t);L=[]
        for i in range(6):
            q=((t*1.7+i/6)%1);a=TAU*i/6+.5;c=V3(-2+9*math.cos(a),16.5+9*math.sin(a),3.2);d=nrm(V3(.55*math.cos(a+2),.55*math.sin(a+2),1.));e=c+d*(19*(1-q*1.7));L.append((e+d*13,c+d*max(19*(1-q*1.7),0),-t*24,nrm(np.cross(d,V3(1,.2,0))),1. if q<.95 else 0.))
        w.set(L,r=.40,a=2.0);u=(so+t*.7)%1;st.set(np.stack([sx[:,0]+np.sin(4*u+so*9),16.5+sx[:,1],3.5+13*u],1),(.5+1.6*u)*np.sin(u*math.pi)*.55+1e-4);R(t)
    return fr
def I_():                                               # light slips through
    s=meshview();w=Wave(2);n=900;r=np.random.default_rng(8);p_=.62;h=p_*.866;row=r.integers(6,30,n);co=r.integers(-21,8,n);hx=(co+.5-.5*(row%2)*1.)*p_;hz=(row+.5)*h;so=r.uniform(0,1,n);col=np.array([[1.,.95,.75],[1.,.85,.35],[.65,.9,1.]])[r.integers(0,3,n)];v,f=ico(1);lg=Swarm('lgt',n,glow('lgm',(1,1,1),1.35,attr=True),v,f,col=True);lg.o.visible_shadow=False
    R=Rail([(17.62,17.66,((-32,-10,14),(0,60,14)),((-32,-10,14),(0,54,14)),dict(roll=0.,lens=42)),(18.00,19.26,((-27,-16,14.5),(-6.5,.5,10.4)),((-22,-17,14),(-6,0,10.3)),dict(roll=-.06,lens=42)),(19.60,20.66,((-13.2,-9.2,12.6),(-5.6,0,10.2)),((-11.2,-8.6,12.),(-5.4,0,10.2)),dict(roll=.06,lens=42)),(20.96,21.0,((-11.2,-8.6,12.),(60,-4,14)),((-11.2,-8.6,12.),(66,-4,14)),dict(roll=0.,lens=42))])
    def fr(t):
        s.set(t);u=(so+t*.62)%1;k=S(17.6,18.1,t);y=26-52*u;x=hx+(y>0)*0;lg.set(np.stack([x,y,hz],1),np.c_[np.full(n,.60),np.full(n,.085),np.full(n,.085)]*np.clip(np.minimum(u,1-u)*14,0,1)[:,None]*k+1e-5,rotto(np.tile([0,-1.,0],(n,1))),col);w.set([((0,0,0),(1,0,0),0,(0,0,1),0.)]*2);R(t)
    return fr
def J_():                                               # so you can watch your pizza
    Room(front=False);s=Oven();p=Person('her',**SHE);R=Rail([(20.92,20.96,((-26,-50,16),(-90,0,10)),((-26,-50,16),(-84,0,10)),dict(roll=0.,lens=34)),(21.30,22.08,((-16,-84,18),(14,-14,10.)),((-10,-72,16.5),(14,-14,10.5)),dict(roll=.05,lens=36)),(22.40,22.44,((-10,-72,16.5),(70,20,10)),((-10,-72,16.5),(78,20,10)),dict(roll=0.,lens=36))])
    def fr(t): s.set(t);her(p,t,y=-25.,x=29.,rz=math.pi+1.35,look_=(16,1+3*math.sin(5*t)),grin=1.,wide=.45,gaze=(-.25,-1,.0));R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=lambda:A_(True)),CUT)
