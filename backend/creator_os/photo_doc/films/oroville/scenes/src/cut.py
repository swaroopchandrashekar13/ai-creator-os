"""Two cuts through the ground at Oroville: the hill below the spare wall, and the floor of the ramp.

    python cut.py hill OUT W H SAMPLES [first last]      python cut.py slab OUT W H SAMPLES [first last]
    python cut.py dry OUT W H SAMPLES

Each state is two pictures: `hill05.png` (what stands still) and `hill05-w.png`, which tells for every pixel of the water how far down the stream
it is (red), where across it (green) and what it is (blue: 1 on the ground, 0.5 the face of the cut, 0.25 under the slab). The film pours the
water over the first one with the help of the second (`cut.py` next to `shots.py`). Lengths are metres. The shapes are ours."""
import json
import math
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, light, put, reset  # noqa: E402

WHAT, OUT, W, H, SPP, *PART = sys.argv[1:]
W, H, SPP = int(W), int(H), int(SPP)
RNG = np.random.default_rng(7)


def hills(n: int, seed: int, sizes: tuple[float, ...], most: float = 1.0):
    """Smooth noise as a function of place: a sum of waves, the same for every state."""
    r = np.random.default_rng(seed)
    waves = [(2 * math.pi / s, r.uniform(0, 2 * math.pi, n), r.uniform(0, 2 * math.pi, n), s / sizes[0]) for s in sizes]

    def f(x, y):
        z = np.zeros(np.broadcast(x, y).shape)
        for k, a, p, w in waves:
            for j in range(n):
                z = z + w * np.sin(k * (x * math.cos(a[j]) + y * math.sin(a[j])) + p[j]) / n**0.5
        return most * z / sum(w for *_, w in waves)

    return f


