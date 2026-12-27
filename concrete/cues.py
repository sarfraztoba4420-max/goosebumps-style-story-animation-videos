CUT=[0,3.26,4.80,6.88,8.54,9.66,13.80,15.56,18.74,21.94,22.63]
BLUR=.42
ZOOMCUTS=[4.80,15.56]
SEAM=True
CAPS="This *concrete*|is only *hours* old,|and they're already|*cutting* it.|They're not|fixing a *mistake.*|As concrete *dries,*|it *shrinks.*|But the *ground*|*holds on* to it.|So it *pulls*|itself *apart,*|and *cracks*|wherever it *wants.*|*Follow,*|because you *can't*|*stop* that crack.|You can only|tell it *where*|to go.|*One cut,*|a *quarter*|of the way down,|makes the|*weakest line.*|So the *crack*|forms *right there,*|*hidden*|at the bottom|of the *groove.*|That's why,"
HOOK="WHY CUT\nIT?"
TAGS=[(-.5,2.60,HOOK,dict(size=150,y=300)),(6.06,6.72,'SHRINKS',dict(size=160,y=250)),(7.28,8.30,'STUCK',dict(size=180,y=250)),(9.86,10.62,'RANDOM CRACK',dict(size=112,y=250)),(16.62,17.36,'1/4 DEEP',dict(size=160,y=250)),(17.74,18.45,'WEAK LINE',dict(size=140,y=250)),(20.42,21.05,'HIDDEN',dict(size=170,y=250)),(22.40,23.6,HOOK,dict(size=150,y=300))]
CHIP=(11.66,12.20,12.96)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),('motor',.0,.26,dict(d=4.6)),('scrape',.1,.22,dict(d=3.0)),W(1.12,.5),W(2.18,.5),W(3.06,.6),('ding',3.75,.3),W(4.62,.65),
 ('fizz',4.9,.18,dict(d=1.2,rate=40,lo=250,hi=1100)),W(5.90,.4),('pop',5.92,.4),('scrape',6.0,.4,dict(d=.6)),('thump',6.55,.5),W(6.70,.6),
 ('pop',7.08,.45),('pop',7.42,.45),*[('thump',7.55+.21*i,.28) for i in range(4)],('rise',7.5,.28,dict(d=1.1,a=70,b=260)),W(8.36,.6),
 ('crack',8.82,.85),('boom',8.84,.6),('crack',9.02,.5),W(9.48,.55),*[('crack',9.8+.22*i,.42) for i in range(4)],('scrape',9.8,.3,dict(d=.9)),W(10.80,.5),('thump',10.95,.35),W(11.60,.5),
 ('pop',11.70,.6),('tick',12.20,.5),('ding',12.22,.5),W(12.82,.5),('crack',13.02,.55),('crack',13.3,.45),W(13.62,.6),
 ('zipp',14.25,.45,dict(d=.7)),W(14.74,.45),('ding',15.02,.35),W(15.38,.65),
 ('motor',15.6,.34,dict(d=1.2)),('scrape',15.8,.5,dict(d=.55)),W(16.46,.5),*[('tick',16.62+.09*i,.4) for i in range(5)],('pop',16.8,.35),W(17.44,.5),('ding',17.74,.4),W(18.56,.6),
 ('crack',19.04,.75),('boom',19.06,.45),('crack',19.24,.5),W(20.12,.5),('pop',20.42,.5),('ding',20.46,.35),W(21.0,.5),('thump',21.35,.35),W(21.76,.65),('motor',21.95,.26,dict(d=.8)),('pop',22.40,.35)]
DUCK=.75
