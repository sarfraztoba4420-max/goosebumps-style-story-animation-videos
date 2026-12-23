"""Reel: the hollow ice cream spoon. 1 unit = 1 cm. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *;from props import place,blob,Dust
CUT=[0,2.6,5.22,7.02,10.38,12.5,14.24,16.1,18.12,21.76,25.45]
PL=mat('plastic',(.84,.84,.82),.24,coat=.6,attr=True);STEEL=mat('steel',(.86,.88,.92),.34,metal=.9);DARK=mat('dark',(.045,.05,.06),.35,coat=.5);GREY=mat('grey',(.42,.45,.50),.30,coat=.4)
def spoon(name='spoon',low=False,m=None):
    """hollow square handle (z 0..13), flat scoop below; the open side of the scoop looks towards -y"""
    V=[];F=[];C=[];o=0;W=(.84,.84,.82)
    def add(v,f,c=W):
        nonlocal o;V.append(np.asarray(v,float));F.extend([[int(i)+o for i in q] for q in f]);C.append(np.broadcast_to(np.asarray(c,float),(len(v),3)));o+=len(v)
    k=2 if low else 5;hw=lambda z:.36+.10*np.clip(z/13,0,1)
    def sq(h,r):                                       # rounded square outline
        return np.concatenate([[(sx*(h-r)+r*math.cos(a0+a),sy*(h-r)+r*math.sin(a0+a)) for a in np.linspace(0,math.pi/2,k)] for sx,sy,a0 in((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,math.pi*1.5))])
    prof=[(z,hw(z),.09) for z in((-.05,13) if low else np.linspace(-.05,12.95,27))]+[(13,hw(13)-.03,.07),(13,hw(13)-.12,.03)]+[(z,hw(z)-.13,.02) for z in(12.9,2.)];R=[np.c_[sq(h,q),np.full(4*k,z)] for z,h,q in prof];n=4*k;v=np.concatenate(R);i=np.arange(len(R)*n).reshape(-1,n);j=np.roll(i,-1,1);f=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4).tolist()+[i[-1].tolist(),i[0][::-1].tolist()];add(v,f)
    if low:
        rr=np.linspace(0,1,7);ph=np.linspace(0,TAU,20,endpoint=False);P=[]
        for a,t in([(x,0) for x in rr]+[(x,1) for x in rr[::-1]]): s_=1-.09*t;P.append(np.stack([1.62*a*s_*np.cos(ph),-.6+(1.05-.16*t)*np.full(20,math.sqrt(max(1-a*a,0))),-2.55+2.45*a*s_*np.sin(ph)],1))
        i=np.arange(14*20).reshape(14,20);j=np.roll(i,-1,1);add(np.concatenate(P),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4))
    else:
        from props import iso
        def f(P):
            c=(0,-.62,-2.55);b=np.maximum(np.maximum(ell(P,c,(1.62,1.05,2.45)),-ell(P,c,(1.46,.89,2.29))),-(P[1]+.60));return smin(np.maximum(boxf(P,(0,0,.2),(.36,.36,.9),.10),P[2]-.02),b,.22)
        v,fc=iso(f,(-1.75,-1.8,-5.2),(1.75,.75,.4),.052);add(v,fc)
    h=hw(11.9)+.006;add([(x*.13,-h,11.9+z*.42) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],(.02,.02,.025))
    return sharp(mesh(name,np.concatenate(V),F,m or PL,np.concatenate(C)),48)
def cup(name='cup',col=(.05,.50,.52)):
    pr=[(0,.0),(3.2,.0),(3.25,.05)]+[(3.25+1.25*u,10*u) for u in np.linspace(.004,1,240)]+[(4.62,10.03),(4.70,10.17),(4.66,10.32),(4.52,10.36),(4.40,10.28),(4.36,10.1)]+[(4.36-1.25*u,10.0-9.7*u) for u in np.linspace(0,1,20)]+[(0,.3)]
    def c(v):
        z=v[:,2]+.45*np.sin(3*np.arctan2(v[:,1],v[:,0]));C=np.broadcast_to(V3(.88,.88,.86),(len(v),3));o=np.hypot(v[:,0],v[:,1])>3.2+.125*v[:,2];C=mix(C,col,sm(2.4,2.45,z)*sm(6.6,6.55,z)*o);return mix(C,[.95,.62,.10],(sm(6.9,6.95,z)*sm(7.35,7.3,z)+sm(1.65,1.7,z)*sm(2.1,2.05,z))*o)
    return lathe(name,pr,mat('paper',rough=.45,coat=.25,attr=True),256,c)
class Ice:
    """swirling ice cream with cookie crumbs and candies"""
    def __init__(s,n=150,R=4.25,name='ice'):
        s.r=np.linspace(0,1,120)**.8*R;s.p=np.linspace(0,TAU,240,endpoint=False);s.R,s.P=np.meshgrid(s.r,s.p,indexing='ij');s.n=name;g=np.random.default_rng(3);s.cr=np.sqrt(g.uniform(.06,.93,n))*R;s.cp=g.uniform(0,TAU,n);s.cs=g.uniform(.10,.27,n);s.ph=g.uniform(0,6,n);s.g=g
        pal=np.array([[.045,.02,.012]]*5+[[.75,.05,.03],[.95,.55,.02],[.05,.30,.70],[.08,.50,.12]]);s.cc=pal[g.integers(0,len(pal),n)];v,f=ico(2);v=v*np.array([1,1,.62]);s.sw=Swarm(name+'c',n,mat('crumb',rough=.35,coat=.4,attr=True),v,f,col=True);s.m=mat('icecream',(.93,.87,.76),.30,coat=.5)
    def surf(s,r,p,t,w,v):
        a=p-w;k=np.clip(r/.6,0,1);return -1.9*v*np.exp(-(r/1.05)**2)+.36*v*k*np.cos(2*a+3.2*np.log(r+.4))*np.exp(-(r/5)**2)+.12*k*np.cos(5*a*1.+1.5*r)*v+.16*np.sin(3*p+1.7*r)*(1-v*.6)*k+.10*np.sin(1.9*r*np.cos(p)+2)+.35*v*(r/4.25)**2
    def set(s,t,w,v,z0=9.2,loc=(0,0,0)):
        """w: how far the swirl has turned, v: 0 still .. 1 full speed"""
        z=z0+s.surf(s.R,s.P,t,w,v);o=mesh(s.n,np.stack([s.R*np.cos(s.P),s.R*np.sin(s.P),z],-1).reshape(-1,3),woodf(120,240)[:,::-1],s.m);p=s.cp+w*(1.0/(1+(s.cr/1.3)**2)+.10);b=s.surf(s.cr,p,t,w,v)+z0+.04+.12*v*np.sin(5*t+s.ph);s.sw.set(np.stack([s.cr*np.cos(p),s.cr*np.sin(p),b],1),s.cs,rotto(np.stack([np.cos(s.ph+p),np.sin(s.ph+p),.5*np.sin(s.ph*3)],1)),s.cc);o.location=s.sw.o.location=tuple(loc)
def machine(z=0.):
    """the mixer head: housing, neck and the square steel rod that points down (its tip is at z)"""
    a=rbox('house',(13,12,9),1.1,GREY);put(a,(0,1.5,z+17.5));b=lathe('neck',[(0,0),(1.5,0),(1.75,.25),(1.75,3.2),(2.3,3.6),(2.3,4.6),(0,4.6)],DARK);put(b,(0,0,z+8.6));c=lathe('ring',[(1.80,0),(1.95,.1),(1.95,.5),(1.80,.6)],STEEL);put(c,(0,0,z+9.4));d=rbox('rod',(.56,.56,9.4),.05,STEEL);put(d,(0,0,z+4.7));e=lathe('btn',[(0,.25),(.55,.25),(.65,.15),(.65,0)],mat('redb',(.75,.03,.03),.25,coat=.6,emit=(1,.05,.03),es=.4));put(e,(3.4,-4.6,z+18),(math.pi/2,0,0),1.3);return [b,c],d
def hd(name='hand',sd='R',glove=(.10,.36,.62)): return Hand(sd,'male',name,glove=glove)
# ---------- shots ----------
def cross(name,c,s,k,m=None):
    """a big red X that slams in (k: 0..1)"""
    m=m or mat('redx',(.82,.02,.02),.25,coat=.8,emit=(1,.03,.02),es=.35)
    for i in(0,1):
        o=bpy.data.objects.get(name+str(i)) or rbox(name+str(i),(9,1.0,1.7),.35,m);put(o,c,(0,(.80 if i else -.80),0),max(s*(1+1.6*(1-k)),1e-3));show(k>.01,o)
def A_():                                               # hook: someone tries to drink through the spoon
    world();light((-7,-14,24),(0,0,15),2600,6);light((9,-10,15),(0,0,15),1000,7,(1,.92,.84));light((3,10,22),(0,0,16),1500,6,(.8,.9,1));p=Person('p','male',shirt=(.92,.66,.08));sp=spoon();cu=cup();ice=Ice(90);ice.set(0,0,0);h=p.h
    lip=None;e0=h.head['eye.L']
    def fr(t):
        su=S(.12,.40,t)*(1-S(1.45,1.62,t))*(.8+.2*math.sin(21*t));up=S(1.55,1.85,t);sh=.055*math.sin(26*t)*su
        def warp(v):
            for q in(-1,1):
                c=np.array(e0)*[q,1,1]+[q*.16,-.02,-.62];v=v-np.outer(h.near(c,.36)*.19*su,[q,-.35,0])
            c=np.array(p.lips);k=h.near(c,.28)*su;v=v+np.stack([-(v[:,0])*k*.42,-.10*k,0*k],1);return v
        g=[(-.36*su,-1,-.62*su),(.36*su,-1,-.62*su)] if up<.5 else (.0,-1,-.05)
        p.pose({'neck02':((1,0,0),7*(1-up)-2*up),'head':[((1,0,0),7*(1-up)-5*up),((0,0,1),sh*40+7*up)]},gaze=g,warp=warp);m=p.tf(np.array([0,e0[1]-.50,e0[2]-.83])[None])[0] if False else None
        L=(np.array(p.Hm)@np.r_[p.lips,1])[:3];tp=L+V3(0,.0,.03);q=S(1.55,1.85,t);d=nrm(V3(.10+.05*sh,.52,.86));b=tp+V3(0,-.5,-.3)*q;place(sp,b-d*1.3,V3(1,0,0),0,.1);M=rotto(d)[0];R=np.stack([np.cross(np.cross(d,[1,0,0]),d)*-1,-np.cross(d,[1.,0,0])/np.linalg.norm(np.cross(d,[1.,0,0])),d],1);R[:,0]=np.cross(R[:,1],R[:,2]);sp.matrix_world=Matrix.Translation(tuple(b-d*1.3))@Matrix(R.tolist()).to_4x4()@Matrix.Scale(.1,4)
        z=b-d*1.62;o=V3(z[0],z[1]-.03,z[2]-.80);cu.matrix_world=ice.sw.o.matrix_world=bpy.data.objects['ice'].matrix_world=Matrix.Translation(tuple(o))@Matrix.Scale(.1,4);k=spring(1.62,t,.35,17);cross('x',L+V3(.02,-1.6,-.50),.115,min(k,1.3) if t>1.62 else 0)
        u=S(-.3,2.7,t);j=.05*math.exp(-8*max(t-1.7,0))*math.sin(60*t)*(t>1.68);look(lerp((-2.6,-8.9,15.8),(1.1,-7.7,15.7),u)+V3(j,0,j),lerp((.05,-1.3,15.42),(0,-1.3,15.50),u),50,t,.004,roll=lerp(-.05,.04,u))
    return fr
def B_():                                               # the handle is a square socket
    world();rig((0,0,4),19,.95);sp=spoon();rod=rbox('rod',(.60,.60,9),.05,STEEL);col=lathe('coll',[(0,8.2),(.62,8.2),(.74,8.1),(.74,6.5),(.62,6.35),(.0,6.35)],GREY);G=glow('ring',(1,.82,.15),1.4,.0);rg=lathe('rg',[(.62+.10*math.cos(a),.10*math.sin(a)) for a in np.linspace(0,TAU,17)],G,64)
    def fr(t):
        a=.35+1.15*S(2.5,3.6,t)+.25*(t-3.6);tilt=lerp(.12,.98,S(2.75,3.75,t));R=Matrix.Rotation(tilt,4,'X')@Matrix.Rotation(a,4,'Z');T=Matrix.Translation((0,0,3.4-1.2*S(2.7,3.7,t)))@R@Matrix.Translation((0,0,-5.2));sp.matrix_world=T;ins=lerp(15.,0,snap(3.95,4.28,t));rod.matrix_world=T@Matrix.Translation((0,0,13.2+ins-1.2));col.matrix_world=T@Matrix.Translation((0,0,8.7+ins-.3));show(t>3.9,rod,col)
        k=max(t-4.27,0);rg.matrix_world=T@Matrix.Translation((0,0,13.0))@Matrix.Scale(1+3.2*k/.4,4);setalpha(G,.9*max(0,1-k/.42) if t>4.27 else 0);show(4.27<t<4.7,rg)
        u=S(2.5,5.3,t);j=.12*math.exp(-9*k)*math.sin(70*t)*(k>0);look(lerp((-3.,-26,9),(2.0,-18.5,10.),u)+V3(j,0,j),lerp((0,0,3.6),(0,-3.2,5.4),u),50,t,.004,roll=lerp(.05,-.05,u))
    return fr
def C_():                                               # clipped onto the spinning rod
    world();rig((0,0,2),24,.95);nk,rod=machine(0.);sp=spoon();h=hd()
    def fr(t):
        k=S(5.25,5.92,t);z=lerp(-13.5,-.2,k)-2.2;cl=spring(5.98,t,.3,20);off=S(6.22,6.72,t);w=TAU*(1.1*max(t-5.2,0) if t<6.35 else 1.1*1.15+3.2*(t-6.35)+3*(t-6.35)**2);sp.matrix_world=Matrix.Translation((0,0,z+2.2-10.7+.25*math.exp(-14*max(t-5.98,0))*math.sin(50*t)*(t>5.98)))@Matrix.Rotation(w if t>6.32 else w*0+.0,4,'Z')
        put(rod,(0,0,4.7),(0,0,w));hz=z+2.2-10.7+5.2;h.set((-2.7-9*off,-1.15-3*off,hz-2*off),(1,.10,.05),(-.35,-1,.0),(.50-.35*off,.56-.35*off,.60-.35*off,.64-.35*off),(.62-.5*off,.35-.2*off),0,8.4)
        u=S(5.1,7.1,t);look(lerp((-7,-33,-7),(5,-29,1.),u),lerp((0,0,-3.),(0,0,-2.2),u),50,t,.004,roll=lerp(-.06,.04,u))
    return fr
def D_():                                               # the spoon is the blade
    world();rig((0,0,9),20,.95);cu=cup();ice=Ice(210);nk,rod=machine(16.8);sp=spoon();dr=Dust(150,7,mat('icecream',(.93,.87,.76),.30,coat=.5),.22,'dr');g=np.random.default_rng(5);an=g.uniform(0,TAU,150);dt=g.uniform(7.7,10.2,150)
    def fr(t):
        v=S(7.0,7.9,t);q=t-7.0;w=TAU*(1.0*q+1.25*min(q,1)**2+2.2*max(q-1,0));sp.matrix_world=Matrix.Translation((.10*math.cos(w),.10*math.sin(w),5.0+.9*math.sin(2.6*t)*v*.6))@Matrix.Rotation(w*1.4,4,'Z');put(rod,(0,0,21.3),(0,0,w*1.4));ice.set(t,w,v);wob=.05*math.sin(31*t)*v;cu.location=(wob,wob*.6,0)
        a=np.clip(t-dt,0,None);C=np.stack([np.cos(an+w*0),np.sin(an),0*an],1)*(1.2+5.*a)[:,None]+V3(0,0,9.6)+V3(0,0,1)*(9*a-24*a*a)[:,None];dr.s.set(C,dr.sz*np.clip(a*20,0,1)*np.clip((.62-a)*8,0,1))
        u=S(6.9,10.5,t);look(lerp((-9,-25,25),(6.5,-15.5,22.5),u),lerp((0,0,9.6),(0,0,8.6),u),46,t,.005,roll=lerp(-.08,.08,u))
    return fr
def E_():                                               # pulled off and handed over
    world();rig((0,-4,8),22,.95);cu=cup();ice=Ice(120);nk,rod=machine(17.2);sp=spoon();h=hd('hand','L')
    def fr(t):
        dn=S(10.45,10.95,t);go=S(11.05,12.3,t);c=V3(1.0*go,-13.*go,0-4.6*dn+1.2*go);sp.matrix_world=Matrix.Translation(tuple(c+V3(.3*dn,.5*dn,4.9)))@Matrix.Rotation(.10*dn,4,'Y')@Matrix.Rotation(-.16*dn,4,'X')@Matrix.Rotation(.5,4,'Z');cu.location=tuple(c);ice.set(t,3.,.12,9.2,c);put(rod,(0,0,21.9),(0,0,3*TAU*max(10.6-t,0)))
        def out(v):
            d=v-c;n=nrm(V3(1,-.5,0));R=3.19+.125*np.clip(d[:,2],0,10.4);b=d@n;q=d[:,0]**2+d[:,1]**2;k=np.where((q<R*R)&(d[:,2]>-.5),-b+np.sqrt(np.maximum(b*b-q+R*R,0)),0);return d+k[:,None]*n+c
        h.set(c+V3(5.5,-1.6,3.5),(-.62,-1,.03),(1,-.50,.05),(.42,.38,.38,.42),(.15,.1),.25,8.6,fix=out);u=S(10.3,12.6,t);look(lerp((-7,-31,15),(2.,-35,12.5),u),lerp((0,0,9.),(.8,-6,5.6),u),50,t,.004,roll=lerp(.05,-.03,u))
    return fr
def F_():                                               # a brand new mixer for every cup
    world();rig((0,0,8),30,.95);n=5;X=[(i-1)*11.5 for i in range(n)];C=[];I=[];Sp=[];tb=[12.62,12.98,13.34,13.70,14.02];base=cup('cup0');ct=rbox('counter',(120,30,2),.4,mat('counter',(.62,.40,.20),.3,coat=.5));put(ct,(0,4,-1.02));sb=spoon('sp0');G=glow('spark',(1,.9,.4),2.2,.9)
    for i in range(n):
        o=base if i==0 else link(bpy.data.objects.new('cup%d'%i,base.data));o.location=(X[i],0,0);q=Ice(40,name='ic%d'%i);q.set(0,i*1.3,.25,9.2,(X[i],0,0));Sp.append(sb if i==0 else link(bpy.data.objects.new('sp%d'%i,sb.data)))
    st=Swarm('stars',n*9,G,sub=2);an=np.tile(np.linspace(0,TAU,9,endpoint=False),n)
    def fr(t):
        P=[];R=[]
        for i in range(n):
            k=t-tb[i];z=max(0,(-k)*70) if k<0 else -.9*math.exp(-9*k)*math.sin(26*k);Sp[i].matrix_world=Matrix.Translation((X[i]+.6,.6,5.2+z))@Matrix.Rotation(.14,4,'Y')@Matrix.Rotation(-.10,4,'X')@Matrix.Rotation(2.6+i,4,'Z');show(k>-.5,Sp[i]);q=np.clip(k/.40,0,1);r=2+7*q
            for a in an[:9]:P.append((X[i]+r*math.cos(a+i),-1.2,12+r*.8*math.sin(a+i)));R.append(.34*(1-q)*(k>0)+1e-5)
        st.set(np.array(P),np.array(R));u=S(12.3,14.4,t);q=-7+37*lerp(u,min(max((t-12.4)/1.95,0),1),.6);look((q-4+7*u,-35,20),(q,0,8.6),47,t,.003,roll=lerp(-.04,.05,u))
    return fr
def G_():                                               # nobody has to scrub a mixer
    world();rig((0,0,8),22,.95);g=np.random.default_rng(3);rod=lathe('rd',[(0,0),(.32,0),(.32,22),(0,22)],STEEL);GU=mat('goo',(.90,.80,.66),.22,coat=.8);B=[]
    for i in range(4): o=rbox('bl%d'%i,(2.9,.9,.16),.07,STEEL);put(o,(1.35*math.cos(i*TAU/4),1.35*math.sin(i*TAU/4),1.2),(.5,0,i*TAU/4));B.append(o)
    n=46;h=g.uniform(.2,10,n);a=g.uniform(0,TAU,n);r=np.where(h<2.4,g.uniform(.2,2.6,n),.36);sz=np.where(h<2.4,g.uniform(.3,.72,n),g.uniform(.22,.5,n))
    def gu(P):
        x,y,z=P;d=np.full(x.shape,9.,np.float32)
        for i in range(n):d=smin(d,np.sqrt((x-r[i]*math.cos(a[i]))**2+(y-r[i]*math.sin(a[i]))**2+((z-h[i])/1.35)**2)-sz[i],.45)
        return d+.05*np.sin(4*x+3*z)*np.sin(4*y+2*z)
    v,f=iso_(gu,(-3.8,-3.8,-1.),(3.8,3.8,11.6),.11);go=mesh('gunk',v,f,GU);cr=Swarm('cr',60,mat('cr',(.05,.022,.012),.4,coat=.3),sub=2);ci=g.integers(0,len(v),60);cr.set(v[ci],g.uniform(.10,.22,60));n2=26;dr=Swarm('drip',n2,GU,sub=3);da=g.uniform(0,TAU,n2);dr_=g.uniform(.4,2.8,n2);dp=g.uniform(0,1.1,n2)
    spg=rbox('sponge',(3.6,2.2,5.2),.5,mat('spg',(.95,.72,.05),.9,bump=1.,bscale=2.2,bdist=.25));spg2=rbox('sponge2',(3.62,.8,5.22),.3,mat('spg2',(.05,.42,.18),.95,bump=1.,bscale=6,bdist=.15));fo=Swarm('foam',90,mat('foam',(.92,.95,1),.12,coat=1.),sub=2);fp=g.normal(0,1,(90,3));fs=g.uniform(.12,.42,90)
    def fr(t):
        y=math.sin(TAU*2.4*(t-14.2));z=4.6+2.4*y;M=Matrix.Translation((2.35,-.8,z))@Matrix.Rotation(.12*y,4,'Y');spg.matrix_world=M;spg2.matrix_world=M@Matrix.Translation((0,-1.45,0));q=((t+dp)%1.1);dr.set(np.stack([dr_*np.cos(da),dr_*np.sin(da),.4-14*q*q],1),.17*np.clip(q*8,0,1)[:,None]*V3(1,1,1.4));fo.set(V3(1.0,-1.1,z)+fp*V3(.9,.6,2.2),fs*(1+.15*np.sin(9*t+fp[:,0]*9)))
        k=spring(15.28,t,.35,17);cross('x',(0,-6,4.6),1.0,k if t>15.28 else 0);j=.3*math.exp(-8*max(t-15.34,0))*math.sin(60*t)*(t>15.33);u=S(14.0,16.2,t);look(lerp((-7,-29,9),(4.5,-26,7),u)+V3(j,0,j),(0,0,4.5),50,t,.004,roll=lerp(.05,-.05,u))
    return fr
def iso_(f,lo,hi,h):
    from props import iso;return iso(f,lo,hi,h)
def heap(n,seed,R=26.,H=30.):
    g=np.random.default_rng(seed);r=R*np.sqrt(g.random(n))*.98;a=g.uniform(0,TAU,n);top=H*(1-r/R)**1.05;z=top*g.uniform(.55,1.,n)**.5+1.2;o=np.argsort(z);r,a,z=r[o],a[o],z[o];d=np.stack([g.normal(0,1,n),g.normal(0,1,n),g.normal(0,.45,n)],1);return np.stack([r*np.cos(a),r*np.sin(a),z],1),rotto(d),g
class Pile(Swarm):
    def __init__(s,name,n,m,v,f): s.b=np.asarray(v,float);s.n=n;s.name=name;s.col=False;k=len(s.b);s.o=mesh(name,np.concatenate([s.b]*n),[tuple(q+i*k for q in p) for i in range(n) for p in f],m);sharp(s.o,48)
def Hh():                                               # a mountain of plastic
    world(cy=.70);light((-60,-50,90),(0,0,12),115000,34);light((80,-50,40),(0,0,12),40000,50,(1,.93,.85));light((20,70,70),(0,0,12),60000,40,(.8,.9,1));sb=spoon('low',True);v=verts(sb);f=faces(sb);bpy.data.objects.remove(sb);v=v[:,[2,0,1]]-V3(4.2,0,0);n=640;P,M,g=heap(n,3);sw=Pile('pile',n,mat('plw',(.80,.80,.79),.28,coat=.5),v,f);t0=np.where(np.arange(n)<330,-9.,16.0+np.linspace(0,1.55,n)-.75);gr=rbox('ground',(600,600,2),.1,mat('gr',(.05,.40,.62),.6));put(gr,(0,0,-1.6));spn=g.normal(0,3,(n,1))
    def fr(t):
        k=t-t0;fall=np.clip(.62-k,0,None);z=60*fall+75*fall**2;b=np.where(k>.62,.9*np.exp(-9*(k-.62))*np.sin(24*(k-.62)),0);on=k>-.3;sw.set(P+np.stack([0*z,0*z,z+b],1)+V3(0,0,900)*(~on)[:,None],np.ones(n),M);u=S(15.8,18.3,t);look(lerp((-20,-52,58),(26,-80,92),u),lerp((0,0,13),(0,0,8),u),46,t,.003,roll=lerp(-.05,.05,u))
    return fr
def I_():                                               # 2023: the plastic spoon goes, a steel spindle stays
    world();rig((0,0,0),24,.95);nk,rod=machine(0.);sp=spoon();B=[]
    for i in range(3):o=rbox('ib%d'%i,(2.5,.8,.18),.08,STEEL);B.append(o)
    sh=rbox('ish',(.95,.95,11.5),.12,STEEL);kn=lathe('ikn',[(0,0),(.62,0),(.72,.12),(.72,.9),(.62,1.0),(0,1.0)],STEEL);binb=lathe('bin',[(0,0),(4.6,0),(5.6,11),(5.9,11.1),(5.9,11.5),(5.5,11.5),(4.5,.4),(0,.4)],mat('bin',(.03,.30,.16),.35,coat=.5));pile=[]
    g=np.random.default_rng(6);lo=spoon('lo',True)
    for i in range(9): o=lo if i==0 else link(bpy.data.objects.new('lo%d'%i,lo.data));o.matrix_world=Matrix.Translation((g.uniform(-2.6,2.6),g.uniform(-2,2),g.uniform(-30,-27)))@Matrix.Rotation(g.uniform(0,6),4,'Z')@Matrix.Rotation(g.uniform(-.5,.5),4,'X')@Matrix.Rotation(math.pi,4,'X')
    def fr(t):
        k=max(t-20.36,0);fall=60*k*k+6*k;w=TAU*.55*(t-18);s0=-10.7;sp.matrix_world=Matrix.Translation((1.8*k*2,-1.0*k,s0-fall))@Matrix.Rotation(1.1*k*3,4,'Y')@Matrix.Rotation(w*(t<20.36)+TAU*.55*2.36*(t>=20.36),4,'Z');show(fall<34,sp);put(rod,(0,0,4.7),(0,0,w));put(binb,(1.6,0,-33.2));n=lerp(-24,0,snap(20.95,21.22,t));T=Matrix.Translation((0,0,n))@Matrix.Rotation(w*(1+5*S(21.25,21.8,t)),4,'Z');sh.matrix_world=T@Matrix.Translation((0,0,-4.4));kn.matrix_world=T@Matrix.Translation((0,0,1.0))
        for i in range(3):B[i].matrix_world=T@Matrix.Rotation(i*TAU/3,4,'Z')@Matrix.Translation((1.35,0,-9.8))@Matrix.Rotation(.45,4,'X')
        u=S(18.0,20.3,t);v=S(20.36,20.75,t)*(1-S(20.8,21.15,t));j=.2*math.exp(-9*max(t-21.2,0))*math.sin(66*t)*(t>21.19);look(lerp((-9,-37,2),(5,-31,-1.5),u)+V3(j,0,j-9*v),lerp((0,0,-1.5),(0,0,-3.8),u)+V3(0,0,-9*v),50,t,.004,roll=lerp(.05,-.03,u))
    return fr
def J_():                                               # a museum piece
    world(top=(.10,.14,.34),low=(.012,.018,.06),k=.45);light((0,-6,46),(0,0,10),0,.42,(1,.95,.82),'SPOT').data.energy=52000;light((-22,-30,22),(0,0,10),5200,14,(.7,.8,1));light((24,-20,8),(0,0,8),2600,14,(1,.85,.7));light((0,26,24),(0,0,10),6500,14,(.6,.75,1))
    sp=spoon();pd=lathe('ped',[(0,0),(6.0,0),(6.0,-.5),(5.5,-.8),(5.2,-1.2),(5.2,-16),(0,-16)],mat('marble',(.80,.80,.82),.18,coat=.7));cu_=lathe('cush',[(0,1.25),(2.5,1.2),(3.6,.9),(4.1,.5),(3.9,.12),(0,.05)],mat('velvet',(.42,.015,.03),.65,bump=.3,bscale=3));dome=lathe('dome',[(5.0,.05)]+[(5.0,z) for z in np.linspace(.5,17,20)]+[(5.0*math.cos(a),17+5*math.sin(a)) for a in np.linspace(.05,math.pi/2-.01,24)],glass('gl',(1,1,1),0,.35),96);dome.visible_shadow=False;GO=mat('gold',(.95,.62,.16),.38,metal=.85);rm=lathe('rim',[(5.0,0),(5.35,0),(5.35,.35),(5.0,.35)],GO);pq=rbox('plq',(7.6,.3,3.3),.12,GO);put(pq,(0,-5.42,-4.4));T1=text('t1','RETIRED',1.45,.10,mat('ink',(.012,.010,.008),.7));put(T1,(0,-5.62,-3.75),(math.pi/2,0,0));T2=text('t2','MACHINE PART',.80,.10,mat('ink'));put(T2,(0,-5.62,-5.05),(math.pi/2,0,0));dst=Swarm('mote',70,glow('mote',(1,.92,.7),.9,.55),sub=1);g=np.random.default_rng(4);mp=g.uniform(-1,1,(70,3))*V3(11,8,14)+V3(0,-2,11);fl=rbox('fl',(300,300,1),.1,mat('fl',(.03,.04,.10),.25,coat=.8));put(fl,(0,0,-16.5))
    def fr(t):
        z=6.4+.35*math.sin(1.9*t);sp.matrix_world=Matrix.Translation((0,0,z))@Matrix.Rotation(.10,4,'Y')@Matrix.Rotation(1.15*(t-21.8)-.6,4,'Z');dst.set(mp+np.stack([.5*np.sin(.7*t+mp[:,2]),.3*np.cos(.6*t+mp[:,0]),.6*np.sin(.5*t+mp[:,1])],1),.05+.03*np.sin(3*t+mp[:,0]*3));u=S(21.6,25.6,t);look(lerp((-13,-36,14),(8,-46,8),u),lerp((0,0,9.6),(0,0,3.6),u),47,t,.004,roll=lerp(-.05,.03,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.45,27.45,29.7,follow.stamp(lambda:spoon('sp'),13.,.50,7.5))
    run(dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=Hh,I=I_,J=J_,Z=Z_),CUT+[29.7],exposure=-.05)
