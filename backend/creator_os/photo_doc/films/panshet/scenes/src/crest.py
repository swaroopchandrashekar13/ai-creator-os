"""The top of the dam before dawn.   python crest.py OUT W H SAMPLES STATES [wide|tall|thumb] [--day] [--mask]

STATES is a list like 0,7,14: how far the middle has sunk, in decimetres. The lake lies on the left, two metres under the road where nothing has sunk; the valley falls away
on the right. The sinking part is as wide as the handbook says, thirty metres between two cracks, and 1.4 metres deep at the end. No people."""
import math
import random
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"), str(Path(__file__).resolve().parent)]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from places import note  # noqa: E402

OUT, W, H, SPP = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
STATES = [int(x) for x in sys.argv[5].split(",")]
VIEW = sys.argv[6] if len(sys.argv) > 6 and not sys.argv[6].startswith("-") else "wide"
DAY = "--day" in sys.argv
NAME = {"wide": "day", "tall": "tallday", "thumb": "thumbday"}[VIEW] if DAY else VIEW
LAKE, A, B, ROAD = -2.0, 24.0, 54.0, 4.2          # the lake, the two cracks along the dam, half the width of the road
rng, R = np.random.default_rng(8), random.Random(5)
s = reset(W, H, SPP, 1.25 if not DAY else 0.1)
s.cycles.max_bounces, s.cycles.glossy_bounces, s.cycles.diffuse_bounces = 4, 3, 2

# ---------------------------------------------------------------- the sky: clouds of a monsoon morning, brightest low over the lake
w = s.world.node_tree
bg = w.nodes["Background"]
tc, sep, ramp, noise, mix = (w.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeTexNoise", "ShaderNodeMixRGB"))
mp = w.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1.2, 1.2, 4.0)
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 2.4, 7
k = 1.0 if not DAY else 3.4
e = ramp.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.115 * k, 0.150 * k, 0.190 * k, 1)
e[1].position, e[1].color = 0.55, (0.014 * k, 0.022 * k, 0.036 * k, 1)
m0 = e.new(0.16)
m0.color = (0.060 * k, 0.084 * k, 0.115 * k, 1)
mix.blend_type = "MULTIPLY"
mix.inputs[0].default_value = 0.75
for a, b in ((tc.outputs["Generated"], sep.inputs[0]), (sep.outputs[2], ramp.inputs[0]), (tc.outputs["Generated"], mp.inputs[0]), (mp.outputs[0], noise.inputs["Vector"]),
             (ramp.outputs[0], mix.inputs[1]), (noise.outputs[0], mix.inputs[2]), (mix.outputs[0], bg.inputs[0])):
    w.links.new(a, b)
bg.inputs[1].default_value = 1.9


# ---------------------------------------------------------------- the ground
def cloud(x, y, size, seed):
    """Value noise, about -1 to 1."""
    q = np.random.default_rng(seed).uniform(-1, 1, (512, 512))
    u, v = x / size + 1000, y / size + 1000
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda m, n: q[(j + n) % 512, (i + m) % 512]
    return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def edge(x, seed):
    """Where a crack runs: how far it leaves its straight line at x."""
    o = np.zeros_like(np.asarray(x, float))
    return 0.62 * cloud(x, o + 3.3, 1.9, seed) + 0.24 * cloud(x, o, 0.55, seed + 5) + 0.10 * cloud(x, o, 0.17, seed + 9)


def sag(y, x=0.0, deep=1.4):
    """How far the ground has gone down at y: a broken edge at each crack, and deepest in the middle."""
    a, b = y - A - edge(x, 21), B + edge(x, 22) - y
    side = lambda d: 0.46 * step(-0.03, 0.13, d) + 0.54 * step(0.0, 9.5, d)
    return deep * side(a) * side(b)


def height(x, y, deep):
    e = np.abs(x) - ROAD
    z = np.where(x < 0, -np.maximum(0, e) / 2.4, -np.maximum(0, e) / 1.75)
    z = z - 0.10 * step(-0.9, 0.0, e) * (e < 2)
    rough = 0.10 * cloud(x, y, 3.1, 1) + 0.055 * cloud(x, y, 1.05, 2) + 0.030 * cloud(x, y, 0.36, 3) + 0.014 * cloud(x, y, 0.13, 4)
    z = z + rough * (0.55 + 0.75 * step(-0.4, 1.0, e))
    for c in (-1.35, 1.25):                                   # two ruts of carts and lorries
        z = z - 0.085 * np.exp(-(((x - c - 0.18 * cloud(y, y * 0, 9.0, 9)) / 0.26) ** 2)) * (0.7 + 0.5 * cloud(x, y, 2.0, 12))
    k = min(1.0, deep / 0.25)
    for d in (y - A - edge(x, 21), B + edge(x, 22) - y):      # the cracks
        z = z - 0.75 * k * np.exp(-(((d + 0.02) / (0.055 + 0.045 * deep)) ** 2))
    for c, seed, q in ((A + 2.6, 23, 0.5), (B - 2.4, 24, 0.55), (A - 1.9, 25, 0.35), (A + 5.6, 27, 0.35)):   # finer ones beside them
        d = y - c - edge(x, seed)
        z = z - 0.34 * q * max(0.0, deep - 0.35) * np.exp(-((d / 0.055) ** 2)) * step(-0.2, 0.3, cloud(x, y * 0, 2.6, seed + 40))
    return z - sag(y, x, deep)


