"""Pistol shrimp animation. usage: python3 anim.py SHOT WORKER NWORKERS OUTDIR SCALE% SAMPLES [frame,frame,...]
SHOT is A-F (one process per shot). Frames that already exist are skipped, so a stopped render can be resumed."""
import sys,os,math,time
SH,W,NW,OUTD,SC,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6])
ONLY=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else None
FPS=24;CUT=[0,4.1,7.9,13.7,17.7,21.9,26.25];i='ABCDEF'.index(SH);T0,T1=CUT[i],CUT[i+1]
frames=[f for f in range(math.ceil(T0*FPS-1e-6),math.ceil(T1*FPS-1e-6))]
frames=[f for f in frames if f in ONLY] if ONLY else frames[W::NW]
frames=[f for f in frames if not os.path.exists(f'{OUTD}/f{f:04d}.png')]
if not frames: sys.exit()
HERE=os.path.dirname(os.path.abspath(__file__));_s=open(HERE+'/shrimp.py').read()
sys.argv=['shrimp.py','stun','x','50','4'];__file__=HERE+'/shrimp.py'
exec(_s[:_s.index("AIM=lambda")])          # helpers, sea floor, lights and water
V3=lambda *a:np.array(a,float)
# ---- tubes whose shape changes every frame ----
def tv(paths,radii,sides):
    V=[]
    for P,R in zip(paths,radii):
        P=np.asarray(P,float);R=np.broadcast_to(R,(len(P),));tg=np.gradient(P,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9
        ref=V3(0,1,0) if abs(tg[0][1])<.9 else V3(1,0,0);a=np.cross(tg,ref);a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(tg,a);th=np.linspace(0,2*np.pi,sides,endpoint=False)
        V.append((P[:,None]+R[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None])).reshape(-1,3))
    return np.concatenate(V)
def setco(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());o.data.update()
class Tubes:
    def __init__(s,name,m,sides): s.n,s.m,s.k,s.o=name,m,sides,None
    def set(s,P,R):
        if s.o is None: s.o=tubes(s.n,P,R,s.m,s.k)
        setco(s.o,tv(P,R,s.k))
class Swarm:                                    # many small bubbles in one mesh
    def __init__(s,n,m):
        o=ball((0,0,0),1,m,sub=2);v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);s.b=v.reshape(-1,3);f=np.array([p.vertices[:] for p in o.data.polygons]);o.hide_render=True
        s.o=mesh('swarm',np.concatenate([s.b]*n),np.concatenate([f+k*len(s.b) for k in range(n)]),m);s.o.visible_shadow=False
    def set(s,C,R): setco(s.o,(C[:,None]+s.b[None]*np.maximum(R,1e-5)[:,None,None]).reshape(-1,3))
class Bub:
    def __init__(s):
        s.o=ball((0,0,0),1,BUB,sub=5);s.o.visible_shadow=False;v=np.empty(len(s.o.data.vertices)*3);s.o.data.vertices.foreach_get('co',v);s.b=v.reshape(-1,3);s.n=[n3(s.b+5,1.6,k)-.47 for k in(2,4,6)]
    def set(s,c,r,lump,t,stretch=1.):
        s.o.hide_render=bool(r<.012)
        k=1+lump*sum(s.n[j]*(.55+.6*math.sin(t*(3.1+j)+2.1*j)) for j in range(3));setco(s.o,s.b*k[:,None]*V3(stretch,1,1)*r);s.o.location=tuple(c)
