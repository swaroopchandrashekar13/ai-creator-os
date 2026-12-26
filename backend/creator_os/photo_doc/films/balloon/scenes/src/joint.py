"""The joint in the balloon's gas line, cut open so that both rubber seals can be seen. `base`: both sound. `burnt`: the first one scorched. `gas`: only the
light of the burning gas in the pipe.   python joint.py -- wide|tall base|burnt|gas OUT.exr W H SAMPLES"""
import json, math, os, sys

import bpy, bmesh
import numpy as np
from mathutils import Vector, noise

VIEW, PASS, OUT, W, H, SPP = (sys.argv[sys.argv.index("--") + 1 :] + ["64"])[:6]
VIEW = VIEW[-4:]  # jwide, jtall: the names of the files
W, H, SPP = int(W), int(H), int(SPP); GAS, BURNT = PASS == "gas", PASS == "burnt"
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles
c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", SPP, True, 0.02
c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"; c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 4
c.caustics_reflective = c.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.image_settings.file_format, S.render.image_settings.color_depth = "OPEN_EXR", "16"; S.view_settings.view_transform = "Raw"
w_ = bpy.data.worlds.new("w"); S.world = w_; w_.use_nodes = True; w_.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1) if GAS else (0.010, 0.011, 0.014, 1)


def mat(name, col, rough, metal=0.0, bump=0.0, stretch=(1, 1, 1), scale=60.0, spec=0.5, spots=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value, p.inputs["Specular IOR Level"].default_value = rough, metal, spec
    tc, mp, x = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"); mp.inputs["Scale"].default_value = stretch
    x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = scale, 6; l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], x.inputs["Vector"])
    if bump: b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.02; l.new(x.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    r = n.new("ShaderNodeMapRange"); l.new(x.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = 0.3, 0.7, rough * 0.75, min(1, rough * 1.35); l.new(r.outputs[0], p.inputs["Roughness"])
    if spots: q = n.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].position, q.color_ramp.elements[1].position = 0.42, 0.60; q.color_ramp.elements[0].color, q.color_ramp.elements[1].color = (*col, 1), (*spots, 1); l.new(x.outputs[0], q.inputs[0]); l.new(q.outputs[0], p.inputs["Base Color"])
    return m


def add(name, v, f, mats, idx=None, smooth=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if idx is not None: me.polygons.foreach_set("material_index", idx)
    if smooth is not None: me.polygons.foreach_set("use_smooth", smooth)
    d = o.modifiers.new("e", "EDGE_SPLIT"); d.split_angle = math.radians(32); return o


def half(name, prof, side, cut, n=90, wob=None):
    """A part turned about the x axis and sawn in half; `prof` is a closed outline of (x, radius). The sawn faces look at the camera."""
    K = len(prof); v = []
    for i in range(n + 1):
        a = math.pi * i / n  # 0: up, pi: down; the half that is left lies behind
        for x, r in prof:
            if wob: x, r = wob(x, r, a)
            v.append((x, r * math.sin(a), r * math.cos(a)))
    f = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n) for k in range(K)]
    o = add(name, v, f + [tuple(range(K)), tuple(n * K + k for k in reversed(range(K)))], [side, cut], [0] * len(f) + [1, 1], [True] * len(f) + [False, False])
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o


brass, brasscut = mat("brass", (0.72, 0.46, 0.16), 0.24, 1.0, 0.05, (0.3, 6, 6), 30), mat("brasscut", (0.86, 0.62, 0.30), 0.42, 1.0, 0.25, (40, 1, 1.2), 9)
steel, steelcut = mat("steel", (0.42, 0.43, 0.45), 0.28, 1.0, 0.05, (0.3, 6, 6), 30), mat("steelcut", (0.60, 0.62, 0.65), 0.44, 1.0, 0.25, (40, 1, 1.2), 9)
rubber = mat("rubber", (0.030, 0.031, 0.034), 0.40, 0.0, 0.10, scale=90)
ash = mat("ash", (0.028, 0.022, 0.018), 0.95, 0.0, 1.0, scale=16, spots=(0.34, 0.30, 0.27))
G1, G2, D, R0, RI = (0.10, 0.62), (1.10, 1.62), 0.27, 1.00, 0.60
half("male", [(-9, RI), (2.05, RI), (2.05, R0), (G2[1], R0), (G2[1], R0 - D), (G2[0], R0 - D), (G2[0], R0), (G1[1], R0), (G1[1], R0 - D), (G1[0], R0 - D), (G1[0], R0), (-1.35, R0), (-9, R0)], brass, brasscut)
RS = R0 + 0.045
half("female", [(-0.95, RS + 0.10), (-0.85, RS), (2.20, RS), (2.20, RI), (9, RI), (9, 1.02), (3.55, 1.02), (3.05, 1.52), (-0.80, 1.52), (-0.95, 1.40)], steel, steelcut)


