"""Bathroom, a man with a belly, fat cells and molecules for the weight reel. Room: 1 unit = 10 cm, floor at z=0, the man stands at the origin and faces -y."""
from people import *
from props import *
X=(1,0,0);Z=(0,0,1);Y=(0,1,0);BACK=dict(top=(.10,.50,.62),low=(.03,.28,.40));OIL=(.98,.62,.06)
def bx(n,x,y,z,m,b=.05,rz=0.):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);put(o,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),(0,0,rz));return o
def tiles(name,m,u0,u1,v0,v1,s,place_):
    """a wall or floor of square tiles with grooves"""
    U,V=np.meshgrid(np.arange(u0,u1+.01,s/10),np.arange(v0,v1+.01,s/10),indexing='ij');g=np.minimum(np.abs((U/s)%1-.5),np.abs((V/s)%1-.5));g=np.minimum(.5-np.abs((U/s)%1-.5),.5-np.abs((V/s)%1-.5));k=sm(.0,.10,g);r=np.random.default_rng(3).random((200,200));q=r[np.floor(U/s).astype(int)%200,np.floor(V/s).astype(int)%200];C=mix(np.broadcast_to(np.asarray(m[1])*1.,U.shape+(3,)),np.asarray(m[1])*.45,1-k);C=C*(1+.10*(q-.5))[...,None];mesh(name,place_(U,V,-.10*(1-k)),gridfaces(*U.shape),mat(name,rough=.16,coat=.6,attr=True),C.reshape(-1,3))
def bathroom():
    world(k=.50,**BACK);light((-11,-17,24),(0,0,9),3300,6);light((14,-12,13),(0,0,8),800,8,(1,.86,.70));light((3,6.5,21),(0,0,9),900,6,(.75,.88,1))
    tiles('wt',(0,(.035,.30,.36)),-34,34,0,30,2.,lambda u,v,h:np.stack([u,8-h,v],-1));tiles('fl',(0,(.60,.62,.62)),-34,34,-30,8,3.,lambda u,v,h:np.stack([u,v,h],-1));w=mat('porc',(.93,.93,.91),.12,coat=.8);ch=mat('chrome',(.80,.82,.86),.18,metal=.95)
    # toilet at x=-10
    c=V3(-10.5,2.6,0);T=[]
    def f(P):
        x,y,z=P;q=np.clip(z/4.,0,1);d=np.sqrt((x/ (1.05+.85*q**1.6))**2+((y+.7*q)/(1.5+1.05*q**1.6))**2)-1;d=np.maximum(d*1.2,np.abs(z-2.)-2.);hole=np.sqrt((x/1.45)**2+((y+.85)/1.95)**2+((z-4.1)/2.3)**2)-1;return np.maximum(d,-hole*1.2)
    o=sdf('bowl',f,(-2.4,-4,-.2),(2.4,3,4.4),.075,w);T.append(o);a=np.linspace(0,TAU,80);o=tubes('seat',[np.stack([1.62*np.cos(a),-.8+2.15*np.sin(a),0*a+4.16],1)],[np.full(80,.34)],w,14);o.scale=(1,1,.55);o.location[2]=1.87;T.append(o)
    for n,s_,p,b in(('tank',(4.4,1.7,3.8),(0,3.4,6.2),.35),('lidt',(4.7,2.0,.5),(0,3.4,8.3),.2),('ped',(2.2,2.6,3.6),(0,2.6,2.1),.4)):o=rbox(n,s_,b,w);o.location=p;T.append(o)
    o=rbox('lidu',(3.7,.35,4.5),.17,w);o.location=(0,2.2,6.5);o.rotation_euler=(-.12,0,0);T.append(o);o=rbox('flush',(1.,.3,.35),.1,ch);o.location=(-1.3,2.45,7.4);T.append(o)
    g=group('toilet',T);g.location=tuple(c);o=lathe('roll',[(.25,-.55),(.62,-.55),(.62,.55),(.25,.55),(.25,-.55)],mat('rollm',(.95,.95,.94),.9));put(o,(-6.6,7.1,6.2),(0,math.pi/2,0));bx('rh',(-7.4,-5.8),(7.2,8),(6.1,6.3),ch,.05)
    # window, shelf, plant, towel
    bx('wf',(3.2,10.8),(7.6,8),(11.6,20.4),w,.15);bx('wg',(3.7,10.3),(7.45,7.6),(12.1,19.9),glow('sky',(.40,.72,.96),.95),.0);bx('wb',(6.85,7.15),(7.3,7.5),(12.1,19.9),w,.03);bx('tb',(5.,11.),(7.1,7.3),(9.4,9.6),ch,.08);o=bx('tw',(5.8,9.4),(6.8,7.4),(5.2,9.75),mat('towel',(.93,.30,.22),.95,bump=.6,bscale=9,bdist=.05),.2)
