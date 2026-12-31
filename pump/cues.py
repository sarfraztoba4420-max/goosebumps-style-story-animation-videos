CUT=[0,2.96,5.10,8.32,11.10,12.66,17.96,21.24,22.75]
BLUR=.42
ZOOMCUTS=[]
SEAM=True
CAPS="How does a *gas pump*|know your *tank* is *full?*|It *can't* see *inside.*|But look|at the *tip.*|There's a|tiny *hole.*|While the gas *flows,*|that *hole*|*sucks* in air,|like a *straw.*|*Imagine*|it *wasn't* there.|The gas would *climb*|up the *pipe,*|and *pour* all over|your *shoes.*|*Follow,*|because the trick|is so *simple.*|The gas *rises,*|and *covers* the hole.|*No* more air.|So the *suction*|pulls a rubber *disc,*|the lever *drops,*|and *click.*|Now go *ask*|a *friend,*"
HOOK='HOW DOES\nIT KNOW?'
TAGS=[(-.5,1.62,HOOK,dict(size=116,y=235,x=345)),(4.34,4.98,'TINY HOLE',dict(size=150,y=330)),(6.50,7.90,'AIR',dict(size=200,y=300,col=(150,235,255))),(8.66,9.52,'NO HOLE?',dict(size=150,y=1240)),(16.10,17.50,'BLOCKED!',dict(size=160,y=300)),(18.60,19.60,'PULLS',dict(size=170,y=1250)),(20.88,21.24,'CLICK!',dict(size=200,y=1200)),(21.98,23.9,HOOK,dict(size=116,y=235,x=345))]
CHIP=(12.90,13.50,14.72)
W=lambda t,g=.5,d=.42:('whoosh',t,g,dict(d=d))
SFX=[('motor',.0,.10,dict(d=2.8,f=80)),('pop',.05,.35),W(1.62,.5),('thump',2.02,.3),W(2.78,.6),W(3.0,.4),('pop',3.42,.4),W(4.08,.5),('pop',4.42,.5),W(4.92,.6),('hum',5.2,.10,dict(d=3.0)),W(6.34,.45),('rise',6.6,.14,dict(d=1.0,a=160,b=420)),W(8.12,.6),
 ('pop',8.70,.5),W(9.68,.45),('rise',9.6,.24,dict(d=1.15,a=70,b=330)),('splash',10.78,.22),W(10.92,.6),('splash',11.4,.16),W(12.46,.6),('pop',12.92,.6),('tick',13.50,.5),('ding',13.52,.45),W(14.78,.45),('rise',15.2,.16,dict(d=1.0,a=80,b=220)),('pop',16.12,.55),W(16.98,.45),('thump',17.2,.4),W(17.78,.6),
 ('rise',18.6,.2,dict(d=.8,a=60,b=190)),W(19.64,.45),('clink',20.0,.4),('thump',20.5,.5),('tick',20.90,.9),('crack',20.90,.55),('clink',20.92,.5),W(21.06,.6),W(21.3,.4)]
DUCK=.75
