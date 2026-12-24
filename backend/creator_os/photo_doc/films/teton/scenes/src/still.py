"""The other reconstructions of the Teton film, one picture each. Nobody is shown, and nothing pretends to be a document.
python still.py view out.png W H samples"""
from room import *
from base import *
import numpy as np
def glassmat(name="glass", col=(1, 1, 1), ior=1.45, rough=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Transmission Weight"].default_value = 1; p.inputs["IOR"].default_value = ior; p.inputs["Roughness"].default_value = rough; return m
def noisemix(m, a, b, scale, lo=.35, hi=.65, stretch=(1, 1, 1), detail=8):
    """Two colours instead of one."""
    n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = .62
    r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = lo, hi; e[0].color, e[1].color = (*a, 1), (*b, 1); l.new(t.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], x.inputs["Vector"]); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"]); return m
def curve(pts, rad, m, order=4):
    c = bpy.data.curves.new("cv", "CURVE"); c.dimensions = "3D"; c.bevel_depth = rad; c.bevel_resolution = 6; sp = c.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = order
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = put(bpy.data.objects.new("cv", c)); o.data.materials.append(m); return o
def ground(size, m, amp=.0, n=160, seed=1, y0=0):
    """An uneven surface."""
    g = np.random.default_rng(seed); u = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(u, u); Z = np.zeros_like(X)
    for k in range(6): a = g.uniform(0, 6.28, 2); f = 1.9 ** k * 2.2 / size; w = g.uniform(0, 3.14); Z += amp / 1.8 ** k * np.sin((X * np.cos(w) + Y * np.sin(w)) * f * 3 + a[0]) * np.sin((Y * np.cos(w) - X * np.sin(w)) * f * 3 + a[1])
    v = np.stack([X, Y + y0, Z], 2).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4); me = bpy.data.meshes.new("g"); me.from_pydata(v.tolist(), [], f.tolist()); [setattr(p, "use_smooth", True) for p in me.polygons]; return put(bpy.data.objects.new("g", me), m)
# ---------------------------------------------------------------- two glasses of water
def tumbler(x, y, water):
    g = glassmat(); r = .034; h = .118; t = .0022
    lathe("out", [(.0001, 0), (r - .004, 0), (r - .001, .002), (r, .006), (r + .003, h), (r + .002, h + .0012), (r + .003 - t, h), (r - t, .012), (r - t - .004, .009), (.0001, .009)], g, (x, y, 0), 128)
    z = .092; k = (z - .012) / (h - .012); w = r - t + .003 * k + .0002  # the water slightly overlaps the glass, so that there is no film of air
    lathe("w", [(.0001, .0088), (r - t - .0036, .0088), (r - t + .0002, .0122), (w, z), (w - .0012, z - .0006), (.0001, z - .0009)], water, (x, y, 0), 128)
