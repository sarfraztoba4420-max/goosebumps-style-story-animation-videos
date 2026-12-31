CUT=[0,2.78,4.66,7.84,9.58,12.02,13.92,15.86,17.66,20.96,22.40,23.80]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="Why is your|*microwave* door|full of|tiny *holes?*|Because *something*|in there|wants to get *out.*|*Microwaves.*|Each one is|almost *five inches* long.|*Imagine*|the door was|just *glass.*|The waves would|come *straight* through,|and start *heating*|*you.*|*Follow,*|because the *holes*|are the *trick.*|They're far *too small*|for a *microwave,*|so it *bounces* back|into your *food.*|But *light*|is *thousands* of times|*smaller,*|and slips *right through.*|That's how|you *watch*|your *pizza.*|So go ask|*someone,*"
HOOK='WHY THE\nHOLES?'
TAGS=[(-.5,1.04,HOOK,dict(size=138,y=1270)),(3.30,4.30,'LET ME OUT!',dict(size=138,y=1240,col=(255,110,60))),(6.42,7.52,'5 INCHES',dict(size=165,y=290)),(8.80,9.32,'JUST GLASS',dict(size=140,y=290)),(11.30,11.84,'YOU',dict(size=210,y=300,col=(255,90,60))),(14.76,15.50,'TOO BIG',dict(size=170,y=290,col=(255,120,60))),(18.10,19.20,'LIGHT',dict(size=200,y=290,col=(255,240,170))),(22.92,24.9,HOOK,dict(size=138,y=1270))]
CHIP=(12.18,12.76,13.76)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('hum',.0,.16,dict(d=2.7)),('pop',.05,.35),W(1.18,.5),W(2.60,.6),('motor',3.0,.16,dict(d=1.5,f=66)),('thump',3.2,.45),('thump',3.55,.4),('thump',3.86,.45),('clink',3.9,.2),W(4.48,.6),('rise',4.8,.2,dict(d=.7,a=70,b=240)),W(5.78,.45),('pop',6.32,.5),('tick',6.5,.4),W(7.66,.6),('scrape',8.45,.16,dict(d=.3)),('clink',8.75,.4),
 W(9.40,.6),('hum',9.7,.18,dict(d=2.2,f=62)),W(11.02,.5),('rise',10.3,.22,dict(d=1.3,a=60,b=210)),W(11.84,.6),('pop',12.20,.6),('tick',12.76,.5),('ding',12.78,.45),W(13.74,.6),('boom',14.72,.55),('boom',15.30,.55),W(15.68,.6),('fizz',16.1,.05,dict(d=1.4,rate=40,lo=300,hi=1400)),('hum',15.9,.14,dict(d=1.7)),W(17.48,.6),
 ('ding',18.05,.25),('rise',18.1,.10,dict(d=1.1,a=400,b=900)),W(19.28,.45),('ding',19.9,.25),W(20.78,.6),('ding',21.4,.55),W(22.22,.6),('hum',22.6,.14,dict(d=1.1))]
DUCK=.75
