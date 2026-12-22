"""Reusable look for the 3D explainer style (Blender 5.x, EEVEE).

Ink outlines (inverted hull, constant screen width), two-step toon shading with a brushed texture,
per-object colour that can be tinted live (lime = being named, red = failing), a stop-based flying
camera, and small mesh builders. Everything is driven per frame by a scene's update(t)."""
import math
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

LIME, RED, INK = "#B6DB1E", "#E0362C", "#14110F"


def lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


# ---------- easing ----------
def clamp(x): return max(0.0, min(1.0, x))
def ramp(t, a, b): return clamp((t - a) / (b - a))
def smooth(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def ease(t, a, b): return smooth(ramp(t, a, b))
def out(t, a, b): return 1 - (1 - ramp(t, a, b)) ** 3
def into(t, a, b): return ramp(t, a, b) ** 2
def pulse(t, a, b, f=.15): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def lerp(a, b, k): return a + (b - a) * k


# ---------- scene ----------
def reset(w=1080, h=1920, fps=60, samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.eevee.taa_render_samples = samples
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 95
    s.world = bpy.data.worlds.new("w")
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 3.2, 0.0
    o = bpy.data.objects.new("sun", sun)
    o.rotation_euler = Euler((math.radians(38), math.radians(-28), 0))
    s.collection.objects.link(o)
    return s


def toon(name="toon", grain=(1.2, 1.2, 7), amount=.10, shade="#6F7FA8"):
    """Lit/shadow two-step x object colour x faint brush strokes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    N = lambda k, **kw: (lambda x: ([setattr(x, a, b) for a, b in kw.items()], x)[1])(n.new(k))
    diff, s2r, step = N("ShaderNodeBsdfDiffuse"), N("ShaderNodeShaderToRGB"), N("ShaderNodeValToRGB")
    diff.inputs[0].default_value = (1, 1, 1, 1)
    l.new(diff.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], step.inputs[0])
    step.color_ramp.interpolation = "CONSTANT"
    e = step.color_ramp.elements
    e[0].position, e[0].color = 0, lin(shade)
    e[1].position, e[1].color = .22, (1, 1, 1, 1)
    info, mul = N("ShaderNodeObjectInfo"), N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs[0].default_value = 1
    l.new(info.outputs["Color"], mul.inputs[6]); l.new(step.outputs[0], mul.inputs[7])
    tc, mp, nz = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = grain
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 4
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs["Vector"])
    rng = N("ShaderNodeMapRange")
    for i, v in zip((1, 2, 3, 4), (.35, .65, 1 - amount, 1 + amount)):
        rng.inputs[i].default_value = v
    l.new(nz.outputs[0], rng.inputs[0])
    sc = N("ShaderNodeVectorMath", operation="SCALE")
    l.new(mul.outputs[2], sc.inputs[0]); l.new(rng.outputs[0], sc.inputs["Scale"])
    em, o = N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    l.new(sc.outputs[0], em.inputs[0]); l.new(em.outputs[0], o.inputs[0])
    return m


def flat(name, top, bottom=None, z0=0, z1=1, alpha=1.0):
    """Unlit colour, or a vertical gradient between world heights z0 and z1."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    em, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    em.inputs[0].default_value = lin(top)
    if bottom:
        g, x, r, c = (n.new("ShaderNode" + k) for k in ("NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB"))
        l.new(g.outputs["Position"], x.inputs[0]); l.new(x.outputs[2], r.inputs[0])
        r.inputs[1].default_value, r.inputs[2].default_value = z0, z1
        c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = lin(bottom), lin(top)
        l.new(r.outputs[0], c.inputs[0]); l.new(c.outputs[0], em.inputs[0])
    if alpha < 1:
        tr, mx = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
        m.surface_render_method = "BLENDED"
    else:
        l.new(em.outputs[0], o.inputs[0])
    return m


class Look:
    """Holds the shared materials and every outlined object."""

    def __init__(self):
        self.toon = toon()
        self.ink = flat("ink", INK)
        self.ink.use_backface_culling = True
        self.ink.use_backface_culling_shadow = True
        self.inkline = flat('inkline', INK)
        self.lines = []

    def add(self, name, mesh, color="#FFFFFF", at=(0, 0, 0), rot=(0, 0, 0), scale=1, line=1.0, mat=None,
            smooth_shade=False, parent=None):
        o = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = at, Euler(rot)
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        o.color = lin(color)
        o["base"] = color
        if parent:
            o.parent = parent
        if not mesh.materials:
            mesh.materials.append(mat or self.toon)
            mesh.materials.append(self.ink)
        if smooth_shade:
            mesh.shade_smooth()
        if line:
            s = o.modifiers.new("line", "SOLIDIFY")
            s.offset, s.use_flip_normals, s.material_offset, s.use_rim = 1, True, 1, False
            self.lines.append((o, s, line))
        return o

    def tint(self, objs, hexcol, k):
        for o in objs if isinstance(objs, (list, tuple)) else [objs]:
            a, b = lin(o["base"]), lin(hexcol)
            o.color = [lerp(x, y, k) for x, y in zip(a, b)]

    def update_lines(self, cam, width=.0021):
        """Same outline thickness on screen at any distance, thinner for far scenery."""
        bpy.context.view_layer.update()
        c = cam.matrix_world.translation
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        tan = math.tan(cam.data.angle_y / 2) if cam.data.sensor_fit == "VERTICAL" else .36
        for o, s, w in self.lines:
            if o.hide_render:
                continue
            p = o.matrix_world.translation if not o.get("wide") else Vector((c.x, o.get("wide"), c.z)) + fwd * 0
            d = max(.6, (p - c).dot(fwd))
            sc = max(1e-4, sum(o.matrix_world.to_scale()) / 3)
            s.thickness = min(width * w * d * tan * 2 / sc, .25 / sc)


# ---------- camera ----------
class Camera:
    """Stops: (time, target xyz, distance, yaw deg, pitch deg). Flies between them, always drifting."""

    def __init__(self, stops, fov=34):
        d = bpy.data.cameras.new("cam")
        d.sensor_fit, d.angle_y = "VERTICAL", math.radians(fov)
        d.sensor_height, d.clip_end, d.clip_start = 24, 400, .05
        d.angle = math.radians(fov)
        self.o = bpy.data.objects.new("cam", d)
        bpy.context.scene.collection.objects.link(self.o)
        bpy.context.scene.camera = self.o
        self.stops = stops

    loop_end = None        # set to the duration to make the last frame's drift match the first

    def drift(self, t):
        d = (math.sin(t * .8), math.sin(t * 1.1 + 1))
        if self.loop_end:
            k = ease(t, self.loop_end - 3, self.loop_end)
            d = (lerp(d[0], 0, k), lerp(d[1], math.sin(1), k))
        return d

    def update(self, t, shake=0.0):
        S = self.stops
        i = max([k for k, s in enumerate(S) if s[0] <= t] or [0])
        a, b = S[i], S[min(i + 1, len(S) - 1)]
        k = smooth(ramp(t, a[0], b[0])) if b is not a else 0
        tg = Vector(a[1]).lerp(Vector(b[1]), k)
        dist = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
        d = self.drift(t)
        yaw, pitch = lerp(a[3], b[3], k) + 1.6 * d[0], lerp(a[4], b[4], k) + .7 * d[1]
        self.target, self.dist = tg, dist
        if shake:
            tg += Vector((math.sin(t * 71), 0, math.sin(t * 93 + 1))) * shake * dist * .01
        R = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90 - pitch), 4, "X")
        self.o.matrix_world = Matrix.Translation(tg) @ R @ Matrix.Translation((0, 0, dist))


