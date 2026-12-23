"""Reel: stitches that disappear. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from flesh import *
CUT=[0,2.12,6.5,11.42,15.12,19.55,25.5]
TH=mat('thread',(.13,.035,.42),.32,coat=.5,bump=.5,bscale=26,bdist=.02);STEEL=mat('steel',(.78,.80,.84),.24,metal=1.)
def soft(P,n=5):                                       # round off the corners of a path
    P=np.array(P)
    for _ in range(n):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    return P
rn=np.random.default_rng(4)
def lights(): light((-5,-8,8),(0,0,-1),640,4);light((6,-5,3),(0,0,-1),210,5,(1,.93,.85));light((2,9,6),(0,0,1),420,4)
def pathnoise(s,seed): return vnoise(np.asarray(s)*9+seed*3.7,np.asarray(s)*0+seed*1.3,7)
def gone(s,p,seed):                                    # thickness of a dissolving thread: 1 everywhere at p=0, nothing left at p=1
    return np.clip((pathnoise(s,seed)+.95-2.0*p)*3,0,1)
def knot(K,sz,n=70,rot=0.):
    u=np.linspace(0,TAU,n);p=np.stack([np.sin(u)+2*np.sin(2*u),np.cos(u)-2*np.cos(2*u),-np.sin(3*u)*1.1],1)*sz;c,s=math.cos(rot),math.sin(rot);return p@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T+K
def toploop(y,b,n=60,h=.24):                          # the part of a finished stitch that shows on the skin
    u=np.linspace(math.pi,0,n);return np.stack([b*np.cos(u),y+0*u,-.14+h*np.sin(u)**.55],1)
def ends(K,L,seed):                                     # the two cut ends after the knot
    r=np.random.default_rng(seed);o=[];q=np.linspace(0,1,16)[:,None]
    for sd in(-1,1): d=V3(.55+.3*r.random(),sd*(.5+.3*r.random()),.75);o.append(K+q*d*L+V3(.12,0,-.25)*L*q*q)
    return o
def stitchset(name,ys,b,p,grow=None,off=None):
    """finished stitches at positions ys; p[k] 0..1 = how far stitch k has dissolved; grow[k] 0..1 = pulled in"""
    P=[];R=[]
    for k,y in enumerate(ys):
        g=1. if grow is None else max(grow[k],1e-3);a=toploop(y,b);K=V3(b*.52,y,.20);dz=0 if off is None else off[k]
        for j,q in enumerate([a,knot(K,.062,rot=.4*k)]+ends(K,.62,k)):
            q=q.copy();q[:,2]+=(1-g)*1.6+dz;s=np.linspace(0,1,len(q))+j*1.7;P.append(q);R.append(.082*(1. if j<3 else 1.)*np.where(True,gone(s,p[k],k*5+j),1)*(1 if g>.02 else 0)+1e-5)
    return tubes(name,P,R,TH,12)
class Dust:                                              # bits of thread floating off and shrinking away
    def __init__(s,n,seed,m,size=.05): s.r=np.random.default_rng(seed);s.n=n;s.u=s.r.random((n,3));s.d=s.r.normal(size=(n,3));s.sz=size*s.r.uniform(.3,1,n);s.s=Swarm('dust%d'%seed,n,m,sub=1)
    def set(s,C,age,life=1.,rise=.8,spread=.35):
        a=np.clip(age,0,None);C=C+s.d*V3(spread,spread,spread*.5)*np.sqrt(a)[:,None]+V3(0,0,rise)*a[:,None];s.s.set(C,s.sz*np.clip(a*9,0,1)*np.clip(1-a/life,0,1))
def redline(k=.5,b=None,ys=()):                          # pink healing line on the surface and a flush round every stitch
    def f(n,v,C):
        if 'top' not in n:return C
        r=k*np.exp(-(v[:,0]/.32)**2)+.10*np.exp(-(v[:,0]/1.3)**2)
        if b:
            for y in ys:
                for sd in(-1,1):r=np.maximum(r,.55*np.exp(-((v[:,0]-sd*b)**2+(v[:,1]-y)**2)/.05))
        return mix(C,[.60,.10,.09],np.clip(r,0,1))
    return f
def dimple(ys,b,k=1.):
    def f(v,sd):
        o=v.copy();t=np.exp(v[:,2]/.5)
        for y in ys:
            for q in(-1,1):o[:,2]-=k*.09*np.exp(-((v[:,0]-q*b)**2+(v[:,1]-y)**2)/.045)*t
            o[:,2]-=k*.05*np.exp(-(v[:,1]-y)**2/.03)*np.exp(-(v[:,0]/b)**4)*t
        return o
    return f
# ---------- shots ----------
def A_():                                               # hook: a row of stitches melts off the skin
    world();lights();ys=np.arange(.6,12,1.45);b=1.0;B=Block(y1=13,split=1.2,nx=560,ny=560,nz=60);g=gape(.018,1.2,lift=.09);d=dimple(ys,b)
    B.set(lambda v,sd:g(d(v,sd),sd),redline(.75,b,ys));D=Dust(420,1,mat('bits',(.22,.08,.60),.3,coat=.4),.055);kk=rn.integers(0,len(ys),420);xx=rn.uniform(-1,1,420)*b;w=rn.uniform(0,.55,420)
    def fr(t):
        p=[S(.95+.10*k,1.75+.10*k,t) for k in range(len(ys))];stitchset('st',ys,b,p);D.set(np.stack([xx,ys[kk],0*xx+.12],1),t-(1.05+.10*kk+w),.85)
        q=S(-.4,2.4,t);look(lerp((1.7,-4.6,5.2),(.5,-1.6,5.6),q),lerp((.05,1.7,0),(0,3.7,0),q),47,t,.004,roll=lerp(-.10,.04,q))
    return fr
R0=1.95;DW=2.4
def arc(th,y=-.03): return np.stack([R0*np.cos(th),0*th+y,-R0*np.sin(th)+.05],1)
def B_():                                               # needle and thread close a deep cut
    world();lights();B=Block(split=DW);ys=[1.5,3.0,4.5,6.0];N0=2.55
    def fr(t):
        op=1-S(4.72,5.75,t);G=.92*op+.03+.05*math.sin(2.1*t)*op;lift=.13*(1-op);g=gape(G,DW,lift=lift);B.set(g,redline(.35*(1-op)+.15));de=lambda P:P+np.stack([G*np.clip(1+P[:,2]/DW,0,1)**.75*np.exp(-np.abs(P[:,0])/2.6)*np.tanh(P[:,0]/.45)*np.exp(-np.maximum(P[:,2],0)/.7),0*P[:,0],lift*np.exp(-(P[:,0]/.55)**2)*np.clip(1+P[:,2],0,1)],1)
        ph=lerp(-.42,math.pi+N0+.10,S(2.85,4.75,t));th=np.linspace(ph-N0,ph,70);v=de(arc(th));s=np.linspace(0,1,70);up=S(4.6,5.25,t);v=v+V3(-3.2,-.5,3.8)*up*up+V3(2.6,-.6,3.6)*(1-S(1.9,2.95,t))**1.5
        v=soft(v,60);tubes('needle',[v],[.105*np.clip((1-s)*6,0,1)**.7*np.clip(.75+s*3,0,1)+1e-4],STEEL,16);show(t<5.15,bpy.data.objects['needle'])
        tail=np.linspace(-.02,max(min(ph-N0,math.pi+.02),-.015),90);a=de(arc(tail));K=V3(.12,-.03,.24+lift);k=S(4.72,5.75,t);q=np.linspace(0,1,40)[:,None]
        e0=a[0];e1=a[-1];far0=lerp((3.6,-.8,5.2),(2.0,-1.1,4.6),k);sl=e0+(far0-e0)*q+V3(.9,0,-.9)*(1-k)*np.sin(np.pi*q);kn=lerp(sl,np.where(q<.42,e0+(K-e0)*q/.42+V3(0,0,.13)*np.sin(np.pi*q/.42),K+(far0-K)*(q-.42)/.58),k)
        out=ph-N0>math.pi
        P=[soft(kn[::-1]),a];w=.078;Rr=[np.full(40,w),np.full(90,w if ph-N0>-.02 else 1e-5)]
        if ph-N0<-.02: x=v[0]-e0;P[0]=(v[0]+(far0-v[0])*q+V3(.9,0,-.9)*np.sin(np.pi*q))[::-1]
        nd=v[0] if t<4.9 else V3(-2.2,-1.1,4.6);f1=lerp(nd,(-2.0,-1.1,4.6),k);l=e1+(f1-e1)*q;l=lerp(l,np.where(q<.42,e1+(K-e1)*q/.42+V3(0,0,.13)*np.sin(np.pi*q/.42),K+(f1-K)*(q-.42)/.58),k);P.append(soft(l) if t>=4.75 else l);Rr.append(np.full(40,w if out else 1e-5))
        kz=spring(5.62,t,.5,16);P.append(knot(K+V3(0,-.03,.02),.058*max(kz,.01),rot=.3));Rr.append(np.full(70,w*min(1,max(kz,0)+1e-4)))
        tubes('th',P,Rr,TH,12);grow=[spring(5.75+.13*i,t,.35,15) for i in range(4)];stitchset('more',ys,1.12,[0]*4,grow,[lift*.6]*4)
        q=S(2,6.6,t);look(lerp((-1.6,-15.5,5.4),(2.6,-12.6,6.4),q),lerp((0,0,-.9),(0,.6,-.35),q),57,t,.003)
    return fr
# micro view of the closed cut: bundles of old collagen left and right, a clot of fibrin between them
class Bundle:
    def __init__(s,name,n,side,seed,x0=5.2,edge=1.05,col=(.80,.36,.31)):
        r=np.random.default_rng(seed);s.n=n;s.name=name;s.P=[];s.R=[];s.C=[];u=np.linspace(0,1,34)
        for i in range(n):
            y=r.uniform(-.2,3.4);z=r.uniform(-6.2,6.2);e=edge+r.uniform(-.25,.55)+.12*y;x=x0+(e-x0)*u;a=r.uniform(.10,.30);f=r.uniform(.8,1.7);h=r.uniform(0,6.3);sl=r.uniform(-.22,.22)
            s.P.append(np.stack([side*x,y+a*.7*np.sin(f*x+h*2),z+a*np.sin(f*1.3*x+h)+sl*(x-e)],1));s.R.append(r.uniform(.15,.27)*np.clip((1-u)*9+.35,0,1)*(1+.05*np.sin(x*9+h)));s.C.append(np.asarray(col)*r.uniform(.80,1.16)+V3(.10,.08,.06)*r.random())
        s.m=mat('coll',rough=.33,coat=.5,bump=.35,bscale=9,bdist=.04,attr=True)
    def set(s,dx=0.): tubes(s.name,[p+V3(dx,0,0) for p in s.P],s.R,s.m,12,s.C)
def wallback(col,y=4.2,amp=.5):
    X,Z=np.meshgrid(np.linspace(-9,9,160),np.linspace(-11,11,200),indexing='ij');h=fbm(X*.9,Z*.9,3);mesh('back',np.stack([X,y-amp*h,Z],-1),gridfaces(160,200),mat('back',rough=.5,coat=.2,attr=True),mix(np.broadcast_to(np.asarray(col),X.shape+(3,)),np.asarray(col)*.5,fbm(X*1.7,Z*1.7,8)))
def C_():                                               # cells crawl over and lay new collagen across the gap
    world(top=(.30,.05,.05),low=(.10,.01,.015),k=.8);light((-5,-9,7),(0,0,0),620,4);light((6,-6,-2),(0,0,0),260,4,(1,.85,.75));light((0,-4,-8),(0,1,0),160,4);wallback((.42,.09,.08))
    L=Bundle('bl',62,-1,1);Rb=Bundle('br',62,1,2);r=np.random.default_rng(9);u=np.linspace(0,1,22);F=[];FR=[]
    for i in range(70):
        a=V3(-1.5,r.uniform(.4,2.8),r.uniform(-6,6));b=V3(1.5,r.uniform(.4,2.8),a[2]+r.normal(0,1.5));F.append(a+(b-a)*u[:,None]+np.stack([0*u,.12*np.sin(7*u+i),.14*np.sin(9*u+2*i)],1));FR.append(np.full(22,r.uniform(.022,.045)))
    tubes('fibrin',F,FR,mat('fib',(.42,.02,.02),.35,coat=.5),6)
    n=11;cz=np.linspace(-4.5,4.5,n)+r.normal(0,.12,n);cs=np.where(np.arange(n)%2,1,-1);cy=r.uniform(-.75,-.1,n);ct=r.uniform(6.9,7.7,n);ph=r.uniform(0,6,n)
    ce=Cells('fibro',n,CELLM(),4,3,body=(.14,.62,.58),nuc=(.30,.08,.50),nr=.55,taper=.72);m=34;sz=np.linspace(-5.4,5.4,m)+r.normal(0,.13,m);sy=r.uniform(-.35,1.6,m);sd=np.where(r.random(m)<.5,1,-1);st=9.05+np.abs(sz)*.16+r.uniform(0,.55,m);sr=r.uniform(.10,.17,m);dz=r.normal(0,.55,m)
    GL=mat('newc',(.98,.62,.16),.3,coat=.6,emit=(1,.50,.06),es=.5)
    def fr(t):
        L.set(-.12*(1-S(6.4,7.2,t)));Rb.set(.12*(1-S(6.4,7.2,t)));g=np.array([S(a,a+1.7,t) for a in ct]);x=cs*(2.5-2.35*g);wig=np.sin(6*t+ph)*.05*(1-g*.6);C=np.stack([x+cs*wig,cy,cz+.16*np.sin(1.7*t+ph)],1)
        dirs=np.stack([-cs*1.,0*cs,.30*np.sin(1.3*t+ph)],1);st_=1+.16*np.sin(6*t+ph)*(1-.5*g);ce.set(C,np.stack([1.05*st_,.36/np.sqrt(st_),.38/np.sqrt(st_)],1),rotto(dirs),t,.55,1.5,.35)
        P=[];RR=[]
        for i in range(m):
            q=S(st[i],st[i]+.75,t);xx=sd[i]*(-1.55+3.1*u*max(q,.01));P.append(np.stack([xx,sy[i]+.10*np.sin(2.4*xx+i),sz[i]+.10*np.sin(2.1*xx+2*i)+dz[i]*(xx*sd[i]+1.55)/3.1],1));RR.append(sr[i]*min(1,q*6)*np.clip((1-u)*7+.12,0,1)**.5+1e-5)
        tubes('new',P,RR,GL,10);tint(GL,es=.35+.5*(1-S(10.6,11.4,t))*S(9,9.4,t))
        q=S(6.2,11.6,t);look(lerp((-2.6,-13.5,1.8),(1.9,-10.2,.5),q),lerp((0,.5,.3),(0,.5,0),q),50,t,.004)
    return fr
def D_():                                               # water takes the braided thread apart
    world(top=(.34,.06,.07),low=(.12,.015,.02),k=1.);light((-5,-8,7),(0,0,0),620,4);light((6,-6,-1),(0,0,0),320,4,(.8,.9,1));light((-3,-5,-7),(0,0,0),150,4);wallback((.46,.12,.11),4.6,.9)
    r=np.random.default_rng(5);n=130;s=np.linspace(-7.5,7.5,n);N=8;om=.62;Rr=.78;ax=V3(.42,0,.907);ex=V3(.907,0,-.42);ey=V3(0,1,0);tb=np.r_[r.uniform(12.6,15.4,2*N)];sb=r.uniform(-2.6,2.6,2*N);ks=r.uniform(0,9,2*N)
    TB=mat('braid',(.16,.045,.50),.27,coat=.7,bump=.25,bscale=7,bdist=.05);nb=230;wd=r.normal(size=(nb,3));wd/=np.linalg.norm(wd,axis=1)[:,None];wt=r.uniform(-1.4,1.4,nb);wsp=r.uniform(.5,1.1,nb);wa=r.uniform(-5.5,5.5,nb);wr=r.uniform(.07,.17,nb)
    W_=Swarm('water',nb,mat('water',(.10,.45,.95),.06,coat=1.,trans=0,emit=(.05,.35,1),es=.22),sub=3);D=Dust(300,2,mat('chip',(.24,.09,.66),.3,coat=.4),.10);da=r.uniform(-4.5,4.5,300);dth=r.uniform(0,TAU,300);dt=r.uniform(11.8,15.4,300)
    def fr(t):
        P=[];RR=[];wear=S(11.6,15.3,t)
        for k in range(2*N):
            cw=1 if k<N else -1;a=TAU*(k%N)/N+cw*om*s+(0 if cw>0 else .2);rad=Rr+.085*cw*np.cos(N*om*s+(k%N)*math.pi);br=S(tb[k],tb[k]+.5,t);d=np.abs(s-sb[k]);op=br*np.exp(-(d/1.15)**2);rad=rad+op*.75*(.6+.4*math.sin(ks[k]));gap=1-br*np.exp(-(d/.42)**4)
            er=1-.45*wear*vnoise(s*1.6+ks[k]*9,s*0+k,3)-.18*wear;P.append(ax*s[:,None]+(ex*np.cos(a)[:,None]+ey*np.sin(a)[:,None])*rad[:,None]);RR.append(np.maximum(.235*er*gap,1e-4))
        tubes('braid',P,RR,TB,10);c=np.linspace(-7.5,7.5,30);tubes('core',[ax*c[:,None]],[np.full(30,.62*(1-.35*wear))],mat('core',(.10,.03,.34),.4),14)
        ph=((t-11)*wsp+wt)%1.6;rr_=1.05+3.4*np.abs(ph-.75);C=ax*(wa+.5*np.sin(t+wt*5))[:,None]+wd*rr_[:,None];C-=ax*((wd@ax)*rr_)[:,None]*.6;W_.set(C,wr*np.clip(ph*6,0,1)*np.clip((1.6-ph)*6,0,1)*(1+.12*np.sin(9*t+wt*9)))
        D.set(ax*da[:,None]+(ex*np.cos(dth)[:,None]+ey*np.sin(dth)[:,None])*.95,t-dt,1.3,-.25,.9)
        q=S(11,15.6,t);look(lerp((-3.2,-11.4,1.6),(2.4,-8.6,.6),q),(0,0,.1),50,t,.005,roll=lerp(.10,-.10,q))
    return fr
def E_():                                               # the loop inside the skin falls into pieces and is soaked up
    world();lights();B=Block(split=DW);g=gape(.0,DW,lift=.10);
    def scar(n,v,C):
        w=.13+.05*np.sin(v[:,2]*5)+.03*vnoise(v[:,2]*8,v[:,1]*3,3);k=np.exp(-(v[:,0]/w)**4)*(1 if 'top' in n else sm(-DW-.1,-DW+.35,v[:,2]));return mix(C,[.93,.66,.58] if 'cut' in n else [.80,.30,.27],np.clip(k,0,1)*.85)
    B.set(g,scar);th=np.linspace(0,math.pi,150);a=arc(th);de=lambda P:np.where(P[:,:1]>=0,g(P,1),g(P,-1));a=de(a);K=V3(.12,-.03,.34);q=np.linspace(0,1,30)[:,None];t0=a[0]+(K-a[0])*q+V3(0,0,.13)*np.sin(np.pi*q);t1=a[-1]+(K-a[-1])*q+V3(0,0,.13)*np.sin(np.pi*q)
    full=np.concatenate([t0[::-1],a[1:],t1[1:]]);m=len(full);s=np.linspace(0,1,m);xs=np.linspace(-6,6,160);f=lambda o,p,y=-.30:np.stack([xs,0*xs+y,-3.0+o+.10*np.sin(xs*1.3+p)],1)
    tubes('art',[f(.16,0)],[np.full(160,.085)],mat('ar',(.62,.015,.015),.22,coat=.7),14);tubes('vein',[f(-.10,.3)],[np.full(160,.10)],mat('ve',(.06,.09,.36),.22,coat=.7),14)
    br=np.sort(rn.uniform(.03,.97,17));sg=np.searchsorted(br,s);md=np.array([s[sg==i].mean() if (sg==i).any() else .5 for i in range(18)]);dr=rn.normal(0,1,(18,3))*V3(.10,.04,.10);nd=360;D=Dust(nd,3,mat('bits2',(.30,.13,.72),.25,coat=.5),.075);di=rn.integers(30,m-30,nd);dt=rn.uniform(17.1,18.6,nd)
    def fr(t):
        weak=S(15.1,17.1,t);fall=S(17.0,17.9,t);fade=S(17.7,19.2,t);gapw=np.min(np.abs(s[:,None]-br[None]),1);R=.082*(1-.35*weak*vnoise(s*60,s*0,4)-.62*weak*np.exp(-(gapw/.006)**2))*np.clip(1-fall*1.15*np.exp(-(gapw/.0045)**2),0,1)*(1-fade)**.7+1e-5
        ctr=full[(md*(m-1)).astype(int)][sg];P=ctr+(full-ctr)*(1-.18*fall-.5*fade)+dr[sg]*(fall+1.2*fade);shk=.012*math.sin(38*t)*weak*(1-fall);P=P+V3(shk,0,0);tubes('loop',[P],[R],TH,12)
        z=S(0,1,(t-17.3)/1.8);age=t-dt;c0=full[di];tgt=np.stack([c0[:,0]*1.25,0*c0[:,0]-.09,np.full(nd,-2.95)],1);k=np.clip(age/1.35,0,1)[:,None];k=k*k*(3-2*k);C=c0+(tgt-c0)*k+np.stack([.12*np.sin(5*age+di),0*age-.05,0*age],1);D.s.set(C,D.sz*np.clip(age*8,0,1)*np.clip((1.45-age)*4,0,1))
        q=S(14.9,19.8,t);look(lerp((2.4,-12.4,3.6),(-1.4,-9.6,2.4),q),lerp((0,0,-.75),(0,0,-1.25),q),54,t,.004)
    return fr
def F_():                                               # healed skin under tension: the scar is the weak line
    world();lights();B=Block(x=(-3,3),y1=9,depth=3.6,split=1.9,nx=460,ny=420,nz=240,wlen=99,derm=2.35);CL=mat('clamp',(.80,.82,.86),.38,metal=1.);DK=mat('grip',(.05,.05,.06),.45,coat=.3)
    J=[]
    for sd in(-1,1):
        for z in(.30,-3.85): J.append((sd,z,rbox('jaw%d%d'%(sd,z>0),(.95,9.2,.42),.10,CL)))
        J.append((sd,-1.78,rbox('plate%d'%sd,(.5,9.2,4.57),.12,CL)))
        for k in range(4): J.append((sd,.52,lathe('bolt%d%d'%(sd,k),[(0,.15),(.17,.15),(.22,.10),(.22,-.05)],DK,6)))
    AR=glow('arrw',(1,.80,.10),1.)
    def scarcol(hot):
        def f(n,v,C):
            x=v[:,0]+.10*np.sin(v[:,1]*2.1)+.05*np.sin(v[:,1]*5.3+1);w=.27+.06*np.sin(v[:,1]*3.2)
            if 'top' in n:k=np.exp(-(x/w)**4)
            elif 'cut' in n:k=np.exp(-(v[:,0]/(.17+.05*np.sin(v[:,2]*5)))**4)*sm(-2.0,-1.5,v[:,2])
            else:return C
            C=mix(C,[.88,.46,.42] if 'top' in n else [.94,.68,.60],k*.85);return mix(C,[1.,.07,.04],np.clip(np.exp(-(x/(w*1.25))**2)*hot*(sm(-2.35,-1.8,v[:,2]) if 'cut' in n else 1),0,1)) if hot>0 else C
        return f
    def fr(t):
        e=S(20.9,23.6,t);jig=.022*math.sin(41*t)*S(22.9,23.6,t);st=.30*e+jig*.5;hot=S(23.0,23.9,t)*(.75+.25*math.sin(9*t));G=.20*S(24.35,25.4,t)
        def de(v,sd):
            o=gape(G,1.9)(v,sd);o[:,0]=o[:,0]*(1+st*.42);th=1-.10*e*np.exp(-(v[:,0]/2.2)**2);o[:,2]=(o[:,2]+2.1)*th-2.1;o[:,2]-=.10*e*np.exp(-(v[:,0]/.45)**2)*np.exp(v[:,2]/.8);return o
        B.set(de,scarcol(hot));X=3*(1+st*.42)
        n=0
        for sd,z,o in J:
            if 'bolt' in o.name: put(o,(sd*(X-.05),1.0+2.3*(n%4),z));n+=1
            elif 'plate' in o.name: put(o,(sd*(X+.48),4.4,z))
            else: put(o,(sd*(X+.10),4.4,z))
        for sd in(-1,1):
            q=.18*math.sin(5*t)*S(21,21.5,t);arrow('ar%d'%sd,(0,0,0),(sd,0),1.7,.24,y=0);o=bpy.data.objects['ar%d'%sd];put(o,(sd*(3.0+q+st),-.9,1.45),s=max(spring(21.1,t,.5,12),1e-3))
        q=S(19.4,25.6,t);look(lerp((1.2,-15.5,10.2),(-.6,-12.6,9.6),q),lerp((0,2.0,-.5),(0,2.0,-.35),q),lerp(47,51,S(22.8,25.5,t)),t,.004)
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.5,28.46,29.95,follow.stitch)
    run({**dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_),'Z':Z_},CUT+[29.95],exposure=-.05)
