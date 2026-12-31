"""Vertical reel: why a tooth without its living core does not rot. Steps use the scenes of the lecture in root_canal/ with their own time and cameras; hook and ending are new. See kit.py for usage."""
import sys,os;H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_+'/..')
import importlib.util
sp=importlib.util.spec_from_file_location('lec',H_+'/../root_canal/anim.py');L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
import kit
from tooth import *
X_={};exec(open(H_+'/cues.py').read(),X_);CUT=X_['CUT'];LOOK=kit.look;L.look=lambda *a,**k:None;J0=L.Jaw
def dark(**k): world(top=(.020,.082,.092),low=(.002,.011,.014),k=.42,soft=.85)
L.dark=dark
def jaw(*a,**k): k.update(wide=False,lo=(-15.4,-21),hi=(15.4,9.6),h=.04);return J0(**k)
L.Jaw=jaw
def move(q,t,a,b,ta,tb,lens=50): i='ABCDEFGHIJKLMNOPQRS'.index(q);u=S(-.12,1.12,(t-CUT[i])/(CUT[i+1]-CUT[i]));LOOK(lerp(a,b,u),lerp(ta,tb,u),lens,t,.002)
# lecture shot, (reel time, lecture time) pairs, camera from, to, target from, to
P=dict(
 E=('D',((7.,13.45),(8.4,15.5)),(-9,-46,14),(-4,-40,4),(0,0,-1.5),(0,0,-3.6)),
 F=('K',((8.55,52.),(11.3,56.4)),(-3,-24,8.5),(.6,-17,6.5),(.6,0,3.6),(1.6,0,3.8)),
 G=('L',((11.5,56.7),(12.6,59.2),(15.4,61.5)),(3.,-24,6.5),(-.6,-15.5,3.),(1.2,0,2.6),(0,0,1.2)),
 H=('R',((15.45,94.05),(16.1,94.75),(16.65,100.4)),(-.5,-19,3),(-1.5,-24,1.),(0,0,.6),(0,0,-1.2)),
 I=('T',((16.65,102.7),(18.7,107.6)),(-2.5,-31,-4.),(1.4,-23,-9.),(0,0,-7.),(.2,0,-11.)),
 J=('W',((18.95,121.7),(20.1,124.2),(21.7,127.6)),(-14,-46,26),(-7,-39,31),(-.8,0,2.6),(0,0,2.4)),
 K=('X',((21.9,130.9),(23.7,136.9)),(-3,-34,11),(-1.6,-28,9.),(.2,0,3.4),(.1,0,1.4)),
 L=('Y',((23.75,138.3),(25.8,141.6),(27.65,145.3)),(-3.6,-38,5),(1.6,-33,.5),(0,0,-1.8),(0,0,-3.6)),
 M=('b',((27.65,156.2),(30.6,162.8)),(2.6,-37,4),(-1.8,-31,.5),(0,0,-2.4),(0,0,-3.4)),
 N=('d',((30.6,169.3),(32.75,174.6)),(-3,-38,5),(1.8,-31,1.),(0,0,-1.6),(0,0,-3.4)),
 O=('f',((32.8,183.45),(34.2,185.4),(34.75,186.)),(-15,-42,25),(-8,-33,17),(0,0,7.),(0,0,3.8)),
 R=('g',((40.45,192.5),(41.6,194.),(43.1,195.7)),(-4,-34,1),(-1.5,-22,-5),(0,0,-3.),(-.4,0,-6.2)))
def step(k):
    q,T,a,b,ta,tb=P[k];x,y=zip(*T)
    def build():
        f=L.SH_[q]()
        def fr(t): f(float(np.interp(t,x,y)));move(k,t,a,b,ta,tb)
        return fr
    return build
def redden(o):                                          # raw, wet red
    a=o.data.color_attributes[0].data;q=np.empty(len(a)*4,np.float32);a.foreach_get('color',q);q=q.reshape(-1,4);q[:,:3]=q[:,:3]**1.25*[.86,.42,.42];a.foreach_set('color',q.ravel())
