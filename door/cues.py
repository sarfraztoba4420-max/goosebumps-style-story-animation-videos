CUT=[0,1.72,3.58,5.25,6.98,9.28,11.90,13.86,17.10,19.34,21.08,24.90,26.90,29.02,31.75]
CAPS=("There's always|a *normal* door,|right next to|a *revolving* door.|And the reason|is *terrible.*|In *1942,*|a nightclub|in Boston|caught *fire.*|The main entrance|was *one*|revolving door.|*Everyone* ran|for it at once.|But the crowd|pressed on|*both* sides,|and it *jammed.*|Nearly|*five hundred*|people died|that night.|So the rules|*changed.*|"
 "Now *every*|revolving door|needs a *normal* one,|right *beside* it.|And modern ones|hide a|*second trick.*|If a crowd|pushes *too hard,*|the wings|*fold flat,*|and let|everyone *out.*")
TAGS=[(5.45,6.95,"1942",dict(size=190,y=300)),(10.36,11.86,"1 DOOR",dict(size=150,y=300,col=(255,225,90))),(17.45,19.30,"492",dict(size=190,y=300,col=(255,214,150)))]
SFX=[('hum',0,.07,dict(d=3.4,f=110)),('whoosh',.05,.24,dict(d=.6)),('ding',.64,.36,dict(f=990)),('pop',.72,.36),('clink',.60,.26,dict(f=1200)),('whoosh',1.72,.28,dict(d=.8)),('whoosh',2.5,.20,dict(d=.7)),
 ('boom',3.66,.45),('hum',3.6,.13,dict(d=1.7,f=58)),('fizz',3.9,.14,dict(d=1.3)),('heart',4.5,.38),('motor',5.3,.05,dict(d=1.6,f=70)),('ding',5.42,.26,dict(f=780)),
 ('hum',7.0,.06,dict(d=1.3,f=100)),('whoosh',8.28,.34,dict(d=.35)),('fizz',8.36,.26,dict(d=.95)),('boom',8.58,.34),('fizz',9.3,.12,dict(d=2.6)),('ding',10.34,.32,dict(f=880)),('heart',10.9,.34),('heart',11.4,.36),
 *[('thump',11.95+.17*i,.26) for i in range(11)],('rise',12.1,.16,dict(d=1.6)),('whoosh',12.6,.22,dict(d=.9)),('scrape',14.05,.22,dict(d=.5)),('thump',14.62,.45),('pop',14.98,.30),('pop',15.32,.30),('scrape',15.7,.22,dict(d=.5)),('thump',16.34,.95),('clink',16.34,.45,dict(f=700)),('boom',16.35,.45),
 ('hum',17.1,.12,dict(d=2.2,f=66)),('ding',17.45,.20,dict(f=440)),('ding',18.36,.14,dict(f=330)),
 ('whoosh',19.36,.22,dict(d=.4)),('scrape',19.88,.32,dict(d=.24)),('scrape',20.13,.30,dict(d=.32)),('ding',20.48,.34,dict(f=1180)),('whoosh',21.1,.20,dict(d=.8)),
 *[('thump',a,.75) for a in(23.10,23.62,24.14)],*[('clink',a,.30,dict(f=1300+150*i)) for i,a in enumerate((23.10,23.62,24.14))],*[('ding',a+.06,.24,dict(f=780+120*i)) for i,a in enumerate((23.10,23.62,24.14))],
 ('hum',24.9,.08,dict(d=1.9,f=120)),('rise',25.4,.12,dict(d=.8)),('clink',26.27,.55,dict(f=1900)),('ding',26.32,.36,dict(f=1180)),*[('thump',27.0+.22*i,.24) for i in range(5)],('scrape',27.7,.20,dict(d=.6)),('scrape',28.4,.24,dict(d=.55)),
 ('crack',29.10,.36),('whoosh',29.10,.50,dict(d=.45)),('clink',29.50,.50,dict(f=1100)),('thump',29.51,.55),*[('pop',29.75+.16*i,.18) for i in range(11)],('ding',31.02,.26,dict(f=1180))]
# the follow ending
CUT.append(35.75);CAPS+='|'+"Look for it,|*next time*|you walk in.|And *follow,*|for the *next* one."
SFX+=[('pop',32.95,.30),('pop',33.35,.30),('whoosh',33.75,.26,dict(d=.35)),('thump',34.15,.6),('pop',34.15,.6),('ding',34.20,.5),('ding',34.32,.38,dict(f=1320)),('pop',34.84,.2)]
