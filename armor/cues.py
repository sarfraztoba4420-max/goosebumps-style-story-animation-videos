CUT=[0,1.72,4.1,7.3,8.86,10.75,12.5,15.4,18.25,20.42,21.95,23.15,25.95]
CAPS="This *dent*|isn't from|a *battle.*|The man who|*made* this armor,|*shot it* himself.|When *guns*|showed up,|nobody *trusted*|armor anymore.|So before|*selling* it,|armorers fired|a *bullet*|straight at|the *chest.*|If it went|*through,*|it was *junk.*|If it only|left a *dent,*|they *left* it there,|as *proof.*|Some say|that's how|we got the word,|*bulletproof.*|But at *Waterloo,*|one soldier's armor|met something|it *couldn't* stop.|A *cannonball.*|And you can|*still see* the hole,|in *Paris.*"
TAGS=[(12.02,12.5,'JUNK',dict(size=190,y=330)),(14.74,15.4,'PROOF',dict(size=190,y=300,col=(255,205,60))),(18.72,20.42,'WATERLOO, 1815',dict(size=120,y=300))]
SFX=[('whoosh',.02,.45,dict(d=1.3,f=480)),('ding',.62,.22,dict(f=700)),('clink',.12,.25),
 ('scrape',1.8,.12,dict(d=.3)),('clink',2.35,.35),('boom',2.90,.95),('crack',2.90,.8),('ding',2.95,.45,dict(f=520)),('clink',2.98,.5),('fizz',3.05,.22,dict(d=.9)),
 *[('clink',4.62+.13*i,.45) for i in range(3)],('pop',4.72,.4,dict(f=300)),('whoosh',5.42,.32,dict(d=.5,f=700)),('whoosh',6.6,.35,dict(d=.35,f=500)),('thump',6.98,.7),('clink',6.98,.7),('ding',7.0,.35,dict(f=420)),('clink',7.12,.4),
 ('pop',7.36,.35),('scrape',7.75,.14,dict(d=.3)),('whoosh',8.1,.4,dict(d=.55,f=450)),('clink',8.58,.45),
 ('boom',8.90,.85),('crack',8.90,.6),('whoosh',9.0,.5,dict(d=1.25,f=300)),('rise',9.05,.18,dict(d=1.15)),('thump',10.24,.9),('ding',10.24,.55,dict(f=620)),('clink',10.26,.6),
 ('whoosh',10.8,.4,dict(d=.36,f=800)),('crack',11.16,.85),('boom',11.16,.6),('clink',11.18,.6),('thump',11.96,.9),('boom',11.96,.5),
 ('whoosh',12.52,.4,dict(d=.4,f=800)),('thump',12.92,.8),('ding',12.92,.6,dict(f=660)),('clink',12.94,.5),('clink',13.35,.25),('whoosh',14.4,.3,dict(d=.35,f=900)),('ding',14.76,.42,dict(f=990)),('pop',14.72,.4),
 *[('clink',15.66+.13*i,.32) for i in range(6)],*[('clink',16.36+.12*i,.32) for i in range(5)],('whoosh',17.1,.35,dict(d=.3,f=600)),('thump',17.40,.9),('boom',17.40,.5),('crack',17.62,.7),('ding',17.64,.5,dict(f=560)),
 ('whoosh',18.3,.35,dict(d=1.2,f=300)),('boom',18.75,.28),('boom',19.6,.22),('ding',18.9,.2,dict(f=760)),
 ('scrape',20.5,.12,dict(d=.35)),('boom',21.18,1.0),('crack',21.18,.7),('whoosh',21.25,.6,dict(d=.7,f=260)),
 ('crack',22.30,1.0),('boom',22.30,.9),('clink',22.32,.7),('crack',22.86,.7),('clink',22.9,.6),('clink',23.02,.4),
 ('whoosh',23.3,.35,dict(d=1.6,f=350)),('ding',24.7,.38,dict(f=840))]
# the follow ending
CUT.append(30.55);CAPS+='|'+"Not many people|hear *that* part.|*Follow,*|and you'll hear|the next one *first.*"
SFX+=[('pop',28.01,0.75),('ding',28.06,0.55),('ding',28.18,0.4,dict(f=1320)),('rise',27.01,0.1,dict(d=0.9)),('whoosh',27.75,0.5,dict(d=0.35)),('clink',28.01,0.6,dict(f=1500)),('crack',28.01,0.35)]