def scale_():
    m=mat('scw',(.90,.90,.92),.2,coat=.7);bx('sc',(-2.45,2.45),(-3.3,1.0),(0,.42),m,.18);bx('scd',(-.85,.85),(-3.1,-2.4),(.40,.45),mat('scs',(.02,.05,.06),.1,coat=1.),.02);n=np.linspace(0,1,1);return text('num','',1,.01,m) if False else None
class Man:
    """the man; belly: 0 slim, 1 big"""
    def __init__(s,n='hero'):
        s.p=Person(n,sex='male',shirt=(.92,.60,.04),pants=(.10,.20,.42),shoes=(.90,.90,.88),haircol=(.10,.045,.018),sleeve='short',eye=(.05,.17,.27),fineeye=True);h=s.p.h;V=h.V;b=V[h.G_body][:,2].min() if hasattr(h,'G_body') else -8.45;z=V[:,2]-b;x=V[:,0];y=V[:,1];hip=h.head['upperleg01.L'][2]-b;s.zb=hip+1.75;t=sm(2.35,1.75,np.abs(x))*(z>hip-1.6)*(z<hip+6.4)
        yc=float(np.median(y[(np.abs(z-s.zb)<.6)&(np.abs(x)<1.4)]));u=(x/2.2);ang=np.clip(-(y-yc)/.9,-1,1);s.w=t*np.exp(-((z-s.zb)/np.where(z>s.zb,1.95,1.45))**2);s.d=np.stack([.42*x*s.w*sm(1.2,.2,np.abs(z-s.zb)/2),-(1.75*sm(-.55,.75,ang)*np.clip(1-u*u,0,1)**.6)*s.w,-.28*sm(-.2,.8,ang)*s.w],1);s.at=V3(0,0,.42);s.head=s.at+V3(0,-.6,16.3);s.belly=s.at+V3(0,-2.3,s.zb)
    def set(s,t,k=1.,hands=None,at=None,rz=0.,turn=0.,nod=0.,tilt=0.,lean=0.,gaze=(0,-1,0),jaw=0.,grin=0.,wob=0.,**mood):
        P={'neck01':[(Z,turn*.4),(X,nod*.4)],'head':[(Z,turn*.6),(X,nod*.6),(Y,tilt)],'spine05':(X,1+lean+.7*math.sin(2.1*t)),'spine02':(Z,turn*.15),'jaw':(X,jaw),'upperleg01.L':(Y,4.),'upperleg01.R':(Y,-4.)};P,e=s.p.mood(P=P,grin=grin,**mood);d=s.d*(k+.035*math.sin(2.1*t)+wob*.10*math.sin(24*t));s.p.act(P,s.at if at is None else at,rz,hands or {},gaze=gaze,extra=e,warp=lambda v:v+d);H=s.p.Hm;s.mouth=(H@np.r_[s.p.lips,1])[:3];s.fwd=H[:3,:3]@V3(0,-1,0);return s
