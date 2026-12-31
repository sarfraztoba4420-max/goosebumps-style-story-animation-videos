"""Lecture: how a root canal saves a tooth. See kit.py for usage, tooth.py for the teeth. 1 unit = 1 mm (head shots: 10 cm)."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from tooth import *
X_={};exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cues.py')).read(),X_);CUT=X_['CUT']
at=lambda q:CUT[NAMES.index(q)]
NAMES='ABCDEFGHIJKLMNOPQRTUVWXYZabcdefghijk'
c0=lambda q:(at(q),CUT[NAMES.index(q)+1])
def dark(top=(.060,.085,.12),low=(.006,.009,.016),k=.40,soft=.85): world(top=top,low=low,k=k,soft=soft)
def lamps(e=1.,c=(0,0,-4)): c=V3(*c);light(c+V3(-14,-26,26),c,5000*e,9,(1,.96,.90));light(c+V3(22,-16,6),c,1700*e,9,(.80,.90,1));light(c+V3(4,18,22),c+V3(0,0,6),3000*e,8,(.70,.85,1))
def cam(t,q,a,b,ta,tb,lens=50,ease=True,**k):
    """slow move from a to b over the whole shot q"""
    s,e=c0(q);u=(t-s)/(e-s);u=S(-.12,1.12,u) if ease else u;look(lerp(a,b,u),lerp(ta,tb,u),lens,t,.0025,**k)
class Jaw:
    """the cut jaw with everything in it"""
    def __init__(s,wide=True,h=.06,lo=None,hi=None,back=dict(),dam=False,mid=True):
        dark();lamps();lo=lo or ((-25,-21) if wide else (-15.4,-20));hi=hi or ((25,9.6) if wide else (15.4,9.6));s.s=Sec(lo,hi,h);s.v=Vessels(lo[0]-.5,hi[0]+.5);s.b=Back(x=min(hi[0],25) if wide else 15.4);s.key=None;s.mid=mid
        if dam: s.dam=damsheet('dam',mat('latex',(.03,.28,.33),.42,coat=.25,sss=.05),back=True);s.dam(1.)
    def set(s,ves=None,crown=None,**k):
        s.s.set(**k);s.v.set(**(ves or {}));c=crown or {};q=tuple(sorted((a,round(b,3)) for a,b in c.items()))
        if s.mid and q!=s.key:s.b.crown(**c);s.key=q
SHD=dict(decay=1.,dead=1.)
def beat(t,f=1.25): x=(t*f)%1.;return math.exp(-6*x)+.5*math.exp(-60*(x-.28)**2)
# ---------- the head ----------
class Head:
    def __init__(s,col=(.20,.50,1.),a=.55,es=.95):
        from human import Human
        h=s.h=Human('male','hd');f=[q for q,g in zip(h.F,h.G) if g=='body' and h.V[q][:,2].min()>3. and np.abs(h.V[q][:,0]).max()<4.6];s.m=glow('hdm',col,es,a,edge=-1.7);s.o,s.mv=h.build('hd',f,s.m,None,2);s.o.visible_shadow=False
        light((-3,-5,11),(0,-1,7.6),170,2.);light((4,-4,7),(0,-1,7.6),70,2.,(.7,.85,1));light((0,4,10),(0,0,8),160,2.,(.5,.7,1));B=mat('mandm',(.80,.72,.56),.45,coat=.2,sss=.1,bump=.2,bscale=30,bdist=.004,alpha=.96)
        ay=lambda x:-1.44+.42*(np.abs(x)/.31)**2.2
        def jaw(p,up=False):
            X,Y,Z=p;A=np.abs(X);d=None;pts=[(x,float(ay(x))) for x in np.linspace(0,.315,9)]
            z0=7.31 if not up else 7.76
            for (a,b),(c,e) in zip(pts[:-1],pts[1:]): q=seg((A,Y,Z),(a,b+.03,z0),(c,e+.03,z0),.085,.085,.62);d=q if d is None else np.minimum(d,q)
            d=smax(d,(-1 if not up else 1)*0+(Z-7.40 if not up else 7.70-Z),.05)
            if not up: d=smin(d,seg((A,Y,Z),(.315,-1.0,7.25),(.43,-.68,7.20),.10,.10),.06);d=smin(d,seg((A,Y,Z),(.43,-.68,7.22),(.50,-.58,7.72),.10,.055,1.6),.08);d=smin(d,seg((A,Y,Z),(.50,-.58,7.72),(.52,-.52,7.93),.05,.055),.04)
            return d
        sdf('mand',jaw,(-.7,-1.65,7.0),(.7,-.3,8.1),.016,B);sdf('maxi',lambda p:jaw(p,True),(-.5,-1.65,7.6),(.5,-.8,8.0),.016,B);s.e=mat('hte',(.88,.86,.80),.18,coat=.9,sss=.1);s.hot=mat('hth',(1.,.25,.10),.25,coat=.6,emit=(1.,.10,.03),es=0.);w=[.055,.06,.07,.07,.072,.105,.10];s.tm=None
        for up in(0,1):
            for sg in(-1,1):
                x=0.
                for i,k in enumerate(w):
                    kk=k*(1.35 if up and i<2 else 1);arc=x+kk/2;x+=kk;q=np.linspace(0,.33,400);L=np.r_[0,np.cumsum(np.hypot(np.diff(q),np.diff(ay(q))))];X=float(np.interp(arc,L,q));Y=float(ay(X));tg=np.array([1,(ay(X+.002)-ay(X-.002))/.004]);an=math.atan2(tg[1],tg[0]);d=.038 if i<3 else .058
                    hot=not up and sg<0 and i==5;o=rbox('hx%d%d%d'%(up,sg,i),(kk*.94,d*2*(.9 if i<3 else 1),.125 if i<3 else .105),.026,s.hot if hot else s.e,5);put(o,(sg*X,Y,7.64+.005*0 if up else 7.485),(0,0,sg*an))
                    if hot:s.tp=V3(sg*X,Y,7.485)
        s.rg=[ball('hr%d'%i,(0,0,0),1.,glow('hrm%d'%i,(1.,.14,.05),1.6,.6,edge=-3.),4) for i in range(3)];s.gl=ball('hg',(0,0,0),1.,glow('hgm',(1.,.10,.03),2.2,.9,edge=3.2),4)
        for o in s.rg+[s.gl]:o.visible_shadow=False
        s.mv(h.V)
    def pain(s,t,k,r=.42,col=None):
        b=beat(t);tint(s.hot,col=lerp((.88,.86,.80),(1.,.18,.08),k),es=k*(1.2+2.2*b));put(s.gl,tuple(s.tp),(0,0,0),(.15+.10*b)*k+1e-4)
        for i,o in enumerate(s.rg): x=(t*1.25*.8+i/3)%1.;put(o,tuple(s.tp),(0,0,0),(.06+r*x)*(k>0)+1e-4);setalpha(o.data.materials[0],.7*k*(1-x)**1.6)
def molar(name='mol',m=None,f=tooth,h=.11):
    v,fc=iso(f,(-6.5,-6.2,-14.8),(6.5,6.2,8.8),h);C=mix(np.broadcast_to(V3(.88,.86,.79),v.shape),[.80,.62,.38],sm(.6,-.4,v[:,2]));return mesh(name,v,fc,m or mat('en',(.9,.88,.82),.13,coat=1.,sss=.2,attr=True,bump=.05,bscale=2.,bdist=.05),C)
def pulp3(name,m,h=.09,grow=0.):
    """the real pulp: a chamber, four horns, two canals in the front root and one wide canal in the back root"""
    def f(p):
        X,Y,Z=p;d=boxf(p,(0,0,.75),(2.35,1.9,1.15),.7)
        for x,y in((-1.9,-1.5),(-1.9,1.5),(1.8,-1.4),(1.8,1.4)):d=smin(d,seg(p,(x*.85,y*.85,1.3),(x*1.12,y*1.12,3.1),.55,.12),.3)
        zc=np.clip(Z,-14.9,.9);r=rcan(zc,0)*.92
        for C,a,ys in((CM,AM,(-1.,1.)),(CD,AD,(0.,))):
            for s_ in ys: yy=s_*np.interp(Z,[a,-7,-1],[.55,1.75,1.45]);e=1.7 if s_==0 else 1.;q=np.maximum(np.hypot(X-C(zc),(Y-yy)/e)-r,np.maximum(a-Z,Z-.9));d=smin(d,q,.22)
        return d-grow
    v,fc=iso(f,(-6,-3.4,-14.2),(6,3.4,3.8),h);k=n3(v+20,.9,3,3);return mesh(name,v,fc,m,mix(np.broadcast_to(V3(.80,.10,.09),v.shape),[1.,.45,.36],np.clip((k-.3)*2,0,1)))
SHELL=lambda n='shell',a=.62:glow(n,(.42,.68,1.),.95,a,edge=-1.5)
def A_():                                               # hook: solid tooth turns to glass, a beating core inside
    dark();lamps(1.05,(0,0,-3));o=molar();sh=molar('shell',SHELL());sh.visible_shadow=False;m=mat('pulpm',rough=.3,coat=.7,sss=.15,emit=(1.,.08,.04),es=0.,attr=True);p=pulp3('pp',m);em=o.data.materials[0]
    def fr(t):
        k=S(2.55,3.35,t);b=beat(t,1.1);tint(em,alpha=1-k);show(k<.999,o);show(k>.001,sh,p);setalpha(sh.data.materials[0],.62*k);tint(m,es=.25+.9*b*k)
        a=-.55+.16*t;M=Matrix.Rotation(a,4,'Z')
        for q in(o,sh,p):q.matrix_world=M
        p.matrix_world=M@Matrix.Scale(1+.012*b,4);cam(t,'A',(-6,-42,14),(3,-37,5),(0,0,-3.2),(0,0,-3.2))
    return fr
def B_():                                               # the pain
    dark(top=(.05,.075,.13));H=Head()
    def fr(t): k=S(5.3,6.6,t);H.pain(t,k);setalpha(H.m,.55);tp=H.tp;cam(t,'B',(-3.3,-6.6,8.25),(-2.0,-4.1,7.75),(0,-.62,7.95),tuple(tp*.75+V3(0,-.9,7.7)*.25))
    return fr
def C_():                                               # the tooth among its neighbours
    dark();lamps(1.1,(0,0,2));R=Row()
    def fr(t): cam(t,'C',(-17,-30,20),(-5,-25,15),(-1,0,1.),(0,0,2.4))
    return fr
def D_():                                               # the front half slides away
    J=Jaw();R=Row(half=-1,y1=8.)
    J.set()
    def fr(t):
        k=S(13.5,15.3,t)**1.3;M=Matrix.Translation((-52*k,-10*k,2*k));
        for o in R.o:o.matrix_world=M;o.hide_render=k>.995
        cam(t,'D',(-7,-36,17),(-4,-32,6),(0,0,.5),(0,0,-4.4))
    return fr
def E_():                                               # outer shell, then dentin
    J=Jaw(h=.055)
    def fr(t):
        a=S(19.3,20.2,t)*(1-S(23.7,24.2,t));b=S(24.0,24.6,t);J.set(hl='enamel' if t<23.95 else 'dentin',hlk=(a if t<23.95 else b)*.85);pin('enamel',(-3.9,-.05,5.2));pin('dentin',(-1.9,-.05,-1.75));pin('gum',(5.75,-.05,1.4));pin('bone',(0,-.05,-10.5));pin('pdl',(-6.1,0,-6))
        cam(t,'E',(-4,-32,6),(-2.5,-17,6.5),(0,0,-4.4),(-.3,0,2.4))
    return fr
def F_():                                               # dentin close up: tubes
    dark(top=(.12,.08,.05),low=(.012,.008,.008));light((-6,-12,12),(0,0,0),900,4,(1,.92,.80));light((9,-6,-4),(0,0,0),300,4,(.7,.85,1));n=300;x=np.linspace(-8.5,8.5,760);z=np.linspace(-5.2,5.2,470);X,Z=np.meshgrid(x,z,indexing='ij');r=np.random.default_rng(2);P=[]
    for i in range(-13,14):
        for j in range(-9,10):P.append((i*.74+(j%2)*.37+r.normal()*.055,j*.64+r.normal()*.055))
    P=np.array(P);R=r.uniform(.125,.165,len(P));T=cKDTree(P);d,i=T.query(np.c_[X.ravel(),Z.ravel()]);d=(d-R[i]).reshape(X.shape);nn=fbm(X*3+30,Z*3+30,4);C=mix(np.broadcast_to(V3(.72,.48,.24),X.shape+(3,)),[.92,.72,.45],np.clip((nn-.25)*1.8,0,1));C=mix(C,[.97,.86,.66],np.exp(-((d-.05)/.05)**2)*.8);C=mix(C,[.10,.03,.02],sm(.0,-.05,d));H=1.6*np.sqrt(np.clip(-d/.12,0,1))+.10*(nn-.47)-.05*np.exp(-((d-.05)/.05)**2);mesh('dt',np.stack([X,H,Z],-1),gridfaces(760,470),wet('dtm',sss=.15,cap=0,fine=12,bump=.2,bdist=.03,coat=.5,var=.1),C)
    N=60;s=r.integers(0,len(P),N);S1=Swarm('fl',N,glow('flm',(.45,.85,1.),1.6,.9,edge=1.6),sub=2)
    def fr(t): q=((t-25)*.9+np.linspace(0,7,N)%1.)%1.;S1.set(np.c_[P[s,0],1.2-3.6*q,P[s,1]],.10*np.sin(np.pi*q));cam(t,'F',(-5,-9.5,3.5),(2.2,-7.2,1.6),(-.8,0,.2),(.6,0,0),focus=(0,0,0),fstop=.28)
    return fr
def G_():                                               # the pulp: vessels and nerves
    J=Jaw(False,h=.036,lo=(-12,-6.5),hi=(12,9.6))
    def fr(t): b=beat(t,1.1);J.set(hl='pulp',hlk=S(28.3,29.3,t)*.6,infl=.05*b,ves=dict(k=1.05+.12*b,fire=.3-.4*t if 0 else None));pin('pulp',(.2,-.4,1.1));pin('nerve',J.v.P[10][124]);pin('artery',J.v.P[0][118]);cam(t,'G',(-3.4,-15,7),(1.0,-9.5,3.2),(0,0,2.2),(0,0,.7))
    return fr
def H_():                                               # down the canals
    J=Jaw(h=.05)
    def fr(t): J.set(hl='canal',hlk=S(37.2,38.2,t)*.75,ves=dict(k=1.1));pin('cm',(float(CM(-7)),-.3,-7));pin('cd',(float(CD(-7)),-.3,-7));a=S(34.0,37.6,t);look(lerp((-1.5,-12.5,3.4),(-3.5,-27,-1.5),S(33.8,39.6,t)),lerp((-1.2,0,.9),(0,0,-5.6),a),50,t,.003)
    return fr
def I_():                                               # two roots, three canals
    dark();lamps(.8,(0,0,-3));sh=molar('shell',SHELL(a=.50));sh.visible_shadow=False;m=mat('pulpm',rough=.3,coat=.7,sss=.15,emit=(1.,.08,.04),es=.35,attr=True);p=pulp3('pp',m)
    def fr(t):
        a=-.45+1.05*S(40.2,45.4,t);M=Matrix.Rotation(a,4,'Z')
        for q in(sh,p):q.matrix_world=M
        for n,q in(('c1',(float(CM(-7)),-1.75,-7)),('c2',(float(CM(-7)),1.75,-7)),('c3',(float(CD(-7)),0,-7)),('r1',(float(CM(-11.)),0,-12.6)),('r2',(float(CD(-11)),0,-12.4))):pin(n,M@Vector(q))
        cam(t,'I',(-9,-42,4),(-5,-38,0),(0,0,-3.2),(0,0,-3.3))
    return fr
def J_():                                               # bacteria make acid on the enamel
    dark(top=(.05,.09,.09),low=(.006,.012,.014));light((-7,-10,14),(0,0,0),1500,5,(1,.95,.88));light((10,-3,5),(0,0,0),500,4,(.7,.9,1));x=np.linspace(-20,20,820);y=np.linspace(-9,17,540);X,Y=np.meshgrid(x,y,indexing='ij');n=fbm(X*.35+9,Y*.35+9,3);n2=fbm(X*3+9,Y*3+9,5);w,_=worley(X*1.8+30,Y*1.8+30,3);r=np.random.default_rng(4);N=230;P=np.c_[r.normal(0,3.4,N),r.normal(.4,2.6,N)];hz=lambda a,b:1.6*(fbm(np.asarray(a)*.35+9,np.asarray(b)*.35+9,3)-.47);B=Bugs(N,2,size=.30);SU=Swarm('sug',70,mat('sugm',(.95,.95,1.),.08,coat=.8,trans=.5,emit=(.8,.85,1),es=.12),*(lambda b:(b[0],b[1]))((V3([1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1],[-1,1,1],[-1,1,-1],[-1,-1,1],[-1,-1,-1])*.6,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])));AC=Swarm('acid',220,glow('acm',(1.,.80,.08),1.2,.85,edge=1.8),sub=2);ph=r.uniform(0,1,220);bi=r.integers(0,N,220);sp=np.c_[r.uniform(-7,7,70),r.uniform(-4,5,70)];st=r.uniform(0,1,70);em=wet('enj',sss=.15,cap=0,fine=5,bump=.12,bdist=.03,coat=.9,var=.05,rough=.24);M=rots(70,r)
    def fr(t):
        k=S(47.6,51.6,t);g=np.exp(-((X/4.8)**2+((Y-.4)/3.8)**2));pit=k*g*np.clip((w-.15)*1.5,0,1);Zz=hz(X,Y)-1.0*pit-.03*n2;C=mix(np.broadcast_to(V3(.86,.85,.80),X.shape+(3,)),[.96,.96,.93],n2);C=mix(C,[.62,.42,.16],np.clip(pit*1.5,0,.8));mesh('ens',np.stack([X,Y,Zz],-1),gridfaces(820,540),em,C)
        bz=hz(P[:,0],P[:,1])+.24-.5*k*np.exp(-((P[:,0]/4.8)**2+((P[:,1]-.4)/3.8)**2));Q=np.c_[P,bz];B.set(Q,1.,t,.10);q=np.clip((t-45.8)*.38-st*.6,0,1);fall=np.c_[sp,hz(sp[:,0],sp[:,1])+.35+7*(1-q)**1.5];SU.set(fall,.27*(1-S(48.6,49.8,t))*np.clip(q*20,0,1)+1e-4,M)
        a=((t*.55+ph)%1.);on=S(49.0,50.0,t);AC.set(Q[bi]+np.c_[1.0*np.sin(ph*40)*a,.9*np.cos(ph*57)*a,-.10+.4*np.sin(np.pi*a)-.35*a],.24*np.sin(np.pi*a)*on+1e-4);pin('bact',Q[np.argmin(np.hypot(P[:,0]+2.2,P[:,1]+1.0))]);pin('acid',(1.4,-1.4,.2));cam(t,'J',(-6,-13,8.5),(2.5,-10.5,7),(0,0,.3),(.4,0,-.1),focus=(0,-.5,0),fstop=.5)
    return fr
def K_():                                               # the cavity grows
    J=Jaw(h=.042,wide=False,lo=(-15.4,-8),hi=(15.4,9.6))
    def fr(t): d=.04+.96*S(51.9,56.4,t)*.86;J.set(decay=d,crown=dict(decay=round(d*12)/12));pin('cav',(2.75,-.1,max(7.1-4*d*.6,4.6)));cam(t,'K',(-2.5,-19,8.5),(1.2,-13.5,6.5),(0,0,3.6),(1.4,0,4.0))
    return fr
def L_():                                               # bacteria near the pulp, it turns red
    J=Jaw(h=.028,wide=False,lo=(-8.5,-4.5),hi=(11.5,9.6));r=np.random.default_rng(3);N=130;a=r.uniform(0,TAU,N);q=np.sqrt(r.uniform(0,1,N));P0=np.c_[2.75+.7*q*np.cos(a),.35+0*a,5.7+1.5*q*np.sin(a)];P1=np.c_[2.5+1.15*q*np.cos(a),.30+0*a,3.9+1.0*q*np.sin(a)];B=Bugs(N,5,size=.105)
    def fr(t): k=S(56.5,59.0,t);rd=S(58.7,60.8,t);d=.87+.13*k;b=beat(t);J.set(decay=d,red=rd,beat=b,infl=.4*rd,crown=dict(decay=1.),ves=dict(k=1+.35*rd));B.set(lerp(P0,P1,k),1.,t,.09);pin('inf',(.3,-.5,.9));cam(t,'L',(3.8,-12,6.8),(-.6,-10.2,4.0),(2.0,0,4.4),(1.0,0,2.2))
    return fr
def M_():                                               # a hurt finger can swell
    dark();light((-22,-40,18),(0,0,-10),9000,14,(1,.95,.88));light((34,-16,-6),(0,0,-10),3500,12,(.75,.88,1));light((0,30,16),(0,0,-8),6000,12,(.6,.8,1));F=Finger();base=F.P.copy();c=np.array([0.,-5.5,-8.]);g=np.exp(-(((base[:,0])/7.5)**2+((base[:,2]+8)/8.)**2)**1.2);C0=np.asarray(F.C).reshape(-1,3);ar=[arrow('ma%d'%i,(0,0,0),(1,0),3.,.45,(1.,.80,.10)) for i in range(3)]
    def fr(t):
        k=S(62.4,64.2,t)*(1+.04*math.sin(9*t));P=base+F.N*(2.3*k*g)[:,None];F.set(P,mix(C0,[.86,.10,.08],np.clip(g*k*.75,0,1)))
        for i,(p,d) in enumerate((((-10.6,-4,-8),(-1,0)),((10.6,-4,-8),(1,0)),((0,-4,3.2),(0,1)))):
            on=S(63.0,63.4,t);tip=V3(*p)+V3(d[0],0,d[1])*(2.6+1.2*k+.5*math.sin(5*t));v=arrow('ma%d'%i,tip,d,3.4,.55,(1.,.80,.10));show(on>.5,v)
        cam(t,'M',(-20,-58,6),(-6,-54,2),(0,0,-8),(0,0,-8))
    return fr
def N_():                                               # the pulp has no room
    J=Jaw(h=.034,wide=False,lo=(-11.5,-6.5),hi=(11.5,9.6))
    def fr(t):
        b=beat(t);J.set(decay=1.,red=.75,beat=b,infl=.5+.35*b,hl='dentin',hlk=S(67.0,67.6,t)*(1-S(69.6,70.2,t))*.55,crown=dict(decay=1.),ves=dict(k=1.3));pin('wall',(-3.4,0,-.6))
        for i,(p,d) in enumerate((((-2.5,-.7,.9),(-1,0)),((2.5,-.7,.7),(1,0)),((0,-.7,2.1),(0,1)))): q=.18*b;v=arrow('na%d'%i,V3(*p)+V3(d[0],0,d[1])*(.02-q),d,1.15,.15,(1.,.85,.2));show(t>65.9,v)
        cam(t,'N',(-2.6,-13.5,4.6),(-.6,-11,2.6),(0,0,1.6),(0,0,1.0))
    return fr
def O_():                                               # pressure up, vessels squeezed, the nerve fires
    J=Jaw(h=.045)
    def fr(t): b=beat(t,1.6);sq=S(71.9,73.2,t);fi=(t-73.7)*.62 if t>73.7 else None;J.set(decay=1.,red=1.,beat=b,infl=.7+.6*S(70.4,71.8,t)+.25*b,crown=dict(decay=1.),ves=dict(k=1.25,squeeze=sq,fire=fi));pin('press',(.0,-.6,1.0));pin('sq',J.v.P[0][108]);pin('ner',J.v.P[10][60]);k=S(73.0,75.8,t);look(lerp(lerp((-1.0,-11,3.4),(-2.0,-10.5,2.2),S(70.3,73,t)),(-3.4,-33,-1.0),k),lerp((0,0,.7),(0,0,-5.4),k),50,t,.004)
    return fr
def P_():                                               # the cold test
    dark(top=(.05,.10,.16));lamps(1.05,(0,0,3));R=Row();ice=rbox('ice',(9,9,9),1.2,glass('icem',(.70,.90,1.),.35,.42),6);io=rbox('icei',(8.2,8.2,8.2),1.4,glow('icg',(.45,.80,1.),.55,.35,edge=1.2),6);dr=[ball('dr%d'%i,(0,0,0),1.,glass('drm',(.8,.93,1.),.2,.5),3) for i in range(6)];rg=[ball('cr%d'%i,(0,0,0),1.,glow('crm%d'%i,(.30,.75,1.),1.5,.6,edge=-3.),4) for i in range(3)];en=mat('coldt',(.9,.88,.82),.14,coat=.9,sss=.18,attr=True,emit=(.15,.55,1.),es=0.);R.t.data.materials[0]=en
    for o in rg:o.visible_shadow=False
    def fr(t):
        k=S(78.9,80.2,t);u=S(82.0,83.0,t);p=lerp((-14,-10,26),(-.3,-.5,12.1),k)+V3(12,-6,16)*u
        for o in(ice,io):put(o,tuple(p),(.35+.1*math.sin(t),.30,.5+.3*t*.3))
        c=S(80.2,80.7,t)*(1-S(82.0,82.9,t));tint(en,es=.75*c)
        for i,o in enumerate(rg): x=((t-80.2)*.9+i/3)%1.;put(o,(0,0,6.5),(0,0,0),2+7*x);setalpha(o.data.materials[0],.55*c*(1-x)**1.5)
        for i,o in enumerate(dr): q=((t*.7+i*.17)%1.);put(o,tuple(V3(-1.8+.8*i,-5.1-.05*i,7.2-7*q*q)),(0,0,0),(.30,.26,.42*(1+.5*q)));show(k>.95 and u<.1 or q*0>1,o)
        pin('tooth',(0,-4.6,4.4));cam(t,'P',(-13,-34,22),(-7,-29,19),(0,0,5.6),(0,0,4.8))
    return fr
def Q_():                                               # the pain lingers
    J=Jaw(h=.05)
    def fr(t): b=beat(t,1.6);J.set(decay=1.,red=1.,beat=b,infl=.9+.3*b,crown=dict(decay=1.),ves=dict(k=1.25,squeeze=.6,fire=(t-84.7)*.62));pin('pulp',(.2,-.5,1.));cam(t,'Q',(6,-31,3),(2.0,-21,3.6),(0,0,-4.4),(0,0,-1.6))
    return fr
def R_():                                               # it goes quiet: the pulp dies
    J=Jaw(h=.05)
    def fr(t): live=1-S(94.7,95.6,t);b=beat(t,1.6)*live;d=S(97.0,100.6,t);J.set(decay=1.,red=1.-.75*d,beat=b,infl=.9*(1-d)+.3*b-.0,dead=d,crown=dict(decay=1.),ves=dict(k=1.25-.45*d,squeeze=.6,dead=d,fire=(t-84.7)*.62 if live>.3 else None));pin('pulp',(.2,-.5,1.));cam(t,'R',(2.,-21,3.6),(-3,-24,1.),(0,0,-1.6),(0,0,-3.8))
    return fr
def T_():                                               # abscess
    J=Jaw(h=.048);P,sd=canalpts(420);B=Bugs(420,7,size=.10);r=np.random.default_rng(8);N=150;w=r.integers(0,2,N);a=r.uniform(0,TAU,N);q=np.sqrt(r.uniform(0,1,N));c=np.where(w[:,None],[[float(CD(AD)),0,AD-.6]],[[float(CM(AM)),0,AM-.5]]);E=Bugs(N,9,'bugb',size=.11);wb=Swarm('wbc',46,mat('wbm',(.93,.90,.72),.4,coat=.5,sss=.3),sub=3);wa=r.uniform(0,TAU,46);wq=np.sqrt(r.uniform(.05,1,46));wi=np.arange(46)%3>0
    def fr(t):
        f=2.-17*S(101.5,103.6,t);pu=S(103.7,107.6,t);b=beat(t,1.2);J.set(decay=1.,dead=1.,pus=pu+1e-3 if t>103.7 else 0,beat=b,crown=dict(decay=1.),ves=dict(k=.8,dead=1.));B.set(P,sm(-.5,.6,P[:,2]-f),t,.05);k=sm(0,.35,pu*1.2-q*.8);E.set(c+np.c_[1.9*q*np.cos(a)*(.3+.7*pu),np.full(N,-.62),1.9*q*np.sin(a)*(.3+.7*pu)],k*(t>103.7)+1e-3,t,.10)
        wc=np.where(wi[:,None],[[float(CD(AD)),0,AD-.6]],[[float(CM(AM)),0,AM-.5]]);wb.set(wc+np.c_[2.3*wq*np.cos(wa+.2*t)*pu,np.full(46,-.55),2.2*wq*np.sin(wa+.2*t)*pu],.30*pu+1e-4);pin('abs',(float(CD(AD))+.6,-.8,AD-1.));pin('bug',(float(CD(-6)),-.3,-6));k=S(102.6,105.4,t);look(lerp((-1,-20,2),(.6,-14.5,-10.0),k),lerp((0,0,-2.6),(.5,0,-12.4),k),50,t,.003)
    return fr
def U_():                                               # antibiotics cannot get in
    J=Jaw(h=.045);cp=bpy.data.objects.new('cap',None);link(cp);a=lathe('ca',[(0,-2.6),(.6,-2.5),(1.1,-2.1),(1.3,-1.5),(1.3,.1),(0,.1)],mat('cam',(.05,.62,.60),.2,coat=1.),48);b=lathe('cb',[(0,.1),(1.22,.1),(1.22,1.5),(1.05,2.1),(.55,2.5),(0,2.6)],mat('cbm',(.95,.95,.93),.2,coat=1.),48)
    for o in(a,b):o.parent=cp
    r=np.random.default_rng(6);N=170;ph=r.uniform(0,1,N);off=r.normal(0,1,(N,2));D=Swarm('drug',N,mat('drugm',(.10,.95,.85),.25,coat=.6,emit=(.05,.95,.80),es=.9),sub=2);P,sd=canalpts(300,5);B=Bugs(300,7,size=.12)
    def fr(t):
        k=S(109.4,110.3,t);u=S(111.0,111.6,t);put(cp,(-9.5+0*k,-9.5,-3.2+.3*math.sin(2*t)),(.4,.9+.4*t,.2),1.15*k*(1-u)+1e-4);tm=max(t-111.2,0);J.set(decay=1.,dead=1.,pus=.8,beat=beat(t),crown=dict(decay=1.),ves=dict(k=.85,dead=1.));B.set(P,1.,t,.05)
        s=np.clip(tm*.36-ph*1.15,0,None);x=np.where(s<1,-25+s*0,0);sid=np.arange(N)%3;goal=np.where(sid==0,float(CM(AM))-.3,np.where(sid==1,float(CD(AD))+.4,26.));g2=np.clip((s-.0)/.8,0,1);xx=-25+(goal+25)*g2;zz=-16.78+.16*off[:,1];up=np.clip((s-.8)/.5,0,1);b_=up*np.where(sid<2,1.,0);zz=zz+b_*(np.where(sid==0,AM,AD)-.5+16.78-1.2)+b_*np.abs(np.sin(6*s+ph*9))*.5;xx=xx+b_*(off[:,0]*1.1)
        D.set(np.c_[xx,-.30-.35*b_-.1*np.abs(off[:,1]),zz],.17*(s>0)*np.where(sid==2,1-g2**9,1)+1e-4);bl=S(114.9,115.3,t);pin('dead',(float(CM(-6)),-.3,-6));pin('drug',(-12,-.3,-16.8));pin('block',(float(CM(AM)),-.5,AM+.1));k=S(110.8,113,t);look(lerp((-7,-33,-2),(-1.5,-22,-11.),k),lerp((-2.5,0,-5),(0,0,-11.4),k),50,t,.003)
    return fr
def V_():
    J=Jaw(h=.055);P,sd=canalpts(420);B=Bugs(420,7,size=.10)
    def fr(t): b=beat(t);J.set(decay=1.,dead=1.,pus=.9,beat=b,crown=dict(decay=1.),ves=dict(k=.8,dead=1.));B.set(P,1.,t,.05);cam(t,'V',(-1.5,-25,-3),(-4,-33,6),(0,0,-6),(0,0,-4.2))
    return fr
def W_():                                               # step 1: numb it, put the rubber dam on
    dark();lamps(1.1,(0,0,3));R=Row();sy=bpy.data.objects.new('syr',None);link(sy);st=mat('steelh',(.62,.64,.67),.20,metal=1.);A=[lathe('nd',[(0,0),(.10,.25),(.11,14),(0,14)],st,16),lathe('hub',[(0,13),(.7,13),(1.0,14.5),(1.6,15.5),(1.6,16),(0,16)],mat('hubm',(.95,.60,.08),.4),32),lathe('brl',[(0,16),(2.,16),(2.05,16.4),(2.05,34),(2.4,34),(2.4,34.7),(0,34.7)],glow('brm',(.75,.90,1.),.75,.75,edge=-1.3),48),lathe('drg',[(0,16.3),(1.8,16.3),(1.8,27),(0,27)],glow('drgm',(.55,.85,1.),.55,.5),32),lathe('plg',[(0,27),(1.8,27),(1.8,27.9),(.5,28),(.5,40),(2.2,40),(2.2,40.8),(0,40.8)],mat('plm',(.25,.27,.30),.4),32)]
    for o in A:o.parent=sy
    ax=V3(-.42,-.50,.76);ax/=np.linalg.norm(ax);q=Vector((0,0,1)).rotation_difference(Vector(ax)).to_matrix().to_4x4();nb=ball('nb',(0,0,0),1.,glow('nbm',(.20,.75,1.),1.3,.75,edge=2.2),4);nb.visible_shadow=False;D=damsheet('damw',mat('latexw',(.03,.30,.36),.42,coat=.3,sss=.05))
    cl=tubes('clamp',[np.c_[5.45*np.cos(a),5.2*np.sin(a),np.full(90,3.1)] for a in(np.linspace(.62,math.pi-.62,90),np.linspace(math.pi+.62,TAU-.62,90))]+[np.c_[4.43+3.2*np.sin(np.linspace(0,math.pi,60)),np.linspace(-3.02,3.02,60),3.1+6.*np.sin(np.linspace(0,math.pi,60))**.8]],[.38,.38,.34],st,14)
    def fr(t):
        k=S(121.5,122.7,t);u=S(123.6,124.5,t);p=V3(-1.5,-6.7,-1.2)+ax*(16*(1-k)+34*u);sy.matrix_world=Matrix.Translation(tuple(p))@q;show(u<.99,*A);w=S(122.7,124.0,t);put(nb,(-1.0,-4.2,-1.6),(0,0,0),(5.5*w,3.4*w,4.2*w) if w>0 else 1e-4);setalpha(nb.data.materials[0],.75*(1-S(126.,127.5,t)))
        d=S(124.6,126.1,t);o=S(125.9,126.7,t);dm=D(d,o);dm.hide_render=t<124.6;dm.location.z=30*(1-S(124.6,125.8,t));c=S(126.7,127.4,t);cl.hide_render=c<=0;cl.matrix_world=Matrix.Translation((0,0,14*(1-c)));pin('numb',(-2,-6.4,-1.6));pin('dam',(-9,-9,1.0));q2=S(124,129.5,t);look(lerp((-20,-38,20),(-10,-38,32),q2),lerp((-1,-1,2.5),(0,0,2.6),q2),50,t,.003)
    return fr
CR0=dict(decay=1.,open=1.)
def X__():                                              # step 2: open the tooth
    J=Jaw(h=.05,lo=(-25,-12),hi=(25,9.6),dam=True);D=Drill();r=np.random.default_rng(5);N=170;ph=r.uniform(0,1,N);v=r.normal(size=(N,3));C=Swarm('chip',N,mat('chipm',(.90,.84,.70),.5),sub=1);WA=Swarm('wat',N,glass('watm',(.75,.92,1.),.2,.5),sub=1)
    def fr(t):
        o=S(131.4,136.0,t);on=8.2-8*o<6.7;q=1.0*S(135.9,136.8,t);sway=.9*math.sin(5.5*t)*sm(.1,.4,o);z=8.2-8.*o;D.set((.25+sway*(1-q),-.55,z+.1+(9*(1-S(129.9,131.3,t)))+11*q),60*t);J.set(decay=1.,dead=1.,open=o,clean_m=9,clean_d=9,gone=0.,ves=dict(k=.7,dead=1.,gone=S(134.6,135.4,t)),crown=dict(decay=1.,open=round(o*24)/24) if o>.02 else dict(decay=1.));a=(t*1.9+ph)%1.;s=(.075*(1-a)*np.clip(a*9,0,1)*(on and q<.05)+1e-4)
        P=V3(.25,-.7,z+.6)+np.c_[v[:,0]*2.6*a,-1.2*a+v[:,1]*.6*a,(3.5+1.8*v[:,2])*a-5*a*a];C.set(P,s);WA.set(P+v[:,[1,2,0]]*.7,s*1.1);pin('cham',(.3,-.2,.8));pin('bur',(.9,-.6,z+4));cam(t,'X',(-5,-28,12),(-2.0,-19,8.5),(0,0,4.6),(.1,0,2.6))
    return fr
def Y_():                                               # step 3: files
    J=Jaw(h=.05,dam=True);F=File();G=File('file2',(.10,.35,.85),r=(.13,.42));r=np.random.default_rng(3);N=120;ph=r.uniform(0,1,N);v=r.normal(size=(N,3));C=Swarm('deb',N,mat('debm',(.42,.26,.14),.4,coat=.5),sub=1)
    def fr(t):
        a=S(138.0,141.2,t);b=S(142.0,144.8,t);up=.5*math.sin(7*t);t1=lerp(16,-12.5,a)+(.9*up if .2<a<1 else 0)+26*S(141.0,142.0,t);t2=lerp(18,-12.1,b)+(.9*up if .2<b<1 else 0);F.set(float(t1),0,9*t,t1<17);G.set(float(t2),1,9*t,t2<17.5);cm=max(9-25*S(138.0,141.2,t),-13.);cd=max(9-25*S(142.0,144.8,t),-12.6);low=lambda p,q:float(min(9,lerp(2.,q,p))) if p>0 else 9.
        cm=low(a,-12.6);cd=low(b,-12.2);wd=.5*S(140,141.6,t)+.5*S(143,146,t);J.set(decay=1.,dead=1.,open=1.,gone=S(138,139,t),clean_m=cm,clean_d=cd,wide=wd,ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.5,clean_d=-13.2),crown=CR0);side=t>141.8;q=(t*1.1+ph)%1.;zz=(t2 if side else t1)+q*15;ok=(zz<7)&(zz>-12.5)&(.12<(b if side else a));C.set(np.c_[canalx(np.clip(zz,-14,30),side)+v[:,0]*.18,-.35-.1*np.abs(v[:,1]),zz],.10*ok*np.sin(np.pi*q)+1e-4);pin('file',(float(canalx(-4,0)),-.3,-4));pin('file2',(float(canalx(-4,1)),-.3,-4));cam(t,'Y',(-6,-36,7),(-1,-27,.5),(0,0,-1.4),(0,0,-4.6))
    return fr
def Z_():                                               # stops short of the tip
    J=Jaw(h=.02,wide=False,lo=(-13,-19),hi=(6,-4.5));F=File()
    def fr(t): a=S(146.4,149.6,t);tip=-9.0+(-12.85+9.0)*a;F.set(float(tip),0,3*t*(1-a)+60);J.set(dead=1.,gone=1.,clean_m=-12.85,clean_d=-12.4,wide=1.,ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.6,clean_d=-13.2));pin('tip',(float(canalx(tip+.05,0)),-.2,tip+.05));pin('apex',(float(CM(AM)),-.1,AM-.05));cam(t,'Z',(-6.0,-10.5,-8.6),(-4.4,-6.4,-11.6),(-3.6,0,-11.0),(-3.3,0,-12.5))
    return fr
def a_():                                               # what the files leave behind
    J=Jaw(h=.02,wide=False,lo=(-11.5,-12.8),hi=(4.6,1.));P,sd=canalpts(900,11,zlo=-11.5,zhi=-1,edge=True);P=P[sd==0][:300];B=Bugs(len(P),4,size=.085);P[:,1]=.22
    zz=P[:,2];P[:,0]=CM(zz)+np.sign(P[:,0]-CM(zz))*(rcan(zz,0)+np.interp(zz,[-13,-12,-1],[0,.16,.42])*1.)*.86;F=File();r=np.random.default_rng(2);T_s=Swarm('left',70,mat('leftm',(.50,.30,.16),.4,coat=.5),sub=2);k=r.integers(0,len(P),70);R=r.uniform(.05,.15,(70,3))
    def fr(t): J.set(dead=1.,gone=1.,clean_m=-13.,clean_d=-12.6,wide=1.,ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.6,clean_d=-13.2));F.set(-11.+18*S(152.0,154.0,t),0,3*t);B.set(P,1.,t,.04);T_s.set(P[k]+V3(0,.05,0),R);pin('wall',P[np.argmin(np.abs(P[:,2]+5.2)+9*(P[:,0]>CM(P[:,2])))]);cam(t,'a',(-5.6,-10,-3.6),(-3.6,-6.6,-5.),(-3.4,0,-5.6),(-3.4,0,-5.6))
    return fr
def b_():                                               # step 4: wash
    J=Jaw(h=.05,dam=True);P,sd=canalpts(420,11,edge=True,off=.05);B=Bugs(420,7,size=.10);st=mat('steelh',(.62,.64,.67),.20,metal=1.);r=np.random.default_rng(3);N=240;ph=r.uniform(0,1,N);v=r.normal(size=(N,3));C=Swarm('bub',N,glass('bubm',(.85,.97,1.),.1,.6),sub=2);hub=lathe('nhub',[(0,0),(.9,0),(1.1,.6),(1.1,4),(1.9,5),(1.9,24),(0,24)],mat('nhm',(.25,.62,.80),.3,coat=.5),40)
    def fr(t):
        s0=S(155.7,157.0,t);sw=S(159.6,160.6,t);out=S(162.8,163.9,t);tip=lerp(16,-9.,s0)+20*sw*(1-sw)*0;side=t>160.1;d=abs(2*sw-1) if 0<sw<1 else 1.;tz=float(-9.+16*(1-d)+22*out if t>157 else tip);rod('irr',tz,int(side),24,.16,.17,st);pt=toolpath(tz,24,int(side),200)[-1];put(hub,tuple(pt),(0,0,0));lv=-13+18*S(156.8,159.0,t)-0*out;kill=np.clip((t-157.6-(P[:,2]+13)*.10*0-ph[:1]*0-np.linspace(0,1,420)*3.8)/1.0,0,1);J.set(decay=1.,dead=1.,open=1.,gone=1.,clean_m=-12.6,clean_d=-12.2,wide=1.,bleach=lv,t=t,ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.5,clean_d=-13.2),crown=CR0);B.set(P+np.c_[0*kill,-.1*kill,2.*kill**2],1-kill+1e-3,t,.05)
        q=(t*.8+ph)%1.;sb=np.arange(N)%2;z=-12.5+q*17;C.set(np.c_[canalx(np.clip(z,-14,30),0)*(sb==0)+canalx(np.clip(z,-14,30),1)*(sb==1)+v[:,0]*.22*(1+2*sm(-1,2,z)),-.25-.1*np.abs(v[:,1]),z],.105*(z<lv)*np.sin(np.pi*q)*(.4+np.abs(v[:,2])*.5)+1e-4);pin('bl',(float(CD(-7)),-.3,-7));cam(t,'b',(-3,-34,6),(1.,-25,-.5),(0,0,-1.6),(0,0,-4.6))
    return fr
def c_():                                               # step 5: dry
    J=Jaw(h=.05,dam=True);pm=mat('papm',(.95,.94,.90),.8,bump=.3,bscale=8,bdist=.03)
    def fr(t): k=S(165.3,166.9,t);o=S(167.5,168.3,t);z=float(lerp(12,-12.3,k)+26*o);lv=5-19*S(164.5,167.0,t);J.set(decay=1.,dead=1.,open=1.,gone=1.,clean_m=-12.6,clean_d=-12.2,wide=1.,bleach=lv if lv>-12.4 else -99.,t=t,ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.5,clean_d=-13.2),crown=CR0);[rod('pp%d'%i,z+.3*i,i,22,.10,.42,pm) for i in(0,1)];pin('paper',(float(canalx(3.5,0)),-.4,3.5));cam(t,'c',(2,-30,3),(-1.5,-27,2),(0,0,-3.4),(0,0,-3.8))
    return fr
def d_():                                               # fill with gutta-percha
    J=Jaw(h=.05,dam=True);gm=mat('gpm',(.95,.33,.20),.38,coat=.45,sss=.15);r=np.random.default_rng(3);P,sd=canalpts(60,3,zlo=3,zhi=8);B=Bugs(60,8,size=.13);a0=r.uniform(-1.4,1.8,60);z0=r.uniform(0,3.,60)
    def fr(t):
        ka=S(168.6,170.9,t);kb=S(170.3,172.6,t);ga=lerp(-13.2,.3,S(171.6,173.8,t));gb=lerp(-13,.3,S(172.2,174.4,t));sh=S(173.6,174.6,t);J.set(decay=1.,dead=1.,open=1.,gone=1.,clean_m=-12.6,clean_d=-12.2,wide=1.,gp_m=float(ga),gp_d=float(gb),ves=dict(k=.6,dead=1.,gone=1.,clean_m=-13.5,clean_d=-13.2),crown=CR0)
        cut=99. if sh<=0 else float(lerp(14,.3,sh));rod('gp0',float(lerp(13,-12.4,ka)),0,20,.12,.55,gm,sh<1,cut=cut);rod('gp1',float(lerp(14,-12.0,kb)),1,20,.13,.60,gm,sh<1,cut=cut);k=S(174.4,175.6,t);bn=.35*abs(math.sin(3*t));B.set(np.c_[a0,np.full(60,.3),lerp(9.5+z0,.75+.8*z0,k)+bn*np.abs(np.sin(2*t+a0*3))],k*(1-S(177.6,178.7,t))+1e-3,t,.10);pin('gp',(float(CD(-5)),-.3,-5));pin('seal',(float(CM(-7.5))-rcan(-7.5,0)-.12,-.05,-7.5));cam(t,'d',(-1.5,-29,3),(-.5,-21,1.5),(0,0,-3.6),(0,0,-2.6))
    return fr
DONE=dict(decay=1.,open=1.,gone=1.,clean_m=-12.6,clean_d=-12.2,wide=1.,gp_m=.3,gp_d=.3);DV=dict(k=.6,dead=1.,gone=1.,clean_m=-13.5,clean_d=-13.2)
def e_():                                               # step 6: filling
    J=Jaw(h=.048,lo=(-25,-12),hi=(25,9.6))
    def fr(t): f=S(179.8,181.9,t);J.set(**DONE,fill=f,ves=DV,crown=dict(open=1.,fill=round(f*16)/16));pin('fil',(.3,-.1,4.0));cam(t,'e',(-1.5,-22,7),(0,-17,7.5),(0,0,1.6),(0,0,3.2))
    return fr
def crownshell(h=.13):
    m=mat('porc',(.93,.92,.88),.10,coat=1.,sss=.22,attr=True);v,f=iso(lambda p:np.maximum(np.maximum(tooth(p)-.04,-(tooth(p)+.95)*(1.)),1.62-p[2]),(-6.2,-5.8,1.),(6.2,5.8,8.9),h);return mesh('crs',v,f,m,Back.col(None,v))
def f_():                                               # and a crown
    dark();lamps(1.1,(0,0,3));R=Row(mode='prep');c=crownshell();rg=ball('fl',(0,0,3.),1.,glow('flm',(1.,.85,.45),1.4,.6,edge=-2.6),4);rg.visible_shadow=False
    def fr(t): k=S(183.4,185.4,t);put(c,(0,0,lerp(19,0,k)),(0,.25*(1-k),1.2*(1-k)));x=max(t-185.4,0)/1.1;put(rg,(0,0,4),(0,0,0),(5+7*x) if 0<x<1 else 1e-4);setalpha(rg.data.materials[0],.6*max(1-x,0));pin('crown',(-2,-4.4,4.5) if k>.99 else (-2,-4.4,4.5+19*(1-k)));cam(t,'f',(-16,-38,24),(-8,-30,17),(0,0,6.5),(0,0,3.4))
    return fr
def healed(J,t,**k): J.set(**DONE,fill=1.,ves=DV,crown=dict(),**k)
def g_():                                               # fed from around the root
    J=Jaw(h=.045);r=np.random.default_rng(4);P=[];R=[]
    for C,a,sg in((CM,AM,-1),(CM,AM,1),(CD,AD,-1),(CD,AD,1)):
        z=np.linspace(-1.6 if (C is CM)==(sg<0) else -4.6,a+.3,120);dx=J.s.X[:,0];ed=np.array([dx[(lambda c,d:np.argmin(np.abs(c-.17)+9*((np.sign(d)!=sg)|(np.abs(d)>2.9))+.02*np.abs(d)))(J.s.o[:,int((q+21)/J.s.h)],dx-float(C(q)))] for q in z]);ed=gaussian_filter1d(ed,3);P.append(np.stack([ed+.10*np.sin(z*2.2),np.full(120,-.12),z],-1));R.append(np.full(120,.085));M_=P[-1]
        for j in range(9): i=6+j*12;e=M_[i];q=np.linspace(0,1,14)[:,None];P.append(e+(V3(sg*(1.1+.3*r.random()),-.02,-.7+r.normal()*.3))*q+V3(0,0,.12)*np.sin(q*7));R.append(np.linspace(.06,.03,14))
    vm=mat('pdv',(.85,.04,.04),.3,coat=.6,emit=(1.,.05,.03),es=.25);o=tubes('pdv',P,R,vm,8);D=Swarm('nut',120,mat('nutm',(1.,.80,.30),.3,emit=(1.,.65,.15),es=1.2),sub=2);ph=r.uniform(0,1,120);w=r.integers(0,4,120)*10
    HC=[glow('hot',(1.,.30,.05),1.3,.0,edge=3.),glow('cold',(.2,.6,1.),1.3,.0,edge=3.)];bl=[ball('hc%d'%i,(-2.6+5.2*i,-1.5,10.6),1.,HC[i],4) for i in(0,1)]
    for q in bl:q.visible_shadow=False
    def fr(t):
        k=S(192.6,194.0,t);healed(J,t,hl='pdl',hlk=.75*k*(1-S(195.8,196.6,t)));tubes('pdv',P,[q*max(k,.01) for q in R],vm,8);u=(t*.22+ph)%1.;D.set(np.array([P[a][int((1-b)*119)] for a,b in zip(w,u)])-V3(0,.08,0),.11*k*np.sin(np.pi*u)+1e-4);on=S(196.8,197.6,t)*(1-S(199.4,200,t))
        for i,q in enumerate(bl): put(q,(-2.6+5.2*i,-1.5,9.6-1.2*S(197,198,t)+.2*math.sin(4*t+i)),(0,0,0),3.1);setalpha(HC[i],.95*on)
        pin('pdl',(float(P[0][60][0])-.02,-.2,float(P[0][60][2])));pin('gp',(float(CD(-4)),-.3,-4));q=S(196,198,t);look(lerp(lerp((-2,-27,1),(-2.5,-23,-5.),S(190,194,t)),(-2,-24,9),q),lerp(lerp((0,0,-3),(0,0,-6.6),S(190,194,t)),(0,0,2.4),q),50,t,.003)
    return fr
def h_():                                               # little pain, tender for some days
    dark(top=(.04,.10,.11));H=Head(col=(.16,.62,.85));setalpha(H.m,.55);ng=ball('ng',(0,0,0),1.,glow('ngm',(.15,.85,1.),1.3,.42,edge=2.0),4);ng.visible_shadow=False
    def fr(t): a=1-S(201.4,202.4,t);b=.30*S(205.3,206.0,t)*(1-S(206.6,208.2,t));H.pain(t,max(a*.9,b),.30);w=S(201.4,202.4,t)*(1-S(204.6,205.6,t));put(ng,tuple(H.tp),(0,0,0),.27*w+1e-4);pin('t',H.tp);cam(t,'h',(-2.4,-4.8,8.1),(-3.1,-5.6,8.2),(-.05,-.8,7.8),(0,-.7,7.95))
    return fr
def i_():                                               # almost nine out of ten
    dark();lamps(1.3,(0,0,0));light((0,-30,2),(0,0,0),1500,14);v,f=iso(tooth,(-6.5,-6.2,-14.8),(6.5,6.2,8.8),.17);C=mix(np.broadcast_to(V3(.88,.86,.79),v.shape),[.80,.62,.38],sm(.6,-.4,v[:,2]));T=[]
    for i in range(10): m=mat('tm%d'%i,(.9,.88,.82),.14,coat=1.,sss=.15,attr=True,emit=(1.,.7,.25),es=0.);T.append((mesh('tt%d'%i,v,f,m,C),m))
    c=crownshell(.17);tint(c.data.materials[0],emit=(1.,.72,.25));CS=[c]+[link(bpy.data.objects.new('crs%d'%i,c.data)) for i in range(1,9)]
    def fr(t):
        fall=S(214.0,215.6,t);k=S(217.7,218.8,t);tint(c.data.materials[0],es=.55*math.exp(-max(t-218.8,0)*1.2))
        for i,(o,m) in enumerate(T):
            a=spring(208.7+.13*i,t,1.2,9);x=-31.5+15.75*(i%5);z=11.5-23.5*(i//5)*1.;s=.72*max(a,1e-3);p=V3(x,0,z);put(o,p-V3(0,0,20*fall**2)*(i==9)+V3(0,-6*fall,0)*(i==9),(.12,.9*fall*(i==9),-.35+.05*math.sin(t+i)),s);tint(m,alpha=1-fall*(i==9));o.hide_render=i==9 and fall>.98
            if i<9:put(CS[i],tuple(p+V3(0,0,12*(1-k))),(.12,0,-.35+.05*math.sin(t+i)),.725*max(k,1e-3));CS[i].hide_render=k<=0
        cam(t,'i',(-6,-82,8),(4,-74,4),(0,0,-1),(0,0,-1))
    return fr
def j_():                                               # warning signs
    dark(top=(.16,.03,.03),low=(.018,.004,.006));H=Head(col=(.95,.30,.24),a=.50);b0=H.h.V.copy();c=V3(-.46,-1.02,7.36);g=np.exp(-(np.linalg.norm((b0-c)/V3(.42,.45,.42),axis=1))**2);sw=ball('sw',(0,0,0),1.,glow('swm',(1.,.10,.04),1.3,.75,edge=2.4),4);nk=ball('nk',(0,0,0),1.,glow('nkm',(1.,.12,.04),1.2,.7,edge=2.2),4);aw=tubes('aw',[bez([(0,-1.0,7.50),(0,-.62,7.52),(0,-.42,7.0),(0,-.16,5.5)],60)],[.085],glow('awm',(.35,.75,1.),.9,.55,edge=-1.2),18)
    for o in(sw,nk,aw):o.visible_shadow=False
    def fr(t):
        k=S(223.0,224.0,t);s=S(224.9,227.0,t);b=beat(t,1.7);H.mv(b0+(g*k*.17)[:,None]*V3(-.85,-.35,-.25));H.pain(t,1.,.35);put(sw,(-.40,-1.05,7.36),(0,0,0),(.42+.03*b)*k+1e-4);put(nk,tuple(lerp((-.34,-.95,7.25),(-.12,-.60,6.75),s)),(0,0,0),((.34+.03*b)*s+1e-4,(.34)*s+1e-4,(.55)*s+1e-4));setalpha(aw.data.materials[0],.55*S(225,225.8,t));pin('face',(-.52,-1.15,7.32));pin('air',(0,-.75,6.85));cam(t,'j',(-3.4,-5.6,7.9),(-2.7,-6.2,7.5),(-.05,-.75,7.6),(0,-.7,7.45))
    return fr
def k_():                                               # the infection is the cause; the treatment ends it
    J=Jaw(h=.05);P,sd=canalpts(420);B=Bugs(420,7,size=.10);sc=ball('sc',(0,0,0),1.,glow('scm',(.35,.85,1.),1.3,.0,edge=-2.6),5);sc.visible_shadow=False
    def fr(t):
        k=S(237.5,238.5,t);b=beat(t);J.set(**(dict(decay=1.,dead=1.,pus=1.,beat=b) if k<.5 else dict(**DONE,fill=1.)),ves=DV if k>=.5 else dict(k=.8,dead=1.),crown=dict() if k>=.5 else dict(decay=1.));B.set(P,1.-S(237.5,238.0,t)+1e-3,t,.05);put(sc,(0,-1.5,-3.5),(0,0,0),.1+26*k);setalpha(sc.data.materials[0],.95*math.sin(math.pi*min(max(k,0),1)));pin('inf',(float(CD(AD))+.5,-.8,AD-1.));cam(t,'k',(-5,-25,-2),(-3,-32,7),(0,0,-6.4),(0,0,-3.6))
    return fr
SH_=dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,M=M_,N=N_,O=O_,P=P_,Q=Q_,R=R_,T=T_,U=U_,V=V_,W=W_,X=X__,Y=Y_,Z=Z_,a=a_,b=b_,c=c_,d=d_,e=e_,f=f_,g=g_,h=h_,i=i_,j=j_,k=k_)
if __name__=='__main__':run(SH_,CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4,size=(1920,1080))