def pull():                                             # the living core comes out
    dark();L.lamps(1.05,(0,0,-1));sh=L.molar('shell',L.SHELL(a=.58));sh.visible_shadow=False;m=mat('pulpm',rough=.25,coat=.8,sss=.2,emit=(1.,.03,.02),es=0.,attr=True);p=L.pulp3('pp',m,h=.075);redden(p);B=np.array([v.co[:] for v in p.data.vertices]);C=None
    st=mat('steelh',(.62,.64,.67),.20,metal=1.);z=np.linspace(-6,30,900);nd=tubes('br',[np.stack([.10*np.cos(z*5),.10*np.sin(z*5),z],-1)],[np.where(z<4,.13,.17)],st,10);hd=lathe('brh',[(0,16),(1.0,16),(1.15,16.3),(1.15,22),(.9,22.5),(0,22.5)],mat('brm',(.95,.62,.05),.35,coat=.6),40)
    def fr(t):
        b=L.beat(t,1.6);u=S(.25,2.2,t);up=17.5*u**1.35;w=np.clip((3.5-B[:,2])/17,0,1);lag=2.6*np.sin(np.pi*min(u*1.25,1))*w**1.4;Q=B.copy();Q[:,2]+=up-lag;Q[:,0]=B[:,0]*(1-.18*np.sin(np.pi*u)*(1-w))+.45*w*math.sin(7*t)*min(u*3,1);Q[:,1]=B[:,1]*(1-.18*np.sin(np.pi*u)*(1-w))
        mesh('pp',Q);tint(m,es=.05+.30*b);a=-.5+.22*t;M=Matrix.Rotation(a,4,'Z');sh.matrix_world=M;p.matrix_world=M
        for o in(nd,hd):o.matrix_world=Matrix.Translation((0,0,up))@Matrix.Rotation(a+2.5*u,4,'Z')
        move('A',t,(-6,-50,15),(-3,-46,10),(0,0,-1.6),(0,0,3.6))
    return fr
