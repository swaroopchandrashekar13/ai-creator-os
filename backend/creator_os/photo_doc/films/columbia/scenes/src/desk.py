"""An office at NASA in January 2003, at night: a screen with an email that is not sent. Nobody is shown. The screen itself is rendered
plain white and filled in while the film is drawn, so that what stands on it can change. python desk.py desk|desk_tall [final]"""
from room import *
from base import *
import random, sys
OUT = WORK
SW, SH = 0.340, 0.272  # a seventeen inch screen, 5:4
def glass():
    m = bpy.data.materials.new("scr"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e = n.new("ShaderNodeEmission"); o = n.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = (0.86, 0.93, 1.0, 1); e.inputs[1].default_value = 1.05; l.new(e.outputs[0], o.inputs[0]); return m
def desk():
    wood("desk", (.070, .034, .018), (.165, .085, .042), .30); box("top", (0, 0, -.02), (2.6, 1.5, .04), bpy.data.materials["desk"], .004); box("wall", (0, 1.25, .8), (6, .06, 3), mat("wall", (.17, .18, .19), .9, bump=.05, scale=90), 0)
    blk = mat("blk", (.016, .017, .019), .42, bump=.02, scale=900); sil = mat("sil", (.30, .31, .33), .38, .6); T = math.radians(-7); z0 = .275
    e = bpy.data.objects.new("mon", None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects)
    box("bez", (0, .020, 0), (SW + .042, .036, SH + .046), blk, .006); box("back", (0, .060, 0), (SW - .02, .060, SH - .02), blk, .02); box("scr", (0, .0015, .003), (SW, .001, SH), glass(), 0); box("lamp", (SW / 2 - .012, .0012, -SH / 2 - .013), (.007, .002, .0022), mat("led", (.1, .6, .2), .4, emit=(.2, 1, .35), strength=5), 0)
    for o in set(bpy.data.objects) - before: o.parent = e
    e.location = (0, .24, z0); e.rotation_euler = (T, 0, 0); box("neck", (0, .335, .12), (.09, .03, .24), blk, .008); lathe("foot", [(.0001, .016), (.105, .012), (.118, .004), (.118, 0)], blk, (0, .305, 0), 96)
    # the keyboard of that time: beige-grey, tall keys
    kb = mat("kb", (.36, .355, .33), .55); ky = mat("ky", (.47, .465, .43), .5); k2 = mat("k2", (.27, .27, .26), .5); box("kbody", (-.02, .000, .010), (.455, .160, .020), kb, .006, (math.radians(3), 0, 0)); g = random.Random(4)
    for r in range(5):
        x = -.232 + .004
        for c in range(15):
            w = .0275 if (r, c) in ((1, 0), (2, 0), (3, 0)) else .0168; y = .040 - r * .0192
            if r == 4 and c in range(4, 10):
                if c == 4: box("k", (x + .052, y, .0238), (.104, .0168, .010), ky, .002, (math.radians(3), 0, 0)); x += .1072
                continue
            if x + w > .205: break
            box("k", (x + w / 2, y, .0238 + .0010 * (2 - r) * .4), (w, .0168, .010), k2 if c == 0 or x > .175 else ky, .002, (math.radians(3), 0, 0)); x += w + .0024
    for r in range(1): [box("f", (-.228 + c * .0302, .064, .0245), (.0225, .0125, .008), k2, .002, (math.radians(3), 0, 0)) for c in range(14)]
    pad = mat("pad", (.020, .030, .055), .85); box("pad", (.335, .000, .0015), (.21, .18, .003), pad, .001, (0, 0, .06))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(.33, -.005, .010)); m = bpy.context.object; m.scale = (.030, .054, .024); m.rotation_euler = (0, 0, .12); bpy.ops.object.shade_smooth(); m.data.materials.append(kb); box("wheel", (.3235, .030, .0325), (.005, .014, .004), k2, .001, (0, 0, .12))
    pp = mat("pp", (.70, .69, .65), .85)
    for k in range(6): box("sh", (-.47 + g.uniform(-.004, .004), .06 + g.uniform(-.004, .004), .001 + k * .0009), (.216, .279, .0008), pp, 0, (0, 0, .22 + g.uniform(-.03, .03)))
    lathe("mug", [(.0001, .004), (.034, .004), (.038, 0), (.041, .02), (.041, .092), (.0385, .092), (.0375, .02), (.0001, .012)], mat("china", (.10, .15, .24), .25, coat=.5), (.47, .24, 0), 64); lathe("cf", [(.0001, .074), (.0386, .074)], mat("coffee", (.02, .008, .003), .08), (.47, .24, 0), 48)
    pen = [(.0001, 0), (.0012, .003), (.0040, .022), (.0044, .10), (.0040, .138), (.0001, .139)]; lathe("pen", pen, mat("pen", (.02, .03, .10), .22, coat=.5), (-.36, -.08, .0046), 32, (math.pi / 2, 0, .9))
    for k in range(9): box("bind", (-.95 + k * .062, 1.05, .17), (.055, .24, .32), mat("b%d" % k, [(.10, .11, .13), (.20, .05, .04), (.07, .10, .16), (.22, .21, .19)][k % 4], .6), .004)
    for k in range(5): box("bind", (.62 + k * .066, 1.05, .16), (.058, .24, .30), mat("c%d" % k, [(.18, .17, .15), (.06, .08, .13), (.13, .13, .14)][k % 3], .6), .004)
    lamp = light("AREA", (-.95, .10, .62), (-.35, .12, 0), 9, (1, .74, .46), .22); lamp.data.spread = math.radians(95); light("AREA", (1.4, -1.0, 1.3), (0, .1, 0), 2.6, (.55, .72, 1), 1.0); light("AREA", (-.4, .95, .02), (-.4, 1.2, .5), 1.2, (1, .72, .45), .5)
    bpy.context.scene.view_settings.exposure = .25; return e
def corners(e):
    bpy.context.view_layer.update(); return [e.matrix_world @ Vector(p) for p in ((-SW / 2, 0, SH / 2 + .003), (SW / 2, 0, SH / 2 + .003), (SW / 2, 0, -SH / 2 + .003), (-SW / 2, 0, -SH / 2 + .003))]
if __name__ == "__main__":
    from bpy_extras.object_utils import world_to_camera_view as f
    fin = "final" in sys.argv
    for sc in [a for a in sys.argv[1:] if a != "final"]:
        tall = sc.endswith("tall"); w, h = ((1134, 2016) if tall else (2016, 1134)) if fin else ((360, 640) if tall else (768, 432)); s = reset(w, h, 64 if fin else 20); e = desk()
        loc, tgt, lens = ((.20, -1.06, .47), (.035, .10, .232), 50) if not tall else ((.10, -1.30, .62), (.015, .10, .215), 58); c = camera(loc, tgt, lens, 3.2, (0, .24, .26)); bpy.context.view_layer.update()
        q = [f(s, c, p) for p in corners(e)]; print("SCREEN", sc, [(round(p.x * w, 1), round((1 - p.y) * h, 1)) for p in q], flush=True); print("DONE", sc, round(shoot(OUT + ("final/" if fin else "t_") + sc + ".png"), 1), flush=True)
