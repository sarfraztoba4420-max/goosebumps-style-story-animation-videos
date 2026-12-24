"""Four-legged animals that can be posed: a dog and a goat with the joints in the right places (shoulder, elbow, wrist; hip, knee, heel, toes), plus the goat's skeleton.
Units: 1 = 10 cm. In the reference pose the animal stands on four legs, nose towards -y, z up, +x = its left side."""
from kit import *
from props import iso
RX=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'X'));RY=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'Y'));RZ=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'Z'))
def starts(dom,k): return np.array([d.startswith(k) for d in dom.tolist()])
def nz(a): return np.asarray(a,float)/(np.linalg.norm(a)+1e-9)
def M4(R,t): m=np.eye(4);m[:3,:3]=R;m[:3,3]=t;return m
def fr3(a,b,x):
    """frame with its z axis from a to b and its x axis as close to x as possible"""
    z=nz(np.asarray(b,float)-a);x=nz(np.asarray(x,float)-z*np.dot(x,z));return M4(np.stack([x,np.cross(z,x),z],1),a)
BODY=('pel','loin','thx','neck','head')
class Rig:
    """joints and the way they move. spec['J']: reference joints; names that end in L are mirrored to R"""
    def __init__(s,J):
        s.J={k:V3(*v) for k,v in J.items()}
        for k in[k for k in s.J if k.endswith('L') and len(k)>1 and k[-2]=='.']:s.J[k[:-1]+'R']=s.J[k]*V3(-1,1,1)
        s.B={'pel':('root','LS'),'loin':('LS','TL'),'thx':('TL','N'),'neck':('N','H'),'head':('H','nose'),'tail':('TB','TT')}
        for q in'LR':s.B.update({'fem.'+q:('hip.'+q,'kne.'+q),'tib.'+q:('kne.'+q,'hoc.'+q),'mtt.'+q:('hoc.'+q,'mtp.'+q),'toe.'+q:('mtp.'+q,'tip.'+q),'hum.'+q:('sho.'+q,'elb.'+q),'rad.'+q:('elb.'+q,'car.'+q),'mtc.'+q:('car.'+q,'mcp.'+q),'fto.'+q:('mcp.'+q,'fti.'+q)})
        s.P={'kne':'hip','hoc':'kne','mtp':'hoc','tip':'mtp','elb':'sho','car':'elb','mcp':'car','fti':'mcp'}
    def L(s,a,b): return np.linalg.norm(s.J[b]-s.J[a])
    def pose(s,root,pitch,yaw=0.,roll=0.,foot=None,arm=None,tail=(0,0),hy=0.,hr=0.,leg=None):
        """root: where the middle of the hips is. pitch: absolute tilt of pel, loin, thx, neck, head in degrees (0 = as in the reference pose, -90 = straight up). foot: {'L':(point of the ball of the foot, tilt of the metatarsus back in degrees, tilt of the toes)}; arm: {'L':(tilt of hum, rad, mtc, toes)}; leg: like arm, for hind legs that hang free"""
        J=s.J;Y=RZ(yaw)@RY(roll);R={b:Y@RX(p) for b,p in zip(BODY,pitch)};R['neck']=Y@RZ(hy*.4)@RX(pitch[3]);R['head']=Y@RZ(hy)@RY(hr)@RX(pitch[4]);p={'root':np.asarray(root,float)};M={};at=lambda b,j,k:p[j]+R[b]@(J[k]-J[j])
        p['LS']=at('pel','root','LS');p['TL']=at('loin','LS','TL');p['N']=at('thx','TL','N');p['H']=at('neck','N','H');p['TB']=at('pel','root','TB');R['tail']=R['pel']@RZ(tail[1])@RX(tail[0])
        for b in BODY+('tail',):j=s.B[b][0];M[b]=M4(R[b],p[j]-R[b]@J[j])
        for q in'LR':
            sg=1 if q=='L' else -1;h=at('pel','root','hip.'+q);p['hip.'+q]=h;x=Y@V3(1,0,0)
            if foot and q in foot:
                f=foot[q];m=np.asarray(f[0],float);yq=Y@RZ(sg*(f[3] if len(f)>3 else 4));a=math.radians(f[1]);Lm=s.L('hoc.'+q,'mtp.'+q);hk=m+yq@V3(0,math.sin(a),math.cos(a))*Lm;L1,L2=s.L('hip.'+q,'kne.'+q),s.L('kne.'+q,'hoc.'+q);d=hk-h;D=np.linalg.norm(d);u=d/D;D=min(D,(L1+L2)*.995);hk=h+u*D;ca=np.clip((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1);n=yq@V3(sg*.14,-1,.10);n=nz(n-u*(n@u));k=h+L1*(ca*u+math.sqrt(1-ca*ca)*n);m=hk+nz(m-hk)*Lm;tp=m+yq@RX(f[2])@(J['tip.'+q]-J['mtp.'+q])
                p.update({'kne.'+q:k,'hoc.'+q:hk,'mtp.'+q:m,'tip.'+q:tp});x=yq@V3(1,0,0)
            else:
                pq=h;T=(leg or {}).get(q,(0,0,0,0))
                for t,j,c in zip(T,('hip','kne','hoc','mtp'),('kne','hoc','mtp','tip')):pq=pq+Y@RX(t)@(J[c+'.'+q]-J[j+'.'+q]);p[c+'.'+q]=pq
            pq=p['sho.'+q]=at('thx','TL','sho.'+q);A=(arm or {}).get(q)
            A=A if A is not None else (0,0,0,0)
            for t,j,c in zip(A,('sho','elb','car','mcp'),('elb','car','mcp','fti')):pq=pq+Y@RX(t)@(J[c+'.'+q]-J[j+'.'+q]);p[c+'.'+q]=pq
            for b in('fem','tib','mtt','toe','hum','rad','mtc','fto'):a,c=s.B[b+'.'+q];M[b+'.'+q]=fr3(p[a],p[c],x if b in('fem','tib','mtt','toe') else Y@V3(1,0,0))@np.linalg.inv(fr3(J[a],J[c],V3(1,0,0)))
        s.p=p;return M
def ap(M,v): return np.asarray(v)@M[:3,:3].T+M[:3,3]
class Beast:
    """skin that follows a Rig. parts: list of (bone, 'e' or 's', numbers, softness); built in the pose M0 so that it fits that pose best"""
    def __init__(s,name,rig,parts,M0,colf,h=.06,skip=(),fur=None,m=None,seed=1,ground=None):
        s.n=name;s.rig=rig;s.M0=M0;P=[q for q in parts if q[0] not in skip];lo=np.full(3,9e9);hi=-lo;Q=[]
        for b,k,a,sm_ in P:
            pts=[a[0]] if k=='e' else [a[0],a[1]];r=max(a[1]) if k=='e' else max(a[2],a[3]);w=ap(M0[b],pts);lo=np.minimum(lo,w.min(0)-r);hi=np.maximum(hi,w.max(0)+r);Q.append((b,k,a,sm_))
        def f(p):
            sh=p[0].shape;G=np.stack([c.ravel() for c in p],1).astype(np.float32);D=None;loc={}
            for b,k,a,sm_ in Q:
                if b not in loc:loc[b]=ap(np.linalg.inv(M0[b]).astype(np.float32),G).T
                q=loc[b];d=ell(q,a[0],a[1]) if k=='e' else seg(q,a[0],a[1],a[2],a[3],a[4] if len(a)>4 else 1.);D=d if D is None else smin(D,d,sm_)
            return D.reshape(sh)
        v,F=iso(f,lo-.25,hi+.25,h);s.F=F;bn=sorted({q[0] for q in Q});s.b=bn;W=[]
        for b in bn:
            a,c=rig.B[b];A,C=ap(M0[b],[rig.J[a],rig.J[c]]);d=C-A;t=np.clip(((v-A)@d)/(d@d),0,1);rr=dict(pel=.75,loin=.75,thx=1.,neck=.6,head=.7,fem=.5).get(b[:4].split('.')[0],.24);W.append((rr/(np.linalg.norm(v-A-t[:,None]*d,axis=1)+.02))**5)
        W=np.stack(W,1);W/=W.sum(1,keepdims=True);s.W=W;s.v=v;inv=np.stack([np.linalg.inv(M0[b]) for b in bn]);X=np.c_[v,np.ones(len(v))];s.c=np.einsum('nb,bij,nj->ni',W,inv[:,:3],X);dom=np.array(bn)[W.argmax(1)];s.dom=dom
        fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);N=np.zeros_like(v);[np.add.at(N,F[:,i],fn) for i in range(3)];s.N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9);s.C=np.asarray(colf(s.c,dom,s.N),float);s.m=m or mat(name+'sk',rough=.75,coat=0.,attr=True);s.hair=None
        if fur:
            n,flow=fur[:2];thin=fur[2] if len(fur)>2 else 1.;r=np.random.default_rng(seed);ar=np.linalg.norm(fn,axis=1);fi=r.choice(len(F),n,p=ar/ar.sum());i=F[fi,r.integers(0,3,n)];g,L=flow(s.c[i],dom[i]);Rb=np.einsum('nb,bij->nij',W[i],np.stack([M0[b][:3,:3] for b in bn]));g=np.einsum('nij,nj->ni',Rb,g)+r.normal(0,.20,(n,3));nn=s.N[i];g=g-nn*np.sum(g*nn,1)[:,None];g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;L=L*r.uniform(.6,1.15,n);w=np.cross(nn,g)*(.055*thin*np.clip(L/.3,.45,1.2)*r.uniform(.7,1.2,n))[:,None];p=v[i]-nn*.015;tip=p+(g+nn*r.uniform(.10,.34,n)[:,None])*L[:,None]
            s.hi=i;s.hv=np.stack([p-w,p+w,tip],1);c=s.C[i]*r.uniform(.86,1.08,n)[:,None];s.hc=np.repeat(np.clip(c,0,1)[:,None],3,1)*np.array([.93,.93,1.06])[None,:,None];s.hair=True
        s.set(M0)
    def set(s,M):
        T=np.stack([M[b]@np.linalg.inv(s.M0[b]) for b in s.b])[:,:3];A=np.einsum('nb,bij->nij',s.W,T);v=np.einsum('nij,nj->ni',A[:,:,:3],s.v)+A[:,:,3];new=bpy.data.objects.get(s.n) is None;s.o=mesh(s.n,v,s.F,s.m,s.C if new else None);s.pv=v
        if new:s.o.data.attributes['rest'].data.foreach_set('vector',s.c.astype(np.float32).ravel())
        if s.hair:
            a=A[s.hi];h=np.einsum('nij,nkj->nki',a[:,:,:3],s.hv)+a[:,None,:,3];s.ho=mesh(s.n+'h',h.reshape(-1,3),np.arange(len(h)*3).reshape(-1,3) if new else None,s.m,np.clip(s.hc,0,1) if new else None)
        s.M=M;return s
    def recolor(s,C): mesh(s.n,s.pv,col=C)
