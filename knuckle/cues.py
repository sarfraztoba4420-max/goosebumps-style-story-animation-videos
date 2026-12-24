CUT=[0,2.72,3.80,6.26,7.82,9.84,13.60,15.40,19.32,20.25]
CAPS="This *doctor*|cracked *one hand,*|every day,|for *50 years.*|And *never*|the other.|Because *his mom*|said he'd get|*arthritis.*|But that crack|*isn't bone.*|Your joint is|full of *slippery*|fluid.|Pull it *fast,*|and a *gas bubble*|*snaps* open.|That's *the pop.*|*Follow,*|before he checks|*his hands.*|After *36,000* cracks,|he had|*no arthritis.*|In *either* hand.|*Sorry, mom.*"
YR=lambda t:'YEAR %d'%max(1,min(50,round(1+49*max(0,(t-.35)/2.0))))
CR=lambda t:format(int(36500*min(1,max(0,(t-15.4)/1.25))),',')+' CRACKS'
TAGS=[(-.5,2.66,YR,dict(size=150,y=270)),(2.95,3.75,'THIS ONE: 0',dict(size=120,y=270)),(4.55,6.2,'STOP THAT!',dict(size=130,y=270)),(8.45,9.78,'JOINT FLUID',dict(size=120,y=270)),(11.55,13.5,'POP!',dict(size=210,y=300)),(15.44,17.1,CR,dict(size=118,y=300)),(17.2,19.25,'NO ARTHRITIS',dict(size=118,y=300))]
CHIP=(13.72,14.48,15.32,1290)
K=(.42,.92,1.38,1.80,2.20)
SFX=[*[('crack',a,1.,dict(d=.14,f=260+30*i)) for i,a in enumerate(K)],*[('pop',a+.01,.45,dict(f=260)) for a in K],*[('tick',.10+.17*i,.22,dict(f=1500)) for i in range(15)],('whoosh',2.72,.45,dict(d=.4)),('ding',2.98,.35),('whoosh',3.8,.4,dict(d=.4)),('thump',4.6,.4),('whoosh',4.9,.22,dict(d=.25)),('whoosh',5.45,.22,dict(d=.25)),('crack',6.42,.9,dict(d=.14,f=280)),('zipp',6.9,.5),('thump',6.98,.7),
 ('squish',7.86,.5,dict(d=.6)),('squish',8.7,.35,dict(d=.5)),('fizz',8.3,.10,dict(d=1.4,rate=30)),('rise',10.1,.42,dict(d=1.4,a=110,b=620)),('scrape',10.4,.18,dict(d=1.1)),('crack',11.52,1.,dict(d=.16,f=240)),('pop',11.52,1.,dict(f=200)),('boom',11.53,.7),('fizz',11.6,.25,dict(d=.8,rate=120)),('pop',12.68,.8,dict(f=220)),('pop',12.86,.5,dict(f=260)),('pop',13.05,.5,dict(f=300)),('pop',13.74,.6),('heart',13.9,.4),('heart',14.6,.4),('tick',14.48,.5),('ding',14.5,.5),
 *[('crack',15.45+.105*i,.42,dict(d=.08,f=300+20*(i%5))) for i in range(12)],('zipp',17.0,.4),('hum',17.0,.25,dict(d=1.2)),('ding',18.46,.6),('ding',18.72,.6),('pop',19.36,.5),('squish',19.4,.2)]
DUCK=.78
LOOP=11
