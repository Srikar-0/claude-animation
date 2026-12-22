"""15 s test: how an undersea cable survives anchors. One world, one flying camera, no cuts.

blender -b --factory-startup -P scene.py -- [--frames a:b[:step]] [--scale 100] [--samples 12]"""
import argparse
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "kit"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from toon import *  # noqa: E402,F403

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="0:900")
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--out", default=str(HERE / "build" / "frames"))
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

FPS = 60
sc = reset(samples=a.samples, fps=FPS)
sc.render.resolution_percentage = a.scale
L = Look()
rnd = random.Random(4)
Y, SEA, X0 = -2.2, 6.3, .8          # cable depth, water surface height, where the cable breaks

# ---------- world ----------
def plane(name, x0, x1, z0, z1, y, mat):
    m = mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)])
    o = L.add(name, m, mat=mat, line=0); o.visible_shadow = False
    return o

plane("sky", -90, 120, SEA - .5, 60, 40, flat("sky", "#5B9BEA", "#CFE6F7", SEA, 26))
plane("deep", -90, 120, -2, SEA, 39, flat("deep", "#8FD8DA", "#3C97B4", 0, SEA))
sea = mesh("sea", [(-90, -2.4, SEA), (120, -2.4, SEA), (120, 39, SEA), (-90, 39, SEA)], [(0, 1, 2, 3)])
L.add("sea", sea, mat=flat("seatop", "#8FD8DA"), line=0).visible_shadow = False
NW = 700
wx = np.linspace(-30, 60, NW)
wave = L.add("wave", mesh("wave", [(x, -2.45, SEA) for x in wx] + [(x, -2.45, SEA - .3) for x in wx],
                          [(i, i + 1, NW + i + 1, NW + i) for i in range(NW - 1)]), mat=flat("foam", "#EAF8F6"), line=0)
# seabed: sand top, then strata on the cut face
sand = L.add("sand", box(150, 44, .5), "#E2CB92", at=(15, 19.5, -.25), line=1); sand["wide"] = -2.5
z = -.5
for i, (h, c) in enumerate(((1.7, "#B98A5A"), (1.8, "#9C6E48"), (2.2, "#84583C"), (6, "#6D4833"))):
    o = L.add(f"strata{i}", box(150, 44, h), c, at=(15, 19.5, z - h / 2), line=.5); o["wide"] = -2.5
    z -= h
for i in range(130):
    r = rnd.uniform(.06, .3)
    x, zz = rnd.uniform(-9, 36), -rnd.uniform(.75, 7.5)
    if zz > -2.2 and x > 11:
        r *= .4
    L.add("pebble", blob(r, i, .3, .7, 2), rnd.choice(["#8E8C93", "#A79C90", "#74625A", "#C7A67E"]), at=(x, -2.5, zz), line=.7)
for i in range(46):                 # far and near scenery
    x, y = rnd.uniform(-22, 45), rnd.uniform(3, 30)
    far = y / 30
    kind = rnd.random()
    if kind < .45:
        L.add("rock", blob(rnd.uniform(.6, 1.9), i, .3, .75), ["#7E93A0", "#6FA0AE"][far > .5], at=(x, y, 0), line=.7)
    else:
        col = rnd.choice(["#E27A6B", "#E9A23B", "#B66FA8", "#4E9E6C"]) if far < .5 else "#5FA7A8"
        for k in range(rnd.randint(3, 6)):
            h = rnd.uniform(.7, 2.0)
            q = rnd.uniform(-.5, .5)
            P = [(x + q + q * u * .9 + .12 * math.sin(u * 5 + k), y, h * u) for u in np.linspace(0, 1, 8)]
            L.add("coral", tube(P, np.linspace(.17, .09, 8), 8), col, line=.6, smooth_shade=True)
weeds = []
for i in range(26):
    x, y = rnd.uniform(-9, 34), rnd.uniform(-1.2, 2.4)
    if 11 < x < 27 and y < 0: y = 1.5
    m = mesh("weed", [(0, 0, 0)] * 24, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(11)])
    weeds.append((L.add("weed", m, rnd.choice(["#3F8F5B", "#5FAE54", "#2F7A60"]), at=(x, y, 0), line=0), rnd.uniform(.7, 1.9), rnd.uniform(0, 6)))
clouds = []
for i in range(9):
    x, y, zz = -22 + i * 9 + rnd.uniform(-2, 2), 36, rnd.uniform(13, 21)
    for k in range(4):
        clouds.append(L.add("cloud", blob(rnd.uniform(1.1, 1.9), i * 9 + k, .05), "#FFFFFF", at=(x + k * 1.4, y, zz + .5 * (k in (1, 2))), line=.8, smooth_shade=True, mat=None))
