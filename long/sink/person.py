"""Scenes with the sinking person."""
from long.sink.water import *
def dim(): return {'record':1.3,'ask':1.5,'dark':1.9,'wreck':1.9,'trench':1.9,'bottom':1.9}.get(SEC,1.)
def fall_():                                             # you just fell off a boat
    s=Sea(0,(0,0,-4),13,1.1,cy=1.15);n=150;a=np.linspace(-70,70,n);X,Y=np.meshgrid(a,np.linspace(-34,120,n),indexing='ij');m=glow('surf',(1,1,1),1.,1.,attr=True);HL=mat('hull',rough=.35,coat=.5,attr=True)
    def hf(q): x,y,z=q;w=1-np.clip((x+4)/20,0,1)**2.2*.95;return np.maximum(ell((x,y/np.maximum(w,.06),z),(0,0,2.2),(21,6.6,5.0)),-(x+13.5))
    B=sdf('boat',hf,(-20,-7,-3.6),(20,7,3.),.30,HL,lambda v:np.where((v[:,2]>-.2)[:,None],V3(.90,.90,.86),V3(.62,.06,.04))*1.);keel=rbox('keel',(9,.35,.9),.15,mat('keelm',(.40,.04,.03),.4,coat=.4));mo=rbox('mot',(1.6,1.6,7.),.5,mat('motm',(.05,.05,.06),.35,coat=.5));pr=[rbox('pr%d'%i,(.25,2.4,.7),.1,mat('brass',(.86,.60,.25),.25,metal=.9)) for i in(0,1,2)]
    p=you();r=Rays(9,34,26,8,a=.30,z=9.);b=Bubs(110,5,.42);cl=Puffs('foam',26,4,smoke('foamm',(.93,.99,1.),.62,1.2,.75),1.5);sn=Snow(160,(44,40,26),(0,8,-6),.06)
    bt=Bubs(26,9,.2,'bt')
    def fr(t):
        s.set(1);h=.9*(fbm(X*.10+40+.9*t,Y*.10+40,3)-.47)*2+.35*(fbm(X*.35+9-1.2*t,Y*.35+9,7)-.47)*2;gx,gy=np.gradient(h,a[1]-a[0]);d=np.hypot(X-0,(Y-2))/52;br=np.clip(1.15-d,0.10,1)**1.5*(1+2.6*gx+1.6*gy);C=mix(np.broadcast_to(V3(.03,.42,.62),X.shape+(3,)),[.90,1.,1.],np.clip(br,0,1));C=C*(1+1.2*np.clip(br-1.0,0,1))[...,None];mesh('surf',np.stack([X,Y,9+h],-1).reshape(-1,3),gridfaces(n,n),m,np.dstack([C,1+0*X]).reshape(-1,4)).visible_shadow=False
        M=TR(-9,9,9.4+.35*math.sin(1.6*t))@RX(.05*math.sin(1.3*t))@RY(.04*math.sin(1.5*t))@RZ(.30);B.matrix_world=M;keel.matrix_world=M@TR(-7,0,-2.4);mo.matrix_world=M@TR(-14.4,0,-.8);bt.set((-23,4,2),t,7,6,1.4)
        for i,o in enumerate(pr):o.matrix_world=M@TR(-15.5,0,-3.8)@RX(i*TAU/3+.5*t)
        q=max(t-.22,0);z=9.5-12.5*(1-math.exp(-1.5*q))-1.3*q if q>0 else 9.5+30*(.22-t);R=RZ(1.2-.3*t)@RX(-.55-.55*S(.2,1.6,t))@RY(.35-.35*S(.2,1.5,t));w=max(1.8-.8*t,.6);sinkA={sd:dict(at=(o*(4.6+.6*math.sin(6*t+o)),-2.6-2.*S(.4,2,t),13.8+1.1*math.sin(7*t+1.7*o)),x=(o*.6,-.5,.6),z=(o*.2,.3,1),pole=(o*.9,.3,-.5),curl=(.1,.12,.15,.2),spread=.4,thumb=(.05,.05)) for sd,o in(('R',-1),('L',1))};P=kick(t,.9*w/1.8+.2,8);P.update(JAW(9));body(p,(3.5,0,z),R,sinkA,P,gaze=(0,-1,.1))
        cl.set((3.5,.5,7.4),t-.18,(0,0,-3),4.6,1.8,1.5);b.set((3.5,.3,z-2),t,max(9-z,.5)+1.,9,2.6,1.,.2);r.set(t);sn.set(t,2.);u=LU(t);look(lerp((-6,-33,-13),(4,-30,-9),u),lerp((0,0,3.2),(2.2,0,-1.0),S(.1,1,u)),38,t,.006,roll=lerp(-.08,.05,u))
    return fr