class Rigid:
    """things that belong to one bone (eyes, nose, bones); made in the reference pose"""
    def __init__(s): s.O=[]
    def add(s,b,o,pre=None): s.O.append((b,o));return o
    def set(s,M,extra=None):
        for b,o in s.O:o.matrix_world=Matrix((M[b]@(extra[o.name] if extra and o.name in extra else np.eye(4))).tolist())
    def visible(s,on): show(on,*[o for _,o in s.O])
def turn(p,R): return M4(R,np.asarray(p,float)-R@np.asarray(p,float))
def mir(P): return P+[(b[:-1]+'R',k,(np.asarray(a[0],float)*[-1,1,1],)+((np.asarray(a[1],float)*[-1,1,1],) if k=='s' else (a[1],))+tuple(a[2:]),q) for b,k,a,q in P if b.endswith('.L')]
# ---------- dog: a white and orange spaniel type ----------
DOGJ={'root':(0,2.05,4.2),'TB':(0,2.62,4.62),'TT':(0,3.35,5.05),'LS':(0,1.55,4.70),'TL':(0,.25,4.66),'N':(0,-1.95,4.70),'H':(0,-2.75,5.95),'nose':(0,-4.65,5.95),'hip.L':(.48,2.05,4.2),'kne.L':(.66,1.32,2.78),'hoc.L':(.60,2.42,1.42),'mtp.L':(.60,2.22,.34),'tip.L':(.60,1.72,.16),'sho.L':(.56,-2.15,3.72),'elb.L':(.62,-1.28,2.66),'car.L':(.62,-1.48,1.08),'mcp.L':(.62,-1.55,.34),'fti.L':(.62,-1.98,.17)}
def dogparts(right=False,left=True):
    P=[('thx','e',((0,-1.05,3.98),(.92,1.55,1.14)),.35),('thx','e',((0,-1.75,3.78),(.74,.85,.92)),.35),('thx','s',((0,-1.9,4.5),(0,.1,4.42),.52,.52),.4),('loin','s',((0,.1,4.12),(0,1.5,4.2),.82,.74),.45),('pel','e',((0,2.0,4.2),(.80,.80,.72)),.4),('neck','s',((0,-1.75,4.35),(0,-2.72,5.75),.80,.56),.45),
     ('head','e',((0,-3.05,6.22),(.62,.76,.58)),.22),('head','e',((.28,-3.42,6.0),(.34,.46,.34)),.18),('head','e',((-.28,-3.42,6.0),(.34,.46,.34)),.18),('head','e',((.27,-3.56,6.50),(.20,.22,.13)),.12),('head','e',((-.27,-3.56,6.50),(.20,.22,.13)),.12),('head','s',((0,-3.55,5.98),(0,-4.40,5.94),.36,.285),.16),('head','e',((.15,-4.22,5.80),(.19,.42,.20)),.10),('head','e',((-.15,-4.22,5.80),(.19,.42,.20)),.10),('tail','s',((0,2.55,4.55),(0,3.15,4.95),.24,.15),.2)]
    H=[('fem.L','s',((.46,2.15,4.05),(.64,1.42,2.92),.70,.40),.35),('fem.L','e',((.56,2.20,3.45),(.40,.55,.72)),.35),('tib.L','s',((.66,1.42,2.80),(.60,2.32,1.58),.37,.17),.18),('tib.L','e',((.63,1.85,2.42),(.24,.30,.46)),.2),('mtt.L','s',((.60,2.42,1.44),(.60,2.22,.42),.175,.15),.1),('mtt.L','e',((.60,2.52,1.52),(.13,.15,.17)),.08),('toe.L','e',((.60,2.02,.22),(.22,.30,.19)),.10)]
    F=[('thx','e',((.48,-1.75,4.1),(.36,.55,.75)),.35),('hum.L','s',((.55,-2.05,3.70),(.61,-1.36,2.76),.42,.27),.28),('rad.L','s',((.62,-1.32,2.66),(.62,-1.48,1.12),.245,.155),.14),('mtc.L','s',((.62,-1.48,1.08),(.62,-1.55,.40),.165,.15),.1),('fto.L','e',((.62,-1.70,.22),(.21,.27,.19)),.1)]
    A=mir(P+H+F);A+=[('thx','e',((-.48,-1.75,4.1),(.36,.55,.75)),.35)];A=[q for q in A if not((not right and q[0] in('hum.R','rad.R','mtc.R','fto.R')) or (not left and q[0] in('hum.L','rad.L','mtc.L','fto.L')))]
    if not right:A.append(('thx','e',((-.52,-1.95,3.72),(.34,.40,.42)),.3))
    return A
