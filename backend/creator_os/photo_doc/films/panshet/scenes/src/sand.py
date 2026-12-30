"""A slice of an earth dam, along its crest, made of some 20,000 grains: under it runs the tunnel, and a piece of the tunnel's roof falls in.

Every grain is a disc that falls, rolls, rubs and leans on its neighbours (discrete element method: a linear spring and a damper where two
touch, Coulomb friction with memory, a little resistance against rolling). Nobody tells the top where to sink: that comes out. The lake
stands behind the slice. Where the sand gets lower than the lake, the water comes over and takes grains with it, faster the deeper it is.

    python sand.py OUT.npz            left alone
    python sand.py OUT.npz --bags     bags are thrown in where the top is lowest, always equally many: people can only work so fast

The hole in the roof grows in both, as the investigation described it: the stones let go one after the other.

Units: the mean radius of a grain, and the time in which it falls half its radius. It is a model: flat, dry, and not to scale."""
import argparse
import math
import time

import numpy as np
from numba import njit

WIDE, HIGH = 500.0, 150.0
MID, ARCH, STONE = 250.0, 23.0, 3.3      # where the tunnel is, the middle line of its arch, and half a stone
LAKE = 122.0
KN, KT, DAMP = 1.0e4, 6.0e3, 26.0
DT = 0.0011
SKIN = 0.45
NMAX = 14


@njit(cache=True)
def neighbours(x, y, r, alive, n, nb, nn, sp, cell, nx, ny):
    """Who is close to whom. Friction remembers how far two grains have been pushed along each other, so that memory is carried over."""
    head = np.full(nx * ny, -1, np.int32)
    nxt = np.full(n, -1, np.int32)
    for i in range(n):
        if alive[i]:
            cx = min(nx - 1, max(0, int(x[i] / cell)))
            cy = min(ny - 1, max(0, int(y[i] / cell)))
            nxt[i] = head[cx + nx * cy]
            head[cx + nx * cy] = i
    onb, onn, osp = nb.copy(), nn.copy(), sp.copy()
    for i in range(n):
        nn[i] = 0
        if not alive[i]:
            continue
        cx = min(nx - 1, max(0, int(x[i] / cell)))
        cy = min(ny - 1, max(0, int(y[i] / cell)))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                a, b = cx + dx, cy + dy
                if a < 0 or b < 0 or a >= nx or b >= ny:
                    continue
                j = head[a + nx * b]
                while j >= 0:
                    if j > i:
                        ddx, ddy, s = x[j] - x[i], y[j] - y[i], r[i] + r[j] + SKIN
                        if ddx * ddx + ddy * ddy < s * s and nn[i] < NMAX:
                            k = nn[i]
                            nb[i, k] = j
                            sp[i, k] = 0.0
                            for q in range(onn[i]):
                                if onb[i, q] == j:
                                    sp[i, k] = osp[i, q]
                                    break
                            nn[i] = k + 1
                    j = nxt[j]


