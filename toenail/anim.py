"""Vertical reel: why cutting the corner of an ingrown toenail makes it worse. Right-hand side of the nail (x > 0) is the ingrown one.
x = across the nail, y = tip (-) to foot (+), z up, 1 unit = 4 mm. See kit.py for usage."""
import sys,os;H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_+'/..')
from wet import *
X_={};exec(open(H_+'/cues.py').read(),X_);CUT=X_['CUT'];NM='ABCDEFGHIJK'
NW_,XC,XS,YR=2.28,1.38,1.95,2.75                       # half width of the nail, where the strip is cut, plane of the cut-open views, back end of the root
def day(): world(top=(.16,.60,.88),low=(.03,.38,.72),k=.62)
def lamps(e=1.,c=(0,0,0)): c=V3(*c);light(c+V3(-11,-15,17),c,2300*e,6,(1,.95,.88));light(c+V3(15,-10,8),c,900*e,7,(.86,.94,1));light(c+V3(3,17,13),c+V3(0,0,1),1500*e,6,(.80,.92,1))
def move(q,t,a,b,ta,tb,lens=50): i=NM.index(q);u=S(-.15,1.15,(t-CUT[i])/(CUT[i+1]-CUT[i]));look(lerp(a,b,u),lerp(ta,tb,u),lens,t,.0015)
# ---------- shapes ----------
def loc(o,l=(0,0,0),r=(0,0,0)): o.matrix_parent_inverse.identity();o.matrix_basis=Matrix.Translation(l)@Matrix.Rotation(r[1],4,'Y')   # a part inside its tool
def zn(x,y): x=np.asarray(x,float);y=np.asarray(y,float);return 2.36-x*x/7.6-.0055*x**4-.026*(y-1.)**2-.10*np.maximum(y-1.5,0)**2
cutic=lambda x:1.45-.085*x*x
def toe2(p,c,k=1.):                                     # a small toe with a bent knuckle
    X,Y,Z=[(p[i]-c[i])/k for i in range(3)];q=(X,Y,Z);d=ell(q,(0,0,-.35),(2.05,2.5,1.75));d=smin(d,seg(q,(0,.8,0),(0,5.6,1.5),1.62,1.72),1.);d=smin(d,seg(q,(0,5.6,1.5),(0,15,.4),1.66,2.),.7);return d*k
SMALL=[((-5.95,-.6,-.35),1.),((-10.1,1.4,-.5),.94),((-13.9,4.4,-.7),.88),((-17.3,8.0,-.9),.84)]
def body(p):
    X,Y,Z=p;d=ell(p,(0,-.2,-.12),(3.28,3.75,2.80));d=smin(d,seg(p,(0,1.5,-.05),(0,7.2,.45),2.72,2.62),1.3);d=smin(d,seg(p,(0,7.,.45),(-.6,17,.6),2.62,3.5),1.)
    w=Y+.35*np.sin(X*1.1+.6)+.12*np.sin(X*3.1)
    for y0,a in((5.5,.075),(6.15,.11),(6.75,.10),(7.4,.06)):d=d+a*np.exp(-((w-y0-.12*np.sin(X*1.7+y0*3))/.13)**2)*sm(.2,1.6,Z)
    return d
def toe(p,swell=1.,slot=0.,heal=0.,xr=None):
    """big toe with the bed the nail lies in. swell: inflamed side; slot: height of the empty pocket left by the strip; heal: the narrower nail"""
    X,Y,Z=p;d=body(p);zt=zn(X,Y);R=NW_ if not heal else XC
    def side(s,R):
        y=np.clip(Y,-2.3,2.1);return np.sqrt((X-s*(R+.34))**2+((Y-y)*.8)**2+(Z-(zn(R,y)+.02+.16*heal))**2)-.50
    d=smin(d,side(-1,NW_),.9);d=smin(d,side(1,R)-.10*heal,.9 if not heal else .6);d=smin(d,np.sqrt((Y-cutic(X)-.75)**2*.55+(Z-zn(X,1.9)+.10)**2+np.maximum(np.abs(X+(NW_-R)/2)-1.5,0)**2)-.40,.8)
    if swell:d=smin(d,ell(p,(2.5,-1.25,1.36),(1.10*swell,2.75,1.14*swell)),1.0)
    wr=R-(.16 if not swell else .72-.26*sm(.2,1.5,Y));V=np.maximum(np.maximum(X-wr,-X-NW_+.20),np.maximum(Y-cutic(X),zt-.11-Z));d=smax(d,-V,.24)
    if slot:
        h=slot*sm(YR+.3,1.,Y);V=np.maximum(np.maximum(XC+.02-X,X-NW_-.02),np.maximum(np.maximum(Y-YR-.1,-2.6-Y),np.maximum(zt-.12-Z,Z-zt-h)));d=smax(d,-V,.05)
    return d
