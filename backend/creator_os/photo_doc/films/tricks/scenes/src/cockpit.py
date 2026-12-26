"""The instrument panel of the Flight 401 test, at night. Nobody is shown. Two pictures come out of it, both in linear light, so that
the nose-wheel light can be switched on in the edit by adding one to the other: `base` (everything but that lamp) and `nose` (that lamp
alone, with the light it throws on the panel). The pointer of the altimeter and its digits are left out; they move, so they are drawn in
the edit. `marks.json` says where the dials are in the picture.
python cockpit.py tall|wide base|nose OUT.exr W H SAMPLES"""
import json, math, os, sys

import bpy, bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
VIEW, PASS, OUT, W, H, SPP = A[0], A[1], A[2], int(A[3]), int(A[4]), int(A[5])
HERE = os.path.dirname(os.path.abspath(__file__))
NOSE = PASS == "nose"

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
c = S.cycles
c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", SPP, True, 0.02
c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 8, 3, 4, 6
c.caustics_reflective = c.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.image_settings.file_format = "OPEN_EXR"
S.render.image_settings.color_depth = "16"
S.view_settings.view_transform = "Raw"
w_ = bpy.data.worlds.new("w"); S.world = w_; w_.use_nodes = True
w_.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)


def mat(name, col, rough=0.5, metal=0.0, emit=None, power=0.0, bump=0.0, scale=300.0, trans=0.0, ior=1.45, coat=0.0, wear=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = trans, ior
    p.inputs["Coat Weight"].default_value, p.inputs["Specular IOR Level"].default_value = coat, spec
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = power
    if bump:
        t, x, b = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = scale, 5
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.0012
        l.new(t.outputs["Object"], x.inputs["Vector"]); l.new(x.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    if wear:  # bare metal where hands and tools have rubbed the edges
        g, x, r, k = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeMath")
        x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = 26, 9
        k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = 0.16; l.new(x.outputs[0], k.inputs[0]); l.new(g.outputs["Pointiness"], k.inputs[2])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.625 - wear, 0.655 - wear
        l.new(k.outputs[0], r.inputs[0])
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (0.42, 0.40, 0.37, 1)
        l.new(r.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def put(o, m=None):
    S.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o


def box(at, size, m, bevel=0.002, rot=(0, 0, 0), seg=3):
    me = bpy.data.meshes.new("b"); b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    bmesh.ops.scale(b, vec=size, verts=b.verts); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new("b", me), m); o.location = at; o.rotation_euler = rot
    if bevel: d = o.modifiers.new("b", "BEVEL"); d.width, d.segments, d.limit_method = bevel, seg, "ANGLE"
    return o


def lathe(prof, m, at, n=96, smooth=True):
    """A turned part: `prof` is (radius, height towards the viewer). The panel is the x-z plane and the viewer sits at minus y."""
    v = [(r * math.cos(2 * math.pi * i / n), -h, r * math.sin(2 * math.pi * i / n)) for r, h in prof for i in range(n)]
    f = [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("l"); me.from_pydata(v, [], f); me.update()
    for p in me.polygons: p.use_smooth = smooth
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new("l", me), m); o.location = at
    if smooth: d = o.modifiers.new("e", "EDGE_SPLIT"); d.split_angle = math.radians(35)
    return o


def words(s, at, size, m, align="CENTER", font="b"):
    cu = bpy.data.curves.new("t", "FONT"); cu.body, cu.size, cu.align_x, cu.align_y = s, size, align, "CENTER"; cu.extrude = 0.0002; cu.space_character = 1.12
    cu.font = bpy.data.fonts.load(FONTS[font], check_existing=True)
    o = put(bpy.data.objects.new("t", cu)); o.data.materials.append(m); o.location = at; o.rotation_euler = (math.radians(90), 0, 0); return o


def light(kind, at, target, energy, col=(1, 1, 1), size=0.1):
    d = bpy.data.lights.new("l", kind); d.energy, d.color = energy, col
    if kind == "AREA": d.shape, d.size = "SQUARE", size
    else: d.shadow_soft_size = size
    o = put(bpy.data.objects.new("l", d)); o.location = at; o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); return o


FONTS = {"b": os.path.join(HERE, "fonts", "panel.ttf")}
G = 0.0 if NOSE else 1.0  # every other source of light is off in the pass for the one lamp

paint = mat("paint", (0.060, 0.064, 0.068), 0.46, bump=0.22, scale=900, wear=0.06)
plate = mat("plate", (0.024, 0.025, 0.027), 0.42, bump=0.12, scale=1100, wear=0.045)
black = mat("black", (0.008, 0.008, 0.009), 0.34)
rim = mat("rim", (0.018, 0.018, 0.019), 0.30, wear=0.03)
steel = mat("steel", (0.34, 0.33, 0.31), 0.34, 1.0)
leather = mat("leather", (0.010, 0.010, 0.011), 0.62, bump=0.8, scale=420)
lit = mat("lit", (0.6, 0.6, 0.58), 0.6, emit=(1.0, 0.93, 0.80), power=1.5 * G)
glass = mat("glass", (1, 1, 1), 0.015, trans=1.0, ior=1.10, spec=0.4)
lens_g = mat("lens", (0.10, 0.62, 0.22), 0.10, trans=0.90, ior=1.30)
cup = mat("cup", (0.05, 0.16, 0.07), 0.35)

MARKS = {}


def screw(x, z, r=0.0036, a=0.5, y=0.0):
    lathe([(0.0, 0.0010), (r * 0.80, 0.0012), (r, 0.0004), (r, -0.001)], steel, (x, y, z), 32)
    box((x, y - 0.0011, z), (r * 1.7, 0.0007, r * 0.26), black, 0, (0, a, 0))


def dial(name, x, z, r, face, power=1.0):
    """A round instrument: a deep black ring, the face lit from its own edge, and a glass over it."""
    lathe([(r * 0.985, 0.0012), (r * 0.990, 0.0062), (r * 1.03, 0.0100), (r * 1.10, 0.0104), (r * 1.135, 0.0085), (r * 1.15, 0.0)], rim, (x, 0, z), 128)
    img = bpy.data.images.load(os.path.join(HERE, "faces", face))
    m = bpy.data.materials.new(face); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Cubic"
    l.new(t.outputs[0], p.inputs["Base Color"]); l.new(t.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.92 * power * G
    p.inputs["Roughness"].default_value = 0.75
    me = bpy.data.meshes.new("face"); y = -0.0022; k = 96  # a disc, not a square: the corners would stick out behind the ring
    ring = [(r * 0.985 * math.cos(2 * math.pi * i / k), y, r * 0.985 * math.sin(2 * math.pi * i / k)) for i in range(k)]
    me.from_pydata(ring, [], [tuple(range(k))]); uv = me.uv_layers.new()
    for q, v_ in zip(uv.data, ring): q.uv = (0.5 + v_[0] / (2 * r), 0.5 + v_[2] / (2 * r))
    o = put(bpy.data.objects.new("face", me), m); o.location = (x, 0, z)
    lathe([(0.0, 0.0070), (r * 0.985, 0.0064)], glass, (x, 0, z), 96)
    MARKS[name] = [(x - r, y, z + r), (x + r, y, z + r), (x + r, y, z - r), (x - r, y, z - r)]


def lamp(name, x, z, r, on):
    """A jewel lamp: a turned metal ring, a green glass cap, and the bulb behind it."""
    lathe([(r * 1.02, -0.002), (r * 1.02, 0.0070), (r * 1.10, 0.0098), (r * 1.26, 0.0098), (r * 1.36, 0.0062), (r * 1.40, 0.0)], steel, (x, 0, z), 96)
    lathe([(0.0, -0.0006), (r, -0.0004), (r * 1.02, 0.005)], cup, (x, 0, z), 64)
    k = [(r * math.sin(a), 0.0046 + r * 0.46 * math.cos(a)) for a in [math.pi / 2 * i / 14 for i in range(15)]]
    lathe(k + [(r, 0.0010), (0.0, 0.0010)], lens_g, (x, 0, z), 96)
    if on:
        glow = mat("on" + name, (0, 0, 0), 1, emit=(0.10, 1.0, 0.26), power=30 if NOSE else 11)
        lathe([(0.0, 0.0034), (r * 0.50, 0.0026), (r * 0.62, 0.0008)], glow, (x, 0, z), 48)
        light("POINT", (x, -0.024, z), (x, 0, z), 0.055 if NOSE else 0.013, (0.14, 1.0, 0.32), 0.008)
    MARKS[name] = [(x, -0.012, z)]


def panel(cx, cz, wd, hg, m, depth=0.012, y=0.0, bevel=0.003):
    box((cx, y + depth / 2, cz), (wd, depth, hg), m, bevel)


# ---------------------------------------------------------------- the layout, in metres on the panel
tall = VIEW in ("tall", "talt", "tlamp")  # the upright layout, and two close looks at it: the altimeter and the lamp
if tall:
    X0, X1, Z0, Z1 = -0.30, 0.30, -0.52, 0.215
    L = dict(nose=(0.062, 0.128), left=(0.014, 0.052), right=(0.110, 0.052), alt=(-0.082, -0.108, 0.070), air=(-0.108, 0.085, 0.052), clock=(0.092, -0.100, 0.046), att=(-0.02, -0.295, 0.075), hdg=(0.145, -0.262, 0.052))
else:
    X0, X1, Z0, Z1 = -0.62, 0.62, -0.30, 0.150
    L = dict(nose=(0.150, 0.082), left=(0.102, 0.006), right=(0.198, 0.006), alt=(-0.152, -0.062, 0.070), air=(-0.335, 0.030, 0.060), clock=(0.322, -0.040, 0.050), att=(0.062, -0.238, 0.080), hdg=(0.266, -0.228, 0.066))

panel((X0 + X1) / 2, (Z0 + Z1) / 2, X1 - X0, Z1 - Z0, paint, 0.014, 0.006, 0.002)
gx, gz = L["nose"][0], (L["nose"][1] + L["left"][1]) / 2 - 0.004
panel(gx, gz, 0.176, 0.176, plate, 0.0075, 0.0, 0.0028)
for sx in (-1, 1):
    for sz in (-1, 1): screw(gx + sx * 0.079, gz + sz * 0.079, 0.0037, 0.4 + sx * 0.5 + sz * 0.8, -0.0005)
for n_, label in (("nose", "NOSE"), ("left", "LEFT"), ("right", "RIGHT")):
    x, z = L[n_]; lamp(n_, x, z, 0.0165, (n_ == "nose") if NOSE else (n_ != "nose")); words(label, (x, -0.0012, z - 0.0325), 0.0092, lit)
words("LANDING GEAR", (gx, -0.0012, gz + 0.0745), 0.0070, lit)
for n_, f_ in (("alt", "alt.png"), ("air", "air.png"), ("clock", "clock.png"), ("att", "att.png"), ("hdg", "hdg.png")):
    x, z, r = L[n_]; panel(x, z, r * 2.56, r * 2.56, plate, 0.0070, 0.0004, 0.003); dial(n_, x, z, r, f_, 0.42 if n_ in ("att", "hdg") else 0.80 if n_ != "alt" else 1.0)
    for sx in (-1, 1):
        for sz in (-1, 1): screw(x + sx * r * 1.13, z + sz * r * 1.13, 0.0036, sx * 1.1 + sz * 0.3 + x * 9, -0.0004)
for n_, sx in (("alt", 1), ("clock", -1), ("air", -1)):
    x, z, r = L[n_]; kx, kz = x + sx * r * 0.99, z - r * 0.99
    lathe([(0.0092, 0.0), (0.0092, 0.0035), (0.0080, 0.0050), (0.0078, 0.0150), (0.0066, 0.0168), (0.0, 0.0172)], black, (kx, 0, kz), 40)
    box((kx, -0.0172, kz + 0.0034), (0.0011, 0.0006, 0.0052), lit, 0)
# a few switches, so that it is a place where people work
for i in range(5 if tall else 9):
    x = (-0.225 + 0.0 * i) if tall else X0 + 0.055 + (i % 3) * 0.044; z = (0.150 - i * 0.052) if tall else 0.095 - (i // 3) * 0.066
    lathe([(0.0075, 0.0), (0.0075, 0.004), (0.0055, 0.0052), (0.0040, 0.0052)], steel, (x, 0.0, z), 6, False)
    o = lathe([(0.0022, 0.0), (0.0030, 0.018), (0.0034, 0.0215), (0.0, 0.0232)], steel, (x, -0.004, z), 24); o.rotation_euler = (math.radians(-24 if i % 2 else 24), 0, 0)
# the shield over the panel, and the windows
top = Z1
o = box(((X0 + X1) / 2, -0.050, top + 0.020), (X1 - X0 + 0.2, 0.170, 0.034), leather, 0.013, (math.radians(-5), 0, 0), 6)
lathe_strip = mat("strip", (0, 0, 0), 1, emit=(1.0, 0.70, 0.42), power=0.0)
light("AREA", ((X0 + X1) / 2, -0.080, top - 0.004), ((X0 + X1) / 2, -0.030, -0.4), 0.10 * G, (1.0, 0.74, 0.48), 0.5) if G else None
box(((X0 + X1) / 2, -0.090, top - 0.002), (X1 - X0, 0.004, 0.0014), lathe_strip, 0)  # the flood light hidden under it
frame = mat("frame", (0.030, 0.031, 0.034), 0.5, bump=0.2, scale=500)
wy = 0.30
for x, a in ((0.0, 0.0), (-0.62, 0.16), (0.62, -0.16)): box((x, wy, top + 0.40), (0.050, 0.05, 0.95), frame, 0.012, (0, a, 0))
box((0, wy, top + 0.80), (2.6, 0.08, 0.10), frame, 0.02)
sky = bpy.data.materials.new("sky"); sky.use_nodes = True; n, l = sky.node_tree.nodes, sky.node_tree.links; n.clear()
e, o_, t = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "faces", "sky.png")); t.interpolation = "Cubic"
l.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.0 * G; l.new(e.outputs[0], o_.inputs[0])
me = bpy.data.meshes.new("sky"); q = 3.4; me.from_pydata([(-q, 3, -1.2), (q, 3, -1.2), (q, 3, 2.6), (-q, 3, 2.6)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
for u, c_ in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): u.uv = c_
put(bpy.data.objects.new("sky", me), sky)
if G:
    light("AREA", (0.35, -0.75, 0.75), (0, 0, -0.05), 0.62, (0.62, 0.74, 1.0), 0.6)      # what little light there is in the room
    light("AREA", (-0.55, -0.50, -0.55), (-0.05, 0, -0.2), 0.20, (1.0, 0.66, 0.40), 0.35)  # a map light, low on the left

cam = bpy.data.cameras.new("c"); C = put(bpy.data.objects.new("c", cam)); S.camera = C
if tall:
    cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 45; at, to = (0.055, -0.86, 0.105), (0.004, 0, -0.030)
else:
    cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; cam.lens = 38; at, to = (0.060, -0.80, 0.105), (0.0, 0, 0.012)
stop = 9.0
if VIEW == "talt": x, z, r = L["alt"]; at, to, stop = (x + 0.050, -0.415, z + 0.050), (x + 0.003, 0, z - 0.004), 5.6
if VIEW == "tlamp": x, z = L["nose"]; at, to, stop = (x + 0.050, -0.285, z + 0.030), (x, 0, z - 0.004), 4.0
if VIEW == "walt": x, z, r = L["alt"]; at, to, stop = (x + 0.070, -0.330, z + 0.045), (x + 0.045, 0, z), 5.6
if VIEW == "wlamp": x, z = L["nose"]; at, to, stop = (x + 0.060, -0.250, z + 0.030), (x + 0.012, 0, z - 0.012), 4.0
C.location = at; C.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
cam.dof.use_dof = True; cam.dof.aperture_fstop = stop; cam.dof.focus_distance = (Vector(to) - Vector(at)).length
bpy.context.view_layer.update()
json.dump({k: [[(p := world_to_camera_view(S, C, Vector(v)))[0] * W, (1 - p[1]) * H] for v in vs] for k, vs in MARKS.items()} | {"size": [W, H]}, open(os.path.join(HERE, "out", f"marks_{VIEW}.json"), "w"))
S.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
import numpy as np
im = bpy.data.images.load(os.path.abspath(OUT)); im.colorspace_settings.name = "Non-Color"
px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
np.save(OUT.replace(".exr", ".npy"), px.reshape(H, W, 4)[::-1, :, 2::-1].astype(np.float16))  # blue, green, red, as OpenCV has it
