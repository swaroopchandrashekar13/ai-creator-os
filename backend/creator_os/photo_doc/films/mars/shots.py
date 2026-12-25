"""The Mars Climate Orbiter film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

The photographs, both pictures of Mars and the pages are NASA's; the launch and the first picture of India's spacecraft are ISRO's. The
passages are cut out of the real pages; no word in them is changed or left out in the middle. The spacecraft in the reconstructions is a
simplified model after NASA's drawing, and it flies over the real pictures of Mars. Nobody is shown in them."""

import json
from pathlib import Path

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403
from ...parts import *  # noqa: F403
from ...parts import Passage, plate, shade
from ...scenes import Cut, jet, put

BASED_ON = (_colour, _parts, _scenes)
PHOTOS = Path(__file__).parent / "photos"
SCENES = Path(__file__).parent / "scenes"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
PLACES = json.loads((SCENES / "places.json").read_text(encoding="utf-8"))  # where engines, wing and body are in the rendered pictures
DUSK = _colour._curve(0.95, 0.66, 0.60)  # the red of Mars at night
PAPER, GREEN, CYAN = (232, 226, 210), (150, 214, 160), (120, 206, 240)
REPORT = "NASA’s investigation report, 10 November 1999"
PAGE = lambda n: f"From the real page, enlarged: {REPORT}, page {n}"
MARS = "simplified, over a real picture of Mars (Viking 1, NASA, 1976)"
ink = INK

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.92) for n in ("spintest", "arrival", "launch", "workroom", "antenna", "pslv", "chandrayaan")}
SPACE = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.96, con=1.0, lift=0, sharpen=0) for n in ("limb", "onlypicture", "firstpicture", "mars")}
CLIP = {  # (row, first word, last word) on the page, for each line on the screen
    "early": Passage(PHOTOS / "signal.jpg", [[(2, 0, 2)], [(2, 3, 5)]], 66),
    "pounds": Passage(PHOTOS / "pounds.jpg", [[(1, 2, 6)], [(1, 7, 10)], [(1, 11, 12)]], 74),
    "noted": Passage(PHOTOS / "concerns.jpg", [[(2, 10, 13)], [(3, 0, 1)]], 70),
    "email": Passage(PHOTOS / "email.jpg", [[(5, 0, 4)], [(5, 5, 7)]], 70),
    "notknown": Passage(PHOTOS / "email.jpg", [[(0, 1, 4)], [(0, 5, 11)], [(0, 12, 13), (1, 0, 2)], [(1, 3, 6)]], 62),
    "request": Passage(PHOTOS / "correction.jpg", [[(0, 1, 6)], [(0, 7, 9)], [(0, 10, 13)], [(1, 0, 3)], [(1, 4, 7)]], 62),
    "talked": Passage(PHOTOS / "signal.jpg", [[(5, 0, 3)], [(5, 4, 7)], [(5, 8, 11), (6, 0, 0)]], 56),
    "found": Passage(PHOTOS / "signal.jpg", [[(7, 1, 4)], [(7, 5, 7)]], 56),
    "weiler": Passage(PHOTOS / "weiler.jpg", [[(0, 0, 11)], [(1, 17, 20)], [(2, 0, 11)]], 62, 0.62),
}
HERO, BRAKE, NEAR = Cut(SCENES / "hero.webp"), Cut(SCENES / "brake.webp"), Cut(SCENES / "near.webp")


def _smaller(c, k):
    """The same cut-out for places where it is small. Shrunk once and properly, or the fine lines on the wing begin to shimmer."""
    s = Cut.__new__(Cut)
    s.m, s.through = (cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for x in (c.m, c.through))
    s.h, s.w = s.m.shape[:2]
    return s


TINY = _smaller(HERO, 0.25)
DOOR = [Cut(SCENES / "door" / f"{k:02d}.webp") for k in range(13)]  # turned by the light, 2.75 degrees more in each


def _photo(m):
    c = ColourPhoto.__new__(ColourPhoto)
    c.m, c.h, c.w = [m], m.shape[0], m.shape[1]
    return c


BD = _photo(cv2.GaussianBlur(cv2.resize(SPACE["limb"].m[0][500:1319], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 16))


def _sky():
    """A dark sky with a few faint stars, wider than the picture so that it can drift."""
    r = np.random.default_rng(12)
    f = np.full((1180, 2120, 3), (13, 9, 8), np.uint8)
    for x, y, b in zip(r.uniform(0, 2120, 420), r.uniform(0, 1180, 420), r.power(0.35, 420)):
        c = int(40 + 170 * b)
        cv2.circle(f, (int(x * 16), int(y * 16)), int((0.7 + 1.0 * b) * 16), (c, int(c * 0.97), int(c * 0.92)), -1, cv2.LINE_AA, 4)
    return f


SKY = _sky()


# ------------------------------------------------------------------------------------------------ pictures
def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def board(T, i, dark=0.42):
    """Mars, dark and far out of focus: something to lay a page on."""
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 520), i, DUSK, dark)


def sky(T):
    return cv2.warpAffine(SKY, np.float32([[1, 0, -60 - 2.2 * T % 120], [0, 1, -40 - 8 * math.sin(T * 0.05)]]), (kit.W, kit.H))


def limb(cam, dark=1.0):
    return cv2.convertScaleAbs(SPACE["limb"].at(*cam), alpha=dark)