# ---------- meshes ----------
def mesh(name, verts, faces):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], faces)
    import bmesh
    b = bmesh.new(); b.from_mesh(m)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m); b.free()
    return m


def box(sx, sy, sz, taper=1.0, name="box"):
    v = [(x * sx / 2 * (taper if z > 0 else 1), y * sy / 2 * (taper if z > 0 else 1), z * sz / 2)
         for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


def cyl(r, h, n=20, r2=None, name="cyl"):
    r2 = r if r2 is None else r2
    v = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for q, z in ((r, -h / 2), (r2, h / 2)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))]
    return mesh(name, v, f)


def blob(r=1, seed=0, rough=.18, squash=1, sub=3, name="blob"):
    import bmesh
    rnd = random.Random(seed)
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
    waves = [(Vector([rnd.uniform(-2.4, 2.4) for _ in range(3)]), rnd.uniform(0, 6)) for _ in range(5)]
    for v in b.verts:
        k = sum(math.sin(v.co.dot(w) / r + p) for w, p in waves) / 5
        v.co *= 1 + rough * k
        v.co.z *= squash
    m = bpy.data.meshes.new(name); b.to_mesh(m); b.free()
    return m


def prism(outline, depth, name="prism"):
    """Extrude an (x, z) outline along y."""
    n = len(outline)
    v = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in outline]
    return mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def tube_faces(n, k, tubes=1):
    f = []
    for t in range(tubes):
        o = t * n * k
        f += [(o + i * k + j, o + i * k + (j + 1) % k, o + (i + 1) * k + (j + 1) % k, o + (i + 1) * k + j)
              for i in range(n - 1) for j in range(k)]
        f += [tuple(o + j for j in reversed(range(k))), tuple(o + (n - 1) * k + j for j in range(k))]
    return f


def tube_verts(P, r, k):
    """P (n,3) centreline, r scalar or (n,). Frames built against +Y, so paths should not run along Y."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    Y = np.array([0, 1.0, 0]); B = Y - (T @ Y)[:, None] * T; B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
    N = np.cross(T, B)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    r = np.broadcast_to(r, (len(P),))[:, None, None]
    return (P[:, None] + r * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3), N, B


def tube(P, r, k=10, name="tube"):
    v, _, _ = tube_verts(P, r, k)
    return mesh(name, v, tube_faces(len(P), k))


def set_verts(o, v):
    o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    o.data.update()