def foot(p):
    X,Y,Z=p;d=None
    for c,k in SMALL:q=toe2(p,c,k);d=q if d is None else np.minimum(d,q)
    dor=smin(seg(p,(-1.2,17,1.2),(-3,42,9.5),4.4,6.2),seg(p,(-13,19,.2),(-10,42,6.),3.6,5.5),5.);dor=smin(dor,seg(p,(-7,17,.9),(-7,42,9.),3.6,6.5),4.);return smin(smin(d,toe(p),.5),dor,2.4)
TONE=V3(.80,.47,.345)
def skincol(swell=1.,heal=0.):
    def c(v):
        x,y,z=v.T;q=n3(v+30,.55,3,4);q2=n3(v+50,2.4,5,3);C=mix(np.broadcast_to(TONE,v.shape),TONE*V3(1.02,.84,.80),np.clip(q*1.6-.3,0,1));C=mix(C,TONE*V3(.86,.74,.70),np.clip(q2*1.4-.5,0,1)*.35);C=mix(C,TONE*V3(1.05,.80,.76),sm(-1.,-3.6,y)*.6)
        zt=zn(x,y);rim=np.exp(-((y-cutic(x)-.10)/.16)**2)*(np.abs(x)<2.2)*sm(.5,.0,np.abs(z-zt));C=mix(C,TONE*V3(.98,.70,.66),rim*.7)
        if swell:
            r=np.sqrt(((x-2.5)/1.5)**2+((y+1.1)/2.5)**2+((z-1.9)/1.6)**2);C=mix(C,[.80,.13,.09],swell*.86*sm(1.45,.35,r));C=mix(C,[.60,.03,.03],swell*.7*np.exp(-((x-1.72)/.16)**2-((y+1.25)/1.1)**2)*sm(-.3,.1,z-zt))
        bed=sm(.05,-.03,z-zt+.03)*(x<(XC if heal else NW_)+.05)*(x>-NW_-.03)*(y<cutic(x)+.02)*(z>zt-.6)*(y>-2.5);C=mix(C,mix(np.broadcast_to(V3(.70,.17,.14),v.shape),[.86,.40,.34],np.clip(q2*1.5-.3,0,1)),bed);return C
    return c
def skinm():
    """skin with the fine criss-cross lines and pores seen up close"""
    if 'toeskin' in MC:return MC['toeskin']
    m=wet('toeskin',sss=.16,scale=.16,rough=.50,cap=0,cscale=.55,fine=8,bump=.30,bdist=.02,coat=.05,var=.06);n=m.node_tree.nodes;L=m.node_tree.links.new;N=n.new;r=N('ShaderNodeAttribute');r.attribute_name='rest';b0=[q for q in n if q.type=='BUMP'][0]
    w=N('ShaderNodeTexNoise');w.inputs['Scale'].default_value=2.2;L(r.outputs['Vector'],w.inputs['Vector']);vm=N('ShaderNodeVectorMath');vm.operation='MULTIPLY_ADD';L(w.outputs['Color'],vm.inputs[0]);vm.inputs[1].default_value=(.35,)*3;L(r.outputs['Vector'],vm.inputs[2]);prev=b0
    for sc_,st,hi in((5.2,.55,.10),(11.,.40,.14)):
        v=N('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=sc_;mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.,1.7,1.);L(vm.outputs[0],mp.inputs[0]);L(mp.outputs[0],v.inputs['Vector']);q=N('ShaderNodeMapRange');q.inputs[2].default_value=hi;L(v.outputs['Distance'],q.inputs[0])
        k=N('ShaderNodeBump');k.inputs['Strength'].default_value=st;k.inputs['Distance'].default_value=.022;L(q.outputs[0],k.inputs['Height']);L(prev.outputs[0],k.inputs['Normal']);prev=k
    I=n.get('Principled BSDF').inputs;L(prev.outputs[0],I['Normal']);L(prev.outputs[0],I['Coat Normal']);return m
BOX=((-3.62,-4.6,-3.6),(4.7,9.,4.2))
def bigtoe(name='toe',h=.06,cut=None,y1=9.,**k):
    hi=(BOX[1][0],y1,BOX[1][2]);f=(lambda p:np.maximum(toe(p,**k),p[0]-cut)) if cut is not None else (lambda p:toe(p,**k));return sdf(name,f,BOX[0],hi,h,skinm(),skincol(k.get('swell',1.),k.get('heal',0.)))
def restfoot(h=.15,**k):
    lo,hi=(-21.,-4.,-4.6),(5.,34.,15.5);ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)];P=np.meshgrid(*ax,indexing='ij');F=foot(P);X,Y,Z=P;F=np.where((X>-3.6)&(Y<8.85),np.nan,F).astype(np.float32);v,fc,_,_=marching_cubes(F,0,spacing=(h,)*3);ok=~np.isnan(v).any(1);fc=fc[ok[fc].all(1)];v=np.nan_to_num(v)+np.array(lo)
    o=mesh('foot',v,fc[:,::-1],skinm(),skincol(0.)(v));nm=nailm()
    for i,(c,k) in enumerate(SMALL):
        u,w=np.meshgrid(np.linspace(-1,1,40),np.linspace(0,1,40),indexing='ij');x=u*1.18;y=.9-.12*x*x-2.25*w-.0*x;z=1.50-.16*x*x-.10*(y-.3)**2-.03*x**4;V=np.stack([x,y,z],-1)*k+V3(*c);C=mix(np.broadcast_to(V3(.88,.56,.48),x.shape+(3,)),[.93,.84,.74],sm(.86,.95,w));mesh('sn%d'%i,V,gridfaces(40,40),nm,C.reshape(-1,3))
    return o