def disc(f, x, y, r, light=(-0.75, -0.35), al=1.0):
    """The real picture of Mars as a ball of radius r, lit from one side."""
    m = SPACE["mars"].m[0]
    s = r / (m.shape[1] / 2)
    t = np.float32([[s, 0, x - s * m.shape[1] / 2], [0, s, y - s * m.shape[0] / 2]])
    b = m if s > 0.6 else cv2.pyrDown(m)
    if s <= 0.6:
        t = np.float32([[2 * s, 0, t[0, 2]], [0, 2 * s, t[1, 2]]])
    g = cv2.warpAffine(b, t, (kit.W, kit.H), flags=cv2.INTER_AREA if s < 0.6 else cv2.INTER_LINEAR)
    u, v = np.meshgrid((np.arange(kit.W // 4, dtype=np.float32) * 4 + 2 - x) / r, (np.arange(kit.H // 4, dtype=np.float32) * 4 + 2 - y) / r)
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    k = np.clip(0.10 + 1.15 * (u * light[0] + v * light[1] + z * 0.62), 0.06, 1.1) * al
    k = cv2.resize((np.clip(k, 0, 1) * 255).astype(np.uint8), (kit.W, kit.H), interpolation=cv2.INTER_LINEAR)
    a = np.zeros((kit.H, kit.W), np.uint8)
    cv2.circle(a, (round(x * 16), round(y * 16)), round((r - 2) * 16), 255, -1, cv2.LINE_AA, 4)
    a = cv2.merge([a] * 3)
    return cv2.add(cv2.multiply(cv2.multiply(g, cv2.merge([k] * 3), scale=1 / 255), a, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255))


def rebuilt_hero(T, f, x, y, size, turn=0.0):
    return put(HERO, f, x, y + 4 * math.sin(T * 0.8), size, turn + 0.4 * math.sin(T * 0.5))


def rebuilt_door(f, k, x, y, size, turn=0.0):
    """The spacecraft, turned by the light: k from 0 to 12, with soft steps between the rendered states."""
    k = min(12.0, max(0.0, k))
    j = min(11, int(k))
    r = k - j
    g, to = put(DOOR[j], f, x, y, size, turn)
    if r > 0.02:
        h, _ = put(DOOR[j + 1], f, x, y, size, turn)
        g = cv2.addWeighted(g, 1 - r, h, r, 0)
    q = {n: [[(1 - r) * np.array(PLACES["door"][str(j)][n][u]) + r * np.array(PLACES["door"][str(j + 1)][n][u])][0] for u in (0, 1)] for n in PLACES["door"]["0"]}
    return g, lambda n, u=0: np.array(to(*q[n][u]))


def rebuilt_brake(T, f, x, y, size, k, turn=0.0):
    """Engine first, braking: its fire points to where it is going."""
    y += 3 * math.sin(T * 0.9)
    _, to = put(BRAKE, f, x, y, size, turn)
    if k > 0:
        a, b = PLACES["brake"]["engine"]
        jet(f, to(*a), to(*b), 520 * size / 1500, 120 * size / 1500, k, T, 3)
    return put(BRAKE, f, x, y, size, turn)[0]


def rebuilt_near(T, i, cam, k):
    """The corner with the small engines, from close by."""
    f = np.full((kit.H, kit.W, 3), (12, 9, 8), np.uint8)
    f = NEAR.over(f, *cam)
    s = kit.W / cam[2]
    to = lambda p: ((p[0] - cam[0]) * s + kit.W / 2, (p[1] - cam[1]) * s + kit.H / 2)
    for n, seed in (("t1", 1), ("x1", 5)):
        a, b = (np.array(to(p)) for p in PLACES["near"][n])
        u = (b - a) / max(1.0, np.hypot(*(b - a)))
        if k > 0:
            jet(f, tuple(a + 60 * s * u), tuple(a + 160 * s * u), 330 * s * (0.8 + 0.3 * k), 64 * s, 0.75 * k, T, seed)
    return develop_colour(f, i, _colour.DAY)


def middle(n):
    """Where a passage starts, to stand in the middle."""
    return (kit.W - CLIP[n].w) / 2


def lay(T, f, n, x, y, t0, t1=1e9):
    """Words from the page, on the picture."""
    return CLIP[n].lay(f, x, y, ease(t0, t0 + 0.45, T) * (1 - ease(t1 - 0.3, t1, T)))


def pen(T, n, x, y, t0, t1, lines=None, al=1.0):
    """The highlighter goes over them while they are said."""
    CLIP[n].read(x, y, clamp((T - t0) / max(0.05, t1 - t0)), lines, al=al)


def dashed(p, k, col=WHT, w=7, al=0.95, step=4):
    n = len(p)
    for j in range(0, n - 2, step):
        if j / n < k:
            ink.line(p[j : j + step - 1], 1, col, w, al, 0)


def silent(f, k):
    """The colour goes, and most of the light: the signal is gone."""
    if k <= 0:
        return f
    g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.convertScaleAbs(mix(f, g, k), alpha=1 - 0.55 * k)


# ---------------------------------------------------------------- the first fifteen seconds
def hook(T, a, b, i):
    """From close by, falling. The words of the first sentence are there before she says them."""
    k = 1 - (1 - clamp((T - a) / (b - a))) ** 2.2
    f = limb(path(T, [(a - 0.5, 900, 640, 1150), (b, 700, 500, 1400)]))
    f, _ = rebuilt_hero(T, f, 1120 + 330 * k, 640 - 120 * k, 2300 - 1220 * k, -13 + 7 * k)
    f = shade(develop_colour(f, i, _colour.DAY), 420, 0.62)
    ink.clear(i)
    typed("ONE MISTAKE", 64, 190, 150, T, a - 0.6)
    typed("in the numbers", 64, 310, 104, T, a - 0.6, YEL)
    tag(T, a - 1, "Reconstruction, " + MARS)
    return ink.onto(f)


LOW = (np.array([(1980, 250), (1500, 300), (900, 400), (300, 560), (-60, 680)], float), np.array([(1980, 262), (1500, 372), (900, 560), (300, 792), (-60, 948)], float))


def lowdown(T, a, b, i, answer=False):
    """The way it should have come, and the way it came. No unit on purpose."""
    s, n = (word("o2", "hundred") - 0.2, word("o2", "nobody") - 0.1) if not answer else (a - 9, 1e9)
    f = limb(path(T, [(a, 728, 500, 1400), (b, 720, 520, 1300)]), 0.9)
    k = 0.30 + 0.36 * clamp((T - a) / max(1.0, min(n, b) - a)) if not answer else 0.66
    planned, real = smooth(LOW[0], 160), smooth(LOW[1], 160)
    j = int(k * 159)
    ink.clear(i)
    dashed(planned, 1.0, WHT, 6, 0.85)
    ink.line(real[: j + 1], 1, YEL, 8, 0.95, 0)
    f = ink.onto(develop_colour(f, i, _colour.DAY, 1.0, False))
    f, _ = put(TINY, f, real[j][0], real[j][1], 430, 12)
    f = shade(silent(develop_colour(f, i, _colour.DAY), ease(n, n + 0.5, T)), 380, 0.55)
    ink.clear(i)
    typed("the plan", planned[36][0] - 40, planned[36][1] - 30, 54, T, a + 0.2, WHT, "m")
    return f, s, n, j, planned, real


def low(T, a, b, i):
    f, s, n, j, planned, real = rebuilt_low(T, a, b, i)
    typed("170 too low", 64, 190, 170, T, s, YEL)
    typed("never heard from again", 64, 310, 84, T, n + 0.2)
    tag(T, a, "Reconstruction, " + MARS + ". Not to scale")
    return ink.onto(f)


def rebuilt_low(T, a, b, i, answer=False):
    return lowdown(T, a, b, i, answer)


def caught(T, a, b, i):
    """The picture stays where the signal was lost. Only the number and the question move."""
    f = rebuilt_low(T, a, b, i, True)[0]
    f = cv2.convertScaleAbs(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), alpha=0.42)
    s, c = word("o3", "same") - 0.3, word("o3", "did") - 0.25
    ink.clear(i)
    typed("170 too low", 960, 430, 210, T, a - 0.6, YEL, "m")
    typed("I just made the same mistake.", 960, 610, 84, T, s, WHT, "m")
    typed("Did you catch it?", 960, 780, 130, T, c, WHT, "m")
    tag(T, a - 1, "Reconstruction, " + MARS + ". Not to scale")
    return ink.onto(f)


def mistake(T, a, b, i):
    f = shade(pic("workroom", path(T, [(a, 800, 560, 1590), (b, 760, 500, 1330)]), i), 360, 0.72)
    f = shade(f, 200, 0.62, True)
    ink.clear(i)
    typed("NASA: the mistake", 64, 160, 92, T, a + 0.1)
    typed("was not the problem.", 64, 272, 92, T, word("o4", "not") - 0.4, YEL)
    tag(T, a, "Real photograph, NASA, October 1998. The statement: NASA, 30 September 1999")
    return ink.onto(f)


def first(T, a, b, i):
    f, _ = rebuilt_hero(T, sky(T), 960, 470, 1150, -5)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    asked(T, 1, "What pushed it down?", a + 0.1)
    tag(T, a, "Reconstruction, simplified")
    return ink.onto(f)


def second(T, a, b, i):
    f = pic("antenna", path(T, [(a, 800, 640, 1580), (b, 810, 600, 1480)]), i)
    ink.clear(i)
    asked(T, 2, "Did anybody notice?", a + 0.1)
    tag(T, a, "Real photograph, NASA. One of the antennas that listen to spacecraft")
    return ink.onto(f)


def third(T, a, b, i):
    f = pic("spintest", path(T, [(a, 700, 760, 1280), (b, 720, 700, 1080)]), i)
    ink.clear(i)
    asked(T, 3, "What was the real problem?", a + 0.1)
    tag(T, a, "Real photograph, NASA, 16 November 1998")
    return ink.onto(f)


def cards(T, a, b, i):
    """Four pieces of evidence, face down, and what is still to come."""
    f = board(T, i)
    ink.clear(i)
    for n in range(4):
        t = word("q4", "evidence") - 0.2 + 0.24 * n
        k = ease(t, t + 0.35, T)
        x, y = 170 + 300 * n, 290 + 24 * (1 - k)
        ink.fill(rect(x + 8, y + 12, 250, 380), (0, 0, 0), 0.38 * k)
        ink.fill(rect(x, y, 250, 380), PAPER, 0.97 * k)
        ink.fill(rect(x, y, 250, 12), RED, k)
        ink.text(str(n + 1), x + 125, y + 230, 150, DARK, 1, "type", "m", k, 0.0)
        ink.text("EVIDENCE", x + 125, y + 330, 38, RED, 1, "label", "m", k, 0.0)
    t = word("q4", "own") - 0.4
    k = ease(t, t + 0.4, T)
    ink.line(loop(rect(1410, 290, 340, 380)), k, YEL, 8, 1, 0)
    typed("170 ...?", 1580, 505, 76, T, t, YEL, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 1: 49 seconds
def ready(T, a, b, i):
    w = word("d1", "it") - 0.3
    f = shade(pic("spintest", path(T, [(a, 676, 660, 1300), (w, 676, 690, 1200), (b, 700, 640, 960)]), i), 340, 0.45, True)
    ink.clear(i)
    evidence(T, a + 0.2, 1, "49 seconds", REPORT + ", page 13")
    typed("Mars Climate Orbiter", 64, kit.H - 200, 104, T, word("d1", "mars") - 0.2)
    typed("built to watch the weather on Mars", 64, kit.H - 122, 58, T, w + 0.3, YEL)
    tag(T, a, "Real photograph, NASA, Kennedy Space Center, 16 November 1998")
    return ink.onto(f)


def braking(T, a, b, i):
    e = word("d2", "engine") - 0.1
    f = limb(path(T, [(a, 728, 480, 1400), (b, 660, 500, 1300)]))
    f = rebuilt_brake(T, f, 1220 - 12 * (T - a), 540, 1180, ease(e, e + 0.7, T))
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.6)
    ink.clear(i)
    typed("23 September 1999", 64, 160, 92, T, word("d2", "twenty") - 0.3)
    typed("engine on", 64, 270, 92, T, e, YEL)
    typed("14:30 in India", 64, 360, 58, T, e + 0.5)
    tag(T, a, "Reconstruction, " + MARS)
    return ink.onto(f)


C, R = (1330.0, 600.0), 420.0
WAY = (np.array([(60, 205), (420, 236), (760, 290), (1010, 352)], float), np.array([(60, 207), (420, 250), (700, 318), (957, 407)], float))  # the plan and the flight, up to the edge of Mars


def edge(way):
    """Where a path goes behind the planet, as an index, seen from the Earth."""
    p = smooth(way, 240)
    d = np.hypot(p[:, 0] - C[0], p[:, 1] - C[1])
    n = np.nonzero(d <= R)[0]
    return p[: n[0] + 1] if len(n) else p


def behind(T, a, b, i):
    """What the Earth sees: a dot that goes behind Mars. It is gone before it reaches the mark."""
    f = disc(sky(T), *C, R)
    f = develop_colour(f, i, _colour.DAY)
    plan, real = edge(WAY[0]), edge(WAY[1])
    g, k = starts("d3") - 0.2, word("d4", "stopped")
    m, s = word("d3", "exactly") - 0.7, word("d4", "forty") - 0.3
    x, y = 90, 700
    f = lay(T, f, "early", x, y, s + 0.5)
    ink.clear(i)
    u = clamp((T - g) / (k - g))
    dashed(plan, 1.0, WHT, 6, 0.75 * ease(a + 0.3, a + 0.9, T))
    j = int(u * (len(real) - 1))
    ink.line(real[: j + 1], 1, YEL, 8, 0.95, 0)
    dot(real[j], 17, RED if T > k else YEL, 1 - 0.85 * ease(k + 0.1, k + 1.0, T) if T > k else 1)
    e = ease(m, m + 0.5, T)
    if e > 0:
        q = np.linspace(0, 2 * math.pi, 60)
        ink.line(np.stack([plan[-1][0] + 26 * np.cos(q), plan[-1][1] + 26 * np.sin(q)], 1), 1, WHT, 6, e, 0)
        plate("signal stops here: 09:05:41", plan[-1][0] - 60, plan[-1][1] - 60, 50, T, m, WHT, "r")
    typed("the spacecraft", 70, 160, 54, T, a + 0.4, YEL)
    typed("49 seconds early", 90, 640, 84, T, s, RED)
    pen(T, "early", x, y, s + 1.0, s + 2.4)
    tag(T, a, "Drawn by us, not to scale, over a real picture of Mars (NASA). " + REPORT + ", page 13")
    return ink.onto(f)


def clue(T, a, b, i):
    """The same edge from closer by. The lower way meets it first."""
    c, r = (1500.0, 1240.0), 940.0
    f = develop_colour(disc(sky(T), c[0], c[1], r), i, _colour.DAY)
    ink.clear(i)
    t, e, h = word("d5", "early") - 0.3, word("d5", "closer") - 0.4, a + 0.2
    ways = []
    for y0, y1 in ((250, 400), (270, 610)):
        x = np.linspace(-40, 1400, 260)
        p = np.stack([x, y0 + (y1 - y0) * (np.clip(x, 0, None) / 1300) ** 1.6], 1)
        n = np.nonzero(np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]) <= r)[0]
        ways.append(p[: n[0] + 1])
    k = ease(h, h + 1.0, T)
    dashed(ways[0], k, WHT, 7, 0.9)
    ink.line(ways[1], k, YEL, 9, 1, 0)
    dot(ways[1][-1], 17, YEL, ease(h + 0.8, h + 1.2, T))
    dot(ways[0][-1], 15, WHT, ease(h + 0.8, h + 1.2, T))
    typed("the plan", 420, 238, 58, T, h + 0.6)
    typed("the real path", 330, 420, 58, T, h + 0.9, YEL)
    typed("too early", 110, 700, 104, T, t, WHT)
    typed("= too close", 110, 830, 104, T, e, YEL)
    tag(T, a, "Drawn by us, not to scale, over a real picture of Mars (NASA)")
    return ink.onto(f)


