CUT=[0,2.40,4.56,7.30,9.46,12.50,14.24,17.10,20.50,21.90,23.08]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="*Pull* your seat belt|*slowly,*|and it *comes.*|*Yank* it,|and it *locks.*|But how does it *know?*|Behind the *panel,*|there's a *spool,*|with a tiny *weight* on it.|Spin it *slowly,*|and *nothing* happens.|Spin it *fast,*|and the *weight*|swings *out,*|and *jams* the teeth.|But *imagine* a crash.|*Follow,*|because there's|a *second* lock.|A little *steel* ball.|When the car|stops *hard,*|the ball *rolls* forward,|and *locks* the belt,|before *you* fly forward.|*Try* it yourself,"
HOOK='WHY DOES\nIT LOCK?'
TAGS=[(-.5,1.62,HOOK,dict(size=138,y=1270)),(3.02,3.44,'LOCKED',dict(size=180,y=1240,col=(255,90,60))),(6.24,7.06,'WEIGHT',dict(size=170,y=280,col=(255,95,70))),(7.86,9.10,'SLOW',dict(size=190,y=280)),(9.70,10.50,'FAST',dict(size=200,y=280,col=(255,200,60))),(11.48,12.24,'LOCKED',dict(size=180,y=270,col=(255,90,60))),(16.0,16.86,'STEEL BALL',dict(size=145,y=270)),(17.76,18.36,'STOP!',dict(size=200,y=270,col=(255,90,60))),(19.72,20.24,'LOCKED',dict(size=180,y=270,col=(255,90,60))),(22.42,24.3,HOOK,dict(size=138,y=1270))]
CHIP=(14.40,15.02,15.80)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),('zipp',.5,.22),('zipp',1.2,.20),W(2.22,.6),('zipp',2.80,.35),('thump',2.96,.8),('clink',2.97,.45),('thump',3.22,.5),W(3.56,.45),W(4.38,.6),('clink',4.82,.4),W(4.86,.4),('ding',5.9,.3),W(5.84,.45),('pop',6.26,.5),W(7.12,.6),('motor',7.5,.10,dict(d=1.6,f=46)),W(9.28,.6),('motor',9.6,.20,dict(d=1.8,f=92)),('rise',9.8,.18,dict(d=1.5,a=90,b=380)),W(10.56,.45),('clink',11.42,.9),('thump',11.42,.8),('crack',11.43,.4),
 W(12.32,.6),('rise',12.7,.25,dict(d=1.2,a=120,b=420)),('boom',13.96,.6),W(14.06,.6),('pop',14.40,.6),('tick',15.02,.5),('ding',15.04,.45),W(15.68,.45),('clink',16.02,.45),('ding',16.2,.35),W(16.92,.6),('boom',17.72,.6),W(18.42,.45),('scrape',18.55,.12,dict(d=.45)),('clink',19.02,.6),('thump',19.66,.8),('clink',19.67,.5),W(20.32,.6),('boom',20.86,.6),W(21.0,.35),W(21.72,.6)]
DUCK=.75
