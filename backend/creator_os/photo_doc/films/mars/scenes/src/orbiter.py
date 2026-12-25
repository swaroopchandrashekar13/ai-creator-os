"""Mars Climate Orbiter, built after NASA's line drawing and the photographs from Kennedy Space Center (simplified), in metres.
Its main engine looks up (+z), its only wing is on its left (-x) and faces the camera (-y), as in the drawing.

    python orbiter.py SHOT... [final]     look | hero | door | brake | near"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "chandrayaan", "scenes", "src"))
from lander import *  # noqa: E402,F403  the foil, the solar cells and the small shapes that the lander is made of

OUT = WORK
THRUSTERS = [(-0.86, -0.80, 1.05), (0.86, -0.80, 1.05), (-0.86, 0.80, 1.05), (0.86, 0.80, 1.05)]
ENGINE = (0, 0, 1.78)


def box(name, x, y, z, m, cuts=0, amp=0.03, seed=1):
    v = [(a, b, c) for c in z for a, b in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))]
    o = mesh(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    return crumple(o, cuts, amp, 0.17, seed) if cuts else o


def orbiter():
    root = bpy.data.objects.new("mco", None); bpy.context.scene.collection.objects.link(root); before = set(bpy.data.objects)
    amber, silver = foil("amber", (0.80, 0.30, 0.055), 7), foil("silver", (0.56, 0.56, 0.54), 5, 2.0)
    dark, sol = foil("dark", (0.16, 0.15, 0.14), 6, 5.0), cells("cells")
    white, blk = mat("white", (0.55, 0.55, 0.53), 0.6, bump=0.12, scale=14), mat("blk", (0.012, 0.012, 0.014), 0.45)
    edge, noz = mat("edge", (0.55, 0.33, 0.09), 0.35, 0.75), mat("noz", (0.03, 0.03, 0.032), 0.38, 0.4)
    grey, back = mat("grey", (0.40, 0.40, 0.41), 0.4, 0.5), mat("back", (0.055, 0.05, 0.05), 0.5)
    # the body: the propulsion part above, the equipment deck below it, the science deck at the bottom
    box("prop", (-0.78, 0.78), (-0.74, 0.74), (0.08, 1.08), amber, 20, 0.055, 1)
    box("front", (-0.42, 0.42), (-0.86, -0.70), (0.14, 1.00), silver, 14, 0.05, 2)
    spin("tank", [(0.0001, 0.40)] + [(0.27 * math.sin(t), 0.40 * math.cos(t)) for t in np.linspace(0.12, 3.02, 18)] + [(0.0001, -0.40)], foil("tank", (0.50, 0.50, 0.49), 6, 4.0), (0, -0.78, 0.58), 40)
    box("deck", (-0.84, 0.84), (-0.80, 0.80), (0.00, 0.08), edge)
    box("gear", (-0.70, 0.70), (-0.62, 0.62), (-0.62, 0.00), dark, 16, 0.05, 3)
    box("gear2", (-0.60, -0.16), (-0.78, -0.60), (-0.52, -0.10), amber, 8, 0.03, 4)
    box("gear3", (0.18, 0.58), (-0.76, -0.60), (-0.46, -0.08), silver, 8, 0.03, 6)
    box("sci", (-0.84, 0.84), (-0.80, 0.80), (-0.70, -0.62), edge)
    for s in (-1, 1):
        for y in (-0.80, 0.80):
            rod((s * 0.82, y, -0.62), (s * 0.82, y, 0.0), 0.022, grey, seg=10); rod((s * 0.82, y, -0.62), (s * 0.10, y, 0.0), 0.018, grey, seg=10)
    # what hangs below: the camera, the infrared instrument with its white shade, an antenna
    box("pmirr", (0.52, 1.02), (-0.66, -0.20), (-1.16, -0.70), white); box("pmirr2", (0.30, 0.52), (-0.60, -0.26), (-1.06, -0.72), foil("gold", (0.93, 0.62, 0.13), 9), 6, 0.02, 8)
    mesh("shade", [(1.02, -0.66, -0.72), (1.02, -0.20, -0.72), (1.02, -0.66, -1.16), (1.02, -0.20, -1.16), (1.62, -0.43, -1.12)], [(0, 1, 4), (0, 4, 2), (2, 4, 3), (1, 3, 4)], white)
    spin("uhf", [(0.09, 0.0), (0.09, -0.34), (0.0001, -0.34)], silver, (-0.12, -0.50, -0.70), 20)
    box("battery", (-0.74, -0.34), (-0.70, -0.30), (-0.96, -0.70), amber, 6, 0.02, 9)
    # the main engine and its skirt
    spin("skirt", [(0.70, 1.08), (0.58, 1.30), (0.55, 1.30), (0.62, 1.10)], silver, seg=56)
    spin("bell", [(0.05, 1.10), (0.06, 1.24), (0.11, 1.34), (0.19, 1.50), (0.25, 1.66), (0.275, 1.78), (0.262, 1.78), (0.17, 1.50), (0.0001, 1.34)], noz, seg=48)
    for x, y, z in THRUSTERS:
        box("cl", (x - 0.10, x + 0.10), (y - 0.09, y + 0.09), (z - 0.10, z + 0.12), silver, 4, 0.015, 11)
        s = 1 if y > 0 else -1; q = 1 if x > 0 else -1
        spin("n1", [(0.012, 0.0), (0.02, 0.03), (0.046, 0.13), (0.040, 0.13), (0.0001, 0.03)], noz, (x + q * 0.03, y + s * 0.08, z + 0.02), 24, (-s * math.radians(90), 0, 0))
        spin("n2", [(0.012, 0.0), (0.02, 0.03), (0.046, 0.13), (0.040, 0.13), (0.0001, 0.03)], noz, (x + q * 0.09, y, z + 0.02), 24, (0, q * math.radians(90), 0))
    # the dish on its mast
    rod((0.84, 0.35, 0.95), (0.98, 0.42, 1.95), 0.045, edge, seg=14); box("amp", (0.90, 1.10), (0.30, 0.56), (1.55, 2.35), dark, 6, 0.02, 12)
    dish = [(0.0001, 0.0)] + [(r, 0.34 * r * r) for r in np.linspace(0.06, 0.65, 14)] + [(0.665, 0.155), (0.65, 0.135)] + [(r, 0.34 * r * r - 0.018) for r in np.linspace(0.62, 0.05, 10)]
    t = (math.radians(78), 0, math.radians(-34))
    spin("dish", dish, foil("dish", (0.62, 0.62, 0.60), 3.0, 9.0), (0.78, 0.18, 2.02), 72, t)
    e = bpy.data.objects.new("feed", None); put(e); e.location = (0.78, 0.18, 2.02); e.rotation_euler = t; bpy.context.view_layer.update()
    at = lambda p: e.matrix_world @ Vector(p)
    for a in (90, 210, 330): rod(at((0.52 * math.cos(math.radians(a)), 0.52 * math.sin(math.radians(a)), 0.09)), at((0, 0, 0.52)), 0.011, blk, seg=8)
    rod(at((0, 0, 0.42)), at((0, 0, 0.60)), 0.075, white, 0.05, 24)
    # the only wing: three panels, one above the other, with their flaps
    x0, x1, y, h = -3.05, -1.20, -0.22, 1.80
    rod((-0.78, y, 1.16), (-1.22, y, 1.16), 0.055, edge, seg=16); rod((-0.98, y, 1.16), (-1.16, y, 1.16), 0.10, silver, seg=24)
    for k in range(3):
        z0 = -1.92 + k * (h + 0.06); q = [(x0, y, z0), (x1, y, z0), (x1, y, z0 + h), (x0, y, z0 + h)]
        slab("panel", q, 0.035, back); g = [(x0 + 0.05, y - 0.037, z0 + 0.05), (x1 - 0.05, y - 0.037, z0 + 0.05), (x1 - 0.05, y - 0.037, z0 + h - 0.05), (x0 + 0.05, y - 0.037, z0 + h - 0.05)]
        mesh("cells", g, [(0, 1, 2, 3)], sol, [(0, 0), (1.75, 0), (1.75, 1.70), (0, 1.70)])
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)): rod(Vector(q[i]) + Vector((0, -0.02, 0)), Vector(q[j]) + Vector((0, -0.02, 0)), 0.024, edge, seg=8)
        slab("flap", [(x0 - 0.30, y, z0 + 0.10), (x0 - 0.03, y, z0 + 0.10), (x0 - 0.03, y, z0 + h - 0.10), (x0 - 0.30, y, z0 + h - 0.10)], 0.012, silver)
        if k: 
            for x in (x0 + 0.4, x1 - 0.4): rod((x - 0.10, y - 0.03, z0 - 0.03), (x + 0.10, y - 0.03, z0 - 0.03), 0.030, grey, seg=12)
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None: o.parent = root
    return root


def space(sun, power=5.0, fill=0.10, warm=None):
    """Sunlight, the faint light of the sky in the foil, and from below the glow of Mars, if it is there."""
    s = bpy.context.scene; d = Vector(sun).normalized(); n, l = s.world.node_tree.nodes, s.world.node_tree.links
    g = n.new("ShaderNodeTexCoord"); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.2; r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.42; r.inputs["From Max"].default_value = 0.72; r.inputs["To Max"].default_value = fill * 4
    l.new(g.outputs["Generated"], t.inputs["Vector"]); l.new(t.outputs[0], r.inputs["Value"]); b = n["Background"]; b.inputs[0].default_value = (0.75, 0.80, 0.90, 1); l.new(r.outputs[0], b.inputs[1])
    light("SUN", d * 12, (0, 0, 0), power, (1, 0.97, 0.92), 0.01)
    light("AREA", (7, -6, 1), (0, 0, 0.3), 90, (0.75, 0.82, 1.0), 6)
    if warm: light("AREA", warm, (0, 0, 0.3), 620, (1.0, 0.46, 0.18), 12)


if __name__ == "__main__":
    import json
    fin = "final" in sys.argv; out = OUT + ("final/" if fin else "t_"); q = 1.0 if fin else 0.4; samples = 40 if fin else 14
    os.makedirs(OUT + "final", exist_ok=True)
    P = json.load(open(OUT + "places.json")) if os.path.exists(OUT + "places.json") else {}

    def start(w, h, sun, n=None, **k):
        w, h = round(w * q), round(h * q); s = reset(w, h, n or samples); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; root = orbiter(); space(sun, **k); return s, root, w, h

    def spots(s, c, root, w, h, pts):
        """Where some points of the model are in the picture, and where a point one metre further along their direction is."""
        from bpy_extras.object_utils import world_to_camera_view as f
        bpy.context.view_layer.update(); p = lambda v: (lambda e: [round(e.x * w / q, 1), round((1 - e.y) * h / q, 1)])(f(s, c, root.matrix_world @ Vector(v)))
        return {k: [p(a), p((a[0] + d[0], a[1] + d[1], a[2] + d[2]))] for k, (a, d) in pts.items()}

    T = {f"t{k}": (p, (0, -1 if p[1] < 0 else 1, 0)) for k, p in enumerate(THRUSTERS)} | {f"x{k}": (p, (1 if p[0] > 0 else -1, 0, 0)) for k, p in enumerate(THRUSTERS)} | {"engine": (ENGINE, (0, 0, 1)), "wing": ((-2.1, -0.26, 0.9), (0, 1, 0)), "body": ((0, 0, 0.3), (0, 0, 1))}
    for k, (x, z) in enumerate(((-3.05, 3.60), (-1.20, 3.60), (-1.20, -1.92), (-3.05, -1.92))):  # the corners of its wing, and of the one it does not have
        T[f"w{k}"], T[f"m{k}"] = ((x, -0.24, z), (0, 0, 1)), ((-x, -0.24, z), (0, 0, 1))
    for sc in [a for a in sys.argv[1:] if a != "final"]:
        t = time.time()
        if sc == "look":
            s, r, w, h = start(1500, 1300, (-0.5, -0.8, 0.5)); c = camera((3.4, -10.5, 2.6), (-0.8, 0, 0.5), 50); shoot(OUT + "t_look.png")
        elif sc == "hero":
            s, r, w, h = start(1900, 1600, (-0.75, -0.62, 0.45), warm=(-1, -3, -9)); c = camera((4.6, -10.0, 2.4), (-0.85, 0, 0.55), 52); P[sc] = spots(s, c, r, w, h, T); shoot(out + "hero.png")
        elif sc == "door":  # turned by the light around its long axis, like a door on its hinge
            s, r, w, h = start(1150, 1150, (-0.45, -0.85, 0.35), 24 if fin else 12); c = camera((3.0, -11.5, 2.2), (-0.75, 0, 0.55), 58); P[sc] = {}; os.makedirs(out + "door", exist_ok=True)
            for k in range(0, 13, 1 if fin else 4): r.rotation_euler = (0, 0, math.radians(-2.75 * k)); P[sc][str(k)] = spots(s, c, r, w, h, T); shoot(out + f"door/{k:02d}.png")
        elif sc == "brake":  # engine first: it flies to the left
            s, r, w, h = start(1800, 1300, (-0.35, -0.70, 0.62), warm=(-1, -3, -9)); r.rotation_euler = (math.radians(-14), math.radians(-90), math.radians(10)); c = camera((0.6, -10.6, 1.5), (0.35, 0, -0.55), 50); P[sc] = spots(s, c, r, w, h, T); shoot(out + "brake.png")
        elif sc == "near":  # the corner with the small engines
            s, r, w, h = start(1920, 1080, (-0.75, -0.62, 0.45), 48 if fin else 14); c = camera((3.3, -3.4, 2.3), (0.70, -0.62, 0.98), 62); P[sc] = spots(s, c, r, w, h, T); shoot(out + "near.png")
        json.dump(P, open(OUT + "places.json", "w"), indent=1); print("DONE", sc, round(time.time() - t, 1), flush=True)
