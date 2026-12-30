"""The dam cut open from the lake to the valley, as a model on a table.   python cut.py OUT W H SAMPLES VIEW,VIEW [--tall]

One unit is a metre, but the slopes are steeper than the real ones so that everything fits. From left to right: the lake, the tower with a gate on two chains, the bridge to it
that ends halfway, the dam with its core of clay, and the tunnel under it. Views: whole, gate, bridge."""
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
s = reset(W, H, SPP, 0.25)
s.cycles.transparent_max_bounces = 12
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.020, 0.027, 0.037, 1)
R = random.Random(4)
DEEP, LAKE, TOP = 62.0, 45.5, 51.0
TX, TW = -90.0, 5.2           # the tower: its middle, and half its width
HOLE = 7.0                    # the tunnel's radius


def layered(name, a, b, k=0.16, rough=0.9):
    """Earth in thin layers, as it was rolled."""
    m = mat(name, a, rough, bump=0.6, scale=0.55, detail=9)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    t, sep, w, r, x, add = (n.new(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeTexNoise", "ShaderNodeMath"))
    x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = 0.11, 8
    add.operation, w.operation = "MULTIPLY_ADD", "PINGPONG"
    w.inputs[1].default_value = 1.0
    add.inputs[1].default_value = k
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*b, 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.25, 0.75
    l.new(t.outputs["Object"], sep.inputs[0])
    l.new(t.outputs["Object"], x.inputs["Vector"])
    l.new(sep.outputs[2], add.inputs[0])
    l.new(x.outputs[0], add.inputs[2])
    l.new(add.outputs[0], w.inputs[0])
    l.new(w.outputs[0], r.inputs[0])
    l.new(r.outputs[0], p.inputs["Base Color"])
    return m


shell, clay = layered("shell", (0.30, 0.150, 0.075), (0.44, 0.255, 0.135)), layered("clay", (0.115, 0.052, 0.030), (0.165, 0.080, 0.045), 0.22)
rock, stone = mat("rock", (0.105, 0.105, 0.110), 0.9, bump=0.9, scale=0.22, detail=10), mat("stone", (0.40, 0.385, 0.35), 0.85, bump=0.7, scale=0.9, rough_var=0.1)
conc, steel, chain = mat("concrete", (0.46, 0.455, 0.44), 0.85, bump=0.35, scale=0.8), mat("steel", (0.30, 0.085, 0.045), 0.55, 0.35, bump=0.3, scale=1.4, rough_var=0.2), mat("chain", (0.32, 0.31, 0.30), 0.35, 0.95)
bar, table, wood = mat("bar", (0.26, 0.11, 0.05), 0.7, 0.4), mat("table", (0.030, 0.026, 0.024), 0.42), mat("wood", (0.40, 0.26, 0.14), 0.8, bump=0.4, scale=2.0)


def solid(x0, y0, z0, x1, y1, z1, m, bevel=0.0):
    o = extrude("box", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y1 - y0, m, bevel)
    o.location.y = (y0 + y1) / 2
    return o


def body(name, poly, m, back=DEEP):
    o = extrude(name, poly, back, m)
    o.location.y = back / 2
    return o


def drill(o):
    """Room for the tunnel, in whatever it runs through."""
    n = 40
    p = [((HOLE + 1.9) * math.cos(math.pi * i / n), (HOLE + 1.9) * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-(HOLE + 1.9), -0.4), (HOLE + 1.9, -0.4)]
    v = [(x, y, z) for x in (-200, 200) for y, z in p]
    k = len(p)
    me = bpy.data.meshes.new("cutter")
    me.from_pydata(v, [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)])
    import bmesh
    q = bmesh.new()
    q.from_mesh(me)
    bmesh.ops.recalc_face_normals(q, faces=q.faces)
    q.to_mesh(me)
    q.free()
    c = put(bpy.data.objects.new("cutter", me))
    c.hide_render = True
    b = o.modifiers.new("hole", "BOOLEAN")
    b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"


# the ground, the dam and its core
body("rock", [(-128, -20), (118, -20), (118, 0), (-128, 0)], rock)
left = [(-74, 0), (-13, 0), (-3.4, 49), (-3.4, TOP), (-5, TOP)]
right = [(13, 0), (74, 0), (5, TOP), (3.4, TOP), (3.4, 49)]
for name, p, m in (("up", left, shell), ("down", right, shell), ("core", [(-13, 0), (13, 0), (3.4, 49), (3.4, TOP), (-3.4, TOP), (-3.4, 49)], clay)):
    drill(body(name, p, m))
# stones on the lake's side
for _ in range(620):
    u = R.random()
    x, z = -74 + 69 * u, TOP * u
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=R.uniform(0.5, 1.15), location=(x - 0.4, R.uniform(0.6, DEEP), z + 0.2))
    o = bpy.context.object
    o.scale, o.rotation_euler = (1, R.uniform(0.7, 1.2), 0.7), (R.random() * 3, R.random() * 3, 0)
    o.data.materials.append(rock)