def never(T, a, b, i):
    f = shade(pic("antenna", path(T, [(a, 800, 620, 1560), (b, 860, 520, 1240)]), i, _colour.DAY, 0.85), 330, 0.5)
    ink.clear(i)
    typed("21 minutes behind Mars", 64, 160, 84, T, a + 0.3)
    typed("then: no signal", 64, 268, 84, T, word("d6", "never") - 0.1, RED)
    tag(T, a, "Real photograph, NASA. " + REPORT + ", page 13")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 2: one wing
def wing(T, a, b, i):
    f, to = rebuilt_door(sky(T), 0, 1190, 600, 1000)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    evidence(T, a + 0.2, 2, "One wing", REPORT + ", pages 6 and 20")
    s, o = word("s1", "one") - 0.3, word("s1", "side") - 0.6
    ink.line(loop([to(f"w{k}") for k in range(4)]), ease(s, s + 0.7, T), YEL, 8, 1, 0)
    typed("one wing", *(to("w3") + (-30, 80)), 64, T, s + 0.3, YEL, "m")
    m = np.array([to(f"m{k}") for k in range(4)])
    k = ease(o, o + 0.5, T)
    for u, v in zip(m, np.roll(m, -1, 0)):
        dashed(np.linspace(u, v, 40), k, WHT, 6, 0.8 * k)
    typed("nothing here", (m[2][0] + m[3][0]) / 2 + 20, max(m[2][1], m[3][1]) + 74, 58, T, o + 0.2, WHT, "m")
    tag(T, a, "Reconstruction, simplified, after NASA’s drawing")
    return ink.onto(f)