def glasses(tall):
    wd = mat("wood", (.1, .07, .05), .62, bump=.55, scale=9, stretch=(1, 18, 18), detail=10); noisemix(wd, (.060, .042, .030), (.255, .190, .135), 2.4, .34, .68, (1.0, 16, 16), 10)
    for k in range(-3, 6): box("pl", (0, -.02 + k * .062, -.012), (1.6, .0605, .024), wd, .0016, (0, 0, 0)).data.transform(__import__("mathutils").Matrix.Translation((k * .37 / 1.6, 0, 0))) if False else box("pl", ((k % 3) * .05, -.02 + k * .062, -.012), (1.6, .0605, .024), wd, .0016)
    clear = glassmat("clear", (.975, .99, .995), 1.33); mud = glassmat("mud", (.55, .36, .18), 1.33, .05); n, l = mud.node_tree.nodes, mud.node_tree.links; o = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); p.inputs["Transmission Weight"].default_value = .0; p.inputs["Roughness"].default_value = .25; p.inputs["Subsurface Weight"].default_value = .0
    t = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(t.outputs["Object"], s.inputs[0]); q = n.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 26; q.inputs["Detail"].default_value = 5; q.inputs["Distortion"].default_value = 2.2; l.new(t.outputs["Object"], q.inputs["Vector"])
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = .030; l.new(q.outputs[0], a.inputs[0]); l.new(s.outputs["Z"], a.inputs[2]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .026; e[0].color = (.12, .062, .026, 1); e[1].position = .108; e[1].color = (.56, .36, .175, 1); x = e.new(.050); x.color = (.33, .195, .085, 1); l.new(a.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"])
    d = .068 if not tall else .047; tumbler(-d, 0, clear); tumbler(d, .004 if not tall else .0, mud)
    # behind them, far out of focus: a pale slope and the sky
    back = mat("back", (0, 0, 0), 1, emit=(1, 1, 1), strength=1); n, l = back.node_tree.nodes, back.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(t.outputs["Generated"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.13, .095, .062, 1); e[1].position = 1; e[1].color = (.42, .60, .76, 1)
    for ps, c in ((.40, (.25, .185, .12)), (.47, (.62, .50, .36)), (.53, (.80, .82, .80))): x = e.new(ps); x.color = (*c, 1)
    l.new(s.outputs["Z"], r.inputs[0]); l.new(r.outputs[0], p.inputs["Emission Color"]); box("bk", (0, 2.2, .10), (6, .01, 2.4), back, 0)
    b_ = bpy.context.scene.world.node_tree.nodes["Background"]; b_.inputs[0].default_value = (.50, .55, .60, 1); b_.inputs[1].default_value = 1.75; light("AREA", (-.95, .75, .70), (0, 0, .03), 20, (1, .84, .62), .22); light("AREA", (.5, -.9, .55), (d, 0, .06), 4.5, (1, .93, .84), .5)
    s = bpy.context.scene; s.cycles.max_bounces = 40; s.cycles.transmission_bounces = 40; s.cycles.glossy_bounces = 40; s.cycles.transparent_max_bounces = 12; s.cycles.caustics_refractive = True; s.cycles.blur_glossy = 1.0; s.view_settings.exposure = -.42
    return ((0, -.58, .135), (0, 0, .055), 62, 4.0, (0, -.03, .06)) if not tall else ((0, -.62, .15), (0, 0, .058), 62, 4.5, (0, -.03, .06))
# ---------------------------------------------------------------- the report, in its folder
def folder(view):
    wood("desk", (.050, .022, .011), (.140, .066, .032), .34); dk = bpy.data.materials["desk"]; box("top", (0, 0, -.02), (2.4, 1.5, .04), dk, .004); box("floor", (0, 0, -.76), (9, 9, .02), mat("floor", (.05, .045, .04), .9), 0); box("wall", (0, 2.4, .6), (9, .1, 4), mat("wall", (.20, .19, .17), .9), 0)
    man = mat("manila", (.62, .44, .22), .72, bump=.10, scale=120); noisemix(man, (.36, .225, .095), (.50, .335, .155), 5, .3, .7); pp = sheet_mat(); a = -.10
    box("f1", (0, 0, .0010), (.300, .235, .0012), man, .0006, (0, 0, a)); g = random.Random(5)
    for k in range(7): box("sh", (g.uniform(-.003, .003) + .004, g.uniform(-.003, .003), .0024 + k * .0009), (.279, .216, .0007), mat("pw", (.78, .76, .70), .85) if k < 6 else pp, 0, (0, 0, a + g.uniform(-.012, .012)))
    R_ = __import__("mathutils").Matrix.Rotation(a, 3, "Z"); q = lambda x, y, z: tuple(R_ @ Vector((x, y, z)))
    box("f2", q(-.004, -.006, .0098), (.300, .232, .0012), man, .0006, (0, math.radians(.35), a)); box("tab", q(.085, .1235, .0040), (.095, .022, .0010), man, .0005, (0, 0, a)); chrome = mat("chrome", (.62, .62, .62), .2, 1)
    P_ = [(-.012, 0), (-.012, .038), (.0, .046), (.012, .038), (.012, -.004), (.004, -.010), (-.006, -.004), (-.006, .030), (0, .035), (.006, .030), (.006, .004)]; curve([q(-.115 + x * .55, .108 + y * .55 - .012, .0112) for x, y in P_], .00055, chrome, 3)
    band = mat("band", (.23, .045, .030), .6); box("bd", q(-.004, -.006, .0108), (.0055, .236, .0012), band, .0004, (0, 0, a))  # a rubber band holds it shut
    pen = [(.0001, 0), (.0012, .003), (.0040, .022), (.0044, .10), (.0040, .138), (.0001, .139)]; lathe("pen", pen, mat("pen", (.015, .015, .018), .22, coat=.5), (.235, -.095, .0046), 32, (math.pi / 2, 0, 1.0)); lathe("cup", [(.0001, .004), (.030, .004), (.034, .0), (.040, .03), (.042, .085), (.0395, .085), (.037, .03), (.0001, .012)], mat("china", (.62, .60, .55), .24, coat=.4), (-.30, .16, 0), 64); lathe("cf", [(.0001, .064), (.0405, .064)], mat("coffee", (.02, .008, .003), .08), (-.30, .16, 0), 48)
    for k, (x, y, r) in enumerate(((.36, .22, .3), (.355, .225, .22), (.362, .218, .27))): box("st", (x, y, .001 + k * .0012), (.216, .279, .001), mat("pw2", (.62, .60, .55), .85), 0, (0, 0, r))
    k = light("AREA", (-1.15, .80, .55), (0, 0, 0), 15, (1, .82, .60), .35); k.data.spread = math.radians(70); light("AREA", (1.3, -.6, 1.2), (0, 0, 0), 5, (.6, .76, 1), 1.2); bpy.context.scene.view_settings.exposure = -.05
    return ((.05, -.47, .30), (.0, -.005, .0), 50, 3.2, (0, -.01, .01))
# ---------------------------------------------------------------- the site office: a desk telephone, 1976
def telephone(view):
    blk = mat("blk", (.012, .012, .013), .20, coat=.7, bump=.015, scale=60); wood("desk", (.075, .045, .026), (.19, .12, .070), .45); box("top", (0, 0, -.02), (2.2, 1.2, .04), bpy.data.materials["desk"], .004); wht = mat("wht", (.70, .69, .64), .5); chrome = mat("chrome", (.6, .6, .6), .16, 1); a = -.42
    M = __import__("mathutils").Matrix; T = M.Rotation(a, 4, "Z"); add = lambda o: (setattr(o, "matrix_world", T @ o.matrix_world), o)[1]
    def body():
        """The housing: a wedge that is wide at the desk and narrow under the handset."""
        prof = [(-.115, .0, .098), (-.115, .012, .100), (-.104, .030, .099), (-.020, .082, .088), (.012, .098, .076), (.055, .104, .070), (.086, .098, .078), (.104, .070, .090), (.112, .012, .100), (.112, 0, .098)]; import bmesh
        me = bpy.data.meshes.new("b"); b = bmesh.new(); L_ = [b.verts.new((-w, y, z)) for y, z, w in prof]; R2 = [b.verts.new((w, y, z)) for y, z, w in prof]; n_ = len(prof); [b.faces.new((L_[i], L_[(i + 1) % n_], R2[(i + 1) % n_], R2[i])) for i in range(n_)]; b.faces.new(L_[::-1]); b.faces.new(R2); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        o = put(bpy.data.objects.new("b", me), blk); d = o.modifiers.new("b", "BEVEL"); d.width = .014; d.segments = 5; d.limit_method = "ANGLE"; [setattr(p, "use_smooth", True) for p in me.polygons]; return o
    add(body()); tilt = math.atan2(.052, .084)
    def dial(o): o.matrix_world = T @ M.Translation((0, -.062, .0585)) @ M.Rotation(tilt, 4, "X") @ o.matrix_world; return o
    dial(lathe("ring", [(.0415, 0), (.0515, 0), (.0520, .004), (.050, .006), (.0415, .0045)], mat("num", (.03, .03, .03), .4), (0, 0, 0), 96)); dial(lathe("pl", [(.0001, .0025), (.0415, .0025)], wht, (0, 0, 0), 64)); hole = mat("hole", (.62, .61, .57), .5)
    import bmesh  # the finger wheel, with ten holes
    ang = [math.radians(62 - k * 30) for k in range(10)]; c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = .0009; c.bevel_depth = .0004
    def ring_(cx, cy, r_):
        sp = c.splines.new("POLY"); sp.points.add(39); sp.use_cyclic_u = True
        for i, p in enumerate(sp.points): u = 2 * math.pi * i / 40; p.co = (cx + r_ * math.cos(u), cy + r_ * math.sin(u), 0, 1)
    ring_(0, 0, .0405); [ring_(.0300 * math.cos(u), .0300 * math.sin(u), .0068) for u in ang]; o = put(bpy.data.objects.new("w", c)); o.data.materials.append(chrome if False else mat("wheel", (.05, .05, .052), .25, .0, coat=.6)); bpy.context.view_layer.update(); o.matrix_world = M.Translation((0, 0, .0062)); dial(o); dial(lathe("hub", [(.0001, .0085), (.0150, .0082), (.0165, .0070)], wht, (0, 0, 0), 48)); st = box("stop", (.0385, -.0215, .0085), (.017, .0035, .0016), chrome, .0008, (0, 0, -.55)); bpy.context.view_layer.update(); dial(st)
    for sx in (-1, 1): add(box("cr", (sx * .050, .058, .110), (.024, .062, .030), blk, .006)); bpy.context.view_layer.update()
    # the handset, lying in its cradle
    hs = []; hs.append(curve([(-.098, .058, .118), (-.075, .058, .131), (-.03, .058, .136), (.03, .058, .136), (.075, .058, .131), (.098, .058, .118)], .0130, blk))
    for sx in (-1, 1): e = lathe("cup", [(.0001, .032), (.018, .031), (.0265, .024), (.0295, .010), (.0300, .002), (.0270, 0), (.0001, -.001)], blk, (sx * .098, .058, .092), 64, (0, sx * .16, 0)); hs.append(e)
    bpy.context.view_layer.update(); [add(o) for o in hs]
    pts = [(-.10, .05, .012)]; cx = [(-.16, .02), (-.23, -.02), (-.26, -.09), (-.20, -.15), (-.13, -.17), (-.07, -.21)]  # the coiled cord
    path = [Vector((-.115, .04, .010))] + [Vector((x, y, .010)) for x, y in cx]; import bisect; d_ = [0]; [d_.append(d_[-1] + (path[i + 1] - path[i]).length) for i in range(len(path) - 1)]; H_ = []; turns = 52
    for i in range(turns * 12):
        s_ = d_[-1] * i / (turns * 12); j = min(len(path) - 2, bisect.bisect_right(d_, s_) - 1); u = (s_ - d_[j]) / (d_[j + 1] - d_[j]); p_ = path[j].lerp(path[j + 1], u); t_ = (path[min(j + 1, len(path) - 1)] - path[j]).normalized(); n_ = Vector((-t_.y, t_.x, 0)); w = 2 * math.pi * i / 12; H_.append(p_ + n_ * .0055 * math.cos(w) + Vector((0, 0, .0055 * math.sin(w) - .002)))
    curve([tuple(T @ p) for p in H_], .0016, blk, 3)
    hatm = mat("hat", (.72, .47, .035), .32, coat=.5, bump=.02, scale=30); hx, hy = .33, .20; prof = [(.0001, .150), (.03, .149), (.06, .143), (.085, .130), (.105, .108), (.117, .078), (.123, .045), (.125, .018), (.150, .010), (.152, .006), (.146, .004), (.120, .010)]; lathe("hat", prof, hatm, (hx, hy, 0), 96, (0, 0, .4), 1.16)
    pap = sheet_mat(); [box("pg", (-.36 + k * .006, -.03 + k * .004, .001 + k * .001), (.216, .279, .0009), pap, 0, (0, 0, .35 + k * .05)) for k in range(3)]; lathe("mug", [(.0001, .004), (.036, .004), (.038, .0), (.041, .005), (.041, .092), (.0385, .092), (.038, .012), (.0001, .010)], mat("mug", (.30, .33, .30), .3, coat=.4), (-.30, .26, 0), 64)
    box("wall", (0, 1.05, .6), (6, .06, 3), mat("wall", (.26, .235, .19), .85, bump=.1, scale=30), 0); sky = mat("sky", (0, 0, 0), 1, emit=(.62, .78, .95), strength=2.6); hill = mat("hill", (0, 0, 0), 1, emit=(.50, .40, .27), strength=1.15); fr = mat("fr", (.42, .40, .35), .6)
    box("sky", (-.55, 1.015, .62), (.92, .008, .70), sky, 0); box("hill", (-.55, 1.010, .36), (.92, .008, .20), hill, 0); [box("fr", (-.55 + x, 1.0, .62), (.035, .05, .74), fr, .004) for x in (-.47, 0, .47)]; [box("fr", (-.55, 1.0, .62 + z), (.97, .05, .035), fr, .004) for z in (-.36, .36)]
    k = light("AREA", (-.85, .80, .72), (0, 0, .05), 15, (1, .90, .74), .55); light("AREA", (.9, -.7, .9), (0, 0, .05), 3.2, (.75, .85, 1), .9); light("AREA", (.3, .2, 1.3), (0, 0, 0), 2.6, (1, .92, .8), .6); bpy.context.scene.view_settings.exposure = .1
    return ((.05, -.72, .33), (.02, .02, .070), 50, 3.2, (0, -.03, .08)) if view == "phone" else ((.0, -.80, .42), (.0, .02, .085), 50, 3.2, (0, -.03, .08))
# ---------------------------------------------------------------- the ground beside the dam, cut open: three wells. The film paints the water
WELLS = (-.9, 2.3, 5.5); PLATEAU, CAM_Z, CAM_Y, LENS, SHIFT = 2.55, 4.1, -15.5, 29.5, -.235
def surface(x):
    from crack import wob
    k = np.clip((x + 6.9) / 3.6, 0, 1); k = k * k * (3 - 2 * k); return -5.2 + (PLATEAU + 5.2) * k + .10 * wob(x, 77, .8) * (.3 + .7 * (1 - k)) + .22 * wob(x, 78, 1.9) * k * (1 - k) * 4
def wells():
    import crack; m = mat("ground", (.3, .3, .3), .9, bump=.35, scale=55, detail=5, spec=.18); n, l = m.node_tree.nodes, m.node_tree.links; a = n.new("ShaderNodeAttribute"); a.attribute_name = "col"; l.new(a.outputs[0], next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]); next(y for y in n if y.type == "BUMP").inputs["Distance"].default_value = .012
    nx, nv, nb = 900, 460, 120; x = np.linspace(-9.8, 9.8, nx); top = surface(x); v = np.linspace(0, 1, nv) ** 1.05; X = np.broadcast_to(x, (nv, nx)); Z = top + (-6.2 - top) * v[:, None]; h, rock, hs, soil = crack.relief(X * .8, Z * .8); dep = np.clip((top - Z) / .55, 0, 1); dirt = 1 - np.clip((dep - .55) * 4 + 1.6 * crack.fbm(X, Z, 1.4, 3, 9), 0, 1)
    H = h * (1 - dirt) + hs * .7 * dirt; C = rock * (1 - dirt[..., None]) + soil * .62 * dirt[..., None]
    for c in WELLS: near = np.abs(X - c); H = np.where(near < .30, H - .22 * np.clip((.30 - near) / .06, 0, 1), H)
    front = np.stack([X, -1.5 - H, Z], 2); d = np.linspace(0, 1, nb)[1:, None] ** 1.6 * 13; bx = np.broadcast_to(x, (nb - 1, nx)); dy = np.broadcast_to(d, bx.shape); back = np.stack([bx, -1.5 - H[0] + dy, top + (.14 * crack.fbm(bx, dy, .7, 5, 200) + .05 * crack.fbm(bx, dy, 4, 4, 201)) * np.clip(dy, 0, 1)], 2); g = np.clip(.5 + 2.2 * crack.fbm(bx, dy, 1.1, 6, 210, .62), 0, 1)[..., None]; cb = np.array([.115, .105, .048]) * (1 - g) + np.array([.36, .285, .165]) * g
    V = np.concatenate([back[::-1], front]); K = np.concatenate([cb[::-1], C]); a_, b_ = V.shape[:2]; idx = np.arange(a_ * b_).reshape(a_, b_); q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], 2).reshape(-1, 4); me = bpy.data.meshes.new("s"); me.vertices.add(a_ * b_); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update()
    at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([np.clip(K, 0, 1).reshape(-1, 3), np.ones((a_ * b_, 1))], 1).astype(np.float32).ravel()); put(bpy.data.objects.new("s", me), m)
    st = mat("steel", (.42, .43, .44), .38, .9, bump=.06, scale=14, rough_var=.15); dk = mat("dk", (.012, .013, .015), .7)
    for c in WELLS:
        for sx in (-1, 1): box("wall", (c + sx * .185, -1.62, (PLATEAU + .85 - 6) / 2), (.055, .16, PLATEAU + .85 + 6), st, .012)
        box("in", (c, -1.52, (PLATEAU - 6) / 2), (.33, .03, PLATEAU + 6), dk, 0); lathe("pipe", [(.21, 0), (.21, .9)], st, (c, -1.45, PLATEAU - .1), 64); lathe("cap", [(.0001, .06), (.20, .06), (.245, .04), (.245, -.05), (.21, -.05)], mat("cap", (.42, .06, .035), .4), (c, -1.45, PLATEAU + .82), 64)
    light("AREA", (-9, -8, 10), (0, -1.5, 0), 2100, (1, .88, .72), 1.8); light("AREA", (10, -7, -1), (2, -1.5, -1), 330, (.60, .77, 1), 3.5); light("AREA", (3, 6, 12), (0, 4, 2), 900, (1, .93, .82), 4); s = bpy.context.scene; s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; s.view_settings.exposure = .55; return ((0, CAM_Y, CAM_Z), (0, 0, CAM_Z), LENS, None, None, SHIFT)
