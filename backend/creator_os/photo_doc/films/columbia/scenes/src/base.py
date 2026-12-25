"""Shared set-up for the reconstructions: Cycles on the CPU, filmic colour, materials that look used, one look for all scenes."""
import bpy, math, sys, os, time
from mathutils import Vector
WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")  # where the large files are: models, captured pages, renders
def reset(w=1280, h=720, samples=20, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.06; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    try: c.denoising_quality = "BALANCED"; c.denoising_prefilter = "FAST"
    except Exception: pass
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 2; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.use_persistent_data = True; s.render.fps = 30; s.render.use_motion_blur = False
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 15
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = exposure
    w_ = bpy.data.worlds.new("w"); s.world = w_
    try: w_.use_nodes = True
    except Exception: pass
    w_.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.022, 1); w_.node_tree.nodes["Background"].inputs[1].default_value = 1
    return s
def mat(name, col, rough=0.5, metal=0.0, bump=0.0, scale=40.0, rough_var=0.0, emit=None, strength=0.0, stretch=(1, 1, 1), coat=0.0, spec=0.5, detail=6):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal; p.inputs["Specular IOR Level"].default_value = spec
    if coat: p.inputs["Coat Weight"].default_value = coat
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = strength
    if bump or rough_var:
        t = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail
        l.new(t.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], x.inputs["Vector"])
        if bump: b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = 0.02; l.new(x.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
        if rough_var:
            r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = max(0.02, rough - rough_var); r.inputs["To Max"].default_value = min(1, rough + rough_var); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Roughness"])
    return m
def put(ob, m=None):
    if ob.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(ob)
    if m: ob.data.materials.clear(); ob.data.materials.append(m)
    return ob
def extrude(name, poly, depth, m, bevel=0.0):
    """A shape drawn in x and z, pulled along y."""
    n = len(poly); v = [(x, -depth / 2, z) for x, z in poly] + [(x, depth / 2, z) for x, z in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); me.validate()
    o = put(bpy.data.objects.new(name, me), m)
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if bevel: d = o.modifiers.new("b", "BEVEL"); d.width = bevel; d.segments = 3; d.limit_method = "ANGLE"; d.harden_normals = False
    return o
def light(kind, loc, target, energy, col=(1, 1, 1), size=1.0, size_y=None):
    d = bpy.data.lights.new("l", kind); d.energy = energy; d.color = col
    if kind == "AREA": d.shape = "RECTANGLE" if size_y else "SQUARE"; d.size = size; d.size_y = size_y or size
    elif kind == "SPOT": d.spot_size = size; d.spot_blend = 0.6; d.shadow_soft_size = 0.2
    else: d.shadow_soft_size = size
    o = put(bpy.data.objects.new("l", d)); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def camera(loc, target, lens=50, fstop=None, focus=None):
    d = bpy.data.cameras.new("c"); d.lens = lens; o = put(bpy.data.objects.new("c", d)); bpy.context.scene.camera = o
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    aim(o, loc, target, focus); return o
def aim(o, loc, target, focus=None):
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.data.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
def ease(a, b, t):
    x = max(0.0, min(1.0, (t - a) / max(1e-6, b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def shoot(path):
    bpy.context.scene.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
