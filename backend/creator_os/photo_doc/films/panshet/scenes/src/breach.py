"""The moment the film opens with: the dam has gone, and the lake runs out.   python breach.py OUT W H SAMPLES [wide|tall]

One still picture, and beside it `*_where.png`: for every pixel the place in the valley that it shows (16 bits a channel, metres), and `*_wet.png`: which pixels are
water. With those the film moves the water over the real shape of the scene (board.torrent). The dam is 51 metres high, as in the handbook. How wide the gap was at
this moment is not on record, so the film calls the picture a reconstruction and names no number. No people, no houses."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3] / "teton" / "scenes" / "src")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from base import camera, light, mat, reset, shoot  # noqa: E402
from wet import cloud, many, maps, sheet, sky, step  # noqa: E402

OUT, W, H, SPP = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
VIEW = sys.argv[5] if len(sys.argv) > 5 else "wide"
OUT.mkdir(parents=True, exist_ok=True)
s = reset(W, H, SPP, 0.0)
s.cycles.max_bounces, s.cycles.glossy_bounces, s.cycles.diffuse_bounces = 4, 2, 2
FLOOR, GAP = -51.0, 14.0                                     # the foot of the dam under its top, the middle of the gap along the dam


def valley(x, y):
    """The river's valley: flat at the bottom, with hills on both sides that come closer upstream."""
    half = 70 + 0.10 * np.clip(-y, 0, 500) + 9 * cloud(y, y * 0, 90.0, 3)
    side = np.clip(np.abs(x - 10 * cloud(y, y * 0 + 5, 160.0, 4)) - half, 0, None)
    z = FLOOR - 0.012 * np.clip(-y, 0, 900) + 0.46 * side ** 1.04 * (1 + 0.16 * cloud(x, y, 80.0, 6))
    return np.minimum(z, 95 + 26 * cloud(x, y, 130.0, 8)) + 2.0 * many(x, y, 26.0, 11) * step(0, 60, side) + 0.5 * many(x, y, 7.0, 15, 4)


def gap(x, z_top):
    """The floor of the gap at x: steep walls, broken in steps, and a rough bed."""
    d = np.abs(x - GAP - 4.5 * cloud(z_top * 0 + x, x * 0, 13.0, 21))
    return -33.0 + 2.6 * cloud(x, x * 0, 9.0, 22) + 2.9 * np.clip(d - 27, 0, None) ** 1.06


def dam(x, y):
    """The whole dam: a road eight metres wide on top, 1 in 2.4 to the lake, 1 in 1.75 to the valley, with a berm half way down."""
    up, down = np.clip(y - 4, 0, None) / 2.4, np.clip(-y - 4, 0, None)
    berm = np.where(down < 40, down / 1.75, np.where(down < 47, 40 / 1.75 + (down - 40) * 0.05, 40 / 1.75 + 0.35 + (down - 47) / 1.75))
    z = -(up + berm) + 0.45 * many(x, y, 6.0, 31, 5)
    gully = 0.8 * np.clip(cloud(x, y * 0.12, 5.0, 37), 0, None) * step(3, 14, down)   # rain has cut the bare slope
    return z - gully


def land(x, y):
    """Dam and valley with the gap torn out, and what the water has carried off lying below it."""
    whole = np.maximum(dam(x, y), valley(x, y))
    fan = 3.4 * np.exp(-(((x - GAP - 40) / 26) ** 2 + ((y + 96) / 24) ** 2)) + 3.0 * np.exp(-(((x - GAP + 46) / 22) ** 2 + ((y + 88) / 20) ** 2))
    torn = gap(x + 0.10 * y + 2.6 * cloud(y, x, 10.0, 25), dam(x, y))
    torn = torn - np.clip(-y - 6, 0, None) * 0.21
    cut = np.where((y < 130) & (y > -96), np.minimum(whole, np.maximum(torn, FLOOR - 1.5)), whole)
    return cut + fan * (1 + 0.5 * many(x, y, 8.0, 41, 4))


