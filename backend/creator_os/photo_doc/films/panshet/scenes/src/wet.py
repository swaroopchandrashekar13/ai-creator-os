"""What the two flood pictures share: noise, sheets of ground and water, a grey monsoon sky, and the two maps with which the film makes the water move."""
import json
from functools import lru_cache
from pathlib import Path

import bpy
import numpy as np
from base import put, shoot


@lru_cache(maxsize=256)
def _grid(seed):
    return np.random.default_rng(seed).uniform(-1, 1, (512, 512))


def cloud(x, y, size, seed):
    """Value noise, about -1 to 1."""
    q = _grid(seed)
    u, v = x / size + 1000, y / size + 1000
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda m, n: q[(j + n) % 512, (i + m) % 512]
    return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def many(x, y, size, seed, n=5):
    return sum(cloud(x, y, size / 2.1**k, seed + k) / 1.8**k for k in range(n))


def sheet(name, xs, ys, z, m):
    X, Y = np.meshgrid(xs, ys)
    v = np.stack([X, Y, z(X, Y)], 2).reshape(-1, 3)
    a, b = len(xs), len(ys)
    i = (np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]).ravel()
    f = np.stack([i, i + 1, i + a + 1, i + a], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    return put(bpy.data.objects.new(name, me), m)


def told(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, em = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    l.new(em.outputs[0], out.inputs[0])
    build(n, l, em)
    return m


def where(n, l, em):
    g, a = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value, a.inputs[2].default_value = (1 / 1600, 1 / 1600, 1 / 400), (0.5, 0.4, 0.5)   # board.py has these numbers too
    l.new(g.outputs["Position"], a.inputs[0])
    l.new(a.outputs[0], em.inputs[0])


def flat(v):
    def build(n, l, em):
        em.inputs[0].default_value = (v, v, v, 1)
    return build


def sky(s, power=1.5):
    """Grey light from everywhere."""
    w = s.world.node_tree
    bg = w.nodes["Background"]
    tc, sep, ramp, noise, mix, mp = (w.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeTexNoise", "ShaderNodeMixRGB", "ShaderNodeMapping"))
    mp.inputs["Scale"].default_value = (1.3, 1.3, 4.6)
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 2.2, 8
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.60, 0.68, 0.74, 1)
    e[1].position, e[1].color = 0.5, (0.20, 0.25, 0.31, 1)
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.8
    for a, b in ((tc.outputs["Generated"], sep.inputs[0]), (sep.outputs[2], ramp.inputs[0]), (tc.outputs["Generated"], mp.inputs[0]), (mp.outputs[0], noise.inputs["Vector"]),
                 (ramp.outputs[0], mix.inputs[1]), (noise.outputs[0], mix.inputs[2]), (mix.outputs[0], bg.inputs[0])):
        w.links.new(a, b)
    bg.inputs[1].default_value = power
    return bg


def maps(s, bg, c, out: Path, name: str, view: str):
    """Where each pixel lies, and which are water: flat light, one sample a pixel. And the camera, for what the film lets fly through the picture."""
    s.view_settings.view_transform, s.view_settings.exposure, s.view_settings.look = "Raw", 0, "None"
    s.cycles.use_denoising, s.cycles.max_bounces, bg.inputs[1].default_value = False, 0, 0
    s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.color_depth = "PNG", "RGB", "16"
    for lamp in [q for q in bpy.data.objects if q.type == "LIGHT"]:
        lamp.hide_render = True
    s.cycles.samples = 1
    s.cycles.filter_width = 0.01
    at, wet, dry = told("where", where), told("wet", flat(1.0)), told("dry", flat(0.0))
    for q in bpy.data.objects:
        if q.type == "MESH":
            q.data.materials.clear()
            q.data.materials.append(at)
    shoot(str(out / f"{name}_{view}_where.png"))
    s.cycles.samples, s.cycles.filter_width = 16, 1.5
    for q in bpy.data.objects:
        if q.type == "MESH":
            q.data.materials[0] = wet if q.name.startswith("water") else dry
    shoot(str(out / f"{name}_{view}_wet.png"))
    # the camera, for what the film lets fly through the picture
    m = c.matrix_world
    file = out / f"{name}.json"
    kept = json.loads(file.read_text()) if file.exists() else {}
    line = lambda n, sign=1: [round(sign * m[r][n], 6) for r in range(3)]
    kept[view] = {"eye": line(3), "right": line(0), "up": line(1), "ahead": line(2, -1), "lens": c.data.lens, "wide": s.render.resolution_x, "high": s.render.resolution_y}
    file.write_text(json.dumps(kept))
    print("done", flush=True)
