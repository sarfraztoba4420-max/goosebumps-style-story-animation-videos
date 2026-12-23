"""A car whose trunk opens. 1 unit = 10 cm, the back of the car looks towards -y, the ground is z=0."""
from props import *
SIDE=[(-22.0,2.7),(-23.0,5.4),(-22.7,8.6),(-21.9,9.75),(-14.4,10.25),(-7.9,13.75),(-5.6,14.3),(1.2,14.25),(3.4,13.7),(10.4,9.75),(20.4,8.3),(22.6,6.7),(22.9,4.7),(22.1,2.6)]
HINGE=(-14.35,10.0);WY=(-13.6,13.8)                                            # trunk hinge (y,z); wheel positions
def poly(P,x,y):
    """signed distance to a closed outline"""
    P=np.asarray(P,float);d=np.full(np.shape(x),1e9);s=np.ones(np.shape(x))
    for i in range(len(P)):
        a,b=P[i],P[i-1];e=b-a;wx,wy=x-a[0],y-a[1];t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1);d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2);c1,c2,c3=y>=a[1],y<b[1],e[0]*wy>e[1]*wx;s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def inset(P,r):
    """outline moved inwards by r"""
    P=np.asarray(P,float);A=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1));e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];n=np.stack([-e[:,1],e[:,0]],1)*np.sign(A);m=n+np.roll(n,1,0);m/=np.linalg.norm(m,axis=1)[:,None];return P+m*(r/np.maximum((m*n).sum(1),.5))[:,None]
SIN=inset(SIDE,.85)
def body(p):
    """the closed car, without wheels"""
    x,y,z=np.abs(p[0]),p[1],p[2];w=8.75-1.5*np.clip((np.abs(y)-13.5)/9.5,0,1.2)**2-.40*np.clip(z-9.7,0,9)-.30*sm(9.3,10.3,z)-.05*np.clip(5.2-z,0,9)**2+.10*np.exp(-((z-8.6)/.5)**2);return smax(poly(SIN,y,z)-.85,(x-w)*.93,1.1)
def rb(p,x,y,z,r=.3): return boxf(p,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),((x[1]-x[0])/2,(y[1]-y[0])/2,(z[1]-z[0])/2),r)
def lidr(p,g=0.):
    """the part of the body that belongs to the trunk lid; g makes it bigger"""
    q=[np.abs(p[0]),p[1],p[2]];return np.minimum(rb(q,(-9,6.95+g),(-24,-14.6+g),(8.75-g,12),.5),rb(q,(-9,4.55+g),(-24,-20.6),(6.35-g,12),.4))
def tail(p,g=0.): q=[np.abs(p[0]),p[1],p[2]];return rb(q,(4.80-g,12),(-26,-19.3+g),(6.75-g,8.50+g),.35)
def head(p,g=0.): q=[np.abs(p[0]),p[1],p[2]];return rb(q,(4.6-g,12),(18.7-g,26),(6.05-g,7.55+g),.35)
def grill(p,g=0.): q=[np.abs(p[0]),p[1],p[2]];return rb(q,(-9,3.7+g),(18,26),(4.9-g,6.8+g),.4)
def wins(p,g=0.):
    """windows: two on each side, one at the back, one in front"""
    x,y,z=np.abs(p[0]),p[1],p[2];s1=poly([(-11.6,10.45),(-7.3,13.0),(-3.1,13.3),(-3.1,10.45)],y,z);s2=poly([(-2.3,10.45),(-2.3,13.3),(1.1,13.3),(3.0,12.7),(7.0,10.45)],y,z);a=np.maximum(np.minimum(s1,s2)-g-.12,3.8-x);wx=6.25-.40*np.clip(z-10,0,9);b=np.maximum.reduce([x-wx-g,y+8.55-g,-13.75-g-y,10.2-z]);c=np.maximum.reduce([x-wx-.15-g,4.0-g-y,y-9.7-g,10.0-z]);return np.minimum(np.minimum(a,b),c)
