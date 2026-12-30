"""Films what sand.py worked out: 1920 x 1080, one picture for every step that it wrote down.

    python grains.py RUN.npz OUT.mp4 [--only 40,300,690 FOLDER]

A grain keeps the colour of the layer it began in, so that the layers show how the ground moved. Behind the sand stands the lake; where the sand is lower, the water comes
towards the camera and falls down in front of it. The water's look is painted, its height and the ground under it are not."""
import argparse
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from numba import njit

W, H, S = 1920, 1080, 3.84
FLOOR, LAKE, MID, IN, OUT_R = 905, 122.0, 250.0, 19.6, 26.4
LAYERS = np.float32([(0.50, 0.70, 0.88), (0.29, 0.50, 0.75), (0.17, 0.30, 0.55), (0.10, 0.17, 0.34)])   # blue, green, red: cream, ochre, brick, dark earth
Q = 2


def noise(n, seed, oct=5, a=0.55):
    r, o, k = np.random.default_rng(seed), np.zeros((n, n), np.float32), 1.0
    for j in range(oct):
        m = 4 << j
        g = np.pad(r.random((m, m), np.float32), 2, "wrap")
        s = n // m
        o += k * cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s : 2 * s + n, 2 * s : 2 * s + n]
        k *= a
    return (o - o.min()) / (o.max() - o.min())


N1, N2, N3 = noise(1024, 1), noise(1024, 2, 6), noise(1024, 3, 6, 0.7)


