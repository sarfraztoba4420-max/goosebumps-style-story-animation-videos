"""Helpers for reels that play in one place with one camera that never stops: boxes, posing a person lying or sitting, finger presses."""
from people import *
from props import *
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);TR=lambda *p:Matrix.Translation(p);RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z')
def bx(n,x,y,z,m,b=.05):
    o=rbox(n,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),b,m);o.location=((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2);return o
def rigid(p,M=None):
    """turns and moves a whole Person after act(); no matrix = back to normal"""
    M=Matrix.Identity(4) if M is None else M
    for q in p.parts:q[0].matrix_world=M
    for q in p.rigid:q[0].matrix_world=M@q[0].matrix_world
    p.M=M;return p
def lowest(p): return min(p.v[q[4]][:,2].min() for q in p.parts)
def legs(hip,knee,spread=0.,foot=0.):
    """hip and knee bend in degrees (a number or left, right)"""
    h=(hip,hip) if np.isscalar(hip) else hip;k=(knee,knee) if np.isscalar(knee) else knee;P={}
    for q,a,b,g in zip('LR',h,k,(1,-1)):P['upperleg01.'+q]=[(Y,-g*spread),(X,-a)];P['lowerleg01.'+q]=(X,b);P['foot.'+q]=(X,foot)
    return P
def keys(t,*ks):
    """smooth path through (time,value) points; stays at the first and last value"""
    if t<=ks[0][0]:return np.asarray(ks[0][1],float)
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b:return lerp(u,v,S(a,b,t))
    return np.asarray(ks[-1][1],float)
def lookat(p,c,rz=0.):
    """gaze (head coordinates) that points from the head to a place; good enough for a head that is not turned much"""
    d=np.asarray(c,float)-p.bone('head',True);a=np.array(Matrix.Rotation(rz,3,'Z'));d=nrm(d)@a;return V3(np.clip(d[0],-.5,.5),-1,np.clip(d[2],-.4,.4))
def bump(t,*hits,f=50,d=8.): return sum(a*math.exp(-d*(t-q))*math.sin(f*(t-q)) for q,a in hits if t>q)
def posed(p,P,M,hands=None,floor=None,**k):
    """act() for a body that lies, kneels or crawls: M turns and moves the whole person, hands are given in world places. floor: height the lowest point must touch"""
    M=Matrix(M);R=np.array(M.to_3x3());H={}
    if floor is not None:
        p.act(P,(0,0,0),0.,None);z=min((p.v[q[4]]@R.T)[:,2].min() for q in p.parts[:1]+[q for q in p.parts if q[0].name.endswith(('pants','shoes'))]);M=TR(0,0,floor-z-M.translation[2])@M
    I=np.array(M.inverted());t=lambda a:(I@np.r_[np.asarray(a,float),1])[:3];d=lambda a:R.T@np.asarray(a,float)
    if callable(hands):p.act(P,(0,0,0),0.,None);hands=hands(lambda b,e=False:(np.array(M)@np.r_[p.bone(b,e),1])[:3])
    for sd,q in (hands or {}).items():
        q=dict(q);q['at']=t(q['at'])
        for n in('x','z','pole'):
            if n in q:q[n]=d(q[n])
        H[sd]=q
    p.act(P,(0,0,0),0.,H,**k);return rigid(p,M)
def path(*pts,n=60,k=3):
    """smooth line through a few points in the x-z plane (or in space)"""
    p=np.array([q if len(q)==3 else (q[0],0,q[1]) for q in pts],float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,s[-1],n*4);q=np.stack([np.interp(u,s,p[:,i]) for i in range(3)],1);w=max(int(n*4*.018*k),1);a,b=q[0].copy(),q[-1].copy()
    for _ in range(3):
        e=np.pad(q,((w,w),(0,0)),'edge');e[:w]=2*q[0]-q[w:0:-1];e[-w:]=2*q[-1]-q[-2:-w-2:-1];c=np.cumsum(np.r_[np.zeros((1,3)),e],0);q=(c[2*w+1:]-c[:-2*w-1])/(2*w+1)
    q[0],q[-1]=a,b;return q[np.linspace(0,n*4-1,n).round().astype(int)]
def normals(P): t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return np.stack([t[:,2],0*t[:,0],-t[:,0]],1)
def pipe(name,P,ro,ri,m,col=(.6,.6,.6),inn=None,edge=None,full=False,ns=28,y=0.):
    """hollow pipe along a path in the x-z plane, cut open towards -y (or whole). ro, ri: radii, one number or one per point"""
    P=np.asarray(P,float)+V3(0,y,0);k=len(P);N=normals(P);ro=np.broadcast_to(ro,(k,));ri=np.broadcast_to(ri,(k,));a=np.linspace(0,TAU,ns*2+1) if full else np.linspace(-math.pi/2,math.pi/2,ns);D=N[:,None]*np.sin(a)[None,:,None]+V3(0,1,0)*np.cos(a)[None,:,None];O=P[:,None]+D*ro[:,None,None];I=P[:,None]+D*ri[:,None,None];V=[];F=[];C=[];o=0;c1=np.asarray(col,float);c2=np.asarray(inn if inn is not None else c1*.55,float);c3=np.asarray(edge if edge is not None else np.minimum(c1*1.5,1),float)
    def add(G,c,fl):
        nonlocal o;V.append(G.reshape(-1,3));F.append(gridfaces(*G.shape[:2],fl)+o);C.append(np.broadcast_to(c,(G.shape[0]*G.shape[1],3)));o+=G.shape[0]*G.shape[1]
    add(O,c1,False);add(I,c2,True)
    if not full:add(np.stack([O[:,0],I[:,0]],1),c3,True);add(np.stack([O[:,-1],I[:,-1]],1),c3,False)
    for e,f in((0,False),(-1,True)):add(np.stack([O[e],I[e]],0),c3,f)
    return sharp(mesh(name,np.concatenate(V),np.concatenate(F).tolist(),m,np.concatenate(C)),40)
def core(name,P,r,m,y=.1,ns=20):
    """solid half rod that fills a cut pipe; the flat face looks towards -y"""
    P=np.asarray(P,float)+V3(0,y,0);k=len(P);N=normals(P);r=np.broadcast_to(r,(k,));a=np.linspace(-math.pi/2,math.pi/2,ns);D=N[:,None]*np.sin(a)[None,:,None]+V3(0,1,0)*np.cos(a)[None,:,None];O=P[:,None]+D*r[:,None,None];Q=np.concatenate([O,O[:,:1]],1);f=np.concatenate([gridfaces(k,ns+1)]);n=ns+1
    v=np.concatenate([Q.reshape(-1,3),P[:1],P[-1:]]);cap=[[k*n,i,i+1] for i in range(n-1)]+[[k*n+1,(k-1)*n+i+1,(k-1)*n+i] for i in range(n-1)];return sharp(mesh(name,v,f.tolist()+cap,m),40)
def along(P,u):
    """points at the fractions u (0..1) of a path, with the directions"""
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s/=s[-1];q=np.stack([np.interp(u,s,P[:,i]) for i in range(3)],-1);e=np.stack([np.interp(np.clip(np.asarray(u)+.01,0,1),s,P[:,i])-np.interp(np.clip(np.asarray(u)-.01,0,1),s,P[:,i]) for i in range(3)],-1);return q,e
def tipto(h,w,x,z,bone='finger2-3',**k):
    """put a Hand so that one fingertip is at w; x: where the hand points, z: where its back looks"""
    b=bone+'.'+h.sd;h.set((0,0,0),x,z,**k);t=((np.array(h.h.M[b])@np.r_[h.h.tail[b],1])[:3]-h.c)@h.B.T@h.T*k.get('scale',1.);return h.set(np.asarray(w,float)-t,x,z,**k)
def cuffon(h,name,col,L=6.5,r0=.52,r1=.75):
    """sleeve for a single Hand"""
    q='wrist.'+h.sd;k=h.k if hasattr(h,'k') else 1.;w=((np.array(h.h.M[q])@np.r_[h.h.head[q],1])[:3]-h.c)@h.B.T@h.T*k+h.O;x=h.T[0];u=np.linspace(0,1,12)[:,None];return tubes(name,[lerp(w-x*.9*k,w-x*L*k,u)],[lerp(r0,r1,u[:,0])*k],mat(name+'m',col,.75),24)