def cave(p):
    """the space inside the trunk"""
    return np.maximum(rb(p,(-6.75,6.75),(-21.85,-9.6),(3.5,9.25),.7),-np.maximum(np.hypot(p[1]-WY[0],p[2]-3.35)-4.35,5.25-np.abs(p[0])))
def surfx(y,z):
    """how far out the side of the car is at (y,z)"""
    a,b=np.zeros(len(y)),np.full(len(y),11.)
    for _ in range(26): m=(a+b)/2;o=body([m,y,z])>0;a,b=np.where(o,a,m),np.where(o,m,b)
    return a
PAINT=lambda n,c:mat('paint_'+n,c,.27,metal=.30,coat=1.)
CARPET=(.060,.062,.072)
_c={}
def shapes(h=.20):
    """all body parts; built once and kept in render/, which git ignores"""
    if _c:return _c
    import hashlib;K=('shell','glass','lid','tail','head','grill');d=ROOT+'/render';k=d+'/car_%s.npz'%hashlib.md5(open(__file__,'rb').read().split(b'PAINT=')[0]+open(__file__,'rb').read().split(b'def shapes')[1].split(b'def share')[0]).hexdigest()[:10]
    if os.path.exists(k):
        with np.load(k) as z:
            for q in K:_c[q]=(z[q+'v'],z[q+'f'])
        return _c
    build(h);os.makedirs(d,exist_ok=True);tmp=k[:-4]+'_%d.npz'%os.getpid();np.savez(tmp,**{q+'v':_c[q][0].astype(np.float32) for q in K},**{q+'f':_c[q][1].astype(np.int32) for q in K});os.replace(tmp,k);return _c
def build(h):
    lo,hi=(-9.6,-23.8,2.0),(9.6,23.8,15.);B=lambda p:body(p)
    def shell(p):
        b=B(p);x,y,z=np.abs(p[0]),p[1],p[2];o=b
        for w in WY:o=smax(o,-np.maximum(np.hypot(y-w,z-3.35)-3.85,5.7-x),.25)
        o=np.maximum(o,-np.maximum(lidr(p,.09),-(b+1.15)));return np.maximum(o,-cave(p))
    _c['shell']=iso(shell,lo,hi,h);_c['glass']=iso(lambda p:np.maximum.reduce([wins(p,.05),B(p)-.045,-(B(p)+.4)]),(-9.6,-14.5,9.6),(9.6,10.6,14.8),.14)
    _c['lid']=iso(lambda p:np.maximum.reduce([lidr(p),B(p),-(B(p)+.42)]),(-7.6,-23.6,5.9),(7.6,-14.,11.2),.11)
    _c['tail']=iso(lambda p:np.maximum.reduce([tail(p),B(p)-.07,-(B(p)+.3)]),(-9.4,-23.6,6.2),(9.4,-18.8,9.),.11);_c['head']=iso(lambda p:np.maximum.reduce([head(p),B(p)-.07,-(B(p)+.3)]),(-9.4,18.2,5.6),(9.4,23.6,8.),.13);_c['grill']=iso(lambda p:np.maximum.reduce([grill(p),B(p)-.05,-(B(p)+.3)]),(-4.2,17.6,4.4),(4.2,23.6,7.2),.13);return _c
def share(name,key,m,colf=None):
    """copies of one car part use the same points"""
    k='car_'+key;me=bpy.data.meshes.get(k)
    if me is None:
        v,f=shapes()[key];o=mesh(k,v,f,m,colf(v) if colf else None);me=o.data
        if o.name!=name:show(False,o)
    o=link(bpy.data.objects.new(name,me));o.material_slots[0].link='OBJECT';o.material_slots[0].material=m;return o
