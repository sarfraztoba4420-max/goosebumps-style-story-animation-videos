CUT=[0,1.92,3.34,5.46,8.62,9.98,12.20,13.88,17.38,19.02,22.96,24.90,27.70]
CAPS=("This dog walks|like a *human.*|And *nobody*|taught him.|When he was|a *puppy,*|he was hit|by a *car.*|He lost one|*front leg,*|and the other was|*badly hurt.*|So he got|a *wheelchair.*|But one day,|he just *stood up,*|and *walked.*|And here's the|*strange* part.|Years ago,|a *goat* was born|that couldn't use|its *front legs.*|So it learned|to *hop on two.*|"
 "And when|a scientist|looked *inside,*|its *bones* had|*changed shape.*|Its *hips,*|its *legs,*|even its *muscles,*|had *rebuilt*|themselves|for *standing.*")
TAGS=[(19.15,20.15,"1942",dict(size=180,y=215))]
SFX=[*[('thump',.12+.25*i,.20) for i in range(7)],('ding',.55,.24,dict(f=880)),('whoosh',1.9,.22,dict(d=.5)),*[('tick',2.0+.21*i,.22,dict(f=500)) for i in range(6)],('pop',2.45,.34),
 ('squish',3.62,.10,dict(d=.15)),('motor',3.9,.08,dict(d=1.2,f=70,g=80)),('rise',4.3,.05,dict(d=1.0)),('scrape',5.15,.26,dict(d=.28)),('boom',5.42,.16),('hum',5.5,.10,dict(d=1.5,f=66)),
 ('rise',6.25,.12,dict(d=.7,a=700,b=300)),('whoosh',6.55,.24,dict(d=.7)),('heart',7.25,.42),('heart',7.85,.42),
 ('whoosh',8.6,.24,dict(d=.6)),('scrape',8.7,.10,dict(d=1.1)),('clink',9.2,.34,dict(f=1500)),('ding',9.25,.24,dict(f=780)),
 ('rise',10.1,.22,dict(d=.85)),('clink',10.4,.24,dict(f=1200)),('scrape',10.5,.12,dict(d=.8)),('ding',10.94,.42,dict(f=990)),('ding',11.08,.30,dict(f=1320)),*[('thump',11.45+.25*i,.22) for i in range(3)],
 ('pop',12.5,.34),('hum',12.3,.07,dict(d=1.4,f=90)),('whoosh',13.85,.24,dict(d=.6)),('thump',15.95,.34),('heart',16.3,.32),('thump',17.2,.28),
 *[('whoosh',17.62+.571*i,.24,dict(d=.35)) for i in range(3)],*[('thump',17.95+.571*i,.44) for i in range(2)],
 ('hum',19.0,.12,dict(d=3.8,f=70)),('zipp',19.95,.30,dict(d=1.0)),('ding',20.95,.30,dict(f=1180)),('ding',21.2,.34,dict(f=660)),('boom',21.2,.26),
 ('ding',23.04,.36,dict(f=780)),('ding',23.92,.36,dict(f=990)),('squish',25.0,.34,dict(d=.5)),('ding',25.05,.30,dict(f=1180)),('heart',25.75,.34),('heart',26.3,.34),('rise',25.6,.12,dict(d=1.3))]
# the follow ending
CUT.append(30.6);CAPS+='|'+"If he can|*stand up,*|you can|hit *follow.*"
SFX+=[('whoosh',28.75,.30,dict(d=.4)),('squish',29.16,.20,dict(d=.15)),('pop',29.18,.75),('ding',29.23,.5),('ding',29.35,.38,dict(f=1320))]
