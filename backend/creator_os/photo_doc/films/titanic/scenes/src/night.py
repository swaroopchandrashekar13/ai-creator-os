"""The night of 14 April 1912 over the bow: no moon, a flat sea.    python night.py sea|berg OUT.png W H SAMPLES
`sea` is the sky without stars, the water and the bow; its alpha says what is bow (1), water (0.5) or sky (0). `berg` is an iceberg on
nothing. The film adds the stars, moves the iceberg and lets it hide them. Simplified: nobody drew the iceberg, and the film says so."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src"))
import bpy  # noqa: E402
import bmesh  # noqa: E402, I001  (it comes with bpy)
from base import camera, light, mat, put, reset, shoot  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WHAT, OUT, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
s = reset(W, H, SPP, 0.0)
s.view_settings.view_transform = "Standard"
SEA = -16.5  # metres below the deck

w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links
t, sep, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
l.new(t.outputs["Generated"], sep.inputs[0])
l.new(sep.outputs["Z"], r.inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.034, 0.050, 0.080, 1)
e[1].position, e[1].color = 0.55, (0.0045, 0.0075, 0.016, 1)
q = e.new(0.10)
q.color = (0.016, 0.025, 0.045, 1)
l.new(r.outputs[0], n["Background"].inputs[0])


def solid(name, v, f, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(f))
    return put(bpy.data.objects.new(name, me), m)


def rod(a, b, r, m):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, vertices=16, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m)
    return o


if WHAT == "sea":
    m = bpy.data.materials.new("water")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.0015, 0.0025, 0.0045, 1), 0.07
    t, mp, a, b, bp = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value = (0.05, 0.10, 1)
    l.new(t.outputs["Object"], mp.inputs[0])
    for q_, z in ((a, 1.0), (b, 6.0)):
        q_.inputs["Scale"].default_value, q_.inputs["Detail"].default_value = z, 5
        l.new(mp.outputs[0], q_.inputs["Vector"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.16, 1.2
    l.new(a.outputs[0], bp.inputs["Height"])
    l.new(bp.outputs[0], p.inputs["Normal"])
    solid("sea", [(-9000, -50, SEA), (9000, -50, SEA), (9000, 30000, SEA), (-9000, 30000, SEA)], [(0, 1, 2, 3)], m)

    paint, deck, rail = mat("paint", (0.012, 0.013, 0.015), 0.5), mat("deck", (0.070, 0.058, 0.044), 0.7, bump=0.2, scale=8, stretch=(14, 0.3, 1)), mat("rail", (0.26, 0.27, 0.28), 0.45)
    N = 40
    half = lambda y: 10.5 * (1 - (max(0.0, y) / 34) ** 1.9)  # how wide the deck is, y metres from the mast
    sheer = lambda y: 0.0016 * max(0.0, y) ** 2
    ys = [-8 + 42 * i / N for i in range(N + 1)]
    v = [(sx * max(0.05, half(y)), y, sheer(y)) for y in ys for sx in (-1, 1)]
    solid("deck", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)], deck)
    for sx in (-1, 1):
        v = [(sx * max(0.05, half(y)) * k, y, sheer(y) + z) for y in ys for k, z in ((1.0, -16.0), (1.0, 0.45), (0.985, 0.45), (0.985, 0.0))]
        solid("side", v, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(N) for j in range(3)], paint)
        pts = [(sx * max(0.05, half(y)) * 0.99, y, sheer(y)) for y in ys]
        for j in range(N):
            for z in (0.45, 0.85, 1.25):
                rod((pts[j][0], pts[j][1], pts[j][2] + z), (pts[j + 1][0], pts[j + 1][1], pts[j + 1][2] + z), 0.030 if z == 1.25 else 0.017, rail)
            if j % 2 == 0:
                rod(pts[j], (pts[j][0], pts[j][1], pts[j][2] + 1.25), 0.026, rail)
    for x, y in ((-2.3, 15.0), (2.3, 15.0), (-1.5, 21.5), (1.5, 21.5)):  # capstans and bollards
        r_ = 0.75 if y < 20 else 0.42
        for z0, z1, k in ((0, 0.25, 1.25), (0.25, 0.85, 0.72), (0.85, 1.05, 1.1)):
            rod((x, y, sheer(y) + z0 * r_ * 1.5), (x, y, sheer(y) + z1 * r_ * 1.5), r_ * k, paint)
    rod((0, 27.0, sheer(27)), (0, 27.0, sheer(27) + 3.1), 0.16, paint)  # the anchor crane
    rod((0, 27.0, sheer(27) + 3.0), (0, 31.5, sheer(27) + 4.6), 0.11, paint)
    rod((0, 33.4, sheer(33)), (0, -14.0, 34.0), 0.035, paint)  # the stay from the bow to the mast
    rod((0, 27.0, sheer(27) + 3.1), (0, 31.5, sheer(27) + 4.6), 0.03, rail)
    for x in (-1, 1):
        o = put(bpy.data.objects.new("chain", bpy.data.curves.new("chain", "CURVE")), paint)
        o.data.dimensions, o.data.bevel_depth = "3D", 0.10
        z = o.data.splines.new("POLY")
        z.points.add(1)
        for q_, y in zip(z.points, (15.0, 30.0)):
            q_.co = (x * (2.2 if y < 20 else 0.8), y, sheer(y) + 0.10, 1)
    light("AREA", (-9, -10, 14), (0, 14, 0), 420, (0.55, 0.70, 1.0), 6)  # hardly any light, from the sky
    camera((0.0, -6.5, 7.2), (0.0, 60.0, 0.6), 30)
    print(round(shoot(OUT)), "s")
    # the same view again: what is bow, what is water
    white, grey, none = (bpy.data.materials.new(x) for x in "abc")
    for m_, c in ((white, 1.0), (grey, 0.5)):
        m_.use_nodes = True
        m_.node_tree.nodes.clear()
        em, o_ = m_.node_tree.nodes.new("ShaderNodeEmission"), m_.node_tree.nodes.new("ShaderNodeOutputMaterial")
        em.inputs[0].default_value = (c, c, c, 1)
        m_.node_tree.links.new(em.outputs[0], o_.inputs[0])
    for o in s.objects:
        if o.type in ("MESH", "CURVE"):
            o.data.materials.clear()
            o.data.materials.append(grey if o.name.startswith("sea") else white)
    n = s.world.node_tree.nodes
    s.world.node_tree.links.remove(n["Background"].inputs[0].links[0])
    n["Background"].inputs[0].default_value = (0, 0, 0, 1)
    s.view_settings.view_transform, s.cycles.samples, s.cycles.use_denoising = "Raw", 24, False
    print(round(shoot(OUT.replace(".png", "-m.png"))), "s")
else:
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    ice = mat("ice", (0.115, 0.150, 0.185), 0.55, bump=0.5, scale=0.25, detail=10)
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=7, radius=1.0)
    for v in b.verts:
        d = v.co.normalized()
        r_ = 1.0 + 0.42 * noise.noise(d * 1.35 + Vector((3.1, 0.4, 1.7))) + 0.20 * noise.ridged_multi_fractal(d * 1.8 + Vector((1, 5, 2)), 1.0, 2.1, 5, 1.0, 2.0) * 0.5
        c = Vector((d.x * 37 * r_, d.y * 24 * r_, max(-0.02, d.z) * 25 * r_ * (1.0 + 0.45 * noise.noise(Vector((d.x * 1.9 + 0.3, d.y * 1.4, 4.2))))))
        k = noise.cell(Vector((d.x * 5.0, d.y * 5.0, d.z * 5.0)))  # broken faces, not a round hill
        c += d * (0.7 * k + 1.5 * noise.noise(d * 9.0) + 0.45 * noise.noise(d * 27.0))
        v.co = c
    me = bpy.data.meshes.new("berg")
    b.to_mesh(me)
    put(bpy.data.objects.new("berg", me), ice).location = (0, 0, 0)
    light("SUN", (-300, -160, 260), (0, 0, 0), 0.10, (0.62, 0.78, 1.0), 0.6)
    camera((0.0, -330.0, 17.0), (0.0, 0.0, 13.0), 95)
    print(round(shoot(OUT)), "s")
