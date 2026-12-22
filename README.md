# claude-animation

3D explainer Shorts in the style of the reference teardown: one ink-outlined cartoon world, one flying camera, almost no
cuts, a chain of problems, everything shown literally.

```
style/teardown.md      what the style is and why (read first)
style/style.json       the same as numbers
kit/toon.py            the look as code: outlines, toon shading, tints, camera stops, mesh builders
tests/cable-15s/       first test: how an undersea cable survives anchors
  script.txt           narration
  words.json           word timings (drive captions and animation)
  scene.py             the whole animation, as update(t)
  finish.py            captions, sound, encode
```

## Starting a new chat

Open this folder in Claude Code and say: *"Read CLAUDE.md and make a new Short about <topic>."*

## Build the test

Needs Blender 5.2, ffmpeg, and a Python with numpy, pillow and faster-whisper (the reverse-video skill's venv has them).
Frames and intermediate audio go to `build/`, which git ignores, so make the voice first.

```bash
cd tests/cable-15s && mkdir -p build
say -v Daniel -r 205 -f script.txt -o build/v.aiff && ffmpeg -i build/v.aiff -ar 48000 -ac 1 build/voice.wav
blender -b --factory-startup -P scene.py -- --frames 0:900
python -I finish.py
```

Fast preview: `--frames 0:900:50 --scale 40`.
