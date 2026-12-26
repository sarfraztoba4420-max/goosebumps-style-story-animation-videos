"""Passengers for the plane reel, posed once and stored in lights/render/people.blend so that every shot can place many of them cheaply.
usage: python3 lights/bake.py K   (one person, 0..5; run them side by side), then: python3 lights/bake.py join"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from people import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'render')
DARK=(.24,.105,.055);TAN=(.58,.30,.17);PALE=(.82,.50,.38)
CAST=[dict(sex='male',shirt=(.10,.28,.55),haircol=(.05,.025,.012)),dict(sex='female',hair='flow',haircol=(.16,.06,.02),shirt=(.55,.07,.14),sleeve='long',tone=PALE),
      dict(sex='male',shirt=(.16,.36,.20),haircol=(.32,.30,.28),sleeve='long',tone=PALE),dict(sex='female',hair='bob',haircol=(.012,.008,.006),shirt=(.72,.70,.66),tone=DARK),
      dict(sex='male',shirt=(.62,.24,.07),haircol=(.010,.007,.006),tone=DARK,sleeve='long'),dict(sex='female',hair='bob',haircol=(.03,.014,.008),shirt=(.30,.16,.42),sleeve='long',tone=TAN)]
X=(1,0,0);Z=(0,0,1);Y=(0,1,0)
def sit(k=0.):
    """legs of a seated person; put the feet of the standing pose at z = SITZ"""
    P={}
    for sd,q in(('L',1),('R',-1)):P['upperleg01.'+sd]=[(X,-86),(Z,q*(5+3*k))];P['lowerleg01.'+sd]=(X,84)
    P['spine05']=(X,4);return P
SITZ=-3.05
def lap(p,x=0.,y=0.,z=0.):
    """hands resting on the thighs"""
    return {sd:dict(at=(x+q*1.15,y-3.6,z+6.75),x=(-q*.35,-1,-.12),z=(0,-.1,1),pole=(q,.6,-.4),curl=(.2,.25,.3,.3),thumb=(.2,.2)) for sd,q in(('L',1),('R',-1))}
def run_(a):
    """one moment of a running step (a: 0..1); returns bone turns, hands, height"""
    w=TAU*a;P={'spine05':(X,9),'neck01':(X,-6)};H={}
    for sd,q,f in(('L',1,0.),('R',-1,math.pi)):
        s=math.sin(w+f);c=math.cos(w+f);P['upperleg01.'+sd]=(X,-14-42*s);P['lowerleg01.'+sd]=(X,18+58*max(c,0)**1.0+22*max(s,0));P['foot.'+sd]=(X,-8+18*max(-s,0))
        H[sd]=dict(at=(q*1.9,-1.2+2.3*s,11.8+1.3*max(-s,0)),x=(-q*.25,-.75,.65),z=(q,0,.1),pole=(q*.5,1,-.6),curl=(.55,.6,.65,.7),thumb=(.4,.4))
    return P,H,.45*abs(math.sin(w))
def snapshot(p,name):
    """everything of a person as one mesh, in place"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();new=[]
    for o in [q[0] for q in p.parts]+[q[0] for q in p.rigid]:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);n=link(bpy.data.objects.new('t',me));new.append(n)
    with bpy.context.temp_override(active_object=new[0],selected_objects=new,selected_editable_objects=new):bpy.ops.object.join()
    new[0].name=name;new[0].data.name=name;new[0].data.use_fake_user=True;m=new[0].data;bpy.data.objects.remove(new[0]);return m
def one(k):
    c=CAST[k];p=Person('p%d'%k,sub=1,**c);M=[]
    for j in(0,1):
        g=[.0,.35][j]*(1 if k%2 else -1);P=sit(j);P['head']=[(Z,18*g/.35 if j else 4),(X,6-10*j)];p.act(P,(0,0,SITZ),0,lap(p),gaze=(g,-1,0));M.append(snapshot(p,'sit%d_%d'%(k,j)))
    P=sit();P['jaw']=(X,17);P['spine05']=(X,12)            # frightened: hands on the seat in front, mouth open
    H={sd:dict(at=(q*1.7,-4.3,10.6),x=(0,-.3,1),z=(0,1,.3),pole=(q,.6,-.7),curl=(.12,.12,.15,.2),spread=.7,thumb=(.1,.1)) for sd,q in(('L',1),('R',-1))};p.act(P,(0,0,SITZ),0,H,gaze=(.2,-1,0));M.append(snapshot(p,'scare%d'%k))
    for i in range(8):P,H,z=run_(i/8);P['jaw']=(X,9);p.act(P,(0,0,z),0,H);M.append(snapshot(p,'run%d_%d'%(k,i)))
    bpy.data.libraries.write(OUT+'/people%d.blend'%k,set(M),fake_user=True);print('stored',k,len(M))
if __name__=='__main__':one(int(sys.argv[1]))
