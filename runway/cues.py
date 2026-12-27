CUT=[0,3.10,7.82,8.98,11.44,13.90,16.36,18.76,22.40,23.15]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="These *lights*|beside the *runway*|are built to *break.*|On *purpose.*|*Imagine*|they *weren't.*|A plane *slides*|off the runway,|and hits a *solid*|*steel* post.|It could *rip* off|a *wheel,*|or *tear* open|a *wing,*|where the *fuel* is.|*Follow,*|because the fix|is one *weak* spot.|Each light stands|on a *neck*|with a thin *groove.*|*Strong* enough|for *wind,*|and *jet* blast.|But hit it|with a *plane,*|and it *snaps*|clean *off,*|and the plane|*rolls* on.|That's why,"
HOOK='BUILT\nTO BREAK?'
TAGS=[(-.5,2.00,HOOK,dict(size=128,y=300)),(3.60,4.36,'IMAGINE\nSOLID STEEL',dict(size=112,y=270)),(10.60,11.20,'FUEL',dict(size=190,y=250)),(15.40,16.22,'THIN GROOVE',dict(size=124,y=270)),(17.40,18.45,'JET BLAST',dict(size=140,y=260)),(20.10,20.90,'SNAP!',dict(size=210,y=250)),(22.62,24.3,HOOK,dict(size=128,y=300))]
CHIP=(11.50,12.08,13.40)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('pop',.05,.35),('motor',.0,.12,dict(d=3.0,f=70)),W(.55,.45),W(1.5,.5),('pop',1.68,.45),('tick',1.9,.35),('crack',2.44,.6),('clink',2.46,.3),W(2.86,.6),
 ('boom',3.36,.4),('motor',3.9,.16,dict(d=3.1,f=74,g=.4)),W(4.1,.45),('scrape',4.7,.28,dict(d=1.3)),W(5.78,.55),('rise',6.2,.22,dict(d=.85,a=70,b=300)),('boom',7.10,.8),('crack',7.10,.8),('clink',7.12,.55),W(7.60,.45),
 ('crack',7.94,.8),('boom',7.94,.6),('scrape',8.0,.3,dict(d=.7)),('thump',8.62,.5),W(8.72,.6),
 ('scrape',9.1,.42,dict(d=1.0)),('crack',9.14,.5),W(10.06,.25),('scrape',10.1,.10,dict(d=1.0)),('splash',10.78,.30),('fizz',10.7,.12,dict(d=.9,rate=60,lo=300,hi=1500)),W(11.18,.6),
 ('pop',11.52,.6),('tick',12.08,.5),('ding',12.10,.5),W(12.46,.45),('pop',12.88,.5),W(13.66,.5),
 W(14.9,.45),('pop',15.30,.45),('tick',15.6,.4),W(16.12,.5),('whoosh',16.5,.4,dict(d=1.0)),('whoosh',17.3,.34,dict(d=1.3)),('motor',17.4,.13,dict(d=1.25,f=120,g=.3)),W(18.5,.6),
 ('rise',19.2,.22,dict(d=.8,a=70,b=320)),('crack',20.02,.9),('clink',20.03,.55),('pop',20.05,.4),('clink',20.55,.25),W(20.72,.5),('motor',20.9,.14,dict(d=1.5,f=74)),('ding',21.6,.35),W(22.12,.6)]
DUCK=.75
