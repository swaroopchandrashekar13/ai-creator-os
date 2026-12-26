"""The table on which the evidence is laid out, from above, on a cold morning by a window.   python table.py -- wide base OUT.exr W H SAMPLES"""
import math, os, sys

import bpy, bmesh
import numpy as np
from mathutils import Vector

VIEW, PASS, OUT, W, H, SPP = (sys.argv[sys.argv.index("--") + 1 :] + ["64"])[:6]; W, H, SPP = int(W), int(H), int(SPP)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = "CYCLES"; c = S.cycles
c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", SPP, True, 0.02
c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"; c.max_bounces = 5; c.caustics_reflective = c.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.image_settings.file_format, S.render.image_settings.color_depth = "OPEN_EXR", "16"; S.view_settings.view_transform = "Raw"
w_ = bpy.data.worlds.new("w"); S.world = w_; w_.use_nodes = True; w_.node_tree.nodes["Background"].inputs[0].default_value = (0.020, 0.024, 0.032, 1)


def wood(k):
    m = bpy.data.materials.new("wood"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    tc, mp, a, b, wv, mx, r, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeTexWave", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeBump"))
    mp.inputs["Location"].default_value = (k * 3.7, k * 1.9, 0); mp.inputs["Scale"].default_value = (0.9, 9.0, 1); l.new(tc.outputs["Object"], mp.inputs[0])
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value, a.inputs["Distortion"].default_value = 2.2, 9, 1.6
    b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = 28, 6; l.new(mp.outputs[0], a.inputs["Vector"]); l.new(mp.outputs[0], b.inputs["Vector"])
    wv.wave_type, wv.bands_direction = "BANDS", "Y"; wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value, wv.inputs["Detail"].default_value = 1.1, 9, 3; l.new(mp.outputs[0], wv.inputs["Vector"])
    fm, fn, fx = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMath")  # the pores: short, thin and dark
    fm.inputs["Scale"].default_value = (2.2, 75, 1); fm.inputs["Location"].default_value = (k, 0, 0); l.new(tc.outputs["Object"], fm.inputs[0]); fn.inputs["Scale"].default_value, fn.inputs["Detail"].default_value = 13, 5; l.new(fm.outputs[0], fn.inputs["Vector"])
    fx.operation = "MULTIPLY_ADD"; l.new(fn.outputs[0], fx.inputs[0]); fx.inputs[1].default_value = 0.95; l.new(b.outputs[0], fx.inputs[2])
    mx.operation = "MULTIPLY_ADD"; l.new(fx.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.40
    s = n.new("ShaderNodeMath"); s.operation = "MULTIPLY_ADD"; l.new(wv.outputs[1], s.inputs[0]); s.inputs[1].default_value = 0.20; l.new(a.outputs[0], s.inputs[2]); l.new(s.outputs[0], mx.inputs[2])
    d = 0.75 + 0.5 * ((k * 0.618) % 1); e = r.color_ramp.elements; e[0].position, e[1].position = 0.70, 1.22
    e[0].color, e[1].color = (0.030 * d, 0.0165 * d, 0.0095 * d, 1), (0.215 * d, 0.128 * d, 0.074 * d, 1); l.new(mx.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55; bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.0016; l.new(mx.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], p.inputs["Normal"]); return m


def solid(name, col, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal; return m


def box(at, size, m, bev=0.0, rot=0.0):
    me = bpy.data.meshes.new("b"); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); b.to_mesh(me); b.free(); o = bpy.data.objects.new("b", me); S.collection.objects.link(o)
    me.materials.append(m); o.location = at; o.rotation_euler = (0, 0, rot)
    if bev: d = o.modifiers.new("b", "BEVEL"); d.width, d.segments = bev, 3
    return o


def lathe(prof, m, at, n=96):
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h) for r, h in prof for i in range(n)]
    f = [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("l"); me.from_pydata(v, [], f); me.update(); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(m); o = bpy.data.objects.new("l", me); S.collection.objects.link(o); o.location = at; return o


VW = 0.90 * W / 1920  # metres across the picture
for k in range(8): box((0.03 * math.sin(k * 2.1), (k - 3.5) * 0.148, -0.02), (VW + 0.5, 0.1455, 0.04), wood(k), 0.0022)
cx, cy = VW / 2 - 0.085, VW * H / W / 2 - 0.070  # a mug of coffee in the corner
lathe([(0.0, 0.004), (0.036, 0.004), (0.040, 0.010), (0.041, 0.088), (0.0425, 0.090), (0.0395, 0.0905), (0.0375, 0.088), (0.0370, 0.012), (0.0, 0.010)], solid("enamel", (0.50, 0.51, 0.50), 0.22), (cx, cy, 0)); lathe([(0.0, 0.074), (0.0372, 0.074)], solid("coffee", (0.012, 0.005, 0.002), 0.06), (cx, cy, 0))
lathe([(0.0432, 0.0895), (0.0436, 0.0912), (0.0405, 0.0918), (0.0395, 0.0905)], solid("lip", (0.02, 0.03, 0.06), 0.3), (cx, cy, 0))
bpy.ops.mesh.primitive_torus_add(location=(cx - 0.048, cy - 0.018, 0.048), rotation=(math.radians(90), 0, math.radians(20)), major_radius=0.024, minor_radius=0.0055); bpy.context.object.data.materials.append(solid("enamel2", (0.50, 0.51, 0.50), 0.22))
box((0, 0, -0.06), (VW + 1, 1.6, 0.02), solid("under", (0.004, 0.003, 0.002), 0.9))


def light(at, to, e, col, size):
    d = bpy.data.lights.new("l", "AREA"); d.energy, d.color, d.shape, d.size = e, col, "SQUARE", size; o = bpy.data.objects.new("l", d); S.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


light((-1.9, 1.35, 1.55), (0.05, 0, 0), 74, (0.74, 0.86, 1.0), 0.42); light((1.6, -1.2, 1.2), (0.2, 0, 0), 9, (1.0, 0.66, 0.38), 0.8)
bar = solid("bar", (0.02, 0.02, 0.02))
for q in (-0.27, 0.0, 0.27): o = box((-1.10 + q * 0.55, 0.78 + q * 0.75, 0.90), (0.030, 0.030, 1.5), bar)
box((-1.10, 0.78, 0.98), (0.9, 0.030, 0.034), bar, 0, math.radians(54))
cam = bpy.data.cameras.new("c"); C = bpy.data.objects.new("c", cam); S.collection.objects.link(C); S.camera = C; cam.sensor_fit, cam.sensor_width, cam.lens = "HORIZONTAL", 36, 110; C.location = (0, 0, VW * cam.lens / 36)
S.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(os.path.abspath(OUT)); im.colorspace_settings.name = "Non-Color"; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
np.save(OUT.replace(".exr", ".npy"), px.reshape(H, W, 4)[::-1, :, 2::-1].astype(np.float16)); os.remove(OUT)
