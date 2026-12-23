"""The follow moment at the end of a reel: a big floating FOLLOW button that is pressed by something from the story.
In a reel's anim.py add the shot  Z=lambda: follow.ending(T0,T,T1,press)  (T0 start, T press, T1 end) and the end time to CUT.
press() builds the thing that presses and returns f(t,B): B.at(h,x,y) is the place h above the button face, B.n its direction, B.h(t) the usual height."""
from people import *
from props import Sparks,RBC
TH=math.radians(56);RM=Matrix.Rotation(TH,4,'X')
def pill(w,h,n=28):
    r=h/2;a=np.linspace(-math.pi/2,math.pi/2,n);return [(w/2-r+r*math.cos(q),r*math.sin(q)) for q in a]+[(-w/2+r-r*math.cos(q),-r*math.sin(q)) for q in a]
def setcol(m,c,es=None):
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*[float(q) for q in c],1)
    if es is not None:b.inputs['Emission Color'].default_value=(*[float(q) for q in c],1);b.inputs['Emission Strength'].default_value=float(es)
def fit(o,w,h):
    d=o.dimensions;return min(w/max(d.x,1e-3),h/max(d.y,1e-3))
class Button:
    def __init__(s,T0,T,T1,off=(.80,.022,.035),on=(.02,.46,.13),gl=0.):
        s.T0,s.T,s.T1,s.off,s.on,s.gl=T0,T,T1,V3(*off),V3(*on),gl;s.m=mat('btn',off,.24,coat=.7,emit=off,es=0.);s.cap=extrude('btn',[pill(6.9,2.8)],1.2,s.m,.26);s.base=extrude('btb',[pill(7.8,3.7)],1.0,mat('btb',(.80,.82,.86),.32,coat=.5),.28);w=mat('btt',(.95,.95,.95),.4,emit=(1,1,1),es=.25)
        s.t=[text('bt0','FOLLOW',1.4,.12,w,.02),text('bt1','FOLLOWING',1.0,.12,w,.02)];s.f=[fit(s.t[0],5.3,1.2),fit(s.t[1],5.0,1.1)];q=[(-.62,.02),(-.40,.24),(-.16,-.02),(.42,.60),(.64,.38),(-.16,-.46)];s.tick=extrude('btk',[q],.12,w,.02)
        s.rg=[lathe('rg%d'%i,[(1+.030*math.cos(a),.030*math.sin(a)) for a in np.linspace(0,TAU,9)],glow('rgm%d'%i,(1.,.93,.70) if i%2 else (.55,1.,.62),1.3,1.),96) for i in range(3)]
        for o in s.rg:o.visible_shadow=False
        n=s.nc=110;r=np.random.default_rng(7);an=r.uniform(0,TAU,n);s.cp=np.stack([3.9*np.cos(an),1.75*np.sin(an)],1)*r.uniform(.95,1.15,n)[:,None];s.cl=np.stack([np.cos(an)*r.uniform(1.,7.,n),np.sin(an)*r.uniform(1.,8.,n)+2.2,r.uniform(1.,6.5,n)],1);s.cw=r.uniform(3,9,n)*r.choice([-1,1],n);s.ca=nrm3(r.normal(size=(n,3)));s.cs=r.uniform(.7,1.25,n)[:,None]*V3(.20,.125,.012);pal=np.array([(.95,.62,.02),(.02,.46,.92),(.90,.05,.12),(.05,.60,.18),(.95,.95,.92),(.55,.10,.75)]);s.cc=pal[r.integers(0,6,n)];v=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float);f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];s.c=Swarm('conf',n,mat('confm',rough=.4,coat=.3,attr=True),v,f,col=True);s.set(T0)
    def d(s,t):
        """how deep the button is pushed in"""
        a=t-s.T
        return 0. if a<=0 else .66*S(0,.05,a) if a<.13 else .66*(1-spring(0,a-.13,.55,15))
    def h(s,t,top=4.7,wind=1.1):
        """height of the pressing thing: hovers, swings back, strikes at T, then lifts off"""
        a=t-s.T
        if a>=0:return 0. if a<.13 else top*.80*S(.13,.75,a)+.25*math.sin(2.6*(a-.13))*S(.3,.9,a)
        k=S(-.62,-.26,a);u=min(max((a+.26)/.26,0),1);return (top+.28*math.sin(3.1*(t-s.T0))+wind*k)*(1-u*u)
    def set(s,t):
        a=t-s.T;p=spring(s.T0-.25,t,.65,10);s.A=Matrix.Translation((0,0,.12*math.sin(1.9*(t-s.T0))))@Matrix.Rotation(.10*math.sin(1.35*(t-s.T0)+.4),4,'Z')@Matrix.Rotation(.05*math.sin(1.7*(t-s.T0)),4,'Y')@Matrix.Scale(max(p,.01),4)@RM;s.M=s.A@Matrix.Translation((0,0,-s.d(t)));M=np.array(s.M);s.n=nrm(M[:3,2]);s.x=nrm(M[:3,0]);s.y=nrm(M[:3,1])
        s.cap.matrix_world=s.M@Matrix.Translation((0,0,-.6));s.base.matrix_world=s.A@Matrix.Translation((0,0,-1.55));g=S(0,.035,a);setcol(s.m,lerp(s.off,s.on,g),s.gl*(1-g));MC['btt'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=float(.25+1.1*s.gl*(1-g));q=spring(0,a-.05,.5,13) if a>.05 else 0.
        show(a<=.05,s.t[0]);show(a>.05,s.t[1],s.tick);s.t[0].matrix_world=s.M@Matrix.Translation((0,0,.05))@Matrix.Scale(s.f[0],4);s.t[1].matrix_world=s.M@Matrix.Translation((-.52,0,.05))@Matrix.Scale(max(s.f[1]*q,.01),4);s.tick.matrix_world=s.M@Matrix.Translation((2.62,-.02,.05))@Matrix.Scale(max(.86*q,.01),4)
        for i,o in enumerate(s.rg): b=a-.05-.13*i;show(0<b<.75,o);k=1-math.exp(-4.2*max(b,0));o.matrix_world=s.A@Matrix.Translation((0,0,-.55))@Matrix.Diagonal((3.6+5.6*k,1.7+5.6*k,1.+2.5*(1-k),1));setalpha(MC['rgm%d'%i],.80*(1-S(.05,.60,b)))
        b=max(a-.04,0);show(a>.04,s.c.o)
        if a>.04:
            P=np.array(s.A@Matrix.Translation((0,0,-.4)));c0=(P[:3,:3]@np.c_[s.cp,np.zeros(s.nc)].T).T+P[:3,3];C=c0+(P[:3,:3]@s.cl.T).T*((1-math.exp(-1.5*b))/1.5)+V3(0,0,-3.6)*b*b;th=s.cw*b+s.cp[:,0]*3;K=np.zeros((s.nc,3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-s.ca[:,2],s.ca[:,1],s.ca[:,2],-s.ca[:,0],-s.ca[:,1],s.ca[:,0];R=np.eye(3)+np.sin(th)[:,None,None]*K+(1-np.cos(th))[:,None,None]*(K@K);s.c.set(C,s.cs*min(1,b*12),R,s.cc)
        return s
    def at(s,h=0.,x=0.,y=0.): return np.array(s.M@Vector((x,y,.06+h)))
def nrm3(v): return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
def frame3(x,y,z,p,k=1.): return Matrix.Translation(tuple(p))@Matrix(np.stack([x,y,z],1).tolist()).to_4x4()@Matrix.Scale(k,4)
def ending(T0,T,T1,press,top=(.12,.56,.84),low=(.025,.36,.68),off=(.80,.022,.035),on=(.02,.46,.13),wide=1.,dark=False,tz=-.55):
    """builds the scene; returns the frame function"""
    world(top=top,low=low);Ls=[(q,q.data.energy) for q in(light((-9,-13,15),(0,0,0),2300,6),light((11,-11,3),(0,0,0),620,7,(1,.92,.84)),light((3,12,14),(0,0,0),1700,7,(.82,.90,1)))];B=Button(T0,T,T1,off,on,.9 if dark else 0.);f=press();w=sc.world.node_tree.nodes;e=[n for n in w if n.type=='VALTORGB'][0].color_ramp.elements;b2=[n for n in w if n.type=='BACKGROUND'][1];c0=[np.array(q.color[:3]) for q in e];kb=b2.inputs[1].default_value
    def fr(t):
        if dark:
            g=lerp(.05,1.,S(T,T+.10,t));b2.inputs[1].default_value=float(kb*g)
            for q,c in zip(e,c0):q.color=(*[float(v) for v in c*lerp(.05,1.,S(T,T+.10,t))],1)
            for q,v in Ls:q.data.energy=float(v*g)
        B.set(t);f(t,B);a=max(t-T,0);j=.10*math.exp(-8*a)*math.sin(58*a);u=S(T0,T1,t);v=(t-T0)/(T1-T0);q=S(T-.3,T+.25,t);look(lerp((-4.6,-21.5,9.0),(3.6,-19.0,6.6),.5*u+.5*v)*V3(1,1-.07*q,1)*wide+V3(j,0,j),lerp((.15,0,tz),(-.05,0,tz-.2),u),50,t,.004,roll=lerp(-.05,.045,.5*u+.5*v))
    return fr
# ---------- things that press ----------
class Tip(Hand):
    """hand with a stretched index finger; the fingertip lands on the button"""
    def __init__(s,sd='R',**k): super().__init__(sd,**k);b='finger2-3.'+sd;s.i=np.argmin(np.linalg.norm(s.h.V-(s.h.tail[b]+.02*s.h.dir(b)),axis=1));s.q=1 if sd=='R' else -1
    def press(s,t,B,x=1.5,y=-.35,scale=3.3):
        r=S(.13,.62,t-B.T);p=B.at(B.h(t)+.10,x+2.5*s.q*r-.9*s.q*(1-S(-.7,-.1,t-B.T)),y-1.5*r-.4*(1-S(-.7,-.1,t-B.T)));w=.10*math.sin(2.3*(t-B.T0));X=nrm(-B.n*.80+B.y*.62-B.x*(.30+w)*s.q);a=dict(x=X,z=nrm(B.n*.55+B.y*.72+B.x*.15*s.q),curl=(.05,.74,.82,.86),thumb=(.75,.55),scale=scale);s.set((0,0,0),**a);return s.set(p-s.v[s.i],**a)
def finger(**k):
    def build(): h=Tip(**k);return lambda t,B:h.press(t,B)
    return build
def stamp(make,length,k=1.,spin=0.,x=0.,y=0.,lean=.16):
    """a long thing whose end hits the button. make() -> object that points along +z; length: its far end (z)"""
    def build():
        o=make()
        def f(t,B):
            z=nrm(-B.n+B.x*lean*math.sin(1.9*(t-B.T0)+.7)*(1 if t<B.T else .7)-B.y*.12);u=nrm(np.cross(B.y,z));v=np.cross(z,u);a=spin*(t-B.T0);o.matrix_world=frame3(u,v,z,B.at(B.h(t),x+1.2*S(.13,.7,t-B.T),y+3.1*S(.13,.62,t-B.T))-z*length*k,k)@Matrix.Rotation(a,4,'Z')
        return f
    return build
def cells():
    """a red blood cell jumps on the button, two others drift by"""
    R=RBC(3,'fr')
    def f(t,B):
        a=t-B.T;q=S(-.05,.03,a)*(1-S(.13,.30,a));r=max(a-.13,0);h=B.h(t) if a<.13 else 7.5*r-5.5*r*r;y=4.2*S(0,.55,r);w=.35*math.sin(2.4*(t-B.T0))*(1-S(-.35,-.02,a))+1.6*r
        R.set([B.at(h+.48-.16*q,.3+1.2*r,y),V3(-3.4+.5*math.sin(t),2.5,4.4+.5*math.sin(1.7*t)),V3(3.3+.4*math.cos(1.3*t),3.5,-4.6+.4*math.sin(1.4*t))],[nrm(B.n+B.y*math.sin(w)*.9+B.x*.25*math.sin(1.7*t)),nrm(V3(math.sin(1.1*t),-.8,math.cos(1.1*t))),nrm(V3(math.cos(.9*t),-.9,math.sin(.9*t)))],bend=[.10+.55*q,.2,.15],size=[.43,.25,.28],wob=[.03,.04,.04],t=t)
    return f
def bullet():
    """a lead musket ball hits the button and bounces off"""
    o=ball('fb',(0,0,0),1.,mat('lead',(.34,.35,.38),.34,metal=.85,bump=.3,bscale=9),5,.03);sp=Sparks('fs',60,4,(1.,.75,.30),5.,.10)
    def f(t,B):
        a=t-B.T;r=max(a-.07,0);h=B.h(t,5.2,1.6) if a<.07 else 8.*r-5.2*r*r;p=B.at(h+.62,.2+3.2*r,4.4*S(0,.8,r));o.matrix_world=Matrix.Translation(tuple(p))@Matrix.Rotation(5*t,4,V3(.5,.8,.2).tolist())@Matrix.Scale(.80,4);sp.set(B.at(.1,.2,0),tuple(B.n*1.),a,12,10,.5,1.1)
    return f
def die(make):
    """a tumbling die lands on the button"""
    def build():
        d=make()
        def f(t,B):
            a=t-B.T;r=max(a-.13,0);h=B.h(t,5.) if a<.13 else 7.*r-5.*r*r;k=.92;w=(B.T-t)*7. if a<0 else -6.5*r;M=frame3(B.x,B.y,B.n,B.at(h+k*(1+.35*abs(math.sin(2*w))),.1+1.5*r,3.7*S(0,.8,r)),k);d.put(M@Matrix.Rotation(w,4,'X')@Matrix.Rotation(.6*w,4,'Z')@Matrix.Rotation(.35*w,4,'Y'))
        return f
    return build
def stitch(th=None):
    """a curved surgical needle with thread pokes the button"""
    th=th or mat('fth',(.36,.05,.50),.45,coat=.3);st=mat('fst',(.86,.88,.92),.30,metal=.9)
    def f(t,B):
        a=t-B.T;l=S(.13,.62,a);h=B.h(t,3.9);R=2.05;q=np.linspace(0,1,70);A=2.5*q;w=.25*math.sin(2.2*(t-B.T0));X=nrm(B.x*(.55+w)+B.y*.85);x0,y0=-.35+.8*l,2.6*l;c=B.at(h,x0,y0);P=c+np.outer(R*np.sin(A),B.n)+np.outer(R*(1-np.cos(A)),X);tubes('fne',[P],[.17*np.clip(q*5+.02,0,1)**.8*np.clip((1-q)*3+.75,0,1)],st,18)
        e=P[-1];s=np.linspace(0,1,90);d=nrm(P[-1]-P[-2]);far=e+V3(4.2,1.5,2.6)+V3(0,0,.5*math.sin(2*t));Q=e+np.outer(s,far-e)+np.outer(3.*np.sin(np.pi*s)*np.exp(-2*s),d)+np.outer(.75*np.sin(np.pi*s),V3(0,0,-1))+np.stack([0*s,0*s,.28*s*np.sin(7*s-4*t)],1);tubes('ftt',[Q],[np.full(90,.085)],th,12)
    return f
def pull(k=2.25):
    """the glowing trunk handle hangs from the button; a hand pulls it and the light comes on"""
    from car import Handle
    g=Handle('fh',k);h=Hand('R',name='fhand')
    def f(t,B):
        a=t-B.T;p=1.15*(S(-.10,.03,a) if a<.13 else 1-spring(0,a-.13,.6,12));sw=.10*math.sin(2.6*(t-B.T0))*(1-S(-.9,-.6,a));top=np.array(B.A@Vector((0,-1.0,-1.6)));g.set(Matrix.Translation(tuple(top+V3(0,0,1.55-p)))@Matrix.Rotation(sw,4,'Y')@Matrix.Rotation(math.pi,4,'Z'),1.-.6*S(0,.3,a),500*(1-S(0,.12,a)));c=S(-.75,-.45,a);r=S(.14,.55,a);u=k/1.18;cu=lerp(.25,1.,c)*(1-r);h.set(g.at+V3(-.05,-.62,-.10)*u+V3(-.6,-4.2,-6.0)*(1-c)+V3(1.2,-3.5,-6.5)*r,(0,.30,.95),(0,-1,.28),curl=(.66*cu,.68*cu,.70*cu,.72*cu),thumb=(.55,.45),scale=u)
    return f
