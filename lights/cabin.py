"""The plane cabin: aisle along y, seats look towards -y, 1 unit = 10 cm. The shell lets the studio light in, so the picture stays clean with few samples."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *
from rail import *
HERE=os.path.dirname(os.path.abspath(__file__));PITCH=8.6;NR=13;SX=(5.35,9.95,14.55);SEAT=V3(0,-.95,-.55)   # SEAT: shift of the stored sitting people
FLY=lambda o:(setattr(o,'visible_shadow',False),setattr(o,'visible_diffuse',False),setattr(o,'visible_glossy',False),o)[-1]
def people(names):
    """meshes from bake.py by name"""
    out={}
    for k in sorted({n[len(n.rstrip('0123456789_')):].split('_')[0] for n in names}):
        w=[n for n in names if n[len(n.rstrip('0123456789_')):].split('_')[0]==k]
        with bpy.data.libraries.load(HERE+'/render/people%s.blend'%k,link=False) as(a,b):b.meshes=list(w)
        for n,m in zip(w,b.meshes):out[n]=m
    return out
def inst(name,me,loc=(0,0,0),rz=0.,s=1.):
    o=bpy.data.objects.get(name) or link(bpy.data.objects.new(name,me));o.data=me;o.matrix_world=Matrix.Translation(tuple(loc))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4);return o
def join(obs,name):
    bpy.context.view_layer.update();new=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);new.append(link(bpy.data.objects.new('t',me)));bpy.data.objects.remove(o)
    with bpy.context.temp_override(active_object=new[0],selected_objects=new,selected_editable_objects=new):bpy.ops.object.join()
    new[0].name=name;m=new[0].data;m.name=name;bpy.data.objects.remove(new[0]);return m
def sweep(name,prof,y0,y1,m,flip=False,ny=2):
    """an outline in x-z pulled along the plane"""
    p=np.asarray(prof,float);Y=np.linspace(y0,y1,ny);v=np.stack([np.stack([p[:,0],0*p[:,0]+y,p[:,1]],1) for y in Y]).reshape(-1,3);return mesh(name,v,gridfaces(ny,len(p),flip),m)
def rnd(P,r=.6,n=6):
    """rounds the corners of an open outline"""
    P=[np.asarray(p,float) for p in P];o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        q=min(r,.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b));s,e=b+(a-b)/np.linalg.norm(a-b)*q,b+(c-b)/np.linalg.norm(c-b)*q
        o+=[(1-u)**2*s+2*u*(1-u)*b+u*u*e for u in np.linspace(0,1,n)]
    return np.array(o+[P[-1]])
def rrect(w,h,n=60,p=3.6):
    a=np.linspace(0,TAU,n,endpoint=False);c,s=np.cos(a),np.sin(a);return np.stack([w*np.sign(c)*np.abs(c)**(2/p),h*np.sign(s)*np.abs(s)**(2/p)],1)
def seatmesh():
    b=mat('seat',(.035,.085,.24),.62,coat=.12,bump=.25,bscale=14,bdist=.02);g=mat('seatg',(.30,.32,.36),.4,coat=.3);w=mat('cover',(.80,.82,.84),.75,bump=.15,bscale=10,bdist=.01);O=[]
    def bx(n,size,bev,m,loc,rx=0.):o=rbox(n,size,bev,m);put(o,loc,(rx,0,0));O.append(o)
    bx('s1',(4.35,4.7,1.5),.55,b,(0,-2.0,3.75),-.06);bx('s2',(4.3,1.25,7.0),.55,b,(0,.55,7.4),-.13);bx('s3',(3.7,1.2,2.6),.5,b,(0,1.05,11.3),-.13);bx('s4',(3.95,1.46,1.7),.6,w,(0,1.05,11.55),-.13);bx('s5',(3.9,.3,5.2),.14,g,(0,1.32,7.2),-.13)
    for q in(-1,1):bx('a%d'%q,(.42,4.1,.42),.18,g,(q*2.32,-1.7,6.5));bx('l%d'%q,(.35,.5,3.),.12,g,(q*1.5,-1.2,1.5));bx('b%d'%q,(.34,.6,2.4),.12,g,(q*2.32,-.1,5.5))
    return join(O,'seat')
class Cabin:
    def __init__(s,skip=(),row0=0,rows=NR,glowk=1.,sky=(.015,.03,.075)):
        s.y0,s.y1=row0*PITCH-26,(row0+rows)*PITCH+2;y0,y1=s.y0,s.y1;ym=(y0+y1)/2
        world(top=(.02,.04,.09),low=(.005,.01,.03),k=.9);n=sc.world.node_tree.nodes;s.bg=[q for q in n if q.type=='BACKGROUND'][1];s.hs=[q for q in n if q.type=='HUE_SAT'][0]
        wl=mat('wall',(.62,.63,.65),.42,coat=.25);ce=mat('ceil',(.70,.71,.73),.45,coat=.2,emit=(1,.97,.93),es=.3);bi=mat('bin',(.62,.64,.68),.28,coat=.6);fl=mat('floor',(.055,.07,.115),.85,bump=.4,bscale=8,bdist=.03);gr=mat('grey',(.33,.35,.39),.4,coat=.3);dk=mat('dark',(.05,.055,.07),.5,coat=.3)
        sh=[sweep('floor',[(-18,0),(18,0)],y0,y1,fl,True)]
        s.strip=[mat('st%d'%i,(.9,.9,.9),.4,emit=(1,.97,.92),es=2.) for i in range(rows+3)]
        for q in(-1,1):
            W=rnd([(q*16.9,0),(q*18.2,6),(q*18.1,12),(q*16.8,16.4)],3.,8);sh.append(sweep('wall%d'%q,W,y0,y1,wl,q<0));B=rnd([(q*17.2,15.7),(q*10.6,15.2),(q*8.3,16.6),(q*8.0,19.4),(q*9.3,20.8)],1.1,8);sh.append(sweep('bin%d'%q,B,y0,y1,bi,q<0))
            for i in range(rows+3):                                        # light strip above the bins, one piece per row
                a=y0+(y1-y0)*i/(rows+3);b=y0+(y1-y0)*(i+1)/(rows+3);sh.append(sweep('ls%d_%d'%(q,i),[(q*9.2,20.75),(q*7.4,21.9)],a+.02,b-.02,s.strip[i],q<0))
            for i in range(row0-3,row0+rows):
                y=i*PITCH-4.3
                if y<y0+.5:continue
                o=rbox('gap%d_%d'%(q,i),(6.,.12,4.6),.04,gr);put(o,(q*11.2,y,17.5),(0,0,0));o.scale=(.001,.001,.001) if False else o.scale;FLY(o)
                l=rbox('hnd%d_%d'%(q,i),(.35,1.9,.5),.12,gr);put(l,(q*8.1,y+4.3,16.9))
        sh.append(sweep('ceil',rnd([(-7.6,21.8),(-4.2,23.1),(4.2,23.1),(7.6,21.8)],2.,8),y0,y1,ce,True))
        # windows: frame, dark pane with a few city lights
        fr=mat('wfr',(.88,.89,.90),.3,coat=.5);s.pane=glow('pane',sky,1.,1.);r=np.random.default_rng(4);C=[]
        for q in(-1,1):
            for i in range(row0-2,row0+rows):
                y=i*PITCH-2.4;o=rrect(1.55,2.15);P=[]
                for k,dx in((1.32,-.10),(1.22,.22),(1.05,.25),(1.0,.05),(.96,-.35)):P.append(np.stack([q*(17.75-dx)+0*o[:,0],y+o[:,0]*k,10.6+o[:,1]*k],1))
                w=mesh('wf%d_%d'%(q,i),np.stack(P,1).reshape(-1,3),gridfaces(len(o),5,wrap=True),fr);v=np.stack([q*17.80+0*o[:,0],y+o[:,0],10.6+o[:,1]],1);g=mesh('wp%d_%d'%(q,i),np.r_[v,[[q*17.80,y,10.6]]],[(k,(k+1)%len(o),len(o)) for k in range(len(o))],s.pane);g.visible_diffuse=False
                for _ in range(7):C.append((q*17.74,y+r.uniform(-1.3,1.3),9.0+r.uniform(-.4,1.1)))
        s.city=Swarm('city',len(C),glow('citym',(1.,.72,.34),2.2,1.),sub=1);s.city.set(np.array(C),r.uniform(.035,.085,len(C)));s.city.o.visible_diffuse=False
        for o in sh:FLY(o)
        for o in sh:
            if o.name in('floor','wall-1','wall1','bin-1','bin1','ceil') or o.name.startswith('ls'):o.visible_glossy=True
        # far end: bulkhead with door frame, curtain and exit sign; same behind the camera
        for e,(y,q) in enumerate(((y1,1),(y0,-1))):
            for x in(-1,1):FLY(put(rbox('bh%d%d'%(e,x),(13.5,.8,23.5),.2,wl),(x*10.6,y,11.7)))
            FLY(put(rbox('bt%d'%e,(9,.8,3.6),.2,wl),(0,y,21.6)));gx=np.linspace(-3.9,3.9,90);v=np.stack([np.stack([gx,0*gx+y+q*1.4+.32*np.sin(gx*5.2),0*gx+z],1) for z in(0,20.)]).reshape(-1,3);mesh('cur%d'%e,v,gridfaces(2,90),mat('curt',(.05,.10,.27),.8))
            b=rbox('ex%d'%e,(5.6,.5,2.0),.2,mat('exb',(.02,.10,.05),.4,emit=(.03,.75,.22),es=1.));put(b,(0,y-q*1.0,20.6));tx=text('ext%d'%e,'EXIT',1.75,.1,glow('extm',(.95,1.,.95),2.2,1.));put(tx,(0,y-q*1.32,20.6),(math.pi/2,0,0 if q>0 else math.pi))
        s.path=[]
        for q in(-1,1):o=rbox('pt%d'%q,(.28,y1-y0,.08),.03,mat('ptm',(.5,.6,.5),.4,emit=(.45,1.,.55),es=.35));put(o,(q*2.75,ym,.05))
        S_=seatmesh();s.seats=[inst('seat%d_%d'%(i,j),S_,(x,i*PITCH,0)) for i in range(row0,row0+rows) for j,x in enumerate([*SX,*[-x for x in SX]])]
        # soft light from above; its strength follows the strips
        s.L=[light((0,y0+(y1-y0)*(i+.5)/4,40),(0,y0+(y1-y0)*(i+.5)/4,0),1.,26,(1,.96,.90)) for i in range(4)];s.moon=light((-60,ym-30,34),(4,ym-20,8),0.,30,(.42,.60,1.));s.front=light((0,y0-6,24),(0,y0+40,9),1.,12,(1,.97,.93))
        s.sky=np.array(sky);s.set(1.)
    def fill(s,names,skip=(),seed=2,rows=None,density=.86):
        """passengers in the seats; skip: (row, seat) places that stay free. seats 0..2 right of the aisle, 3..5 left"""
        M=people(names);r=np.random.default_rng(seed);s.pas={};k0=-1;rows=rows or range(NR)
        for i in rows:
            for j,x in enumerate([*SX,*[-x for x in SX]]):
                if (i,j) in skip or r.random()>density:continue
                k=int(r.integers(0,len(names)));k=(k+1)%len(names) if k==k0 else k;k0=k;s.pas[i,j]=inst('pas%d_%d'%(i,j),M[names[k]],(x+SEAT[0],i*PITCH+SEAT[1],SEAT[2]),r.uniform(-.12,.12),r.uniform(.96,1.03))
        return s
    def set(s,k,front=0.,mood=.0,red=0.,kk=None):
        """k: main lights 0..1; kk: list of values per strip; red: alarm light"""
        b=lerp(.20,.55,k);s.bg.inputs[1].default_value=float(b);hue=lerp(V3(.42,.58,1.),V3(1,1,1),k);s.hs.inputs['Saturation'].default_value=.35;s.hs.inputs['Value'].default_value=1.
        for l in s.L:l.data.energy=float(lerp(2600,9500,k));l.data.color=tuple(lerp(lerp(V3(.35,.52,1.),V3(1,.96,.90),k),V3(1,.10,.05),red))
        s.front.data.energy=float(lerp(1500,4200,k));s.front.data.color=tuple(lerp(V3(.5,.65,1.),V3(1,.97,.93),k));s.moon.data.energy=float(9000*(1-k))
        for i,m in enumerate(s.strip):q=k if kk is None else kk[i];tint(m,None,lerp(lerp(V3(.10,.22,.75),V3(1,.97,.92),q),V3(1,.06,.03),red),lerp(.35,2.6,q))
        tint(MC['ceil'],None,lerp(lerp(V3(.12,.25,.8),V3(1,.97,.93),k),V3(1,.08,.04),red),lerp(.05,.42,k))
        tint(MC['ptm'],None,None,lerp(1.5,.25,k));tint(MC['exb'],None,None,lerp(1.5,.8,k))