def rest(q,h,s=1.): return dict(at=h,x=(0,-.15,-1),z=(q,0,.1),pole=(q*.5,1,-.3),curl=(.2,.25,.3,.35),thumb=(.2,.2))
class FatCells:
    """packed fat cells: thin skin, one big drop of oil, the nucleus squeezed flat against the edge; small vessels run between them"""
    def __init__(s,seed=4):
        world(top=(.52,.16,.12),low=(.16,.03,.03),k=.95);light((-9,-14,13),(0,0,0),1800,6);light((12,-10,-3),(0,0,0),800,8,(1,.86,.72));light((0,8,12),(0,2,0),900,7,(1,.8,.6));wallback((.50,.15,.12),y=8.,sx=20,sz=24);r=np.random.default_rng(seed);P=[]
        for j,y in enumerate((0.,2.1,4.3)):
            for a in range(-5,6):
                for b in range(-6,7):P.append((a*2.42+(b%2)*1.21+.5*j,y,b*2.12+.6*j))
        P=np.array(P)+r.normal(0,.16,(len(P),3))*V3(1,.6,1);s.P=P[np.linalg.norm(P*V3(1,0,1),axis=1)>1.2];s.R=r.uniform(1.06,1.30,len(s.P));s.ph=r.uniform(0,6,len(s.P));s.m=mat('oil',OIL,.14,coat=1.,attr=False);s.m2=mat('oilc',rough=.13,coat=1.,attr=True);n=len(s.P);s.C=Cells('fc',n,s.m2,4,seed,body=OIL,nuc=(.42,.10,.42),nr=.0,var=.10);u=r.uniform(0,TAU,n);s.N=np.stack([np.cos(u),0*u-.62,np.sin(u)],1);s.nu=Swarm('fn',n,mat('fnm',(.40,.09,.42),.3,coat=.6),sub=3)
        for i,(p,q,rr,c) in enumerate((((-14,-.2,4.6),(14,-.4,-1.2),.20,(.80,.03,.03)),((-14,1.,-3.6),(14,.3,-6.8),.24,(.80,.03,.03)),((-14,.6,8.4),(14,1.2,6.2),.26,(.20,.14,.55)))):
            w=np.linspace(0,1,80)[:,None];k=lerp(V3(*p),V3(*q),w)+np.stack([0*w[:,0],-.95+.25*np.sin(9*w[:,0]),.55*np.sin(15*w[:,0]+i)],1);tubes('cap%d'%i,[k],[np.full(80,rr)],mat('capm%d'%i,c,.25,coat=.7),12)
        # the hero cell in the middle
        s.h=ball('drop',(0,0,0),(1,1,1),mat('oilh',(1.,.60,.03),.05,coat=1.,trans=.35,ior=1.3),5);s.g=ball('memb',(0,0,0),(1,1,1),glass('membm',(1.,.80,.62),.25,.42),5);s.g.visible_shadow=False;s.hn=ball('hnu',(0,0,0),(1,1,1),mat('fnm',(.40,.09,.42),.3,coat=.6),4)
    def set(s,t,k=1.,pop=0.):
        """k: size of the cells"""
        w=1+.035*np.sin(3*t+s.ph);R=s.R*w*k;P=s.P*(1-.40*(1-k)/.5);s.C.set(P,R,None,t,.10,1.2,.25);s.nu.set(P+s.N*(R*.93)[:,None],np.stack([R*.0+.24,R*.0+.24,R*.0+.24],1)*V3(1,.55,1));b=1.52*k*(1+.05*math.sin(4*t)+pop);sq=.05*math.sin(6*t);D=lambda a:Matrix.Translation((0,-1.6,0))@Matrix.Diagonal((a*(1+sq),a*(1-.5*sq),a*(1-sq),1));s.h.matrix_world=D(b*.90);s.g.matrix_world=D(b);s.hn.matrix_world=Matrix.Translation((.66*b,-1.6-.52*b,-.50*b))@Matrix.Rotation(.7,4,'Y')@Matrix.Diagonal((.30,.16,.17,1))