def shellmat(n,c):
    """paint outside, carpet inside the trunk: the point colour's first value mixes the two"""
    k='shell_'+n
    if k in MC:return MC[k]
    m=MC[k]=bpy.data.materials.new(k);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links.new;I=N.get('Principled BSDF').inputs;a=N.new('ShaderNodeVertexColor');a.layer_name='Col';sx=N.new('ShaderNodeSeparateColor');L(a.outputs[0],sx.inputs[0])
    def pick(x,y,sock,rgb=False):
        q=N.new('ShaderNodeMix');q.data_type='RGBA' if rgb else 'FLOAT';i,j=(6,7) if rgb else (2,3);q.inputs[i].default_value=x;q.inputs[j].default_value=y;L(sx.outputs[0],q.inputs[0]);L(q.outputs[2 if rgb else 0],I[sock])
    pick((*CARPET,1),(*c,1),'Base Color',True);pick(.95,.27,'Roughness');pick(0.,.30,'Metallic');pick(0.,1.,'Coat Weight');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=7;t.inputs['Detail'].default_value=3;r=N.new('ShaderNodeAttribute');r.attribute_name='rest';L(r.outputs['Vector'],t.inputs['Vector']);b=N.new('ShaderNodeBump');b.inputs['Distance'].default_value=.12;iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1.;L(sx.outputs[0],iv.inputs[1]);L(iv.outputs[0],b.inputs['Strength']);L(t.outputs[0],b.inputs['Height']);L(b.outputs[0],I['Normal']);return m
def pictogram(name,m,s=1.):
    """escape sign: a person who jumps out of an open trunk, in the x-z plane, about 2 wide"""
    a=lambda *q:np.array(q,float);car=[a((-.98,0,-.42),(-.98,0,-.05),(-.80,0,.05),(-.52,0,.08),(-.30,0,.36),(.02,0,.36),(.16,0,.10)),a((.12,0,.12),(.30,0,.78)),a((.16,0,.10),(.20,0,-.05),(.74,0,-.05),(.80,0,-.42)),a((-.98,0,-.42),(.80,0,-.42))]
    man=[a((.40,0,.02),(.68,0,.36)),a((.66,0,.33),(.86,0,.22),(1.04,0,.34)),a((.66,0,.33),(.50,0,.52),(.34,0,.46)),a((.40,0,.02),(.70,0,-.02),(.92,0,.06)),a((.40,0,.02),(.26,0,-.16))];P=[];R=[]
    for L,r in((car,.045),(man,.075)):
        for q in L: u=np.linspace(0,1,24);k=np.linspace(0,1,len(q));P.append(np.stack([np.interp(u,k,q[:,i]) for i in range(3)],1)*s);R.append(np.full(24,r*s))
    t=np.linspace(0,1,24);P.append(np.stack([.80+0*t,(t-.5)*.05,.54+0*t],1)*s);R.append(np.sqrt(np.clip(1-((t-.5)*2)**2,0,1))*.135*s+.001)
    for x in(-.62,.44): P.append(np.stack([x+0*t,(t-.5)*.05,-.42+0*t],1)*s);R.append(np.sqrt(np.clip(1-((t-.5)*2)**2,0,1))*.13*s+.001)
    return tubes(name,P,R,m,10)
