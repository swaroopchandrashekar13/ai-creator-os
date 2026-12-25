"""Vikram, built after ISRO's own photographs of the lander (simplified: no instruments), in metres. Its legs stand on z = 0 when it is upright.

    python lander.py SHOT... [final]     look | turn | low | high | plain"""
from base import *
import bmesh, random, sys
import numpy as np
OUT = WORK
def foil(name, col=(0.93, 0.62, 0.13), scale=9.0, seed=0.0):
    """Crumpled gold blanket: flat facets at all angles, which is what makes it glitter."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Metallic"].default_value = 1.0; p.inputs["Roughness"].default_value = 0.17
    g = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed, seed * 0.7, 0); l.new(g.outputs["Object"], mp.inputs[0])
    v = n.new("ShaderNodeTexVoronoi"); v.feature = "F1"; v.inputs["Scale"].default_value = scale; l.new(mp.outputs[0], v.inputs["Vector"])
    w = n.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = scale * 1.7; w.inputs["Detail"].default_value = 5; w.inputs["Distortion"].default_value = 1.2; l.new(mp.outputs[0], w.inputs["Vector"])
    a = n.new("ShaderNodeMath"); a.operation = "ADD"; l.new(v.outputs["Distance"], a.inputs[0]); l.new(w.outputs[0], a.inputs[1])
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.75; b.inputs["Distance"].default_value = 0.035; l.new(a.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"]); return m
def cells(name):
    """Solar cells: near-black blue tiles between thin silver lines."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    g = n.new("ShaderNodeUVMap"); b = n.new("ShaderNodeTexBrick"); b.offset = 0.0; b.inputs["Color1"].default_value = (0.010, 0.011, 0.028, 1); b.inputs["Color2"].default_value = (0.017, 0.013, 0.042, 1); b.inputs["Mortar"].default_value = (0.30, 0.31, 0.34, 1)
    b.inputs["Scale"].default_value = 1.0; b.inputs["Mortar Size"].default_value = 0.0032; b.inputs["Mortar Smooth"].default_value = 0.2; b.inputs["Brick Width"].default_value = 0.079; b.inputs["Row Height"].default_value = 0.041
    l.new(g.outputs[0], b.inputs["Vector"]); l.new(b.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.20; p.inputs["Coat Weight"].default_value = 0.6; p.inputs["Specular IOR Level"].default_value = 0.6; return m
def mesh(name, v, f, m, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    if uv:
        u = me.uv_layers.new(name="u")
        for poly in me.polygons:
            for k in poly.loop_indices: u.data[k].uv = uv[me.loops[k].vertex_index]
    return put(bpy.data.objects.new(name, me), m)
def slab(name, q, thick, m, uv=None, out=(0, 0, 0)):
    """A flat panel with four corners, given a thickness away from the body."""
    o = mesh(name, q, [(0, 1, 2, 3)], m, uv); d = o.modifiers.new("s", "SOLIDIFY"); d.thickness = thick; d.offset = 1; return o
def rod(a, b, r, m, r2=None, seg=20):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2); o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def spin(name, pts, m, loc=(0, 0, 0), seg=48, tilt=(0, 0, 0)):
    v = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for r, z in pts for k in range(seg)]; f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(pts) - 1) for k in range(seg)]
    o = mesh(name, v, f, m); o.location = loc; o.rotation_euler = tilt
    for p in o.data.polygons: p.use_smooth = True
    return o
def crumple(o, cuts, amp, size, seed):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.subdivide_edges(b, edges=b.edges, cuts=cuts, use_grid_fill=True); b.to_mesh(o.data); b.free()
    t = bpy.data.textures.new("c", "CLOUDS"); t.noise_scale = size; t.noise_depth = 3; d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = amp; d.mid_level = 0.5
    return o
