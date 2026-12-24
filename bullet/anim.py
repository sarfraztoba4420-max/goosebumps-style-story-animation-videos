"""Reel: what happens to a bullet that is fired into the air. No gun and no injury is shown. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from trunk.anim import *                                 # people, houses, lamps, trees and the night street of the trunk reel
from props import Puffs,Sparks
from flesh import Block
CUT=[0,1.66,4.20,6.60,8.12,10.42,12.22,14.98,17.60,19.45,22.45,24.55,27.05,29.75]
rot=lambda ax,a:Matrix.Rotation(a,4,ax)
# ---------- things ----------
class Bullet:
    """a copper-jacketed rifle bullet, nose along +z, flat base at z=0, 2.8 long; the slanted grooves come from the barrel. put(matrix)"""
    def __init__(s,name='bul',n=200):
        z=np.r_[np.linspace(0,.05,4),np.linspace(.07,1.45,46),1.45+1.35*np.linspace(.01,1,60)];o=np.clip((z-1.45)/1.35,0,1);r=.39*(1-o**2.1)+.028*o;r=np.where(z<.05,.36+.03*np.sqrt(np.clip(z/.05,0,1)),r);r=r-.030*np.exp(-((z-.78)/.035)**2);th=np.linspace(0,TAU,n,endpoint=False);T,Z=np.meshgrid(th,z,indexing='ij');g=np.abs(((T-.16*Z)/TAU*4)%1-.5)*2;gr=sm(.40,.28,g)*sm(.06,.12,Z)*sm(1.50,1.36,Z);R=r*(1-.050*gr)
        V=np.stack([R*np.cos(T),R*np.sin(T),Z],-1).reshape(-1,3);F=[tuple(f) for f in gridfaces(n,len(z),wrap=True)];k=np.arange(n)*len(z);V=np.concatenate([V,[[0,0,0],[0,0,2.80]]]);F+=[(int(k[(i+1)%n]),int(k[i]),len(V)-2) for i in range(n)]+[(int(k[i])+len(z)-1,int(k[(i+1)%n])+len(z)-1,len(V)-1) for i in range(n)]
        C=np.broadcast_to(V3(.86,.36,.13),(len(V),3)).copy();C[:-2]=mix(C[:-2],[.50,.17,.06],(gr*.75).ravel());C[:-2]=mix(C[:-2],[.40,.13,.05],np.exp(-((Z-.78)/.05)**2).ravel()*.8);s.o=mesh(name,V,F,mat('copper',rough=.20,metal=.92,coat=.45,bump=.06,bscale=14,bdist=.01,attr=True),C);s.b=lathe(name+'b',[(0,-.004),(.335,-.004),(.345,.01)],mat('leadb',(.22,.23,.26),.42,metal=.7,bump=.4,bscale=12,bdist=.02),64);s.o.data.set_sharp_from_angle(angle=.7)
    def put(s,M): s.o.matrix_world=M;s.b.matrix_world=M;return s
    def show(s,on): show(on,s.o,s.b)
def aimz(p,d,spin=0.,k=1.,c=1.2):
    """matrix that puts the bullet's middle at p with the nose towards d"""
    return Matrix.Translation(tuple(p))@Vector(tuple(d)).to_track_quat('Z','Y').to_matrix().to_4x4()@rot('Z',spin)@Matrix.Scale(k,4)@Matrix.Translation((0,0,-c))
class Streaks:
    """air rushing past: thin bright lines that run along -d for ever"""
    def __init__(s,n=70,r=(2.6,9),H=34.,seed=2,a=.38,col=(1,1,1),w=.022): q=np.random.default_rng(seed);s.n=n;s.H=H;an=q.uniform(0,TAU,n);R=q.uniform(*r,n);s.x,s.y=R*np.cos(an),R*np.sin(an);s.z=q.uniform(0,H,n);s.L=q.uniform(.6,2.4,n);s.w=w*q.uniform(.6,1.6,n);v,f=ico(1);s.s=Swarm('strk',n,glow('strkm',col,1.1,a),v,f);s.s.o.visible_shadow=False
    def set(s,run,d=(0,0,1),c=(0,0,0),k=1.):
        d=nrm(V3(*d));M=rotto([d],(0,1,0))[0];z=(s.z-run)%s.H-s.H/2;P=np.stack([z,s.x,s.y],1)@M.T+np.asarray(c);s.s.set(P,np.stack([s.L*k,s.w,s.w],1)+1e-5,np.repeat(M[None],s.n,0));return s