CC=(1.,.62,.05);OC=(.88,.03,.03);HC=(.95,.95,.97)
class Burn:
    """a fat molecule (three chains) meets oxygen; every carbon leaves as CO2 and the hydrogens leave as water. Colours stay with the atoms: carbon yellow, oxygen red, hydrogen white"""
    def __init__(s):
        world(top=(.10,.42,.58),low=(.02,.16,.30));light((-9,-14,13),(0,0,0),1500,6);light((12,-10,-3),(0,0,0),800,8,(1,.88,.74));light((0,9,10),(0,0,0),900,7,(.7,.85,1));r=np.random.default_rng(6);P=[];s.r=r
        for j in range(3):
            for i in range(13):P.append((-5.2+i*.86,.25*math.sin(i*.7+j),(j-1)*2.35+(.27 if i%2 else -.27)+.12*math.sin(i*.6+j*2)))
        s.C0=np.array(P);n=s.n=len(P);s.i=np.tile(np.arange(13),3);s.t0=12.95+2.55*np.clip((12-s.i)/12+r.normal(0,.05,n),0,1);s.d=r.normal(0,1,(n,3));s.d/=np.linalg.norm(s.d,axis=1)[:,None];s.ph=r.uniform(0,6,n);M=lambda n,c:mat(n,c,.16,coat=1.)
        s.c=Swarm('Cc',n,M('cm',CC),sub=4);s.h=Swarm('Hh',2*n,M('hm',HC),sub=3);s.o=Swarm('Oo',2*n,M('om',OC),sub=3);s.w=Swarm('Ow',n,M('om',OC),sub=3);s.b=tubes('bond',[s.C0[j*13:j*13+13] for j in range(3)],[np.full(13,.15)]*3,M('bm',(.85,.45,.04)),8);s.gl=Swarm('Go',6,M('om',OC),sub=3);x=-6.0
        s.G=np.array([(x-.05,.1,-2.3),(x-.9,.3,-1.2),(x-.05,0,0),(x-.9,-.2,1.2),(x-.05,.1,2.3),(x-1.5,0,0)]);s.S=s.C0+V3(9,0,0)*r.uniform(.6,1.5,n)[:,None]+s.d*V3(2,2.5,4)
    def set(s,t):
        n=s.n;q=np.clip((t-s.t0+.85)/.85,0,1);q=q*q*(3-2*q);a=np.clip(t-s.t0,0,None);wob=.10*np.stack([np.sin(3*t+s.ph),np.cos(2.6*t+s.ph),np.sin(2.3*t+s.ph*2)],1);alive=(a<=0)*1.;al=s.ph+t*5
        co=s.C0+wob*.7+np.stack([1.2*np.sin(s.ph)*a,-1.3*a,3.1*a+1.7*a*a],1);s.c.set(co,np.where(a>0,.46,.44));ax=np.stack([np.cos(al*.6),.5*np.sin(al*.4),np.sin(al*.6)],1);ax/=np.linalg.norm(ax,axis=1)[:,None];mid=lerp(s.S,s.C0,q[:,None])+wob;sep=np.where(a>0,.62,.30)[:,None];sep=.30+(sep-.30)*np.clip(a*8,0,1)[:,None];ce=np.where((a>0)[:,None],co,mid+V3(.0,-.75,0)*(1-0*q)[:,None]);vis=np.clip((t-s.t0+1.6)*4,0,1);s.o.set(np.concatenate([ce+ax*sep,ce-ax*sep]),np.tile(.36*vis,2))
        # water: two hydrogens of every carbon plus one more oxygen
        up=V3(0,.0,1)*np.where(s.i%2,1,-1)[:,None];H1=s.C0+wob*.7+up*.52+V3(0,-.30,0);H2=s.C0+wob*.7+up*.52+V3(0,.32,0);b=np.clip(a*3,0,1)[:,None];wo=s.C0+up*.9+np.stack([1.1*np.cos(s.ph)*a,-1.8*a,-2.6*a-2.2*a*a],1);u=np.stack([np.cos(al*.5),0*al,np.sin(al*.5)],1);v=np.stack([-np.sin(al*.5),0*al-.35,np.cos(al*.5)],1);s.h.set(np.concatenate([lerp(H1,wo+.34*u+.16*v,b),lerp(H2,wo-.34*u+.16*v,b)]),np.full(2*n,.235));s.w.set(wo,.36*np.clip(a*7,0,1))
        k=np.array([1.-S(x-.05,x+.05,t) for x in s.t0]);R=[];
        for j in range(3):R.append(.15*k[j*13:j*13+13]+1e-4)
        tubes('bond',[(s.C0+wob*.7)[j*13:j*13+13] for j in range(3)],R,None,8);f=1-S(15.2,15.7,t);s.gl.set(s.G+.08*np.sin(3*t),np.array([.4,.44,.4,.44,.4,.44])*f+1e-4)
