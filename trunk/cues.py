CUT=[0,1.00,2.72,4.42,6.95,9.25,10.02,11.72,12.62,13.95,15.30,16.55,18.15,20.25,22.08,24.15,25.6]
CAPS=("If you ever|get *locked*|in a car trunk,|look for *this.*|One *pull,*|and you're *out.*|But it only|exists because|of *one woman.*|In *1995,*|she and|her husband|were *kidnapped,*|and locked in|their *own* trunk.|"
 "In the *dark,*|she *tore* back|the carpet,|found the|*latch cable,*|and they *got out.*|Then she *fought*|for years,|until every|*new car*|in America|had to have|a handle|that *glows.*|And she says|*nobody* has|ever *died,*|in a trunk|that has one.")
TAGS=[(3.90,4.42,"OUT!",dict(size=170,y=330,col=(140,255,120))),(7.30,9.20,"1995",dict(size=190,y=300)),
 (16.98,18.10,lambda t:str(1996+min(int((t-16.98)/.19),5)),dict(size=190,y=300)),(18.95,20.2,"ALL OF THEM",dict(size=110,y=300))]
SFX=[('thump',.86,1.0),('boom',.87,.55),('clink',.90,.25,dict(f=900)),('hum',1.0,.10,dict(d=1.8,f=70)),('heart',1.25,.35),('ding',1.90,.32,dict(f=880)),('rise',1.75,.14,dict(d=.6)),('heart',2.05,.4),
 ('scrape',3.0,.25,dict(d=.14)),('clink',3.12,.60,dict(f=1300)),('thump',3.15,.70),('whoosh',3.18,.75,dict(d=.5)),('ding',3.95,.28,dict(f=990)),
 ('hum',4.45,.08,dict(d=1.8,f=90)),('thump',6.24,.75),('ding',6.30,.40),('rise',5.4,.15,dict(d=.8)),
 ('pop',7.30,.45),('whoosh',8.15,.22,dict(d=.35)),('boom',9.30,.65),('rise',9.2,.25,dict(d=.8,a=60,b=180)),('heart',9.45,.55),('heart',9.80,.55),
 ('whoosh',10.72,.45,dict(d=.3)),('thump',10.98,1.0),('boom',10.99,.55),('motor',11.05,.42,dict(d=.75,f=75,g=.9)),
 ('hum',11.72,.12,dict(d=2.2,f=62)),('heart',11.95,.40),('heart',12.35,.42),
 ('zipp',12.72,.42,dict(d=.75)),('scrape',12.76,.45,dict(d=.35)),('scrape',13.15,.40,dict(d=.35)),('whoosh',13.35,.35,dict(d=.35)),
 ('ding',14.12,.26,dict(f=990)),('clink',14.90,.70,dict(f=1100)),('crack',14.92,.40),('thump',14.98,.40),
 ('thump',15.42,.75),('whoosh',15.42,.60,dict(d=.45)),('ding',15.72,.40),('ding',15.86,.32,dict(f=1580)),
 *[('tick',16.98+.19*i,.55) for i in range(6)],('boom',16.94,.45),('fizz',16.7,.12,dict(d=1.3)),
 *[('pop',18.36+.27*i,.50) for i in range(5)],*[('thump',18.38+.27*i,.35) for i in range(5)],('ding',18.98,.25),
 ('whoosh',20.22,.40,dict(d=.3)),('clink',20.48,.45,dict(f=1700)),('tick',21.02,.8),('hum',21.04,.16,dict(d=1.0,f=110)),('ding',21.10,.38,dict(f=1180)),
 ('rise',22.9,.16,dict(d=.75)),('pop',23.62,.75),('ding',23.66,.45),('thump',24.52,.95),('boom',24.53,.45),('ding',24.96,.26,dict(f=880)),('hum',24.6,.10,dict(d=1.0,f=70))]
# the follow ending
CUT.append(30.2);CAPS+='|'+'This could *save*|someone you love.|*Send* it|to them,|and *follow* for|the next one.'
SFX+=[('hum',25.6,.12,dict(d=2.9,f=70)),('scrape',28.36,.25,dict(d=.12)),('clink',28.5,.6,dict(f=1300)),('pop',28.5,.6),('ding',28.55,.55),('ding',28.67,.40,dict(f=1320)),('whoosh',28.52,.4,dict(d=.4))]
