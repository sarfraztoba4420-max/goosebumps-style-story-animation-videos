"""Airport at dusk: runway edge with lights, an airliner, wheels, a wing that opens. 1 unit = 10 cm; the runway runs along y, its edge is x=0, grass is at x>8, the plane rolls towards -y."""
from kit import *
from props import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);LX=13.
def bx(n,x,y,z,m,b=.05,rz=0.):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,rz));return o
def field(near=(0,0),grass=True,k=1.):
    """ground, markings, sky. near: where the camera looks closely"""
    world(top=(.30,.34,.62),low=(.95,.55,.34),k=.85*k,cy=.40,soft=.9);CAM.data.clip_end=9000
    az=np.linspace(0,TAU,60,endpoint=False);el=np.linspace(-.05,math.pi/2,60);A,B=np.meshgrid(el,az,indexing='ij');q=np.degrees(A);c=mix(np.broadcast_to(V3(1.,.40,.10),A.shape+(3,)),[.95,.30,.24],sm(1,9,q));c=mix(c,[.42,.20,.42],sm(7,20,q));c=mix(c,[.07,.12,.40],sm(17,42,q));c=mix(c,[1.,.70,.30],np.exp(-((B-1.46+0*A)/.5)**2-(q/9)**2)*.8);dm=mesh('dome',(np.stack([np.cos(A)*np.cos(B),np.cos(A)*np.sin(B),np.sin(A)],-1)*4200).reshape(-1,3),woodfaces(60,60),glow('domem',(1,1,1),1.,1.,attr=True),c.reshape(-1,3));dm.visible_shadow=False;dm.visible_diffuse=False;dm.visible_glossy=False;sc.cycles.transparent_max_bounces=48
    light((-120,-150,150),(0,0,0),330000*k,60,(.80,.86,1.));light((160,260,70),(0,0,6),620000*k,70,(1.,.52,.24));cx,cy=near
    g=np.linspace(-1,1,260);gx=np.sign(g)*(np.abs(g)*18+np.abs(g)**5*900)+cx;gy=np.sign(g)*(np.abs(g)*18+np.abs(g)**5*2600)+cy;A,B=np.meshgrid(gx,gy,indexing='ij');n=fbm(A*.05+99,B*.05+99,4);n2=vnoise(A*2.2+900,B*2.2+900,8);n3_=vnoise(A*6+900,B*6+900,2);edge=sm(7.,8.6,A+1.2*(vnoise(B*.9+50,0*A+3,3)-.5))
    asp=mix(np.broadcast_to(V3(.050,.052,.060),A.shape+(3,)),[.10,.10,.11],n3_*.8);asp=mix(asp,[.022,.022,.026],sm(.5,.75,fbm(A*.02+40,B*.004+40,7))*.7);ln=sm(-7.,-6.6,A)*sm(-3.,-3.4,A);cl=sm(-229,-228,A)*sm(-219,-220,A)*(((B/300)%1)<.6);asp=mix(asp,[.72,.72,.70],np.maximum(ln,cl)*(.75+.25*n2))
    gr=mix(np.broadcast_to(V3(.045,.10,.022),A.shape+(3,)),[.11,.17,.04],n);gr=mix(gr,[.10,.07,.035],sm(.6,.8,n2)*.6);C=mix(asp,gr,edge);dl=np.hypot(A-LX,(B+75)%150-75);H=(.35*(n2-.5)+.25)*edge*sm(2.8,5.,dl)-.04*n3_*(1-edge);mesh('gnd',np.stack([A,B,H],-1).reshape(-1,3),gridfaces(260,260),mat('gndm',rough=.88,attr=True),C.reshape(-1,3))
    r=np.random.default_rng(3)
    if grass:
        nb=7000;x=9.5+r.uniform(0,1,nb)**1.3*70+max(cx-30,0);y=cy+r.normal(0,1,nb)*46;h=r.uniform(.7,2.3,nb);bl=np.array([(-.09,0,0),(.09,0,0),(.03,.12,.6),(.0,.34,1.)]);an=r.uniform(0,TAU,nb);dd=np.hypot(x-LX,(y+75)%150-75);h=h*np.clip((dd-3.6)/5.,.0,1)+1e-3;s=Swarm('grs',nb,mat('grsm',(.10,.24,.045),.7,coat=.2),bl,[(0,1,2),(2,3,0)]);M=np.stack([np.stack([np.cos(an),-np.sin(an),0*an],1),np.stack([np.sin(an),np.cos(an),0*an],1),np.tile([0,0,1.],(nb,1))],1);s.set(np.stack([x,y,0*x+.1],1),np.stack([1.2+0*h,h,h],1),M)
    # far away: a tower, buildings with lit windows, runway lights that run to the horizon
    dk=mat('dk',(.035,.045,.09),.8);wi=glow('dkw',(1.,.74,.36),2.2);q=[]
    for i in range(9):x=230+i*150+r.uniform(-30,30);h=r.uniform(50,95);bx('bd%d'%i,(x,x+r.uniform(80,130)),(2200,2300),(0,h),dk,2);[q.append((x+8+j*14,2196,14+k_*18)) for j in range(6) for k_ in range(int(h/22)) if r.random()<.7]
    bx('tw0',(520,556),(1700,1740),(0,240),dk,3);o=lathe('tw1',[(0,240),(34,240),(46,270),(40,292),(0,300)],dk,30);o.location=(538,1720,0);o=lathe('tw2',[(42,256),(47,268)],wi,30);o.location=(538,1720,0);v,f=ico(1);W=Swarm('bw',len(q),wi,V3(1,.3,1.3)*v,f);W.set(np.array(q),4.);ball('sun',(330,2900,60),120,glow('sunm',(1.,.62,.22),3.2),4)
    k_=np.array([j for j in range(-4,19) if j not in(-1,0,1,2)]);P=np.array([(LX,150*j,3.4) for j in k_]+[(-463,150*j,3.4) for j in range(2,19)]);S_=Swarm('lt',len(P),glow('ltm',(1.,.78,.38),5.),sub=2);S_.set(P,.8+.0011*np.abs(P[:,1]));T=Swarm('ltp',len(P),mat('yel',(.95,.52,.02),.3,coat=.5),*[q_ for q_ in ico(2)]);T.set(P-V3(0,0,1.9),np.stack([0*P[:,0]+.45,0*P[:,0]+.45,0*P[:,0]+1.7],1))
