CUT=[0,3.72,9.88,12.92,17.98,20.62,22.82,25.66,28.12,34.0]
SAT,CON,GLOW=1.10,.16,.45
CAPS="This *tiny stone*|can cause some of|the *worst pain*|in medicine.|It starts when|urine gets too|*concentrated.*|*Crystals* form,|*stick* together,|and *grow.*|In the *kidney,*|it may cause|*no pain* at all.|Then it drops|into the *ureter,*|a tube only|a few *millimetres* wide,|and gets *stuck.*|Urine *backs up.*|*Pressure* rises.|The ureter *squeezes*|against the blockage,|and pain shoots|from the *loin*|to the *groin.*|Most small stones|*pass* on their own.|But a *blocked* kidney|with *fever*|is an *emergency.*|That patient needs|a *hospital* now."
W,YE,RD=(255,255,255),(255,214,60),(255,84,70)
TAGS=[(7.2,8.7,'CALCIUM OXALATE',dict(size=84,y=300,col=YE)),(10.2,12.7,'KIDNEY',dict(size=110,y=250,col=W)),(13.95,15.7,'URETER',dict(size=110,y=250,col=W)),(18.6,20.5,'HYDRONEPHROSIS',dict(size=88,y=250,col=YE)),
 (23.2,25.6,'RENAL COLIC',dict(size=104,y=250,col=RD)),(26.7,28.0,'BLADDER',dict(size=110,y=250,col=W)),(29.0,31.2,'INFECTED + BLOCKED',dict(size=84,y=250,col=RD))]
SFX=[('boom',.05,.40),('squish',.45,.40,dict(d=.4)),('thump',.55,.55),('squish',1.9,.35,dict(d=.35)),('thump',1.98,.55),('thump',2.80,.60),('heart',2.95,.35),
 ('fizz',4.0,.14,dict(d=3.2,rate=30)),*[('clink',t,.10,dict(f=f)) for t,f in((5.4,3100),(5.9,2700),(6.4,3400),(6.9,2900),(7.3,2500))],('scrape',7.85,.26,dict(d=.6)),*[('tick',8.0+.09*i,.16,dict(f=1200+130*i)) for i in range(6)],('rise',8.75,.24,dict(d=1.0,a=70,b=190)),
 ('hum',10.0,.07,dict(d=2.7,f=55)),('ding',11.6,.14),('whoosh',13.1,.40,dict(d=1.3)),('squish',14.2,.30,dict(d=1.4)),('squish',15.75,.45,dict(d=.4)),('thump',15.98,.75),('crack',17.04,.45,dict(d=.25,f=80)),('boom',17.06,.40),
 ('fizz',18.0,.18,dict(d=2.2,rate=45,lo=300,hi=900)),('rise',18.4,.30,dict(d=2.1,a=60,b=210)),*[(n,20.62+.72*i+d,l,o) for i in(0,1,2) for n,d,l,o in(('squish',.05,.42,dict(d=.40)),('thump',.42,.62,dict(f=70)))],
 ('boom',22.86,.45),('zipp',23.15,.26,dict(d=1.5)),('rise',23.1,.26,dict(d=1.6,a=90,b=330)),('boom',24.66,.50),('squish',25.75,.35,dict(d=.7)),('pop',26.45,.45,dict(f=260)),('splash',27.35,.35),('ding',26.75,.18),
 *[('heart',28.12+.667*i,.50) for i in range(8)],('fizz',28.5,.13,dict(d=3.,rate=40,lo=250,hi=800)),*[('ding',t,.20,dict(f=880)) for t in(30.2,30.55,30.9)],('boom',32.42,.50)]