WH,OR=V3(.90,.86,.78),V3(.62,.245,.055)
def dogcol(c,dom,N=None):
    x,y,z=c.T;n=fbm(c[:,1]*1.1+3,c[:,2]*1.1+x*.8,4);body=~np.isin(dom,['head']);C=np.broadcast_to(WH,c.shape).copy();pat=np.maximum.reduce([sm(1.10,.85,np.hypot((y+.55)/1.15,(z-4.95)/.62)+.5*(n-.45)),sm(1.1,.85,np.hypot((y-2.15)/1.0,(z-4.75)/.70)+.5*(n-.45)),sm(1.1,.9,np.hypot((y+2.05)/.95,(z-5.25)/.55)+.4*(n-.45))])*body
    hd=(~body)*sm(.13,.21,np.abs(x)-.10*sm(-3.2,-4.0,y)*0+.05*(n-.5))*sm(-3.98,-3.78,y+.06*np.sin(9*z))*sm(5.62,5.80,z+.10*n);C=mix(C,OR*(.85+.35*n[:,None]),np.maximum(pat,hd));fk=fbm(x*7,y*7+z*5,9);leg=starts(dom,('rad','mtc','mtt'));C=mix(C,[.34,.15,.11],.75*np.exp(-((z-5.66)/.05)**2)*(~body)*(y<-3.6));return C
def dogflow(c,dom):
    x,y,z=c.T;d=np.zeros_like(c);d[:]=(0,1,-.35);L=np.full(len(c),.30);hd=dom=='head';leg=starts(dom,('tib','mtt','rad','mtc','hum'));th=starts(dom,'fem');ft=starts(dom,('toe','fto'));d[leg]=(0,.25,-1);d[th]=(0,.7,-1);d[ft]=(0,-1,-.1);nk=dom=='neck';d[nk]=(0,.6,-1);d[hd]=(0,1,.05);L[hd]=.10+.10*sm(-3.7,-3.0,y[hd]);L[leg]=.15;L[ft]=.09;L[th]=.24+.26*sm(2.1,2.6,y[th]);L[nk]=.28;ch=(dom=='thx')&((z<3.4)|(y<-2.2));L[ch]=.38;d[ch]=(0,.35,-1);tl=dom=='tail';L[tl]=.30;d[tl]=(0,1,.35);return d,L
def eye(name,r=.17,iris=(.20,.075,.02),pup=.62,slot=None):
    v,f=ico(5);a=np.arccos(np.clip(-v[:,1],-1,1));C=mix(np.broadcast_to(V3(.30,.24,.20),v.shape),np.asarray(iris),sm(1.12,1.04,a));C=mix(C,np.asarray(iris)*1.9,np.exp(-((a-.85)/.16)**2)*.6);p=a<pup if slot is None else (np.abs(v[:,0])<slot[0])&(np.abs(v[:,2])<slot[1])&(v[:,1]<0);C=np.where(p[:,None],V3(.004,.004,.005),C);C=np.where((np.hypot(v[:,0]+.34,v[:,2]-.42)<.17)[:,None]&(v[:,1]<0)[:,None],V3(1.,1.,1.),C);return mesh(name,v*r,f,mat('eyeball',rough=.04,coat=1.,attr=True),C)
def fixed(o,loc,R=np.eye(3)):
    """bakes a place and a turn into the points of an object"""
    n=len(o.data.vertices);v=np.zeros(n*3,np.float32);o.data.vertices.foreach_get('co',v);o.data.vertices.foreach_set('co',(v.reshape(-1,3)@np.asarray(R).T+np.asarray(loc)).astype(np.float32).ravel());o.data.update();return o
def tufts(name,o,n,L,flow,C,m,seed=2,w=.05):
    """short hair on a part that does not bend"""
    me=o.data;k=len(me.vertices);v=np.zeros(k*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);N=np.zeros(k*3,np.float32);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);r=np.random.default_rng(seed);i=r.integers(0,k,n);g=np.asarray(flow,float)+r.normal(0,.25,(n,3));nn=N[i];g-=nn*np.sum(g*nn,1)[:,None];g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;l=L*r.uniform(.6,1.2,n);q=np.cross(nn,g)*w*r.uniform(.6,1.1,n)[:,None];p=v[i]-nn*.01;c=np.asarray(C)[i] if np.ndim(C)==2 else np.broadcast_to(C,(n,3));c=np.repeat((c*r.uniform(.85,1.1,n)[:,None])[:,None],3,1);return mesh(name,np.stack([p-q,p+q,p+(g+nn*r.uniform(.1,.3,n)[:,None])*l[:,None]],1).reshape(-1,3),np.arange(n*3).reshape(-1,3),m,np.clip(c,0,1))
def paw(n,x,y,m):
    """a dog's paw: four toes with claws, the two in the middle further forward, and dark pads below"""
    T=[(dx,(x+dx*.8,y+b,.25),(x+dx,y+f,.125)) for dx,b,f in((-.235,.02,-.20),(-.085,-.10,-.40),(.085,-.10,-.40),(.235,.02,-.20))]
    def f(p):
        t=None
        for dx,a,c in T:d=smin(seg(p,a,c,.105,.098),ell(p,(c[0],c[1]+.10,c[2]+.055),(.102,.12,.10)),.04);t=d if t is None else smin(t,d,.016)
        return np.maximum(smin(t,ell(p,(x,y+.10,.23),(.235,.27,.20)),.05),.025-p[2])
    o=sdf(n+'pw',f,V3(x-.45,y-.65,-.05),V3(x+.45,y+.5,.6),.020,m,lambda v:np.broadcast_to(WH,v.shape)*(1-.22*np.exp(-(np.min([np.abs(v[:,0]-x-k) for k in(-.16,0,.16)],0)/.018)**2)*sm(y-.02,y-.16,v[:,1]))[:,None])
    k=sdf(n+'cw',lambda p:np.minimum.reduce([smin(seg(p,(c[0],c[1]-.06,c[2]+.035),(c[0],c[1]-.145,c[2]+.005),.034,.026),seg(p,(c[0],c[1]-.145,c[2]+.005),(c[0],c[1]-.20,c[2]-.055),.026,.010),.01) for _,a,c in T]),V3(x-.45,y-.75,-.02),V3(x+.45,y+.1,.4),.012,mat('claw',(.055,.040,.034),.30,coat=.5))
    g=sdf(n+'pd',lambda p:np.minimum(smin(ell(p,(x-.07,y+.02,.045),(.10,.11,.045)),ell(p,(x+.07,y+.02,.045),(.10,.11,.045)),.05),np.minimum.reduce([ell(p,(c[0],c[1]+.03,.042),(.062,.085,.038)) for _,a,c in T])),V3(x-.4,y-.6,-.03),V3(x+.4,y+.3,.2),.018,mat('padm',(.060,.042,.040),.55,bump=.5,bscale=30,bdist=.01));return[o,tufts(n+'pf',o,1500,.05,(0,-.6,-.3),WH*.98,m,3,.018),k,g]