def lander():
    root = bpy.data.objects.new("vikram", None); bpy.context.scene.collection.objects.link(root); before = set(bpy.data.objects); g = random.Random(3)
    gold, gold2, sol, wht, blk, noz, cop = foil("gold"), foil("gold2", (0.90, 0.56, 0.10), 14, 3.1), cells("cells"), mat("wht", (0.72, 0.72, 0.70), 0.65, bump=0.25, scale=9), mat("blk", (0.012, 0.012, 0.014), 0.45), mat("noz", (0.020, 0.020, 0.022), 0.42, 0.3), mat("cop", (0.24, 0.055, 0.022), 0.35, 0.7, bump=0.1, scale=30)
    Z0, Z1, B, T = 0.95, 1.98, 1.02, 0.66  # the body: floor and roof, half its width below and above
    c = [(-B, -B, Z0), (B, -B, Z0), (B, B, Z0), (-B, B, Z0), (-T, -T, Z1), (T, -T, Z1), (T, T, Z1), (-T, T, Z1)]
    crumple(mesh("body", c, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], gold), 22, 0.05, 0.16, 1)
    # solar panels on three sides, wider than the body and hanging below its floor, as in the photographs
    lean = (B - T) / (Z1 - Z0); h0, h1 = Z0 - 0.10, Z1 + 0.02; at = lambda z: B - (z - Z0) * lean + 0.055
    for a in (0, 90, 180):
        q = []
        for s, z in ((-1.12, h0), (1.12, h0), (0.98, h1), (-0.98, h1)):
            x, y = at(z), s; r = math.radians(a); q.append((x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r), z))
        slab("panel", q, 0.022, sol, [(0, 0), (2.24, 0), (2.10, 1.18), (0.14, 1.18)])
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)): rod(q[i], q[j], 0.013, gold2, seg=8)
        for _ in range(4):  # the small dark patches where no cells are
            u, w = g.uniform(-0.85, 0.85), g.uniform(0.15, 0.85); z = h0 + w * (h1 - h0); x, y, r = at(z) + 0.026, u, math.radians(a); o = mesh("pt", [(x, y - .05, z - .05), (x, y + .05, z - .05), (x - .034, y + .05, z + .05), (x - .034, y - .05, z + .05)], [(0, 1, 2, 3)], blk); o.rotation_euler = (0, 0, r)
    # the fourth side: the folded ramp, with ISRO's camera targets on it
    fx = lambda z, d: -(B - (z - Z0) * lean) - d
    def ramp(y0, y1, z0, z1, d, m, n): return slab(n, [(y0, fx(z0, d), z0), (y1, fx(z0, d), z0), (y1, fx(z1, d), z1), (y0, fx(z1, d), z1)], 0.02, m)
    r1 = [ramp(-0.42, 0.42, Z0 + 0.03, Z1 + 0.10, 0.05, blk, "ramp"), ramp(-0.16, 0.16, 1.42, 1.72, 0.085, gold2, "hatch")]
    sq, dk = mat("sq", (0.80, 0.80, 0.78), 0.6), mat("dk", (0.01, 0.01, 0.01), 0.6)
    for k in range(9):
        for j in range(2):
            y, z = -0.225 + k * 0.05, Z0 + 0.09 + j * 0.05; r1.append(ramp(y, y + 0.05, z, z + 0.05, 0.078, sq if (k + j) % 2 else dk, "chk"))
    for k in range(5):
        for j in range(2): y, z = -0.125 + k * 0.05, Z1 - 0.12 + j * 0.05; r1.append(ramp(y, y + 0.05, z, z + 0.05, 0.078, sq if (k + j) % 2 else dk, "chk"))
    # roof: tank, thruster arms, antenna
    crumple(slab("roof", [(-T - .06, -T - .06, Z1 + .02), (T + .06, -T - .06, Z1 + .02), (T + .06, T + .06, Z1 + .02), (-T - .06, T + .06, Z1 + .02)], 0.05, gold2), 14, 0.04, 0.15, 2)
    spin("tank", [(0.0001, 0.46)] + [(0.46 * math.sin(t), 0.46 * math.cos(t)) for t in np.linspace(0.12, 1.75, 16)], gold, (0.08, 0.10, Z1 + 0.02), 40)
    for x, y in ((-0.42, -0.36), (-0.20, -0.52), (-0.55, -0.12)): rod((x, y, Z1), (-0.36, -0.36, Z1 + 0.52), 0.035, gold2, seg=10)
    crumple(slab("ant", [(-0.58, -0.56, Z1 + .53), (-0.14, -0.56, Z1 + .53), (-0.14, -0.18, Z1 + .53), (-0.58, -0.18, Z1 + .53)], 0.05, gold), 8, 0.03, 0.1, 3)
    for x, y in ((-0.46, -0.46), (-0.26, -0.28)): rod((x, y, Z1 + .56), (x, y, Z1 + .72), 0.022, wht, seg=12)
    for s in (1, -1): crumple(rod((s * 0.50, -T - 0.02, Z1 - .05), (s * 0.78, -T - 0.42, Z1 - 0.02), 0.09, gold2, seg=16), 2, 0.03, 0.1, 5); rod((s * 0.76, -T - 0.40, Z1), (s * 0.80, -T - 0.50, Z1 + 0.01), 0.030, wht, 0.045)
    # floor, five engines, legs
    slab("floor", [(-B + .02, B - .02, Z0 - .01), (B - .02, B - .02, Z0 - .01), (B - .02, -B + .02, Z0 - .01), (-B + .02, -B + .02, Z0 - .01)], 0.05, wht)
    spin("skirt", [(0.62, Z0 - .02), (0.60, Z0 - .20), (0.50, Z0 - .22), (0.0001, Z0 - .22)], wht, seg=40)
    bell = [(0.040, 0.0), (0.034, -0.05), (0.055, -0.10), (0.090, -0.19), (0.122, -0.31), (0.138, -0.42), (0.131, -0.42), (0.083, -0.19), (0.0001, -0.12)]
    for x, y in ((0.70, 0), (-0.70, 0), (0, 0.70), (0, -0.70), (0, 0)): spin("bell", bell, noz, (x, y, Z0 - (.04 if (x, y) != (0, 0) else .16)), 32)
    for sx in (1, -1):
        for sy in (1, -1):
            f = Vector((sx * 1.62, sy * 1.62, 0.055)); top = Vector((sx * 0.96, sy * 0.96, Z0 - .02)); k = top.lerp(f, 0.80)
            rod(top, k, 0.050, gold2, seg=16); rod(k, f + Vector((0, 0, .05)), 0.026, blk, seg=12)
            for q in ((sx * 0.30, sy * 0.92, Z0 - .05), (sx * 0.92, sy * 0.30, Z0 - .05)): rod(q, top.lerp(f, 0.70), 0.034, wht, seg=14)
            spin("foot", [(0.0001, .085), (0.150, .085), (0.158, .078), (0.158, -.05), (0.150, -.056), (0.0001, -.056)], cop, f, 40)
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None: o.parent = root
    return root