# ---------------------------------------------------------------- the big drain, half painted
def drain():
    from crack import wob; st = mat("st", (.2, .2, .2), .5, bump=.12, scale=9, detail=8); n, l = st.node_tree.nodes, st.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); t = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); geo = n.new("ShaderNodeNewGeometry"); l.new(geo.outputs["Position"], s.inputs[0])
    def rampcol(a, b, sc):
        x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = 9; l.new(t.outputs["Object"], x.inputs["Vector"]); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .36, .66; e[0].color, e[1].color = (*a, 1), (*b, 1); l.new(x.outputs[0], r.inputs[0]); return r
    old = rampcol((.075, .036, .022), (.185, .088, .050), 3.4); new_ = rampcol((.155, .245, .215), (.185, .285, .250), 1.2); e_ = n.new("ShaderNodeTexNoise"); e_.inputs["Scale"].default_value = 2.2; e_.inputs["Detail"].default_value = 4; mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.6, .6, .55); l.new(geo.outputs["Position"], mp.inputs[0]); l.new(mp.outputs[0], e_.inputs["Vector"]); ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .75; l.new(e_.outputs[0], ad.inputs[0]); l.new(s.outputs["Z"], ad.inputs[2]); gt = n.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 1.78; l.new(ad.outputs[0], gt.inputs[0])
    mx = n.new("ShaderNodeMixRGB"); l.new(gt.outputs[0], mx.inputs[0]); l.new(old.outputs[0], mx.inputs[1]); l.new(new_.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], p.inputs["Base Color"]); rr = n.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .78; rr.inputs["To Max"].default_value = .16; l.new(gt.outputs[0], rr.inputs[0]); l.new(rr.outputs[0], p.inputs["Roughness"])
    con = mat("con", (.30, .285, .26), .9, bump=.35, scale=6, detail=10); noisemix(con, (.17, .16, .145), (.36, .345, .315), 1.6); fl = mat("fl", (.2, .19, .17), .55, bump=.25, scale=5, detail=10, rough_var=.3); noisemix(fl, (.10, .095, .085), (.27, .255, .23), 1.3)
    R0 = 1.25; q = (math.pi / 2, 0, 0); lathe("pipe", [(R0, 0), (R0, 1.6), (R0 + .02, 1.6), (R0 + .02, 1.72), (R0, 1.72), (R0, 5)], st, (0, 0, R0 + .22), 160, (-math.pi / 2, 0, 0)); lathe("in", [(R0 - .06, 0), (R0 - .06, 5)], st, (0, 0, R0 + .22), 160, (-math.pi / 2, 0, 0)); lathe("fl", [(R0 - .06, -.02), (R0 + .22, -.02), (R0 + .23, -.01), (R0 + .23, .09), (R0 + .22, .10), (R0, .10)], st, (0, 0, R0 + .22), 160, (-math.pi / 2, 0, 0)); lathe("door", [(.0001, .55), (R0 - .06, .55)], st, (0, 0, R0 + .22), 96, (-math.pi / 2, 0, 0))
    bolt = mat("bolt", (.33, .32, .30), .4, .9); [lathe("b", [(.0001, .05), (.036, .05), (.040, .042), (.040, 0)], bolt, ((R0 + .115) * math.cos(u), -.02, R0 + .22 + (R0 + .115) * math.sin(u)), 6, q) for u in [2 * math.pi * k / 28 for k in range(28)]]; [box("rib", (x, .50, R0 + .22), (.07, .08, 2.2), st, .01) for x in (-.62, 0, .62)]
    box("floor", (0, 0, -.05), (16, 16, .1), fl, 0); box("back", (0, 5, 3), (16, .2, 8), con, 0); [box("sad", (0, y, .15), (2.3, .35, .42), con, .02) for y in (.9, 3)]
    tin = mat("tin", (.42, .42, .43), .3, .9, bump=.03, scale=20); pt = mat("pt", (.17, .28, .245), .10, coat=.5); bx, by = 1.02, -.95; lathe("bucket", [(.0001, .005), (.125, .005), (.130, 0), (.158, .30), (.166, .305), (.163, .315), (.152, .312), (.125, .02)], tin, (bx, by, 0), 96); lathe("paint", [(.0001, .235), (.147, .235)], pt, (bx, by, 0), 64); curve([(bx - .160, by, .29), (bx - .15, by - .10, .20), (bx, by - .20, .13), (bx + .15, by - .10, .20), (bx + .160, by, .29)], .0045, tin)
    for k, (u, ln) in enumerate(((4.3, .17), (4.75, .10), (5.1, .22), (3.9, .08))): c_ = (bx + .162 * math.cos(u), by + .162 * math.sin(u)); curve([(c_[0], c_[1], .312), (c_[0], c_[1], .31 - ln * .5), (bx + .150 * math.cos(u), by + .150 * math.sin(u), .31 - ln)], .010, pt, 3)
    rl = mat("nap", (.17, .275, .24), .9, bump=.6, scale=60); a_ = Vector((.62, -1.05, .055)); lathe("roll", [(.0001, -.12), (.045, -.12), (.048, -.115), (.048, .115), (.045, .12), (.0001, .12)], rl, tuple(a_), 48, (0, math.pi / 2, .35)); wr = mat("wire", (.55, .55, .55), .25, 1); curve([(.735, -1.008, .055), (.775, -.995, .055), (.770, -.985, .16), (.66, -1.02, .20), (.62, -1.04, .24)], .005, wr); curve([(.62, -1.04, .24), (.40, -.62, 1.15), (.23, -.28, 1.95)], .013, mat("pole", (.50, .34, .17), .6), 3)
    k = light("AREA", (-2.6, -2.6, 3.2), (0, 0, 1.2), 300, (1, .86, .66), .6); light("AREA", (3.4, -2.2, 1.6), (.4, 0, 1), 45, (.62, .80, 1), 1.4); light("AREA", (0, 3.5, 5.5), (0, 3, 0), 120, (1, .9, .75), 1.2); bpy.context.scene.view_settings.exposure = .05; return ((.95, -5.6, 1.35), (.24, 0, 1.12), 34, 5.0, (.4, -.6, .8))