def tufts(name,cx,cy,sx,sy,n=2600,h0=1.6,h1=5.,seed=9):
    r=np.random.default_rng(seed);x=np.maximum(cx+r.normal(0,1,n)*sx,9.5);y=cy+r.normal(0,1,n)*sy;h=r.uniform(h0,h1,n);bl=np.array([(-.09,0,0),(.09,0,0),(.03,.12,.6),(.0,.34,1.)]);an=r.uniform(0,TAU,n);s=Swarm(name,n,mat('grsm',(.10,.24,.045),.7,coat=.2),bl,[(0,1,2),(2,3,0)]);M=np.stack([np.stack([np.cos(an),-np.sin(an),0*an],1),np.stack([np.sin(an),np.cos(an),0*an],1),np.tile([0,0,1.],(n,1))],1);s.set(np.stack([x,y,0*x+.1],1),np.stack([2.2+0*h,h,h],1),M);return s
GR=.62
class Lamp:
    """edge light on a breakable neck: base plate, coupling with a thin groove at height GR, tube, yellow head, glass. solid=True: a thick steel post under the same head"""
    def __init__(s,n='la',at=(LX,0),solid=False):
        s.n=n;s.at=V3(at[0],at[1],0);y=mat('yel',(.95,.52,.02),.3,coat=.5);st=mat('stl',(.50,.52,.56),.24,metal=.95,bump=.12,bscale=16,bdist=.01);al=mat('alu',(.80,.81,.84),.22,metal=.9);s.solid=solid;c=mat('conc',(.36,.35,.33),.9,bump=.6,bscale=8,bdist=.03);B=[lathe(n+'pad',[(0,.0),(2.7,.0),(2.7,.20),(2.5,.28),(0,.28)],c,60)]
        if solid:
            B+=[lathe(n+'post',[(0,.2),(1.02,.2),(1.02,3.3),(.95,3.4),(0,3.4)],st,60),lathe(n+'fl',[(1.0,.28),(1.7,.28),(1.7,.55),(1.0,.55)],st,60)];z=3.4
        else:
            B+=[lathe(n+'pl',[(0,.28),(1.35,.28),(1.35,.42),(.62,.44),(.60,GR-.09),(.30,GR-.015),(0,GR-.015)],al,70)];z=2.4
            for i in range(4):a=TAU*i/4+.4;o=lathe(n+'bo%d'%i,[(0,.40),(.17,.40),(.17,.55),(0,.56)],st,6);o.location=(1.0*math.cos(a),1.0*math.sin(a),0);B.append(o)
        U=[]
        if not solid:U+=[lathe(n+'nk',[(0,GR+.015),(.30,GR+.015),(.60,GR+.09),(.60,1.02),(.46,1.10),(0,1.10)],al,70),lathe(n+'tu',[(0,1.),(.40,1.),(.40,2.4),(0,2.4)],y,60)]
        s.gm=glow(n+'gl',(1.,.70,.26),6.5,1.);U+=[lathe(n+'hd',[(0,z),(.55,z),(.95,z+.25),(1.0,z+.62),(.86,z+.72),(0,z+.72)],y,70),lathe(n+'dm',[(.80,z+.70),(.82,z+1.0),(.70,z+1.45),(.42,z+1.72),(0,z+1.8)],s.gm,60),lathe(n+'dg',[(.80,z+.70),(.82,z+1.0),(.70,z+1.45),(.42,z+1.72),(0,z+1.8)],mat('dgl',(.62,.34,.10),.08,coat=1.),60)]
        s.core=lathe(n+'cr',[(0,GR-.03),(.292,GR-.03),(.27,GR),(.292,GR+.03),(0,GR+.03)],al,60);B.append(s.core);s.B=group(n+'B',B);s.U=group(n+'U',U);s.B.location=tuple(s.at);s.U.location=tuple(s.at);s.zl=z+1.2;s.L=light(tuple(s.at+V3(0,0,z+1.3)),tuple(s.at),420,1.2,(1.,.66,.28),'POINT')
    def set(s,p=(0,0,0),R=None,on=1.):
        """upper half: moved by p and turned by the matrix R about the groove"""
        c=V3(0,0,GR);M=Matrix.Translation(tuple(s.at+c+np.asarray(p,float)))@(R or Matrix.Identity(4))@Matrix.Translation(tuple(-c));s.U.matrix_world=M;s.L.location=M@Vector((0,0,s.zl));s.L.data.energy=420*on+.01;n=[q for q in s.gm.node_tree.nodes if q.type=='EMISSION'][0];n.inputs[1].default_value=float(.35+6.2*on);show(on>.4,bpy.data.objects[s.n+'dm']);show(on<=.4,bpy.data.objects[s.n+'dg']);return s