NOZZLES = [(x, y, Z) for x, y, Z in ((0.70, 0, 0.49), (-0.70, 0, 0.49), (0, 0.70, 0.49), (0, -0.70, 0.49), (0, 0, 0.37))]  # where the engines end
YAW = 40.0  # the flights look 40 degrees to the right of straight ahead, so the low sun of moon.c comes from the left and from behind the camera
SUN = (-math.cos(math.radians(13)) * math.cos(math.radians(YAW)), -math.cos(math.radians(13)) * math.sin(math.radians(YAW)), math.sin(math.radians(13)))
def seen(s, c, root, w, h):
    """Where the engines are in the picture, and where their fire goes: (x, y) of the nozzle and of a point one metre behind it."""
    from bpy_extras.object_utils import world_to_camera_view as f
    bpy.context.view_layer.update(); p = lambda v: (lambda q: (round(q.x * w, 1), round((1 - q.y) * h, 1), round(q.z, 2)))(f(s, c, root.matrix_world @ Vector(v)))
    return [[p(n), p((n[0], n[1], n[2] - 1.0))] for n in NOZZLES]
def side(pitch=-16.0, far=9.0, at=(0, 0, 1.25), lens=50):
    """The camera of the flights: it looks along +y, a little down; the lander flies to the left."""
    e = math.radians(pitch); d = Vector((0, math.cos(e), math.sin(e))); return camera(Vector(at) - d * far, at, lens)
