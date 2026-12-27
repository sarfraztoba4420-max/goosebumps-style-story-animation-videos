"""Building site with a new slab, a worker, a walk-behind saw, and a cut-open block of the slab.
Site: 1 unit = 10 cm, slab top z=0, slab 12 cm thick, the saw cuts towards -y along x=0. Block: 1 unit = 1 cm, cut face at y=0, top z=0, bottom z=-12."""
from people import *
from props import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);ORG=(1.,.30,.02);YELW=(1.,.72,.02);HX=11.;Y0=-15.
def bx(n,x,y,z,m,b=.05,rz=0.):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,rz));return o
def concol(A,B,wet=1.):
    """fresh concrete: grey with darker damp patches and fine speckles"""
    n=fbm(A*.35+50,B*.35+50,4);q=vnoise(A*9+900,B*9+900,2);C=mix(np.broadcast_to(V3(.47,.47,.46),A.shape+(3,)),[.30,.31,.32],sm(.35,.65,n)*wet);return C*(1+.16*(q-.5))[...,None]
class Site:
    def __init__(s):
        world(top=(.10,.34,.82),low=(.62,.82,.96),k=.95,cy=.42,soft=.8);sc.cycles.transparent_max_bounces=48;light((-60,-70,95),(0,5,0),165000,16,(1.,.94,.82));light((60,-40,40),(0,5,3),26000,30,(.75,.88,1.))
        gx=np.r_[np.linspace(-HX,-.6,60),np.linspace(-.5,-.08,8),[-.055,-.045,.045,.055],np.linspace(.08,.5,8),np.linspace(.6,HX,60)];gy=np.r_[np.linspace(Y0,12,420),np.linspace(12.3,90,130)];s.A,s.B=np.meshgrid(gx,gy,indexing='ij');s.C=concol(s.A,s.B);s.H=.03*(fbm(s.A*.6+9,s.B*3+9,5)-.47);s.f=gridfaces(len(gx),len(gy));s.m=mat('slab',rough=.62,coat=.12,bump=.18,bscale=9,bdist=.02,attr=True)
        z=np.linspace(0,-1.2,24);A,B=np.meshgrid(np.linspace(-HX,HX,260),z,indexing='ij');mesh('sface',np.stack([A,0*A+Y0,B],-1).reshape(-1,3),gridfaces(260,24,True),s.m,(concol(A*2,B*6)*.9).reshape(-1,3));w=mat('form',(.78,.50,.22),.6,coat=.1,bump=.3,bscale=4,bdist=.02)
        for q in(-1,1):bx('fm%d'%q,(q*(HX+.25)-.25,q*(HX+.25)+.25),(Y0-.6,90),(-1.3,.06),w,.04)
        for i in range(9):
            for q in(-1,1):bx('pg%d%d'%(i,q),(q*(HX+.75)-.22,q*(HX+.75)+.22),(-12+i*9,-11.4+i*9),(-1.4,.5),w,.04)
        g=np.linspace(-1,1,200);gx=np.sign(g)*(np.abs(g)*30+np.abs(g)**4*700);gy=np.linspace(0,1,200)**2*900-40;A,B=np.meshgrid(gx,gy,indexing='ij');n=fbm(A*.12+99,B*.12+99,4);so=sm(24,18,np.abs(A)+4*(n-.5));C=mix(np.broadcast_to(V3(.08,.22,.04),A.shape+(3,)),[.16,.30,.06],n);C=mix(C,mix(np.broadcast_to(V3(.34,.20,.10),A.shape+(3,)),[.22,.12,.06],vnoise(A*1.4+500,B*1.4+500,3)),so);mesh('gnd',np.stack([A,B,-1.25+.55*(n-.5)*sm(HX+1.2,HX+5,np.abs(A))+.0*A],-1).reshape(-1,3),gridfaces(200,200),mat('gndm',rough=.95,attr=True),C.reshape(-1,3))
        r=np.random.default_rng(4);nb=6000;x=np.sign(r.uniform(-1,1,nb))*r.uniform(21,60,nb);y=r.uniform(-15,110,nb);h=r.uniform(.6,1.9,nb);an=r.uniform(0,TAU,nb);bl=np.array([(-.10,0,0),(.10,0,0),(.03,.12,.6),(.0,.32,1.)]);M=np.stack([np.stack([np.cos(an),-np.sin(an),0*an],1),np.stack([np.sin(an),np.cos(an),0*an],1),np.tile([0,0,1.],(nb,1))],1);Swarm('grs',nb,mat('grsm',(.13,.36,.05),.7),bl,[(0,1,2),(2,3,0)]).set(np.stack([x,y,0*x-1.2],1),np.stack([1.4+0*h,h,h],1),M)
        # houses, trees, cones
        for i,(x,c,rf) in enumerate(((-88,(.88,.80,.66),(.55,.12,.07)),(-26,(.72,.82,.86),(.16,.20,.28)),(40,(.92,.86,.76),(.50,.14,.08)),(104,(.80,.70,.58),(.18,.22,.24)))):
            bx('ho%d'%i,(x-24,x+24),(170,215),(-2,30),mat('hom%d'%i,c,.8),.3);o=extrude('ro%d'%i,[[(-28,0),(28,0),(0,20)]],52,mat('rom%d'%i,rf,.7));o.rotation_euler=(math.pi/2,0,0);o.location=(x,192,30)
            for j in(-13,13):bx('hw%d%d'%(i,j),(x+j-4,x+j+4),(169,170.2),(12,22),mat('hwin',(.10,.24,.36),.05,coat=1.),.1)
            bx('hd%d'%i,(x-3.4,x+3.4),(169,170.2),(-1,14),mat('hdo',(.40,.16,.06),.4),.1)
        n=26;P=[];R=[];tr=[]
        for i in range(8):
            x=(-120,-60,8,70,134,-150,-8,26)[i];y=r.uniform(125,155);h=r.uniform(20,30);tr.append(np.array([(x,y,-2),(x,y,h)]))
            for j in range(9):P.append((x+r.normal(0,5),y+r.normal(0,4),h+r.normal(0,5)));R.append(r.uniform(6,9))
        v,f=ico(4);v=v*(1+.35*(n3(v*2.2+3,1.,4,3)-.45))[:,None];Swarm('tre',len(P),mat('trem',(.07,.26,.05),.8),v,f).set(np.array(P),np.array(R));tubes('trk',tr,[np.full(2,1.2)]*8,mat('trkm',(.25,.13,.06),.8),8)
        for i,(x,y) in enumerate(((-14.6,-6),(14.8,3),(-15,16),(15.2,24))):
            o=lathe('cn%d'%i,[(0,5.2),(.30,5.2),(1.15,.3),(0,.3)][::-1],mat('cone',ORG,.4,coat=.3),40);o.location=(x,y,-1.1);o=lathe('cs%d'%i,[(.50,4.2),(.80,2.7),(.78,2.7),(.48,4.2)],mat('cst',(.95,.95,.92),.4),40);o.location=(x,y,-1.08);bx('cb%d'%i,(x-1.6,x+1.6),(y-1.6,y+1.6),(-1.2,-.8),mat('cone',ORG,.4,coat=.3),.1)
    def groove(s,yb=99.,line=99.,w=1.):
        """yb: the slab is cut from this y on; line: a chalk line is drawn from Y0 to this y"""
        k=(np.abs(s.A)<.05)*sm(yb-.12,yb+.12,s.B)*w;C=mix(s.C,[.05,.05,.05],k*.95);C=mix(C,[.72,.70,.66],np.exp(-(s.A/.55)**2)*sm(yb-.1,yb+.3,s.B)*(1-k)*.55*(.5+vnoise(s.A*7+90,s.B*3+90,3)));mesh('top',np.stack([s.A,s.B,s.H-.30*k],-1).reshape(-1,3),s.f,s.m,C.reshape(-1,3));return s
