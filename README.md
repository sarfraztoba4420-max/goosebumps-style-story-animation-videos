# goosebumps-style-story-animation-videos

Short vertical 3D curiosity stories, built with Python and Blender (`bpy`), with a free Kokoro voiceover.

| Reel | Status |
|---|---|
| `goosebumps/` | Finished: `goosebumps_v2.mp4`. Text for each platform is in `goosebumps_post_text.txt` |
| `pistol_shrimp/` | Preview stills, script and voiceover done. Animation not started |

## Setup

`pip install -r requirements.txt` (Python 3.13), plus `ffmpeg` and the DejaVu Sans Bold font.
For the voice, put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx project's releases in `models/`.

## Build

- **Voice:** `python3 voice.py goosebumps` (narrator `am_michael`, speed 1.08)
- **Goosebumps frames** (from `goosebumps/`): `mkdir -p render`, then run `python3 anim.py W 4 render 67 8` once for each worker W = 0, 1, 2, 3. It takes over an hour on 4 CPU cores and skips frames that already exist.
- **Goosebumps video:** `python3 edit.py`, once all 571 frames are in `render/`
- **Pistol shrimp stills:** `bash pistol_shrimp/stills.sh`

`pistol_shrimp/shrimp.py` reuses helper code from `goosebumps/scene.py`, so keep both folders.

## To fix in the pistol shrimp animation

- Some pebbles float above the sand
- The crab is cut off at the edge, and its claws look like balls
- The jet shot is too tight on the right
- The last shot should show the small claw growing into the big one
- The real light flash is too faint to see, so say in the caption that it is exaggerated
