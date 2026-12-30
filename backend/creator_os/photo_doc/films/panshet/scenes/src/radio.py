"""A radio on a shelf, as it stood in many Indian homes around 1960, and a clock without hands (they are drawn in the film).   python radio.py OUT W H SAMPLES VIEW,VIEW

The radio is nobody's product. Its dial glows; morning light comes from a window on the left. Views: wide, tall. Where the clock is goes into places.json."""
import math
import random
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"), str(Path(__file__).resolve().parent)]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, extrude, light, mat, put, reset, shoot  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from places import note  # noqa: E402

OUT, W, H, SPP, VIEWS = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(",")
s = reset(W, H, SPP, 0.35)
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.020, 0.026, 0.034, 1)
R = random.Random(2)
wood, dark = mat("wood", (0.21, 0.075, 0.028), 0.22, bump=0.10, scale=3.0, stretch=(0.35, 6, 6), coat=0.6, detail=9), mat("dark", (0.055, 0.022, 0.012), 0.3, coat=0.4)
wall = mat("wall", (0.34, 0.42, 0.36), 0.95, bump=0.30, scale=2.4, detail=10)
shelf, brass = mat("shelf", (0.13, 0.065, 0.032), 0.45, bump=0.25, scale=3, stretch=(0.3, 5, 5)), mat("brass", (0.75, 0.50, 0.20), 0.28, 1.0)
ivory, black, white = mat("ivory", (0.78, 0.70, 0.54), 0.35, coat=0.3), mat("black", (0.012, 0.012, 0.013), 0.35), mat("white", (0.80, 0.78, 0.70), 0.5)
lace = mat("lace", (0.72, 0.68, 0.58), 0.95, bump=0.8, scale=160, detail=1)


def weave():
    """The cloth in front of the loudspeaker."""
    m = mat("cloth", (0.50, 0.36, 0.17), 0.85)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    t, a, b, x, c = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexWave", "ShaderNodeTexWave", "ShaderNodeMath", "ShaderNodeValToRGB"))
    a.inputs["Scale"].default_value = b.inputs["Scale"].default_value = 46
    a.bands_direction, b.bands_direction = "X", "Z"
    x.operation = "MULTIPLY"
    c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (0.10, 0.050, 0.020, 1), (0.66, 0.48, 0.24, 1)
    for u, v in ((t.outputs["Object"], a.inputs["Vector"]), (t.outputs["Object"], b.inputs["Vector"]), (a.outputs[0], x.inputs[0]), (b.outputs[0], x.inputs[1]), (x.outputs[0], c.inputs[0]),
                 (c.outputs[0], p.inputs["Base Color"])):
        l.new(u, v)
    return m


def rounded(w, h, r, n=10):
    p = []
    for cx, cz, a in ((w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180), (w / 2 - r, r, 270)):
        p += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return p


def slab(name, poly, y0, y1, m, bevel=0.0):
    o = extrude(name, poly, y1 - y0, m, bevel)
    o.location.y = (y0 + y1) / 2
    return o


