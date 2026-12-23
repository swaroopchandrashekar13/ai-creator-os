"""The film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

Positions given as (x, y) lists are in the photograph's own pixels; M() turns them into screen positions."""

from pathlib import Path

from ...kit import *  # noqa: F403

PHOTOS = Path(__file__).parent / "photos"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen

P = {
    n: Photo(PHOTOS / f"{n}.jpg")
    for n in (
        "model",
        "lake63",
        "gorge",
        "aerial60",
        "upstream",
        "before",
        "after",
        "cake",
        "crest60",
        "erto",
        "tower",
        "dam63",
        "damclose",
        "behind",
    )
}
_b = cv2.GaussianBlur(cv2.resize(P["model"].m[0], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 9)
BD = Photo.__new__(Photo)
BD.m, BD.h, BD.w = [_b], 360, 640
ink = INK


def M(cam, pts):
    cx, cy, w = cam
    p = np.asarray(pts, float).reshape(-1, 2)
    return np.stack([(p[:, 0] - cx) * W / w + W / 2, (p[:, 1] - cy) * W / w + H / 2], 1)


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
    ink.text(s, 64, H - 54, 34, WHT, 1, "label", alpha=0.86 * al)


def pic(n, cam, i, tone=WARM, dark=1.0):
    return develop(P[n].at(*cam), i, tone, dark)


def near(cam):
    """The three men stand a little closer to us than the model does, so as the camera moves they shift against it. This is their camera."""
    cx, cy, w = cam
    r = (w / (w - 25)) / (1700 / 1675)
    ax, ay = 770, 1045
    s = (cx - 1250) * 25 / 1700
    return ax + (cx + s - ax) / r, ay + (cy - ay) / r, w / r


def men(cam):
    return MEN.at(*near(cam))


def pool(cam, i, T, dark=1.0, amp=15.0, rings=()):
    """The model at Nove, in two layers: the valley with moving water, and in front of it the men."""
    g = PLAIN.at(*cam)
    g = water(g, cam, POOL, T, -350, amp, rings) if amp else g
    m = men(cam)
    return develop(
        cv2.add(cv2.multiply(g, cv2.bitwise_not(m), scale=1 / 255.0), cv2.multiply(P["model"].at(*near(cam)), m, scale=1 / 255.0)), i, WARM, dark
    )


def lakeside(cam, i, T, tone=WARM, dark=1.0, amp=30.0, rings=()):
    return develop(water(P["lake63"].at(*cam), cam, LAKE, T, 470, amp, rings), i, tone, dark)


def surge(T, cam, A, B, C, k, seed, alpha=0.55, lobes=13, drops=26):
    """A body of water in ink: teal wash, a scalloped front that boils, a few drops thrown ahead of it. k is how far it has got from line A towards line C."""
    if k <= 0.02:
        return
    at = lambda L, u: np.stack([np.interp(u, np.linspace(0, 1, len(L)), [p[j] for p in L]) for j in (0, 1)], 1)
    r = np.random.default_rng(seed)
    u = np.linspace(0, 1, 90)[:, None]
    a, b, e = at(A, u[:, 0]), at(B, u[:, 0]), at(C, u[:, 0])
    m = 2 * b - (a + e) / 2
    ph = r.uniform(0, 6.3, 4)
    h = (
        np.clip(k * (0.86 + 0.09 * np.sin(5.1 * u + ph[0] + T * 1.1) + 0.06 * np.sin(11.7 * u + ph[1] - T * 1.9)), 0, 1.04)
        * np.sin(np.pi * np.clip(u * 1.0, 0.03, 0.97)) ** 0.22
    )
    go = lambda h: (1 - h) ** 2 * a + 2 * h * (1 - h) * m + h**2 * e
    d = go(h) - go(np.maximum(0, h - 0.05))
    d /= np.maximum(1e-6, np.hypot(d[:, :1], d[:, 1:]))
    F = M(cam, go(h)) + d * 20 * np.abs(np.sin(np.pi * lobes * u + ph[2] + ink.boil * 0.35))
    S = M(cam, a)
    G = M(cam, go(h * 0.80))
    v = (F - S).mean(0)
    an = math.atan2(v[1], v[0])
    ink.wash(np.concatenate([S, F[::-1]]), (112, 160, 184), alpha, T, an)
    ink.wash(np.concatenate([G, F[::-1]]), (238, 244, 246), 0.9, T * 1.4, an, 170, (420, 110), 0.12)
    ink.line(F, 1, WHT, 10, 0.97, 0.35, seed)
    for j in range(drops):
        i = r.integers(4, 86)
        t = (T * r.uniform(0.9, 1.5) + r.random()) % 1
        p = F[i] + d[i] * (14 + 110 * t) + np.array([r.normal(0, 16), 60 * t * t])
        ink.c.new_path()
        ink.c.arc(p[0], p[1], max(0.6, r.uniform(3, 8) * (1 - 0.6 * t)), 0, 6.29)
        ink.c.set_source_rgba(0.95, 0.97, 0.97, 0.9 * (1 - t))
        ink.c.fill()


def streams(T, cam, A, B, C, t0, span, n, seed, w=(4, 11), life=(0.9, 1.5), tail=0.4, jit=9.0, alpha=0.92):
    """Water drawn as many running pen strokes: each leaves line A, passes line B and dies out at line C. All in photograph coordinates."""
    r = np.random.default_rng(seed)
    at = lambda L, u: np.array([np.interp(u, np.linspace(0, 1, len(L)), [p[k] for p in L]) for k in (0, 1)])
    q = np.linspace(0, 1, 18)[:, None]
    for j in range(n):
        u, t1, l, ww, z = r.random(), t0 + r.random() * span, r.uniform(*life), r.uniform(*w), r.normal(0, jit, (3, 2))
        k = (T - t1) / l
        c = TEAL if j % 3 == 0 else WHT
        if 0 < k < 1 + tail:
            a, b, e = at(A, u) + z[0], at(B, u) + z[1], at(C, u) + z[2]
            m = 2 * b - (a + e) / 2
            h = 1 - (1 - min(1, k)) ** 1.7
            ink.line(
                M(cam, (1 - q) ** 2 * a + 2 * q * (1 - q) * m + q**2 * e),
                h + max(0, k - 1),
                c,
                ww,
                alpha * (1 - clamp((k - 0.9) / (tail + 0.1))),
                0.22,
                seed + j,
                tail,
            )


def board(T, i, dark=0.34):
    return develop(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 470), i, WARM, dark)


