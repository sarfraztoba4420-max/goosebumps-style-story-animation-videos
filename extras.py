"""More props: a little ghost, a brain, a big X-shaped cross, a cutaway eyeball, hand bones."""
from people import *
from props import *
def tween(t,*ks):
    """smooth path through key times: (time,value),(time,value)..."""
    if t<=ks[0][0]:return np.asarray(ks[0][1],float)
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return lerp(np.asarray(x,float),np.asarray(y,float),S(a,b,t))
    return np.asarray(ks[-1][1],float)
class Ghost:
    """round friendly ghost, about 2.6 tall, looks towards -y. set(place, time, size, mood) mood 1 = surprised"""
    def __init__(s,name='gh',col=(.93,.95,1.)):
        s.n=name;s.u=np.linspace(0,1,90);s.a=np.linspace(0,TAU,96,endpoint=False);s.m=mat(name+'m',col,.22,coat=.7,emit=(.75,.85,1),es=.16);d=mat('gheye',(.012,.012,.02),.08,coat=1.);w=glow('ghw',(1,1,1),1.6);s.e=[ball(name+'e%d'%i,(0,0,0),(.13,.07,.20),d,4) for i in(0,1)];s.g=[ball(name+'g%d'%i,(0,0,0),.045,w,2) for i in(0,1)];s.o=ball(name+'o',(0,0,0),(.13,.06,.10),mat('ghmo',(.45,.03,.06),.3,coat=.6),4);s.k=[ball(name+'k%d'%i,(0,0,0),(.13,.03,.07),mat('ghbl',(1.,.50,.55),.5),3) for i in(0,1)];s.h=[ball(name+'h%d'%i,(0,0,0),(.24,.24,.36),s.m,4) for i in(0,1)];s.parts=None
    def set(s,c=(0,0,0),t=0.,k=1.,mood=0.,wave=1.,tilt=0.):
        U,A=np.meshgrid(s.u,s.a,indexing='ij');z=1.30-2.5*U;hd=np.clip((z-.35)/.95,0,1);r=np.where(z>.35,np.sqrt(np.maximum(1-hd**2,0))*.92,.92+.13*np.clip((.35-z)/1.55,0,1)**1.4);q=np.clip((.0-z)/1.2,0,1);r=r*(1+.075*q**2*np.cos(6*A+2.2*t));z=z-.17*q**3*np.cos(6*A+2.2*t);x=r*np.cos(A)+.10*q*math.sin(3*t);y=r*np.sin(A)
        B=Matrix.Translation(tuple(c))@Matrix.Rotation(tilt+.05*math.sin(2.1*t),4,'Y')@Matrix.Scale(max(k,1e-3),4);o=mesh(s.n,np.stack([x,y,z],-1).reshape(-1,3),gridfaces(90,96) if bpy.data.objects.get(s.n) is None and False else woodfaces(90,96),s.m);o.matrix_world=B
        bl=1-.9*(max(0,1-abs(((t+.4)%2.3)-.08)/.08));surf=lambda x,z:-math.sqrt(max(.92**2*(1-max((z-.35)/.95,0)**2)-x*x,.01))
        for i,sg in enumerate((-1,1)):
            X,Z=sg*.30,.50;s.e[i].matrix_world=B@Matrix.Translation((X,surf(X,Z)-.0,Z))@Matrix.Diagonal((1,1,max(bl,.1)*(1+.25*mood),1));s.g[i].matrix_world=B@Matrix.Translation((X+.05,surf(X,Z)-.065,Z+.08*(1+.2*mood)));X=sg*.52;Z=.20;s.k[i].matrix_world=B@Matrix.Translation((X,surf(X,Z)-.0,Z))@Matrix.Rotation(sg*.5,4,'Z')
            s.h[i].matrix_world=B@Matrix.Translation((sg*1.02,-.25,-.05+.10*wave*math.sin(5*t+i*2)))@Matrix.Rotation(sg*(-.9-.35*wave*math.sin(5*t+i*2)),4,'Y')
        s.o.matrix_world=B@Matrix.Translation((0,surf(0,.18)-.0,.18))@Matrix.Diagonal((1+.1*mood,1,1+1.1*mood,1));return s
    def show(s,on): show(on,bpy.data.objects[s.n],s.o,*s.e,*s.g,*s.k,*s.h)
