"""Drawing kit: real photographs moved by a camera, with hand-drawn ink animated on top.

Colours are red, green, blue; frames are blue, green, red, as OpenCV wants them. Positions on a photograph are given in
that photograph's own pixels and turned into screen positions by the camera, so a drawing stays glued to the picture.

One process draws one picture size: call configure() before loading a film's shots (produce.Film.open does)."""
from __future__ import annotations

import math
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 30
FONTS = Path(__file__).parent / "fonts"
YEL, WHT, RED, DIM = (255, 210, 62), (244, 241, 232), (255, 92, 64), (172, 170, 162)
cv2.setNumThreads(1)  # shots are drawn in parallel processes; threads inside each would only get in their way


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def ease(a: float, b: float, t: float) -> float:
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * x * (x * (6 * x - 15) + 10)


def out(a: float, b: float, t: float) -> float:
    return 1 - (1 - clamp((t - a) / max(1e-6, b - a))) ** 3


# ---------- photographs
_g = np.arange(256) / 255.0
WARM = (255 * np.stack([_g**1.06 * 0.955, _g**1.0 * 0.985, _g**0.97], 1)).clip(0, 255).astype(np.uint8)[:, None, :]  # silver print: BGR
COOL = (255 * np.stack([_g**0.90 * 0.80, _g**1.10 * 0.62, _g**1.30 * 0.46], 1)).clip(0, 255).astype(np.uint8)[:, None, :]  # the same print, at night
W, H = 1920, 1080
VIG: np.ndarray
GRAIN: list = []


def configure(width: int, height: int) -> bool:
    """Set the picture size and everything that is drawn once per size. True if the size changed."""
    global W, H, VIG
    if GRAIN and (W, H) == (width, height):
        return False
    W, H = width, height
    yy, xx = np.mgrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    VIG = (255 * (1 - 0.42 * np.clip(xx**2 * 0.8 + yy**2 * 0.7 - 0.32, 0, 1))).astype(np.uint8)
    rng = np.random.default_rng(3)
    GRAIN.clear()
    for _ in range(7):
        n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.9)
        n = n / n.std() * 2.6  # more than this and half the bitrate goes into noise
        GRAIN.append((cv2.merge([np.clip(n, 0, 255).astype(np.uint8)] * 3), cv2.merge([np.clip(-n, 0, 255).astype(np.uint8)] * 3)))
    INK.resize()
    return True


class Photo:
    """An archive photograph, printed a little harder than the scan, kept in several sizes so a wide view doesn't shimmer."""

    def __init__(self, file: Path, con: float = 1.10, lift: float = -8, clahe: float = 1.5):
        g = cv2.imread(str(file), 0)
        if g is None:
            raise FileNotFoundError(file)
        g = cv2.addWeighted(cv2.createCLAHE(clahe, (6, 6)).apply(g), 0.55, g, 0.45, 0)
        g = cv2.addWeighted(g, 1.45, cv2.GaussianBlur(g, (0, 0), 2.4), -0.45, 0)
        g = cv2.convertScaleAbs(np.clip(g.astype(np.float32) * con + 128 * (1 - con) + lift, 0, 255))
        self.m, self.h, self.w = [g], g.shape[0], g.shape[1]
        while self.m[-1].shape[1] > 700:
            self.m.append(cv2.pyrDown(self.m[-1]))

    def at(self, cx: float, cy: float, w: float, rot: float = 0.0) -> np.ndarray:
        """What a camera sees when it looks at (cx, cy) and the frame is w photograph pixels wide."""
        k = 0
        while k + 1 < len(self.m) and w / 2**k / W > 1.7:
            k += 1
        s = W / w * 2**k
        c, d = math.cos(rot) * s, math.sin(rot) * s
        x, y = (cx + 0.5) / 2**k - 0.5, (cy + 0.5) / 2**k - 0.5
        return cv2.warpAffine(
            self.m[k],
            np.float32([[c, d, W / 2 - c * x - d * y], [-d, c, H / 2 + d * x - c * y]]),
            (W, H),
            flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT,
        )


