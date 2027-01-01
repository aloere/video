# PepGeekz 30-second brand video
Blender (bpy) + synthesised audio, 1080x1920, 24 fps.

- `src/timeline.py` shot times, voice line times, caption words
- `src/lib.py` characters, props, sets; `src/shots.py` shots; `src/brand.py` brand scene
- `src/voices.py` Kokoro voices; `src/audio.py` SFX, music, mix; `src/captions.py` captions
- `src/screens.js`, `src/panels.js` laptop screens and brand panels (real site capture goes in `assets/site/home.png`)

Order: `screens.js`, `panels.js`, `voices.py DIR`, `audio.py mix.wav`, `captions.py caps`, `shots.py frames 576 1024 8 anim <shots>`, `assemble.sh DIR out.mp4 24`.
