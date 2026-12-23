CUT=[0,2.9,5.5,7.4,10.0,12.45,13.5,15.1,16.2,18.2,20.5,22.2,23.6,26.4]
CAPS=("This little|*flap of skin*|has its own|*blood supply.*|Skin tags *grow*|where your skin|keeps *rubbing*|together,|like your *neck,*|and your *armpits.*|"
 "Inside,|it's just|loose *collagen,*|hanging from|a *thin stalk,*|with tiny|*blood vessels.*|It's *harmless.*|But if the stalk|gets *twisted,*|the blood is|*cut off,*|and it turns|*black,*|and *falls off.*|"
 "*Doctors* do|the same thing|on *purpose.*|But if you|*suddenly* get|a *lot* of them,|check your|*blood sugar.*|They can be|an *early sign*|of *insulin*|problems.")
TAGS=[(6.0,6.62,"NECK",dict(size=130,y=300)),(6.70,7.38,"ARMPIT",dict(size=130,y=300)),(8.88,9.95,"COLLAGEN",dict(size=110,y=300,col=(255,214,205))),
 (22.35,23.58,"FASTING TEST",dict(size=96,y=235,col=(255,255,255))),(23.02,23.58,"HIGH",dict(size=170,y=1200,col=(255,84,60))),(24.95,26.35,"INSULIN",dict(size=130,y=290,col=(255,206,70)))]
SFX=[('whoosh',.18,.40,dict(d=.3)),('squish',.40,.55,dict(d=.25)),('rise',1.10,.20,dict(d=.7)),('heart',1.45,.55),('heart',2.05,.60),('squish',1.6,.20,dict(d=.9)),
 *[('scrape',3.0+.476*i,.20,dict(d=.30)) for i in range(4)],('pop',3.95,.45),('squish',4.6,.35,dict(d=.5)),('ding',6.0,.30,dict(f=990)),*[('pop',5.64+.05*i,.18) for i in range(8)],('whoosh',6.15,.35,dict(d=.4)),('ding',6.72,.32,dict(f=1180)),*[('pop',6.74+.05*i,.18) for i in range(8)],
 ('zipp',7.62,.40,dict(d=.45)),('squish',7.9,.40,dict(d=.5)),('pop',8.88,.40),('whoosh',10.0,.35,dict(d=.45)),('rise',10.7,.18,dict(d=.6)),('heart',11.1,.50),('heart',11.65,.50),('heart',12.15,.45),
 ('pop',12.84,.70),('ding',12.88,.50),('squish',12.55,.35,dict(d=.4)),('zipp',14.05,.45,dict(d=.9)),('scrape',14.3,.25,dict(d=.6)),('rise',13.9,.25,dict(d=1.1,a=90,b=330)),
 ('heart',15.15,.36),('heart',15.50,.30),('thump',15.86,.45),('boom',15.87,.28),('fizz',16.2,.22,dict(d=1.0)),('hum',16.2,.16,dict(d=1.3,f=60)),('crack',17.50,.70,dict(d=.2,f=150)),('whoosh',17.55,.45,dict(d=.45)),('thump',18.0,.45),
 ('clink',18.35,.35,dict(f=2300)),('zipp',19.05,.50,dict(d=.65)),('squish',19.6,.45,dict(d=.25)),('ding',19.95,.28,dict(f=880)),*[('pop',20.62+1.30*(i/46)**.75,.20+.10*(i%3)/3) for i in range(0,46,2)],('rise',20.6,.25,dict(d=1.5)),
 ('squish',22.50,.35,dict(d=.2)),*[('tick',22.64+.075*i,.45) for i in range(5)],*[('ding',a,.38,dict(f=1760,d=.12)) for a in(23.03,23.17,23.31)],
 ('clink',24.18,.55,dict(f=1500)),*[('clink',24.30+.21*i,.28,dict(f=900+60*(i%3))) for i in range(6)],*[('thump',24.05+.052*i,.10+.05*(i%2)) for i in range(0,34,2)]]
# the follow ending
CUT.append(30.85);CAPS+='|'+'Your body|is full of *secrets*|like this.|*Follow,*|and you\'ll know|them *first.*'
SFX+=[('pop',29.16,.75),('ding',29.21,.55),('ding',29.33,.40,dict(f=1320)),('rise',28.16,.10,dict(d=.9)),('whoosh',28.9,.4,dict(d=.35)),('thump',29.16,.4)]
