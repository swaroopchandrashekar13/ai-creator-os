"""The vertical Short, framed for a phone from the start: same photographs, same pen, its own shots."""

from . import shots as _film
from .shots import *  # noqa: F403

BASED_ON = (_film,)  # these drawings change when the film's do
CAPTIONED = True
TAIL = 0.15
PX, PY = (lambda s: 150 + s / 240 * 830), (lambda h: 1160 - h / 32 * 760)
START, WIDE = (1052, 704, 206), (935, 720, 810)
w = word


def note(T, a, s, y=1500, b=1e9):
    al = min(ease(a, a + 0.4, T), 1 - ease(b - 0.3, b, T))
    ink.text(s, 60, y, 32, WHT, 1, "label", alpha=0.85 * al)


def chunks() -> list[tuple[float, float, str]]:
    """Captions: up to four spoken words at a time, on the beat they are said."""
    found: list[list] = []
    for i, x in LINES.items():
        t, n, g = x["caption"].replace("“", "").replace("”", "").split(), len(x["words"]), []
        for k, q in enumerate(t):
            g.append((k, q))
            last = k == len(t) - 1
            if last or q[-1] in ".?!," or len(g) >= 4 or len(" ".join(z[1] for z in g)) > 17:
                at = starts(i) + (x["words"][min(n - 1, round(g[0][0] * n / len(t)))][1] if n else 0)
                found.append([at - 0.04, ends(i) + 0.15 if last else 0, " ".join(z[1] for z in g)])
                g = []
    for p, q in zip(found, found[1:]):
        p[1] = p[1] or q[0]
    found[0][0] = 0.0  # words from the very first frame: it is the one people scroll past
    return [tuple(p) for p in found]


def captions(T, y=1360, skip=()):
    for a, b, s in chunks():
        if a <= T < b and not any(k in s for k in skip):
            z = 1 + 0.10 * (1 - out(a, a + 0.12, T))
            ink.text(s, 540, y, int(96 * z), WHT, 1, "label", "m", shadow=0.95)


def v_model(T, a, b, i):
    q = w("v0", "isn") - 0.05
    cam = path(T, [(a, *START[:2], 214), (q, *START), (q + 1.5, *WIDE), (b, 930, 722, 780)])
    f = pool(cam, i, T, amp=20)
    ink.clear(i)
    m, g = w("c2", "mountain") - 0.15, w("c2", "gravel") - 0.25
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), ease(m, m + 0.6, T), YEL, 11)
    ink.hatch(M(cam, GRAVEL), ease(g, g + 0.7, T), YEL, 6, 30, 0.8)
    ink.behind(men(cam))
    ink.text("gravel", *M(cam, [(600, 382)])[0], 118, YEL, ease(g + 0.1, g + 0.5, T))
    captions(T)
    note(T, q + 1.2, "Real photograph, moving water added. Italy, 1961 to 1963")
    return ink.onto(f)


def v_drop(T, a, b, i):
    d, h = w("v1", "dropped") - 0.1, w("v1", "how") - 0.1
    cam = path(T, [(a, 930, 722, 780), (b, 945, 740, 660)])
    hits = [d, w("v1", "again") - 0.1, w("v1", "again", 1) - 0.1]
    f = pool(cam, i, T, amp=14, rings=[(948, 700, t + 0.45, 230, 1.7, 100, 74, 800) for t in hits])
    ink.clear(i)
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), 1, YEL, 11)
    ink.behind(men(cam))
    for t in hits:
        ink.arrow(*M(cam, [(838, 515), (985, 716)]), ease(t, t + 0.4, T), -0.16, YEL, 16, 56, 1 - ease(t + 0.75, t + 1.0, T))
    x, y = M(cam, [(1112, 960)])[0]
    ink.arrow((x, y + 110), (x, y - 190), ease(h, h + 0.4, T), 0, YEL, 15, 52)
    ink.text("how high?", 1030, y - 216, 100, YEL, ease(h + 0.2, h + 0.7, T), "marker", "r")
    captions(T)
    note(T, a - 1, "Real photograph, moving water added. Italy, 1961 to 1963")
    return ink.onto(f)


def v_safe(T, a, b, i):
    s = w("v2", "absolute") - 0.1
    cam = path(T, [(a, 945, 740, 660), (b, 760, 760, 420)])
    f = pool(cam, i, T, 1 - 0.5 * ease(a, a + 0.5, T))
    ink.clear(i)
    t = ("“absolute", "safety”")
    c = int(clamp((T - s) / 0.8) * 16)
    ink.text(t[0][:c], 130, 760, 176, WHT, 1, "type")
    ink.text(t[1][: max(0, c - 9)], 300, 960, 176, WHT, 1, "type")
    captions(T, skip=("Absolute", "safety"))
    return ink.onto(f)


