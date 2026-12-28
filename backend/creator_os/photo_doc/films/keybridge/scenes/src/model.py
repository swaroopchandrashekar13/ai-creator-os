"""The bridge as a model of sticks on a table, and two ships.    python model.py small|big COLLAPSE.npz OUT_FOLDER W H SAMPLES [FIRST LAST STEP]

`small`: a ship as large as the one of 1980 runs against a pillar, and the pillar holds. `big`: one ten times as heavy, and then what `collapse.py` has worked
out. Numbered pictures, 30 a second. One unit is ten metres. No people and no cars are on this bridge."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, light, mat, put, reset  # noqa: E402

WHAT, SIM, OUT, W, H, SPP = sys.argv[1], sys.argv[2], Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
d = np.load(SIM)
Q, ALIVE, LOOSE, BARS, SEATS, ROAD, N = d["q"] / 10, d["alive"], d["loose"], d["bars"], d["seats"], d["road"], int(d["n"])
LET_GO, M = float(d["let_go"]), len(BARS)
MEET = 2.4  # the big ship reaches the pillar after so many seconds; the small one, too
BEFORE = MEET - (LET_GO - 0.45)  # when the simulation starts
LONG = {"small": 5.2, "big": BEFORE + 7.6}[WHAT]
R = random.Random(2)

s = reset(W, H, SPP, 0.0)
s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 96
s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 3, 1, 2
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.040, 0.046, 0.058, 1)

wood, dark, card = mat("wood", (0.74, 0.50, 0.27), 0.55, bump=0.15, scale=9), mat("joint", (0.42, 0.24, 0.11), 0.5), mat("card", (0.10, 0.105, 0.115), 0.7)
stone, water, table = mat("stone", (0.66, 0.61, 0.52), 0.8, bump=0.3, scale=4), mat("water", (0.012, 0.085, 0.165), 0.12, bump=0.35, scale=1.1, detail=4), mat("table", (0.17, 0.085, 0.040), 0.42, bump=0.2, scale=0.9, stretch=(0.25, 6, 1))


def box_mesh(name, count, m):
    me = bpy.data.meshes.new(name)
    f = [(a + 8 * i, b + 8 * i, c + 8 * i, e + 8 * i) for i in range(count) for a, b, c, e in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
    me.from_pydata([(0, 0, 0)] * (8 * count), [], f)
    return put(bpy.data.objects.new(name, me), m)


def bars_at(a, b, w):
    """The eight corners of every stick from a to b."""
    u = b - a
    n = np.linalg.norm(u, axis=1, keepdims=True)
    u = np.where(n > 1e-6, u / np.maximum(n, 1e-6), (0, 0, 1.0))
    side = np.cross(u, (0.0, 1.0, 0.0))
    q = np.linalg.norm(side, axis=1, keepdims=True)
    side = np.where(q > 0.05, side / np.maximum(q, 1e-6), (1.0, 0, 0))
    up = np.cross(side, u)
    w = np.where(n > 1e-6, np.asarray(w, float).reshape(-1, 1), 0) / 2
    return np.stack([p + i * w * side + j * w * up for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3)


def solid(name, lo, hi, m, parent=None, bevel=0.0):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = put(bpy.data.objects.new(name, me), m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 2
    if parent:
        o.parent = parent
    return o


solid("water", (-62, -30, -0.5), (62, 46, 0.0), water, bevel=0.2)
solid("table", (-200, -120, -2.0), (200, 160, -0.5), table)
solid("wall", (-300, 150, -2), (300, 151, 200), mat("wall", (0.030, 0.034, 0.042), 0.9))

# the pillars; the one that will be hit turns about the edge of its foot
PIER = []
for i, j in enumerate(SEATS):
    x, h = Q[0][j]
    o = bpy.data.objects.new("pier", None)
    s.collection.objects.link(o)
    o.location = (x, -1.9, 0)
    thick = 0.42 if i in (1, 2) else 0.30
    for y in (-1.0, 1.0):
        leg = solid("leg", (-thick, y - 0.42 + 1.9, 0), (thick, y + 0.42 + 1.9, h - 0.18), stone, o, 0.06)
    solid("cap", (-thick - 0.12, 0.35, h - 0.75), (thick + 0.12, 3.45, h - 0.16), stone, o, 0.06)
    if i in (1, 2):
        solid("foot", (-1.0, 0.1, 0), (1.0, 3.7, 0.45), stone, o, 0.08)
    PIER.append(o)

Y = 1.15
thick = np.array([0.30, 0.17, 0.19, 0.24, 0.09])[BARS[:, 2]]
sticks = box_mesh("sticks", 2 * M + 4 * M, wood)
cross = box_mesh("cross", 2 * N, wood)
road = box_mesh("road", M, card)
knots = box_mesh("knots", 2 * N, dark)
low_top = np.ones(N, bool)
lean = np.random.default_rng(4).uniform(0.5, 1.3, len(Q[0]))


def show(k):
    q, alive, loose, q0 = Q[k], ALIVE[k], LOOSE[k], Q[0]
    fall = np.concatenate([np.clip(q0[:N, 1] - q[:N, 1], 0, None) / q0[:N, 1], np.zeros(2 * M)])
    home = np.where(loose >= 0, loose, 0)
    fall[N:] = fall[home]
    y = -1.5 * fall * np.concatenate([lean[:N], lean[home]])
    P = [np.stack([q[:, 0], y + side * Y, q[:, 1]], 1) for side in (-1, 1)]
    a, b, kind = BARS.T
    A, B, w = [], [], []
    for p in P:
        A.append(np.where(alive[:, None], p[a], 0))
        B.append(np.where(alive[:, None], p[b], 0))
        w.append(thick)
    for p in P:
        for side in (0, 1):
            i = 2 * np.arange(M) + side
            on = (~alive) & (loose[i] >= 0)
            A.append(np.where(on[:, None], p[np.where(on, loose[i], 0)], 0))
            B.append(np.where(on[:, None], p[N + i], 0))
            w.append(thick)
    sticks.data.vertices.foreach_set("co", bars_at(np.concatenate(A), np.concatenate(B), np.concatenate(w)).ravel())
    cross.data.vertices.foreach_set("co", np.concatenate([bars_at(P[0][:N], P[1][:N], np.full(N, 0.15)), np.zeros((8 * N, 3))]).ravel())
    on = alive & (kind == 3)
    c0, c1 = (P[0][a] + P[1][a]) / 2, (P[0][b] + P[1][b]) / 2
    flat = np.zeros((M * 8, 3))
    for i in np.flatnonzero(on):
        up = np.array((0, 0, 0.16))
        ends = (P[0][a[i]], P[1][a[i]], P[1][b[i]], P[0][b[i]])
        flat[8 * i : 8 * i + 8] = [e + z for z in (up, up + (0, 0, 0.07)) for e in ends]
    road.data.vertices.foreach_set("co", flat.ravel())
    ball = np.concatenate([P[0][:N], P[1][:N]])
    knots.data.vertices.foreach_set("co", bars_at(ball - (0.17, 0, 0), ball + (0.17, 0, 0), np.full(2 * N, 0.36)).ravel())
    for o in (sticks, cross, road, knots):
        o.data.update()


def ship(long, wide, high, rows, hull_, tall):
    o = bpy.data.objects.new("ship", None)
    s.collection.objects.link(o)
    v, f, n = [], [], 24
    for i in range(n + 1):
        t = i / n
        half = wide / 2 * min(1.0, (t / 0.2) ** 0.6)
        h = high * (1 + 0.35 * max(0.0, 1 - t / 0.15))
        v += [(-half * 0.55, long * t, 0.02), (-half, long * t, h), (half, long * t, h), (half * 0.55, long * t, 0.02)]
    f = [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(n) for j in range(3)] + [(4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
    me = bpy.data.meshes.new("hull")
    me.from_pydata(v, [], f)
    put(bpy.data.objects.new("hull", me), hull_).parent = o
    paints = [mat(f"c{j}", c, 0.5) for j, c in enumerate(((0.60, 0.07, 0.05), (0.62, 0.62, 0.58), (0.06, 0.20, 0.42), (0.80, 0.46, 0.06), (0.08, 0.30, 0.20)))]
    step = long * 0.80 / rows
    for i in range(rows):
        y = long * 0.13 + step * i
        if 0.62 < i / rows < 0.70:
            solid("house", (-wide * 0.42, y, high), (wide * 0.42, y + step * 0.86, high + tall * 1.75), mat("white", (0.80, 0.80, 0.77), 0.5), o, 0.04)
            continue
        across = 5 if wide > 3 else 3
        w_ = wide * 0.92 / across
        for c in range(across):
            for z in range(3 - (R.random() < 0.4) - (i == 0)):
                h = tall / 3
                solid("box", (-wide * 0.46 + w_ * c + 0.02, y, high + h * z), (-wide * 0.46 + w_ * (c + 1) - 0.02, y + step * 0.88, high + h * (z + 1) - 0.02), R.choice(paints), o)
    return o


BIG = WHAT == "big"
boat = ship(30.0, 4.8, 1.55, 14, mat("blue", (0.015, 0.075, 0.24), 0.35), 1.9) if BIG else ship(11.9, 1.9, 0.75, 7, mat("green", (0.03, 0.16, 0.12), 0.35), 0.75)
boat.location.x = Q[0][SEATS[1]][0] + (1.35 if BIG else 0.0)
HITS = 1.9  # where its bow meets the pillar's foot


def move(t):
    """Where the ship and the pillar are, t seconds after the start of the shot."""
    k = t - MEET
    speed = 4.4
    if BIG:
        y = HITS - speed * k if k < 0 else HITS - 4.6 * (1 - math.exp(-k * 1.05))
        fall = 0.0
        if k > 0:
            w, a, step = 0.42, 0.0, 0.004
            for _ in range(int(k / step)):
                w += step * 0.72 * math.sin(min(a, 1.5))
                a = min(a + w * step, math.pi / 2)
            fall = a
        return y, fall
    y = HITS - speed * k if k < 0 else HITS + 0.55 * (1 - math.exp(-k * 2.2))
    return y, 0.0 if k < 0 else 0.035 * math.exp(-k * 2.6) * math.sin(k * 17)


light("AREA", (-60, 30, 62), (-6, 0, 3), 74000, (1.0, 0.90, 0.76), 26)
light("AREA", (30, -90, 60), (0, 0, 4), 60000, (0.62, 0.78, 1.0), 34)
light("AREA", (-20, 100, 30), (-10, 0, 5), 22000, (1.0, 0.74, 0.50), 20)
for o in s.objects:
    if o.type == "LIGHT":
        o.visible_glossy = o.location.y > 25  # or the water shows a window that is not there
EYE = (-60.0, 45.0, 15.5)
if H > W:  # for the Shorts: from the near end along the bridge, the ship comes in from the left
    EYE = (-63.0, 15.0, 28.5)
    cam = camera(EYE, (-9, 3.6, 1.2), 30, 8, (-17, 0, 5))
else:
    cam = camera(EYE, (-8.5, 1.5, 4.4), 28, 5.6, (-17, 0, 5))
OUT.mkdir(parents=True, exist_ok=True)
first, last, step = (int(x) for x in sys.argv[7:10]) if len(sys.argv) > 9 else (0, round(LONG * 30), 1)
for i in range(first, last, step):
    name = OUT / f"{i:04d}.jpg"
    if name.exists():
        continue
    t = i / 30
    y, fall = move(t)
    boat.location.y = y
    PIER[1].rotation_euler.x = fall
    show(min(len(Q) - 1, max(0, round((t - BEFORE) * 30))) if BIG else 0)
    cam.location.x = EYE[0] + 0.45 * t
    s.render.filepath = str(name)
    bpy.ops.render.render(write_still=True)
print("done", WHAT, flush=True)
