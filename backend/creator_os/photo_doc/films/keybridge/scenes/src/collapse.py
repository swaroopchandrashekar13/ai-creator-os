"""What happens to a bridge that is one piece on four pillars when one pillar goes.    python collapse.py OUT.npz [pictures]

A truss in one plane, with the outline and the spans of the Key Bridge and fewer bars, worked out in small steps of time: every bar pulls and pushes like a
stiff spring, and every joint has weight. First the bridge stands still, and each bar is made `SAFE` times as strong as it then has to be. Then the pillar
under joint `GONE` is taken away. A bar that gets more than it can bear breaks in the middle, and its halves hang on. Nothing is steered by hand: which
bar breaks first, and that all three spans come down, follows from the weights. Metres, seconds, tonnes; the film shows it as a model on a table."""
import sys

import numpy as np

MAIN, SIDE, SHIP = 183.0, 403.0, -168.0
SAFE, G, DT, FPS = 2.1, 9.81, 2.0e-4, 30


def deck(x):
    return 58.5 - 10.0 * (abs(x) / SIDE) ** 2


def top(x):
    x = abs(x)
    return deck(x) + (50.5 - 14.0 * (x / MAIN) ** 1.8 if x < MAIN else 36.5 - 18.0 * ((x - MAIN) / (SIDE - MAIN)) ** 0.9)


def low(x):
    x = abs(x)
    return deck(x) + (23.0 - 47.0 * (x / MAIN) ** 3.2 if x < MAIN else -2.2 - 21.8 * max(0.0, 1 - (x - MAIN) / 58) ** 1.7)


def build():
    """Joints (x, z) and bars (a, b, kind). Kinds: 0 chord, 1 upright, 2 diagonal, 3 road, 4 hanger."""
    xs = np.concatenate([np.linspace(-SIDE, -MAIN, 8), np.linspace(-MAIN, MAIN, 13)[1:], np.linspace(MAIN, SIDE, 8)[1:]])
    p, bars, L, D, U = [], [], [], [], []
    for i, x in enumerate(xs):
        L.append(len(p))
        p.append((x, low(x)))
        if abs(low(x) - deck(x)) < 3.5:
            D.append(L[-1])
        else:
            D.append(len(p))
            p.append((x, deck(x)))
        if 0 < i < len(xs) - 1:
            U.append(len(p))
            p.append((x, top(x)))
        else:
            U.append(L[-1])
    n = len(xs)
    for i in range(n - 1):
        bars += [(L[i], L[i + 1], 0)]
        if U[i] != L[i] or U[i + 1] != L[i + 1]:
            bars += [(U[i], U[i + 1], 0)]
        if D[i] != L[i] or D[i + 1] != L[i + 1]:
            bars += [(D[i], D[i + 1], 3)]
        if 0 < i < n - 2:
            bars += [(L[i], U[i + 1], 2) if i % 2 == (0 if xs[i] >= 0 else 1) else (U[i], L[i + 1], 2)]
    for i in range(n):
        line = sorted({L[i], D[i], U[i]}, key=lambda j: p[j][1])
        for a, b in zip(line, line[1:]):
            hangs = D[i] != L[i] and low(xs[i]) > deck(xs[i]) and D[i] in (a, b)
            bars += [(a, b, 4 if hangs else 1)]
    seats = [L[0], L[7], L[19], L[-1]]
    return np.float64(p), np.array(bars), np.array(seats), np.array(D)


