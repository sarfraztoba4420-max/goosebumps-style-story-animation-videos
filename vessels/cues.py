CUT=[0,3.95,5.35,8.95,11.15,13.2,15.75,18.3,20.35,22.42,24.3,26.95]
CAPS="You've heard that|your *blood vessels*|could wrap|around the *Earth,*|more than *twice.*|It's *not true.*|A hundred years ago,|a scientist|did the *math*|for an *imaginary* man,|with *fifty kilos*|of pure *muscle.*|And everyone|just kept *repeating* it.|When scientists|*redid* the math|for a *normal* body,|it *shrank*|to less than|*halfway* around.|But here's|the *crazy* part.|Nearly all of it|is vessels *so thin,*|that your blood cells|have to *bend,*|and *squeeze* through,|*one at a time.*"
def up(t): return f"{int(100000*min(max(t-.25,0)/3.0,1)**1.2)//1000*1000:,} KM"
def down(t):
    k=min(max((t-16.05)/1.2,0),1);k=k*k*(3-2*k);v=int(100000-80000*k);return f"{v//1000*1000:,} KM" if k<1 else 'UNDER 20,000 KM'
TAGS=[(.25,3.95,up,dict(size=120,y=300)),(9.24,11.1,'50 KG',dict(size=190,y=300)),(15.85,18.3,down,dict(size=105,y=300)),(20.95,22.42,'10x THINNER\nTHAN A HAIR',dict(size=112,y=330))]
SFX=[('whoosh',.05,.5,dict(d=1.1,f=500)),('squish',.3,.35,dict(d=.9)),('whoosh',1.2,.45,dict(d=1.0,f=550)),('squish',1.5,.32,dict(d=.8)),('whoosh',2.35,.45,dict(d=1.0,f=600)),('rise',.3,.20,dict(d=3.0)),('ding',3.28,.22),
 ('thump',4.33,.9),('boom',4.33,.60),('crack',4.34,.55),*[('pop',4.4+.05*i,.22,dict(f=250+40*((i*5)%7))) for i in range(9)],
 *[('scrape',5.5+.33*i,.17,dict(d=.24)) for i in range(9)],('scrape',8.05,.17,dict(d=.35)),('scrape',8.42,.17,dict(d=.3)),('ding',8.4,.10,dict(f=880)),
 ('pop',9.24,.6,dict(f=170,d=.16)),('squish',9.24,.5,dict(d=.35)),('pop',9.66,.6,dict(f=150,d=.16)),('squish',9.66,.5,dict(d=.35)),('boom',10.34,.55),('pop',10.34,.7,dict(f=130,d=.2)),
 *[('pop',a+.05,.42,dict(f=320+60*i)) for i,a in enumerate((11.28,11.72,12.12))],*[('pop',12.22+.066*i,.26,dict(f=360+45*((i*5)%8))) for i in range(12)],
 ('hum',13.7,.20,dict(d=1.5,f=90)),('rise',13.75,.20,dict(d=1.4,a=520,b=180)),('squish',14.2,.4,dict(d=.8)),('ding',15.22,.25),
 ('zipp',16.05,.45,dict(d=1.15)),('rise',16.05,.25,dict(d=1.15,a=420,b=90)),('pop',17.24,.5,dict(f=240)),('ding',17.3,.2,dict(f=990)),
 *[('heart',18.4+.62*i,.42) for i in range(3)],('whoosh',18.4,.45,dict(d=1.7,f=420)),('whoosh',20.4,.40,dict(d=1.8,f=380)),('pop',20.97,.4),
 ('squish',22.5,.45,dict(d=.7)),('squish',23.3,.50,dict(d=.7)),('pop',23.9,.35,dict(f=200,d=.14)),*[('squish',24.4+.54*i,.42,dict(d=.42)) for i in range(4)],*[('pop',24.62+.54*i,.40,dict(f=210+25*i,d=.13)) for i in range(4)],('heart',26.2,.35)]
# the follow ending
CUT.append(31.4);CAPS+='|'+'You just *outsmarted*|a *hundred* year|old *myth.*|*Follow* for|the next one.'
SFX+=[('pop',29.77,0.75),('ding',29.82,0.55),('ding',29.94,0.4,dict(f=1320)),('rise',28.77,0.1,dict(d=0.9)),('squish',29.75,0.5,dict(d=0.4)),('whoosh',29.5,0.4,dict(d=0.35))]