class Breath:
    """CO2 streaming out of the mouth: little yellow-red-red molecules in a soft cloud"""
    def __init__(s,n=260):
        r=np.random.default_rng(9);s.n=n;s.ph=r.uniform(0,1,n);s.d=r.normal(0,1,(n,3))*V3(1,.5,1);s.a=r.uniform(0,6,n);s.c=Swarm('bc',n,mat('bcm',CC,.16,coat=1.),sub=2);s.o=Swarm('bo',2*n,mat('bom',OC,.16,coat=1.),sub=2);s.f=Swarm('fog',60,smoke('fogm',(.86,.93,.97),.10,1.4,.55),*[q for q in ico(3)]);s.f.o.visible_shadow=False;s.fp=r.uniform(0,1,60);s.fd=r.normal(0,1,(60,3))
    def set(s,o,d,t,k,L=9.,sc=1.):
        o=np.asarray(o,float);d=nrm(np.asarray(d,float));u=(s.ph+t*1.25)%1.;w=(.16+1.55*u**1.2)*sc;C=o+d*(L*u**.85)[:,None]+s.d*w[:,None]*.55+V3(0,0,1)*(.8*u*u)[:,None];z=.095*sc*k*np.clip(u*9,0,1)*np.clip((1-u)*4,0,1)*(.7+.9*u);al=s.a+4*t;ax=np.stack([np.cos(al),.3*np.sin(al*.7),np.sin(al)],1);s.c.set(C,z);q=(z*1.35)[:,None]*ax;s.o.set(np.concatenate([C+q,C-q]),np.tile(z*.8,2));show(k>.01,s.c.o,s.o.o,s.f.o)
        u=(s.fp+t*1.1)%1.;s.f.set(o+d*(.55+L*u**.85)[:,None]+s.fd*(.10+.55*u)[:,None]*sc,(.25+1.5*u)*sc*k*np.clip((1-u)*3,0,1)+1e-4)
def bricks():
    """ten one-kilo blocks of fat on a stool"""
    bx('stt',(-2.4,2.4),(-1.5,1.5),(6.4,6.9),mat('stool',(.62,.33,.13),.35,coat=.4),.15)
    for i,(a,b) in enumerate(((-1.9,-1),(1.9,-1),(-1.9,1),(1.9,1))):bx('sl%d'%i,(a-.18,a+.18),(b-.18,b+.18),(0,6.4),mat('stool',(.62,.33,.13),.35,coat=.4),.05)
    m=mat('fatb',(.98,.76,.26),.30,coat=.7,bump=.35,bscale=2.2,bdist=.05);o=[];P=[]
    for r,k in enumerate((4,3,2,1)):
        for j in range(k):b=rbox('br%d'%len(o),(1.06,1.7,.86),.17,m);P.append(V3((j-(k-1)/2)*1.12,0,7.35+r*.90));o.append(b)
    return o,P
