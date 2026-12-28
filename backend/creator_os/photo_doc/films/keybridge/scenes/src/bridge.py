"""The Francis Scott Key Bridge at night, before it fell, and the Dali.    python bridge.py VIEW LIGHT OUT.png W H SAMPLES

VIEW is where the camera stands (`VIEWS`), LIGHT which lights are on: `night` is the sky, the town and the lamps on the road, `ship` only the
lights of the ship, `blue` and `red` only the police car. The film adds these pictures up, so a light goes out by leaving its picture away.

x runs along the bridge, to the north; the ship comes from +y. Metres, water at 0. Main span 1,200 feet, side spans 722, clearance 185, top
358 (NTSB, MIR-25-40, and the shape of the truss measured on a US Navy photograph). Simplified, and the film says so."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402
from mathutils import Vector  # noqa: E402

VIEW, LIGHT, OUT, W, H, SPP = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
MAIN, SIDE, HALF = 183.0, 403.0, 11.5  # the main piers, the ends of the truss, half the width between its two planes
WARM, COOL = (1.0, 0.66, 0.34), (0.80, 0.90, 1.0)
R = random.Random(4)


def deck(x):
    """How high the road is."""
    x = abs(x)
    return 58.5 - 10.0 * (x / SIDE) ** 2 if x < SIDE else 48.5 - 0.0445 * (x - SIDE)


def top(x):
    x = abs(x)
    return deck(x) + (50.5 - 14.0 * (x / MAIN) ** 1.8 if x < MAIN else 36.5 - 18.0 * ((x - MAIN) / (SIDE - MAIN)) ** 0.9)


def low(x):
    x = abs(x)
    return deck(x) + (23.0 - 47.0 * (x / MAIN) ** 3.2 if x < MAIN else -2.2 - 21.8 * max(0.0, 1 - (x - MAIN) / 58) ** 1.7)


class Bars:
    """Many square bars in one mesh."""

    def __init__(self):
        self.v, self.f = [], []

    def bar(self, a, b, w, h=None):
        a, b, h = Vector(a), Vector(b), h or w
        d = (b - a).normalized()
        s = d.cross(Vector((0, 0, 1)))
        s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
        u = s.cross(d).normalized()
        n = len(self.v)
        self.v += [p + s * (i * w / 2) + u * (j * h / 2) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.f += [(n, n + 1, n + 2, n + 3), (n + 7, n + 6, n + 5, n + 4)] + [(n + i, n + 4 + i, n + 4 + (i + 1) % 4, n + (i + 1) % 4) for i in range(4)]

    def box(self, lo, hi):
        n = len(self.v)
        self.v += [Vector((x, y, z)) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
        self.f += [(n + 3, n + 2, n + 1, n), (n + 4, n + 5, n + 6, n + 7)] + [(n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i) for i in range(4)]

    def done(self, name, m):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(x) for x in self.v], [], self.f)
        me.update()
        return put(bpy.data.objects.new(name, me), m)


def glowing(name, col, power):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e, o = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*col, 1), power
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def lamp(p, m, r, watt=0.0, col=WARM, soft=0.4):
    """Something that shines: a small ball that is seen, and the light that it gives."""
    k = Bars()
    k.box((p[0] - r, p[1] - r, p[2] - r), (p[0] + r, p[1] + r, p[2] + r))
    k.done("lamp", m)
    if watt:
        light("POINT", p, (p[0], p[1], 0), watt, col, soft)


s = reset(W, H, SPP, 0.0)
s.view_settings.view_transform, s.view_settings.look = "Raw", "None"
s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.color_depth = "OPEN_EXR", "RGB", "16"
s.cycles.sample_clamp_indirect = 3.0
NIGHT, SHIP = LIGHT in ("night", "empty", "gone"), LIGHT == "ship"
GONE = 575.0 if LIGHT == "gone" else None  # `gone`: without what fell, from the south end of the truss to here

# ---------------------------------------------------------------- sky and water
n, l = s.world.node_tree.nodes, s.world.node_tree.links
if NIGHT:
    t, sep, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(t.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.030, 0.024, 0.021, 1)  # the town behind the horizon
    e[1].position, e[1].color = 0.55, (0.0011, 0.0019, 0.0046, 1)
    q = e.new(0.09)
    q.color = (0.0085, 0.0095, 0.0145, 1)
    l.new(r.outputs[0], n["Background"].inputs[0])
    light("SUN", (300, -700 if VIEW == "side" else 700, 420), (0, 0, 0), {"side": 0.42, "bow": 0.10}.get(VIEW, 0.26), (0.62, 0.76, 1.0), 0.05)
else:
    n["Background"].inputs[0].default_value = (0, 0, 0, 1)

m = bpy.data.materials.new("water")
m.use_nodes = True
n, l = m.node_tree.nodes, m.node_tree.links
p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.0040, 0.0060, 0.0080, 1), 0.10
t, a, b, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeBump"))
a.inputs["Scale"].default_value, a.inputs["Detail"].default_value = 0.16, 6
l.new(t.outputs["Object"], a.inputs["Vector"])
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.42, 1.0
l.new(a.outputs[0], bp.inputs["Height"])
l.new(bp.outputs[0], p.inputs["Normal"])
k = Bars()
k.v, k.f = [Vector(q) for q in ((-15000, -15000, 0), (15000, -15000, 0), (15000, 15000, 0), (-15000, 15000, 0))], [(0, 1, 2, 3)]
k.done("water", m)

# ---------------------------------------------------------------- the bridge
steel = mat("steel", (0.30, 0.33, 0.35), 0.55)
concrete = mat("concrete", (0.36, 0.33, 0.29), 0.85, bump=0.2, scale=0.6)
asphalt = mat("asphalt", (0.050, 0.050, 0.052), 0.72, bump=0.35, scale=6.0, rough_var=0.12)
white, yellow = mat("white", (0.72, 0.72, 0.70), 0.6), mat("yellow", (0.72, 0.50, 0.08), 0.6)
steps = [-SIDE + (SIDE - MAIN) * i / 14 for i in range(15)] + [-MAIN + 2 * MAIN * i / 24 for i in range(1, 25)] + [MAIN + (SIDE - MAIN) * i / 14 for i in range(1, 15)]
k = Bars()
for y in (-HALF, HALF):
    for i, (x, z) in enumerate(zip(steps, steps[1:])):
        first, last = i == 0, i == len(steps) - 2
        k.bar((x, y, low(x)), (z, y, low(z)), 1.0, 1.2)
        if first or last:  # the slanted posts at the two ends
            k.bar((x if first else z, y, low(x if first else z)), (z if first else x, y, top(z if first else x)), 1.0, 1.2)
        else:
            k.bar((x, y, top(x)), (z, y, top(z)), 1.0, 1.2)
            k.bar(*((x, y, low(x)), (z, y, top(z))) if i % 2 else ((x, y, top(x)), (z, y, low(z))), 0.62)
        if i:
            k.bar((x, y, low(x)), (x, y, top(x)), 0.50)
        if low(z) > deck(z) + 2:
            k.bar((z, y, low(z)), (z, y, deck(z)), 0.22)
for i, (x, z) in enumerate(zip(steps[1:-1], steps[2:-1])):  # what holds the two planes apart
    k.bar((x, -HALF, top(x)), (x, HALF, top(x)), 0.5)
    k.bar((x, -HALF, top(x)), (z, HALF, top(z)), 0.35)
    k.bar((x, HALF, top(x)), (z, -HALF, top(z)), 0.35)
    if top(x) - deck(x) > 20:
        k.bar((x, -HALF, deck(x) + 11), (x, HALF, deck(x) + 11), 0.5)
        k.bar((x, -HALF, deck(x) + 11), (x, 0, top(x)), 0.3)
        k.bar((x, HALF, deck(x) + 11), (x, 0, top(x)), 0.3)
    if low(x) < deck(x) - 5:
        k.bar((x, -HALF, low(x)), (x, HALF, low(x)), 0.6)
if not GONE:
    k.done("truss", steel)
END, START = 1330.0, -1330.0
k, road = Bars(), Bars()
xs = [START + 20 * i for i in range(int((END - START) / 20) + 1)]
for x, z in zip(xs, xs[1:]):
    if GONE and -SIDE - 5 < z and x < GONE:
        continue
    road.bar((x, 0, deck(x) - 0.5), (z, 0, deck(z) - 0.5), 19.0, 1.0)
    for y in (-9.2, 9.2):
        k.bar((x, y, deck(x) + 0.42), (z, y, deck(z) + 0.42), 0.35, 0.95)
    k.bar((x, 0, deck(x) + 0.40), (z, 0, deck(z) + 0.40), 0.45, 0.80)
    if abs(x) >= SIDE - 1:
        for y in (-7.5, 7.5):
            k.bar((x, y, deck(x) - 2.6), (z, y, deck(z) - 2.6), 0.5, 3.4)
road.done("road", asphalt)
k.done("walls", concrete)
k, g = Bars(), Bars()
for i in range(int((END - START) / 12)):
    x = START + 12 * i
    if GONE and -SIDE - 5 < x < GONE:
        continue
    for y in (-4.6, 4.6):
        k.bar((x, y, deck(x) + 0.012), (x + 3.6, y, deck(x + 3.6) + 0.012), 0.16, 0.012)
for x, z in zip(xs, xs[1:]):
    if GONE and -SIDE - 5 < z and x < GONE:
        continue
    for y in (-8.5, 8.5):
        k.bar((x, y, deck(x) + 0.012), (z, y, deck(z) + 0.012), 0.16, 0.012)
    for y in (-0.9, 0.9):
        g.bar((x, y, deck(x) + 0.012), (z, y, deck(z) + 0.012), 0.16, 0.012)
k.done("lines", white)
g.done("lines2", yellow)
k = Bars()
for x in (-MAIN, MAIN) if not GONE else ():
    for y in (-1, 1):
        k.bar((x, y * 17, 0), (x, y * HALF, low(x) - 1), 7.5, 7.5)
    k.bar((x, -HALF, low(x) - 4), (x, HALF, low(x) - 4), 5, 6)
    k.box((x - 14, -26, -2), (x + 14, 26, 3.2))
piers = [x * q for q in (1,) for x in (-SIDE, SIDE)] + [q * (SIDE + 86 * i) for q in (-1, 1) for i in range(1, 11)]
for x in piers:
    if GONE and -SIDE + 1 < x < GONE:
        continue
    high = deck(x) - 4.5
    for y in (-1, 1):
        k.bar((x, y * 10.5, 0), (x, y * 9, high), 4.4, 4.4)
    for z in (0.33, 0.66, 0.985):
        k.bar((x, -9.5, high * z), (x, 9.5, high * z), 3.4, 3.6)
k.done("piers", concrete)

# ---------------------------------------------------------------- its lamps, the road crew and the town
if NIGHT:
    bulb, red_, far, tail = glowing("bulb", WARM, 46), glowing("red", (1.0, 0.05, 0.03), 40), glowing("town", (1.0, 0.72, 0.42), 1.6), glowing("tail", (1.0, 0.55, 0.12), 30)
    poles, i = Bars(), 0
    x = START + 30
    while x < END:
        y = 9.6 if i % 2 else -9.6
        z = deck(x)
        if GONE and -SIDE < x < GONE:
            x, i = x + 46, i + 1
            continue
        if abs(x) > SIDE + 5:
            poles.bar((x, y, z), (x, y, z + 11), 0.22)
        poles.bar((x, y, z + 11), (x, y * 0.72, z + 11.4), 0.16)
        lamp((x, y * 0.70, z + 11.2), bulb, 0.24, 3200.0)
        x, i = x + 46, i + 1
    poles.done("poles", steel)
    for x in (-SIDE + 16, -MAIN, 0, MAIN, SIDE - 16) if not GONE else ():
        for y in (-HALF, HALF):
            lamp((x, y, top(x) + 1.4), red_, 0.45, 60.0, (1.0, 0.05, 0.03))
    for x in (-60, 60) if not GONE else ():
        lamp((x, 0, low(x) - 1.5), glowing("green", (0.1, 1.0, 0.4), 12), 0.35, 0)
    cars, black = Bars(), mat("car", (0.55, 0.55, 0.52), 0.35)
    for x in (92, 104, 118, 131, 484, 497, 548) if VIEW != "side" else ():  # spans 18, 20 and 22, as in the report; from the side the film draws them
        z = deck(x)
        cars.box((x - 2.6, -7.8, z + 0.5), (x + 2.6, -5.7, z + 1.6))
        cars.box((x - 1.6, -7.7, z + 1.6), (x + 1.0, -5.8, z + 2.3))
        lamp((x + 2.0, -6.7, z + 2.6), tail, 0.17, 110.0, (1.0, 0.55, 0.12))
    cars.done("cars", black)
    k = Bars()
    for _ in range(760):  # the town, all around
        q, far_ = R.uniform(0, 2 * math.pi), R.uniform(4200, 9000)
        r = far_ * 0.00033 * R.uniform(0.7, 1.7)
        x, y, z = far_ * math.cos(q), far_ * math.sin(q), R.uniform(3, 60 if R.random() < 0.18 else 22)
        k.box((x - r, y - r, z - r), (x + r, y + r, z + r))
    k.done("town", far)
    k = Bars()
    for q in range(120):  # and the land it stands on
        a0, a1 = 2 * math.pi * q / 120, 2 * math.pi * (q + 1) / 120
        n_ = len(k.v)
        k.v += [Vector((9100 * math.cos(w), 9100 * math.sin(w), z)) for w in (a0, a1) for z in (0, 18 + 14 * math.sin(q * 0.7) + 9 * math.sin(q * 1.9))]
        k.f += [(n_, n_ + 2, n_ + 3, n_ + 1)]
    k.done("land", mat("land", (0.010, 0.010, 0.010), 0.9))

# ---------------------------------------------------------------- the ship: 300 metres long, 48 wide, the bow towards -y
BOW = {"behind": (-60.0, 330.0), "close": (-166.0, 60.0), "bow": (0.0, 110.0), "car": (-120.0, 130.0), "side": (-168.0, 8.0) if LIGHT in ("ship", "mask") else None}.get(VIEW)


def ship(x0, y0):
    hull, deck_, house = mat("hull", (0.020, 0.065, 0.170), 0.42), mat("deck", (0.16, 0.055, 0.035), 0.7), mat("house", (0.74, 0.74, 0.71), 0.5)
    v, f, N = [], [], 60
    for i in range(N + 1):  # how wide it is, metre by metre from the bow
        q = 300.0 * i / N
        wide = 24.0 * min(1.0, (q / 62) ** 0.62) * (1.0 if q < 262 else 1 - 0.20 * ((q - 262) / 38) ** 2)
        line_ = 24.0 * max(0.0, min(1.0, ((q - 9) / 96))) ** 0.75
        high = 15.5 + 5.0 * max(0.0, 1 - q / 46)
        v += [(x0 - line_, y0 + q, -1), (x0 - wide, y0 + q, high), (x0 + wide, y0 + q, high), (x0 + line_, y0 + q, -1)]
    for i in range(N):
        a_ = 4 * i
        f += [(a_, a_ + 4, a_ + 5, a_ + 1), (a_ + 2, a_ + 6, a_ + 7, a_ + 3)]
    f.append((4 * N, 4 * N + 1, 4 * N + 2, 4 * N + 3))
    me = bpy.data.meshes.new("hull")
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.update()
    put(bpy.data.objects.new("hull", me), hull)
    me = bpy.data.meshes.new("deck")
    me.from_pydata([(x, y, z - 1.2) for i in range(N + 1) for x, y, z in (v[4 * i + 1], v[4 * i + 2])], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)])
    me.update()
    put(bpy.data.objects.new("deck", me), deck_)
    paints = [mat(f"box{j}", c, 0.55) for j, c in enumerate(((0.36, 0.045, 0.035), (0.30, 0.30, 0.29), (0.055, 0.13, 0.26), (0.62, 0.36, 0.06), (0.20, 0.055, 0.04), (0.12, 0.17, 0.17)))]
    stacks = [Bars() for _ in paints]
    rows = [y for y in (28 + 14.2 * j for j in range(19)) if not 196 < y < 224]
    for y in rows:
        across = 17 if y > 55 else 13 if y > 40 else 11
        tall = 5 if y < 40 else 6 if y < 60 else 7
        for c in range(across):
            x = x0 + (c - (across - 1) / 2) * 2.55
            for z in range(tall - (R.random() < 0.35)):
                j = R.choices(range(6), (38, 20, 14, 8, 14, 6))[0]
                stacks[j].box((x - 1.2, y0 + y, 17.6 + 2.62 * z), (x + 1.2, y0 + y + 12.4, 17.6 + 2.62 * z + 2.52))
    [q.done("stack", m_) for q, m_ in zip(stacks, paints)]
    k = Bars()
    k.box((x0 - 16, y0 + 199, 15), (x0 + 16, y0 + 213, 45))
    k.box((x0 - 24, y0 + 199, 45), (x0 + 24, y0 + 208, 49))
    k.box((x0 - 4, y0 + 203, 49), (x0 + 4, y0 + 207, 56))
    k.box((x0 - 8, y0 + 262, 15), (x0 + 8, y0 + 276, 46))
    k.box((x0 - 0.5, y0 + 9, 20), (x0 + 0.5, y0 + 10, 34))
    k.done("house", house)
    if SHIP:
        w_, win, red = glowing("ship", COOL, 70), glowing("window", (1.0, 0.86, 0.62), 5), glowing("port", (1.0, 0.04, 0.03), 60)
        green = glowing("star", (0.05, 1.0, 0.35), 60)
        k = Bars()
        for z in (47.2,):
            k.box((x0 - 23, y0 + 198.85, z - 0.55), (x0 + 23, y0 + 198.95, z + 0.55))
        for z in (21, 24, 27, 30, 33, 36, 39, 42):
            for j in range(13):
                if R.random() < 0.42:
                    k.box((x0 - 14.4 + 2.4 * j, y0 + 198.85, z - 0.4), (x0 - 13.4 + 2.4 * j, y0 + 198.95, z + 0.4))
            for side in (-1, 1):
                for j in range(4):
                    if R.random() < 0.5:
                        x = x0 + side * 16.05
                        k.box((min(x, x + side * 0.1), y0 + 201 + 3 * j, z - 0.4), (max(x, x + side * 0.1), y0 + 202 + 3 * j, z + 0.4))
        k.done("windows", win)
        lamp((x0, y0 + 9.5, 34.6), w_, 0.55, 5200.0, COOL)
        lamp((x0, y0 + 205, 57), w_, 0.55, 3500.0, COOL)
        lamp((x0 + 24, y0 + 203, 50), red, 0.5, 300.0, (1.0, 0.05, 0.03))  # she sails towards -y, so her port side is +x
        lamp((x0 - 24, y0 + 203, 50), green, 0.5, 300.0, (0.05, 1.0, 0.35))
        for side in (-1, 1):
            for y in (44, 80, 116, 152, 188, 230, 268, 290):
                lamp((x0 + side * 23.0, y0 + y, 19.6), w_, 0.24, 2600.0, COOL)
            for y in (60, 130, 198, 262):
                lamp((x0 + side * 13, y0 + y - 1.2, 41.5 if y != 198 else 51), w_, 0.24, 4200.0, COOL)
            lamp((x0 + side * 7, y0 + 24, 22), w_, 0.24, 2600.0, COOL)


if BOW and LIGHT != "empty":  # `empty` is the night without the ship: the film moves it
    ship(*BOW)

# ---------------------------------------------------------------- where the camera stands
if VIEW == "car":
    """A road on the shore at the north end, and a car that stands across it. The real place was on the approach itself, from where nobody sees the
    bridge from the side: a liberty that the film's text admits. South is ahead, and the ship comes from the right."""
    eye, q = Vector((1040, 440, 9.0)), math.radians(200.5)
    on, side = Vector((math.cos(q), math.sin(q), 0)), Vector((math.sin(q), -math.cos(q), 0))  # ahead, and to the right
    at = lambda a_, b_, z: eye + on * a_ + side * b_ + Vector((0, 0, z - eye.z))
    k, w_, r_ = Bars(), Bars(), Bars()
    for b0 in range(-120, 121, 20):
        k.bar(at(9, b0, 7.0), at(9, b0 + 20, 7.0), 17.0, 0.6)
        for a_ in (1.2, 16.6):
            w_.bar(at(a_, b0, 7.31), at(a_, b0 + 20, 7.31), 0.16, 0.012)
        for j in (0, 10):
            w_.bar(at(9, b0 + j, 7.31), at(9, b0 + j + 3.2, 7.31), 0.16, 0.012)
        r_.bar(at(19.5, b0, 8.02), at(19.5, b0 + 20, 8.02), 0.12, 0.34)
        for j in (0, 5, 10, 15):
            r_.bar(at(19.6, b0 + j, 7.0), at(19.6, b0 + j, 8.1), 0.16)
    k.done("street", asphalt)
    w_.done("street-lines", white)
    r_.done("rail", mat("rail", (0.42, 0.43, 0.44), 0.45, metal=0.3))
    k = Bars()
    k.bar(at(21, -400, 6.2), at(21, 400, 6.2), 34, 1.2)
    k.done("grass", mat("grass", (0.020, 0.026, 0.012), 0.95, bump=1.0, scale=3.0))
    if NIGHT:
        for b0, a_ in ((-22, 20.5), (30, 20.5)):
            poles = Bars()
            poles.bar(at(a_, b0, 7), at(a_, b0, 17), 0.20)
            poles.bar(at(a_, b0, 17), at(a_ - 2.4, b0, 17.4), 0.14)
            poles.done("poles", steel)
            lamp(tuple(at(a_ - 2.5, b0, 17.2)), glowing("near", WARM, 46), 0.18, 1300.0)
    if LIGHT in ("blue", "red"):
        k = -0.55 if LIGHT == "blue" else 0.55
        light("AREA", tuple(at(1.2, k, 9.2)), tuple(at(40, k * 6, 7.6)), 420, (0.05, 0.16, 1.0) if LIGHT == "blue" else (1.0, 0.03, 0.02), 0.4)
    camera(tuple(eye), tuple(at(1000, 0, 38.0)), 44)
elif VIEW == "behind":
    camera((150, 960, 250), (-52, 130, 22), 27)
elif VIEW == "close":
    camera((260, 470, 130), (-140, 20, 36), 30)
elif VIEW == "bow":
    camera((112, -190, 8), (2, 60, 29), 31)
elif VIEW == "side":  # the whole bridge from the seaward side, north on the right
    camera((250, -5200, 330), (250, 0, 44), 36 / (1760 / 5210))
s.camera.data.clip_end = 40000
if LIGHT == "mask":  # where the ship is, for the film to put it in front of what lies behind it
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    one, none = glowing("one", (1, 1, 1), 1.0), glowing("none", (0, 0, 0), 0.0)
    for o in s.objects:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(one if o.name.split(".")[0] in ("hull", "deck", "stack", "house") else none)
print(VIEW, LIGHT, round(shoot(OUT)), "s", flush=True)
import numpy as np  # noqa: E402

im = bpy.data.images.load(OUT)
a = np.empty(W * H * im.channels, np.float32)
im.pixels.foreach_get(a)
np.save(OUT.replace(".exr", ".npy"), a.reshape(H, W, im.channels)[::-1, :, 2::-1].astype(np.float16))
