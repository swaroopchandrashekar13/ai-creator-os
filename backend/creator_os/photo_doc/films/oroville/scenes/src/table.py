"""The table of the meeting, from above, at night: a conference telephone, two pens, a cup.    python table.py OUT.png W H SAMPLES
Nobody is on it, because no photograph of that room exists and nobody's place at the table is on record."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import extrude, light, mat, put, reset, shoot  # noqa: E402

OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
s = reset(W, H, SPP, 0.1)
WIDE = 2.40  # metres across the picture

# the table: dark laminate with a grain that is hardly there
m = bpy.data.materials.new("table")
m.use_nodes = True
n, l = m.node_tree.nodes, m.node_tree.links
p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
t, mp, a, b, mx, r, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeBump"))
mp.inputs["Scale"].default_value = (0.7, 15, 1)
l.new(t.outputs["Object"], mp.inputs[0])
for q, z, d in ((a, 1.7, 9), (b, 9.0, 8)):
    q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Distortion"].default_value = z, d, 0.9
    l.new(mp.outputs[0], q.inputs["Vector"])
mx.operation, mx.inputs[1].default_value = "MULTIPLY_ADD", 0.5
l.new(b.outputs[0], mx.inputs[0])
l.new(a.outputs[0], mx.inputs[2])
e = r.color_ramp.elements
e[0].position, e[0].color, e[1].position, e[1].color = 0.50, (0.022, 0.026, 0.032, 1), 1.0, (0.085, 0.090, 0.098, 1)
l.new(mx.outputs[0], r.inputs[0])
l.new(r.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.42
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.10, 0.002
l.new(mx.outputs[0], bp.inputs["Height"])
l.new(bp.outputs[0], p.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=1)
o = bpy.context.object
o.scale = (WIDE + 1.4, WIDE * H / W + 1.4, 1)
o.data.materials.append(m)

black, rubber, steel = mat("black", (0.012, 0.013, 0.015), 0.32, bump=0.03, scale=900), mat("rubber", (0.02, 0.021, 0.024), 0.75), mat("steel", (0.55, 0.56, 0.58), 0.25, 1.0)
screen, green = mat("screen", (0.02, 0.05, 0.06), 0.3, emit=(0.25, 0.75, 0.80), strength=0.9), mat("green", (0.0, 0.1, 0.0), 0.3, emit=(0.10, 1.0, 0.25), strength=9.0)


def flat(poly, z0, z1, m, at, bevel=0.0, turn=0.0):
    """A shape seen from above, z0 to z1 high."""
    o = extrude("f", [(x, y) for x, y in poly], z1 - z0, m, bevel)
    o.rotation_euler = (math.radians(-90), 0, 0)
    e = bpy.data.objects.new("e", None)
    s.collection.objects.link(e)
    o.parent = e
    e.location, e.rotation_euler = (*at, (z0 + z1) / 2), (0, 0, turn)
    return o


def box(x, y, w, h, z0, z1, m, at, bevel=0.002, turn=0.0):
    return flat([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], z0, z1, m, at, bevel, turn)


# the telephone: three arms, a round loudspeaker, a small screen and its keys
AT = (0.0, WIDE * H / W / 2 - 0.245)
q = np.linspace(0, 2 * math.pi, 160, endpoint=False)
R = 0.112 * (1 + 0.40 * np.cos(3 * (q + math.pi / 2)) ** 1 + 0.10 * np.cos(6 * (q + math.pi / 2)))
flat([(float(k * math.cos(z)), float(k * math.sin(z))) for k, z in zip(R, q)], 0.0, 0.034, black, AT, 0.010)
flat([(0.058 * math.cos(z), 0.030 + 0.058 * math.sin(z)) for z in q[::2]], 0.034, 0.040, rubber, AT, 0.002)
for ring in range(1, 6):
    for k in range(ring * 6):
        z = 2 * math.pi * k / (ring * 6)
        flat([(0.0032 * math.cos(j) + ring * 0.0095 * math.cos(z), 0.030 + 0.0032 * math.sin(j) + ring * 0.0095 * math.sin(z)) for j in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.0395, 0.0404, black, AT)
box(0, -0.046, 0.066, 0.022, 0.034, 0.037, screen, AT)
for j in range(4):
    for k in range(3):
        box(-0.020 + 0.020 * k, -0.072 - 0.0135 * j, 0.015, 0.0092, 0.034, 0.0385, rubber, AT, 0.001)
for k in range(3):
    z = math.pi / 2 + 2 * math.pi * k / 3 + math.pi
    flat([(0.128 * math.cos(z) + 0.0035 * math.cos(j), 0.128 * math.sin(z) + 0.0035 * math.sin(j)) for j in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.030, 0.0362, green, AT)
c = bpy.data.curves.new("wire", "CURVE")
c.dimensions, c.bevel_depth = "3D", 0.0026
z = c.splines.new("BEZIER")
z.bezier_points.add(2)
for b_, (x, y) in zip(z.bezier_points, ((0.0, AT[1] + 0.05), (0.05, AT[1] + 0.17), (0.02, AT[1] + 0.50))):
    b_.co, b_.handle_left_type, b_.handle_right_type = (x, y, 0.004), "AUTO", "AUTO"
put(bpy.data.objects.new("wire", c), rubber)

for x, y, turn, m_ in ((-0.86, 0.47, 0.5, steel), (0.62, 0.52, -0.9, black)):  # two pens
    box(0, 0, 0.135, 0.0085, 0.0, 0.0085, m_, (x, y), 0.004, turn)
    box(0.074, 0, 0.012, 0.0045, 0.002, 0.0065, steel, (x, y), 0.002, turn)
cup, coffee = mat("cup", (0.62, 0.60, 0.56), 0.6), mat("coffee", (0.018, 0.008, 0.004), 0.08)
for r0, r1, z0, z1, m_ in ((0.036, 0.036, 0.0, 0.085, cup), (0.0325, 0.0325, 0.0855, 0.0860, coffee)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r0, depth=z1 - z0, vertices=72, location=(1.02, 0.45, (z0 + z1) / 2))
    bpy.context.object.data.materials.append(m_)
bpy.ops.mesh.primitive_torus_add(location=(1.02, 0.45, 0.086), major_radius=0.0355, minor_radius=0.0026, major_segments=72)
bpy.context.object.data.materials.append(cup)

light("AREA", (-0.5, 0.3, 1.9), (0, 0, 0), 26, (1.0, 0.93, 0.82), 0.9, 0.35)
light("AREA", (1.9, -0.6, 1.6), (0.3, 0, 0), 9, (0.70, 0.82, 1.0), 0.8)
d = bpy.data.cameras.new("c")
d.type, d.ortho_scale = "ORTHO", WIDE
o = put(bpy.data.objects.new("c", d))
o.location, s.camera = (0, 0, 4), o
print(round(shoot(OUT)), "s")