# ---------- the nail ----------
def nailm(): return mat('nail',rough=.27,coat=.7,sss=.10,attr=True)
def edge_ok(x): return -2.95+.05*x*x                     # cut straight across
def edge_in(x): return -2.95+.05*x*x+1.0*sm(1.45,2.2,x)   # corner rounded off
def edge_cut(x,g=0.):                                     # corner cut deep, with the spike that the clipper missed
    c=np.where(x<.72,-2.95+.05*x*x,-2.92+(x-.72)*2.05);s=np.clip(1-np.abs(x-2.13)/.135,0,1);return c+(-2.42-c)*np.where(s>0,s**.55,0)-g
def nail(name,x0,x1,edge,nu=170,nv=130,th=.10,gap=None,lift=None,bare=0.,root=None,side=None):
    """a plate between x0 and x1. gap(y): opens the side wall where the strip is being cut; bare: 1 = seen on its own, without the pink bed shining through"""
    u=np.linspace(0,1,nu);w=np.linspace(0,1,nv);U,W_=np.meshgrid(u,w,indexing='ij');x=x0+(x1-x0)*U;yr=YR-.10*x*x;ye=edge(x);y=yr+(ye-yr)*W_
    if gap is not None:x=x+gap(y)*np.exp(-np.abs(U-(1 if side=='r' else 0))*(x1-x0)/.10)*(-1 if side=='r' else 1)
    rid=.010*(fbm(x*7+40,y*.10+9,3,2)-.4)+.004*(fbm(x*17+40,y*.12+9,4,2)-.4);e=np.minimum(np.minimum(W_*(yr-ye),(1-W_)*(yr-ye)),9)*0+1;tp=zn(x,y)+rid;thn=th*(.45+.55*sm(0,.25,1-W_))*(.5+.5*sm(NW_,NW_-.25,np.abs(x)));T=np.stack([x,y,tp],-1);B=np.stack([x,y,tp-thn],-1)
    q=n3(T+20,.9,3,3);C=mix(np.broadcast_to(V3(.95,.55,.46),x.shape+(3,)),[.90,.44,.36],.15*np.clip(q*1.5-.35,0,1));lun=sm(.12,-.10,np.hypot(x*.62,(y-cutic(x)*0-1.75))-1.12);C=mix(C,[1.,.80,.72],lun*.75);fr=sm(-2.05-.0*x,-2.35,y+.10*np.cos(x*1.6)+.03*np.sin(x*9));C=mix(C,[1.,.95,.80],fr)
    st=.5+.5*(vnoise(x*14+10,y*.2+3,8)-.5)*2;horn=mix(np.broadcast_to(V3(.93,.83,.66),C.shape),[.84,.68,.48],np.clip(st*.8,0,1));C=C*(1-bare)+horn*bare;C=C*(1-.05*(st[...,None]-.5));n=nu*nv;F=gridfaces(nu,nv,True);G=gridfaces(nu,nv)+n;i=np.arange(n).reshape(nu,nv);S_=[]
    for a in(i[0],i[:,-1],i[-1][::-1],i[:,0][::-1]):S_.append(np.stack([a[:-1],a[1:],a[1:]+n,a[:-1]+n],-1))
    V=np.concatenate([T.reshape(-1,3),B.reshape(-1,3)]);return mesh(name,V,np.concatenate([F,G]+S_)[:,::-1],nailm(),np.concatenate([C.reshape(-1,3),horn.reshape(-1,3)*.97]))