def sink_():                                             # falling through the water; used all along the way down
    f0=FT(A0);s=Sea(f0,(0,0,0),12,dim());p=you();sn=Snow(460 if f0<3000 else 620,(44,44,34),(0,6,0),.055,es=.9 if f0<900 else .55);sh=f0<400;r=Rays(9,40,28,11,a=.24,z=20.) if sh else None;b=Bubs(34,5,.22) if sh else None
    def fr(t):
        f=FT(t);s.set(f);tint(MC['shirt_you'],shirtcol(f));sinkpose(p,t,f=A0);sn.set(t,8.);
        if sh:r.set(t,max(0,1-f/400));h=(np.array(p.Hm)@np.r_[p.lips,1])[:3];b.set(h,t,12,9,.5)
        u=U(t);look(lerp((-6,-31,-5),(5,-27,2),u),lerp((0,0,1.),(0,0,.2),u),50,t,.006,roll=lerp(-.07,.06,u))
    return fr
def glide_():                                            # the free fall: head first, arms along the body
    f0=FT(A0);s=Sea(f0,(0,0,0),12,dim());p=you();sn=Snow(500,(44,44,36),(0,6,0),.055);r=Rays(9,44,28,11,a=.26,z=22.);b=Bubs(30,6,.2)
    def fr(t):
        f=FT(t);s.set(f);tint(MC['shirt_you'],shirtcol(f));R=RZ(.9+.45*t)@RX(math.pi-.30+.10*math.sin(.9*t))@RY(.10*math.sin(1.1*t));H={sd:dict(at=(q*(2.6+.15*math.sin(2*t)),.4,8.4),x=(q*.10,-.02,-1),z=(q,-.1,0),pole=(q*.4,1,0),curl=(.10,.12,.14,.18),thumb=(.1,.1)) for sd,q in(('R',-1),('L',1))};P={'upperleg01.L':((1,0,0),4+3*math.sin(2*t)),'upperleg01.R':((1,0,0),4-3*math.sin(2*t)),'lowerleg01.L':((1,0,0),8),'lowerleg01.R':((1,0,0),12),'foot.L':((1,0,0),34),'foot.R':((1,0,0),34),'head':((1,0,0),-14)};body(p,(0,0,0),R,H,P)
        sn.set(t,17.);r.set(t,max(0,1-f/420));h=(np.array(p.Hm)@np.r_[p.lips,1])[:3];b.set(h,t,20,15,.45);u=U(t);look(lerp((-9,-31,9),(6,-28,-6),u),lerp((0,0,.6),(0,0,-.6),u),50,t,.008,roll=lerp(-.10,.10,u))
    return fr