fish = []
fm = prism([(-.55, 0), (-.3, .2), (.1, .27), (.45, .1), (.55, 0), (.45, -.1), (.1, -.27), (-.3, -.2), (-.75, -.28), (-.65, 0), (-.75, .28), (-.4, .1)][1:], .16)
for i in range(16):
    fish.append((L.add("fish", fm, rnd.choice(["#F2A33A", "#F2D24B", "#EE6F57"]), line=.7, scale=rnd.uniform(.45, .8)),
                 rnd.uniform(-12, 30), rnd.uniform(1.5, 9), rnd.uniform(1.6, 5.6), rnd.uniform(.5, 1.1)))

# ---------- cable ----------
R = .30
def cable_part(x0, x1, step=.11):
    s = np.arange(x0, x1 + 1e-6, step)
    return s

sL, sR = np.linspace(-13, X0, 126), np.linspace(X0, 40, 357)
KC = 16
cab = []
for nm, s in (("L", sL), ("R", sR)):
    P = np.stack([s, np.full_like(s, Y), np.full_like(s, R)], 1)
    o = L.add("cable" + nm, tube(P, R, KC), "#434C5C", line=1, smooth_shade=True); o["wide"] = Y
    cab.append((o, s))
# what is inside the broken end: insulation, copper, glass fibres
core = [L.add("insul", tube(np.stack([sR[:4], sR[:4] * 0, sR[:4] * 0], 1), .2, 20), "#F4F1E6", smooth_shade=True),
        L.add("copper", tube(np.stack([sR[:4], sR[:4] * 0, sR[:4] * 0], 1), .2, 20), "#D9803A", smooth_shade=True)]
fibres = [L.add("fibre", tube(np.stack([sR[:8], sR[:8] * 0, sR[:8] * 0], 1), .03, 8), c, line=.6, smooth_shade=True)
          for c in ("#38B6FF", "#FFD23F", "#FF5D73", "#5BE08A", "#B98CFF")]
coreL = [L.add("insulL", tube(np.stack([sR[:4], sR[:4] * 0, sR[:4] * 0], 1), .2, 20), "#F4F1E6", smooth_shade=True),
         L.add("copperL", tube(np.stack([sR[:4], sR[:4] * 0, sR[:4] * 0], 1), .2, 20), "#D9803A", smooth_shade=True)]
NS, KS, RS = 13, 6, .072
steel = []
for nm, s in (("L", sL), ("R", sR)):
    v = np.zeros((len(s) * KS * NS, 3))
    m = bpy.data.meshes.new("steel"); m.from_pydata(v.tolist(), [], tube_faces(len(s), KS, NS))
    o = L.add("steel" + nm, m, "#C3CBD3", line=.55, smooth_shade=True); o["wide"] = Y
    steel.append((o, s))

# ---------- anchor, chain, ship ----------
def anchor():
    root = bpy.data.objects.new("anchor", None); sc.collection.objects.link(root)
    th = np.linspace(math.radians(200), math.radians(340), 17)
    arm = tube([(1.35 * math.cos(q), 0, 1.35 + 1.35 * math.sin(q)) for q in th], .17 + .05 * np.sin(np.linspace(0, math.pi, 17)), 10)
    ps = [L.add("arm", arm, "#D8452E", parent=root, smooth_shade=True),
          L.add("shank", cyl(.17, 2.5, 12, .13), "#D8452E", at=(0, 0, 1.3), parent=root),
          L.add("stock", cyl(.1, 1.7, 10), "#B93622", at=(0, 0, 2.2), rot=(0, math.pi / 2, 0), parent=root),
          L.add("ring", tube([(.24 * math.cos(q), 0, 2.75 + .24 * math.sin(q)) for q in np.linspace(0, 2 * math.pi - .01, 22)], .06, 8), "#8A929C", parent=root)]
    for s in (-1, 1):
        ps.append(L.add("fluke", prism([(-.34, -.28), (.34, -.28), (0, .55)], .22), "#D8452E", at=(s * 1.29, 0, .98), rot=(0, s * .42, 0), parent=root))
    return root, ps