class Dog:
    """whole dog. right/left: is that front leg there. big: size of the head (puppy = 1.25)"""
    def __init__(s,name,M0,rig,right=False,left=True,h=.055,fur=42000,fine=False):
        s.rig=rig;s.b=Beast(name,rig,dogparts(right,left),M0,dogcol,h,fur=(fur*4,lambda c,d:(lambda q:(q[0],q[1]*.72))(dogflow(c,d)),.42) if fine else (fur,dogflow) if fur else None);s.r=Rigid();m=s.b.m;add=lambda b,o:s.r.add(b,o);blk=mat('nosem',(.018,.014,.014),.22,coat=.9,bump=.5,bscale=26,bdist=.02);s.n=name
        for sg in(1,-1):
            add('head',fixed(eye(name+'ey%d'%sg),(.315*sg,-3.70,6.29),RZ(18*sg)));rim=lathe(name+'er%d'%sg,[(.158+.021*math.cos(q),.021*math.sin(q)) for q in np.linspace(0,TAU,9)],mat('lid',(.05,.025,.02),.5),40);add('head',fixed(rim,(.325*sg,-3.765,6.29),RZ(18*sg)@RX(90)))
            f=lambda p,sg=sg:smin(seg([p[0]*1.,p[1]*.62,p[2]],(.50*sg,-2.98*.62,6.55),(.80*sg,-2.92*.62,5.95),.20,.30,1.),seg([p[0],p[1]*.62,p[2]],(.80*sg,-2.92*.62,5.95),(.80*sg,-2.98*.62,5.45),.30,.22),.1)
            def g(p,f=f,sg=sg): u=sm(6.6,5.9,p[2]);cx=sg*(.50+.32*np.clip((6.55-p[2])/.6,0,1));return np.maximum(f(p),np.abs(p[0]-cx)-.085)
            v,F=iso(g,V3(.65*sg-.7,-3.7,5.0),V3(.65*sg+.7,-2.2,6.9),.04);c=OR*(.80+.30*fbm(v[:,1]*3,v[:,2]*3,5)[:,None]);o=mesh(name+'ea%d'%sg,v,F,m,c);add('head',o);add('head',tufts(name+'eh%d'%sg,o,3600,.26,(0,.15,-1),c,m,5+sg))
        nv,nf=ico(4);nv=nv*[.150,.115,.112]*(1-.25*np.clip(-nv[:,2:3],0,1)*[1,0,0]);o=mesh(name+'no',nv+[0,-4.70,6.03],nf,blk);add('head',o)
        jaw=sdf(name+'jw',lambda p:smin(seg([p[0],p[1],(p[2]-5.62)*1.5+5.62],(0,-3.35,5.66),(0,-4.18,5.60),.27,.20),ell(p,(0,-3.35,5.72),(.30,.36,.22)),.1),V3(-.5,-4.6,5.2),V3(.5,-2.8,6.1),.035,m,lambda v:mix(np.broadcast_to(WH,v.shape),[.30,.12,.10],sm(5.67,5.72,v[:,2])));add('head',jaw);jh=tufts(name+'jh',jaw,1500,.12,(0,1,-.3),np.array([c.color[:3] for c in jaw.data.color_attributes['Col'].data]),m,9,.035);add('head',jh)
        tg=sdf(name+'tg',lambda p:seg([p[0]*.62,p[1],(p[2]-5.72+.10*np.clip(-(p[1]+4.05),0,1)*2.2)*2.2],(0,-3.5,0),(0,-4.42,0),.12,.125),V3(-.4,-4.8,5.2),V3(.4,-3.2,6.0),.03,mat('tong',(.80,.19,.20),.28,coat=.6));add('head',tg);s.jw=[jaw.name,jh.name,tg.name];s.eh=[name+'ea1',name+'eh1',name+'ea-1',name+'eh-1']
        for q,sg in(('L',1),('R',-1)):
            for b,x,y in(('toe',.60,1.98),('fto',.62,-1.74)):
                if b=='fto' and not(left if q=='L' else right): continue
                for i,o in enumerate(paw(name+b+q,sg*x,y,m)): add(b+'.'+q,o)
        if fine:
            for o in [s.b.ho]+[o for _,o in s.r.O if o.name.startswith((name+'jh',name+'eh'))]:o.visible_shadow=False
    def set(s,M,jaw=12.,ear=(0.,0.)):
        """jaw: how far the mouth is open (degrees); ear: swing of the left and right ear"""
        J=turn((0,-3.2,5.85),RX(jaw));T=turn((0,-3.2,5.85),RX(jaw*.72));E=[turn((.50,-2.98,6.6),RY(-ear[0])@RX(ear[0]*.4)),turn((-.50,-2.98,6.6),RY(ear[1])@RX(ear[1]*.4))];s.b.set(M);s.r.set(M,{s.jw[0]:J,s.jw[1]:J,s.jw[2]:T,s.eh[0]:E[0],s.eh[1]:E[0],s.eh[2]:E[1],s.eh[3]:E[1]});return s
    def visible(s,on): show(on,s.b.o,*([s.b.ho] if s.b.hair else []));s.r.visible(on)
UP=(-74,-76,-72,-26,4)
def upright(rig,t,x=0.,y=0.,v=1.6,step=.62,phase=0.,z0=0.,yaw=0.,sway=1.,head=(0,0,4),arm=None,stand=False,bob=1.):
    """a dog on its hind legs. t: time; the feet take turns, one always stays where it is on the floor. v: speed towards -y"""
    c=0. if stand else (t/step+phase);F={};Y=RZ(yaw)
    for q,o in(('L',0.),('R',.5)):
        u=(c+o)%1;sg=1 if q=='L' else -1;st=v*step*.5*(0 if stand else 1)
        if stand:dy=0.;dz=0.;m,tt=18,0
        elif u<.58:k=u/.58;dy=lerp(-st*.58/.5,st*.58/.5,k)*1.;dz=0.;m=lerp(6,34,k);tt=0 if k<.8 else -14*(k-.8)/.2
        else:k=(u-.58)/.42;s_=k*k*(3-2*k);dy=lerp(st*.58/.5,-st*.58/.5,s_);dz=.62*math.sin(math.pi*k);m=lerp(34,6,k)+26*math.sin(math.pi*k);tt=-14*(1-k)+20*math.sin(math.pi*k)
        F[q]=(V3(x,y,z0)+Y@V3(.40*sg,-.15+dy,.34+dz),m,tt,6)
    w=0. if stand else math.sin(TAU*c);b=0. if stand else math.cos(2*TAU*c);root=V3(x,y,z0)+Y@V3(-.13*w*sway,.12,4.12+.10*b*bob);p=list(UP);p[0]+=2*b;p[2]+=3*b;p[3]+=3*b;p[4]=head[2]-3*b
    a=arm or {'L':(-62+8*b,-88+12*w,-60+14*w,-30),'R':(-62-8*b,-88-12*w,-60-14*w,-30)};return rig.pose(root,p,yaw+4*w*sway,3.5*w*sway,F,a,(38+8*b,14*math.sin(TAU*1.5*t*2)),yaw+head[0]-yaw*1. if yaw else head[0],head[1])