def brain(name='brain',m=None,sub=7,k=1.,col=(.86,.42,.40)):
    """whole human brain: x = left/right, front towards -y, up +z; about 2 x 2.5 x 1.9 before scaling"""
    v,f=ico(sub);d=v.copy();x,y,z=d.T;q=V3(.96,1.22,.90);p=d*q;low=sm(-.15,-.60,z);p[:,2]=np.where(p[:,2]<0,p[:,2]*(1-.30*low),p[:,2]);tl=np.exp(-(((d-V3(0,-.35,-.62))/V3(9,.45,.32))**2).sum(1))*sm(.25,.6,np.abs(x));p[:,2]-=.16*tl
    w=V3(*[1,1,1]);n1=n3(d*1.+3,2.2,5,2)[:,None];s=np.sign(x)[:,None]*V3(.9,0,0)+d*3.1+1.35*np.stack([n3(d+7,2.6,1,2),n3(d+17,2.6,2,2),n3(d+27,2.6,3,2)],1)*2;g=n3(s,1.35,11,2);g2=n3(s+31,1.35,12,2);h=np.minimum(np.abs(g-.375),np.abs(g2-.375)*1.15);gy=sm(.0,.060,h)**.55;fis=np.exp(-(x/.045)**2)*sm(-.35,.15,z+.4*np.abs(y));nn=d/q;nn/=np.linalg.norm(nn,axis=1)[:,None]
    o=p-nn*((1-gy)*.125+fis*.22)[:,None];C=mix(np.broadcast_to(np.asarray(col),v.shape),np.asarray(col)*[.62,.36,.38],np.clip((1-gy)*.9+fis*.8,0,1));C=mix(C,np.asarray(col)*[1.1,1.25,1.2],n3(d,3.,21,3)*.6)
    b=ico(6)[0];cb=b*V3(.70,.42,.34);a=np.abs(np.sin(b[:,2]*17+1.2*np.abs(b[:,0])))**.6;cb=cb*(1-.05*(1-a))[:,None]+V3(0,.78,-.66);Cc=mix(np.broadcast_to(np.asarray(col)*.88,b.shape),np.asarray(col)*[.5,.28,.3],(1-a)*.8);st=ico(4)[0]*V3(.20,.22,.62)+V3(0,.36,-.92);Cs=np.broadcast_to(V3(.90,.66,.55),st.shape);F=np.concatenate([f,ico(6)[1]+len(v),ico(4)[1]+len(v)+len(b)])
    return mesh(name,np.concatenate([o,cb,st])*k,F,m or mat(name+'m',rough=.30,coat=.65,bump=.12,bscale=14,bdist=.01,attr=True),np.concatenate([C,Cc,Cs]))
def plus(name,m,s=1.,w=.36,d=.34):
    """a fat plus sign facing -y"""
    a=[(-w,-1),(w,-1),(w,-w),(1,-w),(1,w),(w,w),(w,1),(-w,1),(-w,w),(-1,w),(-1,-w),(-w,-w)];o=extrude(name,[[(x*s,y*s) for x,y in a]],d,m,.10*s);return o
FACE4=Matrix.Rotation(math.pi/2,4,'X')
def labcoat(p,inner=(.16,.42,.72),tie=(.60,.04,.05),k=.40,down=3.5):
    """turns a Person's white shirt into an open doctor's coat: a V with shirt and tie, and a shaded lapel edge"""
    m=MC['shirt_'+p.n];N=m.node_tree.nodes;L=m.node_tree.links.new;b=N.get('Principled BSDF');inp=b.inputs['Base Color'];z0=p.h.head['neck01'][2]-down
    def M(op,a,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,c)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:L(x,q.inputs[i])
        return q.outputs[0]
    a=N.new('ShaderNodeAttribute');a.attribute_name='rest';s=N.new('ShaderNodeSeparateXYZ');L(a.outputs['Vector'],s.inputs[0]);x=M('ABSOLUTE',s.outputs[0]);w=M('MULTIPLY',M('SUBTRACT',s.outputs[2],z0),k);front=M('LESS_THAN',s.outputs[1],-.25);d=M('SUBTRACT',w,x);V=M('MULTIPLY',M('GREATER_THAN',d,0.),front);T=M('MULTIPLY',V,M('LESS_THAN',x,.20));E=M('MULTIPLY',M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('ADD',d,.42)),.035),front),M('GREATER_THAN',w,.35));G=M('MULTIPLY',M('MULTIPLY',M('LESS_THAN',s.outputs[0],.03),M('GREATER_THAN',s.outputs[0],-.03)),M('MULTIPLY',front,M('LESS_THAN',w,0.)))
    src=inp.links[0].from_socket if inp.links else None;col=tuple(inp.default_value)
    for f,c in((M('MAXIMUM',E,G),(.45,.50,.56)),(V,inner),(T,tie)):
        q=N.new('ShaderNodeMix');q.data_type='RGBA';L(f,q.inputs[0]);q.inputs[7].default_value=(*c,1)
        if src is not None:L(src,q.inputs[6])
        else:q.inputs[6].default_value=col
        src=q.outputs[2]
    L(src,inp);return p
