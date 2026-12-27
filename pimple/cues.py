CUT=[0,2.84,6.22,9.00,10.22,11.58,14.60,16.08,18.46,21.56,23.14,24.08]
BLUR=.42
ZOOMCUTS=[2.84,10.22,16.08]
SEAM=True
CAPS="You *really*|want to *pop* this.|But what happens|if you *don't?*|Under your *skin,*|one *pore*|is *blocked*|with *oil*|and *dead skin.*|*Bacteria*|grow in there,|so your body|sends in an *army.*|That *white* stuff|is your own|*white blood cells.*|*Squeeze* it,|and some can|burst *deeper,*|and the *fight*|gets *bigger.*|*Follow,*|because if you *wait,*|this happens.|*Clean-up* cells|*eat* the mess.|The *swelling*|goes *down.*|And *new skin*|closes *over.*|Most are *gone*|in about a *week.*|So, even if,"
HOOK="DON'T\nPOP IT?"
TAGS=[(-.5,2.20,HOOK,dict(size=128,y=300)),(4.24,5.0,'OIL',dict(size=190,y=250)),(5.34,6.0,'DEAD SKIN',dict(size=140,y=250)),(6.40,7.20,'BACTERIA',dict(size=140,y=250)),(12.66,13.30,'DEEPER!',dict(size=160,y=250)),(16.60,17.6,'MACROPHAGE',dict(size=118,y=250)),(20.1,21.2,'NEW SKIN',dict(size=140,y=250)),(21.72,22.12,'DAY 1',dict(size=170,y=250)),(22.20,22.56,'DAY 4',dict(size=170,y=250)),(22.64,23.02,'DAY 7',dict(size=170,y=250)),(23.86,25.3,HOOK,dict(size=128,y=300))]
CHIP=(14.66,15.20,15.96)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),W(.75,.45),('squish',1.2,.35),W(1.62,.5),('ding',2.36,.35),W(2.58,.65),
 W(3.86,.4),('squish',4.2,.45),('fizz',4.3,.16,dict(d=.8,rate=40,lo=250,hi=1100)),W(5.06,.4),('squish',5.35,.35),*[('pop',5.4+.09*i,.22,dict(f=240+15*i)) for i in range(6)],W(6.02,.55),
 *[('pop',6.3+.10*i,.26,dict(f=420+25*i)) for i in range(9)],W(7.24,.45),('rise',7.35,.24,dict(d=1.2,a=80,b=300)),*[('pop',7.9+.13*i,.26,dict(f=200+14*i)) for i in range(7)],('thump',8.4,.45),W(8.78,.6),
 ('squish',9.2,.35),('ding',9.35,.3),W(10.0,.65),('squish',10.3,.45),('hum',10.3,.12,dict(d=1.2,f=96)),W(11.36,.55),
 ('squish',11.75,.6),('rise',11.8,.25,dict(d=.8,a=90,b=380)),('boom',12.62,.75),('squish',12.62,.7),('splash',12.64,.3),W(13.28,.45),('thump',13.62,.45),('heart',13.7,.4),('heart',14.1,.35),W(14.38,.6),
 ('pop',14.68,.6),('tick',15.20,.5),('ding',15.22,.5),W(15.88,.65),
 *[('squish',a,.42) for a in(16.62,16.95,17.25,17.52,17.78,18.05)],*[('pop',a+.12,.35,dict(f=230)) for a in(16.62,16.95,17.25,17.52,17.78,18.05)],W(18.24,.6),
 ('zipp',18.6,.35,dict(d=.8)),('squish',18.7,.35),W(19.5,.45),*[('tick',19.8+.10*i,.18,dict(f=1100+40*i)) for i in range(11)],('ding',20.96,.4),W(21.34,.6),
 *[('tick',21.72+.155*i,.35) for i in range(7)],('ding',22.7,.5),W(22.92,.6),('pop',23.86,.35)]
DUCK=.75
