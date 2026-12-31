"""What a flood leaves of a quarter of old houses: brick and lime, tiled roofs, wooden balconies, and brown water between them.   python street.py OUT W H SAMPLES [wide|tall]

It stands for the five thousand homes of 12 July 1961, because no free photograph of that day could be found. It copies no real street and no photograph, it shows no
people, and the film calls it a reconstruction for as long as it is on the screen. The water comes down the street towards the viewer; board.torrent makes it move."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402
from wet import cloud, many, maps, sheet, sky, step  # noqa: E402

OUT, W, H, SPP = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
VIEW = sys.argv[5] if len(sys.argv) > 5 else "wide"
OUT.mkdir(parents=True, exist_ok=True)
s = reset(W, H, SPP, 0.0)
s.cycles.max_bounces, s.cycles.glossy_bounces, s.cycles.diffuse_bounces = 4, 2, 2
GROUND = -2.4                                                # the water stands this high in the street, and is the zero of all heights
R = np.random.default_rng(61)


def plaster(name, col):
    """Old lime wash: patches, streaks under the eaves, and the brown line that the water has left."""
    m = mat(name, col, 0.92, bump=0.55, scale=3.0, detail=9)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    g, sep = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ")
    big, fine, up = (n.new("ShaderNodeTexNoise") for _ in range(3))
    for t, scale, detail in ((big, 0.45, 8), (fine, 2.6, 10), (up, 0.8, 6)):
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        l.new(g.outputs["Position"], t.inputs["Vector"])
    worn = n.new("ShaderNodeValToRGB")
    worn.color_ramp.elements[0].position, worn.color_ramp.elements[1].position = 0.56, 0.62
    brick = n.new("ShaderNodeMixRGB")
    brick.inputs[1].default_value, brick.inputs[2].default_value = (*col, 1), (0.155, 0.062, 0.036, 1)
    dirt = n.new("ShaderNodeMixRGB")
    dirt.blend_type = "MULTIPLY"
    dirt.inputs[0].default_value = 0.75
    a = n.new("ShaderNodeMath")
    a.operation = "MULTIPLY_ADD"                             # how wet: height plus a ragged edge
    a.inputs[1].default_value = 1.6
    line = n.new("ShaderNodeMapRange")
    line.inputs["From Min"].default_value, line.inputs["From Max"].default_value = 1.75, 2.05
    line.inputs["To Min"].default_value, line.inputs["To Max"].default_value = 0.86, 0.0
    mud = n.new("ShaderNodeMixRGB")
    mud.inputs[2].default_value = (0.105, 0.064, 0.036, 1)
    for x, y in ((g.outputs["Position"], sep.inputs[0]), (big.outputs[0], worn.inputs[0]), (worn.outputs[0], brick.inputs[0]), (brick.outputs[0], dirt.inputs[1]), (fine.outputs[0], dirt.inputs[2]),
                 (up.outputs[0], a.inputs[0]), (sep.outputs[2], a.inputs[2]), (a.outputs[0], line.inputs[0]), (line.outputs[0], mud.inputs[0]), (dirt.outputs[0], mud.inputs[1]), (mud.outputs[0], p.inputs["Base Color"])):
        l.new(x, y)
    return m


LIME = [plaster("lime%d" % i, c) for i, c in enumerate(((0.52, 0.47, 0.37), (0.50, 0.36, 0.17), (0.33, 0.40, 0.38), (0.47, 0.42, 0.36), (0.42, 0.24, 0.17)))]
TILE = mat("tile", (0.170, 0.058, 0.030), 0.80, bump=0.5, scale=9.0, detail=8, rough_var=0.12)
WOOD = mat("wood", (0.060, 0.034, 0.020), 0.75, bump=0.4, scale=14.0, stretch=(1, 1, 0.12))
DARK = mat("dark", (0.006, 0.005, 0.004), 0.9)
RUBBLE = mat("rubble", (0.150, 0.075, 0.046), 0.95, bump=0.9, scale=5.0, detail=9)
LEAF = mat("leaf", (0.026, 0.046, 0.014), 0.85, bump=0.9, scale=2.5, detail=9)


def mesh(name, v, f, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(q) for q in v], [], [tuple(q) for q in f])
    me.update()
    return put(bpy.data.objects.new(name, me), m)


def box(x0, x1, y0, y1, z0, z1, m, turn=(0, 0, 0)):
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    d = np.abs(np.array([x1 - x0, y1 - y0, z1 - z0])) / 2
    v = [(a * d[0], b * d[1], e * d[2]) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
    o = mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    o.location, o.rotation_euler = c, turn
    return o


def wall(p0, u, wide, high, holes, m, top=None, cell=0.2):
    """A wall from p0 along u, with real openings; `top` breaks it off along a ragged line."""
    a, b = max(2, round(wide / cell)), max(2, round(high / cell))
    xs, zs = np.linspace(0, wide, a + 1), np.linspace(0, high, b + 1)
    v = [(p0[0] + u[0] * x, p0[1] + u[1] * x, p0[2] + z) for z in zs for x in xs]
    f = []
    for j in range(b):
        for i in range(a):
            x, z = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(q[0] < x < q[1] and q[2] < z < q[3] for q in holes) or (top is not None and z > top(x)):
                continue
            k = j * (a + 1) + i
            f.append((k, k + 1, k + a + 2, k + a + 1))
    o = mesh("wall", v, f, m)
    d = o.modifiers.new("t", "SOLIDIFY")
    d.thickness, d.offset = 0.34, 0
    return o


def roof(x0, x1, y0, y1, z0, rise, seed, gone=0.18, turn=None):
    """Two slopes of tiles over a house that stands along y. Some tiles are missing, and the laths show."""
    r = np.random.default_rng(seed)
    for side in (0, 1):
        n, k = max(8, round((y1 - y0) / 0.075)), 26
        t, y = np.meshgrid(np.linspace(0, 1, k + 1), np.linspace(y0 - 0.35, y1 + 0.35, n + 1), indexing="ij")
        mid = (x0 + x1) / 2
        edge = (x0 - 0.7) if side == 0 else (x1 + 0.7)
        x = mid + (edge - mid) * t
        z = z0 + rise * (1 - t * (abs(edge - mid) / abs((x0 if side == 0 else x1) - mid)))
        z = z + 0.045 * np.abs(np.sin(np.pi * y / 0.23)) + 0.05 * ((t * k / 1.0) % 2.0 < 1.0) + 0.09 * cloud(y, t * 9, 2.4, seed) - 0.10 * np.sin(np.pi * (y - y0) / (y1 - y0))
        v = np.stack([x, y, z], 2).reshape(-1, 3)
        hole = many(y, t * 7 + 40 * side, 2.2, seed + 9, 3) > 1.15 - 2.2 * gone
        f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(k) for j in range(n) if not hole[i, j]]
        slid = turn and side == turn[0]                      # this slope has come down into the street
        c = v.mean(0) if slid else np.zeros(3)
        o = mesh("roof", v - c, f, TILE)
        if slid:
            o.rotation_euler, o.location = turn[1], c + np.array(turn[2])
            continue
        for y_ in np.arange(y0, y1, 0.8):                    # rafters
            L = math.hypot(edge - mid, rise)
            a = math.atan2(rise, edge - mid)
            box(mid + (edge - mid) / 2 - L / 2, mid + (edge - mid) / 2 + L / 2, y_ - 0.05, y_ + 0.05, z0 + rise * 0.42 - 0.12, z0 + rise * 0.42, WOOD, (0, a if side == 0 else a, 0))
    for y_ in (y0, y1):                                      # gables
        v = [(x0, y_, z0), (x1, y_, z0), ((x0 + x1) / 2, y_, z0 + rise)]
        o = mesh("gable", v, [(0, 1, 2)], LIME[int(r.integers(5))])
        d = o.modifiers.new("t", "SOLIDIFY")
        d.thickness = 0.3


def house(front, y0, wide, deep, high, side, colour, seed, balcony=False, ruin=None):
    """One house at the street. side: 1 to the right of it, -1 to the left. ruin(x): how high what is left of its front stands."""
    r = np.random.default_rng(seed)
    m = LIME[colour]
    top = high - GROUND
    holes, n = [], max(2, round(wide / 2.6))
    for j in range(n):
        c = (j + 0.5) * wide / n
        holes.append((c - 0.5, c + 0.5, 0.0 if j == n // 2 else 1.1, 2.35))
        holes.append((c - 0.48, c + 0.48, 3.75, 5.25))
    back = front + side * deep
    wall((front, y0, GROUND), (0, 1), wide, top, holes, m, ruin)
    side_top = (lambda x: ruin(0.0 if side else 0) + 0.8 * float(cloud(np.array(x), np.array(seed * 1.0), 1.3, 5))) if ruin else None
    for y_ in (y0, y0 + wide):
        wall((front, y_, GROUND), (side, 0), deep, top, [(deep / 2 - 0.5, deep / 2 + 0.5, 3.75, 5.25)], m, side_top)
    wall((back, y0, GROUND), (0, 1), wide, top, [], m, (lambda x: ruin(x) + 1.5) if ruin else None)
    box(front + side * 0.6, back - side * 0.3, y0 + 0.3, y0 + wide - 0.3, GROUND + 3.0, GROUND + 3.2, WOOD)
    box(front + side * 2.4, front + side * 2.6, y0 + 0.3, y0 + wide - 0.3, GROUND, GROUND + (top if not ruin else 3.0), DARK)
    for a, b, c, d in holes:                                 # frames, and shutters that hang open
        if ruin and d > ruin((a + b) / 2):
            continue
        for u0, u1, w0, w1 in ((a - 0.07, a + 0.03, c, d), (b - 0.03, b + 0.07, c, d), (a - 0.07, b + 0.07, d - 0.02, d + 0.12)):
            box(front - side * 0.22, front + side * 0.1, y0 + u0, y0 + u1, GROUND + w0, GROUND + w1, WOOD)
        if c > 3 and r.random() < 0.8:
            q = r.uniform(0.5, 1.4)
            for e in (a, b):
                box(front - side * (0.24 + 0.46), front - side * 0.24, y0 + e - 0.025, y0 + e + 0.025, GROUND + c, GROUND + d - 0.05, WOOD, (0, 0, (q - 1.0) * (1 if e == a else -1)))
        elif c > 3:
            box(front + side * 0.02, front + side * 0.06, y0 + a, y0 + b, GROUND + c, GROUND + d, WOOD)
    if balcony and not ruin:
        z = GROUND + 3.35
        box(front - side * 1.25, front, y0 + 0.2, y0 + wide - 0.2, z, z + 0.14, WOOD)
        for y_ in np.linspace(y0 + 0.3, y0 + wide - 0.3, max(3, round(wide / 1.9)) + 1):
            box(front - side * 1.25, front - side * 1.13, y_ - 0.06, y_ + 0.06, z, high + 0.05, WOOD)
            box(front - side * 1.1, front, y_ - 0.05, y_ + 0.05, z - 0.45, z, WOOD, (0, side * 0.35, 0))
        for h_ in (0.35, 0.65, 0.95):
            box(front - side * 1.22, front - side * 1.16, y0 + 0.3, y0 + wide - 0.3, z + h_, z + h_ + 0.06, WOOD)
        for y_ in np.arange(y0 + 0.4, y0 + wide - 0.3, 0.22):
            box(front - side * 1.21, front - side * 1.17, y_, y_ + 0.05, z, z + 0.95, WOOD)
    a, b = sorted((front - side * (1.2 if balcony else 0.2), back))
    return a, b


def heap(x, y, rx, ry, high, seed):
    """What is left of walls: a heap of brick and earth with beams in it."""
    n = 80
    X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    d = np.hypot(X, Y)
    Z = GROUND + (high - GROUND) * np.clip(1.05 - d, 0, None) ** 0.8 * (1 + 0.35 * many(X, Y, 0.35, seed, 4)) + 0.10 * many(X, Y, 0.08, seed + 5, 3)
    v = np.stack([x + rx * X, y + ry * Y, Z], 2).reshape(-1, 3)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    mesh("heap", v, f, RUBBLE)
    r = np.random.default_rng(seed)
    for _ in range(9):
        a, b, L = r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7), r.uniform(1.6, 3.8)
        px, py = x + rx * a, y + ry * b
        box(px - 0.07, px + 0.07, py - 0.08, py + 0.08, -0.7, L - 0.7, WOOD, (r.uniform(-1.1, 1.1), r.uniform(-1.1, 1.1), r.uniform(0, 3)))
    for _ in range(60):
        a, b = r.normal(0, 0.42, 2)
        q = r.uniform(0.10, 0.30)
        z = GROUND + (high - GROUND) * max(0.0, 1.05 - math.hypot(a, b)) ** 0.8 + 0.05
        box(x + rx * a - q, x + rx * a + q, y + ry * b - q * 0.6, y + ry * b + q * 0.6, z - q * 0.35, z + q * 0.35, RUBBLE, tuple(r.uniform(-0.6, 0.6, 3)))


# ---------------------------------------------------------------- the street, from near to far; the water comes from the far end
def full(front, y0, wide, deep, high, side, colour, seed, balcony=False, rise=2.2, gone=0.15, turn=None):
    a, b = house(front, y0, wide, deep, high, side, colour, seed, balcony)
    roof(a, b, y0, y0 + wide, high, rise, seed, gone, turn)


jag = lambda seed, lo, hi: (lambda x: lo + (hi - lo) * (0.5 + 0.55 * float(many(np.array(x * 1.0), np.array(seed * 3.0), 2.4, seed, 4))))
full(6.2, -9.0, 9.5, 7.5, 3.9, 1, 0, 3, True)
house(6.8, 1.2, 8.0, 7.0, 3.9, 1, 4, 5, ruin=jag(5, 2.2, 5.4))
heap(5.2, 5.2, 4.6, 4.4, 0.75, 7)
full(6.4, 10.2, 8.5, 8.0, 4.2, 1, 1, 9, True, gone=0.24)
full(7.2, 19.6, 10.0, 8.0, 3.8, 1, 2, 11)
full(6.6, 30.5, 9.0, 8.0, 4.6, 1, 3, 13, True)
full(7.4, 40.5, 11.0, 8.0, 3.9, 1, 0, 15)
full(-7.6, -7.0, 8.0, 7.5, 4.3, -1, 1, 21, True, gone=0.22)
full(-7.0, 1.8, 9.0, 7.0, 3.7, -1, 2, 23, False, gone=0.30, turn=(1, (0.16, 0.20, 0.07), (2.3, 0.3, -3.2)))
house(-7.6, 11.6, 9.0, 7.0, 4.0, -1, 3, 25, ruin=jag(25, 1.4, 5.0))
heap(-6.4, 16.0, 4.4, 5.0, 0.95, 27)
full(-7.0, 21.6, 9.0, 8.0, 4.4, -1, 0, 29, True)
full(-7.8, 31.5, 10.0, 8.0, 3.8, -1, 4, 31)
full(-7.0, 42.5, 10.0, 8.0, 4.5, -1, 1, 33, True)
for j in range(26):                                          # the quarter behind them, seen as roofs
    side = 1 if j % 2 else -1
    row, y = 1 + j // 14, 2 + 9.5 * ((j // 2) % 7) + R.uniform(-2, 2)
    x = side * (19 + 11 * (row - 1) + R.uniform(-1, 1))
    full(x, y, R.uniform(7, 10), 7.5, R.uniform(3.4, 5.4), side, int(R.integers(5)), 50 + j)
for j in range(16):                                          # and across the end of the street
    x = -46 + 6.2 * j + R.uniform(-1, 1)
    y = 62 + R.uniform(0, 16)
    full(x, y, 8, 7, R.uniform(3.2, 5.6), 1, int(R.integers(5)), 90 + j)

r = np.random.default_rng(4)
for j in range(46):                                          # trees
    far = j < 34
    x, y = (r.uniform(-75, 75), r.uniform(84, 125)) if far else (r.choice([-1, 1]) * r.uniform(17, 30), r.uniform(6, 60))
    z, q = r.uniform(4, 8), r.uniform(3, 5.5) * (1.3 if far else 0.8)
    for _ in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=q * r.uniform(0.5, 0.8), location=(x + r.normal(0, q * 0.45), y + r.normal(0, q * 0.45), z + r.normal(0, q * 0.3)))
        o = bpy.context.object
        o.data.materials.append(LEAF)
        co = np.empty(3 * len(o.data.vertices), np.float32)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        k = 1 + 0.16 * many(co[:, 0] + 3 * co[:, 2], co[:, 1] - 2 * co[:, 2], 1.1, j, 5)
        o.data.vertices.foreach_set("co", (co * k[:, None]).ravel().astype(np.float32))
    box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, GROUND, z, WOOD)

for x, y, a in ((4.6, 13.0, 0.10), (4.9, 34.0, -0.03)):     # a line of poles, one of them pushed over
    box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, GROUND, 6.6, WOOD, (a * 0.6, -a * 1.6, 0))
    box(x - 0.95 - a * 7, x + 0.95 - a * 7, y - 0.05 - a * 3, y + 0.05 - a * 3, 5.7, 5.85, WOOD, (0, -a * 1.6, 0))

hills = lambda x, y: -4 + 34 * np.exp(-(((x + 90) / 95) ** 2 + ((y - 420) / 90) ** 2)) + 24 * np.exp(-(((x - 150) / 120) ** 2 + ((y - 460) / 90) ** 2)) + 1.6 * many(x, y, 22.0, 3)
sheet("hills", np.arange(-500, 500, 6.0), np.arange(180, 600, 6.0), hills, LEAF)
waves = lambda x, y: 0.10 * many(x, y * 0.5, 3.6, 71, 5) + 0.05 * np.sin(1.3 * y + 1.7 * cloud(x, y, 4.0, 77))
xs = np.concatenate([np.arange(-500, -30, 9.0), np.arange(-30, 30, 0.16), np.arange(30, 500, 9.0)])
ys = np.concatenate([np.arange(-40, 40, 0.16), np.arange(40, 130, 0.6), np.arange(130, 640, 10.0)])
sheet("water", xs, ys, waves, mat("water", (0.150, 0.096, 0.056), 0.22, bump=0.35, scale=2.2, detail=7, spec=0.45))

bg = sky(s, 2.5)
light("SUN", (-50, -60, 120), (0, 10, 0), 2.2, (1.0, 0.96, 0.90), 0.7)
s.view_settings.exposure = 0.35
c = camera((-1.2, -17.0, 5.6), (0.3, 14.0, 0.9), 27) if VIEW == "wide" else camera((-0.6, -19.0, 6.8), (0.2, 12.0, 1.6), 25)
c.data.clip_end = 3000
bpy.context.view_layer.update()
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
print(f"picture {shoot(str(OUT / f'street_{VIEW}.jpg')):.0f} s", flush=True)
maps(s, bg, c, OUT, "street", VIEW)