def loft(name,rings,m,close=True):
    """skin through rings of the same number of points"""
    R=np.array(rings);n,k=R.shape[:2];return mesh(name,R.reshape(-1,3),gridfaces(n,k,wrap=False) if False else woodfaces(n,k),m)
def foil(c,x,y0,z,th,n=60):
    """airfoil ring at span position x: leading edge at y0, chord c"""
    a=np.linspace(0,TAU,n,endpoint=False);u=(1-np.cos(a))/2;h=th*c*(1.45*np.sqrt(u)-.63*u-1.76*u**2+1.42*u**3-.50*u**4)*np.sign(np.sin(a))*np.where(np.sin(a)>0,1.1,.7);return np.stack([0*a+x,y0+c*u,z+h],1)
class Wheels:
    """main landing gear: leg, two wheels, brakes. origin: where the leg meets the wing (0,0,0), wheels touch the ground 25 lower"""
    def __init__(s,n='ge',r=6.,H=25.,gap=4.6,w=3.6):
        ru=mat('rub',(.018,.018,.020),.55,coat=.2,bump=.3,bscale=3,bdist=.03);al=mat('hub',(.72,.74,.78),.25,metal=.85);ch=mat('chr',(.85,.86,.90),.08,metal=1.);wh=mat('legm',(.82,.83,.86),.3,coat=.4);s.H=H;s.r=r;L=[]
        s.W=[]
        for i in(-1,1):
            P=[lathe(n+'ty%d'%i,[(r*.52,-w/2+.2),(r*.78,-w/2),(r*.95,-w/2+.35),(r-.10,-w/2+.9)]+[(r-(.16 if j%2 else 0.),-w/2+.95+j*(w-1.9)/9) for j in range(10)]+[(r-.10,w/2-.9),(r*.95,w/2-.35),(r*.78,w/2),(r*.52,w/2-.2)],ru,90),lathe(n+'hb%d'%i,[(0,-w/2+.55),(r*.2,-w/2+.4),(r*.24,-w/2+.9),(r*.46,-w/2+.75),(r*.54,-w/2+.3),(r*.54,w/2-.3),(r*.46,w/2-.75),(r*.24,w/2-.9),(r*.2,w/2-.4),(0,w/2-.55)],al,60)]
            for j in range(8):
                for q in(-1,1):o=ball(n+'nt%d%d%d'%(i,j,q),(r*.35*math.cos(j*TAU/8),r*.35*math.sin(j*TAU/8),q*(w/2-.72)),.24,mat('dkm',(.05,.05,.06),.4,metal=.6),2);P.append(o)
            g=group(n+'w%d'%i,P);g.rotation_mode='XYZ';s.W.append((g,i*gap))
        z=-H+r;u=np.linspace(0,1,2);T=lambda nm,a,b,rr,m:L.append(tubes(n+nm,[np.array([a,b],float)],[np.full(2,rr)],m,24))
        T('ax',(-gap-1,0,z),(gap+1,0,z),.75,ch);T('lo',(0,0,z),(0,0,-H*.42),1.05,ch);T('up',(0,0,-H*.46),(0,0,3),1.75,wh);T('br',(0,0,-H*.45),(0,11,2),.7,wh);T('sb',(0,0,-H*.45),(-10,0,2),.6,wh);T('l1',(0,1.6,-H*.46),(0,4.6,-H*.60),.42,wh);T('l2',(0,4.6,-H*.60),(0,.8,z+.6),.42,wh);T('ho',(1.2,-1.1,-H*.3),(1.3,-1.,z+1),.18,ru);ob=rbox(n+'dr',(.4,9,13),.15,mat('plw',(.86,.87,.90),.2,coat=.8));ob.location=(3.4,1,-4);L.append(ob);s.leg=group(n+'leg',L)
    def set(s,p,spin=0.,R=None,wheel=None):
        """p: top of the leg; spin in radians; wheel: {index: (place, matrix)} for wheels that came off"""
        M=Matrix.Translation(tuple(map(float,p)))@(R or Matrix.Identity(4));s.leg.matrix_world=M
        for i,(g,x) in enumerate(s.W):
            if wheel and i in wheel:g.matrix_world=Matrix.Translation(tuple(wheel[i][0]))@wheel[i][1]@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(spin,4,'Z')
            else:g.matrix_world=M@Matrix.Translation((x,0,-s.H+s.r))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(spin,4,'Z')
        return s