class Handle:
    """the glow-in-the-dark T handle on a short cable. It hangs from its origin along -z, its face looks to +y (into the trunk)"""
    def __init__(s,name='hd',k=1.):
        s.m=mat(name+'g',(.50,.86,.30),.38,coat=.35,emit=(.22,1.,.10),es=0.);s.i=mat(name+'i',(.015,.10,.03),.5);s.k=k;w,h,d=1.10,.50,.17;P=[(-w+.12,-h),(w-.12,-h),(w,-h+.12),(w,h-.12),(w-.12,h),(.34,h+.06),(.26,h+.20),(.24,1.05),(-.24,1.05),(-.26,h+.20),(-.34,h+.06),(-w+.12,h),(-w,h-.12),(-w,-h+.12)];s.p=[]
        q=extrude(name+'t',[[(x,y) for x,y in inset(P,-.0)]],.34,s.m,.12);q.matrix_world=Matrix.Identity(4);s.p.append(q);s.pic=pictogram(name+'p',s.i,.74);s.w=tubes(name+'w',[np.stack([0*np.linspace(0,1,8),0*np.linspace(0,1,8),np.linspace(1.0,2.2,8)],1)],[np.full(8,.055)],mat('cable',(.10,.10,.11),.4,metal=.5),10);s.l=light((0,0,0),(0,0,-1),0,.8,(.35,1.,.18),'POINT','hl'+name)
    def set(s,M,g=0.,power=60.):
        """M: where the cable starts; g: how strongly it glows"""
        M=M@Matrix.Scale(s.k,4);B=M@Matrix.Translation((0,0,-2.2));s.p[0].matrix_world=B@Matrix.Rotation(math.pi/2,4,'X');s.pic.matrix_world=B@Matrix.Translation((0,.175,-.02))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Diagonal((1,.4,1,1));s.w.matrix_world=B;tint(s.m,es=2.1*g);s.l.data.energy=power*g;s.l.location=(B@Vector((0,1.1,0)));s.at=np.array(B.translation);return s
    def show(s,on): show(on,*s.p,s.pic,s.w,s.l)