# ---------- the cut-open toe, seen from +x ----------
def bone(p): return smin(smin(ell(p,(0,-1.0,-.25),(1.35,1.0,.62)),seg(p,(0,-.8,-.25),(0,3.2,-.25),.72,.80),.5),ell(p,(0,4.1,-.2),(2.12,1.05,1.15)),.6)
class Face:
    """the flat cut at x = XS with skin layers, fat, bone, nail bed and the root's growth zone"""
    def __init__(s,h=.0155,y1=9.,**k):
        y,z=np.arange(-4.5,y1,h),np.arange(-3.5,4.2,h);Y,Z=np.meshgrid(y,z,indexing='ij');f=lambda Y,Z:toe((np.full_like(Y,XS),Y,Z),**k);d=f(Y,Z);gy,gz=np.gradient(d,h);m=(d>0)&(d<h*1.6);q=gy**2+gz**2+1e-6;Y2=np.where(m,Y-d*gy/q,Y);Z2=np.where(m,Z-d*gz/q,Z);F=gridfaces(len(y),len(z));F=F[(d.ravel()[F]<h*1.6).all(1)];u=np.unique(F);r=np.full(d.size,-1);r[u]=np.arange(len(u));s.F=r[F]
        Y,Z,d=Y2.ravel()[u],Z2.ravel()[u],d.ravel()[u];s.Y,s.Z=Y,Z;dep=np.maximum(-d,0);C,H=layers(Y*3.2+40,np.minimum(dep*4.6,2.3),derm=2.9,epi=.30);w1,w2=worley(Y*1.9+40,Z*1.9+40,51);g1,_=worley(Y*5.5+40,Z*5.5+40,53);fc=mix(np.broadcast_to(V3(.92,.60,.17),C.shape),[.99,.79,.36],np.clip(1-g1*1.1,0,1));fc=mix(fc,[.90,.56,.36],np.exp(-((w2-w1)/.09)**2)*.7);fm=sm(.60,.66,dep+.10*(fbm(Y*1.3+9,Z*1.3+9,6)-.47));C=mix(C,fc,fm);H=H*(1-fm)+fm*(.55*np.clip(1-w1**2*1.3,0,1)+.16*np.sqrt(np.clip(1-(g1*1.15)**2,0,1)));zt=zn(XS,Y)
        bd=bone((np.full_like(Y,XS),Y,Z));mar=mix(np.broadcast_to(V3(.72,.24,.16),C.shape),[.95,.78,.55],sm(.10,.34,worley(Y*3.6+40,Z*3.6+40,5)[0]));bc=mix(mar,[.95,.87,.70],sm(-.20,-.12,bd));C=mix(C,bc,sm(.015,-.015,bd))
        un=zt-.11-Z;s.un=un;on=(Y<YR+.1)&(Y>-2.6);bed=on*sm(.36,.30,un)*sm(-.14,-.10,un);C=mix(C,mix(np.broadcast_to(V3(.80,.30,.27),C.shape),[.92,.52,.46],np.clip(fbm(Y*9+40,Z*2+40,7)*1.6-.35,0,1)),bed*.9)
        s.mx=sm(1.,.66,np.hypot((Y-1.85)/1.5,(un-.08)/.40)+.5*(fbm(Y*3+40,Z*3+40,17)-.47))*(d<.0)
        s.C=C.astype(np.float32);s.H=H*.16*(1-sm(.02,-.02,bd));s.m=wet('facem',sss=.12,scale=.08,rough=.30,cap=0,cscale=1.2,fine=9,bump=.18,bdist=.02,coat=.55,var=.05);s.set()
    def set(s,red=0.,tip=(-2.4,1.2),r=1.3,mat_=0.,white=0.,push=0.):
        """red: inflammation around the spike's tip; mat_: growth zone tinted; white: growth zone after the chemical; push: tissue pressed away by the spike"""
        C=s.C;Y,Z=s.Y.copy(),s.Z.copy();g=np.hypot(Y-tip[0],(Z-tip[1])*1.15)
        if red:C=mix(C,C*V3(1.1,.26,.22)+V3(.16,0,0),np.clip(red*sm(r,.1,g),0,1))
        if mat_:C=mix(C,[.96,.42,.50],s.mx*mat_*.9)
        if white:C=mix(C,[.97,.95,.90],s.mx*np.clip(white*1.6-.6*np.abs(Y-1.2)/1.6,0,1))
        k=np.exp(-(g/.35)**2)*push;Y=Y-k*.5;s.o=mesh('face',np.stack([XS+.002+s.H,Y,Z],-1),s.F,s.m,C);return s.o
def hairs(n=70):
    r=np.random.default_rng(4);P=[];R=[]
    for i in range(n):
        x,y=r.normal(-.1,.9),r.uniform(8.6,13.5);zz=np.linspace(6,0,300);d=body((np.full(300,x),np.full(300,y),zz));z=zz[np.argmax(d<0)];a=V3(x,y,z-.05);L=r.uniform(.5,1.0);e_=.25*x+r.normal(0,.10);b=V3(x+e_*.4,y-L*.6,z+.28);c=V3(x+e_,y-L*1.2,z+.10);q=np.linspace(0,1,10)[:,None];P.append(a*(1-q)**2+2*b*q*(1-q)+c*q*q);R.append(.012*np.linspace(1,.25,10))
    return tubes('hair',P,R,mat('hairm',(.10,.05,.03),.5),5)