def v_chart(T, a, b, i):
    f = board(T, i, 0.30)
    ink.clear(i)
    ink.line([(140, 1160), (1010, 1160)], ease(a, a + 0.5, T), WHT, 8, seed=1)
    ink.line([(150, 1172), (150, 330)], ease(a + 0.1, a + 0.6, T), WHT, 8, seed=2)
    y = PY(25)
    ink.line([(160, y), (1000, y)], ease(a + 0.5, a + 1.0, T), RED, 9, seed=9)
    ink.text("top of the dam", 1000, y - 26, 62, RED, ease(a + 0.7, a + 1.1, T), "marker", "r")
    for k in range(1, 5):
        ink.text(f"{k}", PX(60 * k), 1232, 64, DIM, ease(a + 0.3, a + 0.5, T), "hand", "m")
    ink.text("minutes to fall", 1000, 1300, 54, DIM, ease(a + 0.4, a + 0.9, T), "hand", "r")
    al = 1.0
    for (s, h), t, l in zip(((225, 10.4), (120, 17.0), (63, 20.6)), (w("v3", "four"), w("v3", "two"), w("v3", "one")), ("10 m", "17 m", "21 m")):
        k = out(t - 0.1, t + 0.3, T)
        x, yy = PX(s), PY(h * k)
        if k > 0:
            ink.line([(x, 1156), (x, yy)], 1, YEL, 20, seed=int(s))
            ink.ring(x, yy, 16, 16, 1, YEL, 13)
        ink.text(l, x, PY(h) - 46, 74, YEL, ease(t + 0.15, t + 0.35, T), "marker", "m")
    q = w("v4", "forget") - 0.1
    ink.hatch(rect(162, 420, PX(50) - 162, 730), ease(q, q + 0.7, T), RED, 7, 40, 0.85)
    e = ends("v4") + 0.15
    ink.text("?", (150 + PX(50)) / 2, 900, 300, WHT, ease(q + 0.2, q + 0.4, T), "marker", "m")
    if T >= e:
        n = 3 - int(T - e)
        u = (T - e) % 1
        ink.ring(580, 222, 118, 118, 1 - u, YEL, 17, tilt=0)
        ink.text(str(max(1, n)), 580, 284, 172, WHT, 1, "marker", "m")
        ink.text("comment your guess", 540, 1420, 84, YEL, ease(e, e + 0.5, T), "marker", "m")
    else:
        captions(T, 1420)
    return ink.onto(f)


VB = cv2.merge(
    [np.repeat((255 * (1 - 0.96 * np.clip((np.arange(H) - 1430) / 260.0, 0, 1) ** 1.1)).astype(np.uint8)[:, None], W, 1)] * 3
)  # the photograph ends here; let it fall into the dark


def v_falls(T, a, b, i):
    g = w("v5", "fell") - 0.25
    k = clamp((T - g) / (b - g))
    d = 1.12 * clamp(k / 0.62) ** 1.9
    r = np.random.default_rng(i // 2)
    sk = 7 * ease(0, 0.4, k) * (1 - 0.6 * ease(0.75, 1, k))
    mv = np.array([-165 * d, 14 * d])
    cam = (512 - 26 * ease(g, b, T) + r.normal(0, sk * 0.3), 748 + r.normal(0, sk * 0.3), 590 - 40 * ease(a, b, T))
    f = develop(SCAR.at(*cam), i, COOL, 0.92)
    ink.clear(i)
    h = g + 0.18 * (b - g)
    L = max(0.8, b - h)
    k1 = 1 - (1 - clamp((T - h) / (L * 0.8))) ** 2
    k2 = clamp((T - h - 0.32 * L) / (L * 0.55)) ** 1.4
    surge(
        T,
        cam,
        [(560, 560), (500, 640), (470, 720), (440, 812)],
        [(380, 545), (320, 640), (300, 720), (330, 800)],
        [(330, 470), (170, 560), (90, 650), (140, 770)],
        k1,
        200,
        0.8,
    )
    surge(
        T,
        cam,
        [(400, 800), (330, 806), (262, 816)],
        [(384, 850), (320, 854), (252, 864)],
        [(376, 1040), (322, 1060), (256, 1030)],
        k2,
        500,
        0.85,
        8,
        16,
    )
    f = ink.onto(f)
    c2 = (cam[0] - mv[0], cam[1] - mv[1], cam[2])
    m3 = cv2.merge([TOCM.at(*c2)] * 3)
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(m3), scale=1 / 255.0), cv2.multiply(develop(SL.at(*c2), i, COOL, 1.25), m3, scale=1 / 255.0))
    f = cv2.multiply(f, VB, scale=1 / 255.0)
    ink.clear(i)
    ink.line(M(cam, smooth(TOC + TOC[:1], 140) + mv), ease(a, a + 0.5, T), YEL, 12, 0.9)
    n = w("v5", "twenty") - 0.1
    ink.text("25 seconds", 540, 300, 150, WHT, ease(n, n + 0.5, T), "marker", "m")
    captions(T, 1420)
    note(T, a, "Real photograph, 1960. Slide and water drawn in by hand")
    return ink.onto(f)


