CUT=[0,3.56,4.22,7.20,8.78,10.58,12.74,14.28,15.94,18.62,21.40,23.16,24.41]
BLUR=.42
ZOOMCUTS=[7.20,15.94]
SEAM=True
CAPS="Every *bite*|you swallow|slides right over|the *hole*|to your *lungs.*|One *mistake,*|and you *choke.*|So why *don't* you?|Look *inside*|your *throat.*|Your *tongue*|pushes the food|*back,*|and for about|a *second,*|you *stop*|*breathing.*|*Follow,*|because *three* things|shut at *once.*|Your *voice box*|*jumps up.*|A *flap*|*folds down* over it.|And *below* that,|your *vocal cords*|*squeeze* closed.|So the food|*slides past,*|into the pipe|*behind.*|Then it all *opens,*|and you *breathe.*|It's *wild,*|because,"
HOOK="WHY DON'T\nYOU CHOKE?"
TAGS=[(-.5,1.95,HOOK,dict(size=122,y=290)),(2.56,3.36,'TO LUNGS',dict(size=150,y=250)),(9.90,10.45,'NO AIR',dict(size=170,y=250)),(13.10,14.15,'1. VOICE BOX',dict(size=118,y=250)),(14.62,15.80,'2. EPIGLOTTIS',dict(size=108,y=250)),(16.90,18.50,'3. VOCAL CORDS',dict(size=104,y=250)),(20.42,21.20,'FOOD PIPE',dict(size=145,y=250)),(24.08,25.4,HOOK,dict(size=122,y=290))]
CHIP=(10.62,11.14,11.90,330)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),('squish',.35,.4),W(1.02,.55),('squish',1.4,.4),('squish',2.0,.35),W(2.34,.5),('rise',2.5,.26,dict(d=.8,a=80,b=300)),W(3.38,.6),
 ('squish',3.62,.4),('thump',3.98,.75),('boom',4.0,.45),W(4.06,.55),('heart',4.4,.45),('heart',4.75,.4),W(5.08,.5),('ding',5.5,.3),W(6.0,.5),('pop',6.4,.35),W(6.96,.7),
 ('squish',7.5,.4),('squish',8.0,.45),('squish',8.35,.4),W(8.62,.6),('hum',9.0,.10,dict(d=.8,f=140)),('thump',9.82,.5),('pop',9.90,.4),W(9.82,.4),W(10.42,.6),
 ('pop',10.66,.6),*[('pop',a,.45,dict(f=f)) for a,f in((11.06,300),(11.30,360),(11.52,430))],('tick',11.14,.45),('ding',11.18,.4),('thump',12.10,.55),W(11.78,.4),W(12.58,.6),
 ('pop',13.04,.4),('zipp',13.34,.35,dict(d=.3)),('thump',13.66,.6),W(13.38,.35),W(14.12,.6),('squish',14.6,.45),('thump',15.02,.6),W(14.86,.4),W(15.78,.65),
 W(17.16,.45),('squish',17.38,.5),('thump',17.90,.6),W(18.46,.6),('squish',18.8,.4),W(19.40,.45),('squish',19.6,.45),W(20.14,.45),('squish',20.4,.45),('squish',20.9,.4),W(21.24,.6),
 ('pop',21.66,.4),('pop',21.80,.4),('whoosh',21.95,.4,dict(d=1.0)),('ding',22.5,.45),W(22.12,.4),W(23.0,.6),W(23.92,.45),('pop',24.08,.35)]
DUCK=.75
