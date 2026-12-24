"""Parts that every film uses: labels, evidence cards, questions and small shapes, so that all films look and read the same.

Positions on a photograph are in that photograph's own pixels; M() turns them into screen positions. The picture size is
read from the kit each time, because a film and its Short have different ones."""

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


def evidence(T, t0, n, title, source, x=64, y=64, al=1.0):
    """A numbered card. The viewer is collecting these, so they all look the same."""
    k = al * ease(t0, t0 + 0.5, T)
    if k <= 0:
        return
    w = max(500, 26 * len(title) + 96)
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