@njit(cache=True, fastmath=True)
def run(steps, x, y, vx, vy, th, om, r, m, alive, fixed, n, nb, nn, sp, wall, mu, mur, drag, cell, nx, ny, x0, y0):
    """`steps` small steps. wall holds the friction memory at the floor and the two sides."""
    fx, fy, tq = np.zeros(n), np.zeros(n), np.zeros(n)
    for step in range(steps):
        far = 0.0
        for i in range(n):
            if alive[i]:
                d = (x[i] - x0[i]) ** 2 + (y[i] - y0[i]) ** 2
                far = max(far, d)
        if far > (0.5 * SKIN) ** 2:
            neighbours(x, y, r, alive, n, nb, nn, sp, cell, nx, ny)
            x0[:] = x
            y0[:] = y
        for i in range(n):
            fx[i] = -drag * vx[i] * m[i]
            fy[i] = -m[i] - drag * vy[i] * m[i]
            tq[i] = 0.0
        for i in range(n):
            if not alive[i]:
                continue
            for k in range(nn[i]):
                j = nb[i, k]
                if not alive[j]:
                    continue
                dx, dy = x[j] - x[i], y[j] - y[i]
                s, d2 = r[i] + r[j], dx * dx + dy * dy
                if d2 >= s * s or d2 < 1e-9:
                    sp[i, k] = 0.0
                    continue
                d = math.sqrt(d2)
                ux, uy = dx / d, dy / d
                rvx, rvy = vx[j] - vx[i], vy[j] - vy[i]
                vn = rvx * ux + rvy * uy
                me = m[i] * m[j] / (m[i] + m[j])
                fn = KN * (s - d) - DAMP * math.sqrt(me) * vn
                if fn <= 0:
                    sp[i, k] = 0.0
                    continue
                vt = -rvx * uy + rvy * ux - om[i] * r[i] - om[j] * r[j]
                sp[i, k] += vt * DT
                ft = -KT * sp[i, k] - 0.3 * DAMP * math.sqrt(me) * vt
                top = mu * fn
                if abs(ft) > top:
                    ft = math.copysign(top, ft)
                    sp[i, k] = -ft / KT
                fx[i] -= fn * ux - ft * uy
                fy[i] -= fn * uy + ft * ux
                fx[j] += fn * ux - ft * uy
                fy[j] += fn * uy + ft * ux
                roll = om[i] - om[j]
                c = mur * fn * min(r[i], r[j]) * max(-1.0, min(1.0, roll / 0.05))
                tq[i] += -ft * r[i] - c
                tq[j] += -ft * r[j] + c
        for i in range(n):
            if not alive[i] or fixed[i]:
                continue
            for w in range(3):                # floor, left, right
                if w == 0:
                    g, ux, uy = y[i], 0.0, -1.0
                elif w == 1:
                    g, ux, uy = x[i], -1.0, 0.0
                else:
                    g, ux, uy = WIDE - x[i], 1.0, 0.0
                if g >= r[i]:
                    wall[i, w] = 0.0
                    continue
                vn = -(vx[i] * ux + vy[i] * uy)
                fn = KN * (r[i] - g) - DAMP * math.sqrt(m[i]) * vn
                if fn <= 0:
                    wall[i, w] = 0.0
                    continue
                vt = vx[i] * uy - vy[i] * ux - om[i] * r[i]
                wall[i, w] += vt * DT
                ft = -KT * wall[i, w] - 0.3 * DAMP * math.sqrt(m[i]) * vt
                top = (mu if w == 0 else 0.25 * mu) * fn
                if abs(ft) > top:
                    ft = math.copysign(top, ft)
                    wall[i, w] = -ft / KT
                fx[i] += -fn * ux + ft * uy
                fy[i] += -fn * uy - ft * ux
                tq[i] += -ft * r[i] - mur * fn * r[i] * max(-1.0, min(1.0, om[i] / 0.05))
        for i in range(n):
            if not alive[i] or fixed[i]:
                continue
            vx[i] += DT * fx[i] / m[i]
            vy[i] += DT * fy[i] / m[i]
            om[i] += DT * tq[i] / (0.5 * m[i] * r[i] * r[i])
            x[i] += DT * vx[i]
            y[i] += DT * vy[i]
            th[i] += DT * om[i]


def surface(x, y, r, alive, kind, bins=125):
    """How high the sand stands, for every four units along the dam. Falling grains don't count, nor does the tunnel."""
    h = np.zeros(bins)
    ok = alive & (kind != 1)
    b = np.clip((x[ok] / WIDE * bins).astype(int), 0, bins - 1)
    np.maximum.at(h, b, y[ok] + r[ok])
    return h


