"""Checks on the finished video: size, length, loudness, stillness, contact sheet, and the words a listener would hear."""
import difflib, json, re, subprocess as sp, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; F = str(H / "undersea-cable.mp4"); run = lambda *a: sp.run(a, capture_output=True, text=True)
if sys.argv[1] == "picture":
    print(run("ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_packets:format=duration,size", "-of", "compact", F).stdout)
    x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", F, "-vf", "scale=54:96,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 96, 54).astype(np.int16)
    d = np.abs(np.diff(x, axis=0)).mean((1, 2)); q = [d[i:i + 15].mean() for i in range(0, len(d) - 14, 15)]
    print("frames", len(x), "still quarter-seconds", sum(v < .05 for v in q), "black frames", int((x.mean((1, 2)) < 8).sum()))
    print("biggest single-frame changes", [(round(int(i + 1) / 60, 2), round(float(d[i]), 1)) for i in np.argsort(d)[::-1][:14]], "loop", round(float(np.abs(x[-1] - x[0]).mean()), 1))
    run("ffmpeg", "-y", "-v", "error", "-i", F, "-vf", "fps=1/3,scale=200:-1,tile=10x4", "-frames:v", "1", str(H / "build/sheet.png"))
    print(*[l.strip() for l in run("ffmpeg", "-hide_banner", "-i", F, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-").stderr.splitlines()[-14:] if re.match(r" +(I|LRA|Peak):", l)])
else:
    from faster_whisper import WhisperModel
    seg, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(F, language="en")
    n = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
    a, b = n((H / "script.txt").read_text()), n(" ".join(s.text for s in seg))
    print(len(a), len(b)); [print(o, a[i:j], b[k:l]) for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if o != "equal"]