class Town:
    """a town seen from the air, made of many small houses, trees and roads; the ground is at z=0 of the group"""
    def __init__(s,N=13,cell=11.,seed=1,night=False):
        r=np.random.default_rng(seed);s.g=bpy.data.objects.new('town',None);link(s.g);L=N*cell;a=np.linspace(-L*1.6,L*1.6,900);X,Y=np.meshgrid(a,a,indexing='ij');rd=np.minimum(np.abs((X+cell)%(2*cell)-cell),np.abs((Y+cell)%(2*cell)-cell));ln=(rd<.10)*(((X+Y)%3.)<1.6);C=mix(np.broadcast_to(V3(.13,.36,.085),X.shape+(3,)),[.24,.46,.12],fbm(X*.12+90,Y*.12+90,3));C=mix(C,[.15,.16,.18],sm(1.55,1.35,rd));C=mix(C,[.80,.78,.70],ln*1.);C=mix(C,[.42,.41,.40],sm(2.2,2.05,rd)*sm(1.35,1.55,rd));C=C*(.16 if night else 1.)
        P=[];K=[];S_=[];TR=[]
        for i in range(-N,N):
            for j in range(-N,N):
                for u in(-1,1):
                    for v in(-1,1):
                        x,y=2*cell*(i+.5)*.5*2*.5*2/2+u*3.6,cell*2*(j+.5)+v*3.6
                        x=cell*2*(i+.5)+u*3.9;y=cell*2*(j+.5)+v*3.9
                        if max(abs(x),abs(y))>L*1.25:continue
                        if r.random()<.10:TR+=[(x+r.normal(0,1.3),y+r.normal(0,1.3),r.uniform(1.0,1.7)) for _ in range(4)];continue
                        P.append((x+r.normal(0,.3),y+r.normal(0,.3)));S_.append((r.uniform(4.2,5.6),r.uniform(4.0,5.4),r.uniform(2.6,4.4)));K.append(r.integers(0,6));TR+=[(x+r.choice([-1,1])*r.uniform(3.1,3.7),y+r.uniform(-3,3),r.uniform(.7,1.2))]
        P=np.array(P);S_=np.array(S_);K=np.array(K);n=len(P);wall=np.array([(.90,.86,.76),(.92,.70,.46),(.62,.76,.84),(.90,.52,.42),(.95,.93,.90),(.95,.82,.40)])[K]*(.45 if night else 1);roof=np.array([(.52,.13,.07),(.25,.16,.13),(.60,.22,.10),(.18,.22,.30),(.46,.10,.08),(.34,.17,.10)])[r.integers(0,6,n)]*(.45 if night else 1);q=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(0,1.)]);f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];m=mat('twn',rough=.7,attr=True)
        A_=Swarm('tw_h',n,m,q,f,col=True).set(np.c_[P,0*P[:,0]],S_,col=wall);p=np.array([(-.58,-.56,0),(.58,-.56,0),(.58,.56,0),(-.58,.56,0),(-.58,0,.42),(.58,0,.42)]);g=[(0,1,5),(0,5,4),(2,3,4),(2,4,5),(0,4,3),(1,2,5),(0,3,2),(0,2,1)];M=np.where((r.random(n)<.5)[:,None,None],np.eye(3)[None],np.array(Matrix.Rotation(math.pi/2,3,'Z'))[None]);R_=np.where((M[:,0,0]>.5)[:,None],S_,S_[:,[1,0,2]]);B_=Swarm('tw_r',n,m,p,g,col=True).set(np.c_[P,S_[:,2]],R_*[1,1,1.15],M,roof)
        TR=np.array(TR);C_=Swarm('tw_t',len(TR),mat('leaf2',(.05,.30,.07) if not night else (.012,.05,.03),.6,coat=.1),sub=2).set(np.c_[TR[:,:2],TR[:,2]*.95],TR[:,2]);G=mesh('tw_g',np.stack([X,Y,0*X],-1),gridfaces(900,900),mat('twg',rough=.9,attr=True),C)
        for o in(A_.o,B_.o,C_.o,G):o.parent=s.g
    def put(s,loc,k=1.): s.g.matrix_world=Matrix.Translation(tuple(loc))@Matrix.Scale(k,4)
class Clouds:
    """many soft clouds in one mesh"""
    def __init__(s,C,R,seed=3,name='cls',k=5,col=(.70,.76,.86),es=.16):
        r=np.random.default_rng(seed);P=[];Q=[]
        for c,q in zip(C,R):
            for i in range(k): d=r.normal(size=3)*[1.,.8,.34];P.append(np.asarray(c)+d*q*.80);Q.append(q*r.uniform(.45,.85)*np.array([1.15,1.05,.80]))
        s.P=np.array(P);s.Q=np.array(Q);v,f=ico(3);v=v*(1+.20*(n3(v+5,2.2,seed)-.47))[:,None];s.s=Swarm(name,len(P),mat('cl_'+name,col,.95,emit=(.80,.90,1.),es=es),v,f);s.s.o.visible_shadow=False
    def set(s,off=(0,0,0),wrap=None):
        P=s.P+np.asarray(off,float)
        if wrap:z=(P[:,2]-wrap[0])%(wrap[1]-wrap[0])+wrap[0];P[:,2]=z
        s.s.set(P,s.Q);return s
class Fire:
    """one burst of fireworks. set(centre, age, size)"""
    def __init__(s,name,col,seed=1,n=150,col2=None):
        r=np.random.default_rng(seed);d=r.normal(size=(n,3));s.d=d/np.linalg.norm(d,axis=1)[:,None];s.v=r.uniform(.72,1.,n);s.n=n;v,f=ico(1);s.c=np.where((r.random(n)<.4)[:,None],np.asarray(col2 or (1,.95,.8)),np.asarray(col));s.t=5;s.s=Swarm(name,n*s.t,glow('fire',(1,1,1),4.2,1.,attr=True),v,f,col=True);s.s.o.visible_shadow=False;s.w=r.uniform(20,40,n)
    def set(s,c,age,R=10.,life=1.5):
        show(0<age<life,s.s.o)
        if not 0<age<life:return
        P=[];Z=[];M=[];C=[]
        for j in range(s.t):
            a=max(age-.055*j,1e-3);e=1-math.exp(-3.1*a);p=np.asarray(c)+s.d*(s.v*R*e)[:,None]+V3(0,0,-.16*R*a*a);w=s.d*(s.v*R*3.1*math.exp(-3.1*a))[:,None]+V3(0,0,-.32*R*a);l=np.linalg.norm(w,axis=1);k=max(0,1-age/life)**.6*(1-j/s.t)*(.75+.25*np.sin(s.w*age+j));P.append(p);Z.append(np.stack([.016*R*(1+.12*l/R*3),0*l+.0125*R,0*l+.0125*R],1)*k[:,None]+1e-6);M.append(rotto(w));C.append(s.c*(1-.12*j))
        s.s.set(np.concatenate(P),np.concatenate(Z),np.concatenate(M),np.concatenate(C))
