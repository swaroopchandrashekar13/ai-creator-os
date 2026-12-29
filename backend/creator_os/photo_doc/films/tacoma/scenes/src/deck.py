"""The deck of the bridge for the wind tunnel, cut through, on nothing.    python deck.py OUTDIR solid|slots SIZE SAMPLES

One picture for every two degrees from -36 to 36. The cut lies in the plane of the smoke: 14 metres are as wide as the picture, the middle of the deck is its
middle. solid is the bridge of 1940, slots the simplified one of 1950: the shapes are those of tunnel.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402

OUT, KIND, SIZE, SPP = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
B, D, T, LONG, FAR = 11.9, 2.44, 0.42, 34.0, 60.0
OUT.mkdir(parents=True, exist_ok=True)
s = reset(SIZE, SIZE, SPP, 0.25)
s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"
n = s.world.node_tree.nodes["Background"]; n.inputs[0].default_value, n.inputs[1].default_value = (0.30, 0.36, 0.42, 1), 0.55
light("SUN", (-14, -20, 24), (0, 0, 0), 3.4, (1.0, 0.92, 0.80), 0.06)
light("AREA", (6, -26, -10), (0, 0, 0), 900, (0.65, 0.80, 1.0), 9)
steel, cut = mat("steel", (0.20, 0.28, 0.25), 0.42, 0.25, bump=0.12, scale=2.2, rough_var=0.10), mat("cut", (0.62, 0.40, 0.16), 0.55, bump=0.2, scale=9.0)
road, walk, line = mat("road", (0.16, 0.16, 0.155), 0.85, bump=0.35, scale=9.0), mat("walk", (0.36, 0.35, 0.32), 0.85, bump=0.2, scale=6.0), mat("line", (0.80, 0.72, 0.42), 0.6)
turn = bpy.data.objects.new("turn", None); put(turn)


def box(x0, x1, z0, z1, m, y0=0.0, y1=LONG, face=None):
    """x is across the road, y away from us, z up."""
    v = [(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    f = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4) for i in range(4)]
    me = bpy.data.meshes.new("b"); me.from_pydata(v, [], f)
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new("b", me), m); o.parent = turn
    if face:
        o.data.materials.append(face); o.data.polygons[0].material_index = 1
    return o


h = T / 2
if KIND == "solid":
    box(-B / 2 + T, B / 2 - T, -h, h, road, face=cut)
    for q in (-1, 1):
        a, b = sorted((q * B / 2, q * (B / 2 - T)))
        box(a, b, -D / 2, D / 2, steel, face=cut)
        for z in (-D / 2, D / 2):
            box(min(a, b) - 0.10, max(a, b) + 0.10, z - 0.06, z + 0.06, steel, face=cut)
        for i in range(14):
            box(*sorted((q * (B / 2), q * (B / 2 + 0.14))), -D / 2 + 0.06, D / 2 - 0.06, steel, 1.2 + 2.4 * i, 1.35 + 2.4 * i)
else:
    for x, w in ((0, B * 0.03), (-B * 0.24, B * 0.13), (B * 0.24, B * 0.13)):
        box(x - w, x + w, -h, h, road, face=cut)
    for q in (-1, 1):
        a, b = sorted((q * B / 2, q * (B / 2 - T)))
        box(a, b, -h, h, steel, face=cut)
        for z in (-D / 2, D / 2):
            box(a, b, z - h, z + h, steel, face=cut)
        for i in range(7):     # the bars between them stand far apart along the bridge: the wind goes through
            box(a + 0.12, b - 0.12, -D / 2, D / 2, steel, 2.4 + 5.0 * i, 2.62 + 5.0 * i)
    for i in range(12):
        box(-B / 2, B / 2, -h - 0.10, -h, steel, 1.0 + 2.8 * i, 1.22 + 2.8 * i)
for q in (-1, 1):
    a, b = sorted((q * (B / 2 - T), q * (B / 2 - T - 1.5)))
    if KIND == "solid":
        box(a, b, h, h + 0.14, walk, 0.01)
for i in range(9):
    box(-0.07, 0.07, h + 0.005, h + 0.015, line, 0.6 + 4.0 * i, 2.8 + 4.0 * i)
UP = 15.0   # we look down on the road a little; the shift keeps the cut where the smoke is
cam = camera((0, -FAR, UP), (0, 0, UP), 50)
cam.data.sensor_width = 36.0; cam.data.lens = 36.0 * FAR / 14.0; cam.data.shift_y = -UP / 14.0
for i in range(-18, 19):
    p = OUT / f"{i + 18:02d}.png"
    if p.exists():
        continue
    turn.rotation_euler = (0, math.radians(-2.0 * i), 0)     # turning left counts as positive, as in tunnel.py
    print(i, round(shoot(str(p)), 1), flush=True)