def face_():                                             # cold water touches the face
    s=Sea(16,(0,0,16),7,1.25);p=you();r=Rays(7,30,14,10,a=.22,z=30.);b=Bubs(40,5,.11);c2=Bubs(70,8,.07,'c2');sn=Snow(160,(16,16,14),(0,3,16),.022);h=p.h;e=h.head['eye.L'];C=np.array(p.lips);T=when('cold');ring=[ball('wv%d'%i,(0,0,0),1.,glow('wvm%d'%i,(.45,.92,1.),1.1,.55,edge=-2.6),5) for i in(0,1)]
    for o in ring:o.visible_shadow=False
    def warp(v):
        for q in(-1,1):k=h.near(np.array(e)*[q,1,1]+[q*.20,-.02,-.62],.42);v=v+np.outer(k*.15,[q*.8,-.6,0])
        return v
    def fr(t):
        k=S(T-.1,T+.5,t);bl=max(0,1-abs(t-T-.10)/.13);p.pose({'head':[((1,0,0),-6+5*k),((0,0,1),7*math.sin(.9*t))],'spine03':((1,0,0),4)},(0,0,0),rot=r3(RY(.05*math.sin(1.2*t))@RX(-.10)),gaze=(.25*math.sin(1.1*t),-1,.12),warp=warp);L=(np.array(p.Hm)@np.r_[C,1])[:3]
        sn.set(t,3.);r.set(t);b.set(L+V3(0,-.15,.05),t,4.5,3.4,.25);c2.set(L+V3(0,-.8,-1.6),t,5,5,2.2,k)
        for i,o in enumerate(ring):a=(t-T-.35*i)/1.0;o.matrix_world=TR(*(L+V3(0,.4,.5)))@SC(.9+2.6*max(a,0));show(0<a<1,o);setalpha(MC['wvm%d'%i],.55*max(0,1-a)*(a>0))
        tint(MC['skin_you']);u=U(t);look(L+lerp(V3(-3.6,-9.5,.1),V3(2.4,-7.6,.8),u),L+lerp(V3(.1,0,.45),V3(0,0,.35),u),50,t,.005,roll=lerp(-.06,.05,u))
    return fr
def arrows_():                                           # the ocean stops pushing you up and starts pulling you down
    s=Sea(FT(A0),(0,0,0),12);p=you();sn=Snow(420,(44,44,34),(0,6,0),.055);r=Rays(9,40,28,11,a=.24,z=20.);second=A0>4;T=when('starts')-.05 if second else when('less')-.05
    def fr(t):
        f=FT(t);s.set(f);tint(MC['shirt_you'],shirtcol(f));k=(1-S(T-1.2,T+.1,t)) if second else 1-.62*S(T,T+.7,t);d=spring(T,t,.5,12) if second else 0.;v=lerp(3.,12.,S(T,T+.8,t)) if second else 3.;sinkpose(p,t,(-1.5,0,0),rz=1.3,rx=-.75);sn.set(t,v if not second else 6.);r.set(t,max(0,1-f/400));w=.35*math.sin(5*t)
        for i,x in enumerate((-10.5,7.6)):
            q=lerp(.42,1.,k) if not second else k;o=arrow('up%d'%i,(x,-2.5,lerp(-1.,6.,q)+w),(0,1),lerp(3.2,12.,q)+.01,.85*max(q,.02)**.5,(.25,.95,1.));show(q>.05,o);o=arrow('dn%d'%i,(x,-2.6,-6.6*d-.6+w),(0,-1),12.5*max(d,.01),.95*max(d,.02)**.5,(1.,.55,.08));show(d>.05,o)
        u=U(t);look(lerp((-4,-33,-3),(4,-30,1),u),lerp((-1.2,0,.4),(-1.2,0,-.3),u),50,t,.006,roll=lerp(-.04,.04,u))
    return fr
def shirt_():                                            # water swallows red light first
    s=Sea(100,(0,0,4),9,1.15);p=you();sn=Snow(300,(26,26,24),(0,5,4),.035);r=Rays(7,36,20,10,a=.16,z=22.);t0=(SHOT['f0']/24-NT);T=1.55 if A0<1 else -9
    def fr(t):
        ft=lerp(4,150,S(T,T+1.1,t)) if A0<1 else 150;s.set(lerp(30,110,S(T,T+1.1,t)));tint(MC['shirt_you'],shirtcol(ft));k=S(.5,1.2,t);H={'R':dict(at=(-1.5,-2.35-.1*math.sin(2*t),12.2),x=(.85,-.15,.35),z=(-.2,-1,.2),pole=(-1,.1,-.7),curl=(.35,.5,.55,.6),thumb=(.5,.5)),'L':dict(at=(4.6,-1.8,11.+.4*math.sin(1.5*t)),x=(.7,-.5,.35),z=(0,.2,1),pole=(1,.2,-.6),curl=(.15,.2,.25,.3))};P=kick(t,.35,3.);P['head']=((1,0,0),26*k);P['neck01']=((1,0,0),10*k)
        body(p,(0,0,0),RZ(.12*math.sin(.8*t))@RX(-.12),H,P,gaze=(0,-1,-.55*k));sn.set(t,5.);r.set(t,.6);u=U(t);look(lerp((-5,-19.5,6.2),(4,-17,5.2),u),lerp((0,0,4.2),(0,0,3.8),u),50,t,.005,roll=lerp(-.05,.05,u))
    return fr