def main():
    q = argparse.ArgumentParser()
    q.add_argument("out")
    q.add_argument("--bags", action="store_true")
    q.add_argument("--long", type=float, default=260.0)
    q.add_argument("--hole", type=float, default=22.0, help="half the angle of the piece that falls out of the arch, in degrees")
    q.add_argument("--every", type=float, default=0.34)
    q.add_argument("--rate", type=float, default=0.34, help="bags in a unit of time")
    a = q.parse_args()
    rng = np.random.default_rng(11)
    px, py, row = [], [], 0
    step = 2.02
    while row * step * 0.88 < HIGH * 1.04:
        for x in np.arange(1.2 + (row % 2) * step / 2, WIDE - 1, step):
            yy = 1.2 + row * step * 0.88
            if math.hypot(x - MID, yy) > ARCH + STONE + 1.0:
                px.append(x)
                py.append(yy)
        row += 1
    n0 = len(px)
    r = rng.uniform(0.74, 1.22, n0)
    ang = np.radians(np.linspace(-90, 90, 23))
    ax, ay = MID + ARCH * np.sin(ang), ARCH * np.cos(ang)
    spare = 460 if a.bags else 0
    n = n0 + len(ang) + spare
    x = np.concatenate([px + rng.uniform(-0.15, 0.15, n0), ax, np.full(spare, -50.0)])
    y = np.concatenate([py, ay, np.full(spare, -50.0)])
    r = np.concatenate([r, np.full(len(ang), STONE), rng.uniform(2.5, 3.0, spare)])
    m = r**2
    kind = np.concatenate([np.zeros(n0, np.int8), np.ones(len(ang), np.int8), np.full(spare, 2, np.int8)])  # sand, stone, bag
    alive = kind != 2
    fixed = kind == 1
    vx, vy, th, om = (np.zeros(n) for _ in range(4))
    nb, nn, sp, wall = np.zeros((n, NMAX), np.int32), np.zeros(n, np.int32), np.zeros((n, NMAX)), np.zeros((n, 3))
    cell = 6.6
    nx, ny = int(WIDE / cell) + 1, int(HIGH * 1.5 / cell) + 1
    x0, y0 = x - 9.0, y.copy()
    go = lambda s, mu, mur, drag: run(s, x, y, vx, vy, th, om, r, m, alive, fixed, n, nb, nn, sp, wall, mu, mur, drag, cell, nx, ny, x0, y0)
    t0 = time.time()
    go(4000, 0.05, 0.0, 6.0)
    go(26000, 0.05, 0.0, 1.0)
    go(9000, 0.5, 0.12, 2.0)
    level = float(np.median(surface(x, y, r, alive, kind)))
    too_high = alive & (kind == 0) & (y > HIGH)
    alive[too_high] = False
    go(5000, 0.5, 0.12, 1.0)
    layer = y.copy()                                          # the colour of a grain is the layer it began in
    crest = float(np.median(surface(x, y, r, alive, kind)))
    print(f"{int(alive.sum())} grains, settled at {level:.0f}, crest {crest:.1f}, {time.time() - t0:.0f} s", flush=True)
    vx[:] = vy[:] = om[:] = 0
    # the roof of the tunnel: loose stones, one after the other
    loose = [k for k in np.argsort(np.abs(ang)) if abs(math.degrees(ang[k])) <= a.hole]
    fall = {n0 + k: 6.0 + 1.6 * j for j, k in enumerate(loose)}
    later = [k for k in np.argsort(np.abs(ang)) if a.hole < abs(math.degrees(ang[k])) <= a.hole + 25]
    fall |= {n0 + k: t for k, t in zip(later, (150.0, 162.0, 235.0, 246.0, 310.0, 322.0))}
    sn, frames, log = max(1, round(a.every / DT)), [], []
    gone, bagged, next_bag, out_area, T, over = 0, 0, 0.0, 0.0, 0.0, None
    while T < a.long:
        for i, t in fall.items():
            if fixed[i] and T >= t:
                fixed[i] = False
                r[i] *= 0.90
        go(sn, 0.5, 0.12, 0.02)
        T += sn * DT
        # what has fallen into the tunnel is carried off by the water in it
        wet = alive & (kind != 1) & (y < 5.0) & (np.abs(x - MID) < ARCH - STONE)
        wet |= alive & (kind == 1) & ~fixed & (y < 5.0)
        out_area += float((r[wet] ** 2).sum())
        gone += int(wet.sum())
        alive[wet] = False
        h = surface(x, y, r, alive, kind)
        s = np.convolve(np.pad(h, 3, "edge"), np.ones(7) / 7, "valid")
        low = float(s[20:-20].min())
        d = LAKE - s
        if d.max() > 0:
            over = over or T
            for b in np.flatnonzero(d > 0):
                k = rng.poisson(min(6.0, 0.55 * float(d[b]) ** 1.5 * a.every))
                if k:
                    inb = np.flatnonzero(alive & (kind != 1) & (np.abs(x - (b + 0.5) * 4) < 2.0))
                    for i in inb[np.argsort(-(y[inb]))][:k]:
                        alive[i] = False
        if a.bags and over is None and crest - low > 5.0 and T >= next_bag and bagged < spare:
            i = n0 + len(ang) + bagged
            b = 20 + int(np.argmin(s[20:-20]))
            x[i], y[i] = (b + 0.5) * 4 + rng.uniform(-9, 9), max(h) + 9.0
            vx[i], vy[i], om[i], th[i], alive[i] = rng.uniform(-0.4, 0.4), -1.0, rng.uniform(-0.2, 0.2), rng.uniform(-0.5, 0.5), True
            x0[i] = -99.0
            bagged += 1
            next_bag = T + 1 / a.rate
        frames.append((x.astype(np.float32), y.astype(np.float32), th.astype(np.float32), alive.copy()))
        log.append((T, low, gone, bagged, float(d.max())))
        if len(log) % 60 == 0:
            print(f"t {T:6.1f}  low {low:6.1f}  gone {gone}  bags {bagged}  over {over}  {time.time() - t0:.0f} s", flush=True)
        if over and T > over + 34:
            break
    f = lambda k: np.stack([z[k] for z in frames])
    np.savez(a.out, x=np.clip(f(0), -60, 560).astype(np.float16), y=np.clip(f(1), -60, 400).astype(np.float16), th=f(2).astype(np.float16), alive=f(3), r=r.astype(np.float32),
             kind=kind, layer=layer.astype(np.float32), log=np.array(log), crest=crest, over=over or -1.0, fall=np.array([[i, t] for i, t in fall.items()]), every=sn * DT)
    print(f"over at {over}, {len(frames)} pictures, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
