CUT=[0,2.86,5.56,8.40,14.10,16.76,18.44,20.62,21.72,24.33]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="This *tiny* glass tube|is *holding* back|all that *water.*|Inside is|a *red* liquid,|and one little *bubble.*|When a *fire* starts,|*hot air* climbs|to the *ceiling.*|The liquid *swells.*|The bubble *disappears.*|And at *155* degrees,|the glass *bursts.*|In *movies,*|*every* sprinkler|goes off at *once.*|*Follow,*|because that's *wrong.*|*Only* the one|above the *fire* opens.|*Smoke* can't do it.|The rest stay *shut,*|because *each* one|*depends* on,"
HOOK='WHAT IS\nTHIS?'
TAGS=[(-.5,1.10,HOOK,dict(size=150,y=270)),(4.62,5.28,'BUBBLE',dict(size=165,y=300)),(9.86,10.90,'GOING...',dict(size=165,y=300)),(11.46,12.94,'155°F / 68°C',dict(size=140,y=290,col=(255,120,60))),(14.98,16.40,'IN MOVIES',dict(size=150,y=280)),(18.96,20.30,'JUST ONE',dict(size=165,y=290,col=(110,235,255))),(21.0,21.5,'SMOKE? NO',dict(size=145,y=290)),(23.0,25.4,HOOK,dict(size=150,y=270))]
CHIP=(16.98,17.62,18.30,1330)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),W(1.10,.5),('splash',1.7,.20),W(2.68,.6),('ding',3.4,.3),W(4.20,.45),('pop',4.62,.5),W(5.38,.6),('fizz',5.8,.07,dict(d=1.3,rate=30,lo=200,hi=1200)),W(6.82,.45),('rise',7.0,.18,dict(d=1.0,a=60,b=200)),W(8.22,.6),('rise',8.7,.2,dict(d=1.0,a=80,b=260)),W(9.52,.45),('pop',10.42,.6),W(10.98,.45),('rise',11.4,.28,dict(d=1.6,a=90,b=420)),('tick',12.2,.4),('tick',12.5,.45),('tick',12.75,.5),('crack',13.10,1.),('boom',13.11,.6),('splash',13.16,.45),('fizz',13.2,.12,dict(d=.8,rate=80,lo=900,hi=4000)),
 W(13.92,.6),('fizz',14.4,.08,dict(d=2.2,rate=70,lo=900,hi=3800)),W(16.58,.6),('pop',16.98,.6),('tick',17.62,.5),('ding',17.64,.45),W(18.26,.6),('fizz',18.7,.08,dict(d=1.7,rate=70,lo=900,hi=3800)),('squish',19.6,.3),W(20.44,.6),('ding',21.1,.3),W(21.54,.6),('splash',22.3,.18)]
DUCK=.75
CAPY=[(0,2.0,1585),(22.2,25.5,1585)]                                         # below the sprinkler head