# ---------------------------------------------------------------- the radio station's tape machine, seen straight on; the film turns the reels
REELS = ((-.185, .07), (.185, .07))
def tape():
    pan = mat("pan", (.115, .115, .115), .42, .7, bump=.04, scale=240, stretch=(.03, 1, 1)); blk = mat("blk", (.015, .015, .016), .4); alu = mat("alu", (.62, .62, .62), .28, 1, bump=.03, scale=200, stretch=(1, 1, 1)); brown = mat("brown", (.050, .024, .014), .30, bump=.06, scale=600, stretch=(1, 1, 1)); wht = mat("wht", (.7, .69, .64), .6)
    box("panel", (0, .02, 0), (1.5, .04, .9), pan, .004); F = (math.pi / 2, 0, 0)
    for k, (x, z) in enumerate(REELS):
        lathe("pack", [(.052, .012), (.128 if k == 0 else .098, .012), (.128 if k == 0 else .098, -.0)], brown, (x, 0, z), 128, F); c = bpy.data.curves.new("r", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = .0012; c.bevel_depth = .0006
        def loop_(pts):
            sp = c.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
            for p, q in zip(sp.points, pts): p.co = (*q, 0, 1)
        loop_([(.145 * math.cos(2 * math.pi * i / 120), .145 * math.sin(2 * math.pi * i / 120)) for i in range(120)]); loop_([(.012 * math.cos(2 * math.pi * i / 40), .012 * math.sin(2 * math.pi * i / 40)) for i in range(40)])
        for j in range(3):
            m0 = 2 * math.pi * j / 3 + .5; w0 = .80; loop_([(.122 * math.cos(m0 + w0 * (i / 24 * 2 - 1)), .122 * math.sin(m0 + w0 * (i / 24 * 2 - 1))) for i in range(25)] + [(.054 * math.cos(m0 - .62 * (i / 12 * 2 - 1)), .054 * math.sin(m0 - .62 * (i / 12 * 2 - 1))) for i in range(13)])
        o = put(bpy.data.objects.new("r", c)); o.data.materials.append(alu); o.rotation_euler = F; o.location = (x, -.017, z); lathe("hub", [(.0001, .036), (.020, .034), (.024, .028), (.024, .0)], blk, (x, 0, z), 64, F)
        for j in range(3): u = 2 * math.pi * j / 3 + 1.55; box("spl", (x + .016 * math.cos(u), -.038, z + .016 * math.sin(u)), (.004, .006, .014), alu, .001, (0, -u + math.pi / 2, 0))
    zt = -.150; xs = [(-.255, -.075), (-.17, zt), (-.10, zt - .012), (0, zt - .016), (.10, zt - .012), (.17, zt), (.255, -.075)]; pts = [(-.185 - .128, -.008, .07), *[(x, -.008, z) for x, z in xs], (.185 + .098, -.008, .07)]
    for a, b in zip(pts, pts[1:]): v = Vector(b) - Vector(a); box("tp", tuple((Vector(a) + Vector(b)) / 2), (v.length, .006, .0014), brown, 0, (0, -math.atan2(v.z, v.x), 0))
    for x, z in ((-.255, -.080), (-.17, zt + .010), (.17, zt + .010), (.255, -.080)): lathe("g", [(.0001, .022), (.010, .022), (.012, .018), (.012, 0)], alu, (x, 0, z), 48, F)
    box("heads", (0, -.012, zt + .020), (.15, .034, .052), blk, .004); [box("hd", (x, -.020, zt - .004), (.024, .03, .022), alu, .004) for x in (-.045, 0, .045)]; lathe("cap", [(.0001, .032), (.016, .032), (.018, .028), (.018, 0)], blk, (.115, 0, zt - .034), 48, F)
    for x, a in ((-.42, -.35), (-.42 + .0, -.35)): pass
    for x, ang in ((-.415, .42), (.415, .28)):
        box("vu", (x, -.004, -.17), (.150, .012, .092), blk, .004); box("vf", (x, -.0105, -.166), (.132, .002, .072), mat("vf", (.66, .56, .36), .6, emit=(1, .74, .38), strength=.55), .001); box("nd", (x + .026 * math.sin(ang), -.0125, -.196 + .030 * math.cos(ang)), (.0014, .001, .062), blk, 0, (0, ang, 0)); box("rd", (x + .048, -.0123, -.140), (.030, .001, .004), mat("rd", (.6, .05, .03), .5), 0, (0, .3, 0))
    for k, x in enumerate((-.11, -.055, 0, .055, .11)): box("bt", (x, -.010, -.262), (.044, .022, .030), wht if k != 2 else mat("gb", (.10, .34, .13), .4, emit=(.12, .8, .22), strength=.5), .004)
    for x in (-.45, -.37, .37, .45): lathe("kn", [(.0001, .028), (.018, .028), (.021, .024), (.023, .0)], alu, (x, 0, -.285), 48, F)
    light("AREA", (-.7, -1.2, .95), (0, 0, 0), 11, (1, .87, .70), .5); light("AREA", (.9, -1.1, -.2), (0, 0, 0), 2.6, (.6, .78, 1), .8); bpy.context.scene.view_settings.exposure = -.05; return ((0, -1.55, -.05), (0, 0, -.05), 55, None, None)
VIEWS = {"wells": wells, "drain": drain, "tape": tape, "glasses": lambda: glasses(False), "glasses_tall": lambda: glasses(True), "folder": lambda: folder("folder"), "phone": lambda: telephone("phone"), "phone_tall": lambda: telephone("tall")}
if __name__ == "__main__":
    view, out, w, h, n = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); s = reset(w, h, n); s.cycles.adaptive_threshold = .03; loc, tgt, lens, fs, foc, *more = VIEWS[view](); cam = camera(loc, tgt, lens, fs, foc); cam.data.shift_y = more[0] if more else 0; print(view, round(shoot(out), 1), flush=True)
    if view not in ("wells", "tape"):  # how far away everything is, so that the film can move the camera a little
        m = bpy.data.materials.new("z"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c = nt.nodes.new("ShaderNodeCameraData"); d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[0].default_value = .5 * (Vector(loc) - Vector(tgt)).length; e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(c.outputs["View Z Depth"], d.inputs[1]); nt.links.new(d.outputs[0], e.inputs["Color"]); nt.links.new(e.outputs[0], o.inputs[0]); s.view_layers[0].material_override = m; s.view_settings.view_transform = "Raw"; s.view_settings.look = "None"; s.view_settings.exposure = 0
        s.cycles.samples = 6; s.cycles.use_denoising = False; s.camera.data.dof.use_dof = False; s.render.image_settings.color_depth = "16"; shoot(out.replace(".png", "_z.png"))
