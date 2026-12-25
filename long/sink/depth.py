"""depth in feet at a time of the narration of long video 2 (for the water colours and the counter on screen)"""
import os,json,importlib
D=os.path.dirname(os.path.abspath(__file__))
def table():
    M=importlib.import_module('long.sink.story');W=json.load(open(D+'/words.json'));J=json.load(open(D+'/timeline.json'));S=J['sections'];T=[];cl=lambda w:w.lower().strip('.,?!')
    for sec,w,ft in M.DEPTH:
        i=[s[0] for s in S].index(sec);a=S[i][2];b=S[i+1][2] if i+1<len(S) else 1e9;T.append((next(q[0] for q in W if a-.01<=q[0]<b and cl(q[2])==w),ft))
    assert all(p[0]<q[0] and p[1]<q[1] for p,q in zip(T,T[1:])),T
    return T
def depth(t,T=[]):
    """the counter rests for a moment on every number that is spoken, then runs on to the next"""
    if not T:T+=table()
    if t<=T[0][0]:return T[0][1]
    for (a,x),(b,y) in zip(T,T[1:]):
        if t<b:
            h=min(1.6,(b-a)*.4);u=min(max((t-a-h)/max(b-.05-a-h,.1),0),1);u=u*u*(3-2*u);return x+(y-x)*u
    return T[-1][1]