def skylights(k=1.): return [light((-24,-34,40),(0,0,0),30000*k,14,(1,.95,.86)),light((30,-24,8),(0,0,0),7000*k,16,(1,.9,.8)),light((4,34,20),(0,0,0),15000*k,14,(.82,.92,1))]
def bluesky(**k): world(top=(.16,.48,.86),low=(.55,.80,.96),**k)
def sunlamp(d,e=3.,col=(1,.95,.86)): return light(tuple(-np.asarray(d,float)*50),(0,0,0),e,.03,col,'SUN')
def trail(P,k=1.,w=.16,name='trl',col=(1.,.62,.12),es=3.,a=.95):
    """glowing line that thins out towards its old end"""
    u=np.linspace(0,1,len(P));o=tubes(name,[P],[w*np.clip(u,0,1)**.7*k+1e-4],glow(name+'m',col,es,a),10);o.visible_shadow=False;return o
# ---------- shots ----------
def A_():                                               # fire a rifle straight up
    bluesky();skylights(.9);sunlamp((.45,.35,-1),2.6);tw=Town();b=Bullet();st=Streaks(60,(2.2,8),30);pf=Puffs('muz',26,3,smoke('smk',(.92,.90,.86),.85,edge=1.1,lit=.55),2.1);sp=Sparks('msp',70,2,(1.,.66,.18),6.,.10)
    def fr(t):
        a=t+.05;g=9+34*a+95*a*a;tw.put((3,8,-g-2.),1.);b.put(aimz((0,0,0),(.03*math.sin(9*t),.02,1),38*t,1.55));st.set(-60*t,(0,0,1),k=1.+t);pf.set((0,0,-g+8.),a+.07,(0,0,2.2),3.4,1.1,1.);sp.set((0,0,-g+8.5),(0,0,1),a+.02,26,10,.5,.75);j=shake(t,((-.03,1.),),.45);u=S(0,1.66,t);look(lerp((1.5,-5.4,8.0),(-3.2,-7.8,7.2),u)+V3(j,0,j),lerp((0,0,-.6),(.1,0,-1.0),u),lerp(38,44,u),t,.004,roll=lerp(-.16,.10,u))
    return fr
def balloon():
    """hot-air balloon with stripes"""
    a=np.linspace(-1.25,math.pi/2,60);p=np.stack([np.cos(a)*7.2*np.where(a<0,(1-.10*a*a),1),7.6*np.sin(a)],1);p=np.r_[[[1.55,-9.2]],p[6:]];nt=192;th=np.linspace(0,TAU,nt,endpoint=False);pal=np.array([(.92,.10,.05),(.98,.72,.04),(.05,.45,.80),(.95,.93,.88)]);k=(np.floor(th/TAU*16).astype(int))%4;C=np.repeat(pal[k][:,None],len(p),1);bul=1+.035*np.abs(np.sin(th*8));v=np.stack([(np.cos(th)*bul)[:,None]*p[:,0],(np.sin(th)*bul)[:,None]*p[:,0],np.ones((nt,1))*p[:,1]],-1);o=mesh('bal',v,gridfaces(nt,len(p),wrap=True),mat('balm',rough=.45,coat=.4,attr=True),C);w=rbox('bask',(2.3,2.3,1.9),.25,mat('wick',(.42,.20,.07),.8,bump=.9,bscale=8,bdist=.06));w.location=(0,0,-12.6);r=tubes('rop',[np.stack([np.linspace(x*1.5,x*1.05,6),np.linspace(y*1.5,y*1.05,6),np.linspace(-9.1,-11.7,6)],1)*[.72,.72,1] for x in(-1,1) for y in(-1,1)],[np.full(6,.06)]*4,mat('ropm',(.2,.12,.06),.8),8);return group('balg',[o,w,r])
def B_():                                               # it climbs more than a mile and a half
    bluesky();skylights(1.);b=Bullet();st=Streaks(80,(2.4,9),36,seed=5);r=np.random.default_rng(4);n=17;C=np.stack([r.uniform(6,17,n)*r.choice([-1,1],n),r.uniform(6,46,n),r.uniform(-50,50,n)],1);cl=Clouds(C,r.uniform(3.5,6.5,n));g=balloon();tr=np.linspace(0,1,40)
    def fr(t):
        a=t-1.66;b.put(aimz((0,0,0),(.03*math.sin(7*t),.02,1),36*t,1.35));st.set(-52*t);cl.set((0,0,-52*a+10*a*a),(-50,50));g.matrix_world=Matrix.Translation((6.2,17,30-31*a))@rot('Z',.5*t);trail(np.stack([0*tr,0*tr,-22*(1-tr)-1.3],1),1,.20,col=(1.,.86,.60),es=1.3,a=.50);u=S(1.66,4.2,t);an=lerp(-.55,.30,u);look((9.6*math.sin(an),-9.6*math.cos(an),lerp(-6.2,-2.6,u)),(0,0,.4),40,t,.006,roll=lerp(.16,-.06,u))
    return fr
def seaofclouds(seed=5,n=95,z=-11.):
    r=np.random.default_rng(seed);C=np.stack([r.uniform(-75,75,n),r.uniform(-10,150,n),z+r.normal(0,1.2,n)],1);return Clouds(C,r.uniform(6,11,n)*(1+.004*np.clip(C[:,1],0,99)),seed,'sea',5,es=.10)
