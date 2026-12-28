"""Signal wires in their terminal blocks.    python wire.py row|cut|wall OUT.exr W H SAMPLES

`row`: eight wires side by side. On seven of them the blue collar of the metal sleeve can be seen above the block, which means that the wire is all the way
in. On one, the label covers it. `cut`: the same with the front of two blocks taken away, one wire in, one not. After figures 51 to 65 of the accident
report (NTSB, MIR-25-40), simplified: numbers and colours are ours. `wall`: forty
wires in four rows, upright, for the search in Short 2; one of them is wrong. One unit is a millimetre."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, extrude, light, mat, put, reset, shoot  # noqa: E402

VIEW, OUT, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
s = reset(W, H, SPP, 0.0)
s.view_settings.view_transform, s.view_settings.look = "Raw", "None"
s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.color_depth = "OPEN_EXR", "RGB", "16"
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.030, 0.034, 0.040, 1)
R = random.Random(3)
WRONG = 5  # the sixth from the left

grey, dark = mat("block", (0.30, 0.31, 0.32), 0.42, bump=0.08, scale=3), mat("hole", (0.015, 0.015, 0.016), 0.6)
pvc, sleeve, collar = mat("pvc", (0.055, 0.060, 0.068), 0.38), mat("sleeve", (0.80, 0.80, 0.77), 0.48), mat("collar", (0.02, 0.13, 0.62), 0.35)
tin, copper, ink = mat("tin", (0.72, 0.72, 0.70), 0.24, metal=1.0), mat("copper", (0.85, 0.48, 0.24), 0.28, metal=1.0), mat("ink", (0.02, 0.02, 0.02), 0.7)
back, rail = mat("plate", (0.42, 0.41, 0.38), 0.5), mat("rail", (0.6, 0.6, 0.6), 0.3, metal=1.0)


def rod(x, y, z0, z1, r, m, r1=None, soft=0.0):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r1 is None else r1, depth=z1 - z0, vertices=48, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object
    o.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in o.data.polygons])
    if soft:
        d = o.modifiers.new("b", "BEVEL")
        d.width, d.segments, d.limit_method = soft, 3, "ANGLE"
    return put(o, m)


def block(x, wide, open_=False, deep=-34):
    """A terminal block: its rounded front, the funnel for the wire, a slot for the screwdriver."""
    side = [(-11, deep), (11, deep), (11, -4), (8.0, 0), (-9.5, 0), (-11, -2)]
    if open_:
        for q in (-1, 1):
            extrude("wall", [(x + q * wide / 2 - (0.9 if q > 0 else 0), -34), (x + q * wide / 2 + (0.9 if q < 0 else 0), -34), (x + q * wide / 2 + (0.9 if q < 0 else 0), 0), (x + q * wide / 2 - (0.9 if q > 0 else 0), 0)], 16, grey, 0.2).location = (0, 3, 0)
        extrude("rear", [(x - wide / 2, -34), (x + wide / 2, -34), (x + wide / 2, 0), (x - wide / 2, 0)], 2, grey).location = (0, 10, 0)
        for q in (-1, 1):  # the funnel, cut in half
            extrude("lip", [(x + q * 1.9, -1.0), (x + q * (wide / 2 - 0.4), -1.0), (x + q * (wide / 2 - 0.4), -8.0), (x + q * 1.35, -8.0)], 7, grey, 0.15).location = (0, 5.5, 0)
        # the clamp: a spring that presses the pin against a bar
        extrude("bar", [(x - 1.15, -26), (x - 0.75, -26), (x - 0.75, -12.5), (x - 1.15, -12.5)], 5, copper, 0.1).location = (0, 4.2, 0)
        extrude("spring", [(x + 0.72, -13.2), (x + 1.05, -12.4), (x + 2.1, -15.5), (x + 2.1, -24), (x + 1.75, -24), (x + 1.75, -15.8)], 4.4, tin, 0.1).location = (0, 4.2, 0)
        return
    o = extrude("block", [(y, z) for y, z in side], wide - 0.22, grey, 0.35)
    o.rotation_euler, o.location = (0, 0, math.pi / 2), (x, 0, 0)
    rod(x, -3.0, -0.3, 0.05, 2.25, dark, 2.35)
    extrude("slot", [(x - 1.6, -0.2), (x + 1.6, -0.2), (x + 1.6, 0.06), (x - 1.6, 0.06)], 2.2, dark).location = (0, 4.4, 0)


def wire(x, y, wrong, up, n, bend, high=64.0):
    """From the pin upwards: metal, blue collar, insulation, label. A wrong one stands five millimetres too high, because the label is in the way."""
    lift = 5.2 if wrong else 0.0
    rod(x, y, -19.0 + lift, -4.0 + lift, 0.62, tin, 0.62, 0.12)
    rod(x, y, -4.4 + lift, 3.2 + lift, 1.55, collar, 1.75, 0.25)  # its blue collar
    c = bpy.data.curves.new("w", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", 1.30, 8, True
    q = c.splines.new("NURBS")
    pts = [(x, y, 2.6 + lift), (x, y, 16), (x, y, 26), (x + bend, y + 2, 40), (x + bend * 1.8, y + 12, 52), (x + bend * 2.4, y + 30, high)]
    q.points.add(len(pts) - 1)
    for a, b in zip(q.points, pts):
        a.co = (*b, 1)
    q.use_endpoint_u, q.order_u = True, 4
    put(bpy.data.objects.new("w", c), pvc)
    z0 = 0.35 if wrong else 3.2 + up
    rod(x, y, z0, z0 + 13.0, 2.02, sleeve, 2.02, 0.2)
    t = bpy.data.curves.new("t", "FONT")
    t.body, t.size, t.align_x, t.align_y, t.extrude = n, 3.3, "CENTER", "CENTER", 0.01
    o = put(bpy.data.objects.new("t", t), ink)
    o.rotation_euler, o.location = (math.pi / 2, -math.pi / 2, 0), (x, y - 2.04, z0 + 6.5)


extrude("plate", [(-200, -90), (200, -90), (200, 160), (-200, 160)], 1, back).location = (0, 46, 0)
if VIEW == "row":
    extrude("din", [(-120, -40), (120, -40), (120, -33), (-120, -33)], 30, rail, 0.5).location = (0, 6, 0)
    gap = 7.4
    for i in range(-9, 18):
        block((i - 3.5) * gap, gap)
    names = ("371", "372", "373", "374", "375", "376", "377", "378")
    ups = (2.6, 0.5, 3.6, 1.2, 0.3, 0.0, 2.1, 0.8)
    for i in range(8):
        wire((i - 3.5) * gap, -3.0, i == WRONG, ups[i], names[i], R.uniform(-2.2, 2.2))
    for i in (-6, -5, -3, 9, 11, 12):
        wire((i - 3.5) * gap, -3.0, False, R.uniform(0.4, 3.4), str(371 + i), R.uniform(-2, 2))
    light("AREA", (-60, -110, 95), (0, 0, 4), 62000, (1.0, 0.93, 0.84), 40)
    light("AREA", (90, -60, 40), (0, 0, 4), 15000, (0.70, 0.84, 1.0), 40)
    camera((3, -150, 38), (0, 0, 7.5), 78, 5.6, (0, -4, 5))
elif VIEW == "wall":
    gap, n = 7.4, 301
    for r in range(-1, 5):
        z, before = 36.0 * (1.5 - r), set(bpy.data.objects)
        for i in range(-3, 13):
            x = (i - 4.5) * gap
            block(x, gap, deep=-9)
            wrong = (r, i) == (2, 7)
            wire(x, -3.0, wrong, R.uniform(0.2, 3.0), str(n), 0.0, 30.0)
            n += 1
        extrude("lid", [(-75, 19.0), (75, 19.0), (75, 27.5), (-75, 27.5)], 3, mat("duct", (0.34, 0.35, 0.36), 0.5), 0.6).location = (0, -13, 0)
        for o in set(bpy.data.objects) - before:
            o.location.z += z
    light("AREA", (-90, -170, 150), (0, 0, 0), 150000, (1.0, 0.93, 0.84), 60)
    light("AREA", (120, -130, 30), (0, 0, 0), 42000, (0.70, 0.84, 1.0), 70)
    camera((3, -330, 46), (0, 0, 3.0), 62, 11, (0, -4, 5))
else:
    for q, wrong in ((-1, False), (1, True)):
        x = q * 9.5
        block(x, 9.0, True)
        wire(x, 3.6, wrong, 1.6, "381", q * 2.0)
        for z in (-34.6,):
            extrude("foot", [(x - 4.5, z - 3), (x + 4.5, z - 3), (x + 4.5, z), (x - 4.5, z)], 16, grey, 0.3).location = (0, 3, 0)
    light("AREA", (-30, -130, 40), (0, 0, -12), 120000, (1.0, 0.95, 0.88), 30)
    light("AREA", (70, -80, 10), (0, 0, -10), 20000, (0.72, 0.85, 1.0), 40)
    camera((0, -150, 6), (0, 0, -5.0), 76)
print(VIEW, round(shoot(OUT)), "s", flush=True)
im = bpy.data.images.load(OUT)
a = np.empty(W * H * im.channels, np.float32)
im.pixels.foreach_get(a)
np.save(OUT.replace(".exr", ".npy"), a.reshape(H, W, im.channels)[::-1, :, 2::-1].astype(np.float16))