def sunlight(T, a, b, i):
    t, d = word("s2", "slowly") - 0.4, word("s2", "door") - 0.7
    f, to = rebuilt_door(sky(T), 12 * ease(t, b + 0.3, T), 1290, 560, 1080)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    p0, p1, p2, p3 = (to(f"w{k}") for k in range(4))
    for n in range(6):  # light that keeps coming
        u, v = (0.28, 0.72)[n % 2], (0.36, 0.48, 0.60, 0.72, 0.84, 0.94)[n]
        q = (p0 * (1 - u) + p1 * u) * (1 - v) + (p3 * (1 - u) + p2 * u) * v
        z = (T * 0.55 + n * 0.37) % 1.0
        al = math.sin(math.pi * z) * ease(a + 0.2, a + 0.8, T)
        s = np.array((-560.0, -70.0))
        ink.arrow(q + s * (1.25 - 0.95 * z), q + s * (0.95 - 0.95 * z), 1, 0, (255, 226, 150), 9, 30, al)
    typed("Sunlight pushes.", 64, 160, 84, T, word("s2", "sunlight") - 0.2)
    typed("all the time", 64, 256, 72, T, word("s2", "never") - 0.3, YEL)
    typed("like wind on an open door", 64, kit.H - 130, 72, T, d, WHT)
    tag(T, a, "Reconstruction, simplified. The turning is shown much faster than it was")
    return ink.onto(f)


def wheels(T, a, b, i):
    """The wheels hold it; and when they have taken all they can, the small engines help."""
    s = word("s3", "small") - 0.5
    if T < s:
        f, to = rebuilt_door(sky(T), 12 - 12 * ease(a - 0.2, a + 1.9, T), 1290, 560, 1080)
        f = develop_colour(f, i, _colour.DAY)
        ink.clear(i)
        c, k = to("body"), ease(a + 0.2, a + 0.7, T)
        w = 2.2 * T + 0.35 * T * T
        q = np.linspace(0, 2 * math.pi, 60)
        ink.fill(np.stack([c[0] + 82 * np.cos(q), c[1] + 82 * np.sin(q)], 1), (12, 13, 17), 0.55 * k)
        ink.line(np.stack([c[0] + 74 * np.cos(q), c[1] + 74 * np.sin(q)], 1), 1, YEL, 12, k, 0)
        for n in range(3):
            v = w + n * math.pi / 3
            ink.line([(c[0] - 70 * math.cos(v), c[1] - 70 * math.sin(v)), (c[0] + 70 * math.cos(v), c[1] + 70 * math.sin(v))], 1, YEL, 8, k, 0)
        typed("wheels inside", 64, 160, 84, T, a + 0.3)
        typed("hold it straight", 64, 262, 84, T, word("s3", "held") - 0.2, YEL)
        tag(T, a, "Reconstruction, simplified. The wheel is drawn by us")
        return ink.onto(f)
    f = shade(rebuilt_near(T, i, path(T, [(s, 1000, 560, 1500), (b + 4, 1030, 580, 1260)]), ease(s + 0.35, s + 0.6, T)), 330, 0.5)
    ink.clear(i)
    typed("small engines help the wheels", 64, 160, 80, T, s + 0.2, YEL)
    tag(T, s, "Reconstruction, simplified")
    return ink.onto(f)


def often(T, a, b, i):
    t = (T - a) % 0.9
    k = ease(0.0, 0.12, t) * (1 - ease(0.42, 0.62, t))
    f = shade(rebuilt_near(T, i, path(T, [(a - 3, 1000, 560, 1500), (b, 1040, 590, 1160)]), k), 380, 0.6)
    ink.clear(i)
    typed("10 to 14 times", 64, 190, 130, T, word("s4", "ten") - 0.3, YEL)
    typed("more often than expected", 64, 300, 76, T, word("s4", "more") - 0.2)
    tag(T, a, "Reconstruction, simplified. " + REPORT + ", pages 6 and 20")
    return ink.onto(f)


def drift(T, a, b, i):
    """Every push moves it a little. Nothing else is on this chart."""
    f = develop_colour(sky(T), i, _colour.DAY)
    h = word("s5", "how") - 0.5
    x = np.linspace(180, 1500, 200)
    u = clamp((T - a - 0.3) / max(1.0, h + 1.2 - a))
    n = np.floor((x - 180) / 165)
    r = (x - 180) / 165 - n
    y = 470 + 26 * (n + np.clip((r - 0.75) / 0.25, 0, 1)) + 0.012 * (x - 180)
    j = int(u * 199)
    ink.clear(i)
    dashed(np.stack([x, np.full(200, 470.0)], 1), 1.0, WHT, 6, 0.8)
    ink.line(np.stack([x, y], 1)[: j + 1], 1, YEL, 9, 1, 0)
    for m in range(8):
        v = 180 + 165 * (m + 0.87)
        if v < x[j]:
            c = float(np.interp(v, x, y))
            ink.arrow((v, c - 118), (v, c - 34), 1, 0, RED, 8, 26, 0.95)
    typed("the plan", 1530, 486, 60, T, a + 0.2)
    typed("a little bit more, each time", 960, 870, 76, T, word("s5", "little") - 0.4, WHT, "m", 1 - ease(h - 0.3, h, T))
    typed("How big was each push?", 960, 880, 116, T, h, YEL, "m")
    f = ink.onto(f)
    f, _ = put(TINY, f, x[j], float(y[j]), 230, -4)
    ink.clear(i)
    tag(T, a, "Drawn by us, not to scale, with our reconstruction of the spacecraft")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 3: the number
def sheet_of(x, y, w, h, k):
    ink.fill(rect(x + 9, y + 13, w, h), (0, 0, 0), 0.40 * k)
    ink.fill(rect(x, y, w, h), PAPER, 0.98 * k)


