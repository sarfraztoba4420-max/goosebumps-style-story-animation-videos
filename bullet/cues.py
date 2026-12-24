CUT=[0,1.66,4.20,6.60,8.12,10.42,12.22,14.98,17.60,19.45,22.45,24.55,27.05,29.75]
CAPS=("Fire a rifle|*straight up,*|and the bullet|climbs more than|a *mile* and a half.|Then, for|one moment,|it *stops.*|Now it has|to *come back.*|It falls at about|*two hundred*|miles an hour,|and that can still|*break* your skin.|But almost nobody|aims *perfectly* straight.|"
 "Tilt it|just a *little,*|and the bullet|*never* stops.|It keeps *spinning,*|*nose first,*|and comes down|much *faster,*|maybe a *mile* away.|One *New Year's*|in Puerto Rico,|*falling* bullets|were blamed for|*nineteen* injuries.|And whoever fired,|may *never know.*")
TAGS=[(1.80,4.18,lambda t:f"{int(round(9000*(1-(1-min(max((t-1.7)/2.1,0),1))**1.8)/50)*50):,} FT",dict(size=140,y=300)),(5.80,6.58,"0 MPH",dict(size=170,y=300,col=(255,225,90))),
 (8.30,10.40,lambda t:f"{int(200*min(max((t-8.2)/1.05,0),1)):d} MPH",dict(size=170,y=300,col=(255,120,80))),(24.98,27.03,lambda t:str(min(max(int((t-24.92)/.080)+1,1),19)),dict(size=230,y=290,col=(255,110,90)))]
SFX=[('boom',.02,.60),('crack',.02,.40),('whoosh',.05,.45,dict(d=1.1)),('rise',.2,.12,dict(d=1.3)),('whoosh',1.62,.30,dict(d=.6)),('whoosh',2.05,.26,dict(d=.7)),('hum',1.7,.08,dict(d=2.4,f=110)),('rise',2.9,.12,dict(d=1.1)),
 ('hum',4.2,.10,dict(d=2.3,f=68)),('heart',4.55,.30),('ding',5.78,.42,dict(f=660)),('ding',5.94,.26,dict(f=880)),('whoosh',6.62,.22,dict(d=.8)),('pop',6.84,.45),
 ('whoosh',8.08,.42,dict(d=1.0)),('whoosh',9.1,.30,dict(d=1.0)),('hum',8.2,.10,dict(d=2.1,f=140)),('whoosh',10.55,.36,dict(d=.75)),('thump',11.32,.36),('boom',11.33,.12),('squish',11.34,.14,dict(d=.3)),
 ('whoosh',12.30,.28,dict(d=.35)),('ding',12.70,.24,dict(f=880)),*[('zipp',13.32+.085*i,.13,dict(d=.12)) for i in range(0,13,2)],
 ('scrape',15.05,.18,dict(d=.35)),('ding',15.24,.24,dict(f=780)),('whoosh',15.48,.44,dict(d=.9)),('whoosh',16.7,.22,dict(d=.8)),('motor',17.62,.10,dict(d=1.7,f=120,g=60)),('whoosh',17.6,.30,dict(d=.8)),('whoosh',18.6,.26,dict(d=.8)),
 ('whoosh',19.45,.34,dict(d=1.2)),('rise',20.2,.14,dict(d=2.1)),('whoosh',21.1,.32,dict(d=1.2)),
 *[('boom',a+.03,k) for a,k in((22.62,.40),(23.12,.22),(23.62,.10),(23.95,.42))],*[('fizz',a+.12,.16,dict(d=.7)) for a in(22.62,23.12,23.95)],
 *[('tick',24.92+.08*i,.34,dict(f=900+40*i)) for i in range(19)],*[('thump',24.92+.24*i,.22) for i in range(6)],('ding',26.42,.34,dict(f=990)),
 ('clink',27.10,.22,dict(f=1500)),('clink',27.42,.20,dict(f=1700)),('scrape',27.2,.12,dict(d=.8)),('boom',27.38,.20),('boom',27.98,.20),('boom',28.88,.20),('hum',27.1,.09,dict(d=2.5,f=62))]
# the follow ending
CUT.append(33.25);CAPS+='|'+"So stick to|*fireworks.*|And *follow,*|for the *next* one."
SFX+=[('fizz',29.85,.12,dict(d=1.6)),('whoosh',31.15,.32,dict(d=.45)),('pop',31.60,.7),('ding',31.65,.5),('ding',31.77,.38,dict(f=1320)),('boom',31.72,.42),('fizz',31.8,.20,dict(d=1.1)),('boom',32.05,.20)]