def whole(k):                                           # the empty tooth: B stays, C rots, D is clean again, P turns to glass and shows the filling
    def build():
        dark();L.lamps(1.05,(0,0,-3));m=mat('en',(.9,.88,.82),.16,coat=1.,sss=.2,attr=True,bump=.05,bscale=2.,bdist=.05);v,f=iso(tooth,(-6.5,-6.2,-14.8),(6.5,6.2,8.8),.10);e=.05;N=np.stack([tooth((v+d).T)-tooth((v-d).T) for d in np.eye(3)*e],-1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        C=mix(np.broadcast_to(V3(.88,.86,.79),v.shape),[.80,.62,.38],sm(.6,-.4,v[:,2]));n1=n3(v+30,.42,4,3);n2=n3(v+60,1.7,3,5);n1=(n1-n1.min())/np.ptp(n1);n2=(n2-n2.min())/np.ptp(n2);o=mesh('mol',v,f,m,C);last=[-1]
        if k=='P': sh=L.molar('shell',L.SHELL(a=.6));sh.visible_shadow=False;g=mat('pulpm',rough=.3,coat=.7,sss=.15,emit=(1.,.03,.02),es=.1,attr=True);p=L.pulp3('pp',g);redden(p)
        def fr(t):
            r=S(4.3,5.45,t) if k=='C' else 1-S(5.75,6.15,t) if k=='D' else 0.;M=Matrix.Rotation({'B':-.6+.30*(t-2.3),'C':0.+.18*(t-4.25),'D':.25+.25*(t-5.62),'P':-.5+.22*(t-34.75)}[k],4,'Z')
            if abs(r-last[0])>1e-4:
                q=np.clip((r*1.5-n1*.8-.12*n2)*2.4,0,1);D=mix(np.broadcast_to(V3(.40,.24,.07),v.shape),[.035,.022,.012],np.clip((n2-.32)*2.4,0,1));D=mix(D,[.20,.25,.08],np.clip((n1-.55)*2.5,0,.6));c=mix(C,[.72,.52,.22],np.clip(r*1.6,0,1)*.7);c=mix(c,D,q);pit=q*(.10+.95*np.clip((n2-.40)*2.2,0,1));mesh('mol',v-N*pit[:,None],col=c);last[0]=r
            o.matrix_world=M
            if k=='P':
                g_=S(36.3,37.1,t);tint(m,alpha=1-g_);show(g_<.999,o);show(g_>.001,sh);z_=S(37.35,38.0,t);show(g_>.001 and z_<.999,p);tint(g,alpha=1-z_,es=.1+1.2*math.sin(math.pi*z_));setalpha(sh.data.materials[0],.6*g_);sh.matrix_world=M;p.matrix_world=M;pin("fil",M@Vector((0,-1.6,1.0)))
            move(k,t,*dict(B=((-9,-47,13),(-5,-42,7),(0,0,-3.),(0,0,-3.)),C=((-3,-40,7),(1,-34,9),(0,0,-2.6),(0,0,-.6)),D=((2,-33,11),(0,-38,8),(0,0,-1.),(0,0,-2.6)),P=((7,-46,9),(1,-38,5),(0,0,-3.),(0,0,-3.2)))[k])
        return fr
    return build
def mineral():                                          # what is left is mostly mineral
    J=jaw()
    def fr(t): a=S(38.6,39.0,t)*(1-S(39.45,39.6,t));b=S(39.6,39.9,t);J.set(**L.DONE,fill=1.,ves=L.DV,crown=dict(),hl='enamel' if t<39.6 else 'dentin',hlk=.8*(a if t<39.6 else b));pin('enamel',(-3.9,-.05,5.2));pin('dentin',(-2.6,-.05,.6));move('Q',t,(-4,-31,8),(-2,-25,4),(0,0,1.8),(0,0,.4))
    return fr
def leak():                                             # bacteria get back in
    J=jaw();z=np.linspace(2.3,AD+.2,60);W=np.r_[[(2.95,8.6),(2.75,7.2),(2.45,5.2),(2.30,3.2)],np.c_[CD(z)+rcan(z,0)*.80*sm(2.4,1.,z)+.55*sm(1.,2.4,z),z]];d=np.r_[0,np.cumsum(np.hypot(*np.diff(W,axis=0).T))];d/=d[-1];r=np.random.default_rng(4);n=420;s0=r.uniform(0,1,n);j=r.normal(0,1,(n,2))*[.13,.12];B=Bugs(n,7,size=.13)
    gp=tubes('gap',[np.stack([np.interp(q:=np.linspace(0,1,160),d,W[:,0]),np.full(160,.02),np.interp(q,d,W[:,1])],-1)],[np.full(160,.14)],mat('gapm',(.07,.035,.015),.7),8);E=Bugs(150,9,'bugb',size=.13);a=r.uniform(0,TAU,150);k=np.sqrt(r.uniform(0,1,150))
    def fr(t):
        u=S(43.2,45.3,t);p=S(45.0,46.6,t);J.set(**L.DONE,fill=1.,pus=p*.95+1e-3 if p>0 else 0.,pus_m=0.,beat=L.beat(t),crown=dict(),ves=L.DV);s=s0*u*1.02;h=u*1.02
        B.set(np.c_[np.interp(s,d,W[:,0])+j[:,0],np.full(n,-.16),np.interp(s,d,W[:,1])+j[:,1]],np.clip(u*8,0,1),t,.05);c=(float(CD(AD)),AD-.6);E.set(np.c_[c[0]+1.9*k*np.cos(a)*p,np.full(150,-.42),c[1]+1.7*k*np.sin(a)*p],np.clip(p*3,0,1)+1e-4,t,.06);pin('bug',(float(np.interp(h*.5,d,W[:,0])),-.2,float(np.interp(h*.5,d,W[:,1]))))
        q=S(43.4,45.6,t);LOOK(lerp((4,-21,9),(-1.,-29,-6),q),lerp((1.6,0,5.2),(.8,0,-8.6),q),50,t,.002)
    return fr
B_=dict(A=pull,**{k:whole(k) for k in 'BCDP'},**{k:step(k) for k in P},Q=mineral,S=leak)
if __name__=='__main__':run({k:B_[k] for k in 'ABCDEFGHIJKLMNOPQRS'},CUT,view='AgX',look_='AgX - Medium High Contrast',exposure=.25,bounces=4)
