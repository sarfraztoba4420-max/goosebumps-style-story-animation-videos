# goosebumps-style-story-animation-videos

Short vertical 3D curiosity stories, built with Python and Blender (`bpy`), with a free Kokoro voiceover.

Each finished reel has its video and a `REEL_post_text.txt` with the Instagram, TikTok and YouTube text.

| Folder | Reel | Status |
|---|---|---|
| `goosebumps/` | Why you get goosebumps | Finished |
| `pistol_shrimp/` | The shrimp that fires a bubble | Finished |
| `stitches/` | Stitches that vanish inside you | Finished |
| `splinter/` | Leaving a splinter in | Finished |
| `spoon/` | The hollow McFlurry spoon | Finished |
| `vessels/` | The blood vessel length myth | Finished |
| `armor/` | Why old armor has a bullet dent | Finished |
| `blown_vein/` | Why blood tests leave a bruise | Finished |
| `bone_graft/` | The bone your body eats | Finished |
| `saw/` | The saw that feels your finger | Finished |
| `dice/` | How casinos catch loaded dice | Finished |
| `trunk/` | The glowing handle in a car trunk | Finished |
| `skin_tag/` | What is inside a skin tag | Finished |
| `bullet/` | Where a bullet fired into the air goes | Finished |
| `door/` | Why revolving doors have a normal door beside them | Finished |
| `dog/` | The dog that walks upright | Finished |
| `blindspot/` | The hole in your vision | Finished |
| `elevator/` | What happens when an elevator cable snaps | Finished |
| `quicksand/` | Why quicksand can't swallow you | Finished |
| `popcorn/` | What makes popcorn pop | Finished |
| `knuckle/` | What cracks when you crack a knuckle | Finished |
| `window/` | The little hole in a plane window | Finished |
| `woodpecker/` | The tongue around a woodpecker's skull | Finished |
| `lights/` | Why planes go dark before landing (moving camera, one connected place) | Finished |
| `papercut/` | Why paper cuts hurt so much (moving camera, faces that react) | Finished |
| `fat/` | Where fat goes when you lose weight | Finished |
| `pizza/` | The little table in the pizza box | Finished |
| `runway/` | Why runway lights are built to break | Finished |
| `pimple/` | What happens if you don't pop a pimple | Finished |
| `concrete/` | Why they cut brand new concrete | Finished |
| `swallow/` | Why you don't choke when you swallow | Finished |
| `gap/` | Why you never climb out of a stuck elevator | Rendering |
| `pump/` | How a gas pump knows when to stop | Rendering |
| `escalator/` | What escalator brushes are really for | Rendering |
| `sprinkler/` | The fire sprinkler lie in every movie | Rendering |
| `seatbelt/` | How a seat belt knows when to lock | Rendering |
| `microwave/` | Why microwave doors have tiny holes | Rendering |
| `tape/` | Why a tape measure hook is loose | Rendering |

## Setup

`pip install -r requirements.txt` (Python 3.13), plus `ffmpeg` and the Inter font (`fonts-inter` on Ubuntu; the first two reels use DejaVu Sans Bold).
For the voice, put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx project's releases in `models/`.

## Make a reel (all reels from `stitches/` on)

Every reel folder holds `script.txt`, `voice.wav`, `words.json` (time of each word), `anim.py` (the 3D shots) and `cues.py` (shot times, captions, on-screen tags, sounds).

1. Voice: `python3 voice.py REEL` (narrator `am_michael`, speed 1.08), then `python3 timing.py REEL`
2. Quick look at some frames: `./try.sh REEL OUTDIR 30 "A:10,30 B:60"`
3. All frames: `./render.sh REEL "A B C4 D"`. One letter per shot; a digit sets the samples (default 3, use 4 for shots with people). It skips frames that already exist. Expect 1 to 2 hours on 4 CPU cores.
4. Finished video: `python3 edit.py REEL` (only new sound: `./resound.sh REEL`). `DUCK=.78` in `cues.py` makes the effects dip more while the narrator speaks.
5. Checks: `python3 check.py REEL` (size, length, frozen or black pictures, loudness, flicker, and speech recognition against the script)

Since `blindspot/` there is no separate follow scene at the end: `CHIP` in `cues.py` puts a small follow button over a shot shortly before the reveal, and a tag with a negative start time is on screen from the first frame. `LOOP=11` in `cues.py` (from `knuckle/` on) adds 11 frames that push back into the opening picture, so the reel repeats without a visible jump.
Since `lights/` the camera swings from place to place and creeps in between: `rail.py` drives it and stores its path, and `BLUR=.42` in `cues.py` turns that path into real motion blur in the edit. `ZOOMCUTS` lists the few cuts that still get the zoom push, `SEAM=True` says that the last frame already flows into the first. Run `for k in 0 1 2 3 4 5; do python3 lights/bake.py $k; done` once before rendering `lights/` (it builds the passengers).
Several reels in a row: `./queue.sh "REEL|A B C4" "REEL2|A B"`. Wait for another reel first: `./after.sh OTHER FRAMES "REEL|A B"`.

Shared code: `kit.py` (scene, materials, shapes, camera), `flesh.py` (skin and cells), `props.py` (objects), `human.py` and `people.py` (people), `car.py` (car with an opening trunk), `extras.py` (ghost, brain, hand bones, doctor's coat), `follow.py` (the follow button at the end of a reel), `rail.py` (moving camera), `sound.py` (sound effects). `addline.py` adds the spoken follow line to a narration.

The first two reels have their own older scripts inside their folders. `pistol_shrimp/shrimp.py` reuses code from `goosebumps/scene.py`, so keep both.

## Credits

- Human body model: [MakeHuman](https://github.com/makehumancommunity/makehuman) base mesh, targets and skeleton (CC0)
- Earth map: [Natural Earth](https://www.naturalearthdata.com/) (public domain)
- Handwriting font: Patrick Hand (SIL Open Font License, see `assets/font/OFL.txt`)

**YouTube uploads**: always send a searchable title, a description that opens with the main search words, the tags from `REEL_post_text.txt`, category 27 (Education), language en-US, the AI label (`containsSyntheticMedia: true`) and not made for kids (`madeForKids: false`).