class Hot:
    def __init__(s):
        m=emis('hot',(1,.70,.30),9,1.,True);nt=m.node_tree;w=[n for n in nt.nodes if n.type=='LAYER_WEIGHT'][0];w.inputs[0].default_value=.5;x=[n for n in nt.nodes if n.type=='MIX_SHADER'][0]
        a=nt.nodes.new('ShaderNodeMath');a.operation='SUBTRACT';a.inputs[0].default_value=1;p=nt.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=3.2;nt.links.new(w.outputs['Facing'],a.inputs[1]);nt.links.new(a.outputs[0],p.inputs[0]);nt.links.new(p.outputs[0],x.inputs[0])
        s.o=ball((0,0,0),1,m,sub=5);s.o.visible_shadow=False;l=bpy.data.lights.new('hl','POINT');l.color=(1,.68,.32);l.shadow_soft_size=.2;s.l=bpy.data.objects.new('hl',l);sc.collection.objects.link(s.l)
    def set(s,c,r,e): s.o.hide_render=bool(r<.004);s.o.location=tuple(c);s.o.scale=(max(r,1e-4),)*3;s.l.location=tuple(V3(*c)+[0,-.35,.2]);s.l.data.energy=float(e)
class Claw:
    def __init__(s,h=.022,glow=True):
        s.f=[sdf('cf',claw_fixed,(-.6,-.6,-.75),(2.95,.6,.75),h,SHELL(),clawcol)]
        s.d=[sdf('cd',claw_finger,(1.1,-.35,-.35),(2.95,.35,.8),h*.8,SHELL(),lambda v:mix(clawcol(v),PALE,sm(.24,.14,v[:,2])*sm(.24,.17,np.abs(v[:,0]-1.95))))];s.g=None
        if glow:
            s.g=mat('glow',(1,.42,.01),.3,emit=(1,.36,0),es=1);one=lambda v:np.ones((len(v),3))
            s.d.append(sdf('plug',lambda p:np.maximum(claw_finger(p)-.006,np.maximum(p[2]-.17,np.abs(p[0]-1.95)-.2)),(1.7,-.25,-.3),(2.2,.25,.25),.014,s.g,one))
            s.f.append(sdf('sock',lambda p:np.maximum(seg(p,(1.95,0,.2),(1.95,0,-.135),.172,.152),np.maximum(-seg(p,(1.95,0,.3),(1.95,0,-.13),.150,.130),p[2]-.03)),(1.7,-.25,-.4),(2.2,.25,.15),.012,s.g,one))
    def set(s,M,a,g=0.):
        H=Matrix.Translation(HG)@Matrix.Rotation(-a,4,'Y')@Matrix.Translation([-q for q in HG])
        for o in s.f:o.matrix_world=M
        for o in s.d:o.matrix_world=M@H
        if s.g:
            b=s.g.node_tree.nodes.get('Principled BSDF');c=PALE*.55*(1-g)+V3(1,.42,.01)*g;b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=1.15*g