FOUR=(0,0,0,0,0)
def fours(rig,x=0.,y=0.,z=0.,yaw=0.,pitch=FOUR,sit=0.,tail=(0,0),head=(0,0)):
    """a dog on four legs"""
    Y=RZ(yaw);F={q:(V3(x,y,z)+Y@(rig.J['mtp.'+q]*V3(1,1,1)),10,0,3) for q in'LR'};return rig.pose(V3(x,y,z)+Y@V3(0,2.05,4.2),pitch,yaw,0,F,None,tail,head[0],head[1])

# ---------- goat (young, short horns) and its skeleton ----------
GOATJ={'root':(0,2.0,4.75),'TB':(0,2.55,5.12),'TT':(0,2.98,5.62),'LS':(0,1.45,5.22),'TL':(0,.15,5.20),'N':(0,-1.85,5.02),'H':(0,-2.62,6.45),'nose':(0,-4.30,5.85),'hip.L':(.42,2.0,4.75),'kne.L':(.56,1.28,3.42),'hoc.L':(.50,2.25,2.12),'mtp.L':(.50,2.12,.72),'tip.L':(.50,1.90,.10),'sho.L':(.48,-1.95,4.05),'elb.L':(.50,-1.15,3.18),'car.L':(.50,-1.28,1.86),'mcp.L':(.50,-1.32,.70),'fti.L':(.50,-1.52,.10)}
def goatparts():
    P=[('thx','e',((0,-.95,4.38),(.80,1.45,1.06)),.35),('thx','e',((0,-1.6,4.15),(.62,.75,.82)),.35),('thx','s',((0,-1.7,4.9),(0,.1,4.96),.40,.42),.35),('loin','s',((0,.1,4.52),(0,1.4,4.62),.80,.68),.45),('pel','e',((0,1.9,4.72),(.66,.74,.62)),.4),('neck','s',((0,-1.65,4.75),(0,-2.60,6.25),.64,.42),.40),
     ('head','e',((0,-2.85,6.52),(.47,.62,.46)),.2),('head','s',((0,-3.1,6.32),(0,-4.10,5.92),.38,.235),.18),('head','e',((0,-4.08,5.90),(.25,.26,.24)),.1),('head','s',((0,-2.95,6.10),(0,-3.92,5.70),.28,.15),.12),('tail','s',((0,2.5,5.08),(0,2.92,5.52),.19,.10),.18)]
    H=[('fem.L','s',((.40,2.05,4.65),(.54,1.38,3.55),.58,.32),.35),('fem.L','e',((.46,2.12,4.15),(.32,.48,.62)),.3),('tib.L','s',((.56,1.38,3.42),(.50,2.16,2.26),.29,.14),.16),('tib.L','e',((.53,1.78,3.05),(.18,.25,.42)),.18),('mtt.L','s',((.50,2.25,2.12),(.50,2.12,.80),.15,.115),.08),('mtt.L','e',((.50,2.34,2.22),(.11,.13,.17)),.07),('mtt.L','e',((.50,2.12,.74),(.145,.155,.15)),.07),('toe.L','s',((.50,2.10,.68),(.50,1.97,.34),.12,.13),.06)]
    F=[('thx','e',((.40,-1.6,4.5),(.30,.45,.72)),.32),('hum.L','s',((.46,-1.85,4.05),(.49,-1.22,3.28),.36,.21),.25),('rad.L','s',((.50,-1.18,3.18),(.50,-1.28,1.95),.19,.125),.12),('mtc.L','e',((.50,-1.28,1.86),(.155,.165,.18)),.07),('mtc.L','s',((.50,-1.28,1.86),(.50,-1.32,.78),.125,.105),.08),('mtc.L','e',((.50,-1.32,.72),(.135,.145,.14)),.07),('fto.L','s',((.50,-1.34,.66),(.50,-1.46,.34),.11,.12),.06)]
    return mir(P+H+F)+[('thx','e',((-.40,-1.6,4.5),(.30,.45,.72)),.32)]
TAN,CRM,DKB=V3(.52,.27,.105),V3(.86,.78,.64),V3(.10,.050,.025)
def goatcol(c,dom,N=None):
    x,y,z=c.T;n=fbm(y*1.2+x,z*1.2,6);b=~np.isin(dom,['head']);leg=starts(dom,('rad','mtc','mtt','fto','toe'));C=np.broadcast_to(TAN,c.shape)*(.82+.4*n[:,None]);C=mix(C,CRM,sm(3.90,3.45,z)*sm(-1.75,-1.35,y)*b*(~leg)*(starts(dom,('thx','loin'))));up=np.where(starts(dom,('neck',)),(y-(-1.65-.633*(z-4.75)))*.95-.12,np.where(y>-1.55,z-4.98,-1.));C=mix(C,DKB,.60*sm(.17,.06,np.abs(x))*b*sm(.05,.20,up));C=mix(C,DKB*1.4,.7*leg*sm(2.3,1.6,z));C=mix(C,CRM,(~b)*sm(.17,.10,np.abs(x)+.03*n)*(y<-2.9)*(N[:,2]>-.2));C=mix(C,CRM,(~b)*sm(-3.72,-3.92,y));C=mix(C,[.42,.19,.15],(~b)*sm(-4.20,-4.29,y)*sm(5.80,5.92,z));C=mix(C,[.22,.09,.06],.8*np.exp(-((z-5.775-.02*np.sin(8*y))/.030)**2)*(~b)*(y<-3.55));return C
def goatflow(c,dom):
    x,y,z=c.T;d=np.zeros_like(c);d[:]=(0,1,-.5);L=np.full(len(c),.20);hd=dom=='head';leg=starts(dom,('tib','mtt','rad','mtc','hum','fto','toe'));d[leg]=(0,.15,-1);L[leg]=.10;th=starts(dom,('fem',));d[th]=(0,.5,-1);nk=dom=='neck';d[nk]=(0,.5,-1);d[hd]=(0,1,.1);L[hd]=.08;L[dom=='tail']=.26;return d,L
