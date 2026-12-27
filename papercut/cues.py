CUT=[0,1.50,2.78,4.42,7.98,11.16,13.28,19.20,22.80]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="This *tiny* cut|can hurt *more*|than a *deep* one.|And it barely|even *bleeds.*|*Zoom in*|on the paper,|and the edge|isn't *smooth.*|It's *jagged,*|like a *saw.*|It *rips* your|skin open,|right where|your *nerves* are|packed *tight.*|*Follow,*|because here's|the *cruel* part.|A deep cut *bleeds,*|and a *clot*|covers it.|This one's|too *shallow.*|So those *nerves*|stay *open*|to the *air,*|and every time|you *use* that finger,|it *opens* again.|That's why,"
HOOK='WHY DO PAPER\nCUTS HURT SO MUCH?'
TAGS=[(-.5,1.36,HOOK,dict(size=88,y=330)),(1.78,2.62,'OW!',dict(size=230,y=330)),(3.10,3.92,'1 DROP',dict(size=170,y=300)),(5.10,6.55,'PAPER, UP CLOSE',dict(size=104,y=300)),(7.24,7.86,'SAW BLADE',dict(size=130,y=300)),(9.60,10.95,'NERVES',dict(size=170,y=270)),(13.75,15.40,'DEEP CUT: SEALED',dict(size=104,y=270)),(15.86,16.95,'PAPER CUT: OPEN',dict(size=108,y=270)),(17.70,19.02,'NO COVER',dict(size=150,y=270)),(21.02,21.95,'AGAIN!',dict(size=190,y=300)),(22.52,24.0,HOOK,dict(size=88,y=330))]
CHIP=(11.34,12.04,12.98)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('scrape',.02,.55,dict(d=.7)),('pop',.10,.35),('zipp',.30,.5,dict(d=.35)),W(1.08),W(1.42,.4),('boom',1.62,.45),('squish',1.72,.3),W(2.52,.5),('heart',2.95,.4),('pop',3.04,.55,dict(f=300)),('squish',3.06,.4),('tick',3.4,.25),W(3.92,.5,.5),W(4.30,.6),('rise',4.5,.22,dict(d=.7,a=90,b=380)),('scrape',5.1,.16,dict(d=1.2)),*[('crack',5.2+.21*i,.16,dict(d=.06,f=420+40*(i%3))) for i in range(6)],W(6.42,.4),
 ('ding',7.24,.4),('scrape',7.06,.5,dict(d=.35)),('clink',7.38,.45),W(7.66,.6),*[('scrape',8.22+.15*i,.42,dict(d=.13)) for i in range(5)],('zipp',8.3,.35,dict(d=.6)),('squish',8.95,.4),W(9.05,.45),('hum',9.5,.16,dict(d=1.5,f=92)),*[('fizz',9.5+.36*i,.24,dict(d=.22,rate=130,lo=900,hi=5000)) for i in range(4)],*[('heart',9.45+.42*i,.45) for i in range(4)],W(11.0,.5),
 ('pop',11.36,.6),('tick',12.04,.5),('ding',12.06,.5),W(12.98,.6),('squish',13.62,.5,dict(d=.6)),('rise',13.62,.2,dict(d=.7,a=70,b=220)),('pop',14.2,.4,dict(f=220)),('crack',14.6,.25,dict(d=.2,f=190)),('thump',15.0,.5),('ding',15.06,.35),W(15.44,.45),('thump',15.88,.45),W(16.9,.5),('fizz',17.1,.22,dict(d=1.8,rate=80,lo=2000,hi=8000)),*[('heart',17.3+.42*i,.5) for i in range(4)],('hum',17.2,.16,dict(d=1.8,f=92)),
 W(19.0,.55),('squish',19.4,.35),('scrape',19.4,.14,dict(d=.25)),('squish',20.32,.35),W(20.85,.4),('zipp',21.02,.5,dict(d=.3)),('squish',21.12,.55),('boom',21.12,.4),('pop',21.38,.4,dict(f=300)),W(22.05,.5,.6),('scrape',22.62,.4,dict(d=.35))]
DUCK=.75
