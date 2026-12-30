"""Water under a gate that hangs on a chain: partly open, and wide open. The same water, the same pressure, the same tunnel.

The water is a lattice Boltzmann fluid (D2Q9, recursively regularised, Smagorinsky, as in films/tacoma/scenes/src/tunnel.py); walls and gate are solid in it (Noble and
Torczynski). The gate can only move up and down. At every step the force of the water on it is added up; the chain holds it like a stiff spring. Nobody tells it to shake.

    python gates.py OUT half     the gate leaves a little less than half of the tunnel free
    python gates.py OUT open     the gate is drawn up out of the water

Writes OUT/NAME.mp4 (the water only, 1440 x 624) and OUT/NAME.npz: for every picture where the gate is, and the pressure on the roof of the tunnel behind it."""
import argparse
import math
import subprocess
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

CX = np.array([0, 1, 0, -1, 0, 1, -1, -1, 1])
CY = np.array([0, 0, 1, 0, -1, 1, 1, -1, -1])
WE = np.array([4 / 9] + [1 / 9] * 4 + [1 / 36] * 4, np.float32)
OPP = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])
NX, NY = 600, 260
FLOOR, ROOF, MOUTH = 18.0, 142.0, 190.0       # the tunnel: its floor, its roof, and where it begins
GATE, THICK = 172.0, 13.0                     # the gate stands just before the mouth
PUSH = 0.024                                  # how much denser (heavier with pressure) the water is on the lake's side
Z = 2.4
LIP = 22.0


@njit(fastmath=True, inline="always")
def rest(k, r, u, v):
    hx, hy = CX[k] * CX[k] - 1 / 3, CY[k] * CY[k] - 1 / 3
    return WE[k] * r * (1 + 3 * (CX[k] * u + CY[k] * v) + 4.5 * (hx * u * u + hy * v * v + 2 * CX[k] * CY[k] * u * v)
                        + 13.5 * (hx * CY[k] * u * u * v + hy * CX[k] * u * v * v) + 20.25 * hx * hy * u * u * v * v)


@njit(fastmath=True, inline="always")
def wall(x, y):
    """How much of a cell is stone, 0 to 1."""
    a = FLOOR - y
    b = min(y - ROOF, x - MOUTH)
    if x < MOUTH + LIP and y < ROOF + LIP:      # the mouth is rounded, so that the open tunnel gets a fair chance
        b = LIP - math.hypot(x - MOUTH - LIP, y - ROOF - LIP)
    return min(1.0, max(0.0, 0.5 + max(a, b)))


@njit(fastmath=True, inline="always")
def steel(x, y, low):
    d = max(abs(x - GATE) - THICK / 2, low - y)
    return min(1.0, max(0.0, 0.5 - d))