class Car:
    def __init__(s,name='car',col=(.62,.03,.035),plate='1995',handle=False,detail=True):
        s.n=name;X=np.abs;s.fix=[];s.lidp=[];s.wh=[]
        def cf(v): p=[v[:,0],v[:,1],v[:,2]];i=sm(-.55,-.25,body(p))*(1-sm(.25,.05,cave(p))*sm(-.02,-.30,body(p)));return np.stack([i,i,i],1)
        def lf(v): i=sm(-.33,-.12,body([v[:,0],v[:,1],v[:,2]]));return np.stack([i,i,i],1)
        s.fix.append(share(name+'_sh','shell',shellmat(name,col),cf));s.fix.append(share(name+'_gl','glass',mat('cglass',(.012,.016,.024),.05,coat=1.)));s.tl=mat('tail_'+name,(.50,.012,.012),.12,coat=1.,emit=(1.,.03,.015),es=.25);s.fix.append(share(name+'_tl','tail',s.tl));s.hl=mat('head_'+name,(.80,.84,.88),.10,coat=1.,emit=(1.,.95,.82),es=.15);s.fix.append(share(name+'_hl','head',s.hl));s.fix.append(share(name+'_gr','grill',mat('grill',(.015,.015,.018),.35,metal=.4)))
        s.lidp.append(share(name+'_ld','lid',shellmat(name,col),lf));bl=mat('trim',(.012,.012,.014),.5)
        if detail:
            Z=lambda a,n=60:np.stack([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(a)),np.array(a)[:,i]) for i in range(2)],1);L=[]
            for a in([(-10.6,10.2),(-9.6,8.4),(-9.4,6.9),(-7.2,3.4),(-2.7,3.2),(-2.7,10.2)],[(-2.7,3.2),(6.4,3.2),(7.6,5.0),(7.5,10.1)],[(-19.2,6.15),(-22.4,6.10)],[(17.9,6.0),(19.6,8.35)]):
                q=Z(a);x=surfx(q[:,0],q[:,1])
                for k in(-1,1):L.append(np.stack([k*(x+.002),q[:,0],q[:,1]],1))
            s.fix.append(tubes(name+'_ln',L,[np.full(60,.045)]*len(L),bl,6));y=np.array([-8.2,.6]);x=surfx(y,0*y+8.9)
            for i in range(2):
                for k in(-1,1):o=rbox(name+'_dh%d%d'%(i,k),(.30,1.5,.32),.12,mat('chrome',(.80,.82,.85),.16,metal=.9,coat=.4));o.location=(k*(x[i]+.12),y[i],8.9);s.fix.append(o)
            for k in(-1,1):o=ball(name+'_mi%d'%k,(k*9.1,6.5,10.55),(1.05,.55,.68),shellmat(name,col),3,colf=lambda v:np.ones((len(v),3)));s.fix.append(o)
            o=tubes(name+'_ex',[np.stack([0*np.linspace(0,1,6)+k*5.2,np.linspace(-18.5,-22.6,6),0*np.linspace(0,1,6)+2.25],1) for k in(-1,1)],[np.full(6,.36)]*2,mat('chrome',(.80,.82,.85),.16,metal=.9,coat=.4),20);s.fix.append(o)
        if plate:o=rbox(name+'_pl',(3.3,.12,1.55),.10,mat('plate',(.86,.87,.85),.4,coat=.3));o.location=(0,-22.86,7.45);s.lidp.append(o);t=text(name+'_pt',plate,1.05,.05,mat('platet',(.02,.07,.30),.4));t.matrix_world=Matrix.Translation((0,-22.94,7.07))@Matrix.Rotation(math.pi/2,4,'X');t.location=(0,-22.95,7.45);s.lidp.append(t)
        ty=lathe('tyre_'+name,[(1.95,-.9),(2.9,-1.02),(3.22,-.78),(3.30,-.4),(3.30,.4),(3.22,.78),(2.9,1.02),(1.95,.9)],mat('tyre',(.018,.018,.020),.75,bump=.2,bscale=8),64);th=np.linspace(0,TAU,5,endpoint=False);rim=mat('rim',(.70,.72,.76),.25,metal=.85,coat=.4);di=lathe('rimd_'+name,[(0,.52),(.55,.50),(.62,.30),(1.75,.12),(1.98,.55),(2.08,.86),(2.10,-.8),(0,-.8)][::-1],mat('rimb',(.05,.05,.055),.4,metal=.6),64);sp=tubes('rims_'+name,[np.stack([np.linspace(.3,2.02,10)*math.cos(a),np.linspace(.3,2.02,10)*math.sin(a),np.linspace(.60,.66,10)],1) for a in th]+[np.stack([2.0*np.cos(np.linspace(0,TAU,60)),2.0*np.sin(np.linspace(0,TAU,60)),0*np.linspace(0,1,60)+.72],1)],[np.linspace(.34,.24,10)]*5+[np.full(60,.13)],rim,10)
        for i,y in enumerate(WY):
            for k in(-1,1):
                for o0 in(ty,di,sp): o=link(bpy.data.objects.new('wh',o0.data));s.wh.append((o,k*7.45,y,k))
        show(False,ty,di,sp);s.h=Handle(name+'h') if handle else None;s.set()
    def lidm(s,a): return Matrix.Translation((0,*HINGE))@Matrix.Rotation(-a,4,'X')@Matrix.Translation((0,-HINGE[0],-HINGE[1]))
    def set(s,M=None,lid=0.,spin=0.,g=0.,brake=0.,pull=0.,power=60.):
        """M: where the car stands; lid: how far the trunk is open (radians); spin: wheel turn; g: glow of the handle; brake: tail lights 0..1"""
        M=Matrix.Identity(4) if M is None else M
        for o in s.fix:o.matrix_world=M@s.rest(o)
        L=M@s.lidm(lid)
        for o in s.lidp:o.matrix_world=L@s.rest(o)
        for o,x,y,k in s.wh:o.matrix_world=M@Matrix.Translation((x,y,3.30))@Matrix.Rotation(-spin,4,'X')@Matrix.Rotation(k*math.pi/2,4,'Y')
        tint(s.tl,es=.25+2.2*brake)
        if s.h:s.h.set(L@Matrix.Translation((0,-21.75,9.15))@Matrix.Rotation(.0+pull*.9,4,'X')@Matrix.Translation((0,0,-.35*pull)),g,power)
        return s
    def rest(s,o):
        if not hasattr(s,'r0'):s.r0={}
        if o.name not in s.r0:bpy.context.view_layer.update();s.r0[o.name]=o.matrix_world.copy()
        return s.r0[o.name]
    def objs(s): return s.fix+s.lidp+[w[0] for w in s.wh]
    def visible(s,on):
        show(on,*s.objs())
        if s.h:s.h.show(on)