DARK = (34, 32, 34)


def number(T, a, b, i):
    """One number in a file, and the two ways to read it. What is missing stays missing until she says it."""
    f = board(T, i, 0.40)
    ink.clear(i)
    s, l, m = word("a1", "wrote") - 0.5, starts("a2") - 0.1, word("a2", "other") - 0.4
    k = ease(s, s + 0.5, T)
    c = 960
    if k > 0:
        sheet_of(c - 260, 300, 520, 400, k)
        ink.text("the file, after each push", c, 370, 40, (96, 90, 84), 1, "label", "m", k, 0.0)
        ink.text("10", c, 600, 250, DARK, 1, "type", "m", ease(word("a1", "ten") - 0.25, word("a1", "ten") + 0.15, T), 0.0)
    evidence(T, a + 0.2, 3, "The number", REPORT + ", page 16", al=1 - ease(l - 0.4, l, T))
    typed("one team wrote", 340, 440, 54, T, l, WHT, "m")
    typed("10 pounds", 340, 560, 104, T, word("a2", "pounds") - 0.3, YEL, "m")
    typed("the other team read", 1575, 440, 54, T, m, WHT, "m")
    typed("10 newtons", 1575, 560, 104, T, word("a2", "newtons") - 0.3, CYAN, "m")
    tag(T, a, "The number is an example. Exactly: pound-force seconds and newton seconds")
    return ink.onto(f)


def pushes(T, a, b, i):
    f = develop_colour(sky(T), i, _colour.DAY)
    ink.clear(i)
    e, r = word("a3", "every") - 0.3, word("a3", "real") - 0.3
    k0, k1 = ease(a + 0.2, a + 0.8, T), ease(word("a3", "four") - 0.4, word("a3", "four") + 1.0, T)
    x0, unit = 170, 330
    ink.fill(rect(x0, 300, unit * k0, 110), CYAN, 0.95)
    ink.fill(rect(x0, 620, unit * 4.45 * k1, 110), YEL, 0.95)
    for j in range(1, 5):
        if unit * 4.45 * k1 > unit * j:
            ink.line([(x0 + unit * j, 620), (x0 + unit * j, 730)], 1, (20, 20, 22), 5, 0.6, 0)
    typed("10 newtons", x0, 270, 66, T, a + 0.2, CYAN)
    typed("10 pounds = 44.5 newtons", x0, 590, 66, T, word("a3", "pound") - 0.2, YEL)
    typed("what the navigators believed", x0 + unit + 40, 375, 58, T, word("a3", "believed") - 0.9)
    typed("what it really was", x0, 810, 66, T, r)
    typed("× 4.45", 1750, 560, 100, T, r + 0.2, RED, "r")
    tag(T, a, "The lengths are to scale. " + REPORT + ", pages 13 and 16")
    return ink.onto(f)


def rule(T, a, b, i):
    x, y, p = middle("pounds"), 500, word("a4", "file") - 0.5
    f = lay(T, board(T, i), "pounds", x, y, p - 0.1)
    ink.clear(i)
    typed("The rule: newtons.", 960, 260, 104, T, word("a4", "rule") - 0.3, CYAN, "m")
    typed("The file: pounds.", 960, 390, 104, T, word("a4", "pounds") - 0.4, YEL, "m")
    pen(T, "pounds", x, y, p + 0.5, ends("a4") + 0.9, (1, 2))
    tag(T, a, PAGE(16))
    return ink.onto(f)


def apart(T, a, b, i):
    """Two ways to Mars that start as one."""
    f = disc(sky(T), 1660, 470, 190)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    u = clamp((T - a - 0.2) / max(1.0, b - a - 1.3))
    x = np.linspace(0, 1, 240)
    X = 190 + 1400 * x
    base = 760 - 540 * np.sin(x * math.pi * 0.62) ** 0.9 * 1.0
    plan, real = np.stack([X, base], 1), np.stack([X, base + 172 * x**2.1], 1)
    d = np.hypot(real[:, 0] - 1660, real[:, 1] - 470)
    end = np.nonzero(d < 196)[0]
    n = min(int(u * 239), (end[0] if len(end) else 239))
    dashed(plan, u, WHT, 7, 0.9)
    ink.line(real[: n + 1], 1, YEL, 9, 1, 0)
    dot(real[n], 16, YEL)
    dot((190, 760), 34, (110, 160, 226))
    typed("the Earth", 190, 850, 54, T, a, WHT, "m")
    typed("the path on their screens", 560, 210, 60, T, word("a5", "screens") - 0.8, WHT)
    typed("the real path", 960, 560, 60, T, word("a5", "real") - 0.3, YEL)
    typed("9 months", 64, 160, 84, T, a + 0.2)
    tag(T, a, "Drawn by us after figure 4 of the report, not to scale. Mars: real picture, NASA")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 4: they noticed
def noticed(T, a, b, i):
    f = shade(pic("antenna", path(T, [(a, 900, 500, 1180), (b, 880, 540, 1320)]), i, _colour.DAY, 0.85), 330, 0.4, True)
    ink.clear(i)
    evidence(T, a + 0.2, 4, "They noticed", REPORT + ", pages 13, 18 and 21")
    typed("They noticed.", 64, kit.H - 150, 130, T, word("b1", "they") - 0.2, YEL)
    tag(T, a, "Real photograph, NASA")
    return ink.onto(f)


def april(T, a, b, i):
    """A photograph, and one line with three dots."""
    f = shade(pic("launch", path(T, [(a, 640, 560, 1230), (b, 620, 470, 1150)]), i, _colour.DAY, 0.84), 500, 0.90, True)
    ink.clear(i)
    k, y = ease(a + 0.2, a + 1.0, T), 830
    ink.line([(230, y), (1690, y)], k, WHT, 7, 0.95, 0)
    p, m = word("b2", "april") - 0.3, word("b2", "mars") - 0.4
    for x, s, d, t, col in ((230, "launch", "December 1998", a + 0.2, WHT), (230 + 1460 * 4 / 9.4, "something is wrong", "April 1999", p, YEL), (1690, "Mars", "September 1999", m, WHT)):
        g = ease(t, t + 0.4, T)
        dot((x, y), 18, col, g)
        an = "l" if x < 300 else "r" if x > 1600 else "m"
        ink.text(s, x, y - 44, 60, col, 1, "type", an, g)
        ink.text(d, x, y + 72, 46, WHT, 1, "type", an, g)
    tag(T, a, "Real photograph, NASA: the launch, 11 December 1998. " + REPORT + ", page 18")
    return ink.onto(f)


def emails(T, a, b, i):
    n, e = word("b3", "noted") - 0.4, word("b3", "relied") - 0.6
    x, y, u, v = middle("noted"), 230, middle("email"), 590
    f = lay(T, board(T, i), "noted", x, y, a + 0.1)
    f = lay(T, f, "email", u, v, e)
    ink.clear(i)
    pen(T, "noted", x, y, n + 0.2, word("b3", "reported") + 0.4)
    pen(T, "email", u, v, e + 0.3, word("b3", "emails") + 0.7)
    tag(T, a, PAGE("13").replace("page 13", "pages 13 and 21"))
    return ink.onto(f)