CLOSED=-.13;OPEN=1.36
LM=mat('leg',(.72,.30,.12),.3,coat=.6);AN=mat('ant',(.62,.08,.05),.35,coat=.4);AR=mat('arm',(.62,.22,.08),.3,coat=.6)
class Shrimp:
    def __init__(s,sideglow=False):
        s.p=[sdf('body',body,(-3.7,-.7,.1),(2.0,.7,1.75),.026,SHELL(),bodycol)]
        fan=lambda p:np.minimum.reduce([ell(p,(-3.62,0,.33),(.42,.14,.07))]+[ell(p,(-3.66,q*o,.28),(.44,.15,.055)) for q in(-1,1) for o in(.20,.42)])
        s.p.append(sdf('fan',fan,(-4.2,-.65,.1),(-3.1,.65,.5),.02,SHELL(),lambda v:mix(np.broadcast_to(CREAM,v.shape),RUST,sm(-3.75,-3.95,v[:,0]))))
        pl=lambda p:np.minimum.reduce([ell(p,(x-.05,q*.2,.42),(.10,.07,.24)) for x in(-1.0,-1.45,-1.9,-2.35) for q in(-1,1)])
        s.p.append(sdf('pleo',pl,(-2.6,-.35,.1),(-.8,.35,.75),.02,SHELL(),lambda v:np.broadcast_to(PALE,v.shape)))
        ey=mat('eye',(.004,.004,.006),.05,coat=1);s.e=[ball((0,0,0),.105,ey,sub=4) for _ in(0,1)]
        s.legs=Tubes('legs',LM,10);s.ant=Tubes('ant',AN,8);s.arm=[Tubes('arm0',AR,14),Tubes('arm1',AR,14)]
        s.big=Claw();s.small=Claw(.03,sideglow)
    def mbig(s,r): return Matrix.Translation((1.75+r[0],-.72,.82+r[1]))@Matrix.Rotation(-.08,4,'Y')@Matrix.Rotation(.05,4,'Z')
    def msmall(s,r,k=.42): 
        q=(k-.42)/.58;return Matrix.Translation((1.85-.1*q+r[0],.62+.16*q,.72+.23*q+r[1]))@Matrix.Rotation(.12*(1-q),4,'Z')@Matrix.Rotation(-.12*q,4,'Y')@Matrix.Scale(k,4)
    def pose(s,t,r=(0,0),a=CLOSED,g=0.,walk=0.,sway=1.,k=.42,sa=.35,sg=0.,mb=None,stump=None):
        for o in s.p:o.location=(r[0],0,r[1])
        for q,o in zip((-1,1),s.e):o.location=(1.47+r[0],q*.21,1.24+r[1])
        P=[];R=[]
        for q in(-1,1):
            for i,x in enumerate((.65,.3,-.05,-.4)):
                ph=walk*9+i*1.7+(0 if q>0 else 2.6);fx=x+.45-.34*i+r[0]+(.16*math.sin(ph) if walk else 0);fz=.02+(.13*max(0,math.cos(ph)) if walk else 0)
                hx,hz=x+r[0],.68+r[1];l=leg([(hx,q*.32,hz),(hx+.25-.2*i,q*.85,.95+r[1]),((hx+.35-.28*i+fx)/2,q*1.2,.45+r[1]*.5+fz*.6),(fx,q*1.35,fz)],.075,.022,LM);P.append(l[0]);R.append(l[1])
        s.legs.set(P,R);u=np.linspace(0,1,40);A=[];R=[]
        for q in(-1,1):
            w=sway*np.stack([0*u,.35*u**1.6*np.sin(1.9*t+q-2*u),.30*u**1.6*np.sin(1.5*t+2*q-2*u)],1)
            A.append(np.stack([1.55+2.0*u-.9*u**2+r[0],q*(.2+1.5*u**1.3),1.05+1.6*u-.5*u**2+r[1]],1)+w);R.append(.03*(1-u)+.006)
            for j in(0,1):A.append(np.stack([1.6+(1.1-.2*j)*u+r[0],q*(.12+.4*u+.12*j*u),1.12+(.5+.3*j)*u+r[1]],1)+.35*w*(1+j));R.append(.024*(1-u)+.006)
        s.ant.set(A,R)
        M=mb if mb is not None else s.mbig(r);s.big.set(M,a,g);S=s.msmall(r,k);s.small.set(S,sa,sg)
        w=np.array(M@Vector((-.35,0,0))) if stump is None else V3(1.42+r[0],-.74,.84+r[1])
        l=leg([(.9+r[0],-.3,.8+r[1]),(1.1+r[0],-.62,.66+r[1]),tuple(w)],.14,.17 if stump is None else .12,AR);s.arm[0].set([l[0]],[l[1]])
        w=np.array(S@Vector((-.35,0,0)));z=(k-.42)/.58;l=leg([(.9+r[0],.3,.8+r[1]),(1.15+r[0],.6,.55+.1*z+r[1]),tuple(w)],.09+.05*z,.075+.095*z,AR);s.arm[1].set([l[0]],[l[1]]);return M
