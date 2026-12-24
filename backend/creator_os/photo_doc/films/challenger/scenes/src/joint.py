"""The joint cut open, lying on its side: fire on the left, the slit in the middle, the rubber ring in its groove, the outside on the right.
Two passes per state (cool lamp, fire light), linear 16-bit with alpha, so the film can make the fire flicker and put its own flames behind.
python joint.py outdir W H samples state...   where a state is name:gap:height:shift"""
from base import *
D = 5.0
def ring_pts(h, w0, cx, y, n=64, k=1.0):
    e = 2.0 + 1.6 * max(0, (1.16 - h)) ; w = w0 / 2; r = h / 2; o = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t)
        o.append((cx + k * w * math.copysign(abs(c) ** (2 / e), c), y, -0.95 + r + k * r * math.copysign(abs(s) ** (2 / e), s)))
    return o
def ring_mesh(ob, h, shift):
    w = 1.16 * 1.16 / h * 0.98; Y = [-D / 2 - .16, -D / 2 - .13, -D / 2 - .06, D / 2]; K = [.93, .985, 1, 1]; v, f, n = [], [], 64
    for y, k in zip(Y, K): v += ring_pts(h, w, shift, y, n, k)
    for q in range(3): f += [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for i in range(n)]
    f.append(tuple(range(n))[::-1]); me = bpy.data.meshes.new("ring"); me.from_pydata(v, [], f); me.update()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    old = ob.data; ob.data = me
    for m in old.materials: me.materials.append(m)
def build(w, h, samples):
    s = reset(w, h, samples); s.render.film_transparent = True; s.view_settings.view_transform = "Raw"; s.view_settings.look = "None"; s.view_settings.exposure = -2
    s.render.image_settings.color_mode = "RGBA"; s.render.image_settings.color_depth = "16"; s.cycles.max_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.diffuse_bounces = 1
    side = mat("steel", (0.55, 0.55, 0.56), 0.36, 1.0, 0.12, 5, 0.12, stretch=(1, 14, 1)); cut = mat("cut", (0.60, 0.605, 0.62), 0.42, 0.92, 0.10, 4, 0.14, stretch=(1.2, 1, 34))
    rub = mat("rubber", (0.022, 0.022, 0.023), 0.52, 0.0, 0.16, 46, 0.10, spec=.45)
    x0, x1 = -3.05, 3.35
    B = extrude("bottom", [(x0, -3.2), (x1, -3.2), (x1, 0), (0.68, 0), (0.68, -0.95), (-0.68, -0.95), (-0.68, 0), (x0, 0)], D, side, 0.035)
    T = extrude("top", [(x0, 0.12), (x1, 0.12), (x1, 3.4), (x0, 3.4)], D, side, 0.035)
    for o in (B, T):
        o.data.materials.append(cut)
        for p in o.data.polygons:
            if abs(p.normal.y) > .9: p.material_index = 1
    me = bpy.data.meshes.new("r"); me.from_pydata([(0, 0, 0), (1, 0, 0), (0, 0, 1)], [], [(0, 1, 2)]); me.materials.append(rub); R = put(bpy.data.objects.new("ring", me))
    f = -D / 2
    cool = [light("AREA", (-1.5, f - 6.5, 5.5), (0.2, f, -0.2), 620, (0.86, 0.93, 1.0), 5.5, 2.2), light("AREA", (6.5, f - 3.5, 1.0), (0, f, 0), 210, (0.70, 0.84, 1.0), 1.2, 4.0), light("AREA", (0, f - 9, -5), (0, f, 0), 90, (.8, .9, 1), 7)]
    fire = [light("AREA", (-5.6, f - 1.2, 0.0), (0, f, 0), 420, (1, .40, .10), 2.6, 4.5), light("AREA", (-3.6, 0, 0.06), (0, 0, 0.06), 130, (1, .45, .13), 1.2, D)]
    fire[1].data.spread = math.radians(60)
    camera((0.9, f - 10.2, 1.05), (0.05, f, 0.03), 50, 2.2, (0.1, f - .1, 0))
    return s, T, R, cool, fire
def pose(T, R, gap, h, shift):
    T.location.z = gap; ring_mesh(R, h, shift)
if __name__ == "__main__":
    out, W_, H_, S = sys.argv[1], *map(int, sys.argv[2:5]); os.makedirs(out, exist_ok=True); s, T, R, cool, fire = build(W_, H_, S)
    for st in sys.argv[5:]:
        n, g, h, sh = st.split(":"); pose(T, R, float(g), float(h), float(sh))
        for k in ("cool", "fire"):
            p = f"{out}/{n}_{k}.png"
            if os.path.exists(p): continue
            for o in cool: o.hide_render = k != "cool"
            for o in fire: o.hide_render = k != "fire"
            print(n, k, round(shoot(p), 1), flush=True)
