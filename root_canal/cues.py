CUT=[0,5.0,9.8,13.3,16.9,25.3,28.0,33.9,40.2,45.7,51.75,56.4,61.35,65.35,70.35,77.75,84.8,92.65,101.55,109.25,118.75,121.35,129.85,136.95,146.4,151.9,155.6,164.1,168.4,178.8,182.6,188.55,200.0,208.5,220.1,231.9,239.55]
SAT,CON,GLOW,EXP=1.18,.16,.40,1.13
TURN=120
W,YE,RD,BL,GN=(255,255,255),(255,214,60),(255,104,88),(130,220,255),(140,235,160)
HEAD=[(10.1,16.7,'ROOT CANAL','How dentists save a dying tooth'),(17.0,24.9,'INSIDE A TOOTH','Enamel, dentin and pulp'),(45.9,51.5,'HOW IT STARTS','Bacteria turn sugar into acid'),(61.5,70.1,'THE PROBLEM','The pulp has no room to swell'),
 (77.9,84.6,'THE COLD TEST','Can the pulp still recover?'),(93.0,101.3,'THE TRAP','No pain does not mean healed'),(109.4,118.6,'ANTIBIOTICS','Why medicine alone is not enough'),
 (121.4,129.7,'STEP 1','Numb and isolate the tooth'),(129.95,136.8,'STEP 2','Open the tooth'),(137.05,151.7,'STEP 3','Remove the pulp, shape the canals'),(152.0,163.9,'STEP 4','Wash the canals'),(164.2,178.6,'STEP 5','Dry, fill and seal'),(178.9,188.4,'STEP 6','Filling and crown'),
 (188.8,199.8,'LIFE WITHOUT A PULP','Fed by the tissues around the root'),(200.2,208.2,'DOES IT HURT?','Little pain, then a few tender days'),(208.6,219.8,'DOES IT LAST?','For most teeth, yes'),(220.3,231.7,'WARNING','Go to the emergency room',RD)]
LAB=[(19.8,23.9,'enamel','ENAMEL',(.14,.20)),(24.3,25.25,'dentin','DENTIN',(.14,.40)),
 (29.6,33.8,'pulp','PULP',(.86,.16)),(31.9,33.8,'nerve','NERVES',(.86,.42)),(32.6,33.8,'artery','BLOOD VESSELS',(.15,.42)),(38.0,40.1,['cm','cd'],'ROOT CANALS',(.50,.80)),
 (42.4,45.6,['r1','r2'],'TWO ROOTS',(.80,.90)),(43.9,45.6,['c1','c2','c3'],'THREE CANALS',(.18,.55)),(48.2,51.6,'bact','BACTERIA',(.16,.30)),(50.6,51.6,'acid','ACID',(.84,.32)),
 (55.2,56.3,'cav','CAVITY',(.84,.22)),(59.5,61.2,'inf','INFLAMED PULP',(.22,.18)),(68.0,70.2,'wall','HARD DENTIN',(.13,.52)),
 (70.8,72.1,'press','PRESSURE RISES',(.50,.84),RD),(72.2,73.5,'sq','VESSELS SQUEEZED',(.20,.62)),(74.0,75.5,'ner','NERVE FIRES',(.80,.66),YE),
 (100.1,101.4,'pulp','PULP HAS DIED',(.20,.24)),(102.2,104.2,'bug','BACTERIA',(.84,.30)),(105.2,107.1,'abs','PUS',(.88,.36)),(107.5,109.1,'abs','ABSCESS',(.88,.36),RD),
 (111.9,113.4,'drug','MEDICINE IN THE BLOOD',(.22,.56),BL),(113.6,118.6,'block','NO BLOOD SUPPLY INSIDE',(.50,.42),YE),
 (123.2,124.5,'numb','NUMB AREA',(.60,.88),BL),(126.6,129.7,'dam','RUBBER DAM',(.16,.30)),(135.3,136.8,'cham','PULP CHAMBER',(.20,.66)),
 (138.9,141.6,'file','FLEXIBLE FILE',(.16,.52)),(143.9,146.2,'file2','SMOOTH FUNNEL',(.84,.52)),(148.9,151.7,'tip','FILE STOPS HERE',(.22,.46),YE),(150.6,151.7,'apex','ROOT TIP',(.78,.80)),
 (153.4,155.5,'wall','LEFTOVER BACTERIA',(.22,.30)),(157.5,163.3,'bl','SODIUM HYPOCHLORITE',(.82,.30),BL),(167.0,168.3,'paper','PAPER POINTS',(.20,.20)),
 (170.9,176.2,'gp','GUTTA-PERCHA',(.86,.40)),(172.6,176.2,'seal','SEALER',(.12,.60)),(181.5,182.5,'fil','FILLING',(.84,.20)),(184.2,188.4,'crown','CROWN',(.20,.24)),
 (194.6,196.6,'pdl','LIVING TISSUE\nAROUND THE ROOT',(.17,.36)),(222.6,231.6,'face','FEVER +\nSWOLLEN FACE',(.17,.42)),(225.4,231.6,'air','TROUBLE BREATHING\nOR SWALLOWING',(.80,.70)),(235.6,237.5,'inf','THE INFECTION',(.84,.62),RD)]
BIG=[(26.4,27.9,'MICROSCOPIC TUBES',(.5,.90),60),(75.9,77.65,'PULPITIS',(.5,.12),104,RD),(81.4,84.6,'1–2 SECONDS\nMAY RECOVER',(.82,.14),60,GN),
 (85.4,92.5,lambda t:'%d SECONDS'%min(int((t-85.4)*17),30) if t<87.2 else '30+ SECONDS',(.5,.10),84,YE),(90.4,92.5,'PROBABLY PERMANENT',(.5,.20),56,RD),
 (212.1,217.2,'ALMOST 9 OUT OF 10',(.5,.075),68,YE),(215.2,217.2,'8–10 YEARS LATER',(.80,.70),44),(218.1,219.8,'WITH A CROWN: BETTER',(.5,.075),68,GN),(228.0,231.7,'EMERGENCY ROOM',(.5,.09),84,RD)]
NOTE=[(210.5,219.9,'Ng, Mann, Gulabivala. International Endodontic Journal, 2010'),(232.2,239.4,'For learning only. See a dentist about your own tooth.')]
SFX=[('ding',2.7,.22,dict(f=880)),('heart',3.6,.8),('heart',4.4,.8),('heart',28.6,.6),('heart',29.6,.6),('heart',30.6,.6),('fizz',50.2,.12,dict(d=1.4)),('fizz',52.0,.12,dict(d=3.8)),('rise',70.6,.25,dict(d=1.6)),('zipp',73.8,.3),('zipp',74.8,.25),('clink',80.2,.25),('tick',85.5,.2),('boom',100.2,.35),('squish',105.2,.3),('pop',111.1,.3),
 ('motor',132.3,.10,dict(d=3.6,f=410,g=-.15)),('scrape',139.0,.10),('scrape',140.0,.10),('scrape',142.6,.10),('scrape',143.6,.10),('tick',149.6,.3),('splash',156.9,.2),('fizz',157.4,.12,dict(d=5.4)),('pop',171.2,.2),('pop',172.6,.2),('squish',181.0,.2),('thump',185.3,.35),('ding',185.5,.25),('pop',208.9,.2),('whoosh',214.2,.3),('ding',218.7,.25),('heart',222.0,.5),('heart',224.0,.5),('ding',238.0,.3,dict(f=990))]
