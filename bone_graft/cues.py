CUT=[0,1.95,3.95,6.05,8.25,10.95,12.45,15.80,19.45,22.1,24.15,25.95]
CAPS="This bone came|from someone|who *died.*|And your body|is about to|*eat it.*|When a break|leaves a gap|*too big* to heal,|a surgeon|can fill it|with *donor bone.*|It isn't *alive.*|It's just|a *bridge.*|Then your|*blood vessels*|grow in,|and cells|that *eat bone,*|start digging|*tunnels* through it.|Right behind them,|*builder cells*|fill the tunnels|with *new bone.*|Month after month,|they keep|*swapping* it out.|Until most of|the *stranger's bone*|is *gone,*|and what's left,|is *you.*"
MO='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
TAGS=[(19.55,22.0,lambda t:MO[int((t-19.55)/.2045)%12],dict(size=170,y=310))]
SFX=[('whoosh',.05,.40,dict(d=.9,f=520)),('zipp',.15,.22,dict(d=.7)),('boom',.96,.42),('ding',1.38,.16,dict(f=990)),
 ('clink',2.42,.30),('clink',2.58,.30,dict(f=2200)),('crack',3.24,.70,dict(d=.16,f=140)),('squish',3.26,.35,dict(d=.25)),('crack',3.58,.75,dict(d=.16,f=120)),('squish',3.60,.35,dict(d=.25)),*[('tick',a,.16,dict(f=f)) for a,f in((3.43,1500),(3.50,1900),(3.76,1600),(3.83,2100))],
 ('crack',4.44,.95),('boom',4.45,.55),*[('tick',a,.18,dict(f=f)) for a,f in((4.62,1300),(4.70,1700),(4.79,1500))],('pop',4.97,.42),
 ('whoosh',6.12,.38,dict(d=.7)),('scrape',6.84,.24,dict(d=.40)),('thump',7.24,.75),('clink',7.24,.42),('ding',7.30,.20),('whoosh',7.50,.32,dict(d=.55)),
 ('tick',8.34,.32,dict(f=980,d=.12)),('tick',8.51,.32,dict(f=980,d=.12)),('rise',8.60,.13,dict(d=1.0,a=980,b=980)),*[('pop',a,.24,dict(f=f)) for a,f in((9.75,240),(10.05,280),(10.35,250),(10.65,300))],
 ('squish',10.98,.42,dict(d=.9)),('zipp',11.0,.22,dict(d=1.2)),('heart',11.15,.48),('heart',11.85,.48),
 ('squish',12.5,.36,dict(d=.7)),('fizz',12.6,.12,dict(d=3.0,rate=45)),('scrape',12.95,.24,dict(d=.9)),('scrape',14.0,.28,dict(d=1.0)),*[('crack',a,.22,dict(d=.12,f=f)) for a,f in((13.2,190),(13.72,170),(14.16,200),(14.54,160),(15.0,180))],
 *[('pop',16.70+.21*i,.20,dict(f=260+18*i)) for i in range(9)],('rise',17.3,.20,dict(d=1.3,a=110,b=330)),('ding',18.62,.20),
 *[('tick',19.55+.2045*i,.20,dict(f=1100+30*i)) for i in range(12)],('squish',19.8,.26,dict(d=.6)),('squish',20.5,.26,dict(d=.6)),('squish',21.2,.26,dict(d=.6)),
 ('fizz',22.1,.18,dict(d=1.7,rate=60,lo=900,hi=2600)),('whoosh',23.2,.30,dict(d=.8,f=600)),
 ('whoosh',24.28,.32,dict(d=.9,f=500)),('ding',24.40,.15,dict(f=1180)),('whoosh',24.92,.34,dict(d=.35)),('pop',25.05,.35),('ding',25.30,.28),('thump',25.44,.55)]
# the follow ending
CUT.append(30.4);CAPS+='|'+'If you stayed|until the *end,*|this channel|was *made for you.*|*Follow.*'
SFX+=[('pop',29.25,0.75),('ding',29.3,0.55),('ding',29.42,0.4,dict(f=1320)),('rise',28.25,0.1,dict(d=0.9)),('whoosh',29.0,0.4,dict(d=0.35)),('thump',29.25,0.5)]
