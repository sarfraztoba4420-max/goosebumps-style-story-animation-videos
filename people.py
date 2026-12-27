"""Posable people and hands on top of human.py: skin, eyes, brows, hair, clothes, nails and finger curls."""
from human import *
SKINC=(.78,.43,.30)
def nrm(a): return a/(np.linalg.norm(a)+1e-9)
def handinfo(h,sd):
    """palm frame of one hand in the rest pose: origin (middle of the palm), axes x=along the fingers, y=towards the thumb, z=back of the hand; plus the curl axis of every finger"""
    w=h.head['wrist.'+sd];k=[h.head['finger%d-1.%s'%(i,sd)] for i in(2,3,4,5)];x=nrm(np.mean(k,0)-w);y=nrm(k[0]-k[3]);y=nrm(y-x*(x@y));z=np.cross(x,y);z=z if (sd=='L')==(z@np.array([1.,0,0])>0) or True else -z
    th=h.head['finger1-2.'+sd]                       # the thumb sits on the palm side
    if (th-np.mean(k,0))@z>0:z=-z
    return (w+np.mean(k,0))/2,np.stack([x,y,z]),x,y,z
def fingers(h,sd,curl,spread=0.,thumb=(.3,.3),):
    """pose entries for one hand. curl: 0..1 for index, middle, ring, little finger (or a triple per joint); thumb: (across the palm, bend)"""
    c,B,x,y,z=handinfo(h,sd);P={}
    for i,q in zip((2,3,4,5),curl):
        q=(q,)*3 if np.isscalar(q) else q;d=h.dir('finger%d-1.%s'%(i,sd));ax=nrm(np.cross(d,-z))
        P['finger%d-1.%s'%(i,sd)]=[(tuple(z),spread*(3.2-i)*9*(1 if np.cross(x,y)@z>0 else -1)),(tuple(ax),88*q[0])];P['finger%d-2.%s'%(i,sd)]=(tuple(ax),100*q[1]);P['finger%d-3.%s'%(i,sd)]=(tuple(ax),62*q[2])
    d=h.dir('finger1-2.'+sd);ax=nrm(np.cross(d,-z));ac=nrm(np.cross(d,-y));P['finger1-1.'+sd]=[(tuple(ax),46*thumb[0]),(tuple(ac),24*thumb[0])];P['finger1-2.'+sd]=(tuple(nrm(ac+.5*ax)),46*thumb[1]);P['finger1-3.'+sd]=(tuple(nrm(ac+.5*ax)),62*thumb[1]);return P
def skincol(h,tone=SKINC,face=True,sd=('L','R')):
    """skin colours for every point of the body: warmer knuckles, tips, lips and cheeks, pale nails, brows"""
    V=h.V;C=np.broadcast_to(np.asarray(tone,float),V.shape).copy();C=mix(C,np.asarray(tone)*[1.02,.86,.82],.5*fbm(V[:,0]*1.7+30,V[:,2]*1.7+V[:,1]+30,3));tone=np.asarray(tone)
    for s_ in sd:
        c,B,x,y,z=handinfo(h,s_)
        for i in range(1,6):
            j=['finger%d-%d.%s'%(i,k,s_) for k in(1,2,3)]
            for b in j[1:]:C=mix(C,tone*[1.02,.70,.62],h.near(h.head[b],.16)*.55)
            tip=h.tail[j[2]];C=mix(C,tone*[1.10,.80,.76],h.near(tip,.20)*.55)
    if face:
        a,b=h.head['jaw'],h.tail['jaw'];C=mix(C,tone*[1.08,.80,.76],(h.near(h.head['eye.L']+V3(.12,-.05,-.55),.42)+h.near(h.head['eye.R']+V3(-.12,-.05,-.55),.42))*.5)
    return C