def run(seconds=9.0, gone=1, let_go=0.9, still=False, seed=5):
    p, bars, seats, road = build()
    n, m = len(p), len(bars)
    rng = np.random.default_rng(seed)
    a, b, kind = bars.T
    q = np.concatenate([p, np.zeros((2 * m, 2))])  # behind the joints there is room for the loose ends of broken bars
    length = np.hypot(*(p[b] - p[a]).T)
    mass = np.full(len(q), 1e9)
    mass[:n] = 0.0
    per = np.array([5.0, 1.6, 2.2, 7.0, 0.5])[kind] * length  # tonnes
    np.add.at(mass, a, per / 2)
    np.add.at(mass, b, per / 2)
    area = np.array([0.24, 0.07, 0.12, 0.10, 0.03])[kind]
    k = 2.0e8 * area / length  # kN per metre, which is tonnes and metres and seconds
    v = np.zeros_like(q)
    alive, bonds = np.ones(m, bool), []  # bonds: the half bars, each held by one joint
    seat = p[seats].copy()

    def pull(q, v, damp):
        d = q[b] - q[a]
        now = np.hypot(*d.T)
        u = d / now[:, None]
        f = k * (now - length) + damp * k * 0.004 * np.einsum("ij,ij->i", v[b] - v[a], u)
        return np.where(alive, f, 0.0), u, np.where(alive, k * (now - length), 0.0)

    strong = None
    frames, broken, loose = [], [], np.full((2 * m,), -1)
    settle, felt = 9.0, np.zeros(m)
    t, step, count = -settle, 0, int((settle + seconds) / DT)
    for step in range(count):
        t = -settle + step * DT
        f, u, load = pull(q, v, 1.0)
        felt += (load - felt) * DT / 0.045  # a bar gives way to a load, not to a click
        F = np.zeros_like(q)
        F[:, 1] = -G * mass * (mass < 1e8)
        np.add.at(F, a, f[:, None] * u)
        np.add.at(F, b, -f[:, None] * u)
        for h, j, r in bonds:  # half a bar on its joint
            d = q[h] - q[j]
            now = np.hypot(*d)
            w = d / now
            z = 4.0e4 * (now - r) + 300.0 * np.dot(v[h] - v[j], w)
            F[h] -= z * w
            F[j] += z * w
        for s, j in enumerate(seats):  # the pillars only push upwards
            if s == gone and t > let_go:
                continue
            deep = seat[s, 1] - q[j, 1]
            if deep > 0 and abs(q[j, 0] - seat[s, 0]) < 6.5:
                F[j, 1] += 4.0e6 * deep - 6.0e4 * v[j, 1] * (deep > 0)
                F[j, 0] -= 4.0e4 * v[j, 0]
                if s == (gone + 1) % 4:
                    F[j, 0] -= 2.0e6 * (q[j, 0] - seat[s, 0])
        v += DT * F / mass[:, None]
        v *= 1 - DT * (3.0 * min(1.0, -t / 2) if t < 0 else 0.06)
        q += DT * v
        floor = np.where((abs(q[:, 0] - SHIP) < 22) & (t > let_go + 0.2), 17.0, 0.8)  # the water, or the bow that lies there now
        down = q[:, 1] < floor
        if down.any():  # what lands stays there
            q[down, 1] = np.minimum(floor[down], q[down, 1] + 0.05)
            v[down] *= (0.97, 0.0)
        if strong is None and t >= 0:
            strong = np.maximum(SAFE * abs(felt), 5200.0 * area / 0.12) * rng.uniform(0.93, 1.07, m)
            strong[kind == 3] *= 1.6
        if strong is not None and t > 0 and not still:
            for i in np.flatnonzero(alive & (abs(felt) > strong)):
                alive[i] = False
                broken.append((round(t, 3), int(i), int(kind[i])))
                for side, j in enumerate((a[i], b[i])):
                    h = n + 2 * i + side
                    q[h] = q[j] + (q[b[i] if side == 0 else a[i]] - q[j]) * 0.48
                    v[h], mass[h] = v[j] + rng.normal(0, 1.5, 2), 0.25 * per[i]
                    bonds.append((h, j, 0.48 * length[i]))
                    loose[2 * i + side] = j
        if t >= 0 and round(t * FPS * 100) % 100 == 0 and len(frames) <= round(t * FPS):
            frames.append((q.copy(), alive.copy(), loose.copy()))
    return dict(q=np.float32([x[0] for x in frames]), alive=np.array([x[1] for x in frames]), loose=np.array([x[2] for x in frames]), bars=bars, seats=seats, road=road, n=n, let_go=let_go), broken


if __name__ == "__main__":
    out, broken = run()
    print(len(out["q"]), "frames;", len(broken), "of", len(out["bars"]), "bars broke; the first:", broken[:8])
    h = out["q"][:, : out["n"], 1]
    print("highest joint at 0, 2, 4, 6, 8 s:", [round(float(h[min(len(h) - 1, 30 * s)].max()), 1) for s in (0, 2, 4, 6, 8)])
    np.savez_compressed(sys.argv[1], **out)
