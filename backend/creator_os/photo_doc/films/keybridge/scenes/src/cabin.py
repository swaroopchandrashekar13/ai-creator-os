"""The inside of the police car, with a phone in its holder.    python cabin.py LIGHT OUT.png W H SAMPLES

LIGHT is `in` (the small lights of the dashboard, and the picture's transparency), `phone` (only what its screen gives), `blue` or `red` (the lamps on
the roof, on the bonnet and on whatever they reach inside). The camera stands and looks exactly as in `bridge.py car`, so the two go together. Next to
the picture, OUT.json says where the screen of the phone is. Nobody sits in the car."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, extrude, light, mat, put, reset, shoot  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

LIGHT, OUT, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
s = reset(W, H, SPP, 0.0)
s.view_settings.view_transform, s.view_settings.look = "Raw", "None"
s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.color_depth = "OPEN_EXR", "RGBA", "16"
s.render.film_transparent = True
s.cycles.sample_clamp_indirect = 3.0
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.0040, 0.0048, 0.0070, 1) if LIGHT == "in" else (0, 0, 0, 1)

plastic, soft = mat("plastic", (0.035, 0.035, 0.038), 0.62, bump=0.25, scale=420, detail=2), mat("soft", (0.020, 0.020, 0.022), 0.80, bump=0.2, scale=300)
leather, chrome, paint = mat("leather", (0.022, 0.021, 0.021), 0.48, bump=0.3, scale=260), mat("chrome", (0.6, 0.6, 0.6), 0.2, metal=1.0), mat("paint", (0.62, 0.63, 0.66), 0.22, coat=1.0)
black = mat("black", (0.008, 0.008, 0.009), 0.25)


def glow(col, k):
    m = bpy.data.materials.new("glow")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e, o = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*col, 1), k
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def surface(name, f, us, vs, m, thick=0.0):
    """A smooth sheet: f(u, v) gives its points."""
    v = [f(a, b) for b in vs for a in us]
    n = len(us)
    q = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(vs) - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], q)
    me.polygons.foreach_set("use_smooth", [True] * len(q))
    me.update()
    o = put(bpy.data.objects.new(name, me), m)
    if thick:
        d = o.modifiers.new("t", "SOLIDIFY")
        d.thickness = thick
    return o


def tube(name, pts, r, m, closed=False):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 6, True
    q = c.splines.new("NURBS" if not closed else "POLY")
    q.points.add(len(pts) - 1)
    for a, b in zip(q.points, pts):
        a.co = (*b, 1)
    q.use_cyclic_u = closed
    if not closed:
        q.use_endpoint_u = True
    return put(bpy.data.objects.new(name, c), m)


# x to the right, y ahead, z up; the eye is at 0. Things stand a little further away than in a real car, because the lens is longer than an eye
grid = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
at = lambda y, k: y * (0.029 - 0.4618 * (k - 0.5))  # how high something y metres ahead has to be to stand k of the way down the picture
bump = lambda x: 0.026 * math.exp(-(((x + 0.03) / 0.21) ** 4))  # the hood over the instruments


def dash(x, t):
    y = 0.94 + 0.62 * t
    return x, y, at(y, 0.815 - 0.070 * math.sin(math.pi / 2 * min(1.0, t * 1.6))) + bump(x) * max(0.0, 1 - t * 1.7) - 0.014 * x * x


surface("dash", dash, grid(-0.9, 1.2, 90), grid(0, 1, 40), soft)
surface("front", lambda x, t: (x, 0.94 + 0.05 * math.sin(t * 2.0) - 0.05 * t, dash(x, 0)[2] - 0.40 * t), grid(-0.9, 1.2, 90), grid(0, 1, 12), plastic)
ring, tilt = [], Matrix.Rotation(math.radians(-24), 3, "X")
for i in range(96):
    a = 2 * math.pi * i / 96
    p = tilt @ Vector((0.186 * math.cos(a), 0, 0.186 * math.sin(a)))
    ring.append((p.x - 0.03, p.y + 0.80, p.z - 0.290))
tube("wheel", ring, 0.0155, leather, True)
extrude("hub", [(-0.075, -0.055), (0.075, -0.055), (0.095, 0.02), (0.06, 0.055), (-0.06, 0.055), (-0.095, 0.02)], 0.05, plastic, 0.012).location = (-0.03, 0.80, -0.290)
for x, r in ((-0.47, 0.040), (0.62, 0.030)):
    tube("pillar", [(x * 1.02, 1.50, -0.16), (x, 1.15, 0.10), (x * 0.90, 0.85, 0.34)], r, soft)
tube("header", [(-0.8, 1.0, 0.262), (0.1, 1.02, 0.272), (1.0, 1.0, 0.262)], 0.030, soft)
surface("bonnet", lambda x, t: (x, 1.70 + 1.3 * t, at(1.70 + 1.3 * t, 0.745 - 0.036 * t) - 0.030 * (x - 0.15) ** 2 + 0.010 * math.exp(-(((abs(x - 0.15) - 0.45) / 0.05) ** 2))), grid(-1.0, 1.5, 80), grid(0, 1, 40), paint)
# the phone in its holder, upright, turned a little towards the driver
PHONE, LEAN = Vector((0.232, 0.88, at(0.88, 0.775))), Matrix.Rotation(math.radians(16), 3, "Z") @ Matrix.Rotation(math.radians(-12), 3, "X")
wide, high = 0.0385, 0.0815
o = extrude("phone", [(-wide, -high), (wide, -high), (wide, high), (-wide, high)], 0.0085, black, 0.0035)
o.matrix_world = Matrix.Translation(PHONE) @ LEAN.to_4x4()
corner = [PHONE + LEAN @ Vector((x * (wide - 0.0028), -0.0049, z * (high - 0.0034))) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
me = bpy.data.meshes.new("screen")
me.from_pydata([tuple(c) for c in corner], [], [(0, 1, 2, 3)])
put(bpy.data.objects.new("screen", me), glow((0.55, 0.62, 0.75), 0.9) if LIGHT == "phone" else black)
o = extrude("clamp", [(-wide - 0.006, -0.012), (wide + 0.006, -0.012), (wide + 0.006, 0.012), (-wide - 0.006, 0.012)], 0.016, plastic, 0.003)
o.matrix_world = Matrix.Translation(PHONE + LEAN @ Vector((0, 0.009, -0.052))) @ LEAN.to_4x4()
tube("arm", [tuple(PHONE + Vector((0, 0.02, -0.05))), (0.236, 0.93, -0.185), (0.236, 0.96, -0.200)], 0.0085, plastic)
# the radio on its clip, with its curly wire
extrude("mike", [(-0.022, -0.036), (0.022, -0.036), (0.026, 0.026), (0.015, 0.038), (-0.015, 0.038), (-0.026, 0.026)], 0.026, plastic, 0.006).location = (0.335, 0.90, at(0.90, 0.90))

if LIGHT == "in":
    light("AREA", (-0.03, 0.90, -0.150), (-0.03, 0.6, -0.20), 0.050, (0.55, 0.85, 1.0), 0.24, 0.05)  # the instruments, seen on the wheel
    light("AREA", (0.2, 0.1, 0.8), (0.2, 1.2, -0.1), 0.16, (0.62, 0.74, 1.0), 0.9)
    light("AREA", (-1.9, 2.6, 1.8), (0.1, 1.3, -0.1), 6.0, (1.0, 0.66, 0.34), 0.5)  # a street lamp on the left
elif LIGHT in ("blue", "red"):
    q, c = (-0.45, (0.05, 0.16, 1.0)) if LIGHT == "blue" else (0.75, (1.0, 0.03, 0.02))
    light("AREA", (q, 1.05, 0.95), (q * 1.1, 2.8, -0.2), 22, c, 0.45, 0.12)
    light("AREA", (q * 2.0, 3.4, 0.7), (0.2, 1.0, -0.1), 4.0, c, 0.8)  # thrown back by the rail
camera((0, 0, 0), (0, 1000, 29.0), 44)
s.camera.data.clip_start = 0.01
bpy.context.view_layer.update()
if LIGHT == "in":
    spot = [world_to_camera_view(s, s.camera, c) for c in corner]
    Path(OUT.replace(".exr", ".json")).write_text(json.dumps([(round(p.x, 5), round(1 - p.y, 5)) for p in spot]))
    s.cycles.use_denoising = True
print(LIGHT, round(shoot(OUT)), "s", flush=True)
im = bpy.data.images.load(OUT)
a = np.empty(W * H * 4, np.float32)
im.pixels.foreach_get(a)
np.save(OUT.replace(".exr", ".npy"), a.reshape(H, W, 4)[::-1][..., [2, 1, 0, 3]].astype(np.float16))
