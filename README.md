# PepGeekz "never ask the website questions" (30 s, 1080x1920, 24 fps)

- `src/timeline.py`: shot times, voice line times, caption text, shared event times
- `src/shots.py`, `src/lib.py`: scenes and building blocks (Blender as a Python module)
- `src/audio.py`: sound effects, drone and voice mix; `src/captions.py`: one-word captions
- `src/screens.js`, `src/sitescreens.py HOMEPAGE_IMAGE`: laptop screens
- `src/voices.py`, `tools/`: voice recording scripts; finished lines are in `assets/vo/`

Render and assemble into a work folder `W`:

    python src/shots.py W/frames 720 1280 6 anim town bob linda dave2 ask closed email wake read sale one out
    python src/audio.py W/mix.wav && python src/captions.py W/caps
    bash src/assemble.sh W out.mp4 24