class Hand:
    """one hand with forearm that can be put anywhere. set(origin, x, z, curl...) : x = where the fingers point, z = where the back of the hand looks"""
    def __init__(s,sd='R',sex='male',name='hand',tone=SKINC,arm=('lowerarm01','lowerarm02'),glove=None,sleeve=None,m=None):
        h=s.h=Human(sex,name);s.sd=sd;s.c,s.B,*_=handinfo(h,sd);b=['wrist.'+sd]+[a+'.'+sd for a in arm]+['metacarpal%d.%s'%(i,sd) for i in range(1,5)]+['finger%d-%d.%s'%(i,j,sd) for i in range(1,6) for j in(1,2,3)]
        f=h.region(b);C=skincol(h,tone,False,(sd,));s.nails(C,tone);m=m or mat('skinp',rough=.42,coat=.22,bump=.10,bscale=9,bdist=.01,attr=True)
        if glove is not None:m=mat('glove'+name,glove,.45,coat=.25,bump=.12,bscale=6,bdist=.01);C=None
        s.o,s.mv=h.build(name,f,m,C,2);s.flip=np.linalg.det(s.B)<0
    def nails(s,C,tone):
        h,sd=s.h,s.sd;c,B,x,y,z=handinfo(h,sd)
        for i in range(1,6):
            b='finger%d-3.%s'%(i,sd);t=h.tail[b];d=h.dir(b);zz=nrm(z-d*(z@d)) if i>1 else nrm(nrm(y*.35+z*.95)-d*(nrm(y*.35+z*.95)@d));r=h.V-(t-d*.10);a=r@d;u=r@zz;w=np.linalg.norm(r-np.outer(a,d)-np.outer(u,zz),axis=1);k=sm(.115,.085,np.sqrt((a/1.25)**2+w**2))*(u>.0);C[:]=mix(C,[.93,.66,.58],k)
    def set(s,o,x,z,curl=(.1,.1,.1,.1),thumb=(.2,.1),spread=0.,scale=1.,extra=None,fix=None):
        """fix: last change of the finished points, e.g. to keep the skin outside an object"""
        h=s.h;P=fingers(h,s.sd,curl,spread,thumb);P.update(extra or {});v=h.pose(P);x=nrm(np.asarray(x,float));z=np.asarray(z,float);z=nrm(z-x*(z@x));y=np.cross(z,x)*(1 if np.cross(s.B[2],s.B[0])@s.B[1]>0 else -1);T=np.stack([x,y,z]);s.T=T;s.O=np.asarray(o,float);s.v=(v-s.c)@s.B.T@T*scale+np.asarray(o);s.v=s.v if fix is None else fix(s.v);s.mv(s.v);return s
def vnormals(v,F):
    """smooth normals for a mesh with 3- and 4-cornered faces"""
    n=np.zeros_like(v);Q=np.array([f if len(f)==4 else list(f)+[f[2]] for f in F]);c=np.cross(v[Q[:,2]]-v[Q[:,0]],v[Q[:,3]]-v[Q[:,1]])
    for k in range(4):np.add.at(n,Q[:,k],c)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def cloth(name,col,cuts=(),rough=.75,bump=.25,bscale=30,stripe=None,coat=0.):
    """fabric that is cut off cleanly. cuts: ('ball',centre,radius) removes everything inside; ('plane',point,normal) removes the side the normal points to"""
    if name in MC:return MC[name]
    m=mat(name,col,rough,coat=coat,bump=bump,bscale=bscale,bdist=.01);n=m.node_tree.nodes;L=m.node_tree.links.new;b=n.get('Principled BSDF');a=n.new('ShaderNodeAttribute');a.attribute_name='rest';last=None
    for c in cuts:
        if c[0]=='ball': q=n.new('ShaderNodeVectorMath');q.operation='DISTANCE';L(a.outputs['Vector'],q.inputs[0]);q.inputs[1].default_value=tuple(c[1]);v=q.outputs['Value'];g=n.new('ShaderNodeMath');g.operation='GREATER_THAN';L(v,g.inputs[0]);g.inputs[1].default_value=c[2]
        else: q=n.new('ShaderNodeVectorMath');q.operation='DOT_PRODUCT';L(a.outputs['Vector'],q.inputs[0]);q.inputs[1].default_value=tuple(c[2]);g=n.new('ShaderNodeMath');g.operation='LESS_THAN';L(q.outputs['Value'],g.inputs[0]);g.inputs[1].default_value=float(np.dot(c[1],c[2]))
        if c[0]=='plane' and len(c)>3:                      # only on one side of the body (sleeves)
            sx=n.new('ShaderNodeSeparateXYZ');L(a.outputs['Vector'],sx.inputs[0]);k=n.new('ShaderNodeMath');k.operation='LESS_THAN' if c[3]>0 else 'GREATER_THAN';L(sx.outputs[0],k.inputs[0]);k.inputs[1].default_value=c[3];u=n.new('ShaderNodeMath');u.operation='MAXIMUM';L(k.outputs[0],u.inputs[0]);L(g.outputs[0],u.inputs[1]);g=u
        if last is None:last=g.outputs[0]
        else: k=n.new('ShaderNodeMath');k.operation='MULTIPLY';L(last,k.inputs[0]);L(g.outputs[0],k.inputs[1]);last=k.outputs[0]
    if last is not None:L(last,b.inputs['Alpha'])
    return m
def arc(a,b):
    """the turn (axis, degrees) that takes direction a to direction b"""
    a=nrm(a);b=nrm(b);c=np.cross(a,b);q=np.linalg.norm(c);return (tuple(c/q) if q>1e-6 else (1,0,0),math.degrees(math.atan2(q,a@b)))
def axang(R):
    q=Matrix(np.asarray(R).tolist()).to_quaternion();ax,an=q.to_axis_angle();return (tuple(ax),math.degrees(an))
