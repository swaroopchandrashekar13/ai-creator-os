"""Behind the wheel on the first Tacoma Narrows Bridge, summer 1940.    python drive.py OUTDIR W H SAMPLES LENS FIRST LAST [STEP]

The road moves up and down in standing waves, and the car in front sinks out of sight, as drivers told it. How high and how quick the waves are is ours, chosen so that it does. Metres, x along the bridge.
A main span of 853 m, 11.9 m between the cables, a road of 7.9 m, girders of 2.44 m whose upper edge stands beside the road like a wall. Simplified, and the film says so."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import camera, extrude, light, mat, put, reset, shoot  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT, W, H, SPP, LENS, A, B = sys.argv[1], *(int(x) for x in sys.argv[2:8])
STEP = int(sys.argv[8]) if len(sys.argv) > 8 else 1
FPS, SPEED, EYE, GAP = 30, 11.0, 1.32, 80.0
WAVE, HIGH, PERIOD, NODE = 80.0, 1.7, 6.0, -230.0   # half a wave, its height, a full swing, where one of its still points is
START = -230.0


def swell(t):
    return HIGH * (0.25 + 0.75 * min(1.0, max(0.0, (t - 1.0) / 3.0))) * math.cos(2 * math.pi * (t - T0) / PERIOD)


T0 = 4.5


def wave(x, t):
    return swell(t) * math.sin(math.pi * (x - NODE) / WAVE) if abs(x) < 426 else 0.0


def slope(x, t):
    return (wave(x + 1.2, t) - wave(x - 1.2, t)) / 2.4


class Bars:
    def __init__(self):
        self.v, self.f = [], []

    def bar(self, a, b, w, h=None):
        a, b, h = Vector(a), Vector(b), h or w
        d = (b - a).normalized()
        s = d.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
        u = s.cross(d).normalized()
        n = len(self.v)
        self.v += [p + s * (i * w / 2) + u * (j * h / 2) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.f += [(n, n + 1, n + 2, n + 3), (n + 7, n + 6, n + 5, n + 4)] + [(n + i, n + 4 + i, n + 4 + (i + 1) % 4, n + (i + 1) % 4) for i in range(4)]

    def strip(self, y0, y1, z0, z1, xs):
        """A long band that can bend: one box for every step along the bridge."""
        n = len(self.v)
        for x in xs:
            self.v += [Vector((x, y0, z0)), Vector((x, y1, z0)), Vector((x, y1, z1)), Vector((x, y0, z1))]
        for i in range(len(xs) - 1):
            k = n + 4 * i
            self.f += [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]

    def done(self, name, m):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(x) for x in self.v], [], self.f)
        me.update()
        import bmesh
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        return put(bpy.data.objects.new(name, me), m)


s = reset(W, H, SPP, 0.15)
s.cycles.adaptive_threshold = 0.08
# ---------------------------------------------------------------- a hazy summer day over Puget Sound
n, l = s.world.node_tree.nodes, s.world.node_tree.links
t, sep, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
l.new(t.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs["Z"], r.inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.60, 0.63, 0.64, 1)
e[1].position, e[1].color = 0.60, (0.16, 0.27, 0.42, 1)
q = e.new(0.10); q.color = (0.50, 0.57, 0.62, 1)
l.new(r.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = 0.75
light("SUN", (-300, -420, 480), (0, 0, 0), 4.2, (1.0, 0.90, 0.76), 0.02)

steel, dark = mat("steel", (0.23, 0.29, 0.27), 0.5), mat("cable", (0.16, 0.18, 0.18), 0.55)
asphalt = mat("road", (0.20, 0.195, 0.185), 0.85, bump=0.25, scale=5.0, rough_var=0.08)
walk, white = mat("walk", (0.34, 0.33, 0.31), 0.85), mat("line", (0.75, 0.70, 0.52), 0.6)
water, hills = mat("water", (0.03, 0.05, 0.06), 0.25, bump=0.5, scale=0.05), mat("hills", (0.10, 0.14, 0.13), 1.0)
xs = [-440 + 2.5 * i for i in range(353)]
moving = []
k = Bars(); k.strip(-3.95, 3.95, -0.35, 0.0, xs); moving.append(k.done("road", asphalt))
k = Bars()
for y in (-1, 1):
    k.strip(*sorted((y * 3.95, y * 5.6)), -0.3, 0.16, xs)
moving.append(k.done("walks", walk))
k = Bars()
for y in (-5.75, 5.75):
    k.strip(y - 0.05, y + 0.05, -1.30, 1.14, xs)
    k.strip(y - 0.22, y + 0.22, 1.10, 1.17, xs)
for x in xs[::3]:
    for y in (-1, 1):
        k.bar((x, y * 5.66, 0.1), (x, y * 5.66, 1.1), 0.10)
moving.append(k.done("girders", steel))
k = Bars()
k.strip(-0.06, 0.06, 0.004, 0.012, xs)
moving.append(k.done("line", white))
# lamp posts, as on the photographs of 1940
k = Bars()
for i in range(28):
    x = -420 + 30.5 * i
    for y in (-1, 1):
        k.bar((x, y * 5.4, 0.1), (x, y * 5.4, 7.4), 0.16); k.bar((x, y * 5.4, 7.3), (x, y * 3.7, 7.9), 0.12)
        k.bar((x, y * 3.7, 7.75), (x, y * 3.2, 7.75), 0.34, 0.22)
moving.append(k.done("lamps", steel))


def hang(x):
    return 3.4 + 70.0 * (x / 426.7) ** 2 if abs(x) <= 426.7 else 73.4 - 0.265 * (abs(x) - 426.7)


ropes = Bars()
for i in range(57):
    x = -426.7 + 15.24 * i
    for y in (-5.95, 5.95):
        ropes.bar((x, y, 1.1), (x, y, hang(x)), 0.07)
moving.append(ropes.done("ropes", dark))
k = Bars()
for y in (-5.95, 5.95):
    for i in range(-46, 46):
        a, b = 10.0 * i, 10.0 * (i + 1)
        k.bar((a, y, hang(a)), (b, y, hang(b)), 0.45)
k.done("cables", dark)
k = Bars()
for x in (-426.7, 426.7):
    for y in (-1, 1):
        k.bar((x, y * 7.6, -55), (x, y * 5.95, 74), 4.6, 3.6)
    for a, b in ((6.5, 24), (24, 42), (42, 58)):   # the portals of the tower
        k.bar((x, -6.6, b), (x, 6.6, b), 1.6, 2.2)
        k.bar((x, -6.6, a), (x, 6.6, b), 0.8); k.bar((x, 6.6, a), (x, -6.6, b), 0.8)
    k.bar((x, -6.6, 73), (x, 6.6, 73), 2.0, 2.6)
k.done("towers", steel)
bpy.ops.mesh.primitive_plane_add(size=30000, location=(0, 0, -58)); put(bpy.context.object, water)
import random  # noqa: E402
R = random.Random(3)
for far, tall, base, col in ((2600, 95, -58, (0.17, 0.22, 0.22)), (5200, 210, -58, (0.30, 0.36, 0.38))):
    v, f = [], []
    for i in range(161):
        a = math.pi * 2 * i / 160
        h = tall * (0.55 + 0.3 * math.sin(3 * a + far) + 0.2 * math.sin(7.3 * a) + 0.10 * R.random())
        v += [(far * math.cos(a), far * math.sin(a), base), (far * 1.05 * math.cos(a), far * 1.05 * math.sin(a), base + h)]
        if i:
            f.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    me = bpy.data.meshes.new("hills"); me.from_pydata(v, [], f)
    m = mat("h", col, 1.0, spec=0.0); put(bpy.data.objects.new("hills", me), m)


def sedan(name, paint):
    """A saloon of about 1938, from a side view with round edges. Its own middle is on the ground under the rear axle."""
    paint, rubber = mat(name, paint, 0.22, 0.0, coat=0.6), mat("tyre", (0.02, 0.02, 0.02), 0.9)
    glass, chrome, red = mat("glass", (0.02, 0.025, 0.03), 0.08), mat("chrome", (0.7, 0.7, 0.7), 0.2, 1.0), mat("tail", (0.35, 0.01, 0.01), 0.3, emit=(0.8, 0.03, 0.02), strength=0.5)
    o = bpy.data.objects.new(name, None); put(o)
    body = extrude("body", [(-1.05, 0.42), (-1.12, 0.72), (-0.98, 1.02), (-0.70, 1.25), (-0.30, 1.52), (0.25, 1.66), (1.05, 1.66), (1.42, 1.55), (1.86, 1.10), (3.20, 0.98), (3.42, 0.80), (3.42, 0.42)], 1.42, paint, 0.16)
    low = extrude("low", [(-1.15, 0.36), (-1.18, 0.62), (-0.95, 0.86), (3.0, 0.86), (3.45, 0.66), (3.45, 0.36)], 1.72, paint, 0.12)
    back = extrude("window", [(-0.72, 1.27), (-0.70, 1.29), (-0.34, 1.52), (-0.36, 1.50)], 0.82, glass)
    for v in back.data.vertices:
        v.co.x -= 0.035; v.co.z += 0.035
    sides = extrude("sides", [(-0.10, 1.10), (0.20, 1.50), (1.20, 1.50), (1.52, 1.12)], 1.46, glass)
    bump = extrude("bumper", [(-1.36, 0.42), (-1.36, 0.58), (-1.28, 0.58), (-1.28, 0.42)], 1.66, chrome, 0.03)
    parts = [body, low, back, sides, bump]
    for x in (0.0, 2.75):
        for y in (-0.72, 0.72):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.2, location=(x, y, 0.36), rotation=(math.pi / 2, 0, 0)); put(bpy.context.object, rubber); parts.append(bpy.context.object)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.46, location=(x - 0.05, y * 1.05, 0.52), segments=24, ring_count=12); f = bpy.context.object; f.scale = (1.35, 0.42, 0.85); put(f, paint); parts.append(f)
    for y in (-0.70, 0.70):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(-1.20, y, 0.80)); put(bpy.context.object, red); parts.append(bpy.context.object)
    bpy.context.view_layer.update()
    for p in parts:
        p.parent = o
    return o


front, coming = sedan("front", (0.055, 0.012, 0.010)), sedan("coming", (0.02, 0.03, 0.05))
rest = [[tuple(v.co) for v in o.data.vertices] for o in moving]
cam = camera((0, 0, 0), (1, 0, 0), LENS)
cam.data.sensor_fit = "HORIZONTAL" if W > H else "VERTICAL"
cam.data.clip_end = 20000


def sit(o, x, y, t, back=False):
    o.location = (x, y, wave(x, t)); o.rotation_euler = (0, -math.atan(slope(x, t)) * (-1 if back else 1), math.pi if back else 0)


Path(OUT).mkdir(parents=True, exist_ok=True)
for i in range(A, B, STEP):
    path = Path(OUT) / f"{i:04d}.png"
    if path.exists():
        continue
    t = i / FPS
    for o, at in zip(moving, rest):
        me = o.data
        me.vertices.foreach_set("co", [c for x, y, z in at for c in (x, y, z + (wave(x, t) if (o.name != "ropes" or z < 1.2) else 0.0))]); me.update()
    x = START + SPEED * t
    sit(front, x + GAP, -1.9, t); sit(coming, x + 360 - 22 * t, 1.9, t, True)
    eye = Vector((x, -1.9, wave(x, t) + EYE)); up = slope(x, t)
    look = Vector((x + 80, -1.75, eye.z + 80 * up * 0.35 - 0.6))
    cam.location = eye; cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    took = shoot(str(path)); print(i, round(took, 1), flush=True)