def disc(x, y, z, r, d, m, bevel=0.004):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=r, depth=d, location=(x, y, z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.materials.append(m)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    bpy.ops.object.shade_smooth()
    return o


# the wall and the shelf
slab("wall", [(-3, -1.5), (3, -1.5), (3, 3), (-3, 3)], 0.30, 0.32, wall)
slab("shelf", [(-1.5, -0.045), (1.5, -0.045), (1.5, 0), (-1.5, 0)], -0.26, 0.30, shelf, 0.006)
for x in (-0.95, 0.95):
    slab("arm", [(x - 0.02, -0.22), (x + 0.02, -0.22), (x + 0.02, -0.045), (x - 0.02, -0.045)], 0.05, 0.30, shelf, 0.004)
# a cloth under the radio, with points hanging over the edge
slab("lace", [(-0.42, 0.001), (0.42, 0.001), (0.42, 0.004), (-0.42, 0.004)], -0.262, 0.2, lace)
for i in range(14):
    x = -0.42 + 0.06 * i
    slab("point", [(x, 0.003), (x + 0.06, 0.003), (x + 0.03, -0.062)], -0.268, -0.264, lace)
# the cabinet
bw, bh = 0.68, 0.40
slab("cabinet", rounded(bw, bh, 0.055), -0.20, 0.10, wood, 0.012).location.z = 0.012
slab("frame", rounded(bw - 0.06, bh - 0.055, 0.035), -0.212, -0.19, dark, 0.006).location.z = 0.040
slab("cloth", rounded(bw - 0.10, 0.185, 0.022), -0.2155, -0.20, weave(), 0.003).location.z = 0.185
for i in range(3):
    slab("rib", [(-0.27, 0.222 + 0.05 * i), (0.27, 0.222 + 0.05 * i), (0.27, 0.227 + 0.05 * i), (-0.27, 0.227 + 0.05 * i)], -0.222, -0.214, brass, 0.0015)
# the dial: a lit pane with stripes of stations, and a needle
glass = mat("glass", (0.02, 0.02, 0.02), 0.05, coat=1.0)
glow = mat("glow", (1, 0.72, 0.36), 0.6, emit=(1.0, 0.60, 0.22), strength=1.7)
slab("pane", rounded(0.44, 0.088, 0.012), -0.2160, -0.2145, glow).location.z = 0.082
for k, z in enumerate((0.100, 0.118, 0.136, 0.154)):
    slab("row", [(-0.205, z), (0.205, z), (0.205, z + 0.0014), (-0.205, z + 0.0014)], -0.2170, -0.2162, black)
    x = -0.200
    while x < 0.198:
        q = R.uniform(0.006, 0.022)
        slab("name", [(x, z + 0.0035), (x + q, z + 0.0035), (x + q, z + 0.0078), (x, z + 0.0078)], -0.2170, -0.2162, black)
        x += q + R.uniform(0.008, 0.022)
slab("needle", [(0.046, 0.088), (0.0485, 0.088), (0.0485, 0.164), (0.046, 0.164)], -0.2180, -0.2172, mat("red", (0.75, 0.03, 0.02), 0.4))
for x in (-0.268, 0.268):
    disc(x, -0.226, 0.126, 0.030, 0.034, ivory)
    disc(x, -0.246, 0.126, 0.021, 0.010, brass)
for i in range(4):
    slab("key", rounded(0.05, 0.020, 0.005), -0.226, -0.205, ivory, 0.003).location.x = -0.105 + 0.07 * i
    bpy.context.view_layer.update()
    bpy.data.objects[-1]
for o in bpy.data.objects:
    if o.name.startswith("key"):
        o.location.z = 0.050
# the clock on the wall
CX, CZ, CR = 0.80, 0.66, 0.165
disc(CX, 0.285, CZ, CR + 0.022, 0.05, dark, 0.012)
disc(CX, 0.262, CZ, CR, 0.012, white)
for i in range(60):
    a, five = math.radians(6 * i), i % 5 == 0
    r0, r1, w_ = (0.86, 0.96, 0.0042) if five else (0.92, 0.96, 0.0014)
    u, v = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    p = [(CX + CR * r * u[0] + q * w_ * v[0], CZ + CR * r * u[1] + q * w_ * v[1]) for r, q in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]
    slab("tick", p, 0.2545, 0.2555, black)
for i in range(12):
    a = math.radians(30 * i)
    c = bpy.data.curves.new("n", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude = str(i or 12), 0.044, "CENTER", "CENTER", 0.0006
    o = put(bpy.data.objects.new("n", c), black)
    o.location, o.rotation_euler = (CX + 0.735 * CR * math.sin(a), 0.2548, CZ + 0.735 * CR * math.cos(a)), (math.pi / 2, 0, 0)
# a photograph's empty frame and a brass lota give the shelf a life
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.062, location=(-0.66, -0.02, 0.058))
o = bpy.context.object
o.scale = (1, 1, 0.90)
o.data.materials.append(brass)
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.036, radius2=0.056, depth=0.045, location=(-0.66, -0.02, 0.128))
o = bpy.context.object
o.data.materials.append(brass)
bpy.ops.object.shade_smooth()

light("AREA", (-2.2, -1.1, 1.5), (0.1, 0, 0.3), 46, (0.62, 0.78, 1.0), 0.9, 1.3)
light("AREA", (1.8, -2.4, 1.9), (0.1, 0, 0.3), 14, (1.0, 0.86, 0.70), 1.4)
light("POINT", (0, -0.34, 0.12), (0, 0, 0), 0.75, (1.0, 0.58, 0.24), 0.05)
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
OUT.mkdir(parents=True, exist_ok=True)
CAM = {"wide": ((0.10, -2.45, 0.56), (0.17, 0, 0.350), 50), "tall": ((0.34, -2.35, 0.62), (0.36, 0, 0.44), 42)}
for v in VIEWS:
    c = camera(*CAM[v], fstop=5.6, focus=(0.1, -0.2, 0.2))
    bpy.context.view_layer.update()
    at = lambda p: world_to_camera_view(s, c, Vector(p))
    m, e, u = at((CX, 0.2545, CZ)), at((CX + CR, 0.2545, CZ)), at((CX, 0.2545, CZ + CR))
    note(f"clock_{v}", [round(m.x, 4), round(1 - m.y, 4), round(e.x - m.x, 4), round(u.y - m.y, 4)])      # its middle, half its width and height
    print(v, round(shoot(str(OUT / f"radio_{v}.jpg"))), "s", flush=True)
