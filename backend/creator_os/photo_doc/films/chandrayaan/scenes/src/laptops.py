"""Two laptops on a table at home, at night: the new picture on one, the old one on the other. That is how he looked for it; what his
table looked like is not known, so this one is ours, and nobody is shown. The screens are rendered white and filled while the film is
drawn. python laptops.py wide [final]"""
from room import *
from base import *
import random, sys
OUT = WORK
W, D = 0.330, 0.226  # a fourteen inch laptop, seen from the table it stands on
SW, SH = 0.302, 0.189
def glass(k):
    m = bpy.data.materials.new("scr%d" % k); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e = n.new("ShaderNodeEmission"); o = n.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = (0.90, 0.95, 1.0, 1); e.inputs[1].default_value = 1.35; l.new(e.outputs[0], o.inputs[0]); return m
def laptop(k, loc, turn, body, lean=17):
    e = bpy.data.objects.new("lap%d" % k, None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects)
    blk = mat("bz%d" % k, (.010, .010, .011), .35); ky = mat("ky%d" % k, (.022, .022, .024), .55)
    box("base", (0, 0, .009), (W, D, .014), body, .005); box("well", (0, .030, .0162), (W - .030, .108, .0010), mat("we%d" % k, (.03, .03, .032), .6), .0006); box("touch", (0, -.070, .0163), (.104, .066, .0008), mat("tp%d" % k, (.16, .165, .17), .3, .3), .0006)
    for r in range(5):
        for c in range(14):
            if r == 4 and 3 < c < 9: continue
            box("k", (-.1385 + c * .0213, .074 - r * .0213, .0180), (.0182, .0182, .0022), ky, .0010)
    box("space", (-.0107 + .0106, .074 - 4 * .0213, .0180), (.1030, .0182, .0022), ky, .0010)
    a = math.radians(lean); h = bpy.data.objects.new("lid%d" % k, None); bpy.context.scene.collection.objects.link(h); inner = set(bpy.data.objects)
    box("lid", (0, .0035, .112), (W, .0050, .222), body, .004); box("bez", (0, .0006, .112), (W - .006, .0012, .216), blk, .0006); box("scr", (0, -.0002, .1145), (SW, .0006, SH), glass(k), 0)
    for o in set(bpy.data.objects) - inner: o.parent = h
    h.parent = e; h.location = (0, D / 2 - .004, .012); h.rotation_euler = (-a, 0, 0)
    for o in set(bpy.data.objects) - before - {e}:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, turn); return h
def corners(h):
    bpy.context.view_layer.update(); z = .1145; return [h.matrix_world @ Vector(p) for p in ((-SW / 2, -.0005, z + SH / 2), (SW / 2, -.0005, z + SH / 2), (SW / 2, -.0005, z - SH / 2), (-SW / 2, -.0005, z - SH / 2))]
def table():
    wood("desk", (.085, .042, .020), (.20, .105, .050), .34); box("top", (0, .10, -.02), (2.4, 1.2, .04), bpy.data.materials["desk"], .004); box("wall", (0, 1.10, .8), (6, .06, 3), mat("wall", (.20, .19, .165), .9, bump=.05, scale=90), 0)
    a = laptop(1, (-.205, .02, 0), math.radians(9), mat("grey", (.20, .205, .215), .35, .7)); b = laptop(2, (.205, .02, 0), math.radians(-9), mat("dark", (.035, .036, .040), .42, .3))
    lathe("mug", [(.0001, .004), (.034, .004), (.038, 0), (.041, .02), (.041, .092), (.0385, .092), (.0375, .02), (.0001, .012)], mat("china", (.42, .10, .045), .3, coat=.5), (.012, .255, 0), 64); lathe("tea", [(.0001, .078), (.0386, .078)], mat("tea", (.16, .060, .018), .1), (.012, .255, 0), 48)
    pp = mat("pp", (.70, .69, .65), .85); g = random.Random(4)
    for k in range(4): box("sh", (-.52 + g.uniform(-.004, .004), -.04 + g.uniform(-.004, .004), .001 + k * .0009), (.150, .210, .0008), pp, 0, (0, 0, .25 + g.uniform(-.05, .05)))
    lathe("pen", [(.0001, 0), (.0012, .003), (.0040, .022), (.0044, .10), (.0040, .138), (.0001, .139)], mat("pen", (.02, .03, .10), .22, coat=.5), (-.50, -.09, .0076), 32, (math.pi / 2, 0, .9))
    for k in range(7): box("book", (-.98 + k * .043, .92, .13 + .008 * (k % 3)), (.036, .19, .24 + .016 * (k % 3)), mat("k%d" % k, [(.16, .05, .03), (.05, .08, .13), (.20, .17, .10), (.05, .09, .06), (.12, .12, .13)][k % 5], .7), .003)
    lamp = light("AREA", (.95, .55, .62), (.40, .10, 0), 7.5, (1, .70, .42), .20); lamp.data.spread = math.radians(110); light("AREA", (-1.4, -1.0, 1.3), (0, .1, 0), 1.6, (.50, .68, 1), 1.0); light("AREA", (.9, .80, .20), (.9, 1.1, .8), 1.6, (1, .70, .42), .4)
    bpy.context.scene.view_settings.exposure = .30; return a, b
if __name__ == "__main__":
    from bpy_extras.object_utils import world_to_camera_view as f
    fin = "final" in sys.argv
    for sc in [a for a in sys.argv[1:] if a != "final"]:
        w, h = (2208, 1242) if fin else (736, 414); s = reset(w, h, 40 if fin else 16); q = table()
        c = camera((.02, -.95, .47), (0, .085, .118), 48, 4.0, (0, .10, .12)); bpy.context.view_layer.update()
        for k, l in enumerate(q): p = [f(s, c, v) for v in corners(l)]; print("SCREEN", sc, k, [(round(v.x * w, 1), round((1 - v.y) * h, 1)) for v in p], flush=True)
        print("DONE", sc, round(shoot(OUT + ("final/" if fin else "t_") + "laptops.png"), 1), flush=True)
