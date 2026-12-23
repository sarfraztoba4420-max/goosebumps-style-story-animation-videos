"""Reel: how long are your blood vessels really. Earth shots: free units; people: 1 = 10 cm; blood cells: 1 = 1 micrometre. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *;from props import *
CUT=[0,3.95,5.35,8.95,11.15,13.2,15.75,18.3,20.35,22.42,24.3,26.95]
VES=lambda:mat('vessel',(.70,.018,.022),.20,coat=.9);TURNS=2.55;HANDF=ROOT+'/assets/font/PatrickHand-Regular.ttf'
def space():
    world(top=(.030,.055,.16),low=(.004,.006,.022),k=.55);stars();light((-16,-20,14),(0,0,0),9000,5);light((14,-10,-4),(0,0,0),700,8,(.5,.7,1));light((6,14,10),(0,0,0),5200,5,(.55,.78,1))
def halo(h,cam): h.matrix_world=(Vector(cam)).to_track_quat('Z','Y').to_matrix().to_4x4()
class Wrap:
    """the vessel around the Earth with little side branches"""
    def __init__(s,R=5.,n=900,nt=95): s.R=R+.12;s.n=n;g=np.random.default_rng(4);s.tu=np.sort(g.uniform(.03,TURNS-.03,nt));s.sd=np.where(np.arange(nt)%2,1,-1);s.ln=g.uniform(.45,1.05,nt);s.f=g.uniform(0,6,nt);s.bend=g.uniform(-.8,.8,nt)
    def set(s,hd,t,r=.17,tw=1.,u0=0.):
        """the vessel from u0 to hd (in turns)"""
        u=np.linspace(u0,hd,s.n);p=spiral(s.R,u);d=(hd-u)*TAU*s.R;q=np.clip(d/.17,0,1);e=np.sqrt(1-(1-q)**2);w=np.clip((u-u0)*TAU*s.R/.17,0,1);e*=np.sqrt(1-(1-w)**2);tubes('wrap',[p],[r*e*(1+.13*np.sin(9*u*TAU-11*t))+1e-4],VES(),18)
        P=[];K=[];v=np.linspace(0,1,14)
        for i in range(len(s.tu)):
            a=spiral(s.R,np.array([s.tu[i],s.tu[i]+.002]));dr=nrm(a[1]-a[0]);up=nrm(a[0]);sd=np.cross(up,dr)*s.sd[i];g=S(s.tu[i]+.01,s.tu[i]+.10,hd)*tw*S(s.tu[i]-.10,s.tu[i]-.01,2*s.tu[i]-u0) if u0 else S(s.tu[i]+.01,s.tu[i]+.10,hd)*tw;l=s.ln[i]*g*v;x=a[0]+np.outer(l,sd*.85+dr*.6)+np.outer(.16*s.ln[i]*g*np.sin(5*v+s.f[i])*v,dr)+np.outer(s.bend[i]*l*v*.4,dr);x=x/np.linalg.norm(x,axis=1)[:,None]*(s.R-.06);P.append(x);K.append(.075*(1-.72*v)*max(g,1e-3))
        tubes('twigs',P,K,VES(),8)
def turn(g,c,t): g.matrix_world=Matrix.Rotation(.41,4,'Y')@Matrix.Rotation(1.75+.17*t,4,'Z');c.matrix_world=Matrix.Rotation(.41,4,'Y')@Matrix.Rotation(1.2+.24*t,4,'Z')
def A_():
    space();g,c,h=earth();w=Wrap()
    def fr(t):
        turn(g,c,t);w.set(min(TURNS,.40+(TURNS-.40)*(lambda q:q*(1.55-.55*q))(min(max(t/3.35,0),1))),t);u=S(-.6,4.2,t);a=lerp(-.55,.42,u);cam=V3(23*math.sin(a),-23*math.cos(a),lerp(3.5,7.5,u))*lerp(.80,1.0,u);look(cam,(0,0,0),50,t,.003,roll=lerp(-.10,.05,u));halo(h,cam)
    return fr
def B_():
    space();g,c,h=earth();w=Wrap();n=46;r=np.random.default_rng(8);U=[np.linspace(TURNS*i/n,TURNS*(i+1)/n,14) for i in range(n)];P=[spiral(5.12,u) for u in U];m=np.array([p.mean(0) for p in P]);dv=m/np.linalg.norm(m,axis=1)[:,None]*r.uniform(5,11,(n,1))+r.normal(0,2.2,(n,3));ax=r.normal(size=(n,3));ax/=np.linalg.norm(ax,axis=1)[:,None];sp=r.uniform(2,8,n)
    def fr(t):
        turn(g,c,t);k=max(t-4.33,0);on=k>0;sh=.05*math.sin(55*t)*S(4.0,4.33,t)
        if not on:w.set(TURNS,t,.17*(1+.5*sh))
        else:
            q=1-math.exp(-2.2*k);Q=[]
            for i in range(n):
                R=np.array(Matrix.Rotation(sp[i]*q,3,Vector(ax[i])));Q.append((P[i]-m[i])@R.T+m[i]+dv[i]*q)
            tubes('bits',Q,[.17*np.sqrt(np.clip(np.minimum(np.linspace(0,1,14),np.linspace(1,0,14))*9+.04,0,1))]*n,VES(),14)
        show(not on,*[bpy.data.objects[x] for x in('wrap','twigs') if x in bpy.data.objects]);show(on,*[bpy.data.objects[x] for x in('bits',) if x in bpy.data.objects])
        z=spring(4.33,t,.35,17);j=.35*math.exp(-8*k)*math.sin(60*t)*on;u=S(3.8,5.5,t);cam=lerp((4,-21.5,5),(-2,-19.5,2.5),u)+V3(j,0,j);cross('x',nrm(cam)*7.6,.62,z if on else 0);look(cam,(0,0,0),50,t,.003,roll=lerp(.05,-.03,u));halo(h,cam)
    return fr
def outline(h,n=520):
    """front outline of the standing body, as a line of points (x,z)"""
    from skimage.measure import find_contours;from scipy.ndimage import gaussian_filter
    F=[f for f,g in zip(h.F,h.G) if g=='body'];V=h.pose({'upperarm01.L':((0,1,0),28),'upperarm01.R':((0,1,0),-28)});I=np.zeros((420,560))
    for f in F:
        p=V[list(f)][:,[0,2]]
        for a in np.linspace(0,1,7):
            for b in np.linspace(0,1,7):
                q=(p[0]*(1-a)+p[1]*a)*(1-b)+(p[-1]*(1-a)+p[2]*a)*b;I[int((q[0]+7)*30),int((q[1]+9)*30)]=1
    c=max(find_contours(gaussian_filter(I,2.2),.35),key=len)/30-[7,9];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];u=np.linspace(0,d[-1],n);c=np.c_[np.interp(u,d,c[:,0]),np.interp(u,d,c[:,1])];return np.roll(c[:-1],-int(np.argmax(c[:-1,1])),0)
def specs(p,name='specs'):
    """round glasses for a person"""
    G=mat('specs',(.10,.07,.03),.25,metal=.8);a=np.linspace(0,TAU,40);P=[];e=p.h.head['eye.L']
    for s_ in(-1,1):P.append(np.stack([s_*(e[0]+.02)+.27*np.cos(a),0*a+e[1]-.43,e[2]-.03+.25*np.sin(a)],1))
    P.append(np.stack([np.linspace(-.07,.07,40),0*a+e[1]-.47,e[2]+.03+.03*np.sin(np.linspace(0,math.pi,40))],1))
    for s_ in(-1,1):P.append(np.stack([s_*(e[0]+.29+.09*np.linspace(0,1,40)),e[1]-.43+1.25*np.linspace(0,1,40),e[2]+.02+0*a],1))
    o=tubes(name,P,[np.full(40,.022)]*5,G,8);p.rigid.append((o,V3(0,0,0),'head'))
def tache(p,col):
    z0=p.lips[2]+.115;P=[];R=[];u=np.linspace(0,1,20)
    for s_ in(-1,1):
        q=[]
        for x in u: r=p.cast((s_*(.02+.30*x),-6,z0-.10*x**1.7),(0,1,0));q.append(r[0]+r[1]*.03)
        P.append(np.array(q));R.append(.060*np.sqrt(np.clip(1-u**3,0,1))+.004)
    o=tubes(p.n+'tache',P,R,mat('tache',col,.7,bump=.5,bscale=50,bdist=.02),10);p.rigid.append((o,V3(0,0,0),'head'))
def chalk(name,p,k,r=.05,m=None):
    """a chalk line drawn up to the part k (0..1)"""
    n=len(p);q=np.clip(np.linspace(0,1,n),0,max(k,1e-3))*(n-1);i=q.astype(int).clip(0,n-2);f=(q-i)[:,None];return tubes(name,[p[i]*(1-f)+p[i+1]*f],[np.full(n,r)*(k>1e-3)+1e-5],m or mat('chalk',(.90,.90,.84),.9,emit=(1,1,.94),es=.35),6)
def C_():                                               # the scientist and the imaginary man
    world(top=(.30,.20,.10),low=(.05,.03,.015),k=.55);light((-9,-13,24),(-1,2,14),2600,5,(1,.90,.74));light((10,-8,20),(3,1,15),900,5,(1,.85,.65));light((2,1.5,22),(2,0,15),500,3,(1,.9,.8))
    X,Z=np.meshgrid(np.linspace(-9,6.5,260),np.linspace(7.5,22,240),indexing='ij');s_=fbm(X*.7+30,Z*.35+30,4);C=mix(np.broadcast_to(V3(.016,.060,.042),X.shape+(3,)),[.085,.155,.125],np.clip(s_*1.5-.45,0,1)*.8);mesh('board',np.stack([X,0*X+3.,Z],-1),gridfaces(260,240,True),mat('board',rough=.8,attr=True),C)
    WD=mat('frame',(.26,.11,.035),.38,coat=.5,bump=.4,bscale=2)
    for i,(c,s) in enumerate((((-1.25,2.9,22.2),(16.6,.5,.7)),((-1.25,2.9,7.2),(16.6,.7,.7)),((-9.2,2.9,14.7),(.7,.5,15.6)),((6.7,2.9,14.7),(.7,.5,15.6)))):put(rbox('fr%d'%i,s,.12,WD),c)
    wl=rbox('wall',(80,.4,80),.05,mat('wall_',(.46,.33,.19),.8));put(wl,(0,4.2,12))
    p=Person('p','male',shirt=(.80,.79,.74),pants=(.10,.08,.06),hair='short',haircol=(.16,.14,.12),sleeve='long');specs(p);tache(p,(.13,.11,.09));o=outline(p.h);o=o*.46+[-3.75,14.35];O=np.c_[o[:,0],np.full(len(o),2.95),o[:,1]]
    T=[];tx=mat('chalk',(.90,.90,.84),.9,emit=(1,1,.94),es=.35)
    for i,(s,q,sz,z) in enumerate((('100 years ago',5.45,1.2,20.5),)): b=text('t%d'%i,s,sz,.03,tx,font=HANDF);put(b,(-3.0,2.95,z),(math.pi/2,0,0));T.append((b,q))
    ck=lathe('chk',[(0,0),(.055,0),(.055,.55),(0,.55)],tx,12);W=[]
    g=np.random.default_rng(3)
    M=p.h.mats({'upperarm01.L':((0,1,0),28),'upperarm01.R':((0,1,0),-28)});J=lambda b:(np.array(M[b])@np.r_[p.h.head[b],1])[[0,2]]*.46+[-3.75,14.35]
    for b in(['spine02','neck01','head'],['spine02','shoulder01.L','lowerarm01.L','wrist.L'],['spine02','shoulder01.R','lowerarm01.R','wrist.R'],['spine02','spine05','upperleg01.L','lowerleg01.L','foot.L'],['spine02','spine05','upperleg01.R','lowerleg01.R','foot.R']):   # vessels inside the figure
        q=np.array([J(k) for k in b]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,d[-1],60);x=np.interp(u,d,q[:,0]);z=np.interp(u,d,q[:,1]);k=np.ones(9)/9;x[4:-4]=np.convolve(x,k,'valid');z[4:-4]=np.convolve(z,k,'valid');W.append(np.c_[x+.035*np.sin(u*9),np.full(60,2.92),z])
    RC=mat('rchalk',(.85,.10,.08),.9,emit=(1,.10,.06),es=.35)
    def fr(t):
        k=S(5.5,8.35,t);chalk('fig',O,k,.055);tip=O[int(k*(len(O)-1))]
        for i,w in enumerate(W):chalk('v%d'%i,w,S(7.95+.05*i,8.6+.05*i,t),.05,RC)
        for b,q in T:show(t>q,b)
        wv=.10*math.sin(19*t);at=V3(lerp(-1.3,tip[0],.42),2.25,np.clip(lerp(15.2,tip[2],.62),12.6,17.6))+V3(wv,0,wv*.7);hs=dict(at=at,x=(-.72,.55,.42),z=(.30,-.62,.72),pole=(.25,-.35,-1),curl=(.40,.48,.55,.62),thumb=(.75,.35));tl=S(8.0,8.35,t)*(1-0)
        p.act({'spine02':((0,0,1),-6),'neck01':((1,0,0),-3),'head':[((0,0,1),lerp(-14,44,tl)),((1,0,0),lerp(-4,2,tl))]},(2.55,.35,0),-1.28,{'R':hs},gaze=lerp((.10,-1,.0),(.12,-1,0),tl));f=p.bone('finger2-3.R',True);e=p.bone('finger1-3.R',True);c=(f+e)/2;d=nrm(V3(-.5,.8,.25));put(ck,c-d*.28,(0,0,0));ck.matrix_world=Matrix.Translation(tuple(c-d*.30))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()
        u=S(5.2,9.1,t);look(lerp((-4.0,-25.5,17.4),(-.9,-23.,16.),u),lerp((-1.0,2,15.6),(-.75,2,15.6),u),46,t,.004,roll=lerp(-.05,.04,u))
    return fr
def buff(name='p'):
    p=Person(name,'male',shirt=(.92,.66,.08),pants=(.05,.09,.25),sleeve='short',shoes=(.80,.80,.80));p.D=p.h.shape('male-muscle.target');return p
def floor(col=(.10,.42,.62)): 
    r=np.linspace(0,60,60);th=np.linspace(0,TAU,90,endpoint=False);Q,T=np.meshgrid(r,th,indexing='ij');a=np.clip(1-(Q/26)**2,0,1)**2;return mesh('floor',np.stack([Q*np.cos(T),Q*np.sin(T),0*T],-1).reshape(-1,3),woodfaces(60,90),mat('floor',(.62,.80,.90),.35,coat=.4))
def D_():                                               # fifty kilos of pure muscle
    world();light((-14,-20,30),(0,0,11),9500,9);light((16,-14,16),(0,0,10),3400,10,(1,.92,.84));light((4,16,26),(0,0,12),7000,8,(.8,.9,1));p=buff();pl=lathe('plate',[(0,0),(6.5,0),(6.8,-.3),(6.8,-1.0),(6.4,-1.2),(0,-1.2)],mat('plate',(.80,.82,.86),.25,coat=.8))
    def fr(t):
        k=.45*spring(9.24,t,.30,19)+.45*spring(9.66,t,.30,19)+.55*spring(10.34,t,.35,17);f=S(10.2,10.7,t);w=.05*math.sin(24*t)*math.exp(-6*max(t-10.4,0));P={'spine03':((1,0,0),-5*f),'spine01':((1,0,0),-6*f),'head':((1,0,0),-6*f+8*S(9.0,9.3,t)*(1-f)),'clavicle.L':((0,1,0),-6*f),'clavicle.R':((0,1,0),6*f)};H={}
        for sd,sg in(('L',1),('R',-1)):
            d=V3(sg*2.75,-1.3,10.1+.3*math.sin(5*t));q=V3(sg*4.3,-1.1,17.9);H[sd]=dict(at=lerp(d,q,f),x=lerp((-.1*sg,-.45,-1),(-.72*sg,-.15,.55),f),z=lerp((sg,-.35,0),(.35*sg,-.9,.35),f),pole=lerp((sg,.8,-.2),(sg,.1,-.5),f),curl=(.62,.66,.68,.70),thumb=(.7,.5))
        p.act(P,(0,0,0),.12*math.sin(2.2*t),H,extra=p.D*(1.25*k),gaze=(0,-1,-.25*(1-f)));u=S(8.8,11.3,t);j=.12*sum(math.exp(-9*max(t-a,0))*math.sin(60*t)*(t>a) for a in(9.24,9.66,10.34));look(lerp((-9,-36,13),(5,-31,9.5),u)+V3(j,0,j),lerp((0,0,12.2),(0,0,11.4),u),46,t,.004,roll=lerp(-.05,.05,u))
    return fr
def bubble(name,col=(.80,.81,.83)):
    """speech bubble with the claim written on it"""
    a=np.linspace(0,math.pi/2,9);w,h,r=3.2,1.75,.8;L=[]
    for cx,cz,s0 in((w-r,h-r,0),(-w+r,h-r,1),(-w+r,-h+r,2),(w-r,-h+r,3)):
        L+=[(cx+r*math.cos(q+s0*math.pi/2),cz+r*math.sin(q+s0*math.pi/2)) for q in a]
        if s0==2:L+=[(-1.1,-h),(-.75,-h-1.15),(-.1,-h)]
    o=extrude(name,[L],.35,mat('bub',col,.35,coat=.5),.10);t=text(name+'t','2x AROUND\nTHE EARTH!',.92,.06,mat('ink2',(.012,.016,.05),.6));return o,t
def E_():                                               # and everyone repeated it
    world();light((-9,-16,26),(0,0,16),3600,7);light((12,-12,17),(0,0,16),1300,8,(1,.92,.84));light((2,12,24),(0,0,16),2600,7,(.8,.9,1))
    Q=[Person('a','male',shirt=(.05,.24,.62)),Person('b','female',hair='bob',haircol=(.10,.03,.012),shirt=(.92,.72,.08),tone=(.86,.55,.42)),Person('c','male',hair='short',haircol=(.012,.010,.010),shirt=(.10,.48,.20),tone=(.40,.20,.125),eye=(.05,.025,.012))];X=[-3.9,0,3.9];tb=[11.28,11.72,12.12];g=np.random.default_rng(5);B=[];n=15
    base=bubble('bb')
    for i in range(n):
        if i==0:o,t_=base
        else:o=link(bpy.data.objects.new('bb%d'%i,base[0].data));t_=link(bpy.data.objects.new('bt%d'%i,base[1].data))
        if i<3:c=V3(X[i]*1.02+.55,-1.6-.3*i,20.0+.0*i);q=tb[i]+.05;s=.62
        else:c=V3(g.uniform(-5.0,5.0),-3.2-.55*(i-3),14.2+9.2*((i*5)%12)/12+g.uniform(-.5,.5));q=12.22+.066*(i-3);s=g.uniform(.62,.86)
        B.append((o,t_,c,q,s,g.uniform(-.16,.16)))
    def fr(t):
        for i,p in enumerate(Q):
            tk=S(tb[i],tb[i]+.08,t);jw=tk*(6.5+6.5*math.sin(24*t+i*2));p.act({'jaw':((1,0,0),jw),'head':[((0,0,1),[16,0,-16][i]*.8+4*math.sin(5*t+i)),((1,0,0),3*math.sin(9*t+i)*tk)],'neck01':((0,1,0),[-4,0,4][i])},(X[i],[.6,0,.6][i],[0,.9,0][i]),[.28,0,-.28][i],gaze=(.25*math.sin(3*t+i),-1,.05))
        for o,b,c,q,s,r in B:
            k=spring(q,t,.32,17);show(t>q,o,b);z=s*max(k,1e-3);M=Matrix.Translation(tuple(c+V3(0,0,.12*math.sin(4*t+c[0]))))@Matrix.Rotation(r+.03*math.sin(6*t+c[2]),4,'Y')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(z,4);o.matrix_world=M;b.matrix_world=M@Matrix.Translation((0,-.03,.24))
        u=S(11.0,13.3,t);look(lerp((-3,-23,17.2),(2.5,-29,18.2),u),lerp((-1.2,0,17.2),(0,0,18.0),u),46,t,.004,roll=lerp(.05,-.04,u))
    return fr
def F_():                                               # the same sum for a normal body
    world();light((-14,-20,30),(0,0,11),9500,9);light((16,-14,16),(0,0,10),3400,10,(1,.92,.84));light((4,16,26),(0,0,12),7000,8,(.8,.9,1));p=buff();V=p.h.V;b0=V[:,2].min() if False else -8.45;pl=lathe('plate',[(0,0),(6.5,0),(6.8,-.3),(6.8,-1.0),(6.4,-1.2),(0,-1.2)],mat('plate',(.80,.82,.86),.25,coat=.8));G=glow('scan',(.15,1,.55),2.2,.9);G2=glow('scan2',(.15,1,.55),1.,.16);rg=lathe('scan',[(5.0+.12*math.cos(a),.12*math.sin(a)) for a in np.linspace(0,TAU,13)],G,120);ds=lathe('scand',[(0,0),(5.0,0)],G2,120);ds.visible_shadow=rg.visible_shadow=False
    def fr(t):
        z=lerp(19.5,-1.2,S(13.75,15.2,t));k=1.45*sm(z+1.4,z-1.4,V[:,2]-b0+.0) ;f=1-S(14.1,14.9,t);P={'spine03':((1,0,0),-5*f),'spine01':((1,0,0),-6*f),'head':((1,0,0),-6*f+14*S(14.5,14.9,t)*(1-S(15.35,15.7,t)))};H={}
        for sd,sg in(('L',1),('R',-1)):
            d=V3(sg*2.6,-.5,9.5);q=V3(sg*4.3,-1.1,17.9);H[sd]=dict(at=lerp(d,q,f),x=lerp((-.05*sg,-.12,-1),(-.72*sg,-.15,.55),f),z=lerp((sg,-.25,0),(.35*sg,-.9,.35),f),pole=lerp((sg*.4,1,0),(sg,.1,-.5),f),curl=(lerp(.25,.62,f),)*4,thumb=(.4,.3))
        p.act(P,(0,0,0),.10*math.sin(2*t),H,extra=p.D*(1.25*k)[:,None],gaze=(0,-1,-.3*S(14.5,14.8,t)*(1-S(15.35,15.6,t))));put(rg,(0,0,z));put(ds,(0,0,z));show(-1<z<19.2,rg,ds);u=S(13.0,15.9,t);look(lerp((7,-37,13.5),(-5,-31,10.5),u),lerp((0,0,11.4),(0,0,10.2),u),46,t,.004,roll=lerp(.05,-.04,u))
    return fr
def G_():                                               # it shrinks to less than halfway
    space();g,c,h=earth();w=Wrap()
    def fr(t):
        turn(g,c,t-9);k=S(16.05,17.25,t);hd=lerp(TURNS,.44,k)+.02*math.sin(9*t)*math.exp(-5*max(t-17.2,0))*(t>17.2);w.set(lerp(TURNS,.67,k)+.02*math.sin(9*t)*math.exp(-5*max(t-17.2,0))*(t>17.2),t,.17+.03*k,1.,.33*k);u=S(15.6,18.4,t);a=lerp(.45,-.06,u);cam=V3(23*math.sin(a),-23*math.cos(a),lerp(7,3.5,u))*lerp(1.0,1.30,S(15.9,17.3,t));look(cam,(0,0,0),50,t,.003,roll=lerp(.08,-.05,u));halo(h,cam)
    return fr
def H_():                                               # down through an artery
    world(top=(.10,.01,.01),low=(.03,.0,.0),k=.15);n=360;X=np.linspace(-20,150,n);cx=lambda x:np.stack([x,5.5*np.sin(x*.035),4.5*np.sin(x*.027+1)],-1);A=np.linspace(0,TAU,150);G,T=np.meshgrid(X,A,indexing='ij');R=lerp(12.5,3.1,sm(95,140,G))-.8*np.abs(np.sin(G*.22+.3*np.sin(3*T)))**3-1.3*(fbm(G*.12+30,np.cos(T)*1.6+np.sin(T)*1.1+9,4)-.5);c=cx(G);p=c+np.stack([0*R,R*np.cos(T),R*np.sin(T)],-1)
    C=mix(np.broadcast_to(V3(.66,.16,.12),G.shape+(3,)),[.90,.42,.33],np.clip(fbm(G*.25+9,T*2.2+9,6)*1.5-.35,0,1));C=mix(C,[.38,.03,.03],sm(100,142,G)*.85);o=mesh('art',p.reshape(-1,3),gridfaces(n,150),mat('artw',rough=.22,coat=.9,bump=.2,bscale=.5,bdist=.3,attr=True),C.reshape(-1,3));N_=150;rb=RBC(N_);r=np.random.default_rng(6);x0=r.uniform(-20,150,N_);ra=np.sqrt(r.uniform(.10,1,N_))*9.6;an=r.uniform(0,TAU,N_);dr=r.normal(size=(N_,3));sp=r.uniform(.7,2.4,N_)
    L=[light((0,0,0),(1,0,0),1,2.,(1,.90,.84),'POINT') for i in range(3)]
    def fr(t):
        k=t-18.3;cam=lerp(0.,86.,S(18.0,20.75,t)*.97+.0)+4*k;x=(x0+34*k+20)%170-20;w=lerp(1,.24,sm(95,140,x));c=cx(x);C=c+np.stack([0*x,ra*w*np.cos(an+.3*k),ra*w*np.sin(an+.3*k)],1);D=np.stack([np.cos(sp*k*2+an),np.sin(sp*k*2+an)*np.cos(x0),np.sin(sp*k*2+an)*np.sin(x0)],1);d=np.linalg.norm(C-cx(np.array([cam]))[0],axis=1);rb.set(C,D+dr*.2,.12,wob=.05,t=t,size=np.clip((d-5.)/5,0,1)*.50)
        q=cx(np.array([cam,cam+22,cam-3,cam+30,cam+70]));L[0].location=tuple(q[2]+V3(0,2,5));L[0].data.energy=3800;L[1].location=tuple(q[3]);L[1].data.energy=6500;L[2].location=tuple(q[4]);L[2].data.energy=4500;look(q[0],q[1],24,t,.02,roll=.5*k)
    return fr
def capx(x): return np.stack([x,1.3*np.sin(x*.05+.6),2.4*np.sin(x*.043)],-1)
def I_():                                               # thinner than a hair
    world(top=(.60,.22,.17),low=(.24,.05,.05),k=.7);light((-60,-90,90),(0,0,0),190000,60);light((80,-60,10),(0,0,0),60000,60,(1,.86,.76));light((10,60,60),(0,0,0),90000,60,(1,.8,.75));wallback((.52,.15,.13),60,10,140,190,'back');n,k=520,220;Z=np.linspace(-150,150,n);T=np.linspace(0,TAU,k,endpoint=False);G,A=np.meshgrid(Z,T,indexing='ij');q=G/13+.65*(fbm(np.cos(A)*2.2+9,np.sin(A)*2.2+G*.03+9,3)-.5)*2;f=q-np.floor(q);e=fbm(np.cos(A)*3+np.floor(q)*3.1+20,np.sin(A)*3+20,5);R=36*(1+.045*(1-f)**1.2+.02*(e-.5));C=mix(np.broadcast_to(V3(.115,.048,.018),G.shape+(3,)),[.30,.14,.055],(1-f)**2*.8+.3*(e-.4));C=mix(C,[.03,.012,.006],np.exp(-(f/.05)**2)*.8)
    hr=mesh('hair',np.stack([R*np.cos(A),R*np.sin(A),G],-1).reshape(-1,3),woodfaces(n,k)[:,::-1],mat('hairm',rough=.34,coat=.4,attr=True),C.reshape(-1,3));hr.matrix_world=Matrix.Translation((-24,14,0))@Matrix.Rotation(.16,4,'Y');X=np.linspace(-160,160,420);P=np.stack([22+5*np.sin(X*.045)+0*X,-12+4*np.sin(X*.03+1),X],1);cw=glass('cw',(1,.55,.5),.35,.62);tubes('cap',[P],[np.full(420,3.7)],cw,28);rb=RBC(30)
    def fr(t):
        s=((np.arange(30)*11.0+26*(t-20)+160)%330)-165;c=np.stack([22+5*np.sin(s*.045),-12+4*np.sin(s*.03+1),s],1);c2=np.stack([22+5*np.sin((s+1)*.045),-12+4*np.sin((s+1)*.03+1),s+1],1);rb.set(c,c2-c,.95,2.05,wob=.04,t=t);u=S(20.1,22.6,t);look(lerp((-40,-250,40),(34,-92,-6),u),lerp((-4,0,8),(17,-8,2),u),46,t,.004,roll=lerp(-.12,.10,u))
    return fr
def scene(n,seed,x0,x1,op):
    """a capillary cut open: wide on the left (and right if op), narrow in the middle"""
    world(top=(.60,.22,.17),low=(.24,.05,.05),k=.75);wallback((.55,.16,.14),24,6,120,60,'back');strands('st',30,seed,((-50,9,-30),(110,20,30)),(.30,.85),(.72,.27,.23),(1,0,.3),1.6,None,75.);X=np.linspace(x0,x1,560);Ri=2.5+5.4*sm(-1,-17,X)+(5.6*sm(op,op+16,X) if op else 0);halftube('capw',X,Ri,Ri+1.25,-1.75,1.75,mat('capw',rough=.26,coat=.8,bump=.15,bscale=.6,bdist=.2,attr=True),(.80,.30,.27),(.96,.60,.52),110,capx,nuc=16,seed=seed);return X,Ri
def cells(rb,x,t,g,op=None):
    k=sm(-10,2.5,x)*(1-(sm(op-1,op+7,x) if op else 0));wide=sm(-2,-16,x)+(sm(op,op+14,x) if op else 0);c=capx(x);c[:,2]+=wide*3.2*np.sin(g[0]+x*.11);c[:,1]+=wide*1.2*np.cos(g[1]+x*.13);d=capx(x+.5)-capx(x-.5);tl=wide[:,None]*np.stack([.0*x,.7*np.sin(g[1]*3+t*2.2),1.1*np.cos(g[0]*2+t*2.6)],1);rb.set(c,d/np.linalg.norm(d,axis=1)[:,None]+tl*1.3,k,1.38,D0=8.5,wob=.05*(1-k)+.02,t=t)
def J_():                                               # bend ...
    X,Ri=scene(18,3,-46,44,None);light((-22,-34,34),(0,0,0),21000,14);light((30,-26,6),(4,0,0),8000,16,(1,.86,.76));light((-6,-6,26),(0,0,0),5000,10,(1,.8,.75));rb=RBC(15);r=np.random.default_rng(4);g=r.uniform(0,6,(2,15));i=np.arange(15)
    def fr(t):
        q=t-22.42;s=9.6*(i-9.0)+13.*q;x=np.where(s<-9,-9+(s+9)*.92,s);cells(rb,x+.5*np.sin(5*t)*np.exp(-((x+3)/4)**2),t,g);u=S(22.2,24.5,t);look(lerp((-27,-46,10),(-13,-31,5),u),lerp((-7,0,0),(-.5,0,0),u),46,t,.004,roll=lerp(-.08,.05,u))
    return fr
def K_():                                               # ... and squeeze through one at a time
    X,Ri=scene(18,8,-30,96,46);light((20,-34,36),(24,0,0),21000,16);light((66,-26,6),(40,0,0),9000,18,(1,.86,.76));light((40,-6,26),(40,0,0),6000,12,(1,.8,.75));rb=RBC(17);r=np.random.default_rng(9);g=r.uniform(0,6,(2,17));i=np.arange(17)
    def fr(t):
        q=t-24.3;x=9.2*(i-7.)+17.*q+.9*np.sin(6*t+i*2.1)*.5;cells(rb,x,t,g,46);u=S(24.0,27.2,t);look(lerp(lerp((2,-32,6),(48,-44,9),u),lerp((40,-46,8),(80,-25,5),u),u),lerp((13,0,0),(51,0,0),u),46,t,.004,roll=lerp(.06,-.06,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(26.95,29.77,31.4,follow.cells,top=(.55,.10,.12),low=(.14,.012,.03))
    run({**dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_),'Z':Z_},CUT+[31.4],exposure=-.05)