def sent(T, a, b, i):
    """The right numbers on their way home."""
    f, _ = rebuilt_hero(T, sky(T), 1450, 490, 960, -6)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    s = word("b4", "sent") - 0.6
    p = smooth([(1330, 380), (900, 540), (520, 700), (250, 830)], 160)
    k = ease(s, s + 0.8, T)
    dashed(p, k, CYAN, 6, 0.75, 6)
    dot((230, 842), 30, (110, 160, 226), ease(a + 0.2, a + 0.7, T))
    typed("the Earth", 300, 862, 54, T, a + 0.2)
    if k > 0.6:
        for n in range(3):
            z = ((T - s) * 0.22 + n / 3) % 1.0
            q = p[int(z * 159)]
            ink.text("44.5", q[0], q[1] - 16, 54, YEL, 1, "type", "m", math.sin(math.pi * z) ** 0.6)
    typed("The right numbers", 64, 160, 92, T, word("b4", "right") - 0.3)
    typed("were already on Earth", 64, 268, 92, T, word("b4", "already") - 0.3, YEL)
    tag(T, a, "Reconstruction, simplified; the numbers are examples. " + REPORT + ", page 21")
    return ink.onto(f)


def unknown(T, a, b, i):
    x, y = middle("notknown"), 330
    f = lay(T, board(T, i), "notknown", x, y, a + 0.05)
    ink.clear(i)
    pen(T, "notknown", x, y, word("b5", "didn") - 0.3, ends("b5") + 0.2, (0, 1))
    tag(T, a, PAGE("21"))
    return ink.onto(f)


# ---------------------------------------------------------------- the decision
def incharge(T, a, b, i):
    """The only picture this spacecraft ever took of Mars: a dot, sixteen days before."""
    c = path(T, [(a, 384, 384, 470), (b, 388, 384, 300)])
    f = develop_colour(SPACE["onlypicture"].at(*c), i, _colour.DAY)
    ink.clear(i)
    typed("The day before Mars", 64, 160, 96, T, a + 0.1)
    typed("You are in charge.", 64, 270, 96, T, word("v1", "charge") - 0.6, YEL)
    tag(T, a, "Real picture: Mars, taken by this spacecraft on 7 September 1999. It is the only one it ever took")
    return ink.onto(f)


XS = (330, 780, 1210, 1600)
Y = lambda km: 905 - 2.92 * km


def heights(T, i, n, k=1.0, dark=0.52, ground=True, x1=1760):
    """One line with dots: how high above the ground it would pass. n dots are there; the last of them arrives with k."""
    f = develop_colour(limb((728 + 6 * math.sin(T * 0.1), 1000, 1420), 0.9), i, DUSK, dark)
    ink.clear(i)
    if ground:
        ink.line([(150, Y(0)), (x1, Y(0))], 1, WHT, 6, 0.75, 0)
        ink.text("the ground", 150, Y(0) + 58, 42, WHT, 1, "type", "l", 0.8)
    pts = [(XS[0], Y(226)), (XS[1], Y(160)), (XS[2], Y(110)), (XS[3], Y(57))]
    for j in range(1, n):
        q = k if j == n - 1 else 1.0
        ink.line([pts[j - 1], pts[j]], q, WHT, 8, 0.95, 0)
    said = (("226 km", "the plan"), ("150 to 170 km", "the week before Mars"), ("110 km", "one hour before Mars"), ("57 km", "calculated afterwards"))
    for j in range(n):
        q = 1.0 if j < n - 1 else ease(0.75, 1.0, k)
        col = RED if j == 3 else YEL
        dot(pts[j], 18, col, q)
        dx, y0, y1, an = ((0, -48, -108, "m"), (-24, 74, 122, "r"), (30, -26, -84, "l"), (0, 74, 122, "m"))[j]  # where the line leaves room
        ink.text(said[j][0], pts[j][0] + dx, pts[j][1] + y0, 62, col, 1, "type", an, q)
        ink.text(said[j][1], pts[j][0] + dx, pts[j][1] + y1, 40, WHT, 1, "type", an, 0.9 * q)
    return f, pts


def limit(T, t0, al=1.0):
    k = ease(t0, t0 + 0.6, T) * al
    ink.line([(150, Y(80)), (1760, Y(80))], k, RED, 7, 0.95, 0)
    ink.text("80 km: lower than this, it can’t survive", 160, Y(80) + 54, 44, RED, 1, "type", "l", k)


def falling(T, a, b, i):
    n, w = word("v2", "newest") - 0.3, word("v3", "nobody") - 0.3
    f, _ = heights(T, i, 2 if T > n else 1, ease(n, n + 1.2, T) if T > n else ease(a + 0.2, a + 0.9, T))
    limit(T, word("v3", "eighty") - 0.4)
    typed("How high will it pass?", 1760, 130, 66, T, a + 0.1, WHT, "r", 1 - ease(w - 0.3, w, T))
    typed("Why is it falling? Nobody knows.", 1760, 130, 66, T, w, YEL, "r")
    tag(T, a, "Numbers: " + REPORT + ", page 13")
    return ink.onto(f)


def letter(s, p, k, col, r=70):
    """A big letter on a dark disc."""
    if k <= 0:
        return
    q = np.linspace(0, 2 * math.pi, 60)
    c = np.stack([p[0] + r * np.cos(q), p[1] + r * np.sin(q)], 1)
    ink.fill(c, (12, 13, 17), 0.80 * k)
    ink.line(c, 1, col, 9, k, 0)
    ink.text(s, p[0], p[1] + 0.36 * r * 1.05, round(r * 1.25), col, 1, "type", "m", k, 0.0)


def both(p, ka, kb):
    """A: up again. B: straight on."""
    if ka > 0:
        ink.arrow((p[0] + 34, p[1] - 12), (1120, Y(222)), ka, -0.12, YEL, 11, 40)
        letter("A", (1220, Y(222)), ease(0.6, 1, ka), YEL)
    if kb > 0:
        ink.arrow((p[0] + 36, p[1] + 8), (1120, Y(140)), kb, 0.0, CYAN, 11, 40)
        letter("B", (1220, Y(140)), ease(0.6, 1, kb), CYAN)


def choose(T, a, b, i):
    f, p = heights(T, i, 2)
    limit(T, a - 3)
    k0, k1 = word("v4", "lift") - 0.4, word("v5", "leave") - 0.4
    both(p[1], ease(k0, k0 + 0.8, T), ease(k1, k1 + 0.8, T))
    typed("lift it now", 1320, Y(222) + 2, 62, T, k0 + 0.6, YEL)
    typed("nobody has tested it", 1320, Y(222) + 56, 42, T, word("v4", "nobody") - 0.3)
    typed("leave it alone", 1320, Y(140) + 2, 62, T, k1 + 0.6, CYAN)
    typed("150 is still enough", 1320, Y(140) + 56, 42, T, word("v5", "enough") - 0.8)
    tag(T, a, "Numbers: " + REPORT + ", pages 13 and 19")
    return ink.onto(f)


