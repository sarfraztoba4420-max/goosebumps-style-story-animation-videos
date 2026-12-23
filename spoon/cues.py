CUT=[0,2.6,5.22,7.02,10.38,12.5,14.24,16.1,18.12,21.76,25.45]
CAPS="This McFlurry spoon|was never|a *straw.*|It's *hollow*|because it's actually|a *machine part.*|The worker would|*clip* it onto|a *spinning* rod,|and your spoon|became the *blade*|that mixed|your *ice cream.*|Then they'd|*pull* it off,|and hand it|to *you.*|So every cup|got a *brand new*|mixer,|and nobody|had to *wash* it.|But that was|a lot of *plastic.*|So in *2023,*|McDonald's started|getting *rid* of them.|If you still have|one at *home,*|you own a *retired*|machine part."
TB=[12.62,12.98,13.34,13.70,14.02]
TAGS=[(a,b,'#%d'%(i+1),dict(size=150,y=330)) for i,(a,b) in enumerate(zip(TB,TB[1:]+[14.24]))]+[(18.36,19.55,'2023',dict(size=190,y=330))]
SFX=[('squish',.14,.40,dict(d=.5)),('squish',.62,.42,dict(d=.45)),('squish',1.08,.42,dict(d=.4)),('thump',1.63,.80),('boom',1.63,.45),
 ('whoosh',2.85,.45,dict(d=.8,f=700)),('whoosh',3.95,.5),('clink',4.27,.60),('thump',4.27,.60),('ding',4.33,.22),
 ('whoosh',5.3,.4,dict(d=.6)),('clink',5.97,.60),('tick',5.99,.5),('motor',6.34,.30,dict(d=.7)),
 ('motor',7.02,.34,dict(d=3.36)),('squish',7.3,.45,dict(d=.8)),('squish',8.3,.45,dict(d=.8)),('squish',9.2,.45,dict(d=.8)),
 ('pop',10.64,.55),('squish',10.6,.4,dict(d=.35)),('whoosh',11.2,.45,dict(d=.9,f=600)),
 *[('thump',a,.5) for a in TB],*[('pop',a+.02,.35,dict(f=300+50*i)) for i,a in enumerate(TB)],
 *[('scrape',14.26+.208*i,.26,dict(d=.19)) for i in range(5)],('thump',15.30,.80),('boom',15.30,.45),('squish',14.9,.3,dict(d=.6)),
 *[('clink',16.15+.07*i,.10+.05*((i*7)%5)/5,dict(f=1500+((i*613)%900))) for i in range(24)],('rise',16.3,.22,dict(d=1.6)),
 ('boom',18.38,.55),('motor',18.12,.13,dict(d=2.2)),('pop',20.37,.55),('whoosh',20.42,.45,dict(d=.4)),('thump',20.74,.65),('clink',21.21,.65),('ding',21.24,.25),('motor',21.25,.22,dict(d=.5)),
 ('ding',21.95,.24,dict(f=660)),('rise',22.4,.12,dict(d=1.2)),('ding',23.86,.30,dict(f=990)),('boom',24.72,.38)]
# the follow ending
CUT.append(29.7);CAPS+='|'+"Now you're in|on the *secret.*|*Follow,*|so you don't *miss*|the next one."
SFX+=[('pop',27.45,0.75),('ding',27.5,0.55),('ding',27.62,0.4,dict(f=1320)),('rise',26.45,0.1,dict(d=0.9)),('motor',25.5,0.1,dict(d=1.9)),('whoosh',27.2,0.4,dict(d=0.35))]
