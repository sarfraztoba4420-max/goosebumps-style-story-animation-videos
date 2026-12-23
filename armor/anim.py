"""Reel: the dent in old armor. 1 unit = 10 cm. See kit.py for usage."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *;from props import *
CUT=[0,1.72,4.1,7.3,8.86,10.75,12.5,15.4,18.25,20.42,21.95,23.15,25.95]
ST=lambda:mat('steel',(.62,.64,.68),.25,metal=1.);WD=lambda:mat('wood_',(.30,.125,.04),.36,coat=.5,bump=.4,bscale=2.2);LEAD=lambda:mat('lead',(.34,.35,.38),.34,metal=.85,bump=.3,bscale=9)
BRASS=dict(col=(.90,.58,.20),trim=(.62,.64,.68));DX,DZ=.62,12.75
def ground(col=(.05,.40,.62),z=0.,r=.55): g=rbox('gnd',(600,600,1),.1,mat('gnd',col,r));put(g,(0,0,z-.5));return g
def stand(name='std'):
    """wooden post that carries the armor"""
    a=lathe(name+'p',[(0,0),(2.5,0),(2.6,.12),(2.5,.35),(1.0,.55),(.42,.9),(.34,2),(.34,14.2),(.62,14.5),(.72,15.0),(.62,15.6),(.35,15.95),(0,16.0)],WD(),48);b=rbox(name+'b',(3.0,.9,.7),.25,WD());put(b,(0,.1,14.2));return group(name,[a,b])
def lights(c=(0,-1,12.5),r=8.,e=1.):
    c=np.asarray(c,float);return [light(c+V3(-.75,-1.1,1.0)*r,c,e*r*r*11,r*.55),light(c+V3(1.1,-.7,.2)*r,c,e*r*r*3.2,r*.6,(1,.92,.84)),light(c+V3(.3,1.2,.9)*r,c,e*r*r*7,r*.5,(.75,.88,1))]
def gun(name='gun'):
    """short matchlock gun: barrel along +x, the grip at the origin"""
    b=lathe(name+'bar',[(0,-.4),(.20,-.4),(.20,2.),(.165,2.2),(.15,6.0),(.19,6.05),(.19,6.3),(.115,6.32),(.10,6.0),(0,5.6)],ST(),40);b.data.transform(Matrix.Rotation(math.pi/2,4,'Y'));b.data.transform(Matrix.Translation((0,0,.16)))
    L=[(-3.3,-1.15),(-3.42,-.2),(-3.3,.02),(-2.3,.02),(-1.2,.06),(-.5,.10),(5.2,.10),(5.45,-.02),(5.3,-.16),(1.6,-.30),(.6,-.42),(-.2,-.40),(-.9,-.42),(-2.0,-.80)];s=extrude(name+'st',[L],.42,WD(),.12,4);s.data.transform(Matrix.Rotation(math.pi/2,4,'X'));k=rbox(name+'lk',(1.5,.12,.42),.05,ST());put(k,(.1,-.25,-.08))
    t=np.linspace(0,1,24);h=tubes(name+'hk',[np.stack([.55-.75*np.sin(t*2.4),0*t-.30,.05+.85*t],1),np.stack([-.35+.0*t+.25*np.sin(t*3),0*t-.0,-.40-.48*t],1)],[np.full(24,.045),np.full(24,.04)],mat('brs',(.88,.60,.22),.25,metal=1.),8);return group(name,[b,s,k,h])
def shoulder_gun(p,g,loc,tgt,P=None,kick=0.,sd='R',down=0.,**kw):
    """a person aims a gun at tgt"""
    loc=np.asarray(loc,float);d0=nrm(np.asarray(tgt,float)-loc-V3(0,0,13.6));rz=math.atan2(d0[0],-d0[1]);s=nrm(np.cross(d0,[0,0,1]));at=loc+V3(0,0,13.75)+s*1.05+d0*2.6-d0*kick-V3(0,0,1.7)*down;d=nrm(np.asarray(tgt,float)-at+V3(0,0,1.2)*kick-V3(0,0,3.)*down);u=np.cross(s,d);place(g,at,d)
    H={'R':dict(at=at+d*-.45-u*.34+s*.16,x=-s*.72+u*.42+d*.55,z=s*.62-u*.70-d*.1,pole=s*1.0-u*.55,curl=(.35,.62,.66,.70),thumb=(.45,.35)),'L':dict(at=at+d*2.75-u*.50-s*.02,x=s*.80+d*.42+u*.10,z=-u,pole=-u*1.0-s*.35,curl=(.50,.52,.54,.56),thumb=(.2,.25))}
    P=dict(P or {});P.setdefault('head',[((0,1,0),-13*(1-down)),((1,0,0),4+6*down),((0,0,1),-5)]);P.setdefault('neck01',((0,1,0),-6*(1-down)));P.setdefault('spine02',((1,0,0),-3+3*kick*4));p.act(P,tuple(loc),rz,H,**kw);return at+d*6.3+u*.16,d
def armorer(name='arm'):
    p=Person(name,'male',shirt=(.70,.62,.48),pants=(.12,.08,.05),haircol=(.10,.045,.018),tone=(.74,.40,.27));p.tache((.09,.04,.015),.075);return p
def flash(name,c,d,age,s=1.):
    """muzzle flash"""
    k=max(0,1-age/.13) if age>=0 else 0;o=bpy.data.objects.get(name)
    if o is None:
        v,f=ico(5);g=np.random.default_rng(8);D=g.normal(size=(17,3))+V3(.55,0,0);D/=np.linalg.norm(D,axis=1)[:,None];D[0]=(1,0,0);am=g.uniform(.45,1.1,17);am[0]=2.0;cc=np.clip(v@D.T,-1,1);q=(am*np.exp(-(np.arccos(cc)/.24)**1.3)).max(1);v=v*(.42+q)[:,None];v[:,0]+=.35;rr=np.linalg.norm(v-V3(.35,0,0),axis=1);q=np.clip((rr-.35)/1.5,0,1);C=np.stack([np.interp(q,[0,.25,.6,1],[1.7,1.5,1.05,.75]),np.interp(q,[0,.25,.6,1],[1.35,.85,.30,.06]),np.interp(q,[0,.25,.6,1],[.55,.12,.01,.0]),np.interp(q,[0,.55,1],[1,.95,.25])],1);o=mesh(name,v,f,glow('fl',(1,1,1),1.,1.,attr=True),C);o.visible_shadow=False;v2=v*[.60,.55,.55];o2=mesh(name+'2',v2,f,glow('fl2',(1,.86,.42),2.2,.9,edge=.6));o2.visible_shadow=False
    o2=bpy.data.objects[name+'2'];show(k>.02,o,o2);place(o,c,d,0,s*(.6+.6*k**.5)+1e-3);place(o2,c,d,0,s*(.6+.5*k)+1e-3)
def A_():
    world();L=lights((0,-1.5,12.7),7,.9);cu=Cuirass();cu.set([(DX,DZ,.13,.21)]);stand();ground()
    def fr(t):
        u=S(-.35,1.9,t);q=lerp((-3.2,-16.5,13.6),(1.35,-5.1,13.15),u);look(q,lerp((0,-1.0,12.5),(DX-.05,-1.7,DZ),u),50,t,.004,roll=lerp(-.10,.06,u));aim(L[0],(lerp(-7,5,S(-.2,1.8,t)),-9,19.5),(0,-1,12.5))
    return fr
def B_():                                               # he shoots his own work
    world(top=(.26,.18,.11),low=(.07,.04,.02),k=.6);ground((.20,.13,.08));light((-8,-6,22),(0,-13,14),2600,6,(1,.88,.70));light((9,-9,17),(0,-13,14),1500,5,(1,.80,.6));light((-3,-22,20),(0,-13,15),1700,5,(.7,.82,1));light((-5,8,19),(0,0,13),1300,5,(.8,.9,1));light((0,-7,24),(0,0,13),900,5,(1,.9,.75))
    cu=Cuirass();bk=Cuirass('bk',back=True);st=stand();p=armorer();g=gun();pf=Puffs('sm',34,3,size=.75);sp=Sparks('sp',50,4,size=.05);F=light((0,-6,13.5),(0,-13,14),1,1.,(1,.62,.25),'POINT')
    def fr(t):
        k=max(t-2.90,0);on=t>=2.90;kick=.42*math.exp(-7*k)*on*(1-math.exp(-60*k)) if on else 0;dn=S(3.35,3.75,t);sh=.02*math.sin(21*t);m,d=shoulder_gun(p,g,(-.55,-13.6,0),(DX-.2,-1.6,DZ+sh),None,kick,down=dn*.55,gaze=(.10,-1,-.10+.0*dn));flash('mf',m,d,t-2.90,1.25);pf.set(m+d*.5,t-2.90,d*.9,1.0,1.5,1.3);w=.05*math.exp(-3.2*k)*math.sin(15*k)*on;M=Matrix.Translation((0,0,0))@Matrix.Rotation(-w*1.4,4,'X');cu.root.matrix_world=bk.root.matrix_world=st.matrix_world=M;cu.set([(DX,DZ,.13*on,.21)]);sp.set((DX,-2.0,DZ),(0,-1,.3),t-2.93,8,7,.45);F.data.energy=5200*max(0,1-k/.12)*on
        u=S(1.5,4.3,t);j=.16*math.exp(-9*k)*math.sin(58*t)*on;look(lerp((5.2,5.6,16.4),(3.6,3.6,15.3),u)+V3(j,0,j),lerp((-.1,-8,13.6),(-.2,-9,13.9),u),40,t,.004,roll=lerp(.05,-.03,u))
    return fr
def helmet(name,p,m,crest=None):
    """rounded helmet with a curved brim (morion); crest: material of a fluffy crest"""
    e=p.h.head['eye.L'];c=V3(0,e[1]+.72,e[2]+.38);a=np.linspace(0,math.pi/2,40);pr=[(1.80,.0),(1.84,.04),(1.80,.09)]+[(1.16*math.cos(q)**.8+.04,.12+1.22*math.sin(q)) for q in a[:-1]]+[(0,1.36)];o=lathe(name,pr,m,120);v=verts(o);th=np.arctan2(v[:,0],-v[:,1]);r=np.hypot(v[:,0],v[:,1]);br=sm(1.15,1.8,r);v[:,2]+=br*(.42*np.cos(2*th)+.05);v[:,0]*=1-.17*br*np.abs(np.sin(th))-.10;v[:,1]*=1.12;mesh(name,v+c);t=np.linspace(.16,math.pi*.84,50);k=np.sin(np.linspace(0,math.pi,50))**.6
    y=-1.32*np.cos(t);z=.16+1.42*np.sin(t);Q=np.stack([0*t,y,z],1)+c;f=tubes(name+'cr',[Q+V3(0,0,.02)+np.c_[0*t,-.16*np.cos(t),.16*np.sin(t)]*(1 if crest is None else 2.2)],[(.10 if crest is None else .36)*k+.01],crest or m,24)
    if crest is not None: v=verts(f);v+=V3(0,0,0)+.09*(np.random.default_rng(2).random((len(v),1))-.5)*nrm(V3(0,0,1));mesh(name+'cr',v)
    p.wear(o);p.wear(f);return o
def knight(name='kn',cu=None,helm=None,crest=None,**k):
    p=Person(name,'male',sleeve='long',**k);hm=helmet(name+'hm',p,helm or ST(),crest);return p
def lerp_warp(f,k):
    """k=1: thin trunk under the armor, k=0: normal trunk"""
    return lambda v:v+(f(v)-v)*k
def C_():                                               # nobody trusted armor anymore
    world();ground();light((-9,-15,25),(0,0,14),4600,7);light((11,-12,16),(0,0,13),1600,8,(1,.92,.84));light((3,12,24),(0,0,14),3200,7,(.8,.9,1));p=knight(shirt=(.30,.31,.33),pants=(.22,.05,.05));cu=Cuirass();bk=Cuirass('bk',back=True);G=[gun('g%d'%i) for i in range(3)];sl=p.slim()
    def fr(t):
        inn=[S(4.42+.13*i,4.85+.13*i,t) for i in range(3)];sh=S(5.40,5.6,t)*(1-S(6.0,6.2,t));sc=S(4.7,4.95,t);up=S(6.15,6.45,t);fl=max(t-6.62,0);wd=S(6.95,7.2,t)
        P={'head':[((0,0,1),sh*17*math.sin(20*(t-5.4))+8*sc*math.sin(7*t)*(1-sh)*(1-up)),((1,0,0),lerp(-3,17,up)-13*wd)],'spine01':((1,0,0),-3*sc*(1-wd)),'jaw':((1,0,0),9*S(4.75,4.95,t)*(1-S(5.2,5.4,t))+7*wd)};H={}
        for sd,sg in(('L',1),('R',-1)):
            a=V3(sg*2.75,-.3,8.9);b=V3(sg*3.1,-2.6,15.2);c=V3(sg*3.6,-2.2,12.9);q=lerp(lerp(a,b,sc*(1-up*.75)),c,wd);k=max(sc*(1-up*.75),wd);H[sd]=dict(at=q,x=lerp((-.05*sg,-.12,-1),lerp((.12*sg,-.25,1),(.62*sg,-.65,.25),wd),k),z=lerp((sg,-.25,0),lerp((0,1,.2),(0,.2,-1),wd),k),pole=(sg*.8,.6,-1),curl=(.14,.14,.16,.2),thumb=(.1,.1),spread=k*.7)
        ey=.55*math.sin(8*t)*sc*(1-up);p.act(P,(0,0,0),0,H,gaze=(ey,-1,-.05-.45*up*(1-wd)),warp=lerp_warp(sl,1-S(0,.25,fl)));w=8.*fl*fl;M=Matrix.Translation((.5*fl,-1.6*min(fl*3,1)*1.0-1.2*fl,-min(w+3*fl,10.6+0*w)))@Matrix.Translation((0,-1.5,12))@Matrix.Rotation(min(1.9*fl*2.2,1.45),4,'X')@Matrix.Translation((0,1.5,-12))
        if fl>0: h=min(3*fl+34*fl*fl,11.15);b=max(h-11.149,0);M=Matrix.Translation((.6*fl,-2.2*S(0,.35,fl)-.9*fl,-h+.0))@Matrix.Translation((0,-1.5,12))@Matrix.Rotation(lerp(0,1.52,S(0,.55,fl)),4,'X')@Matrix.Rotation(.10*math.sin(26*fl)*math.exp(-4*max(fl-.55,0))*(fl>.55),4,'Y')@Matrix.Translation((0,1.5,-12))
        cu.root.matrix_world=M if fl>0 else Matrix.Identity(4);f2=max(fl-.05,0);bk.root.matrix_world=Matrix.Translation((-.2*f2,2.6*S(0,.35,f2)+.7*f2,-min(2*f2+36*f2*f2,11.3)))@Matrix.Translation((0,1.3,12))@Matrix.Rotation(-1.52*S(0,.5,f2),4,'X')@Matrix.Translation((0,-1.3,-12))
        for i,(a,b) in enumerate((((-7.2,-7.4,14.2),(-.55,-1.6,13.6)),((7.4,-6.6,12.6),(.7,-1.5,12.6)),((1.7,-10.6,9.4),(.15,-1.7,12.0)))):
            a=V3(*a);d=nrm(V3(*b)-a);place(G[i],a-d*(9*(1-inn[i])+0.)+V3(0,0,.05*math.sin(9*t+i)),d)
        u=S(3.9,7.5,t);j=.10*math.exp(-9*max(t-7.0,0))*math.sin(60*t)*(t>7.0);look(lerp((-4,-27,15.5),(3,-29,14.0),u)+V3(j,0,j),lerp((0,0,14.2),(0,0,11.9),S(4.2,7.0,t)),46,t,.004,roll=lerp(-.05,.05,u))
    return fr
def tag(name,s,c):
    a=extrude(name,[[(-1.5,-.8),(1.5,-.8),(1.5,.8),(-1.2,.8),(-1.5,.5)]],.10,mat('card',(.86,.74,.50),.7),.03);b=text(name+'t',s,.62,.05,mat('ink',(.06,.03,.01),.7));b.location=(0,0,.08);r=group(name,[a,b]);r.matrix_world=Matrix.Translation(tuple(c))@Matrix.Rotation(math.pi/2,4,'X');return r
def D_():                                               # for sale, but first ...
    world();ground();lights((0,-1.5,12.7),8,.95);cu=Cuirass();bk=Cuirass('bk',back=True);stand();tg=tag('tg','FOR SALE',(0,-2.6,11.2));u_=np.linspace(0,1,20);st=tubes('string',[np.stack([.0+.55*np.sin(u_*math.pi)*.0+lerp(-.9,0,u_),-1.95-.45*u_,lerp(13.6,11.95,u_)-.2*np.sin(u_*math.pi)],1),np.stack([lerp(.9,0,u_),-1.95-.45*u_,lerp(13.6,11.95,u_)-.2*np.sin(u_*math.pi)],1)],[np.full(20,.03)]*2,mat('str',(.45,.30,.14),.9),6);g=gun()
    def fr(t):
        k=S(8.05,8.6,t);a=V3(lerp(9,3.3,k),lerp(-20,-10.2,k),lerp(11.5,12.6,k));d=nrm(V3(DX,-1.8,DZ)-a);place(g,a+V3(0,0,.05*math.sin(11*t)),d);w=.05*math.sin(5*t)+.10*math.exp(-3*(t-7.3))*math.sin(9*t);tg.matrix_world=Matrix.Translation((0,-2.45,12.0))@Matrix.Rotation(w,4,'Y')@Matrix.Translation((0,0,-.8))@Matrix.Rotation(math.pi/2,4,'X');u=S(7.1,9.0,t);look(lerp((-4.5,-17,14.4),(-7.5,-15,14.0),u),lerp((0,-1.2,12.4),(1.4,-4.5,12.5),u),48,t,.004,roll=lerp(.05,-.05,u))
    return fr
def bpos(t,t0=8.92,t1=10.24,a=(1.5,-10.5,12.78),b=(DX,-1.93,DZ)): return lerp(a,b,min(max((t-t0)/(t1-t0),0),1))
def E_():                                               # slow motion: the lead ball flies at the chest
    world(low=(.02,.22,.45));lights((0,-1.5,12.7),7,.85);light((4,-9,16),(1,-6,12.7),500,2.5);cu=Cuirass(nu=620,nv=620);bk=Cuirass('bk',back=True);stand();g=gun();bl=ball('bl',(0,0,0),.105,LEAD(),5,.12,3,4.);pf=Puffs('sm',26,5,size=.42);sp=Sparks('sp',90,7,size=.028,es=8);n=26;tr=Swarm('trail',n,glow('tr',(.95,.97,1),.9,.35,edge=1.4),sub=3);rg=[lathe('rg%d'%i,[(1+.045*math.cos(q),.045*math.sin(q)) for q in np.linspace(0,TAU,13)],glow('rg%d'%i,(.75,.92,1),1.2,.5),72) for i in range(4)];d=nrm(V3(DX,-1.93,DZ)-V3(1.5,-10.5,12.78))
    def fr(t):
        p=bpos(t);k=max(t-10.24,0);hit=t>=10.24;place(g,V3(1.5,-10.5,12.62)-d*6.3-d*.25*S(8.92,9.0,t),d);flash('mf',V3(1.5,-10.5,12.78),d,(t-8.90)*.45,.5);pf.set((1.5,-10.4,12.78),(t-8.92)*.7,d*1.0,.55,1.6,.25);bl.scale=(1,1-.0*k,1);q=S(10.24,10.30,t);M=Matrix.Translation(tuple(p-V3(0,.55,1.1)*(k*1.6)+V3(0,0,-3*k*k)))@Matrix.Rotation(9*t,4,(1,.3,.2));bl.matrix_world=M@Matrix.Diagonal((1+.35*q,1-.55*q,1+.35*q,1))
        s=np.arange(n)*.24+.18;C=p-d*s[:,None];ok=(np.linalg.norm(C-V3(1.5,-10.5,12.78),axis=1)<np.linalg.norm(p-V3(1.5,-10.5,12.78)))&(t>8.92)&(not hit);C=C+np.stack([.03*np.sin(s*9),0*s,.03*np.cos(s*8)],1);tr.set(C,np.where(ok,.095*np.exp(-s*.42)+.02,1e-5))
        for i,o in enumerate(rg):a=((t*2.2+i/4)%1);on=(t>9.0)&(not hit);place(o,p-d*(.10+a*1.1),d);o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Scale(.12+.30*a,4);setalpha(MC['rg%d'%i],.45*(1-a));show(on,o)
        cu.set([(DX,DZ,.13*S(10.22,10.30,t),.21)],ring=(DX,DZ,k) if hit else None);sp.set((DX,-2.0,DZ),(-.1,-1,.25),t-10.24,7.5,5,.5);f=S(8.86,10.35,t);j=.05*math.exp(-9*k)*math.sin(60*t)*hit;g1=S(8.95,9.75,t);g2=S(9.75,10.45,t);off=lerp(lerp((-2.7,-.5,.25),(-1.05,-2.5,.62),g1),(-2.35,-1.75,.55),g2);look(p+off+V3(j,0,j),p+lerp(lerp((0,-.45,.02),(.0,.40,-.02),g1),(-.05,.10,0),g2),lerp(38,46,g1),t,.004,roll=lerp(-.12,.10,f))
    return fr
def F_():                                               # it went through: junk
    world();ground();lights((0,-1.5,12.7),8,.95);cu=Cuirass();bk=Cuirass('bk',back=True);st=stand();bl=ball('bl',(0,0,0),.16,LEAD(),5,.12,3,4.);sp=Sparks('sp',60,9,size=.05,es=7);m=platemat('pl_pt',.24);pt=petals('pt',.24,.42,m);c,n_=cu.at(DX,DZ);R0=group('all',[pt])
    def fr(t):
        k=max(t-11.16,0);on=t>=11.16;y=lerp(-13,-1.9,min(max((t-10.75)/.41,0),1)) if not on else -1.9+9*k;put(bl,(DX+.0,y,DZ));show(y<1.0,bl);cu.set((),(DX,DZ,.24*min(1,k/.05),.10,1) if on else None);show(on,pt);pt.matrix_world=Matrix.Translation(tuple(c-n_*.05))
        f=max(t-11.98,0);w=.06*math.exp(-5*k)*math.sin(24*k)*on;h=0 if f<=0 else min(2*f+30*f*f,0);T=Matrix.Rotation(-w-1.35*S(0,.5,f),4,'X');cu.root.matrix_world=T;bk.root.matrix_world=T;st.matrix_world=T;pt.matrix_world=T@pt.matrix_world;sp.set((DX,-2.05,DZ),(-.1,-1,.3),t-11.16,9,7,.45)
        z=spring(11.96,t,.32,17);u=S(10.6,12.7,t);j=.13*math.exp(-9*k)*math.sin(60*t)*on+.2*math.exp(-9*max(t-11.96,0))*math.sin(58*t)*(t>11.96);cam=lerp((-3.4,-12.5,13.7),(-1.6,-15.5,14.2),u);cross('x',lerp(cam,(0,-1.2,12.3),.62),.50,z if t>11.96 else 0);look(cam+V3(j,0,j),lerp((.3,-1.4,12.7),(0,-1.2,12.3),u),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
def G_():                                               # only a dent: proof
    world();ground();L=lights((0,-1.5,12.7),8,.95);cu=Cuirass(nu=620,nv=620);bk=Cuirass('bk',back=True);stand();bl=ball('bl',(0,0,0),.15,LEAD(),5,.12,3,4.);sp=Sparks('sp',70,11,size=.045,es=7);c,n_=cu.at(DX,DZ);G=mat('gring',(1.,.66,.12),.18,metal=.9,emit=(1,.55,.05),es=.5);rg=lathe('rgo',[(.62+.055*math.cos(q),.055*math.sin(q)) for q in np.linspace(0,TAU,17)],G,96)
    def fr(t):
        k=max(t-12.92,0);on=t>=12.92;q=S(12.92,12.97,t);y=lerp(-11,-2.02,min(max((t-12.5)/.42,0),1));P=V3(DX,y,DZ)+(V3(-.25*k,-1.9*k,1.2*k-9*k*k) if on else 0);bl.matrix_world=Matrix.Translation(tuple(P))@Matrix.Rotation(9*k,4,(1,.2,.4))@Matrix.Diagonal((1+.5*q,1-.62*q,1+.5*q,1));cu.set([(DX,DZ,.15*S(12.90,12.98,t),.23)],ring=(DX,DZ,k) if on and k<.8 else None);sp.set((DX,-2.1,DZ),(-.1,-1,.3),t-12.92,8,7,.45)
        z=spring(14.70,t,.35,15);show(t>14.70,rg);d=nrm(n_);place(rg,c+n_*.16,d);rg.matrix_world=rg.matrix_world@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Scale(max(z*(1+.05*math.sin(9*t))+1.6*(1-min(z,1)),1e-3),4);aim(L[0],(lerp(-6,6,S(13.2,15.2,t)),-10,19),(0,-1,12.5));u=S(12.3,14.2,t);v=S(14.0,15.5,t);j=.10*math.exp(-9*k)*math.sin(60*t)*on;look(lerp(lerp((-3.6,-13.5,13.8),(2.6,-7.6,13.5),u),(.2,-5.4,13.2),v)+V3(j,0,j),lerp((.2,-1.4,12.7),(DX,-1.8,DZ+.05),u),50,t,.004,roll=lerp(-.06,.05,u))
    return fr
def H_():                                               # BULLET + PROOF
    world();lights((0,0,0),15,.9);m=mat('let',(.66,.68,.72),.22,metal=1.);A=[];x=0
    def word(w,z,sz,nm):
        F=[];X=[]
        for i,c in enumerate(w): o=text(nm+str(i),c,sz,1.1,m,.10);v=verts(o);F.append(o);X.append((v[:,0].min(),v[:,0].max()))
        W=[b-a for a,b in X];g=.32;tot=sum(W)+g*(len(w)-1);q=-tot/2;R=[]
        for o,(a,b) in zip(F,X):R.append((o,q-a,z));q+=b-a+g
        return R
    U=word('BULLET',1.75,3.05,'u');D=word('PROOF',-1.75,3.55,'d');bl=ball('bl',(0,0,0),.36,LEAD(),5,.12,3,4.);sp=Sparks('sp',90,12,size=.12,es=7);s2=Sparks('s2',90,13,size=.12,es=7)
    def fr(t):
        g=S(17.10,17.42,t)
        for i,(o,x,z) in enumerate(U): k=spring(15.62+.13*i,t,.4,13);put(o,(x-3.2*0*(1-g),-.3*(1-min(k,1)),z+.9*(1-g)+.10*math.sin(3*t+i)*(1-g)),(math.pi/2+1.6*(1-k),0,.25*(1-min(k,1))),max(min(k,1.15),1e-3));show(k>.01,o)
        for i,(o,x,z) in enumerate(D): k=spring(16.32+.12*i,t,.4,13);put(o,(x,-.3*(1-min(k,1)),z-.9*(1-g)+.10*math.sin(3*t+i+3)*(1-g)),(math.pi/2-1.6*(1-k),0,0),max(min(k,1.15),1e-3));show(k>.01,o)
        h=17.62;q=t-h;P=V3(2.2,-1.05,-1.2)+(V3(3,-15,3)*(-q)/.34 if q<0 else V3(-6*q,-17*q,9*q-10*q*q));put(bl,P,(7*t,5*t,0));show(t>17.28,bl);sp.set((0,-.8,0),(0,-1,.2),t-17.40,16,9,.5);s2.set((2.2,-.9,-1.2),(-.2,-1,.4),q,18,12,.5);w=.05*math.exp(-6*max(q,0))*math.sin(40*q)*(q>0)
        u=S(15.2,18.5,t);j=.35*(math.exp(-9*max(t-17.4,0))*(t>17.4)+math.exp(-9*max(q,0))*(q>0))*math.sin(60*t);look(lerp((-7,-29.5,5),(4.5,-26.5,-1.5),u)+V3(j,0,j),(0,0,0),50,t,.004,roll=lerp(-.07,.05,u)+w*.4)
    return fr
def field():
    """smoky evening battlefield"""
    world(top=(.98,.62,.34),low=(.30,.17,.17),hdri='studio',k=.55,cy=.52,soft=.75);X,Y=np.meshgrid(np.linspace(-90,90,260),np.linspace(-40,150,260),indexing='ij');h=1.4*(fbm(X*.08+20,Y*.08+20,3)-.5)*sm(4,14,np.hypot(X,Y))+.25*(fbm(X*.7+9,Y*.7+9,5)-.5);C=mix(np.broadcast_to(V3(.20,.17,.06),X.shape+(3,)),[.10,.065,.035],fbm(X*.25+40,Y*.25+40,7));mesh('fld',np.stack([X,Y,h-.1],-1),gridfaces(260,260),mat('fld',rough=.9,attr=True),C)
    light((-24,34,34),(0,0,12),30000,14,(1,.58,.28));light((-10,-18,24),(0,0,13),4200,7,(1,.86,.72));light((14,-14,13),(0,0,13),1500,9,(.75,.82,1));X,Z=np.meshgrid(np.linspace(-120,120,300),np.linspace(-6,130,240),indexing='ij');h=np.clip(Z/75,0,1);C=mix(mix(np.broadcast_to(V3(1.05,.60,.28),X.shape+(3,)),[.80,.40,.26],h**.6),[.42,.24,.26],sm(.55,1,h));w=fbm(X*.030+30,Z*.040-.25*np.abs(X)*.02+40,3);p=sm(.44,.66,w)*sm(80,12,Z);C=mix(C,[.36,.22,.19],p*.72);b=sm(.50,.72,fbm(X*.05+70,Z*.05+20,6))*sm(60,5,Z);C=mix(C,[1.0,.66,.42],b*.45);o=mesh('bg',np.stack([X,0*X,Z],-1),gridfaces(300,240),glow('bgm',(1,1,1),.85,1.,attr=True),np.concatenate([C,np.ones(X.shape+(1,))],-1));o.visible_shadow=False;put(o,(0,120,0));return o
def I_():                                               # Waterloo
    q=field();p=knight(shirt=(.80,.79,.76),pants=(.78,.77,.74),helm=mat('brh',(.90,.58,.20),.22,metal=1.),crest=mat('plume',(.62,.02,.02),.85,bump=1.,bscale=14,bdist=.12));p.tache((.08,.035,.012),.07);cu=Cuirass(**BRASS);bk=Cuirass('bk',back=True,**BRASS);bl=extrude('sab',[[(0,-.10),(2,-.13),(5,-.02),(7.4,.42),(8.1,.72),(7.3,.62),(5,.24),(2,.13),(0,.10)]],.05,ST(),.02);gd=tubes('sabg',[np.stack([-.2-1.2*np.linspace(0,1,24),0*np.linspace(0,1,24),0*np.linspace(0,1,24)],1),np.stack([-.1-1.1*np.linspace(0,1,24),0*np.linspace(0,1,24),-.62*np.sin(np.linspace(0,math.pi,24))],1)],[np.full(24,.13),np.full(24,.06)],mat('brh'),10);sa=group('sabre',[bl,gd]);sl=p.slim()
    def fr(t):
        q.location.x=.7*t;b=.10*math.sin(2.1*t);a=V3(-3.3,-2.3,12.0+.10*math.sin(2.1*t));P={'head':[((0,0,1),lerp(-14,10,S(18.4,19.9,t))),((1,0,0),-4)],'spine02':((1,0,0),-3)};H={'R':dict(at=a,x=(.75,-.55,.12),z=(-.45,-.65,.35),pole=(-1,.35,-.6),curl=(.72,.74,.76,.78),thumb=(.7,.5))};p.act(P,(0,0,0),.0,H,gaze=(lerp(-.25,.15,S(18.4,19.9,t)),-1,.02),warp=sl);d=nrm(V3(-.10,-.16,1));place(sa,a+V3(.10,-.18,.55),d,0,1.,(0,-1,.0));show(True);u=S(18.0,20.6,t);look(lerp((-6.5,-25,13.0),(2.2,-13.5,13.6),u),lerp((-.3,0,13.4),(.2,-1,13.3),u),46,t,.004,roll=lerp(-.05,.05,u))
    return fr
def cannon():
    BZ=mat('bronze',(.62,.36,.12),.30,metal=1.);b=lathe('cbar',[(0,-3.6),(.28,-3.5),(.34,-3.2),(.2,-2.95),(1.0,-2.8),(1.10,-2.5),(1.0,-2.3),(.96,-.5),(1.02,-.4),(1.02,-.2),(.88,-.1),(.78,4.2),(.84,4.4),(1.0,4.8),(1.0,5.1),(.86,5.15),(.60,5.1),(.58,3.6),(0,3.4)],BZ,72);b.data.transform(Matrix.Rotation(math.pi/2,4,'Y'));P=[b]
    for s in(-1,1):
        w=lathe('whl%d'%s,[(2.75,-.22),(3.1,-.22),(3.15,-.1),(3.15,.1),(3.1,.22),(2.75,.22),(2.75,-.22)],WD(),64);w.data.transform(Matrix.Translation((-.6,s*2.1,-1.0))@Matrix.Rotation(math.pi/2,4,'X'));hb=lathe('hub%d'%s,[(0,-.5),(.5,-.45),(.55,0),(.5,.45),(0,.5)],WD(),32);hb.data.transform(Matrix.Translation((-.6,s*2.1,-1.0))@Matrix.Rotation(math.pi/2,4,'X'));a=np.linspace(0,TAU,10,endpoint=False);u=np.linspace(0,1,4);sp=tubes('spk%d'%s,[np.stack([-.6+np.cos(q)*(.4+2.45*u),np.full(4,s*2.1),-1.0+np.sin(q)*(.4+2.45*u)],1) for q in a],[np.full(4,.15)]*10,WD(),8);P+=[w,hb,sp]
    ax=rbox('axl',(.6,4.6,.6),.1,WD());put(ax,(-.6,0,-1.0));tr=rbox('trl',(8.6,1.3,.7),.12,WD());put(tr,(-4.2,0,-1.9),(0,-.20,0));return group('cannon',P+[ax,tr])
def J_():                                               # something it could not stop
    q=field();c=cannon();pf=Puffs('sm',60,3,smoke('smc',(.50,.42,.37),.92,.8,.10),2.0);bl=ball('cb',(0,0,0),.56,mat('iron',(.07,.07,.08),.42,metal=.7,bump=.5,bscale=6,bdist=.04),5,.05,3,3.);F=light((0,20,8),(0,0,6),1,2.,(1,.6,.25),'POINT')
    def fr(t):
        q.location.x=.7*t;f0=21.18;k=max(t-f0,0);on=t>=f0;rec=1.6*(1-math.exp(-7*k))*math.exp(-1.2*k);o=V3(0,18+rec,4.35);d=nrm(V3(.0,-1,.035));place(c,o,d);m=o+d*5.2;flash('mf',m,d,(t-f0)*.55,2.6);pf.set(m+d*1.2,(t-f0)*.8,d*5.5,3.6,2.2,.6);F.location=tuple(m+d*2);F.data.energy=60000*max(0,1-k/.16)*on;s=max(t-(f0+.10),0);u=S(20.2,22.1,t);cam=lerp((4.2,-6.5,3.4),(.9,-3.4,5.4),u);y=(k/.70)**1.0;P=lerp(m,cam+V3(-.25,1.9,-.10),min(y,1));put(bl,P,(6*t,2*t,0));show(on and k>.02,bl);j=.22*math.exp(-6*k)*math.sin(56*t)*on;look(cam+V3(j,0,j),lerp((0,18,4.4),(0,15,5.0),u),38,t,.005,roll=lerp(.07,-.04,u))
    return fr
def K_():                                               # the cannonball
    world(top=(.98,.62,.34),low=(.30,.17,.17),k=.7);lights((0,0,12.7),8,1.0);m1=platemat('pl_p1',.22);cu=Cuirass(**BRASS);bk=Cuirass('bk',back=True,**BRASS);HX,HZ=-.72,12.9;c,n_=cu.at(HX,HZ);c2,n2=bk.at(HX,HZ+.05);bl=ball('cb',(0,0,0),.60,mat('iron',(.07,.07,.08),.42,metal=.7,bump=.5,bscale=6,bdist=.04),5,.05,3,3.);p1=petals('p1',.66,.50,m1,3,1.,(.90,.58,.20));p2=petals('p2',.72,.62,m1,5,1.,(.90,.58,.20));sp=Sparks('sp',120,14,size=.085,es=8);s2=Sparks('s2',120,15,size=.085,es=8);g=np.random.default_rng(3);n=26;sv,sf=ico(1);sh=Swarm('shard',n,mat('brs2',(.90,.58,.20),.25,metal=1.),sv*[1,.7,.12],sf);sd=g.normal(size=(n,3))*V3(1,.4,1)+V3(0,1.3,.2);sr=g.normal(size=(n,3));sz=g.uniform(.05,.17,n)
    def fr(t):
        T1=22.30;y=lerp(-13,-2.4,min(max((t-21.95)/(T1-21.95),0),1)) if t<T1 else -2.4+5.4*(t-T1);put(bl,(HX,y,HZ),(5*t,0,0));a=np.clip((y+.60-(-1.85))/.6,0,1);b=np.clip((y+.60-1.35)/.6,0,1);cu.set((),(HX,HZ,.66*a,.16,1) if a>0 else None);bk.set((),(HX,HZ+.05,.72*b,.16,-1) if b>0 else None);show(a>.6,p1);show(b>.6,p2);p1.matrix_world=Matrix.Translation(tuple(c+V3(0,.08,0)))@Matrix.Scale(max(a,1e-3),4);p2.matrix_world=Matrix.Translation(tuple(c2+V3(0,-.02,0)))@Matrix.Scale(max(b,1e-3),4);k=max(t-T1,0);tb=T1+(1.35-.60+2.4)/5.4;kb=max(t-tb,0);w=.10*(1-math.exp(-8*k))*math.exp(-2*k);R=Matrix.Rotation(-w,4,'X');sp.set((HX,-2.1,HZ),(0,-1,.2),(t-T1)*.6,10,4,.5);s2.set((HX,1.7,HZ),(0,1,.2),(t-tb)*.6,10,4,.5);C=V3(HX,1.6,HZ)+sd*(4.5*kb)+V3(0,0,-3*kb*kb);M=np.array([np.array(Matrix.Rotation(7*kb+i,3,Vector(sr[i]).normalized())) for i in range(n)]);sh.set(C,sz*(kb>0)+1e-5,M)
        u=S(21.8,23.3,t);j=.14*(math.exp(-7*k)*(k>0)+math.exp(-7*kb)*(kb>0))*math.sin(58*t);look(lerp((-8.6,-7.6,14.0),(-8.4,5.4,14.4),u)+V3(j,0,j),lerp((-.3,-.8,12.8),(-.2,.6,12.8),u),42,t,.004,roll=lerp(-.08,.08,u))
    return fr
def eiffel(name='eif',H_=10.,m=None):
    z=np.linspace(0,1,60);w=np.interp(z,[0,.08,.18,.28,.35,.5,.65,.8,.92,1],[1,.80,.61,.45,.37,.235,.145,.08,.045,.02])*H_*.20;P=[];R=[];lw=np.interp(z,[0,.18,.35,.6,1],[.42,.34,.40,.9,1.])
    for a,b in((1,1),(1,-1),(-1,1),(-1,-1)):
        for i,j in((1,1),(1,0),(0,1),(0,0)):P.append(np.stack([a*w*(1-lw*(1-i)*1.),b*w*(1-lw*(1-j)*1.),z*H_],1));R.append(np.interp(z,[0,1],[.075,.03])*H_/10)
    def br(p,q,r=.035): P.append(np.linspace(p,q,60));R.append(np.full(60,r*H_/10))
    zz=np.r_[np.linspace(0,.18,6),np.linspace(.20,.35,6),np.linspace(.38,.92,17)]
    for k in range(len(zz)-1):
        z0,z1=zz[k],zz[k+1];w0,w1=np.interp([z0,z1],z,w);l0,l1=np.interp([z0,z1],z,lw)
        for a,b in((1,1),(1,-1),(-1,1),(-1,-1)):
            for ax in(0,1):
                f=lambda ww,l,i,zq:(V3(a*ww*(1-l*i),b*ww,zq*H_) if ax==0 else V3(a*ww,b*ww*(1-l*i),zq*H_));br(f(w0,l0,0,z0),f(w1,l1,1,z1));br(f(w0,l0,1,z0),f(w1,l1,0,z1))
    a=np.linspace(0,math.pi,60);W=np.interp(.02,z,w)*.62
    for s in(-1,1):P.append(np.stack([W*np.cos(a),0*a+s*np.interp(.10,z,w),(.03+.135*np.sin(a))*H_],1));R.append(np.full(60,.07*H_/10));P.append(np.stack([0*a+s*np.interp(.10,z,w),W*np.cos(a),(.03+.135*np.sin(a))*H_],1));R.append(np.full(60,.07*H_/10))
    m=m or mat('eif',(.20,.115,.06),.5,metal=.3);o=tubes(name,P,R,m,6);Q=[o]
    for zq,sc,h in((.18,1.16,.025),(.35,1.22,.022),(.92,2.2,.014)): q=np.interp(zq,z,w)*2*sc;b=rbox(name+str(zq),(q,q,h*H_),.02,m);put(b,(0,0,zq*H_));Q.append(b)
    return group(name+'g',Q)
def L_():                                               # Paris
    world(top=(1.0,.60,.42),low=(.30,.20,.42),k=.5,cx=.5,cy=.45,soft=.8);cu=Cuirass(**BRASS);bk=Cuirass('bk',back=True,**BRASS);HX,HZ=-.72,12.9;cu.set((),(HX,HZ,.66,.16,1));bk.set((),(HX,HZ+.05,.72,.16,-1));m1=platemat('pl_p1',.22);c,_=cu.at(HX,HZ);c2,_=bk.at(HX,HZ+.05);p1=petals('p1',.66,.50,m1,3,1.,(.90,.58,.20));p1.matrix_world=Matrix.Translation(tuple(c+V3(0,.08,0)));p2=petals('p2',.72,.62,m1,5,1.,(.90,.58,.20));p2.matrix_world=Matrix.Translation(tuple(c2));post=lathe('pst',[(0,0),(.22,0),(.22,2.3),(0,2.3)],ST(),24);put(post,(0,0,8));pd=lathe('ped',[(0,8.1),(3.2,8.1),(3.3,8.0),(3.3,7.7),(3.0,7.5),(3.0,-3),(0,-3)],mat('marble',(.78,.77,.76),.2,coat=.7));pq=rbox('plq',(3.6,.15,1.0),.06,mat('gold',(.95,.62,.16),.38,metal=.85));put(pq,(0,-3.02,6.7));T=text('pt','WATERLOO  1815',.40,.05,mat('ink3',(.012,.010,.008),.7));put(T,(0,-3.12,6.7),(math.pi/2,0,0))
    W=mat('wall_l',(.24,.045,.06),.7);wy=16.;x0,x1,z0,z1=-6.3,5.0,8.2,24.
    for i,(a,b,cc,d) in enumerate(((-60,x0,-10,60),(x1,60,-10,60),(x0,x1,-10,z0),(x0,x1,z1,60))):o=rbox('w%d'%i,(b-a,.8,d-cc),.02,W);put(o,((a+b)/2,wy,(cc+d)/2))
    fm=mat('wfr',(.80,.74,.62),.35,coat=.4)
    for i,(cx,cz,w,h) in enumerate(((x0,(z0+z1)/2,.5,z1-z0+.5),(x1,(z0+z1)/2,.5,z1-z0+.5),((x0+x1)/2,z0,x1-x0+.5,.6),((x0+x1)/2,z1,x1-x0+.5,.6),((x0+x1)/2-2.6,(z0+z1)/2,.18,z1-z0),((x0+x1)/2+2.6,(z0+z1)/2,.18,z1-z0),((x0+x1)/2,17.2,x1-x0,.18))):o=rbox('f%d'%i,(w,1.1,h),.08,fm);put(o,(cx,wy-.1,cz))
    ef=eiffel(H_=34);ef.matrix_world=Matrix.Translation((-2.2,120,-1.0))@Matrix.Rotation(.35,4,'Z');X,Y=np.meshgrid(np.linspace(-120,120,60),np.linspace(20,200,60),indexing='ij');mesh('city',np.stack([X,Y,0*X-1],-1),gridfaces(60,60),mat('cty',(.16,.22,.12),.9));g=np.random.default_rng(3);bx=[]
    for i in range(60):
        w,h=g.uniform(3,8),g.uniform(3,8.5);o=rbox('b%d'%i,(w,5,h),.1,mat('bld%d'%(i%3),[(.72,.60,.48),(.66,.52,.42),(.78,.68,.56)][i%3],.7));put(o,(g.uniform(-70,70),g.uniform(62,104),h/2-1));
    light((-9,-12,24),(0,0,12.7),3600,4,(1,.93,.82));light((9,-9,17),(0,0,12.5),1300,6,(1,.8,.66));light((0,10,22),(0,0,12.7),2600,5,(1,.72,.52));light((-30,70,60),(-2,120,14),90000,30,(1,.62,.36));fl=rbox('flr',(200,60,1),.1,mat('flr',(.16,.075,.035),.25,coat=.8));put(fl,(0,-13,-3.5))
    def fr(t):
        u=S(23.0,25.7,t);v=u**1.35;hc=(c+c2)/2;look(lerp((5.0,-24.5,14.2),(HX+.03,-3.35,HZ-.02),v),lerp((.0,0,12.4),(HX-.35,8,HZ+.45),S(23.2,25.2,t)),lerp(44,34,v),t,.002,roll=lerp(.05,0,u))
    return fr
if __name__=='__main__':
    import follow;Z_=lambda:follow.ending(25.95,28.01,30.55,follow.bullet)
    run({**dict(A=A_,B=B_,C=C_,D=D_,E=E_,F=F_,G=G_,H=H_,I=I_,J=J_,K=K_,L=L_),'Z':Z_},CUT+[30.55],exposure=-.05)
