"""Reel: the blown vein bruise. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from props import *
from human import Human
CUT=[0,1.72,3.72,5.1,7.2,9.05,11.25,13.95,16.0,19.3,21.65,23.3,25.9]
WBC=dict(body=(.77,.81,.92),nuc=(.34,.10,.55));YEL=(.98,.70,.05);BX=(.2,-2.6)
def armlights(): world();light((-14,-22,18),(0,0,0),3700,8);light((17,-16,-4),(0,0,-1),900,9,(1,.92,.84));light((4,16,20),(0,0,0),1700,9,(.8,.9,1))
# ---------- shots ----------
def A_():                                               # hook: the needle goes into the arm
    armlights();a=Arm();E,n=a.at(-.05,-2.9);g,fill=syringe('syr',.085,3.4);d=nrm(V3(.10,.46,.88));r=np.linalg.norm((a.P-E)*V3(1,.6,1),axis=1)
    def fr(t):
        go=lerp(-3.4,-.12,S(-.5,.55,t))+.22*S(.5,.72,t)+1.25*snap(.74,1.0,t)+.03*math.sin(19*t);pr=S(.50,.72,t)*(1-.75*snap(.74,.86,t));a.set(-.42*pr*np.exp(-(r/.75)**2)+.10*S(.8,1.0,t)*np.exp(-((a.X-E[0])/.35)**2-((a.Z-E[2]-1.2)/.9)**2),mix(a.C,[.45,.02,.02],np.exp(-(r/.14)**2)*S(.74,.8,t)));place(g,E+d*go,d,0.);fill(.02+.75*S(1.0,1.72,t))
        u=S(-.3,1.75,t);look(lerp((4.6,-23,-10.5),(3.4,-13.2,-7.6),u),lerp((.1,-3.4,-4.4),(.0,-3.8,-3.6),u),50,t,.005,roll=lerp(-.16,.02,u))
    return fr
class Vein:
    """cut through the skin with a vein, a needle and leaking blood. 1 unit = about half a millimetre"""
    RI,RO,ZS=3.0,3.45,9.4;D=nrm(V3(.80,0,-.60))
    def __init__(s,wide=False):
        world();light((-9,-18,16),(0,0,0),3600,8);light((12,-14,-6),(0,0,-3),1300,9,(1,.9,.82));light((2,10,22),(0,2,6),2600,8,(.85,.92,1))
        x1,z0=(17.,-31.) if wide else (13.,-19.);s.nx,s.nz=(520,680);X,Z=np.meshgrid(np.linspace(-x1,x1,s.nx),np.linspace(z0,s.ZS,s.nz),indexing='ij');s.X,s.Z=X,Z;C,H=layers(X*.42+20,(s.ZS-Z)*.42,2.45,.16,3);s.C=C;s.H=H*1.5;s.zc=s.cz(X);ins=sm(s.RO-.10,s.RO-.22,np.abs(Z-s.zc));s.ins=ins;s.Y=.12-s.H*(1-ins)+5.5*ins;s.nw=fbm(X*.30+30,Z*.30+30,5);s.n2=fbm(X*1.1+30,Z*1.1+30,6);s.m=CUTM()
        TX,TY=np.meshgrid(np.linspace(-x1,x1,340),np.linspace(0,1,150)**1.3*16,indexing='ij');s.TX,s.TY=TX,TY;s.TC,s.TZ=surface(TX*.42+20,TY*.42)
        s.vm=platemat('veinm',.26,0.,.8,.22);x=np.linspace(-x1,x1,int(x1*46));halftube('vein',x,s.RI,s.RO,-math.pi/2-.16,math.pi/2+.16,s.vm,(.66,.15,.17),(.62,.24,.36),110,lambda q:np.stack([q,0*q,s.cz(q)],-1));o=bpy.data.objects['vein'];s.v0=verts(o).copy();s.c0=cols(o).copy();s.n=needle('ndl',.44,20.);s.h1=V3(-3.2/.6*.8,0,3.2+0*.1);s.h2=V3(3.2/.6*.8,0,-3.2);s.h1[2]+=s.cz(s.h1[0]);s.h2[2]+=s.cz(s.h2[0])
        r=np.random.default_rng(5);s.nr=84;s.rb=RBC(s.nr);s.x0=r.uniform(-13,13,s.nr);q=np.sqrt(r.uniform(0,1,s.nr))*2.25;an=r.uniform(0,TAU,s.nr);s.yy=.75+.62*q*np.cos(an);s.zz=q*np.sin(an);s.dr=r.normal(size=(s.nr,3));s.sp=r.uniform(4.6,6.8,s.nr)*(1.15-.12*q**1.2/2.2)
        s.nl=96;s.lk=RBC(s.nl,'leak');s.t0=np.sort(4.22+2.9*r.uniform(0,1,s.nl)**.9);a=r.uniform(0,TAU,s.nl);q=np.sqrt(r.uniform(.02,1,s.nl));s.tg=np.stack([s.h2[0]+1.2+5.2*q*np.cos(a),-.55-r.uniform(0,.9,s.nl),s.h2[2]-4.6+3.6*q*np.sin(a)],1);s.dl=r.normal(size=(s.nl,3));s.phl=r.uniform(0,6,s.nl)
    @staticmethod
    def cz(x): return .28*np.sin(np.asarray(x,float)*.27+.4)
    def set(s,t,tip,press=0.,holes=(0.,0.),stain=0.,bulge=0.,purple=0.,leak=True):
        bx=lambda x,z:1.7*bulge*np.exp(-((x-4)/6.5)**2)*np.clip((z+12)/(s.ZS+12),0,1)**1.6
        d=s.D;ax=np.abs(-(s.X)*d[2]+(s.Z)*d[0]);al=(s.X)*d[0]+(s.Z)*d[2];tr=np.exp(-(ax/.40)**2)*(al<(tip if tip>0 else 99))*(1-s.ins);above=(al<0);tk=tr*np.where(above,min(holes[0],1),min(holes[1],1))
        C=mix(s.C,[.30,.015,.02],tk*.9);e=np.hypot((s.X-s.h2[0]-.9)/1.25,s.Z-s.h2[2]+3.2)+4.6*(s.nw-.47)+1.6*(s.n2-.47);k=sm(stain,stain-1.5,e)*(s.Z<s.zc-1)*(stain>.01);e2=np.hypot((s.X-2)/1.3,(s.Z-s.h2[2]-3)*.9)+5*(s.nw-.47)+1.6*(s.n2-.47);k=np.maximum(k,sm(stain-4.2,stain-6.2,e2)*(stain>4.3));C=mix(C,mix(np.broadcast_to(V3(.50,.012,.02),s.C.shape),[.24,.004,.012],np.clip(s.n2*1.3,0,1)),k*.90)
        mesh('tissue',np.stack([s.X,s.Y-.16*k*(1-s.ins)+.35*tk,s.Z+bx(s.X,s.Z)],-1),gridfaces(s.nx,s.nz),s.m,C)
        pk=purple*np.exp(-((s.TX-3.5)/7.5)**2-(s.TY/9)**2);mesh('top',np.stack([s.TX,s.TY+.05,s.ZS+s.TZ*2+bx(s.TX,s.ZS+0*s.TX)*np.exp(-(s.TY/7)**2)],-1),gridfaces(340,150),SKIN(),mix(s.TC,mix(np.broadcast_to(V3(.40,.07,.20),s.TC.shape),[.13,.02,.15],np.clip(pk*1.4+.8*(fbm(s.TX*.5+9,s.TY*.5+9,3)-.5),0,1)),np.clip(pk*1.25,0,.93)))
        v=s.v0.copy();cut=np.zeros(len(v),bool)
        if press>0: w=v-s.h2;a=w@d;q=np.linalg.norm(w-a[:,None]*d,axis=1);v=v+d*(press*np.exp(-(q/1.15)**2)*(np.abs(a)<2))[:,None]
        for h,r in((s.h1,holes[0]),(s.h2,holes[1])):
            if r>0: v,c=punch(v,h,d,.47*r,1.6,.22);cut|=c
        v[:,2]+=bx(v[:,0],v[:,2]);c=s.c0.copy();c[:,3]=np.where(cut,0,1);
        for h,r in((s.h1,holes[0]),(s.h2,holes[1])): w=v-h;q=np.linalg.norm(w-(w@d)[:,None]*d,axis=1);c[:,:3]=mix(c[:,:3],[.34,.01,.03],np.exp(-((q-.45)/.40)**2)*min(r,1)*(np.abs(w@d)<1.6)*.85)
        mesh('vein',v,col=c);place(s.n,d*tip+V3(0,-.12,0)+V3(0,0,.03*math.sin(17*t)),d,0.);show(tip>-14,s.n)
        x=(s.x0+s.sp*t+13)%26-13;w=.18*np.sin(2.1*t+s.x0*3);C=np.stack([x,s.yy+.5*w,s.zz+w+s.cz(x)],1);C[:,2]+=bx(C[:,0],C[:,2]);D=s.dr+np.stack([np.sin(1.3*t+s.x0),np.cos(1.7*t+s.x0*2),np.sin(1.1*t+s.x0*3)],1)*.9;ed=np.clip((13-np.abs(x))*1.2,0,1);s.rb.set(C,D/np.linalg.norm(D,axis=1)[:,None],0,2.1,D0=1.85,size=ed+1e-4,wob=.03,t=t)
        a=np.clip(t-s.t0,0,None);q=1-np.exp(-1.9*a);p0=s.h2-d*.8;j=s.h2+d*2.4+s.dl*V3(.25,.12,.25);P=((1-q)**2)[:,None]*p0+(2*q*(1-q))[:,None]*j+(q*q)[:,None]*s.tg;P=P+np.stack([np.sin(1.9*t+s.phl),0*a,np.cos(1.6*t+s.phl*2)],1)*(.16*q)[:,None];D=s.dl+np.stack([np.sin(2.6*t+s.phl),np.cos(2.2*t+s.phl),np.sin(2*t+s.phl*2)],1)*.9;s.lk.set(P,D/np.linalg.norm(D,axis=1)[:,None],0,2.1,D0=1.85,size=np.clip(a*7,0,1)*.92*leak+1e-4,wob=.04,t=t)
def B_():                                               # through the other side
    s=Vein()
    def fr(t):
        tip=lerp(-2.6,4.55,S(1.45,2.42,t))+.55*S(2.40,2.62,t)+4.4*snap(2.64,2.92,t);pr=.95*S(2.36,2.62,t)*(1-snap(2.64,2.78,t));h2=S(2.62,2.68,t);s.set(t,tip,pr,(1.,h2));k=max(t-2.64,0);j=.30*math.exp(-9*k)*math.sin(56*t)*(t>2.64);u=S(1.5,3.8,t);look(lerp((-7.5,-34,7.5),(3.2,-27.5,-1.0),u)+V3(j,0,j),lerp((-1.2,0,1.6),(2.7,0,-2.0),u),50,t,.004,roll=lerp(-.14,.06,u))
    return fr
def C_():                                               # a second hole
    s=Vein();rg=lathe('rg',[(1.25+.12*math.cos(q),.12*math.sin(q)) for q in np.linspace(0,TAU,17)],mat('gring',(1.,.66,.12),.2,metal=.8,emit=(1,.50,.03),es=.6),96)
    def fr(t):
        tip=9.0-26*S(3.66,4.22,t)**1.3;s.set(t,tip,0,(1.,1.),stain=1.6*S(4.35,5.2,t));z=spring(4.42,t,.35,15);show(t>4.42,rg);place(rg,s.h2+V3(0,-1.4,0),(0,-1,0));rg.matrix_world=rg.matrix_world@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Scale(max(z*(1+.05*math.sin(10*t))+1.3*(1-min(z,1)),1e-3),4)
        u=S(3.6,5.2,t);look(lerp((-1.5,-29,5.5),(1.2,-17,-6.5),u),lerp((1.6,0,-.4),(s.h2[0]-.2,0,s.h2[2]+.2),S(3.6,4.5,t)),50,t,.004,roll=lerp(.05,-.10,u))
    return fr
def D_():                                               # blood leaks into the tissue
    s=Vein()
    def fr(t):
        s.set(t,-20,0,(1.,1.),stain=1.5+5.2*S(5.0,7.3,t));u=S(5.0,7.3,t);look(lerp((8.5,-17,-11.5),(1.0,-25.5,-9.5),u),lerp((4.3,0,-5.0),(4.4,0,-6.6),u),50,t,.005,roll=lerp(.13,-.05,u))
    return fr
def E_():                                               # blown vein: the skin swells and turns purple
    s=Vein(True)
    def fr(t):
        k=S(7.1,8.7,t);s.set(t,-20,0,(1.,1.),stain=6.7+5.2*k,bulge=.25+.95*k+.05*math.sin(7*t),purple=S(7.4,8.9,t));u=S(7.0,9.1,t);look(lerp((2.0,-35,3.),(-5.5,-43,27.),u),lerp((3.2,0,-3.4),(1.2,1.5,1.6),u),50,t,.004,roll=lerp(-.05,.05,u))
    return fr
def strip(a,L=8.4,w=2.3,c=(.2,-2.6),n=220,k=40):
    """a plaster stuck across the arm. set(p): peeled length from the right end; fl: how far it has flown off"""
    u=np.linspace(0,L,n);v=np.linspace(-.5,.5,k);U,V=np.meshgrid(u,v,indexing='ij');X=c[0]-L/2+U;Z=c[1]+w*V;from scipy.interpolate import griddata
    ok=a.fr>.12;I=griddata(np.c_[a.X[ok][::7],a.Z[ok][::7]],a.P[ok][::7,1],(X[::4,::4],Z[::4,::4]),'linear');from scipy.ndimage import zoom
    Yb=np.array([[I[i,j] for j in range(I.shape[1])] for i in range(I.shape[0])]);Yb=np.where(np.isnan(Yb),0,Yb);Yb=zoom(Yb,(n/Yb.shape[0],k/Yb.shape[1]),order=1)[:n,:k]
    cor=sm(0,.5,np.minimum(U,L-U)+.55-1.15*np.abs(V)*0);pad=np.exp(-((U-L/2)/1.15)**6-(V/.42)**8);dots=(vnoise(U*3.1+7,V*w*3.1+7,3)>.80)*(1-pad);C=mix(np.broadcast_to(V3(.88,.60,.40),U.shape+(3,)),[.66,.40,.24],dots*.5);Cb=mix(np.broadcast_to(V3(.93,.90,.84),U.shape+(3,)),[.96,.96,.94],pad);bl=np.exp(-((U-L/2)/.42)**2-(V/.17)**2);Cb=mix(Cb,[.42,.01,.02],np.clip(bl*1.5,0,1));F=gridfaces(n,k);m=mat('plaster',rough=.6,coat=.1,bump=.25,bscale=30,bdist=.02,attr=True);rnd=.5-np.abs(V)
    edge=np.clip(np.minimum(U,L-U)/(w/2),0,1);half=np.sqrt(np.clip(1-(1-edge)**2,0,1));Zr=c[1]+w*V*np.maximum(half,.02)
    def set(p,fl=0.,t=0.):
        sp=L-p;q=np.maximum(U-sp,0);rho=1.15;th=np.minimum(q/rho,2.7);ext=q-th*rho;dx=rho*np.sin(th)+ext*np.cos(th);dy=rho*(1-np.cos(th))+ext*np.sin(th);i=np.clip((np.minimum(U,sp)/L*(n-1)).astype(int),0,n-1);yb=np.take_along_axis(Yb,i,0);x=c[0]-L/2+np.minimum(U,sp)+dx;y=yb-.36-.16*pad*(U<sp)-dy;z=Zr;P=np.stack([x,y,z],-1);N=np.stack([-np.sin(th)*0,0*x-1,0*z],-1)
        Q=P.reshape(-1,3)
        if fl>0: ce=Q.mean(0);R=np.array(Matrix.Rotation(1.7*fl,3,Vector((.3,.5,1)).normalized()));Q=(Q-ce)@R.T+ce+V3(-9*fl,-7*fl,8*fl-2*fl*fl)
        o=mesh('pl_t',Q,F,m,C);nn=np.cross(np.gradient(Q.reshape(n,k,3),axis=0),np.gradient(Q.reshape(n,k,3),axis=1));nn/=np.linalg.norm(nn,axis=-1)[...,None]+1e-9;s_=np.sign(nn[0,k//2,1]) or 1;o2=mesh('pl_b',Q+(nn*(.05*s_)).reshape(-1,3),F,m,Cb);show(fl<1.6,o,o2)
    return set
def F_():                                               # the next day: the plaster comes off
    armlights();a=Arm();st=strip(a);e=np.exp(-((a.X-BX[0])/2.4)**2-((a.Z-BX[1])/3)**2);r=np.hypot(a.X-BX[0],a.Z-BX[1]);C=mix(a.bruise(BX,3.7,1.,0.),[.30,.01,.02],np.exp(-(r/.13)**2)*.9);a.set(.20*e,C)
    def fr(t):
        st(8.4*S(9.30,9.86,t)+.35*S(9.05,9.2,t),max(t-9.80,0)*2.1,t);u=S(8.9,11.4,t);look(lerp((-5.5,-26,3.5),(2.6,-16.5,-5.2),u),lerp((.3,-3,-2.2),(.3,-3,-2.5),u),50,t,.005,roll=lerp(.12,-.07,u))
    return fr
def tissue(g=0.,y=0.):
    world(top=(.36,.07,.07),low=(.12,.015,.02),k=.95);light((-5,-9,8),(0,0,0),760,4);light((7,-6,-1),(0,0,0),360,4,(1,.88,.78));light((0,3.4,9),(0,1,0),300,4,(.8,.9,1));light((-3,-5,-8),(0,0,0),170,4);wallback();strands('str',26,4)
def G_():                                               # a cleanup cell eats the blood cells
    tissue();r=np.random.default_rng(4);n=34;C0=np.stack([r.uniform(-3.6,3.6,n),r.uniform(-1.2,2.2,n),r.uniform(-6.6,6.6,n)],1);C0[:3]=[(1.75,-1.1,1.9),(-1.55,-1.2,2.5),(1.35,-1.3,-2.6)];tt=np.array([12.55,13.15,13.65]);far=np.linalg.norm(C0[3:]-V3(0,-.4,-.3),axis=1)<2.6;C0[3:][far]+=nrm(V3(.2,0,1))*V3(0,0,1)*4.5;dr=r.normal(size=(n,3));ph=r.uniform(0,6,n);rb=RBC(n);m=CELLM('mac');ce=Cells('oth',5,CELLM(),4,5,nr=.55,lobes=1,**WBC);oc=np.array([(-3.0,2.2,4.6),(3.2,2.4,5.2),(3.1,2.0,-4.6),(-3.1,2.3,-5.2),(-2.9,1.6,-1.8)]);r0=np.array([1.15,1.0,1.25,1.05,.95])
    def fr(t):
        W=.10*np.stack([np.sin(1.4*t+ph),np.cos(1.1*t+ph),np.sin(1.2*t+ph*2)],1);P=C0+W;sz=np.ones(n);c=V3(.10*math.sin(1.3*t)+.15,-.2,lerp(-1.6,-.1,S(11.1,12.6,t))+.08*math.sin(2*t));reach=[];
        for i in range(3):
            g=S(tt[i]-.62,tt[i]-.08,t);b=S(tt[i]-.02,tt[i]+.42,t);P[i]=lerp(P[i],c+V3(.1*(1-2*(i%2)),-.55,.2),b);sz[i]=1-.98*S(tt[i]+.16,tt[i]+.44,t);reach.append((g*(1-S(tt[i]+.12,tt[i]+.5,t)),b,C0[i]+W[i]))
        swl=sum(.07*math.exp(-3*max(t-x-.3,0))*(t>x+.3) for x in tt)
        def f(Q):
            x,y,z=Q;d=ell(Q,c,(1.62+swl,1.35+swl,1.75+swl))
            for j,(aj,lj) in enumerate(((.35,.9),(1.5,.35),(2.35,1.05),(3.35,.55),(4.15,1.0),(5.05,.45),(5.75,.8))): an=aj+.16*math.sin(1.5*t+j);l=lj*(.75+.35*math.sin(2.1*t+j*2.1));bn=an+.35*math.sin(1.3*t+j*1.7);m1=(c[0]+1.75*math.cos(an),c[1]-.1+.25*math.sin(j*2.),c[2]+1.85*math.sin(an));d=smin(d,seg(Q,(c[0]+.8*math.cos(an),c[1],c[2]+.9*math.sin(an)),m1,.85,.42),.55);d=smin(d,seg(Q,m1,(m1[0]+l*math.cos(bn),m1[1]-.1,m1[2]+l*math.sin(bn)),.40,.20),.30)
            for g,b,p in reach:
                if g<=.01: continue
                q=lerp(p,c+V3(0,-.5,0),b);v=nrm(q-c);s_=nrm(np.cross(v,V3(0,1,0)));
                for sg in(-1,1): m1=lerp(c,q,.55)+s_*sg*.62*g;e=lerp(c,q,.55+.62*g)+s_*sg*(.78-.42*b)*1.0;d=smin(d,seg(Q,c,m1,.75,.52),.4);d=smin(d,seg(Q,m1,lerp(m1,e,g),.50,.30),.25)
            return d+.13*np.sin(2.1*x+1.3*t)*np.sin(2.0*z+t)+.07*np.sin(3.9*y+2*x+1.6*t)+.045*np.sin(5.1*x-1.1*t)*np.sin(4.7*z+1.7)
        v,fc=iso(f,(-4.2,-2.6,-4.6),(4.2,1.9,4.8),.075);q=sm(.62,.52,np.hypot((v[:,0]-c[0]+.35)/1.15,v[:,2]-c[2]+.30))*(v[:,1]<c[1]);blob('eater',v,fc,m,mix(mix(np.broadcast_to(V3(.42,.54,.86),(len(v),3)),[.66,.74,.95],n3(v+5,1.6,4)),WBC['nuc'],q));D=dr+.8*np.stack([np.sin(t+ph),np.cos(.8*t+ph),np.sin(1.2*t+ph)],1);rb.set(P,D/np.linalg.norm(D,axis=1)[:,None],0,2.1,D0=1.55,size=sz,wob=.03,t=t);ce.set(oc+.15*np.stack([np.sin(t+oc[:,2]),0*r0,np.cos(1.2*t+oc[:,0])],1),r0,None,t,.45,1.7,.7)
        u=S(11.1,14.1,t);look(lerp((2.6,-17.5,-3.2),(-1.6,-12.8,1.6),u),lerp((.1,0,-.4),(0,0,.1),u),50,t,.005,roll=lerp(-.10,.08,u))
    return fr
def H_():                                               # inside the cell: red, green, yellow
    world(top=(.20,.10,.30),low=(.035,.02,.08),k=.9);light((-6,-10,9),(0,0,0),900,5);light((8,-7,-2),(0,0,0),420,5,(1,.9,.8));light((0,8,6),(0,0,0),900,5,(.75,.85,1));wallback((.26,.12,.36),6.,1.2,name='bk2',dark=.45);r=np.random.default_rng(11);n=9;C0=np.array([(-1.25,-1.2,2.35),(1.35,-1.0,2.05),(.05,-1.6,.65),(-1.75,-.9,-.15),(1.75,-1.1,-.55),(-.55,-1.4,-1.75),(1.0,-1.2,-2.5),(-1.7,-.7,-2.75),(.2,-.9,3.75)]);dr=r.normal(size=(n,3));dr[:,1]-=1.2;ph=r.uniform(0,6,n);rb=RBC(n);v0,f0=ico(6);mm=glow('mem',(.50,.72,1.),1.,.85,edge=-1.35);vac=Swarm('vac',n,glow('vacm',(.85,.90,1.),1.,.55,edge=-2.2),sub=4);nu=ball('nuc',(1.0,1.5,.4),1.5,mat('nucm',WBC['nuc'],.35,coat=.5,bump=.4,bscale=3,bdist=.1),5,.35,2,1.3);nb=90;fr_=Swarm('frag',nb,mat('fragm',rough=.2,coat=.9,attr=True),sub=2,col=True);own=r.integers(0,n,nb);fd=r.normal(size=(nb,3));fd/=np.linalg.norm(fd,axis=1)[:,None];fs=r.uniform(.07,.20,nb)
    def fr(t):
        s_=v0*V3(3.35,2.5,5.2)*(1+.20*(n3(v0+V3(0,.12*t,.10*t)+4,1.5,3)-.47))[:,None];o=mesh('memb',s_,f0,mm);o.visible_shadow=False;P=C0+.12*np.stack([np.sin(1.5*t+ph),np.cos(1.2*t+ph),np.sin(1.3*t+ph*2)],1);dl=.05*np.arange(n);G=np.array([S(14.30+x,14.75+x,t) for x in dl]);Y=np.array([S(15.02+x,15.45+x,t) for x in dl]);br=np.array([S(14.2+x,15.3+x,t) for x in dl]);col=V3(.13,.62,.10)*(1-Y)[:,None]+np.asarray(YEL)*Y[:,None];D=dr+.7*np.stack([np.sin(t+ph),np.cos(.8*t+ph),np.sin(1.2*t+ph)],1);rb.set(P,D/np.linalg.norm(D,axis=1)[:,None],0,2.1,D0=1.70,size=1-.42*br,wob=.04+.20*br,t=t,col=col,ck=np.maximum(G,Y));vac.set(P,1.16+.03*np.sin(3*t+ph))
        a=br[own];fr_.set(P[own]+fd*(.30+.62*a)[:,None]+.04*np.sin(3*t+own)[:,None],fs*a**.7+1e-5,None,(V3(.60,.02,.02)*(1-G[own])[:,None]+V3(.16,.70,.10)*G[own][:,None])*(1-Y[own])[:,None]+np.asarray(YEL)*Y[own][:,None]);u=S(13.8,16.1,t);look(lerp((-2.2,-16.5,2.8),(1.6,-13.2,-.6),u),lerp((0,0,.3),(0,0,.0),u),50,t,.005,roll=lerp(.10,-.08,u))
    return fr
def I_():                                               # the bruise changes colour
    armlights();a=Arm();e=np.exp(-((a.X-BX[0])/2.4)**2-((a.Z-BX[1])/3)**2);r=np.hypot(a.X-BX[0],a.Z-BX[1])
    def fr(t):
        st=S(16.78,17.35,t)+S(17.85,18.6,t);k=1-.18*S(18.3,19.3,t);C=mix(a.bruise(BX,3.8+.25*st,k,st),[.34,.02,.02],np.exp(-(r/.11)**2)*.8*(1-st/2));a.set((.20-.09*st+.012*math.sin(5*t))*e,C);q=S(15.8,19.4,t);an=lerp(-.38,.34,q);look(V3(18.5*math.sin(an),-18.5*math.cos(an),lerp(1.5,-5.0,q)),(.2,-2.2,-2.6),50,t,.005,roll=lerp(-.10,.10,q))
    return fr
# ---------- see-through body: the yellow travels to the gut ----------
def smooth(P,n=90,it=6):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,d[-1],n);Q=np.stack([np.interp(u,d,P[:,i]) for i in range(3)],1)
    for _ in range(it*3):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    return Q
class Body:
    def __init__(s):
        world(top=(.035,.16,.34),low=(.006,.02,.07),k=.75,soft=.75);light((-8,-14,12),(0,0,3),2300,6);light((9,-10,2),(0,0,3),800,7,(1,.9,.8));light((0,9,9),(0,0,3),1800,6,(.6,.8,1));h=Human('male','hb');P={};P['upperarm01.R']=((0,1,0),14);P['upperarm01.L']=((0,1,0),-14);o,mv=h.build('hb',[f for f,g in zip(h.F,h.G) if g=='body'],glow('hbm',(.22,.62,1.),1.05,.80,edge=-1.7),None,2);v=h.pose(P);mv(v);o.visible_shadow=False;M=h.M;J=lambda b:(np.array(M[b])@np.r_[h.head[b],1])[:3]
        org=lambda n_,f,lo,hi,m:blob(n_,*iso(f,lo,hi,.035),m);LV=mat('liver',(.42,.075,.045),.22,coat=.9,bump=.15,bscale=6,bdist=.02)
        org('liver',lambda Q:smax(smin(ell(Q,(-.62,-.42,3.12),(.92,.62,.66)),ell(Q,(.22,-.52,3.28),(.72,.42,.36)),.25),-(Q[2]-(2.62+.30*(Q[0]+.9))),.10),(-1.8,-1.3,2.2),(1.2,.5,4.0),LV);org('gb',lambda Q:ell(Q,(-.62,-.86,2.62),(.15,.15,.27)),(-.9,-1.2,2.2),(-.3,-.5,3.),mat('gb',(.20,.42,.06),.2,coat=.9))
        org('sto',lambda Q:smin(ell(Q,(.62,-.42,2.98),(.46,.38,.55)),seg(Q,(.55,-.45,2.7),(.02,-.55,2.42),.30,.13),.2),(-.3,-1.1,2.),(1.3,.2,3.8),mat('sto',(.86,.42,.36),.28,coat=.7,bump=.2,bscale=8,bdist=.02))
        G=mat('gut',(.88,.44,.38),.26,coat=.8,bump=.25,bscale=11,bdist=.02);s.si=[(-.05,-.55,2.42),(-.42,-.50,2.36),(-.50,-.42,2.06),(-.20,-.40,1.92)];row=0
        for k,z in enumerate(np.linspace(1.98,.92,6)):
            xs=np.linspace(-.60,.60,7)*(1 if k%2==0 else -1);s.si+=[(x,-.62-.14*math.sin(i*2.1+k),z+.07*math.sin(i*1.9+k*2)) for i,x in enumerate(xs)]
        s.si+=[(-.72,-.55,.80)];s.si=smooth(s.si,420,2);tubes('smallg',[s.si],[.125+.012*np.sin(np.linspace(0,150,420))],G,16);co=smooth([(-.92,-.5,.62),(-.96,-.5,1.3),(-.98,-.45,2.02),(-.80,-.55,2.24),(0,-.72,2.10),(.80,-.55,2.28),(.98,-.42,2.1),(1.0,-.42,1.3),(.92,-.42,.72),(.55,-.40,.42),(.12,-.25,.56),(.0,.05,.34),(0,.12,-.05)],300,3);s.co=co;tubes('colon',[co],[(.205+.035*np.abs(np.sin(np.linspace(0,62,300)))**.6)],mat('colon',(.80,.36,.32),.28,coat=.7,bump=.2,bscale=9,bdist=.02),18)
        el=J('lowerarm01.R');sh=J('upperarm01.R');s.el=el;he=V3(.12,-.35,4.55);s.path=smooth([el+V3(-.05,-.25,-.3),el+V3(.12,-.22,.35),lerp(el,sh,.6)+V3(0,-.22,0),sh+V3(.15,-.1,.1),(-1.0,-.35,5.75),(-.25,-.45,5.55),he+V3(-.12,0,.35),he,(-.05,-.30,3.9),(-.45,-.62,3.35),(-.62,-.78,3.0),(-.45,-.85,2.72),(-.35,-.72,2.45)],220,2);s.full=np.concatenate([s.path,s.si[18:]]);tubes('vp',[s.path[:185]],[np.full(185,.055)],glow('vpm',(.45,.25,.95),1.1,.7),12);bpy.data.objects['vp'].visible_shadow=False
        hs=blob('heart',*iso(lambda Q:smin(ell(Q,(.16,-.40,4.52),(.40,.34,.46)),ell(Q,(.02,-.42,4.86),(.30,.26,.24)),.2),(-.6,-1.,3.8),(.9,.2,5.4),.035),mat('heart',(.62,.05,.05),.25,coat=.9));n=s.n=130;r=np.random.default_rng(7);s.of=np.sort(r.uniform(0,1,n));s.jt=r.normal(0,.035,(n,3));s.sz=r.uniform(.045,.075,n);s.yl=Swarm('yel',n,mat('yelm',YEL,.2,coat=.8,emit=(1.,.62,.02),es=1.5),sub=2);s.sp=ball('bru',(0,0,0),.30,glow('bruise',(.95,.62,.05),1.2,.8,edge=1.3),4);s.sp.visible_shadow=False;put(s.sp,tuple(el+V3(.02,-.38,0)))
        a=np.linspace(0,1,len(s.full));d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.full,axis=0),axis=1))];s.d=d/d[-1];s.pq=s.d[len(s.path)-1]
    def flow(s,h,spread,t):
        """head of the stream at h (0..1 along the way), tail length spread"""
        u=h-s.of*spread;ok=(u>0)&(u<1);u=np.clip(u,0,1);P=np.stack([np.interp(u,s.d,s.full[:,i]) for i in range(3)],1)+s.jt;P[:,1]-=.13*(u>s.pq);s.yl.set(P,s.sz*np.where(ok,1+.2*np.sin(9*t+s.of*40),0)+1e-5);b=1+.12*math.sin(8*t);s.sp.scale=(b,b,b)
def J_():                                               # the yellow travels through the blood
    s=Body()
    def fr(t):
        h=lerp(.02,s.pq*.97,S(19.35,21.55,t)**.9);s.flow(h,.16+.10*S(19.6,21,t),t);i=np.interp(max(h-.05,0),s.d,np.arange(len(s.d)));c=s.full[int(i)];u=S(19.2,20.9,t);w=S(20.5,21.7,t);look(lerp(lerp(s.el+V3(-1.6,-7.5,.2),(-1.2,-13.5,4.9),u),(-.6,-10.5,3.7),w),lerp(lerp(s.el+V3(0,0,-.1),(-1.0,0,4.2),u),(-.3,0,3.3),w),50,t,.005,roll=lerp(-.12,.05,u))
    return fr
def K_():                                               # and ends up in the gut
    s=Body()
    def fr(t):
        h=lerp(s.pq*.90,.985,S(21.55,23.35,t));s.flow(h,.40,t);u=S(21.5,23.4,t);look(lerp((-1.7,-8.6,3.5),(.7,-6.4,1.7),u),lerp((-.35,0,2.75),(0,0,1.45),u),50,t,.005,roll=lerp(.09,-.07,u))
    return fr
def L_():                                               # what makes it brown
    world(top=(.16,.62,.80),low=(.03,.38,.62));light((-9,-14,14),(0,0,2),2500,6);light((10,-9,5),(0,0,2),900,7,(1,.9,.8));light((2,10,12),(0,0,2),2000,6,(.85,.93,1));pd=lathe('ped',[(0,0),(3.7,0),(3.85,-.12),(3.85,-.8),(3.5,-1.05),(3.3,-9),(0,-9)],mat('ped',(.86,.87,.90),.18,coat=.9),96);n=420;u=np.linspace(0,1,n);a=u*TAU*3.35;R=2.05*(1-u)**.86;hz=.92+3.55*u**1.05;tr=1.02*(1-u)**.62+.05;P=np.stack([R*np.cos(a),R*np.sin(a),hz],1);P[-40:]+=np.stack([.55*np.linspace(0,1,40)**2,0*u[:40],.10*np.linspace(0,1,40)],1);m=mat('pm',rough=.30,coat=.75,bump=.22,bscale=3.2,bdist=.05,attr=True);dr=ball('dr',(0,0,0),.42,mat('yd',YEL,.12,coat=1.,emit=(1.,.6,.02),es=.5),4);ey=[ball('ey%d'%i,(0,0,0),.47,mat('eyw',(.93,.93,.92),.12,coat=1.),4) for i in range(2)];pu=[ball('pu%d'%i,(0,0,0),.22,mat('pup',(.01,.01,.012),.1,coat=1.),4) for i in range(2)];r=np.random.default_rng(2);ns=26;sk=Swarm('spk',ns,glow('spkm',(1.,.92,.55),2.2,1.),sub=1);sd=r.normal(size=(ns,3))*V3(1,.35,1);sd/=np.linalg.norm(sd,axis=1)[:,None];sd[:,1]-=.4;ss=r.uniform(.05,.13,ns)
    def fr(t):
        t1=24.02;y=lerp(12.5,4.75,min(max((t-23.45)/(t1-23.45),0),1)**2);put(dr,(.45,0,y),(0,0,0),(1,1,1.25));show(t<t1,dr);k=t-t1;b=.16*math.exp(-4.2*max(k,0))*math.sin(17*k)*(k>0);sq=1-b;fz=lerp(5.4,-.6,S(24.05,24.95,t));Q=P.copy();Q[:,2]*=sq;Q[:,:2]*=1+b*.55;Q[:,0]+=.05*math.sin(3*t)*u**2;fr0=np.tile(V3(.80,.74,.62),(n,1));q=sm(fz-.35,fz+.35,P[:,2]);gl=np.exp(-((P[:,2]-fz)/.45)**2);C=mix(fr0,[.27,.105,.030],q);C=mix(C,[.98,.66,.06],gl*.9*(24.0<t<25.1));tubes('poo',[Q],[tr*(1+b*.3)],m,56,[C])
        bl=max(1-abs(t-25.35)/.07,.0) if abs(t-25.35)<.07 else 0
        for i,(e,p) in enumerate(zip(ey,pu)): sg=-1 if i==0 else 1;c=V3(sg*.58,-1.98-.0*i,2.55*sq);z=S(24.55,24.8,t);gx=.16*math.sin(3*(t-24.6));put(e,c,(0,0,0),(z+1e-3,.7*z+1e-3,(z+1e-3)*(1-.92*bl)));put(p,c+V3(gx,-.30,.05-.25*(1-S(24.6,25.0,t))*0),(0,0,0),(z+1e-3,.6*z+1e-3,(z+1e-3)*(1-.92*bl)))
        a_=max(t-24.95,0);sk.set(V3(0,0,2.7)+sd*(2.4+4.5*(1-math.exp(-3*a_)))+V3(0,0,-1.2*a_*a_),ss*(0<a_<1.1)*math.exp(-1.2*a_)*(1+.5*np.sin(20*t+np.arange(ns)))+1e-5);v=S(23.2,25.7,t);look(lerp((-4.2,-23,8.2),(2.4,-15.5,5.0),v),lerp((0,0,4.4),(0,0,2.35),S(23.5,24.4,t)),50,t,.005,roll=lerp(-.08,.05,v))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.9,27.88,29.4,follow.finger(name='fo',glove=(.06,.36,.62)),top=(.62,.34,.80),low=(.20,.10,.42))
    run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_,Z=Z_),CUT+[29.4],exposure=-.05)