class Person:
    """a whole dressed person. pose(P, loc, rz): P = bone rotations, loc = where the feet stand (1 unit = 10 cm), rz = turn around the vertical"""
    def __init__(s,name='p',sex='male',tone=SKINC,hair='short',haircol=(.075,.035,.018),shirt=(.75,.12,.10),pants=(.06,.10,.22),shoes=(.03,.03,.035),eye=(.10,.045,.02),sleeve='short',head=True,sub=2,brows=True,chest=False,fineeye=False):
        h=s.h=Human(sex,name);s.n=name;s.parts=[];s.rigid=[];s.sex=sex;C=skincol(h,tone);W=list(h.W);s.bvh=None;s.mouth(C);arms=[b+'.'+q for q in'LR' for b in('lowerarm01','lowerarm02','wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4')]+['finger%d-%d.%s'%(i,j,q) for q in'LR' for i in range(1,6) for j in(1,2,3)]
        up=[b+'.'+q for q in'LR' for b in('upperarm01','upperarm02')];tor=[b for b in W if b.startswith(('spine','clavicle','shoulder','breast','pelvis','root'))];leg=[b for b in W if b.startswith(('upperleg','lowerleg'))];foot=[b for b in W if b.startswith(('foot','toe'))];neck=[b for b in W if b.startswith('neck')];face=[b for b in W if b not in arms+up+tor+leg+foot+neck]
        m=mat('skin_'+name,rough=.42,coat=.22,bump=.08,bscale=9,bdist=.01,attr=True);bare=(face if head else [])+neck+arms+(up if sleeve!='long' else [])+['clavicle.L','clavicle.R','spine01','spine02']+(tor if chest else [])
        s.add('skin',h.region(bare,thr=.02),m,C,sub)
        sl=['upperarm01.L','upperarm01.R']+([] if sleeve=='none' else ['upperarm02.L','upperarm02.R'])+(['lowerarm01.L','lowerarm01.R','lowerarm02.L','lowerarm02.R'] if sleeve=='long' else [])
        nk=h.head['neck01'];hip=h.head['upperleg01.L'][2];cuts=[('ball',nk+V3(0,-.30,.34),1.0),('plane',(0,0,hip+.15),(0,0,-1))]
        for q in'LR':
            if sleeve!='none': b=('upperarm02.' if sleeve=='short' else 'lowerarm02.')+q;d=h.dir(b);cuts.append(('plane',h.tail[b]-d*(.35 if sleeve=='short' else .25),d,2.2*np.sign(d[0])))
        T=[f for f,g in zip(h.F,h.G) if g=='helper-tights'];ce=np.array([h.V[f].mean(0) for f in T]);hem=hip+.15;ank=h.head['foot.L'][2]+.15;ok=ce[:,2]>hem-.7
        for q in'LR':
            b=('upperarm01.' if sleeve=='none' else 'upperarm02.' if sleeve=='short' else 'lowerarm02.')+q;d=h.dir(b);pt=h.tail[b] if sleeve!='none' else h.head[b];arm=(h.dir('upperarm01.'+q));ok&=~(((ce-pt)@d>.45)&(((ce-h.head['upperarm01.'+q])@arm)>.3)&(np.abs(ce[:,0])>1.6))
        if shirt is not None:s.add('shirt',[f for f,k in zip(T,ok) if k],cloth('shirt_'+name,shirt,cuts),None,sub,.095)
        if pants is not None:s.add('pants',[f for f,k in zip(T,(ce[:,2]<hem+1.0)&(np.abs(ce[:,0])<2.6)&(ce[:,2]>ank-.25)) if k],cloth('pants_'+name,pants,(),.8,.3,40),None,sub,.055)
        if shoes is not None:s.add('shoes',[f for f,k in zip(T,ce[:,2]<ank+.25) if k],mat('shoes_'+name,shoes,.4,coat=.4),None,sub,.10)
        if head:
            for sd in'LR':
                i=np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='helper-%s-eye'%sd.lower()]));p=h.V[i];c=(p.max(0)+p.min(0))/2;r=(p.max(0)-p.min(0)).max()/2;v,f=ico(5);a=np.arccos(np.clip(-v[:,1],-1,1));C_=np.broadcast_to(V3(.88,.87,.85),v.shape);C_=mix(C_,np.asarray(eye)*(1+.0*a[:,None]),sm(.47,.43,a));C_=mix(C_,np.asarray(eye)*.35,np.exp(-((a-.45)/.035)**2));C_=mix(C_,[.004,.004,.004],sm(.21,.18,a))
                if fineeye:v,f,C_=roundeye(eye)
                o=mesh(name+'eye'+sd,v*r*.985,f,mat('eye',rough=.08,coat=1.,attr=True),C_);s.rigid.append((o,c,'eye'+sd))
            for g in('helper-upper-teeth','helper-lower-teeth'):s.add(g[7:],[f for f,k in zip(h.F,h.G) if k==g],mat('teeth',(.90,.87,.78),.2,coat=.6),None,1)
            s.add('tongue',[f for f,k in zip(h.F,h.G) if k=='helper-tongue'],mat('tongue',(.62,.12,.11),.3,coat=.6),None,1)
            if brows:s.browl(haircol)
            if hair=='flow':s.flow(haircol)
            elif hair:s.hair(hair,haircol)
        if head: t=h.V[np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='helper-upper-teeth']))];z=t[:,2].min()+.02;s.lips=s.cast((0,-6,z),(0,1,0))[0]
        s.pose({})
    def mouth(s,C):
        """paints the inside of the mouth dark: points near the teeth that have more face in front of them"""
        h=s.h;V=h.V;t=V[np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='helper-upper-teeth']))];c=t.mean(0)
        for i in np.where((np.abs(V[:,0])<.36)&(np.abs(V[:,2]-c[2])<.36)&(V[:,1]>t[:,1].min()-.12)&(V[:,1]<t[:,1].min()+1.1))[0]:
            q=s.cast((V[i,0],V[i,1]-.035,V[i,2]),(0,-1,0))
            if q is not None:C[i]=[.16,.015,.018]
    def add(s,k,f,m,C,sub,off=0.):
        if not f:return
        o,mv=s.h.build(s.n+k,f,m,C,sub);u=np.unique(np.concatenate([np.asarray(q) for q in f]));s.parts.append((o,mv,f,off,u))
    def cast(s,o,d):
        """where a ray hits the head in the rest pose"""
        if s.bvh is None:
            from mathutils.bvhtree import BVHTree
            f=[q for q,g in zip(s.h.F,s.h.G) if g=='body' and s.h.V[q[0]][2]>s.h.head['neck01'][2]-.6];me=bpy.data.meshes.new('t');u=np.unique(np.concatenate([np.asarray(q) for q in f]));r=np.full(len(s.h.V),-1);r[u]=np.arange(len(u));me.from_pydata(s.h.V[u].tolist(),[],[[int(r[i]) for i in q] for q in f]);ob=link(bpy.data.objects.new('t',me));q=ob.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2;bpy.context.view_layer.update();s.bvh=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get());bpy.data.objects.remove(ob)
        p=s.bvh.ray_cast(Vector(o),Vector(d));return None if p[0] is None else (np.array(p[0]),np.array(p[1]))
    def specs(s,col=(.10,.07,.03)):
        """round glasses"""
        G=mat('specs',col,.25,metal=.8);a=np.linspace(0,TAU,40);P=[];e=s.h.head['eye.L']
        for q in(-1,1):P.append(np.stack([q*(e[0]+.02)+.27*np.cos(a),0*a+e[1]-.43,e[2]-.03+.25*np.sin(a)],1))
        P.append(np.stack([np.linspace(-.07,.07,40),0*a+e[1]-.47,e[2]+.03+.03*np.sin(np.linspace(0,math.pi,40))],1))
        for q in(-1,1):P.append(np.stack([q*(e[0]+.29+.09*np.linspace(0,1,40)),e[1]-.43+1.25*np.linspace(0,1,40),e[2]+.02+0*a],1))
        o=tubes(s.n+'specs',P,[np.full(40,.022)]*5,G,8);s.rigid.append((o,V3(0,0,0),'head'));return s
    def tache(s,col,r=.060):
        """moustache"""
        z0=s.lips[2]+.115;P=[];R=[];u=np.linspace(0,1,20)
        for q in(-1,1):
            k=[]
            for x in u: h=s.cast((q*(.02+.30*x),-6,z0-.10*x**1.7),(0,1,0));k.append(h[0]+h[1]*.03)
            P.append(np.array(k));R.append(r*np.sqrt(np.clip(1-u**3,0,1))+.004)
        o=tubes(s.n+'tache',P,R,mat('tache_'+s.n,col,.7,bump=.5,bscale=50,bdist=.02),10);s.rigid.append((o,V3(0,0,0),'head'));return s
    def wear(s,o,off=(0,0,0),bone='head'):
        """an object made in the rest pose that follows the head (hat, helmet)"""
        s.rigid.append((o,V3(*off),bone));return o
    def browl(s,col):
        e=s.h.head['eye.L'];P=[];R=[];fe=s.sex=='female'
        for sd in(-1,1):
            q=np.linspace(0,1,26);pts=[]
            for u in q:
                x=sd*(.115+.40*u);z=e[2]+(.225 if fe else .205)+(.060 if fe else .070)*math.sin(min(u*1.35,1)*math.pi*.62)-(.075 if fe else .06)*max(u-.68,0)*3+.012*(1-u);r=s.cast((x,-6,z),(0,1,0));pts.append(r[0]+r[1]*.008)
            P.append(np.array(pts));R.append((.026 if fe else .040)*np.clip(q*7+.35,0,1)*np.clip((1-q)*2.2+.12,0,1))
        o=tubes(s.n+'brow',P,R,mat('brow_'+s.n,np.asarray(col)*.8,.7,bump=.5,bscale=60,bdist=.02),10);s.rigid.append((o,V3(0,0,0),'head'))
    def hair(s,kind,col):
        """hair volume: grown outwards from the scalp in every direction, with strands that run from the crown"""
        e=s.h.head['eye.L'];oz=e[2]-8.22;oy=e[1]+1.30;nT,nP=220,420;c=V3(0,-.42+oy,8.35+oz);cr=nrm(V3(0,.35,1.));e1=nrm(np.cross(cr,V3(1,0,0)));e2=np.cross(cr,e1);th=np.linspace(.004,2.75,nT);ph=np.linspace(0,TAU,nP,endpoint=False);T,P=np.meshgrid(th,ph,indexing='ij');D=np.cos(T)[...,None]*cr+np.sin(T)[...,None]*(np.cos(P)[...,None]*e1+np.sin(P)[...,None]*e2)
        ii=np.arange(0,nT+3,4).clip(0,nT-1);jj=np.arange(0,nP,6);g=np.zeros((len(ii),len(jj)))
        for a_,i in enumerate(ii):
            for b_,j in enumerate(jj):
                h=s.cast(tuple(c),tuple(D[i,j]));g[a_,b_]=1.3 if h is None else min(np.linalg.norm(h[0]-c),1.3)      # from the inside, so ears do not count
        g=np.c_[g,g[:,:1]];jj=np.r_[jj,nP];r=np.array([np.interp(np.arange(nP),jj,row) for row in g]);r=np.array([np.interp(np.arange(nT),ii,r[:,k]) for k in range(nP)]).T
        for _ in range(10):r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4;r=(np.roll(r,1,1)+2*r+np.roll(r,-1,1))/4
        X=c+D*r[...,None];x,y,z=X[...,0],X[...,1]-oy,X[...,2]-oz;ax=np.abs(x);front=sm(-.5,-1.0,y);w=1.3*(fbm(np.cos(P)*3+9,np.sin(P)*3+T*1.1+9,5)-.47);st=fbm(np.cos(P+w*.12)*26+60,np.sin(P+w*.12)*26+60+T*.9,3,4);cl=vnoise(np.cos(P+w*.2)*8+40,np.sin(P+w*.2)*8+40+T*.8,8)
        if kind=='short':
            line=8.99+.04*np.cos(x*3.+.5)-.62*sm(.50,.80,ax);low=np.where(y<-.62,line,np.interp(y,[-.60,-.42,-.24,.10,.5],[8.50,8.24,8.42,7.90,7.58]));up=sm(-.045,.045,z-low+.05*(cl-.5));t=.085+.13*sm(8.4,9.2,z)+.10*front*sm(8.85,9.15,z)+.07*(st-.47)+.10*(cl-.5);R=lerp(r-.22,r+t,up) if False else (r-.22)*(1-up)+(r+t)*up
        else:                                              # chin-long bob, open at the face
            cut=(7.05 if kind=='bob' else 6.3);dz=np.maximum(-D[...,2],1e-3);t=.15+.12*sm(8.7,7.9,z);R=r+t;side=sm(.75,-.55,D[...,2]);wide=1.06+.10*sm(-.2,-.8,D[...,2]);R=np.maximum(R,wide*side);R=np.where(D[...,2]<-.05,np.minimum(R,(c[2]-oz-cut)/dz),R)
            Y=c+D*R[...,None];X2,Y2,Z2=np.abs(Y[...,0]),Y[...,1]-oy,Y[...,2]-oz;face=sm(-.55,-.80,Y2)*sm(.80,.70,X2-.10*sm(8.0,7.2,Z2))*sm(9.12-.50*ax**2,9.04-.50*ax**2,Z2);R=R+(.06*(st-.47)+.12*(cl-.5))*(1-face);R=R*(1-face)+(np.minimum(r,1.0)-.30)*face
        col=np.asarray(col);C=mix(np.broadcast_to(col*.55,T.shape+(3,)),col*2.1,np.clip((st-.30)*1.9,0,1));o=mesh(s.n+'hair',(c+D*R[...,None]).reshape(-1,3),woodf(nT,nP),mat('hair_'+s.n,rough=.42,coat=.25,attr=True),C.reshape(-1,3));s.rigid.append((o,V3(0,0,0),'head'))
    def flow(s,col,end=6.62,n=58,part=.16,seed=4):
        """shoulder-long hair made of strands that fall to both sides of a parting"""
        e=s.h.head['eye.L'];oz=e[2]-8.22;oy=e[1]+1.30;c=V3(0,-.42+oy,8.35+oz);g=np.random.default_rng(seed);el=np.linspace(-1.2,1.571,30);az=np.linspace(-math.pi,math.pi,61);R=np.zeros((30,61))
        for i,a in enumerate(el):
            for j,b in enumerate(az): h=s.cast(tuple(c),(math.cos(a)*math.sin(b),-math.cos(a)*math.cos(b),math.sin(a)));R[i,j]=1.05 if h is None else min(np.linalg.norm(h[0]-c),1.2)
        for _ in range(4):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4;R[:,1:-1]=(R[:,:-2]+2*R[:,1:-1]+R[:,2:])/4
        def rad(d):
            a=np.arcsin(np.clip(d[:,2],-1,1));b=np.arctan2(d[:,0],-d[:,1]);i=np.clip((a-el[0])/(el[1]-el[0]),0,28.999);j=np.clip((b-az[0])/(az[1]-az[0]),0,59.999);i0,j0=i.astype(int),j.astype(int);fi,fj=i-i0,j-j0;return (R[i0,j0]*(1-fj)+R[i0,j0+1]*fj)*(1-fi)+(R[i0+1,j0]*(1-fj)+R[i0+1,j0+1]*fj)*fi
        P=[];W=[];C=[];nu,nv=18,16;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv+1)[1:]
        for lay in range(3):
            for q in(-1,1):
                for i in range(n):
                    k=np.clip((i+g.uniform(-.4,.4))/(n-1),0,1);ps=lerp(-.93,.95,k);d0=nrm(V3(part*(1-.5*k)+q*.012,math.sin(ps),math.cos(ps)));f=lerp(1.18,3.10,k**.92)+g.normal(0,.03);el1=lerp(-.28,-.06,k)+g.normal(0,.03);d1=V3(q*math.cos(el1)*math.sin(f),-math.cos(el1)*math.cos(f),math.sin(el1));om=math.acos(np.clip(d0@d1,-1,1));w=u**.9;D=(np.sin((1-w)*om)[:,None]*d0+np.sin(w*om)[:,None]*d1)/math.sin(om);D/=np.linalg.norm(D,axis=1)[:,None]
                    off=.035+.055*lay+g.uniform(0,.03)+.085*np.sin(np.clip(w*1.25,0,1)*math.pi)**.8*(.6+.4*k);a=c+D*(rad(D)+off)[:,None];p1=a[-1];o=nrm(V3(d1[0],d1[1],0));z1=end+oz+g.normal(0,.05)-.22*k*(1-k)*4*.3-.12*lay*0;t=np.clip(a[-1]-a[-2],-9,9);sl=np.linalg.norm(t);H=p1[2]-z1;b=np.stack([p1[0]+0*v,p1[1]+0*v,p1[2]-H*v],1)+o[None]*((.10*np.sin(v*math.pi*.9)-.17*v**3)*(1-.25*lay))[:,None]+np.cross(o,V3(0,0,1))[None]*(.035*np.sin(v*7+i*.55+lay))[:,None]
                    q_=np.concatenate([a,b]);
                    for _ in range(3):q_[nu-4:nu+5]=(q_[nu-5:nu+4]+2*q_[nu-4:nu+5]+q_[nu-3:nu+6])/4
                    L=np.linspace(0,1,nu+nv);P.append(q_);W.append((.060+.010*g.random())*np.clip(L*9+.35,0,1)*np.clip((1-L)*5+.30,0,1));m=np.clip(.62+.55*g.random()+.35*np.exp(-((L-.36)/.13)**2),0,2.);C.append(np.asarray(col)[None]*m[:,None])
        o=tubes(s.n+'hair',P,W,mat('hair_'+s.n,rough=.36,coat=.30,attr=True),7,C);s.rigid.append((o,V3(0,0,0),'head'))
    def pose(s,P,loc=(0,0,0),rz=0.,rot=None,gaze=(0,-1,0),warp=None,extra=None):
        """moves everything; the feet stay at loc. gaze: direction the eyes look, in head coordinates (or one per eye: left, right). warp: extra change of the points"""
        h=s.h;v=h.pose(P,extra);v=v if warp is None else warp(v);R=np.array(Matrix.Rotation(rz,3,'Z')) if rot is None else np.asarray(rot);b=V3(0,0,h.V[h.G_body][:,2].min()) if hasattr(h,'G_body') else V3(0,0,-8.45);tf=lambda p:(p-b)@R.T+np.asarray(loc,float);s.tf=tf
        for o,mv,f,off,u in s.parts:
            q=v
            if off: n=vnormals(v,f);q=v+n*off*(1+.55*(fbm(h.V[:,0]*1.5+h.V[:,1]*.8+30,h.V[:,2]*1.1+30,7)-.47)[:,None]*2)
            mv(tf(q))
        A=np.eye(4);A[:3,:3]=R;A[:3,3]=np.asarray(loc,float)-R@b;Hm=A@np.array(h.M['head'])
        for o,c,k in s.rigid:
            M=Hm.copy()
            if k!='head': d=nrm(np.asarray(gaze if np.isscalar(gaze[0]) else gaze['LR'.index(k[-1])],float));ax=np.cross([0,-1,0],d);an=math.asin(min(np.linalg.norm(ax),1));T=np.eye(4);T[:3,3]=c;T[:3,:3]=np.array(Matrix.Rotation(an,3,Vector(ax)) if an>1e-4 else Matrix.Identity(3));M=M@T
            o.matrix_world=Matrix(M.tolist())
        s.v=tf(v);s.Hm=Hm;return s
    def act(s,P=None,loc=(0,0,0),rz=0.,hands=None,**k):
        """pose with the hands put somewhere. hands: {'R':dict(at=middle of the palm, x=where the fingers point, z=where the back of the hand looks, pole=where the elbow points, curl, thumb, spread)}; a hand that is missing hangs down"""
        h=s.h;P=dict(P or {});R=np.array(Matrix.Rotation(rz,3,'Z'));b0=V3(0,0,h.V[h.G_body][:,2].min()) if hasattr(h,'G_body') else V3(0,0,-8.45);tob=lambda p:(np.asarray(p,float)-np.asarray(loc,float))@R+b0;M=h.mats(P);rot=lambda b:np.array(M[b])[:3,:3];s.palm={}
        for sd in'LR':
            q=dict((hands or {}).get(sd) or {});sg=1 if sd=='L' else -1;ua,la,lb,w=['%s.%s'%(b,sd) for b in('upperarm01','lowerarm01','lowerarm02','wrist')];c,B,*_=handinfo(h,sd);sh=(np.array(M[h.par[ua]])@np.r_[h.head[ua],1])[:3]
            if 'at' in q: at=tob(q['at']);x=nrm(np.asarray(q['x'],float)@R);z=np.asarray(q['z'],float)@R;pole=np.asarray(q.get('pole',(.3*sg,.5,-1)),float)@R
            else: at=sh+V3(.75*sg,-.25,-5.35);x=nrm(V3(-.04*sg,-.10,-1));z=V3(sg,-.25,0);pole=V3(.5*sg,1,0);q.setdefault('curl',(.22,.28,.32,.36));q.setdefault('thumb',(.15,.15))
            z=nrm(z-x*(z@x));y=np.cross(z,x)*(1 if np.cross(B[2],B[0])@B[1]>0 else -1);T=np.stack([x,y,z],1);wr=at-T@(B@(c-h.head[w]));L1=np.linalg.norm(h.head[la]-h.head[ua]);L2=np.linalg.norm(h.head[w]-h.head[la]);d=wr-sh;D=np.linalg.norm(d);u=d/D;D=min(D,(L1+L2)*.998);wr=sh+u*D
            a=math.acos(np.clip((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1));n=nrm(pole-u*(pole@u));el=sh+L1*(math.cos(a)*u+math.sin(a)*n);Rp=rot(h.par[ua]);m1=arc(h.head[la]-h.head[ua],Rp.T@(el-sh));R1=Rp@np.array(Matrix.Rotation(math.radians(m1[1]),3,Vector(m1[0])));m2=arc(h.head[w]-h.head[la],R1.T@(wr-el));R2=R1@np.array(Matrix.Rotation(math.radians(m2[1]),3,Vector(m2[0])))
            dr=nrm(h.head[w]-h.head[la]);m3=R2.T@T@B;f=lambda m,ax:2*math.atan2(np.dot(V3(*Matrix(m.tolist()).to_quaternion()[1:]),ax),Matrix(m.tolist()).to_quaternion()[0]);tw=(f(m3,dr)+math.pi)%TAU-math.pi;R3=np.array(Matrix.Rotation(tw*.55,3,Vector(dr)));P[ua]=m1;P[la]=m2;P[lb]=(tuple(dr),math.degrees(tw*.55));P[w]=axang(R3.T@m3);P.update(fingers(h,sd,q.get('curl',(.1,)*4),q.get('spread',0.),q.get('thumb',(.2,.1))));s.palm[sd]=R@(at-b0)+np.asarray(loc,float)
        return s.pose(P,loc,rz,**k)
    def bone(s,b,end=False):
        """where a joint is now"""
        p=np.r_[s.h.tail[b] if end else s.h.head[b],1];return s.tf((np.array(s.h.M[b])@p)[:3])
    def slim(s,y=.84,x=.93,z0=8.9,z1=14.9,w=1.75,belly=.70):
        """warp that makes the trunk thinner, so that armor or a vest fits over it"""
        h=s.h;V=h.V;b=V[h.G_body][:,2].min() if hasattr(h,'G_body') else -8.45;z=V[:,2]-b;k=sm(z0,z0+.9,z)*sm(z1,z1-.8,z)*sm(w,w-.45,np.abs(V[:,0]));i=k>.5;yy=y+(belly-y)*sm(12.6,11.2,z)
        def f(v):
            q=v.copy();m=v[i].mean(0);q[:,1]=m[1]+(v[:,1]-m[1])*(1-(1-yy)*k);q[:,0]=m[0]+(v[:,0]-m[0])*(1-(1-x)*k);return q
        return f
    def smile(s,k=1.):
        """shift of the face points for a happy look; pass it as extra= to act() or pose()"""
        h=s.h;V=h.V;L=s.lips;d=np.zeros_like(V);b=np.zeros(len(V),bool);b[np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='body']))]=True
        for q in(-1,1):
            for c,r,m in(((q*.25,L[1]+.10,L[2]),(.17,.34,.13),(q*.085,.045,.125)),((q*.40,L[1]+.22,L[2]+.33),(.21,.32,.17),(q*.01,-.045,.055)),((q*.31,L[1]+.42,h.head['eye.L'][2]-.13),(.17,.30,.07),(0,0,.030))): w=np.exp(-(((V-V3(*c))/V3(*r))**2).sum(1));d+=w[:,None]*V3(*m)
        w=np.exp(-(((V-V3(0,L[1]+.05,L[2]-.03))/V3(.15,.30,.10))**2).sum(1));d+=w[:,None]*V3(0,0,-.035);d[~b]=0;return d*k
    def mood(s,pain=0.,squint=0.,wide=0.,grin=0.,P=None):
        """a readable face. Adds to the pose P and returns (P, shift of the face points for extra=). pain: brows up in the middle, teeth showing, corners pulled out and down; squint: lids together; wide: lids and brows up"""
        h=s.h;V=h.V;L=s.lips;P=dict(P or {});X_=(1,0,0);lid=24*squint+4*pain-9*wide
        for q in'LR':P['orbicularis03.'+q]=(X_,lid);P['orbicularis04.'+q]=(X_,-.42*lid*(lid>0))
        d=s.smile(grin) if grin else np.zeros_like(V);b=np.zeros(len(V),bool);b[np.unique(np.concatenate([np.asarray(f) for f,g in zip(h.F,h.G) if g=='body']))]=True;e=h.head['eye.L'];D=np.zeros_like(V)
        for q in(-1,1):
            for c,r,m in(((q*.27,L[1]+.12,L[2]),(.15,.34,.15),(q*.10*pain,.05*pain,-.055*pain)),((q*.13,L[1]+.02,L[2]+.13),(.15,.25,.07),(0,-.01*pain,.050*pain)),((q*.13,e[1]-.4,e[2]+.24),(.15,.4,.13),(-q*.03*pain,0,.085*pain+.07*wide-.05*squint)),((q*.46,e[1]-.3,e[2]+.22),(.16,.4,.12),(0,0,-.050*pain+.07*wide-.04*squint)),((q*.36,L[1]+.30,e[2]-.30),(.20,.35,.12),(0,-.03*(pain+squint),.05*(pain+squint)))):w=np.exp(-(((V-V3(*c))/V3(*r))**2).sum(1));D+=w[:,None]*V3(*m)
        D[~b]=0
        o=bpy.data.objects.get(s.n+'brow')
        if o is not None:
            if not hasattr(s,'b0'):s.b0=verts(o).copy()
            v=s.b0.copy();u=np.clip((np.abs(v[:,0])-.115)/.40,0,1);v[:,2]+=(.105*(1-u)**1.2-.050*u)*pain+.085*wide-(.055-.02*u)*squint;v[:,0]-=np.sign(v[:,0])*.03*(pain+.6*squint)*(1-u);v[:,1]-=.012*pain;mesh(o.name,v)
        return P,d+D
    def visible(s,on): show(on,*[p[0] for p in s.parts],*[r[0] for r in s.rigid])
