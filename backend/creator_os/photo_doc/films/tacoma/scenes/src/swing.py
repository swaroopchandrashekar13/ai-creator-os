"""A swing in a garden: the frame once, and the seat with its ropes for every two degrees.    python swing.py OUTDIR W H SAMPLES

back.png is the garden with the frame, 00.png to 65.png are the seat from -65 to 65 degrees on nothing. The film lays two of them side by side. No people: the pushes
are drawn in the film."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402

OUT, W, H, SPP = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
OUT.mkdir(parents=True, exist_ok=True)
LONG, HIGH = 2.55, 3.05
s = reset(W, H, SPP, 0.1)
n, l = s.world.node_tree.nodes, s.world.node_tree.links
t, sep, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
l.new(t.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs["Z"], r.inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.62, 0.62, 0.58, 1); e[1].position, e[1].color = 0.55, (0.20, 0.33, 0.50, 1)
l.new(r.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = 0.8
light("SUN", (-6, -8, 9), (0, 0, 0), 4.0, (1.0, 0.90, 0.74), 0.02)
wood, seatw = mat("wood", (0.34, 0.21, 0.11), 0.6, bump=0.5, scale=7.0, stretch=(1, 1, 8)), mat("seat", (0.42, 0.07, 0.045), 0.45, bump=0.2, scale=12.0)
rope, grass = mat("rope", (0.42, 0.36, 0.25), 0.9), mat("grass", (0.085, 0.14, 0.035), 1.0, bump=1.0, scale=60.0)
hedge = mat("hedge", (0.035, 0.075, 0.022), 1.0, bump=1.0, scale=40.0)
back = []


def pole(a, b, w, m, group):
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=w, depth=(b - a).length, location=(a + b) / 2, vertices=24)
    o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); put(o, m); bpy.ops.object.shade_smooth(); group.append(o)
    return o


# the swing moves in x, its beam lies along y
for y in (-0.95, 0.95):
    for x in (-1.25, 1.25):
        pole((x, y, 0), (0, y, HIGH + 0.06), 0.05, wood, back)
    pole((-0.62, y, 1.5), (0.62, y, 1.5), 0.035, wood, back)
pole((0, -1.15, HIGH), (0, 1.15, HIGH), 0.06, wood, back)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); put(bpy.context.object, grass); back.append(bpy.context.object)
import random  # noqa: E402
R = random.Random(5)
for i in range(70):
    a = R.uniform(-16, 16)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=R.uniform(0.9, 1.7), location=(a, 11 + R.uniform(-1, 3), R.uniform(0.4, 1.6))); o = bpy.context.object
    d = o.modifiers.new("d", "DISPLACE"); x = bpy.data.textures.new("n", "CLOUDS"); x.noise_scale = 0.16; d.texture = x; d.strength = 0.45; bpy.ops.object.shade_smooth()
    put(o, hedge); back.append(o)
moving, hang = [], bpy.data.objects.new("hang", None); put(hang); hang.location = (0, 0, HIGH)
for y in (-0.27, 0.27):
    pole((0, y, HIGH), (0, y, HIGH - LONG), 0.020, rope, moving)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, HIGH - LONG)); o = bpy.context.object; o.scale = (0.30, 0.66, 0.06); b = o.modifiers.new("b", "BEVEL"); b.width = 0.02; put(o, seatw); moving.append(o)
bpy.context.view_layer.update()
for o in moving:
    o.parent = hang; o.matrix_parent_inverse = hang.matrix_world.inverted()
camera((0, -8.4, 1.75), (0, 0, 1.62), 50, 0.9, (0, 0, 1.6))
bpy.context.scene.camera.data.sensor_fit = "VERTICAL"; bpy.context.scene.camera.data.sensor_height = 24; bpy.context.scene.camera.data.lens = 24 * 8.4 / 3.9
for o in moving:
    o.hide_render = True
if not (OUT / "back.png").exists():
    print("back", round(shoot(str(OUT / "back.png")), 1), flush=True)
for o in moving:
    o.hide_render = False
for o in back:
    o.hide_render = True
s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"
for i in range(66):
    p = OUT / f"{i:02d}.png"
    if p.exists():
        continue
    hang.rotation_euler = (0, math.radians(-(2 * i - 65)), 0)
    print(i, round(shoot(str(p)), 1), flush=True)