class Plane:
    """twin-engine airliner without any brand; origin on the ground under the middle, nose towards -y"""
    def __init__(s,gear=True):
        w=mat('plw',(.86,.87,.90),.2,coat=.8);bl=mat('plb',(.03,.16,.52),.2,coat=.9);gy=mat('plg',(.52,.55,.60),.28,coat=.5);dk=mat('dkm',(.05,.05,.06),.4,metal=.6);P=[];a=np.linspace(0,TAU,72,endpoint=False);u=np.linspace(0,1,90);Rg=[]
        for q in u:
            y=-190+380*q;r=20*min(1,math.sqrt(max(1-((max(-150-y,0))/40)**2.,0))+1e-3);t=max((y-70)/120,0);r=r*(1-.88*t**1.6);z=43+17*t**1.6*.9-3.*max((-150-y)/40,0)**2;Rg.append(np.stack([r*np.cos(a),0*a+y,z+r*np.sin(a)],1))
        P.append(loft('pfu',Rg,w));Rg=np.array(Rg);i0=(a>TAU*.47)&(a<TAU*.53);wn=glow('pwn',(1.,.84,.55),2.4);v,f=ico(2);n=46;ys=np.linspace(-128,96,n);W=Swarm('pwi',2*n,wn,v*V3(.25,1.05,1.5),f);W.set(np.concatenate([np.stack([q*(np.sqrt(20**2-4.5**2)+.0+0*ys),ys,0*ys+47.5],1) for q in(-1,1)]),1.);P.append(W.o)
        for q in(-1,1):
            b=np.linspace(-150,95,60);zz=np.linspace(39.5,41.5,4);mesh('pst%d'%q,np.stack([np.stack([q*(np.sqrt(400-(zz-43)**2)+.12),0*zz+y,zz],1) for y in b]).reshape(-1,3),gridfaces(60,4,q>0),bl);P.append(bpy.data.objects['pst%d'%q])
        for q in(-1,1):o=mesh('pcw%d'%q,np.array([[(q*x,-190+40*(1-math.sqrt(max(1-((math.hypot(x,z))/20.4)**2,0)))-.5,43-1.2+z) for x in np.linspace(1.,11.,10)] for z in np.linspace(5.6,11.5,8)]).reshape(-1,3),gridfaces(8,10,q>0),mat('cwin',(.02,.03,.05),.05,coat=1.));P.append(o)
        for q in(-1,1):
            P.append(loft('pwg%d'%q,[foil(lerp(78,20,k**.85),q*lerp(10,172,k),lerp(-38,72,k),lerp(29,43,k),lerp(.13,.10,k)) for k in np.linspace(0,1,24)],gy));P.append(loft('pwl%d'%q,[foil(lerp(20,9,k),q*(172+5*k**2),lerp(72,86,k),43+16*k,.10) for k in np.linspace(0,1,12)],bl));P.append(loft('pht%d'%q,[foil(lerp(34,14,k),q*lerp(4,62,k),lerp(140,170,k),lerp(56,60,k),.10) for k in np.linspace(0,1,12)],w))
            e=lathe('pen%d'%q,[(9.6,-22),(11.,-20),(11.8,-8),(11.,8),(8.,20),(7.7,20),(7.5,11),(0,10.5)],w,64);put(e,(q*56,-34,19.5),(-math.pi/2,0,0));P.append(e);e=lathe('pex%d'%q,[(7.62,19.6),(7.42,11.4),(4.6,11.),(4.7,21.5),(4.3,22.),(4.1,14),(0,13.8)],mat('exh',(.05,.05,.06),.5,metal=.7),64);put(e,(q*56,-34,19.5),(-math.pi/2,0,0));P.append(e);e=lathe('pec%d'%q,[(2.7,13.),(2.6,20),(1.4,26),(0,28)],mat('hub',(.72,.74,.78),.25,metal=.85),48);put(e,(q*56,-34,19.5),(-math.pi/2,0,0));P.append(e);e=lathe('peh%d'%q,[(2.8,15.),(4.05,15.)],glow('hot',(1.,.38,.08),3.5),48);put(e,(q*56,-34,19.5),(-math.pi/2,0,0));P.append(e);e=lathe('pel%d'%q,[(9.7,-21.8),(10.4,-22.9),(11.2,-21),(11.3,-18)],mat('hub',(.72,.74,.78),.25,metal=.85),64);put(e,(q*56,-34,19.5),(-math.pi/2,0,0));P.append(e)
            F=[ball('pfc%d'%q,(0,0,0),2.6,dk,3)]+[rbox('pfb%d%d'%(q,j),(1.5,.3,8.6),.1,dk) for j in range(18)]
            for j,o in enumerate(F[1:]):an=TAU*j/18;o.location=(5.4*math.sin(an),0,5.4*math.cos(an));o.rotation_euler=(0,an,.6)
            g=group('pfan%d'%q,F);g.location=(q*56,-48,19.5);P.append(g);s.__dict__['fan%d'%q]=g;P.append(loft('ppy%d'%q,[np.stack([q*56+1.4*np.cos(a),-36+22*np.sin(a)+6*k,28+6*k+0*a],1) for k in(0,1)],w))
            P.append(ball('pll%d'%q,(q*21,-34,30),1.7,glow('plm',(1.,.95,.85),9.),3))
        P.append(loft('pfn',[np.stack([(foil(lerp(56,24,k),0,lerp(118,164,k),0,.085)[:,2]),foil(lerp(56,24,k),0,lerp(118,164,k),0,.085)[:,1],0*np.arange(60)+lerp(60,128,k)],1) for k in np.linspace(0,1,14)],bl));s.G=[]
        s.g=group('plane',P);s.gear=gear
        if gear:
            s.G=[Wheels('gl'),Wheels('gr')];s.N=Wheels('gn',4.,22.,2.4,2.2)
    def set(s,p,rz=0.,roll=0.,pitch=0.,spin=0.,fan=0.,skip=()):
        M=Matrix.Translation(tuple(map(float,p)))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y');s.g.matrix_world=M;s.M=M
        for q in(-1,1):s.__dict__['fan%d'%q].rotation_euler=(0,fan,0)
        if s.gear:
            for i,(g,q) in enumerate(zip(s.G,(-1,1))):
                if i not in skip:g.set(M@Vector((q*29,18,25)),spin,M.to_3x3().to_4x4())
            s.N.set(M@Vector((0,-128,22)),spin*1.5,M.to_3x3().to_4x4())
        return s
