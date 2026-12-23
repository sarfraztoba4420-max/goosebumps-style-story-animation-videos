CUT=[0,3.0,5.52,7.36,9.88,13.34,16.12,20.3,22.5,24.8]
CAPS="If you|leave a *splinter* in,|your body|goes to *war* with it.|White blood cells|rush in,|and try to *eat* it.|But they can't|digest *wood.*|So they *die,*|and pile up|into *pus.*|And sometimes,|that *pressure*|pushes the splinter|right back *out.*|But if it's|too deep,|your body|tries *plan B.*|The cells|*melt together*|into *giant* cells,|and build a *wall*|around it.|So now,|the splinter|is a *prisoner.*|And it can stay|*locked* in there,|for *years.*"
def yr(t): return '1 YEAR' if t<23.3 else '2 YEARS' if t<24.0 else '3 YEARS'
TAGS=[(15.04,16.05,'PLAN B',dict(size=170,y=330)),(22.62,23.3,yr,dict(size=150,y=330)),(23.3,24.0,yr,dict(size=150,y=330)),(24.0,24.8,yr,dict(size=150,y=330))]
SFX=[('scrape',.05,.30,dict(d=.7)),('squish',.35,.45),('heart',1.1,.30),('heart',1.67,.36),('boom',1.93,.50),('heart',2.3,.42),('rise',2.5,.20,dict(d=.6)),('squish',3.75,.30,dict(d=.6)),('pop',3.95,.22),('pop',4.1,.22,dict(f=380)),('pop',4.22,.22,dict(f=300)),('pop',4.35,.22,dict(f=420)),('pop',4.5,.20,dict(f=350)),('squish',4.7,.40,dict(d=.25)),('squish',5.0,.40,dict(d=.25)),
 ('squish',5.6,.45,dict(d=.7)),('fizz',5.8,.16,dict(d=1.2,rate=55)),('pop',6.42,.55,dict(f=210,d=.16)),('rise',7.4,.14,dict(d=.5,a=300,b=140)),('thump',8.05,.22),('thump',8.22,.22,dict(f=80)),('thump',8.38,.24),('thump',8.55,.22,dict(f=85)),('thump',8.7,.24),('squish',8.7,.50,dict(d=.9)),
 ('heart',10.0,.35),('heart',10.45,.40),('rise',10.6,.30,dict(d=1.45,a=70,b=280)),('squish',11.05,.4,dict(d=.25)),('squish',11.43,.4,dict(d=.25)),('squish',11.77,.45,dict(d=.25)),('pop',12.03,.80,dict(f=180,d=.18)),('splash',12.06,.45),('fizz',12.3,.14,dict(d=.9,rate=50)),('whoosh',12.15,.5,dict(f=1500)),
 ('whoosh',13.45,.35,dict(d=.9,f=500)),('ding',15.06,.20,dict(f=880)),('squish',15.3,.35,dict(d=.7)),('squish',16.6,.50,dict(d=.9)),('squish',17.4,.45,dict(d=.8)),('zipp',18.6,.30,dict(d=.7)),('zipp',19.1,.28,dict(d=.7)),
 *[('thump',20.80+.2*i,.42,dict(f=110)) for i in range(6)],*[('clink',20.80+.2*i,.10,dict(f=900)) for i in range(6)],('boom',21.80,.45),('tick',22.62,.30,dict(f=1200)),('tick',23.3,.30,dict(f=1200)),('tick',24.0,.32,dict(f=1200))]
# the follow ending
CUT.append(28.2);CAPS+='|'+'So *follow,*|before your *body*|hides something *else*|from you.'
SFX+=[('pop',25.62,0.75),('ding',25.67,0.55),('ding',25.79,0.4,dict(f=1320)),('rise',24.62,0.1,dict(d=0.9)),('whoosh',25.35,0.4,dict(d=0.35))]
VER='v2'