def dim_():                                              # look up: the sun is a dim blue spot
    s=Sea(656,(0,0,0),13,1.1,cy=.5,soft=.62);p=you();tint(MC['shirt_you'],shirtcol(600));sn=Snow(420,(50,50,44),(0,0,8),.07,es=.7);e=s.e;rr=np.linspace(0,1,60);th=np.linspace(0,TAU,96,endpoint=False);Q,T_=np.meshgrid(rr,th,indexing='ij');al=np.clip(.62*np.exp(-(Q/.36)**2)+.95*np.exp(-(Q/.085)**2),0,1)*sm(1,.8,Q);C=mix(np.broadcast_to(V3(.06,.36,.90),Q.shape+(3,)),[.75,.95,1.],np.exp(-(Q/.10)**2));d=mesh('sun',np.stack([34*Q*np.cos(T_),34*Q*np.sin(T_),0*Q],-1).reshape(-1,3),woodfaces(60,96),glow('sunm',(1,1,1),1.1,1.,attr=True),np.dstack([C,al]).reshape(-1,4));d.visible_shadow=False
    def fr(t):
        s.set(FT(t));e[0].color=(.008,.085,.27,1);e[1].color=(.001,.016,.070,1);sinkpose(p,t,(0,0,0),rz=.6+.05*t,rx=-1.25);sn.set(t,6.);u=U(t);d.matrix_world=TR(5,4,60)@SC(1+.05*math.sin(1.3*t))
        look(lerp((-6,-20,-21),(6,-12,-27),u),lerp((0,1,4.),(1.5,2,6),u),40,t,.006,roll=lerp(-.12,.10,u))
    return fr
class Sled:
    """a weighted sled on a rope: crossbar, frame, heavy nose, and the bag that floats it back up"""
    def __init__(s):
        St=mat('steel',(.70,.73,.78),.22,metal=1.);Y=mat('yel',(.95,.62,.03),.3,coat=.7);K=mat('wgt',(.10,.11,.13),.35,metal=.6,coat=.4);s.g=group('sled',[put(tubes('sf',[np.array([[q*1.5,0,z] for z in np.linspace(-10.5,10.,30)]) for q in(-1,1)]+[np.array([[x,-.0,z] for x in np.linspace(-3.4,3.4,30)]) for z in(10.,)]+[np.array([[x,0,z] for x in np.linspace(-1.5,1.5,30)]) for z in(-10.5,-3.)],[np.full(30,.17)]*2+[np.full(30,.24)]+[np.full(30,.15)]*2,St,14)),put(lathe('nose',[(0,-15.5),(.9,-15.),(1.7,-13.6),(1.9,-12.),(1.6,-10.7),(.5,-10.4),(0,-10.4)],K,72)),put(lathe('bag',[(0,10.6),(.5,10.7),(1.0,11.3),(1.25,12.4),(1.1,13.6),(.5,14.3),(0,14.4)],Y,64))]);s.rope=tubes('rope',[np.stack([0*(z:=np.linspace(-60,60,60)),0*z+1.0,z],1)],[np.full(60,.11)],mat('ropem',(.88,.86,.78),.7,bump=.5,bscale=6),8)
