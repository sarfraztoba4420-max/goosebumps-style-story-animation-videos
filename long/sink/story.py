"""Long video 2: what if you sank to the bottom of the ocean? One line per shot: (scene in new.py, narration, options), see long/narrate.py."""
STORY=[
('hook','',[
 ('new:fall',"You just fell off a boat. And you are going to sink.",{}),
 ('new:sink',"All the way to the bottom. Almost seven miles, straight down.",{'yaw':(-20,10)}),
 ('new:can',"And everybody thinks they know how this ends. The ocean crushes you, like a soda can.",{}),
 ('new:sink',"It doesn't.",{'a':6.,'yaw':(30,20),'zoom':(1.0,1.35)}),
 ('new:glide',"What really happens to your body, is a lot stranger.",{}),
 ('new:sink',"So for the next few minutes, you don't need to breathe. But everything else is real.",{'a':11.,'yaw':(-40,-15),'zoom':(1.5,1.2)})]),
('ears','',[
 ('new:ear',"Ten feet. Your ears go first. The water is pushing your eardrums inwards. That's the pain you feel, at the bottom of a pool.",{'split':[dict(w=2.),dict(a=2.6,w=3.2,yaw=(-10,-22),zoom=(1.25,1.6))]}),
 ('new:face',"But something else just happened. Cold water touched your face.",{}),
 ('new:heart',"And your heart, slowed down.",{}),
 ('new:seal',"Seals do it. Whales do it. And so do you.",{}),
 ('new:heart',"It's the oldest diving trick there is. Your body is saving oxygen.",{'a':5.,'yaw':(-30,-10),'zoom':(1.2,1.5)})]),
('float','',[
 ('new:lungs',"33 feet. The pressure has already doubled. So the air in your lungs, is squeezed to half its size.",{'split':[dict(w=2.2),dict(a=2.4,w=3.2,yaw=(18,34),zoom=(1.2,1.5))]}),
 ('new:arrows',"And that's a problem. Because less air, means less float.",{}),
 ('new:arrows',"Around 65 feet, the ocean stops pushing you up. And it starts, pulling you down.",{'a':5.}),
 ('new:glide',"You don't have to swim anymore. You just fall. Freedivers call it, the free fall.",{'a':4.,'yaw':(-30,-60),'zoom':(1.0,1.12)})]),
('blood','',[
 ('new:shirt',"100 feet. Look at your shirt. It was bright red. Now it looks almost black. Water swallows red light first.",{'split':[dict(w=2.),dict(a=2.4,w=3.,yaw=(-20,-34),zoom=(1.3,1.6))]}),
 ('new:lungs',"130 feet. Your lungs are now a fifth of their size.",{'a':10.,'yaw':(-24,-6)}),
 ('new:ribs',"So by now, your ribs should be in real trouble.",{}),
 ('new:shift',"But your body has a trick. Blood leaves your arms and your legs, and rushes into your chest.",{}),
 ('new:shift',"It fills the space where the air used to be. And liquid can't really be squeezed.",{'a':6.,'yaw':(20,30),'zoom':(1.9,2.2)}),
 ('new:ribs',"So your own blood, holds your chest open.",{'a':4.,'yaw':(-30,-10)})]),
('record','',[
 ('new:dim',"656 feet. Look up. The sun is just a dim blue spot. This is the twilight zone.",{}),
 ('new:sled',"And in 2012, one human went even deeper, on a single breath. Herbert Nitsch rode a weighted sled, down to 830 feet.",{'split':[dict(w=2.4),dict(a=3.,w=3.,yaw=(40,24),zoom=(1.3,1.7))]}),
 ('new:sled',"He made it back alive.",{'a':8.,'yaw':(-50,-30)}),
 ('new:bubbles',"But on the way up, bubbles formed in his blood. He had several strokes. And afterwards, he couldn't walk without help.",{'split':[dict(w=3.),dict(a=3.4,w=2.6,yaw=(16,4),zoom=(1.3,1.6))]}),
 ('new:hydra',"1,752 feet. The deepest that divers have ever worked, in the open sea.",{}),
 ('new:helmet',"At this pressure, normal air would knock you out. So the gas they breathed, was almost half hydrogen.",{})]),
('ask','',[
 ('new:sink',"Quick question. If you could turn around right now, how deep would you go? Put your number in the comments.",{'split':[dict(yaw=(20,40)),dict(a=5.,yaw=(-60,-30),zoom=(1.6,1.3))]}),
 ('new:button',"And if you want to see what's waiting at the bottom, hit this button. Because it's about to get dark.",{})]),
('dark','',[
 ('new:dark',"3,280 feet. The last of the sunlight is gone. For good.",{}),
 ('new:jelly',"From here to the bottom, every light you see, is alive.",{}),
 ('new:angler',"And some of those lights, are bait.",{}),
 ('new:whale',"9,816 feet. The deepest dive ever recorded, for any mammal. A beaked whale.",{}),
 ('new:whale',"And here's how it survives. It doesn't fight the pressure. It lets its lungs fold flat.",{'a':4.6,'yaw':(-26,-10),'zoom':(1.3,1.6)}),
 ('new:lungs',"Remember that. Because the same thing just happened to yours.",{'a':30.,'yaw':(-10,14),'zoom':(1.1,1.35)})]),
('wreck','',[
 ('new:wreck',"12,500 feet. That's the Titanic. It feels like the bottom of the world.",{}),
 ('new:wreck',"And you're only a third of the way down.",{'a':5.,'yaw':(20,34),'zoom':(1.0,.8)}),
 ('new:sink',"So you keep falling. The water is just above freezing. There's no sound. And there's no up.",{'a':8.,'split':[dict(a=8.,yaw=(60,100)),dict(a=11.,yaw=(-20,-50),zoom=(.8,.6))]}),
 ('new:trench',"20,000 feet. And now, the sea floor opens up. You are sinking, into a trench.",{})]),
('trench','',[
 ('new:snail',"27,349 feet. The deepest fish ever filmed. It's about the size of a pen. And it's as soft as jelly.",{'split':[dict(w=2.4),dict(a=3.,w=3.,yaw=(30,46),zoom=(1.3,1.7))]}),
 ('new:snail',"It has no air inside. So there's nothing to crush.",{'a':7.,'yaw':(-30,-16),'zoom':(1.5,1.9)}),
 ('new:sub',"30,000 feet. In 1960, two men came down here in a steel ball.",{}),
 ('new:crack',"And one of the outer windows, cracked. They kept going.",{})]),
('bottom','',[
 ('new:land',"35,876 feet. The bottom.",{}),
 ('new:elephant',"There are almost eight tons, pushing on every square inch of you. That's like a big elephant, standing on a postage stamp.",{'split':[dict(w=2.6),dict(a=3.2,w=2.6,yaw=(26,14),zoom=(1.2,1.5))]}),
 ('new:stamps',"Now cover your whole body, in those stamps.",{}),
 ('new:land',"So why aren't you flat?",{'a':3.,'yaw':(30,16),'zoom':(1.,1.15)}),
 ('new:pair',"Watch what happens, when you send two things down here. A can full of air. And a balloon, full of water.",{}),
 ('new:pair',"The can never had a chance. But the balloon, barely changes.",{'a':6.,'zoom':(1.1,1.35)}),
 ('new:glass',"And you are mostly water. Even down here, water only shrinks by about five percent.",{}),
 ('new:lungs',"Your lungs, and your ears, are full of water by now. Every empty space, is gone.",{'a':20.,'yaw':(30,10),'zoom':(1.2,1.5)}),
 ('new:land',"But the rest of you, is still here. And still, you shaped.",{'a':7.,'yaw':(-34,-14),'zoom':(1.,1.12)})]),
('end','',[
 ('new:can',"So the ocean was never trying to crush you.",{'a':3.6,'yaw':(-20,-6)}),
 ('new:up',"It just wants to fill the places, where your air used to be.",{}),
 ('new:up',"Which leaves one more question. How do you get back up?",{'a':6.,'yaw':(30,60),'zoom':(1.,.8)})]),
]
PAUSE=.40
GAP={'ask':.5}
TAIL=1.8
SAY={'Herbert Nitsch':'Herbert Nitch','1,752':'seventeen hundred and fifty two','3,280':'thirty two hundred and eighty','9,816':'ninety eight hundred and sixteen','12,500':'twelve thousand five hundred','27,349':'twenty seven thousand, three hundred and forty nine','35,876':'thirty five thousand, eight hundred and seventy six'}
# depth in feet at a word of a section (its first use); between them the counter runs on
DEPTH=[('hook','boat',0),('hook','sink',2),('hook','breathe',8),('ears','feet',10),('ears','oxygen',26),('float','feet',33),('float','65',65),('float','fall',90),('blood','feet',100),('blood','130',130),('blood','open',420),('record','feet',656),('record','830',830),('record','help',1500),('record','1,752',1752),('record','hydrogen',1900),('ask','dark',3000),('dark','feet',3280),('dark','9,816',9816),('dark','yours',11000),('wreck','feet',12500),('wreck','third',13200),('wreck','20,000',20000),('wreck','trench',21500),('trench','feet',27349),('trench','30,000',30000),('trench','going',31500),('bottom','feet',35876)]