def C_():                                               # for one moment it stops
    world(top=(.02,.07,.30),low=(.42,.70,.95),cy=1.25,soft=1.15);light((-14,-16,14),(0,0,0),5200,6,(1,.92,.80));light((14,-8,2),(0,0,0),1600,7,(1,.75,.5));light((2,14,10),(0,0,0),5200,7,(.70,.85,1));sunlamp((.6,.8,-.6),1.6);sea=seaofclouds();b=Bullet();T=5.78;sun=ball('sun',(-22,120,30),15,glow('sunm',(1.,.86,.56),1.8,.95,edge=2.2),4);sun.visible_shadow=False;rg=[lathe('stp%d'%i,[(1+.012*math.cos(q),.012*math.sin(q)) for q in np.linspace(0,TAU,9)],glow('stpm%d'%i,(1.,.95,.80),1.5,1.),96) for i in range(2)];st=Streaks(50,(2.4,8),30,seed=8)
    for o in rg:o.visible_shadow=False
    def fr(t):
        k=min(max((t-4.2)/(T-4.2),0),1);z=-3.6*(1-k)**2.2;sp=26*(1.0-(1-k)**2)*.62+1.2*(t-4.2);b.put(aimz((0,0,z+.10*math.sin(2.*(t-T))*(t>T)),(.05*math.sin(1.4*t),.03*math.sin(1.1*t),1),sp,1.5));sea.set((-2.*(t-4.2),0,-2.5*k));st.set(-9*(1-(1-k)**2),k=(1-k)**2+.001)
        for i,o in enumerate(rg): a=t-T-.16*i;show(0<a<.85,o);q=1-math.exp(-3.6*max(a,0));o.matrix_world=Matrix.Translation((0,0,.1))@Matrix.Rotation(.35,4,'X')@Matrix.Scale(.8+3.4*q,4);setalpha(MC['stpm%d'%i],.8*(1-S(.05,.8,a)))
        u=S(4.2,6.6,t);v=(t-4.2)/2.4;an=lerp(.62,-.42,.5*u+.5*v);look((8.4*math.sin(an),-8.4*math.cos(an),lerp(-.9,1.9,u)),(0,0,lerp(-.8,.0,S(4.2,5.6,t))),46,t,.007,roll=lerp(-.10,.07,u))
    return fr
def D_():                                               # now it has to come back
    bluesky();skylights(1.);sunlamp((.4,.4,-1),2.4);tw=Town(N=12);b=Bullet();r=np.random.default_rng(8);C=np.stack([r.uniform(-30,30,13),r.uniform(-14,30,13),r.uniform(-46,-30,13)],1);cl=Clouds(C,r.uniform(2.6,5.,13));st=Streaks(50,(2.4,8),30,seed=9)
    def fr(t):
        a=t-6.6;f=2.6*a**2.1;ar=arrow('dn',(1.75,0,-2.6-.35*math.sin(9*t)-f*.4),(0,-1),2.2*spring(6.82,t,.4,12)+.01,.17,(1.,.78,.06));tw.put((4,-10,-100+9*a),1.);cl.set((0,0,6*a*a));b.put(aimz((.0,0,.3-f*.5),(.10*math.sin(5*t)*a,.12*math.sin(4*t+1)*a,1),2.5*t,1.55));st.set(18*a*a,k=S(0,.9,a)+.001);u=S(6.6,8.12,t);look(lerp((-2.6,-6.2,8.2),(1.6,-7.2,8.4),u),lerp((0,0,-.1),(.25,0,-1.5),u),40,t,.006,roll=lerp(.14,-.10,u))
    return fr
def E_():                                               # two hundred miles an hour
    bluesky();skylights(1.);b=Bullet();st=Streaks(130,(1.9,8.5),36,seed=6,a=.55);r=np.random.default_rng(14);n=22;C=np.stack([r.uniform(4.5,16,n)*r.choice([-1,1],n),r.uniform(5,40,n),r.uniform(-50,50,n)],1);cl=Clouds(C,r.uniform(3.,6.,n));con=lathe('shk',[(1.55*math.sin(q),-.55+3.4*(1-math.cos(q))**1.0) for q in np.linspace(.05,1.45,40)],glow('shkm',(.85,.95,1.),1.2,.22,edge=-3.),96);con.visible_shadow=False
    def fr(t):
        a=t-8.12;w=.11;d=(w*math.sin(15*t),w*math.cos(13*t),1);b.put(aimz((.07*math.sin(21*t),0,.05*math.sin(27*t)),d,3*t,1.5));con.matrix_world=aimz((0,0,0),d,0,1.5);st.set(80*a);cl.set((0,0,58*a),(-50,50));u=S(8.12,10.42,t);an=lerp(.75,-.25,u);look((7.6*math.sin(an),-7.6*math.cos(an),lerp(-5.8,1.8,u)),(0,0,lerp(.4,-.2,u)),42,t,.012,roll=lerp(-.22,.10,u))
    return fr
def F_():                                               # it can still break your skin
    world(top=(.12,.50,.78),low=(.02,.22,.46));light((-13,-22,20),(0,2,0),5600,9);light((17,-15,3),(0,2,0),2100,11,(1,.90,.82));light((3,26,20),(0,3,0),5200,10,(.85,.93,1));B=Block(x=(-15,15),y1=20,depth=11,nx=640,ny=360,nz=300,derm=5.2,epi=.20,seed=6);b=Bullet();T=11.32;K=9.6;y0=1.2;rng=np.random.default_rng(2);n=70;an=rng.uniform(0,TAU,n);ds=Dust(n,3,mat('flk',(.86,.55,.42),.6),.16,'flk')
    def dent(t):
        q=t-T;return 0. if q<0 else (3.9*S(0,.045,q) if q<.05 else 3.9*(.60+.40*math.exp(-6*(q-.05))*math.cos(19*(q-.05))))
    def fr(t):
        q=max(t-T,0);D=dent(t);R=3.9
        def f(v,sd):
            o=v.copy();r=np.hypot(v[:,0],v[:,1]-y0);fall=np.exp(np.minimum(v[:,2],0)/5.5);k=np.exp(-(np.clip(r-R*.90,0,None)/1.9)**1.3);o[:,2]-=D*k*fall;w=.9*math.exp(-3.2*q)*np.exp(-((r-R-20*q)/1.8)**2)*(q>0);o[:,2]+=w*fall+.40*(D/3.9)*np.exp(-((r-R-2.1)/1.2)**2)*fall;o[:,0]+=np.sign(v[:,0])*.35*(D/3.9)*np.exp(-((r-R)/2.2)**2)*fall;return o
        def c(nm,v,C):
            r=np.hypot(v[:,0],v[:,1]-y0);k=(np.exp(-((r-R-.1)/.70)**2)*1.0+.55*np.exp(-(r/7.2)**2))*S(0,.25,q)*np.exp(np.minimum(v[:,2],0)/2.6);return mix(C.astype(float),[.62,.035,.03],np.clip(k,0,1))
        B.set(f,c);z=-D+.02 if t>=T else 21*(T-t)+6*(T-t)**2;b.put(Matrix.Translation((.0,y0,z+(.5*math.sin(12*q)*math.exp(-5*q) if q else 0)))@rot('X',.10*math.sin(9*q+.4)*math.exp(-3*q))@rot('Y',-.13+.10*math.sin(11*q)*math.exp(-3*q))@rot('Z',3*t)@Matrix.Scale(9.6,4));ds.set(np.stack([(R+.5)*np.cos(an),y0+(R+.5)*np.sin(an),0*an+.1],1),np.full(n,q),.6,(0,-2,13),5.,30.);j=shake(t,((T,1.),),.8);u=S(10.42,12.22,t);look(lerp((-13,-47,22),(6,-40,15.5),u)+V3(j,0,j),lerp((0,0,9.5),(.3,0,3.4),S(10.75,11.4,t)),46,t,.004,roll=lerp(.09,-.05,u))
    return fr