TIP=lambda M:np.array(M@Vector((2.75,0,.08)))
class Jet:                                       # streaks of fast water leaving the claw
    def __init__(s,n=54):
        s.t=Tubes('jet',emis('jet',(.66,.93,1),1.2,.30),6);r=np.random.default_rng(5);s.a=r.uniform(0,1,n);s.l=r.uniform(.25,.55,n);s.n=n
    def set(s,a,L,age,dur=1.,r0=.05,r1=.28):
        P=[];R=[]
        for k in range(s.n):
            th=k*2.4;q=math.sqrt((k+.5)/s.n);h=float(np.clip(age/.16,0,1))*((s.a[k]+age*2.3)%1.) if age>0 else 0.;b=max(0,h-s.l[k]);v=np.linspace(b,h+1e-3,24);w=(r0+(r1-r0)*v)*q
            P.append(V3(*a)+np.stack([v*L,w*np.cos(th+2.5*v),w*np.sin(th+2.5*v)+.08*v*L],1));f=max(0.,1-max(0,age-dur)/.25)*min(1,(1-h)*6) if age>0 else 0;R.append((.024*np.sin(np.pi*np.linspace(.03,.97,24)))*f+1e-5)
        s.t.o and setattr(s.t.o,'hide_render',age<=0 or age>dur+.25);s.t.set(P,R)
class Spray:                                     # little bubbles thrown out from a point at a moment
    def __init__(s,n,seed,rad=.05):
        r=np.random.default_rng(seed);s.d=r.normal(size=(n,3));s.d/=np.linalg.norm(s.d,axis=1)[:,None];s.v=r.uniform(.25,1,n);s.r=rad*r.uniform(.25,1,n);s.w=r.uniform(0,6.28,n);s.s=Swarm(n,BUB)
    def set(s,c,age,reach,bias=(0,0,0),life=2.6):
        s.s.o.hide_render=age<=0
        if age<=0:return
        e=1-math.exp(-age*4.5);C=V3(*c)+s.d*(s.v*reach*e)[:,None]+V3(*bias)*(s.v*e)[:,None]+np.stack([.03*np.sin(3*age+s.w),0*s.w,.28*age*s.v],1);s.s.set(C,s.r*min(1,age*9)*max(0,1-(age/life)**4))
def cam0():
    c=bpy.data.cameras.new('c');c.sensor_fit='VERTICAL';c.sensor_height=36;c.dof.use_dof=True;c.dof.aperture_fstop=1.4;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o;return o
CAM=cam0()
def shake(t,t0,a): 
    x=t-t0;return V3(math.sin(71*x),math.sin(93*x+1),math.sin(83*x+2))*a*math.exp(-7*x) if x>0 else V3(0,0,0)
def look(loc,tgt,lens,foc,sh=0): 
    loc=V3(*loc)+sh;tgt=V3(*tgt)+np.asarray(sh)*.5;CAM.location=tuple(loc);CAM.rotation_euler=Vector(tgt-loc).to_track_quat('-Z','Y').to_euler();CAM.data.lens=lens;CAM.data.dof.focus_distance=float(np.linalg.norm(V3(*foc)-loc))
