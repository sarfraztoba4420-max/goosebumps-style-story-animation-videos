CUT=[0,4.05,6.55,9.15,14.42,16.42,18.72,19.92,20.55,23.62,24.60]
BLUR=.42
ZOOMCUTS=[14.42,16.42,19.92,20.55]
SEAM=True
CAPS="When your plane|*lands at night,*|the *lights*|*go out.*|And it's not|so you can *sleep.*|Imagine|they stayed *on,*|and something|goes *wrong.*|A full plane|must empty in|*ninety seconds.*|You jump|into the *dark,*|and you *can't*|*see a thing.*|*Follow,*|because the answer|is in your *eyes.*|Bright light|keeps your pupils|*tiny,*|and *night vision*|takes *minutes*|to wake up.|So they *dim*|the lights *early.*|Now, if you|have to *run,*|you can already|*see* the way out.|That's why,"
SEC=lambda t:'%d SEC'%(90 if t<7.5 else round(90-(t-7.5)*22))
MIN=lambda t:'%d MIN'%max(round(30*min(max((t-17.0)/1.35,0),1)),1)
HOOK='WHY DO THE\nLIGHTS GO OUT?'
TAGS=[(-.5,1.24,HOOK,dict(size=104,y=330)),(2.62,3.36,'NOPE',dict(size=190,y=300)),(6.78,9.05,SEC,dict(size=190,y=300)),(15.42,16.34,'2 MM',dict(size=170,y=270)),(17.0,18.62,MIN,dict(size=170,y=270)),(20.06,20.5,'7 MM',dict(size=170,y=270)),(24.14,25.6,HOOK,dict(size=104,y=330))]
CHIP=(11.98,12.72,13.62)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.10,.4),W(0,.35,.8),*[('clink' if i%4==0 else 'tick',1.22+.05*i,.30,dict(f=700-28*i)) for i in range(11)],('hum',1.7,.12,dict(d=2.3,f=58)),W(1.62),W(2.36),('pop',2.64,.6),W(3.30),('squish',3.6,.25),
 *[('tick',4.14+.035*i,.28,dict(f=900+50*i)) for i in range(10)],('ding',4.46,.25),W(4.16),('rise',4.7,.25,dict(d=.62,a=80,b=420)),W(5.2),('boom',5.30,.7),('crack',5.30,.45,dict(d=.25,f=70)),('fizz',5.75,.35,dict(d=1.1,rate=90,lo=400,hi=3000)),W(5.88),*[('ding',5.6+.42*i,.20,dict(f=880 if i%2 else 660,d=.35)) for i in range(9)],
 W(6.9),('pop',6.8,.6),*[('thump',6.62+.21*i,.32) for i in range(12)],*[('tick',7.5+.12*i,.22,dict(f=1300)) for i in range(13)],W(8.15),W(9.0,.6),('whoosh',9.46,.6,dict(d=.9)),('squish',9.78,.6),('scrape',9.8,.4,dict(d=.7)),('thump',10.5,.7),W(10.25,.4),('hum',10.6,.16,dict(d=1.3,f=46)),*[('heart',10.75+.5*i,.45) for i in range(3)],W(11.0),W(11.64),
 ('pop',12.0,.6),('tick',12.72,.5),('ding',12.74,.5),('rise',13.2,.18,dict(d=1.1)),('clink',14.74,.35),('ding',14.76,.25),('zipp',14.9,.35,dict(d=.6)),('pop',15.44,.5),W(16.1,.4),('fizz',16.5,.2,dict(d=.6,rate=70,lo=1800,hi=6000)),*[('tick',17.02+.09*i,.22,dict(f=800+40*i)) for i in range(16)],('rise',17.0,.16,dict(d=1.5,a=110,b=420)),W(17.55,.35),('ding',18.4,.4),W(18.55,.55),
 *[('tick',19.03+.035*i,.30,dict(f=900-40*i)) for i in range(10)],('hum',19.3,.12,dict(d=1.2,f=58)),W(19.44,.4),('rise',19.95,.25,dict(d=.45,a=160,b=640)),('pop',20.08,.5),W(20.78,.6,.9),('squish',21.12,.5),('scrape',21.14,.32,dict(d=.7)),('thump',21.84,.6),W(21.55,.35),('ding',21.98,.35),W(22.2,.5),*[('thump',22.35+.21*i,.30) for i in range(6)],W(23.42,.65,.55),W(24.05,.5,.55),('pop',24.16,.4)]
DUCK=.75