def studio(sun=(-0.6, -0.75, 0.42), power=5.0):
    s = bpy.context.scene; d = Vector(sun); n, l = s.world.node_tree.nodes, s.world.node_tree.links  # above there is nothing; below lies bright ground, and gold shows whatever is around it
    g = n.new("ShaderNodeTexCoord"); x = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.02; r.inputs["From Max"].default_value = -0.10; r.inputs["To Min"].default_value = 0.0; r.inputs["To Max"].default_value = 0.42
    l.new(g.outputs["Generated"], x.inputs[0]); l.new(x.outputs["Z"], r.inputs["Value"]); b = n["Background"]; b.inputs[0].default_value = (0.80, 0.79, 0.77, 1); l.new(r.outputs[0], b.inputs[1])
    light("SUN", d * 10, (0, 0, 0), power, (1, 0.97, 0.92), 0.01); light("AREA", (0, 0, -9), (0, 0, 0), 160, (0.92, 0.90, 0.86), 14)  # sunlight, and what the bright ground throws back up
    light("AREA", (6, 5, 4), (0, 0, 1.2), 60, (0.6, 0.7, 1.0), 6)
if __name__ == "__main__":
    import json
    fin = "final" in sys.argv; out = OUT + ("final/" if fin else "t_"); q = 1.0 if fin else 0.4; samples = 36 if fin else 14
    P = json.load(open(OUT + "places.json")) if os.path.exists(OUT + "places.json") else {}
    def start(w, h, n=None):
        w, h = round(w * q), round(h * q); s = reset(w, h, n or samples); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; root = lander(); studio(SUN, 5.5); return s, root, w, h
    def tip(root, deg, about=(0, 0, 1.25)):
        """Turned around its own middle, in the picture plane: 0 is upright, 90 is lying with its engines to the left."""
        root.rotation_euler = (0, math.radians(deg), 0); a = Vector(about); bpy.context.view_layer.update(); root.location = a - root.rotation_euler.to_matrix() @ a
    for sc in [a for a in sys.argv[1:] if a != "final"]:
        t = time.time()
        if sc == "look":
            s = reset(560, 460, 24); lander(); studio(); c = camera((0, -9, 1.3), (0, 0, 1.15), 60)
            for k, loc in dict(front=(0.8, -8.5, 1.5), side=(-6.6, -5.6, 1.0), low=(5.4, -6.4, -0.6), top=(-4.0, -6.5, 5.0)).items(): aim(c, loc, (0, 0, 1.15)); shoot(OUT + f"t_{k}.png")
        elif sc == "cruise":  # braking: on its side, engines first
            s, r, w, h = start(1700, 1250); r.rotation_mode = "XYZ"; tip(r, 78); r.rotation_euler.z += 0.0; c = side(-14, 9.0, lens=54); P[sc] = [[[v / q for v in a[:2]] for a in b] for b in seen(s, c, r, w, h)]; shoot(out + "cruise.png")
        elif sc == "turn":  # a row of states, from lying to upright and further
            s, r, w, h = start(820, 820, 20 if fin else 10); c = side(-12, 9.0, lens=61); P[sc] = {}
            os.makedirs(out + "turn", exist_ok=True)
            for k in range(0, 27, 1 if fin else 6): a = 84 - 4 * k; tip(r, a); P[sc][str(k)] = [[[v / q for v in x[:2]] for x in b] for b in seen(s, c, r, w, h)]; shoot(out + f"turn/{k:02d}.png")
        elif sc == "rush":  # from behind and above, leaning forward, racing to the square
            s, r, w, h = start(1000, 1000); r.rotation_euler = (math.radians(-24), 0, math.radians(20)); e = math.radians(-20); d = Vector((0, math.cos(e), math.sin(e))); c = camera(Vector((0, 0, 1.2)) - d * 9, (0, 0, 1.2), 62); P[sc] = [[[v / q for v in a[:2]] for a in b] for b in seen(s, c, r, w, h)]; shoot(out + "rush.png")
        elif sc == "below":  # the five engines, seen from below
            s, r, w, h = start(1920, 1080, 28 if fin else 12); r.rotation_euler = (0, 0, math.radians(28)); c = camera((-1.15, -3.1, -1.75), (0.02, 0.0, 0.98), 40); P[sc] = [[[v / q for v in a[:2]] for a in b] for b in seen(s, c, r, w, h)]; shoot(out + "below.png")
        json.dump(P, open(OUT + "places.json", "w"), indent=1); print("DONE", sc, round(time.time() - t, 1), flush=True)
