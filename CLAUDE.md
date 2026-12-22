# Making a Short in this style

1. Read `style/teardown.md` (sections 1, 3, 5, 6 and 7 matter most), then `kit/toon.py` and `shorts/undersea-cable/scene.py` (full 118 s film) and its `world.py`.
2. Script: threat, naive question or too-simple recipe in the first sentence. Then problem, fix, what the fix breaks. 200-215 wpm.
   Check facts. Write our own topic and words; never reuse the reference videos' lines, scenes or footage.
3. Make the voice (`.venv/bin/python -I kit/voice.py script.txt build/voice.wav am_fenrir 1.2`, Kokoro) and `words.json` first. Every event is timed to its word.
4. Build one world with a cutaway side. Write `update(t)`: a pure function of time, so any frame renders alone.
5. Preview sheets at `--scale 40` every 50 frames, then every 8 frames around fast moments. Look at them before a full render.
6. Render with `render.sh`: two processes at once (about 2 frames/s on an 8 GB M2; three was slower), resumable, then `finish.py`.
   `finish.py --audio` builds only the sound, in a second. Check the finished video, not just the frames.

Lessons from the full film
- Draft everything at `--scale 18` every 8th frame and rank frame-to-frame differences; look at the biggest jumps.
- Portrait frames are narrow: visible width is about 0.34 x camera distance. Keep a pair of things (two hills) inside it.
- Materials live on the mesh. Copy a mesh before giving it a second material.
- Split objects (a cable that will snap) show a seam. Use one unbroken mesh until the break.
- Far jumps between places need a wipe (bubbles, dirt); short ones the camera can fly.

Rules of the look
- Outlines and shading come from `Look.add`. Unlit backdrops need `visible_shadow = False` or they darken the set.
- Lime = being named. Red = failing. Use them for nothing else.
- Something dramatic moves at frame 0; narration starts at 0.0 s. The camera never stops.
- Captions: one word, white with dark outline, centred at 69% height, 6-frame grow.

Placeholders to replace before publishing: Arial Black (reference is closer to Archivo Black), the
synthesised music bed.
