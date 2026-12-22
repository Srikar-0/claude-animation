"""How an undersea internet cable survives: 118 s, one world, one flying camera.
blender -b --factory-startup -P scene.py -- [--frames a:b[:step]] [--scale 100]      frames at 60 fps, all timing from words.json"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from toon import *  # noqa: E402,F403
from world import World, ground, G, Y, SEA, R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="0:7080")
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--samples", type=int, default=10)
ap.add_argument("--out", default=str(HERE / "build" / "frames"))
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
FPS, DUR = 60, 118.0
sc = reset(samples=a.samples, fps=FPS)
sc.render.resolution_percentage = a.scale
L = Look()
W = World(L, sc)
pi, sin, cos = math.pi, math.sin, math.cos
V3 = Vector


class Group:
    def __init__(self): self.o, self.on = [], None
    def add(self, *q, **k):
        q = [m.copy() if m is SPH else m for m in q]          # own copy: materials live on the mesh
        o = L.add(*q, **k); self.o.append(o); return o
    def show(self, on):
        if on != self.on:
            for o in self.o: o.hide_render = not on
            self.on = on
        return on


def empty(name):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); return o


def line(x0, x1, step=.12, y=Y, dz=R):
    s = np.arange(x0, x1, step)
    return np.stack([s, np.full(len(s), y), ground(s) + dz], 1)


def cable(g, name, P, col="#434C5C", r=R, k=14):
    o = g.add(name, tube(P, r, k), col, smooth_shade=True); o["wide"] = Y
    return o


def put(o, P, r=R, k=14): set_verts(o, tube_verts(P, r, k)[0])


SPH = blob(1, 1, 0, 1, 3)
GLOW = {c: flat("glow" + c, c) for c in ("#F4FF9A", "#FFE14A", "#FF6A4D", "#FFFFFF", "#7DE8FF")}
chunk = blob(.12, 3, .35, .8, 1)


class Burst:
    def __init__(self, g, n, color, seed, size=1.0):
        q = random.Random(seed)
        cols = color if isinstance(color, (list, tuple)) else [color]
        self.p = [(g.add("chunk", chunk, cols[i % len(cols)], line=.6), V3((q.uniform(-1, 1), q.uniform(-.7, .2), q.uniform(.4, 1.3))), q.random()) for i in range(n)]
        self.size = size
    def fly(self, t, t0, at, speed=4.0, life=.9, g=6.5, floor=.05):
        k = t - t0
        for o, v, j in self.p:
            o.hide_render = not 0 <= k < life
            if not o.hide_render:
                p = V3(at) + v * speed * k; p.z = max(p.z - g * k * k, floor)
                o.location, o.rotation_euler = p, (k * 9 * j, k * 7, k * 5)
                o.scale = (max(.02, self.size * (.5 + j) * (1 - k / life) ** .5),) * 3


# ===================================================================== shared models
def ship(g, hull="#2F5F9E", low="#C8412F", kind="cargo"):
    r = empty("ship")
    A = lambda m, c, p=(0, 0, 0), rot=(0, 0, 0), **k: g.add("ship", m, c, at=p, rot=rot, parent=r, **k)
    A(prism([(-3.4, 1.0), (3.9, 1.25), (3.1, -.7), (-3.0, -.7)], 2), hull)
    A(prism([(-3.12, -.3), (3.26, -.3), (3.1, -.72), (-3.0, -.72)], 2.04), low)
    if kind == "cargo":
        A(box(1.5, 1.5, 1.5), "#F6F1E4", (-2.2, 0, 1.75)); A(box(1.56, 1.56, .34), "#3B4A5E", (-2.2, 0, 2.0)); A(cyl(.28, .9, 14), "#E9A23B", (-2.4, 0, 2.9))
        for i in range(6):
            A(box(.95, 1.3, .55), ["#E9A23B", "#4E9E6C", "#E27A6B", "#5B9BEA", "#E9A23B", "#B66FA8"][i], (-.75 + (i % 3) * 1.02, 0, 1.42 + .57 * (i // 3)))
    elif kind in ("layer", "repair"):
        A(box(1.5, 1.5, 1.3), "#F6F1E4", (2.3, 0, 1.85)); A(box(1.56, 1.56, .34), "#3B4A5E", (2.35, 0, 2.1)); A(box(.9, 1.1, .5), "#F6F1E4", (2.3, 0, 2.75))
        A(cyl(.2, .9, 14), "#E9A23B", (1.4, 0, 2.7)); A(cyl(.42, .3, 24), "#E9A23B", (-3.45, -.3, 1.15), (pi / 2, 0, 0)); A(cyl(.14, .34, 14), "#3B4A5E", (-3.45, -.32, 1.15), (pi / 2, 0, 0))
    elif kind == "trawler":
        A(box(1.3, 1.3, 1.3), "#F6F1E4", (1.2, 0, 1.75)); A(box(1.36, 1.36, .3), "#3B4A5E", (1.2, 0, 1.95)); A(cyl(.08, 2.6, 8), "#7A5136", (-.4, 0, 2.3)); A(box(.16, 1.5, 1.7), "#E9A23B", (-2.7, 0, 1.9))
    for o in r.children: o.visible_shadow = False
    return r


def bob(r, x, t, z=0): r.location = (x, .4, SEA + .35 + .08 * sin(t * 2) + z); r.rotation_euler = (0, .025 * sin(t * 1.7), 0)


# ===================================================================== zone A: anchor, armour, plough (x 0..35)
gA = Group(); X0 = .8
sL, sR = np.linspace(-32, X0, 300), np.linspace(X0, 40, 357)
KC, NS, KS, RS = 16, 13, 6, .072
cab = [(cable(gA, "cab", np.stack([s, 0 * s + Y, 0 * s + R], 1), k=KC), s) for s in (sL, sR)]
sA = np.concatenate([sL, sR[1:]]); whole = cable(gA, "whole", np.stack([sA, 0 * sA + Y, 0 * sA + R], 1), k=KC)      # unbroken cable, so no seam shows
sh = np.stack([sR[:4], sR[:4] * 0, sR[:4] * 0], 1)
gEnd = Group()
core = [gEnd.add("insul", tube(sh, .2, 20), "#F4F1E6", smooth_shade=True), gEnd.add("copper", tube(sh, .2, 20), "#D9803A", smooth_shade=True)]
coreL = [gEnd.add("insulL", tube(sh, .2, 20), "#F4F1E6", smooth_shade=True), gEnd.add("copperL", tube(sh, .2, 20), "#D9803A", smooth_shade=True)]
FC = ("#38B6FF", "#FFD23F", "#FF5D73", "#5BE08A", "#B98CFF")
fibres = [gEnd.add("fibre", tube(np.stack([sR[:8], sR[:8] * 0, sR[:8] * 0], 1), .03, 8), c, line=.6, smooth_shade=True) for c in FC]
gHair = Group(); hair = gHair.add("hair", tube(np.stack([np.linspace(0, 1, 30), 0 * np.linspace(0, 1, 30), 0 * np.linspace(0, 1, 30)], 1), .026, 6), "#5A3420", line=.4, smooth_shade=True)
gSteel = Group(); steel = []
for s in (sL, sR):
    m = bpy.data.meshes.new("steel"); m.from_pydata(np.zeros((len(s) * KS * NS, 3)).tolist(), [], tube_faces(len(s), KS, NS))
    o = gSteel.add("steel", m, "#C3CBD3", line=.55, smooth_shade=True); o["wide"] = Y; steel.append((o, s))


def anchor(g):
    root = empty("anchor"); th = np.linspace(math.radians(200), math.radians(340), 17)
    arm = tube([(1.35 * cos(q), 0, 1.35 + 1.35 * sin(q)) for q in th], .17 + .05 * np.sin(np.linspace(0, pi, 17)), 10)
    g.add("arm", arm, "#D8452E", parent=root, smooth_shade=True)
    g.add("shank", cyl(.17, 2.5, 12, .13), "#D8452E", at=(0, 0, 1.3), parent=root)
    g.add("stock", cyl(.1, 1.7, 10), "#B93622", at=(0, 0, 2.2), rot=(0, pi / 2, 0), parent=root)
    g.add("ring", tube([(.24 * cos(q), 0, 2.75 + .24 * sin(q)) for q in np.linspace(0, 2 * pi - .01, 22)], .06, 8), "#8A929C", parent=root)
    for s in (-1, 1):
        g.add("fluke", prism([(-.34, -.28), (.34, -.28), (0, .55)], .22), "#D8452E", at=(s * 1.29, 0, .98), rot=(0, s * .42, 0), parent=root)
    return root


LINK = tube([(.15 * cos(q) * .75, 0, .23 * sin(q)) for q in np.linspace(0, 2 * pi - .02, 18)], .042, 7)
class Chain:
    def __init__(self, g, n): self.l = [g.add("link", LINK, "#8A929C", line=.7) for _ in range(n)]
    def set(self, top, end, sag=0):
        n = max(2, int((end - top).length / .33)); dv = end - top
        for i, o in enumerate(self.l):
            o.hide_render = i >= n
            if i < n:
                u = i / n; p = top.lerp(end, u); p.x += sag * sin(pi * u); o.location = p
                o.rotation_euler = (0, math.atan2(dv.x, dv.z), 0); o.rotation_euler.rotate_axis("Z", pi / 2 * (i % 2))


gAnc = Group(); anc = anchor(gAnc); chain = Chain(gAnc, 46); shipA = ship(gAnc)
gPl = Group(); pl = empty("plough")
for m, c, p, r in ((box(3.4, .28, .24), "#5B6470", (0, -.55, .14), (0, 0, 0)), (box(3.4, .28, .24), "#5B6470", (0, 1.2, .14), (0, 0, 0)),
                   (prism([(-1.4, 1.0), (-1.1, 1.75), (1.0, 1.75), (1.6, 1.0)], 1.5), "#F2B62B", (0, .35, 0), (0, 0, 0)),
                   (box(.24, .24, .95), "#D89A1C", (-1.1, -.5, .65), (0, 0, 0)), (box(.24, .24, .95), "#D89A1C", (1.1, -.5, .65), (0, 0, 0)),
                   (box(.8, .7, .5), "#F6F1E4", (.35, .3, 2.0), (0, 0, 0)), (cyl(.16, .16, 14), "#FFE98A", (1.35, -.46, 1.4), (0, pi / 2, 0))):
    gPl.add("pl", m, c, at=p, rot=r, parent=pl)
share = gPl.add("share", prism([(-.55, 1.1), (.15, 1.1), (.5, -1.5), (.1, -1.62), (-.35, -1.3)], .3), "#8A929C", at=(-.35, -.42, 0), parent=pl)
tow = gPl.add("tow", tube([(0, 0, 0), (4, 0, 3), (9, 0, 6.6)], .05, 6), "#3B4250", line=.6)
gTr = Group(); NT = 260; tx = np.linspace(9, 35, NT)
trench = gTr.add("trench", mesh("trench", [(x, -2.515, 0) for x in tx] * 2, [(i, i + 1, NT + i + 1, NT + i) for i in range(NT - 1)]), "#7A5136", line=0)
gB = Group()
SAND = "#D6BB80"
land = [Burst(gB, 20, SAND, i) for i in (1, 2, 3)]
snap = [Burst(gB, 16, "#2E333D", 4), Burst(gB, 12, "#D9803A", 5), Burst(gB, 12, "#F4F1E6", 6)]
spray = [Burst(gB, 1, ["#B98A5A", "#9C6E48", SAND][i % 3], 50 + i) for i in range(46)]
furrow = [Burst(gB, 1, SAND, 200 + i) for i in range(26)]
gLt = Group(); light = [gLt.add("light", SPH, mat=GLOW["#F4FF9A"], line=0, scale=.17) for _ in range(7)]
# trawler with its net
gNet = Group(); trawl = ship(gNet, "#3E8A6B", "#F2B62B", "trawler"); net = empty("net")
for i in range(7):
    u = i / 6; rr = 1.25 * (1 - u) ** .7 + .18
    gNet.add("net", tube([(-u * 3.6, rr * cos(q) * .9, rr * sin(q)) for q in np.linspace(0, 2 * pi - .01, 24)][::1], .05 if i else .09, 5) if False else
             mesh("ring", *(lambda v: (v, tube_faces(25, 5)))(tube_verts([(-u * 3.6 + .02 * q, 0, 0) for q in range(25)], .01, 5)[0])), "#3F7F5F", parent=net, line=.4)
for o, i in zip(net.children, range(7)):
    u = i / 6; rr = 1.25 * (1 - u) ** .7 + .18; q = np.linspace(0, 2 * pi, 25); w = .05 if i else .1
    c = np.stack([np.full(25, -u * 3.6), rr * np.cos(q) * .9, rr * np.sin(q)], 1); n1 = np.stack([0 * q, np.cos(q), np.sin(q)], 1); n2 = np.array([1.0, 0, 0])
    an = np.linspace(0, 2 * pi, 5, endpoint=False)
    set_verts(o, (c[:, None] + w * (np.cos(an)[None, :, None] * n1[:, None] + np.sin(an)[None, :, None] * n2)).reshape(-1, 3))
for k in range(9):
    q = 2 * pi * k / 9
    P = [(-u * 3.6, (1.25 * (1 - u) ** .7 + .18) * cos(q) * .9, (1.25 * (1 - u) ** .7 + .18) * sin(q)) for u in np.linspace(0, 1, 12)]
    gNet.add("mesh", tube(P, .035, 5), "#4E9E6C", parent=net, line=.3)
warp = gNet.add("warp", tube([(0, 0, 0), (1, 0, 1), (2, 0, 2)], .04, 6), "#3B4250", line=.5)

TAU = [(0, 0), (3.45, 3.10), (4.7, 4.1), (10.6, 4.55), (30.0, 4.56), (64.0, 1.0), (66.7, 2.1), (68.0, 3.1), (68.8, 4.2), (69.4, 5.0), (70.6, 5.75), (71.4, 6.7), (72.1, 7.25), (72.9, 8.15),
       (74.1, 9.6), (75.0, 10.5), (75.6, 11.25), (76.3, 11.85), (78.9, 14.3)]
def tauof(t):
    if t > 100: return t - DUR
    for (x0, y0), (x1, y1) in zip(TAU, TAU[1:]):
        if t < x1: return y1 if y1 < y0 else lerp(y0, y1, (t - x0) / (x1 - x0))
    return TAU[-1][1]

T_LAND, T_PULL, T_SNAP, T_ARM, T_LAND2, T_DRAG, T_PL0, T_PL1, T_LAND3, T_SLIDE = .62, 2.15, 3.10, 5.0, 6.75, 7.05, 8.0, 11.5, 11.45, 11.75
def plough_x(t): return lerp(10.8, 24.5, ramp(t, T_PL0, T_PL1)) + 14 * into(t, T_PL1, T_PL1 + 1.6)
def bury(x, px):
    k = np.clip((px - .4 - x) / 2.6, 0, 1) * np.clip((x - 10.2) / 2.2, 0, 1); return k * k * (3 - 2 * k)

def anchor_state(t):
    if t < 4.6:
        z0 = lerp(4.6, -.35, into(0, -.35, T_LAND))
        zf = lerp(4.6, -.35, into(t, -.35, T_LAND)) if t >= -.0001 else lerp(5.6, z0, into(t, -2.6, 0))
        pull = into(t, T_PULL, T_SNAP) * 2.3; up = out(t, T_SNAP, T_SNAP + .9) * 5.5
        return X0 - .05 + pull * .25 + up * .5, zf + pull + up, .04 * sin(t * 5) * (t < T_LAND) + .16 * ramp(t, T_PULL, T_SNAP) + up * .06, X0 + .9 + 1.6 * ramp(t, T_PULL, 4.6)
    if t < 9.3:
        zf = lerp(7.5, -.35, into(t, 6.0, T_LAND2)); d = ease(t, T_DRAG, 8.6)
        return 1.6 + 4.6 * d, zf + .95 * pulse(t, T_DRAG, 9.4, .4), .2 * pulse(t, T_DRAG, 9.4, .4), 2.6 + 5.0 * d
    zf = lerp(7.5, -.42, into(t, 10.7, T_LAND3)); x = 17.6 + 7.0 * (ramp(t, T_SLIDE, 14.9) ** 1.2)
    return x, zf + .05 * sin(t * 17) * (t > T_SLIDE), .2 * pulse(t, T_SLIDE, 16, .3), x + 1.3

def path(s, side, t, ax, az, px):
    x, zz = s.copy(), np.full_like(s, R)
    if t < T_SNAP:
        h = max(0, az + .30 - R)
        if t > T_PULL - .1:
            zz += h * np.exp(-np.abs(s - X0) / 1.7 * (1 + .4 * np.abs(s - X0))); x += .25 * h * np.exp(-((s - X0) / 2.5) ** 2)
    else:
        k = t - T_SNAP; heal = 1 - ease(t, 6.15, 6.7)
        gap = 1.35 * (1 - math.exp(-6 * k) * cos(13 * k)) * heal
        lift = (1.9 * math.exp(-2.2 * k) * abs(cos(5 * k)) + .75) * heal
        q = np.abs(s - X0); x += side * gap * np.exp(-q / 2.2); zz += lift * np.exp(-(q / 1.5) ** 1.6)
    if T_DRAG - .1 < t < 9.4:
        x += 4.6 * ease(t, T_DRAG, 8.6) * np.exp(-(np.abs(s - 1.6) / 4.2) ** 2); zz += max(0, az + .30 - R) * np.exp(-(np.abs(x - ax) / 1.5) ** 1.5)
    if t < T_SNAP or t > 6.7: x[-1 if side < 0 else 0] -= side * .06
    b = bury(x, px)
    return np.stack([x, Y - .22 * b, zz - (R + 1.35) * b], 1)

def zoneA(T):
    on = T < 22.6 or 64.0 < T < 78.75 or T > 106.9
    gA.show(on); gAnc.show(on); gB.show(False) if not on else None; gB.on = None
    if not on:
        for g in (gEnd, gSteel, gPl, gTr, gLt, gNet, gHair): g.show(False)
        return 0
    t = tauof(T); px = plough_x(t); ax, az, tilt, sx = anchor_state(t)
    bob(shipA, sx, T)
    anc.location, anc.rotation_euler = (ax, Y + .12, az), (0, tilt, 0)
    top = V3((ax + 3 * sin(tilt), Y + .12, az + 3 * cos(tilt)))
    chain.set(top, V3((sx + 2.7, -.4, SEA + 1.1)), .5 * (1 - ramp(t, T_PULL - .3, T_PULL + .2)) if t < 4.6 else .25)
    cur = []
    for (o, s), side in zip(cab, (-1, 1)):
        P = path(s, side, t, ax, az, px); cur.append(P); rr = np.full(len(s), R)
        if t < T_SNAP or t > 6.7: rr[-1 if side < 0 else 0] = R * .9
        put(o, P, rr, KC)
    joined = t < T_SNAP or t >= 6.75
    whole.hide_render = not joined
    for c in cab: c[0].hide_render = joined
    if joined: put(whole, np.concatenate([cur[0][:-1], (cur[0][-1:] + cur[1][:1]) / 2, cur[1][1:]]), R, KC)
    arm = ease(t, T_ARM, 6.15); gSteel.show(arm > 0)
    if arm > 0:
        for (o, s), P in zip(steel, cur):
            _, N, B = tube_verts(P, .1, 3); q = np.abs(s - X0); reach = 5.2 * arm if t < 6.15 else 60; VV = []
            for j in range(NS):
                th = 2 * np.pi * j / NS + s * 2.1; grow = np.clip((reach - q - .12 * (j % 3)) / .25, 0, 1)
                C = P + (R - .12 + .165 * grow)[:, None] * (np.cos(th)[:, None] * N + np.sin(th)[:, None] * B)
                VV.append(tube_verts(C, RS * grow + 1e-4, KS)[0])
            set_verts(o, np.concatenate(VV))
    red = max(pulse(t, 2.5, 3.9, .3) * .75, pulse(t, T_DRAG + .25, 8.9, .25) * .7)
    lime = max(pulse(t, 5.45, 6.35, .2) * .85, pulse(t, 12.1, 13.6, .3) * .8)
    L.tint([c[0] for c in cab] + [whole], RED, red)
    for o, _ in steel: L.tint(o, LIME if lime >= red else RED, max(lime, red))
    if gEnd.show(T_SNAP <= t < 6.6):
        for grp, P, sgn in ((core, cur[1], 1), (coreL, cur[0][::-1], -1)):
            e = P[0]; d = P[0] - P[2]; d = d / np.linalg.norm(d)
            for o, r, ln in zip(grp, (.215, .13), (.16, .34)):
                set_verts(o, tube_verts(np.stack([e + d * u for u in np.linspace(-.05, ln, 4)]), r, 20)[0])
            if sgn == 1:
                for i, o in enumerate(fibres):
                    g = 2 * pi * i / 5
                    set_verts(o, tube_verts(np.stack([e + d * (.3 + .42 * u) + np.array([0, cos(g), sin(g)]) * (.055 + .13 * u * u) for u in np.linspace(0, 1, 8)]), .026, 8)[0])
                    if i == 1: L.tint(o, LIME, pulse(T, 5.2, 7.0))
                if gHair.show(5.5 < T < 7.6):
                    tip = e + d * .62; k = 1 - (1 - ramp(T, 5.6, 6.5)) ** 3; f = into(T, 7.0, 7.6)
                    u = np.linspace(0, 1, 30)
                    set_verts(hair, tube_verts(np.stack([tip[0] - .28 + .55 * u, 0 * u + tip[1] - .35, tip[2] + .26 + 1.3 * (1 - k) + 2 * f + .045 * np.sin(u * 11 + T * 2) - .10 * u], 1), .026, 6)[0])
    else: gHair.show(False)
    if gPl.show(7.7 < t < 13.2):
        pl.location, pl.rotation_euler = (px, Y + .1, .03 * sin(T * 23)), (0, .012 * sin(T * 19), 0)
        tow.location = (px + 1.5, Y + .3, 1.2); L.tint(share, LIME, pulse(t, 9.5, 10.3) * .85)
    if gTr.show(t > 7.7):
        dep = 2.05 * np.clip((px + .1 - tx) / .7, 0, 1) * np.clip((tx - 10.4) / 1.6, 0, 1)
        set_verts(trench, np.concatenate([np.stack([tx, 0 * tx - 2.515, -.02 - .33 * np.clip((px - 2.6 - tx) / 1.5, 0, 1)], 1), np.stack([tx, 0 * tx - 2.515, -dep - .02], 1)]))
    for i, b in enumerate(spray): t0 = 8.6 + i * .062; b.fly(t, t0, (plough_x(t0) - .5, Y - .1, .2), 3.0, .7)
    for i, b in enumerate(furrow): t0 = T_SLIDE + .1 + i * .12; b.fly(t, t0, (anchor_state(t0)[0] + .6, Y - .2, .1), 2.6, .6)
    land[0].fly(t, T_LAND, (X0, Y, .1)); land[1].fly(t, T_LAND2, (1.6, Y, .1)); land[2].fly(t, T_LAND3, (17.6, Y, .1))
    for b in snap: b.fly(t, T_SNAP, (X0 + .5, Y - .3, 2.6), 6, 1.0, 5)
    gLt.show(t > 12.0)
    if t > 12.0:
        for i, o in enumerate(light):
            x = 11.5 + ((t - 12.3) * 7 + i * 3.4) % 21; o.location = (x, -2.9, R - (R + 1.35) * float(bury(np.array([x]), px)[0]))
    if gNet.show(64.0 < T < 69.3):
        nx = -7.6 + 5.4 * ease(T, 64.4, 67.1) - 9 * into(T, 67.6, 69.2)
        net.location, net.rotation_euler = (nx, Y + .1, 1.15 + .08 * sin(T * 7)), (0, .05 * sin(T * 5), 0)
        bx = nx - 3.6; bob(trawl, bx, T + 1)
        set_verts(warp, tube_verts([(nx + .05, Y, 2.2), (nx * .5 + bx * .5 - .7, -1, 4.6), (bx - 2.7, .2, SEA + 2.2)], .04, 6)[0])
        for o in net.children: L.tint(o, RED, pulse(T, 66.0, 67.2) * .8)
    return 1.2 * math.exp(-7 * (t - T_LAND)) * (t >= T_LAND) + 1.3 * math.exp(-7 * (t - T_SNAP)) * (t >= T_SNAP) + .8 * math.exp(-7 * (t - T_LAND2)) * (t >= T_LAND2)


# ===================================================================== zone B: inside the cable, big model at x=-14
gG = Group(); gM = Group(); DX, DY, DZ = -14.0, -2.6, 2.7
GLASS, JELLY = flat("glass", "#BFF3FF", alpha=.42), flat("jelly", "#46D6B4", alpha=.5)
NG = 80
glass = gG.add("glass", tube(np.stack([np.linspace(0, 1, NG)] + [np.zeros(NG)] * 2, 1), .1, 18), mat=GLASS, line=0, smooth_shade=True); glass.visible_shadow = False
gedge = [gG.add("gedge", tube(np.stack([np.linspace(0, 1, NG)] + [np.zeros(NG)] * 2, 1), .1, 5), mat=L.inkline, line=0) for _ in range(2)]
flashes = [gG.add("flash", SPH, mat=GLOW["#F4FF9A"], line=0) for _ in range(9)]
leak = [gG.add("leak", cyl(.02, 1, 8, .09), mat=GLOW["#FF6A4D"], line=0) for _ in range(9)]
mf = [gM.add("mf", tube(np.stack([np.linspace(-6, 5, 40)] + [np.zeros(40)] * 2, 1), .085, 10), c, smooth_shade=True) for c in FC]
def shell(name, r, col, mat=None, ln=1): return gM.add(name, tube(np.stack([np.linspace(0, 1, 12)] + [np.zeros(12)] * 2, 1), r, 32), col, mat=mat, line=ln, smooth_shade=True)
jelly = shell("jelly", .42, "#46D6B4", JELLY, 0); jelly.visible_shadow = False
jcap = [gM.add("jcap", tube(np.stack([np.linspace(0, 1, 12)] + [np.zeros(12)] * 2, 1), .02, 5), mat=L.inkline, line=0) for _ in range(2)]
copper, skin = shell("cop", .50, "#D9803A"), shell("skin", .66, "#434C5C")
cards = []
for i in range(7):
    e = empty("card"); w, h = .42, .30
    q = [gM.add("card", prism([(-w, -h), (w, -h), (w, h), (-w, h)], .08), "#E0362C", parent=e, line=.8), gM.add("play", prism([(-.12, -.15), (.17, 0), (-.12, .15)], .06), "#FFFFFF", at=(0, -.07, 0), parent=e, line=0)]
    cards.append((e, q))

def gpath(bend):
    u = np.linspace(0, 1, NG); ln = 11.0; ang = bend * 1.9 / (1 + np.exp(-(u - .56) * 70)); d = ln / NG
    x = np.cumsum(np.cos(ang)) * d; z = np.cumsum(np.sin(ang)) * d
    return np.stack([DX - 6 + x, np.full(NG, DY), DZ + z], 1)

def zoneB(T):
    a_, b_ = 9.4 < T < 22.6, 106.9 < T < 113.2
    gG.show(a_ and T < 17.6); gM.show((a_ and T > 16.4) or b_)
    if gG.on:
        bend = ease(T, 14.1, 14.9) * (1 - ease(T, 16.2, 16.8)); sh_ = 1 - .75 * ease(T, 16.5, 17.4)
        P = gpath(bend); r = .30 * sh_; set_verts(glass, tube_verts(P, r, 18)[0]); _, N, _ = tube_verts(P, .1, 3)
        for o, s in zip(gedge, (-1, 1)): set_verts(o, tube_verts(P + N * r * s + np.array([0, -.02, 0]), .018, 5)[0])
        for i, o in enumerate(flashes):
            u = ((T - 10.6) * .42 + i / 9) % 1.0; stop = bend > .5 and u > .57
            k = int(u * (NG - 1)); o.hide_render = stop or T < 11.4 and u > (T - 10.4) * .9 or T > 17.0
            q = P[min(k + 1, NG - 1)] - P[max(k - 1, 0)]; o.location = P[k]; o.rotation_euler = (0, -math.atan2(q[2], q[0]), 0)
            o.scale = (.34 * sh_, .17 * sh_, .17 * sh_)
        K = P[int(.565 * NG)]
        for i, o in enumerate(leak):
            k = pulse(T, 15.3, 16.4, .2); o.hide_render = k < .02
            an = -.9 + 1.9 * i / 8 + .05 * sin(T * 9 + i); ln = k * (1.5 + .5 * sin(T * 13 + i * 2)); o.scale = (1.3, 1.3, max(.01, ln))
            o.location = (K[0] + (r + ln / 2) * cos(an), DY - .05, K[2] + (r + ln / 2) * sin(an)); o.rotation_euler = (0, pi / 2 - an, 0)
    if gM.on:
        g = ease(T, 16.5, 17.6) if a_ else 1; X = lambda x: DX + x
        for i, o in enumerate(mf):
            an = 2 * pi * i / 5 + .3; sp = .19 * g + (2.2 * (1 - g) if a_ else 0); u = np.linspace(-6, 4.6 - .35 * i, 40); fl = np.clip((u - 2.4) / 2.2, 0, 1) ** 2 * .35
            set_verts(o, tube_verts(np.stack([X(u), DY + (sp * .8 + fl * .5) * cos(an) + 0 * u, DZ + (sp + fl) * sin(an) + .02 * np.sin(u * 2 + T * 2)], 1), .085, 10)[0]); o.hide_render = g < .02
        def ext(o, x0, x1, r, n=12, k=32):
            o.hide_render = x1 - x0 < .05
            if x1 - x0 >= .05: set_verts(o, tube_verts(np.stack([X(np.linspace(x0, x1, n)), np.full(n, DY), np.full(n, DZ)], 1), r, k)[0])
        j1 = -6 + 8.2 * ease(T, 18.0, 18.9) if a_ else 2.2; ext(jelly, -6, j1, .42)
        for o, s in zip(jcap, (-1, 1)):
            o.hide_render = jelly.hide_render
            if j1 > -5.9: set_verts(o, tube_verts(np.stack([X(np.linspace(-6, j1, 12)), np.full(12, DY - .05), np.full(12, DZ + .42 * s)], 1), .018, 5)[0])
        ext(copper, -6, -6 + 6.6 * ease(T, 19.3, 20.3) if a_ else .6, .50); ext(skin, -6, -6 + 4.6 * ease(T, 20.6, 21.3) if a_ else -1.4, .66)
        L.tint(copper, LIME, pulse(T, 20.0, 21.0) * .8 if a_ else 0)
        for i, (e, q) in enumerate(cards):
            u = ((T - 107.2) * .26 + i / 7) % 1; vis = b_ and T > 107.7
            for o in q: o.hide_render = not vis
            e.location = (X(-1.6 + 8.4 * u), DY - .75, DZ + .10 * sin(T * 3 + i * 2) + .5 * max(0, u - .55)); s_ = min(1, u * 9) * 1.0; e.scale = (max(.01, s_),) * 3


# ===================================================================== zone C: light fades, repeaters, power (x 40..106)
gC = Group(); PC = line(39.9, 108, .14); cabC = cable(gC, "cabC", PC)
RX = (61.0, 71.5, 50.5)
reps = []
for x in RX:
    e = empty("rep"); q = [gC.add("rep", cyl(.62, 1.9, 28), "#9FB0BF", rot=(0, pi / 2, 0), parent=e)]
    for s in (-1, 1): q.append(gC.add("bell", cyl(.62, .8, 28, .34), "#6E7F90", at=(s * 1.35, 0, 0), rot=(0, s * pi / 2, 0), parent=e))
    for s in (-.6, .6): q.append(gC.add("band", cyl(.66, .16, 28), "#E9A23B", at=(s, 0, 0), rot=(0, pi / 2, 0), parent=e))
    lamp = gC.add("lamp", SPH, "#FFE14A", at=(0, -.6, .12), scale=.17, parent=e, smooth_shade=True); reps.append((e, q, lamp, x))
gP = Group(); beam = gP.add("beam", SPH, "#F4FF9A", mat=GLOW["#F4FF9A"], line=0); halo = gP.add("halo", SPH, mat=flat("halo", "#FFF6B0", alpha=.35), line=0); halo.visible_shadow = False
dropC = Burst(gC, 18, SAND, 31)
gPlug = Group(); plug = empty("plug")
for m, c, p, r in ((box(.95, .6, .75, .8), "#F6F1E4", (0, 0, .4), (0, 0, 0)), (box(.12, .1, .5), "#C3CBD3", (-.22, 0, -.2), (0, 0, 0)), (box(.12, .1, .5), "#C3CBD3", (.22, 0, -.2), (0, 0, 0))):
    gPlug.add("plug", m, c, at=p, rot=r, parent=plug)
cord = gPlug.add("cord", tube(np.stack([np.zeros(20), np.zeros(20), np.linspace(0, 1, 20)], 1) + np.array([[1e-3 * i, 0, 0] for i in range(20)]), .07, 8), "#3B4250", smooth_shade=True)
gCu = Group(); PCu = np.array([p for p in PC if 63.2 < p[0] < 67.6]); cu = gCu.add("cu", tube(PCu, R + .02, 16), "#D9803A", smooth_shade=True); cu["wide"] = Y
cuL = [gCu.add("lip", cyl(R + .07, .22, 20), "#2E333D", at=(x, Y, R), rot=(0, pi / 2, 0)) for x in (63.2, 67.6)]
gSt = Group(); SX = 90.5
st = empty("station"); st.location = (SX, -1.0, G(SX))
for m, c, p, r in ((box(3.4, 2, 1.9), "#F6F1E4", (0, 0, .95), (0, 0, 0)), (prism([(-2.0, 0), (2.0, 0), (1.5, .8), (-1.5, .8)], 2.3), "#D8452E", (0, 0, 1.9), (0, 0, 0)), (box(.7, .1, 1.1), "#5B6470", (-.9, -1.0, .55), (0, 0, 0)),
                   (box(.8, .1, .6), "#8FD8DA", (.7, -1.0, 1.15), (0, 0, 0)), (cyl(.09, 3.2, 8), "#5B6470", (2.6, .3, 1.6), (0, 0, 0)), (box(1.3, .1, .12), "#5B6470", (2.6, .3, 2.9), (0, 0, 0))):
    gSt.add("st", m, c, at=p, rot=r, parent=st)
BOLT = prism([(-.05, .75), (.38, .75), (.12, .18), (.42, .18), (-.22, -.8), (.02, -.08), (-.32, -.08)], .18)
sign = gSt.add("sign", BOLT, "#FFD23F", at=(0, -1.25, 3.7), parent=st, scale=1.0)
for i in range(3):
    P = [(3.6 + .25 * sin(u * 2 + i), .5 + i * .5, u * 1.9) for u in np.linspace(0, 1, 8)]
    gSt.add("palm", tube(P, .12, 8), "#8A5A3A", parent=st, smooth_shade=True) if i == 1 else None
    if i == 1:
        for k in range(6):
            q = 2 * pi * k / 6; gSt.add("leaf", blob(1, 70 + k, .08, .25, 2), "#4E9E6C", at=(P[-1][0] + .55 * cos(q), P[-1][1] + .4 * sin(q), 2.0), scale=(.7, .35, .5), rot=(0, 0, q), parent=st)
gBo = Group(); bolts = [gBo.add("bolt", BOLT, "#FFD23F", scale=.8) for _ in range(9)]

def zoneC(T):
    on = 20.9 < T < 47.5
    gC.show(on); gSt.show(on or 41 < T < 49); gC.on = None if on else False
    if not on:
        for g in (gP, gPlug, gCu, gBo): g.show(False)
        return 0
    px = 44 + 14.4 * ramp(T, 21.4, 25.9) if T < 28.9 else (lerp(58.4, 61, ease(T, 28.9, 29.35)) if T < 29.5 else 61 + 11 * (T - 29.5))
    fade = 1 - .84 * ease(T, 23.4, 25.7) if T < 29.45 else 1.0
    if gP.show(T < 32.4 and px < 100):
        z = G(px) + R; s = (.30 + .22 * fade) * (1 + .07 * sin(T * 22)); beam.location = halo.location = (px, Y - .3, z); beam.scale = (s * 1.35, s, s); halo.scale = (s * 2.1, s * 1.6, s * 1.6)
        halo.scale *= .72 + .28 * fade; L.tint(beam, '#C46A2A', 1 - fade)
    for i, (e, q, lamp, x) in enumerate(reps):
        dz = 7.5 * (1 - into(T, 27.5, 28.45)) if i == 0 else 7.5 * (1 - into(T, 29.6 + .3 * i, 30.3 + .3 * i))
        e.location = (x, Y, G(x) + R + dz); vis = T > (27.4 if i == 0 else 29.5)
        for o in q + [lamp]: o.hide_render = not vis
        dead = ease(T, 32.7, 33.1) * (1 - ease(T, 41.0, 41.3))
        L.tint(q, LIME if T < 32 else RED, pulse(T, 30.7, 32.0) * .8 if T < 32 else pulse(T, 32.9, 35.6) * .6 * (i == 0))
        lamp["base"] = "#FFE14A"; L.tint(lamp, "#3B4250", dead)
    dropC.fly(T, 28.45, (61, Y - .3, .1), 3.5, .8)
    if gPlug.show(33.0 < T < 36.6):
        poke = abs(sin((T - 34.0) * 5.2)) if T > 34.0 else 0; x = 64.0 + .55 * sin((T - 33.4) * 2.3)
        z = lerp(7.5, .75, out(T, 33.1, 34.0)) + .5 * poke + 8 * into(T, 35.7, 36.5); plug.location, plug.rotation_euler = (x, Y - .5, z), (0, .12 * sin(T * 6), 0)
        u = np.linspace(0, 1, 20); set_verts(cord, tube_verts(np.stack([x + .5 * np.sin(u * 3) * u + .002 * u, 0 * u + Y - .5, z + .7 + 8 * u], 1), .07, 8)[0])
    if gCu.show(T > 35.7):
        k = ease(T, 35.9, 36.6); n = len(PCu); s0 = PCu[0] + (PCu - PCu[0]) * max(k, .02); put(cu, s0, R + .02, 16)
        cuL[1].location.x = lerp(63.2, 67.6, k); L.tint(cu, "#FFD23F", max(pulse(T, 36.6, 38.2) * .7, ease(T, 40.6, 41.2) * .6))
    L.tint(sign, LIME, pulse(T, 38.4, 39.6) * .8); sign.scale = (1 + .12 * abs(sin(T * 6)),) * 3
    gBo.show(T > 39.2); gBo.on = None
    if T > 39.2:
        for i, o in enumerate(bolts):
            k = T - 39.3 - i * .24; x = 87.5 - 13.5 * max(k, 0); o.hide_render = k < 0 or x < 62; o.location = (x, Y - .5, G(x) + 1.0 + .1 * sin(T * 20 + i)); o.rotation_euler = (0, .25 * sin(T * 9 + i), 0)
    return .9 * math.exp(-7 * (T - 28.45)) * (T >= 28.45)


# ===================================================================== zone L: laying over the hills (x 105..160)
gL = Group(); layer = ship(gL, "#F0803C", "#F6F1E4", "layer")
gL.add("hold", box(3.0, .06, 1.25), "#26303C", at=(-.55, -1.02, .22), parent=layer)
coil = [gL.add("coil", tube([(1.28 * cos(q), .34 * sin(q), 0) if False else (1.28 * cos(q) * (1 - .0 * i), -.02 * i, .1 * sin(q)) for q in np.linspace(0, 2 * pi - .02, 40)], .085, 8), "#434C5C", at=(-.55, -1.08, -.2 + .17 * i), parent=layer, line=.7, smooth_shade=True) for i in range(6)]
for o in layer.children: o.visible_shadow = False
sl = np.linspace(104, 156, 420); cabL = cable(gL, "cabL", line(104, 156, 52 / 420)[:420]); hillB = [Burst(gL, 14, ["#434C5C", "#D9803A", SAND], 60 + i) for i in range(2)]
gsl = ground(sl)
hull = gsl.copy()
def _hull():
    idx = []
    for i in range(len(sl)):
        while len(idx) > 1 and (gsl[idx[-1]] - gsl[idx[-2]]) * (sl[i] - sl[idx[-1]]) <= (gsl[i] - gsl[idx[-1]]) * (sl[idx[-1]] - sl[idx[-2]]): idx.pop()
        idx.append(i)
    m = (sl >= 118) & (sl <= 140); h = np.interp(sl, sl[idx], gsl[idx]); return np.where(m, h, gsl)
i0, i1 = np.searchsorted(sl, 125.5), np.searchsorted(sl, 132.5)
hull = gsl.copy(); hull[i0:i1] = np.interp(sl[i0:i1], [125.5, 132.5], [gsl[i0], gsl[i1]])
for a0, b0 in ((121.0, 125.5), (132.5, 137.0)):
    j0, j1 = np.searchsorted(sl, a0), np.searchsorted(sl, b0); hull[j0:j1] = np.maximum(gsl[j0:j1], np.interp(sl[j0:j1], [a0, b0], [gsl[j0], gsl[j1]]))

def ship_x(T): return 108.5 + 6.0 * ramp(T, 42, 46.3) + 34 * ease(T, 45.8, 51.6) + 3.0 * ramp(T, 51, 57)
def zoneL(T):
    if not gL.show(41.5 < T < 58.8): return 0
    gL.on = None
    x = ship_x(T); bob(layer, x, T)
    for i, o in enumerate(coil): o.rotation_euler = (0, .02 * sin(T * 9 + i), 0); L.tint(o, LIME, pulse(T, 43.9, 46.3) * .85); o.location.x = -.55 + .05 * sin(T * 8 + i * 1.3)
    sx, sz = x - 3.55, SEA + 1.75; td = sx - 5.5
    slack = ease(T, 52.4, 53.8); vib = .05 * sin(T * 40) * (1 - slack) * ramp(T, 48.6, 49.5) * (sl > 125.5) * (sl < 132.5) * np.sin((sl - 125.5) / 7 * pi)
    z = hull + (gsl - hull) * slack + vib + R; bx = np.minimum(sl, sx); k = np.clip((sl - td) / 5.5, 0, 1)
    g0 = np.interp(td, sl, z); z = np.where(sl > td, g0 + (sz - g0) * k ** 2.1, z)
    P = np.stack([np.where(sl > sx, sx + (sl - sx) * .002, sl), np.full(len(sl), Y) + np.where(sl > td, (2.0) * k ** 2, 0), z], 1); put(cabL, P)
    r_, g_ = pulse(T, 48.3, 52.2) * .8, pulse(T, 53.6, 56.2) * .8; L.tint(cabL, RED if r_ > g_ else LIME, max(r_, g_))
    for b, hx in zip(hillB, (125.6, 132.4)): b.fly(T, 51.2, (hx, Y - .4, G(hx) + .3), 3.0, .9, floor=1.0)
    return .5 * math.exp(-6 * (T - 51.2)) * (T >= 51.2)


# ===================================================================== zone D: the deep, hose and shark (x 156..190)
gD = Group(); cabD = cable(gD, "cabD", line(155.8, 196, .14))
hose = gD.add("hose", tube(line(166, 171.6, .14, y=-.8), R * 1.0, 16), "#4FB64A", smooth_shade=True); hose["wide"] = Y
HP = line(163.0, 170.0, .12, y=-.8); noz = [gD.add("noz", cyl(.36, .5, 20), "#E9B23B", rot=(0, pi / 2, 0)), gD.add("noz", cyl(.2, .55, 20, .3), "#E9B23B", rot=(0, pi / 2, 0))]
hstripe = gD.add("stripe", tube(HP, .06, 6), "#F2D24B", line=0)
shark = empty("shark"); u = np.linspace(0, 1, 26); pr = .62 * np.sin(np.clip(u * 1.08 + .04, 0, 1) * pi) ** .75 * (1 - .45 * u) + .05
body = gD.add("shark", tube(np.stack([-2.2 + 4.6 * u, 0 * u, .12 * np.sin(u * 3)], 1), pr, 20), "#6E8CA6", parent=shark, smooth_shade=True)
belly = gD.add("belly", tube(np.stack([-1.85 + 3.6 * u, 0 * u - .05, .12 * np.sin(u * 3) - .16], 1), pr * .86, 20), "#EEF3F2", parent=shark, line=0, smooth_shade=True)
gD.add("fin", prism([(-.35, .45), (.55, .45), (.65, 1.25)], .12), "#5F7D98", parent=shark)
tail = gD.add("tail", prism([(0, -.12), (0, .14), (.85, 1.05), (.55, .05), (.75, -.75)], .12), "#5F7D98", at=(2.3, 0, .02), parent=shark)
pec = [gD.add("pec", prism([(-.3, 0), (.35, 0), (.75, -.95)], .1), "#5F7D98", at=(-.4, s * .5, -.25), rot=(s * .35, 0, 0), parent=shark) for s in (-1, 1)]
eye = [gD.add("eye", SPH, "#FFFFFF", at=(-1.42, -.42, .26), scale=.15, parent=shark, line=.7), gD.add("pup", SPH, "#14110F", at=(-1.47, -.55, .26), scale=.075, parent=shark, line=0)]
brow = gD.add("brow", box(.42, .08, .07), "#2F3E50", at=(-1.42, -.52, .47), parent=shark, line=0)
gill = [gD.add("gill", box(.035, .05, .3), "#2F3E50", at=(-.85 + .14 * i, -.55, .06), parent=shark, line=0) for i in range(3)]
mouth = gD.add("mouth", tube([(-1.75 + .9 * v, -.40 - .1 * v, -.16 - .10 * sin(v * pi)) for v in np.linspace(0, 1, 8)], .03, 5), "#2F3E50", parent=shark, line=0)

def zoneD(T):
    if not gD.show(55.5 < T < 64.6): return
    x0 = lerp(159.5, 164.6, 1); drop = 6.5 * (1 - out(T, 60.0, 60.8)); P = HP.copy(); P[:, 2] += drop + .25 * np.sin((P[:, 0] - 163) * .9 + T * 2) * (drop > .02) * min(1, drop)
    put(hose, P[:len(hose.data.vertices) // 16] if len(P) * 16 >= len(hose.data.vertices) else P, R, 16) if False else None
    HV(hose, P)
    set_verts(hstripe, tube_verts(P + np.array([0, -R * .85, .14]), .05, 6)[0])
    noz[0].location = (163.0 - .15, -.8, P[0, 2]); noz[1].location = (163.0 - .62, -.8, P[0, 2]); noz[1].rotation_euler = (0, pi / 2, 0)
    L.tint([hose], LIME, pulse(T, 60.6, 61.6) * .5); L.tint(cabD, LIME, pulse(T, 59.6, 61.4) * .7)
    k = out(T, 61.3, 62.3); lv = into(T, 63.2, 64.5); sn = pulse(T, 62.2, 63.1)
    shark.location = (lerp(176, 168.4, k) + 1.0 * lv + .06 * sin(T * 24) * sn, -3.4, 2.0 - .55 * sn + 3.6 * lv + .08 * sin(T * 3)); shark.rotation_euler = (0, .22 * sn - .5 * lv, .12 * sin(T * 6) - .45 * sn * 0)
    tail.rotation_euler = (0, 0, .5 * sin(T * 8)); brow.rotation_euler = (0, -.35 * pulse(T, 62.3, 64.6), 0)

def HV(o, P):
    n = len(o.data.vertices) // 16; i = np.linspace(0, len(P) - 1, n); Q = np.stack([np.interp(i, np.arange(len(P)), P[:, c]) for c in range(3)], 1); put(o, Q, R, 16)


# ===================================================================== zone S: landslide, echo, repair (x 196..250)
gS = Group(); XB = 219.0; s1, s2 = np.linspace(195.8, XB, 200), np.linspace(XB, 254, 280)
cS = [cable(gS, "cS", line(195.8, XB, .117)[:200]) if False else gS.add("cS", tube(np.stack([s, 0 * s + Y, ground(s) + R], 1), R, 14), "#434C5C", smooth_shade=True) for s in (s1, s2)]
for o in cS: o["wide"] = Y
sS = np.concatenate([s1, s2[1:]]); wholeS = gS.add("wholeS", tube(np.stack([sS, 0 * sS + Y, ground(sS) + R], 1), R, 14), "#434C5C", smooth_shade=True)
rs = random.Random(9)
rocks = []
for i in range(80):
    r = rs.uniform(.3, .85); rocks.append((gS.add("slide", W._blob(1, i % 24, .34, .75), rs.choice(["#9C6E48", "#84583C", "#B98A5A", "#A79C90", "#8E8C93"]), scale=r, line=.8), r, rs.uniform(0, 1), rs.uniform(-2.3, 2.6), rs.uniform(0, 6)))
ripB = [Burst(gS, 16, ["#434C5C", "#D9803A", "#F4F1E6"], 71, 1.2), Burst(gS, 26, ["#B98A5A", SAND], 72, 1.6)]
gSp = Group(); pulsesS = [gSp.add("ps", SPH, mat=GLOW["#F4FF9A"], line=0, scale=.24) for _ in range(8)]
ping = gSp.add("ping", SPH, mat=GLOW["#FFFFFF"], line=0); phalo = gSp.add("phalo", SPH, mat=flat("phalo", "#C9F7FF", alpha=.4), line=0); phalo.visible_shadow = False
gRu = Group(); ruler = [gRu.add("tick", box(.13, .13, .5 if i % 5 else 1.0), LIME, line=.6) for i in range(37)]; rbar = gRu.add("rbar", box(1, .14, .2), LIME, line=.6)
gR = Group(); rep = ship(gR, "#D8452E", "#F6F1E4", "repair"); grap = empty("grap")
gR.add("gs", cyl(.09, 1.3, 10), "#8A929C", at=(0, 0, .75), parent=grap)
for i in range(4):
    q = pi / 2 * i + .4; gR.add("gh", tube([(.62 * sin(v * 2.4) * cos(q), .62 * sin(v * 2.4) * sin(q) + 1e-3 * v, .62 - .62 * cos(v * 2.4) - .5) for v in np.linspace(0, 1, 9)], np.linspace(.09, .05, 9), 7), "#8A929C", parent=grap)
rope = gR.add("rope", tube([(0, 0, 0), (1, 0, 1), (2, 0, 2)], .05, 6), "#E9B23B", line=.5)
gDk = Group(); BX, BZ = 224.0, SEA + 6.0          # splice bench, raised above the deck line for a clean close-up
bench = [gDk.add("bench", box(5.4, 1.6, .3), "#B98A5A", at=(BX, -2.6, BZ - .75)), gDk.add("mat", box(4.6, 1.3, .06), "#2F6F8F", at=(BX, -2.6, BZ - .57))]
for s in (-1, 1):
    bench += [gDk.add("clamp", box(.34, .8, .85), "#5B6470", at=(BX + s * 1.75, -2.6, BZ - .12)), gDk.add("bolt2", cyl(.1, .3, 10), "#E9B23B", at=(BX + s * 1.75, -2.6, BZ + .42))]
cend = [(gDk.add("ce", tube(np.stack([np.linspace(1.3, 4.5, 8) * s] + [np.zeros(8)] * 2, 1), .34, 20), "#434C5C", at=(BX, -2.6, BZ), smooth_shade=True), gDk.add("cc", tube(np.stack([np.linspace(1.1, 1.6, 4) * s] + [np.zeros(4)] * 2, 1), .22, 20), "#D9803A", at=(BX, -2.6, BZ), smooth_shade=True)) for s in (-1, 1)]
dfib = [[gDk.add("df", tube(np.stack([np.linspace(0, 1, 14)] + [np.zeros(14)] * 2, 1), .045, 8), FC[i], line=.7, smooth_shade=True) for s in (-1, 1)] for i in range(5)]
spark = gDk.add("spark", SPH, mat=GLOW["#FFE14A"], line=0); shalo = gDk.add("shalo", SPH, mat=flat("shalo", "#FFF1A0", alpha=.4), line=0)
sparkB = [Burst(gDk, 8, "#FFE14A", 90 + i, .5) for i in range(5)]
gDk.add("rail", box(12, .1, .1), "#F6F1E4", at=(BX, 1.2, BZ - .1)); gDk.add("deckw", box(12, 5, 6), "#C8412F", at=(BX, 0, BZ - 4.4))
for i in range(5): gDk.add("post", cyl(.05, 2.0, 8), "#F6F1E4", at=(BX - 4 + 2 * i, 1.2, BZ - 1.1))

def zoneS(T):
    if not gS.show(78.0 < T < 101.0):
        for g in (gSp, gRu, gR, gDk): g.show(False)
        return 0
    gS.on = None
    deck = gDk.show(95.2 <= T < 98.5); gDk.on = None if deck else False
    k = max(0, T - 82.0); rip = 1 - math.exp(-5 * k) if T > 82.0 else 0; up1, up2 = ease(T, 93.3, 94.2), ease(T, 94.35, 95.0); low = ease(T, 98.5, 100.2)
    joined = T < 82.0 or T > 98.5; wholeS.hide_render = not joined; Pj = []
    for o, s, side in zip(cS, (s1, s2), (-1, 1)):
        q = np.abs(s - XB); x, z = s.copy(), ground(s) + R
        if T < 98.5:
            x = x + side * (1.5 if side > 0 else .9) * rip * np.exp(-q / 2.5); z = z + rip * .85 * np.exp(-(q / 1.4) ** 1.6) * (1 + .5 * sin(T * 12) * math.exp(-3 * k))
            l = up2 if side < 0 else up1; e = np.exp(-(q / 3.2) ** 1.5); z = z + l * (SEA + 1.6 - z) * e; x = x + l * (221.6 + side * .5 - x) * e
        else:
            z = z + (1 - low) * (SEA + 1.0) * np.exp(-(q / 3.4) ** 2)
        if T < 82.0 or T > 98.5: x[-1 if side < 0 else 0] -= side * .06
        o.hide_render = joined; Pj.append(np.stack([x, 0 * x + Y, z], 1)); put(o, Pj[-1])
        L.tint(o, RED if T < 90 else LIME, max(pulse(T, 81.8, 84.2) * .75 if T < 90 else 0, pulse(T, 98.6, 100.4) * .5))
    if joined: put(wholeS, np.concatenate([Pj[0][:-1], (Pj[0][-1:] + Pj[1][:1]) / 2, Pj[1][1:]])); wholeS.color = cS[0].color
    for o, r, j, y, p in rocks:
        d = T - 80.25 - j * 1.0; x0 = 197 + 7 * ((p * 3.7) % 1); x1 = 211.5 + 9.0 * ((p * 7.3) % 1); u = 1 - (1 - clamp(d / 2.3)) ** 2.2 if d > 0 else 0
        x = lerp(x0, x1, u); yy = y; o.hide_render = d < 0
        o.location = (x, min(yy, 2.6), G(x) + r * .5 + .5 * abs(sin(u * 14 + p)) * (1 - u)); o.rotation_euler = (p, u * 11 + p, 0)
    ripB[0].fly(T, 82.0, (XB, Y - .4, 1.2), 5, 1.0, 5); ripB[1].fly(T, 82.0, (XB - 1, Y - .5, .6), 5, 1.1, 5)
    if gSp.show(T < 90.9):
        gSp.on = None
        for i, o in enumerate(pulsesS):
            x = 250 - ((T - 78) * 9 + i * 6) % 48; dead = T > 82.0 and (x < XB + 1.4 or T > 83.4); o.hide_render = dead or x < 196; o.location = (x, Y - .35, G(x) + R + .02)
        on = 85.5 < T < 90.2; ping.hide_render = phalo.hide_render = not on
        x = lerp(237.5, XB + 1.7, ease(T, 85.6, 87.85)) if T < 87.85 else lerp(XB + 1.7, 231.4, ease(T, 87.85, 89.5)); s = .42 + .5 * math.exp(-9 * abs(T - 87.85))
        ping.location = phalo.location = (x, Y - .15, R + .85 * math.exp(-((x - XB - 1.5) / 1.4) ** 2) * (1 if T > 82 else 0)); ping.scale = (s * 1.3, s, s); phalo.scale = (s * 2.1, s * 1.7, s * 1.7)
    if gRu.show(89.0 < T < 92.6):
        gRu.on = None; k = ease(T, 89.1, 90.7); x0, x1 = XB + 1.6, 231.6; e = lerp(x0, x1, k); f = 1 - ease(T, 92.0, 92.5)
        rbar.location, rbar.scale = ((x0 + e) / 2, Y - .2, 2.15), (max(.01, e - x0), 1, f + .01)
        for i, o in enumerate(ruler): x = x0 + i * .5; o.hide_render = x > e or f < .05; o.location = (x, Y - .2, 2.15 + (.2 if i % 5 else .42)); o.scale = (1, 1, f + .01)
    if gR.show(90.4 < T < 95.2 or T > 98.2):
        sx = lerp(214.5, 224.5, ease(T, 90.6, 93.2)) if T < 97 else 222.5; bob(rep, sx, T)
        gx = lerp(209.5, 221.4, ramp(T, 91.0, 93.3)); gz = G(gx) + .55 + .12 * sin(T * 13) + (.5 if gx > 211 else 0)
        if T > 93.3: gx, gz = lerp(221.4, 221.6, up1), lerp(gz, SEA + 1.9, up1)
        if T > 94.25: gz = lerp(SEA + 1.9, .9, pulse(T, 94.2, 94.7, .22)) if T < 94.7 else lerp(.9, SEA + 1.9, ease(T, 94.4, 95.0))
        vis = T < 95.2
        for o in list(grap.children) + [rope]: o.hide_render = not vis
        grap.location, grap.rotation_euler = (gx, Y - .45, gz), (0, .35 * pulse(T, 91, 93.5), 0)
        L.tint(list(grap.children), LIME, pulse(T, 92.1, 93.4) * .8)
        set_verts(rope, tube_verts([(gx, Y - .45, gz + 1.35), ((gx + sx - 3.45) / 2 + .02, -1.6, (gz + SEA + 2.8) / 2), (sx - 3.45 + .05, -.6, SEA + 1.9)], .05, 6)[0])
    if deck:
        for i, pair in enumerate(dfib):
            t0 = 96.1 + i * .45; j = ease(T, t0 - .35, t0); zz = (i - 2) * .17
            for o, s in zip(pair, (-1, 1)):
                v = np.linspace(0, 1, 14); end = lerp(.42, 0, j); x = BX + s * (1.5 + (end - 1.5) * v); dr = (1 - j) * .32 * v ** 2 * (1 if (i + (s > 0)) % 2 else -1)
                set_verts(o, tube_verts(np.stack([x, np.full(14, -2.95), BZ + zz * np.sin(v * pi / 2) + dr], 1), .05, 8)[0])
        ii = int(np.clip((T - 96.0) / .45, 0, 4)); t0 = 96.1 + ii * .45; g = math.exp(-7 * abs(T - t0)) if T > 95.9 else 0
        for o, m in ((spark, .24), (shalo, .55)): o.hide_render = g < .06; o.location = (BX, -3.05, BZ + (ii - 2) * .17); o.scale = (max(.01, g * m),) * 3
        for i, b in enumerate(sparkB): b.fly(T, 96.1 + i * .45, (BX, -3.1, BZ + (i - 2) * .17), 2.4, .45, 5, floor=BZ - .5)
    q1 = 1.1 * (math.exp(-2.2 * abs(T - 79.8)) if T < 82 else 0) * (T > 78.8); return q1 + 1.4 * math.exp(-6 * (T - 82.0)) * (T >= 82.0)


# ===================================================================== zone M: the network from above (x 330)
gM2 = Group(); MX = 340.0
gM2.add("msea", mesh("msea", [(MX - 60, -70, 0), (MX + 60, -70, 0), (MX + 60, 90, 0), (MX - 60, 90, 0)], [(0, 1, 2, 3)]), "#5FB9CC", line=0)
ISL = [(-3.0, 6.0, 1.5), (3.1, 5.2, 1.3), (-3.3, -1.0, 1.4), (3.2, -.6, 1.6), (.1, -6.2, 1.5), (0, 2.3, .95)]
for i, (x, y, r) in enumerate(ISL):
    gM2.add("shore", blob(1, 90 + i, .14, .16, 3), "#CDEFEA", at=(MX + x, y, -.02), scale=(r * 1.22, r * 1.22, .4), line=0)
    gM2.add("beach", blob(1, 90 + i, .14, .22, 3), "#E2CB92", at=(MX + x, y, .02), scale=r); gM2.add("grass", blob(1, 110 + i, .16, .25, 3), "#7DBB52", at=(MX + x, y, .12), scale=r * .78)
    q = random.Random(i)
    for k in range(4): gM2.add("house", box(.3, .3, .34), q.choice(["#F6F1E4", "#E9A23B", "#E27A6B"]), at=(MX + x + q.uniform(-.5, .5) * r, y + q.uniform(-.5, .5) * r, .48)); 
    for k in range(3): gM2.add("tree", blob(.22, 120 + k, .12, 1, 2), "#3F8F5B", at=(MX + x + q.uniform(-.6, .6) * r, y + q.uniform(-.6, .6) * r, .5))
EDG = [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (0, 5), (1, 5), (2, 5), (3, 5), (2, 3)]
def arc(i, j, n=40):
    p, q = np.array(ISL[i][:2]), np.array(ISL[j][:2]); d = q - p; nrm = np.array([-d[1], d[0]]) * .07; v = np.linspace(0, 1, n)[:, None]
    c = p + d * v + nrm * np.sin(v * pi); return np.stack([MX + c[:, 0], c[:, 1], np.full(n, .10)], 1)
def flat_tube(P, r, k=8):
    T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N = np.stack([-T_[:, 1], T_[:, 0], 0 * T_[:, 0]], 1); an = np.linspace(0, 2 * pi, k, endpoint=False)
    return (P[:, None] + r * (np.cos(an)[None, :, None] * N[:, None] + np.sin(an)[None, :, None] * np.array([0, 0, 1.0]))).reshape(-1, 3)
ARC = [arc(*e) for e in EDG]; mcab = [gM2.add("mc", mesh("mc", flat_tube(P, .075) - [MX, 0, 0], tube_faces(40, 8)), "#434C5C", at=(MX, 0, 0), line=.8, smooth_shade=True) for P in ARC]
mp = [[gM2.add("mp", SPH, mat=GLOW["#F4FF9A"], line=0, scale=.13) for _ in range(2)] for _ in EDG]
CROSS = []
for i in range(12):
    e = empty("cross"); CROSS.append((e, [gM2.add("x", box(.95, .22, .2), RED, rot=(0, 0, s * pi / 4), parent=e) for s in (-1, 1)]))
qx = random.Random(12); BRK = [(101.0 + i * .165, qx.choice([0, 1, 2, 3, 4, 5, 6, 8]), qx.uniform(.3, .7)) for i in range(11)] + [(104.35, 9, .5)]
data = gM2.add("data", SPH, mat=GLOW["#FFFFFF"], line=0); dhalo = gM2.add("dhalo", SPH, mat=flat("dhalo", "#FFF6B0", alpha=.45), line=0)
gM2_shadowless = [setattr(o, "visible_shadow", False) for o in (data, dhalo)]
RT = np.concatenate([ARC[7], ARC[8][::-1]])

def zoneM(T):
    if not gM2.show(100.2 < T < 107.4): return
    gM2.on = None; red = [0.0] * len(EDG)
    for (t0, e, u), (o, q) in zip(BRK, CROSS):
        life = .75 if t0 < 104 else 2.6; k = out(T, t0, t0 + .14) * (1 - ease(T, t0 + life - .15, t0 + life)); o.scale = (max(.01, k),) * 3
        for c in q: c.hide_render = k < .02
        P = ARC[e][int(u * 39)]; o.location = (P[0], P[1], .45); red[e] = max(red[e], k)
    alt = ease(T, 104.9, 105.4)
    for i, o in enumerate(mcab):
        lime = alt * (i in (7, 8)); L.tint(o, LIME if lime else RED, lime * .9 if lime else red[i] * .8)
        for j, b in enumerate(mp[i]):
            v = ((T - 100) * .55 + j / 2 + i * .13) % 1; b.hide_render = red[i] > .3 or (i == 9 and T > 103); b.location = tuple(ARC[i][int(v * 39)] + np.array([0, 0, .1]))
    on = T > 103.4; data.hide_render = dhalo.hide_render = not on
    if on:
        if T < 104.4: p = ARC[9][int(17 * ease(T, 103.5, 104.4))]
        elif T < 104.95: p = ARC[9][int(17 * (1 - ease(T, 104.45, 104.95)))]
        else: p = RT[int((len(RT) - 1) * ease(T, 105.0, 106.4))]
        data.location = dhalo.location = tuple(p + np.array([0, 0, .2])); data.scale = (.24,) * 3; dhalo.scale = (.42 + .05 * sin(T * 15),) * 3


# ===================================================================== wipes, light, camera
cam = Camera([
    (0.0, (.7, -2, 2.7), 24.5, 6, 5), (1.8, (.8, -2, 2.3), 20.5, -4, 6), (2.5, (.8, -2, 2.2), 19.5, -5, 6), (3.3, (.9, -2, 2.0), 15.5, -8, 6), (4.3, (1.0, -2, 1.6), 13.5, -10, 7),
    (5.3, (1.75, Y, 1.25), 3.5, -40, 10), (6.9, (1.85, Y, 1.25), 3.2, -28, 12), (8.4, (.6, -2, 2.4), 23, 3, 5), (9.6, (-1.0, -2, 2.6), 24, 6, 5),
    (10.9, (-15.6, DY, DZ - .3), 9.0, -10, 8), (13.8, (-14.2, DY, DZ - .3), 8.4, 6, 6), (15.0, (-13.4, DY, DZ + .5), 9.2, 8, 5), (16.2, (-13.3, DY, DZ + .5), 9.0, 4, 5),
    (17.6, (-14.0, DY, DZ - .3), 8.2, 14, 10), (20.9, (-14.4, DY, DZ - .35), 8.2, 26, 14), (22.4, (44.5, Y, .9), 13.5, 6, 7), (23.4, (50.8, Y, .9), 13, 2, 7), (25.6, (58.0, Y, .8), 11, -5, 8), (27.0, (59.8, Y, .9), 11, 0, 8),
    (28.5, (60.8, Y, 1.2), 12, 3, 8), (29.6, (61.5, Y, 1.2), 12, -4, 8), (31.0, (62.4, Y, 1.4), 16, -10, 9), (32.4, (61.9, Y, .5), 8.6, 5, 9), (35.4, (62.9, Y, 1.0), 10.5, -7, 8),
    (36.5, (65.0, Y, .7), 12.5, 8, 11), (38.0, (65.4, Y, .7), 13, -6, 11), (39.1, (90.8, -2, SEA + 3.6), 17, 5, 5), (40.0, (86.5, -2, SEA + 1.6), 19, 0, 6), (41.3, (66, Y, 1.4), 14.5, -8, 8),
    (42.0, (72, Y, 2.0), 17, -4, 6), (43.4, (112.2, -1.5, SEA + 1.2), 17.5, 6, 5), (44.4, (110.6, -1.5, SEA + .6), 9.2, 4, 5), (46.2, (113.6, -1.5, SEA + .5), 9.0, -6, 6),
    (48.2, (129.2, -2, 2.8), 28, 0, 5), (50.2, (129.0, -2, 2.6), 26, 6, 5), (51.6, (126.4, -2, 2.1), 15, -6, 7), (53.4, (128.6, -2, 2.2), 25, 2, 6), (55.6, (129.6, -2, 1.9), 23, -4, 7),
    (57.4, (161.5, -2, 1.7), 20, 6, 6), (59.4, (163.4, Y, 1.0), 13, -4, 8), (60.6, (164.4, -1.8, .5), 9.5, -12, 28), (61.4, (164.9, -1.9, .6), 10.5, -4, 25), (62.4, (167.2, -2.8, 1.5), 12.5, 4, 6), (64.28, (168.2, -2.8, 2.4), 14, 8, 5),
    (64.3, (-5.4, -2, 2.9), 27, -4, 5), (66.3, (-3.6, -2, 2.6), 24, 3, 6), (67.6, (.6, -2, 2.0), 17.5, -4, 6), (68.4, (1.0, -2, 1.7), 13.5, -10, 7), (69.35, (2.15, Y, .92), 4.3, -52, 14), (70.7, (2.5, Y, .80), 5.2, -38, 17),
    (71.5, (2.2, -2, 1.9), 18.5, -2, 6), (72.8, (5.0, -2, 1.8), 18.0, 6, 6), (73.95, (16.0, -2, .6), 15.0, 13, 9), (75.35, (21.6, -2, .5), 15.0, -7, 8), (76.4, (18.9, -2, 2.3), 22.0, -3, 5), (78.58, (22.6, -2, 2.5), 23.5, 4, 5),
    (78.6, (205.5, -2, 3.4), 27, -6, 5), (80.4, (207.0, -2, 3.0), 26, 2, 6), (82.0, (217.6, -2, 1.7), 18, 6, 7), (84.4, (220.4, -2, 1.5), 15, -6, 8), (85.5, (236.5, -2, 1.3), 15, -4, 8), (87.8, (222.4, -2, 1.3), 13.5, 6, 8),
    (89.4, (227.6, -2, 1.8), 25, 4, 7), (90.9, (225.8, -2, 2.6), 38, -4, 6), (92.0, (214.6, -2, 2.7), 24, 4, 5), (93.4, (220.2, -2, 2.6), 23, -3, 5), (94.6, (221.8, -2, 3.4), 23, 2, 5), (95.18, (221.9, -2, 3.7), 21.5, 3, 5), (95.2, (BX, -2.7, BZ + .5), 13, -9, 13), (98.48, (BX, -2.7, BZ + .35), 10, 7, 15),
    (98.5, (221.6, -2, 5.0), 21, 0, 6), (100.3, (219.6, -2, .9), 15, -4, 8), (100.58, (219.6, -2, .5), 14, -4, 8), (100.6, (MX, -.6, 0), 31, -6, 58), (103.4, (MX, -.2, 0), 28, 4, 60), (105.0, (MX, .4, 0), 23, 2, 60), (106.98, (MX, .3, 0), 25, -5, 58),
    (107.0, (-14.2, DY, DZ - .2), 10.5, 10, 8), (109.6, (-13.0, DY, DZ - .1), 9.2, 22, 12), (111.4, (-11.6, DY, DZ - .1), 9.6, 10, 9), (113.3, (-1.5, -2, 3.0), 22, -5, 5), (115.2, (.5, -2, 3.0), 25.5, 2, 5), (118.0, (.7, -2, 2.7), 24.5, 6, 5)])
cam.loop_end = DUR
gW = Group(); qw = random.Random(3)
wb = [(gW.add("wb", SPH, "#E8FBFF", line=1.2, scale=1), qw.uniform(-1, 1), qw.uniform(0, 1), qw.uniform(.55, 1.5)) for _ in range(70)]
VEIL = flat("veil", "#8FD8DA", alpha=.5); veil = gW.add("veil", mesh("veil", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)]), mat=VEIL, line=0); veil.visible_shadow = False
vmix = next(n for n in VEIL.node_tree.nodes if n.type == "MIX_SHADER"); vem = next(n for n in VEIL.node_tree.nodes if n.type == "EMISSION")
WIPES = [(64.3, "#8FD8DA", "#E8FBFF"), (78.6, "#B98A5A", "#D3B97F"), (100.6, "#8FD8DA", "#E8FBFF"), (107.0, "#8FD8DA", "#E8FBFF"), (98.5, "#8FD8DA", "#E8FBFF"), (95.2, "#8FD8DA", "#E8FBFF")]

def wipe(T):
    w = next(((c, v, b) for c, v, b in WIPES if abs(T - c) < .5), None); gW.show(w is not None)
    if not w: return
    c, v, b = w; k = (T - c + .5); M = cam.o.matrix_world
    vmix.inputs[0].default_value = clamp(1.35 - abs(T - c) / .13) if abs(T - c) < .18 else 0; vem.inputs[0].default_value = lin(v); veil.matrix_world = M @ Matrix.Translation((0, 0, -2.2)); veil.hide_render = abs(T - c) >= .18
    for o, x, j, r in wb:
        y = -1.7 - 1.3 * j + k * (3.6 + 1.0 * j); o["base"] = b; o.color = lin(b); s = r * .17
        o.matrix_world = M @ Matrix.Translation((x * .55, y, -1.9 - .25 * j)) @ Matrix.Scale(s, 4)

def night(T):
    n = pulse(T, 7.4, 8.1, .3) + pulse(T, 8.6, 9.3, .3) + pulse(T, 90.6, 101, .6) * .85
    return min(1, n), max(0, ease(T, 56.4, 57.6) * (1 - ease(T, 64.2, 64.3)) * .75, pulse(T, 32.8, 41.2, .5) * .35, pulse(T, 83.2, 85.6, .4) * .45, ease(T, 99, 100.4) * (T < 100.6))

def update(T):
    sh_ = zoneA(T) + zoneC(T) + zoneL(T) + zoneS(T); zoneB(T); zoneD(T); zoneM(T)
    cam.update(T, sh_)
    W.light(*night(T)); W.update(T, cam.target.x, cam.dist, cam.target.z); wipe(T)
    L.update_lines(cam.o)


for o, _, _ in L.lines:          # meshes built in world coordinates: measure outline depth at the cable, not at the origin
    if o.location.length < 1e-6 and o.parent is None and "wide" not in o and o.name[:2] != "wb": o["wide"] = Y
p = [int(x) for x in a.frames.split(":")]
Path(a.out).mkdir(parents=True, exist_ok=True)
for f in range(*p):
    out_ = Path(a.out) / f"{f:04d}.jpg"
    if out_.exists() and "--force" not in sys.argv: continue          # resumable
    update(f / FPS)
    sc.render.filepath = str(out_); bpy.ops.render.render(write_still=True); print("DONE", f, flush=True)
