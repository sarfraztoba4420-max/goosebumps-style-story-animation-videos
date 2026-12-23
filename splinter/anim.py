"""Reel: what happens if you leave a splinter in. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from props import *
CUT=[0,3.0,5.52,7.36,9.88,13.34,16.12,20.3,22.5,24.8]
WBC=dict(body=(.77,.81,.92),nuc=(.34,.10,.55));PUS=(.94,.76,.33)
def finger_scene():
    world();light((-28,-46,30),(0,0,-10),52000,24);light((34,-34,-6),(0,0,-10),17000,26,(1,.92,.84));light((10,40,26),(0,0,-6),16000,24,(.8,.9,1))
    F=Finger(zlo=-46.);E=F.at(2.1,-11.6);d=V3(-.47,.30,.83);d/=np.linalg.norm(d);sp=splinter('sp',12.5,.62,3);return F,E,d,sp
def paint(F,E,d,dep,red,swell,streak=.6,hole=1.,t=0.):
    P,C=F.P,F.C;fr=sm(.0,.3,-F.N[:,1]);b=np.array([E[0]+d[0]*dep,E[2]+d[2]*dep]);a=np.array([E[0],E[2]]);ab=b-a;L2=max(ab@ab,1e-6);q=np.clip(((P[:,0]-a[0])*ab[0]+(P[:,2]-a[1])*ab[1])/L2,0,1);ds=np.hypot(P[:,0]-a[0]-ab[0]*q,P[:,2]-a[1]-ab[1]*q);m=np.exp(-(ds/.55)**2)*fr*min(1,dep/1.5);r=np.hypot(P[:,0]-a[0]-ab[0]*.35,P[:,2]-a[1]-ab[1]*.35);rh=np.hypot(P[:,0]-a[0],P[:,2]-a[1])
    C=mix(C,[.80,.085,.06],np.clip(np.exp(-(r/(2.2+4.6*red))**2)*red*fr*1.35,0,.92));C=mix(C,[.36,.13,.06],m*streak*(1-.45*q));C=mix(C,[.22,.012,.012],np.exp(-(rh/.62)**4)*fr*hole)
    return P+F.N*(.34*m*(streak>0)+1.5*swell*np.exp(-(r/3.4)**2)*fr+.20*hole*np.exp(-((rh-.95)/.35)**2)*fr-.45*hole*np.exp(-(rh/.5)**2)*fr)[:,None],C
def A_():                                               # hook: a splinter slides under the skin of a fingertip
    F,E,d,sp=finger_scene()
    def fr(t):
        dep=2.2+4.9*S(.12,.85,t)+.10*math.sin(17*t)*S(1.5,2,t);red=S(.45,2.3,t)*(.88+.12*math.sin(11*t));F.set(*paint(F,E,d,dep,red,.55*S(1.3,2.9,t)*(.93+.07*math.sin(11*t)),.62));place(sp,E+d*dep+V3(0,-.1,0),d,.5)
        q=S(-.5,3.1,t);look(lerp((6.5,-47,-17),(1.2,-25.5,-13.2),q)+V3(.10,0,.08)*math.sin(47*t)*S(1.85,1.95,t)*(1-S(2.1,2.5,t)),lerp((1.0,-4,-11.6),(1.5,-6,-10.8),q),50,t,.004,roll=lerp(-.10,.05,q))
    return fr
def I_():                                               # years later: the finger looks healed, the splinter is still inside
    F,E,d,sp=finger_scene();show(False,sp)
    def fr(t):
        k=S(22.4,24.2,t);F.set(*paint(F,E,d,7.1,.30*(1-k)+.04,.20-.08*k,.60,.0));q=S(22.2,24.9,t);look(lerp((1.2,-26,-13.2),(6.4,-46.5,-17),q),lerp((1.4,-6,-10.6),(1.0,-4,-11.6),q),50,t,.004,roll=lerp(.06,-.09,q))
    return fr
def tissue():
    world(top=(.36,.07,.07),low=(.12,.015,.02),k=.95);light((-5,-9,8),(0,0,0),760,4);light((7,-6,-1),(0,0,0),360,4,(1,.88,.78));light((0,3.4,9),(0,1,0),300,4,(.8,.9,1));light((-3,-5,-8),(0,0,0),170,4);wallback();strands('str',26,4)
AX=V3(-.42,0,.907)                                      # direction of the wood in the close-ups
def frame_(a): e1=V3(a[2],0,-a[0]);return e1,V3(0,-1,0)
def B_():                                               # white blood cells rush in and bite
    tissue();sp=splinter('log',16,1.12,5,tipl=4.2);tip=V3(-1.5,.3,4.1);place(sp,tip,AX,.4);r=np.random.default_rng(3);n=54;e1,e2=frame_(AX)
    a=np.r_[r.uniform(.8,9.8,n)];th=r.uniform(-1.5,1.5,n)+np.where(r.random(n)<.5,0,math.pi);rad=1.12*np.clip(a/4.2,0,1)**.8+.12;N=e1*np.cos(th)[:,None]+e2*np.sin(np.abs(th)*.55)[:,None]*np.where(r.random(n)<.72,1,-.7)[:,None];N/=np.linalg.norm(N,axis=1)[:,None]
    T=tip-AX*a[:,None]+N*(rad+.30)[:,None];D0=N+AX*r.normal(0,.55,n)[:,None]+V3(0,-.12,0);D0/=np.linalg.norm(D0,axis=1)[:,None];C0=T+D0*r.uniform(4.2,8.5,n)[:,None];t0=r.uniform(2.75,3.75,n);du=r.uniform(.75,1.15,n);R=r.uniform(.50,.70,n);ph=r.uniform(0,6.3,n);ce=Cells('wbc',n,CELLM(),4,2,nr=.85,lobes=3,**WBC)
    def fr(t):
        q=np.array([S(x,x+y,t) for x,y in zip(t0,du)]);b=np.array([spring(x+y*.86,t,.45,15) for x,y in zip(t0,du)]);ch=np.sin(TAU*2.6*t+ph)*S(4.5,4.9,t)*b;w=(1-q)[:,None]*.35*np.stack([np.sin(3*t+ph),np.cos(2.2*t+ph)*.5,np.cos(3.3*t+ph*2)],1);C=C0+(T-C0)*q[:,None]+w-D0*(.10*ch)[:,None]
        st=np.sin(np.pi*q)*.42;sx=(1+st)*(1-.34*b)*(1-.12*ch);sy=(1-.4*st)*(1+.20*b)*(1+.08*ch);ce.set(C,R[:,None]*np.stack([sx,sy,sy],1),rotto(-D0),t,.40,1.8,.8)
        u=S(2.9,5.7,t);jx=.05*math.sin(23*t)*S(4.5,5,t);place(sp,tip+V3(jx,0,0),AX,.4);look(lerp((3.4,-15.5,-1.0),(-1.4,-11.6,2.2),u),lerp((.6,0,-.6),(-.1,0,.5),u),47,t,.005,roll=lerp(.12,-.08,u))
    return fr
def lobecol(v,c,body=WBC['body'],nuc=WBC['nuc'],ls=(),r=.5):
    q=np.zeros(len(v))
    for l in ls:q=np.maximum(q,sm(r+.05,r-.03,np.hypot(v[:,0]-c[0]-l[0],v[:,2]-c[2]-l[1]))*(v[:,1]<c[1]))
    return mix(np.broadcast_to(np.asarray(body),(len(v),3)),nuc,q)
def C_():                                               # one cell tries to swallow the wood and fails
    tissue();sp=splinter('spike',12,.98,8,tipl=3.0);tip=V3(0,.0,1.55);r=np.random.default_rng(6);m=CELLM('cellb');n=20;a=r.uniform(3.1,8,n);th=r.uniform(-1.2,1.2,n)+np.where(r.random(n)<.5,0,math.pi);N=np.stack([np.cos(th),-np.abs(np.sin(th))*.8,0*th],1);N/=np.linalg.norm(N,axis=1)[:,None];T=tip-V3(0,0,1)*a[:,None]+N*1.24;R=r.uniform(.46,.62,n);ph=r.uniform(0,6,n);ce=Cells('w2',n,CELLM(),4,8,nr=.85,lobes=3,**WBC)
    nd=60;en=Swarm('enz',nd,mat('enz',(.80,.92,.10),.12,coat=1,emit=(.55,.75,.02),es=.35),sub=2);et=r.uniform(5.7,7.0,nd);ea=r.uniform(-1.35,1.35,nd)-math.pi/2;er=r.uniform(.045,.11,nd)
    def fr(t):
        g=S(5.35,6.05,t)*(1-S(6.42,6.68,t));up=spring(6.44,t,.55,11);sq=.10*math.sin(TAU*3.3*t)*g;zb=2.35-.70*g+1.05*up;zl=1.25-2.05*g+.10*math.sin(9*t)*g+.9*up;sx=.10*math.sin(31*t)*S(6.44,6.5,t)*(1-S(6.8,7.3,t));c=V3(sx,-.05,zb);sag=S(6.8,7.4,t)
        def f(P):
            x,y,z=P;k=.09*np.sin(2.2*x+1.7*t)*np.sin(2.0*z+t)+.06*np.sin(3.1*y+2*x+2.1*t);d=ell(P,c,(1.62*(1+sq*.6)+.16*sag,1.42*(1+sq*.6),1.50*(1-sq)-.26*sag));L=1.02+.16*math.sin(8*t)*g;d=smin(d,seg(P,c,(sx*.5,-.02,min(zl,zb-.2)),1.35,L,1.),.7)
            for j in range(6): an=j*TAU/6+.3+.25*math.sin(3*t+j);l=(.75+.35*math.sin(5*t+j*2))*g+.12;d=smin(d,seg(P,(.88*math.cos(an),.88*math.sin(an),zl),(1.03*math.cos(an),1.03*math.sin(an),zl-l),.40,.24),.35)
            return d+k*.8
        v,fc=iso(f,(-2.7,-2.5,-2.6),(2.7,2.4,5.2),.062);ls=((-.52,.38),(.12,.62),(.56,.12));body=lerp(WBC['body'],(.84,.80,.66),S(6.7,7.4,t));blob('eater',v,fc,m,lobecol(v,c+V3(0,.5,0),body,ls=ls,r=.44));place(sp,tip+V3(sx*.4,0,0),(0,0,1),.8)
        ch=np.sin(TAU*3*t+ph);D=-N;ce.set(T+N*(.06*ch)[:,None],R[:,None]*np.stack([.72-.09*ch,1.12+.06*ch,1.12+.06*ch],1),rotto(D),t,.4,1.8,.8)
        ag=np.clip(t-et,0,None);en.set(np.stack([(1.10+.55*ag**.5)*np.cos(ea),(1.10+.55*ag**.5)*np.sin(ea),zl-.45-1.1*ag-2.2*ag*ag],1),er*np.clip(ag*12,0,1)*np.clip((.95-ag)*5,0,1))
        u=S(5.3,7.6,t);look(lerp((-3.2,-12.6,2.4),(1.8,-10.8,1.4),u),lerp((0,0,.7),(0,0,1.2),u),50,t,.005,roll=lerp(-.07,.07,u))
    return fr
def D_():                                               # the cells die, drop and turn into pus
    tissue();sp=splinter('spike',13,1.0,8,tipl=3.2);place(sp,(0,.2,4.6),(0,0,1),.8);r=np.random.default_rng(12);n=74;th=r.uniform(-1.4,1.4,n)+np.where(r.random(n)<.5,0,math.pi);N=np.stack([np.cos(th),-np.abs(np.sin(th))*.85+.1,0*th],1);N/=np.linalg.norm(N,axis=1)[:,None]
    z0=np.linspace(-4.2,5.2,n)+r.normal(0,.3,n);C0=np.stack([0*z0,0*z0+.2,z0],1)+N*r.uniform(1.15,2.5,n)[:,None];o=np.argsort(z0);rk=np.empty(n);rk[o]=np.arange(n)/n;px=r.uniform(-3.0,3.0,n);py=r.uniform(-2.1,.8,n);far=np.hypot(px,py-.2);px=np.where(far<1.4,px/np.maximum(far,.1)*1.5,px);pz=-4.9+rk*3.3+.2*r.normal(0,1,n);R=r.uniform(.50,.70,n);ph=r.uniform(0,6,n);t0=7.55+rk*.75+r.uniform(0,.18,n);ce=Cells('dead',n,CELLM(),4,8,nr=.85,lobes=3,**WBC);k=len(ce.v)
    X,Y=np.meshgrid(np.linspace(-6,6,220),np.linspace(-9.5,4,260),indexing='ij');gm=mat('pus',rough=.16,coat=1.,attr=True)
    def fr(t):
        a=np.clip(t-t0,0,None);z=np.maximum(z0-6.*a*a,pz);land=np.sqrt(np.maximum(z0-pz,.05)/6.);b=a-land;q=np.clip(a/land,0,1);x=C0[:,0]+(px-C0[:,0])*q;y=C0[:,1]+(py-C0[:,1])*q;sq=np.where(b>0,.30*np.exp(-b*7)*np.cos(b*22),0.);die=np.array([S(q_,q_+.55,t) for q_ in 7.40+rk*.5]);lv=-6.4+4.6*S(8.45,9.75,t);z=z+np.maximum(lv-.25-z,0)*S(8.6,9.4,t)*.8
        col=mix(ce.C,np.asarray(PUS)*.95,np.repeat(die*.80,k));w=np.sin(5*t+ph)*.06*(1-die);sh=1-.20*die;ce.set(np.stack([x+w,y,z],1),(R*sh)[:,None]*np.stack([1+sq*.5,1+sq*.5,1-sq],1),None,t,.40+.30*die[0]*0+.25*S(7.5,8.2,t),1.8+.6*S(7.5,8.3,t),.8*(1-S(7.6,8.3,t))+.05,col)
        h=.34*fbm(X*.75+20+.12*t,Y*.75+20,4)+.10*np.sin(2.1*X+2*t)*np.sin(1.9*Y+1.4*t);rr=np.hypot(X,Y-.2);h+=.22*np.exp(-((rr-1.1)/.35)**2);mesh('goo',np.stack([X,Y,lv+h],-1),gridfaces(220,260),gm,mix(np.broadcast_to(V3(.96,.84,.50),X.shape+(3,)),[.86,.60,.20],np.clip(1.15-2.4*h,0,1)*.8))
        u=S(7.2,10.1,t);look(lerp((2.6,-13.0,3.6),(-1.8,-12.2,5.2),u),lerp((0,0,1.1),(0,-.2,-1.0),u),47,t,.005,roll=lerp(.06,-.06,u))
    return fr
UA=V3(math.cos(.98),0,math.sin(.98));EX=V3(1.25,0,0)     # the wound channel: direction and where it meets the surface
def E_():                                               # the pressure of the pus pushes the splinter out
    world();light((-5,-8,8),(0,0,-1),640,4);light((6,-5,3),(0,0,-1),230,5,(1,.93,.85));light((2,9,6),(0,0,1),420,4);B=Block(depth=5.4,derm=4.1,nx=600,nz=420,seed=2);sp=splinter('sp',4.6,.27,3,jag=.4,tipl=1.2);pc=EX-UA*3.05
    r=np.random.default_rng(5);nd=150;dr=Swarm('drop',nd,mat('pus2',PUS,.14,coat=1.),sub=3);dt=r.uniform(12.02,12.75,nd);sp_=r.uniform(3.2,8.5,nd)*np.where(dt<12.3,1.1,.75);dv=UA*sp_[:,None]+r.normal(0,.75,(nd,3))*V3(1,.6,.5);ds=r.uniform(.03,.12,nd)
    def fr(t):
        p=S(9.7,11.9,t);beat=.05*math.sin(TAU*2.3*t)*S(10,10.8,t);rel=S(12.05,12.8,t);rp=(.62+.62*p+beat)*(1-.52*rel);slide=.22*spring(11.02,t,.4,16)+.26*spring(11.42,t,.4,16)+.34*spring(11.76,t,.35,16)+(max(t-12.02,0)*10.)**1.5*.55;bul=(.10+.62*p+beat*.8)*(1-.75*rel)
        def shape(x,z):
            q=np.clip(((x-pc[0])*UA[0]+(z-pc[2])*UA[2]),0,3.4);dc=np.hypot(x-pc[0]-UA[0]*q,z-pc[2]-UA[2]*q);w=.17+.10*p+.05*rel*0;dp=np.hypot((x-pc[0])/1.12,(z-pc[2]-.12)/.95)-rp+.05*np.sin(5*np.arctan2(z-pc[2],x-pc[0])+1);return dc-w,dp
        def de(v,sd):
            o=v.copy();x,z=v[:,0],v[:,2];cut=v[:,1]<1e-4+0*x;dc,dp=shape(x,z);dome=np.exp(-((x-EX[0]+.25)/1.25)**2)*np.exp(-(v[:,1]/1.5)**2);o[:,2]+=bul*dome*np.exp(z/1.5);h=np.hypot(x-EX[0],v[:,1]);o[:,2]+=(.12*np.exp(-((h-.42)/.16)**2)-.30*np.exp(-(h/.26)**2))*np.exp(z/.4)
            rad=np.hypot(x-pc[0],z-pc[2])+1e-6;return o
        def shapef(n,v,C):
            x,z=v[:,0],v[:,2]
            if 'top' in n: h=np.hypot(x-EX[0],v[:,1]);C=mix(C,[.78,.085,.06],np.clip(np.exp(-(h/(1.1+.9*p))**2)*.85,0,1));return mix(C,[.30,.02,.015],np.exp(-(h/.24)**4))
            dc,dp=shape(x,z);d=smin(dc,dp,.25);C=mix(C,[.72,.08,.06],np.exp(-(np.maximum(d,0)/.55)**2)*.75);C=mix(C,[.34,.02,.02],sm(.07,-.02,d));pu=sm(-.03,-.14,dp);k=vnoise(x*7+30,z*7+30+.6*t,3);C=mix(C,mix(np.broadcast_to(np.asarray(PUS),(len(x),3)),[.98,.88,.58],sm(.40,.9,k)*.6),np.maximum(pu,sm(-.02,-.10,dc)*S(11.2,12.3,t)*(1-.3*rel)));return C
        def full(v,sd):
            o=de(v,sd);c=v[:,1]<=.6;x,z=v[:,0],v[:,2];dc,dp=shape(x,z);cutm=(np.abs(v[:,1])<.55)&(z<-1e-6);o[:,1]+=cutm*(.30*sm(.05,-.12,smin(dc,dp,.2))-(.72+.10*p)*np.sqrt(np.clip(-dp/rp,0,1))*(1-.35*rel));return o
        B.set(full,shapef);place(sp,pc-UA*.35+UA*slide+V3(0,-.10,0)+V3(0,0,bul*.25)-V3(0,.18*min(max(t-12.1,0)*3,1),0),-UA,.6);show(t<12.75,sp)
        a=np.clip(t-dt,0,None);C=EX+V3(0,-.12,bul)+dv*a[:,None]-V3(0,0,6.5)*(a*a)[:,None];gz=C[:,2]<.02+0*a;C[:,2]=np.where(gz&(C[:,0]>-6),np.maximum(C[:,2],.03),C[:,2]);dr.set(C,ds*np.clip(a*14,0,1)*np.clip((1.5-a)*3,0,1))
        u=S(9.6,11.9,t);w=S(11.9,12.7,t);look(lerp(lerp((-3.0,-11.6,2.2),(1.4,-9.6,2.6),u),(2.2,-13.4,4.2),w),lerp(lerp((-.4,0,-1.5),(.2,0,-1.1),u),(1.0,0,.35),w),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def F_():                                               # too deep: the camera dives down to the splinter, macrophages close in
    world();light((-5,-8,8),(0,0,-1),640,4);light((6,-5,1),(0,0,-3),300,5,(1,.93,.85));light((-3,-9,-6),(0,0,-3),200,4);light((2,9,6),(0,0,1),420,4);B=Block(depth=8.,derm=6.4,nx=560,nz=560,seed=4);d=V3(-.90,0,-.436);sp=splinter('sp',4.4,.34,6,jag=.4,tipl=1.3);c=V3(0,0,-3.75);r=np.random.default_rng(8)
    n=40;s=r.uniform(-2.3,2.3,n);side=np.where(np.arange(n)%2,1,-1);nn=V3(.436,0,-.90);T=c+d*s[:,None]+nn*(side*r.uniform(.42,.80,n))[:,None]+V3(0,-.16,0);C0=T+(T-c)*V3(.6,0,.6)+nn*(side*r.uniform(2.,4.5,n))[:,None]+V3(1,0,0)*r.normal(0,1.2,n)[:,None];C0[:,1]=-.16;t0=r.uniform(14.2,15.0,n);R=r.uniform(.24,.34,n);ph=r.uniform(0,6,n);ce=Cells('mac',n,CELLM(),4,5,nr=.62,lobes=1,**WBC)
    def face(n_,v,C):
        if 'top' in n_: h=np.hypot(v[:,0]-1.9,v[:,1]-.1);return mix(C,[.62,.20,.15],np.exp(-(h/.22)**2)*.8)
        x,z=v[:,0],v[:,2];q=np.clip((x-c[0])*d[0]+(z-c[2])*d[2],-2.2,2.2);dd=np.hypot(x-c[0]-d[0]*q,z-c[2]-d[2]*q);tr=np.abs((x-1.95)-(z)*(-.0))/.05;return mix(C,[.66,.08,.06],np.exp(-(dd/.85)**2)*.75)
    B.set(lambda v,sd:v,face)
    def fr(t):
        place(sp,c+d*2.2+V3(0,-.10,0),d,.4);q=np.array([S(x,x+1.15,t) for x in t0]);D=T-C0;D/=np.linalg.norm(D,axis=1)[:,None];w=np.stack([np.sin(4*t+ph),0*ph,np.cos(3.4*t+ph)],1)*.10*(1-q)[:,None];st=np.sin(np.pi*q)*.4;ap=np.clip((t-t0+.35)*4,0,1);ce.set(C0+(T-C0)*q[:,None]+w,(R*ap)[:,None]*np.stack([1+st,1-.35*st,1-.35*st],1),rotto(D),t,.42,1.8,.8)
        u=S(13.3,14.35,t);w_=S(14.3,16.2,t);look(lerp(lerp((2.6,-8.2,3.0),(.6,-10.2,-2.2),u),(-1.2,-9.0,-3.0),w_),lerp(lerp((1.4,0,-.1),(.1,0,-3.5),u),c,w_),50,t,.004,roll=lerp(.05,-.05,w_))
    return fr
def G_():                                               # cells melt into giant cells and a wall grows round the wood
    tissue();wood=endgrain('eg',1.28,5.);r=np.random.default_rng(2);n=12;th=np.linspace(0,TAU,n,endpoint=False)+.2;grp=np.array([0]*4+[1]*4+[2]*4);m=[CELLM('g%d'%i) for i in range(3)];nu=Swarm('nuc',n*3,mat('nuc',WBC['nuc'],.25,coat=.8),sub=3);ph=r.uniform(0,6,n);R0=r.uniform(.74,.90,n);seeds=r.uniform(0,6,(n,3))
    rings=16;W_=mat('rope',(.93,.66,.55),.32,coat=.55,bump=.35,bscale=8,bdist=.05);ra=np.sort(r.uniform(3.45,4.85,rings));rs=r.uniform(0,TAU,rings);ry=r.uniform(-.9,.7,rings);rw=r.uniform(.13,.21,rings);rt=18.35+np.linspace(0,.75,rings)+r.uniform(0,.12,rings);u_=np.linspace(0,1,120)
    def fr(t):
        put(wood,(0,-.45,0),(0,0,0),1);me=S(16.35,17.9,t);come=S(15.9,16.7,t);sw=S(17.2,18.1,t);rad=2.95-.62*come+.05*np.sin(2.2*t+ph);cth=th+.05*np.sin(1.6*t+ph)
        mid=np.array([th[grp==g].mean() for g in range(3)])[grp];cth=lerp(cth,mid+(cth-mid)*1.02,me);C=np.stack([rad*np.cos(cth),.10*np.sin(ph)*(1-me),rad*np.sin(cth)],1);R=R0*(1+.05*np.sin(3*t+ph))*(1+.10*sw)
        fs=[]
        for g in range(3):
            I=np.where(grp==g)[0]
            def f(P,I=I,g=g):
                x,y,z=P;d=None;kk=.04+1.05*me
                for i in I:
                    c,s=math.cos(cth[i]),math.sin(cth[i]);a=(x-C[i,0])*c+(z-C[i,2])*s;b=-(x-C[i,0])*s+(z-C[i,2])*c;e=ell((a,y-C[i,1],b),(0,0,0),(R[i]*(1-.10*me),R[i]*.92,R[i]*(1+.16*me)));d=e if d is None else smin(d,e,kk)
                return np.maximum(d+.07*np.sin(2.6*x+1.3*t+g)*np.sin(2.4*z+t)+.05*np.sin(3.3*x-2*z+2*t)-.10*me,-(np.hypot(x,z)-1.36))
            fs.append(f);q=C[I];lo=(q[:,0].min()-1.35,-1.35,q[:,2].min()-1.35);hi=(q[:,0].max()+1.35,1.3,q[:,2].max()+1.35);v,fc=iso(f,lo,hi,.062);blob('cell%d'%g,v,fc,m[g],np.broadcast_to(np.asarray(WBC['body'])*(1-.05*g),(len(v),3)))
        k=np.repeat(np.arange(n),3);j=np.tile(np.arange(3),n);one=np.stack([.17*np.cos(TAU*j/3+seeds[k,0]),0*k-.62,.17*np.sin(TAU*j/3+seeds[k,0])],1);ang=cth[k]+(j-1)*.16;rr=rad[k]+.42*np.cos(j*2.1+seeds[k,1]);two=np.stack([rr*np.cos(ang),0*k-.60,rr*np.sin(ang)],1);NC=lerp(C[k]+one,two,me);ys=np.linspace(-1.5,.2,86);gx=np.stack([fs[g]((NC[:,0][:,None]*np.ones(86),ys[None]*np.ones((n*3,1)),NC[:,2][:,None]*np.ones(86))) for g in range(3)])[grp[k],np.arange(n*3)];NC[:,1]=ys[np.argmax(gx<0,1)]+.055;nu.set(NC,(.21+.03*np.sin(seeds[k,2]))[:,None]*V3(1,.8,1))
        P=[];RR=[]
        for i in range(rings):
            g=S(rt[i],rt[i]+.85,t);a=rs[i]+(1 if i%2 else -1)*u_*g*TAU*1.03;q=ra[i]+.10*np.sin(3*a+i)+.06*np.sin(5*a+2*i)-.35*S(19.2,20.1,t);P.append(np.stack([q*np.cos(a),ry[i]+.22*np.sin(2*a+i),q*np.sin(a)],1));RR.append(np.full(120,rw[i]*min(1,g*8)+1e-5))
        tubes('wall',P,RR,W_,10);u=S(16.0,20.4,t);w=S(18.2,19.4,t);look(lerp((-1.8,-11.8,2.4),(1.6,-19.5,1.4),.35*u+.65*w),(0,0,.1),lerp(50,48,w),t,.004,roll=lerp(-.10,.12,u))
    return fr
def H_():                                               # the prisoner
    tissue();sp=splinter('sp',5.4,.56,6,jag=.6,tipl=1.6);r=np.random.default_rng(9);W_=mat('rope',(.93,.66,.55),.32,coat=.55,bump=.35,bscale=8,bdist=.05);u=np.linspace(0,TAU,130);P=[];R=[]
    for i in range(46): a=r.uniform(2.75,4.6);b=a*1.22;f=r.uniform(0,6);P.append(np.stack([a*np.cos(u)+.10*np.sin(4*u+f),r.uniform(-.1,1.9)+.2*np.sin(2*u+f)-.0*u,b*np.sin(u)+.12*np.sin(3*u+f)],1));R.append(np.full(130,r.uniform(.12,.24)))
    tubes('ring',P,R,W_,10);xs=np.linspace(-2.2,2.2,6);tb=np.linspace(20.62,21.62,6);z=np.linspace(-4.4,4.4,150)
    def fr(t):
        jit=S(20.4,20.7,t)*(1-S(21.7,21.9,t));place(sp,V3(-2.45+.16*math.sin(19*t)*jit,.75,-.15+.12*math.sin(27*t)*jit),(-1,0,.12+.10*math.sin(13*t)*jit),.4);Q=[];Rr=[]
        for i,x in enumerate(xs):
            g=(1-snap(tb[i],tb[i]+.20,t))*11;sh=.07*math.sin(60*(t-tb[i]))*math.exp(-7*max(t-tb[i]-.12,0))*(t>tb[i]+.12)
            for j in range(3): a=z*2.6+TAU*j/3+i;Q.append(np.stack([x+sh+.115*np.cos(a),-.62+.115*np.sin(a),z+g],1));Rr.append(np.full(150,.135))
        tubes('bars',Q,Rr,W_,10);k=S(20.2,22.6,t);b=.10*math.exp(-9*abs(t-21.78))*math.sin(70*t);look(lerp((2.8,-14.6,1.6),(-1.6,-11.4,.4),k)+V3(0,0,b),(0,0,0),50,t,.004,roll=lerp(.06,-.04,k))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(24.8,25.62,28.2,follow.stamp(lambda:splinter('fsp',7.,.42,2),0.,1.,0.))
    run({**dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_),'Z':Z_},CUT+[28.2],exposure=-.05)