class Goat:
    def __init__(s,name,M0,rig,h=.05,fur=40000):
        s.rig=rig;s.b=Beast(name,rig,goatparts(),M0,goatcol,h,fur=(fur,goatflow) if fur else None);s.r=Rigid();add=lambda b,o:s.r.add(b,o);m=s.b.m;hf=mat('hoof',(.045,.032,.028),.35,coat=.4,bump=.3,bscale=14,bdist=.02);hn=mat('horn',(.20,.13,.085),.5,coat=.2,bump=.5,bscale=10,bdist=.03)
        for sg in(1,-1):
            add('head',fixed(eye(name+'ey%d'%sg,.135,(.62,.36,.06),slot=(.58,.24)),(.345*sg,-3.10,6.50),RZ(48*sg)));rim=lathe(name+'er%d'%sg,[(.128+.028*math.cos(q),.028*math.sin(q)) for q in np.linspace(0,TAU,9)],mat('lid',(.05,.025,.02),.5),40);add('head',fixed(rim,(.385*sg,-3.135,6.50),RZ(48*sg)@RX(90)))
            def f(p,sg=sg):
                a=V3(.36*sg,-2.70,6.62);d=nz(V3(1.*sg,.10,-.22));L=1.05;q=[p[i]-a[i] for i in range(3)];u=np.clip(sum(q[i]*d[i] for i in range(3))/L,0,1);n1=nz(np.cross(d,V3(0,-.6,.8)));n2=np.cross(d,n1);r=[q[i]-d[i]*L*u for i in range(3)];e1=sum(r[i]*n1[i] for i in range(3));e2=sum(r[i]*n2[i] for i in range(3));w=.05+.20*np.sin(np.pi*np.clip(u*.86+.10,0,1))**.8;ax=sum(q[i]*d[i] for i in range(3))/L;return np.maximum(np.maximum(np.hypot(e1/w,np.maximum(np.abs(e2+.5*(.05-e1*e1)),0)/.055)-1,-ax-.12),ax-1.0)*.05
            v,F=iso(f,V3(.95*sg-.95,-3.3,5.9),V3(.95*sg+.95,-2.1,7.0),.03);o=mesh(name+'ea%d'%sg,v,F,m,np.broadcast_to(TAN*.9,v.shape));add('head',o);add('head',tufts(name+'eh%d'%sg,o,1800,.10,(sg,.1,-.2),TAN*.95,m,6+sg,.03))
            u=np.linspace(0,1,40);P=np.stack([sg*(.17+.10*u),-2.80+.62*u**1.5,6.86+.95*u-.25*u*u],1);add('head',tubes(name+'ho%d'%sg,[P],[.135*(1-u)**.62*(1+.05*np.sin(u*60))+.006],hn,16))
        for q,sg in(('L',1),('R',-1)):
            for b,(jx,jy,jz) in(('toe',(.50,1.97,.34)),('fto',(.50,-1.46,.34))):
                for e in(-1,1):
                    o=sdf('%s%s%s%d'%(name,b,q,e),lambda p,cx=sg*jx+e*.075:np.maximum(np.maximum(np.maximum(seg([(p[0]-cx)*1.45,p[1],p[2]],(0,jy+.02,.36),(0,jy-.13,.02),.115,.20),-p[2]+.0),p[2]-.36),np.abs(p[0]-cx)-.068),V3(sg*jx+e*.075-.16,jy-.5,-.05),V3(sg*jx+e*.075+.16,jy+.35,.5),.022,hf);add(b+'.'+q,o)
    def set(s,M): s.b.set(M);s.r.set(M);return s
    def visible(s,on): show(on,s.b.o,*([s.b.ho] if s.b.hair else []));s.r.visible(on)
def bone(name,bnd,A,B,r,ra,rb,m,flat=1.): 
    """long bone from A to B: shaft r with knobs ra and rb"""
    A,B=np.asarray(A,float),np.asarray(B,float);d=nz(B-A);x=V3(1,0,0);lo=np.minimum(A,B)-max(ra,rb)*1.7;hi=np.maximum(A,B)+max(ra,rb)*1.7
    f=lambda p:smin(smin(seg(p,A,B,r,r),smin(ell(p,A+x*ra*.55,(ra*.75,ra,ra*.9)),ell(p,A-x*ra*.55,(ra*.75,ra,ra*.9)),ra*.4),r*1.2),smin(ell(p,B+x*rb*.55,(rb*.72,rb,rb*.9)),ell(p,B-x*rb*.55,(rb*.72,rb,rb*.9)),rb*.35),r*1.2);return sdf(name,f,lo,hi,max(r*.30,.018),m)