# ---------- tools; every tool points along +x of its own frame, tip at the origin ----------
def steel(): return mat('steel',(.78,.80,.84),.20,metal=.85,coat=.4)
def grp(name,obs):
    e=bpy.data.objects.new(name,None);link(e)
    for o in obs:o.parent=e
    return e
def rod(name,P,R,m,n=24): return tubes(name,[np.asarray(P,float)],[np.asarray(R,float)],m,n)
def elevator():
    t=np.linspace(-math.pi/2,math.pi/2,24);o=[(-.45+.45*math.cos(a),.42*math.sin(a)) for a in t]+[(-4.,.30),(-4.,-.30)];b=extrude('elb',[o],.075,steel(),.02);h=rod('elh',[(-3.8,0,0),(-4.4,0,0),(-5.2,0,0),(-6,0,0),(-17,0,0)],[.16,.26,.30,.42,.42],steel());k=[rod('elk%d'%i,[(-7-.34*i,0,0),(-7.16-.34*i,0,0)],[.47,.47],steel()) for i in range(12)];return grp('elev',[b,h]+k)
def jaws(name,prof,w,hl=15.,ring=False,bev=.05):
    """two mirrored halves that turn about a pin. prof: outline of the upper half in x-z"""
    out=[]
    for s_ in(1,-1):
        b=extrude(name+('u' if s_>0 else 'l'),[[(x,z*s_) for x,z in prof]],w,steel(),bev);b.data.transform(Matrix.Rotation(math.pi/2,4,'X'));e=grp(name+'e%d'%s_,[b]);out.append(e)
    return out
def clipper():
    """nail clipper: two curved cutting edges that meet at the tip, a lever on top"""
    P=[(0,.02),(-.10,.30),(-.55,.62),(-1.6,.80),(-4,.86),(-13,.62),(-13,.42),(-4,.62),(-1.7,.56),(-.75,.36),(-.22,.03)];out=[]
    for s_ in(1,-1):
        b=extrude('cl%d'%s_,[[(x,z*s_) for x,z in P]],2.7,steel(),.04);b.data.transform(Matrix.Rotation(math.pi/2,4,'X'));v=verts(b).copy();v[:,0]-=.16*(1-(v[:,1]/1.35)**2)*-1*sm(-1.2,0,v[:,0]);mesh('cl%d'%s_,v);out.append(b)
    lev=extrude('cll',[[(-2.2,1.0),(-1.9,1.22),(-4,1.75),(-12.5,2.7),(-12.6,2.5),(-4,1.5)]],1.9,steel(),.04);lev.data.transform(Matrix.Rotation(math.pi/2,4,'X'));pn=rod('clp',[(-2.3,0,-1.0),(-2.3,0,1.35)],[.28,.28],steel());return grp('clip',out+[lev,pn]),out,lev
def place2(e,tip,d,roll=0.,s=1.): return place(e,tip,d,roll,s)
# ---------- shots ----------
RED=lambda e=2.2,n='hotm':glow(n,(1.,.10,.04),2.2,.0,edge=e)
def edge_strip(x): q=np.clip((x-XC)/(2.13-XC),0,1);return -1.25-1.22*q**2.1+1.5*np.clip((x-2.13)/.15,0,1)**1.3   # the strip on its own: one long sharp corner
def split(gap=None,es=None): a=nail('n',-NW_,XC,edge_cut,gap=gap,side='r');b=nail('st',XC,NW_,es or edge_cut,nu=130,gap=gap,side='l');return a,b
def B_():                                               # so you cut the corner deeper
    day();lamps(1.);bigtoe();restfoot();c,bl,lev=clipper();T=(3.05,)
    cor=nail('co',.95,2.0,lambda x:np.maximum(edge_in(x),-3.),nu=90,nv=40);v0=None
    def chip():                                         # the piece that comes off: between the old and the new edge
        u,w=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,40),indexing='ij');x=.74+1.26*u;a=edge_in(x);b=np.minimum(a+1e-3,a)*0+np.maximum(edge_cut(x),a+.02);y=a+(b-a)*w;z=zn(x,y);P=np.stack([x,y,z],-1);Q=P-V3(0,0,.07);return np.concatenate([P.reshape(-1,3),Q.reshape(-1,3)]),np.concatenate([gridfaces(60,40),gridfaces(60,40,True)+2400])
    show(False,cor);v,f=chip();ce=v.mean(0);ch=mesh('chip',v-ce,f,nailm(),np.broadcast_to(V3(.95,.86,.70),v.shape));ch.data.materials[0]=nailm()
    def fr(t):
        k=S(1.55,2.75,t);o=S(3.45,4.3,t);sq=S(2.85,3.08,t)*(1-S(3.3,3.6,t));cutd=t>=T[0];tip=V3(1.42,-1.75,float(zn(1.42,-1.75))-.02);d=nrm(V3(-.42,.90,-.06));off=(1-k)*9+o*7;place2(c,tip-d*off+V3(0,0,-.02),d,0.,.56)
        for b,s_ in zip(bl,(1,-1)):loc(b,(0,0,(.24-.24*sq)*s_),(0,.03*(1-sq)*s_,0))
        loc(lev,(0,0,0),(0,.05*(1-sq),0));nail('n',-NW_,NW_,edge_cut if cutd else edge_in);q=max(t-T[0],0);show(cutd,ch);put(ch,tuple(ce+V3(1.9*q,-3.4*q,5.2*q-7*q*q)),(5*q,3*q,7*q));move('B',t,(1.5,-15,13),(4.,-13,12),(.8,-.9,1.4),(1.3,-1.0,1.3))
    return fr