@njit(parallel=True, fastmath=True)
def step(f, g, tau0, low, speed, ux, uy, rho, cs2, inlet):
    lift = np.zeros(NY)
    for j in prange(NY):
        fl, fe = np.empty(9, np.float32), np.empty(9, np.float32)
        for i in range(NX):
            for k in range(9):
                a, b = i - CX[k], j - CY[k]
                b = min(NY - 1, max(0, b))
                if a < 0 or a >= NX:
                    a = i
                fl[k] = f[k, b, a]
            r = vx = vy = 0.0
            for k in range(9):
                r += fl[k]
                vx += fl[k] * CX[k]
                vy += fl[k] * CY[k]
            vx /= r
            vy /= r
            fast = vx * vx + vy * vy
            if fast > 0.0729:                  # a lattice can only carry so much; without this the calculation breaks down after a while
                fast = 0.27 / math.sqrt(fast)
                vx, vy = vx * fast, vy * fast
            if i == 0 or i == NX - 1:          # the lake pushes on one side, the open air waits on the other
                want = 1.0 + inlet if i == 0 else 1.0
                vx = max(0.0, ux[j, 1] if i == 0 else ux[j, NX - 2])
                for k in range(9):
                    fl[k] = rest(k, want, vx, 0.0)
                r, vy = want, 0.0
            pxx = pyy = pxy = 0.0
            for k in range(9):
                fe[k] = rest(k, r, vx, vy)
                n = fl[k] - fe[k]
                pxx += n * CX[k] * CX[k]
                pyy += n * CY[k] * CY[k]
                pxy += n * CX[k] * CY[k]
            q = math.sqrt(pxx * pxx + pyy * pyy + 2 * pxy * pxy)
            tau = 0.5 * (tau0 + math.sqrt(tau0 * tau0 + 25.46 * cs2 * q / r))
            if i > NX - 50:
                tau = max(tau, 0.5 + 0.005 * (i - NX + 50))
            w0, w1 = wall(i + 0.0, j + 0.0), steel(i + 0.0, j + 0.0, low)
            e, own = (w1, True) if w1 > w0 else (w0, False)
            w = e * (tau - 0.5) / ((1 - e) + (tau - 0.5)) if e > 0 else 0.0
            keep = 1 - 1 / tau
            ay = 0.0
            for k in range(9):
                hx, hy = CX[k] * CX[k] - 1 / 3, CY[k] * CY[k] - 1 / 3
                p = WE[k] * (4.5 * (hx * pxx + hy * pyy + 2 * CX[k] * CY[k] * pxy) + 13.5 * (hx * CY[k] * (2 * vx * pxy + vy * pxx) + hy * CX[k] * (2 * vy * pxy + vx * pyy))
                             + 20.25 * hx * hy * (vy * vy * pxx + vx * vx * pyy + 4 * vx * vy * pxy))
                out = fe[k] + keep * p
                if w > 0:
                    o = fl[OPP[k]] - fl[k] + rest(k, r, 0.0, speed if own else 0.0) - fe[OPP[k]]
                    out = (1 - w) * out + w * (fl[k] + o)
                    if own:
                        ay += w * o * CY[k]
                g[k, j, i] = out
            lift[j] -= ay
            ux[j, i], uy[j, i], rho[j, i] = vx * (1 - e), vy * (1 - e), r
    return lift.sum()


@njit(parallel=True, fastmath=True)
def carry(px, py, qx, qy, age, ux, uy, dt, low, seed):
    """Moves the bubbles with the water; one that leaves or gets stuck begins again, mostly on the lake's side."""
    for n in prange(px.size):
        x, y = px[n], py[n]
        qx[n], qy[n] = x, y
        for _ in range(4):
            i, j = int(x), int(y)
            if i < 0 or j < 0 or i >= NX - 1 or j >= NY - 1:
                break
            a, b = x - i, y - j
            x += 0.25 * dt * ((1 - a) * (1 - b) * ux[j, i] + a * (1 - b) * ux[j, i + 1] + (1 - a) * b * ux[j + 1, i] + a * b * ux[j + 1, i + 1])
            y += 0.25 * dt * ((1 - a) * (1 - b) * uy[j, i] + a * (1 - b) * uy[j, i + 1] + (1 - a) * b * uy[j + 1, i] + a * b * uy[j + 1, i + 1])
        age[n] += 1
        if x >= NX - 2 or x < 1 or y < 1 or y >= NY - 1 or wall(x, y) > 0.4 or steel(x, y, low) > 0.4 or age[n] > 420:
            h = (n * 7919 + seed * 104729) % 1000003
            u, v = (h % 1009) / 1009, (h % 997) / 997
            if h % 5:
                x, y = 2 + u * (GATE - 12), FLOOR + 2 + v * (NY - FLOOR - 4)
            else:
                x, y = MOUTH + 4 + u * (NX - MOUTH - 10), FLOOR + 2 + v * (ROOF - FLOOR - 4)
            qx[n], qy[n], age[n] = x, y, 0
        px[n], py[n] = x, y


