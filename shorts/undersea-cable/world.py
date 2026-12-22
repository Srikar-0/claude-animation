"""Shared world for the undersea-cable Short: one long seabed with an island, hills and a slope, plus sea, sky and life."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector
from toon import *  # noqa: F403

Y, SEA, R = -2.2, 6.3, .30


def _s(x, a, b):
    k = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def ground(x):
    """Seabed height along x: island at 92, two hills at 124/134, a steep slope down to 216."""
    x = np.asarray(x, float)
    isl = 8.0 * _s(x, 78, 87) * (1 - _s(x, 97, 107))
    hills = 2.7 * np.exp(-((x - 125.5) / 1.6) ** 2) + 2.5 * np.exp(-((x - 132.5) / 1.6) ** 2)
    slope = 4.3 * _s(x, 192, 198) * (1 - _s(x, 205, 216))
    return isl + hills + slope


def G(x): return float(ground(x))


class World:
    def __init__(self, L, sc):
        self.L, self.sc = L, sc
        rnd = random.Random(4)
        self.anim, self.static = [], []
        self.sky = flat("sky", "#5B9BEA", "#CFE6F7", SEA, 26)
        self.deep = flat("deep", "#8FD8DA", "#3C97B4", 0, SEA)
        self.seatop = flat("seatop", "#8FD8DA")
        self._plane("sky", -110, 290, SEA - .5, 60, 40, self.sky)
        self._plane("deep", -110, 290, -3, SEA, 39, self.deep)
        L.add("sea", mesh("sea", [(-110, -2.4, SEA), (290, -2.4, SEA), (290, 39, SEA), (-110, 39, SEA)], [(0, 1, 2, 3)]),
              mat=self.seatop, line=0).visible_shadow = False
        self.wx = np.linspace(-14, 14, 420)
        n = len(self.wx)
        self.wave = L.add("wave", mesh("wave", np.zeros((2 * n, 3)), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]),
                          mat=flat("foam", "#EAF8F6"), line=0)
        # ground: sand top and layered cut face following the profile
        xs = np.arange(-60, 262, .5); g = ground(xs); n = len(xs)
        def strip(name, a, b, col):
            v = np.concatenate([a, b])
            m = mesh(name, v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
            o = L.add(name, m, col, line=0)
            if o.data.polygons[n // 4].normal.y > .5:
                o.data.flip_normals()
            return o
        P = lambda y, z: np.stack([xs, np.full(n, float(y)), z], 1)
        o = strip("sand", P(-2.5, g), P(41, g), "#E2CB92")
        if o.data.polygons[5].normal.z < 0: o.data.flip_normals()
        z0 = g
        for i, (d, f, c) in enumerate(((.5, 1, "#D3B97F"), (2.2, .92, "#B98A5A"), (4.0, .75, "#9C6E48"), (6.2, .55, "#84583C"), (22, .0, "#6D4833"))):
            z1 = g * f - d
            strip(f"face{i}", P(-2.5, z0), P(-2.5, z1), c)
            edge = np.stack([xs, np.full(n, -2.505), z0], 1)
            L.add("edge", tube(edge, .022 if i < 2 else .012, 4), mat=L.inkline, line=0)
            z0 = z1
        # stones in the cut face, scenery behind
        for i in range(520):
            x = rnd.uniform(-20, 250); d = rnd.uniform(.8, 7.5)
            r = rnd.uniform(.06, .3) * (.4 if d < 2.2 and 11 < x < 36 else 1)
            self._st(L.add("pebble", self._blob(r, i % 24), rnd.choice(["#8E8C93", "#A79C90", "#74625A", "#C7A67E"]),
                           at=(x, -2.5, G(x) * max(.0, 1 - d * .09) - d), scale=r, line=.7))
        for i in range(230):
            x, y = rnd.uniform(-22, 252), rnd.uniform(3, 30)
            if G(x) > 4.6: continue
            z, far = G(x), y / 30
            if rnd.random() < .45:
                self._st(L.add("rock", self._blob(1, 30 + i % 16, .3, .75), ["#7E93A0", "#6FA0AE"][far > .5], at=(x, y, z), scale=rnd.uniform(.6, 1.9), line=.7))
            else:
                col = rnd.choice(["#E27A6B", "#E9A23B", "#B66FA8", "#4E9E6C"]) if far < .5 else "#5FA7A8"
                for k in range(rnd.randint(3, 5)):
                    h, q = rnd.uniform(.7, 2.0), rnd.uniform(-.5, .5)
                    self._st(L.add("coral", self._coral(k + 5 * (i % 6)), col, at=(x + q, y, z), scale=(1, 1, h), line=.6, smooth_shade=True))
        self.weeds = []
        for i in range(105):
            x, y = rnd.uniform(-10, 245), rnd.uniform(-1.2, 2.4)
            if G(x) > 4: continue
            if (11 < x < 27 or 112 < x < 150 or 200 < x < 236) and y < .8: y = 1.6
            m = mesh("weed", [(0, 0, 0)] * 24, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(11)])
            self.weeds.append((self._st(L.add("weed", m, rnd.choice(["#3F8F5B", "#5FAE54", "#2F7A60"]), at=(x, y, G(x)), line=0)), rnd.uniform(.7, 1.9), rnd.uniform(0, 6)))
        for i in range(34):
            x, y, z = -40 + i * 9 + rnd.uniform(-2, 2), 36, rnd.uniform(13, 21)
            for k in range(4):
                c = self._st(L.add("cloud", self._blob(1, 50 + k, .05), "#FFFFFF", at=(x + k * 1.4, y, z + .5 * (k in (1, 2))), scale=rnd.uniform(1.1, 1.9), line=.8, smooth_shade=True))
                c.visible_shadow = False
        fm = prism([(-.75, -.28), (-.65, 0), (-.75, .28), (-.4, .1), (-.3, .2), (.1, .27), (.45, .1), (.55, 0), (.45, -.1), (.1, -.27), (-.3, -.2)], .16)
        self.fish = [(L.add("fish", fm, rnd.choice(["#F2A33A", "#F2D24B", "#EE6F57"]), line=.7, scale=rnd.uniform(.45, .8)),
                      rnd.uniform(0, 26), rnd.uniform(1.5, 9), rnd.uniform(1.8, 5.6), rnd.uniform(.5, 1.1)) for _ in range(13)]
        self.bub = [(L.add("bubble", self._blob(1, 80, 0, 1), "#E8FBFF", line=.6, smooth_shade=True, scale=rnd.uniform(.04, .13)),
                     rnd.uniform(0, 22), rnd.uniform(-1.5, 3), rnd.random()) for _ in range(26)]

    # helpers
    _cache = {}
    def _blob(self, r, seed, rough=.3, squash=.7):
        k = ("b", seed, rough, squash)
        if k not in self._cache: self._cache[k] = blob(1, seed, rough, squash, 2 if seed < 24 else 3)
        return self._cache[k]
    def _coral(self, s):
        k = ("c", s)
        if k not in self._cache:
            self._cache[k] = tube([(.12 * math.sin(u * 5 + s) + .25 * ((s % 3) - 1) * u, 0, u) for u in np.linspace(0, 1, 8)], np.linspace(.17, .09, 8), 8)
        return self._cache[k]
    def _plane(self, name, x0, x1, z0, z1, y, mat):
        o = self.L.add(name, mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), mat=mat, line=0)
        o.visible_shadow = False
        return o
    def _st(self, o):
        self.static.append((o, o.location.x, o.location.y)); return o

    def light(self, night, dark):
        """night 0..1 darkens the sky; dark 0..1 darkens the water."""
        mix = lambda a, b, k: tuple(lerp(p, q, k) for p, q in zip(lin(a), lin(b)))
        def ramp_of(m): return next(n for n in m.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
        e = ramp_of(self.sky)
        e[1].color, e[0].color = mix("#5B9BEA", "#0C1740", night), mix("#CFE6F7", "#39508C", night)
        k = max(night * .75, dark)
        e = ramp_of(self.deep)
        e[1].color, e[0].color = mix("#8FD8DA", "#1D4F78", k), mix("#3C97B4", "#0B2747", k)
        next(n for n in self.seatop.node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = mix("#8FD8DA", "#1D4F78", k)
        self.sc.objects["sun"].data.energy = lerp(3.2, 1.25, k)
        self.shade(k)

    def shade(self, k):
        n = next(n for n in self.L.toon.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
        mix = lambda a, b: tuple(lerp(p, q, k) for p, q in zip(lin(a), lin(b)))
        n[0].color, n[1].color = mix("#6F7FA8", "#33456F"), mix("#FFFFFF", "#8FA6D8")
        n[1].position = lerp(.22, .085, k)

    def update(self, t, cx, dist, cz):
        half = dist * .19 + 3
        sea = cx < 290                       # the map scene has no fish, bubbles or surface
        if sea != getattr(self, "_sea", True):
            for o in [self.wave] + [q[0] for q in self.fish + self.bub]: o.hide_render = not sea
        self._sea = sea
        for o, x, y in self.static:
            o.hide_render = abs(x - cx) > half + (y + 4) * .55
        if not sea: return
        wx = cx + self.wx * max(1, dist / 24)
        wv = SEA + .10 * np.sin(wx * 1.7 + t * 2.4) + .05 * np.sin(wx * 3.9 - t * 3)
        ok = ground(wx) < SEA - .1
        lo, hi = np.where(ok, wv - .13, -3), np.where(ok, wv + .08, -3)
        set_verts(self.wave, np.concatenate([np.stack([wx, 0 * wx - 2.45, hi], 1), np.stack([wx, 0 * wx - 2.45, lo], 1)]))
        for o, h, p in self.weeds:
            if o.hide_render: continue
            u = np.linspace(0, 1, 12); q = .22 * u * np.sin(u * 4 + t * 2 + p); w = .11 * (1 - u) + .015
            set_verts(o, np.stack([np.stack([q - w, 0 * u, h * u], 1), np.stack([q + w, 0 * u, h * u], 1)], 1).reshape(-1, 3))
        for o, x, y, z, v in self.fish:
            fx = cx - 13 + (x + t * v - cx) % 26
            o.hide_render = G(fx) > z - .5
            o.location = (fx, y, z + .15 * math.sin(t * 2 + x)); o.rotation_euler = (0, 0, .25 * math.sin(t * 9 * v + x))
        for o, x, y, j in self.bub:
            bx = cx - 11 + (x - cx) % 22; z = (j * 6.6 + t * (1 + j)) % 6.2
            o.hide_render = G(bx) > z
            o.location = (bx + .12 * math.sin(t * 3 + j * 9), y, z)