class Smoke:
    """tyre smoke or dust that is left behind a moving point"""
    def __init__(s,name,n,col=(.80,.78,.78),a=.16,seed=1,size=6.,life=1.3,lit=.35):
        r=np.random.default_rng(seed);s.n=n;s.life=life;s.p=np.arange(n)/n;s.d=r.normal(0,1,(n,3));s.z=size*r.uniform(.6,1.2,n);v,f=ico(4);v=v*(1+.4*(n3(v+3,2.,4)-.47))[:,None];s.s=Swarm(name,n,smoke(name+'m',col,a,1.7,lit),v,f);s.s.o.visible_shadow=False
    def set(s,t,src,on=lambda q:1.,drift=(0,0,0)):
        """src(time) -> place where the puff was born"""
        a=((t/s.life+s.p)%1.)*s.life;b=t-a;C=np.array([src(q) for q in b]);k=np.array([on(q) for q in b]);u=a/s.life;s.s.set(C+s.d*(s.z*.35*u)[:,None]+np.asarray(drift)*a[:,None]+V3(0,0,1)*(s.z*(.35+1.1*u))[:,None],s.z*(.25+1.25*np.sqrt(u))*np.clip((1-u)*2.5,0,1)*k+1e-4)
def tumble(t,w,ax): return Matrix.Rotation(w*t,4,Vector(ax).normalized())
