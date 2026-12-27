"""The desk in the radio room, from above, by the light of one lamp.    python desk.py OUT.png W H SAMPLES
A key, a pair of headphones, a pencil and a ship's watch in its box. The watch has no hands and no figures: the film draws them, so that it can
show the time of every message. The room is not a copy of the Titanic's. No good photograph of that desk is free to use, and the film says so."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import light, mat, put, reset, shoot  # noqa: E402

OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
s = reset(W, H, SPP, 0.15)
WIDE = 1.50  # metres across the picture
TOP = WIDE * H / W / 2


def wood(name, dark, bright, across=11.0, k=0.0, rough=0.38):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    t, mp, a, b, fine, mx, my, r, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (0.8, across, 1), (k, k * 2.3, 0)
    l.new(t.outputs["Object"], mp.inputs[0])
    for q, z, d, w in ((a, 1.6, 9, 1.5), (b, 7.5, 8, 0.8), (fine, 34.0, 4, 0.2)):
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Distortion"].default_value = z, d, w
        l.new(mp.outputs[0], q.inputs["Vector"])
    mx.operation = my.operation = "MULTIPLY_ADD"
    mx.inputs[1].default_value, my.inputs[1].default_value = 0.40, 0.22
    l.new(b.outputs[0], mx.inputs[0])
    l.new(a.outputs[0], mx.inputs[2])
    l.new(fine.outputs[0], my.inputs[0])
    l.new(mx.outputs[0], my.inputs[2])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.62, (*dark, 1), 1.02, (*bright, 1)
    l.new(my.outputs[0], r.inputs[0])
    l.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.16, 0.0012
    l.new(my.outputs[0], bp.inputs["Height"])
    l.new(bp.outputs[0], p.inputs["Normal"])
    return m


def box(x, y, z0, w, d, h, m, bevel=0.002, turn=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z0 + h / 2))
    o = bpy.context.object
    o.scale, o.rotation_euler = (w, d, h), (0, 0, turn)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        q = o.modifiers.new("b", "BEVEL")
        q.width, q.segments = bevel, 4
    o.data.materials.append(m)
    o.parent = parent
    return o


def lathe(prof, m, at, turn=None, n=120, parent=None):
    """A profile (radius, height) turned around z."""
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h) for r, h in prof for i in range(n)]
    f = [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("l")
    me.from_pydata(v, [], f)
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    o = put(bpy.data.objects.new("l", me), m)
    o.location = at
    if turn:
        o.rotation_euler = turn
    o.parent = parent
    return o


def wire(points, r, m, parent=None):
    c = bpy.data.curves.new("w", "CURVE")
    c.dimensions, c.bevel_depth, c.resolution_u = "3D", r, 24
    z = c.splines.new("BEZIER")
    z.bezier_points.add(len(points) - 1)
    for b, q in zip(z.bezier_points, points):
        b.co, b.handle_left_type, b.handle_right_type = q, "AUTO", "AUTO"
    o = put(bpy.data.objects.new("w", c), m)
    o.parent = parent
    return o


def group(x, y, turn):
    e = bpy.data.objects.new("e", None)
    s.collection.objects.link(e)
    e.location, e.rotation_euler = (x, y, 0), (0, 0, turn)
    return e


desk = wood("desk", (0.036, 0.0145, 0.008), (0.178, 0.079, 0.040))
for k in range(4):  # four boards
    d = 2 * (TOP + 0.10) / 4
    box(0, -TOP - 0.10 + d * (k + 0.5), -0.03, WIDE + 0.6, d - 0.0012, 0.03, desk if k % 2 else wood(f"d{k}", (0.033, 0.0132, 0.0072), (0.162, 0.071, 0.036), k=3.1 * k), 0.0014)
brass, steel = mat("brass", (0.72, 0.48, 0.19), 0.40, 1.0, bump=0.01, scale=300), mat("steel", (0.50, 0.50, 0.50), 0.28, 1.0)
black, dull = mat("black", (0.012, 0.011, 0.011), 0.24), mat("dull", (0.020, 0.018, 0.017), 0.65)
cloth, green = mat("cloth", (0.035, 0.022, 0.013), 0.95, bump=0.4, scale=900), mat("green", (0.018, 0.040, 0.026), 0.9, bump=0.2, scale=700)

# the key, top right: a brass lever on a dark base, with a flat black knob
g = group(0.545, TOP - 0.105, math.radians(-7))
box(0, 0, 0, 0.215, 0.108, 0.020, wood("base", (0.020, 0.008, 0.005), (0.070, 0.028, 0.014), 14, 2.0, 0.25), 0.004, parent=g)
box(0.012, 0, 0.020, 0.155, 0.060, 0.004, brass, 0.002, parent=g)
box(-0.006, 0, 0.044, 0.182, 0.0135, 0.009, brass, 0.0025, parent=g)
for y in (-0.021, 0.021):
    lathe([(0, 0.022), (0.0085, 0.022), (0.0085, 0.056), (0.0055, 0.060), (0, 0.060)], brass, (0.026, y, 0), parent=g)
box(0.026, 0, 0.046, 0.007, 0.052, 0.007, steel, 0.002, parent=g)
lathe([(0, 0.052), (0.010, 0.052), (0.011, 0.058), (0.0245, 0.061), (0.0262, 0.066), (0.0235, 0.071), (0.010, 0.0735), (0, 0.0738)], black, (-0.080, 0, 0), parent=g)
for x in (0.064, -0.036):
    lathe([(0, 0.020), (0.0068, 0.020), (0.0068, 0.062), (0.0105, 0.063), (0.0105, 0.069), (0, 0.069)], brass, (x, 0, 0), parent=g)
for x, y in ((0.090, -0.036), (0.090, 0.036), (0.058, 0.041)):
    lathe([(0, 0.020), (0.0085, 0.020), (0.0085, 0.030), (0.0045, 0.031), (0.0045, 0.037), (0.0095, 0.038), (0.0095, 0.046), (0, 0.047)], brass, (x, y, 0), parent=g)
wire([(0.090, 0.036, 0.034), (0.115, 0.050, 0.020), (0.135, 0.100, 0.004), (0.120, 0.250, 0.004)], 0.0019, cloth, g)
wire([(0.090, -0.036, 0.034), (0.122, -0.030, 0.016), (0.155, 0.040, 0.004), (0.150, 0.250, 0.004)], 0.0019, cloth, g)

# the headphones, top left, lying on their side
g = group(-0.530, TOP - 0.118, math.radians(8))
for x in (-0.088, 0.088):
    lathe([(0, 0.000), (0.031, 0.000), (0.0335, 0.003), (0.0335, 0.019), (0.0310, 0.021), (0.0310, 0.024), (0.0285, 0.030), (0.0120, 0.0265), (0.0060, 0.0255), (0.0058, 0.022), (0, 0.022)], black, (x, -0.022, 0), parent=g)
    lathe([(0.0338, 0.004), (0.0352, 0.005), (0.0352, 0.016), (0.0338, 0.017)], steel, (x, -0.022, 0), parent=g)
    wire([(x, 0.013, 0.012), (x * 1.02, 0.030, 0.014), (x * 0.985, 0.052, 0.014)], 0.0022, steel, g)
for r, y in ((0.0032, 0.0), (0.0032, 0.0085)):
    wire([(-0.0875, 0.045 + y, 0.013), (-0.066, 0.092 + y, 0.013), (0.0, 0.117 + y, 0.013), (0.066, 0.092 + y, 0.013), (0.0875, 0.045 + y, 0.013)], r, dull, g)
wire([(-0.088, -0.054, 0.010), (-0.080, -0.082, 0.004), (0.000, -0.098, 0.004), (0.075, -0.080, 0.004), (0.088, -0.054, 0.010)], 0.0021, cloth, g)
wire([(0.000, -0.098, 0.004), (0.090, -0.110, 0.004), (0.180, -0.040, 0.004), (0.155, 0.070, 0.004), (0.200, 0.260, 0.004)], 0.0026, cloth, g)

# the watch in its box, top middle
g = group(0.0, TOP - 0.112, 0.0)
case = wood("case", (0.045, 0.016, 0.007), (0.190, 0.075, 0.030), 9, 5.0, 0.22)
box(0, 0, 0, 0.196, 0.196, 0.030, case, 0.004, parent=g)
box(0, 0, 0.0285, 0.172, 0.172, 0.0022, green, 0.001, parent=g)
lathe([(0, 0.030), (0.0790, 0.030), (0.0790, 0.036), (0.0760, 0.041), (0.0715, 0.043), (0.0690, 0.0405), (0.0685, 0.0385)], brass, (0, 0, 0), n=200, parent=g)
lathe([(0.0688, 0.0385), (0, 0.0385)], mat("enamel", (0.80, 0.77, 0.69), 0.30), (0, 0, 0), n=200, parent=g)

# a pencil
g = group(-0.262, TOP - 0.150, math.radians(63))
lathe([(0, -0.082), (0.0038, -0.082), (0.0038, 0.062), (0.0010, 0.080), (0, 0.083)], mat("paint", (0.22, 0.030, 0.018), 0.35), (0, 0, 0.0039), (0, math.radians(90), 0), 6, parent=g)

light("AREA", (-0.42, 0.62, 1.05), (0.0, 0.02, 0), 21, (1.0, 0.76, 0.48), 0.26)
light("AREA", (0.9, -0.9, 1.5), (0.1, 0, 0), 5.5, (0.62, 0.76, 1.0), 1.1)
light("AREA", (0.70, 0.30, 0.75), (0.55, 0.33, 0), 5.0, (1.0, 0.84, 0.62), 0.45)  # so that the brass of the key shines
light("AREA", (0.10, 0.95, 0.55), (0.1, 0.25, 0), 3.0, (1.0, 0.85, 0.65), 0.7)
d = bpy.data.cameras.new("c")
d.type, d.ortho_scale = "ORTHO", WIDE
o = put(bpy.data.objects.new("c", d))
o.location, s.camera = (0, 0, 3), o
print(round(shoot(OUT)), "s")
