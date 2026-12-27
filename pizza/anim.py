"""Reel: the tiny table in your pizza box. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pizza.parts import *
from rail import Rail
CUT=[0,5.24,10.98,13.32,16.90,18.40,20.10,22.94]
MAKER=dict(sex='female',hair='bob',haircol=(.15,.05,.018),shirt=(.05,.42,.36),sleeve='long',eye=(.12,.05,.02),fineeye=True)
START=(0,.55,((3.0,-17.5,15.5),(0,.6,1.0)),((1.8,-10.4,8.2),(0,.3,1.6)),dict(roll=-.06,lens=42))
SV=V3(0,0,.60)
class Maker:
    def __init__(s,**k):s.p=Person('mk',**(MAKER|k));s.at=V3(0,5.6,-7.5);s.face=(s.at+V3(0,-1.2,16.2))*5
    def set(s,t,hands=None,turn=0.,nod=0.,tilt=0.,lean=0.,gaze=(0,-1,0),jaw=0.,**mood):
        P={'neck01':[(Z,turn*.4),(X,nod*.4)],'head':[(Z,turn*.6),(X,nod*.6),(Y,tilt)],'spine05':(X,3+lean+.7*math.sin(2.1*t)),'spine02':(Z,turn*.15),'jaw':(X,jaw)};P,e=s.p.mood(P=P,**mood);s.p.act(P,s.at,0.,hands or {},gaze=gaze,extra=e);big(s.p);return s
CROSS={'R':dict(at=(.75,3.55,4.75),x=(.95,-.05,.22),z=(.1,-1,.2),pole=(-1,-.2,-.6),curl=(.35,.4,.4,.45),thumb=(.2,.2)),'L':dict(at=(-.75,3.35,4.30),x=(-.95,-.05,.15),z=(-.1,-1,.2),pole=(1,-.2,-.6),curl=(.35,.4,.4,.45),thumb=(.2,.2))}
REST={sd:dict(at=(q*2.1,3.6,.28),x=(-q*.25,-1,0),z=(0,0,1),pole=(q,.3,.3),curl=(.12,.15,.18,.2),thumb=(.2,.1)) for sd,q in(('L',1),('R',-1))}
def scene(yc=None):
    kitchen();b=Box();p=Pizza(yc=yc)
    if yc is not None:light((0,2.2,2.25),(0,7,.9),90,2.4,(1,.80,.58))
    return b,p
def A_():                                               # there's a tiny plastic table in your pizza box, and it's not for dolls. take it out, and watch
    b,p=scene();g=saver();te=teaset();B=[bear('ba',(.10,.30,.80)),bear('bb',(.40,.13,.62))];h=Hand('R',sex='female',name='hnd',arm=('lowerarm01','lowerarm02'),sleeve=(.05,.42,.36));st=Steam(26,'stmA',.045);HX,HZ=(-1,.10,-.20),(.20,-.35,.92);pc=pinch(h,(.42,.50,.62,.70),(.45,.30),HX,HZ)
    R=Rail([START,(1.02,2.35,((-6.2,-11.2,6.0),(0,0,1.9)),((-3.6,-10.0,4.9),(0,0,2.0)),dict(roll=.06,lens=42)),(2.68,3.62,((4.4,-10.4,4.4),(0,0,2.2)),((2.8,-9.2,4.0),(0,0,2.3)),dict(roll=-.05,lens=40)),(4.02,4.60,((-3.8,-15.5,8.6),(.4,0,3.2)),((-2.8,-14.8,8.2),(.5,0,3.8)),dict(roll=.05,lens=42)),(5.02,5.12,((0,-25,5.),(0,0,1.8)),((0,-24.4,5.),(0,0,1.8)),dict(roll=-.03,lens=42)),(5.34,5.5,((-3,-22,4.4),(0,0,1.6)),((-3,-22,4.4),(0,0,1.6)),dict(roll=.0,lens=42))])
    def fr(t):
        l=S(4.62,5.10,t);b.set(lerp(102,0,l**1.4),wet=0.);p.set();st.set(t,.8*(1-l),free=True)
        a=spring(2.02,t,.4,13);o=S(3.02,3.30,t)
        for i,(x,rz) in enumerate(((-2.05,-.75),(2.05,.75))):k=max(spring(2.02+.10*i,t,.4,13)*(1-S(3.32,3.42,t)),1e-3);j=max(t-3.02-.05*i,0);q=B[i];q.location=(x*(1+2.2*j),-.35-1.5*j,.66+9*j-16*j*j);q.rotation_euler=(-5*j,0,rz*1.35);q.scale=(k,)*3;showg(k>.01 and t<3.5,q)
        k=max(spring(2.12,t,.4,13)*(1-S(3.32,3.42,t)),1e-3);j=max(t-3.05,0);te.location=(SV[0]-2*j,-1.0*j,SV[2]+1.96+10*j-16*j*j);te.rotation_euler=(3*j,4*j,0);te.scale=(k,)*3;showg(k>.01 and t<3.5,te)
        up=S(4.10,4.48,t);rt=S(4.40,4.95,t);c=SV+V3(9.*rt,-2.5*rt,4.4*up+3*rt);g.location=tuple(c);g.rotation_euler=(.15*up*math.sin(9*t),.22*up,.3*up);showg(rt<.99,g)
        i=S(3.55,4.0,t);w=c+V3(1.20,-.25,1.85)+V3(13*(1-i),-3*(1-i),4*(1-i));h.set(tuple(w-pc),HX,HZ,curl=(.42,.50,.62,.70),thumb=(.45,.30),scale=5.);show(3.4<t and rt<.995,h.o);R(t)
    return fr
def B_():                                               # the pizza is hot, so it steams. the cardboard goes soft and the lid sags right into your cheese
    b,p=scene(-1.);st=Steam(46,'stmB',.062,yc=-1.);dr=Drops();s=Strings();ar=[arrow('ar%d'%i,(0,0,0),(0,0,-1),1.7,.34,(1,.10,.04)) for i in range(3)]
    R=Rail([(5.16,5.22,((3,-24,4.4),(0,0,1.6)),((3,-23.5,4.4),(0,0,1.6)),dict(roll=0.,lens=42)),(5.50,6.90,((-3.6,-16.,3.3),(0,0,1.6)),((1.8,-13.6,2.8),(0,0,1.5)),dict(roll=.05,lens=42)),(7.32,8.25,((3.0,-11.4,1.9),(.6,0,1.9)),((1.4,-10.4,1.8),(.2,0,1.9)),dict(roll=-.06,lens=40)),(8.60,9.30,((-3.8,-16.,4.4),(0,0,2.2)),((-2.4,-14.4,3.7),(0,0,1.9)),dict(roll=.05,lens=42)),(9.62,10.60,((2.4,-10.4,2.3),(0,-.6,1.3)),((.8,-8.6,2.0),(0,-.6,1.25)),dict(roll=-.05,lens=42)),(10.96,11.04,((0,-13,3),(0,8,22)),((0,-13,3),(0,8,26)),dict(roll=0.,lens=42))])
    def fr(t):
        sg=.25*S(7.6,8.4,t)+1.18*S(8.90,9.72,t);sg=sg+.10*math.exp(-6*max(t-9.72,0))*math.sin(22*(t-9.72))*(t>9.72);w=S(6.6,8.9,t);b.set(0.,sg,w,cut=True,yc=-1.,w=2.3);p.set(yc=-1.);st.set(t,1-.55*S(9.2,10.,t),top=2.35-.8*sg*.5);dr.set(b,S(6.2,7.9,t),-.9);s.set(b,.86,on=t>9.7,yc=-.95)
        for i,o in enumerate(ar):k=spring(8.55+.07*i,t,.4,14)*(1-S(9.45,9.6,t));z=4.6-1.5*S(8.9,9.6,t)+.25*math.sin(11*t+i);aim(o,(0,0,0),(0,0,-1)) if False else None;o.location=((i-1)*3.4,-.5,0) if False else o.location;put(o,((i-1)*3.6,0,z-(.5 if i==1 else 0)),o.rotation_euler,max(k,1e-3));show(k>.02,o)
        R(t)
    return fr
def C_():                                               # follow, because one woman got tired of that
    b,p=scene();s=Strings(22);m=Maker();f=m.face;st=Steam(26,'stmC',.05)
    R=Rail([(10.90,10.94,((0,-15,6),(0,8,-10)),((0,-15,6),(0,8,-6)),dict(roll=0.,lens=40)),(11.22,11.82,((-9.,-22.,13.5),(0,3,6.8)),((-7.4,-20.5,13.0),(0,4,7.6)),dict(roll=.06,lens=40)),(12.14,13.0,(f+V3(10,-40,2),f+V3(0,0,-4)),(f+V3(5,-30,1),f+V3(0,0,-2.5)),dict(roll=-.05,lens=46)),(13.36,13.42,(f+V3(5,-30,0),f+V3(0,0,-60)),(f+V3(5,-30,0),f+V3(0,0,-66)),dict(roll=0.,lens=46))])
    def fr(t):
        o=lerp(6,104,S(10.95,11.85,t));b.set(o,.55*(1-S(11,11.8,t)),1.,cheese=1.);p.set(bald=1.);s.set(b,.5);st.set(t,.8,free=True);q=S(12.1,12.4,t)
        m.set(t,CROSS,turn=lerp(6,-7,q),nod=lerp(20,2,q),tilt=lerp(0,7,S(12.3,12.7,t)),gaze=lerp(V3(0,-1,-.45),V3(.10,-1,-.05),q),pain=lerp(.55,.25,q),squint=lerp(.1,.45,q),wide=.4*(1-q));R(t)
    return fr
class Ink:
    """our own line drawing of the little table on a sheet of paper that lies on the kitchen table"""
    def __init__(s):
        s.pap=bx('pap',(-6.6,6.6),(-9.0,7.6),(.02,.09),mat('papm',(.90,.87,.78),.8,bump=.1,bscale=8,bdist=.01),.02);s.m=mat('ink',(.012,.012,.03),.5);s.L=[];a=np.linspace(0,TAU,90);E=lambda r,z:np.stack([r*np.cos(a),r*.42*np.sin(a)+z,0*a+.12],1);s.L+=[E(3.3,2.6),E(3.3,2.05)[45:],np.array([[-3.3,2.6,.12],[-3.3,2.05,.12]]),np.array([[3.3,2.6,.12],[3.3,2.05,.12]])]
        for x,y in((-2.6,1.45),(2.6,1.45),(0.,.70)):s.L+=[np.array([[x-.28,y,.12],[x-.12,y-4.4,.12],[x+.12,y-4.4,.12],[x+.28,y,.12]])]
        s.L+=[np.array([[4.9,4.6,.12],[4.1,4.2,.12],[2.3,3.1,.12]]),np.array([[5.0,-2.3,.12],[3.9,-1.6,.12],[2.75,-1.0,.12]])];s.T=[]
        for tx,x,y,z in(('10',5.45,4.7,.80),('12',5.55,-2.4,.80),('PACKAGE SAVER',0,6.55,1.0),('U.S. PATENT  4,498,586',0,-5.6,.80),('FEB. 12, 1985',0,-7.1,.95)):o=text('tx'+tx[:3]+str(len(s.T)),tx,z,.02,s.m);o.location=(x,y,.11);s.T.append(o)
        red=mat('stp',(.78,.03,.03),.6);b=[[-4.6,-1.15],[4.6,-1.15],[4.6,1.15],[-4.6,1.15],[-4.6,-1.15]];q=np.array([[x,y,0] for x,y in b],float);P=[tubes('stb',[q],[np.full(5,.12)],red,8),text('stt','PATENTED',1.75,.04,red)];s.st=group('stamp',P)
    def set(s,t,t0,t1,ts):
        n=len(s.L);k=(t-t0)/(t1-t0)*n;P=[];Q=[]
        for i,l in enumerate(s.L):
            d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];u=np.linspace(0,d[-1],60)*np.clip(k-i,0.001,1);P.append(np.stack([np.interp(u,d,l[:,j]) for j in range(3)],1));Q.append(np.full(60,.055 if k>i else 1e-4))
        tubes('ink_',P,Q,s.m,6)
        for i,o in enumerate(s.T):show(t>t0+(t1-t0)*(.15+.14*i),o)
        k=S(ts,ts+.10,t);s.st.location=(0,-.6,.16+14*(1-k));s.st.rotation_euler=(0,0,.24);s.st.scale=(1+.8*(1-k),)*3;showg(t>ts,s.st)
def D_():                                               # in 1985 Carmela Vitale got a patent for this
    kitchen();i=Ink();m=Maker();f=m.face;g=saver();g.scale=(1.5,)*3
    sh=lambda t:(lambda a:(0,0,.5*a,.03*a))(math.exp(-9*(t-15.86))*math.sin(60*(t-15.86)) if t>15.86 else 0.)
    R=Rail([(13.24,13.28,((2,-16,14),(0,30,40)),((2,-16,14),(0,30,34)),dict(roll=0.,lens=42)),(13.58,14.30,((3.4,-20.5,21.5),(.3,-.6,0)),((1.8,-19.4,20.6),(.3,-.8,0)),dict(roll=.07,lens=40)),(14.36,14.95,((1.7,-19.3,20.5),(.3,-.8,0)),((-1.2,-18.6,19.6),(.2,-.9,0)),dict(roll=.05,lens=40)),(15.28,16.10,((-5.6,-16.4,13.6),(0,-.8,.2)),((-4.4,-15.0,12.8),(0,-.8,.2)),dict(roll=-.06,lens=40)),(16.36,16.78,(f+V3(-7,-42,-3),f+V3(3.4,0,-4.6)),(f+V3(-5,-37,-3),f+V3(3.2,0,-4.2)),dict(roll=.05,lens=46)),(16.98,17.1,(f+V3(-5,-36,-3),f+V3(60,0,-10)),(f+V3(-5,-36,-3),f+V3(66,0,-10)),dict(roll=0.,lens=46))],sh)
    def fr(t):
        i.set(t,13.36,14.9,15.76);H=dict(REST);v=V3(1.25,2.95,7.35);H['L']=dict(at=v+V3(.42,.1,-.72),x=(-.38,-.22,.90),z=(.45,-.75,-.1),pole=(1,.2,-1),curl=(.40,.55,.8,.9),thumb=(.5,.3));H['R']=REST['R'];m.set(t,H,turn=8*S(16.2,16.4,t),nod=lerp(16,0,S(16.1,16.35,t)),tilt=4,gaze=lerp(V3(0,-1,-.4),V3(.25,-1,.0),S(16.1,16.3,t)),grin=1.*S(16.0,16.3,t),wide=.35)
        g.location=tuple((v+V3(-.05,-.35,-.05))*5);g.rotation_euler=(.25,.12*math.sin(5*t),.6*t);R(t)
    return fr
def E_():                                               # little legs that hold the lid up,
    b,p=scene(-1.6);g=saver();g.location=tuple(SV);st=Steam(24,'stmB',.06,yc=-1.6);B=[Box('b%d'%i,(0,0,2.72*(i+1)+0.)) for i in(0,1)];TT=[text('bt%d'%i,'PIZZA',1.5,.04,mat('redc',(.70,.03,.02),.5)) for i in(0,1)];[setattr(q,'rotation_euler',(math.pi/2,0,0)) for q in TT]
    R=Rail([(16.82,16.86,((-3,-15,3),(-26,0,2)),((-3,-15,3),(-22,0,2)),dict(roll=0.,lens=42)),(17.10,17.62,((-3.0,-11.6,2.6),(0,0,1.6)),((-1.2,-10.2,2.2),(0,0,1.6)),dict(roll=.06,lens=42)),(17.92,18.26,((4.6,-21,3.4),(0,0,3.4)),((3.4,-19.4,3.2),(0,0,3.3)),dict(roll=-.05,lens=42)),(18.46,18.6,((3.6,-21,6),(40,0,4)),((3.6,-21,6),(44,0,4)),dict(roll=0.,lens=42))],lambda t:(0,0,sum(.22*math.exp(-9*(t-q))*math.sin(55*(t-q)) for q in(17.78,18.02) if t>q),0))
    def fr(t):
        y=sum(.12*math.exp(-9*(t-q))*math.cos(40*(t-q)) for q in(17.78,18.02) if t>q);b.set(0.,.02+.35*max(y,0),.35,cut=True,yc=-1.6);p.set(yc=-1.6);st.set(t,.8);k=spring(16.98,t,.35,12);g.scale=(1,1,.86);g.location=(0,0,.80)
        for q,a in zip(B,(17.60,17.84)):
            z=14*(1-S(a,a+.18,t)**2);on=t>a;z0=q.z0 if hasattr(q,'z0') else None
            for n in[o.name for o in q.base+q.front]:
                ob=bpy.data.objects[n];ob.delta_location=(0,0,z)
            q.at=V3(0,0,2.72*(B.index(q)+1)+z);q.set(0.,on=on);j=B.index(q);TT[j].location=(0,-9.36,2.72*(j+1)+z+1.45);show(on,TT[j])
        R(t)
    return fr
def F_():                                               # all the way to your door
    world(top=(.10,.16,.42),low=(.05,.05,.14),k=.55);light((-7,-9,17),(0,2,11),2300,5,(1,.86,.68));light((8,-8,12),(0,3,11),700,6,(.7,.85,1));light((0,9,17),(0,3,12),1300,3,(1,.75,.45));m=Person('dl','male',hair='short',haircol=(.02,.015,.012),shirt=(.72,.04,.03),pants=(.05,.05,.07),tone=(.46,.24,.15),eye=(.05,.025,.012),fineeye=True)
    w=mat('frm',(.88,.86,.80),.4,coat=.4);d=mat('dorm',(.05,.36,.34),.35,coat=.6);wl=mat('inw',(.86,.62,.36),.7);br=mat('brass',(.86,.55,.18),.25,metal=.9);[bx('wl%d'%i,x,(-.6,0),z,wl,.02) for i,(x,z) in enumerate((((-30,-5.6),(-2,34)),((5.6,30),(-2,34)),((-5.6,5.6),(21.6,34))))];[bx('fr%d'%i,x,(-.9,.2),z,w,.08) for i,(x,z) in enumerate((((-5.7,-4.9),(-1,21.8)),((4.9,5.7),(-1,21.8)),((-5.7,5.7),(21.,21.8))))]
    P=[rbox('dor',(9.8,.5,21),.08,d)];P[0].location=(4.9,0,10.5)
    for i,(z,hh) in enumerate(((15.6,8.),(5.6,8.))):
        for j,x in enumerate((2.7,7.1)):o=rbox('dp%d%d'%(i,j),(3.4,.2,hh),.12,d);o.location=(x,-.28,z);P.append(o)
    o=ball('dk',(9.0,-.65,10),.42,br,4);P.append(o);D=group('door',P);D.location=(-4.9,0,0)
    bx('grd',(-60,60),(.2,80),(-1,-.05),mat('grdm',(.10,.12,.10),.9),.05);r=np.random.default_rng(4);W=Swarm('bok',60,glow('bokm',(1.,.72,.36),2.2),sub=2);W.set(np.stack([r.uniform(-40,40,60),r.uniform(45,70,60),r.uniform(4,40,60)],1),r.uniform(.12,.36,60));bx('hs',(-34,-9),(38,46),(0,24),mat('hsm',(.10,.09,.16),.8),.2);bx('hs2',(8,36),(40,46),(0,19),mat('hsm',(.10,.09,.16),.8),.2);[bx('hw%d'%i,(x,x+3),(z_,z_+.1),(z,z+4),glow('hwm',(1.,.62,.22),1.6),.02) for i,(x,z_,z) in enumerate(((-28,37.9,12),(-20,37.9,12),(-28,37.9,4),(14,39.9,10),(24,39.9,10)))]
    cap=mat('capm',(.72,.04,.03),.6);h=m.h.head['head'];bxs=[rbox('pb%d'%i,(3.7,3.7,.5),.04,mat('whtc',(.88,.86,.82),.6)) for i in(0,1)];tx=text('pbt','PIZZA',.62,.02,mat('redc',(.70,.03,.02),.5));[setattr(o,'parent',None) for o in bxs]
    R=Rail([(18.32,18.36,((-3,-13,14.5),(-30,2,13)),((-3,-13,14.5),(-26,2,13)),dict(roll=0.,lens=34)),(18.62,19.02,((-1.6,-15.5,15.2),(0,1,13.4)),((-1.0,-14.6,15.0),(0,1,13.4)),dict(roll=.04,lens=34)),(19.36,19.92,((1.4,-9.6,15.4),(0,2.5,14.4)),((.7,-8.6,15.1),(0,2.5,14.3)),dict(roll=-.05,lens=36)),(20.16,20.3,((.7,-8,15),(0,2,-6)),((.7,-8,15),(0,2,-10)),dict(roll=0.,lens=36))])
    def fr(t):
        D.rotation_euler=(0,0,-1.75*S(18.66,19.12,t)) if False else (0,0,1.80*S(18.66,19.12,t));k=S(19.1,19.55,t);y=7.2-4.8*k;at=(0,y,0);bz=11.9+.05*math.sin(5*t);by=y-3.1-.4*k
        H={sd:dict(at=(q*1.75,by+.15,bz-.30),x=(-q*.35,-1,.05),z=(0,.15,-1),pole=(q,.4,-.8),curl=(.10,.12,.14,.18),thumb=(.3,.2)) for sd,q in(('L',1),('R',-1))};P,e=m.mood(grin=1.*S(18.9,19.3,t),wide=.4*k);P.update({'head':[(Z,-6+8*k),(Y,5*math.sin(2*t))],'neck01':(X,-2),'spine05':(X,3)});m.act(P,at,0.,H,gaze=(0,-1,.02),extra=e)
        for i,o in enumerate(bxs):put(o,(0,by,bz+.26+.52*i),(0,0,.03*i))
        put(tx,(0,by,bz+1.05),(0,0,0));R(t)
    return fr
def G_():                                               # she called it the package saver. so now you know why, (first picture again)
    b,p=scene();g=saver();g.location=tuple(SV);st=Steam(26,'stmA',.045);T=CUT[-1]
    R=Rail([(20.02,20.06,((-3,-9,4),(0,0,12)),((-3,-9,4),(0,0,9)),dict(roll=0.,lens=42)),(20.36,21.30,((-4.6,-6.0,3.7),(0,0,1.9)),((3.0,-6.4,3.3),(0,0,1.9)),dict(roll=.06,lens=42)),(21.66,22.35,((9.5,-15.5,9.5),(0,2,4.2)),((7.,-15.,10.),(0,2,3.8)),dict(roll=-.05,lens=42)),(T,T+.55,START[2],START[3],START[4])])
    def fr(t): c=t if t<22.7 else t-T;b.set(102,wet=0.);p.set();st.set(t-T,.8,free=True);R(t)
    return fr
if __name__=='__main__': run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_),CUT)