def sect(h=.07,gh=.0155,**k): t_=bigtoe(h=h,cut=XS,**k);f=Face(gh,**k);return t_,f
def C_():                                               # cut open: the spike under the skin
    day();lamps(.9,(1,0,0));light((17,-3,9),(2,0,0),900,6);_,f=sect();nail('n',-NW_,NW_,edge_cut);g=ball('g',(2.35,-2.25,1.15),(.42,.42,.42),RED(),4);g.visible_shadow=False
    def fr(t):
        k=S(5.1,5.5,t);setalpha(MC['hotm'],k*(.55+.25*math.sin(9*t)));f.set(red=.75*k,tip=(-2.5,1.2),r=.9);pin('sp',(2.16,-2.35,float(zn(2.16,-2.35))));move('C',t,(11,-14,9),(15.,-5.5,4.6),(1.2,-.7,1.1),(1.6,-1.3,1.0))
    return fr
def D_():                                               # it keeps growing and stabs deeper
    day();lamps(.9,(1,0,0));light((17,-3,9),(2,0,0),900,6);_,f=sect(.07,.011);g=ball('g',(2.35,-2.25,1.15),(.5,.5,.5),RED(),4);g.visible_shadow=False
    def fr(t):
        k=.85*S(7.6,9.9,t);nail('n',-NW_,NW_,lambda x:edge_cut(x,k));y=-2.42-k;z=float(zn(2.13,y));p=.5+.5*math.sin(2*math.pi*(t-7.5)/.75);setalpha(MC['hotm'],.5+.35*p);put(g,(2.3,y+.05,z-.05),(0,0,0),.45+.28*k+.10*p);f.set(red=.7+.3*k,tip=(y,z),r=.9+1.3*k,push=.25*p*k);pin('gr',(2.1,.2,float(zn(2.1,.2))));move('D',t,(15.,-5.,4.4),(11.5,-6.2,3.2),(1.7,-1.6,1.0),(1.9,-2.3,.9))
    return fr
def E_():                                               # numb the toe
    day();lamps(1.);o=bigtoe(h=.07);restfoot();hairs();nail('n',-NW_,NW_,edge_cut);g,fill=syringe('syr',.055,3.4,.80,hub=(.95,.45,.05));tint(MC['blood_syr'],(.75,.90,1.));v=verts(o).copy();c=skincol(1.)(v);w_=v[:,1]+.5*(n3(v+5,.7,3,2)-.47);d=nrm(V3(-.62,.22,-.60));z_=np.linspace(5,0,400);b=body((np.full(400,2.0),np.full(400,8.0),z_));e=V3(2.0,8.0,z_[np.argmax(b<0)])
    def fr(t):
        k=S(10.25,10.7,t);tip=e-d*(5*(1-k))+d*.55*k;[place(q,tip,d) for q in g] if isinstance(g,(list,tuple)) else place(g,tip,d);fill(.75-.55*S(10.7,11.6,t));y=8.8-13.5*S(10.75,11.7,t);a=sm(y,y+1.6,w_);front=np.exp(-((w_-y-.6)/.7)**2);mesh('toe',v,col=mix(mix(c,[.40,.62,.95],a*.42),[.55,.85,1.],front*.55*S(10.75,10.9,t)));move('E',t,(10,-14,15),(10.5,-11.5,14),(2.4,3.6,1.2),(2.7,4.3,1.2))
    return fr
