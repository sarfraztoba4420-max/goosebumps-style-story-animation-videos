CUT=[0,2.44,5.90,7.56,9.06,10.92,12.44,14.60,16.50,18.14,20.38,21.45]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="These brushes|are *not* for cleaning|your *shoes.*|*Look* behind them.|There's a *gap,*|between the *moving* steps,|and the *wall.*|*Imagine* the brushes|*weren't* there.|Your foot *drifts*|to the *side.*|The soft *rubber*|*rubs* the wall,|*grips,*|and gets *dragged* in.|*Follow,*|because the fix|just *tickles* you.|The bristles|touch your *shoe* first.|You *feel* it,|and you *move*|your foot *away,*|without even *thinking.*|It's a *warning.*|So *never* forget,"
HOOK='NOT FOR\nSHOES'
TAGS=[(-.5,1.02,HOOK,dict(size=150,y=1290)),(4.0,5.56,'THE GAP',dict(size=180,y=280,col=(255,200,50))),(6.62,7.22,'GONE',dict(size=190,y=280)),(9.80,10.60,'GRIPS',dict(size=190,y=280,col=(255,95,60))),(14.98,16.2,'TICKLE!',dict(size=175,y=270,col=(110,235,255))),(17.30,17.84,'MOVE!',dict(size=190,y=280,col=(110,255,130))),(19.66,20.08,'WARNING',dict(size=170,y=280,col=(255,200,50))),(20.92,22.6,HOOK,dict(size=150,y=1290))]
CHIP=(12.60,13.22,14.24)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('hum',.0,.12,dict(d=2.4,f=58)),('scrape',.2,.10,dict(d=.25)),('scrape',.62,.10,dict(d=.25)),W(.92,.5),('ding',1.3,.3),W(2.26,.6),('scrape',2.9,.08,dict(d=.3)),W(3.54,.45),('motor',3.9,.12,dict(d=1.7,f=50)),W(5.72,.6),('pop',6.52,.6),W(6.56,.4),W(7.38,.6),('scrape',7.8,.12,dict(d=.7)),('thump',8.68,.5),W(8.88,.6),('scrape',9.6,.18,dict(d=.8)),('crack',10.66,.35),('squish',10.7,.4),W(10.74,.6),('thump',11.0,.7),('motor',11.0,.14,dict(d=1.2,f=70)),W(12.26,.6),
 ('pop',12.60,.6),('tick',13.22,.5),('ding',13.24,.45),W(14.42,.6),('scrape',15.05,.08,dict(d=.3)),('scrape',15.5,.08,dict(d=.3)),W(16.32,.6),('scrape',16.7,.08,dict(d=.3)),('whoosh',17.22,.45,dict(d=.35)),('thump',17.66,.6),W(17.96,.6),('ding',18.6,.3),W(19.30,.45),('ding',19.66,.35),W(20.20,.6),('hum',20.6,.12,dict(d=.8,f=58))]
DUCK=.75
CAPY=[(0,1.30,1590),(20.40,22.6,1590)]                                        # clear of the big text
