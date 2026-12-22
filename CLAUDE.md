# Making a Short in this style

1. Read `style/teardown.md` (sections 1, 3, 5, 6 and 7 matter most), then `kit/toon.py` and `tests/cable-15s/scene.py`.
2. Script: threat, naive question or too-simple recipe in the first sentence. Then problem, fix, what the fix breaks. 200-215 wpm.
   Check facts. Write our own topic and words; never reuse the reference videos' lines, scenes or footage.
3. Make the voice and `words.json` first. Every event is timed to its word.
4. Build one world with a cutaway side. Write `update(t)`: a pure function of time, so any frame renders alone.
5. Preview sheets at `--scale 40` every 50 frames, then every 8 frames around fast moments. Look at them before a full render.
6. Render as one background process (about 1 frame/s on an 8 GB M2; three at once was slower), then `finish.py`. Check the finished video, not just the frames.

Rules of the look
- Outlines and shading come from `Look.add`. Unlit backdrops need `visible_shadow = False` or they darken the set.
- Lime = being named. Red = failing. Use them for nothing else.
- Something dramatic moves at frame 0; narration starts at 0.0 s. The camera never stops.
- Captions: one word, white with dark outline, centred at 69% height, 6-frame grow.

Placeholders to replace before publishing: the macOS `say` voice, Arial Black (reference is closer to Archivo Black), the
synthesised music bed.