S=lambda a,b,t:float(sm(a,b,t));mixv=lambda a,b,f:V3(*a)*(1-f)+V3(*b)*f
def snap(t,t0,a0=OPEN,d=.07): return a0+(CLOSED-a0)*float(np.clip((t-t0)/d,0,1))**2
bob=lambda t:.025*math.sin(2.1*t)
# ---- crab with real pincers ----
class Crab:
    def __init__(s):
        B=mat('crab',(.10,.30,.33),.3,coat=.7,bump=.3,bscale=14);BL=mat('crabl',(.75,.62,.42),.35,coat=.5);E=mat('ce',(.005,.005,.005),.05,coat=1)
        s.o=[(ball((0,0,0),(.62,.46,.26),B,.12,3),Matrix()),(ball((0,0,0),(.55,.40,.23),BL),Matrix.Translation((0,0,-.05)))]
        for q in(-1,1): s.o.append((ball((0,0,0),.075,E),Matrix.Translation((q*.2,.46,.27))))
        cc=lambda v:mix(np.broadcast_to(V3(.09,.27,.30),v.shape),[.85,.55,.30],sm(1.7,2.5,v[:,0]));s.cl=[]
        for q in(-1,1): s.cl.append((q,sdf('kf',claw_fixed,(-.6,-.6,-.75),(2.95,.6,.75),.045,mat('kc%d'%q,rough=.3,coat=.7,attr='Col'),cc),sdf('kd',claw_finger,(1.1,-.35,-.35),(2.95,.35,.8),.04,mat('kk%d'%q,rough=.3,coat=.7,attr='Col'),cc)))
        s.t=Tubes('crl',B,10)
    def set(s,M,t,move,limp):
        for o,m in s.o:o.matrix_world=M@m
        P=[];R=[]
        for q in(-1,1):
            for i in range(4):
                y=.25-.17*i;ph=t*13*move+i*1.6+(0 if q>0 else 3);d=.10*math.sin(ph)*min(1,move);z=.10*max(0,math.cos(ph))*min(1,move);tw=limp*.10*math.sin(5*t+i*2+q);c=1-.35*limp
                l=leg([(q*.45,y,-.02),(q*.95*c,y*1.7,.28+tw),(q*1.25*c,y*2.2+d,-.05+z+tw*1.5+.1*limp),(q*1.35*c-.25*q*limp,y*2.4+d,-.38+z+.35*limp+tw*2)],.07,.018,None);P.append(l[0]);R.append(l[1])
            up=.12*math.sin(3*t+q)*(1-limp);e=(q*.80,.60,.08+.4*up-.1*limp);l=leg([(q*.42,.3,0),(q*.72,.42,.10),e],.07,.075,None);P.append(l[0]);R.append(l[1])
            K=M@Matrix.Translation(e)@Matrix.Rotation(math.pi/2+q*.30,4,'Z')@Matrix.Rotation(-.35*(1-limp)-up,4,'Y')@Matrix.Scale(.27,4)@Matrix.Translation((.3,0,0))
            _,f,k=s.cl[0 if q<0 else 1];f.matrix_world=K;k.matrix_world=K@Matrix.Translation(HG)@Matrix.Rotation(-(.55+.25*math.sin(6*t+q))*(1-.6*limp),4,'Y')@Matrix.Translation([-x for x in HG])
        s.t.set(P,R);s.t.o.matrix_world=M
# ---- scene dressing fixes: seat pebbles on the sand, drifting motes, moving light ripples ----
sand=bpy.data.objects['sand'];sv=np.empty(len(sand.data.vertices)*3);sand.data.vertices.foreach_get('co',sv);sv=sv.reshape(520,520,3)
def ground(x,y): return float(sv[int(np.clip(round((x+26)/52*519),0,519)),int(np.clip(round((y+9)/49*519),0,519)),2])
MO=bpy.data.objects.new('mo',None);sc.collection.objects.link(MO)
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.data.materials: continue
    n=o.data.materials[0].name
    if n[:2] in('p0','p1','p2'): 
        z=max(v.co.z for v in o.data.vertices);o.location.z=ground(o.location.x,o.location.y)+.35*z
    if n.startswith('mote'): o.parent=MO
CA=[]
for l in bpy.data.lights:
    if l.type=='SPOT':
        for n in l.node_tree.nodes:
            if n.type=='TEX_VORONOI': n.voronoi_dimensions='4D';CA.append(n)
# ---- shots ----
if SH=='A':
    s=Shrimp();j=Jet();b=Bub();h=Hot();p=Spray(70,1);q=Spray(60,2,.04);F0=.50
    def frame(t):
        rc=-.22*S(F0+.02,F0+.14,t)*(1-S(F0+.25,F0+1.2,t));M=s.pose(t,(rc,bob(t)),snap(t,F0),sway=1+2*math.exp(-3*abs(t-.7)));tp=TIP(s.mbig((0,0)));c=tp+V3(1.35+.12*t,0,.13+.02*t)
        j.set(TIP(M)-[.2,0,0],1.6,t-F0-.06,.55);g=S(F0+.08,1.15,t);end=3.38;r=.60*g*(1-.35*S(1.9,2.9,t))*(1-S(2.95,end,t))+.02
        b.set(c,r if F0+.08<t<end else 0,.35+.4*S(1.5,3.,t),t,1.15);k=S(1.5,2.6,t);fl=math.exp(-((t-end)/.09)**2) if t<end else math.exp(-(t-end)/.16)
        h.set(c,(.10+.14*k+.02*math.sin(30*t))*k*(t<end)+.36*fl*(t>2.9),120*k*(t<end)+200*fl*(t>2.9));p.set(tp+[.6,0,.08],t-F0-.05,.32,(1.1,0,0));q.set(c,t-end,.95)
        u=S(0,4,t);look(mixv((9.6,-7.4,3.3),(10.2,-5.6,2.7),u),mixv((3.2,-.45,.95),(5.25,-.65,1.05),S(.2,2.2,t)),44+10*u,tp+[.6,0,0],shake(t,F0+.07,.07)+shake(t,end,.09))
