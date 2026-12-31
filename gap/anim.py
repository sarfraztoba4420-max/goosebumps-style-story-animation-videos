"""Reel: why you never climb out of an elevator that stopped between floors. 1 unit = 10 cm; the hallway is at y<0, the shaft at y>0, the lower floor is z=0. One place, one camera. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from stage import *
from rail import Rail
T=22.20;CUT=[0,T];F0=11.5;ST=32.                                                  # height of the car floor; height of one storey
GUY=dict(sex='male',hair='short',haircol=(.03,.018,.01),shirt=(.95,.42,.03),pants=(.035,.06,.14),shoes=(.75,.74,.70),tone=(.62,.34,.22),eye=(.07,.035,.015),sleeve='long',fineeye=True)
class Set:
    def __init__(s):
        world(top=(.10,.15,.26),low=(.02,.03,.06),k=.42);c=mat('conc',(.30,.33,.38),.85,bump=.4,bscale=1.1,bdist=.10);wl=mat('wall',(.80,.62,.42),.6,bump=.1,bscale=5,bdist=.01);tr=mat('trim',(.93,.90,.84),.4,coat=.4);cp=mat('carp',(.36,.035,.05),.95,bump=.6,bscale=22,bdist=.03);st=mat('steel',(.62,.65,.70),.26,metal=.85,coat=.3);br=mat('brass',(.86,.55,.16),.25,metal=.9);ye=mat('yel',(.95,.60,.02),.45,coat=.3);s.wide=[];lm=mat('lamp',(1,.86,.62),.4,emit=(1,.80,.50),es=3.);dk=mat('dkc',(.13,.15,.19),.8,bump=.3,bscale=1.5,bdist=.08)
        for i in range(-9,3):                                                       # storeys: slab, hallway wall with a door opening, closed doors
            z=i*ST;n='%d'%i;near=i in(-1,0,1)
            for q,(a,b) in enumerate(((-9,40),(-40,-9.02))):
                P=[bx('sl'+n+str(q),(a,b),(-46,-.2),(z-2.6,z-.25),c,.05)]
                if near:P+=[bx('cp'+n+str(q),(a,b),(-46,-.9),(z-.25,z),cp,.02),bx('ce'+n+str(q),(a,b),(-46,-1.3),(z+ST-3.2,z+ST-2.6),tr,.02)]
                a2,b2=(5.6,40) if q==0 else (-40,-9.02);P+=[bx('w'+n+str(q),(a2,b2),(-1.3,-.2),(z,z+ST-2.6),wl if near else c,.02)]
                if q==0:P+=[bx('wl'+n,(-9,-5.6),(-1.3,-.2),(z,z+ST-2.6),wl if near else c,.02),bx('wh'+n,(-5.6,5.6),(-1.3,-.2),(z+21,z+ST-2.6),wl if near else c,.02)]
                if near:P+=[bx('sk'+n+str(q),(a2,b2),(-1.6,-1.3),(z,z+1.3),tr,.1)]
                if q==1:s.wide+=P
            if near:[bx('fr%s%d'%(n,j),x,(-1.75,-.1),zz,st,.12) for j,(x,zz) in enumerate((((-6.1,-5.2),(z,z+21.6)),((5.2,6.1),(z,z+21.6)),((-5.25,5.25),(z+20.8,z+21.6))))]
            if i!=0:[bx('dr%s%d'%(n,j),x,(-.75,-.35),(z,z+21),st,.05) for j,x in enumerate(((-5.4,-.03),(.03,5.4)))]
            bx('bw'+n,(-9,9),(14.2,15.4),(z-.2,z+ST-.2),dk,0);bx('rw'+n,(9,10.2),(-.2,15.4),(z-.2,z+ST-.2),dk,0);s.wide.append(bx('lw'+n,(-10.2,-9),(-.2,15.4),(z-.2,z+ST-.2),dk,0))
            bx('bb'+n,(-9,9),(13.6,14.3),(z-1.2,z+.4),mat('beam',(.55,.20,.05),.5,metal=.2,coat=.3),.1);bx('rl'+n,(8.4,9.1),(6,7),(z-.2,z+ST-.2),st,.02)
            if i<0:o=bx('la'+n,(-2.2,2.2),(13.7,14.2),(z+15,z+16),lm,.2)
        for i in(-1,0,1):z=i*ST;bx('we%d'%i,(40,41),(-46,-.2),(z,z+ST-2.6),wl,0);bx('wf%d'%i,(-9,41),(-47,-46),(z,z+ST-2.6),wl,0)
        bx('bot',(-10,10),(-1,16),(-9*ST-2,-9*ST-.5),dk,0)
        s.dr=[bx('dl',(-5.4,-.03),(-.75,-.35),(0,21),st,.05),bx('dR',(.03,5.4),(-.75,-.35),(0,21),st,.05)]
        o=text('fl','4',3.,.12,br,.02);o.matrix_world=TR(9.,-1.4,17)@RX(math.pi/2);bx('cb',(8,10),(-1.6,-1.3),(9,12.5),st,.12);ball('cbb',(9,-1.7,11.2),.42,mat('cbg',(1,.7,.3),.3,emit=(1,.5,.1),es=2.),3).scale=(1,.4,1)
        for x in(-14,14,24):o=lathe('sc%d'%x,[(0,0),(.9,0),(1.5,3.2),(0,3.2)],lm);o.location=(x,-2.4,17);x==-14 and s.wide.append(o)
        # the car: floor, back, right side, ceiling, handrail, button panel
        wd=mat('cwall',(.62,.33,.14),.32,coat=.6,bump=.08,bscale=4,bdist=.01);fl=mat('cfl',(.10,.13,.20),.55,coat=.3);cl=mat('clamp',(1,.95,.86),.4,emit=(1.,.92,.78),es=3.2);z=0;P=[bx('cf',(-8,8),(.5,12.8),(-.5,0),fl,.05),bx('cu',(-8.2,8.2),(.3,13),(-1.7,-.5),ye,.1),bx('cr',(-8.2,8.2),(.3,13),(22.4,23.6),ye,.1),bx('cl',(-5,5),(3,10),(22.0,22.45),cl,.1),bx('ct',(-8,8),(.5,12.8),(22.3,22.45),tr,0),bx('ap',(-6,6),(.32,.5),(-3.4,-.3),st,.04)]
        P+=[bx('ck%d'%i,(-8+i*3.2+.05,-8+(i+1)*3.2-.05),(12.4,12.8),(0,22.4),wd,.1) for i in range(5)]+[bx('cs%d'%i,(7.6,8),(.5+i*3.07+.05,.5+(i+1)*3.07-.05),(0,22.4),wd,.1) for i in range(4)]
        P.append(tubes('chr',[np.array([(-7.6,11.6,9.4),(6.8,11.6,9.4)]),np.array([(6.9,11.4,9.4),(6.9,5.4,9.4)])],[np.full(2,.28)]*2,st,12));P+=[bx('cj%d'%q,x,(.3,.75),(0,22.4),st,.08) for q,x in enumerate(((-8.1,-5.5),(5.5,8.1)))]
        P.append(bx('pn',(7.38,7.6),(2.1,4.9),(9.2,16.6),st,.1));s.L=[]
        for i in range(8):o=ball('pb%d'%i,(7.34,4.1-1.2*(i%2),16-.0-1.25*(i//2)),.40,mat('pbm',(.93,.93,.90),.25,coat=.8),3);o.scale=(.35,1,1);P.append(o);q=text('pt%d'%i,str(i+1),.42,.02,mat('ink',(.03,.03,.04),.5));q.matrix_world=TR(7.17,4.1-1.2*(i%2),16-1.25*(i//2))@RZ(-math.pi/2)@RX(math.pi/2);P.append(q)
        s.am=mat('alarm',(1.,.62,.02),.3,coat=.8,emit=(1.,.42,.0),es=.25);s.al=ball('alm',(7.34,3.5,10.4),.72,s.am,4);s.al.scale=(.35,1,1);P.append(s.al)
        bell=lathe('bel',[(0,.50),(.10,.48),(.24,.30),(.28,-.02),(.42,-.20),(.42,-.27),(0,-.27)],mat('ink',(.03,.03,.04),.5),40);bell.scale=(.12,.85,.85);bell.location=(7.1,3.5,10.4);b2=ball('bel2',(7.1,3.5,10.10),.10,mat('ink',(.03,.03,.04),.5),2);P+=[bell,b2];s.bell=[s.al,bell,b2]
        s.side=bx('cL',(-8.05,-7.7),(.5,12.8),(0,22.4),wd,.05);P.append(s.side);P.append(bx('cq',(-1.5,1.5),(5,8),(23.6,25),ye,.2));P.append(tubes('rop',[np.array([(x,6.5,25),(x,6.5,120)]) for x in(-.9,-.3,.3,.9)],[np.full(2,.16)]*4,st,8))
        s.l=light((0,6.5,21.6),(0,6.5,0),700,7,(1,.93,.82),name='cin');P.append(s.l);s.car=group('car',P);s.zc=0
        # light
        light((-30,-26,30),(0,-2,10),5200,10,(1,.92,.82));light((10,-24,28),(0,-4,6),2600,8,(1,.80,.58));light((-34,18,26),(0,7,16),3600,9,(.85,.92,1));light((0,7,-22),(0,7,-60),2600,8,(1,.55,.25));light((0,7,-90),(0,7,-200),6000,10,(1,.45,.2));light((-3,-20,59),(0,0,40),1500,8,(1,.85,.65))
        light((3,-34,15),(0,0,13),1500,7,(1,.94,.86));light((-3,12.5,4),(0,0,6),500,3,(.8,.9,1))
        s.rl=light((0,6,1.),(0,1,9),1.,6,(1,.05,.03));g=glow('redg',(1.,.05,.03),3.);s.rg=[bx('g%d'%i,x,(-1.45,-1.2),z,g,.05) for i,(x,z) in enumerate((((-5.2,5.2),(-.02,.22)),((-5.2,-4.95),(0,F0-3.4)),((4.95,5.2),(0,F0-3.4)),((-5.2,5.2),(F0-3.6,F0-3.36))))];[setattr(o,'visible_shadow',False) for o in s.rg]
    def set(s,t,op,dz=0.,red=0.,al=0.):
        s.car.location=(0,0,F0+dz);s.dr[0].location[0]=-2.715-5.3*op;s.dr[1].location[0]=2.715+5.3*op;s.rl.data.energy=1+700*red;show(red>.02,*s.rg)
        for o in s.rg:o.scale=(1,1,1)
        tint(s.am,es=.25+5*al)
    def cam(s): x=CAM.matrix_world.translation[0];w=x>-7.72;show(w,*s.wide);show(w,s.side)
def FC(p): return p.bone('head',True)
START=((-49,-13,17),(0,3.2,16.5)),((-41,-12,17.5),(0,3.6,17.2)),dict(roll=.04,lens=34)
def A_():
    s=Set();g=Person('guy',**GUY);h=Hand('R',name='hnd',tone=GUY['tone'],sleeve=GUY['shirt'],arm=('lowerarm01','lowerarm02'));cuff=tubes('cuf',[np.zeros((12,3))+np.linspace(0,1,12)[:,None]],[np.full(12,.5)],mat('cufm',GUY['shirt'],.75),24);X_=[bx('x%d'%i,(-3.4,3.4),(-.3,.3),(-.55,.55),glow('xr',(1.,.06,.04),2.4),.1) for i in(0,1)]
    def shake(t):                                                                  # small jolts, and two detours: out through the gap (not the floor) and into the car (not the wall)
        q=bump(t,(.36,1.),(12.44,1.6),(12.9,1.));a=S(7.22,7.32,t)*(1-S(7.40,7.60,t));b=S(16.92,17.02,t)*(1-S(17.10,17.22,t));return (-1.2*a,.10*q+4.*a+4.*b,.16*q+15.*a,.006*q)
    R=Rail([(0,.80,*START),(1.22,2.62,((7,-35,9),(0,0,12.5)),((3,-28,10),(0,0,13)),dict(roll=-.05,lens=34)),(3.02,3.66,((-3.6,-15.5,17),(0,1.5,16.6)),((-1.8,-12.2,16.8),(0,1.5,16.6)),dict(roll=.05,lens=36)),(4.02,5.16,((5.5,-19,3.2),(0,0,6.2)),((2.2,-12.5,3.4),(0,2,5.0)),dict(roll=-.05,lens=34)),(5.62,7.22,((-.8,2.6,6.4),(0,11.5,-90)),((.6,4.6,-13),(0,11.5,-130)),dict(roll=.0,roll2=.16,lens=28)),(7.66,8.34,((7.5,-30,19),(0,0,14)),((5,-26,17.5),(0,0,14)),dict(roll=-.05,lens=34)),(8.74,10.72,((-44,-13,16),(0,0,11.0)),((-34,-9,9.5),(0,.6,9.2)),dict(roll=.05,lens=36)),(11.06,11.86,((-5.5,12.4,-2.5),(0,-.4,6.6)),((-3.4,11.4,.6),(0,-.2,6.8)),dict(roll=-.07,lens=28)),(12.18,13.96,((-4.6,11.6,17.6),(.2,5.2,13.6)),((-3.0,10.8,16.4),(.2,5.4,14.0)),dict(roll=.07,lens=27)),
        (14.34,15.96,((-31,-5,25),(0,5.2,24.4)),((-25,-6,25.5),(0,5.2,25)),dict(roll=-.04,lens=36)),(16.26,16.92,((-24,-5,24),(0,8.2,23.5)),((-21,-4,24),(0,8.4,24.0)),dict(roll=.04,lens=34)),(17.22,18.00,((-4.4,1.5,24.6),(7.2,3.7,22.6)),((-2.0,1.6,23.8),(7.3,3.6,22.2)),dict(roll=-.05,lens=34)),(18.34,19.22,((-25,-3,20.5),(0,8.4,17.0)),((-20,-1.5,19.5),(0,8.8,17.0)),dict(roll=.05,lens=34)),(19.58,20.92,((-6.5,-27,6.5),(0,0,10.6)),((-3.0,-21,7.5),(0,0,10.6)),dict(roll=-.05,lens=34)),(T,T+.80,*START)],
        shake) 
    def stand(t,y,rz,look_,hands,z=0.,**m):
        P={'neck01':[(X,look_[1]*.4),(Z,look_[0]*.4)],'head':[(X,look_[1]*.6),(Z,look_[0]*.6)],'spine05':(X,2+.8*math.sin(2.3*t))};P,e=g.mood(P=P,**m);g.act(P,(0,y,F0+z),rz,hands,gaze=(0,-1,-.05),extra=e);return rigid(g)
    def crouch(t,d=0.):                                                                 # kneels at the edge and looks out and down
        P=legs((65,57),(88,80),8,-35);P.update({'spine05':(X,6),'neck01':(X,-20),'head':[(X,-20+6*S(3.8,4.3,t)),(Z,9*math.sin(1.9*t))]});P,e=g.mood(P=P,wide=.9,pain=.45)
        H={sd:dict(at=(q*2.7,.95+d,F0+.42),x=(q*.15,-1,-.10),z=(0,-.1,1),pole=(q,.8,.2),curl=(.12,.12,.14,.18),spread=.3,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))};return posed(g,P,TR(0,13.6+d,0)@RX(1.15),H,F0,gaze=(.25*math.sin(1.5*t),-1,-.15),extra=e)
    def hang(t,dz):                                                                # belly on the car floor, feet first; the legs drop outside and then swing under the car
        u=S(8.5,9.5,t);sw=S(9.95,10.75,t);k=math.sin(7.5*t)*(.3+.7*sw);hip=lerp(12,84,u)+30*sw;P=legs((hip+9*k,hip-9*k),(12+10*u+16*max(k,0),12+10*u+16*max(-k,0)),4,-20);P.update({'neck01':(X,-26),'head':[(X,-24),(Z,8*math.sin(3*t))],'spine05':(X,-10),'spine04':(X,-8)});P,e=g.mood(P=P,wide=.9,pain=.9);P['jaw']=(X,10*S(10.,10.5,t))
        y=lerp(4.6,-.9,u);H={sd:dict(at=(q*2.9,y+8.4+.35*max(math.sin(5*t+2*q),0),F0+dz+.42),x=(-q*.12,1,-.04),z=(0,.05,1),pole=(q,-.5,.3),curl=(.25,.28,.32,.36),spread=.5,thumb=(.2,.2)) for sd,q in(('L',1),('R',-1))}
        return posed(g,P,TR(0,y-9.4,F0+dz+1.2)@RZ(math.pi)@RX(math.pi/2),H,gaze=(.2*math.sin(2*t),-1,.30),extra=e)
    def sit(t):                                                                    # on the floor with the back to the wall, arms on the knees
        P=legs((125,118),(124,117),6,-4);P.update({'spine05':(X,8),'neck01':(X,6),'head':[(X,2+2*math.sin(1.1*t)),(Z,-16+7*math.sin(1.3*t))]});P,e=g.mood(P=P,pain=.12,grin=.35)
        def H(b):
            k={q:b('lowerleg01.'+q) for q in'LR'};return {sd:dict(at=k[sd]+V3(-.5*q,-1.0,.75),x=(-q*.5,-1,-.35),z=(0,-.3,1),pole=(q,.2,-.6),curl=(.3,.34,.38,.42),thumb=(.2,.1)) for sd,q in(('L',1),('R',-1))}
        return posed(g,P,TR(.5,9.2,0)@RZ(-.55)@RX(-.20),H,F0,gaze=(-.2,-1,.05),extra=e)
    def fr(t):
        op=S(1.94,2.42,t)*(1-S(20.96,21.4,t));mv=(12.40<=t<14.2);dz=0. if not mv else 1.5*S(12.40,13.5,t);red=S(3.9,4.2,t)*(1-S(7.3,7.5,t))+.45*S(9.9,10.4,t)*(1-S(14.0,14.2,t))+S(19.5,19.8,t)*(1-S(21.0,21.3,t));pr=S(17.42,17.54,t)*(1-S(17.72,17.86,t));al=S(17.48,17.54,t)*(.6+.4*math.sin(16*t))*(t<21);s.set(t,op,dz,red,al)
        s.bell[0].location[0]=7.34+.12*pr;j=bump(t,(.36,.2));show(False,h.o,cuff);HD={sd:dict(at=(q*1.1,3.6,F0+13.2),x=(-q*.6,-.3,.8),z=(q*.4,-1,0),pole=(q,.2,-1),curl=(.6,.65,.7,.75),thumb=(.4,.3)) for sd,q in(('L',1),('R',-1))}
        a=t if t<11 else t-T
        if t<1.05 or t>21.42:stand(t,6.2,-1.0,(0,-6*S(.3,.6,a)),{sd:dict(at=(q*3.2*math.cos(1.)-.6,6.2-q*3.2*math.sin(1.)-.3,F0+lerp(8.6,10.4,S(.34,.5,a))),x=(q*.4,-.6,.3),z=(0,.1,1),pole=(q,.4,-.8),curl=(.2,.2,.25,.3),spread=.4,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))},wide=.9*S(.34,.5,a),pain=.4*S(.34,.5,a))
        elif t<7.4:crouch(t,3.6*(1-S(2.30,2.95,t)))
        elif t<8.45:crouch(t)
        elif t<14.14:hang(t,dz)
        elif t<16.1:stand(t,4.9,-1.05,(-10+6*math.sin(1.5*t),8),HD,pain=.75,wide=.3)
        elif t<17.02:y=lerp(5.2,9.6,S(16.40,16.85,t));P0={sd:dict(at=(q*2.6,y-3.4,F0+11.6),x=(q*.1,-.3,1),z=(0,1,.1),pole=(q,.2,-1),curl=(.05,.06,.08,.1),spread=.5,thumb=(.05,.05)) for sd,q in(('L',1),('R',-1))};stand(t,y,-.45,(-6,2),P0,wide=.4,pain=.2)
        elif t<18.15:
            g.visible(False);w=V3(7.18+.12*pr,3.5,F0+10.4);i=S(17.1,17.42,t);w=w+V3(-3.*(1-i)-.25*(1-pr)*(t>17.55),-1.0*(1-i),-.8*(1-i));x=V3(.66,.06,.75);z=V3(-.75,.1,.66)
            h.set((0,0,0),x,z,curl=((.05,.10,.08),.85,.9,.95),thumb=(.75,.7),scale=1.25);b='finger2-3.R';tip=((np.array(h.h.M[b])@np.r_[h.h.tail[b],1])[:3]-h.c)@h.B.T@h.T*1.25;h.set(w-tip,x,z,curl=((.05,.10,.08),.85,.9,.95),thumb=(.75,.7),scale=1.25);show(True,h.o)
            wr=((np.array(h.h.M['wrist.R'])@np.r_[h.h.head['wrist.R'],1])[:3]-h.c)@h.B.T@h.T*1.25+w-tip;e=wr-nrm(x)*6.5;u=np.linspace(0,1,12)[:,None];tubes('cuf',[lerp(wr-nrm(x)*.9,e,u)],[lerp(.52,.75,u[:,0])],mat('cufm',GUY['shirt'],.75),24);show(True,cuff)
        else:sit(t)
        if not 17.02<=t<18.15:g.visible(True)
        k=spring(3.04,t,.3,16)*(1-S(3.62,3.74,t));[put(o,(0,-6.2,11.2),(0,(1 if i else -1)*.8,0),max(k,1e-3)) for i,o in enumerate(X_)];show(3.04<t<3.74 and False,*X_)
        R(t);s.cam()
    return fr
if __name__=='__main__': run(dict(A=A_),CUT)