def F_():                                               # a flat tool under the edge
    day();lamps(1.);bigtoe(h=.055,slot=.10);restfoot();nail('n',-NW_,XC,edge_cut);e=elevator()
    def fr(t):
        k=S(11.75,12.9,t);l=.10*S(12.5,13.2,t);y=-4.2+5.4*k;p=V3(1.72,y,float(zn(1.72,y))-.14);d=nrm(V3(-.03,1.,.04-.10*(1-k)));place2(e,p,d,-.24);o=nail('st',XC,NW_,edge_cut,nu=130);v=verts(o).copy();v[:,2]+=l*sm(1.2,-2.6,v[:,1]);mesh('st',v);move('F',t,(8.,-15,8),(8.5,-12,6.),(1.2,-1.6,1.4),(1.4,-1.0,1.5))
    return fr
def splitter():                                         # one flat blade under the nail, one cutting blade above it
    U=extrude('spu',[[(0,.03),(-3.2,.95),(-9.,1.5),(-18,2.6),(-18,2.0),(-9,.8),(-3.4,.20),(0,0)]],.20,steel(),.03);D=extrude('spd',[[(.1,-.10),(-3.2,-.30),(-9.,-1.2),(-18,-2.6),(-18,-2.0),(-9,-.5),(-3.4,-.06),(.1,-.04)]],.55,steel(),.02)
    for b in(U,D):b.data.transform(Matrix.Rotation(math.pi/2,4,'X'))
    pn=rod('spn',[(-9,-.55,0),(-9,.55,0)],[.42,.42],steel());e=grp('spl',[U,D,pn]);return e,U,D
def snips(t,a,b,n=5): u=min(max((t-a)/(b-a),0),.9999)*n;i=int(u);f=u-i;return (i+S(.35,.95,f))/n,.5+.5*math.cos(TAU*f)   # how far along, how open
def G_():                                               # cut a thin strip
    day();lamps(1.);bigtoe(h=.055,slot=.10);restfoot();e,U,D=splitter()
    def fr(t):
        k,op=snips(t,13.5,15.1,4);y=-2.95+3.9*k;gp=lambda Y:.035*sm(y+.08,y-.08,Y);split(gp);p=V3(XC,y,float(zn(XC,y))-.02);place2(e,p,nrm(V3(.02,1.,.16)),-.20);loc(U,(0,0,0),(0,.07*op,0));loc(D,(0,0,0),(0,-.02*op,0));move('G',t,(6.5,-14,12),(5.,-11.5,11.5),(1.,-1.,1.5),(1.1,-.3,1.6))
    return fr
def H_():                                               # down to the root under the skin
    day();lamps(.9,(1,0,0));light((17,-3,9),(2,0,0),900,6);_,f=sect(.07,.011,slot=.10);e,U,D=splitter();R=glow('rt',(1.,.80,.20),1.6,.0,edge=1.5);g=ball('rg',(XS,2.0,1.95),1.,R,4);g.visible_shadow=False
    def fr(t):
        k,op=snips(t,14.8,16.35,3);y=.6+2.2*k;nail('n',-NW_,NW_,edge_cut);zz=float(zn(XS,y));place2(e,(XS+.10,y,zz-.02),nrm(V3(0,1.,-.10)),0.);loc(U,(0,0,0),(0,.05*op,0));loc(D);a=S(15.9,16.3,t);f.set(mat_=a);pin('root',(XS+.02,2.1,float(zn(XS,2.1))-.35));move('H',t,(13.5,-8.,5.),(12.5,-2.2,4.),(1.6,-.2,1.2),(1.7,1.0,1.3))
    return fr
def forceps():
    P=[(0,.02),(-.05,.16),(-1.5,.30),(-5,.50),(-7,.55),(-18,1.9),(-18,1.45),(-7,.15),(-5,.12),(-1.5,.05)];o=[]
    for s_ in(1,-1):
        b=extrude('fc%d'%s_,[[(x,z*s_) for x,z in P]],.42,steel(),.04);b.data.transform(Matrix.Rotation(math.pi/2,4,'X'));o.append(b)
    pn=rod('fcp',[(-6.4,-.40,0),(-6.4,.40,0)],[.34,.34],steel());return grp('forc',o+[pn]),o
