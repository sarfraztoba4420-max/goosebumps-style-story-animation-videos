CUT=[0,3.1,5.62,7.5,9.0,10.28,12.95,15.75,17.35,18.42,20.45,21.95,23.45,25.5]
CAPS="This saw|can feel|the difference|between *wood,*|and *your finger.*|A tiny|*electrical signal*|runs through|the *blade.*|Wood barely|changes it.|But *skin* does.|And the moment|it *touches* you,|a block of|*aluminum* slams|into the *teeth.*|The blade stops|in about|*five thousandths*|of a second,|and drops|*under the table.*|It *wrecks* the blade,|but you|*walk away*|with a *scratch.*|To test it,|the inventor|used a *hot dog.*|And then,|he used|*his own finger.*"
CLK=lambda t:'%.3f s'%(.005*min(max((t-13.05)/2.43,0),1)**1.15)
TAGS=[(6.05,7.45,'WOOD',dict(size=120,y=300,col=(120,255,150))),(7.90,8.95,'SKIN',dict(size=120,y=300,col=(255,90,70))),(13.05,15.72,CLK,dict(size=170,y=300))]
SFX=[('motor',0,.17,dict(d=3.1,f=120,g=300)),('fizz',.02,.15,dict(d=1.75,rate=160,lo=1600,hi=6500)),('scrape',.05,.10,dict(d=1.6)),('whoosh',1.55,.30,dict(d=.5)),('rise',2.0,.26,dict(d=1.0,a=180,b=520)),
 ('zipp',3.30,.30,dict(d=.8)),('hum',3.55,.24,dict(d=2.0,f=110)),*[('pop',3.78+.34*i,.20,dict(f=330+60*i)) for i in range(5)],('rise',4.55,.20,dict(d=.8,a=240,b=620)),
 ('hum',5.62,.18,dict(d=2.2,f=150)),('fizz',6.1,.26,dict(d=1.35,rate=120,lo=1400,hi=5200)),('ding',6.62,.16,dict(f=880)),('zipp',7.86,.62,dict(d=.7)),('crack',7.87,.42,dict(d=.18,f=240)),('boom',7.88,.34),('hum',7.95,.26,dict(d=1.0,f=75)),
 ('rise',9.05,.24,dict(d=.62,a=120,b=460)),('heart',9.10,.42),('zipp',9.66,.55,dict(d=.35)),('tick',9.66,.50,dict(f=2400)),('heart',9.95,.46),
 ('fizz',10.45,.30,dict(d=.38,rate=140,lo=2200,hi=7000)),('pop',10.80,.40),('whoosh',10.88,.42,dict(d=.3)),('thump',11.12,1.0),('crack',11.12,.90,dict(d=.35,f=110)),('boom',11.13,.62),('clink',11.15,.40,dict(f=1500)),('scrape',11.2,.42,dict(d=1.5)),*[('clink',a,.18,dict(f=f)) for a,f in((11.5,2300),(11.8,1900),(12.2,2600),(12.6,2100))],
 *[('tick',13.05+.30*i,.24,dict(f=1500)) for i in range(8)],('motor',13.0,.24,dict(d=2.45,f=95,g=28)),('crack',15.48,.62,dict(d=.22,f=130)),('thump',15.48,.72),
 ('whoosh',15.90,.50,dict(d=.35)),('thump',16.08,.92),('boom',16.09,.46),('fizz',16.1,.14,dict(d=.9,rate=60)),('pop',16.70,.20),
 ('thump',17.42,.70),('crack',17.55,.50,dict(d=.3,f=120)),('clink',17.62,.36),*[('clink',a,.18,dict(f=f)) for a,f in((17.85,2400),(18.02,1900),(18.2,2700))],
 ('pop',18.66,.26),('whoosh',18.92,.28,dict(d=.35)),('squish',19.22,.26,dict(d=.2)),('ding',19.56,.32),
 ('motor',20.45,.24,dict(d=2.15,f=115,g=115)),('squish',22.30,.18,dict(d=.25)),('thump',22.60,1.0),('crack',22.60,.80,dict(d=.25,f=120)),('boom',22.61,.50),('ding',23.02,.22),
 ('motor',23.45,.24,dict(d=1.45,f=115,g=135)),('heart',23.62,.42),('heart',24.10,.46),('heart',24.50,.50),('rise',23.6,.26,dict(d=1.3,a=150,b=560)),('thump',24.90,1.0),('crack',24.90,.80,dict(d=.25,f=120)),('boom',24.91,.50),('ding',25.12,.24)]
# the follow ending
CUT.append(27.95);CAPS+='|'+'Now use|*your* finger,|and hit *follow.*'
SFX+=[('pop',26.98,0.75),('ding',27.03,0.55),('ding',27.15,0.4,dict(f=1320)),('rise',25.98,0.1,dict(d=0.9)),('whoosh',26.72,0.35,dict(d=0.35))]