def flood(x, y):
    """The surface of the water: the lake, the tongue through the gap, and the valley full from side to side."""
    mid = np.interp(-y, (-400, -120, -60, -20, 0, 14, 34, 60, 86, 110, 160, 700), (-5, -5.2, -6.5, -10.5, -14.5, -19.5, -29.5, -39.0, -44.6, -45.6, -46.6, -55))
    r = np.hypot((x - GAP) * 0.9, np.clip(y, 0, None))
    lake = -5.0 - 6.5 * np.exp(-((r / 42) ** 2))
    d = (x - GAP) / 27.0
    tongue = mid + 1.5 * np.exp(-(d**2) * 2.2) * step(-10, 30, -y) * (1 - step(110, 190, -y))
    z = np.where(y > 0, np.minimum(lake, np.maximum(tongue, -14.5)), tongue)
    wild = step(0, 40, -y)
    return z + wild * (0.75 * many(x, y * 0.45, 15.0, 51, 4) + 1.5 * np.exp(-(((-y - 92) / 13) ** 2)) * (1 + cloud(x, y, 9.0, 57)))


def ground():
    """Bare red earth on the dam, wet and darker in the gap; grass and scrub of the monsoon on the hills."""
    m = mat("ground", (0.2, 0.1, 0.05), 0.9, bump=0.8, scale=0.9, detail=9)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(q for q in n if q.type == "BSDF_PRINCIPLED")
    v = n.new("ShaderNodeVertexColor")
    v.layer_name = "tint"
    x, c, t = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMixRGB"), n.new("ShaderNodeNewGeometry")
    x.inputs["Scale"].default_value, x.inputs["Detail"].default_value = 0.35, 10
    c.blend_type = "OVERLAY"
    c.inputs[0].default_value = 0.85
    l.new(t.outputs["Position"], x.inputs["Vector"])
    l.new(v.outputs[0], c.inputs[1])
    l.new(x.outputs[0], c.inputs[2])
    l.new(c.outputs[0], p.inputs["Base Color"])
    return m


xs = np.concatenate([np.arange(-620, -150, 5.0), np.arange(-150, 150, 0.62), np.arange(150, 620, 5.0)])
ys = np.concatenate([np.arange(-560, -190, 3.0), np.arange(-190, 60, 0.62), np.arange(60, 1100, 7.0)])
o = sheet("land", xs, ys, land, ground())
X, Y = np.meshgrid(xs, ys)
Z = land(X, Y)
is_dam = step(-0.5, 1.5, dam(X, Y) - valley(X, Y)) * (Y < 140)
torn = step(1.0, 4.0, np.maximum(dam(X, Y), valley(X, Y)) - Z)
grass = np.float32([0.045, 0.070, 0.022]) * (0.8 + 0.5 * many(X, Y, 40.0, 71, 4))[..., None]
scrub = np.float32([0.020, 0.034, 0.012])
grass = np.where((many(X, Y, 15.0, 77, 4) > 0.25)[..., None], scrub, grass)
earth = np.float32([0.255, 0.120, 0.060]) * (0.85 + 0.30 * many(X, Y, 11.0, 81, 5))[..., None]
band = np.float32([0.90, 0.92, 0.95]) * 0.30                    # stone on the upper part of the slope
earth = np.where(((Y < -4) & (Y > -9.5))[..., None], band * (0.7 + 0.5 * many(X, Y, 2.0, 85, 3))[..., None], earth)
fresh = np.float32([0.150, 0.062, 0.030]) * (0.9 + 0.5 * cloud(X, Z, 3.0, 91))[..., None]    # layers as they were rolled
col = grass * (1 - is_dam[..., None]) + earth * is_dam[..., None]
col = np.clip(col * (1 - torn[..., None]) + fresh * torn[..., None], 0.002, 1)
tint = o.data.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
tint.data.foreach_set("color", np.concatenate([col, np.ones_like(col[..., :1])], 2).astype(np.float32).ravel())

wx = np.concatenate([np.arange(-620, -90, 6.0), np.arange(-90, 120, 0.8), np.arange(120, 620, 6.0)])
wy = np.concatenate([np.arange(-560, -190, 3.0), np.arange(-190, 60, 0.8), np.arange(60, 1100, 9.0)])
sheet("water", wx, wy, flood, mat("water", (0.200, 0.128, 0.078), 0.36, bump=0.5, scale=0.30, detail=8, spec=0.35))

# ---------------------------------------------------------------- half past six on a morning in the monsoon: grey light from everywhere, a little more of it from the lake
bg = sky(s)
light("SUN", (-140, 200, 170), (0, 0, -20), 1.5, (1.0, 0.95, 0.88), 0.35)
c = camera((104, -205, 26), (6, -22, -25), 30) if VIEW == "wide" else camera((58, -245, 34), (12, -20, -26), 27)
c.data.clip_end = 5000
bpy.context.view_layer.update()
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 97
print(f"picture {shoot(str(OUT / f'breach_{VIEW}.jpg')):.0f} s", flush=True)

maps(s, bg, c, OUT, "breach", VIEW)