def roundeye(col,pupil=.215):
    """eyeball for close-ups: rings around the line of sight, so the pupil and the coloured part have clean round edges and fibres"""
    k=240;a=np.r_[0.002,np.linspace(.03,pupil-.012,6),np.linspace(pupil-.006,pupil+.012,5),np.linspace(pupil+.03,.43,16),np.linspace(.438,.478,8),np.linspace(.50,1.,14),np.linspace(1.1,math.pi-.002,22)];n=len(a);b=np.linspace(0,TAU,k,endpoint=False);T,P=np.meshgrid(a,b,indexing='ij')
    v=np.stack([np.sin(T)*np.cos(P),-np.cos(T),np.sin(T)*np.sin(P)],-1);c=np.asarray(col,float);f=.5*fbm(np.cos(P)*14+40+T*3,np.sin(P)*14+40+T*3,3,3)+.5*fbm(np.cos(P)*34+90+T*4,np.sin(P)*34+90,5,2);q=np.clip((T-pupil)/(.45-pupil),0,1)[...,None]
    I=mix(np.broadcast_to(c*.75,v.shape),np.minimum(c*2.6+.05,.9),np.clip((f-.36)*2.6,0,1));I=mix(I,[.42,.24,.07],np.exp(-((q[...,0]-.12)/.13)**2)*.55);I=I*(1-.85*sm(.72,1.,q[...,0])[...,None])
    C=mix(np.broadcast_to(V3(.88,.87,.85),v.shape),I,sm(.468,.442,T));C=mix(C,[.004,.004,.004],sm(pupil+.006,pupil-.004,T));return v.reshape(-1,3),woodf(n,k)[:,::-1],C.reshape(-1,3)
def woodf(n,k):
    i=np.arange(n*k).reshape(n,k);j=np.roll(i,-1,1);return np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4)