def beam(name,a,L,col,w=.35,al=.9,n=24,dash=False):
    """a straight glowing line that starts on the ground and leans by the angle a"""
    u=np.linspace(0,1,n);P=np.stack([math.sin(a)*L*u,0*u,math.cos(a)*L*u],1);o=tubes(name,[P],[np.full(n,w)],glow(name+'m',col,2.4,al),12);o.visible_shadow=False;return o
def G_():                                               # nobody aims perfectly straight
    world(top=(.10,.12,.36),low=(.95,.48,.30),cy=1.2,soft=1.1);sunlamp((-.7,.5,-.5),2.4,(1,.72,.48));light((-50,-60,50),(0,0,0),90000,40,(1,.80,.62));light((40,-70,20),(0,0,0),26000,40,(.6,.7,1));tw=Town(N=9,seed=3);r=np.random.default_rng(6);an=np.r_[r.uniform(.10,.42,13)*r.choice([-1,1],13)];X=np.r_[np.linspace(-34,34,13)+r.normal(0,1.2,13)];Y=r.uniform(6,40,13);t0=13.32+.085*np.arange(13);cl=Clouds(np.stack([r.uniform(-60,60,9),np.full(9,95.),r.uniform(28,70,9)],1),r.uniform(6,10,9),5,'dus',5,(.80,.52,.46),.12)
    def fr(t):
        tw.put((0,26,0));cl.set((1.5*t,0,0));k=S(12.35,12.75,t);w=.10*math.sin(7*t)*S(12.9,13.2,t);o=beam('b0',w*0,62*k+.01,(.22,1.,.30),.55);o.location=(0,0,0)
        for i,(a,x,y,q) in enumerate(zip(an,X,Y,t0)): e=1-(1-S(q,q+.35,t))**2;o=beam('bb%d'%i,a+.02*math.sin(3*t+i),72*e+.01,(1.,.42,.06),.36,.85);o.location=(x,y,0);show(t>q,o)
        u=S(12.22,14.98,t);v=(t-12.22)/2.76;look(lerp((-20,-66,15),(16,-88,26),.6*u+.4*v),lerp((0,0,17),(0,8,25),u),46,t,.004,roll=lerp(-.07,.05,u))
    return fr
def path(u,a=.42,H=64.,Lx=78.):
    """flight path of a leaning shot, u 0..1 : steeper on the way down, as air slows the bullet"""
    x=Lx*(1-(1-u)**1.5)*.98;z=4*H*u*(1-u)*(1+.28*u);return np.stack([x-Lx*.5,0*u,z],-1)
def H_():                                               # tilt it just a little and the bullet never stops
    world(top=(.12,.42,.82),low=(.60,.82,.95));sunlamp((.5,.6,-.8),2.8);light((-40,-60,60),(0,0,20),90000,30,(1,.95,.86));light((60,-50,30),(0,0,20),30000,30);tw=Town(N=9,seed=4);b=Bullet();r=np.random.default_rng(3);cl=Clouds(np.stack([r.uniform(-90,90,11),r.uniform(60,110,11),r.uniform(20,80,11)],1),r.uniform(5,10,11),7,'cb')
    def fr(t):
        tw.put((0,20,-2));cl.set((1.2*t,0,0));q=S(15.0,15.5,t);u0=np.clip((t-15.45)/2.35,0,1);u0=.02+.86*u0;s=np.linspace(0,1,90);P=path(np.clip(s*u0,0,1));trail(P,1.,.62,col=(1.,.55,.08),es=3.);p=path(np.array([u0]))[0];d=path(np.array([min(u0+.01,1)]))[0]-p;b.put(aimz(p,d,40*t,3.6*spring(15.25,t,.4,10)+.01))
        L=34*S(14.98,15.2,t)+.01;o=beam('vb',0.,L,(.95,.97,1.),.22,.55);o.location=path(np.array([0.]))[0];a=.36*q;o2=beam('tb',a,L,(1.,.70,.08),.34,.9*(1-.0*q));o2.location=path(np.array([0.]))[0];setalpha(MC['tbm'],.9*(1-S(16.1,16.6,t))) if 'alpha' in MC['tbm'].node_tree.nodes else None
        sr=np.linspace(0,1,30);A=np.stack([16*np.sin(a*sr),0*sr,16*np.cos(a*sr)],1)+path(np.array([0.]))[0];oa=tubes('arcb',[A],[np.full(30,.28)],glow('arcm',(1.,.85,.20),2.,.95),10);oa.visible_shadow=False;show(q>.05,oa)
        v=S(15.4,17.3,t);w=(t-14.98)/2.62;look(lerp(lerp((-38,-62,14),(-30,-74,20),S(14.98,15.5,t)),(p[0]+6,-78,max(p[2],20)+6),v)+V3(4*w,0,0),lerp((-34,0,13),(p[0]-1,0,p[2]-3),S(15.35,15.9,t)),50,t,.004,roll=lerp(-.08,.10,.5*v+.5*w))
    return fr