# the tunnel's lining: half a ring of stones, one row after the other
n, long = 11, 3.4
for i in range(int(161 / long)):
    x0 = -84.6 + i * long
    for j in range(n // 2 + 1):
        a0, a1 = math.pi * (j + (0.5 if i % 2 else 0)) / n, math.pi * (j + 1 + (0.5 if i % 2 else 0)) / n
        a0, a1 = min(a0, math.pi / 2), min(a1, math.pi / 2)
        if a1 - a0 < 0.02:
            continue
        q = [((HOLE + t) * math.cos(a), (HOLE + t) * math.sin(a)) for t, a in ((0, a0), (0, (a0 + a1) / 2), (0, a1), (1.9, a1), (1.9, (a0 + a1) / 2), (1.9, a0))]
        v = [(x, y, z) for x in (x0 + 0.07, x0 + long - 0.07) for y, z in q]
        k = len(q)
        me = bpy.data.meshes.new("stone")
        me.from_pydata(v, [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(b, b + k, (b + 1) % k + k, (b + 1) % k) for b in range(k)])
        o = put(bpy.data.objects.new("stone", me), stone)
        d = o.modifiers.new("b", "BEVEL")
        d.width, d.segments = 0.12, 2
# the tower, open towards us
wall = 1.3
solid(TX - TW, 0, -0.5, TX - TW + wall, 10.5, 59, conc, 0.05).name = "tower left"
solid(TX + TW - wall, 0, HOLE + 1.9, TX + TW, 10.5, 59, conc, 0.05)
solid(TX - TW, 9.2, -0.5, TX + TW, 10.5, 59, conc, 0.05)
solid(TX - TW - 0.5, 0, 57.4, TX - 1.7, 11, 58.6, conc, 0.05)
solid(TX + 1.7, 0, 57.4, TX + TW + 0.5, 11, 58.6, conc, 0.05)
drill_wall = solid(TX - TW - 0.02, 1.2, 0.0, TX - TW + wall + 0.02, 8.0, 0.02, conc)
# the gate in it: a plate with ribs, hung on two chains from a beam of wood
GX, LOW, TALL = TX + 1.6, 3.3, 8.4
solid(GX - 0.35, 0.05, LOW, GX + 0.35, 8.9, LOW + TALL, steel, 0.06)
for z in (0.6, 2.4, 4.2, 6.0, 7.8):
    solid(GX - 0.85, 0.05, LOW + z - 0.16, GX - 0.30, 8.9, LOW + z + 0.16, steel, 0.04)
solid(TX - 3.6, 1.2, 58.6, TX + 3.6, 2.2, 59.6, wood, 0.05)
solid(TX - 3.6, 6.4, 58.6, TX + 3.6, 7.4, 59.6, wood, 0.05)


def link(x, y, z, turn, r=0.36, t=0.085, tall=1.75):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=18, minor_segments=8, location=(x, y, z), rotation=(math.pi / 2, 0, turn))
    o = bpy.context.object
    o.scale = (1, tall, 1)
    o.data.materials.append(chain)
    bpy.ops.object.shade_smooth()


for y in (1.7, 6.9):
    z, k = LOW + TALL + 0.35, 0
    while z < 59.4:
        link(GX, y, z, (k % 2) * math.pi / 2)
        z += 1.02
        k += 1
# the bridge: finished from the dam to its second pillar, and then nothing
END = -45.0
for x in (-24.0, -43.5):
    solid(x - 1.1, 3.0, TOP * (x + 74) / 69 - 3, x + 1.1, 6.0, TOP - 1.6, conc, 0.08)
solid(END, 1.6, TOP - 1.6, -4.6, 7.4, TOP - 0.2, conc, 0.08)
for y in (1.8, 7.2):
    for i in range(int((-6 - END) / 3) + 1):
        solid(END + 0.4 + 3 * i, y - 0.12, TOP - 0.2, END + 0.64 + 3 * i, y + 0.12, TOP + 1.2, conc)
    solid(END + 0.4, y - 0.10, TOP + 1.05, -5.5, y + 0.10, TOP + 1.25, conc)
