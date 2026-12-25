"""Reconstructions for the Columbia film. NASA's own models of the orbiter, tank and boosters (nasa/NASA-3D-Resources, public domain), in inches,
put together at the positions of the flight coordinates: X_T = X_O + 741, Z_T = Z_O + 336.5. Orbiter nose +X, its top -Y, its left wing +Z.

    python shuttle.py SCENE [final]      strike | strike_tall | orbit | orbit_tall | rescue | rescue_tall | size | size_tall | entry | entry_tall"""
from base import *
import sys
D = WORK + "m/"; EARTH = WORK + "Earth (A).jpg"  # both from nasa/NASA-3D-Resources
OUT = WORK
AX = 343.0  # where the tank's axis lies, below the orbiter
RAMP = Vector((132.85, AX - 157, 50)); PANEL8 = Vector((-539, 118, 168))
def load(n, parent=None, rough=None):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D + n + ".glb"); new = [x for x in bpy.data.objects if x not in b]
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    for o in new:
        if o.type == "MESH":
            for s in o.material_slots:
                p = next((x for x in s.material.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
                if p:
                    p.inputs["Roughness"].default_value = rough or 0.55; p.inputs["Metallic"].default_value = 0.0
                    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.35
                for x in s.material.node_tree.nodes:  # NASA's model carries another orbiter's wing marks: leave the wings plain
                    if x.type == "TEX_IMAGE" and x.image.name.startswith("wingtop"): x.image = bpy.data.images.load(D + "wing_clean.png")
    return e
def stack():
    root = bpy.data.objects.new("stack", None); bpy.context.scene.collection.objects.link(root)
    o = load("orbiter"); o.location = (-480, 0, 0)
    t = load("tank", rough=0.85); t.rotation_euler = (math.radians(90), 0, 0); t.location = (0, AX - 24.3, 0)
    for z in (250.5, -250.5): s = load("srb", rough=0.6); s.location = (-372, AX, z)
    foam = mat("foam", (0.60, 0.27, 0.09), 0.9, bump=0.5, scale=0.25)
    for z in (50, -50):  # the two wedges of foam in front of the bipod's feet
        me = bpy.data.meshes.new("ramp"); a = AX - 160
        me.from_pydata([(170, a + 2, z - 9), (170, a + 2, z + 9), (128, a - 13, z - 9), (128, a - 13, z + 9), (122, a + 4, z - 9), (122, a + 4, z + 9)], [], [(0, 2, 3, 1), (2, 4, 5, 3), (0, 1, 5, 4), (0, 4, 2), (1, 3, 5)]); me.update()
        put(bpy.data.objects.new("ramp", me), foam)
    return root
def sky(top, low, strength=1.0, level=0.0, soft=0.35, axis=(0, 0, 1)):
    n, l = bpy.context.scene.world.node_tree.nodes, bpy.context.scene.world.node_tree.links
    g, c, d, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeValToRGB")
    c.operation = "DOT_PRODUCT"; c.inputs[1].default_value = axis; l.new(g.outputs["Generated"], c.inputs[0]); l.new(c.outputs["Value"], d.inputs[0])
    d.inputs["From Min"].default_value = level - soft; d.inputs["From Max"].default_value = level + soft; l.new(d.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].color = (*low, 1); e[1].color = (*top, 1); m = e.new(0.42); m.color = (*[0.55 * a + 0.45 * b for a, b in zip(low, top)], 1)
    l.new(r.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = strength
def earth(center, radius, turn=(0, 0, 0), bright=1.0):
    """Open ocean under broken cloud: no coastline, so no place that could be wrong."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=radius, location=center, rotation=turn); o = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("earth"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g = n.new("ShaderNodeTexCoord")
    def noise(scale, detail, rough, bend=0.0):
        x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = rough; x.inputs["Distortion"].default_value = bend; l.new(g.outputs["Generated"], x.inputs["Vector"]); return x.outputs[0]
    def maths(op, a, b):
        x = n.new("ShaderNodeMath"); x.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[k].default_value = v
            else: l.new(v, x.inputs[k])
        return x.outputs[0]
    c = maths("ADD", maths("MULTIPLY", noise(60, 15, 0.64, 0.5), 0.62), maths("MULTIPLY", noise(13, 8, 0.55, 1.1), 0.55))
    b = n.new("ShaderNodeValToRGB"); l.new(c, b.inputs[0]); e = b.color_ramp.elements; e[0].position, e[1].position = 0.56, 0.76; e[0].color, e[1].color = (0, 0, 0, 1), (1, 1, 1, 1); q = e.new(0.64); q.color = (0.30, 0.30, 0.30, 1)
    sea = n.new("ShaderNodeValToRGB"); l.new(noise(7, 6, 0.5), sea.inputs[0]); f = sea.color_ramp.elements; f[0].position, f[1].position = 0.35, 0.70; f[0].color, f[1].color = (0.006, 0.030, 0.095, 1), (0.012, 0.070, 0.160, 1)
    x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; l.new(b.outputs[0], x.inputs[0]); l.new(sea.outputs[0], x.inputs[6]); x.inputs[7].default_value = (0.84, 0.87, 0.91, 1)
    w = n.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.30; y = n.new("ShaderNodeMix"); y.data_type = "RGBA"; l.new(w.outputs["Facing"], y.inputs[0]); l.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (0.30, 0.52, 0.92, 1)
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.35; bu.inputs["Distance"].default_value = radius * 0.0012; l.new(c, bu.inputs["Height"]); l.new(bu.outputs[0], p.inputs["Normal"])
    l.new(y.outputs[2], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.75; p.inputs["Specular IOR Level"].default_value = 0.12; o.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=radius * 1.012, location=center); h = bpy.context.object; bpy.ops.object.shade_smooth()  # the thin blue line
    m = bpy.data.materials.new("air"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); q = n.new("ShaderNodeOutputMaterial"); s, tr, e, f, k = n.new("ShaderNodeMixShader"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeEmission"), n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath")
    k.operation = "POWER"; k.inputs[1].default_value = 5; f.inputs[0].default_value = 0.5; e.inputs[0].default_value = (0.22, 0.50, 1.0, 1); e.inputs[1].default_value = 1.5 * bright
    l.new(f.outputs["Facing"], k.inputs[0]); l.new(k.outputs[0], s.inputs[0]); l.new(tr.outputs[0], s.inputs[1]); l.new(e.outputs[0], s.inputs[2]); l.new(s.outputs[0], q.inputs[0]); h.data.materials.append(m); h.visible_shadow = False
def orbiter_bay(e):
    """Doors open: two long curved panels, and the grey radiators on them."""
    m = mat("rad", (0.62, 0.66, 0.70), 0.22, 0.55, bump=0.04, scale=0.05); w = mat("door", (0.80, 0.80, 0.78), 0.6)
    for s in (1, -1):
        poly = [(math.cos(a) * 118 * s, -math.sin(a) * 118) for a in np_lin(0.15, 1.45, 14)]; v, f = [], []
        for x in (-455, 455):
            for z, y in poly: v.append((x, y, z))
        n = len(poly); f = [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)]
        me = bpy.data.meshes.new("door"); me.from_pydata(v, [], f); me.update(); o = put(bpy.data.objects.new("door", me), w); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = 7
        o.parent = e; o.location = (55, -50, 96 * s); o.rotation_euler = (-math.radians(155) * s, 0, 0)
def np_lin(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]
def cam_up(loc, target, up, lens):
    """A camera whose picture has `up` pointing up: these scenes have no floor."""
    from mathutils import Matrix
    f = (Vector(target) - Vector(loc)).normalized(); r = f.cross(Vector(up)).normalized(); u = r.cross(f)
    c = camera(loc, target, lens); c.matrix_world = Matrix(((r.x, u.x, -f.x, loc[0]), (r.y, u.y, -f.y, loc[1]), (r.z, u.z, -f.z, loc[2]), (0, 0, 0, 1))); return c
def size(sc, fin, layer=""):
    tall = sc.endswith("tall")
    if layer == "_bg" and fin: return (1350, 2400) if tall else (2400, 1350)  # a quarter wider than the frame: it has to slide
    return ((1296, 2304) if tall else (2304, 1296)) if fin else ((360, 640) if tall else (768, 432))
def build(sc, fin):
    """`_fg` is the shuttle alone, on nothing; `_bg` is the Earth alone. The film slides one past the other."""
    layer = sc[-3:] if sc[-3:] in ("_fg", "_bg") else ""; sc = sc[: len(sc) - len(layer)]
    tall = sc.endswith("tall"); k = sc.split("_")[0]; w, h = size(sc, fin, layer); s = reset(w, h, (48 if layer != "_bg" else 16) if fin else 14)
    if layer == "_fg": s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"
    if k == "strike":
        s.cycles.max_bounces = 6; stack(); sky((0.020, 0.055, 0.16), (0.42, 0.62, 0.86), 1.0, -0.15, 0.6, (0.55, -0.30, 0.78)); light("SUN", (600, -900, 1500), (0, 0, 0), 5.2, (1, 0.95, 0.86), 0.01)
        hot = mat("hot", (0, 0, 0), emit=(1.0, 0.62, 0.26), strength=26)
        for z in (250.5, -250.5):
            bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=150, radius2=62, depth=900, location=(-1700, AX, z), rotation=(0, math.radians(90), 0)); bpy.context.object.data.materials.append(hot)
        c = cam_up((320, 330, 1040), (-238, 138, 90), (0.80, -0.62, 0.10), 31) if not tall else cam_up((420, 262, 900), (-215, 150, 80), (0.96, -0.30, 0.1), 32); c.data.clip_end = 1e5
    elif k in ("orbit", "rescue"):
        o = load("orbiter") if layer != "_bg" else bpy.data.objects.new("none", None)
        if layer != "_bg": orbiter_bay(o)
        s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.0015, 0.002, 0.004, 1)
        light("SUN", (-900, -1500, 1300), (0, 0, 0), 5.5, (1, 0.96, 0.90), 0.006); light("SUN", (200, 2200, 200), (0, 0, 0), 0.7 if k == "orbit" else 1.9, (0.50, 0.70, 1.0), 1.0)
        if k == "orbit":
            o.rotation_euler = (math.radians(-28), math.radians(10), math.radians(8)); R = 60000
            if layer != "_fg": earth((9000, R + 5200, -16000), R, (0.6, 0.4, 2.1))
            c = cam_up((760, -760, 1400), (60, 60, 40), (0.05, -1, 0.15), 34) if not tall else cam_up((1000, -900, 1900), (0, 100, 40), (0.05, -1, 0.15), 32)
        else:
            q = load("orbiter") if layer != "_bg" else bpy.data.objects.new("none2", None)
            if layer != "_bg": orbiter_bay(q)
            o.location = (0, 270, 0); q.location = (40, -270, 0); q.rotation_euler = (math.radians(180), math.radians(-90), 0)  # crossed: the tails pass each other
            R = 60000
            if layer != "_fg": earth((9000, R + 3000, -14000), R, (0.9, 0.2, 0.7))
            c = cam_up((1500, -420, 1900), (-60, 20, 60), (0.0, -1, 0.0), 40) if not tall else cam_up((1800, -520, 2500), (-30, 10, 60), (0.0, -1, 0.0), 40)
        c.data.clip_end = 1e6
        if layer == "_bg" and fin: c.data.lens /= 1.25
    elif k == "entry":
        o = load("orbiter"); o.rotation_euler = (0, 0, 0); s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.003, 0.006, 1)
        light("AREA", (900, 900, 200), (0, 60, 0), 9.0e7, (1, 0.36, 0.10), 900); light("AREA", (-300, 1200, 900), (0, 0, 150), 2.4e7, (1, 0.24, 0.06), 900); light("SUN", (-900, -900, 500), (0, 0, 0), 0.55, (0.5, 0.62, 1.0), 0.05)
        c = cam_up((1250, 620, 1250), (-20, 0, 40), (0.10, -1, 0.10), 38) if not tall else cam_up((1600, 800, 1650), (-20, 0, 40), (0.10, -1, 0.10), 38); c.data.clip_end = 1e5
    elif k == "size":
        s.view_settings.exposure = 0.1; g = put(bpy.data.objects.new("t", bpy.data.meshes.new("t"))); g.data.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); g.data.materials.append(mat("bench", (0.115, 0.125, 0.135), 0.45, bump=0.10, scale=0.6, rough_var=0.16))
        fo = mat("foam", (0.70, 0.27, 0.075), 0.97, bump=0.9, scale=5.5, detail=12); b = extrude("block", [(-10, 0), (10, 0), (10, 6), (-10, 6)], 16, fo, 0.35); b.rotation_euler = (0, 0, math.radians(14)); b.location = (4.5, 2, 0); d = b.modifiers.new("x", "SUBSURF"); d.subdivision_type = "SIMPLE"; d.levels = d.render_levels = 7
        t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = 0.42; t.noise_depth = 4; z = b.modifiers.new("d", "DISPLACE"); z.texture = t; z.strength = 0.42; z.mid_level = 0.5; t2 = bpy.data.textures.new("n2", "CLOUDS"); t2.noise_scale = 4.5; z = b.modifiers.new("d2", "DISPLACE"); z.texture = t2; z.strength = 1.5; z.mid_level = 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.4375, depth=3.75, location=(-15.5, -7.5, 0.44), rotation=(0, math.radians(90), math.radians(18))); c1 = bpy.context.object; bpy.ops.object.shade_smooth(); c1.data.materials.append(mat("ice", (0.80, 0.86, 0.92), 0.35, spec=0.6))
        light("AREA", (-30, -20, 46), (0, 0, 0), 26000, (1, 0.93, 0.82), 26); light("AREA", (40, 30, 30), (0, 0, 4), 9000, (0.70, 0.82, 1.0), 30)
        c = camera((-7, -60, 27), (-3.4, 0, 1.6), 50, 9, (2, -4, 4)) if not tall else camera((-13, -66, 34), (-2.2, 0, 2.6), 52, 9, (2, -4, 4)); c.data.clip_end = 1e4
    return s
def screen(c, p):
    from bpy_extras.object_utils import world_to_camera_view as f
    bpy.context.view_layer.update(); s = bpy.context.scene; q = f(s, c, Vector(p)); return round(q.x * s.render.resolution_x, 1), round((1 - q.y) * s.render.resolution_y, 1), round(q.z, 1)
def chunk(n=24, px=360):
    """The piece of foam alone, tumbling: a row of small pictures on nothing."""
    s = reset(px, px, 40); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; fo = mat("foam", (0.70, 0.27, 0.075), 0.97, bump=0.9, scale=5.5, detail=12)
    b = extrude("block", [(-10, -3), (10, -3), (10, 3), (-10, 3)], 16, fo, 0.35); d = b.modifiers.new("x", "SUBSURF"); d.subdivision_type = "SIMPLE"; d.levels = d.render_levels = 5
    t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = 1.6; z = b.modifiers.new("d", "DISPLACE"); z.texture = t; z.strength = 1.1; z.mid_level = 0.5
    light("SUN", (30, -40, 60), (0, 0, 0), 4.5, (1, 0.95, 0.86), 0.05); light("SUN", (-40, -10, -20), (0, 0, 0), 0.9, (0.6, 0.75, 1.0), 0.8); camera((0, -90, 18), (0, 0, 0), 110); os.makedirs(OUT + "final/foam", exist_ok=True)
    for k in range(n): a = 2 * math.pi * k / n; b.rotation_euler = (a, 0.7 * math.sin(a), 0.5 + a); shoot(OUT + f"final/foam/{k:02d}.png")
if __name__ == "__main__":
    fin = "final" in sys.argv
    if "chunk" in sys.argv: chunk(); print("DONE chunk", flush=True); sys.argv.remove("chunk")
    for sc in [a for a in sys.argv[1:] if a != "final"]:
        s = build(sc, fin); c = s.camera
        if sc.startswith(("orbit", "entry")): print("WING", sc, [screen(c, bpy.data.objects["orbiter"].matrix_world @ Vector(p)) for p in ((-59, 118, 168), (-300, 118, 300), (-330, 118, 220), (-400, 118, 330), (-420, 118, 240))] if "orbiter" in bpy.data.objects else "", flush=True)
        if sc.startswith("strike"): print("PATH", sc, "ramp", screen(c, RAMP), "panel", screen(c, PANEL8), flush=True)
        print("DONE", sc, round(shoot(OUT + ("final/" if fin else "t_") + sc + ".png"), 1), "s", flush=True)