class Crack:
    """a jagged crack that runs over the slab; path: list of (x,y)"""
    def __init__(s,name,path,seed=0,w=.16):
        r=np.random.default_rng(seed);p=np.array(path,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s.u=np.linspace(0,1,700);q=s.u*d[-1];x=np.interp(q,d,p[:,0]);y=np.interp(q,d,p[:,1]);t=np.stack([np.gradient(x),np.gradient(y)],1);t/=np.linalg.norm(t,axis=1)[:,None];s.n=np.stack([-t[:,1],t[:,0]],1);z=(fbm(q*.45+seed*9+5,0*q+3,3,4)-.47)*2.6+(np.abs(((q*.9)%1)-.5)-.25)*.55;s.c=np.stack([x,y],1)+s.n*z[:,None];s.w=w*(.55+1.0*vnoise(q*2.5+8,0*q+seed+2,6));s.name=name;s.m=mat('crk',(.012,.012,.014),.9);s.e=mat('crke',(.70,.69,.66),.8);s.len=d[-1]
    def set(s,k,open_=1.):
        a=np.clip((k*1.04-s.u)*16,0,1)*open_;z=.035;L=s.c+s.n*(s.w*a)[:,None];R=s.c-s.n*(s.w*a)[:,None];n=len(L);f=[(i,i+1,n+i+1,n+i) for i in range(n-1)];o=mesh(s.name,np.r_[np.c_[L,np.full(n,z)],np.c_[R,np.full(n,z)]],f,s.m);L2=s.c+s.n*(s.w*a*1.9)[:,None];R2=s.c-s.n*(s.w*a*1.5)[:,None];o2=mesh(s.name+'e',np.r_[np.c_[L2,np.full(n,z-.012)],np.c_[R2,np.full(n,z-.012)]],f,s.e);show(k>.002,o,o2);return s.c[int(np.clip(k,0,1)*(len(s.c)-1))]
def hat(p,col=YELW):
    """a hard hat"""
    e=p.h.head['eye.L'];c=V3(0,e[1]+.76,e[2]+.52);a=np.linspace(0,math.pi/2,40);m=mat('hatm',col,.2,coat=.9);pr=[(1.02,-.02),(1.42,-.02),(1.45,.03),(1.40,.08),(1.12,.12)]+[(1.10*math.cos(q)**.75,.12+1.02*math.sin(q)) for q in a[:-1]]+[(0,1.14)];o=lathe('hat',pr,m,120);v=verts(o);br=sm(1.12,1.42,np.hypot(v[:,0],v[:,1]));fr=np.clip(-v[:,1]/1.4,0,1);v[:,1]-=br*fr*.22;v[:,2]+=br*fr*.10;v[:,0]*=.94;v[:,1]*=1.10;mesh('hat',v+c);t=np.linspace(.35,math.pi*.93,40);q=tubes('hatr',[np.stack([0*t,-1.18*np.cos(t),.14+1.04*np.sin(t)],1)+c],[.12*np.sin(np.linspace(.25,math.pi-.25,40))],m,16);p.wear(o);p.wear(q)
class Worker:
    def __init__(s):
        s.p=Person('wk',sex='male',shirt=ORG,pants=(.05,.10,.24),shoes=(.16,.09,.04),haircol=(.05,.025,.012),sleeve='long',eye=(.10,.05,.02),tone=(.70,.40,.26),fineeye=True);hat(s.p);s.at=V3(0,12.4,0)
    def set(s,t,at=None,rz=0.,hands=None,turn=0.,nod=0.,tilt=0.,lean=0.,gaze=(0,-1,0),jaw=0.,step=0.,**mood):
        """step: phase of walking (0 = standing)"""
        w=math.sin(step);P={'neck01':[(Z,turn*.4),(X,nod*.4)],'head':[(Z,turn*.6),(X,nod*.6),(Y,tilt)],'spine05':(X,3+lean+.7*math.sin(2.1*t)),'jaw':(X,jaw),'upperleg01.L':[(X,-15*w),(Y,3.5)],'upperleg01.R':[(X,15*w),(Y,-3.5)],'lowerleg01.L':(X,10*max(w,0)+3),'lowerleg01.R':(X,10*max(-w,0)+3)};P,e=s.p.mood(P=P,**mood);s.p.act(P,s.at if at is None else at,rz,hands or {},gaze=gaze,extra=e);return s
class Saw:
    """walk-behind saw; origin on the slab under the blade"""
    def __init__(s):
        rd=mat('sawr',(.88,.06,.02),.25,coat=.8);bk=mat('sawb',(.03,.03,.035),.45,coat=.3);st=mat('saws',(.72,.74,.78),.22,metal=.95);G=[];n=16;pts=[]
        for i in range(n):
            a0,a1=TAU*i/n,TAU*(i+.86)/n
            for a in np.linspace(a0,a1,8):pts.append((2.*math.cos(a),2.*math.sin(a)))
            for r_ in(1.72,):pts+=[(r_*math.cos(a1),r_*math.sin(a1)),(r_*math.cos(TAU*(i+1)/n),r_*math.sin(TAU*(i+1)/n))]
        s.bl=extrude('blade',[pts],.07,mat('bld',(.80,.82,.86),.16,metal=1.,bump=.1,bscale=20,bdist=.01));hb=lathe('hub',[(0,-.16),(.62,-.16),(.62,.16),(0,.16)],bk,40);nu=lathe('nut',[(0,-.26),(.22,-.26),(.22,.26),(0,.26)],st,6);dots=[ball('dt%d'%i,(1.15*math.cos(i*TAU/3),1.15*math.sin(i*TAU/3),0),(.16,.16,.05),mat('dtm',ORG,.3),2) for i in range(3)];s.b=group('bladeg',[s.bl,hb,nu]+dots)
        a=np.linspace(math.radians(8),math.radians(172),50);o=extrude('guard',[[(2.32*math.cos(q),2.32*math.sin(q)) for q in a]+[(1.05*math.cos(q),1.05*math.sin(q)) for q in a[::-1]]],.62,rd,.08);put(o,(0,0,1.7),(math.pi/2,0,math.pi/2));G.append(o)
        G+=[bx('sb1',(-1.9,1.9),(2.0,7.6),(1.1,2.3),rd,.2),bx('sb2',(-1.5,1.5),(2.7,6.6),(2.3,5.0),bk,.25),bx('sb3',(-1.2,1.2),(3.2,6.0),(5.0,5.9),rd,.3),bx('sb4',(-.35,.35),(-.2,2.4),(1.5,2.0),rd,.08)]
        for i in range(6):G.append(bx('fin%d'%i,(1.5,1.95),(3.0,5.4),(2.7+.34*i,2.86+.34*i),st,.02))
        ex=tubes('exh',[np.array([(-1.5,3.4,4.),(-2.3,3.4,4.),(-2.3,3.4,5.4)],float)],[np.full(3,.22)],st,16);G.append(ex)
        for y,r_ in((2.5,.75),(7.0,.95)):
            for q in(-1,1):o=lathe('wh%d%d'%(y*10,q),[(0,-.3),(r_*.9,-.3),(r_,-.2),(r_,.2),(r_*.9,.3),(0,.3)],bk,40);put(o,(q*2.15,y,r_),(0,math.pi/2,0));G.append(o)
        for q in(-1,1):G.append(tubes('hb%d'%q,[np.array([(q*1.5,6.6,2.2),(q*1.5,8.6,6.6),(q*1.5,10.2,9.6),(q*1.5,11.3,9.9)],float)],[np.full(4,.17)],st,16));G.append(tubes('gr%d'%q,[np.array([(q*1.5,10.5,9.7),(q*1.5,11.5,9.95)],float)],[np.full(2,.27)],bk,16))
        G.append(tubes('hx',[np.array([(-1.5,9.6,8.5),(1.5,9.6,8.5)],float)],[np.full(2,.15)],st,16));s.g=group('saw',G)
    def set(s,yb,t,z=0.,shake=1.):
        k=.03*shake;s.g.location=(k*math.sin(61*t),yb,z+k*math.sin(53*t));s.b.matrix_world=Matrix.Translation((0,yb,1.7+z))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(-19*t*shake,4,'Z');return s
def grips(yb): return {sd:dict(at=(q*1.5,yb+11.0,10.15),x=(-q*.10,-1,-.12),z=(q*.1,-.1,1),pole=(q*.8,.7,-.6),curl=(.75,.8,.85,.9),thumb=(.5,.4)) for sd,q in(('R',-1),('L',1))}
class Spray:
    """grey slurry and dust thrown up behind the blade"""
    def __init__(s,n=240,k=26):
        r=np.random.default_rng(3);s.n=n;s.p=r.uniform(0,1,n);s.v=np.stack([r.normal(0,1.5,n),r.uniform(1.5,7.,n),r.uniform(3.,10.5,n)],1);s.z=r.uniform(.03,.11,n);s.s=Swarm('slu',n,mat('slum',(.52,.52,.50),.35,coat=.4),sub=2);s.k=k;s.q=np.arange(k)/k;s.d=r.normal(0,1,(k,3));v,f=ico(4);v=v*(1+.4*(n3(v+3,2.,4)-.47))[:,None];s.f=Swarm('dst',k,smoke('dstm',(.80,.78,.74),.10,1.7,.35),v,f);s.f.o.visible_shadow=False
    def set(s,t,yb,on=1.):
        a=((t*1.5+s.p)%1.)*.62;C=V3(0,yb+.7,.1)+s.v*a[:,None]-V3(0,0,17)*(a*a)[:,None];s.s.set(C,s.z*on*(C[:,2]>.0));u=(t*.7+s.q)%1.;C=V3(0,yb+1.0,.6)+s.d*V3(1.1,.8,.4)*u[:,None]+np.stack([0*u,3.5*u,3.2*u],1);s.f.set(C,(.6+2.4*np.sqrt(u))*np.clip((1-u)*2.,0,1)*on+1e-4)
# ---------- the cut-open block (1 unit = 1 cm) ----------
BW=17.;TH=12.;BY=24.
class Slab:
    """block of the slab on gravel and soil. set(depth of the groove, crack 0..1, how far it opens, shrink)"""
    def __init__(s,seed=2):
        r=np.random.default_rng(seed);world(top=(.10,.50,.62),low=(.03,.28,.40),k=.85);light((-24,-36,30),(0,0,-6),14000,12);light((28,-30,0),(0,0,-6),6500,14,(1,.90,.80));light((4,34,24),(0,4,0),9000,12,(.8,.9,1))
        s.z=np.r_[np.linspace(0,-4.2,150),np.linspace(-4.2,-TH,170)[1:]];u=np.linspace(0,1,260)**1.35;U,ZZ=np.meshgrid(u,s.z,indexing='ij');s.U,s.ZZ=U,ZZ;s.xc=lambda z:sm(-2.6,-4.2,z)*((fbm(z*.55+20,0*z+4,3,4)-.47)*3.0+.5*(np.abs((z*.8)%1-.5)-.25));s.side=[]
        for sd in(-1,1):
            x=sd*BW*U;C,H=s.paint(x,ZZ);s.side.append((sd,C,H))
        s.m=mat('bcon',rough=.6,coat=.12,bump=.2,bscale=9,bdist=.03,attr=True);yy=np.linspace(0,1,90)**1.3*BY;s.Yt,s.Ut=np.meshgrid(yy,np.linspace(0,1,150)**1.35,indexing='ij');s.Yw,s.Zw=np.meshgrid(yy,s.z,indexing='ij')
        # gravel and soil
        n=230;g=[];gr=[]
        for i in range(4000):
            p=V3(r.uniform(-BW-1,BW+1),r.uniform(-.2,5),r.uniform(-16.6,-12.7));q=r.uniform(.55,1.15)
            if all(np.linalg.norm(p-a)>(q+b)*.86 for a,b in zip(g,gr)):g.append(p);gr.append(q)
            if len(g)>=n:break
        s.gp=np.array(g);s.gr=np.array(gr);s.gc=np.array([V3(.52,.44,.36)*r.uniform(.6,1.35)*V3(1,r.uniform(.92,1.05),r.uniform(.85,1.1)) for _ in g]);v,f=ico(3);k=len(v);s.st=Cells_('grv',len(g),s.gc,9)
        A,B=np.meshgrid(np.linspace(-BW,BW,300),np.linspace(-13.4,-24,120),indexing='ij');n_=fbm(A*.5+30,B*.5+30,4);C=mix(np.broadcast_to(V3(.30,.17,.08),A.shape+(3,)),[.16,.085,.04],n_);C=mix(C,[.46,.32,.20],sm(.70,.82,vnoise(A*1.6+60,B*1.6+60,8)));mesh('soil',np.stack([A,.35-.7*(n_-.5),B],-1).reshape(-1,3),gridfaces(300,120,True),mat('soilm',rough=.95,bump=.5,bscale=3,bdist=.1,attr=True),C.reshape(-1,3));mesh('soilb',np.array([(-BW,5.2,-12.5),(BW,5.2,-12.5),(BW,5.2,-24),(-BW,5.2,-24)]),[(0,3,2,1)],mat('sb',(.10,.055,.03),1.));bx('soilt',(-BW,BW),(5,BY),(-24,-12.6),mat('sb2',(.26,.15,.08),1.),.0)
    def paint(s,x,z):
        """cement paste with stones of many sizes"""
        C=np.broadcast_to(V3(.27,.275,.285),x.shape+(3,)).copy();C=C*(1+.22*(fbm(x*2.+70,z*2.+70,3)-.47))[...,None];H=.04*(fbm(x*3+40,z*3+40,6)-.47)
        for sc_,sd,lo in((.42,5,.36),(.95,9,.34),(2.1,14,.30)):
            f1,f2=worley(x*sc_+40,z*sc_*1.15+40,sd);id_=worley_id(x*sc_+40,z*sc_*1.15+40,sd);m=sm(lo+.03,lo-.03,f1+.08*(fbm(x*1.4+9,z*1.4+9,sd)-.47))*(id_>.34);col=mix(mix(np.broadcast_to(V3(.30,.20,.13),x.shape+(3,)),[.56,.44,.31],id_),[.13,.16,.21],(id_*7%1)>.6);C=mix(C,col*(1+.3*(fbm(x*3+5,z*3+5,2)-.47))[...,None],m);H=H+.10*m
        return C,H
    def set(s,t,d=0.,crack=0.,op=0.,shrink=0.,shear=0.,wet=0.):
        """d: depth of the groove in cm; crack: how far down it has run; op: half width of the crack; shrink: 0..1; shear: the bottom stays behind"""
        z=s.z;gw=.20*sm(-d-.06,-d+.06,z)*(d>.02);top=-d;low=lerp(top,-TH-.2,crack);cr=op*np.clip((z-low)/1.2,0,1)*sm(top+.1,top-.1,z)*(crack>0);R=gw+cr;xc=s.xc(z);W=BW*(1-.055*shrink*(1-shear*np.clip(-z/TH,0,1)))
        for sd,C,H in s.side:
            x=xc+sd*(R+(W-R-sd*xc)*s.U);e=(R>.002);C2=mix(C,[.16,.16,.16],np.exp(-((x-xc)*sd-R)/.10)*e*.5);C2=mix(C2,C2*[.55,.60,.72],np.float64(wet)*.55*sm(-TH,-1.,s.ZZ));mesh('bf%d'%sd,np.stack([x,-H,s.ZZ],-1).reshape(-1,3),gridfaces(260,len(z),sd<0),s.m,C2.reshape(-1,3))
            wv=.0*s.Yw+.35*np.sin(s.Yw*.7)*sm(-3.2,-5,s.Zw)*np.clip(s.Yw/3,0,1);q=np.broadcast_to(xc+sd*(R-.004),s.Yw.shape)+wv;mesh('bw%d'%sd,np.stack([q,s.Yw-.02,s.Zw],-1).reshape(-1,3),gridfaces(90,len(z),sd>0),mat('bwm',rough=.8,bump=.4,bscale=6,bdist=.05,attr=True),(np.broadcast_to(V3(.40,.40,.39),s.Yw.shape+(3,))*(.7+.5*fbm(s.Yw+9,s.Zw+9,7))[...,None]).reshape(-1,3))
            x=xc[0]+sd*(R[0]+(W[0]-R[0])*s.Ut);h=.10*(fbm(x*.5+50,s.Yt*.5+50,4)-.47)*np.clip(s.Yt,0,1);mesh('bt%d'%sd,np.stack([x,s.Yt,h],-1).reshape(-1,3),gridfaces(90,150,sd>0),s.m,(concol(x*.12+sd,s.Yt*.12,.6+.8*wet)*1.05).reshape(-1,3));a,b=np.meshgrid(np.linspace(0,1,40)*BY,z,indexing='ij');mesh('bs%d'%sd,np.stack([0*a+sd*W,a,b],-1).reshape(-1,3),gridfaces(40,len(z),sd<0),s.m,concol(a*.3,b*.3).reshape(-1,3))
        s.st.set(s.gp+.05*shear*np.sin(17*t+s.gp[:,:1]*3)*V3(1,0,.5),s.gr);return s
def worley_id(x,y,seed=0):
    """a random number for the nearest point that worley() measures to"""
    r=np.random.default_rng(seed).random((64,64,2));k=np.random.default_rng(seed+77).random((64,64));xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);d1=np.full(x.shape,9.);o=np.zeros(x.shape)
    for a in(-1,0,1):
        for b in(-1,0,1):
            i,j=(xi+a)%64,(yi+b)%64;p=r[i,j];d=np.hypot(xi+a+p[...,0]-x,yi+b+p[...,1]-y);o=np.where(d<d1,k[i,j],o);d1=np.minimum(d,d1)
    return o
class Cells_:
    """stones: lumpy bodies with one colour each"""
    def __init__(s,name,n,cols,seed): v,f=ico(3);r=np.random.default_rng(seed);k=len(v);s.b=np.stack([v*(1+.55*(n3(v*1.1+r.uniform(0,50,3),1.,3,2)-.45))[:,None]*r.uniform(.8,1.15,3) for _ in range(n)]);s.f=np.concatenate([f+i*k for i in range(n)]);s.C=np.repeat(cols,k,0);s.name=name;s.m=mat('stm',rough=.75,bump=.25,bscale=5,bdist=.05,attr=True)
    def set(s,P,R): mesh(s.name,(P[:,None]+s.b*np.asarray(R)[:,None,None]).reshape(-1,3),s.f,s.m,s.C)