class GoatBones:
    """skeleton of a goat: 7 neck, 13 chest and 6 loin vertebrae, sacrum, tail, 13 pairs of ribs, limbs down to the split hoof"""
    def __init__(s,rig,name='gb',m=None):
        J=rig.J;s.r=Rigid();s.g={};m=m or mat('gbone',(.86,.78,.62),.42,coat=.25,bump=.25,bscale=9,bdist=.02);s.m=m;s.mats={};n=name
        def add(b,o,g):
            s.r.add(b,o);s.g.setdefault(g,[]).append(o);k=n+g
            if k not in s.mats:s.mats[k]=mat(k,(.86,.78,.62),.42,coat=.25,bump=.25,bscale=9,bdist=.02,emit=(1.,.62,.08),es=0.)
            o.data.materials.clear();o.data.materials.append(s.mats[k]);return o
        def vert(nm,b,c,ax,r,l,sp,tr,g='spine',lean=.25):
            """one vertebra: body along ax, spine of height sp, side processes tr"""
            F=fr3(c,np.asarray(c)+np.asarray(ax,float),V3(1,0,0));I=np.linalg.inv(F)
            def f(p):
                q=[I[i,0]*p[0]+I[i,1]*p[1]+I[i,2]*p[2]+I[i,3] for i in range(3)];U=1. if F[2,1]>0 else -1.;d=np.maximum(np.hypot(q[0],q[1])-r*(1-.14*np.cos(np.clip(q[2]/l*3,-3,3))),np.abs(q[2])-l);d=smin(d,np.maximum(np.abs(np.hypot(q[0],(q[1]-U*r*1.35))-r*.62)-r*.22,np.abs(q[2])-l*.7),.03);d=smin(d,seg([q[0]*1.9,q[1],q[2]],(0,U*r*1.8,0),(0,U*(r*1.8+sp),lean*sp),r*.42,r*.34),.03)
                for e in(-1,1):d=smin(d,seg([q[0],q[1]*1.8,q[2]],(e*r*.7,U*r*.5*1.8,0),(e*(r+tr),U*r*.45*1.8,-.05),r*.36,r*.24),.03)
                return d
            e=max(r*2.2+sp,r+tr)+.12;c=np.asarray(c,float);return add(b,sdf(nm,f,c-e,c+e,.026 if e<.9 else .03,m),g)
        def chain(a,b,k,bow,nd):
            a,b=np.asarray(a,float),np.asarray(b,float);u=(np.arange(k)+.5)/k;P=a+(b-a)*u[:,None]+np.asarray(bow,float)*np.sin(np.pi*u)[:,None];d=np.linalg.norm(b-a)/k;return P,np.gradient(P,axis=0),d
        P,T,d=chain(J['N']+V3(0,-.02,.02),J['H']+V3(0,.0,-.06),7,(0,-.16,-.10),0);[vert(n+'c%d'%i,'neck',P[i],T[i],.135-.004*i,d*.42,.07+.10*(i==0),.13,lean=0.) for i in range(7)]
        P,T,d=chain(J['TL']+V3(0,-.03,0),J['N']+V3(0,.03,0),13,(0,0,.07),0);sp=np.array([.16,.17,.18,.20,.24,.30,.38,.46,.54,.60,.62,.56,.40]);[vert(n+'t%d'%i,'thx',P[i],T[i],.125,d*.40,sp[i],.05,lean=-.55) for i in range(13)];Tp=P
        P,T,d=chain(J['LS']+V3(0,.02,0),J['TL']+V3(0,.03,0),6,(0,0,.03),0);[vert(n+'l%d'%i,'loin',P[i],T[i],.145,d*.42,.17,.40-.03*abs(i-2),g='loin',lean=.1) for i in range(6)]
        add('pel',sdf(n+'sac',lambda p:smin(seg([p[0]*.62,p[1],p[2]],(0,1.50,5.20),(0,2.40,5.12),.19,.10),smin(seg([p[0]*1.8,p[1],p[2]],(0,1.6,5.36),(0,2.2,5.28),.09,.07),seg([p[0],p[1],p[2]*1.4],(-.34,1.62,5.18*1.4),(.34,1.62,5.18*1.4),.11,.11),.06),.08),V3(-.6,1.2,4.8),V3(.6,2.7,5.6),.03,m),'pelvis')
        P,T,d=chain(J['TB'],J['TT'],6,(0,0,0),0);[add('tail',sdf(n+'k%d'%i,lambda p,c=P[i],r=.085-.009*i:ell(p,c,(r,r,r*1.15)),P[i]-.2,P[i]+.2,.024,m),'spine') for i in range(6)]
        for i in range(13):
            k=i/12.;c=Tp[i];H=lerp(.95,2.02,min(1,1.35*(1-abs(k-.42)*1.35)));W=lerp(.72,.42,k**2.2) if k>.3 else lerp(.60,.71,k/.3);bot=lerp(3.90,3.35,sm(0.,.45,np.array([k]))[0]);bot=lerp(bot,3.62,k**3);u=np.linspace(0,1,40);yb=lerp(.10,-.42,k) if k<.55 else lerp(-.18,-.30,k);end=1. if k>.35 else lerp(.62,1.,k/.35);R=[]
            for sg in(-1,1):a=u*end*math.pi;R.append(np.stack([sg*(.10+(W-.04)*np.sin(a)**.75*1.),c[1]+.02+yb*u*end*(1.) ,c[2]+.02-(c[2]-bot)*(1-np.cos(a))/2],1))
            add('thx',tubes(n+'r%d'%i,R,[.052*np.ones(40)*(1+.25*np.sin(u*math.pi))]*2,m,10),'ribs')
        add('thx',sdf(n+'st',lambda p:seg([p[0]*.8,p[1],p[2]],(0,-2.05,3.92),(0,-.30,3.30),.10,.12),V3(-.3,-2.4,3.),V3(.3,.1,4.2),.03,m),'ribs')
        for q,sg in(('L',1),('R',-1)):
            X=V3(sg,1,1);j=lambda k:J[k+'.'+q]
            add('thx',sdf(n+'sc'+q,lambda p:np.maximum(smin(seg([(p[0]-sg*.47-(p[2]-4.1)*-.16*sg)*2.6,p[1],p[2]],(0,-1.92,4.12),(0,-1.42,5.18),.11,.40),seg([p[0],p[1],p[2]],(sg*.50,-1.86,4.3),(sg*.44,-1.48,5.05),.06,.05),.05),p[2]-5.30),V3(sg*.45-.4,-2.4,3.8),V3(sg*.45+.4,-.8,5.5),.03,m),'front')
            add('hum.'+q,bone(n+'hu'+q,0,j('sho'),j('elb'),.095,.155,.13,m),'front');add('rad.'+q,bone(n+'ra'+q,0,j('elb'),j('car')+V3(0,0,.08),.085,.12,.105,m),'front');add('rad.'+q,tubes(n+'ul'+q,[np.stack([0*np.linspace(0,1,20)+j('elb')[0],np.linspace(j('elb')[1]+.24,j('car')[1]+.10,20),np.linspace(j('elb')[2]+.28,j('car')[2]+.35,20)],1)],[np.linspace(.085,.03,20)],m,12),'front')
            for i,(dx,dz) in enumerate(((-.07,.03),(.07,.03),(-.065,-.09),(.065,-.09))):add('mtc.'+q,sdf(n+'ca%d'%i+q,lambda p,c=j('car')+V3(dx,0,dz):ell(p,c,(.075,.095,.062)),j('car')+V3(dx,0,dz)-.2,j('car')+V3(dx,0,dz)+.2,.024,m),'front')
            add('mtc.'+q,bone(n+'mc'+q,0,j('car')+V3(0,0,-.18),j('mcp'),.075,.10,.095,m),'front')
            add('pel',sdf(n+'pe'+q,lambda p:smin(smin(smin(seg([(p[0])*1.0,p[1],p[2]],(sg*.40,2.0,4.75),(sg*.34,1.30,5.18),.13,.12),seg([p[0],p[1]*1.,p[2]],(sg*.30,1.20,5.34),(sg*.56,1.22,5.02),.10,.09),.12),smin(seg(p,(sg*.40,2.05,4.75),(sg*.33,2.72,4.78),.13,.13),seg(p,(sg*.36,2.0,4.66),(sg*.05,2.1,4.42),.085,.08),.08),.08),seg(p,(sg*.33,2.68,4.74),(sg*.05,2.40,4.44),.08,.07),.08),V3(sg*.3-.55,.9,4.1),V3(sg*.3+.55,3.1,5.7),.03,m),'pelvis')
            h=j('hip');k=j('kne');add('fem.'+q,sdf(n+'fe'+q,lambda p:smin(smin(smin(ell(p,h,(.125,.125,.125)),seg(p,h,h+V3(sg*.17,-.02,-.04),.075,.09),.05),smin(seg(p,h+V3(sg*.19,.02,-.10),k+V3(0,.04,.18),.095,.10),ell(p,h+V3(sg*.22,.06,.07),(.09,.11,.15)),.08),.08),smin(ell(p,k+V3(.075,.05,.06),(.085,.14,.13)),ell(p,k+V3(-.075,.05,.06),(.085,.14,.13)),.05),.10),np.minimum(h,k)-.4,np.maximum(h,k)+.45,.03,m),'femur')
            add('fem.'+q,sdf(n+'pa'+q,lambda p,c=k+V3(0,-.17,.06):ell(p,c,(.07,.055,.10)),k+V3(0,-.17,.06)-.2,k+V3(0,-.17,.06)+.2,.024,m),'femur')
            hc=j('hoc');add('tib.'+q,sdf(n+'ti'+q,lambda p:smin(smin(seg(p,k+V3(0,.05,-.14),hc+V3(0,-.02,.18),.095,.075),ell([p[0],p[1],p[2]],k+V3(0,.02,-.12),(.165,.15,.085)),.08),smin(seg(p,k+V3(0,-.10,-.2),k+V3(0,.10,-.62),.05,.03),ell(p,hc+V3(0,-.02,.15),(.115,.10,.08)),.03),.07),np.minimum(k,hc)-.35,np.maximum(k,hc)+.35,.03,m),'tibia')
            add('mtt.'+q,sdf(n+'cl'+q,lambda p:smin(seg(p,hc+V3(0,.06,-.10),hc+V3(0,.22,.24),.07,.065),ell(p,hc+V3(0,-.03,.02),(.10,.11,.10)),.05),hc-.4,hc+.5,.026,m),'shank');add('mtt.'+q,sdf(n+'tr'+q,lambda p:ell(p,hc+V3(0,-.01,-.13),(.115,.105,.055)),hc-.35,hc+.2,.024,m),'shank');add('mtt.'+q,bone(n+'mt'+q,0,hc+V3(0,-.01,-.26),j('mtp'),.08,.10,.10,m),'shank')
            for b,a,c in(('toe','mtp','tip'),('fto','mcp','fti')):
                for e in(-1,1):
                    A=j(a)+V3(e*.075,0,-.06);C=j(c)+V3(e*.075,.05,.06);u=lambda t:A+(C-A)*t;g='shank' if b=='toe' else 'front';add(b+'.'+q,sdf('%s%s%s%d'%(n,b,q,e),lambda p:np.minimum(np.minimum(smin(seg(p,u(.06),u(.40),.055,.042),ell(p,u(.42),(.052,.052,.05)),.03),seg(p,u(.52),u(.68),.05,.045)),np.maximum(seg(p,u(.80),u(1.02)+V3(0,-.08,0),.052,.06),.01-p[2])),np.minimum(A,C)-.22,np.maximum(A,C)+.2,.02,m),g)
        sk=lambda p:smin(smin(smin(ell(p,(0,-2.80,6.52),(.34,.46,.33)),seg([p[0],p[1],p[2]],(0,-3.05,6.38),(0,-3.95,6.02),.27,.135),.14),seg([p[0]*.8,p[1],p[2]],(0,-3.8,6.02),(0,-4.18,5.86),.10,.07),.08),smin(seg(p,(-.27,-3.0,6.28),(-.18,-3.55,6.05),.075,.06),seg(p,(.27,-3.0,6.28),(.18,-3.55,6.05),.075,.06),.03),.05)
        def skull(p):
            d=sk(p)
            for sg in(-1,1):d=np.maximum(d,-(np.sqrt((p[0]-sg*.36)**2+(p[1]+3.10)**2+(p[2]-6.46)**2)-.155))
            return np.maximum(d,-seg([p[0]*.8,p[1],p[2]],(0,-3.98,6.10),(0,-4.3,6.0),.075,.09))
        add('head',sdf(n+'sk',skull,V3(-.6,-4.5,5.6),V3(.6,-2.1,7.1),.025,m),'skull')
        def jawf(p):
            q=[np.abs(p[0]),p[1],p[2]];return smin(smin(seg([q[0]*1.4,q[1],q[2]],(.20*1.4,-2.92,5.98),(.05*1.4,-3.98,5.68),.075,.06),seg([q[0]*1.6,q[1],q[2]],(.21*1.6,-2.88,5.95),(.24*1.6,-2.80,6.30),.12,.07),.06),seg(p,(0,-3.95,5.70),(0,-4.08,5.74),.06,.05),.05)
        add('head',sdf(n+'jw',jawf,V3(-.5,-4.4,5.4),V3(.5,-2.5,6.6),.025,m),'skull');add('head',tubes(n+'tt',[np.array([(sg*(.13+.09*k),-3.72+.62*k,z0+.13*k+dz) for dz in(0,.09)]) for sg in(-1,1) for z0 in(5.80,) for k in np.linspace(0,1,7)],[np.array([.036,.036])]*14,mat('gtooth',(.95,.92,.84),.25,coat=.6),8),'skull')
        for sg in(-1,1):u=np.linspace(0,1,40);add('head',tubes(n+'hn%d'%sg,[np.stack([sg*(.17+.10*u),-2.80+.62*u**1.5,6.80+.98*u-.25*u*u],1)],[.115*(1-u)**.62+.006],m,16),'skull')
    def set(s,M): s.r.set(M);return s
    def visible(s,on): s.r.visible(on)
    def light(s,g,k,col=None):
        """g: which group glows ('pelvis','femur',...), k: how much"""
        for q in(g if isinstance(g,(list,tuple)) else [g]):tint(s.mats['gb'+q],col=tuple(float(v) for v in lerp((.86,.78,.62),col or (1.,.62,.08),min(1.,k*1.6))),emit=col or (1.,.62,.08),es=k)