def sheet(name, xs, ys, z, m):
    X, Y = np.meshgrid(xs, ys)
    v = np.stack([X, Y, z(X, Y)], 2).reshape(-1, 3)
    a, b = len(xs), len(ys)
    i = (np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]).ravel()
    f = np.stack([i, i + 1, i + a + 1, i + a], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    return put(bpy.data.objects.new(name, me), m)


def earth():
    m = mat("earth", (0.20, 0.095, 0.050), 0.50, bump=0.9, scale=26, rough_var=0.30, detail=9)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    t, x, c = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = 1.7, 9
    c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (0.070, 0.031, 0.017, 1), (0.30, 0.150, 0.080, 1)
    c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = 0.32, 0.72
    l.new(t.outputs["Object"], x.inputs["Vector"])
    l.new(x.outputs[0], c.inputs[0])
    l.new(c.outputs[0], p.inputs["Base Color"])
    y, v = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    y.inputs["Scale"].default_value, y.inputs["Detail"].default_value = 0.55, 4
    v.color_ramp.elements[0].position, v.color_ramp.elements[1].position = 0.44, 0.60
    v.color_ramp.elements[0].color, v.color_ramp.elements[1].color = (0.10, 0.10, 0.10, 1), (0.62, 0.62, 0.62, 1)
    l.new(t.outputs["Object"], y.inputs["Vector"])
    l.new(y.outputs[0], v.inputs[0])
    l.new(v.outputs[0], p.inputs["Roughness"])
    return m


soil = earth()
near = {"wide": -9.0, "tall": -9.0, "thumb": -4.0}[VIEW]
ys = np.concatenate([np.arange(near, 16, 0.055), np.arange(16, 62, 0.05), np.arange(62, 110, 0.22), np.arange(110, 330, 1.2)])
xs = np.concatenate([np.arange(-30, -9, 0.45), np.arange(-9, 7.5, 0.06), np.arange(7.5, 16, 0.20), np.arange(16, 95, 1.1)])

# ---------------------------------------------------------------- the lake, and what lies beyond
water = mat("water", (0.020, 0.028, 0.030), 0.07, bump=0.55, scale=0.55, detail=6, spec=0.6, stretch=(1.0, 0.55, 1))
me = bpy.data.meshes.new("lake")
me.from_pydata([(-1600, -60, LAKE), (3.2, -60, LAKE), (3.2, 1200, LAKE), (-1600, 1200, LAKE)], [], [(0, 1, 2, 3)])
put(bpy.data.objects.new("lake", me), water)
for (x0, x1, y, z, seed, haze) in ((-1500, 260, 1150, 74, 5, 1.0), (-900, -150, 640, 34, 6, 0.62), (70, 560, 520, 26, 7, 0.55), (120, 1100, 900, 72, 8, 0.85)):
    hill = mat("hill", (0.012, 0.017, 0.017), 0.95, emit=(0.30, 0.42, 0.55), strength=0.058 * haze)   # the haze between here and there
    n = 220
    X = np.linspace(x0, x1, n)
    u = np.linspace(0, 1, n)
    Z = -46 + (z + 46) * np.clip(np.sin(np.pi * u), 0, 1) ** 0.55 * (0.86 + 0.20 * cloud(X, X * 0, (x1 - x0) / 5, seed) + 0.05 * cloud(X, X * 0, (x1 - x0) / 38, seed + 3))
    v = [(a, y, -70) for a in X] + [(a, y + 40, b) for a, b in zip(X, Z)]
    me = bpy.data.meshes.new("hill")
    me.from_pydata(v, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    put(bpy.data.objects.new("hill", me), hill)

me = bpy.data.meshes.new("valley")
me.from_pydata([(60, -200, -46), (2500, -200, -46), (2500, 2500, -46), (60, 2500, -46)], [], [(0, 1, 2, 3)])
put(bpy.data.objects.new("valley", me), mat("valley", (0.010, 0.014, 0.012), 0.9, emit=(0.30, 0.42, 0.55), strength=0.030))

# ---------------------------------------------------------------- lamps on poles, along the valley's side
pole, tin = mat("pole", (0.10, 0.065, 0.040), 0.8, bump=0.4, scale=30), mat("tin", (0.10, 0.10, 0.10), 0.45, 0.8)
fire = mat("fire", (1, 0.6, 0.25), 0.5, emit=(1.0, 0.50, 0.17), strength=60 if not DAY else 5)
LAMPS = [(3.75, 7.0), (-3.75, 20.5), (3.7, 30.5), (3.75, 46.0), (-3.75, 57.5), (3.7, 74.0), (3.7, 96.0), (-3.6, 122.0), (3.7, 152.0)]


def rod(a, b, r, m, n=10):
    a, b = np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    p = np.cross(u, (0, 0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0, 0))
    p /= np.linalg.norm(p)
    q = np.cross(u, p)
    v = [tuple(c + r * (math.cos(6.2832 * i / n) * p + math.sin(6.2832 * i / n) * q)) for c in (a, b) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new("rod")
    me.from_pydata(v, [], f)
    return put(bpy.data.objects.new("rod", me), m)


def lamps(deep):
    made = []
    for x, y in LAMPS:
        z = float(height(np.array(x), np.array(y), deep))
        lean = 0.10 * math.sin(y * 3.1)
        made.append(rod((x, y, z - 0.4), (x + lean, y, z + 1.75), 0.035, pole))
        made.append(rod((x + lean, y, z + 1.66), (x + lean - math.copysign(0.42, x), y, z + 1.62), 0.02, pole))
        cx = x + lean - math.copysign(0.40, x)
        made += [rod((cx, y, z + 1.18), (cx, y, z + 1.24), 0.095, tin, 16), rod((cx, y, z + 1.50), (cx, y, z + 1.56), 0.080, tin, 16), rod((cx, y, z + 1.56), (cx, y, z + 1.63), 0.012, tin)]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.068, location=(cx, y, z + 1.36))
        o = bpy.context.object
        o.scale = (1, 1, 1.5)
        o.data.materials.append(fire)
        made += [o, light("POINT", (cx, y, z + 1.36), (0, 0, 0), 330 if not DAY else 8, (1.0, 0.56, 0.24), 0.07)]
    return made


# ---------------------------------------------------------------- bags of earth: thrown into the hole, and a heap that waits
jute = mat("jute", (0.43, 0.30, 0.165), 0.95, bump=1.0, scale=95, detail=2)
def pillow(seed, n=26):
    """A filled sack: fat in the middle, flat at its seams, with corners that stand out."""
    t = np.linspace(-1, 1, n)
    U, V = np.meshgrid(t, t)
    fat = np.sqrt(np.clip((1 - np.abs(U) ** 3.2) * (1 - np.abs(V) ** 2.8), 0, 1))
    X, Y = 0.40 * U * (1 - 0.10 * (1 - V**2) * np.abs(U) ** 3), 0.245 * V * (1 - 0.12 * (1 - U**2) * np.abs(V) ** 3)
    lump = 1 + 0.34 * cloud(U + seed, V, 0.62, 60 + seed) + 0.12 * cloud(U, V + seed, 0.21, 70 + seed)
    v, f = [], []
    for side in (1, -1):
        k = len(v)
        v += np.stack([X, Y, side * 0.118 * fat * lump * (1.0 if side > 0 else 0.72)], 2).reshape(-1, 3).tolist()
        for j in range(n - 1):
            for i in range(n - 1):
                q = [k + j * n + i, k + j * n + i + 1, k + (j + 1) * n + i + 1, k + (j + 1) * n + i]
                f.append(q if side > 0 else q[::-1])
    me = bpy.data.meshes.new("sack")
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(jute)
    return me


SACKS = [pillow(n) for n in range(6)]


def bags(deep):
    made, top = [], {}
    spots = [(R.gauss(-1.5, 1.05), R.gauss(39, 6.8)) for _ in range(int(170 * max(0.0, deep - 0.2) / 1.2))]
    heap = [(R.gauss(2.75, 0.55), R.gauss(20.6, 1.0)) for _ in range(46)]
    R.seed(77)
    for x, y in spots + heap:
        x = max(-3.6, min(3.6, x))
        key = (round(x / 0.62), round(y / 0.80))
        z = float(height(np.array(x), np.array(y), deep)) + 0.08 + 0.17 * top.get(key, 0)
        top[key] = top.get(key, 0) + 1
        o = bpy.data.objects.new("bag", SACKS[R.randrange(6)])
        o.location, o.rotation_euler = (x, y, z), (R.gauss(0, 0.13), R.gauss(0, 0.13), R.uniform(0, 3.14))
        put(o)
        made.append(o)
    return made


if DAY:
    light("SUN", (-20, 60, 40), (0, 40, 0), 1.6, (0.86, 0.92, 1.0), 0.6)
else:
    light("AREA", (-40, 60, 34), (0, 40, 0), 5200, (0.50, 0.66, 1.0), 46, 60).visible_glossy = False
if VIEW == "wide":
    c = camera((1.55, 11.6, 3.75), (-1.35, 36.0, -1.75), 29)
elif VIEW == "tall":
    c = camera((0.35, 10.5, 5.0), (-1.1, 36.0, -2.0), 30)
else:
    c = camera((2.6, 13.5, 1.75), (-1.15, 38.5, -1.05), 36)
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
OUT.mkdir(parents=True, exist_ok=True)
bpy.context.view_layer.update()


def seen(x, y, z) -> list[float]:
    v = world_to_camera_view(s, c, Vector((float(x), float(y), float(z))))
    return [round(v.x, 4), round(1 - v.y, 4)]


def places(deep) -> dict:
    """The two cracks, the road between them (where it is and where it was), the water's edge and the lamps, all in parts of the picture."""
    x = np.linspace(-ROAD - 1.2, ROAD - 0.1, 26)
    on = lambda u, v, d: float(height(np.array(u), np.array(v), d))
    out = {n: [seen(u, v, on(u, v, 0.0) + 0.03) for u, v in zip(x, line)] for n, line in (("crack1", A + edge(x, 21)), ("crack2", B - edge(x, 22)))}
    y = np.linspace(A - 6, B + 10, 60)
    for u, n in ((-ROAD, "left"), (0.0, "middle"), (ROAD, "right")):
        out[n] = [seen(u, v, on(u, v, deep)) for v in y]
        out[n + "0"] = [seen(u, v, on(u, v, 0.0)) for v in y]
    out["water"] = [seen(-ROAD - 1.0, v, LAKE) for v in y]
    out["low"] = [seen(0, 39, on(0, 39, deep)), seen(0, 39, on(0, 39, 0.0)), seen(0, 39, LAKE)]
    out["edge"] = [seen(-ROAD, 39, on(-ROAD, 39, deep)), seen(-ROAD, 39, on(-ROAD, 39, 0.0)), seen(-ROAD, 39, LAKE)]
    out["lamps"] = [seen(u, v, on(u, v, deep) + 1.36) for u, v in LAMPS]
    return out


def lake_mask():
    """White where the lake is seen, black everywhere else: only there may the film move the water."""
    keep = [(o, [q.material for q in o.material_slots]) for o in bpy.data.objects if o.type == "MESH"]
    white, black = mat("white", (0, 0, 0), 1.0, emit=(1, 1, 1), strength=6), mat("black", (0, 0, 0), 1.0)
    for o, m in keep:
        for q in o.material_slots:
            q.material = white if o.name.startswith("lake") else black
    lamps_ = [o for o in bpy.data.objects if o.type == "LIGHT"]
    for o in lamps_:
        o.hide_render = True
    b, bounces, up = bg.inputs[1].default_value, s.cycles.max_bounces, s.view_settings.exposure
    bg.inputs[1].default_value, s.cycles.max_bounces, s.view_settings.exposure, s.cycles.samples = 0, 0, 0, 8
    shoot(str(OUT / f"{NAME}_lake.jpg"))
    bg.inputs[1].default_value, s.cycles.max_bounces, s.view_settings.exposure, s.cycles.samples = b, bounces, up, SPP
    for o in lamps_:
        o.hide_render = False
    for o, m in keep:
        for q, old in zip(o.material_slots, m):
            q.material = old


for n in STATES:
    deep = n / 10
    R.seed(77)
    made = [sheet("ground", xs, ys, lambda x, y: height(x, y, deep), soil), *lamps(deep), *bags(deep)]
    note(f"{NAME}{n:02d}", places(deep))
    if "--mask" in sys.argv:
        lake_mask()                                       # of the last state; the water's edge hardly moves
    t = shoot(str(OUT / f"{NAME}{n:02d}.jpg"))
    print(f"{NAME}{n:02d} {t:.0f} s", flush=True)
    for o in made:
        d = o.data
        bpy.data.objects.remove(o)
        if d and d.users == 0 and isinstance(d, bpy.types.Mesh) and d not in SACKS:
            bpy.data.meshes.remove(d)
