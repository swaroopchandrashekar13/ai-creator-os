"""Rock, soil, rock, cut open. A crack runs through the rock on both sides, and the soil between them slowly loses a tunnel. The cut
face is carved, not painted: blocks of rock with real edges, soil with small stones in it. The gap stays empty (transparent) and the
film paints the water into it. python crack.py folder W H samples first last"""
from base import *
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
N, L, Rr = 13, -3.1, 3.3  # states after the whole one; where the soil begins and ends
def wob(x, seed, f, n=5):
    g = np.random.default_rng(seed); return sum(g.uniform(.5, 1) / (k + 1) * np.sin(x * f * (1.7 ** k) + g.uniform(0, 6.28)) for k in range(n))
def jag(x, seed, step, amp):
    g = np.random.default_rng(seed); q = np.arange(-14, 14.01, step); return np.interp(x, q, g.uniform(-amp, amp, len(q)))
def mid(x):
    rock = .16 * wob(x, 3, .55) + jag(x, 4, .55, .16); soil = .16 * wob(x, 3, .55); k = np.clip((np.abs(x - .1) - 2.6) / 1.0, 0, 1); return -.25 + rock * k + soil * (1 - k)
def half(x, s):
    """Half the height of the gap."""
    rock = .085 + np.abs(jag(x, 7, .31, .05)); u = s / N
    soil = (.0 if s == 0 else .035 + 1.05 * u ** 1.45) * (1 + .13 * wob(x, 20 + s // 4, 1.6) + .05 * wob(x, 33, 6)) * (1 - .32 * np.clip(np.abs(x - .1) / 3.2, 0, 1) ** 2)
    k = np.clip((x - L) / .25, 0, 1) * np.clip((Rr - x) / .25, 0, 1); return rock * (1 - k) + np.maximum(soil, .0) * k
def fbm(x, z, f, octaves, seed, gain=.5):
    out, a, t = np.zeros(x.shape), 1., 0.
    for k in range(octaves):
        g = np.random.default_rng(seed + 17 * k).random((128, 128)); out += a * map_coordinates(g, [(z * f * 2 ** k) % 128, (x * f * 2 ** k) % 128], order=3, mode="grid-wrap"); t += a; a *= gain
    return out / t - .5
def cells(x, z, step, seed, sx=1., sz=1.):
    """Which block a point belongs to, how far it is from the block's edge, and where in the block it is."""
    g = np.random.default_rng(seed); u, v = np.meshgrid(np.arange(-14, 14, step), np.arange(-9, 9, step)); P = np.stack([(u + g.uniform(-.45, .45, u.shape) * step).ravel(), (v + g.uniform(-.45, .45, u.shape) * step).ravel()], 1)
    q = np.stack([(x * sx).ravel(), (z * sz).ravel()], 1); d, i = cKDTree(P).query(q, k=2); c = P[i[:, 0]]; return i[:, 0].reshape(x.shape), (d[:, 1] - d[:, 0]).reshape(x.shape), (q[:, 0] - c[:, 0]).reshape(x.shape), (q[:, 1] - c[:, 1]).reshape(x.shape), len(P)
def relief(x, z):
    """Depth of the cut face (towards the viewer is positive) and its colour, for rock and for soil."""
    wx, wz = x + .28 * fbm(x, z, .9, 3, 5), z + .28 * fbm(x, z, .9, 3, 6); g = np.random.default_rng(8)
    i, e, dx, dz, n = cells(wx, wz, 1.55, 1, 1.15, .72); off, tx, tz, sh = g.uniform(-.13, .13, n), g.uniform(-.17, .17, n), g.uniform(-.15, .15, n), g.uniform(.78, 1.16, n)
    j, e2, dx2, dz2, n2 = cells(wx, wz, .52, 2, 1.1, .8); o2, a2, b2 = g.uniform(-.035, .035, n2), g.uniform(-.13, .13, n2), g.uniform(-.13, .13, n2)
    f = fbm(x, z, 2.2, 7, 40, .55); hair = np.clip(fbm(x, z, .5, 2, 60) * 6 + .5, 0, 1)
    h = off[i] + tx[i] * dx + tz[i] * dz + .8 * (o2[j] + a2[j] * dx2 + b2[j] * dz2) + .13 * f - .16 * np.exp(-(e / .045) ** 2) - .05 * hair * np.exp(-(e2 / .03) ** 2)
    t = np.clip(.5 + 1.5 * f + .5 * fbm(x, z, .35, 3, 70), 0, 1)[..., None]; rock = (np.array([.115, .088, .072]) * (1 - t) + np.array([.37, .295, .245]) * t) * sh[i][..., None] * (1 - .62 * np.exp(-(e / .05) ** 2))[..., None]
    rust = np.clip(fbm(x, z, .45, 4, 90) * 4 - .35, 0, 1)[..., None]; rock = rock * (1 - .45 * rust) + np.array([.30, .165, .085]) * .45 * rust
    s1, s2 = fbm(x, z, 5, 6, 110, .68), fbm(x, z, .8, 3, 120); lift = fbm(x * .10, z, 1.5, 3, 130)
    k, _, u, v, m = cells(x, z, .62, 9); big = np.random.default_rng(12); rad = np.where(big.random(m) < .16, big.uniform(.035, .095, m), 0)[k]; r = np.hypot(u * 1.0, v * 1.25); stone = np.clip(1 - (r / np.maximum(rad, 1e-3)) ** 2, 0, 1) ** .5 * (rad > 0)
    hs = .055 * s1 + .06 * s2 + .035 * lift + .75 * rad * stone; w = np.clip(.5 + 1.3 * s1 + .55 * lift + .5 * s2, 0, 1)[..., None]
    soil = np.array([.215, .140, .080]) * (1 - w) + np.array([.50, .365, .225]) * w; q = (stone > .15)[..., None]; soil = np.where(q, soil * .55 + np.array([.16, .145, .13]), soil); return h, rock, hs, soil
def sheet(sg, s, nx=900, nv=330, nb=46):
    """The cut face above (or below) the gap, and the wall of the gap going back into the dark."""
    x = np.linspace(-9.2, 9.2, nx); top = mid(x) + sg * half(x, s); v = np.linspace(0, 1, nv) ** 1.12
    X = np.broadcast_to(x, (nv, nx)); Z = top + (sg * 5.6 - top) * v[:, None]
    a = L + .10 * wob(Z, 31, .9) + jag(Z, 32, .45, .11); b = Rr + .10 * wob(Z, 41, .9) + jag(Z, 42, .45, .11); in_ = np.clip((X - a) / .03, 0, 1) * np.clip((b - X) / .03, 0, 1)
    h, rock, hs, soil = relief(X, Z); seam = np.minimum(np.abs(X - a), np.abs(X - b)); H = h * (1 - in_) + (hs - .05) * in_ - .10 * np.exp(-(seam / .05) ** 2); C = rock * (1 - in_[..., None]) + soil * in_[..., None]
    lip = np.clip(np.abs(Z - top) / .10, 0, 1); H *= 1 - (1 - lip) * (.6 * (1 - in_) + (0 if s == 0 else .25) * in_); front = np.stack([X, -1.5 - H, Z], 2)
    d = np.linspace(0, 1, nb)[1:, None] ** 1.5 * 3.4; bx = np.broadcast_to(x, (nb - 1, nx)); dy = np.broadcast_to(d, bx.shape); ib = np.broadcast_to(in_[0], bx.shape)
    bump = (.20 * fbm(bx, dy + 50, 1.3, 5, 150) * (1 - ib) * .5 + .30 * fbm(bx, dy + 80, 1.2, 6, 160, .6) * ib) * np.clip(dy / .3, 0, 1) * np.clip(half(bx, s) / .3, .12, 1)
    back = np.stack([bx, -1.5 - H[0] + dy, top + sg * bump], 2); cb = np.broadcast_to(C[3], (nb - 1, nx, 3)) * (.75 + .9 * fbm(bx, dy, 3, 4, 170))[..., None]
    V = np.concatenate([back[::-1], front]); K = np.concatenate([cb[::-1], C]); m, n = V.shape[:2]; idx = np.arange(m * n).reshape(m, n); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], 2).reshape(-1, 4); q = q if sg > 0 else q[:, ::-1]
    me = bpy.data.meshes.new("sheet"); me.vertices.add(m * n); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update()
    at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([np.clip(K, 0, 1).reshape(-1, 3), np.ones((m * n, 1))], 1).astype(np.float32).ravel()); put(bpy.data.objects.new("sheet", me), bpy.data.materials["ground"])
def ground():
    m = mat("ground", (.3, .3, .3), .9, bump=.35, scale=55, detail=5, spec=.18); n, l = m.node_tree.nodes, m.node_tree.links; a = n.new("ShaderNodeAttribute"); a.attribute_name = "col"; l.new(a.outputs[0], next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]); next(y for y in n if y.type == "BUMP").inputs["Distance"].default_value = .012
def main(folder, w, h, n, a, b):
    s = reset(w, h, n, exposure=.55); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"; ground()
    light("AREA", (-9, -6.2, 7.5), (.5, -1.5, -.3), 1500, (1, .89, .74), 1.6); light("AREA", (9.5, -6, -2.5), (1, -1.5, 0), 250, (.58, .76, 1), 3.5); light("AREA", (0, -13, 2), (0, 0, 0), 120, (1, .95, .9), 6)
    camera((0, -15.5, .55), (0, 0, -.10), 38.5, None)
    for q in range(a, b + 1):
        for o in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(o, do_unlink=True)
        [sheet(g, q) for g in (1, -1)]; print(q, round(shoot(f"{folder}/s{q:02d}.png"), 1), flush=True)
if __name__ == "__main__": main(sys.argv[1], *map(int, sys.argv[2:7]))
