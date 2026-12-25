"""The first Short: two real pictures of the same place on the Moon, full height, and the question what is different."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import shots as _film
from .short_script import NEXT
from .shots import *  # noqa: F403

BASED_ON = (_film, _parts, _scenes, _vertical)
CAPTIONED = True
FLOWN = {"braked_tall": "v_why"}
TAIL = 0.15
w = word


def v_find(T, a, b, i):
    """The question stands on the first picture; the magnifying glass looks and does not find."""
    cam = path(T, [(a - 1.0, 1096, 1096, 1090), (b, 1096, 1096, 900)])
    g = MOON["after"].at(*cam)
    s = a + 0.5
    k = ease(s, s + 0.5, T)
    if k > 0:
        t = T - s
        u, v = 540 + 290 * math.sin(0.95 * t - 1.3), 960 + 230 * math.sin(1.5 * t + 0.4)
        near = MOON["after"].at(cam[0] + (u - kit.W / 2) * cam[2] / kit.W, cam[1] + (v - kit.H / 2) * cam[2] / kit.W, cam[2] / 2.2)
        g = loupe(g, near, u, v, 190 * (0.7 + 0.3 * k), k)
    f = shade(develop_colour(g, i, _colour.DAY), 460, 0.78)
    ink.clear(i)
    ink.text("India’s lost Moon lander", 540, 220, 72, WHT, 1, "type", "m")
    ink.text("is in this picture.", 540, 312, 72, WHT, 1, "type", "m")
    ink.text("Can you find it?", 540, 440, 100, YEL, 1, "type", "m")
    captions(T)
    note(T, a - 1, "Real picture, NASA, November 2019")
    return ink.onto(f)


def v_blink(T, a, b, i):
    s, go = w("s2", "after") - 0.55, ends("s2") + 0.5
    new = T >= s and (T < go or int((T - go) / 0.62) % 2 == 1)
    f = moon("after" if new else "before", path(T, [(a, 1096, 1096, 1000), (go, 1096, 1096, 860), (b, 1096, 1096, 700)]), i)
    ink.clear(i)
    plate("AFTER" if new else "BEFORE", 540, 300, 130, T, a - 1, YEL if new else WHT, "m")
    captions(T)
    note(T, a - 1, "Real pictures, NASA. The same place, lined up")
    return ink.onto(f)


def tall_table(T, i, k, shown_, dark=1.0):
    """The two laptops one above the other, because a phone is narrow. Same table, same picture."""
    f = np.full((kit.H, kit.W, 3), (12, 10, 9), np.uint8)
    g = rebuilt_table(T, i, (552 + 6 * k, 1180, 1060 - 40 * k), *shown_, dark)
    h = rebuilt_table(T, i, (1656 - 6 * k, 1180, 1060 - 40 * k), *shown_, dark)
    f[340:880], f[892:1432] = g[50:590], h[50:590]
    return f


def v_chennai(T, a, b, i):
    n = w("s3", "then") - 0.3
    if T < n:
        f = shade(moon("region", path(T, [(a, 940, 900, 900), (n + 1, 940, 960, 800)]), i, 0.9), 460, 0.78)
        ink.clear(i)
        typed("NASA’s team:", 540, 250, 92, T, a + 0.1, WHT, "m")
        typed("not found", 540, 370, 118, T, w("s3", "couldn") - 0.3, RED, "m")
        captions(T)
        note(T, a, "Real picture, NASA. The planned landing region")
        return ink.onto(f)
    u, v, z = 1096 + 100 * math.sin(0.5 * (T - n)), 1096, 1300 - 240 * ease(n, b, T)
    f = tall_table(T, i, ease(n, b, T), (shown("after", (u, v, z)), shown("before", (u, v, z))))
    ink.clear(i)
    typed("Chennai, India", 540, 210, 92, T, n, WHT, "m")
    typed("in his spare time", 540, 296, 60, T, w("s3", "home") - 0.4, YEL, "m")
    plate("new", 60, 430, 64, T, n + 0.2, YEL)
    plate("old", 60, 982, 64, T, n + 0.4, WHT)
    captions(T, 1530)
    note(T, n, "Reconstruction of how he worked; the pictures are real, NASA", 1610)
    return ink.onto(f)


def v_divide(T, a, b, i):
    d, g, h = w("s4", "divide") - 0.4, w("s4", "only") - 0.4, w("s4", "hit") - 1.0
    k = ease(g + 0.5, g + 1.2, T)
    if k < 1:
        f = board(T, i, 0.36)
        for n, y, t in (("after", 250, a - 0.1), ("before", 820, a + 0.1)):
            al = ease(t, t + 0.35, T)
            m = cv2.resize(MOON[n].at(1096, 1096, 1000)[666:1254], (980, 534), interpolation=cv2.INTER_AREA)
            e = f[y : y + 534, 50:1030]
            e[:] = cv2.addWeighted(m, al, e, 1 - al, 0)
        ink.clear(i)
        plate("after", 90, 340, 64, T, a, YEL)
        plate("before", 90, 910, 64, T, a + 0.2, WHT)
        dot_ = ease(d, d + 0.3, T)
        if dot_ > 0:
            q = np.linspace(0, 2 * math.pi, 50)
            ink.fill(np.stack([540 + 96 * np.cos(q), 802 + 96 * np.sin(q)], 1), (14, 16, 22), 0.92 * dot_)
            ink.text("÷", 540, 862, 180, YEL, 1, "type", "m", dot_, 0.0)
        f = ink.onto(f)
    if k > 0:
        cam = path(T, [(g, 1096, 1096, 1090), (b, 1096, 1096, 760)])
        r = moon("ratio", cam, i)
        f = r if k >= 1 else mix(f, r, k)
    ink.clear(i)
    if T > h:
        p = M(path(T, [(g, 1096, 1096, 1090), (b, 1096, 1096, 760)]), [HIT])[0]
        ring(p, 230, ease(h, h + 0.5, T))
        plate("It hit the ground here", 540, 520, 76, T, h + 0.3, YEL, "m")
    captions(T)
    note(T, a, "Real pictures, NASA. The division is NASA’s own")
    return ink.onto(f)


def v_dot(T, a, b, i):
    d = w("s5", "dot") - 0.9
    cam = path(T, [(a, 890, 575, 640), (b, 880, 470, 520)])  # never above the edge of the picture
    f = moon("ejecta", cam, i)
    ink.clear(i)
    p, q = M(cam, [IMPACT, SPECK])
    ring(q, 74, ease(d, d + 0.4, T))
    u = (q - p) / np.hypot(*(q - p))
    ink.arrow(p + 60 * u, q - 96 * u, ease(d + 0.3, d + 0.9, T), 0, YEL, 9, 34)
    plate("750 m", (p[0] + q[0]) / 2 - 60, (p[1] + q[1]) / 2 + 30, 76, T, d + 0.5, YEL, "r")
    plate("a piece of the lander", 540, 260, 84, T, w("s5", "piece") - 0.3, WHT, "m")
    captions(T)
    note(T, a, "Real picture with NASA’s own marks, 2019")
    return ink.onto(f)


def tall_cruise(T, f, x, y, size, k, tilt=0.0):
    """The lander braking, on a full-height picture. It may be larger than the picture is wide."""
    return rebuilt_cruise(T, f, x, y, size, k, tilt)


def v_why(T, a, b, i):
    f = rebuilt_flight("braked_tall", T - a)
    f = tall_cruise(T, f, 640 - 6 * (T - a), 800, 1240, ease(a - 0.4, a + 0.3, T), 4)
    f = shade(develop_colour(f, i, _colour.DAY), 460, 0.6)
    ink.clear(i)
    c = w("s6", "that") - 0.3
    al = 1 - ease(c, c + 0.3, T)
    typed("Why did it crash?", 540, 250, 92, T, w("s6", "strange") - 0.3, WHT, "m")
    typed("It braked too well.", 540, 380, 96, T, w("s6", "braked") - 0.3, YEL, "m")
    captions(T)
    finish(T, c, *NEXT)
    note(T, a, "Reconstruction, simplified", 1500, c + 0.4)
    del al
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_find),
    ("s2", 0.3, v_blink),
    ("s3", 0.3, v_chennai),
    ("s4", 0.35, v_divide),
    ("s5", 0.35, v_dot),
    ("s6", 0.35, v_why),
]