def ring(name, g, burnt):
    q, x0 = 0.185, (g[0] + g[1]) / 2; prof = [(x0 + q * 1.12 * math.cos(2 * math.pi * k / 40), R0 - D + q * 0.98 + q * math.sin(2 * math.pi * k / 40)) for k in range(40)]

    def wob(x, r, a):
        if not burnt: return x, r
        e = noise.noise(Vector((x * 7, r * 7, a * 3))) + 0.6 * noise.noise(Vector((x * 19, r * 19, a * 8)))
        eat = max(0.0, 0.62 - (x - x0 + q) / (2 * q)) * (0.55 + 0.45 * math.cos(a * 5 + 0.4))  # the gas comes from the left
        return x + q * (0.62 * eat + 0.16 * e), r + q * (0.16 * e - 0.45 * eat * (1 if r > R0 - D + q else -0.2))

    return half(name, prof, ash if burnt else rubber, ash if burnt else rubber, 140, wob)


ring("first", G1, BURNT or GAS); ring("second", G2, False)


def light(at, to, e, col, size):
    d = bpy.data.lights.new("l", "AREA"); d.energy, d.color, d.shape, d.size = e, col, "SQUARE", size; o = bpy.data.objects.new("l", d); S.collection.objects.link(o)
    o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


if GAS:
    m = bpy.data.materials.new("gas"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    em, tr, mx, ou, tc, mp, x, r, sp, fa, mu = (n.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMath"))
    mp.inputs["Scale"].default_value = (0.55, 1, 2.4); x.inputs["Scale"].default_value, x.inputs["Detail"].default_value, x.inputs["Distortion"].default_value = 1.5, 6, 1.2
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], x.inputs["Vector"]); l.new(x.outputs[0], r.inputs[0]); l.new(tc.outputs["Object"], sp.inputs[0])
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.30, 0.72; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.80, 0.09, 0.008, 1), (1.0, 0.46, 0.10, 1)
    l.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.6; l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); mx.inputs[0].default_value = 0.86; l.new(mx.outputs[0], ou.inputs[0])
    add("gas", [(-9, 0.02, -RI), (9, 0.02, -RI), (9, 0.02, RI), (-9, 0.02, RI)], [(0, 1, 2, 3)], [m]).visible_camera = False  # it lights the metal; the gas itself moves, so it is drawn in the edit
    for s in (1, -1):  # and in the gap, as far as the first seal
        add("gap", [(-1.4, 0.004, s * (R0 + 0.004)), (G1[0] + 0.05, 0.004, s * (R0 + 0.004)), (G1[0] + 0.05, 0.004, s * (RS - 0.004)), (-1.4, 0.004, s * (RS - 0.004))], [(0, 1, 2, 3)], [m])
    for x in (-5, -2.5, 0, 2.5, 5): light((x, 0.10, 0), (x, 5, 0), 26, (1.0, 0.42, 0.12), 0.9)
else:
    light((-3.5, -6.5, 6.5), (0.6, 0, 0.3), 620, (0.86, 0.92, 1.0), 3.2); light((6.5, -4.5, 2.2), (1, 0, 0), 190, (1.0, 0.78, 0.55), 2.2); light((0, 5.5, 5.0), (0.5, 0, 0.8), 420, (0.80, 0.88, 1.0), 2.5); light((0.9, -9.0, 0.6), (0.9, 0, 0.0), 160, (0.95, 0.96, 1.0), 1.2)
cam = bpy.data.cameras.new("c"); C = bpy.data.objects.new("c", cam); S.collection.objects.link(C); S.camera = C
at, to, cam.lens = ((-1.6, -10.4, 2.5), (0.62, 0, 0.10), 62) if VIEW == "wide" else ((-0.6, -12.5, 2.6), (0.80, 0, 0.10), 58)
cam.sensor_fit, cam.sensor_width, cam.sensor_height = ("HORIZONTAL" if VIEW == "wide" else "VERTICAL"), 36, 36
C.location = at; C.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(to) - Vector(at)).length; cam.dof.aperture_fstop = 0.45
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as see
M = {"first": ((G1[0] + G1[1]) / 2, 0, R0 - D / 2), "second": ((G2[0] + G2[1]) / 2, 0, R0 - D / 2), "firstlow": ((G1[0] + G1[1]) / 2, 0, -R0 + D / 2), "secondlow": ((G2[0] + G2[1]) / 2, 0, -R0 + D / 2), "b0": (-4, 0.02, RI), "b1": (5, 0.02, RI), "b2": (5, 0.02, -RI), "b3": (-4, 0.02, -RI)}
json.dump({k: [(q := see(S, C, Vector(v)))[0] * W, (1 - q[1]) * H] for k, v in M.items()} | {"size": [W, H]}, open(OUT.rsplit("_", 1)[0] + "_marks.json", "w"))
S.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(os.path.abspath(OUT)); im.colorspace_settings.name = "Non-Color"; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
np.save(OUT.replace(".exr", ".npy"), px.reshape(H, W, 4)[::-1, :, 2::-1].astype(np.float16)); os.remove(OUT)