def vote(T, a, b, i):
    """Everything you know stays in view while you decide."""
    f, p = heights(T, i, 2)
    limit(T, a - 3)
    both(p[1], 1, 1)
    e, c = ends("v7") + 0.25, starts("v8")
    k, left = ease(e - 0.3, e, T) * (1 - ease(c - 0.3, c, T)), clamp((e + 5 - T) / 5)
    typed("lift it now", 1320, Y(222) + 20, 62, T, a - 1, YEL)
    typed("leave it alone", 1320, Y(140) + 20, 62, T, a - 1, CYAN)
    if k > 0:
        x, y, r = 1650, 788, 92
        q = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi, 90)
        circle = np.stack([x + r * np.cos(q), y + r * np.sin(q)], 1)
        ink.fill(circle, (12, 13, 17), 0.72 * k)
        ink.line(circle, 1, DIM, 9, 0.35 * k, 0)
        ink.line(circle, left, YEL, 12, k, 0)
        ink.text(str(max(1, math.ceil(5 * left))), x, y + 34, 100, WHT, 1, "type", "m", k)
    typed("Write A or B in the comments first.", 1760, 120, 66, T, c + 0.05, WHT, "r")
    tag(T, a, "Numbers: " + REPORT + ", pages 13 and 19")
    return ink.onto(f)


# ---------------------------------------------------------------- what they did
def talk(T, a, b, i):
    x, y, n = middle("request"), 330, word("w1", "never") - 0.5
    f = lay(T, board(T, i), "request", x, y, a + 0.05)
    ink.clear(i)
    typed("They talked about A.", 960, 220, 100, T, a + 0.1, YEL, "m")
    pen(T, "request", x, y, word("w1", "talked") + 0.2, word("w1", "talked") + 1.1, (0, 1))
    pen(T, "request", x, y, n, n + 1.0, (4, 4))
    tag(T, a, PAGE("19") + ". TCM-5 is option A")
    return ink.onto(f)


def hour(T, a, b, i):
    n = word("w2", "hundred") - 0.9
    f, _ = heights(T, i, 3 if T > n else 2, ease(n, n + 1.1, T) if T > n else 1.0)
    limit(T, a - 3)
    tag(T, a, "Numbers: " + REPORT + ", page 13")
    return ink.onto(f)


def notime(T, a, b, i):
    s = word("w3", "engine") - 0.5
    if T < s:
        f, _ = heights(T, i, 3)
        limit(T, a - 3)
        typed("not prepared, not tested", 1760, 130, 70, T, word("w3", "prepared") - 0.3, WHT, "r")
        typed("no time left", 1760, 220, 70, T, word("w3", "time") - 0.4, RED, "r")
        tag(T, a, REPORT + ", page 19")
        return ink.onto(f)
    f = limb(path(T, [(s, 700, 520, 1330), (b, 640, 560, 1230)]))
    f = rebuilt_brake(T, f, 1180 - 14 * (T - s), 560, 1180, ease(s + 0.2, s + 0.8, T))
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.6)
    ink.clear(i)
    typed("exactly as planned", 64, 170, 92, T, word("w3", "exactly") - 0.2)
    tag(T, s, "Reconstruction, " + MARS)
    return ink.onto(f)


def after(T, a, b, i):
    n = word("w4", "fifty") - 1.0
    f, _ = heights(T, i, 4 if T > n else 3, ease(n, n + 1.2, T) if T > n else 1.0)
    limit(T, a - 3)
    typed("It was too low to survive.", 1760, 130, 70, T, n + 1.5, RED, "r")
    tag(T, a, "Numbers: " + REPORT + ", pages 13 and 14")
    return ink.onto(f)


def unseen(T, a, b, i):
    """Two endings. The report leaves both open."""
    c, r = (960.0, 1330.0), 760.0
    f = develop_colour(disc(sky(T), c[0], c[1], r, (-0.55, -0.6)), i, _colour.DAY)
    ink.clear(i)
    q = np.linspace(0, 2 * math.pi, 240)
    ink.line(np.stack([c[0] + (r + 16) * np.cos(q), c[1] + (r + 16) * np.sin(q)], 1), 1, (226, 140, 84), 9, 0.35, 0)
    x = np.linspace(-60, 960, 160)
    way = np.stack([x, 300 + 262 * ((x + 60) / 1020) ** 1.25], 1)
    ink.line(way, ease(a, a + 1.2, T), YEL, 9, 1, 0)
    m, o, n = word("w5", "burned") - 0.5, word("w5", "flew") - 0.5, word("w5", "nobody") - 0.2
    u = smooth([(960, 562), (1100, 610), (1220, 668)], 60)
    v = np.stack([np.linspace(960, 1980, 160), 562 + 70 * np.linspace(0, 1, 160) - 420 * np.linspace(0, 1, 160) ** 2], 1)
    dashed(u, ease(m, m + 0.8, T), RED, 9, 1, 4)
    dashed(v, ease(o, o + 1.2, T), WHT, 9, 1, 5)
    dot((960, 562), 17, YEL, ease(a + 1.0, a + 1.4, T))
    plate("burned up?", 1240, 760, 72, T, m + 0.3, WHT)
    typed("flew on?", 1130, 430, 72, T, o + 0.4)
    typed("Nobody knows.", 64, 170, 110, T, n, YEL)
    tag(T, a, "Drawn by us, not to scale. Mars: real picture, NASA. " + REPORT + ", page 7")
    return ink.onto(f)


def twodays(T, a, b, i):
    m = word("x1", "mistake") - 1.4
    x, y, u, v = middle("talked"), 250, middle("found"), 620
    f = shade(pic("workroom", path(T, [(a, 820, 640, 1560), (b, 800, 620, 1460)]), i, NIGHT, 0.45), 10, 0)
    f = lay(T, f, "talked", x, y, a + 0.1)
    f = lay(T, f, "found", u, v, m)
    ink.clear(i)
    pen(T, "talked", x, y, a + 0.4, ends("x1") - 1.9)
    pen(T, "found", u, v, m + 0.3, ends("x1") + 0.3)
    tag(T, a, PAGE("13") + ". Photograph: NASA, 1998")
    return ink.onto(f)


def lengths(T, a, b, i):
    """How long the mistake was there, and how long it took to find it once they talked. To scale."""
    f = board(T, i, 0.36)
    ink.clear(i)
    k, t = ease(a + 0.2, a + 1.8, T), word("x2", "two") - 0.4
    ink.line([(150, 420), (150 + 1600, 420)], k, WHT, 16, 0.95, 0)
    typed("9 months: nobody found it", 150, 360, 80, T, a + 0.2)
    typed("2 days: found", 210, 730, 80, T, t, YEL)
    if T > t:
        ink.line([(150, 700), (161, 700)], 1, YEL, 16, ease(t, t + 0.3, T), 0)
        dot((156, 700), 17, YEL, ease(t, t + 0.3, T))
    tag(T, a, "The lengths are to scale. " + REPORT + ", page 13")
    return ink.onto(f)


def said(T, a, b, i):
    x, y, p, q = middle("weiler"), 420, word("x3", "people") - 0.2, word("x3", "problem") - 0.3
    f = lay(T, board(T, i), "weiler", x, y, a + 0.3)
    ink.clear(i)
    typed("NASA’s head of space science", 960, 300, 72, T, a + 0.2, WHT, "m")
    pen(T, "weiler", x, y, p, p + 1.9, (0, 0))
    pen(T, "weiler", x, y, q, ends("x3") + 0.1, (1, 2))
    tag(T, a, "From the real page, enlarged: NASA press release 99-113, 30 September 1999. Said by Edward Weiler")
    return ink.onto(f)