@njit(fastmath=True)
def draw(im, px, py, qx, qy, age, z):
    """Each bubble leaves a short bright line, brighter the faster it goes."""
    H, W = im.shape
    for n in range(px.size):
        x0, y0, x1, y1 = qx[n] * z, H - 1 - qy[n] * z, px[n] * z, H - 1 - py[n] * z
        d = math.hypot(x1 - x0, y1 - y0)
        m = max(1, int(d * 1.6) + 1)
        k = (0.10 + 0.95 * min(1.0, d / 17.0) ** 1.1) * min(1.0, age[n] / 6.0) / (0.55 + 0.45 * m / 6)
        for s in range(m):
            t = (s + 0.5) / m
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            i, j = int(x), int(y)
            if 0 <= i < W - 1 and 0 <= j < H - 1:
                a, b = x - i, y - j
                im[j, i] += k * (1 - a) * (1 - b)
                im[j, i + 1] += k * a * (1 - b)
                im[j + 1, i] += k * (1 - a) * b
                im[j + 1, i + 1] += k * a * b


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("name", choices=("half", "open"))
    p.add_argument("--secs", type=float, default=16.0)
    p.add_argument("--each", type=int, default=114, help="steps in a picture")
    p.add_argument("--warm", type=int, default=5200)
    p.add_argument("--gap", type=float, default=52.0)
    p.add_argument("--stiff", type=float, default=0.0030, help="how fast the gate would swing on its chain alone, in turns of the angle a step")
    p.add_argument("--heavy", type=float, default=1.9, help="its weight, compared with the water that would fill its place")
    p.add_argument("--room", type=float, default=7.0, help="the slots that hold the gate rub harder the further it moves: from here on the rubbing counts")
    p.add_argument("--quiet", action="store_true", help="only print how the gate moves; no film")
    a = p.parse_args()
    f = np.zeros((9, NY, NX), np.float32)
    for k in range(9):
        f[k] = rest(k, 1.0, 0.0, 0.0)
    g = f.copy()
    ux, uy, rho = (np.zeros((NY, NX), np.float32) for _ in range(3))
    home = FLOOR + (a.gap if a.name == "half" else 150.0)
    low, v, mass, mean = home, 0.0, a.heavy * THICK * (NY - home), None
    rng = np.random.default_rng(4)
    n = 26000
    px, py = rng.uniform(2, NX - 4, n), rng.uniform(FLOOR + 1, NY - 3, n)
    qx, qy, age = px.copy(), py.copy(), rng.integers(0, 400, n)
    out = Path(a.out)
    w, h = round(NX * Z), round(NY * Z)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                           "-pix_fmt", "yuv420p", str(out / f"{a.name}.mp4")], stdin=subprocess.PIPE)
    im, where, press, t0, big = np.zeros((h, w), np.float32), [], [], time.time(), 0.0
    for s in range(a.warm + int(a.secs * 30) * a.each):
        F = step(f, g, 0.5012, low, v, ux, uy, rho, 0.0225, PUSH * min(1.0, s / 1500))
        f, g = g, f
        mean = F if mean is None else mean + (F - mean) * (1 / 1500)     # the chain is as long as it has to be; what is left is the shaking
        if a.name == "half" and s > a.warm - 2600:
            v += (F - mean) / mass - a.stiff**2 * (low - home) - 2 * 0.012 * a.stiff * v * (1 + 9 * ((low - home) / a.room) ** 4)
            low += v
            low = min(ROOF - 4, max(FLOOR + 6, low))
        if s < a.warm:
            if s % 20 == 0 and not a.quiet:
                carry(px, py, qx, qy, age, ux, uy, 20.0, low, s)
            continue
        k = s - a.warm
        if k % 19 == 0 and not a.quiet:
            carry(px, py, qx, qy, age, ux, uy, 19.0, low, s)
            draw(im, px, py, qx, qy, age, Z)
        if k % 4 == 0:
            press.append(float(rho[int(ROOF) - 4 : int(ROOF) - 1, int(MOUTH) + 60 : int(MOUTH) + 90].mean()))
        if k % a.each == a.each - 1:
            where.append(low)
            ff.stdin.write((255 * (1 - np.exp(-1.15 * im))).astype(np.uint8).tobytes())
            im *= 0.52
            big = max(big, abs(low - home))
            if len(where) % 60 == 0:
                q = np.array(where[-60:]) - home
                print(f"{len(where)} pictures, gate {q.min():+.1f} to {q.max():+.1f}, {int((np.diff(np.sign(q)) != 0).sum())} turns in 2 s, fastest {np.abs(ux).max():.3f}, {time.time() - t0:.0f} s", flush=True)
    ff.stdin.close()
    ff.wait()
    np.savez(out / f"{a.name}.npz", gate=np.float32(where), press=np.float32(press), each=a.each // 4, home=home)


if __name__ == "__main__":
    main()
