"""Captions (one word at a time, synced to words.json) + sound + encode. Run with the reverse-video venv python.
python -I finish.py [frames_dir] [out.mp4]"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

H = Path(__file__).resolve().parent
FR, OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else H / "build/frames", sys.argv[2] if len(sys.argv) > 2 else str(H / "cable-15s.mp4")
FPS, DUR, SR = 60, 15.0, 48000
W = json.load(open(H / "words.json"))
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"   # stand-in; closest to the reference is Archivo Black
EARLY, GROW = .10, 6                                           # seconds before the voice, frames to full size


def word_img(w):
    f = ImageFont.truetype(FONT, 92)
    l, t, r, b = f.getbbox(w, stroke_width=11)
    im = Image.new("RGBA", (int(r - l) + 8, 150))
    ImageDraw.Draw(im).text((4 - l, 112), w, font=f, fill="#FEFCFD", stroke_width=11, stroke_fill="#17120F", anchor="ls")
    return im


imgs = [word_img(w["w"]) for w in W]
starts = [max(0, w["t0"] - EARLY) for w in W]
ends = [min(b, w["t1"] + .45) for b, w in zip(starts[1:] + [DUR], W)]


def caption(im, f):
    t = f / FPS
    for g, a, b in zip(imgs, starts, ends):
        if a <= t < b:
            k = min(1, (t - a) * FPS / GROW)
            s = .84 + .16 * (1 - (1 - k) ** 2)
            q = g.resize((int(g.width * s), int(g.height * s)), Image.LANCZOS)
            im.paste(q, ((1080 - q.width) // 2, int(1920 * .69 - q.height / 2)), q)
            return


# ---------- sound: everything synthesised here, nothing sampled ----------
n = int(DUR * SR); T = np.arange(n) / SR; rng = np.random.default_rng(3)
def lp(x, hz):
    F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / (1 + (q / hz) ** 4), len(x))
def put(m, x, t, g):
    i = int(t * SR); e = min(n, i + len(x)); m[i:e] += g * x[:e - i]
def env(d, a=.005, c=5): u = np.arange(int(d * SR)) / SR; return np.minimum(u / a, 1) * np.exp(-c * u / d), u

music, fx = np.zeros(n), np.zeros(n)
for bar in range(8):                                 # 120 BPM, a chord every 2 s
    root = [55, 55, 43.65, 49][bar % 4]
    for r in (2, 3, 4.757 if bar % 4 < 2 else 5.04):
        u = np.arange(2 * SR) / SR
        put(music, np.sin(2 * np.pi * root * r * u) * np.sin(np.pi * u / 2) ** .6, bar * 2, .05)
    for b in range(8):
        e, u = env(.24); put(music, e * np.sin(2 * np.pi * root * u + 1.2 * np.sin(2 * np.pi * root * u)), bar * 2 + b * .25, .16 if b % 4 == 0 else .09)
    e, u = env(.9); put(music, e * np.sin(2 * np.pi * root * u), bar * 2, .30)

def boom(t, g=.5): e, u = env(.6); put(fx, e * np.sin(2 * np.pi * (45 * u + 6 * (1 - np.exp(-14 * u)))), t, g)
def thud(t, g=.3): e, u = env(.25); put(fx, e * lp(rng.normal(size=len(u)), 700) * 4, t, g)
def whoosh(t, d=.9, g=.16): u = np.arange(int(d * SR)) / SR; x = rng.normal(size=len(u)); put(fx, (lp(x, 1500) - lp(x, 350)) * np.sin(np.pi * u / d) ** 2 * 2.5, t, g)
def crack(t, g=.5): e, u = env(.16, .001); put(fx, e * rng.normal(size=len(u)), t, g * .5)
def clink(t, f, g=.05): e, u = env(.18, .001); put(fx, e * (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 2.76 * u)), t, g)
boom(.62); thud(.62); crack(3.1); boom(3.1, .6); whoosh(4.0, 1.0)
for i in range(11): clink(5.05 + i * .09, 1300 + 90 * i)
whoosh(6.0, .9); boom(6.75, .4); thud(6.75, .25); whoosh(8.2, 1.1)
u = np.arange(int(2.4 * SR)) / SR; put(fx, lp(rng.normal(size=len(u)), 260) * np.sin(np.pi * u / 2.4) * (1 + .5 * np.sin(2 * np.pi * 14 * u)) * 5, 8.9, .10)
whoosh(11.0, 1.0); thud(11.45, .25)
u = np.arange(int(3 * SR)) / SR; put(fx, lp(rng.normal(size=len(u)), 500) * np.sin(np.pi * u / 3) * 3, 11.8, .06)
for i, f in enumerate((880, 1109, 1319)): clink(13.35 + i * .12, f, .08)

w = wave.open(str(H / "build/voice.wav")); v = np.zeros(n)
x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; v[:min(n, len(x))] = x[:n]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))
v *= .12 / rms(v); music *= .12 * 10 ** (-18 / 20) / rms(music); fx *= .55 * .35 / max(1e-6, np.abs(fx).max())
mix = (v + music + fx) * np.minimum(1, (DUR - T) / .15)
mix *= min(1, .85 / np.abs(mix).max())
o = wave.open(str(H / "build/mix.wav"), "wb"); o.setparams((1, 2, SR, n, "NONE", "")); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()

enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                        "-i", str(H / "build/mix.wav"), "-af", "loudnorm=I=-17:TP=-2:LRA=7", "-ar", "48000", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), OUT], stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    im = Image.open(FR / f"{f:04d}.jpg").convert("RGB")
    if im.size != (1080, 1920): im = im.resize((1080, 1920))
    caption(im, f); enc.stdin.write(im.tobytes())
enc.stdin.close(); print("encode", enc.wait())