def nothing(T, a, b, i):
    f = shade(pic("arrival", path(T, [(a, 560, 640, 1080), (b, 540, 700, 960)]), i, _colour.DAY, 0.85), 420, 0.6, True)
    ink.clear(i)
    typed("The problem: nothing had caught it.", 64, kit.H - 150, 96, T, word("x4", "nothing") - 0.5, YEL)
    tag(T, a, "Real photograph, NASA, 14 September 1998")
    return ink.onto(f)


# ---------------------------------------------------------------- India's first try
def india(T, a, b, i):
    f = shade(pic("pslv", path(T, [(a, 715, 640, 1420), (b, 715, 500, 1240)]), i), 330, 0.5)
    ink.clear(i)
    typed("India’s first spacecraft to Mars", 64, 150, 80, T, word("i1", "india") - 0.3)
    typed("2013 to 2014", 64, 246, 72, T, word("i1", "india") + 0.3, YEL)
    tag(T, a, "Real photograph, ISRO: the launch, 5 November 2013")
    return ink.onto(f)


def asleep(T, a, b, i):
    """Mars comes closer; two days before, four seconds of fire."""
    w, d = word("i2", "woke") - 0.2, word("i2", "days", 1) - 0.4
    k = clamp((T - a) / (b - a))
    f = develop_colour(disc(sky(T), 1420, 560, 150 + 190 * k, (-0.7, -0.4)), i, _colour.DAY)
    ink.clear(i)
    typed("the engine: asleep for 300 days", 64, 160, 78, T, a + 0.3)
    typed("2 days before Mars:", 64, 420, 72, T, d)
    typed("4 seconds, just to ask", 64, 530, 92, T, w + 0.5, YEL)
    typed("Do you still work?", 64, 650, 72, T, word("i2", "still") - 0.5)
    tag(T, a, "Mars: real picture, NASA. The test: ISRO, 22 September 2014, 3.97 seconds")
    return ink.onto(f)


def firsttry(T, a, b, i):
    f = shade(develop_colour(SPACE["firstpicture"].at(*path(T, [(a, 543, 330, 1080), (b, 560, 640, 980)])), i, _colour.DAY), 420, 0.75, True)
    ink.clear(i)
    typed("In orbit around Mars", 64, kit.H - 210, 100, T, word("i3", "india") - 0.3)
    typed("on the first try, 24 September 2014", 64, kit.H - 125, 62, T, word("i3", "india") + 0.4, YEL)
    tag(T, a, "Real picture, ISRO: one of the first that India’s spacecraft took of Mars")
    return ink.onto(f)


# ---------------------------------------------------------------- the lesson
def ownmistake(T, a, b, i):
    w, n = word("e2", "what") - 0.25, word("e2", "never") - 0.2
    f = rebuilt_low(T, a, b, i, True)[0]
    s = word("e1", "hundred") - 0.3
    typed("My own mistake:", 64, 150, 66, T, word("e1", "own") - 0.3, WHT, "l", 1 - ease(w - 0.3, w, T))
    typed("“170 too low”", 64, 300, 140, T, s, YEL, "l", 1 - ease(w - 0.3, w, T))
    typed("170 what?", 64, 260, 200, T, w, YEL)
    typed("I never said it.", 64, 370, 76, T, n)
    tag(T, a, "Reconstruction, " + MARS + ". Not to scale")
    return ink.onto(f)


def missed(T, a, b, i):
    f = shade(pic("spintest", path(T, [(a, 676, 1130, 1330), (b, 690, 1060, 1180)]), i, _colour.DAY, 0.92), 380, 0.7)
    f = shade(f, 260, 0.5, True)
    ink.clear(i)
    typed("170 kilometres", 64, 180, 130, T, word("e3", "kilomet") - 0.3, YEL)
    typed("226 planned, 57 flown", 64, 290, 66, T, word("e3", "kilomet") + 0.4)
    tag(T, a, "Real photograph, NASA, 16 November 1998")
    return ink.onto(f)


def inwhat(T, a, b, i):
    f = limb(path(T, [(a, 728, 470, 1420), (b, 720, 500, 1300)]), 0.75)
    f, _ = rebuilt_hero(T, f, 1450, 560, 760, -7)
    f = develop_colour(f, i, _colour.DAY)
    ink.clear(i)
    typed("a number?", 64, 300, 110, T, word("e4", "number") - 0.3)
    typed("In what?", 64, 520, 210, T, word("e4", "what") - 0.25, YEL)
    typed("Ask it out loud.", 64, 660, 96, T, word("e4", "loud") - 0.5)
    tag(T, a, "Reconstruction, " + MARS)
    return ink.onto(f)


def your(T, a, b, i):
    f, p = heights(T, i, 2, 1.0, 0.42, False)
    limit(T, a - 3)
    both(p[1], 1, 1)
    s = word("e5", "choose") - 0.6
    asked(T, "?", "Did you catch it?" if T < s else "A or B?", a + 0.1 if T < s else s)
    return ink.onto(f)


def ending(T, a, b, i):
    s = word("e6", "braking") - 0.3
    f = shade(pic("chandrayaan", path(T, [(a, 610, 520, 1215), (b, 640, 480, 1010)]), i, _colour.DAY, 0.85), 340, 0.65)
    ink.clear(i)
    typed("Next: Chandrayaan-2", 64, 170, 100, T, a + 0.3)
    typed("It braked too well.", 64, 275, 72, T, s, YEL)
    tag(T, a, "Real photograph, ISRO, July 2019")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, hook),
    ("o2", 0.25, low),
    ("o3", 0.3, caught),
    ("o4", 0.35, mistake),
    ("q1", 0.3, first),
    ("q2", 0.15, second),
    ("q3", 0.15, third),
    ("q4", 0.35, cards),
    ("d1", 0.5, ready),
    ("d2", 0.4, braking),
    ("d3", 0.4, behind),
    ("d5", 0.4, clue),
    ("d6", 0.3, never),
    ("s1", 0.5, wing),
    ("s2", 0.35, sunlight),
    ("s3", 0.35, wheels),
    ("s4", 0.3, often),
    ("s5", 0.35, drift),
    ("a1", 0.5, number),
    ("a3", 0.35, pushes),
    ("a4", 0.35, rule),
    ("a5", 0.4, apart),
    ("b1", 0.5, noticed),
    ("b2", 0.35, april),
    ("b3", 0.3, emails),
    ("b4", 0.4, sent),
    ("b5", 0.3, unknown),
    ("v1", 0.5, incharge),
    ("v2", 0.35, falling),
    ("v4", 0.35, choose),
    ("v6", 0.35, vote),
    ("w1", 0.5, talk),
    ("w2", 0.4, hour),
    ("w3", 0.3, notime),
    ("w4", 0.5, after),
    ("w5", 0.5, unseen),
    ("x1", 0.5, twodays),
    ("x2", 0.35, lengths),
    ("x3", 0.4, said),
    ("x4", 0.3, nothing),
    ("i1", 0.5, india),
    ("i2", 0.35, asleep),
    ("i3", 0.35, firsttry),
    ("e1", 0.5, ownmistake),
    ("e3", 0.4, missed),
    ("e4", 0.35, inwhat),
    ("e5", 0.4, your),
    ("e6", 0.35, ending),
]
