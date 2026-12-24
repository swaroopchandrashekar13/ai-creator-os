"""An empty conference room at night, 1986: a table, a speakerphone, notes, a hard hat. Nobody is shown: we do not know how they looked that night.
python room.py view out.png W H samples"""
from base import *
import bmesh, random
R = random.Random(4)
def box(name, loc, size, m, bevel=.01, rot=(0, 0, 0), seg=3):
    me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new(name, me), m); o.location = loc; o.rotation_euler = rot
    if bevel: d = o.modifiers.new("b", "BEVEL"); d.width = bevel; d.segments = seg; d.limit_method = "ANGLE"
    return o
def lathe(name, prof, m, loc=(0, 0, 0), n=64, rot=(0, 0, 0), sx=1.0):
    v = [(r * math.cos(2 * math.pi * i / n) * sx, r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    f = [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); [setattr(p, "use_smooth", True) for p in me.polygons]
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    o = put(bpy.data.objects.new(name, me), m); o.location = loc; o.rotation_euler = rot; return o
def mathutils_eul(a):
    from mathutils import Matrix
    return (Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")).to_euler()
def words(s, loc, size, m, rot=(0, 0, 0), align="CENTER"):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = align; c.extrude = .0002; o = put(bpy.data.objects.new("t", c)); o.data.materials.append(m); o.location = loc; o.rotation_euler = rot; return o
def wood(name, a, b, rough=.28):
    m = mat(name, a, rough, coat=.35); n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    t = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.1, 15, 15); x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 2.2; x.inputs["Detail"].default_value = 9; x.inputs["Distortion"].default_value = .7
    r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .72; r.color_ramp.elements[1].color = (*b, 1)
    l.new(t.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], x.inputs["Vector"]); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"]); return m
def sheet_mat():
    """Paper with rows of typing, too small to read."""
    m = mat("paper", (.80, .78, .72), .8); n, l = m.node_tree.nodes, m.node_tree.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    t = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(t.outputs["Object"], s.inputs[0]); w = n.new("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 95; l.new(s.outputs["Y"], w.inputs[0])
    f = n.new("ShaderNodeMath"); f.operation = "FRACT"; l.new(w.outputs[0], f.inputs[0]); g = n.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .62; l.new(f.outputs[0], g.inputs[0])
    x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 230; l.new(t.outputs["Object"], x.inputs["Vector"]); h = n.new("ShaderNodeMath"); h.operation = "GREATER_THAN"; h.inputs[1].default_value = .47; l.new(x.outputs[0], h.inputs[0])
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY"; l.new(g.outputs[0], a.inputs[0]); l.new(h.outputs[0], a.inputs[1]); ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; l.new(s.outputs["X"], ab.inputs[0]); mg = n.new("ShaderNodeMath"); mg.operation = "LESS_THAN"; mg.inputs[1].default_value = .083; l.new(ab.outputs[0], mg.inputs[0])
    c = n.new("ShaderNodeMath"); c.operation = "MULTIPLY"; l.new(a.outputs[0], c.inputs[0]); l.new(mg.outputs[0], c.inputs[1]); q = n.new("ShaderNodeMix"); q.data_type = "RGBA"; q.inputs[6].default_value = (.80, .78, .72, 1); q.inputs[7].default_value = (.10, .10, .11, 1); l.new(c.outputs[0], q.inputs[0]); l.new(q.outputs[2], p.inputs["Base Color"]); return m
def phone(led):
    body = mat("body", (.055, .053, .050), .42, bump=.10, scale=420); key = mat("key", (.42, .40, .36), .45); dark = mat("dark", (.008, .008, .008), .6); wht = mat("wht", (.75, .74, .70), .6)
    tilt = math.atan2(.032, .24); up = lambda y: .048 + (y + .12) / .24 * .032
    me = extrude("base", [(-.12, 0), (.128, 0), (.128, .081), (-.12, .048)], .30, body, .007); me.rotation_euler = (0, 0, math.radians(90)); me.scale.y = 1
    # after the turn: x is the width (0.30), y the depth; the front edge is at y=-0.12
    rot = (tilt, 0, 0)
    for i in range(15): box("slot", (-.075, -.078 + i * .0115, up(-.078 + i * .0115) + .0003), (.108, .0042, .003), dark, .0012, rot, 2)
    for r in range(4):
        for c in range(3): y = -.065 + r * .030; box("k", (.040 + c * .034, y, up(y) + .003), (.025, .020, .009), key, .003, rot); words("*0#789456123"[r * 3 + c], (.040 + c * .034, y - .005, up(y) + .0082), .013, dark, rot)
    y = .084
    for c, s in enumerate(("LINE", "HOLD", "MUTE")):
        box("f", (.036 + c * .038, y, up(y) + .003), (.030, .014, .009), key if c < 2 else mat("mutekey", (.30, .29, .27), .45), .003, rot); words(s, (.036 + c * .038, y - .0165, up(y - .0165) + .0006), .0072, wht, rot)
    red = mat("led", (.25, .01, .008), .3, emit=(1, .028, .012), strength=9 if led else 0.0); o = lathe("led", [(0.0001, .0072), (.0026, .0066), (.0042, .0044), (.0046, 0)], red, (.112, y + .0215, up(y + .0215)), 24, rot)
    if led: light("POINT", (.112, y + .0215, up(y) + .026), (0, 0, 0), .05, (1, .06, .03), .004)
    pts = [(-.13, .10, .02), (-.22, .20, .006), (-.30, .34, .006), (-.24, .52, .006), (-.34, .75, .006)]; c = bpy.data.curves.new("cord", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .0028; sp = c.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    put(bpy.data.objects.new("cord", c)).data.materials.append(dark)
def scene(view, w, h, samples):
    s = reset(w, h, samples, exposure=.35); s.cycles.max_bounces = 5; led = view in ("mute", "wide_muted", "hat", "phone_muted", "hat_tall", "phone_tall")
    table = wood("table", (.060, .024, .011), (.155, .070, .032)); wall = mat("wall", (.21, .20, .185), .85, bump=.05, scale=70); floor = mat("floor", (.045, .045, .05), .9); vinyl = mat("vinyl", (.018, .017, .017), .42, bump=.12, scale=140); chrome = mat("chrome", (.6, .6, .6), .22, 1)
    paper = sheet_mat(); yel = mat("pad", (.72, .60, .20), .8); china = mat("china", (.70, .68, .63), .22, coat=.4); coffee = mat("coffee", (.02, .008, .003), .08)
    box("top", (0, 0, -.02), (4.6, 1.45, .04), table, .008); box("under", (0, 0, -.40), (3.2, .55, .7), wood("t2", (.03, .012, .006), (.07, .03, .014)), .01); box("floor", (0, 0, -.76), (14, 14, .02), floor, 0)
    box("back", (0, 3.1, .8), (14, .1, 3.4), wall, 0); box("leftw", (-4.4, 0, .8), (.1, 14, 3.4), wall, 0); box("ceil", (0, 0, 2.05), (14, 14, .05), mat("ceil", (.3, .3, .29), .9), 0)
    for wx in (-1.75, 1.25):  # two windows with blinds, and a blue night behind them
        box("night", (wx, 3.045, .95), (1.7, .01, 1.15), mat("night", (0, 0, 0), 1, emit=(.10, .20, .42), strength=.85), 0); bl = mat("blind", (.34, .33, .31), .6)
        for i in range(27): box("sl", (wx, 2.99, .40 + i * .0425), (1.74, .034, .0022), bl, 0, (math.radians(38), 0, 0))
        box("fr", (wx, 3.0, 1.56), (1.84, .08, .06), bl, .006); box("fr", (wx, 3.0, .355), (1.84, .10, .04), bl, .006)
    def chair(x, y, a):
        c = math.cos(a); si = math.sin(a); put_ = lambda dx, dy: (x + dx * c - dy * si, y + dx * si + dy * c)
        box("seat", (*put_(0, 0), -.28), (.50, .48, .09), vinyl, .035, (0, 0, a), 4); px = put_(0, .25); box("bk", (*px, .13), (.48, .075, .50), vinyl, .034, (math.radians(-9), 0, a), 4); q = put_(0, .27); box("post", (*q, -.17), (.06, .02, .40), chrome, .004, (0, 0, a)); box("leg", (x, y, -.52), (.05, .05, .42), chrome, .01)
    for k, x in enumerate((-1.75, -1.02, -.30, .48, 1.22, 1.95)): chair(x, 1.02 + R.uniform(-.04, .10), R.uniform(-.22, .22))
    for k, x in enumerate((-1.6, -.85, .95, 1.7)): chair(x, -1.10 - R.uniform(0, .1), math.pi + R.uniform(-.25, .25))
    chair(-2.62, .05, math.pi / 2)
    for x, y, a in ((-1.65, .42, .06), (-1.42, .47, -.22), (-.92, .45, .10), (.52, .50, -.08), (.70, .44, .30), (1.35, .43, .12), (-1.5, -.45, 3.0), (-.66, -.48, 3.3), (.98, -.47, 3.05), (1.72, -.42, 2.9), (-.38, .30, .35), (.42, -.30, 2.7)):
        for j in range(R.randint(1, 3)): box("sheet", (x + R.uniform(-.012, .012), y + R.uniform(-.012, .012), .0008 + j * .0010), (.216, .279, .0008), paper, 0, (0, 0, a + R.uniform(-.06, .06)))
    for x, y, a in ((-1.12, .40, .15), (.30, .47, -.1), (1.58, .40, .2), (-1.02, -.45, 3.2)): box("pad", (x, y, .004), (.15, .22, .008), yel, .001, (0, 0, a))
    for x, y, a in ((-1.6, .30, .7), (-.80, .34, -.5), (.60, .32, 1.0), (1.45, .28, .4), (-.52, -.34, .3), (1.05, -.33, 2.2)): lathe("pen", [(.0001, 0), (.002, .012), (.0038, .022), (.0038, .15), (.0001, .15)], mat("pen", R.choice([(.35, .22, .02), (.02, .03, .10), (.02, .02, .02)]), .35), (x, y, .0045), 12, (math.pi / 2, 0, a))
    for x, y in ((-1.28, .28), (.86, .30), (1.95, .25), *(() if view == "pencil" else ((-.35, -.42),))):
        lathe("cup", [(.0001, .004), (.030, .004), (.034, .0), (.040, .03), (.042, .085), (.0395, .085), (.037, .03), (.0001, .012)], china, (x, y, 0), 48); lathe("cf", [(.0001, .066), (.0405, .066)], coffee, (x, y, 0), 48)
    phone(led)
    key = light("AREA", (-.2, .25, 1.75), (-.02, .02, 0), 34 if view != "wide_dim" else 16, (1, .80, .58), .55); key.data.spread = math.radians(110)
    light("AREA", (2.6, .4, 1.95), (1.6, .2, 0), 11, (1, .78, .55), .5).data.spread = math.radians(100); light("AREA", (-1.75, 2.6, 1.1), (-.8, .2, 0), 14, (.35, .55, 1), 1.4); light("AREA", (1.25, 2.6, 1.1), (.6, .2, 0), 12, (.35, .55, 1), 1.4)
    if view in ("hat", "hat_tall"):
        hatm = mat("hat", (.74, .74, .72), .30, coat=.5, bump=.02, scale=30); hx, hy = -.40, .02; prof = [(.0001, .150), (.03, .149), (.06, .143), (.085, .130), (.105, .108), (.117, .078), (.123, .045), (.125, .018), (.150, .010), (.152, .006), (.146, .004), (.120, .010)]
        lathe("hat", prof, hatm, (hx, hy, .0), 96, (0, 0, .5), 1.16)
        for q in (-.030, 0, .030):
            v = [(hx + 0, hy, 0)]; c = bpy.data.curves.new("rib", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .0065; sp = c.splines.new("NURBS"); half = [(1.16 * math.sqrt(max(0, r_ * r_ - q * q)), z_ - .0015) for r_, z_ in prof[1:8] if r_ > abs(q) + .004]; P_ = [(-a_, q, z_) for a_, z_ in half[::-1]] + [(0, q, .1485 - abs(q) * .14)] + [(a_, q, z_) for a_, z_ in half]; sp.points.add(len(P_) - 1); sp.use_endpoint_u = True; sp.order_u = 4
            for p, z in zip(sp.points, P_): p.co = (*z, 1)
            o = put(bpy.data.objects.new("rib", c)); o.data.materials.append(hatm); o.location = (hx, hy, 0); o.rotation_euler = (0, 0, .5)
        brim = lathe("peak", [(.10, .012), (.150, .008), (.172, .002), (.171, -.001), (.10, .006)], hatm, (hx + .022, hy + .012, .004), 96, (0, 0, .5), 1.16)
    V = {"wide": ((-1.55, -1.75, .62), (.25, .55, .06), 30, 3.2, (0, 0, .05)), "phone": ((-.42, -.78, .34), (.02, .03, .03), 50, 2.4, (0, -.03, .05)), "mute": ((.02, -.33, .235), (.088, .072, .068), 62, 3.0, (.112, .10, .075)), "hat": ((-.95, -.78, .27), (-.30, .10, .065), 46, 2.4, (-.44, -.06, .08))}
    V["wide_muted"] = V["wide"]; V["phone_muted"] = V["phone"]; V["hat_tall"] = ((-.95, -.78, .30), (-.38, .02, .085), 50, 2.4, (-.44, -.06, .08)); V["phone_tall"] = ((-.40, -.80, .40), (.0, .03, .03), 52, 2.4, (0, -.03, .05)); V["mute_off"] = V["mute"]; V["pencil"] = ((-.52, -.66, .21), (-.365, -.345, .0), 62, 9, (-.38, -.35, .004)); V["clock"] = ((0, .3, .92), (0, 3.0, 1.02), 105, 2.0, (0, 2.98, 1.02))
    if view in ("mute", "mute_off"): s.view_settings.exposure = -.55
    if view == "pencil":  # a real ring is 3.7 m across: a short piece of it is almost straight
        c = bpy.data.curves.new("oring", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .0036; c.bevel_resolution = 12; sp = c.splines.new("POLY"); A_ = [math.radians(k * .4) for k in range(-90, 91)]; sp.points.add(len(A_) - 1)
        for p, u in zip(sp.points, A_): p.co = (-.36 + .55 * .82 * 0 + 1.85 * math.sin(u) * .86 + 1.85 * (1 - math.cos(u)) * .5, -.27 + 1.85 * math.sin(u) * .5 - 1.85 * (1 - math.cos(u)) * .86, .0037, 1)
        o = put(bpy.data.objects.new("oring", c)); o.data.materials.append(mat("oring", (.014, .014, .015), .38, bump=.05, scale=300))
        pc = lathe("pc", [(.0001, 0), (.0008, .0012), (.0009, .004)], mat("lead", (.03, .03, .035), .4, .4), (0, 0, 0), 24); a_ = math.radians(-36); L_ = .19; R_ = mathutils_eul(a_)
        body = lathe("pb", [(.0009, .004), (.0040, .021)], mat("cedar", (.52, .30, .15), .7), (0, 0, 0), 24); hexa = lathe("ph", [(.0042, .020), (.0042, L_ - .02)], mat("yellow", (.72, .34, .012), .28, coat=.6), (0, 0, 0), 6); [setattr(p, "use_smooth", False) for p in hexa.data.polygons]; fer = lathe("pf", [(.0041, L_ - .02), (.0044, L_ - .018), (.0044, L_ - .006), (.0040, L_ - .005)], chrome, (0, 0, 0), 24); er = lathe("pe", [(.0040, L_ - .006), (.0040, L_ + .003), (.0030, L_ + .006), (.0001, L_ + .0065)], mat("rubber2", (.50, .16, .14), .8), (0, 0, 0), 24)
        for o in (pc, body, hexa, fer, er): o.rotation_euler = R_; o.location = (-.432, -.360, .0040)
    if view == "clock":
        lathe("rim", [(.150, -.01), (.172, -.01), (.176, .010), (.170, .030), (.156, .032), (.152, .012)], mat("rim", (.02, .02, .02), .35, coat=.4), (0, 2.985, 1.02), 96, (math.pi / 2, 0, 0)); lathe("face", [(.0001, .006), (.156, .006)], mat("face", (.80, .79, .74), .6), (0, 2.985, 1.02), 96, (math.pi / 2, 0, 0)); blk = mat("blk", (.02, .02, .02), .5)
        for k in range(60): u = k * math.pi / 30; q_ = .138 if k % 5 else .131; box("tk", (q_ * math.sin(u), 2.9775, 1.02 + q_ * math.cos(u)), (.0022 if k % 5 else .0055, .001, .010 if k % 5 else .024), blk, 0, (0, u, 0))
        for k in range(1, 13): u = k * math.pi / 6; words(str(k), (.106 * math.sin(u), 2.977, 1.02 + .106 * math.cos(u) - .0095), .028, blk, (math.pi / 2, 0, 0))
        light("AREA", (-.55, 1.9, 1.75), (0, 3, 1.02), 7, (1, .82, .62), .35)
    loc, tgt, lens, fs, foc = V[view]; camera(loc, tgt, lens, fs, foc); return s
if __name__ == "__main__":
    view, out, w, h, n = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); s = scene(view, w, h, n); s.cycles.adaptive_threshold = .03
    print(view, round(shoot(out), 1), flush=True)
    if view not in ("mute_off", "wide_muted", "phone_muted", "clock"):  # how far away everything is, so the film can move the camera a little: 1/z, 16 bit
        m = bpy.data.materials.new("z"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c = nt.nodes.new("ShaderNodeCameraData"); d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[0].default_value = .25; e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(c.outputs["View Z Depth"], d.inputs[1]); nt.links.new(d.outputs[0], e.inputs["Color"]); nt.links.new(e.outputs[0], o.inputs[0]); s.view_layers[0].material_override = m; s.view_settings.view_transform = "Raw"; s.view_settings.look = "None"; s.view_settings.exposure = 0
        s.cycles.samples = 6; s.cycles.use_denoising = False; s.camera.data.dof.use_dof = False; s.render.image_settings.color_depth = "16"; print("depth", round(shoot(out.replace(".png", "_z.png")), 1), flush=True)