def I_():                                               # it keeps spinning, nose first
    world(top=(.10,.36,.78),low=(.50,.76,.94));light((-9,-13,12),(0,0,0),2600,6,(1,.95,.88));light((11,-9,-1),(0,0,0),800,6,(1,.80,.6));light((0,12,9),(0,0,0),2600,6,(.75,.88,1));b=Bullet();d0=nrm(V3(1,-.12,-.42));st=Streaks(110,(1.7,7.5),34,seed=12,a=.5);r=np.random.default_rng(4);n=14;C=np.stack([r.uniform(-60,60,n),r.uniform(14,40,n),r.uniform(-20,20,n)],1);cl=Clouds(C,r.uniform(3,6,n),6,'ci');u_=np.linspace(0,1,120)
    def fr(t):
        a=t-17.6;w=.03;d=nrm(d0+V3(0,w*math.sin(9*t),w*math.cos(9*t)));b.put(aimz((.05*math.sin(9*t),0,.05*math.cos(8*t)),d,30*t,1.75));st.set(-95*a,d0);cl.s.set(np.stack([(cl.P[:,0]-46*a+60)%120-60,cl.P[:,1],cl.P[:,2]+13*a],1),cl.Q);e1=nrm(np.cross(d,V3(0,0,1)));e2=np.cross(e1,d);P=[]
        for i in range(3): f=u_*8.5+30*t+i*TAU/3;P.append(-d*(-1.9+7.5*u_)[:,None]+(e1*np.cos(-f)[:,None]+e2*np.sin(-f)[:,None])*(1.05+.16*u_)[:,None])
        o=tubes('sw',P,[.040*np.sin(np.pi*np.clip(u_*1.02,0,1))**.6+1e-4]*3,glow('swm',(1.,.80,.25),2.,.85),8);o.visible_shadow=False;u=S(17.6,19.45,t);an=lerp(-.75,.42,u);look((12.4*math.sin(an),-12.4*math.cos(an),lerp(3.8,-1.2,u)),(.55,0,-.15),46,t,.010,roll=lerp(.20,-.08,u))
    return fr
def J_():                                               # it comes down much faster, maybe a mile away
    world(top=(.14,.44,.84),low=(.66,.85,.95));sunlamp((.5,.7,-.9),2.9);light((-40,-60,70),(0,0,0),90000,30,(1,.95,.86));tw=Town(N=13,seed=7);b=Bullet();st=Streaks(130,(1.4,7),40,seed=13,a=.6);d=nrm(V3(.10,.62,-.78));s=np.linspace(0,1,50);T=22.45
    def fr(t):
        k=(t-19.45)/3.0;h=150*(1-k)**1.15+6.;p=V3(3.9,3.9+0,0)-d*h/.78;tw.put((0,0,0));b.put(aimz(p,nrm(d+V3(.03*math.sin(9*t),0,.03*math.cos(9*t))),36*t,1.25));st.set(-110*k*3,d,p);w=.10*math.sin(24*t)*k;e=np.cross(d,V3(1,0,0));q=S(19.45,20.6,t);loc=p-d*lerp(4.8,7.4,q)+V3(lerp(2.0,-.9,S(19.45,22,t)),0,0)+np.cross(V3(1,0,0),d)*lerp(1.0,2.4,q);trail(p-d*1.6-np.outer(1-s,d)*9,1,.12,col=(1.,.80,.45),es=1.6,a=.55);look(loc+V3(w,0,w),p+d*lerp(1.5,5,q),lerp(34,30,k),t,.004,roll=lerp(-.35,.12,S(19.45,22.2,t)))
    return fr