anc, anc_parts = anchor()
lk = tube([(.15 * math.cos(q) * .75, 0, .23 * math.sin(q)) for q in np.linspace(0, 2 * math.pi - .02, 18)], .042, 7)
links = [L.add("link", lk, "#8A929C", line=.7) for _ in range(46)]
ship = bpy.data.objects.new("ship", None); sc.collection.objects.link(ship)
for m, c, p in ((prism([(-3.4, 1.0), (3.9, 1.25), (3.1, -.7), (-3.0, -.7)], 2), "#2F5F9E", (0, 0, 0)),
                (prism([(-3.12, -.3), (3.26, -.3), (3.1, -.72), (-3.0, -.72)], 2.04), "#C8412F", (0, 0, 0)),
                (box(1.5, 1.5, 1.5), "#F6F1E4", (-2.2, 0, 1.75)), (box(1.56, 1.56, .34), "#3B4A5E", (-2.2, 0, 2.0)),
                (cyl(.28, .9, 14), "#E9A23B", (-2.4, 0, 2.9))):
    L.add("ship", m, c, at=p, parent=ship)
for i in range(6):
    L.add("box", box(.95, 1.3, .55), ["#E9A23B", "#4E9E6C", "#E27A6B", "#5B9BEA", "#E9A23B", "#B66FA8"][i], at=(-.75 + (i % 3) * 1.02, 0, 1.42 + .57 * (i // 3)), parent=ship)

for o in ship.children:
    o.visible_shadow = False

# ---------- plough ----------
pl = bpy.data.objects.new("plough", None); sc.collection.objects.link(pl)
pl_parts = [L.add("pl", m, c, at=p, rot=r, parent=pl) for m, c, p, r in (
    (box(3.4, .28, .24), "#5B6470", (0, -.55, .14), (0, 0, 0)), (box(3.4, .28, .24), "#5B6470", (0, 1.2, .14), (0, 0, 0)),
    (prism([(-1.4, 1.0), (-1.1, 1.75), (1.0, 1.75), (1.6, 1.0)], 1.5), "#F2B62B", (0, .35, 0), (0, 0, 0)),
    (box(.24, .24, .95), "#D89A1C", (-1.1, -.5, .65), (0, 0, 0)), (box(.24, .24, .95), "#D89A1C", (1.1, -.5, .65), (0, 0, 0)),
    (box(.8, .7, .5), "#F6F1E4", (.35, .3, 2.0), (0, 0, 0)), (cyl(.16, .16, 14), "#FFE98A", (1.35, -.46, 1.4), (0, math.pi / 2, 0)))]
share = L.add("share", prism([(-.55, 1.1), (.15, 1.1), (.5, -1.5), (.1, -1.62), (-.35, -1.3)], .3), "#8A929C", at=(-.35, -.42, 0), parent=pl)
tow = L.add("tow", tube([(0, 0, 0), (4, 0, 3), (9, 0, 6.6)], .05, 6), "#3B4250", line=.6)

NT = 260
tx = np.linspace(9, 35, NT)
trench = L.add("trench", mesh("trench", [(x, -2.515, 0) for x in tx] + [(x, -2.515, 0) for x in tx],
                              [(i, i + 1, NT + i + 1, NT + i) for i in range(NT - 1)]), "#7A5136", line=0)
fill = L.add("fill", mesh("fill", [(x, -2.46, 0) for x in tx] + [(x, -1.7, 0) for x in tx],
                          [(i, i + 1, NT + i + 1, NT + i) for i in range(NT - 1)]), "#C9A66E", line=0)

# ---------- particles ----------
chunk = blob(.12, 3, .35, .8, 1)
def burst(n, color, seed):
    q = random.Random(seed)
    return [(L.add("chunk", chunk, color, line=.6, scale=q.uniform(.5, 1.5)), Vector((q.uniform(-1, 1), q.uniform(-.7, .2), q.uniform(.4, 1.3))), q.random()) for _ in range(n)]

def fly(parts, t, t0, at, speed=4.0, life=.9, g=6.5):
    k = t - t0
    for o, v, j in parts:
        o.hide_render = not 0 <= k < life
        if not o.hide_render:
            p = Vector(at) + v * speed * k; p.z -= g * k * k
            p.z = max(p.z, .05)
            o.location, o.rotation_euler = p, (k * 9 * j, k * 7, k * 5)
            o.scale = (max(.02, (.5 + j) * (1 - k / life) ** .5),) * 3

land1, land2, land3 = burst(22, "#D6BB80", 1), burst(18, "#D6BB80", 2), burst(18, "#D6BB80", 3)
snap = burst(16, "#2E333D", 4) + burst(12, "#D9803A", 5) + burst(12, "#F4F1E6", 6)
spray = [burst(1, rnd.choice(["#B98A5A", "#9C6E48", "#D6BB80"]), 50 + i) for i in range(46)]
furrow = [burst(1, "#D6BB80", 200 + i) for i in range(26)]
bub = [(L.add("bubble", blob(.1, i, 0, 1, 2), "#E8FBFF", line=.6, smooth_shade=True, scale=rnd.uniform(.4, 1.3)), rnd.uniform(-8, 32), rnd.uniform(-1.5, 3), rnd.random()) for i in range(40)]
light = [L.add("light", blob(.17, 1, 0, 1, 2), LIME, line=0, mat=flat("lp", "#F4FF9A"), smooth_shade=True) for _ in range(7)]

# ---------- timing (from words.json) ----------
T_LAND, T_PULL, T_SNAP = .62, 2.15, 3.10
T_ARM = 5.0
T_LAND2, T_DRAG = 6.75, 7.05
T_PL0, T_PL1 = 8.0, 11.5
T_LAND3, T_SLIDE = 11.45, 11.75
cam = Camera([
    (0.0, (.7, -2, 2.7), 24.5, 6, 5), (1.6, (.8, -2, 2.3), 20.5, -4, 6), (2.1, (.8, -2, 2.2), 20.0, -5, 6), (3.0, (.9, -2, 2.0), 15.5, -8, 6),
    (3.9, (1.0, -2, 1.6), 13.5, -10, 7), (4.95, (2.15, Y, .92), 4.3, -52, 14), (6.0, (2.5, Y, .80), 5.2, -38, 17),
    (6.95, (2.2, -2, 1.9), 18.5, -2, 6), (8.1, (5.0, -2, 1.8), 18.0, 6, 6), (9.35, (16.0, -2, .6), 15.0, 13, 9), (11.0, (21.6, -2, .5), 15.0, -7, 8),
    (12.1, (18.9, -2, 2.3), 22.0, -3, 5), (15.0, (24.4, -2, 2.6), 24.5, 6, 5)])


def plough_x(t): return lerp(10.8, 24.5, ramp(t, T_PL0, T_PL1)) + 14 * into(t, T_PL1, T_PL1 + 1.6)


def bury(x, px):  # 0 on the seabed, 1 fully down in the trench
    k = np.clip((px - .4 - x) / 2.6, 0, 1) * np.clip((x - 10.2) / 2.2, 0, 1)
    return k * k * (3 - 2 * k)


def anchor_state(t):
    """x, z, tilt, ship x"""
    if t < 4.6:
        zf = lerp(4.6, -.35, into(t, -.35, T_LAND))
        x = X0 - .05
        pull = into(t, T_PULL, T_SNAP) * 2.3
        up = out(t, T_SNAP, T_SNAP + .9) * 5.5
        return x + pull * .25 + up * .5, zf + pull + up, .04 * math.sin(t * 5) * (t < T_LAND) + .16 * ramp(t, T_PULL, T_SNAP) + up * .06, X0 + .9 + 1.6 * ramp(t, T_PULL, 4.6)
    if t < 9.3:
        zf = lerp(7.5, -.35, into(t, 6.0, T_LAND2))
        d = ease(t, T_DRAG, 8.6)
        return 1.6 + 4.6 * d, zf + .95 * pulse(t, T_DRAG, 9.4, .4), .2 * pulse(t, T_DRAG, 9.4, .4), 2.6 + 5.0 * d
    zf = lerp(7.5, -.42, into(t, 10.7, T_LAND3))
    x = 17.6 + 7.0 * (ramp(t, T_SLIDE, 14.9) ** 1.2)
    return x, zf + .05 * math.sin(t * 17) * (t > T_SLIDE), .2 * pulse(t, T_SLIDE, 16, .3), x + 1.3


def path(s, side, t, ax, az, px):
    x, zz = s.copy(), np.full_like(s, R)
    # hooked and lifted, then broken
    if t < T_SNAP:
        h = max(0, az + .30 - R)
        if t > T_PULL - .1:
            zz += h * np.exp(-np.abs(s - X0) / 1.7 * (1 + .4 * np.abs(s - X0))) ; x += .25 * h * np.exp(-((s - X0) / 2.5) ** 2)
    else:
        k = t - T_SNAP
        gap = 1.35 * (1 - math.exp(-6 * k) * math.cos(13 * k)) * (1 - ease(t, 6.15, 6.7))
        lift = (1.9 * math.exp(-2.2 * k) * abs(math.cos(5 * k)) + .75) * (1 - ease(t, 6.15, 6.7))
        q = np.abs(s - X0)
        x += side * gap * np.exp(-q / 2.2); zz += lift * np.exp(-(q / 1.5) ** 1.6)
    if T_DRAG - .1 < t < 9.4:
        d = 4.6 * ease(t, T_DRAG, 8.6)
        h = max(0, az + .30 - R)
        c = 1.6
        x += d * np.exp(-(np.abs(s - c) / 4.2) ** 2); zz += h * np.exp(-(np.abs(x - ax) / 1.5) ** 1.5)
    if t < T_SNAP or t > 6.7:      # overlap the two halves so the join is invisible
        x[-1 if side < 0 else 0] -= side * .06
    b = bury(x, px)
    return np.stack([x, Y - .22 * b, zz - (R + 1.35) * b], 1)


def update(t):
    px = plough_x(t)
    ax, az, tilt, sx = anchor_state(t)
    # water, ship, chain
    wv = SEA + .10 * np.sin(wx * 1.7 + t * 2.4) + .05 * np.sin(wx * 3.9 - t * 3)
    set_verts(wave, np.concatenate([np.stack([wx, 0 * wx - 2.45, wv + .08], 1), np.stack([wx, 0 * wx - 2.45, wv - .13], 1)]))
    ship.location = (sx, .4, SEA + .35 + .08 * math.sin(t * 2))
    ship.rotation_euler = (0, .025 * math.sin(t * 1.7) + .07 * ramp(t, T_PULL, T_SNAP) * (t < T_SNAP), 0)
    anc.location, anc.rotation_euler = (ax, Y + .12, az), (0, tilt, 0)
    top = anc.matrix_basis.to_3x3() @ Vector((0, 0, 3.0)) + Vector(anc.location) if False else Vector((ax + 3.0 * math.sin(tilt), Y + .12, az + 3.0 * math.cos(tilt)))
    end = Vector((sx + 2.7, -.4, SEA + 1.1))
    n = max(2, int((end - top).length / .33))
    sag = .5 * (1 - ramp(t, T_PULL - .3, T_PULL + .2)) if t < 4.6 else .25
    for i, o in enumerate(links):
        o.hide_render = i >= n
        if i < n:
            u = i / n
            p = top.lerp(end, u); p.x += sag * math.sin(math.pi * u)
            o.location = p
            dv = end - top
            o.rotation_euler = (0, math.atan2(dv.x, dv.z), 0)
            o.rotation_euler.rotate_axis("Z", math.pi / 2 * (i % 2))
    # cable
    cur = []
    arm = ease(t, T_ARM, 6.15)
    for (o, s), side in zip(cab, (-1, 1)):
        P = path(s, side, t, ax, az, px); cur.append(P)
        rr = np.full(len(s), R)
        if t < T_SNAP or t > 6.7:
            rr[-1 if side < 0 else 0] = R * .9   # tuck the end inside the other half
        set_verts(o, tube_verts(P, rr, KC)[0])
    for (o, s), P, side in zip(steel, cur, (-1, 1)):
        o.hide_render = arm <= 0
        if arm > 0:
            _, N, B = tube_verts(P, .1, 3)
            q = np.abs(s - X0)
            reach = 5.2 * arm if t < 6.15 else 60
            V = []
            for j in range(NS):
                th = 2 * np.pi * j / NS + s * 2.1
                grow = np.clip((reach - q - .12 * (j % 3)) / .25, 0, 1)
                C = P + (R - .12 + .165 * grow)[:, None] * (np.cos(th)[:, None] * N + np.sin(th)[:, None] * B)
                V.append(tube_verts(C, RS * grow + 1e-4, KS)[0])
            V = np.concatenate(V)
            set_verts(o, V)
    red = max(pulse(t, 2.5, 3.9, .3) * .75, pulse(t, T_DRAG + .25, 8.9, .25) * .7)
    L.tint([c[0] for c in cab], RED, red)
    lime = max(pulse(t, 5.45, 6.35, .2) * .85, pulse(t, 12.1, 13.6, .3) * .8)
    for o, _ in steel:
        L.tint(o, LIME if lime >= red else RED, max(lime, red))
    # inside of the broken ends
    broken = T_SNAP <= t < 6.6
    for grp, P, sgn in ((core, cur[1], 1), (coreL, cur[0][::-1], -1)):
        e = P[0]; d = P[0] - P[2]; d = d / np.linalg.norm(d)
        for o, r, ln in zip(grp, (.215, .13), (.16, .34)):
            o.hide_render = not broken
            Q = np.stack([e + d * u for u in np.linspace(-.05, ln, 4)])
            set_verts(o, tube_verts(Q, r, 20)[0])
        if sgn == 1:
            for i, o in enumerate(fibres):
                o.hide_render = not broken
                g = 2 * math.pi * i / 5
                Q = np.stack([e + d * (.3 + .42 * u) + np.array([0, math.cos(g), math.sin(g)]) * (.055 + .13 * u * u) for u in np.linspace(0, 1, 8)])
                set_verts(o, tube_verts(Q, .026, 8)[0])
    # plough and trench
    pl.location, pl.rotation_euler = (px, Y + .1, .03 * math.sin(t * 23)), (0, .012 * math.sin(t * 19), 0)
    show = 7.6 < t < 13.2
    for o in pl_parts + [share, tow]:
        o.hide_render = not show
    tow.location = (px + 1.5, Y + .3, 1.2)
    L.tint(share, LIME, pulse(t, 9.5, 10.3) * .85)
    dep = 2.05 * np.clip((px + .1 - tx) / .7, 0, 1) * np.clip((tx - 10.4) / 1.6, 0, 1)
    set_verts(trench, np.concatenate([np.stack([tx, 0 * tx - 2.515, -.02 - .33 * np.clip((px - 2.6 - tx) / 1.5, 0, 1)], 1), np.stack([tx, 0 * tx - 2.515, -dep - .02], 1)]))
    fill.hide_render = True
    hump = .16 * np.clip((px - 1.6 - tx) / 1.2, 0, 1) * np.clip((tx - 10.6) / 1.4, 0, 1)
    set_verts(fill, np.concatenate([np.stack([tx, 0 * tx - 2.5, hump * (1 + .4 * np.sin(tx * 6))], 1), np.stack([tx, 0 * tx - 1.5, 0 * tx - .02], 1)]))
    for i, b in enumerate(spray):
        t0 = 8.6 + i * .062
        fly(b, t, t0, (plough_x(t0) - .5, Y - .1, .2), 3.0, .7)
    for i, b in enumerate(furrow):
        t0 = T_SLIDE + .1 + i * .12
        fly(b, t, t0, (anchor_state(t0)[0] + .6, Y - .2, .1), 2.6, .6)
    fly(land1, t, T_LAND, (X0, Y, .1)); fly(land2, t, T_LAND2, (1.6, Y, .1)); fly(land3, t, T_LAND3, (17.6, Y, .1))
    fly(snap, t, T_SNAP, (X0 + .5, Y - .3, 2.6), 6, 1.0, 5)
    # light pulses running safely underneath
    for i, o in enumerate(light):
        o.hide_render = t < 12.3
        x = 11.5 + ((t - 12.3) * 7 + i * 3.4) % 21
        o.location = (x, -2.9, R - (R + 1.35) * float(bury(np.array([x]), px)[0]))
    # life
    for o, h, p in weeds:
        u = np.linspace(0, 1, 12); q = .22 * u * np.sin(u * 4 + t * 2 + p); w = .11 * (1 - u) + .015
        set_verts(o, np.stack([np.stack([q - w, 0 * u, h * u], 1), np.stack([q + w, 0 * u, h * u], 1)], 1).reshape(-1, 3))
    for o, x, y, zz, v in fish:
        o.location = (-14 + (x + 14 + t * v) % 48, y, zz + .15 * math.sin(t * 2 + x)); o.rotation_euler = (0, 0, .25 * math.sin(t * 9 * v + x))
    for o, x, y, j in bub:
        o.location = (x + .12 * math.sin(t * 3 + j * 9), y, (j * 6.6 + t * (1 + j)) % 6.7)
    for i, o in enumerate(clouds):
        o.location.x += 0
    shake = 1.2 * math.exp(-7 * (t - T_LAND)) * (t >= T_LAND) + 2.0 * math.exp(-6 * (t - T_SNAP)) * (t >= T_SNAP) + .8 * math.exp(-7 * (t - T_LAND2)) * (t >= T_LAND2)
    cam.update(t, shake)
    L.update_lines(cam.o)


p = [int(x) for x in a.frames.split(":")]
Path(a.out).mkdir(parents=True, exist_ok=True)
for f in (range(*p) if len(p) > 1 else p):
    update(f / FPS)
    sc.render.filepath = f"{a.out}/{f:04d}.jpg"
    bpy.ops.render.render(write_still=True)
    print("DONE", f, flush=True)