def path(t: float, keys: list[tuple]) -> tuple:
    """Camera keys (t, cx, cy, width): eased between keys, width interpolated as zoom."""
    if t <= keys[0][0]:
        return keys[0][1:4]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = ease(a[0], b[0], t) if len(b) < 5 else clamp((t - a[0]) / (b[0] - a[0]))
            w = a[3] * (b[3] / a[3]) ** k
            q = k if abs(b[3] - a[3]) < 1 else (w - a[3]) / (b[3] - a[3])
            return a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q, w
    return keys[-1][1:4]


def develop(g: np.ndarray, i: int, tone: np.ndarray = WARM, dark: float = 1.0, grain: bool = True) -> np.ndarray:
    """Grey photograph to finished frame: vignette, print tone, moving grain."""
    g = cv2.multiply(g, VIG, scale=dark / 255.0)
    f = cv2.applyColorMap(g, tone)
    if grain:
        p, n = GRAIN[(i // 2 * 5) % 7]
        f = cv2.subtract(cv2.add(f, p), n)
    return f


# ---------- water that moves in a still photograph (always labelled on screen)
def _tile(n: int = 512, seed: int = 4) -> np.ndarray:
    """Seamless noise, longer than it is tall, like wind on a lake."""
    k = np.fft.fftfreq(n) * n
    q = np.hypot(k[None, :] * 1.0, k[:, None] * 0.42)
    a = np.where((q > 5) & (q < 60), np.maximum(q, 1) ** -1.25, 0)
    z = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(0, 1, (n, n))) * a).real
    return np.clip(128 + z / z.std() * 44, 0, 255).astype(np.uint8)


TILE = _tile()


def cutout(size: tuple[int, int], polys: list, holes: list = (), soft: float = 3.0) -> Photo:
    """A mask in photograph coordinates that follows the camera exactly as the photograph does."""
    m = np.zeros(size, np.uint8)
    [cv2.fillPoly(m, [np.array(p, np.int32)], 255, cv2.LINE_AA) for p in polys]
    [cv2.fillPoly(m, [np.array(p, np.int32)], 0, cv2.LINE_AA) for p in holes]
    o = Photo.__new__(Photo)
    o.m, o.h, o.w = [cv2.GaussianBlur(m, (0, 0), soft)], *size
    return o


