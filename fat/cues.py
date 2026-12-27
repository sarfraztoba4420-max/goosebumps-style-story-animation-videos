CUT=[0,5.90,10.06,12.24,16.56,17.42,22.83]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="When you lose *weight,*|the *fat* has to|leave your body.|And most of it|*never* sees a toilet.|It doesn't turn|into *muscle,* either.|*Zoom* into|your belly,|and your fat|sits in *cells,*|like little *balloons*|full of *oil.*|*Follow,*|because the way *out*|is *strange.*|Your body mixes|that fat with *oxygen,*|and it turns|into *water,*|and a *gas.*|The balloons *shrink.*|And out of|*ten* kilos of fat,|more than *eight*|leave through|your *mouth.*|You *breathe* it out.|That's what happens,"
HOOK='WHERE DOES\nTHE FAT GO?'
TAGS=[(-.5,2.20,HOOK,dict(size=104,y=1130)),(7.40,8.10,'FAT CELLS',dict(size=140,y=270)),(9.02,9.88,'OIL',dict(size=200,y=270)),(12.62,13.90,'FAT + OXYGEN',dict(size=120,y=270)),(15.00,15.48,'WATER',dict(size=170,y=300)),(15.74,16.45,'CO2',dict(size=200,y=260)),(17.96,19.18,'10 KG',dict(size=200,y=250)),(19.62,21.0,'8.4 KG',dict(size=200,y=250)),(22.55,24.1,HOOK,dict(size=104,y=1130))]
CHIP=(10.12,10.86,11.80)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),W(.62,.45),('squish',.62,.45),('zipp',.95,.45,dict(d=.8)),('pop',1.55,.4,dict(f=300)),W(2.0,.55),('boom',2.92,.5),('buzz',2.92,.0),W(3.62,.5),('ding',4.2,.35),('pop',4.9,.55,dict(f=220)),('thump',4.92,.45),W(5.52,.65),
 ('squish',5.95,.45),W(6.02,.4),('hum',6.4,.12,dict(d=3.2,f=92)),W(7.75,.4),('squish',8.56,.5),('pop',8.60,.4),('fizz',9.1,.14,dict(d=.7,rate=60,lo=300,hi=1500)),W(9.86,.55),
 ('pop',10.14,.6),('tick',10.86,.5),('ding',10.88,.5),W(11.86,.42),('rise',12.0,.08,dict(d=.5,a=120,b=420)),
 ('hum',12.4,.14,dict(d=3.9,f=110)),*[('pop',12.95+.19*i,.30,dict(f=260+22*i)) for i in range(13)],('fizz',13.0,.22,dict(d=2.4,rate=90,lo=1200,hi=6000)),W(13.76,.35),W(14.82,.4),('squish',15.14,.35),W(15.50,.45),('fizz',15.75,.12,dict(d=.7,rate=140,lo=2500,hi=9000)),W(16.40,.5),
 ('zipp',16.62,.5,dict(d=.55)),('squish',16.9,.4),W(17.28,.55),*[('pop',17.44+.045*i,.30,dict(f=200+18*i)) for i in range(10)],('thump',17.95,.4),W(19.02,.40),
 ('fizz',19.35,.13,dict(d=2.3,rate=170,lo=1500,hi=7000)),*[('pop',19.42+.17*i,.20,dict(f=360-14*i)) for i in range(8)],('ding',20.62,.45),W(20.92,.45),W(21.72,.55,.6),('zipp',21.95,.35,dict(d=.4)),('pop',22.42,.35)]
SFX=[s for s in SFX if s[0]!='buzz']
DUCK=.75
