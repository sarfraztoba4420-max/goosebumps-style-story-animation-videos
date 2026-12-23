CUT=[0,1.72,3.72,5.1,7.2,9.05,11.25,13.95,16.0,19.3,21.65,23.3,25.9]
CAPS="Sometimes,|the needle goes|into your *vein,*|and *straight out*|the other side.|Now there's|a *second hole,*|and blood *leaks*|into the tissue|around it.|That's called|a *blown vein.*|And that's|the *bruise* you see|the next day.|Then, cleanup cells|start *eating*|the spilled blood,|turning it *green,*|and then *yellow.*|So your bruise|*changes color,*|while it's being|*digested.*|But the yellow part|doesn't stay there.|It ends up|in your *gut,*|where it becomes|the thing,|that makes|your *poop brown.*"
GR,YE=(140,235,90),(255,214,60)
TAGS=[(14.46,15.10,'BILIVERDIN',dict(size=112,y=300,col=GR)),(15.22,15.95,'BILIRUBIN',dict(size=112,y=300,col=YE)),(16.15,16.85,'DAY 1',dict(size=150,y=300,col=(214,150,255))),(17.0,17.85,'DAY 6',dict(size=150,y=300,col=GR)),(18.12,19.25,'DAY 10',dict(size=150,y=300,col=YE))]
SFX=[('whoosh',.02,.40,dict(d=.55)),('squish',.50,.30,dict(d=.25)),('pop',.76,.35,dict(f=240)),('squish',.78,.45,dict(d=.35)),('rise',1.0,.24,dict(d=.7,a=140,b=420)),
 ('zipp',1.76,.32,dict(d=.65)),('squish',1.9,.35,dict(d=.5)),('squish',2.36,.35,dict(d=.25)),('crack',2.64,.55,dict(d=.12,f=170)),('thump',2.64,.60),('boom',2.66,.35),
 ('zipp',3.70,.42,dict(d=.55)),('ding',4.42,.24),('squish',4.55,.30,dict(d=.5)),('squish',5.20,.40,dict(d=.9)),('squish',6.10,.36,dict(d=.9)),('heart',5.35,.40),('heart',6.25,.40),
 ('rise',7.25,.30,dict(d=1.45,a=55,b=150)),('squish',7.5,.34,dict(d=1.1)),('thump',8.62,.50,dict(f=65)),
 ('scrape',9.30,.42,dict(d=.52)),('zipp',9.30,.30,dict(d=.50)),('whoosh',9.80,.45,dict(d=.7)),('boom',9.92,.35),
 *[(n,t+d,l,o) for t in(12.55,13.15,13.65) for n,d,l,o in(('squish',-.45,.36,dict(d=.45)),('pop',.18,.40,dict(f=190)))],('hum',11.3,.10,dict(d=2.6,f=60)),
 ('fizz',14.15,.20,dict(d=1.8,rate=70,lo=700,hi=2300)),('pop',14.44,.32,dict(f=330)),('pop',15.18,.34,dict(f=460)),
 ('thump',16.15,.40),('thump',17.0,.40),('thump',18.12,.40),('rise',16.7,.16,dict(d=1.9,a=120,b=360)),
 ('heart',19.55,.42),('heart',20.35,.42),('heart',21.10,.42),('zipp',19.45,.18,dict(d=1.9)),('squish',21.85,.32,dict(d=.6)),('squish',22.45,.32,dict(d=.7)),('fizz',22.0,.14,dict(d=1.2,rate=50)),
 ('whoosh',23.42,.45,dict(d=.6)),('splash',24.0,.45),('pop',24.02,.40,dict(f=260)),('rise',24.05,.24,dict(d=.9,a=130,b=420)),('squish',24.1,.40,dict(d=.8)),('pop',24.60,.32,dict(f=420)),('ding',24.97,.28),('tick',25.34,.25)]
# the follow ending
CUT.append(29.4);CAPS+='|'+"*Sorry.*|You can't|*unlearn* that.|*Follow* for|the next one."
SFX+=[('pop',27.88,0.75),('ding',27.93,0.55),('ding',28.05,0.4,dict(f=1320)),('rise',26.88,0.1,dict(d=0.9)),('whoosh',27.62,0.35,dict(d=0.35))]
