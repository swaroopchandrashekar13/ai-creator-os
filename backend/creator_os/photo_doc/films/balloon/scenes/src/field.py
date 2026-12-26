"""A hot-air balloon on a frosty meadow before sunrise. Two pictures in linear light: `base` (the morning alone) and `burner` (the flame alone, with
the light it throws through the cloth and on the frost), so the flame can be worked in the edit. Beside them goes the distance of every point, for
the mist. Nobody is shown.   python field.py -- wide|tall|up base|burner OUT.exr W H SAMPLES"""
import json, math, os, random, sys

import bpy, bmesh
import numpy as np
from mathutils import Vector, noise

VIEW, PASS, OUT, W, H, SPP = (sys.argv[sys.argv.index("--") + 1 :] + ["48"])[:6]
W, H, SPP = int(W), int(H), int(SPP)
HERE, FIRE = os.path.dirname(os.path.abspath(__file__)), PASS == "burner"
MIST = PASS == "mist"
random.seed(4); rng = np.random.default_rng(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles
c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", SPP, True, 0.02
c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 7, 4, 2, 4, 8
c.caustics_reflective = c.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.image_settings.file_format, S.render.image_settings.color_depth = "OPEN_EXR", "16"
S.view_settings.view_transform = "Raw"


def put(o, m=None):
    S.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    return m, n, l, next(x for x in n if x.type == "BSDF_PRINCIPLED"), next(x for x in n if x.type == "OUTPUT_MATERIAL")


def plain(name, col, rough=0.6, metal=0.0, bump=0.0, scale=40.0, emit=0.0):
    m, n, l, p, o = nodes(name)
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    if bump:
        x, b = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"); x.inputs["Scale"].default_value = scale; b.inputs["Strength"].default_value = bump
        l.new(x.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    return m


def mesh(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return put(bpy.data.objects.new(name, me), m)


def tube(a, b, r, m, n=8):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
    v = [tuple(p + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r) for p in (a, b) for i in range(n)]
    return mesh("t", v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)


# ---------------------------------------------------------------- the envelope: 24 gores of cloth that bulge between their tapes
GORES, PER, ROWS = 24, 10, 90
PROFILE = [(0.02, 24.0), (1.6, 23.9), (3.6, 23.3), (5.6, 21.9), (7.2, 19.9), (8.2, 17.4), (8.5, 14.9), (8.1, 12.4), (7.0, 9.9), (5.5, 7.6), (3.9, 5.7), (2.6, 4.4), (1.75, 3.55)]
P = np.array(PROFILE); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s[-1], ROWS + 1)


def spline(x, y, q):
    m = np.gradient(y, x); i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; t = (q - x[i]) / h
    return y[i] * (2 * t**3 - 3 * t**2 + 1) + h * m[i] * (t**3 - 2 * t**2 + t) + y[i + 1] * (3 * t**2 - 2 * t**3) + h * m[i + 1] * (t**3 - t**2)


R, Z = spline(s, P[:, 0], u), spline(s, P[:, 1], u)
RED, CREAM, NAVY = (0.52, 0.035, 0.030), (0.86, 0.72, 0.50), (0.030, 0.050, 0.120)


def cloth(name, col):
    m, n, l, p, o = nodes(name)
    d, t, mx, g, add = n.new("ShaderNodeBsdfDiffuse"), n.new("ShaderNodeBsdfTranslucent"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeBsdfAnisotropic") if False else n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeMixShader")
    for x in (d, t): x.inputs[0].default_value = (*col, 1)
    t.inputs[0].default_value = (*[q**0.75 for q in col], 1)
    g.inputs[0].default_value = (0.8, 0.8, 0.8, 1); g.inputs["Roughness"].default_value = 0.42
    w = n.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 1.1; w.inputs["Detail"].default_value = 4; b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.35; b.inputs["Distance"].default_value = 0.25
    l.new(w.outputs[0], b.inputs["Height"])
    for x in (d, t, g): l.new(b.outputs[0], x.inputs["Normal"])
    mx.inputs[0].default_value, add.inputs[0].default_value = 0.42, 0.05
    l.new(d.outputs[0], mx.inputs[1]); l.new(t.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], add.inputs[1]); l.new(g.outputs[0], add.inputs[2]); l.new(add.outputs[0], o.inputs[0])
    return m


v, f, kind = [], [], []
N = GORES * PER
for j in range(ROWS + 1):
    for i in range(N):
        q = (i % PER) / PER; a = 2 * math.pi * i / N
        bulge = 1 + 0.030 * math.sin(math.pi * q) * min(1.0, R[j] / 5) + 0.004 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, Z[j] * 0.7)))
        v.append((R[j] * bulge * math.cos(a), R[j] * bulge * math.sin(a), Z[j]))
