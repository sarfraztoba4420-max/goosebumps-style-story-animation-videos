CUT=[0,5.24,10.98,13.32,16.90,18.40,20.10,22.94]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="There's a *tiny*|plastic *table*|in your pizza box,|and it's *not*|for dolls.|*Take* it out,|and *watch.*|The pizza is *hot,*|so it *steams.*|The cardboard|goes *soft,*|and the lid *sags,*|right into|your *cheese.*|*Follow,*|because one woman|got *tired* of that.|In nineteen eighty-five,|*Carmela Vitale*|got a *patent*|for this.|Little *legs*|that hold the *lid* up,|all the way|to your *door.*|She called it|the *package saver.*|So now you know why,"
HOOK='WHAT IS\nTHIS FOR?'
TAGS=[(-.5,2.20,HOOK,dict(size=124,y=300)),(6.55,7.30,'STEAM',dict(size=170,y=270)),(7.70,8.42,'SOFT LID',dict(size=150,y=270)),(13.95,15.40,'1985',dict(size=220,y=250)),(17.05,18.20,'3 LEGS',dict(size=180,y=250)),(20.72,21.60,'PACKAGE\nSAVER',dict(size=130,y=250)),(22.62,24.1,HOOK,dict(size=124,y=300))]
CHIP=(11.04,11.52,12.95)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),('thump',.10,.35),W(.62,.4),('tick',.95,.4),W(1.9,.5),('pop',2.95,.45,dict(f=260)),('pop',3.2,.35,dict(f=330)),W(3.62,.5),('pop',4.12,.6),('ding',4.45,.4),W(4.98,.6),
 ('squish',5.3,.35),('fizz',5.7,.22,dict(d=3.2,rate=70,lo=1500,hi=6000)),W(7.05,.4),('scrape',7.9,.14,dict(d=.8)),('squish',8.95,.55),('thump',9.36,.5),('squish',9.6,.5),W(10.62,.6),
 ('pop',11.06,.6),('tick',11.52,.5),('ding',11.54,.5),('thump',12.3,.3),W(12.98,.55),
 ('scrape',13.7,.18,dict(d=.9)),('tick',14.5,.35),('tick',14.98,.35),('boom',15.86,.35),('thump',15.86,.7),W(16.56,.55),
 ('thump',16.98,.35),('pop',17.05,.35),('pop',17.15,.35,dict(f=380)),('pop',17.25,.35,dict(f=440)),('thump',17.9,.45),W(18.08,.55),('ding',18.72,.45),('ding',19.0,.35,dict(f=1040)),W(19.8,.55),
 ('pop',20.62,.45),('ding',20.98,.45),W(21.5,.5),('tick',22.2,.3),('pop',22.5,.35)]
DUCK=.75
