# claude-animation

3D explainer Shorts in the style of the reference teardown: one ink-outlined cartoon world, one flying camera, almost no
cuts, a chain of problems, everything shown literally.

```
style/teardown.md      what the style is and why (read first)
style/style.json       the same as numbers
kit/toon.py            the look as code: outlines, toon shading, tints, camera stops, mesh builders
kit/voice.py           narration with Kokoro (free, runs locally)
shorts/undersea-cable/ the full film, 1:58: how an undersea cable survives
  world.py             sea, seabed, plants, fish, day and night
  render.sh            render, sound, captions and encode in one go
tests/cable-15s/       first test: how an undersea cable survives anchors
  script.txt           narration
  words.json           word timings (drive captions and animation)
  scene.py             the whole animation, as update(t)
  finish.py            captions, sound, encode
```

## Starting a new chat

Open this folder in Claude Code and say: *"Read CLAUDE.md and make a new Short about <topic>."*

## Build the full film

```bash
python3 -m venv .venv && .venv/bin/pip install kokoro soundfile      # voice, first time only
mkdir -p shorts/undersea-cable/build
.venv/bin/python -I kit/voice.py shorts/undersea-cable/script.txt shorts/undersea-cable/build/voice.wav am_fenrir 1.2
shorts/undersea-cable/render.sh                                       # about an hour on an 8 GB M2
```

If you change the script or voice, transcribe the new audio into `words.json` again: captions and animation follow it.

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
