CUT=[0,2.40,4.42,6.62,8.62,10.92,13.30,16.62,19.22,21.05,23.50,25.6]
CAPS="This die|is *rigged*|to roll|a *six.*|Someone hid|a *tiny weight*|behind|*the one.*|So the *heavy side*|keeps landing|on the *bottom,*|and *six*|keeps coming up|on top.|But there's|an *easy way*|to catch it.|Drop it in|*salt water,*|and give it|a *spin.*|If the|*same number*|keeps floating|to the top,|it's *loaded.*|That's why|*casino dice*|are *see through.*|There's *nowhere*|to hide a weight.|And when|they're done|with them,|they *mark*|every *single one,*|so nobody|can *sneak it*|back in."
TAGS=[(13.22,13.97,'6',dict(size=200,y=300)),(14.55,14.91,'6  6',dict(size=200,y=300)),(15.42,16.58,'6  6  6',dict(size=200,y=300))]
SFX=[('whoosh',.05,.36,dict(d=.55)),('thump',.81,.62),('clink',.81,.34,dict(f=1500)),('thump',1.25,.50),('clink',1.25,.28,dict(f=1700)),('tick',1.42,.30,dict(f=900)),('tick',1.55,.26,dict(f=800)),('ding',1.66,.26),
 ('whoosh',2.42,.28,dict(d=.4)),('pop',2.52,.42),('clink',3.10,.26,dict(f=2300)),('scrape',3.25,.24,dict(d=.3)),('thump',3.52,.40),('pop',4.02,.50,dict(f=240)),('hum',4.08,.22,dict(d=.45,f=90)),
 ('whoosh',4.6,.26,dict(d=.9,f=420)),('thump',5.40,.72),('tick',5.72,.34,dict(f=700)),('tick',5.98,.24,dict(f=760)),('tick',6.22,.16,dict(f=820)),('hum',4.5,.16,dict(d=2.0,f=70)),
 *[('thump',a-.22,.62) for a in(6.94,7.32,7.72,8.08)],*[('clink',a-.22,.28,dict(f=1500+150*i)) for i,a in enumerate((6.94,7.32,7.72,8.08))],*[('ding',a+.05,.20,dict(f=660+110*i)) for i,a in enumerate((6.94,7.32,7.72,8.08))],
 ('whoosh',8.7,.34,dict(d=.55)),('thump',9.24,.85),('clink',9.24,.46,dict(f=1900)),('fizz',9.55,.34,dict(d=1.35,rate=130,lo=3200,hi=9000)),
 ('whoosh',10.95,.30,dict(d=.45)),('splash',11.42,.85),('fizz',11.6,.24,dict(d=1.0,rate=45,lo=500,hi=1800)),('whoosh',12.50,.24,dict(d=.3)),('squish',12.62,.34,dict(d=.35)),
 ('whoosh',13.88,.24,dict(d=.3)),('squish',13.99,.34,dict(d=.35)),('whoosh',14.82,.24,dict(d=.3)),('squish',14.93,.34,dict(d=.35)),('ding',13.24,.22,dict(f=660)),('ding',14.56,.22,dict(f=780)),('ding',15.43,.24,dict(f=920)),('boom',15.86,.62),('zipp',15.86,.38,dict(d=.4)),*[('tick',15.9+.18*i,.20,dict(f=1900)) for i in range(4)],
 ('whoosh',16.65,.30,dict(d=.5)),('clink',17.10,.44,dict(f=1700)),('thump',17.10,.42),('clink',17.32,.42,dict(f=1900)),('thump',17.32,.40),('clink',17.62,.26,dict(f=2100)),('clink',17.86,.24,dict(f=1800)),('ding',18.32,.26,dict(f=1180)),
 ('zipp',19.40,.24,dict(d=.6)),*[('tick',20.0+.10*i,.18,dict(f=1200)) for i in range(4)],('thump',20.52,.95),('crack',20.52,.50,dict(d=.2,f=150)),
 ('motor',21.1,.20,dict(d=2.35,f=90,g=90)),('scrape',21.2,.20,dict(d=.7)),*[('thump',a,.85) for a in(22.42,22.90,23.36)],*[('crack',a,.42,dict(d=.15,f=170)) for a in(22.42,22.90,23.36)],*[('scrape',a+.14,.18,dict(d=.25)) for a in(22.42,22.90)],
 ('scrape',23.75,.18,dict(d=1.0)),('heart',23.9,.38),('heart',24.5,.42),('whoosh',24.88,.36,dict(d=.2)),('thump',25.04,1.0),('boom',25.05,.45),('rise',25.06,.30,dict(d=.25,a=620,b=930)),('rise',25.32,.30,dict(d=.25,a=930,b=620))]
# the follow ending
CUT.append(29.75);CAPS+='|'+"Now you know|their *tricks.*|*Follow,*|and you'll see|the next one *coming.*"
SFX+=[('pop',27.34,0.75),('ding',27.39,0.55),('ding',27.51,0.4,dict(f=1320)),('rise',26.34,0.1,dict(d=0.9)),('whoosh',27.08,0.4,dict(d=0.35)),('thump',27.34,0.4),('clink',27.36,0.3,dict(f=2100))]
