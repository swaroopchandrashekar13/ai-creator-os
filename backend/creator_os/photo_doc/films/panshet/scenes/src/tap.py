"""An old brass tap on a wall, without its water (that is drawn in the film).   python tap.py OUT W H SAMPLES half|open|closed [--tall]

It prints where the water leaves it, in parts of the picture."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"), str(Path(__file__).resolve().parent)]
import bpy  # noqa: E402
from base import camera, extrude, light, mat, put, reset, shoot  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from places import note  # noqa: E402

OUT, W, H, SPP, HOW = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
TALL = "--tall" in sys.argv
s = reset(W, H, SPP, 0.2)
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.040, 0.046, 1)
brass = mat("brass", (0.62, 0.38, 0.13), 0.26, 1.0, bump=0.35, scale=11, rough_var=0.20, detail=9)
worn = mat("worn", (0.72, 0.48, 0.20), 0.18, 1.0, bump=0.12, scale=30, rough_var=0.10)
plaster = mat("plaster", (0.30, 0.37, 0.36), 0.92, bump=0.75, scale=2.6, rough_var=0.08, detail=11)


def round_(loc, r, d, m, rot=(0, 0, 0), bevel=0.01, n=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object
    o.data.materials.append(m)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, 4, "ANGLE"
    bpy.ops.object.shade_smooth()
    return o


def pipe(points, r, m, taper=None):
    c = bpy.data.curves.new("pipe", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.use_fill_caps = "3D", r, 12, 24, True
    p = c.splines.new("BEZIER")
    p.bezier_points.add(len(points) - 1)
    for i, q in enumerate(points):
        b = p.bezier_points[i]
        b.co, b.handle_left_type, b.handle_right_type = q, "AUTO", "AUTO"
        b.radius = taper[i] if taper else 1
    return put(bpy.data.objects.new("pipe", c), m)


extrude("wall", [(-26, -14), (26, -14), (26, 14), (-26, 14)], 0.2, plaster).location.y = 1.35
y = (math.pi / 2, 0, 0)
round_((0, 1.18, 0), 0.40, 0.16, brass, y, 0.04)                                  # the rose on the wall
round_((0, 0.75, 0), 0.215, 1.0, brass, y)
round_((0, 0.98, 0), 0.27, 0.12, worn, y, 0.02, 6)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.36, location=(0, 0.12, 0))
o = bpy.context.object
o.scale = (1, 1.12, 1.0)
o.data.materials.append(brass)
bpy.ops.object.shade_smooth()
pipe([(0, 0.0, -0.02), (0, -0.55, 0.02), (0, -0.90, -0.22), (0, -0.96, -0.66)], 0.205, brass, [1.05, 1.0, 0.98, 1.0])      # the spout
round_((0, -0.965, -0.68), 0.245, 0.12, worn, bevel=0.03)
round_((0, -0.965, -0.60), 0.225, 0.06, brass, bevel=0.02)
round_((0, 0.12, 0.42), 0.215, 0.26, brass, bevel=0.03)                              # the neck, a nut, the spindle
round_((0, 0.12, 0.60), 0.265, 0.14, worn, bevel=0.025, n=6)
round_((0, 0.12, 0.80), 0.075, 0.34, worn)
turn = {"closed": 0.0, "half": 48.0, "open": 90.0}[HOW]
a = math.radians(12 + turn)
rise = {"closed": 0.0, "half": 0.05, "open": 0.10}[HOW]
for k in (0, 1):                                                                     # a cross of two bars with round ends
    q = a + k * math.pi / 2
    u = (math.cos(q), math.sin(q))
    pipe([(-0.47 * u[0], 0.12 - 0.47 * u[1], 0.985 + rise), (0, 0.12, 0.985 + rise), (0.47 * u[0], 0.12 + 0.47 * u[1], 0.985 + rise)], 0.068, worn, [0.86, 1.25, 0.86])
    for g in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.098, location=(g * 0.49 * u[0], 0.12 + g * 0.49 * u[1], 0.985 + rise))
        bpy.context.object.data.materials.append(worn)
        bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.135, location=(0, 0.12, 1.03 + rise))
bpy.context.object.scale = (1, 1, 0.62)
bpy.context.object.data.materials.append(worn)
bpy.ops.object.shade_smooth()

light("AREA", (-4.6, -3.4, 3.8), (0, 0, 0), 420, (0.80, 0.90, 1.0), 2.2)
light("AREA", (4.2, -2.6, 1.2), (0, -0.2, 0), 130, (1.0, 0.82, 0.62), 1.6)
light("AREA", (0.5, -1.0, 5.2), (0, 0, 0), 90, (1, 1, 1), 1.2)
c = camera(*(((-3.6, -6.8, 0.85), (0.02, -0.25, -0.95), 36) if TALL else ((-5.0, -6.0, 0.80), (-0.98, -0.25, -0.50), 40)), fstop=4.5, focus=(0, -0.9, -0.2))
bpy.context.view_layer.update()
spot = {n: [round(v.x, 4), round(1 - v.y, 4)] for n, v in ((n, world_to_camera_view(s, c, Vector(p))) for n, p in (("mouth", (0, -0.965, -0.745)), ("left", (-0.17, -0.965, -0.745)), ("right", (0.17, -0.965, -0.745)), ("below", (0, -0.965, -1.745))))}
note(f"tap_{HOW}{'_tall' if TALL else ''}", spot)
print(spot)
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
OUT.mkdir(parents=True, exist_ok=True)
print(HOW, round(shoot(str(OUT / f"tap_{HOW}{'_tall' if TALL else ''}.jpg"))), "s", flush=True)