elif SH=='B':
    s=Shrimp();j=Jet();p=Spray(80,3)
    def frame(t):
        F=6.90;a=CLOSED+(1.45-CLOSED)*S(4.2,5.55,t);a+=.018*math.sin(55*t)*S(5.7,6.6,t);a=snap(t,F,a) if t>F else a;g=S(5.0,5.7,t)*(1-S(F+.1,F+.5,t));rc=-.10*S(5.7,F,t)-.22*S(F+.03,F+.13,t)*(1-S(F+.3,F+.95,t))
        M=s.pose(t,(rc,bob(t)-.04*S(5.7,F,t)),a,g);tp=TIP(M);j.set(tp-[.2,0,0],1.5,t-F-.06,.5);p.set(tp+[.2,0,.05],t-F-.05,.4,(1.1,0,0))
        u=S(4.1,6.9,t);look(mixv((8.6,-6.2,3.4),(7.0,-4.5,3.35),u)+V3(0,0,.0),mixv((3.0,-.7,1.05),(3.55,-.72,1.15),u),mixv((44,)*3,(47,)*3,u)[0],M@Vector((1.8,0,.3)),shake(t,F+.07,.10))
elif SH=='C':
    s=Shrimp();j=Jet(70);b=Bub();p=Spray(110,4)
    def frame(t):
        H=9.25;a=1.15+(CLOSED-1.15)*float(np.clip((t-8.0)/(H-8.0),0,1))**2.4;g=1-S(H+.25,H+.9,t);rc=-.12*S(H,H+.15,t)*(1-S(H+.4,H+1.4,t));M=s.pose(t,(rc,0),a,g,sway=.4);tp=TIP(M)
        x=t-H-.12;j.set(tp-[.55,0,-.02],2.2,x*.62,2.35,.05,.34);r=.62*S(11.2,12.8,t)+.03*math.sin(9*t)*S(12.4,12.9,t);c=tp+V3(1.05+.35*S(11,13.7,t),0,.12);b.set(c,r if t>11.2 else 0,.45,t*.8,1.3);p.set(tp+[.5,0,.05],x*.6,.45,(1.5,0,0),3.4)
        u=S(8.9,11.4,t);v=S(11.2,13.7,t);so=np.array(M@Vector((1.95,0,.15)));look(mixv((6.0,-3.9,2.75),(8.2,-5.3,2.2),u)+V3(.5,.3,-.1)*v,mixv(so,tp+[.45,0,.05],u)+V3(.4,0,.05)*v,mixv((62,)*3,(47,)*3,u)[0],mixv(so,tp,u),shake(t,H,.06))