def sled_():                                             # a weighted sled down to 830 feet
    s=Sea(740,(0,0,0),14,2.6);p=you(True);sl=Sled();up=A0>7;sn=Snow(520,(44,44,44),(0,6,0),.06,es=.8);b=Bubs(50,6,.26);g=mat('gog',(.02,.03,.05),.08,coat=1.);h=p.h;e=h.head['eye.L'];L=[ball('gl%d'%i,(0,0,0),(.30,.10,.22),g,4) for i in(0,1)]
    for o,q in zip(L,(-1,1)):p.wear(o,(q*(e[0]+.03),e[1]-.36,e[2]+.01))
    bd=lathe('band',[(1.02,-.10),(1.05,0),(1.02,.10)],g,72);bd.scale=(.80,1.02,1);p.wear(bd,(0,0,0));bd.hide_render=True;tk=[lathe('tick%d'%i,[(.16,-.25),(.34,-.2),(.34,.2),(.16,.25)],mat('tk',(1.,.30,.05),.35,coat=.5,emit=(1.,.25,.03),es=.5),32) for i in range(5)]
    def fr(t):
        s.set(FT(t));v=-26. if up else 26.;w=.05*math.sin(23*t);R=RZ(-.75+.05*math.sin(t))@RX(.05);c=V3(-1.5,-.9,0);H={sd:dict(at=(q*2.0,-1.15,18.95),x=(-.1*q,.25,1),z=(0,1,-.1),pole=(q,.2,-.5),curl=(.72,.75,.78,.8),thumb=(.7,.6)) for sd,q in(('R',-1),('L',1))};body(p,V3(w,0,.2*math.sin(1.3*t)),R,H,{'upperleg01.L':((1,0,0),2),'upperleg01.R':((1,0,0),-3),'lowerleg01.L':((1,0,0),6),'lowerleg01.R':((1,0,0),10),'foot.L':((1,0,0),30),'foot.R':((1,0,0),30),'head':((1,0,0),8 if not up else -16)});M=TR(w,0,.2*math.sin(1.3*t))@Matrix(r3(R).tolist()).to_4x4()@TR(0,-1.45,.2);sl.g.matrix_world=M;sl.rope.matrix_world=M
        for i,o in enumerate(tk):o.matrix_world=M@TR(0,1.0,(i*18-v*-1*t*1.0)%90-45)
        sn.set(t,v);b.set(np.array(M@Vector((0,0,-12 if up else 10)))[:3],t,24,24,1.2,1.);u=U(t);look(lerp((-10,-38,-6),(8,-33,5),u),lerp((0,0,.5),(0,0,2.4),u)+V3(0,0,3.6 if A0>1 else 0),48,t,.010,roll=lerp(-.10,.09,u))
    return fr
def button_():                                           # hit this button, it is about to get dark
    b=os.environ.get('BTN','SUBSCRIBE');tx=follow.text;follow.text=lambda n,w,*a,**k:tx(n,{'FOLLOW':b,'FOLLOWING':b+'D' if b[-1]=='E' else b+'ING'}[w],*a,**k);f=follow.ending(0,when('button'),DUR,finger(),top=(.012,.14,.40),low=(.0012,.018,.075),wide=.66);sn=Snow(240,(26,26,20),(0,4,0),.05);bb=Bubs(40,6,.3)
    def fr(t):f(t);sn.set(t,4.);bb.set((-7,3,-8),t,16,7,2.)
    return fr
def dark_():                                             # the last of the sunlight is gone
    s=Sea(1500,(0,0,0),12,1.);p=you();sn=Snow(560,(44,44,34),(0,6,0),.055,es=.6);T=when('gone');g=np.random.default_rng(4);n=46;gl=Swarm('lif',n,glow('lifm',(.25,.95,1.),2.4,1.),sub=2);gl.o.visible_shadow=False;P=g.uniform((-22,2,-13),(22,22,13),(n,3));q=g.uniform(0,TAU,n);z=g.uniform(.05,.13,n);e0=[o.data.energy for o in s.L];mk=MC['snowm']
    def fr(t):
        k=S(T-1.6,T+.25,t);s.set(lerp(1300,3300,k));m=lerp(1.,.03,k)*(1+0*t);w=S(T+.7,T+1.6,t);tint(MC['shirt_you'],V3(.02,.02,.026));m=max(m,.55*w)
        for o in s.L:o.data.energy*=m if o is not s.L[2] else max(m,.10+.8*w)
        e=mk.node_tree.nodes;[setattr(x.inputs[1],'default_value',float(.6*max(m,.12))) for x in e if x.type=='EMISSION'];sinkpose(p,t,f=1.);sn.set(t,7.);C=P+np.stack([.5*np.sin(t+q),0*q,(1.2*t+0*q)],1);gl.set(C,z*w*(.55+.45*np.sin(2.4*t+q*3))+1e-5);u=U(t);look(lerp((-7,-31,-2),(6,-27,-3),u),lerp((0,0,.6),(0,0,.4),u),50,t,.006,roll=lerp(-.07,.06,u))
    return fr