for y in np.linspace(2.0, 7.0, 9):
    for z in (TOP - 1.35, TOP - 0.45):
        o = solid(END - R.uniform(1.5, 3.0), y - 0.07, z - 0.07, END + 0.2, y + 0.07, z + 0.07, bar)
        o.rotation_euler.y = R.uniform(-0.04, 0.04)
for x in (-63.5,):                                   # the next pillar stands there without its bridge
    solid(x - 1.1, 3.0, 4, x + 1.1, 6.0, TOP - 9.0, conc, 0.08)
    for a in (-0.7, 0.0, 0.7):
        for y in (3.4, 4.5, 5.6):
            solid(x + a - 0.07, y - 0.07, TOP - 9.2, x + a + 0.07, y + 0.07, TOP - 6.6 + R.uniform(-0.4, 0.4), bar)
# the lake: a pane of blue where it is cut, and its surface
pane = bpy.data.materials.new("pane")
pane.use_nodes = True
q, l = pane.node_tree.nodes, pane.node_tree.links
q.clear()
o_, mx, tr, df = (q.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission"))
tr.inputs[0].default_value = (0.62, 0.80, 0.90, 1)
df.inputs[0].default_value, df.inputs[1].default_value = (0.030, 0.110, 0.175, 1), 0.62
mx.inputs[0].default_value = 0.50
l.new(tr.outputs[0], mx.inputs[1])
l.new(df.outputs[0], mx.inputs[2])
l.new(mx.outputs[0], o_.inputs[0])
edge = -74 + 69 * LAKE / TOP
me = bpy.data.meshes.new("pane")
me.from_pydata([(-128, -0.05, 0), (-74, -0.05, 0), (edge, -0.05, LAKE), (-128, -0.05, LAKE)], [], [(0, 1, 2, 3)])
o = put(bpy.data.objects.new("pane", me), pane)
o.visible_shadow = False
top = mat("lake", (0.012, 0.060, 0.095), 0.10, bump=0.5, scale=0.35, detail=5)
me = bpy.data.meshes.new("lake")
me.from_pydata([(-128, -0.05, LAKE), (edge, -0.05, LAKE), (edge, DEEP, LAKE), (-128, DEEP, LAKE)], [], [(0, 1, 2, 3)])
o = put(bpy.data.objects.new("lake", me), top)
o.visible_shadow = False
solid(-140, -40, -24, 130, DEEP + 60, -20, table)
solid(-1200, 240, -60, 1200, 242, 500, mat("wall", (0.030, 0.036, 0.046), 0.95))

light("AREA", (-60, -150, 150), (-20, 10, 20), 330000, (1.0, 0.93, 0.84), 70)
light("AREA", (150, -90, 70), (20, 10, 20), 90000, (0.62, 0.78, 1.0), 60)
light("AREA", (-60, 190, 130), (-20, 10, 40), 150000, (0.75, 0.86, 1.0), 80)
light("AREA", (TX, -36, 26), (TX, 6, 14), 5200, (1.0, 0.90, 0.78), 12)
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
OUT.mkdir(parents=True, exist_ok=True)
CAM = {"whole": ((2, -250, 70), (-7, 10, 21.0), 41), "gate": ((TX - 13, -46, 18.5), (TX + 9.5, 3, 9.8), 38), "bridge": ((TX - 26, -44, 84), (-62, 8, 45.5), 34),
       "wholetall": ((-40, -330, 92), (-44, 10, 24.0), 44), "gatetall": ((TX - 9, -52, 19), (TX + 3.0, 3, 13.5), 40)}
SPOTS = {"tunnel": (-8, -0.05, 4.2), "tunnel_end": (44, -0.05, 4.2), "gate": (GX, 0.05, LOW + 4), "gate_low": (GX, 0.05, LOW), "gate_top": (GX, 0.05, LOW + TALL), "chain": (GX, 1.7, 30), "tower": (TX, 1, 60), "crest": (0, -0.05, TOP),
         "lake": (-104, -0.05, LAKE), "bridge_end": (END, 4.5, TOP - 0.6), "bridge": (-24, 4.5, TOP - 0.6), "tower_door": (TX + TW, 4.5, TOP - 0.6), "core": (0, -0.05, 26), "pillar": (-63.5, 4.5, TOP - 9)}
for v in VIEWS:
    c = camera(*CAM[v])
    bpy.context.view_layer.update()
    at = {n: world_to_camera_view(s, c, Vector(q)) for n, q in SPOTS.items()}
    note(f"cut_{v}", {n: [round(q.x, 4), round(1 - q.y, 4)] for n, q in at.items()})
    print(v, round(shoot(str(OUT / f"cut_{v}.jpg"))), "s", flush=True)