def goatup(rig,t,x=0.,y=0.,z0=0.,yaw=0.,hop=1.2,H=.9,v=0.,head=(0,0,8),still=False):
    """a goat that hops on both hind legs. hop: hops per second; H: height"""
    c=(t*hop)%1;Y=RZ(yaw);air=0. if still else (math.sin(math.pi*(c-.42)/.58) if c>.42 else 0.);cr=0. if still else (math.sin(math.pi*c/.42) if c<.42 else 0.);z=air*H;F={}
    for q,sg in(('L',1),('R',-1)):F[q]=(V3(x,y,z0)+Y@V3(sg*.40,-.12+.22*air,.72+z),12+30*air+8*cr,30*air,5)
    p=[-70+10*cr-5*air,-74+12*cr-6*air,-70+13*cr-6*air,-18+10*cr,head[2]-3*cr];w=math.sin(TAU*c);a=[-50-16*air,-118+14*w,-28+16*w,30]
    return rig.pose(V3(x,y,z0)+Y@V3(0,.22,4.78-.50*cr+z*1.04),p,yaw,0,F,{'L':a,'R':[a[0]-5,a[1]+7,a[2],a[3]]},(30+20*air,12*w),head[0],head[1])

def scaled(M,k,head=1.,at=(0,0,0),rig=None):
    """the whole animal k times as big around the point at; head: extra size of the head (young animals have big heads)"""
    G=M4(np.eye(3)*k,np.asarray(at,float)*(1-k));O={b:G@m for b,m in M.items()}
    if head!=1:q=ap(O['head'],rig.J['H']);O['head']=M4(np.eye(3)*head,q*(1-head))@O['head']
    return O
def moved(M,G): return {b:G@m for b,m in M.items()}
def blend(a,b,k): return tuple(lerp(x,y,k) for x,y in zip(a,b))
def rise(rig,k,x=0.,y=0.,head=(0,0,4),arm=None):
    """k: 0 = level, front part held up by the cart, 1 = standing upright on the hind legs"""
    q=k;p=[lerp(a,b,q) for a,b in zip((-3,-3,-3,-4,0),UP)];p[4]=lerp(0,head[2],q);r0=V3(x,y+2.05,4.15);r1=V3(x,y+2.22,4.12);root=r0+(r1-r0)*q+V3(0,.12,-.42)*math.sin(math.pi*min(q*1.0,1))
    F={s_:(V3(x+.44*sg,y+2.05,.34),lerp(10,18,q),0,5) for s_,sg in(('L',1),('R',-1))};a=arm or {'L':(lerp(-25,-62,q),lerp(-75,-88,q),lerp(-40,-60,q),-30),'R':(-62,-88,-60,-30)};return rig.pose(root,p,0,0,F,a,(lerp(10,38,q),0),head[0],head[1])
MUS=V3(.62,.055,.045)
def goatmuscles(rig,M0,name='gm'):
    """the muscles that hold a standing goat up: gluteus over the hip, the long back muscle, hamstrings, front of the thigh and calf"""
    J=rig.J
    P=[('pel','s',((.30,1.35,5.20),(.52,2.15,4.92),.20,.24),.2),('pel','e',((.42,1.85,5.02),(.26,.60,.27)),.2),('loin','s',((.17,-.1,5.30),(.20,1.45,5.32),.17,.21),.15),('thx','s',((.15,-1.5,5.22),(.17,.15,5.28),.09,.17),.12),
       ('fem.L','s',((.46,2.28,4.62),(.58,1.62,3.35),.30,.17),.12),('fem.L','e',((.52,2.18,4.05),(.24,.34,.62)),.15),('fem.L','s',((.44,1.72,4.55),(.56,1.20,3.62),.24,.17),.1),('tib.L','s',((.55,1.62,3.30),(.51,2.26,2.42),.185,.055),.1),('tib.L','s',((.51,2.20,2.55),(.50,2.40,2.30),.05,.045),.05)]
    P=mir(P)
    def col(c,dom,N):
        x,y,z=c.T;u=np.where(starts(dom,('thx','loin')),z*14,np.where(starts(dom,('pel',)),(z*.6-y*.2)*20+np.abs(x)*8,(y*1.1+z*.45)*17));st=.5+.5*np.sin(u+2.2*fbm(y*2+x,z*2,4));C=MUS*(.72+.55*st[:,None]);td=np.maximum(sm(2.62,2.45,z)*starts(dom,('tib',)),.0);return mix(C,[.90,.82,.70],np.clip(td,0,1))
    return Beast(name,rig,P,M0,col,.045,m=mat('muscle',rough=.28,coat=.7,attr=True))
def fadein(b,k): show(k>.01,b.o)