def sanjuan():
    """a street of painted houses on New Year's night"""
    world(top=(.03,.035,.15),low=(.16,.07,.28),k=.35,cy=.75);light((-20,-36,30),(0,0,10),15000,12,(.85,.80,1));light((24,-24,16),(0,0,10),8000,12,(1,.72,.42));plane((.10,.095,.13),mat('road',rough=.35,coat=.5,bump=.5,bscale=1.2,bdist=.06,attr=True),n=200,size=90);cols_=[(.02,.42,.55),(.95,.55,.05),(.85,.16,.24),(.25,.60,.26),(.96,.78,.25),(.50,.18,.60)];wh=mat('trim',(.92,.90,.85),.6);wood=mat('shut',(.24,.11,.05),.55,coat=.2);gl=mat('warm',(1.,.72,.32),.4,emit=(1.,.62,.22),es=1.9)
    for i in range(6):
        x=-32.5+13*i;h=[23,27,24,28,22.5,26][i];bx('sj%d'%i,(x-6.4,x+6.4),(18,34),(0,h),mat('sjm%d'%i,cols_[i],.75,bump=.2,bscale=1.5,bdist=.05),.12);bx('sc%d'%i,(x-6.7,x+6.7),(17.4,34),(h-1.,h+.5),wh,.15)
        for j in(-1,1):
            for z0,z1 in((2 if j>0 else 0,8.6),(13.2,20.4)):
                bx('sf%d%d%d'%(i,j,z0),(x+j*3.1-1.75,x+j*3.1+1.75),(17.6,18.2),(z0,z1+.5),wh,.08);bx('sg%d%d%d'%(i,j,z0),(x+j*3.1-1.25,x+j*3.1+1.25),(17.5,18.1),(z0+.3,z1),gl,.05)
                for q in(-1,1):bx('ss%d%d%d%d'%(i,j,z0,q),(x+j*3.1+q*1.9-.75,x+j*3.1+q*1.9+.75),(17.2,17.6),(z0+.2,z1+.1),wood,.05)
        bx('sb%d'%i,(x-5.6,x+5.6),(14.4,18),(12.2,12.9),wood,.1);tubes('sr%d'%i,[np.stack([0*np.linspace(0,1,4)+x+k*.92,0*np.linspace(0,1,4)+14.7,np.linspace(12.9,16.,4)],1) for k in np.linspace(-5.7,5.7,11)]+[np.stack([np.linspace(x-5.6,x+5.6,4),0*np.linspace(0,1,4)+14.7,0*np.linspace(0,1,4)+16.],1)],[np.full(4,.13)]*11+[np.full(4,.24)],mat('irn',(.035,.03,.04),.4,metal=.4,coat=.4),8)
    n=72;s=np.linspace(0,1,24);W=[];P=[]
    for k,(y,z) in enumerate(((8,27),(-2,25),(-12,24))): u=np.linspace(-1,1,24);c=np.stack([u*38,0*u+y,z-5*(1-(u*3%2-1)**2)*0-4.2*np.sin(np.pi*((u*1.5+.5)%1))],1);W.append(c);P.append(c-[0,0,.55])
    tubes('wire',W,[np.full(24,.07)]*3,mat('irn2',(.03,.03,.03),.5),6);P=np.concatenate(P);C=np.array([(1,.55,.12),(1,.18,.10),(.2,.9,.35),(.25,.55,1),(1,.85,.3)])[np.arange(len(P))%5];Swarm('blb',len(P),glow('blbm',(1,1,1),3.6,1.,attr=True),sub=2,col=True).set(P,np.full(len(P),.42),col=C)
class Show:
    """a sky full of fireworks: list of (start, x, z, size, colour)"""
    def __init__(s,L,y=70.): s.y=y;s.L=L;s.f=[Fire('fw%d'%i,c,i+3,130) for i,(_,_,_,_,c) in enumerate(L)];s.l=[light((x,y-20,z),(0,10,8),0,10,c,'POINT','fl%d'%i) for i,(_,x,z,_,c) in enumerate(L)]
    def set(s,t):
        for f,l,(t0,x,z,R,c) in zip(s.f,s.l,s.L): a=t-t0;f.set((x,s.y,z),a,R,1.7);l.data.energy=60000*(R/14)*math.exp(-3.*a)*(a>0)
PINK,CYAN,GOLDF,GRN=(1.,.12,.38),(.10,.65,1.),(1.,.62,.10),(.20,1.,.32)
def K_():                                               # one New Year's in Puerto Rico
    sanjuan();sh=Show([(22.02,-17,58,17,GOLDF),(22.62,15,70,21,PINK),(23.12,-9,80,18,CYAN),(23.55,18,54,16,GRN),(23.95,-3,66,22,GOLDF),(22.2,20,48,13,CYAN)])
    def fr(t):
        sh.set(t);u=S(22.45,24.55,t);v=(t-22.45)/2.1;look(lerp((-9,-50,5),(4,-44,9),.6*u+.4*v),lerp((-1,20,24),(1,20,31),u),36,t,.005,roll=lerp(-.06,.05,u))
    return fr
def pawn(name,m):
    """a simple standing figure"""
    f=lambda p:smin(smin(ell(p,(0,0,5.35),(.95,.95,1.0)),seg(p,(0,0,3.6),(0,0,1.0),1.02,1.30),.55),cylf(p,(0,0,.28),1.62,.30,2,.2),.4);return sdf(name,f,(-2,-2,-.2),(2,2,6.8),.11,m)
def L_():                                               # blamed for nineteen injuries
    world(top=(.10,.08,.28),low=(.018,.014,.06),k=.35);light((-26,-34,36),(0,0,0),26000,14,(.85,.88,1));light((30,-10,24),(0,0,0),12000,14,(1,.62,.42));light((0,30,30),(0,0,0),16000,14,(.55,.6,1));plane((.05,.045,.10),mat('flr',rough=.25,coat=.6,attr=True),n=60,size=90);r=np.random.default_rng(5);Q=[]
    for k,(m,z) in enumerate(((4,-9.),(5,-4.),(5,1.),(5,6.))):
        for i in range(m): Q.append(((i-(m-1)/2)*4.3+(.0 if k%2 else .0),z,0))
    N=len(Q);o0=pawn('pw0',mat('pwm0',(.62,.66,.78),.35,coat=.5));T=24.92+.080*np.arange(N);od=r.permutation(N);T=T[np.argsort(od)];P=[]
    for i in range(N):
        m=mat('pw_%d'%i,(.62,.66,.78),.32,coat=.5,emit=(1.,.05,.03),es=0.);o=link(bpy.data.objects.new('pp%d'%i,o0.data.copy()));o.data.materials.clear();o.data.materials.append(m);P.append((o,m))
    o0.hide_render=True;b=[Bullet('bl%d'%i,60) for i in range(N)];tl=Swarm('btl',N,glow('btlm',(1.,.70,.25),2.6,.75),sub=2);tl.o.visible_shadow=False
    def fr(t):
        C=[];Z=[]
        for i,(q,(o,m),bb) in enumerate(zip(Q,P,b)):
            a=t-T[i];h=max(-a,0)*62+7.2;k=S(0,.10,a);hop=.9*math.sin(min(a/.28,1)*math.pi)*(a>0);sq=1-.16*math.exp(-9*max(a,0))*math.cos(26*max(a,0))*(a>0);put(o,(q[0],q[1],hop),(0,0,0),(2-sq,2-sq,sq));tint(m,lerp((.62,.66,.78),(.80,.03,.025),k),es=.55*k*(1+.25*math.sin(6*t+i)));bo=max(a,0);p=V3(q[0]+1.6*bo*4*(1 if i%2 else -1)*(a>0),q[1]-5*bo,h+10*bo-26*bo*bo);on=a<.75 and p[2]>.3 and p[2]<60;bb.show(on);bb.put(aimz(p,(.2*math.sin(9*t+i),.1,1) if a<0 else (math.sin(14*bo),.3,math.cos(14*bo)),6*t,1.0));C.append(p+V3(0,0,3.2));Z.append((.10,.10,2.6) if a<0 and on else (1e-5,)*3)
        tl.set(np.array(C),np.array(Z));u=S(24.55,27.05,t);v=(t-24.55)/2.5;look(lerp((-9,-52,34),(7,-46,27),.5*u+.5*v),lerp((0,-1.5,4.5),(0,-1.,2.8),u),45,t,.004,roll=lerp(-.07,.05,u))
    return fr
