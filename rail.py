"""A camera that never seems to stop: it whips to the next thing, settles, and creeps in while the words are said.
R=Rail([(t0,t1,(place,target),(place,target),{roll,roll2,lens,lens2}), ...]): creep from the first to the second view between t0 and t1; the time between two entries is the whip.
R(t) moves the camera and stores its path around this frame, so that edit.py can add true motion blur (BLUR in cues.py)."""
from kit import *
def _sph(d): r=np.linalg.norm(d);return V3(math.atan2(d[0],d[1]),math.asin(d[2]/r),math.log(r))
def _car(s): r=math.exp(s[2]);return r*V3(math.sin(s[0])*math.cos(s[1]),math.cos(s[0])*math.cos(s[1]),math.sin(s[1]))
def ease(u):                                            # quick start, soft landing
    u=min(max(u,0.),1.);v=u**.88;return v*v*v*(v*(6*v-15)+10)
class Rail:
    def __init__(s,st,shake=None,keep=1.):
        s.st=[(a,b,V3(*A[0]),V3(*A[1]),V3(*B[0]),V3(*B[1]),dict(roll=0.,lens=50.)|(o[0] if o else {})) for a,b,A,B,*o in st];s.shake=shake
        keep=keep if isinstance(keep,tuple) else (keep,keep)
        if min(keep)<1 and len(s.st)>1:                      # a shorter first and last swing, so that the subject never leaves the picture
            for i,j,k,kp in((0,1,2,keep[0]),(-1,-2,4,keep[1])):
                q=s.st[i]
                if q[1]-q[0]<.12:c=s.st[j][k+1];s.st[i]=(q[0],q[1],q[2],lerp(c,q[3],kp),q[4],lerp(c,q[5],kp),q[6])
    def view(s,t):
        """place, viewing vector, roll, lens at time t"""
        st=s.st;i=max([k for k,q in enumerate(st) if q[0]<=t] or [0]);a,b,A0,A1,B0,B1,o=st[i];r0,r1=o['roll'],o.get('roll2',o['roll']);l0,l1=o['lens'],o.get('lens2',o['lens'])
        if t<=b or i==len(st)-1:
            u=(t-a)/max(b-a,1e-6);p=lerp(A0,B0,u);d=lerp(A1,B1,u)-p;return p,d,r0+(r1-r0)*u,l0+(l1-l0)*u
        n=st[i+1];u=ease((t-b)/(n[0]-b));e=max(b-a,1e-6);f=max(n[1]-n[0],1e-6)
        p0=B0+(B0-A0)*(t-b)/e;p1=n[2]+(n[4]-n[2])*(t-n[0])/f                                  # both creeps keep going inside the whip, so there is no stop
        q0=_sph(B1+(B1-A1)*(t-b)/e-p0);q1=_sph(n[3]+(n[5]-n[3])*(t-n[0])/f-p1);q1[0]=q0[0]+(q1[0]-q0[0]+math.pi)%TAU-math.pi
        return lerp(p0,p1,u),_car(lerp(q0,q1,u)),r1+(n[6]['roll']-r1)*u,l1+(n[6]['lens']-l1)*u
    def mat(s,t):
        p,d,r,l=s.view(t);k=.0035*np.linalg.norm(d);p=p+k*V3(math.sin(1.1*t+1),math.sin(.8*t),.7*math.sin(1.4*t+2))
        if s.shake is not None:j=s.shake(t);p=p+V3(*j[:3]);r+=j[3]
        return Matrix.Translation(p)@Vector(d).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(r,4,'Z'),l,float(np.linalg.norm(d))
    def __call__(s,t,focus=None,fstop=2.8,frame=None):
        M,l,d=s.mat(t);CAM.matrix_world=M;c=CAM.data;c.lens=l;c.dof.use_dof=focus is not None
        if focus is not None:c.dof.focus_distance=(Vector(focus)-M.translation).length;c.dof.aperture_fstop=fstop
        P=[s.mat(t+k*.5/FPS) for k in(-1,-.5,0,.5,1)];json.dump(dict(m=[[list(map(float,r)) for r in q[0]] for q in P],l=[float(q[1]) for q in P],d=d),open(f'{OUTD}/c{round(t*FPS) if frame is None else frame:04d}.json','w'))