def water(g: np.ndarray, cam: tuple, mask: Photo, T: float, hy: float, amp: float = 26.0, rings: tuple = ()) -> np.ndarray:
    """Ripples and spreading waves on the water of a grey frame, worked out at half size. hy: the height in the photograph
    where the water would meet the horizon. rings: (x, y, start, speed, squash, height, wavelength, reach)."""
    cx, cy, w = cam[:3]
    h2, w2 = H // 2, W // 2
    s = w2 / w
    m = cv2.warpAffine(mask.m[0], np.float32([[s, 0, w2 / 2 - s * cx], [0, s, h2 / 2 - s * cy]]), (w2, h2), flags=cv2.INTER_LINEAR)
    x0, y0, ww, hh = cv2.boundingRect(m)
    if not ww:
        return g
    m = m[y0 : y0 + hh, x0 : x0 + ww].astype(np.float32) / 255
    X = (cx + (np.arange(x0, x0 + ww) - w2 / 2) / s).astype(np.float32)[None, :]
    Y = (cy + (np.arange(y0, y0 + hh) - h2 / 2) / s).astype(np.float32)[:, None]
    d = np.maximum((Y - hy) / 600, 0.10)
    u = (X - 1000) / d * 0.55
    v = np.broadcast_to(520 / d, u.shape)
    a = cv2.remap(TILE, (u + T * 26).astype(np.float32), (v + T * 34).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    b = cv2.remap(TILE, (u * 1.7 - T * 30).astype(np.float32), (v * 1.6 + T * 22).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    z = (a.astype(np.float32) + b - 256) / 256 * amp * 2
    for rx, ry, t0, sp, sq, A, lam, reach in rings:
        if T > t0:
            q = np.sqrt((X - rx) ** 2 + ((Y - ry) * sq) ** 2)
            p = q - sp * (T - t0)
            z += A * np.exp(-((p / (1.25 * lam)) ** 2) - q / reach) * np.sin(6.283 * p / lam) * min(1.0, (T - t0) / 0.25)
    z *= m
    p, n = (cv2.resize(np.clip(k, 0, 255).astype(np.uint8), (2 * ww, 2 * hh), interpolation=cv2.INTER_LINEAR) for k in (z, -z))
    r = g[2 * y0 : 2 * (y0 + hh), 2 * x0 : 2 * (x0 + ww)]
    r[:] = cv2.subtract(cv2.add(r, p), n)
    return g


# ---------- ink
class Ink:
    """A transparent sheet over the photograph. Everything on it is redrawn for every frame."""

    def __init__(self):
        self.resize()

    def resize(self) -> None:
        self.a = np.zeros((H, W, 4), np.uint8)
        self.s = cairo.ImageSurface.create_for_data(memoryview(self.a).cast("B"), cairo.FORMAT_ARGB32, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.boil = 0

    def clear(self, i: int) -> "Ink":
        self.a.fill(0)
        self.boil = i // 5 % 4
        return self

    def behind(self, m: np.ndarray) -> None:
        """Rub out what has been drawn so far wherever something in the photograph stands in front of it."""
        self.s.flush()
        x, y, w, h = cv2.boundingRect(m)
        if w:
            r = self.a[y : y + h, x : x + w]
            r[:] = cv2.multiply(r, cv2.merge([cv2.bitwise_not(m[y : y + h, x : x + w])] * 4), scale=1 / 255.0)
            self.s.mark_dirty()

    def onto(self, f: np.ndarray) -> np.ndarray:
        self.s.flush()
        x, y, w, h = cv2.boundingRect(self.a[..., 3])
        if not w:
            return f
        o, r = self.a[y : y + h, x : x + w], f[y : y + h, x : x + w]
        inv = cv2.bitwise_not(o[..., 3])
        r[:] = cv2.add(cv2.multiply(r, cv2.merge([inv] * 3), scale=1 / 255.0), o[..., :3])
        return f

    def line(
        self,
        p: np.ndarray,
        prog: float = 1.0,
        col: tuple = YEL,
        w: float = 8.0,
        alpha: float = 1.0,
        shadow: float = 0.42,
        seed: int = 0,
        tail: float = 9.0,
    ) -> None:
        """A marker stroke drawn up to `prog` of its length. The line boils slightly, as hand animation does. `tail` keeps
        only the last part of it, for strokes that run."""
        if prog <= 0 or alpha <= 0:
            return
        p = np.asarray(p, float)
        seg = np.hypot(*np.diff(p, axis=0).T)
        s = np.concatenate([[0], np.cumsum(seg)])
        L = s[-1] * min(1, prog)
        L0 = max(0.0, s[-1] * (prog - tail))
        n = max(2, int((L - L0) / 9) + 1)
        q = np.linspace(L0, L, n)
        if L - L0 < 4:
            return
        x, y = np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])
        r = np.random.default_rng(seed * 7 + self.boil)
        k = q / 95.0
        wobble = [sum(np.sin(k * m + r.uniform(0, 6.3)) * b for m, b in ((1.0, 1.0), (2.3, 0.7), (5.1, 0.35))) for _ in (0, 1)]
        x, y = x + wobble[0] * w * 0.10, y + wobble[1] * w * 0.10
        c = self.c

        def go(dx=0.0, dy=0.0):
            c.new_path()
            c.move_to(x[0] + dx, y[0] + dy)
            [c.line_to(a + dx, b + dy) for a, b in zip(x[1:], y[1:])]

        if shadow:
            go(2, 3)
            c.set_source_rgba(0, 0, 0, shadow * alpha)
            c.set_line_width(w * 1.55)
            c.stroke()
        go()
        c.set_source_rgba(*[v / 255 for v in col], alpha)
        c.set_line_width(w)
        c.stroke()
        go(w * 0.22, -w * 0.2)
        c.set_source_rgba(*[min(1, v / 255 * 1.12) for v in col], 0.5 * alpha)
        c.set_line_width(w * 0.45)
        c.stroke()

    def fill(self, p: np.ndarray, col: tuple, alpha: float) -> None:
        c = self.c
        c.new_path()
        c.move_to(*p[0])
        [c.line_to(*q) for q in p[1:]]
        c.close_path()
        c.set_source_rgba(*[v / 255 for v in col], alpha)
        c.fill()

    def wash(
        self, poly: np.ndarray, col: tuple, alpha: float, T: float, ang: float, speed: float = 170.0, size: tuple = (900.0, 170.0), lo: float = 0.25
    ) -> None:
        """Wet brushwork: a fill whose streaks run along the flow, so moving water never looks like a sheet of glass."""
        P = np.asarray(poly, np.float32)
        x0, y0 = np.maximum(0, np.floor(P.min(0))).astype(int)
        x1, y1 = np.minimum((W, H), np.ceil(P.max(0))).astype(int)
        if x1 - x0 < 3 or y1 - y0 < 3 or alpha <= 0:
            return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [((P - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        c, s, a, b = math.cos(ang), math.sin(ang), 512 / size[0], 512 / size[1]
        t = cv2.warpAffine(
            TILE,
            np.float32([[c * a, s * a, (x0 * c + y0 * s - T * speed) * a], [-s * b, c * b, (-x0 * s + y0 * c) * b]]),
            (x1 - x0, y1 - y0),
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_WRAP,
        )
        A = (np.clip((t.astype(np.float32) - 78) / 100, 0, 1) * (1 - lo) + lo) * m.astype(np.float32) * (alpha / 255)
        self.s.flush()
        r = self.a[y0:y1, x0:x1]
        q = r.astype(np.float32) * (1 - A)[..., None]
        q[..., :3] += np.array(col[::-1], np.float32) * A[..., None]
        q[..., 3] += 255 * A
        r[:] = q
        self.s.mark_dirty()

    def hatch(self, poly: np.ndarray, prog: float, col: tuple = YEL, w: float = 5.0, gap: float = 30.0, alpha: float = 0.9, seed: int = 5) -> None:
        """Diagonal shading inside a shape, scribbled in from one side."""
        P = np.asarray(poly, np.float32)
        x0, y0 = P.min(0)
        x1, y1 = P.max(0)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [P.astype(np.int32)], 255)
        u = np.arange(x0 - (y1 - y0), x1, gap)
        N = len(u) * prog
        for k, a in enumerate(u):
            if k >= N:
                break
            q = np.linspace(0, 1, 60)
            X, Y = a + q * (y1 - y0), y1 - q * (y1 - y0)
            ok = [(0 <= int(b) < H and 0 <= int(v) < W and m[int(b), int(v)] > 0) for v, b in zip(X, Y)]
            i = np.flatnonzero(ok)
            if len(i) > 2:
                self.line(np.stack([X[i[[0, -1]]], Y[i[[0, -1]]]], 1), min(1, N - k), col, w, alpha, 0, seed + k)

    def ring(self, cx, cy, rx, ry, prog=1.0, col=YEL, w=9.0, a0=-2.1, tilt=-0.1, alpha=1.0) -> None:
        t = np.linspace(0, 2 * np.pi + 0.5, 90)
        r = 1 + 0.03 * np.sin(2 * t + 0.7) + 0.05 * t / 6.3
        x, y = rx * r * np.cos(t + a0), ry * r * np.sin(t + a0)
        self.line(np.stack([cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)], 1), prog, col, w, alpha)

    def arrow(self, a, b, prog=1.0, bend=0.15, col=YEL, w=9.0, head=34.0, alpha=1.0) -> None:
        a, b = np.array(a, float), np.array(b, float)
        n = np.array([-(b - a)[1], (b - a)[0]]) * bend
        t = np.linspace(0, 1, 40)[:, None]
        c = (1 - t) ** 2 * a + 2 * t * (1 - t) * ((a + b) / 2 + n) + t**2 * b
        self.line(c, min(1, prog / 0.8), col, w, alpha)
        if prog > 0.8:
            d = c[-1] - c[-5]
            d /= np.linalg.norm(d)
            p = np.array([-d[1], d[0]])
            for s in (1, -1):
                self.line(np.stack([b, b - d * head + s * p * head * 0.7]), (prog - 0.8) / 0.2, col, w, alpha, seed=3 + s)

    def text(
        self,
        s: str,
        x: float,
        y: float,
        size: int,
        col: tuple = YEL,
        prog: float = 1.0,
        face: str = "marker",
        anchor: str = "l",
        alpha: float = 1.0,
        shadow: float = 0.6,
        rot: float = 0.0,
    ) -> None:
        """Lettering, wiped on from the left as if written. y is the baseline."""
        if prog <= 0 or alpha <= 0 or not s:
            return
        m, sh, ox, oy = sprite(s, size, face, rot)
        w, h = m.shape[1], m.shape[0]
        X = int(x - ox - (0 if anchor == "l" else (w - 2 * ox) / 2 if anchor == "m" else w - 2 * ox))
        Y = int(y - oy) + (self.boil % 2 if face == "marker" else 0)
        n = int(ox + (w - 2 * ox) * min(1, prog) + (ox if prog >= 1 else 0))
        x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + n), min(H, Y + h)
        if x1 <= x0 or y1 <= y0:
            return
        self.s.flush()
        q = (slice(y0 - Y, y1 - Y), slice(x0 - X, x1 - X))
        r = self.a[y0:y1, x0:x1]
        k = m[q].astype(np.float32) / 255 * alpha
        z = sh[q].astype(np.float32) / 255 * shadow * alpha
        A = r[..., 3] / 255.0
        b = r[..., :3].astype(np.float32)
        b *= (1 - z)[..., None]
        A = z + A * (1 - z)
        b = b * (1 - k)[..., None] + np.array(col[::-1], np.float32) * k[..., None]
        A = k + A * (1 - k)
        r[..., :3] = b
        r[..., 3] = A * 255
        self.s.mark_dirty()


FACE = {"marker": "permanent-marker.ttf", "label": "barlow-condensed.ttf", "type": "special-elite.ttf", "big": "anton.ttf",
        "hand": "caveat-brush.ttf"}
_sp: dict = {}


def sprite(s: str, size: int, face: str, rot: float = 0.0) -> tuple:
    """A piece of lettering and its shadow, drawn once and reused."""
    k = (s, size, face, rot)
    if k not in _sp:
        f = ImageFont.truetype(str(FONTS / FACE[face]), size)
        b = f.getbbox(s, anchor="ls")
        p = size // 2
        w, h = b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p
        im = Image.new("L", (w, h), 0)
        ImageDraw.Draw(im).text((p - b[0], p - b[1]), s, font=f, fill=255, anchor="ls")
        if rot:
            im = im.rotate(rot, Image.BICUBIC)
        m = np.array(im)
        _sp[k] = (m, np.clip(cv2.GaussianBlur(m, (0, 0), max(2, size / 11)).astype(np.float32) * 1.7, 0, 255).astype(np.uint8), p, p - b[1])
    return _sp[k]


INK = Ink()


# ---------- time
LINES: dict[str, dict] = {}
_offset = 0.0


def use_timeline(tl: dict, offset: float = 0.0) -> None:
    """Load the word times. With an offset, every time is given from that moment on: a shot is drawn in its own time."""
    global _offset
    _offset = offset
    LINES.clear()
    LINES.update({x["id"]: x for x in tl["lines"]})


def starts(i: str) -> float:
    return LINES[i]["start"] - _offset


def ends(i: str) -> float:
    return LINES[i]["end"] - _offset


def word(i: str, w: str, n: int = 0) -> float:
    """When a word of line i is said. Cues hang on words, so a slower or faster reading moves the picture with it."""
    q = [x[1] for x in LINES[i]["words"] if x[0].startswith(w)]
    if len(q) <= n:
        raise KeyError(f"Line {i} doesn't say '{w}' {n + 1} times")
    return starts(i) + q[n]