elif SH=='D':
    s=Shrimp();b=Bub();h=Hot();p=Spray(70,5,.035);q=Spray(130,6,.05);tp=TIP(s.mbig((0,0)));c=tp+V3(1.35,0,.14);LOC=V3(8.9,-5.0,2.1)
    fw=c-LOC;fw/=np.linalg.norm(fw);rt=np.cross(fw,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw);AO=[]
    for k in range(6):
        d=math.radians((50,90,130,230,270,310)[k]);dv=-(rt*math.cos(d)+up*math.sin(d));sd=np.cross(dv,fw);v=[-sd*.075-dv*.42,sd*.075-dv*.42,sd*.075-dv*.18,sd*.17-dv*.18,0*dv,-sd*.17-dv*.18,-sd*.075-dv*.18]
        me=bpy.data.meshes.new('ar');me.from_pydata([tuple(x) for x in v],[],[(0,1,2,6),(5,6,2,3,4)]);me.materials.append(emis('ar%d'%k,(1,.62,.01),1.15));o=bpy.data.objects.new('ar',me);o.visible_shadow=False;sc.collection.objects.link(o);AO.append((o,dv))
    def frame(t):
        E=16.72;s.pose(t,(0,bob(t)),CLOSED,sway=.8);r=.62*(1-.38*S(14.1,15.5,t))*(1-.97*float(np.clip((t-15.5)/(E-15.5),0,1))**1.8)*(1+.04*math.sin(16*t)*S(14,14.6,t));b.set(c,r if t<E else 0,.40+.7*S(14.2,16.3,t),t*1.6,1.15)
        for o,dv in AO: 
            k=S(13.95,14.25,t)*(1-S(15.7,16.1,t));o.hide_render=k<.02;o.scale=(max(k,.01),)*3;o.location=tuple(c-fw*.75-dv*(r*1.15+.16+.10*max(0,math.sin(9*(t-14)))))
        fl=0 if t<E-.05 else (1 if t<E+.05 else math.exp(-(t-E-.05)/.22));k=S(16.1,E,t)*(t<E);h.set(c,.14*k+.46*fl,90*k+260*fl);p.set(c,t-13.75,.6,life=6);q.set(c,t-E,1.15)
        u=S(13.7,16.7,t);look(LOC+(c-LOC)*.22*u,c+mixv((-.35,0,0),(0,0,0),u),46,c,shake(t,E,.12))
elif SH=='E':
    s=Shrimp();K=Crab();p=Spray(90,7);q=Spray(60,8);tp=TIP(s.mbig((0,0)));c=tp+V3(1.15,0,.14);SW=[]
    for k in range(3):
        m=emis('sh%d'%k,(1,.85,.5) if k==0 else (.75,.95,1),1.7,.8,True);nt=m.node_tree;w=[n for n in nt.nodes if n.type=='LAYER_WEIGHT'][0];w.inputs[0].default_value=.5;pm=[n for n in nt.nodes if n.type=='MATH'][0]
        pw=nt.nodes.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=5;nt.links.new(w.outputs['Facing'],pw.inputs[0]);nt.links.new(pw.outputs[0],pm.inputs[0]);o=ball(c,1,m,.05,k,5);o.visible_shadow=False;SW.append((o,pm))
    G=ground(7.3,-.6)
    def frame(t):
        wk=max(0,t-19.7);dx=.75*S(19.7,21.8,t);s.pose(t,(dx,bob(t)),CLOSED,walk=wk if wk>0 else 0);t0=17.95
        for k,(o,pm) in enumerate(SW): 
            x=t-t0-.13*k;o.hide_render=not 0<x<1.0;o.scale=(max(.05,2.9*(1-math.exp(-2.4*max(x,0)))),)*3;pm.inputs[1].default_value=.85*max(0,1-x/1.0)
        p.set(c,t-t0+.1,.8);hit=18.40;x=t-hit;x0=6.75-.35*S(17.7,hit,t)
        if x<0: M=Matrix.Translation((x0,-.65,ground(x0,-.65)+.42))@Matrix.Rotation(1.15,4,'Z');lp=0;mv=1
        else:
            v=min(x/1.25,1);e=1-(1-v)**1.6;z=G+.42+(1.35*4*v*(1-v))+(-.12)*v+(.05*math.sin(12*(x-1.25))*math.exp(-5*(x-1.25)) if x>1.25 else 0);M=Matrix.Translation((x0+.75*e,-.65,z))@Matrix.Rotation(1.15+.5*e,4,'Z')@Matrix.Rotation(-math.pi*e*1.0,4,'X');lp=S(.1,1.1,x);mv=0
        K.set(M,t,mv,lp);q.set((x0,-.65,.7),x,.55,(.5,0,.3));u=S(17.7,21.9,t);look(mixv((11.7,-6.7,2.9),(11.2,-5.6,2.35),u),mixv((5.55,-.55,1.05),(6.35,-.6,.75),u),mixv((38,)*3,(43,)*3,u)[0],(5.8,-.6,1),shake(t,t0,.08)+shake(t,hit,.05))
