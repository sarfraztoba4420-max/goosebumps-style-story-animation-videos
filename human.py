"""A posable human built from the MakeHuman base mesh (CC0). Units: 1 = 10 cm, standing on z, facing -y."""
from kit import *
H=ROOT+'/assets/human/'
class Human:
    def __init__(s,sex='male',name='human'):
        V=[];F=[];G=[];g=''
        for l in open(H+'base.obj'):
            if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
            elif l[:2]=='g ':g=l.split()[1]
            elif l[:2]=='f ':F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]);G.append(g)
        V=np.array(V)
        for l in open(H+f'caucasian-{sex}-young.target'):
            if l.strip() and l[0]!='#':i,a,b,c=l.split();V[int(i)]+=[float(a),float(b),float(c)]
        s.V=V[:,[0,2,1]]*[1,-1,1];s.F=F;s.G=np.array(G);R=json.load(open(H+'default.mhskel'));J={k:s.V[v].mean(0) for k,v in R['joints'].items()};B=R['bones'];s.head={b:J[q['head']] for b,q in B.items()};s.tail={b:J[q['tail']] for b,q in B.items()};s.par={b:q['parent'] for b,q in B.items()}
        s.order=[];todo=list(B)
        while todo:
            for b in list(todo):
                if not s.par[b] or s.par[b] in s.order:s.order.append(b);todo.remove(b)
        s.W={};tot=np.zeros(len(V))
        for b,w in json.load(open(H+'default_weights.mhw'))['weights'].items(): q=np.array(w,float).reshape(-1,2);s.W[b]=(q[:,0].astype(int),q[:,1]);np.add.at(tot,q[:,0].astype(int),q[:,1])
        s.tot=np.maximum(tot,1e-6);s.bare=tot<1e-6;s.name=name;s.P={}
    def dir(s,b): d=s.tail[b]-s.head[b];return d/np.linalg.norm(d)
    def shape(s,file):
        """how far every point moves for another body shape, e.g. 'male-muscle.target'"""
        d=np.zeros_like(s.V)
        for l in open(H+file):
            if l.strip() and l[0]!='#':i,a,b,c=l.split();d[int(i)]=[float(a),-float(c),float(b)]
        return d
    def mats(s,P):
        """the 4x4 matrix of every bone for a pose"""
        M={}
        for b in s.order:
            m=Matrix.Identity(4)
            for ax,dg in(P.get(b,[]) if isinstance(P.get(b),list) else [P[b]] if b in P else []):m=Matrix.Rotation(math.radians(dg),4,Vector(ax))@m
            h=Vector(s.head[b]);M[b]=(M[s.par[b]] if s.par[b] else Matrix.Identity(4))@Matrix.Translation(h)@m@Matrix.Translation(-h)
        return M
    def pose(s,P,extra=None):
        """P: {bone:(axis,degrees) or list of those}; axes are in the rest pose. returns the moved points. extra: shift of every point before posing"""
        M=s.mats(P);o=np.zeros_like(s.V);v=np.c_[s.V if extra is None else s.V+extra,np.ones(len(s.V))]
        for b,(i,w) in s.W.items(): np.add.at(o,i,w[:,None]*(v[i]@np.array(M[b])[:3].T))
        o/=s.tot[:,None];o[s.bare]=s.V[s.bare];s.M=M;return o
    def region(s,bones,groups=('body',),thr=.35):
        """faces whose points belong mostly to the given bones"""
        w=np.zeros(len(s.V))
        for b in bones:
            if b in s.W:np.add.at(w,*s.W[b])
        w/=s.tot;ok=np.isin(s.G,groups);return [f for f,k in zip(s.F,ok) if k and min(w[i] for i in f)>thr]
    def build(s,name,faces_,m,col=None,sub=2):
        """make a smooth object from some faces; returns the function that moves it: move(all points)"""
        u=np.unique(np.concatenate([np.asarray(f) for f in faces_]));r=np.full(len(s.V),-1);r[u]=np.arange(len(u));f=[[int(r[i]) for i in q] for q in faces_]
        me=bpy.data.meshes.new(name);me.from_pydata(s.V[u].tolist(),[],f);me.update();me.polygons.foreach_set('use_smooth',[True]*len(f));a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',s.V[u].astype(np.float32).ravel())
        o=link(bpy.data.objects.new(name,me));me.materials.append(m)
        if col is not None: c=me.color_attributes.new('Col','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[col[u],np.ones(len(u))].astype(np.float32).ravel())
        if sub: q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub;q.boundary_smooth='PRESERVE_CORNERS'
        def move(v): me.vertices.foreach_set('co',np.asarray(v,np.float32)[u].ravel());me.update()
        return o,move
    def near(s,p,r): return np.exp(-(np.linalg.norm(s.V-np.asarray(p),axis=1)/r)**2)
