"""Reel: how a kidney stone causes pain. See kit.py for usage. 1 unit = about 1 cm for the kidney, about 2 mm for the ureter"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from wet import *
_look=look
def look(*a,fstop=2.,**k): _look(*a,fstop=fstop*.075,**k)                      # scenes are many units wide, so the lens opens far more for real blur
CUT=[0,3.72,9.88,12.92,17.98,20.62,22.82,25.66,28.12,34.0]
def dark(top=(.20,.035,.03),low=(.022,.004,.006),k=.15,soft=.8): world(top=top,low=low,k=k,soft=soft)
def backdrop(y=5.,col=(.17,.026,.024),sx=13.,sz=17.):
    X,Z=np.meshgrid(np.linspace(-sx,sx,260),np.linspace(-sz,sz,340),indexing='ij');h=fbm(X*.35+20,Z*.35+20,3);f,_=worley(X*.55+20,Z*.55+20,6);H=1.6*h+.9*np.sqrt(np.clip(1-f**2,0,1));C=mix(np.broadcast_to(V3(*col),X.shape+(3,)),[.30,.12,.05],np.clip((h-.45)*3,0,1)*.6)
    return mesh('backd',np.stack([X,y-H,Z],-1),gridfaces(260,340),wet('backm',cscale=.45,fine=2.2,cap=0,bdist=.10,coat=.15,rough=.5,sss=0),C)
def tubelights(z=0.,k=1.):
    """hard-ish key from the upper left, warm rim from behind, cool kicker: shape comes from shadow"""
    return [light((-6,-9,z+7),(0,0,z),1500*k,1.8,(1,.95,.88)),light((8,-3.5,z+2),(0,0,z),420*k,2.5,(1,.62,.42)),light((-7,-3,z-7),(0,0,z),230*k,3,(.62,.76,1))]
def move(L,z): 
    for o,(p,q) in zip(L,(((-6,-9,z+7),(0,0,z)),((8,-3.5,z+2),(0,0,z)),((-7,-3,z-7),(0,0,z)))): aim(o,p,q)
# ---------- ureter ----------
def A_():                                               # hook: the stone, wedged
    dark();tubelights();backdrop();u=Tube('ur',np.linspace(-9,9,900),lambda z:.35*np.sin(z*.25),seed=1);st=Stone();gl=light((0,-1.5,-.2),(0,0,0),0,.6,(1,.08,.03),'POINT');z=u.z
    def fr(t):
        j=[.55,1.98,2.80];k=sum(math.exp(-5*(t-a))*(t>a) for a in j);zs=.25-.12*sum(snap(a,a+.18,t) for a in j);R=.86+.42*sm(.3,3.,z)-.10*np.exp(-((z+1.8)/1.2)**2)-.10*k*np.exp(-((z-1.6)/.8)**2);red=np.exp(-((z-zs)/1.5)**2)*(.55+.45*k)
        u.set(R,1-.55*sm(.3,3,z),red,stone=(zs,1.0));u.fluid(R,sm(zs+.55,zs+.95,z),y=-.02,wave=.03,t=t);st.put((float(np.interp(zs,z,u.x)),-.10,zs),(.25+.03*t,.1,.4+.10*t+.05*k),.98);gl.data.energy=70*k+6
        q=S(-.4,3.9,t);look(lerp((-2.6,-5.2,1.7),(1.8,-13.0,2.2),q)+.05*k*V3(math.sin(60*t),0,math.cos(53*t)),lerp((.05,0,.10),(.1,0,.3),q),50,t,.004,roll=lerp(-.16,.05,q),focus=(0,-.8,zs),fstop=lerp(1.6,1.6,q))
    return fr
def drop(t): return lerp(8.6,-7.3,S(12.95,15.9,t)**1.0)-.9*snap(15.9,16.3,t)-.12*snap(17.02,17.2,t)+.10*math.sin(9*t)*(1-S(15.4,15.9,t))
def D_():                                               # it drops into the ureter and gets stuck
    dark();L=tubelights();backdrop(6.,sz=26);u=Tube('ur',np.linspace(-17,17,1600),lambda z:.9*np.sin(z*.20+.6),seed=5);st=Stone();z=u.z;base=.95+2.9*sm(3.5,10,z)**1.5-.33*sm(-6.6,-8.4,z);gl=light((0,-1.5,-8),(0,0,-8),0,.6,(1,.08,.03),'POINT')
    def fr(t):
        zs=float(drop(t));k=math.exp(-4*(t-17.04))*(t>17.04);v=S(15.9,17.,t);R=base+.10*np.sin(z*1.3-5*t)*sm(6,2,z);u.set(R,1-.7*sm(3,9,z),np.exp(-((z-zs)/1.4)**2)*(.15+.6*S(16.0,17.2,t)),stone=(zs,.80));x=float(np.interp(zs,z,u.x));u.fluid(R,sm(zs+.5,zs+.9,z)*v,wave=.03,t=t)
        st.put((x,-.12,zs),(.8*t,.5*math.sin(t),.9*min(t,16.1)),.80);gl.location=(x,-1.5,zs);gl.data.energy=60*k;c=lerp(zs,-8.0,S(15.6,16.6,t));cx=float(np.interp(c,z,u.x));move(L,c);q=S(12.8,17.9,t);look(lerp((-3.8,-12.5,4.0),(2.0,-9.0,1.4),q)+V3(cx,0,c)+.06*k*V3(math.sin(60*t),0,math.cos(53*t)),(cx,0,c-.25*(1-q)),46,t,.005,roll=lerp(.12,-.06,q),focus=(x,-.8,zs),fstop=1.8)
    return fr
def F_():                                               # the ureter squeezes against it
    dark(top=(.26,.03,.025));L=tubelights(1.);backdrop();u=Tube('ur',np.linspace(-8,11,950),lambda z:.35*np.sin(z*.25),seed=5);st=Stone();z=u.z;gl=light((0,-1.6,0),(0,0,0),0,.6,(1,.07,.02),'POINT')
    def fr(t):
        a=t-20.62;R=.80+.75*sm(.2,2.5,z);k=0.
        for i in range(3): w=7.4-7.6*(a+.30-.72*i)/.72;R=R*(1-.60*np.exp(-((z-w)/.85)**2)*(w>.6 or 0)*min(max(w-.6,0)*1.2,1));h=a+.30-.72*(i+1)+.03;k+=math.exp(-6*h)*(h>0)
        zs=-.10*k;u.set(R,1-.5*sm(.3,3,z),np.exp(-((z-zs)/2.0)**2)*(.6+.4*k),th=.55+.25*(1.55-np.minimum(R,1.55)),stone=(zs,.92));u.fluid(R,sm(zs+.55,zs+.9,z),wave=.05,t=t*2);st.put((float(np.interp(zs,z,u.x)),-.1,zs),(.3,.2,.5+.06*k),.92);gl.data.energy=110*k+10
        q=S(20.5,22.9,t);look(lerp((3.2,-14.5,5.2),(-1.8,-10.2,1.6),q)+.06*k*V3(math.sin(60*t),0,math.cos(53*t)),lerp((.2,0,2.3),(.05,0,.9),q),50,t,.004,roll=lerp(-.08,.06,q),focus=(0,-.8,.3),fstop=2.)
    return fr
def H_():                                               # most small stones pass: out into the bladder
    dark(top=(.24,.07,.045),k=.2);L=tubelights(-1.,1.7);backdrop(14.,sx=22,sz=26);u=Tube('ur',np.r_[np.linspace(-22,-2.2,1000),np.linspace(-2.2,8,520)[1:]],lambda z:.5*np.sin(z*.3)*sm(-2,1,z),seed=8,folds=9);st=Stone();z=u.z;base=.62+7.4*np.sqrt(np.clip(sm(-.7,-6.5,z),0,1))
    def fr(t):
        a=t-25.66;zs=4.6-5.2*S(0,.95,a)-3.0*max(a-.85,0)-2.2*max(a-.85,0)**2;zs=max(zs,-8.6+.03*math.sin(5*a));R=base+0*z;x=float(np.interp(zs,z,u.x));u.set(R,.35+.65*sm(-1,1,z),.18*np.exp(-((z-zs)/1.2)**2),th=.6+.5*sm(-1,-5,z),stone=(zs,.55) if zs>-1.2 else None);u.fluid(R,sm(-4.6,-4.9,z),y=-.6,wave=.04,t=t)
        st.put((x+.35*max(-zs-1,0)*.2,-.15-.12*max(-zs-1,0),zs),(1.3*t,.4,1.1*t),.55);q=S(25.5,28.2,t);look(lerp((-3.0,-12.5,4.8),(2.2,-23.,-1.5),q),lerp((0,0,2.6),(0,0,-3.6),q),46,t,.005,roll=lerp(.10,-.04,q),focus=(x,-.6,zs),fstop=2.2)
    return fr
# ---------- crystals in the urine ----------
def B_():                                               # too concentrated: crystals form, stick, grow
    world(top=(.20,.055,.012),low=(.10,.02,.006),k=.20,soft=.75);light((-2.2,.2,2.1),(.5,6,0),130,.8,(1,.95,.86));light((1.9,2.2,-1.6),(.5,6,0),45,.7,(1,.60,.3));light((0,15,.5),(0,6,0),40,1.6,(1,.62,.22)).visible_camera=False;ny,na=520,460
    Y,Q=np.meshgrid(np.linspace(-9,26,ny),np.linspace(0,TAU,na),indexing='ij');q2=np.minimum(Q,TAU-Q);f,g=worley(Y*.95+20,Q*2.5464790894703255*1.0+0*Y,4);per=16;f,g=worley(Y*.95+20,(Q/TAU*per)%64,4);h=np.sqrt(np.clip(1-(f*1.05)**2,0,1));sm_=np.exp(-((g-f)/.10)**2);R=3.3-.42*h+.30*np.sin(Y*.35)+.10*np.sin(3*Q+Y*.4);nu=np.exp(-(f/.26)**6)
    C=mix(np.broadcast_to(V3(.52,.13,.085),Y.shape+(3,)),[.74,.27,.17],h);C=mix(C,[.42,.11,.20],nu*.75);C=mix(C,[.42,.10,.05],sm_*.6);C=mix(C,[.34,.085,.02],sm(3,18,Y)*.9);mesh('duct',np.stack([R*np.cos(Q)+.6*np.sin(Y*.18)+.13*np.clip(Y-13,0,None)**2,Y,R*np.sin(Q)],-1),gridfaces(ny,na),wet('ductm',cap=.25,cscale=1.2,fine=6,sss=.45,scale=.2,bdist=.04),C)
    s=Stone(n=420,seed=3,size=(.16,.40));n=420;r=np.random.default_rng(6);a=r.uniform(0,TAU,n);d=np.sqrt(r.uniform(.05,1,n))*2.35;P0=np.stack([d*np.cos(a),r.uniform(-4,17,n),d*np.sin(a)],1);ph=r.uniform(0,6,n);sp=r.uniform(-1,1,n);t0=r.uniform(5.2,7.4,n);tj=7.72+1.0*np.clip(np.linalg.norm(P0-V3(0,6,0),axis=1)/12,0,1)*r.uniform(.6,1,n);CT=V3(.55,6,0);show(False,s.o);col=mix(np.broadcast_to(V3(1.,.60,.16),(n,3)),s.col*1.25,r.uniform(.35,1.,n))
    ions=Swarm('ion',900,glow('ionm',(1.,.86,.45),1.7,.85),sub=1);I0=np.stack([r.uniform(-2.6,2.6,900),r.uniform(-6,20,900),r.uniform(-2.6,2.6,900)],1);tI=np.sort(r.uniform(3.0,6.4,900))
    def fr(t):
        fl=.75*(t-3.72);W=.12*np.stack([np.sin(1.3*t+ph),np.cos(t+ph),np.sin(1.1*t+2*ph)],1);P=P0+W;P[:,1]=(P0[:,1]+fl+4)%21-4;g=1+.42*S(8.7,9.9,t);wob=1+.03*math.sin(9*t)*S(8.,8.4,t);Rt=Matrix.Rotation(.45*(t-7.7),3,'Z')@Matrix.Rotation(.3*(t-7.7),3,'X');T=(s.C*1.25*g*wob)@np.array(Rt).T+CT;j=np.array([S(b-.05,b+.75,t) for b in tj])[:,None];j=j**1.4;P=P*(1-j)+T*j;w=(sp*2.0*(t-3.7))*(1-j[:,0]);c,q=np.cos(w),np.sin(w);O=0*w;Rz=np.stack([c,-q,O,q,c,O,O,O,O+1],-1).reshape(-1,3,3);M=np.where(j[...,None]>.5,np.array(Rt)@s.M,Rz@s.M)
        size=s.R*np.array([snap(b,b+.55,t) for b in t0])*(.85+.40*j[:,0]*g)*(1-(P[:,1]<-.5)*(1-j[:,0])*.6);crystals('xt',P,size+1e-4,M,mat('xm',rough=.14,coat=.8,sss=.2,trans=.25,emit=(1.,.45,.08),es=.02,attr=True),col)
        V=I0.copy();V[:,1]=(V[:,1]+fl*1.2+6)%26-6;ions.set(V+.1*np.sin(t*2+V[:,::-1]*3),np.where(t>tI,1.,0)*.055*(1-.8*S(5.6,8.2,t))*(V[:,1]>-1.5)+1e-5)
        q=S(3.6,9.9,t);look(lerp((-.9,-6.2,1.0),(1.3,-2.9,-.5),q),lerp((.4,6,-.3),CT,q),36,t,.006,roll=lerp(-.25,.12,q),focus=lerp((0,1.5,0),CT-V3(0,1.3,0),S(6.2,8.2,t)),fstop=1.2)
    return fr
# ---------- kidney ----------
class KS:
    def __init__(s,infect=False):
        dark(top=(.20,.035,.03) if not infect else (.30,.02,.015),k=.15);s.L=[light((-9,-13,10),(0,0,0),3300,2.6,(1,.95,.88)),light((11,-5,3),(0,0,0),1300,3.5,(1,.60,.42)),light((-9,-5,-10),(0,0,0),480,4,(.6,.75,1))];backdrop(6.5,sx=16,sz=20);s.k=Kidney();s.u=Tube('kur',np.linspace(-19,-.62,1060),lambda z:np.interp(z,[-19,-8,-4.5,-3,-2.2,-1.6,-1.1,-.62],[2.6,3.05,3.3,3.22,3.02,2.72,2.3,1.75]),th=.22,A=1.60,seed=3,folds=6);w=np.ones(61)/61;s.u.x=np.convolve(np.pad(s.u.x,30,'edge'),w,'valid');dx=np.gradient(s.u.x,s.u.z);q=np.sqrt(1+dx*dx);s.u.Nx,s.u.Nz=1/q,-dx/q;s.st=Stone()
        V=lambda P,n=90:np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),np.array(P)[:,i]) for i in range(3)],1)
        def sv(P): q=V(P);[q.__setitem__(slice(1,-1),(q[:-2]+2*q[1:-1]+q[2:])/4) for _ in range(120)];return q
        A=[sv([(9,1.4,2.6),(5,1.1,1.5),(3.2,1.5,.75),(2.0,2.1,.7)]),sv([(4.4,1.,1.35),(3.5,1.2,1.6),(2.6,1.8,1.8),(2.0,2.2,1.8)])];B=[sv([(9,1.9,.8),(5.2,1.6,.35),(3.4,1.8,.1),(2.1,2.3,.1)])]
        tubes('art',A,[np.linspace(.34,.24,90),np.linspace(.22,.15,90)],wet('artm',cap=.2,fine=8,sss=.3),20,[(.62,.035,.03)]*2);tubes('vei',B,[np.linspace(.52,.40,90)],wet('veim',cap=.2,fine=8,sss=.3),22,[(.13,.10,.34)])
    def set(s,p,red,level,t,stone,k=.44,rot=(0,0,0)):
        s.k.set(p,red,level,t);z=s.u.z;zs=-7.4;R=.30+.42*p*sm(zs,zs+1.2,z)+(.16+.10*p)*sm(-2.6,-.8,z)+.02*np.sin(z*2-4*t);s.u.set(R,1-.7*p,red*.8*sm(zs-1,zs,z),th=.22*sm(-.7,-1.9,z)+.03,stone=(zs,.36) if isinstance(stone,str) else None);s.u.fluid(R,sm(zs,zs+.2,z)*sm(-.62,-1.0,z) if isinstance(stone,str) else 0.,wave=.01,t=t);c=stone if not isinstance(stone,str) else (float(np.interp(zs,z,s.u.x)),-.05,zs);s.st.put(c,rot,k)
def C_():                                               # quiet in the kidney
    s=KS();x,z=s.k.at(.30,np.array(s.k.fk[6]));P=V3(float(x)+.12,.18,float(z)+.15)
    def fr(t):
        s.set(.22,0,None,t,P+V3(0,0,.02*math.sin(2*t)),.36,(.3,.2,.25*t));q=S(9.6,13.1,t);look(lerp((-4.5,-25,4.0),(1.6,-13.5,-2.2),q),lerp((.7,0,-.6),P+V3(.2,0,.7),q),50,t,.004,roll=lerp(-.08,.05,q),focus=(0,0,0) if q<.3 else tuple(P),fstop=2.5)
    return fr
def E_():                                               # urine backs up, pressure rises
    s=KS()
    def fr(t):
        a=S(17.9,19.1,t);p=.12+.38*a+.50*S(19.1,20.4,t)+.02*math.sin(8*t);s.set(p,.12*S(19,20.6,t),lerp(-5.2,5.6,S(17.7,19.3,t)),t,'u',.36);q=S(17.8,20.7,t);look(lerp((3.5,-26,-9.5),(-2.6,-27.,.0),q),lerp((1.6,0,-4.2),(1.,0,-2.2),q),50,t,.004,roll=lerp(.10,-.05,q),focus=(1,0,-1),fstop=3.)
    return fr
def I_():                                               # blocked + fever = emergency
    s=KS(True);n=90;r=np.random.default_rng(8);T=s.k.tree(1.);m=mat('bact',(.30,.62,.16),.25,coat=.7,sss=.3,emit=(.20,.55,.05),es=.35);seg_=r.integers(0,len(T),n);h=r.uniform(0,1,n);c=np.array([[lerp(T[i][0],T[i][1],q)[0],lerp(T[i][0],T[i][1],q)[1],lerp(T[i][0],T[i][1],q)[2]] for i,q in zip(seg_,h)]);an=r.uniform(0,TAU,n);C0=np.stack([c[:,0]+.55*c[:,2]*np.cos(an),r.uniform(-.10,.05,n),c[:,1]+.55*c[:,2]*np.sin(an)],1);ok=C0[:,0]<2.0;dr=r.uniform(0,TAU,n);t0=r.uniform(28.3,30.8,n);u=np.linspace(-1,1,9);gl=light((0,-7,0),(0,0,0),0,2.5,(1,.06,.03),'POINT')
    cap=np.sqrt(np.clip(1-np.abs(u)**6,.02,1))
    def fr(t):
        b=.5+.5*math.sin(TAU*1.5*(t-28.12));red=S(28.3,30.2,t)*(.72+.18*b);s.set(1.+.03*b,red,6.,t,'u',.36);P=[];R=[]
        for i in range(n):
            w=dr[i]+1.2*math.sin(1.4*t+i)+.6*t*(1 if i%2 else -1);o=V3(math.cos(w),.25*math.sin(2*w),math.sin(w));z=snap(t0[i],t0[i]+.4,t)*ok[i]+1e-4;ce=C0[i]+.10*V3(math.sin(1.7*t+i),0,math.cos(1.3*t+2*i));P.append(ce+o*(u*.19*z)[:,None]);R.append(.062*cap*z)
        tubes('bac',P,R,m,8);gl.data.energy=900*b*S(28.4,29.6,t);q=S(28.,31.2,t);q2=S(31.2,34.2,t);look(lerp(lerp((2.2,-15.5,2.8),(-1.6,-20.,.5),q),(-4.2,-33.,3.2),q2),lerp(lerp((.4,0,.6),(.4,0,0),q),(.9,0,-1.0),q2),50,t,.004,roll=lerp(-.07,.05,q),focus=(.4,0,0),fstop=2.8)
    return fr
# ---------- loin to groin ----------
def G_():
    from human import Human
    world(top=(.03,.09,.18),low=(.003,.007,.022),k=.5,soft=.8);light((-7,-13,11),(0,0,3),1500,4);light((8,-7,2),(0,0,3),700,5,(1,.8,.7));light((0,9,9),(0,0,3),2200,6,(.5,.75,1));h=Human('male','hb');P={'upperarm01.R':((0,1,0),14),'upperarm01.L':((0,1,0),-14)};o,mv=h.build('hb',[f for f,g in zip(h.F,h.G) if g=='body'],glow('hbm',(.25,.60,1.),.95,.75,edge=-1.9),None,2);mv(h.pose(P));o.visible_shadow=False
    wk=wet('minik',cap=.4,cscale=6,fine=30,bdist=.01,scale=.03)
    def kid(n_,sg):
        f=lambda Q:np.maximum(ell(Q,(sg*.72,.30,3.62),(.29,.22,.54)),-(ell(Q,(sg*.40,.28,3.57),(.18,.3,.20))));v,fa=iso(f,(min(sg*.3,sg*1.15),-.05,2.95),(max(sg*.3,sg*1.15),.65,4.35),.018)[:2];q=blob(n_,v,fa,wk,np.broadcast_to(V3(.60,.13,.09),(len(v),3)));return q
    kid('kl',-1);kid('kr',1);sp=lambda P:np.stack([np.interp(np.linspace(0,1,140),np.linspace(0,1,len(P)),np.array(P)[:,i]) for i in range(3)],1)
    def sv(P):
        q=sp(P)
        for _ in range(160):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        return q
    U=[sv([(sg*.50,.24,3.52),(sg*.40,.20,2.5),(sg*.36,.12,1.8),(sg*.44,.10,1.1),(sg*.20,.02,.55)]) for sg in(-1,1)];tubes('urt',U,[np.full(140,.045)]*2,wk,12,[(.86,.50,.36)]*2);v,fa=iso(lambda Q:ell(Q,(0,-.08,.48),(.36,.30,.30)),(-.5,-.5,.1),(.5,.4,.9),.018)[:2];blob('bl',v,fa,wk,np.broadcast_to(V3(.86,.46,.36),(len(v),3)))
    N=200;pa=sv([(.98,.05,3.50),(.95,-.35,2.6),(.80,-.60,2.0),(.62,-.62,1.35),(.42,-.56,.72),(.28,-.50,.30)]);pa=np.stack([np.interp(np.linspace(0,1,N),np.linspace(0,1,140),pa[:,i]) for i in range(3)],1);x=np.linspace(0,1,N);g1=glow('p1',(1.,.035,.012),2.6,.95);g2=glow('p2',(1.,.02,.008),1.0,.42,edge=1.6);b0=ball('loin',(0,0,0),.38,glow('p3',(1.,.02,.008),1.5,.75,edge=1.8),4);b0.visible_shadow=False;b1=ball('groin',(0,0,0),.34,glow('p4',(1.,.02,.008),1.5,.75,edge=1.8),4);b1.visible_shadow=False;st=ball('ston',(.375,.10,1.9),.075,mat('sts',(.80,.50,.20),.3,emit=(1,.6,.2),es=.6),3)
    def fr(t):
        hd=S(23.1,24.75,t)*1.08;on=sm(hd,hd-.05,x);pu=1+.22*np.sin(40*x-15*t);
        for n_,m,r in(('pt',g1,.038),('ph',g2,.13)): tubes(n_,[pa],[r*on*pu+1e-4],m,14);bpy.data.objects[n_].visible_shadow=False
        k=1+.16*math.sin(11*t);put(b0,tuple(pa[0]),(0,0,0),max(k*spring(22.86,t,.4,14),1e-3));put(b1,tuple(pa[-1]),(0,0,0),max(k*spring(24.66,t,.4,14),1e-3));q=S(22.6,25.8,t);look(lerp((8.5,-10.5,4.6),(2.8,-13.5,2.4),q),lerp((.35,0,2.9),(.25,0,1.55),q),50,t,.004,roll=lerp(.07,-.04,q))
    return fr
if __name__=='__main__':run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_),CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4)