class Bones:
    """bones of one hand with wrist and forearm ends: 8 wrist bones, 5 palm bones, 14 finger bones. follow(hand) puts them inside a Hand; col: colour"""
    F=[(i,j) for i in range(1,6) for j in(1,2,3)]
    CARP=((-.375,.155,.0,.105,.075,.075,.5),(-.425,.025,.0,.075,.070,.075,0),(-.375,-.105,.0,.075,.065,.070,-.4),(-.345,-.150,-.095,.045,.045,.045,0),(-.255,.235,-.045,.070,.075,.070,.3),(-.205,.150,.005,.070,.055,.070,0),(-.235,.035,.0,.115,.065,.080,0),(-.245,-.085,-.005,.090,.070,.080,.2))   # scaphoid, lunate, triquetrum, pisiform, trapezium, trapezoid, capitate, hamate
    BASE={2:(-.125,.165,.0),3:(-.115,.055,.01),4:(-.135,-.050,.0),5:(-.150,-.135,-.01)}
    def __init__(s,name='bn',m=None,col=(.93,.86,.70)): s.n=name;s.m=m or mat(name+'m',rough=.34,coat=.4,bump=.15,bscale=9,bdist=.01,attr=True);s.col=np.asarray(col);s.ic=ico(4)
    def follow(s,h,scale,hot=None):
        """hot: {(finger, joint): 0..1} makes that joint glow orange"""
        H=h.h;f=lambda b,end=False:((np.array(H.M[b])@np.r_[H.tail[b] if end else H.head[b],1])[:3]-h.c)@h.B.T;W=lambda p:np.asarray(p,float)@h.T*scale+h.O;P=[];R=[];sd=h.sd;u=np.linspace(0,1,26);s.j={}
        def bone(a,b,r0,r1,r2,bow=.0,tuft=False):
            a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;l=np.linalg.norm(d);d/=l;g=.018;a=a+d*g;b=b-d*g;up=nrm(V3(0,0,1)-d*d[2]);p=a+np.outer(u,b-a)+np.outer(np.sin(math.pi*u)*bow*l,up)
            r=np.interp(u,[0,.10,.30,.60,.86,1],[r0*.92,r0,r1*1.12,r1,r2,r2*.88]);r=r*np.minimum(1,np.sqrt(np.clip(1-((np.abs(u-.5)*2-.86)/.14)**2*(np.abs(u-.5)*2>.86),0,1))*.96+.04);P.append(W(p));R.append(r*scale)
        for i in range(1,6):
            j=[f('finger%d-%d.%s'%(i,k,sd)) for k in(1,2,3)]+[f('finger%d-3.%s'%(i,sd),True)];k=1. if i in(2,3,4) else .86
            if i==1:bone((-.215,.275,-.075),j[1],.085,.050,.075,.03);bone(j[1],j[2],.070,.042,.056,.02);bone(j[2],lerp(j[2],j[3],.86),.060,.034,.046);s.j[(1,2)],s.j[(1,3)]=W(j[1]),W(j[2])
            else:
                bone(s.BASE[i],j[0],.074*k,.040*k,.078*k,.03);bone(j[0],j[1],.072*k,.040*k,.056*k,.03);bone(j[1],j[2],.060*k,.034*k,.046*k,.02);bone(j[2],lerp(j[2],j[3],.84),.048*k,.026*k,.036*k)
                for q in(1,2,3):s.j[(i,q)]=W(j[q-1])
        for y0,y1,r0,r1 in((.085,.10,.150,.075),(-.135,-.09,.085,.060)): p=np.outer(1-u,(-.545 if y0>0 else -.575,y0,0))+np.outer(u,(-1.75,y1,0));P.append(W(p));R.append(np.interp(u,[0,.02,.08,.35,1],[r0*.55,r0*.9,r0,r1,r1*.95])*scale)
        o=tubes(s.n,P,R,s.m,16);v=verts(o);q=np.zeros(len(v))
        for kj,a in(hot or {}).items():q=np.maximum(q,a*np.exp(-(np.linalg.norm(v-s.j[kj],axis=1)/(.13*scale))**2))
        e=fbm(v[:,0]*3/scale*6+20,v[:,2]*3/scale*6+20,3);C=mix(np.broadcast_to(s.col,v.shape),s.col*[.78,.66,.50],np.clip(e*1.6-.35,0,1)*.7);C=mix(C,[1.,.20,.02],q);a=o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel())
        V=[];K=[]
        for i,(x,y,z,a_,b_,c_,t_) in enumerate(s.CARP):
            w=s.ic[0]*(1+.22*(n3(s.ic[0]+i*3.1,1.6,i)-.47))[:,None]*V3(a_,b_,c_);w=np.stack([w[:,0]*math.cos(t_)-w[:,1]*math.sin(t_),w[:,0]*math.sin(t_)+w[:,1]*math.cos(t_),w[:,2]],1);V.append(W(w+V3(x,y,z)))
        V=np.concatenate(V);F=np.concatenate([s.ic[1]+i*len(s.ic[0]) for i in range(8)]);e=fbm(V[:,0]*3+20,V[:,2]*3+20,3);mesh(s.n+'c',V,F,s.m,mix(np.broadcast_to(s.col,V.shape),s.col*[.78,.66,.50],np.clip(e*1.6-.35,0,1)*.7));s.o=(o,bpy.data.objects[s.n+'c']);return s
