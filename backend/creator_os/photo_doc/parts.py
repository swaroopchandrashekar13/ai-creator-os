"""Parts that every film uses: labels, evidence cards, questions and small shapes, so that all films look and read the same.

Positions on a photograph are in that photograph's own pixels; M() turns them into screen positions. The picture size is
read from the kit each time, because a film and its Short have different ones."""

from functools import lru_cache

from . import colour as _colour
from . import kit
from .colour import develop_colour
from .kit import *  # noqa: F403

ink = INK


def M(cam, pts):
    cx, cy, w = cam
    p = np.asarray(pts, float).reshape(-1, 2)
    return np.stack([(p[:, 0] - cx) * kit.W / w + kit.W / 2, (p[:, 1] - cy) * kit.W / w + kit.H / 2], 1)


def smooth(pts, n=80):
    p = np.asarray(pts, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    q = np.linspace(0, s[-1], n)
    r = np.stack([np.interp(q, s, p[:, k]) for k in (0, 1)], 1)
    k = np.ones(7) / 7
    z = np.pad(r, ((3, 3), (0, 0)), "edge")
    return np.stack([np.convolve(z[:, j], k, "valid") for j in (0, 1)], 1)


def tag(T, a, s, b=1e9):
    """Where a picture comes from: small, honest, same place every time."""
    al = min(ease(a + 0.3, a + 0.8, T), 1 - ease(b - 0.4, b, T))
    ink.text(s, 64, kit.H - 54, 34, WHT, 1, "label", alpha=0.86 * al)


def strip(T, a):
    """A dark strip under the label, where the picture is a white page."""
    ink.fill(np.array([(0, kit.H - 112), (kit.W, kit.H - 112), (kit.W, kit.H), (0, kit.H)], float), (20, 20, 22), 0.62 * ease(a + 0.2, a + 0.7, T))


def sheet(i, shade=1.0):
    """An empty page: cream paper under a desk lamp."""
    f = np.full((kit.H, kit.W, 3), (206, 222, 230), np.uint8)
    return develop_colour(f, i, _colour.DAY, shade)


def typed(s, x, y, size, T, t0, col=WHT, an="l", al=1.0, sec=0.45):
    """Words on the picture. They appear quietly; nothing writes itself or flies in."""
    ink.text(s, x, y, size, col, 1, "type", an, al * ease(t0, t0 + sec, T), 0.6 if sum(col) > 420 else 0.0)


def plate(s, x, y, size, T, t0, col=WHT, an="l", al=1.0):
    """Words on a small dark plate, for places where the picture behind them is bright."""
    k = al * ease(t0, t0 + 0.4, T)
    if k <= 0:
        return
    w = kit.sprite(s, size, "type")[0].shape[1] - 2 * (size // 2)
    x0 = x - {"l": 0, "m": w / 2, "r": w}[an]
    ink.fill(rect(x0 - 0.35 * size, y - 0.95 * size, w + 0.70 * size, 1.35 * size), (14, 16, 22), 0.68 * k)
    ink.text(s, x, y, size, col, 1, "type", an, k, 0.0)


def evidence(T, t0, n, title, source, x=64, y=64, al=1.0):
    """A numbered card. The viewer is collecting these, so they all look the same."""
    k = al * ease(t0, t0 + 0.5, T)
    if k <= 0:
        return
    w = max(500, 26 * len(title) + 96, kit.sprite(source, 32, "label")[0].shape[1] + 40)
    ink.fill(rect(x + 7, y + 9, w, 170), (0, 0, 0), 0.40 * k)
    ink.fill(rect(x, y, w, 170), (232, 226, 210), 0.97 * k)
    ink.fill(rect(x, y, 12, 170), RED, k)
    ink.text(f"EVIDENCE {n}", x + 40, y + 48, 38, RED, 1, "label", alpha=k, shadow=0.0)
    ink.text(title, x + 40, y + 104, 50, (34, 32, 34), 1, "type", alpha=k, shadow=0.0)
    ink.text(source, x + 40, y + 148, 32, (96, 90, 84), 1, "label", alpha=k, shadow=0.0)


def mix(a, b, k):
    return a if k <= 0 else b if k >= 1 else cv2.addWeighted(a, 1 - k, b, k, 0)


def rect(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)


def loop(p):
    p = np.asarray(p, float)
    return np.concatenate([p, p[:1]])


def asked(T, n, s, t0):
    """A question to keep in mind: the number, then the question."""
    k = ease(t0, t0 + 0.3, T)
    ink.fill(rect(0, kit.H - 300, kit.W, 300), (12, 12, 14), 0.62 * k)
    ink.text(str(n), 150, kit.H - 128, 150, RED, 1, "type", "m", k)
    ink.text(s, 250, kit.H - 140, 84, WHT, 1, "type", "l", k)


def dot(p, r, col, al=1.0):
    ink.c.new_path()
    ink.c.arc(p[0], p[1], r * 1.16, 0, 6.29)
    ink.c.set_source_rgba(0.05, 0.05, 0.06, 0.85 * al)
    ink.c.fill()
    ink.c.new_path()
    ink.c.arc(p[0], p[1], r, 0, 6.29)
    ink.c.set_source_rgba(*[v / 255 for v in col], al)
    ink.c.fill()


def loupe(f, near, x, y, r, al=1.0):
    """A magnifying glass over a picture. `near` is the same picture as a closer camera sees it, with the same point in the middle."""
    if al <= 0:
        return f
    n, m = int(r), np.zeros(f.shape[:2], np.uint8)
    cv2.circle(m, (round(x * 16), round(y * 16)), n * 16, 255, -1, cv2.LINE_AA, 4)
    a = cv2.merge([cv2.convertScaleAbs(m, alpha=al)] * 3)
    t = np.float32([[1, 0, x - kit.W / 2], [0, 1, y - kit.H / 2]])
    near = cv2.warpAffine(near, t, (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = cv2.add(cv2.multiply(near, a, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255))
    for k, col, w in ((0, (30, 34, 38), 15), (0, (205, 214, 220), 6)):
        cv2.circle(f, (round(x * 16), round(y * 16)), (n + k) * 16, col, w, cv2.LINE_AA, 4)
    return f


class Clipping:
    """Lines cut out of a printed page, large enough to read on a phone. Only what is read out is shown, and no word in it is changed.

    `keep` is what stays of the picture, as fractions of its size: for a cut around a sentence that starts or ends in the middle of a line.
    `crop` takes only a part of the picture to begin with, for a few words that have to fill a phone."""

    PAD = 26

    def __init__(self, file, w: int, keep=((0.0, 0.0, 1.0, 1.0),), crop=(0.0, 0.0, 1.0, 1.0)):
        f = cv2.imread(str(file))
        if f is None:
            raise FileNotFoundError(file)
        f = f[round(crop[1] * f.shape[0]) : round(crop[3] * f.shape[0]), round(crop[0] * f.shape[1]) : round(crop[2] * f.shape[1])]
        h, d = round(f.shape[0] * w / f.shape[1]), self.PAD
        f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA if w < f.shape[1] else cv2.INTER_CUBIC)
        self.f, self.a = np.full((h + 2 * d, w + 2 * d, 3), 255, np.uint8), np.zeros((h + 2 * d, w + 2 * d), np.uint8)
        for x0, y0, x1, y1 in keep:
            x0, x1, y0, y1 = round(x0 * w), round(x1 * w), round(y0 * h), round(y1 * h)
            self.f[d + y0 : d + y1, d + x0 : d + x1] = f[y0:y1, x0:x1]
            self.a[y0 : y1 + 2 * d, x0 : x1 + 2 * d] = 255
        self.f = np.clip(self.f * np.float32([0.845, 0.905, 0.935]) + 4, 0, 255).astype(np.uint8)  # printing paper, not a lit screen
        self.dim, self.w, self.h = cv2.GaussianBlur(self.a, (0, 0), 11), w, h

    def lay(self, f: np.ndarray, x: float, y: float, al: float = 1.0) -> np.ndarray:
        """Onto a finished frame, with its shadow. (x, y) is where the printing starts."""
        if al <= 0:
            return f
        (h, w), x, y = self.a.shape, round(x) - self.PAD, round(y) - self.PAD
        if x < 0 or y < 0 or x + w > f.shape[1] or y + h > f.shape[0]:
            raise ValueError(f"A clipping of {w} x {h} does not fit at {x}, {y}")
        s = f[y + 12 : y + 12 + h, x + 8 : x + 8 + w]
        s[:] = cv2.multiply(s, cv2.merge([cv2.convertScaleAbs(self.dim[: s.shape[0], : s.shape[1]], alpha=-0.62 * al, beta=255)] * 3), scale=1 / 255)
        s, a = f[y : y + h, x : x + w], cv2.merge([cv2.convertScaleAbs(self.a, alpha=al)] * 3)
        s[:] = cv2.add(cv2.multiply(self.f, a, scale=1 / 255), cv2.multiply(s, cv2.bitwise_not(a), scale=1 / 255))
        return f

    def mark(self, x: float, y: float, box, k: float, col=YEL, al: float = 1.0):
        """A highlighter over some of the words: box in fractions, k how far the pen has come."""
        x0, y0, x1, y1 = box
        INK.fill(rect(x + x0 * self.w, y + y0 * self.h, (x1 - x0) * self.w * k, (y1 - y0) * self.h), col, 0.42 * al)


def printed_words(page: np.ndarray) -> list[list[tuple[int, int, int, int]]]:
    """Where the words are on a scanned passage: rows of (x0, y0, x1, y1), found by the white between them."""
    dark = cv2.threshold(cv2.cvtColor(page, cv2.COLOR_BGR2GRAY), 150, 1, cv2.THRESH_BINARY_INV)[1]
    dark[:, dark.mean(0) > 0.8] = 0  # a rule down the margin is not a word

    def runs(on, gap):
        found, k = [], None
        for i, v in enumerate([*on, *[False] * (gap + 1)]):
            if v:
                k, last = (i if k is None else k), i
            elif k is not None and i - last > gap:
                found.append((k, last + 1))
                k = None
        return found

    rows = [r for r in runs(dark.sum(1) > 0, 2) if r[1] - r[0] > 12]
    high = float(np.median([b - a for a, b in rows]))
    return [[(x0, a, x1, b) for x0, x1 in runs(dark[a:b].sum(0) > 0, round(0.17 * high))] for a, b in rows]


class Passage:
    """Words cut out of a printed page and laid out again in short lines, so that a phone can show them. They are the page's own words, in
    the page's own order; only the line breaks are ours. `lines` says which: each line is a list of (row, first word, last word)."""

    PAD = 26

    def __init__(self, file, lines, size: float = 58, join: float = 0.30):
        page = cv2.imread(str(file))
        if page is None:
            raise FileNotFoundError(file)
        rows = printed_words(page)
        high = float(np.median([r[0][3] - r[0][1] for r in rows]))
        k, d, tall = size / high, self.PAD, round(1.40 * high)
        cut, self.at = [], []
        for line in lines:
            bits = []
            for row, a, b in line:
                (x0, y0, _, y1), x1 = rows[row][a], rows[row][b][2]
                f = np.full((tall, x1 - x0 + 6, 3), 255, np.uint8)
                y, seen = (tall - (y1 - y0)) // 2, page[y0:y1, max(0, x0 - 3) : x1 + 3]
                f[y : y + y1 - y0, : seen.shape[1]] = seen
                bits += [f, np.full((tall, round(join * high), 3), 255, np.uint8)]
            f = cv2.resize(np.hstack(bits[:-1]), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
            top = self.at[-1][3] if self.at else 0
            cut.append(f)
            self.at.append((0, top, f.shape[1], top + f.shape[0]))
        self.w, self.h = max(c.shape[1] for c in cut), sum(c.shape[0] for c in cut)
        self.f, self.a = np.full((self.h + 2 * d, self.w + 2 * d, 3), 255, np.uint8), np.zeros((self.h + 2 * d, self.w + 2 * d), np.uint8)
        for c, (_, y0, x1, y1) in zip(cut, self.at):
            self.f[d + y0 : d + y1, d : d + x1] = c
            self.a[y0 + d // 2 : y1 + 3 * d // 2, 0 : x1 + 2 * d] = 255
        self.f = np.clip(self.f * np.float32([0.845, 0.905, 0.935]) + 4, 0, 255).astype(np.uint8)
        self.dim = cv2.GaussianBlur(self.a, (0, 0), 11)

    lay = Clipping.lay

    def read(self, x: float, y: float, k: float, lines: tuple[int, int] | None = None, col=YEL, al: float = 1.0):
        """The highlighter goes over these lines as they are read, k from 0 to 1 for all of them together."""
        a, b = lines or (0, len(self.at) - 1)
        left = k * sum(self.at[n][2] for n in range(a, b + 1))
        for n in range(a, b + 1):
            _, y0, x1, y1 = self.at[n]
            if left <= 0:
                break
            INK.fill(rect(x - 6, y + y0 + 0.13 * (y1 - y0), min(left, x1) + 12, 0.74 * (y1 - y0)), col, 0.42 * al)
            left -= x1


@lru_cache(maxsize=8)
def _shade(h: int, k: float, foot: bool, size: tuple[int, int]) -> np.ndarray:
    g = (255 * (1 - k * (1 - np.linspace(0, 1, h) ** 1.6))).astype(np.uint8)
    return cv2.merge([np.repeat((g[::-1] if foot else g)[:, None], size[0], 1)] * 3)


def shade(f: np.ndarray, h: int = 330, k: float = 0.62, foot: bool = False) -> np.ndarray:
    """Darkens the top of a bright picture (or its foot) a little, softly, so that words on it can be read."""
    s = f[-h:] if foot else f[:h]
    s[:] = cv2.multiply(s, _shade(h, k, foot, (f.shape[1], f.shape[0])), scale=1 / 255)
    return f
