CUT=[0,22.20]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="Your *elevator*|stops *between* floors,|and the doors *open.*|*Don't* climb *out.*|See that *gap,*|*under* the car?|That's the whole *shaft,*|straight *down.*|*Imagine*|you *try* it.|You *slide* out|on your *belly,*|and your *legs*|swing *under* the car,|into *nothing.*|And if it starts|*moving,*|you're *halfway* out.|*Follow,*|because the *safe* move|feels *wrong.*|*Stay* in.|Press the *alarm.*|*Sit* down,|and *wait.*|The *open* door|is the *trap.*|So *remember* this,|if,"
HOOK="DON'T\nCLIMB OUT"
TAGS=[(-.5,.92,HOOK,dict(size=138,y=300)),(4.20,5.10,'THE GAP',dict(size=170,y=330)),(6.22,7.16,'STRAIGHT\nDOWN',dict(size=140,y=330)),(12.44,13.20,'IT MOVES!',dict(size=160,y=270)),(17.50,18.02,'ALARM',dict(size=170,y=1130)),(19.80,20.86,'THE TRAP',dict(size=160,y=300)),(21.72,23.3,HOOK,dict(size=138,y=300))]
CHIP=(14.20,14.80,16.05,1330)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('motor',.0,.16,dict(d=.36,f=62)),('thump',.36,.8),('clink',.38,.35),('crack',.40,.25),W(.98,.55),('motor',1.94,.16,dict(d=.5,f=95)),('thump',2.42,.35),W(2.80,.5),('pop',3.08,.45),W(3.82,.5),('rise',4.1,.2,dict(d=.7,a=60,b=200)),W(5.38,.65),('whoosh',5.7,.35,dict(d=1.4)),W(7.42,.55),
 W(8.52,.5),('scrape',8.7,.16,dict(d=.8)),('thump',9.5,.4),('whoosh',10.0,.4,dict(d=.7)),W(10.88,.5),W(12.0,.5),('motor',12.40,.26,dict(d=1.5,f=58)),('thump',12.44,.8),('crack',12.46,.3),('clink',12.9,.3),W(14.12,.55),
 ('pop',14.22,.6),('tick',14.80,.5),('ding',14.82,.45),W(16.08,.45),('thump',16.8,.3),W(17.04,.45),('tick',17.50,.7),('ding',17.52,.6),('ding',17.80,.4),W(18.14,.5),('thump',18.32,.4),W(19.36,.55),('rise',19.5,.18,dict(d=.6,a=60,b=190)),('motor',20.96,.14,dict(d=.44,f=95)),('thump',21.40,.4),W(21.5,.6)]
DUCK=.75