def I_():                                               # the strip rolls out
    day();lamps(1.);bigtoe(h=.055,slot=.14);restfoot();split(es=edge_strip);e,J=forceps();st=bpy.data.objects['st'];va=verts(st).copy();ca=bpy.data.objects['st'].data.color_attributes['Col'];n=len(va);c0=np.empty(n*4,np.float32);ca.data.foreach_get('color',c0);c0=c0.reshape(-1,4)[:,:3].copy();nail('bare_',XC,NW_,edge_strip,nu=130,bare=1.);b_=bpy.data.objects['bare_'];c1=np.empty(n*4,np.float32);b_.data.color_attributes['Col'].data.foreach_get('color',c1);c1=mix(c1.reshape(-1,4)[:,:3],[.90,.74,.60],np.full(n,.72));show(False,b_)
    G0=V3(1.62,-1.35,float(zn(1.62,-1.35)));C0=V3(1.8,.2,float(zn(1.8,.2)))
    ax=V3(XC,0,float(zn(XC,0)));mid=V3(1.83,.1,float(zn(1.83,.1)));nv=nrm(V3(7.5,-13.5,5.5));up_=nrm(V3(-.35,.25,.95));up_=nrm(up_-nv*(up_@nv));yy_=-up_;FIN=Matrix(np.stack([np.cross(yy_,nv),yy_,nv],1).tolist()).to_quaternion()@Matrix.Rotation(.40,3,'Y').to_quaternion()
    def fr(t):
        k=S(16.5,17.1,t);r=S(17.2,18.0,t);u=S(17.55,18.45,t);w=S(18.35,19.1,t);q0=Matrix.Rotation(-.95*r,3,'Y').to_quaternion();h=Matrix.Translation(ax+V3(-.1*u,-4.3*u,.30*r+.5*u))@q0.to_matrix().to_4x4()@Matrix.Translation(-ax);c0_=np.array(h@Vector(mid));c1_=V3(2.9,-5.2,3.0);M=Matrix.Translation(lerp(c0_,c1_,w))@q0.slerp(FIN,w).to_matrix().to_4x4()@Matrix.Scale(1-.12*w,4)@Matrix.Translation(-mid);st.matrix_world=M;mesh('st',va,col=mix(c0,c1,np.full(n,S(17.4,18.2,t))))
        tip=G0+V3(.05,.35,0);d=nrm(V3(-.10,1.,-.24));Q=Matrix([list(map(float,q)) for q in rotto(d)[0]]).to_4x4();x=S(18.4,19.2,t);e.matrix_world=Matrix.Translation((-3.*x,-9.*x,-3.*x))@(h if k>=1 else Matrix.Identity(4))@Matrix.Translation(tuple(tip-d*(8*(1-k))))@Q
        for o,s_ in zip(J,(1,-1)):loc(o,(0,0,0),(0,.07*s_*(1-S(16.95,17.15,t)+S(18.35,18.6,t)),0))
        pin('spk',M@Vector((2.13,-2.38,float(zn(2.13,-2.38)))));move('I',t,(8.,-15,9),(9.,-17,8.),(1.1,-1.2,1.5),(1.9,-3.0,1.9))
    return fr
def J_():                                               # the chemical on the root
    day();lamps(.9,(1,0,0));light((17,-3,9),(2,0,0),900,6);_,f=sect(.07,.011,slot=.62);nail('n',-NW_,XC,edge_cut);cot=ball('cot',(0,0,0),(1,1,1),mat('cotm',(.93,.92,.88),.9,bump=.8,bscale=9,bdist=.06,sss=.3),5,lump=.16,seed=3,s=3.);cot.scale=(.62,.235,.235);st=rod('stk',[(-.3,0,0),(-14,0,0)],[.085,.085],mat('stkm',(.93,.80,.58),.5));e=grp('swab',[cot,st])
    def fr(t):
        k=S(19.6,20.5,t);b=.16*math.sin(2*math.pi*(t-20.5)/.7)*S(20.5,20.7,t)*(1-S(22.3,22.5,t));o=S(22.4,23.2,t);y=2.25-6.*(1-k)+b-5.5*o;z=float(zn(XS,min(y,2.3)))+.14+.55*(1-k)+.5*o;place2(e,(XS-.08,y-.45,z),nrm(V3(.10,1.,-.10)));w=S(20.6,22.4,t);f.set(mat_=S(19.6,20.1,t),white=w);pin('root',(XS+.02,1.9,float(zn(XS,1.9))-.35));move('J',t,(13.,-6.5,5.5),(11.5,-3.2,4.6),(1.5,.3,1.3),(1.6,.9,1.3))
    return fr
def K_():                                               # the rest of the nail stays
    day();lamps(1.);bigtoe(swell=0,heal=1.);restfoot();nail('n',-NW_,XC,edge_ok);hairs()
    def fr(t): pin('edge',(-.3,-2.9,float(zn(-.3,-2.9))));move('K',t,(4.5,-13,11),(6.5,-21,16),(.2,-.6,1.4),(-.9,1.5,.6))
    return fr
def A_():                                               # it digs into the skin
    day();lamps(1.);bigtoe();restfoot();nail('n',-NW_,NW_,edge_in);hairs()
    def fr(t): move('A',t,(5.5,-11,9.5),(7.,-20,15),(1.3,-1.0,1.5),(-.9,1.5,.6))
    return fr
SH_={k:globals()[k+'_'] for k in NM if k+'_' in globals()}
if __name__=='__main__':run({k:SH_.get(k) for k in NM},CUT,exposure=0.,bounces=4)
