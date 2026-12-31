CUT=[0,1.92,4.02,5.22,8.50,10.90,12.70,15.36,17.00,20.24,21.66,23.08]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="The *hook* on your|tape *measure*|is *loose.*|*Don't* fix it.|It's loose|on *purpose.*|*Imagine*|it was *tight.*|*Push* it|against a *wall,*|and the hook's|own *thickness*|gets in the *way.*|So every *shelf*|you cut|is a little *too short.*|*Follow,*|because the fix|is *tiny.*|The *holes* are|a bit *too long,*|so the hook|can *slide.*|*Push,*|and it slides *in.*|*Pull,*|and it slides *out,*|by *exactly* its|own *thickness.*|So *zero*|is *always* zero.|And *that's* why,"
HOOK="DON'T FIX\nTHIS"
TAGS=[(-.5,1.50,HOOK,dict(size=138,y=1110)),(4.36,5.06,'TIGHT?',dict(size=170,y=300)),(7.00,8.22,'TOO SHORT',dict(size=150,y=300,col=(255,90,70))),(9.36,9.78,'GAP!',dict(size=190,y=300)),(12.92,14.0,'TOO LONG',dict(size=150,y=300)),(16.30,16.86,'ZERO',dict(size=190,y=300,col=(110,255,130))),(17.84,18.4,'ZERO',dict(size=190,y=300,col=(110,255,130))),(18.76,20.0,'SAME\nTHICKNESS',dict(size=130,y=290)),(22.24,24.2,HOOK,dict(size=138,y=1110))]
CHIP=(10.98,11.56,12.52)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
CL=lambda a,b:[('clink',a+.13+.26*i,.42 if i%2 else .30) for i in range(int((b-a)/.26))]
SFX=CL(0,1.62)+[W(1.72,.6),('thump',2.62,.35),W(3.84,.6),('tick',4.42,.6),('tick',4.56,.6),('tick',4.70,.6),W(5.04,.6),('whoosh',5.3,.3,dict(d=.4)),('thump',5.72,.7),('clink',5.73,.45),W(6.46,.45),('pop',6.80,.5),W(8.30,.6),('pop',8.98,.4),W(9.66,.45),('scrape',9.98,.16,dict(d=.34)),('thump',10.32,.8),('crack',10.33,.5),('clink',10.52,.4),W(10.72,.6),
 ('pop',11.0,.6),('tick',11.56,.5),('ding',11.58,.45),W(12.52,.6),W(14.12,.45),('scrape',14.6,.10,dict(d=.3)),('scrape',14.9,.10,dict(d=.3)),W(15.18,.6),('scrape',16.0,.16,dict(d=.34)),('clink',16.36,.55),('ding',16.40,.35),W(16.84,.6),('scrape',17.38,.16,dict(d=.4)),('clink',17.80,.55),('ding',17.86,.35),W(18.12,.45),('pop',18.72,.4),W(20.06,.6),('ding',20.9,.4),W(21.46,.6)]+CL(21.9,23.0)
DUCK=.75

CAPY=[(0,1.70,1565),(22.10,24.5,1565)]                                         # below the hook, which is what the first line is about
