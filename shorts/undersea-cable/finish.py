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
FR, OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--audio" else H / "build/frames", sys.argv[2] if len(sys.argv) > 2 else str(H / "undersea-cable.mp4")
FPS, DUR, SR = 60, 118.0, 48000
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
LOW = [(0, 21.5), (57, 64), (82.5, 85.3)]               # stretches where the drums thin out
CH = [(55, 3, 4.757), (43.65, 3, 5.04), (65.41, 2.52, 3), (49, 3, 5.04)]
for bar in range(59):                                   # 120 BPM, a chord every 2 s
    t0 = bar * 2; root, r1, r2 = CH[bar % 4]; quiet = any(p <= t0 < q for p, q in LOW[1:]); u = np.arange(2 * SR) / SR
    for r in (2, r1, r2): put(music, np.sin(2 * np.pi * root * r * u) * np.sin(np.pi * u / 2) ** .6, t0, .05)
    for b in range(8):
        e, u = env(.24); put(music, e * np.sin(2 * np.pi * root * u + 1.2 * np.sin(2 * np.pi * root * u)), t0 + b * .25, (.16 if b % 4 == 0 else .09) * (.5 if quiet else 1))
        if t0 >= 21 and not quiet:                      # soft plucks join after the hook
            f = root * [4, 4 * r1 / 2, 4 * r2 / 2, 8][(b * 3 + bar) % 4]; e, u = env(.3, .003); put(music, e * np.sin(2 * np.pi * f * u), t0 + b * .25, .035)
    e, u = env(.9); put(music, e * np.sin(2 * np.pi * root * u), t0, .30 * (.5 if quiet else 1))

def boom(t, g=.5): e, u = env(.6); put(fx, e * np.sin(2 * np.pi * (45 * u + 6 * (1 - np.exp(-14 * u)))), t, g)
def thud(t, g=.3): e, u = env(.25); put(fx, e * lp(rng.normal(size=len(u)), 700) * 4, t, g)
def whoosh(t, d=.9, g=.16): u = np.arange(int(d * SR)) / SR; x = rng.normal(size=len(u)); put(fx, (lp(x, 1500) - lp(x, 350)) * np.sin(np.pi * u / d) ** 2 * 2.5, t, g)
def crack(t, g=.5): e, u = env(.16, .001); put(fx, e * rng.normal(size=len(u)), t, g * .5)
def clink(t, f, g=.05): e, u = env(.18, .001); put(fx, e * (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 2.76 * u)), t, g)
def rumble(t, d, g=.1, hz=260): u = np.arange(int(d * SR)) / SR; put(fx, lp(rng.normal(size=len(u)), hz) * np.sin(np.pi * u / d) * (1 + .5 * np.sin(2 * np.pi * 14 * u)) * 5, t, g)
def bell(t, f, g=.08, d=.9): e, u = env(d, .004, 6); put(fx, e * (np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * 2 * f * u)), t, g)
def sweep(t, d, f0, f1, g=.06): u = np.arange(int(d * SR)) / SR; put(fx, np.sin(2 * np.pi * (f0 * u + (f1 - f0) * u * u / d / 2)) * np.sin(np.pi * u / d), t, g)
def zap(t, g=.10): e, u = env(.14, .001); put(fx, e * np.sign(np.sin(2 * np.pi * 95 * u)) * lp(rng.normal(size=len(u)), 5000), t, g)
def bloop(t, f=420): u = np.arange(int(.1 * SR)) / SR; put(fx, np.sin(2 * np.pi * (f * u + 1800 * u * u)) * np.sin(np.pi * u / .1), t, .05)
def bubbles(t): whoosh(t - .5, 1.0, .2); [bloop(t - .4 + i * .09, 380 + 60 * (i * 5 % 7)) for i in range(9)]

