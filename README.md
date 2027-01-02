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
| `kidney_stone/` | What happens when a kidney stone gets stuck | Finished |
| `hernia/` | Why a hernia lump disappears when you lie down | Finished |
| `sciatica/` | Why a back problem hurts in your leg | Finished |
| `root_canal/` | Lecture (landscape, 4 minutes): how a root canal saves a tooth | Finished |
| `root_canal_reel/` | Why a dead tooth doesn't rot after a root canal (voice and music-only versions) | Finished |
| `knee/` | What holds a knee replacement in place (voice and music-only versions) | Finished |
| `toenail/` | Why you should not cut the corner of an ingrown toenail (voice and music-only versions) | Finished |
| `heart_attack/` | Lecture (landscape, 4.5 minutes): what happens inside the heart in a heart attack | In progress |

## Setup

`pip install -r requirements.txt` (Python 3.13), plus `ffmpeg` and the Inter font (`fonts-inter` on Ubuntu; the first two reels use DejaVu Sans Bold).
For the voice, put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx project's releases in `models/`.

## Make a reel (all reels from `stitches/` on)

Every reel folder holds `script.txt`, `voice.wav`, `words.json` (time of each word), `anim.py` (the 3D shots) and `cues.py` (shot times, captions, on-screen tags, sounds).

1. Voice: `python3 voice.py REEL` (narrator `am_michael`, speed 1.08), then `python3 timing.py REEL`
2. Quick look at some frames: `./try.sh REEL OUTDIR 30 "A:10,30 B:60"`
3. All frames: `./render.sh REEL "A B C4 D"`. One letter per shot; a digit sets the samples (default 3, use 4 for shots with people). It skips frames that already exist. Expect 1 to 2 hours on 4 CPU cores.
4. Finished video: `python3 edit.py REEL`
5. Checks: `python3 check.py REEL` (size, length, frozen or black pictures, loudness, flicker, and speech recognition against the script)

## Make a lecture (landscape, 1920x1080)

Same steps, with these differences:

- Voice: blank lines in `script.txt` become pauses; `python3 voice.py REEL 0.98 0.6`. Words that the voice gets wrong go in `REEL/say.txt`.
- `anim.py` calls `run(..., size=(1920,1080))` and `pin('name', point)` for every part that gets a label.
- Finished video, music and subtitles: `python3 lecture.py REEL`. `cues.py` holds headings, labels and big texts instead of captions.
- `render.sh` takes 3 to 5 hours for 4 minutes. It can be stopped and started again.

Shared code: `heart.py` (beating heart, cut heart wall, coronary artery with plaque, clot, stent), `tooth.py` (teeth, gum, jaw bone, pulp, dental instruments), `kit.py` (scene, materials, shapes, camera), `flesh.py` (skin and cells), `wet.py` (realistic wet tissue, kidney, stones), `props.py` (objects), `human.py` and `people.py` (people), `car.py` (car with an opening trunk), `follow.py` (the follow button at the end of a reel), `sound.py` (sound effects). `addline.py` adds the spoken follow line to a narration.

The first two reels have their own older scripts inside their folders. `pistol_shrimp/shrimp.py` reuses code from `goosebumps/scene.py`, so keep both.

## Credits

- Human body model: [MakeHuman](https://github.com/makehumancommunity/makehuman) base mesh, targets and skeleton (CC0)
- Earth map: [Natural Earth](https://www.naturalearthdata.com/) (public domain)
- Handwriting font: Patrick Hand (SIL Open Font License, see `assets/font/OFL.txt`)