def black(i):
    f = np.zeros((H, W, 3), np.uint8)
    p, n = GRAIN[(i // 2 * 5) % 7]
    return cv2.add(f, cv2.convertScaleAbs(p, alpha=0.35))


def mix(a, b, k):
    return a if k <= 0 else b if k >= 1 else cv2.addWeighted(a, 1 - k, b, k, 0)


GRAVEL = [
    (530, 602),
    (640, 505),
    (735, 430),
    (800, 432),
    (930, 525),
    (972, 565),
    (958, 612),
    (980, 652),
    (905, 705),
    (885, 745),
    (892, 795),
    (866, 858),
    (760, 860),
    (640, 700),
]
MEN = cutout(
    (1440, 2560),
    [
        [
            (668, 572),
            (690, 566),
            (707, 580),
            (706, 610),
            (697, 628),
            (702, 640),
            (715, 625),
            (725, 632),
            (718, 655),
            (705, 682),
            (703, 722),
            (700, 860),
            (704, 940),
            (706, 970),
            (665, 965),
            (655, 945),
            (652, 830),
            (632, 722),
            (625, 640),
            (632, 615),
            (660, 600),
        ],
        [
            (705, 535),
            (722, 523),
            (745, 526),
            (757, 545),
            (757, 565),
            (780, 575),
            (795, 600),
            (797, 622),
            (775, 632),
            (772, 660),
            (770, 684),
            (735, 694),
            (705, 722),
            (700, 690),
            (716, 655),
            (722, 630),
            (722, 590),
            (714, 570),
        ],
        [
            (772, 628),
            (795, 616),
            (822, 621),
            (833, 640),
            (829, 668),
            (822, 680),
            (845, 700),
            (862, 745),
            (862, 768),
            (846, 782),
            (846, 820),
            (834, 840),
            (834, 930),
            (824, 1040),
            (826, 1052),
            (744, 1052),
            (746, 1000),
            (741, 870),
            (737, 810),
            (741, 790),
            (724, 786),
            (689, 769),
            (687, 745),
            (699, 715),
            (724, 690),
            (764, 675),
            (774, 660),
        ],
    ],
    soft=1.6,
)
POOL = cutout(
    (1440, 2560),
    [
        [
            (975, 542),
            (1090, 540),
            (1105, 556),
            (1150, 560),
            (1165, 590),
            (1200, 606),
            (1200, 640),
            (1192, 666),
            (1168, 702),
            (1124, 748),
            (1150, 778),
            (1200, 802),
            (1270, 828),
            (1368, 852),
            (1395, 892),
            (1440, 942),
            (1500, 962),
            (1620, 988),
            (1700, 1032),
            (1800, 1072),
            (1850, 1122),
            (1872, 1162),
            (1950, 1168),
            (2010, 1192),
            (2100, 1212),
            (2300, 1262),
            (2500, 1297),
            (2560, 1297),
            (2560, 1440),
            (1690, 1440),
            (1500, 1398),
            (1350, 1366),
            (1200, 1336),
            (1080, 1288),
            (1000, 1286),
            (900, 1298),
            (852, 1288),
            (842, 1250),
            (862, 1212),
            (852, 1160),
            (1040, 1186),
            (1150, 1180),
            (1172, 1150),
            (1120, 1118),
            (1082, 1094),
            (1002, 1068),
            (992, 1040),
            (960, 996),
            (964, 978),
            (908, 924),
            (892, 902),
            (872, 858),
            (896, 796),
            (888, 746),
            (908, 706),
            (984, 652),
            (962, 612),
            (976, 566),
        ]
    ],
    [[(836, 868), (880, 856), (952, 882), (1022, 912), (1044, 950), (1062, 986), (1046, 1000), (1000, 984), (930, 934), (880, 898)]],
)
LAKE = cutout(
    (1634, 2540),
    [
        [
            (205, 745),
            (330, 714),
            (440, 692),
            (392, 627),
            (600, 592),
            (640, 572),
            (812, 577),
            (818, 628),
            (1000, 642),
            (1100, 647),
            (1200, 668),
            (1300, 693),
            (1385, 742),
            (1440, 792),
            (1560, 852),
            (1600, 882),
            (1588, 918),
            (1480, 948),
            (1345, 992),
            (1250, 958),
            (1030, 1078),
            (1062, 1125),
            (940, 1195),
            (640, 1395),
            (612, 1320),
            (722, 1240),
            (736, 1180),
            (720, 1118),
            (650, 1028),
            (560, 958),
            (440, 888),
            (352, 838),
        ]
    ],
)
TEAL = (188, 218, 228)
# the valley without the men, filled in from around them: only a thin rim of it ever shows
_g0 = P["model"].m[0]
_k = cv2.dilate((MEN.m[0] > 40).astype(np.uint8), np.ones((15, 15), np.uint8))
_s = cv2.inpaint(
    cv2.resize(_g0, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA),
    cv2.resize(_k, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST),
    6,
    cv2.INPAINT_TELEA,
)
_n = cv2.resize(_s, (2560, 1440), interpolation=cv2.INTER_CUBIC)
_n = np.clip(_n + np.random.default_rng(8).normal(0, 7, _n.shape), 0, 255).astype(np.uint8)
PLAIN = Photo.__new__(Photo)
PLAIN.h, PLAIN.w = _g0.shape
PLAIN.m = [np.where(_k > 0, _n, _g0)]
while PLAIN.m[-1].shape[1] > 700:
    PLAIN.m.append(cv2.pyrDown(PLAIN.m[-1]))
TOC = [
    (520, 520),
    (585, 440),
    (700, 385),
    (820, 395),
    (930, 470),
    (975, 600),
    (960, 740),
    (800, 800),
    (620, 800),
    (500, 806),
    (438, 802),
    (480, 715),
    (432, 690),
    (452, 600),
]


def opening(T, a, b, i):
    q = word("c1", "it") - 0.05
    cam = path(T, [(a, 1036, 650, 384), (q, 1036, 650, 362), (q + 2.1, 1290, 722, 2460), (b, 1262, 716, 2330)])
    f = pool(cam, i, T, amp=20)
    ink.clear(i)
    g = word("c2", "gravel") - 0.25
    m = word("c2", "mountain") - 0.15
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), ease(m, m + 0.7, T), YEL, 9)
    ink.hatch(M(cam, GRAVEL), ease(g, g + 0.8, T), YEL, 5, 26, 0.8)
    ink.behind(men(cam))
    ink.text("gravel", *M(cam, [(470, 392)])[0], 82, YEL, ease(g + 0.1, g + 0.5, T))
    tag(T, q + 1.6, "Real photograph, moving water added. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def question(T, a, b, i):
    m, l, h = word("c3", "mountain") - 0.1, word("c3", "lake") - 0.1, word("c3", "how") - 0.1
    cam = path(T, [(a, 1262, 716, 2330), (b, 1090, 770, 1560)])
    f = pool(cam, i, T, amp=16, rings=[(948, 700, l + j * 0.55, 215, 1.75, 88 - 18 * j, 74, 900) for j in range(4)])
    ink.clear(i)
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), ease(m - 0.3, m + 0.2, T), YEL, 9)
    ink.behind(men(cam))
    ink.arrow(*M(cam, [(836, 520), (984, 716)]), ease(m, m + 0.6, T), -0.16, YEL, 13, 46)
    x, y = M(cam, [(1290, 1010)])[0]
    ink.arrow((x, y + 130), (x, y - 190), ease(h, h + 0.5, T), 0, YEL, 13, 44)
    ink.text("how high?", x + 46, y + 20, 104, YEL, ease(h + 0.3, h + 0.8, T))
    tag(T, a - 1, "Real photograph, moving water added. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def answer(T, a, b, i):
    n, s = word("c4b", "seven") - 0.1, word("c4c", "absolute") - 0.15
    cam = path(T, [(a, 1080, 800, 1150), (b, 1130, 860, 980)])
    f = pool(cam, i, T, 1 - 0.42 * ease(n - 0.5, n, T), 0)
    ink.clear(i)
    k = 1 - ease(s - 0.5, s, T)
    for j in range(3):
        t0 = a + 0.5 + j * 0.75
        ink.line(
            smooth([(500 + 40 * j, 560 + 105 * j), (820, 520 + 105 * j), (1180, 580 + 105 * j), (1500 - 30 * j, 530 + 105 * j)]),
            out(t0, t0 + 0.8, T),
            WHT,
            7,
            0.75 * k * (1 - ease(n - 0.3, n, T)),
        )
    ink.text("700 m", 960, 610, 250, YEL, ease(n, n + 0.45, T), "marker", "m", 1 - ease(s - 0.3, s, T))
    q = "“absolute safety”"
    c = int(clamp((T - s) / 0.9) * len(q))
    ink.text(q[:c], 470, 590, 128, WHT, 1, "type")
    return ink.onto(f)


def lake(T, a, b, i):
    n = word("c5", "exactly") - 0.3
    cam = path(T, [(a, 1000, 560, 1500), (b, 1060, 640, 1240)])
    f = lakeside(cam, i, T)
    ink.clear(i)
    ink.line(M(cam, smooth([(640, 560), (820, 640), (1100, 655), (1440, 745), (1690, 860)])), ease(n, n + 0.8, T), YEL, 11)
    ink.text("700 m", *M(cam, [(980, 800)])[0], 130, YEL, ease(n + 0.5, n + 0.9, T))
    tag(T, a, "Real photograph, moving water added. The lake, early 1960s")
    return ink.onto(f)


def town(T, a, b, i):
    c = word("c6", "after") - 0.12
    z = 1080 - 60 * clamp((T - a) / (b - a))
    ink.clear(i)
    if T < c:
        f = pic("before", (742, 590, z), i)
        tag(T, a - 1, "Real photograph. Longarone, 1960")
    else:
        f = pic("after", (702, 620, z), i)
        tag(T, a - 1, "Real photograph, US Army. Longarone, 1963")
        f = cv2.convertScaleAbs(f, alpha=1 + 0.5 * (1 - clamp((T - c) / 0.25)))
    return ink.onto(f)


CX, CY = (lambda s: 330 + s / 240 * 1330), (lambda h, m: 880 - h / m * 690)
TESTS = [(225, 10.4, "10 m"), (120, 17.0, "17 m"), (130, 13.2, ""), (118, 14.2, ""), (63, 20.6, "21 m"), (57, 27.0, "27 m")]


def axes(T, t0, m=32.0, al=1.0):
    ink.line([(318, 884), (1716, 884)], ease(t0, t0 + 0.8, T), WHT, 6, al, seed=1)
    ink.line([(326, 896), (326, 170)], ease(t0 + 0.2, t0 + 0.9, T), WHT, 6, al, seed=2)
    for k in range(1, 5):
        x = CX(60 * k)
        ink.line([(x, 878), (x, 898)], ease(t0 + 0.5 + 0.1 * k, t0 + 0.7 + 0.1 * k, T), WHT, 5, al, 0)
        ink.text(f"{k} min", x, 950, 46, DIM, ease(t0 + 0.5 + 0.1 * k, t0 + 0.8 + 0.1 * k, T), "hand", "m", al)


def stem(T, s, h, lab, t0, m=32.0, col=YEL, w=15.0, al=1.0):
    k = out(t0, t0 + 0.55, T)
    x, y = CX(s), CY(h * k, m)
    if k > 0:
        ink.line([(x, 880), (x, y)], 1, col, w, al, seed=int(s))
        ink.ring(x, y, 13, 13, 1, col, 10, alpha=al)
    side = {63: (34, 16, "l"), 57: (-34, 0, "r")}.get(s, (0, -36, "m"))  # the two one-minute tests stand close together, so their labels go outwards
    if lab:
        ink.text(lab, x + side[0], CY(h, m) + side[1], 66, col, ease(t0 + 0.3, t0 + 0.55, T), "marker", side[2], al)


def crest(T, t0, m=32.0, al=1.0):
    y = CY(25, m)
    ink.line([(338, y), (1700, y)], ease(t0, t0 + 0.8, T), RED, 8, al, seed=9)
    ink.text("top of the dam: 25 m", 1690, y - 24, 52, RED, ease(t0 + 0.4, t0 + 1.0, T), "marker", "r", al)


PICKS = (("A", "a deeper lake"), ("B", "the same again"), ("C", "a faster fall"))


def tease(T, a, b, i):
    n = word("c7", "hiding") - 0.1
    f = board(T, i)
    ink.clear(i)
    axes(T, a, al=0.8)
    for k, (s, h, _) in enumerate(TESTS[:5]):
        stem(T, s, h, "", a + 0.7 + k * 0.13, col=DIM, w=11, al=0.8)
    ink.text("?", CX(27), 760, 330, YEL, ease(n, n + 0.3, T), "marker", "m")
    return ink.onto(f)


def title(T, a, b, i):
    f = pool(path(T, [(a, 1250, 740, 1900), (b, 1330, 700, 1650)]), i, T, 0.62)
    ink.clear(i)
    k = 1 - ease(b - 0.35, b, T)
    ink.text("THE TEST THEY NEVER RAN", 960, 566, 148, WHT, ease(a + 0.15, a + 0.9, T), "big", "m", k)
    ink.line([(420, 628), (1500, 618)], ease(a + 0.8, a + 1.4, T), YEL, 11, k)
    ink.text("FATAL FLAWS", 960, 706, 46, DIM, 1, "label", "m", ease(a + 1.2, a + 1.7, T) * k)
    return ink.onto(f)


def gorge(T, a, b, i):
    g = word("a1", "deep") - 0.1
    cam = path(T, [(a, 640, 440, 1230), (b, 612, 360, 760)])
    f = pic("gorge", cam, i)
    ink.clear(i)
    ink.line(M(cam, smooth([(548, 250), (586, 300), (612, 380), (590, 440), (572, 462)])), ease(g, g + 0.5, T), YEL, 9)
    ink.line(M(cam, smooth([(668, 240), (640, 300), (618, 380), (604, 420), (596, 450)])), ease(g + 0.3, g + 0.8, T), YEL, 9)
    ink.text("the Vajont", *M(cam, [(690, 300)])[0], 96, YEL, ease(word("a1", "called") + 0.2, word("a1", "called") + 0.8, T))
    tag(T, a, "Real photograph. Before the dam, 1950s")
    return ink.onto(f)


def wall(T, a, b, i):
    n = word("a2", "two") - 0.1
    t = word("a2", "tallest") - 0.1
    cam = path(T, [(a, 1500, 1010, 900), (n + 1.2, 1560, 1130, 1150), (b, 1300, 860, 2300)])
    f = lakeside(cam, i, T)
    ink.clear(i)
    k = ease(t - 0.4, t, T)
    ink.text("262 m", 1180, 860, 210, YEL, ease(n, n + 0.6, T), "marker", "l", 1 - k)
    ink.text("tallest arch dam on Earth", 230, 540, 92, YEL, ease(t, t + 0.7, T))
    tag(T, a, "Real photograph. The Vajont dam, early 1960s")
    return ink.onto(f)


CAKE = cv2.cvtColor(cv2.imread(str(PHOTOS / "cake.jpg"), 0)[44:726, 52:1132], cv2.COLOR_GRAY2BGR)


def cake(T, a, b, i):
    """A small, soft snapshot: shown as a print lying on the board, so nobody has to believe it is sharper than it is."""
    c = word("a2b", "actual") - 0.2
    k = out(a, a + 0.45, T)
    z = 1.08 + 0.08 * clamp((T - a) / (b - a))
    th = -0.035 + 0.10 * (1 - k)
    cx, cy = 780 + 30 * (1 - k), 530 + 700 * (1 - k) ** 2
    h, w = CAKE.shape[:2]
    f = board(T, i, 0.42)

    def to(x, y):
        x, y = (x - w / 2) * z, (y - h / 2) * z
        return cx + x * math.cos(th) - y * math.sin(th), cy + x * math.sin(th) + y * math.cos(th)

    card = np.array([to(-26, -26), to(w + 26, -26), to(w + 26, h + 26), to(-26, h + 26)])
    sh = np.zeros((H // 4, W // 4), np.uint8)
    cv2.fillPoly(sh, [((card + 14) / 4).astype(np.int32)], 150)
    sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 6), (W, H))
    f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(sh)] * 3), scale=1 / 255.0)
    cv2.fillPoly(f, [card.astype(np.int32)], (214, 226, 232), cv2.LINE_AA)
    A = cv2.getAffineTransform(np.float32([(0, 0), (w, 0), (0, h)]), np.float32([to(0, 0), to(w, 0), to(0, h)]))
    g = cv2.applyColorMap(cv2.cvtColor(CAKE, cv2.COLOR_BGR2GRAY), WARM)
    cv2.warpAffine(g, A, (W, H), dst=f, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    p, n = GRAIN[(i // 2 * 5) % 7]
    f = cv2.subtract(cv2.add(f, p), n)
    ink.clear(i)
    x, y = to(588, 432)
    ink.ring(x, y, 104 * z, 88 * z, ease(c, c + 0.6, T), YEL, 12)
    ink.arrow((1500, 620), (x + 116 * z, y), ease(c + 0.4, c + 0.9, T), 0.06, YEL, 11, 38)
    ink.text("the dam", 1480, 590, 104, YEL, ease(c + 0.7, c + 1.1, T))
    ink.text("Real photograph, 1960", 64, H - 54, 34, WHT, 1, "label", alpha=0.86 * k)
    return ink.onto(f)


def proud(T, a, b, i):
    h = word("a3", "hold") - 0.1
    f = pic("crest60", path(T, [(a, 700, 560, 1180), (b, 560, 590, 860)]), i)
    ink.clear(i)
    ink.text("remember this", 1090, 480, 100, YEL, ease(h, h + 0.7, T))
    ink.arrow((1110, 500), (690, 640), ease(h + 0.5, h + 1.1, T), 0.18, YEL, 12, 44)
    tag(T, a, "Real photograph. People walking the crest, 1960")
    return ink.onto(f)


def slope(T, a, b, i):
    m = word("a4", "mountain") - 0.2
    cam = path(T, [(a, 1300, 860, 2300), (b, 1760, 520, 1400)])
    f = lakeside(cam, i, T)
    ink.clear(i)
    ink.line(
        M(cam, smooth([(1500, 760), (1380, 560), (1500, 330), (1760, 200), (2100, 190), (2380, 420), (2400, 700), (2100, 830), (1800, 850)])),
        ease(m, m + 1.2, T),
        YEL,
        11,
    )
    ink.text("this one", *M(cam, [(1760, 560)])[0], 110, YEL, ease(m + 0.8, m + 1.2, T))
    tag(T, a - 1, "Real photograph. Monte Toc and the dam, early 1960s")
    return ink.onto(f)


CRACK = [(556, 452), (612, 402), (668, 424), (716, 374), (770, 398), (832, 384), (884, 440), (930, 492), (958, 566), (950, 640), (968, 720)]
AIR = (500, 600, 960)


def crack(T, a, b, i):
    c = word("a5", "crack") - 0.1
    k = word("a5", "two") - 0.1
    cam = path(T, [(a, 491, 650, 980), (b, 540, 600, 860)])
    f = pic("aerial60", cam, i)
    ink.clear(i)
    p = np.array(CRACK, float)
    q = np.repeat(p, 4, 0)[:-3] + np.random.default_rng(5).normal(0, 4.5, (len(p) * 4 - 3, 2))
    s = np.linspace(0, len(p) - 1, len(q))
    q = np.stack([np.interp(s, np.arange(len(p)), p[:, j]) for j in (0, 1)], 1) + np.random.default_rng(5).normal(0, 4.2, (len(q), 2))
    ink.line(M(cam, q), ease(c, c + 1.7, T), YEL, 9)
    ink.text("2 km crack", *M(cam, [(640, 530)])[0], 116, YEL, ease(k, k + 0.6, T))
    tag(T, a, "Real aerial photograph, 1960. Crack drawn in by hand, position approximate")
    return ink.onto(f)


def small(T, a, b, i):
    g = word("a6", "let") - 0.1
    s = word("a6", "straight") - 0.1
    w = starts("a7")
    cam = path(T, [(a, 1050, 560, 1500), (b, 1160, 620, 1180)])
    f = lakeside(cam, i, T, rings=[(1120, 655, s + 0.25 + j * 0.4, 330, 3.6, 105 - 22 * j, 84, 900) for j in range(4)])
    ink.clear(i)
    bl = [(1120, 470), (1210, 425), (1310, 450), (1340, 540), (1270, 600), (1160, 585)]
    k = clamp((T - g - 0.4) / max(0.4, s + 0.3 - g - 0.4)) ** 2
    d = np.array([-110, 135]) * k
    al = 1 - ease(s + 0.3, s + 0.8, T)
    ink.line(M(cam, smooth(bl + bl[:1]) + d), ease(g - 0.5, g, T), YEL, 10, al)
    ink.hatch(M(cam, np.array(bl) + d), ease(g - 0.2, g + 0.3, T), YEL, 5, 24, 0.8 * al)
    streams(
        T,
        cam,
        [(1040, 668), (1230, 690)],
        [(1000, 590), (1240, 600)],
        [(930, 700), (1290, 735)],
        s + 0.22,
        0.35,
        22,
        60,
        (4, 10),
        (0.6, 0.95),
        0.5,
        26,
    )
    ink.text("700,000 m³", 1160, 850, 108, YEL, ease(word("a6", "seven") - 0.1, word("a6", "seven") + 0.6, T))
    ink.text("the small one", 1160, 956, 92, WHT, ease(w + 0.3, w + 0.8, T))
    tag(T, a, "Real photograph, with our drawing on top. The slide was on 4 November 1960")
    return ink.onto(f)


def mass(T, a, b, i):
    n = word("a8", "two") - 0.15
    cam = path(T, [(a, 500, 630, 960), (b, 540, 630, 880)])
    f = pic("aerial60", cam, i, dark=0.85)
    ink.clear(i)
    ink.line(M(cam, smooth(TOC + TOC[:1], 140)), ease(a + 0.8, a + 2.6, T), YEL, 10)
    ink.hatch(M(cam, TOC), ease(n - 0.9, n + 0.6, T), YEL, 6, 44, 0.62)
    ink.text("200 million m³", *M(cam, [(520, 640)])[0], 128, WHT, ease(n, n + 0.7, T))
    tag(T, a, "Real aerial photograph, 1960, with our drawing on top")
    return ink.onto(f)


def rect(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], float)


def times300(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    ink.fill(rect(560, 836, 44, 44), WHT, 0.95 * ease(a + 0.1, a + 0.3, T))
    ink.text("the small one", 582, 950, 48, WHT, ease(a + 0.1, a + 0.5, T), "hand", "m")
    k = out(a + 0.5, a + 1.1, T)
    S = 744 * k
    ink.fill(rect(700, 880 - S, S, S), YEL, 0.20)
    if k > 0.02:
        ink.line(rect(700, 880 - S, S, S), 1, YEL, 10)
    ink.text("still waiting", 1072, 950, 48, YEL, ease(a + 0.8, a + 1.2, T), "hand", "m")
    return ink.onto(f)


AIRLAKE = [
    (372, 474),
    (470, 488),
    (545, 492),
    (520, 520),
    (512, 546),
    (520, 556),
    (470, 598),
    (442, 628),
    (444, 662),
    (430, 684),
    (478, 692),
    (497, 702),
    (474, 742),
    (440, 780),
    (420, 815),
    (290, 815),
    (318, 766),
    (322, 752),
    (290, 742),
    (262, 725),
    (252, 712),
    (300, 668),
    (345, 640),
    (400, 604),
    (430, 578),
    (430, 556),
    (408, 550),
    (398, 528),
    (380, 512),
    (348, 500),
    (352, 482),
]


def tennis(T, a, b, i):
    """The real valley, seen from the air, shrinks into a tray only a little longer than a tennis court. Its own lake is the lake in it."""
    m, c, l = word("m1", "miniature") - 0.1, word("m1", "tennis") - 0.3, word("m1", "lake") - 0.2
    k = ease(m - 0.55, m + 0.55, T)
    x, y = 960 - 951 / 2, 540 - 439 / 2
    w0, h0 = 1920 + (1160 - 1920) * k, 1080 + (480 - 1080) * k
    cam = (path(T, [(a, 512, 640, 900), (m + 0.5, 500, 610, 930)])[0], 625 - 15 * k, 930 * 1920 / w0)
    f = board(T, i)
    g = pic("aerial60", cam, i, dark=1 - 0.62 * ease(c - 0.1, c + 0.4, T))
    x0, y0 = 960 - w0 / 2, 540 - h0 / 2
    if k > 0:
        hole = np.zeros((H, W), np.uint8)
        cv2.rectangle(hole, (int(x0 * 16), int(y0 * 16)), (int((x0 + w0) * 16), int((y0 + h0) * 16)), 255, -1, cv2.LINE_AA, 4)
        hole = cv2.merge([hole] * 3)
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(hole), scale=1 / 255.0), cv2.multiply(g, hole, scale=1 / 255.0))
    else:
        f = g
    ink.clear(i)
    ink.fill(M(cam, smooth(AIRLAKE + AIRLAKE[:1], 160)), (120, 184, 208), 0.62 * ease(l, l + 0.5, T))
    ink.line(M(cam, smooth(AIRLAKE + AIRLAKE[:1], 160)), ease(l, l + 0.9, T), (170, 220, 234), 7)
    if k > 0:
        ink.line(rect(x0, y0, w0, h0), 1, YEL, 11, min(1, k * 4))
    ink.text("200 times smaller", 960, 236, 76, YEL, ease(m + 0.3, m + 0.9, T), "marker", "m")
    for q in (
        rect(x, y, 951, 439),
        rect(x, y + 55, 951, 329),
        [(960, y - 14), (960, y + 453)],
        [(960 - 256, y + 55), (960 - 256, y + 384)],
        [(960 + 256, y + 55), (960 + 256, y + 384)],
        [(960 - 256, 540), (960 + 256, 540)],
    ):
        ink.line(q, ease(c, c + 0.9, T), WHT, 5, 1 - 0.45 * ease(l, l + 0.4, T), 0)
    ink.text("a tennis court", 960, 850, 62, WHT, ease(c + 0.3, c + 0.9, T), "marker", "m")
    tag(T, a - 1, "Real aerial photograph, 1960, with our drawing on top")
    return ink.onto(f)


def photo2(T, a, b, i):
    f = pool(path(T, [(a, 1280, 720, 2540), (b, 1220, 730, 2200)]), i, T)
    f = cv2.convertScaleAbs(f, alpha=1 + 0.5 * (1 - clamp((T - a) / 0.22)))
    ink.clear(i)
    tag(T, a - 1, "Real photograph, moving water added. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def pebbles(T, a, b, i):
    g, p, n = word("m3", "round") - 0.1, word("m3", "pea") - 0.3, word("m3", "net") - 0.4
    cam = path(T, [(a, 1000, 720, 1700), (b, 800, 640, 860)])
    f = pool(cam, i, T)
    ink.clear(i)
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), ease(g, g + 0.8, T), YEL, 10)
    q = men(cam)
    net = np.zeros((H, W), np.uint8)
    cv2.fillPoly(net, [M(cam, GRAVEL).astype(np.int32)], 255)
    u, v = np.array([0.60, 0.80]), np.array([0.86, -0.51])
    c0 = np.array([770.0, 640.0])
    for j in range(-9, 10):
        o = c0 + v * j * 27
        ink.line(M(cam, [o - u * 330, o + u * 330]), ease(n + (j + 9) * 0.02, n + 0.5 + (j + 9) * 0.02, T), WHT, 4, 0.85, 0.2, j + 60)
    for j in range(-9, 10):
        o = c0 + u * j * 27
        ink.line(M(cam, [o - v * 330, o + v * 330]), ease(n + 0.2 + (j + 9) * 0.02, n + 0.7 + (j + 9) * 0.02, T), WHT, 4, 0.85, 0.2, j + 90)
    if T > n:
        ink.behind(cv2.bitwise_not(net))
        ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), 1, YEL, 10)
    ink.behind(q)
    ink.text("8 to 10 mm", 1860, 330, 104, YEL, ease(p, p + 0.6, T), "marker", "r")
    tag(T, a - 1, "Real photograph, with our drawing on top. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


_r = np.random.default_rng(11)
STONES = [
    (u, _r.uniform(6, 78 * math.sin(math.pi * min(1, u * 1.15 + 0.12)) + 14), _r.uniform(9, 17), _r.uniform(0.75, 1.2))
    for u in np.sort(_r.uniform(0, 1, 120))
]


def section(T, a, rel, dur, amp, bank=False):
    """A cut through the valley, drawn by hand: stones on the slope, the lake, and whatever stands on the far side. 25 m is 90 pixels."""
    A0, d = np.array([250.0, 230.0]), np.array([0.696, 0.718])
    n = np.array([d[1], -d[0]])
    on = ease(a, a + 0.7, T)
    k = ease(rel, rel + dur, T)
    c = ink.c
    y0 = 520.0
    t = T - rel - 0.30 * dur
    v = 640.0
    xe = 1548.0 if not bank else 1330.0
    hit = (xe - 600) / v
    g = ease(0, 0.45, t)
    xc = 600 + v * min(t, hit) - (v * 0.55 * max(0, t - hit) if not bank else 0)
    A = amp * g * (1 if t < hit else math.exp(-1.1 * (t - hit)))
    X = np.linspace(531, xe, 80)
    E = A * np.exp(-(((X - xc) / (150 + 0.12 * amp)) ** 2)) * (1 + 0.35 * np.clip((X - xe + 260) / 260, 0, 1)) + 2.2 * np.sin(X / 38 + T * 3) * on
    Y = y0 - E
    run = 0.0
    if bank:  # the water runs up the far slope and hangs there
        run = max(ease(hit - 0.10, hit + 0.9, t) * 330 * (1 - 0.62 * ease(hit + 1.5, hit + 3.6, t)), float(E[-1]))
        X, Y = X[:70], Y[:70]
        tip = np.array([1330 + 0.7297 * run, 520 - run])
        p0 = np.array([X[-1], Y[-1]])
        ct = np.array([1322.0, p0[1] - 0.16 * run])
        q = np.linspace(0, 1, 16)[1:, None]
        z = (1 - q) ** 2 * p0 + 2 * q * (1 - q) * ct + q**2 * tip
        X, Y = np.concatenate([X, z[:, 0]]), np.concatenate([Y, z[:, 1]])
    fl = [(X[i], Y[i]) for i in range(len(X))]
    ink.fill(np.array(fl + ([(1540, 900)] if not bank else [(1330, 520), (1130, 900)]) + [(900, 900), (531, 520)]), (96, 160, 186), 0.42 * on)
    ink.line(np.array(fl), on, (168, 216, 230), 9, 1, 0.3, 31)
    ink.line([A0 - d * 60, A0 + d * 930], on, WHT, 11, seed=21)
    ink.line([(898, 900), (1130 if bank else 1520, 900)], on, WHT, 11, seed=22)
    for u, h, r, w in STONES:
        p = A0 + d * (12 + u * 395 + k * w * 385) + n * h * (1 - 0.45 * k)
        if on > u * 0.9:
            c.new_path()
            c.arc(p[0], p[1], r, 0, 6.29)
            c.set_source_rgba(0.70, 0.67, 0.60, 1)
            c.fill_preserve()
            c.set_source_rgba(0.13, 0.12, 0.11, 0.9)
            c.set_line_width(2.6)
            c.stroke()
    if bank:
        ink.line([(1130, 900), (1330, 520), (1600, 150)], on, WHT, 11, seed=23)
    else:
        ink.fill(np.array([(1520, 900), (1538, 640), (1560, 430), (1602, 430), (1610, 640), (1628, 900)]), (190, 186, 176), 0.9 * on)
        ink.line([(1520, 900), (1538, 640), (1560, 430), (1602, 430), (1610, 640), (1628, 900)], on, WHT, 9, seed=24)
    return t - hit


def release(T, a, b, i):
    f = board(T, i, 0.30)
    ink.clear(i)
    w = word("m4", "measure") - 0.25
    h = section(T, a, word("m4", "slide") - 0.35, 2.6, 36)
    ink.text("gravel", 300, 170, 80, YEL, ease(a + 0.5, a + 0.9, T))
    ink.text("the lake", 1180, 760, 72, (168, 216, 230), ease(a + 0.6, a + 1.0, T), "marker", "m")
    ink.text("the dam", 1575, 992, 72, WHT, ease(a + 0.7, a + 1.1, T), "marker", "m")
    ink.arrow((1450, 380), (1450, 470), ease(w, w + 0.4, T), 0, YEL, 11, 32)
    ink.text("the wave", 1450, 350, 84, YEL, ease(w + 0.2, w + 0.7, T), "marker", "m")
    return ink.onto(f)


def pulled(T, a, b, i):
    p, s = word("m5", "pulled") - 0.15, word("m5", "speed") - 0.3
    cam = path(T, [(a, 960, 700, 1500), (b, 930, 700, 1180)])
    f = pool(cam, i, T, 1 - 0.30 * ease(p - 0.3, p + 0.3, T))
    ink.clear(i)
    ink.line(M(cam, smooth(GRAVEL + GRAVEL[:1])), 1, YEL, 9, 0.9)
    ink.behind(men(cam))
    for j, (u, v) in enumerate((((850, 500), (1010, 590)), ((880, 600), (1040, 706)), ((872, 700), (1000, 800)))):
        ink.arrow(*M(cam, [u, v]), ease(p + j * 0.15, p + 0.5 + j * 0.15, T), 0.1, WHT, 13, 44)
    ink.text("pulled down", *M(cam, [(1070, 720)])[0], 112, WHT, ease(p + 0.3, p + 0.9, T))
    ink.text("at a chosen speed", *M(cam, [(1070, 796)])[0], 78, YEL, ease(s, s + 0.7, T))
    tag(T, a - 1, "Real photograph, with our drawing on top")
    return ink.onto(f)


def dial(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    ink.ring(960, 520, 250, 250, ease(a, a + 0.7, T), WHT, 11)
    w = 0.5 + 0.42 * math.sin((T - a) * 2.6)
    u = -1.9 + 3.8 * w
    ink.line([(960, 520), (960 + 205 * math.sin(u), 520 - 205 * math.cos(u))], ease(a + 0.4, a + 0.6, T), YEL, 14)
    for k in range(9):
        v = -1.9 + 3.8 * k / 8
        ink.line(
            [(960 + 226 * math.sin(v), 520 - 226 * math.cos(v)), (960 + 248 * math.sin(v), 520 - 248 * math.cos(v))],
            ease(a + 0.3, a + 0.7, T),
            WHT,
            6,
            1,
            0,
        )
    ink.text("slow", 620, 860, 84, DIM, ease(a + 0.5, a + 0.8, T), "marker", "m")
    ink.text("fast", 1300, 860, 84, DIM, ease(a + 0.6, a + 0.9, T), "marker", "m")
    return ink.onto(f)


YOU = [
    (528, 664),
    (504, 680),
    (488, 702),
    (481, 758),
    (478, 808),
    (483, 846),
    (494, 852),
    (500, 842),
    (498, 920),
    (502, 990),
    (487, 1009),
    (529, 1013),
    (530, 984),
    (540, 862),
    (551, 984),
    (552, 1013),
    (594, 1009),
    (580, 990),
    (583, 920),
    (582, 842),
    (588, 852),
    (599, 846),
    (604, 808),
    (601, 758),
    (594, 702),
    (578, 680),
    (554, 664),
]


def turn(T, a, b, i):
    t = word("g1", "your") - 0.1
    cam = path(T, [(a, 860, 690, 1240), (b, 820, 670, 1090)])
    f = pool(cam, i, T, 0.86)
    ink.clear(i)
    ink.behind(men(cam))
    ink.text("your turn", 1110, 560, 132, YEL, ease(t, t + 0.55, T))
    tag(T, a - 1, "Real photograph, moving water added. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def results(T, a, i):
    """The engineers' own numbers, one line a test. Everything is tied to her words, so the chart can leave the screen and come back as it was."""
    f = board(T, i)
    ink.clear(i)
    q = starts("g2")
    h, l = word("g2", "height") - 0.1, word("g2", "along") - 0.1
    t1 = starts("g3")
    axes(T, a + 0.2)
    k = 1 - ease(t1 - 0.4, t1, T)
    if T < t1:  # how to read it, before any result
        x = CX(150)
        y = CY(15, 32)
        ink.line([(x, 880), (x, y)], ease(q, q + 0.5, T), YEL, 15, k)
        ink.ring(x, y, 13, 13, ease(q + 0.4, q + 0.6, T), YEL, 10, alpha=k)
        ink.text("one test", x, y - 40, 66, YEL, ease(q + 0.3, q + 0.7, T), "marker", "m", k)
        ink.arrow((x + 60, 866), (x + 60, y + 6), ease(h, h + 0.6, T), 0, WHT, 9, 32, k)
        ink.text("the wave", x + 92, 690, 72, WHT, ease(h + 0.2, h + 0.7, T), alpha=k)
        ink.text("at the dam", x + 92, 762, 72, WHT, ease(h + 0.5, h + 1.0, T), alpha=k)
    ink.arrow((372, 994), (1650, 994), ease(l, l + 0.9, T), 0, DIM, 7, 28, 0.8)
    ink.text("how long the slide took", 1016, 1054, 56, WHT if T < t1 else DIM, ease(l + 0.3, l + 1.0, T), "hand", "m")
    ink.text("Real test results. Lake at 700 m, one half of the slope at a time", 1716, 128, 38, DIM, ease(a + 0.6, a + 1.0, T), "label", "r")
    d = 1 - 0.42 * ease(starts("g8"), starts("g8") + 0.4, T)  # the results step back once there is something to choose
    stem(T, *TESTS[0], word("g3", "ten") - 0.5, al=d)
    stem(T, *TESTS[1], word("g4", "seventeen") - 0.4, al=d)
    stem(T, *TESTS[2], word("g4", "seventeen") - 0.1, w=9, col=DIM, al=d)
    stem(T, *TESTS[3], word("g4", "seventeen") + 0.05, w=9, col=DIM, al=d)
    stem(T, *TESTS[4], word("g5", "twenty") - 0.4, al=d)
    crest(T, word("g6", "top") - 0.3, al=d)
    o = word("g6", "only") - 0.1
    stem(T, *TESTS[5], o, col=WHT, al=d)
    ink.text("two slides, one after the other", CX(57) + 40, CY(27, 32) - 14, 44, WHT, ease(o + 0.4, o + 1.0, T), "hand", alpha=d)
    m = word("g7", "missing") - 0.1
    g = starts("g8")
    z = 0.5 + 0.5 * math.sin((T - m) * 5)
    ink.text("?", 1290, 760, 330, YEL, ease(m, m + 0.3, T), "marker", "m", (0.8 + 0.2 * z) * (1 - ease(g - 0.35, g, T)))
    for j, (c, t) in enumerate(PICKS):
        t0 = g + 0.05 + 0.32 * j
        y = 452 + 88 * j
        ink.text(c, 1110, y, 66, YEL, ease(t0, t0 + 0.15, T))
        ink.text(t, 1172, y, 47, WHT, ease(t0 + 0.1, t0 + 0.45, T))
    t0 = ends("g8") + 0.25
    if t0 <= T < t0 + 5.05:
        n = 5 - int(T - t0)
        u = (T - t0) % 1
        ink.ring(1290, 770, 76, 76, 1 - u, YEL, 12, tilt=0)
        ink.text(str(max(1, n)), 1290, 806, 104, WHT, 1, "marker", "m")
    v = starts("g9")
    ink.text("comment", 1300, 750, 74, YEL, ease(v + 0.3, v + 0.8, T), "marker", "m")
    ink.text("A, B or C", 1300, 838, 84, YEL, ease(v + 0.6, v + 1.1, T), "marker", "m")
    return ink.onto(f)


def guess(T, a, b, i):
    return results(T, a, i)


def stand(T, a, b, i):
    """The viewer joins them: an outline, drawn on the same ledge, at the size a person would be there."""
    s = word("g7b", "standing") - 0.25
    cam = path(T, [(a, 900, 790, 1560), (b, 700, 800, 1120)])
    f = pool(cam, i, T)
    ink.clear(i)
    p = M(cam, smooth(YOU + YOU[:1], 200))
    ink.behind(men(cam))
    z = W / cam[2]
    ink.fill(p, YEL, 0.20 * ease(s + 0.6, s + 1.1, T))
    ink.line(p, ease(s, s + 1.0, T), YEL, 10)
    x, y = M(cam, [(541, 631)])[0]
    ink.ring(x, y, 25 * z, 31 * z, ease(s + 0.7, s + 1.1, T), YEL, 10, tilt=0)
    x, y = M(cam, [(541, 582)])[0]
    ink.text("you", x, y, 104, YEL, ease(s + 1.0, s + 1.3, T), "marker", "m")
    tag(T, a - 1, "Real photograph, with our drawing on top. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def options(T, a, b, i):
    return results(T, a - 60, i)


def gauge(T, lvl, t0, x=1560):
    y = lambda m: 830 - (m - 690) * 23
    ink.line([(x, y(688)), (x, y(713))], ease(t0, t0 + 0.6, T), WHT, 8)
    for m in (690, 700, 710):
        ink.line([(x - 18, y(m)), (x + 18, y(m))], ease(t0 + 0.2, t0 + 0.5, T), WHT, 7, 1, 0)
        ink.text(f"{m} m", x + 46, y(m) + 20, 58, YEL if m == 700 else WHT, ease(t0 + 0.3, t0 + 0.6, T))
    ink.line([(x - 250, y(700)), (x + 10, y(700))], ease(t0 + 0.4, t0 + 0.9, T), YEL, 9)
    ink.text("“safe”", x - 250, y(700) + 66, 60, YEL, ease(t0 + 0.6, t0 + 1.0, T))
    ink.fill(rect(x - 70, y(lvl), 44, max(1, y(688) - y(lvl))), (120, 190, 215), 0.8 * ease(t0 + 0.3, t0 + 0.7, T))
    ink.arrow((x - 170, y(lvl)), (x - 84, y(lvl)), ease(t0 + 0.4, t0 + 0.7, T), 0, WHT, 9, 28)


def rising(T, a, b, i):
    r, t = word("d2", "rise") - 0.2, word("d2", "past") - 0.2
    z = word("d2", "all")
    s = starts("d3")
    lv = 694 + 5 * ease(r, t, T) + 4 * ease(t, z, T) + 7 * ease(z, z + 1.6, T)
    cam = path(T, [(a, 1120, 640, 1750), (b, 1240, 600, 1500)])
    f = lakeside(cam, i, T)
    ink.clear(i)
    gauge(T, lv, starts("d2"))
    for j, (x, y) in enumerate(((1190, 380), (1330, 430), (1470, 480))):
        k = 0.5 + 0.5 * ((T * 1.6 + j * 0.3) % 1)
        ink.arrow(*M(cam, [(x, y), (x - 130 * k, y + 135 * k)]), ease(s + 0.1 * j, s + 0.5 + 0.1 * j, T), 0.05, YEL, 13, 42)
    tag(T, a, "Real photograph, with our drawing on top")
    return ink.onto(f)


def merlin(T, a, b, i):
    j, c, w = word("d4", "teena") - 0.1, word("d4b", "court") - 0.3, word("d4c", "won") - 0.2
    cam = path(T, [(a, 700, 400, 1180), (b, 820, 380, 900)])
    f = pic("erto", cam, i, dark=0.72)
    ink.clear(i)
    ink.text("Tina Merlin", 150, 330, 150, WHT, ease(j, j + 0.6, T))
    ink.text("journalist", 156, 410, 70, DIM, ease(j + 0.4, j + 0.8, T), "hand")
    ink.text("taken to court", 150, 570, 96, WHT, ease(c, c + 0.5, T))
    ink.line([(140, 545), (720, 530)], ease(w, w + 0.35, T), RED, 13)
    ink.text("she won", 150, 700, 128, YEL, ease(w + 0.15, w + 0.6, T))
    tag(T, a, "Real photograph. The village of Erto, above the lake")
    return ink.onto(f)


def ruler(T, a, b, i):
    n = word("d5", "twenty") - 0.2
    r = word("d5", "ruler") - 0.6
    f = pic("lake63", path(T, [(a, 1800, 520, 1200), (b, 1860, 480, 1050)]), i, dark=0.62)
    ink.clear(i)
    x0, y0, u = 330, 640, 60
    ink.fill(rect(x0 - 30, y0, u * 20 + 60, 150), (232, 214, 170), 0.93 * ease(a + 0.2, a + 0.6, T))
    al = ease(a + 0.3, a + 0.7, T)
    for k in range(21):
        ink.line([(x0 + k * u, y0 + 4), (x0 + k * u, y0 + (56 if k % 5 == 0 else 34))], 1, (70, 58, 40), 4, al, 0)
        (ink.text(str(k), x0 + k * u, y0 + 118, 46, (70, 58, 40), 1, "label", "m", al, 0) if k % 5 == 0 else None)
    k = ease(n - 0.8, n + 1.2, T)
    ink.line([(x0, y0 - 40), (x0 + 1 + u * 20 * k, y0 - 40)], 1 if k > 0.01 else 0, YEL, 16)
    ink.arrow((x0 + u * 20 * k, y0 - 150), (x0 + u * 20 * k, y0 - 62), ease(n - 0.9, n - 0.6, T), 0, YEL, 12, 36)
    ink.text("one day", x0 + u * 20 * k, y0 - 178, 84, YEL, ease(n - 0.5, n, T), "marker", "m" if k < 0.8 else "r")
    tag(T, a, "Real photograph, darkened. Ruler drawn in by hand")
    return ink.onto(f)


def lowering(T, a, b, i):
    d = word("d6", "back") - 0.2
    s = starts("d7")
    lv = 710 - 10 * ease(d, s, T)
    cam = path(T, [(a, 1240, 600, 1500), (b, 1180, 640, 1300)])
    f = lakeside(cam, i, T)
    ink.clear(i)
    gauge(T, lv, a - 2)
    ink.ring(1560 + 130, 830 - 230 + 0, 130, 56, ease(s, s + 0.7, T), YEL, 10)
    tag(T, a - 1, "Real photograph, with our drawing on top")
    return ink.onto(f)


def night(T, a, b, i):
    f = lakeside(path(T, [(a, 1180, 640, 1300), (b, 1240, 600, 1160)]), i, T, COOL, 0.34 * ease(a - 0.4, a + 0.6, T) + 0.06, 34)
    ink.clear(i)
    s = "9 October 1963. 22:39"
    c = int(clamp((T - a - 0.3) / 1.5) * len(s))
    ink.text(s[:c], 150, 900, 76, WHT, 1, "type")
    tag(T, a + 0.5, "Real photograph, darkened")
    return ink.onto(f)


SL = P["aerial60"]
TOCM = cutout((SL.h, SL.w), [TOC], soft=3.0)
_bk = cv2.convertScaleAbs(
    cv2.GaussianBlur(cv2.warpAffine(SL.m[0], np.float32([[1, 0, -30], [0, 1, -60]]), (SL.w, SL.h), borderMode=cv2.BORDER_REFLECT), (0, 0), 1.6),
    alpha=0.45,
)
SCAR = Photo.__new__(Photo)
SCAR.h, SCAR.w = SL.h, SL.w
SCAR.m = [cv2.add(cv2.multiply(SL.m[0], cv2.bitwise_not(TOCM.m[0]), scale=1 / 255.0), cv2.multiply(_bk, TOCM.m[0], scale=1 / 255.0))]


def falls(T, a, b, i):
    """The real 1960 photograph with the slope cut out and let go: the lake is drawn first, so the falling rock covers it as it comes."""
    g = word("n2", "went") - 0.15
    k = clamp((T - g) / (b - g))
    d = 1.12 * clamp(k / 0.72) ** 1.9
    r = np.random.default_rng(i // 2)
    sk = 8 * ease(0, 0.4, k) * (1 - 0.6 * ease(0.75, 1, k))
    mv = np.array([-165 * d, 14 * d])
    cam = (470 - 30 * ease(g, b, T) + r.normal(0, sk * 0.3), 640 + 84 * ease(g, b, T) + r.normal(0, sk * 0.3), 950 - 130 * ease(a, b, T))
    f = develop(SCAR.at(*cam), i, COOL, 0.92)
    ink.clear(i)
    h = g + 0.20 * (b - g)
    L = max(0.8, b - h)
    k1 = 1 - (1 - clamp((T - h) / (L * 0.9))) ** 2
    k2 = clamp((T - h - 0.34 * L) / (L * 0.6)) ** 1.4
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
    m = TOCM.at(*c2)
    m3 = cv2.merge([m] * 3)
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(m3), scale=1 / 255.0), cv2.multiply(develop(SL.at(*c2), i, COOL, 1.25), m3, scale=1 / 255.0))
    ink.clear(i)
    ink.line(M(cam, smooth(TOC + TOC[:1], 140) + mv), ease(a + 0.2, a + 0.9, T), YEL, 9, 0.9)
    for j in range(9):
        o = np.array([760 - 14 * j, 420 + 42 * j]) + mv
        z = 40 + 80 * d
        ink.line(M(cam, [o + (z * 0.55 + 24, -z * 0.22 - 9), o + (24, -9)]), ease(0.12, 0.3, k), WHT, 7, 0.75, 0.2, j)
    ink.text("270 million m³", 1850, 930, 122, WHT, ease(word("n2", "two") - 0.1, word("n2", "two") + 0.7, T), "marker", "r")
    ink.text("Real photograph, 1960. Slide and water drawn in by hand", 64, H - 54, 34, WHT, 1, "label", alpha=0.86)
    f = ink.onto(f)
    return mix(f, np.full_like(f, 235), 0.55 * ease(0.92, 1.0, k))


def watch(T, a, b, i):
    n = word("n4", "twenty") - 0.15
    f = black(i)
    ink.clear(i)
    ink.ring(960, 500, 270, 270, ease(a + 0.15, a + 0.9, T), WHT, 11)
    k = ease(n - 0.1, n + 0.8, T)
    u = 2 * math.pi * 25 / 60 * k
    for q in range(12):
        v = 2 * math.pi * q / 12
        ink.line(
            [(960 + 236 * math.sin(v), 500 - 236 * math.cos(v)), (960 + 262 * math.sin(v), 500 - 262 * math.cos(v))],
            ease(a + 0.5, a + 0.9, T),
            WHT,
            7,
            1,
            0,
        )
    if k > 0.01:
        v = np.linspace(0, u, 40)
        ink.fill(np.concatenate([[(960, 500)], np.stack([960 + 228 * np.sin(v), 500 - 228 * np.cos(v)], 1)]), RED, 0.32)
    ink.line([(960, 500), (960 + 225 * math.sin(u), 500 - 225 * math.cos(u))], ease(a + 0.6, a + 0.9, T), RED, 14)
    ink.text("?", 960, 940, 130, WHT, ease(a + 0.8, a + 1.1, T), "marker", "m", 1 - ease(n - 0.2, n, T))
    ink.text("25 seconds", 960, 940, 150, RED, ease(n + 0.3, n + 0.9, T), "marker", "m")
    return ink.onto(f)


ROCK = np.array([(-150, 40), (-120, -50), (-40, -100), (0, -108), (60, -96), (130, -40), (150, 30), (110, 80), (0, 92), (-100, 86)], float)


def missing(T, a, b, i):
    """The empty part of the chart, then the two halves they had always dropped one by one, then what really happened."""
    f = board(T, i)
    ink.clear(i)
    z = word("n6", "found") - 0.3
    m = 32 + 113 * ease(z - 0.1, z + 0.9, T)
    q = 1 - ease(z - 0.5, z, T)
    axes(T, a - 2, m)
    qd = 1 - 0.85 * ease(word("n5", "pieces") - 0.3, word("n5", "pieces") + 0.1, T) * q
    [stem(T, s, h, l if m < 34 else "", a - 2, m, DIM if l == "" else YEL, 9 if l == "" else 15, 1 if s == 63 else qd) for s, h, l in TESTS[:5]]
    stem(T, TESTS[5][0], TESTS[5][1], "", a - 2, m, WHT)
    crest(T, a - 2, m, 1 - 0.75 * (1 - qd))
    r = word("n5", "missing") - 0.1
    x0, x1 = CX(3), CX(50)
    ink.hatch(rect(x0, 200, x1 - x0, 676), ease(r, r + 1.0, T), RED, 5, 34, 0.75 * q)
    ink.text("never tested", x0 + 14, 168, 82, RED, ease(r + 0.5, r + 1.1, T), alpha=q)
    w = word("n5", "full") - 0.3
    ink.ring(CX(60), 934, 92, 40, ease(w, w + 0.6, T), YEL, 9, tilt=0)
    ink.text("fastest", CX(60) + 104, 1030, 56, YEL, ease(w + 0.3, w + 0.7, T))
    p, o, v, t = word("n5", "pieces") - 0.3, word("n5", "one") - 0.1, word("n5", "other") - 0.2, word("n5b", "whole") - 0.2
    al = ease(p, p + 0.4, T) * q
    cx, cy = 1270.0, 560.0
    go = ease(t + 0.5, t + 0.85, T)
    for sgn, st, lab in ((-1, o, "one half"), (1, v, "the other")):
        h = 1.3 * ROCK[ROCK[:, 0] * sgn >= 0]
        h = h[np.argsort(np.arctan2(h[:, 1] - h[:, 1].mean(), h[:, 0] - h[:, 0].mean()))]
        dy = 130 * ease(st, st + 0.9, T) * (1 - ease(t - 0.3, t + 0.2, T)) + 190 * go**2
        dx = sgn * 22 * (1 - ease(t - 0.3, t + 0.2, T))
        pts = h + (cx + dx, cy + dy)
        pts = np.concatenate([pts, pts[:1]])
        ink.fill(pts, (150, 145, 132), 0.55 * al)
        ink.line(pts, 1, WHT, 8, al, seed=70 + sgn)
        ink.text(
            lab, cx + dx + sgn * 222, cy + 14 + dy, 64, WHT, ease(st, st + 0.5, T), "marker", "l" if sgn > 0 else "r", al * (1 - ease(t - 0.3, t, T))
        )
    ink.text("all of it, at once", cx, 396, 84, YEL, ease(t, t + 0.7, T), "marker", "m", q)
    k = out(z, z + 1.0, T)
    ink.text("25 s", CX(25), 1030, 66, RED, ease(z, z + 0.4, T), "marker", "m")
    if k > 0:
        h = 125 * k
        ink.line([(CX(25), 880), (CX(25), CY(h, m))], 1, RED, 19)
        ink.ring(CX(25), CY(h, m), 15, 15, 1, RED, 11)
        ink.text("about 125 m", CX(25) + 60, CY(125, 145) + 34, 124, RED, ease(z + 0.7, z + 1.3, T))
        ink.text("the real slide, from a later computer model", CX(25) + 66, CY(125, 145) + 98, 48, WHT, ease(z + 1.2, z + 1.9, T), "hand")
    return ink.onto(f)


TRIM = [(46, 292), (110, 300), (200, 312), (300, 334), (394, 370)]


def climbs(T, a, b, i):
    """The valley as the army photographed it, with the water drawn back in. The line follows the edge where the trees stop."""
    c, h, o = word("n7", "climbed") - 0.1, word("n7", "two") - 0.1, word("n7", "over") - 0.25
    cam = path(T, [(a, 648, 440, 1230), (o - 0.3, 566, 430, 1050), (o + 0.8, 760, 602, 900), (b, 772, 612, 850)])
    f = pic("upstream", cam, i, dark=0.80)
    ink.clear(i)
    k1 = (1 - (1 - clamp((T - c) / max(0.9, h - c + 0.7))) ** 2) * (1 - 0.45 * ease(o, o + 1.2, T))
    A1 = [(716, 618), (640, 596), (580, 545), (500, 480)]
    surge(T, cam, A1, [(400, 575), (330, 490), (340, 440), (420, 425)], TRIM, k1, 300, 0.8, 15)
    ink.line(M(cam, smooth(TRIM)), ease(h, h + 0.8, T), YEL, 11, 1 - ease(o, o + 0.5, T))
    ink.arrow(*M(cam, [(486, 590), (486, 356)]), ease(h + 0.1, h + 0.7, T), 0, YEL, 13, 44, 1 - ease(o, o + 0.5, T))
    ink.text("over 200 m", *M(cam, [(506, 430)])[0], 120, YEL, ease(h + 0.3, h + 0.9, T), alpha=1 - ease(o, o + 0.5, T))
    k2 = clamp((T - o) / 1.3) ** 1.5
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
        14,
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
        70,
        710,
        (3, 8),
        (0.5, 0.85),
        0.45,
        5,
        0.85,
    )
    tag(T, a, "Real photograph, US Army, 1963. Water and line drawn in by hand")
    return ink.onto(f)


def box(x, y, w, col, al, line, lw):
    """A cube standing on the line, sketched: front, top and side."""
    d = np.array([0.30, -0.19]) * w
    A, B, C, E = [np.array(p, float) for p in ((x, y), (x + w, y), (x + w, y - w), (x, y - w))]
    dim = lambda f: tuple(c * f if f < 1 else c + (255 - c) * (f - 1) for c in col)
    ink.fill(np.array([A, B, C, E]), col, al)
    ink.fill(np.array([E, C, C + d, E + d]), dim(1.22), al * 0.92)
    ink.fill(np.array([B, B + d, C + d, C]), dim(0.62), al)
    if lw:
        [ink.line(np.array(q), 1, line, lw, seed=81 + j) for j, q in enumerate(((A, B, C, E, A), (E, E + d, C + d, C), (C + d, B + d, B)))]
    return A, B, C, E, d


def cubes(T, a, b, i):
    """Water over the dam, as cubes at one scale with the dam. The worst test is drawn at the larger of the two published figures, 210,000 cubic metres: 59 metres a side.
    That night, about 25 million: 292 metres a side, so the small cube goes into the big one about five times each way."""
    f = board(T, i, 0.28)
    ink.clear(i)
    y0, s = 930, 2.2
    x = 190
    z = s / 2.72
    ink.line(
        smooth([(x + p * z, y0 - h * s) for p, h in ((0, 262), (60, 120), (150, 0), (250, 0), (350, 120), (420, 262), (0, 262))], 120),
        ease(a, a + 0.9, T),
        DIM,
        8,
    )
    ink.text("the dam", x + 210 * z, y0 - 262 * s - 30, 56, DIM, ease(a + 0.4, a + 0.8, T), "marker", "m")
    q = word("n8", "this") + 0.5
    w = 59.4 * s
    k = ease(q, q + 0.2, T)
    if k > 0:
        box(660, y0, w, YEL, 0.92 * k, YEL, 0)
    ink.text("worst", 742, y0 - w - 118, 58, YEL, ease(q + 0.3, q + 0.6, T), "marker", "m")
    ink.text("test", 742, y0 - w - 58, 58, YEL, ease(q + 0.5, q + 0.8, T), "marker", "m")
    t = starts("n9") + 0.55
    k = clamp((T - t) / 0.32) ** 2
    W2 = 59.4 * 5 * s
    if T > t:
        A, B, C, E, d = box(1000, y0 - 1000 * (1 - k), W2, RED, 0.34, RED, 12)
        g = word("n9", "hundred") - 0.25
        for j in range(1, 5):  # five by five by five: the small cube, again and again
            u = j / 5
            al = 0.62 * (1 - 0.3 * ease(g + 1.4, g + 2.0, T))
            r = ease(g + 0.07 * j, g + 0.5 + 0.07 * j, T)
            [
                ink.line(np.array(p), r, WHT, 4, al, 0)
                for p in (
                    (A + (B - A) * u, E + (C - E) * u, E + (C - E) * u + d),
                    (A + (E - A) * u, B + (C - B) * u, B + (C - B) * u + d),
                    (E + d * u, C + d * u, B + d * u),
                )
            ]
        o = ease(g - 0.1, g + 0.15, T)
        ink.fill(np.array([A, A + (B - A) / 5, A + (B - A) / 5 + (E - A) / 5, A + (E - A) / 5]), YEL, 0.92 * o)
    ink.text("that night", 1000 + W2 / 2, y0 - W2 / 2 + 36, 112, WHT, ease(t + 0.5, t + 1.0, T), "marker", "m")
    ink.line([(120, y0 + 6), (1840, y0 + 6)], 1, WHT, 6, 0.7)
    f = ink.onto(f)
    d = 26 * math.exp(-max(0, T - t - 0.32) * 7) * math.sin((T - t) * 70) if T > t + 0.32 else 0
    return np.roll(f, int(d), 0) if abs(d) > 1 else f


def longarone(T, a, b, i):
    f = pic("before", (900, 580, 620 - 60 * clamp((T - a) / (b - a))), i, COOL, 0.46 * (1 - ease(b - 0.5, b, T)))
    ink.clear(i)
    tag(T, a, "Real photograph, darkened", b)
    ink.text("Longarone", 150, 900, 76, WHT, ease(word("n10", "called"), word("n10", "called") + 0.8, T), "type", alpha=1 - ease(b - 0.5, b, T))
    return ink.onto(f)


FOOT = cv2.merge([np.repeat((255 * (1 - 0.62 * np.clip((np.arange(H) - 640) / 330.0, 0, 1) ** 1.2)).astype(np.uint8)[:, None], W, 1)] * 3)


def people(T, a, b, i):
    k = ease(a + 0.1, a + 1.6, T) * (1 - ease(b - 1.1, b - 0.1, T))
    f = develop(P["tower"].at(630, 372, 1230 - 70 * clamp((T - a) / (b - a))), i, WARM, 0.92 * k)
    f = cv2.multiply(f, FOOT, scale=1 / 255.0)
    ink.clear(i)
    ink.text("1,917 people", 150, 920, 76, WHT, 1, "type", alpha=ease(starts("n11") + 0.4, starts("n11") + 1.2, T) * (1 - ease(b - 1.1, b - 0.2, T)))
    tag(T, a + 0.6, "Real photograph. Pirago, below the dam, October 1963", b - 0.6)
    return ink.onto(f)


def stands(T, a, b, i):
    f = pic("dam63", path(T, [(a, 422, 960, 800), (b, 424, 470, 760)]), i, dark=ease(a, a + 0.4, T))
    ink.clear(i)
    tag(T, a, "Real photograph. After the wave, 1963")
    return ink.onto(f)


def held(T, a, b, i):
    n = word("p2", "eight") - 0.1
    h = word("p2", "held") - 0.1
    f = pic("damclose", path(T, [(a, 640, 470, 1240), (b, 560, 380, 940)]), i)
    ink.clear(i)
    ink.text("8×", 1240, 640, 300, YEL, ease(n, n + 0.4, T))
    ink.text("the force it was built for", 1130, 730, 60, WHT, ease(n + 0.4, n + 1.1, T), "hand")
    tag(T, a - 1, "Real photograph. After the wave, 1963")
    return ink.onto(f)


def verdict(T, a, b, i):
    c = word("p3b", "it", 0)
    w = word("p3b", "test") - 0.55
    if T < w:
        f = pic("behind", path(T, [(a, 700, 480, 1230), (w, 760, 470, 900)]), i)
        ink.clear(i)
        d = word("p3b", "passed") - 0.1
        ink.text("passed", 1010, 330, 130, WHT, ease(d, d + 0.4, T))
        tag(T, a, "Real photograph. Behind the dam after the slide, 1963")
        return ink.onto(f)
    f = pool(path(T, [(w, 1240, 740, 1700), (b, 1240, 760, 1450)]), i, T)
    ink.clear(i)
    d = word("p3b", "failed") - 0.1
    ink.text("failed", 960, 860, 190, RED, ease(d, d + 0.4, T), "marker", "m")
    return ink.onto(f)


def again(T, a, b, i):
    r, c = word("p4", "right") - 0.1, word("p4", "climbed") - 0.5
    f = board(T, i, 0.30)
    ink.clear(i)
    section(T, a + 0.3, c - 1.1, 0.75, 150, True)
    ink.text("the right speed", 640, 170, 112, YEL, ease(r, r + 0.7, T))
    h = word("p4", "two") - 0.1
    ink.arrow((1640, 520), (1640, 196), ease(h, h + 0.5, T), 0, YEL, 12, 42)
    ink.text("over", 1668, 340, 72, YEL, ease(h + 0.1, h + 0.4, T))
    ink.text("200 m", 1668, 418, 72, YEL, ease(h + 0.2, h + 0.6, T))
    ink.text("University of Padua, 1968", 64, H - 54, 34, WHT, 1, "label", alpha=0.86 * ease(a + 0.5, a + 1.0, T))
    return ink.onto(f)


def choice(T, a, b, i):
    s = word("p5", "somebody") - 0.1
    cam = path(T, [(a, 900, 660, 1150), (b, 760, 780, 660)])
    f = pool(cam, i, T, 1 - 0.15 * ease(s, b, T))
    ink.clear(i)
    tag(T, a - 1, "Real photograph, moving water added. Nove, Italy, 1961 to 1963")
    return ink.onto(f)


def ask(T, a, b, i):
    q = starts("p7")
    f = pic("after", (702, 620, 1000 - 80 * clamp((T - a) / (b - a))), i, WARM, 0.55 - 0.25 * ease(q - 0.4, q, T))
    ink.clear(i)
    tag(T, a, "Real photograph, US Army, darkened. Longarone, 1963")
    ink.text("What didn’t you try?", 960, 590, 176, WHT, ease(q - 0.05, q + 0.8, T), "marker", "m")
    return ink.onto(f)


def ending(T, a, b, i):
    f = board(T, i, 0.26)
    ink.clear(i)
    n = starts("p9")
    ink.text("What did you guess?", 150, 250, 118, YEL, ease(a + 0.1, a + 0.8, T), alpha=1 - ease(n - 0.3, n, T))
    t = word("p9", "sagged") - 0.1
    for j, (c, x) in enumerate(PICKS):
        t0 = a + 0.7 + 0.25 * j
        ink.text(c, 156, 410 + 110 * j, 88, YEL, ease(t0, t0 + 0.15, T), alpha=1 - ease(n - 0.3, n, T))
        ink.text(x, 250, 410 + 110 * j, 66, WHT, ease(t0 + 0.1, t0 + 0.45, T), alpha=1 - ease(n - 0.3, n, T))
    u = lambda k: smooth([(170, 420), (400, 420 + 40 * k), (560, 420 + 60 * k), (720, 420 + 40 * k), (950, 420)])
    o = word("p9", "twice") - 0.1
    if T > n - 0.1:
        k0, k1 = ease(t, t + 0.7, T), ease(o, o + 0.8, T)
        ink.line(u(k0 * 1.1), ease(n, n + 0.7, T), WHT, 11)
        ink.line(u(k0 * 1.1 + k1 * 1.6), ease(o - 0.1, o, T), RED, 13)
        for x in (170, 950):
            ink.line([(x, 420), (x, 760)], ease(n + 0.2, n + 0.7, T), WHT, 11)
        ink.line([(110, 764), (1010, 764)], ease(n + 0.3, n + 0.8, T), DIM, 8)
        ink.text("computer said", 560, 380, 54, WHT, ease(t + 0.3, t + 0.8, T), "hand", "m")
        ink.text("real roof", 560, 640, 72, RED, ease(o + 0.4, o + 0.9, T), "marker", "m")
        ink.text("Hartford, 1978", 560, 850, 62, DIM, ease(o + 0.8, o + 1.4, T), "hand", "m")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("c1", 0.35, opening),
    ("c3", 0.25, question),
    ("c4", 0.2, answer),
    ("c5", 0.3, lake),
    ("c6", 0.15, town),
    ("c7", 0.25, tease),
    ("c8", 0.3, title),
    ("a1", 0.45, gorge),
    ("a2", 0.25, wall),
    ("a2b", 0.15, cake),
    ("a3", 0.3, proud),
    ("a4", 0.3, slope),
    ("a5", 0.3, crack),
    ("a6", 0.3, small),
    ("a8", 0.4, mass),
    ("a9", 0.15, times300),
    ("m1", 0.4, tennis),
    ("m2", 0.1, photo2),
    ("m3", 0.35, pebbles),
    ("m4", 0.3, release),
    ("m5", 0.35, pulled),
    ("m6", 0.3, dial),
    ("g1", 0.3, turn),
    ("g2", 0.3, guess),
    ("g7b", 0.2, stand),
    ("g8", 0.25, options),
    ("d1", 0.4, rising),
    ("d4", 0.3, merlin),
    ("d5", 0.3, ruler),
    ("d6", 0.3, lowering),
    ("n1", 0.6, night),
    ("n2", 0.3, falls),
    ("n3", 0.55, watch),
    ("n5", 0.6, missing),
    ("n7", 0.5, climbs),
    ("n8", 0.4, cubes),
    ("n10", 0.4, longarone),
    ("n11", 0.9, people),
    ("p1", 0.5, stands),
    ("p2", 0.3, held),
    ("p3", 0.4, verdict),
    ("p4", 0.5, again),
    ("p5", 0.4, choice),
    ("p6", 0.5, ask),
    ("p8", 0.5, ending),
]