def stuff(name: str, ramp, scale=0.35, bump=0.6, rough=0.9, stretch=(1, 1, 1), fine=2.4, distance=0.18, turn=0.0, cracks=0.0, black=0.10):
    """Earth, rock and concrete: a few colours mixed by noise, with a rough skin. `ramp`: (place, colour) pairs."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    t, mp, a, b, mx, r, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeValToRGB", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = stretch, (0, turn, 0)
    l.new(t.outputs["Object"], mp.inputs[0])
    for q, s, d in ((a, scale, 9), (b, fine, 8)):
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Distortion"].default_value = s, d, 0.6
        l.new(mp.outputs[0], q.inputs["Vector"])
    mx.operation, mx.inputs[1].default_value = "MULTIPLY_ADD", 0.45
    l.new(b.outputs[0], mx.inputs[0])
    s = n.new("ShaderNodeMath")
    s.operation, s.inputs[1].default_value = "MULTIPLY", 0.72
    l.new(a.outputs[0], s.inputs[0])
    l.new(s.outputs[0], mx.inputs[2])
    e = r.color_ramp.elements
    while len(e) < len(ramp):
        e.new(0.5)
    for q, (at, col) in zip(e, ramp):
        q.position, q.color = at, (*col, 1)
    got = mx.outputs[0]
    if cracks:  # joints in the rock: dark lines between crooked blocks, `cracks` is their size in blocks a metre
        v, e2, w = n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMath")
        v.feature, v.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", cracks
        d = n.new("ShaderNodeVectorMath")
        d.operation = "MULTIPLY_ADD"
        l.new(a.outputs["Color"], d.inputs[0])
        d.inputs[1].default_value = (2.2 / cracks,) * 3
        l.new(mp.outputs[0], d.inputs[2])
        l.new(d.outputs[0], v.inputs["Vector"])
        l.new(v.outputs["Distance"], e2.inputs[0])
        e2.inputs["From Max"].default_value, e2.inputs["To Min"].default_value, e2.inputs["To Max"].default_value = 0.11, -black, 0.0
        w.operation = "ADD"
        l.new(got, w.inputs[0])
        l.new(e2.outputs[0], w.inputs[1])
        got = w.outputs[0]
    l.new(got, r.inputs[0])
    l.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.25
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, distance
    l.new(got, bp.inputs["Height"])
    l.new(bp.outputs[0], p.inputs["Normal"])
    return m


def mesh(name: str, v, f, m=None, smooth=True, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        c = me.color_attributes.new("flow", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", np.asarray(uv, np.float32).ravel())
    return put(bpy.data.objects.new(name, me), m)


def sheet(xs, ys, z, name, m, uv=None):
    """A surface over a grid; z has a row for every y."""
    X, Y = np.meshgrid(xs, ys)
    v = np.stack([X, Y, z], -1).reshape(-1, 3)
    n, k = len(xs), len(ys)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    return mesh(name, v, f, m, True, uv)


def face(xs, top, low, name, m, y=0.0):
    """The front of the cut between two lines."""
    n = len(xs)
    v = [(x, y, a) for x, a in zip(xs, top)] + [(x, y, b) for x, b in zip(xs, low)]
    return mesh(name, v, [(i + n, i + n + 1, i + 1, i) for i in range(n - 1) if top[i] - low[i] > 1e-3 or top[i + 1] - low[i + 1] > 1e-3], m, False)


def block(poly, y0, y1, name, m, turn=0.0, about=(0, 0)):
    c, s = math.cos(turn), math.sin(turn)
    poly = [(about[0] + (x - about[0]) * c - (z - about[1]) * s, about[1] + (x - about[0]) * s + (z - about[1]) * c) for x, z in poly]
    n = len(poly)
    o = mesh(name, [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, False)
    import bmesh

    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def stream(path, across, name, kind=1.0, lift=0.0):
    """The water as a ribbon along a line (x, z) and across it from y0 to y1; its colour says where on the ribbon a point is."""
    p = np.asarray(path, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
    k = 9
    v, uv = [], []
    for (x, z), (y0, y1), d in zip(p[:, :2], across, s):
        for j in range(k):
            t = j / (k - 1)
            v.append((x, y0 + (y1 - y0) * t, z + lift))
            uv.append((d / 200, (y0 + (y1 - y0) * t) / 70, kind, 1))
    n = len(p)
    return mesh(name, v, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], None, True, uv)


def stones(where, n, sizes, m, seed=3):
    """Loose rocks: a few shapes, used again and again. `where` gives (x, y, z) for a random number generator."""
    r = np.random.default_rng(seed)
    shapes = []
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
        o = bpy.context.object
        c = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        q = hills(5, 20 + k, (1.6, 0.8, 0.4))
        c *= (1 + 0.38 * q(c[:, 0] + 3 * c[:, 2], c[:, 1] - 2 * c[:, 2]))[:, None] * np.array([1.0, 0.8, 0.62])
        o.data.vertices.foreach_set("co", c.ravel())
        o.data.materials.append(m)
        shapes.append(o.data)
        bpy.data.objects.remove(o)
    for _ in range(n):
        x, y, z = where(r)
        o = put(bpy.data.objects.new("stone", shapes[int(r.integers(5))]))
        g = r.uniform(0, 1) ** 2.2 * (sizes[1] - sizes[0]) + sizes[0]
        o.location, o.scale, o.rotation_euler = (x, y, z + 0.1 * g), (g, g, g), tuple(r.uniform(0, 6.3, 3))


def shoot(name: str, water: list, **places) -> None:
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    s = bpy.context.scene
    bpy.context.view_layer.update()
    note = Path(OUT) / f"{name}.json"
    seen = {k: world_to_camera_view(s, s.camera, Vector(at)) for k, at in places.items()}
    note.write_text(json.dumps({k: [round(v.x, 4), round(1 - v.y, 4)] for k, v in seen.items()}))
    for o in water:
        o.hide_render = True
    s.render.filepath = f"{OUT}/{name}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    # the second picture: only the water shines, everything else hides it where it stands in front
    m = bpy.data.materials.new("flow")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    a, e, o_ = n.new("ShaderNodeAttribute"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    a.attribute_name = "flow"
    l.new(a.outputs["Color"], e.inputs[0])
    l.new(e.outputs[0], o_.inputs[0])
    black = bpy.data.materials.new("black")
    black.use_nodes = True
    b = black.node_tree.nodes
    b.clear()
    h, q = b.new("ShaderNodeEmission"), b.new("ShaderNodeOutputMaterial")
    h.inputs[0].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(h.outputs[0], q.inputs[0])
    for o in s.objects:
        if o.type == "MESH":
            for k in range(max(1, len(o.data.materials))):
                if o in water:
                    o.data.materials.clear()
                    o.data.materials.append(m)
                elif o.data.materials:
                    o.data.materials[k] = black
    for o in water:
        o.hide_render = False
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.use_denoising, c.pixel_filter_type = 1, False, False, "BOX"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "Raw", "None", 0
    s.render.image_settings.color_depth = "16"
    s.render.filepath = f"{OUT}/{name}-w.png"
    bpy.ops.render.render(write_still=True)
    print(name, round(time.time() - t), "s", flush=True)


RED = [(0.36, (0.075, 0.028, 0.014)), (0.50, (0.20, 0.078, 0.034)), (0.62, (0.33, 0.16, 0.075)), (0.78, (0.46, 0.30, 0.17))]
GRASS = [(0.34, (0.030, 0.040, 0.012)), (0.50, (0.085, 0.095, 0.030)), (0.60, (0.16, 0.105, 0.045)), (0.76, (0.27, 0.15, 0.075))]
HARD = [(0.34, (0.030, 0.042, 0.046)), (0.52, (0.085, 0.108, 0.112)), (0.66, (0.17, 0.195, 0.19)), (0.80, (0.30, 0.31, 0.28))]
CONCRETE = [(0.34, (0.20, 0.185, 0.16)), (0.55, (0.34, 0.32, 0.285)), (0.78, (0.46, 0.44, 0.40))]


def sun(target=(30, 8, -10)):
    light("SUN", (-40, -60, 70), target, 3.4, (1.0, 0.90, 0.76), 0.03)
    t = bpy.context.scene.world.node_tree
    w = t.nodes["Background"]
    w.inputs[1].default_value = 0.55
    g, x, r = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB")
    t.links.new(g.outputs["Generated"], x.inputs[0])
    t.links.new(x.outputs[2], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.80, 0.78, 0.74, 1), 0.34, (0.22, 0.30, 0.42, 1)
    t.links.new(r.outputs[0], w.inputs[0])


# ---------------------------------------------------------------- the hill below the wall
HEADS = [70, 66, 62, 58, 54, 50, 46, 42, 38, 34.5, 31, 27.5, 24, 21, 18, 15.5, 11.5, 8.5, 6.0]  # where the hole begins, state by state
LEAN = {17: 0.022, 18: 0.060}
WALL = [(0, -12.4), (0, -0.55), (0.45, -0.12), (1.4, 0.0), (2.6, -0.32), (3.9, -1.15), (5.4, -2.75), (7.2, -5.2), (9.0, -7.5), (10.6, -8.75), (12.0, -9.2), (13.6, -9.35), (13.6, -10.7), (8, -11.2), (6, -12.4)]
rough_ground, rough_edge, rough_deep = hills(7, 1, (22, 9, 3.6, 1.5)), hills(6, 2, (9, 4, 1.7)), hills(6, 3, (30, 12, 5))
LAKE = 0.5  # 1.6 feet above the top of the wall
LOW = -2.6  # and before that. The state "dry" shows it


def hill(k: int, dry: bool = False) -> None:
    LAKE = LOW if dry else globals()["LAKE"]
    s = reset(W, H, SPP, 0.35)
    s.cycles.max_bounces = 4
    h, lean = HEADS[k], LEAN.get(k, 0.0)
    red, grass, hard, conc = stuff("red", RED, 0.24, 1.0, fine=1.9, distance=0.30, cracks=0.9, black=0.05), stuff("grass", GRASS, 0.16, 0.7), stuff("hard", HARD, 0.16, 1.0, stretch=(0.55, 1, 1.7), turn=0.6, cracks=0.42, fine=1.6), stuff("concrete", CONCRETE, 0.25, 0.18, 0.75)
    ground = lambda x, y: -9.75 - 0.165 * (x - 13.6) + 0.75 * rough_ground(x, y) * np.clip((x - 13) / 7, 0.05, 1)
    deep = 8.2
    step = lambda x: np.clip((x - h) / 2.2, 0, 1) ** 0.7

    def dug(x, y):
        """How much of the ground is gone: the hole has a steep head and crumbling sides."""
        side = 11.5 + 0.035 * np.clip(x - h, 0, 60) + 2.4 * rough_edge(x, y * 0.3)
        across = np.clip((side - y) / 2.6, 0, 1)
        across = across * across * (3 - 2 * across)
        head = step(x + 1.3 * rough_edge(y * 1.3, 5.0 + 0 * x) * (y > 0.4))
        return (deep + 0.8 * rough_ground(x * 2 + 40, y * 2)) * head * across

    xs = np.unique(np.concatenate([np.linspace(13.6, 110, 330), np.linspace(max(13.6, h - 3), max(13.6, h) + 5, 90)]))
    ys = np.concatenate([np.linspace(0, 18, 60), np.linspace(18.8, 70, 60)])
    X, Y = np.meshgrid(xs, ys)
    d = dug(X, Y)
    z = ground(X, Y) - d
    top = sheet(xs, ys, z, "ground", grass)
    top.data.materials.append(red)  # where something was washed away, the red earth shows
    n = len(xs)
    gone = (d[:-1, :-1] + d[1:, 1:]) / 2 > 0.35
    top.data.polygons.foreach_set("material_index", gone.reshape(-1).astype(np.int32))
    line = lambda x: -9.75 - 0.165 * (np.asarray(x) - 13.6) - 9.4 + 1.1 * rough_deep(np.asarray(x, float), 0.0)  # where the hard rock begins
    face(xs, z[0], np.minimum(line(xs), z[0]), "soft", red)
    face(xs, line(xs), np.full(n, -60.0), "rock", hard)
    # under the wall and the lake
    xl = np.linspace(-70, 13.6, 160)
    base = np.interp(xl, [-70, -12, -0.5, 0, 6, 8, 13.6], [-15.5, -13.2, -12.6, -12.4, -12.4, -11.2, -10.7])
    low = line(np.maximum(xl, 0)) * 0 + np.interp(xl, [-70, 0, 13.6], [-22, line(0.0), line(13.6)])
    if h < 13.6:  # the hole has come under the wall
        base = np.where(xl > h, np.maximum(low + 0.2, base - (deep - 1.5) * np.clip((xl - h) / 1.6, 0, 1) ** 0.7), base)
        yy = np.linspace(0, 12, 12)
        sheet(xl[xl > h - 0.5], yy, np.repeat(base[xl > h - 0.5][None], 12, 0) + 0.3 * rough_edge(*np.meshgrid(xl[xl > h - 0.5], yy)), "under", red)
    face(xl, base, np.minimum(low, base), "soft2", red)
    face(xl, np.minimum(low, base), np.full(len(xl), -60.0), "rock2", hard)
    ob = block(WALL, 0.0, 70.0, "wall", conc, -lean, (0, -12.4))
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    # the lake: a dark block with a bright surface
    m = bpy.data.materials.new("lake")
    m.use_nodes = True
    nn, ll = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in nn if x.type == "BSDF_PRINCIPLED")
    g, sx, mr, r = nn.new("ShaderNodeNewGeometry"), nn.new("ShaderNodeSeparateXYZ"), nn.new("ShaderNodeMapRange"), nn.new("ShaderNodeValToRGB")
    ll.new(g.outputs["Position"], sx.inputs[0])
    ll.new(sx.outputs[2], mr.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -15, LAKE
    ll.new(mr.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.004, 0.020, 0.028, 1), (0.022, 0.125, 0.150, 1)
    ll.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.10
    wv, wb = nn.new("ShaderNodeTexNoise"), nn.new("ShaderNodeBump")
    wv.inputs["Scale"].default_value, wv.inputs["Detail"].default_value, wb.inputs["Strength"].default_value, wb.inputs["Distance"].default_value = 0.9, 5, 0.25, 0.12
    ll.new(nn.new("ShaderNodeTexCoord").outputs["Object"], wv.inputs["Vector"])
    ll.new(wv.outputs[0], wb.inputs["Height"])
    ll.new(wb.outputs[0], p.inputs["Normal"])
    lx = np.linspace(-70, 0.0, 60)
    block([(-70, -15.5), *[(x, b) for x, b in zip(lx, np.interp(lx, [-70, -12, -0.5, 0], [-15.5, -13.2, -12.6, -12.4]))], (0, LAKE), (-70, LAKE)], 0.0, 70.0, "lake", m)
    stones(lambda q: (lambda x, y: (x, y, float(np.interp(x, xs, z[int(np.argmin(abs(ys - y)))]))))(q.uniform(h + 4, 96) if q.random() < 0.72 else q.uniform(15, 96), q.uniform(0.6, 11) if q.random() < 0.72 else q.uniform(13, 60)), 420, (0.10, 0.85), stuff("stone", HARD, 1.2, 0.5, fine=6))
    # the water: over the wall along its whole length, down the hill, into the hole and on
    c, sn = math.cos(-lean), math.sin(-lean)
    back = lambda x, zz: (x * c - (zz + 12.4) * sn, -12.4 + x * sn + (zz + 12.4) * c)
    w = [(-1.6, LAKE + 0.03), (-0.5, LAKE - 0.02)] + [back(x, zz) for x, zz in ((0.5, 0.27), (1.4, 0.30), (2.7, -0.02), (4.1, -0.86), (5.7, -2.45), (7.5, -4.9), (9.25, -7.2), (10.8, -8.45), (12.1, -8.88), (13.5, -9.0))]
    x0 = max(h, 13.9)
    gx = np.linspace(13.9, 109, 260)
    lip = [(x, float(ground(x, 1.0)) + 0.20) for x in gx if x < x0 - 0.05]
    zt = lip[-1][1] if lip else w[-1][1]
    foot = float(np.interp(x0 + 3.4, xs, z[4])) + 0.35
    fall = [(x0 + 0.05 + 2.9 * t, zt + (foot - zt) * t**1.9) for t in np.linspace(0, 1, 12)]
    rest = [(x, float(np.interp(x, xs, z[4])) + 0.38) for x in gx if x > fall[-1][0] + 0.3]
    path = w + lip + fall + rest
    wide = [(0.02, 70 if x < 14 else max(12.5, 70 - 5.2 * (x - 14)) if x < x0 else 10.2) for x, _ in path]
    ribbon = stream(path, wide, "water")
    camera((57, -82, 26), (27.5, 6, -11.5), 38)
    sun()
    if dry:
        bpy.data.objects.remove(ribbon)
    shoot("hilldry" if dry else f"hill{k:02d}", [] if dry else [ribbon], crest=(1.4, 0, 0.3), toe=(13.4, 0, -10), head=(x0, 1, zt), foot=(fall[-1][0], 4, foot), far=(60, 4, float(np.interp(60, xs, z[4])) + 0.4), wall=(3.0, 0, -8), weak=(24, 0, -14.5), solid=(24, 0, -30), lake=(-30, 0, -5))


# ---------------------------------------------------------------- the floor of the ramp
SLOPE = math.radians(13)
RISE = [0.0, 0.04, 0.10, 0.20, 0.34, 0.54, 0.80, 1.12, 1.50]  # how far the edge of the slab has come up. After that the film shows the real hole
THICK, LONG, DEPTH = 0.40, 6.0, 1.25


def slab(k: int) -> None:
    s = reset(W, H, SPP, 0.45)
    s.cycles.max_bounces = 4
    red, hard, conc = stuff("red", RED, 0.8, 0.9, fine=6, distance=0.07, cracks=2.6, black=0.05), stuff("hard", HARD, 0.45, 1.0, stretch=(0.55, 1, 1.7), turn=0.5, fine=4.5, distance=0.08, cracks=1.1), stuff("concrete", CONCRETE, 0.7, 0.25, 0.8, fine=9, distance=0.02)
    r = RISE[k]
    bumpy = hills(6, 5, (2.4, 1.1, 0.5))
    # everything is built level and then tilted, so that the ramp is easy to write down
    xs = np.linspace(-16, 26, 420)
    floor = np.full(len(xs), -THICK - 0.03)
    ys = np.linspace(0, 14, 40)
    parts = [sheet(xs, ys, np.stack([floor - 0.02 * np.abs(bumpy(xs * 2, y)) for y in ys]), "bed", red)]
    line = -1.9 - 0.45 * bumpy(xs * 0.35, 3.0)
    parts += [face(xs, floor, np.minimum(line, floor), "soft", red), face(xs, np.minimum(line, floor), np.full(len(xs), -30.0), "rock", hard)]
    gap = 0.025
    for a in (-18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0, 24.0):
        for y0, y1 in ((0.0, 6.0 - gap), (6.0 + gap, 12.0)):
            mine = a == 0.0 and y0 == 0.0
            turn = -math.asin(r / LONG) if mine else 0.0
            parts.append(block([(a + gap, 0.0), (a + LONG - gap, 0.0), (a + LONG - gap, -THICK), (a + gap, -THICK)], y0, y1, "slab", conc, turn, (a + LONG - gap, -THICK) if mine else (0, 0)))
    parts.append(block([(-20, -0.3), (30, -0.3), (30, 3.4), (-20, 3.4)], 12.05, 12.5, "side", conc))
    water = []
    over = [(x, 0.03 + (LONG - x) / LONG * r) for x in np.linspace(0.02, LONG, 16)]
    run = [(x, 0.03) for x in np.linspace(-16, -0.35, 30)] + over + [(x, 0.03) for x in np.linspace(LONG + 0.3, 26, 36)]
    depth = [DEPTH * (1 + 0.55 * min(r, 1.2) * math.exp(-(((x + 0.2) / 2.0) ** 2)) - 0.30 * min(r, 1) * math.exp(-(((x - 5.0) / 2.6) ** 2))) for x, _ in run]
    # the face of the water: from the floor (0) to its surface (1)
    p = np.asarray(run, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    v, uv = [], []
    for (x, z), q, e in zip(p, d, depth):
        for j in range(5):
            v.append((x, -0.01, z + e * j / 4))
            uv.append((q / 200, j / 4, 0.5, 1))
    n = len(p)
    f = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n - 1) for j in range(4)]
    water.append(mesh("cut", v, f, None, False, uv))
    water.append(stream([(x, z + e) for (x, z), e in zip(run, depth)], [(0.0, 11.9)] * n, "surface"))
    if r > 0.01:  # what has got under the slab
        x_ = np.linspace(gap, LONG - gap, 20)
        v = [(x, -0.012, z) for x in x_ for z in (-THICK - 0.02, -THICK + (LONG - x) / LONG * r)]
        uv = [(x / 200, t, 0.25, 1) for x in x_ for t in (0.0, 1.0)]
        water.append(mesh("under", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(19)], None, False, uv))
    for o in parts + water:
        o.rotation_euler = (0, SLOPE, 0)
    camera((10.5, -17.5, 6.2), (4.3, 2.2, -1.2), 36)
    sun((4, 0, 0))
    c, q = math.cos(SLOPE), math.sin(SLOPE)
    at = lambda x, y, z: (x * c + z * q, y, -x * q + z * c)
    shoot(f"slab{k:02d}", water, crack=at(0, 0, 0), edge=at(0, 0, r), under=at(1.6, 0, -THICK + 0.35 * r), slab=at(3, 3, 0.5 * r), soil=at(3, 0, -1.2), joint=at(0, 6, 0))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if WHAT == "dry":
        hill(0, True)
        sys.exit()
    n = {"hill": len(HEADS), "slab": len(RISE)}[WHAT]
    a, b = (int(PART[0]), int(PART[1])) if PART else (0, n - 1)
    for k in range(a, b + 1):
        {"hill": hill, "slab": slab}[WHAT](k)