else:
    s=Shrimp(True);p=Spray(50,9);j=Jet();h=Hot();q=Spray(70,10);st=ball((0,0,0),.125,mat('st',(.70,.14,.10),.35,coat=.4));G=ground(3.2,-1.3)
    def frame(t):
        L=22.75;x=t-L;r=(0,bob(t));mb=None
        if x>0:
            v=min(x/.75,1);z=.82+(G+.40-.82)*v**2+.05*math.sin(14*(x-.75))*math.exp(-6*(x-.75))*(x>.75);mb=Matrix.Translation((1.75+.25*v,-.72-.75*v,z))@Matrix.Rotation(-.55*v,4,'Z')@Matrix.Rotation(-.08+.14*v,4,'Y')@Matrix.Rotation(-.9*v,4,'X')
        k=.42+.58*S(24.05,25.25,t)+.03*math.sin(16*t)*S(24.05,24.2,t)*(1-S(25.1,25.3,t));gl=S(24.05,24.5,t);F=25.86;sa=.35+(1.25-.35)*S(24.7,25.45,t);sa=snap(t,F,sa) if t>F else sa
        s.pose(t,(r[0]-.15*S(F+.03,F+.13,t),r[1]),CLOSED+.25*S(0,.3,x),0,k=k,sa=sa,sg=gl,mb=mb,stump=None if x<=0 else 1,sway=1+1.5*math.exp(-3*abs(x)));st.hide_render=x<=0;st.location=(1.42,-.74,.84+r[1])
        p.set((1.5,-.74,.85),x,.4);tp=np.array(s.msmall(r,k)@Vector((2.75,0,.08)));j.set(tp-[.2,0,0],1.6,t-F-.06,.6);q.set(tp+[.3,0,.05],t-F-.05,.5,(1.1,0,0));fl=math.exp(-((t-26.1)/.08)**2);h.set(tp+[1.2,0,.12],.34*fl*(t>25.95),180*fl)
        u=S(21.9,23.4,t);v=S(23.9,25.6,t);look(mixv(mixv((9.6,-7.0,3.7),(9.0,-6.2,3.7),u),(9.6,-4.6,3.3),v),mixv(mixv((2.3,-.4,1.0),(2.0,-.5,.85),u),(2.9,.35,1.05),v),42+4*v,mixv((2.5,-.7,.9),(3.2,.7,1.1),v),shake(t,L,.05)+shake(t,F+.06,.09))
# ---- render ----
R=sc.render;R.engine='CYCLES';C=sc.cycles;C.samples=SP;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_prefilter=os.environ.get('PF','FAST');C.max_bounces=int(os.environ.get('MB',3));C.diffuse_bounces=2;C.glossy_bounces=3;C.transparent_max_bounces=24;C.caustics_reflective=False;C.caustics_refractive=False
C.use_light_tree=False
R.resolution_x,R.resolution_y=1080,1920;R.resolution_percentage=SC;R.threads_mode='FIXED';R.threads=1;R.use_persistent_data=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure=-.05;os.makedirs(OUTD,exist_ok=True)
for f in frames:
    t=f/FPS;z=time.time();frame(t);MO.location=(.05*t,0,.035*t)
    for n in CA:n.inputs['W'].default_value=.05*t
    C.seed=f;y=time.time();R.filepath=f'{OUTD}/f{f:04d}.png';bpy.ops.render.render(write_still=True);print('F',SH,f,round(y-z,1),round(time.time()-y,1),flush=True)