for j in range(ROWS):
    for i in range(N):
        f.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
        g, row = i // PER, j / ROWS
        kind.append(2 if row < 0.075 or row > 0.955 else (0 if ((g + int(row * 26)) % 6) < 3 else 1))
e = mesh("envelope", v, f, None)
for m in (cloth("red", RED), cloth("cream", CREAM), cloth("navy", NAVY)): e.data.materials.append(m)
e.data.polygons.foreach_set("material_index", kind)
tape = plain("tape", (0.05, 0.035, 0.03), 0.8)
for g in range(GORES):  # the tapes between the gores
    a = 2 * math.pi * g / GORES; w = 0.022
    pts = [((R[j] + 0.012) * math.cos(a), (R[j] + 0.012) * math.sin(a), Z[j]) for j in range(0, ROWS + 1, 2)]
    side = (-math.sin(a) * w, math.cos(a) * w, 0)
    vv = [tuple(p[k] + sg * side[k] for k in range(3)) for p in pts for sg in (-1, 1)]
    mesh("tape", vv, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pts) - 1)], tape)

# ---------------------------------------------------------------- basket, frame, burner
wick, n, l, p, o = nodes("wicker")
tc, wv, wv2, mxn, rp, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexWave", "ShaderNodeTexWave", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeBump"))
wv.bands_direction, wv2.bands_direction = "Z", "DIAGONAL"
wv.inputs["Scale"].default_value, wv2.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 9.0, 7.0, 1.5
for x in (wv, wv2): l.new(tc.outputs["Object"], x.inputs["Vector"])
mxn.operation = "MULTIPLY"; l.new(wv.outputs[1], mxn.inputs[0]); l.new(wv2.outputs[1], mxn.inputs[1])
rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.060, 0.026, 0.010, 1), (0.34, 0.185, 0.075, 1)
l.new(mxn.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.7
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.02; l.new(mxn.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
hide, steel, rope = plain("hide", (0.055, 0.022, 0.010), 0.5, bump=0.2), plain("steel", (0.45, 0.44, 0.42), 0.32, 1.0), plain("rope", (0.10, 0.085, 0.07), 0.9)


def box(at, size, m, bev=0.02):
    me = bpy.data.meshes.new("b"); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new("b", me), m); o.location = at
    if bev: d = o.modifiers.new("b", "BEVEL"); d.width, d.segments = bev, 3
    return o


BX, BY, BZ = 0.80, 0.62, 1.12
for sx in (-1, 1): box((sx * BX, 0, BZ / 2 + 0.05), (0.07, 2 * BY, BZ), wick)
for sy in (-1, 1): box((0, sy * BY, BZ / 2 + 0.05), (2 * BX + 0.07, 0.07, BZ), wick)
box((0, 0, 0.06), (2 * BX, 2 * BY, 0.08), hide)
for sx in (-1, 1): box((sx * BX, 0, BZ + 0.07), (0.15, 2 * BY + 0.15, 0.10), hide, 0.04)
for sy in (-1, 1): box((0, sy * BY, BZ + 0.07), (2 * BX + 0.15, 0.15, 0.10), hide, 0.04)
for sx in (-1, 1):
    for sy in (-1, 1):
        tube((sx * BX, sy * BY, BZ), (sx * 0.52, sy * 0.42, 2.42), 0.030, hide)
        for k in range(6):  # from the frame to the mouth of the envelope
            a = math.atan2(sy, sx) + (k - 2.5) * 2 * math.pi / GORES
            tube((sx * 0.52, sy * 0.42, 2.42), (1.76 * math.cos(a), 1.76 * math.sin(a), 3.58), 0.008, rope, 5)
for sy in (-1, 1): tube((-0.52, sy * 0.42, 2.42), (0.52, sy * 0.42, 2.42), 0.026, steel)
for sx in (-1, 1): tube((sx * 0.52, -0.42, 2.42), (sx * 0.52, 0.42, 2.42), 0.026, steel)
tube((-0.52, 0, 2.42), (0.52, 0, 2.42), 0.026, steel)
for sx in (-1, 1):
    tube((sx * 0.19, 0, 2.30), (sx * 0.19, 0, 2.74), 0.125, steel, 28); tube((sx * 0.19, 0, 2.10), (sx * 0.19, 0, 2.32), 0.045, steel, 16)
    for k in range(5): z = 2.50 + k * 0.045; bpy.ops.mesh.primitive_torus_add(location=(sx * 0.19, 0, z), major_radius=0.150, minor_radius=0.014, major_segments=36, minor_segments=8); bpy.context.object.data.materials.append(steel)
if FIRE:
    for sx in (-1, 1):
        hot = bpy.data.materials.new("fire"); hot.use_nodes = True; n, l = hot.node_tree.nodes, hot.node_tree.links; n.clear()
        em, ou, lw, rp, tr, mxs, geo, sp, mp = (n.new(x) for x in ("ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeLayerWeight", "ShaderNodeValToRGB", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange"))
        l.new(geo.outputs["Position"], sp.inputs[0]); l.new(sp.outputs[2], mp.inputs[0]); mp.inputs[1].default_value, mp.inputs[2].default_value = 2.74, 5.4
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.35, 0.55, 1.0, 1), (1.0, 0.30, 0.05, 1); q = rp.color_ramp.elements.new(0.22); q.color = (1.0, 0.72, 0.36, 1)
        l.new(mp.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 90
        l.new(lw.outputs["Facing"], mxs.inputs[0]); lw.inputs[0].default_value = 0.35; l.new(em.outputs[0], mxs.inputs[1]); l.new(tr.outputs[0], mxs.inputs[2]); l.new(mxs.outputs[0], ou.inputs[0])
        prof = [(0.10, 2.74), (0.19, 3.0), (0.23, 3.4), (0.22, 3.9), (0.16, 4.5), (0.08, 5.0), (0.005, 5.4)]; nn = 24
        vv = [((r * (1 + 0.10 * math.sin(3 * a + z * 3))) * math.cos(a) + sx * 0.19 * (1 - (z - 2.74) / 5), r * math.sin(a), z) for r, z in prof for a in [2 * math.pi * i / nn for i in range(nn)]]
        fl = mesh("flame", vv, [(k * nn + i, k * nn + (i + 1) % nn, (k + 1) * nn + (i + 1) % nn, (k + 1) * nn + i) for k in range(len(prof) - 1) for i in range(nn)], hot)
        fl.visible_shadow = False
    d = bpy.data.lights.new("glow", "POINT"); d.energy, d.color, d.shadow_soft_size = 9000, (1.0, 0.56, 0.24), 0.6; put(bpy.data.objects.new("glow", d)).location = (0, 0, 5.6)
    d = bpy.data.lights.new("glow2", "POINT"); d.energy, d.color, d.shadow_soft_size = 700, (1.0, 0.60, 0.28), 0.25; put(bpy.data.objects.new("glow2", d)).location = (0, 0, 3.2)

# ---------------------------------------------------------------- the meadow, the trees behind it, the sky
gr, n, l, p, o = nodes("meadow")
tc, n1, n2, r1, mx, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMath", "ShaderNodeBump"))
n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 0.09, 8, 2.6, 8
for x in (n1, n2): l.new(tc.outputs["Object"], x.inputs["Vector"])
mx.operation = "MULTIPLY_ADD"; l.new(n1.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.9; l.new(n2.outputs[0], mx.inputs[2])
r1.color_ramp.elements[0].position, r1.color_ramp.elements[1].position = 0.72, 1.12
r1.color_ramp.elements[0].color, r1.color_ramp.elements[1].color = (0.045, 0.050, 0.030, 1), (0.52, 0.56, 0.60, 1)
l.new(mx.outputs[0], r1.inputs[0]); l.new(r1.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.85
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.12; l.new(n2.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"])
K = 170; xs = np.sign(q := np.linspace(-1, 1, K)) * np.abs(q) ** 2.2 * 420
hill = lambda x, y: 0.10 * noise.noise(Vector((x * 0.16, y * 0.16, 0))) + max(0.0, math.hypot(x, y) - 95) ** 1.12 * 0.050 * (1 + 0.8 * noise.noise(Vector((x * 0.006, y * 0.006, 3))))
gv = [(x, y, hill(x, y)) for y in xs for x in xs]
mesh("ground", gv, [(j * K + i, j * K + i + 1, (j + 1) * K + i + 1, (j + 1) * K + i) for j in range(K - 1) for i in range(K - 1)], gr)
CAMS = {"wide": ((-17.5, -34.0, 1.35), (-7.6, 0, 11.4), 24.5), "tall": ((-8.5, -34.0, 1.35), (0.0, 0, 10.4), 27.0), "up": ((0.15, -0.10, 1.35), (0.0, 0.02, 12.0), 17.0)}
at, to, lens = CAMS[VIEW]
if VIEW != "up":  # blades of frozen grass near the camera
    n_ = 26000; d0 = np.array([to[0] - at[0], to[1] - at[1]]); d0 /= np.hypot(*d0)
    r_, th = 1.2 + 30 * rng.random(n_) ** 1.7, (rng.random(n_) - 0.5) * 1.75
    gx, gy = at[0] + r_ * (d0[0] * np.cos(th) - d0[1] * np.sin(th)), at[1] + r_ * (d0[1] * np.cos(th) + d0[0] * np.sin(th))
    hh, aa, le = 0.05 + 0.13 * rng.random(n_) ** 1.6, rng.random(n_) * 2 * np.pi, 0.06 * (rng.random((n_, 2)) - 0.5)
    vv, ff = [], []
    for k in range(n_):
        z = hill(gx[k], gy[k]) - 0.01; w = 0.0035 + 0.0008 * r_[k]; b = 3 * k
        vv += [(gx[k] - w * math.cos(aa[k]), gy[k] - w * math.sin(aa[k]), z), (gx[k] + w * math.cos(aa[k]), gy[k] + w * math.sin(aa[k]), z), (gx[k] + le[k, 0], gy[k] + le[k, 1], z + hh[k])]; ff.append((b, b + 1, b + 2))
    bl, n, l, p, o = nodes("blade"); ob = n.new("ShaderNodeNewGeometry"); rp = n.new("ShaderNodeValToRGB"); l.new(ob.outputs["Random Per Island"], rp.inputs[0])
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.10, 0.10, 0.055, 1), (0.66, 0.72, 0.78, 1); rp.color_ramp.elements[0].position = 0.12; rp.color_ramp.elements[1].position = 0.75
    l.new(rp.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.6
    mesh("grass", vv, ff, bl, False)
    wood, bark = plain("wood", (0.13, 0.115, 0.10), 0.85, bump=0.5, scale=14), plain("tree", (0.020, 0.022, 0.020), 0.95)
    fx = [(-60 + 3.2 * k + rng.random() * 0.2, 17.5 + 0.02 * k) for k in range(42)]  # an old fence behind the balloon
    for k, (x, y) in enumerate(fx):
        z = hill(x, y); box((x, y, z + 0.6), (0.13, 0.13, 1.25), wood, 0.015)
        if k:
            for q in (0.5, 1.0): tube((fx[k - 1][0], y, hill(*fx[k - 1]) + q), (x, y, z + q + 0.02), 0.045, wood, 6)
    for k in range(170):  # bare trees far away
        a = math.radians(rng.uniform(12, 168)); r = rng.uniform(120, 230); x, y = r * math.cos(a), r * math.sin(a); z, t = hill(x, y), rng.uniform(6, 13)
        vv, ff = [], []
        for q in range(3):
            cx, cy, cz, rr = x + rng.uniform(-1, 1) * t * 0.16, y, z + t * rng.uniform(0.45, 0.8), t * rng.uniform(0.20, 0.34); o0 = len(vv)
            for i in range(9):
                for j in range(6):
                    al, be = 2 * math.pi * i / 9, math.pi * j / 5; nn = 1 + 0.35 * noise.noise(Vector((k + i, j, q)) * 0.9)
                    vv.append((cx + rr * nn * math.sin(be) * math.cos(al), cy + rr * nn * math.sin(be) * math.sin(al), cz + rr * 1.15 * nn * math.cos(be)))
            ff += [(o0 + i * 6 + j, o0 + ((i + 1) % 9) * 6 + j, o0 + ((i + 1) % 9) * 6 + j + 1, o0 + i * 6 + j + 1) for i in range(9) for j in range(5)]
        mesh("tree", vv, ff, bark); tube((x, y, z), (x, y, z + t * 0.5), 0.14, bark, 6)

w_ = bpy.data.worlds.new("w"); S.world = w_; w_.use_nodes = True; n, l = w_.node_tree.nodes, w_.node_tree.links; bg = n["Background"]
if FIRE: bg.inputs[0].default_value = (0, 0, 0, 1)
else:
    tc, sp, az, rp, rs, mx = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeVectorMath", "ShaderNodeValToRGB", "ShaderNodeValToRGB", "ShaderNodeMix"))
    l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], rp.inputs[0]); l.new(sp.outputs[2], rs.inputs[0])
    for r_, stops in ((rp, ((0.0, (0.20, 0.27, 0.40)), (0.10, (0.17, 0.25, 0.42)), (0.30, (0.080, 0.145, 0.30)), (0.70, (0.022, 0.050, 0.135)))), (rs, ((0.0, (1.30, 0.55, 0.22)), (0.06, (0.98, 0.50, 0.28)), (0.18, (0.42, 0.33, 0.36)), (0.45, (0.070, 0.12, 0.25))))):
        while len(r_.color_ramp.elements) < 4: r_.color_ramp.elements.new(0.5)
        for x, (pos, col) in zip(r_.color_ramp.elements, stops): x.position, x.color = pos, (*col, 1)
    az.operation = "DOT_PRODUCT"; az.inputs[1].default_value = (Vector((-0.62, 1.0, 0)).normalized()); l.new(tc.outputs["Generated"], az.inputs[0])  # where the sun will rise
    mr = n.new("ShaderNodeMapRange"); l.new(az.outputs["Value"], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = 0.35, 1.0; mr.interpolation_type = "SMOOTHSTEP"
    mx.data_type = "RGBA"; l.new(mr.outputs[0], mx.inputs[0]); l.new(rp.outputs[0], mx.inputs[6]); l.new(rs.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0

cam = bpy.data.cameras.new("c"); C = put(bpy.data.objects.new("c", cam)); S.camera = C
cam.sensor_fit, cam.sensor_width, cam.sensor_height = ("VERTICAL" if VIEW == "tall" else "HORIZONTAL"), 36, 36; cam.lens, cam.clip_end = lens, 2000
C.location = at; C.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
if MIST:  # how much of the morning's haze lies between the camera and everything else: from 0 (near, and the sky) to 1
    m = bpy.data.materials.new("mist"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    cd, sb, dv, ex, mi, em, ou = (n.new(x) for x in ("ShaderNodeCameraData", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    sb.operation, dv.operation, ex.operation, mi.operation = "SUBTRACT", "DIVIDE", "EXPONENT", "SUBTRACT"
    l.new(cd.outputs["View Distance"], sb.inputs[0]); sb.inputs[1].default_value = 45; l.new(sb.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = -140; l.new(dv.outputs[0], ex.inputs[0])
    mi.inputs[0].default_value = 1; l.new(ex.outputs[0], mi.inputs[1]); mi.use_clamp = True; l.new(mi.outputs[0], em.inputs[1]); l.new(em.outputs[0], ou.inputs[0])
    S.view_layers[0].material_override = m; bg.inputs[0].default_value = (0, 0, 0, 1)
    for q in list(bg.inputs[0].links): l2 = w_.node_tree.links; l2.remove(q)
    c.use_denoising, c.samples = False, 16
S.render.filepath = os.path.abspath(OUT)
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as see
MARKS = {"top": (0, 0, 24), "mouth": (0, 0, 3.5), "basket": (0, 0, 0.6), "burner": (0, 0, 2.7), "ground": (0, 0, 0)}
json.dump({k: [(q := see(S, C, Vector(v)))[0] * W, (1 - q[1]) * H] for k, v in MARKS.items()} | {"size": [W, H]}, open(OUT.rsplit("_", 1)[0] + "_marks.json", "w"))
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(os.path.abspath(OUT)); im.colorspace_settings.name = "Non-Color"
px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
np.save(OUT.replace(".exr", ".npy"), px.reshape(H, W, 4)[::-1, :, 2::-1].astype(np.float16))
os.remove(OUT)
