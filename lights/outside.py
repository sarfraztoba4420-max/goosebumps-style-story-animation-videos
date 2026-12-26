"""Outside the plane at night: open door, inflated slide, grass. The plane lies along x, its door looks towards -y; 1 unit = 10 cm (door sill 3.4 m high, slide at 37 degrees)."""
from lights.cabin import *
SILL=34.;TOP=V3(0,-20.6,33.4);END=V3(0,-64.,1.6);DOWN=nrm(END-TOP);UP=nrm(V3(0,-DOWN[2],DOWN[1])*-1);UP=UP if UP[2]>0 else -UP
def bed(u): return TOP+(END-TOP)*u-V3(0,0,1.3*math.sin(math.pi*min(max(u,0),1)))
class Outside:
    def __init__(s):
        world(top=(.02,.05,.13),low=(.004,.010,.03),k=.2,cy=.30,soft=.9);n=sc.world.node_tree.nodes;s.bg=[q for q in n if q.type=='BACKGROUND'][1];s.cam=[q for q in n if q.type=='BACKGROUND'][0];s.hs=[q for q in n if q.type=='HUE_SAT'][0]
        w=mat('fusw',(.62,.65,.70),.22,coat=.8);n_=140;a=np.linspace(0,TAU,120,endpoint=False);X=np.linspace(-190,190,n_);v=np.stack([np.stack([0*a+x,20*np.cos(a),43+20.5*np.sin(a)],1) for x in X]);o=mesh('fus',v.reshape(-1,3),gridfaces(n_,120)[:,::-1],w);s.fus=o
        surf=lambda z,k=0.:-(20+k)*math.sqrt(max(1-((z-43)/(20.5+k))**2,0));zz=np.linspace(SILL,SILL+18.6,30)
        st=np.stack([np.stack([X,0*X+surf(z,.08),0*X+z],1) for z in np.linspace(38.6,40.0,5)]);mesh('stripe',st.reshape(-1,3),gridfaces(5,n_),mat('strm',(.03,.20,.50),.25,coat=.8))
        def panel(name,x0,x1,z0,z1,k,m):
            x=np.linspace(x0,x1,5);z=np.linspace(z0,z1,24);return mesh(name,np.array([[(i,surf(j,k),j) for i in x] for j in z]).reshape(-1,3),gridfaces(24,5),m)
        panel('dfr',-5.2,5.2,SILL-.9,SILL+19.6,.12,mat('dfrm',(.30,.32,.36),.4,coat=.4));s.door=glow('doorm',(1.,.86,.62),1.6,1.);panel('dop',-4.3,4.3,SILL,SILL+18.6,.22,s.door).visible_shadow=False
        dr=panel('dleaf',5.9,14.8,SILL-.2,SILL+18.8,1.4,w);wi=glow('winm',(1.,.84,.58),1.5,1.);q=rrect(1.25,1.8,40)
        for i in range(-20,21):
            x=i*8.6+4.3
            if -7<x<16:continue
            r=np.stack([x+q[:,0],[surf(46.5+b,.12) for b in q[:,1]],46.5+q[:,1]],1);mesh('w%d'%i,np.r_[r,[[x,surf(46.5,.12),46.5]]],[(k,(k+1)%40,40) for k in range(40)],wi)
        # slide: two fat tubes with a bed between them
        ye=mat('slide',(.95,.58,.03),.38,coat=.45,bump=.10,bscale=2.,bdist=.05);u=np.linspace(-.05,1.03,60);P=np.array([bed(k) for k in u]);s.ye=ye;R=1.55+.10*np.cos(u*60)
        tubes('sl',[P+V3(q*4.3,0,.55) for q in(-1,1)]+[P+V3(q*1.4,0,-1.35) for q in(-1,0,1)],[R,R,R*.95,R*.95,R*.95],ye,20);B=np.stack([P+V3(x,0,-.35-.25*math.cos(x*1.1)) for x in np.linspace(-4,4,17)]);mesh('slb',B.reshape(-1,3),gridfaces(17,60)[:,::-1],mat('slb',(.80,.50,.05),.45,coat=.3))
        # ground
        g=np.linspace(-1,1,150);gx=np.sign(g)*np.abs(g)**1.6*260;gy=np.linspace(0,1,170)**1.5*-420+40;A,Bv=np.meshgrid(gx,gy,indexing='ij');q=fbm(A*.13+99,Bv*.13+99,4);q2=vnoise(A*1.1+500,Bv*1.1+900,8);C=mix(np.broadcast_to(V3(.06,.13,.045),A.shape+(3,)),[.12,.21,.06],q);C=mix(C,[.03,.07,.03],q2*.5);mesh('gnd',np.stack([A,Bv,.5*(q-.5)+.25*q2],-1).reshape(-1,3),gridfaces(150,170)[:,::-1],mat('gndm',rough=.95,attr=True),C.reshape(-1,3))
        r=np.random.default_rng(3);nb=9000;x=r.uniform(-46,46,nb);y=-58-r.uniform(0,1,nb)**1.4*110;h=r.uniform(.5,1.5,nb);bl=np.array([(-.10,0,0),(.10,0,0),(.03,.10,.6),(.0,.28,1.)]);an=r.uniform(0,TAU,nb);M=np.stack([np.stack([np.cos(an),-np.sin(an),0*an],1),np.stack([np.sin(an),np.cos(an),0*an],1),np.tile([0,0,1.],(nb,1))],1);gs=Swarm('grs',nb,mat('grsm',(.10,.21,.05),.8),bl,[(0,1,2),(0,2,3)] if False else [(0,1,2),(2,3,0)]);gs.set(np.stack([x,y,0*x],1),np.stack([1.1+0*h,h,h],1),M);s.grs=gs.o
        # the way out: people at a meeting point, two fire engines with lamps
        s.far=[];s.red=glow('redl',(1.,.06,.03),6.,1.);s.blu=glow('blul',(.10,.35,1.),6.,1.)
        for i,(x,y,rz) in enumerate(((-32,-205,.35),(36,-215,-.45))):
            b=mat('trk',(.70,.035,.025),.25,coat=.8);k=mat('trkd',(.03,.03,.04),.4,coat=.5);wt=mat('trkw',(.8,.8,.82),.3,coat=.5);O=[]
            for nme,size,p,m in(('b',(46,22,22),(0,0,18),b),('c',(17,22.6,19),(-29,0,16),b),('w',(12,23.2,8),(-31,0,20),k),('st',(66,22.8,2.2),(-6,0,11),wt),('la',(44,8,2.5),(2,0,31),wt)):o=rbox('tr%s%d'%(nme,i),size,1.2,m);put(o,p);O.append(o)
            for q in(-26,-2,14):
                for sd in(-1,1):o=lathe('wh%d%d%d'%(i,q,sd),[(0,-1.6),(5,-1.6),(5.6,-1),(5.6,1),(5,1.6),(0,1.6)],k,40);put(o,(q,sd*10.5,5.6),(math.pi/2,0,0));O.append(o)
            me=join(O,'truck%d'%i);t=inst('trk%d'%i,me,(x,y,0),rz);s.far.append(t)
            for q,m in((-3.5,s.red),(3.5,s.blu)):o=rbox('lamp%d%d'%(i,q>0),(5.5,5,3),.8,m);o.matrix_world=t.matrix_world@Matrix.Translation((-29,q,27));s.far.append(o)
        s.L=light((-60,-120,150),(0,-40,10),1.,60,(.55,.70,1.));s.warm=light((0,-34,44),(0,-52,8),1.,9,(1.,.80,.52));s.back=light((10,40,80),(0,-60,0),1.,30,(.6,.75,1.));s.key=light((14,-105,26),(0,-70,14),1.,14,(.75,.85,1.));s.res=light((0,-190,22),(0,-90,6),1.,30,(1.,.9,.75))
        s.star=Swarm('star',240,glow('stm',(1,1,1),1.4,1.),sub=1);az=r.uniform(-1.1,1.1,240);el=r.uniform(.07,.9,240);s.star.set(np.stack([430*np.sin(az)*np.cos(el),-430*np.cos(az)*np.cos(el),430*np.sin(el)],1),r.uniform(.25,.75,240));s.far.append(s.star.o);s.set(0,0)
    def set(s,t,k):
        """k: 0 = what an eye used to bright light sees (black), 1 = what an eye used to the dark sees"""
        s.bg.inputs[1].default_value=float(lerp(.012,.17,k));s.cam.inputs[1].default_value=float(lerp(.08,1.7,k));s.hs.inputs['Saturation'].default_value=.35;s.L.data.energy=float(lerp(0,150000,k));s.back.data.energy=float(lerp(16000,52000,k));s.warm.data.energy=float(lerp(13000,9000,k));s.key.data.energy=float(lerp(2500,9000,k));s.res.data.energy=float(70000*k)
        for o in s.far:show(k>.02,o)
        f=math.sin(13*t)>0;s.red.node_tree.nodes['alpha'].inputs[1].default_value=1.;[setattr(m.node_tree.nodes[[n.name for n in m.node_tree.nodes if n.type=='EMISSION'][0]].inputs[1],'default_value',7. if q else .5) for m,q in((s.red,f),(s.blu,not f))]
