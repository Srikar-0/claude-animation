"""Narration with Kokoro (local, free, Apache 2.0). Run with claude-animation/.venv.
python -I kit/voice.py <script.txt> <out.wav> [voice] [speed]    voices: am_michael am_fenrir bm_george af_heart ..."""
import sys
import numpy as np
import soundfile as sf
import torch
if not hasattr(torch.jit, 'script'):      # newest torch dropped it; a Kokoro dependency still decorates with it
    torch.jit.script = lambda f=None, *a, **k: f
from kokoro import KPipeline

src, out = sys.argv[1:3]
voice = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.15
p = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
text = open(src, encoding="utf-8").read().strip()
parts = [np.asarray(r.audio) for r in p(text, voice=voice, speed=speed, split_pattern=r"\n+")]
gap = np.zeros(int(.12 * 24000), np.float32)
x = np.concatenate([a for q in parts for a in (q, gap)][:-1])
sf.write(out, x, 24000)
print(f"{voice} speed {speed}: {len(x) / 24000:.1f}s, {len(text.split()) / (len(x) / 24000) * 60:.0f} wpm")