def v_climb(T, a, b, i):
    c, h, o = w("v6", "climbed") - 0.1, w("v6", "two") - 0.1, w("v6", "over") - 0.3
    cam = path(T, [(a, 292, 440, 494), (o - 0.15, 300, 440, 486), (o + 0.6, 836, 540, 460), (b, 846, 560, 440)])
    f = pic("upstream", cam, i, dark=0.80)
    ink.clear(i)
    A1 = [(716, 618), (640, 596), (580, 545), (500, 480)]
    k1 = 1 - (1 - clamp((T - c + 0.15) / max(0.8, h - c + 0.6))) ** 2
    surge(T, cam, A1, [(400, 575), (330, 490), (340, 440), (420, 425)], TRIM, k1, 300, 0.8, 13)
    ink.line(M(cam, smooth(TRIM)), ease(h, h + 0.6, T), YEL, 14)
    ink.text("over 200 m", *M(cam, [(292, 268)])[0], 142, YEL, ease(h + 0.2, h + 0.6, T), "marker", "m")
    k2 = clamp((T - o) / 1.2) ** 1.5
    CR = [(612, 688), (680, 668), (760, 654), (900, 641), (1048, 652)]
    surge(
        T,
        cam,
        [(600, 640), (700, 622), (800, 616), (900, 612), (1040, 630)],
        CR,
        [(662, 930), (740, 945), (820, 950), (910, 945), (1010, 920)],
        k2,
        700,
        0.85,
        12,
        34,
    )
    streams(
        T,
        cam,
        CR,
        [(640, 760), (700, 760), (790, 770), (905, 765), (1030, 750)],
        [(662, 900), (740, 910), (820, 920), (910, 915), (1012, 890)],
        o + 0.25,
        max(1.0, b - o - 0.4),
        60,
        710,
        (4, 10),
        (0.5, 0.85),
        0.45,
        5,
        0.85,
    )
    captions(T)
    note(T, a, "Real photograph, US Army, 1963. Water and line drawn in by hand")
    return ink.onto(f)


VF = cv2.merge([np.repeat((255 * (1 - 0.60 * np.clip((np.arange(H) - 1050) / 500.0, 0, 1) ** 1.2)).astype(np.uint8)[:, None], W, 1)] * 3)


def v_people(T, a, b, i):
    k = ease(a, a + 0.7, T) * (1 - ease(b - 0.4, b, T))
    f = develop(P["tower"].at(548, 372, 408 - 26 * clamp((T - a) / (b - a))), i, WARM, 0.92 * k)
    f = cv2.multiply(f, VF, scale=1 / 255.0)
    ink.clear(i)
    ink.text("1,917 people", 540, 1340, 124, WHT, 1, "type", "m", ease(starts("n11") + 0.3, starts("n11") + 0.9, T) * (1 - ease(b - 0.4, b, T)))
    note(T, a + 0.3, "Real photograph. Pirago, below the dam, October 1963", 1500, b - 0.2)
    return ink.onto(f)


def v_end(T, a, b, i):
    t = w("v7", "it", 1) - 0.12
    if T < t:
        f = pic("dam63", path(T, [(a, 422, 560, 680), (t, 424, 500, 620)]), i)
        ink.clear(i)
        captions(T)
        note(T, a - 1, "Real photograph. After the wave, 1963")
        return ink.onto(f)
    x = w("v7", "failed") - 0.1
    f = pool(path(T, [(t, *WIDE), (x + 0.45, 930, 722, 760), (b, *START[:2], 214)]), i, T, amp=20)
    ink.clear(i)
    ink.text("failed", 540, 700, 230, RED, ease(x, x + 0.3, T), "marker", "m", 1 - ease(b - 0.5, b - 0.15, T))
    captions(T, skip=("failed",))
    ink.text("full story on the channel", 540, 1440, 70, YEL, ease(x + 0.3, x + 0.8, T), "marker", "m", 1 - ease(b - 0.3, b, T))
    return ink.onto(f)


SHOTS = [
    ("v0", 0.35, v_model),
    ("v1", 0.2, v_drop),
    ("v2", 0.15, v_safe),
    ("v3", 0.35, v_chart),
    ("v5", 0.12, v_falls),
    ("v6", 0.15, v_climb),
    ("n11", 0.45, v_people),
    ("v7", 0.35, v_end),
]