def M_():                                               # whoever fired may never know
    world(top=(.03,.04,.17),low=(.17,.08,.26),k=.30,cy=.75);plane((.060,.060,.085),mat('road',rough=.22,coat=.7,bump=.8,bscale=1.4,bdist=.05,attr=True),n=240,size=110);light((-16,-30,20),(0,-26,0),5200,8,(.75,.82,1));light((14,-40,9),(0,-30,0),2600,6,(1,.70,.45));light((0,20,26),(0,-10,8),14000,10,(.60,.65,1))
    for i,(x,w,h,cc) in enumerate(((-46,24,20,(.20,.27,.38)),(-18,24,23,(.42,.23,.18)),(17,26,20,(.20,.33,.29)),(47,26,24,(.38,.31,.20)))):house(i,x,46,w,h,cc)
    lamp(1,-20,16,34);man=Person('man','male',hair='short',haircol=(.05,.03,.02),shirt=(.045,.05,.075),pants=(.03,.035,.055),sleeve='long');b=Bullet();sh=Show([(26.75,-16,66,18,CYAN),(27.35,13,60,20,GOLDF),(27.95,-6,78,22,PINK),(28.45,17,70,18,GRN),(28.85,-14,56,20,GOLDF),(29.25,6,68,20,CYAN)],80.)
    def fr(t):
        sh.set(t);a=t-27.05;man.act({**walk(5.6*t,.75),'head':((1,0,0),-9)},(-1.2,-2+3.4*a,.16*abs(math.cos(5.6*t))),math.pi);ro=1.9*math.exp(-1.0*a)*math.cos(2.6*a);b.put(Matrix.Translation((1.9+.35*math.sin(2.6*a)*math.exp(-1.0*a),-30,.60))@rot('Z',.55+ro*.45)@rot('Y',math.pi/2)@rot('Z',2.2*math.sin(2.6*a)*math.exp(-1.0*a))@Matrix.Scale(1.5,4)@Matrix.Translation((0,0,-1.4)));u=S(27.05,28.9,t);v=a/2.7;look(lerp((-2.4,-52,13.5),(1.1,-41.6,2.7),.75*u+.25*v),lerp((-.6,0,14.5),(.55,-24,3.9),u),lerp(44,40,u),t,.005,roll=lerp(.06,-.05,u))
    return fr
def rocket():
    """press of the ending: a fireworks rocket lands on the button and bursts"""
    k=.95;red=mat('rkr',(.85,.04,.05),.35,coat=.6);y=mat('rky',(1.,.70,.05),.35,coat=.5);w=mat('rkw',(.93,.92,.88),.45,coat=.3);O=[lathe('rk0',[(0,0),(.95,0),(.95,3.6),(0,3.6)],red,64),lathe('rk1',[(1.15,3.55),(1.15,3.7),(.60,5.0),(.06,6.1),(0,6.1)],y,64),lathe('rk2',[(.97,.7),(1.0,.75),(1.0,1.25),(.97,1.3)],w,64),lathe('rk3',[(.97,2.3),(1.0,2.35),(1.0,2.85),(.97,2.9)],w,64),tubes('rk4',[np.stack([0*np.linspace(0,1,6)+1.05,0*np.linspace(0,1,6),np.linspace(-8.5,3,6)],1)],[np.full(6,.16)],mat('rks',(.62,.40,.18),.7),8)];sp=Sparks('rks1',70,4,(1.,.72,.25),7.,.13);tl=Sparks('rks2',60,9,(1.,.80,.35),6.,.09);F=[Fire('rf%d'%i,c,20+i,110) for i,c in enumerate((GOLDF,PINK,CYAN))]
    def f(t,B):
        a=t-B.T;z=nrm(-B.n+B.x*.14*math.sin(1.9*(t-B.T0)+.7)-B.y*.10);u=nrm(np.cross(B.y,z));v=np.cross(z,u);p=B.at(B.h(t),.1+1.4*S(.13,.7,a),3.2*S(.13,.62,a));M=follow.frame3(u,v,z,p-z*6.1*k,k)@rot('Z',2.4*(t-B.T0))
        for o in O:o.matrix_world=M
        tail=p-z*6.4*k;tl.set(tail,-z,((t*3.1)%1)*.30,12,4,.34,.35);sp.set(B.at(.1,.1,0),tuple(B.n),a,14,10,.6,1.2)
        for i,(q,c,R) in enumerate(zip(F,((-3.4,7,4.6),(3.6,8,3.6),(0,9,7.0)),(4.2,3.8,4.8))):q.set(c,a-.10-.17*i,R,1.5)
    return f
if __name__=='__main__':
    import follow;END=33.25;Z_=lambda:follow.ending(29.75,31.60,END,rocket,top=(.10,.09,.34),low=(.02,.015,.08))
    run({**dict(zip('ABCDEFGHIJKLM',(A_,B_,C_,D_,E_,F_,G_,H_,I_,J_,K_,L_,M_))),'Z':Z_},CUT+[END],exposure=-.05)
