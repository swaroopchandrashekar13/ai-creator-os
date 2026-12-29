"""A strip of paper in front of a fan, 24 pictures that repeat.    python paper.py OUTDIR W H SAMPLES

The fan turns, the paper is held at one end and flutters. The shape of the wave is ours; that a strip flutters in a steady stream is something anybody can try."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
from base import camera, light, mat, put, reset, shoot  # noqa: E402

OUT, W, H, SPP = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
OUT.mkdir(parents=True, exist_ok=True)
s = reset(W, H, SPP, 0.1)
n = s.world.node_tree.nodes["Background"]; n.inputs[0].default_value, n.inputs[1].default_value = (0.55, 0.50, 0.44, 1), 0.35
light("AREA", (-1.4, -1.6, 2.0), (0.2, 0, 0.45), 60, (1.0, 0.88, 0.72), 1.2)
light("AREA", (1.8, -1.0, 1.2), (0.2, 0, 0.4), 16, (0.65, 0.80, 1.0), 1.0)
wall, table = mat("wall", (0.30, 0.34, 0.33), 0.9, bump=0.1, scale=30.0), mat("table", (0.23, 0.12, 0.06), 0.4, bump=0.25, scale=5.0, stretch=(1, 9, 1))
white, grey, paper = mat("white", (0.78, 0.77, 0.73), 0.35), mat("grey", (0.12, 0.13, 0.14), 0.4), mat("paper", (0.90, 0.88, 0.82), 0.8)
blade = mat("blade", (0.16, 0.30, 0.38), 0.3)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.3, 0), rotation=(math.pi / 2, 0, 0)); put(bpy.context.object, wall)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); put(bpy.context.object, table)
F = (-0.62, 0.0, 0.42)      # the middle of the fan; it blows along x
turn = bpy.data.objects.new("turn", None); put(turn); turn.location = F


def add(kind, **k):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(**k); return bpy.context.object


put(add("cylinder", radius=0.13, depth=0.03, location=(F[0] - 0.08, 0, 0.015), vertices=64), white)
put(add("cylinder", radius=0.018, depth=F[2], location=(F[0] - 0.09, 0, F[2] / 2)), white)
put(add("cylinder", radius=0.06, depth=0.15, location=(F[0] - 0.09, 0, F[2]), rotation=(0, math.pi / 2, 0), vertices=48), white)
for r in (0.05, 0.10, 0.15, 0.20, 0.235):
    for x in (-0.035, 0.055):
        put(add("torus", major_radius=r, minor_radius=0.0022 if r < 0.23 else 0.005, location=(F[0] + x, 0, F[2]), rotation=(0, math.pi / 2, 0), major_segments=96), grey)
for i in range(28):
    a = 2 * math.pi * i / 28
    put(add("cylinder", radius=0.0016, depth=0.19, location=(F[0] + 0.055, 0.14 * math.cos(a), F[2] + 0.14 * math.sin(a)), rotation=(a - math.pi / 2, 0, 0)), grey)
hub = put(add("cylinder", radius=0.035, depth=0.05, location=F, rotation=(0, math.pi / 2, 0)), grey)
wings = []
for i in range(4):
    v, f = [], []
    for j in range(9):
        r = 0.03 + 0.185 * j / 8; w = 0.045 + 0.10 * math.sin(math.pi * min(1, j / 9 + 0.12)); a = math.radians(38 - 14 * j / 8)
        for q in (-0.5, 0.5):
            x, y = q * w * math.sin(a), q * w * math.cos(a)
            c, d = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2)
            v.append((x, r * c - y * d, r * d + y * c))
        if j:
            f.append((2 * j - 2, 2 * j - 1, 2 * j + 1, 2 * j))
    me = bpy.data.meshes.new("w"); me.from_pydata(v, [], f); o = put(bpy.data.objects.new("w", me), blade); o.parent = turn; wings.append(o)
    m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = 0.003
# the paper: held by a peg on a thin stand
P0, LEN, WIDE, N = (-0.20, 0.0, 0.42), 0.46, 0.055, 60
put(add("cylinder", radius=0.05, depth=0.02, location=(P0[0], 0, 0.01), vertices=48), grey)
put(add("cylinder", radius=0.005, depth=P0[2] + 0.05, location=(P0[0], 0, (P0[2] + 0.05) / 2)), grey)
o = put(add("cube", size=1, location=(P0[0], 0, P0[2])), mat("peg", (0.55, 0.36, 0.17), 0.6)); o.scale = (0.018, 0.02, 0.085)
me = bpy.data.meshes.new("strip"); me.from_pydata([(0, 0, 0)] * (2 * N), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N - 1)]); strip = put(bpy.data.objects.new("strip", me), paper)
m = strip.modifiers.new("t", "SOLIDIFY"); m.thickness = 0.0006
camera((0.05, -1.85, 0.62), (-0.22, 0, 0.36), 47, 4.0, (-0.1, 0, 0.42))
if H > W:
    bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"
for i in range(24):
    p = OUT / f"{i:02d}.png"
    if p.exists():
        continue
    turn.rotation_euler = (math.radians(90 * 5 * i / 24.0 * 2), 0, 0)
    x, z, co = P0[0], P0[2], []
    for j in range(N):
        q = j / (N - 1)
        a = 0.95 * q ** 0.8 * math.sin(2 * math.pi * (1.05 * q - i / 24.0)) - 0.10 * q + 0.16 * q * math.sin(4 * math.pi * (0.8 * q - i / 24.0))
        co += [x, -WIDE / 2, z, x, WIDE / 2, z]
        x += LEN / (N - 1) * math.cos(a); z += LEN / (N - 1) * math.sin(a)
    strip.data.vertices.foreach_set("co", co); strip.data.update()
    print(i, round(shoot(str(p)), 1), flush=True)