def look(n, x, y):
    return cv2.remap(n, (x % 1024).astype(np.float32), (y % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


@njit(fastmath=True)
def discs(im, cov, x, y, r, col, bright):
    """Little balls, lit from the upper left."""
    h, w = cov.shape
    for n in range(x.size):
        cx, cy, q = x[n], y[n], r[n]
        for j in range(max(0, int(cy - q)), min(h, int(cy + q) + 2)):
            for i in range(max(0, int(cx - q)), min(w, int(cx + q) + 2)):
                u, v = (i + 0.5 - cx) / q, (j + 0.5 - cy) / q
                d = u * u + v * v
                if d > 1.0:
                    continue
                z = math.sqrt(1 - d)
                k = 0.30 + 0.78 * max(0.0, -0.42 * u - 0.62 * v + 0.66 * z)
                g = max(0.0, -0.30 * u - 0.46 * v + 0.835 * z)
                k = (k * (0.62 + 0.38 * z)) * bright[n]
                s = 0.16 * g**24
                for c in range(3):
                    im[j, i, c] = col[n, c] * k + s
                cov[j, i] = 1.0


def ground():
    """What never moves: the dark room, the rock under the dam, the frame of the tank."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.exp(-(((x - W * 0.5) / 1150) ** 2 + ((y - 330) / 620) ** 2))
    f = np.float32([0.085, 0.062, 0.046]) * (0.35 + 1.0 * v)[..., None]
    n = look(N2, x * 0.9, y * 1.7)
    rock = (0.05 + 0.13 * n + 0.05 * look(N3, x * 2.3, y * 3.1))[..., None] * np.float32([1.0, 0.98, 0.96]) * np.clip(1.25 - (y - FLOOR) / 230, 0.2, 1.2)[..., None]
    m = y >= FLOOR
    f[m] = rock[m]
    f[FLOOR : FLOOR + 3] *= 0.4
    return f


def stone(k):
    """The four corners of stone k of the arch, seen from its own middle."""
    a, h = math.radians(k), math.radians(3.95)
    p = [(MID + q * math.sin(a + t), q * math.cos(a + t)) for q, t in ((IN, -h), (IN, h), (OUT_R, h), (OUT_R, -h))]
    m = (MID + 23.0 * math.sin(a), 23.0 * math.cos(a))
    return np.float32([(u - m[0], v - m[1]) for u, v in p])


class Tank:
    def __init__(self, file):
        d = np.load(file)
        self.x, self.y, self.th, self.alive, self.r, self.kind = (d[k] for k in ("x", "y", "th", "alive", "r", "kind"))
        self.n, self.every, self.over = len(self.x), float(d["every"]), float(d["over"])
        n = len(self.r)
        rng = np.random.default_rng(3)
        lay = np.clip((d["layer"] / 13.6).astype(int), 0, 99) % 4
        self.col = LAYERS[lay] * rng.uniform(0.86, 1.13, (n, 1)).astype(np.float32) * rng.uniform(0.96, 1.04, (n, 3)).astype(np.float32)
        self.bright = rng.uniform(0.93, 1.06, n).astype(np.float32)
        self.stones = np.flatnonzero(self.kind == 1)
        self.angle = np.linspace(-90, 90, len(self.stones))
        self.shape = [stone(k) for k in self.angle]
        self.back = ground()
        self.top = self.surface()
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx, yy
        q = np.float32([0.40, 0.41, 0.42])
        self.tint = [q * rng.uniform(0.78, 1.12) * rng.uniform(0.97, 1.03, 3) for _ in self.stones]

    def surface(self):
        """How high the sand stands under every column of the picture, in every step, a little smoothed."""
        out = np.zeros((self.n, 250), np.float32)
        for k in range(self.n):
            a = self.alive[k] & (self.kind != 1) & (self.x[k] > 0)
            x, y = self.x[k][a].astype(np.float32), self.y[k][a].astype(np.float32) + self.r[a]
            if self.over > 0 and k * self.every > self.over - 3 or (self.kind == 2).any():
                low = np.sort(y)[int(0.999 * len(y))]
                ok = y <= low + 1.0
                x, y = x[ok], y[ok]
            np.maximum.at(out[k], np.clip((x / 2).astype(int), 0, 249), y)
        out = cv2.GaussianBlur(out, (0, 0), 1.6)
        return cv2.GaussianBlur(out, (1, 0) if False else (0, 0), sigmaX=0.01, sigmaY=1.4)

    def draw(self, k, t):
        """Step k; t is the time for the water's movement, in seconds."""
        f = self.back.copy()
        a = self.alive[k]
        top = np.interp(np.arange(W) / S, np.arange(250) * 2 + 1, self.top[k]).astype(np.float32)
        ty = FLOOR - top * S
        lake = FLOOR - LAKE * S
        xx, yy = self.xx, self.yy
        # the lake behind, where the sand is lower than the water
        n = 0.55 * look(N1, xx * 1.1 + 30 * t, yy * 5.0 - 46 * t) + 0.45 * look(N2, xx * 2.4 - 40 * t, yy * 9 + 90 * t)
        water = (np.float32([0.40, 0.30, 0.17]) * (0.45 + 0.75 * n)[..., None])
        m = np.clip((yy - lake) / 2.0, 0, 1) * (yy < ty[None] + 6)
        f = f * (1 - m[..., None]) + water * m[..., None]
        # inside the sand: shadow
        m = ((yy > ty[None] + 5) & (yy < FLOOR)).astype(np.float32)[..., None]
        f = f * (1 - m) + np.float32([0.018, 0.026, 0.042]) * m
        # the tunnel: water that carries off what falls into it
        d = np.hypot(xx - MID * S, yy - FLOOR)
        inn = np.clip((IN * S + 1 - d), 0, 1) * (yy < FLOOR)
        flow = 0.5 * look(N1, (xx - MID * S) * 260 / np.maximum(d, 14) + 300, d * 3.2 - 420 * t) + 0.5 * look(N3, (xx - MID * S) * 420 / np.maximum(d, 14), d * 5.0 - 650 * t)
        deep = np.clip(d / (IN * S), 0, 1)
        tun = np.float32([0.42, 0.31, 0.17]) * (0.16 + 0.75 * deep * flow + 0.75 * np.clip(flow - 0.62, 0, 1) * deep)[..., None]
        low = np.clip((yy - (FLOOR - 7.0 * S)) / 9, 0, 1) * inn
        f = f * (1 - inn[..., None]) + (np.float32([0.020, 0.020, 0.022]) * (1 - low[..., None]) + tun * low[..., None]) * inn[..., None]
        # the grains, twice as large and then made smaller, so that their edges are soft
        y0, y1 = 150, FLOOR + 4
        im, cov = np.zeros(((y1 - y0) * Q, W * Q, 3), np.float32), np.zeros(((y1 - y0) * Q, W * Q), np.float32)
        s = a & (self.kind == 0) & (self.x[k] > -5)
        px, py = self.x[k][s].astype(np.float32) * S * Q, (FLOOR - self.y[k][s].astype(np.float32) * S - y0) * Q
        discs(im, cov, px, py, self.r[s] * S * Q * 1.06, self.col[s], self.bright[s])
        self.sacks(im, cov, k, y0)
        self.arch(im, cov, k, y0)
        im, cov = cv2.resize(im, (W, y1 - y0), interpolation=cv2.INTER_AREA), cv2.resize(cov, (W, y1 - y0), interpolation=cv2.INTER_AREA)
        dark = 1 - 0.30 * cv2.GaussianBlur(cov, (0, 0), 7)       # they shade what is behind them
        part = f[y0:y1]
        part[:] = part * dark[..., None] * (1 - cov[..., None]) + im
        if self.over > 0 and (k + 2) * self.every > self.over:
            self.fall(f, k, t, top, ty, lake)
        f *= (0.80 + 0.32 * np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - 420) / 560) ** 2)))[..., None]
        for q in (0, W - 1):                                     # the edges of the tank
            f *= (1 - 0.75 * np.exp(-np.abs(xx - q) / 26))[..., None]
        return (255 * np.clip(f, 0, 1) ** (1 / 1.12)).astype(np.uint8)

    def poly(self, im, cov, p, col, seed, rough=0.20):
        p = np.float32(p)
        x0, y0 = np.maximum(0, np.floor(p.min(0)).astype(int) - 1)
        x1, y1 = np.minimum((im.shape[1], im.shape[0]), np.ceil(p.max(0)).astype(int) + 2)
        if x1 <= x0 or y1 <= y0:
            return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [np.round((p - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        a = m.astype(np.float32) / 255
        e = np.clip(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 3) / 7, 0, 1)
        gx, gy = np.meshgrid(np.arange(x1 - x0, dtype=np.float32), np.arange(y1 - y0, dtype=np.float32))
        n = look(N3, gx * 3 + seed * 131, gy * 3 + seed * 71)
        sh = (0.55 + 0.45 * e) * (1 - rough + 2 * rough * n) * (1.08 - 0.30 * gy / max(1, y1 - y0))
        c = np.float32(col) * sh[..., None]
        s = im[y0:y1, x0:x1]
        s[:] = s * (1 - a[..., None]) + c * a[..., None]
        cov[y0:y1, x0:x1] = np.maximum(cov[y0:y1, x0:x1], a)

    def sacks(self, im, cov, k, y0):
        t = np.linspace(0, 2 * np.pi, 34, endpoint=False)
        for i in np.flatnonzero(self.alive[k] & (self.kind == 2)):
            x, y, th, r = float(self.x[k, i]) * S * Q, (FLOOR - float(self.y[k, i]) * S - y0) * Q, -float(self.th[k, i]), float(self.r[i]) * S * Q
            c, s = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.52 * r * 1.36, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.62 * r * 0.86
            p = np.stack([x + c * math.cos(th) - s * math.sin(th), y + c * math.sin(th) + s * math.cos(th)], 1)
            self.poly(im, cov, p, np.float32([0.44, 0.60, 0.72]) * (0.86 + 0.28 * ((i * 37) % 10) / 10), i % 17, 0.16)

    def arch(self, im, cov, k, y0):
        for j, i in enumerate(self.stones):
            if not self.alive[k, i]:
                continue
            a = -float(self.th[k, i])
            q = self.shape[j] * (S * Q)
            q = np.stack([q[:, 0] * math.cos(a) - -q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + -q[:, 1] * math.cos(a)], 1)
            self.poly(im, cov, q + (float(self.x[k, i]) * S * Q, (FLOOR - float(self.y[k, i]) * S - y0) * Q), self.tint[j], j + 3)

    def fall(self, f, k, t, top, ty, lake):
        """The water that comes over: it bends down at the edge and falls, in front of whatever sand is left there."""
        xx, yy = self.xx, self.yy
        d = cv2.GaussianBlur(np.clip(LAKE - top, 0, 60)[None], (0, 0), 6)[0]
        thick = np.clip(d / 6.0, 0, 1) ** 0.6
        run = np.clip(yy - lake, 0, None)
        way = np.sqrt(run + 60) * 26                              # it falls faster and faster
        bend = xx + 10 * np.sin(yy * 0.010 + 0.6 * np.sin(xx * 0.02) + 3 * t)
        s1, s2, s3 = look(N1, bend * 1.7, way - 620 * t), look(N3, bend * 5.2, way * 1.9 - 1260 * t), look(N2, bend * 0.8 + 500, way * 0.8 - 420 * t)
        streak = 0.42 * s1 + 0.40 * s2 + 0.30 * s3
        foam = np.clip((streak - 0.50) * 3.2, 0, 1) * np.clip(run / 60, 0, 1)
        a = thick[None] * np.clip((yy - lake) / 3, 0, 1) * np.clip((FLOOR + 34 + 30 * s1 - yy) / 26, 0, 1) * np.clip(0.80 + 0.25 * streak, 0, 0.985)
        glass = np.clip(1 - run / 120, 0, 1)[..., None]
        body = np.float32([0.26, 0.34, 0.41]) * (1 - glass) + np.float32([0.36, 0.30, 0.20]) * glass
        c = body * (0.40 + 0.95 * streak)[..., None] + np.float32([0.60, 0.68, 0.74]) * foam[..., None] * 0.62
        f[:] = f * (1 - a[..., None]) + c * a[..., None]
        lip = np.exp(-(((yy - lake - 2) / 3.0) ** 2)) * thick[None] * 0.32
        f += lip[..., None] * np.float32([0.60, 0.60, 0.58])
        g = np.zeros((H // 8, W // 8), np.float32)                # spray at the foot
        q = cv2.resize(thick[None], (W // 8, 1), interpolation=cv2.INTER_AREA)[0]
        g[(FLOOR + 10) // 8 - 2 : (FLOOR + 10) // 8 + 2] = q
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 10, sigmaY=6) * 6.5, (W, H), interpolation=cv2.INTER_LINEAR)
        puff = 0.6 * look(N2, xx * 1.5 + 50 * np.sin(t * 1.3), yy * 1.5 + 260 * t) + 0.5 * look(N3, xx * 3.1 - 70 * t, yy * 3.1 + 420 * t)
        g = np.clip(g * np.clip((puff - 0.22) * 1.9, 0, 1.3), 0, 0.86)[..., None]
        f[:] = f * (1 - g) + np.float32([0.62, 0.67, 0.70]) * (0.55 + 0.55 * puff)[..., None] * g


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run")
    p.add_argument("out")
    p.add_argument("--only", default="")
    a = p.parse_args()
    k = Tank(a.run)
    if a.only:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        for n in map(int, a.only.split(",")):
            cv2.imwrite(f"{a.out}/{n:04d}.jpg", k.draw(min(n, k.n - 1), n / 30), [cv2.IMWRITE_JPEG_QUALITY, 92])
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                           "-g", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for n in range(k.n):
        ff.stdin.write(k.draw(n, n / 30).tobytes())
    ff.stdin.close()
    ff.wait()
    print(k.n, "pictures")


if __name__ == "__main__":
    main()