boom(.62); thud(.62); crack(3.38); boom(3.38, .6); whoosh(4.4, 1); whoosh(7.5, .9); whoosh(9.7, 1.1)          # anchor, snap, hair
for i in range(6): bell(11.5 + i * .4, [659, 784, 988][i % 3], .03, .4)
sweep(14.1, .8, 300, 620); sweep(15.3, 1.0, 900, 260, .08); whoosh(16.4, 1); bloop(18.0); bloop(18.3); clink(20.3, 1100, .08); whoosh(21.2, 1.1)
sweep(23.4, 2.3, 520, 130, .06); whoosh(27.6, .8); boom(28.45, .4); thud(28.45); sweep(28.95, .5, 300, 1200, .08); bell(29.45, 1319, .09)
for i, f in enumerate((880, 1109, 1319)): clink(30.75 + i * .12, f, .07)
sweep(32.7, .7, 420, 70, .10)
for i in range(4): thud(34.3 + i * .6, .10)
whoosh(35.7, .8); whoosh(38.3, .9)
for i in range(7): zap(39.3 + i * .24)
bell(41.1, 988, .08); whoosh(42.1, 1.1); rumble(46.0, 5.0, .05, 180); sweep(48.4, 2.2, 140, 330, .07); crack(51.2, .3); thud(51.2)
sweep(52.4, 1.2, 500, 220, .05); bell(55.6, 784, .06); whoosh(56.2, 1.3); whoosh(60.0, .8); thud(60.8, .16); whoosh(61.3, .9); bloop(62.4, 200); whoosh(63.2, 1.1)
rumble(65.0, 2.4, .05); boom(68.0, .6); crack(68.0)
for i in range(11): clink(69.0 + i * .13, 1300 + 90 * i)
boom(71.45, .45); thud(71.45, .25); rumble(71.9, 1.3, .07); rumble(73.2, 2.6, .10); thud(75.8, .3); rumble(76.2, 2.2, .06, 500)
for i, f in enumerate((880, 1109, 1319)): clink(76.9 + i * .12, f, .08)
rumble(78.5, 5.0, .22, 140); rumble(80.3, 2.8, .16, 420); boom(82.0, .8); crack(82.0, .6); sweep(82.3, 1.0, 380, 50, .10)
bell(85.7, 1568, .12, 1.6); bell(87.85, 1175, .12, 1.6); [clink(89.2 + i * .1, 1500 + 40 * i, .03) for i in range(14)]
rumble(91.4, 1.9, .05); clink(93.3, 700, .1); whoosh(93.3, .9); whoosh(94.4, .7)
for i in range(5): zap(96.1 + i * .45, .12); bell(96.15 + i * .45, [784, 880, 988, 1175, 1319][i], .05, .5)
whoosh(98.7, 1.4); boom(100.1, .25)
for i in range(11): thud(101.0 + i * .165, .10)
crack(104.35, .2); sweep(104.5, .4, 700, 300, .06); sweep(105.0, 1.4, 400, 1100, .07); bell(106.4, 1319, .08)
for i in range(7): bloop(107.9 + i * .55, 520 + 40 * i)
whoosh(112.2, 1.2); rumble(115.3, 2.6, .04)
for t in (64.3, 95.2, 98.5, 100.6, 107.0): bubbles(t)
rumble(78.1, .9, .15, 600)

w = wave.open(str(H / "build/voice.wav")); v = np.zeros(n)
x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; v[:min(n, len(x))] = x[:n]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2))
v *= .12 / rms(v); music *= .12 * 10 ** (-18 / 20) / rms(music); fx *= .55 * .35 / max(1e-6, np.abs(fx).max())
mix = (v + music + fx) * np.minimum(1, (DUR - T) / .15)
mix *= min(1, .85 / np.abs(mix).max())
o = wave.open(str(H / "build/mix.wav"), "wb"); o.setparams((1, 2, SR, n, "NONE", "")); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()

if "--audio" in sys.argv: sys.exit()          # sound only, for checking

enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                        "-i", str(H / "build/mix.wav"), "-af", "loudnorm=I=-17:TP=-2:LRA=7", "-ar", "48000", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), OUT], stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    im = Image.open(FR / f"{f:04d}.jpg").convert("RGB")
    if im.size != (1080, 1920): im = im.resize((1080, 1920))
    caption(im, f); enc.stdin.write(im.tobytes())
enc.stdin.close(); print("encode", enc.wait())
