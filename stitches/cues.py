CUT=[0,2.12,6.5,11.42,15.12,19.55,25.5]
CAPS="These stitches|are about to|*disappear.*|When a cut|is too deep|to close|on its own,|a doctor sews|the edges *together.*|Now that|they're touching,|your cells|can *crawl* across,|and fill the gap|with new *collagen.*|But the whole time,|*water* in your body|is breaking|the thread down.|It gets weaker|and weaker,|until it|*falls apart,*|and your body|*soaks it up.*|But there's|a catch.|Healed skin|only ever|gets back,|about *eighty percent*|of its strength."
up=lambda t:'%d%%'%round(80*(lambda q:1-(1-q)**3)(min(max((t-21.3)/2.45,0),1)))
TAGS=[(21.25,25.45,up,dict(size=190,y=330))]
SFX=[('rise',.05,.20,dict(d=1.0)),('fizz',1.0,.16,dict(d=1.3,rate=70,lo=900,hi=2600)),('squish',2.95,.35),('clink',3.05,.12),('squish',3.55,.35),('zipp',3.75,.28,dict(d=.8)),('squish',4.1,.30),('zipp',4.75,.45,dict(d=.95)),('thump',5.72,.55),('tick',5.80,.20,dict(f=900)),('tick',5.93,.20,dict(f=1000)),('tick',6.06,.20,dict(f=1100)),('tick',6.19,.20,dict(f=1200)),
 ('squish',7.7,.35,dict(d=.7)),('squish',8.3,.30,dict(d=.6)),('rise',9.0,.22,dict(d=1.4,a=200,b=520)),('ding',10.35,.14),('fizz',11.6,.14,dict(d=3.4,rate=60)),('crack',13.1,.18,dict(d=.12,f=200)),('crack',13.9,.20,dict(d=.12,f=180)),('crack',14.6,.22,dict(d=.12,f=170)),
 ('hum',15.3,.10,dict(d=1.6,f=60)),('crack',17.12,.45,dict(d=.25,f=110)),('fizz',17.3,.18,dict(d=2.0,rate=70,lo=700,hi=2200)),('thump',19.85,.40,dict(f=70)),('rise',21.2,.26,dict(d=2.5,a=80,b=330)),('thump',23.75,.65,dict(f=80)),('squish',24.4,.40,dict(d=.9))]
# the follow ending
CUT.append(29.95);CAPS+='|'+'You just *learned*|what your *scar*|never told you.|*Follow* for|the next *secret.*'
SFX+=[('pop',28.46,0.75),('ding',28.51,0.55),('ding',28.63,0.4,dict(f=1320)),('rise',27.46,0.1,dict(d=0.9)),('whoosh',28.2,0.4,dict(d=0.35))]
VER='v2'
