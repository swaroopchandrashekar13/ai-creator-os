"""The film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

Positions on a photograph are in that photograph's own pixels; M() turns them into screen positions."""

from pathlib import Path

from ... import colour as _colour
from ... import scenes as _scenes
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403
from ...scenes import Joint, Still

BASED_ON = (_colour, _scenes)
PHOTOS = Path(__file__).parent / "photos"
SCENES = Path(__file__).parent / "scenes"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
ICE, HOT, SOOT = (150, 205, 235), (255, 150, 60), (24, 22, 22)

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg") for n in ("ice", "crew", "launch", "crawler", "smoke", "control", "tracks", "frame70")}
P["flame"] = ColourPhoto(PHOTOS / "flame.jpg", sharpen=0.0)
P["commission"] = ColourPhoto(PHOTOS / "commission.jpg", sat=0.0)
_s = P["control"].m[0]  # the monitor shows the shuttle breaking up; that is not ours to show
_s[452:572, 580:702] = cv2.GaussianBlur(_s[452:572, 580:702], (0, 0), 22)
P["control"].m = [_s, *(cv2.pyrDown(_s),) * (len(P["control"].m) > 1)]
DOC = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.0, con=1.0, lift=-14, sharpen=0.1) for n in ("fax", "joint")}
ROOM = {n: Still(SCENES / f"{n}.jpg") for n in ("wide", "wide_muted", "phone", "mute", "mute_off", "hat", "pencil", "clock", "hat_tall", "phone_tall")}
JOINT = Joint(SCENES / "joint")
LOWER, UPPER = (cv2.imread(str(SCENES / f"st_{n}.webp"), cv2.IMREAD_UNCHANGED) for n in ("lower", "upper"))
ink = INK

_b = cv2.GaussianBlur(cv2.resize(P["ice"].m[0][500:1214], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 16)
BD = ColourPhoto.__new__(ColourPhoto)
BD.m, BD.h, BD.w = [_b], 360, 640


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


def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def board(T, i, dark=0.26):
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 470), i, NIGHT, dark)


def paper(n, cam, i, dark=1.0):
    """A page of the report, lying on the desk."""
    return develop_colour(DOC[n].at(*cam), i, _colour.DAY, dark)


def strip(T, a):
    """A dark strip under the label, where the picture is a white page."""
    ink.fill(np.array([(0, H - 112), (W, H - 112), (W, H), (0, H)], float), (20, 20, 22), 0.62 * ease(a + 0.2, a + 0.7, T))


def rebuilt(n, cam, i, dark=1.0, dx=0.0, dy=0.0):
    """A reconstruction, printed like the photographs so that the film keeps one look. Its label tells them apart."""
    return develop_colour(ROOM[n].at(*cam, dx, dy), i, _colour.DAY, dark)


def fired(T, i, cam, **how):
    return develop_colour(JOINT.frame(T, cam=cam, **how), i, _colour.DAY, 1.04)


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


def sheet(i, shade=1.0):
    """An empty page: cream paper under a desk lamp."""
    f = np.full((H, W, 3), (206, 222, 230), np.uint8)
    return develop_colour(f, i, _colour.DAY, shade)


def mix(a, b, k):
    return a if k <= 0 else b if k >= 1 else cv2.addWeighted(a, 1 - k, b, k, 0)


def deg(c):
    return f"{c} °C".replace("-", "−")


def rect(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)


def loop(p):
    p = np.asarray(p, float)
    return np.concatenate([p, p[:1]])


# ---------------------------------------------------------------- the first fifteen seconds
def hook(T, a, b, i):
    """One second and a half of what went wrong, then the real morning."""
    c = word("o1", "engineers") - 0.35
    if T < c:
        cam = path(T, [(a, 720, 398, 1420), (c, 700, 388, 1040)])
        f = fired(T, i, cam, gap=0.4 + 0.6 * ease(-0.2, 0.6, T), fire=1.0, through=ease(0.1, 1.0, T), lamp=0.17)
        ink.clear(i)
        tag(T, a - 1, "Reconstruction of the seal inside Challenger’s rocket")
        return ink.onto(f)
    cam = path(T, [(c, 700, 850, 1150), (b, 660, 800, 1020)])
    f = pic("ice", cam, i, dark=0.92)
    ink.clear(i)
    n = word("o1", "no") - 0.05
    ink.text("No.", 1430, 560, 260, WHT, 1, "type", "m", ease(n, n + 0.12, T))
    tag(T, c - 0.6, "Real photograph, NASA. Ice on Challenger’s launch pad, 28 January 1986")
    return ink.onto(f)


def yes(T, a, b, i):
    f = pic("launch", path(T, [(a, 640, 420, 1180), (b, 630, 380, 1060)]), i, dark=0.90)
    ink.clear(i)
    n = word("o2", "yes") - 0.05
    typed("30 minutes later", 130, 190, 84, T, a + 0.1)
    ink.text("Yes.", 1430, 560, 260, WHT, 1, "type", "m", ease(n, n + 0.12, T))
    tag(T, a - 0.5, "Real photograph, NASA. Challenger, 28 January 1986")
    return ink.onto(f)


CLOCK = (880, 495, 306)  # the middle of its face in the picture, and how far the numbers' outer ring is


def hands(cam, minutes):
    """The clock's hands, in three dimensions as far as anyone can tell: they throw a small shadow."""
    k = W / cam[2]
    c = M(cam, [CLOCK[:2]])[0]
    r = CLOCK[2] * k
    m, h = 2 * math.pi * minutes / 60, 2 * math.pi * (8 + minutes / 60) / 12
    for off, col, al in (((7 * k, 9 * k), (30, 26, 22), 0.30), ((0, 0), (22, 22, 24), 1.0)):
        for v, ln, wd in ((h, 0.52, 15), (m, 0.80, 10)):
            u, n = np.array([math.sin(v), -math.cos(v)]), np.array([math.cos(v), math.sin(v)])
            o = c + np.array(off)
            ink.fill(np.array([o - 0.13 * r * u - wd * k * 0.5 * n, o + ln * r * u - wd * k * 0.35 * n, o + ln * r * u + wd * k * 0.35 * n, o - 0.13 * r * u + wd * k * 0.5 * n]), col, al)
        ink.c.new_path()
        ink.c.arc(*(c + np.array(off)), 17 * k, 0, 6.29)
        ink.c.set_source_rgba(*[q / 255 for q in col], al)
        ink.c.fill()


def asked(T, n, s, t0):
    """A question to keep in mind: the number, then the question."""
    k = ease(t0, t0 + 0.3, T)
    ink.fill(rect(0, H - 300, W, 300), (12, 12, 14), 0.62 * k)
    ink.text(str(n), 150, H - 128, 150, RED, 1, "type", "m", k)
    ink.text(s, 250, H - 140, 84, WHT, 1, "type", "l", k)


def first(T, a, b, i):
    cam = path(T, [(a, 880, 560, 1500), (b, 880, 560, 1380)])
    f = rebuilt("clock", cam, i, 0.95)
    ink.clear(i)
    hands(cam, 30 + 30 * ease(a + 0.3, b - 0.2, T))
    asked(T, 1, "What happened in those 30 minutes?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def second(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    strip_plot(T, 470, damaged=a - 1)
    asked(T, 2, "What was missing from the evidence?", a + 0.1)
    return ink.onto(f)


def third(T, a, b, i):
    f = pic("ice", path(T, [(a, 720, 1000, 900), (b, 720, 960, 820)]), i, dark=0.85)
    ink.clear(i)
    asked(T, 3, "Would you have noticed?", a + 0.1)
    tag(T, a, "Real photograph, NASA. 28 January 1986")
    return ink.onto(f)


def cards(T, a, b, i):
    """Four pieces of evidence, face down, and the choice at the end of them."""
    f = develop_colour(cv2.GaussianBlur(ROOM["pencil"].at(1150, 640, 900), (0, 0), 14), i, _colour.DAY, 0.55)
    ink.clear(i)
    for n in range(4):
        t = word("q4", "evidence") - 0.2 + 0.28 * n
        k = ease(t, t + 0.35, T)
        x, y = 250 + 370 * n, 250 + 24 * (1 - k)
        ink.fill(rect(x + 10, y + 14, 310, 400), (0, 0, 0), 0.35 * k)
        ink.fill(rect(x, y, 310, 400), (232, 226, 210), k)
        ink.fill(rect(x, y, 310, 12), RED, k)
        ink.text("EVIDENCE", x + 155, y + 90, 46, RED, 1, "label", "m", k, shadow=0.0)
        ink.text(str(n + 1), x + 155, y + 270, 190, (34, 32, 34), 1, "type", "m", k, shadow=0.0)
    d = word("q4", "decide") - 0.1
    typed("Launch, or wait?", 960, 850, 120, T, d, WHT, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 1: the rubber ring
def boosters(T, a, b, i):
    cam = path(T, [(a, 612, 520, 1150), (word("r1", "utah") + 1.0, 608, 440, 520), (b, 608, 440, 470)])
    f = pic("crawler", cam, i)
    ink.clear(i)
    w = word("r1", "white") - 0.2
    for x in (580, 637):
        ink.line(M(cam, smooth(loop([(x - 11, 520), (x - 11, 372), (x, 344), (x + 11, 372), (x + 11, 520)]))), ease(w, w + 0.7, T), YEL, 9)
    p = word("r1", "pieces") - 0.2
    for k, y in enumerate((408, 445, 482)):
        for x in (580, 637):
            ink.line(M(cam, [(x - 17, y), (x + 17, y)]), ease(p + 0.12 * k, p + 0.3 + 0.12 * k, T), RED, 10)
    tag(T, a, "Real photograph, NASA. Challenger, 22 December 1985")
    return ink.onto(f)


def seen(p):
    """A point of the two rocket pieces, in metres, on their picture: the camera of scenes/src/stack.py."""
    eye, aim = np.array([1.3, -12.0, 3.0]), np.array([0.0, 0.0, -0.05])
    z = (aim - eye) / np.linalg.norm(aim - eye)
    x = np.cross(z, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    y = np.cross(x, z)
    q = np.asarray(p, float) - eye
    s = 74 / 36 * 1920 / (q @ z)
    return np.stack([960 + (q @ x) * s, 540 - (q @ y) * s], 1)


def stack(T, a, b, i):
    """Two pieces of the rocket, and the ring that has to close the joint between them."""
    r, w = word("r2", "rubber") - 0.2, word("r2", "around") + 0.5
    d = ease(w + 0.1, b + 0.1, T)
    cam = path(T, [(a, 960, 560, 1900), (r, 960, 610, 1620), (b, 960, 600, 1500)])
    f = np.empty((1080, 1920, 3), np.uint8)
    f[:] = np.linspace((30, 22, 17), (14, 11, 9), 1080).astype(np.uint8)[:, None]
    for m, dy in ((LOWER, 0), (UPPER, -300 * (1 - d))):
        q = cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, dy]]), (1920, 1080), flags=cv2.INTER_LINEAR) if dy else m
        al = cv2.merge([q[..., 3]] * 3)
        f = cv2.add(cv2.multiply(q[..., :3], al, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(al), scale=1 / 255))
    s = W / cam[2]
    f = cv2.warpAffine(f, np.float32([[s, 0, W / 2 - s * cam[0]], [0, s, H / 2 - s * cam[1]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    f = develop_colour(f, i)
    ink.clear(i)
    k = ease(r, w, T)
    if k > 0 and d < 0.5:
        v = np.linspace(-1.35, -1.35 + 2 * math.pi, 160)
        ink.line(M(cam, seen(np.stack([1.79 * np.cos(v), 1.79 * np.sin(v), np.full(160, 0.06)], 1))), k, YEL, 11, 1 - 2 * d, 0)
    typed("the rubber ring", *M(cam, [(960, 520)])[0], 60, T, r + 0.3, YEL, "m", 1 - ease(w, w + 0.3, T))
    tag(T, a, "Reconstruction, simplified. The ring is drawn thicker than it was")
    return ink.onto(f)


def pencil(T, a, b, i):
    f = rebuilt("pencil", path(T, [(a, 880, 495, 1700), (b, 840, 500, 1480)]), i, dx=-16 + 32 * T / b)
    ink.clear(i)
    typed("the ring: 7 mm", 130, 180, 72, T, a + 0.4)
    typed("a pencil", 1290, 940, 72, T, word("r3", "pencil") - 0.3)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def gap(T, a, b, i):
    """Fire on the left, the outside on the right. The metal opens; the ring follows it and closes the way."""
    l, g, s = word("g1", "lights") - 0.2, word("g1", "bends") - 0.1, word("g2", "spring") - 0.1
    o = word("g1", "opens") + 0.2
    cam = path(T, [(a, 720, 405, 1440), (g, 715, 402, 1330), (o, 700, 390, 1080), (b, 700, 390, 1000)])
    f = fired(T, i, cam, gap=ease(g, o, T), spring=ease(s, s + 0.45, T), fire=ease(l, l + 0.7, T), lamp=0.42 - 0.12 * ease(l, l + 0.7, T))
    ink.clear(i)
    al = 1 - ease(g - 0.2, g + 0.4, T)
    for u, v, t in ((0.235, 0.30, "inside the rocket"), (0.80, 0.30, "outside"), (0.495, 0.86, "the rubber ring")):
        typed(t, *JOINT.to(cam, u, v), 56, T, a + 0.4, WHT, "m", al)
    x, y = JOINT.to(cam, 0.495, 0.76)
    ink.arrow((x, y + 30), (x, y - 14), al * ease(a + 0.5, a + 0.8, T), 0, WHT, 7, 24, al)
    q = o - 0.4
    x, y = JOINT.to(cam, 0.70, 0.34)
    typed("the gap", x, y, 60, T, q, WHT, "m", 1 - ease(s - 0.2, s + 0.1, T))
    ink.arrow((x, y + 18), (x, y + 92), ease(q + 0.2, q + 0.5, T), 0, WHT, 7, 24, 1 - ease(s - 0.2, s + 0.1, T))
    e = word("g2", "close") - 0.1
    typed("closed", *JOINT.to(cam, 0.70, 0.34), 60, T, e, YEL, "m")
    tag(T, a, "Reconstruction, simplified: one of two rings, much enlarged")
    return ink.onto(f)


def slow(T, a, b, i):
    """The same moment twice, side by side. The Commission's tests: rubber at 75 °F answers five times faster than at 30 °F."""
    w, c = starts("g3") + 0.1, starts("g4") + 0.1
    p = (712, 392, 660)
    f = np.zeros((H, W, 3), np.uint8)
    f[:, :955] = JOINT.frame(T, gap=ease(w, w + 0.7, T), spring=ease(w + 0.45, w + 0.95, T), fire=0.9, cam=p, size=(955, H), lamp=0.36)
    k = ease(c - 0.7, c - 0.2, T)
    if k > 0:
        o = JOINT.frame(T + 9, gap=ease(c, c + 0.7, T), spring=0.22 * ease(c + 0.7, c + 4, T), fire=0.9, through=ease(c + 0.45, c + 1.7, T), cam=p, size=(955, H), lamp=0.36)
        f[:, 965:] = cv2.convertScaleAbs(o, alpha=k)
    f = develop_colour(f, i)
    ink.clear(i)
    ink.fill(rect(0, H - 250, W, 250), (10, 10, 12), 0.55 * ease(a, a + 0.4, T))
    for x, t, s, s2, col in ((478, w, deg(24), "75 °F", YEL), (1442, c - 0.4, deg(-1), "30 °F", ICE)):
        typed(s, x - 20, H - 120, 104, T, t, col, "r")
        typed(s2, x + 20, H - 120, 60, T, t, DIM, "l")
    typed("5 times slower", 1442, 190, 92, T, word("g4", "five") - 0.1, WHT, "m")
    tag(T, a, "Reconstruction. Temperatures and speed: tests in the Commission’s report, chapter 4")
    evidence(T, word("g4", "slower") + 0.3, 1, "Cold rubber is slow", "Tests for the Presidential Commission, 1986")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 2: the soot
def earlier(T, a, b, i):
    f = fired(T, i, path(T, [(a, 730, 400, 1250), (b, 740, 396, 1080)]), gap=0.35, lamp=0.46)
    ink.clear(i)
    typed("January 1985", 130, 190, 92, T, a + 0.4)
    typed(f"The ring was at {deg(12)} (53 °F).", 130, 290, 60, T, word("s1", "coldest") - 0.1)
    tag(T, a, "Reconstruction, simplified")
    return ink.onto(f)


def soot(T, a, b, i):
    """The reconstruction, then the Commission's own drawing with the same place marked."""
    c, p = word("s2", "hot") - 0.3, word("s2", "past") - 0.4
    s = word("s2", "soot") - 0.4
    if T < c:
        cam = path(T, [(a, 740, 396, 1080), (s, 790, 392, 800), (c, 800, 392, 720)])
        f = fired(T, i, cam, gap=0.35, lamp=0.46, soot=ease(s, s + 0.9, T))
        ink.clear(i)
        typed("soot", *JOINT.to(cam, 0.70, 0.30), 72, T, s + 0.3, WHT, "m")
        x, y = JOINT.to(cam, 0.68, 0.33)
        ink.arrow((x, y), (x - 60, y + 95), ease(s + 0.4, s + 0.7, T), 0, WHT, 8, 26)
        tag(T, a - 1, "Reconstruction, simplified")
        return ink.onto(f)
    cam = path(T, [(c, 262, 326, 440), (b, 250, 322, 330)])
    f = paper("joint", cam, i, 0.86)
    ink.clear(i)
    r = np.random.default_rng(5)
    for _ in range(150):
        x, y = M(cam, [(r.normal(240.5, 1.6), r.uniform(311.5, 331.5))])[0]
        dot((x, y), r.uniform(7, 17) * 330 / cam[2], (14, 13, 13), 0.55)
    ink.ring(*M(cam, [(242, 305)])[0], 40 * 330 / cam[2], 40 * 330 / cam[2], 1, RED, 11, tilt=0)
    for u, v, txt, col in ((262, 297, "the ring", RED), (262, 326, "the soot", (30, 28, 28))):
        x, y = M(cam, [(u, v)])[0]
        ink.fill(rect(x - 20, y - 74, 60 + 38 * len(txt), 104), (226, 222, 210), 0.92)
        ink.text(txt, x, y, 72, col, 1, "type", shadow=0.0)
    strip(T, c - 1)
    tag(T, c - 1, "The real drawing of the joint, from the Commission’s report. Soot added by us")
    evidence(T, p, 2, "Hot gas had got past a ring", "Presidential Commission, 1986. Flight 51-C")
    return ink.onto(f)


def memo(T, a, b, i):
    f = sheet(i, 0.94)
    ink.clear(i)
    n, m, s = word("b1", "roger") - 0.2, word("b1", "wrote") - 0.2, word("b1", "loss") - 0.4
    k = (34, 32, 34)
    typed("Roger Boisjoly, engineer", 230, 260, 70, T, n, k)
    typed("31 July 1985", 230, 350, 56, T, m, (110, 104, 98))
    typed("“The result would be", 230, 560, 84, T, m + 0.9, k)
    typed("a catastrophe of the highest order -", 230, 680, 84, T, m + 1.3, k)
    ink.text("loss of human life.”", 230, 800, 84, (196, 44, 36), 1, "type", "l", ease(s, s + 0.45, T), 0.0)
    strip(T, a)
    tag(T, a, "Quoted from his memo, in the Commission’s report. The page is drawn")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 3: the forecast
def weather(T, a, b, i):
    f = pic("ice", path(T, [(a, 880, 1000, 760), (b, 870, 1010, 700)]), i, NIGHT, 0.80)
    ink.clear(i)
    tag(T, a, "Real photograph, NASA, darkened. Ice on the launch pad")
    return ink.onto(f)


def meeting(T, a, b, i):
    f = rebuilt("wide", path(T, [(a, 880, 495, 1740), (b, 900, 510, 1420)]), i, dx=-26 + 52 * T / b)
    ink.clear(i)
    typed("27 January 1986", 130, 180, 80, T, word("k2", "twenty") - 0.1)
    typed("8:45 pm in Florida, 6:45 in Utah", 130, 270, 60, T, word("k2", "quarter") - 0.1, YEL)
    typed("on the line: NASA, in Alabama and Florida", 130, 350, 50, T, word("k2", "phone") - 0.1)
    tag(T, a, "Reconstruction. The company’s meeting room in Utah")
    return ink.onto(f)


def TY(c):
    return 740 - (c + 12) * 16.5


def thermo(T, a, b, i):
    f = pic("ice", path(T, [(a, 560, 420, 900), (b, 590, 440, 820)]), i, NIGHT, 0.40)
    ink.clear(i)
    e, w, d = word("k3", "eight") - 0.3, word("k4", "twelve") - 0.3, starts("k5")
    x, t = 560, np.linspace(0, 6.283, 40)
    top = TY(12 - 20 * ease(a + 0.2, e + 0.4, T))
    ink.fill(rect(x - 24, top, 48, 800 - top), ICE, 0.9)
    ink.fill(np.stack([x + 66 * np.cos(t), 840 + 66 * np.sin(t)], 1), ICE, 0.9)
    ink.line([(x - 38, 790), (x - 38, 200), (x, 162), (x + 38, 200), (x + 38, 790)], 1, WHT, 8)
    ink.ring(x, 840, 80, 80, 1, WHT, 8, tilt=0)
    typed(deg(-8), 690, TY(-8) + 40, 116, T, e, ICE)
    typed("tonight’s forecast (18 °F)", 1010, TY(-8) + 32, 56, T, e + 0.3)
    typed(deg(12), 690, TY(12) + 40, 116, T, w, YEL)
    typed("the coldest ring so far (53 °F)", 1010, TY(12) + 32, 56, T, w + 0.3)
    ink.line([(x - 90, TY(12)), (x + 90, TY(12))], ease(w, w + 0.4, T), YEL, 9, 1, 0)
    typed("The engineers: wait for this", 1010, TY(12) + 110, 56, T, d + 0.2, YEL)
    tag(T, a, "Real photograph behind, NASA, darkened")
    evidence(T, d + 0.9, 3, "Tomorrow: colder than ever", "Forecast and advice as given to the Commission", x=1010, y=790)
    return ink.onto(f)


def pushback(T, a, b, i):
    f = rebuilt("phone", path(T, [(a, 880, 480, 1700), (b, 890, 425, 1440)]), i, 0.92, dx=-22 + 44 * T / b)
    ink.clear(i)
    p, w = word("k6", "appalled") - 0.1, word("k7", "warm") - 0.3
    typed("“appalled”", 130, 210, 120, T, p, WHT, al=1 - ease(w - 0.8, w - 0.4, T))
    typed("a NASA manager, as witnesses remembered it", 130, 290, 48, T, p + 0.4, DIM, al=1 - ease(w - 0.8, w - 0.4, T))
    typed(f"{deg(24)} (75 °F)", 130, 210, 110, T, w, YEL)
    typed("a warm day, a damaged ring", 130, 285, 50, T, w + 0.5)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def mute(T, a, b, i):
    m = word("k8", "mute") + 0.05
    cam = path(T, [(a, 980, 470, 1500), (m, 1000, 430, 1150), (b, 1010, 420, 1060)])
    k = ease(m, m + 0.07, T)
    f = ROOM["mute_off"].at(*cam)
    f = develop_colour(mix(f, ROOM["mute"].at(*cam), k), i, _colour.DAY, 1.0)
    ink.clear(i)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


# ---------------------------------------------------------------- the chart: one line, from cold to warm
BAD = [53, 57, 58, 63, 70, 70, 75]  # °F, flights that came back with a damaged ring: figure 6 of the report
GOOD = [66, 67, 67, 67, 68, 69, 70, 70, 72, 73, 75, 76, 76, 78, 79, 80, 81]  # figure 7: the flights without damage
MORNING = -2.2  # °C: the Commission's estimate for the ring at launch was 28 °F, give or take five
C = lambda f: (f - 32) / 1.8


def XC(c, low=10.5):
    return 200 + (c - low) / (28.4 - low) * 1520


def dot(p, r, col, al=1.0):
    ink.c.new_path()
    ink.c.arc(p[0], p[1], r * 1.16, 0, 6.29)
    ink.c.set_source_rgba(0.05, 0.05, 0.06, 0.85 * al)
    ink.c.fill()
    ink.c.new_path()
    ink.c.arc(p[0], p[1], r, 0, 6.29)
    ink.c.set_source_rgba(*[v / 255 for v in col], al)
    ink.c.fill()


def strip_plot(T, y, damaged, fine=None, low=10.5, ends_=None, al=1.0):
    """Every flight on one line. Damaged above it, undamaged below it. Nothing else to read."""
    r = 21 - 4 * clamp((10.5 - low) / 14)
    ink.line([(150, y), (1770, y)], ease(damaged - 0.6, damaged, T), WHT, 6, al, 0)
    for flights, t0, sg, col, step in ((BAD, damaged, -1, RED, 0.10), (GOOD, fine, 1, WHT, 0.06)):
        n = {}
        for j, f in enumerate(flights):
            if t0 is None:
                break
            k = n[f] = n.get(f, 0) + 1
            dot((XC(C(f), low), y + sg * (18 + r + (k - 1) * 2.35 * r)), r, col, al * ease(t0 + step * j, t0 + step * j + 0.35, T))
    if ends_:
        typed("cold", 200, y + 100, 64, T, ends_[0], ICE, "m", al)
        typed("warm", 1720, y + 100, 64, T, ends_[1], HOT, "m", al)


def call(T, f, s, y, t0, al=1.0, low=10.5):
    """Point at one flight."""
    x = XC(C(f), low)
    ink.arrow((x, y - 150), (x, y - 78), ease(t0, t0 + 0.35, T), 0, YEL, 8, 26, al)
    typed(s, x, y - 178, 84, T, t0, YEL, "m", al)


SOURCE = "Redrawn from the Commission’s report, figures 6 and 7. The chart was made after the accident"


def source(T, a):
    ink.text(SOURCE, 64, H - 40, 32, WHT, 1, "label", alpha=0.75 * ease(a, a + 0.5, T))


def chart(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    y, d = 640, word("v2", "dot") - 0.2
    strip_plot(T, y, d, ends_=(word("v2", "cold") - 0.1, word("v2", "warm") - 0.1))
    typed("Every dot: a flight with a damaged ring", 960, 960, 60, T, d + 0.5, WHT, "m")
    t = word("v5", "tomorrow") - 0.1
    call(T, 53, deg(12), y, word("v3", "twelve") - 0.3, 1 - ease(t - 0.5, t - 0.1, T))
    call(T, 75, deg(24), y, word("v4", "twenty") - 0.3, 1 - ease(t - 0.5, t - 0.1, T))
    ink.arrow((150, y), (30, y), ease(t, t + 0.6, T), 0, ICE, 12, 44)
    typed(f"tomorrow: {deg(-8)} overnight", 60, y - 130, 64, T, t + 0.2, ICE)
    evidence(T, a + 0.3, 4, "The flights they compared", "Presidential Commission, 1986, chapter 6")
    source(T, a)
    return ink.onto(f)


def vote(T, a, b, i):
    """The evidence stays on the table while you decide."""
    f = board(T, i, 0.22)
    ink.clear(i)
    l, w, e = word("v6", "launch") - 0.1, word("v6", "wait") - 0.1, ends("v7") + 0.25
    strip_plot(T, 640 - 330 * ease(a, a + 0.8, T), a - 2, ends_=(a - 2, a - 2))
    c = starts("v8")
    for t, x, s in ((l, 200, "Launch"), (w, 1120, "Wait")):
        k = ease(t, t + 0.4, T)
        ink.fill(rect(x, 590, 600, 240), (232, 226, 210), 0.10 * k)
        ink.line(loop(rect(x, 590, 600, 240)), k, WHT, 7, 1, 0)
        typed(s, x + 300, 750, 130, T, t, WHT, "m")
    left = 5 - (T - e)
    if T > e - 0.3 and left > 0:
        v = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(left / 5), 70)
        ink.line(np.stack([960 + 84 * np.cos(v), 710 + 84 * np.sin(v)], 1), 1, YEL, 10, ease(e - 0.3, e, T), 0)
        ink.text(str(int(math.ceil(min(5, left)))), 960, 742, 90, YEL, 1, "type", "m", ease(e - 0.3, e, T))
    typed("Write it in the comments first", 960, 960, 76, T, c, YEL, "m")
    source(T, a - 2)
    return ink.onto(f)


# ---------------------------------------------------------------- thirty minutes
def half(T, a, b, i):
    cam = path(T, [(a, 880, 500, 1500), (b, 880, 497, 1180)])
    f = rebuilt("clock", cam, i)
    ink.clear(i)
    t = word("h1", "turned") - 0.1
    hands(cam, 30 + 5 * ease(a, t, T) + 25 * ease(t, t + 1.5, T))
    tag(T, a, "Reconstruction. Utah time")
    return ink.onto(f)


def argue(T, a, b, i):
    f = rebuilt("wide_muted", path(T, [(a, 1000, 520, 1500), (b, 960, 560, 1180)]), i, 0.92, dx=24 - 48 * T / b)
    ink.clear(i)
    typed("Roger Boisjoly and Arnie Thompson, engineers", 130, 180, 56, T, a + 0.5)
    tag(T, a, "Reconstruction. From their testimony, February 1986")
    return ink.onto(f)


def hat(T, a, b, i):
    o, p = word("h4", "take") - 0.1, word("h4", "put") - 0.1
    f = rebuilt("hat", path(T, [(a, 880, 480, 1740), (b, 850, 462, 1540)]), i, dx=-24 + 48 * T / b)
    ink.clear(i)
    k = 1 - ease(o - 0.6, o - 0.2, T)
    typed("Bob Lund", 130, 180, 80, T, word("h3", "bob") - 0.1, al=k)
    typed("head of engineering", 130, 260, 56, T, word("h3", "head") - 0.1, al=k)
    typed("“take off his engineering hat", 130, 180, 76, T, o)
    typed("and put on his management hat”", 130, 280, 76, T, p)
    tag(T, a, "Reconstruction. The words are from Boisjoly’s testimony, February 1986")
    return ink.onto(f)


def four(T, a, b, i):
    """Four managers and ten engineers took part."""
    f = board(T, i)
    ink.clear(i)
    m, e = word("h5", "managers") - 0.2, word("h5", "engineers") - 0.2
    for n in range(4):
        dot((690 + 180 * n, 340), 52, WHT, ease(m, m + 0.4, T))
    typed("4 managers decided", 960, 500, 76, T, m + 0.2, WHT, "m")
    for n in range(10):
        dot((420 + 120 * n, 700), 34, YEL, 0.45 * ease(e, e + 0.4, T) + 0.55 * ease(m, m + 0.4, T) * (1 - ease(e, e + 0.6, T)))
    typed("10 engineers were not asked again", 960, 840, 76, T, e + 0.4, YEL, "m")
    ink.text("Numbers from the Commission’s report, chapter 5", 64, H - 40, 32, WHT, 1, "label", alpha=0.75 * ease(a, a + 0.5, T))
    return ink.onto(f)


def fax(T, a, b, i):
    t, s = word("f2", "temperature") - 0.4, starts("f2")
    cam = path(T, [(a, 592, 480, 1170), (t, 575, 308, 1080), (b, 575, 300, 1000)])
    f = paper("fax", cam, i, 0.90)
    ink.clear(i)
    ink.line(M(cam, [(122, 192), (1000, 190)]), ease(t + 0.3, t + 1.3, T), RED, 11, shadow=0)
    strip(T, a)
    tag(T, s - 0.8, "The real fax they sent, 27 January 1986. From the Commission’s report")
    return ink.onto(f)


def refuse(T, a, b, i):
    f = sheet(i, 0.90)
    ink.clear(i)
    k = (46, 44, 48)
    ink.line([(360, 600), (1560, 600)], 1, k, 7, shadow=0)
    typed("Allan McDonald", 360, 690, 76, T, word("f3", "allan") - 0.2, k)
    typed("the company’s man at the launch site", 360, 770, 54, T, word("f3", "allan") + 0.4, (110, 104, 98))
    ink.text("not signed", 360, 560, 110, (196, 44, 36), 1, "type", "l", ease(word("f3", "refused") - 0.1, word("f3", "refused") + 0.35, T), 0.0)
    strip(T, a - 1)
    tag(T, a, "A drawing. From his testimony, February 1986")
    return ink.onto(f)


def top(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    n = word("f4", "never") - 0.1
    rows = [("The engineers", "No.", YEL, a + 0.2), ("Their managers", "Yes.", WHT, a + 0.6), ("NASA’s rocket managers", "heard both", WHT, a + 1.0), ("Those who gave the final go", "never told", RED, None)]
    for k, (s, r, c, t) in enumerate(rows):
        y, t = 880 - 215 * k, t if t is not None else word("f4", "final") - 0.4
        typed(s, 220, y, 66, T, t, c if k in (0, 3) else WHT)
        typed(r, 1700, y, 74, T, t + 0.3 if k < 3 else n, c, "r")
        ink.line([(220, y + 38), (1700, y + 38)], ease(t, t + 0.6, T), DIM, 4, 0.6, 0)
    ink.text("From the Commission’s report, chapter 5", 64, H - 40, 32, WHT, 1, "label", alpha=0.75 * ease(a, a + 0.5, T))
    return ink.onto(f)


# ---------------------------------------------------------------- the launch: real pictures only, until the flame has a reason
def cold(T, a, b, i):
    cam = path(T, [(a, 840, 1330, 760), (b, 860, 1000, 700)])
    f = pic("ice", cam, i)
    ink.clear(i)
    typed(f"{deg(2)} (36 °F)", 130, 200, 104, T, word("m1", "two") - 0.1)
    tag(T, a, "Real photograph, NASA. That morning")
    return ink.onto(f)


def liftoff(T, a, b, i):
    f = pic("launch", path(T, [(a, 690, 660, 780), (a + 2.6, 613, 372, 1215), (b + 0.1, 613, 345, 1205)]), i)
    ink.clear(i)
    typed("11:38 am", 130, 190, 92, T, a + 0.3)
    tag(T, a, "Real photograph, NASA. Challenger, 28 January 1986")
    return ink.onto(f)


def puff(T, a, b, i):
    t, j = word("m3", "smoke") - 0.2, word("m3", "joint") - 0.3
    cam = path(T, [(a, 400, 240, 790), (t, 520, 300, 470), (b, 545, 305, 400)])
    f = pic("smoke", cam, i)
    ink.clear(i)
    ink.ring(*M(cam, [(640, 318)])[0], 64 * W / cam[2], 84 * W / cam[2], ease(t, t + 0.6, T), RED, 10, tilt=0)
    ink.line(M(cam, [(398, 302), (598, 302)]), ease(j, j + 0.4, T), YEL, 11)
    typed("the joint", *M(cam, [(402, 288)])[0], 72, T, j + 0.2, YEL)
    tag(T, a, "Real photograph, NASA. Less than three seconds after ignition")
    return ink.onto(f)


def plugged(T, a, b, i):
    """What the Commission thought most likely: burnt fuel filled the gap for a while."""
    s, c = starts("m4"), word("m4", "burnt") - 0.2
    k = ease(c, c + 1.0, T)
    cam = path(T, [(a, 760, 388, 900), (b, 750, 384, 740)])
    f = fired(T, i, cam, gap=1.0, spring=0.1, fire=0.95, through=1 - 0.999 * k if k < 1 else 0.0, lamp=0.30)
    ink.clear(i)
    if k > 0:
        r = np.random.default_rng(9)
        for j in range(int(170 * k)):
            u = r.normal(0.560, 0.030)
            v = r.uniform(0.406, 0.446)
            x, y = JOINT.to(cam, u, v)
            q, z = r.uniform(11, 27) * 740 / cam[2], np.linspace(0, 6.283, 9)[:-1]
            g = r.uniform(22, 66)
            ink.fill(np.stack([x + q * (0.8 + 0.4 * r.random(8)) * np.cos(z), y + 0.7 * q * (0.8 + 0.4 * r.random(8)) * np.sin(z)], 1), (g, g * 0.92, g * 0.86), 0.96)
    typed("burnt fuel", *JOINT.to(cam, 0.60, 0.30), 64, T, c + 0.5, WHT, "m")
    tag(T, a, "Reconstruction of what the investigators thought most likely")
    return ink.onto(f)


def held(T, a, b, i):
    cam = path(T, [(a, 500, 470, 780), (b, 490, 450, 620)])
    f = pic("frame70", cam, i)
    ink.clear(i)
    n = 3 + 55 * clamp((T - a) / max(0.5, b - a - 0.15))
    ink.text(f"{int(n)} seconds", 130, 200, 100, WHT, 1, "type", "l", ease(a, a + 0.3, T))
    tag(T, a, "Real frame from a NASA tracking camera, 28 January 1986. Clock added by us")
    return ink.onto(f)


def flame(T, a, b, i):
    """Four frames of film, printed small on purpose: they are all there is, and enlarging them would only blur them."""
    f = board(T, i, 0.16)
    t = starts("m6") + 0.1
    for k in range(4):
        z = ease(t + 0.28 * k, t + 0.28 * k + 0.2, T)
        if z:
            s = P["flame"].m[0][2:220, [2, 190, 354, 536][k] : [2, 190, 354, 536][k] + 176]
            s = cv2.resize(s, (420, 520), interpolation=cv2.INTER_CUBIC)
            x = 66 + 456 * k
            f[258 : 258 + 520, x : x + 420] = cv2.addWeighted(f[258 : 258 + 520, x : x + 420], 1 - z, s, z, 0)
    ink.clear(i)
    for k, (x, y) in enumerate(((198, 176), (149, 200), (184, 192), (203, 194))):
        ink.ring(66 + 456 * k + x, 258 + y, 62, 50, ease(t + 0.9 + 0.12 * k, t + 1.3 + 0.12 * k, T), RED, 8, tilt=0)
    typed("59 seconds", 66, 190, 100, T, a + 0.2)
    tag(T, a, "Real film frames, NASA")
    return ink.onto(f)


# the seven, from left to right in the photograph: where each face is, and the name
SEVEN = [((370, 640), "Christa McAuliffe"), ((590, 500), "Greg Jarvis"), ((960, 640), "Judy Resnik"), ((1140, 470), "Dick Scobee"), ((1640, 550), "Ron McNair"), ((1890, 420), "Mike Smith"), ((2200, 560), "Ellison Onizuka")]
NAMES = [(330, 930, 0), (600, 990, 1), (820, 930, 0), (1010, 990, 1), (1290, 930, 0), (1470, 990, 1), (1672, 930, 0)]


def lost(T, a, b, i):
    """Mission Control, then the crew. The film does not show the moment itself, and says nothing over their names."""
    c = word("m7", "with") - 0.25
    if T < c:
        f = pic("control", path(T, [(a, 645, 466, 1285), (c, 590, 450, 1060)]), i, dark=1 - ease(c - 0.6, c, T))
        ink.clear(i)
        typed("73 seconds", 1130, 210, 100, T, a + 0.3, al=1 - ease(c - 0.6, c, T))
        tag(T, a, "Real photograph, NASA. Mission Control, Houston, moments later. Screen blurred by us", c)
        return ink.onto(f)
    k = ease(c, c + 1.2, T) * (1 - ease(b - 1.2, b - 0.1, T))
    cam = path(T, [(c, 1238, 800, 2470), (b, 1238, 775, 2330, 0)])
    f = cv2.multiply(pic("crew", cam, i, dark=k), FOOT, scale=1 / 255.0)
    ink.clear(i)
    al = 1 - ease(b - 1.2, b - 0.2, T)
    for j, ((_, name), (x, y, _r)) in enumerate(zip(SEVEN, NAMES)):
        t = c + 1.3 + 0.4 * j
        ink.text(name, x, y, 50, WHT, 1, "type", "m", ease(t, t + 0.7, T) * al)
    ink.text("Real photograph, NASA. The crew at the launch pad, January 1986", 960, 1052, 32, WHT, 1, "label", "m", 0.8 * ease(c + 1.0, c + 1.8, T) * al)
    return ink.onto(f)


FOOT = cv2.merge([np.repeat((255 * (1 - 0.80 * np.clip((np.arange(H) - 700) / 230.0, 0, 1) ** 1.1)).astype(np.uint8)[:, None], W, 1)] * 3)


# ---------------------------------------------------------------- why they said yes
def inquiry(T, a, b, i):
    f = pic("commission", path(T, [(a, 620, 560, 1230), (b, 640, 660, 860)]), i, dark=0.95 * ease(a - 0.2, a + 0.8, T))
    ink.clear(i)
    tag(T, a, "Real photograph, NASA. The Commission arrives in Florida, March 1986")
    return ink.onto(f)


def turned(T, a, b, i):
    """The question he was used to, and the same question turned over."""
    f = board(T, i, 0.22)
    ink.clear(i)
    s, w, k = word("t2", "proving") - 0.1, word("t2", "prove") - 0.1, word("t3", "turned") - 0.1
    al = 1 - 0.6 * ease(w - 0.2, w + 0.2, T)
    typed("Every other launch:", 960, 250, 56, T, s, DIM, "m", al)
    typed("Prove that it’s safe.", 960, 370, 124, T, s, WHT, "m", al)
    typed("That night:", 960, 580, 56, T, w, DIM, "m")
    typed("Prove that it isn’t.", 960, 700, 124, T, w, RED, "m")
    typed("“We had to prove to them that we weren’t ready.”", 960, 890, 60, T, k, YEL, "m")
    ink.text("Bob Lund to the Commission, February 1986", 960, 960, 42, DIM, 1, "label", "m", ease(k + 0.3, k + 0.8, T))
    return ink.onto(f)


# ---------------------------------------------------------------- what was missing
def back(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    y, m, w, g = 560, word("x1", "missing") - 0.1, word("x2", "damage") - 0.4, word("x2", "wrong") - 0.9
    strip_plot(T, y, a - 0.6, ends_=(a - 1, a - 1))
    typed("What’s missing?", 960, 250, 100, T, m, YEL, "m", 1 - ease(w - 0.4, w, T))
    typed("Only the flights with damage", 960, 250, 84, T, w, RED, "m")
    k = ease(g, g + 0.6, T)
    ink.fill(rect(330, y + 150, 1260, 200), (232, 226, 210), 0.07 * k)
    ink.line(loop(rect(330, y + 150, 1260, 200)), k, WHT, 5, 0.8 * k, 0)
    typed("flights where nothing went wrong?", 960, y + 268, 64, T, g + 0.2, WHT, "m")
    source(T, a)
    return ink.onto(f)


def reveal(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    h, w, q4, q20, m = word("x3", "here") - 0.1, word("x3", "warm") - 0.3, starts("x4"), word("x4", "above") - 0.1, starts("x5")
    low = 10.5 - 15.5 * ease(m - 0.1, m + 1.3, T)
    y, X = 560, lambda c: XC(c, low)
    al = 1 - ease(m - 0.3, m + 0.2, T)
    strip_plot(T, y, a - 2, h, low)
    typed("damaged", 960, y - 230, 60, T, a - 2, RED, "m", 1 - ease(q4 - 0.3, q4, T))
    typed("nothing went wrong", X(24), y + 240, 60, T, h + 0.6, WHT, "m", 1 - ease(q4 - 0.3, q4, T))
    x = X(18.33)
    ink.line([(x, y - 330), (x, y + 330)], ease(q4, q4 + 0.4, T), DIM, 5, 0.8, 0)
    typed(f"{deg(18)} (65 °F)", x, y + 385, 44, T, q4 + 0.2, DIM, "m")
    t = word("x4", "four") - 0.1
    big = 84 + 2 * round(18 * al)
    typed("4 of 4", (X(11) + x) / 2 - 20, y - 200, big, T, t, RED, "m")
    typed("damaged", (X(11) + x) / 2 - 20, y - 130, 48, T, t, RED, "m", al)
    typed("3 of 20", (x + 1770) / 2, y - 200, big, T, q20 + 0.5, WHT, "m")
    typed("damaged", (x + 1770) / 2, y - 130, 48, T, q20 + 0.5, WHT, "m", al)
    t = word("x5", "challenger") - 0.05
    p = (X(MORNING), y - 40)
    if T > t:
        v = ease(t, t + 0.6, T)
        dot(p, 30, RED, v)
        ink.ring(*p, 58, 58, 1, YEL, 6, tilt=0, alpha=v)
        typed("Challenger", p[0] - 40, y + 110, 84, T, t + 0.1, YEL)
        typed(f"about {deg(-2)} (28 °F)", p[0] - 40, y + 185, 52, T, t + 0.4)
    source(T, a)
    return ink.onto(f)


def sea(T, a, b, i):
    f = pic("tracks", path(T, [(a, 420, 430, 780), (b, 400, 500, 640)]), i, dark=0.94)
    ink.clear(i)
    tag(T, a, "Real photograph, NASA. A joint from the right-hand booster, recovered from the sea in 1986")
    return ink.onto(f)


# ---------------------------------------------------------------- the one thing to take home
def lesson(T, a, b, i):
    q = word("e1", "what") - 0.1
    f = pic("launch", path(T, [(a, 613, 470, 1200), (b, 640, 330, 860)]), i, _colour.DAY, 0.66 - 0.26 * ease(q - 0.6, q, T))
    ink.clear(i)
    typed("What am I not seeing?", 960, 580, 150, T, q, WHT, "m")
    tag(T, a, "Real photograph, NASA, darkened. Challenger, 28 January 1986")
    return ink.onto(f)


def your(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    typed("Did you notice?", 960, 330, 120, T, a + 0.2, WHT, "m")
    v = word("e2", "voted") - 0.6
    for s, x in (("Launch", 420), ("Wait", 1020)):
        ink.line(loop(rect(x, 480, 480, 200)), ease(v, v + 0.4, T), WHT, 6, 1, 0)
        typed(s, x + 240, 615, 104, T, v, WHT, "m")
    return ink.onto(f)


DAMX = [(210, 930), (520, 520), (620, 520), (960, 930)]


def ending(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    ink.fill(np.array([(120, 575), (478, 575), (210, 930), (120, 930)], float), (70, 120, 150), 0.6 * ease(a, a + 0.5, T))
    ink.line([(110, 575), (478, 575)], 1, (150, 200, 225), 8, ease(a, a + 0.4, T), 0)
    ink.line(DAMX, ease(a, a + 0.8, T), WHT, 9)
    ink.line([(100, 934), (1060, 934)], ease(a + 0.2, a + 0.9, T), DIM, 7)
    l, g = word("e3", "leaking") - 0.2, word("e3", "noon") - 0.4
    ink.line(smooth([(300, 850), (520, 800), (700, 780), (820, 800), (900, 880), (1000, 925)]), ease(l, l + 1.0, T), (196, 140, 84), 13 + 26 * ease(g, g + 1.0, T))
    typed("the leak", 640, 700, 60, T, l + 0.4, YEL)
    typed("Next: Teton Dam, 1976", 110, 250, 84, T, a + 0.4)
    typed("full at breakfast, gone by noon", 110, 340, 56, T, g, DIM)
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, hook),
    ("o2", 0.15, yes),
    ("q1", 0.25, first),
    ("q2", 0.2, second),
    ("q3", 0.2, third),
    ("q4", 0.35, cards),
    ("r1", 0.4, boosters),
    ("r2", 0.3, stack),
    ("r3", 0.25, pencil),
    ("g1", 0.45, gap),
    ("g3", 0.35, slow),
    ("s1", 0.4, earlier),
    ("s2", 0.2, soot),
    ("b1", 0.3, memo),
    ("k1", 0.5, weather),
    ("k2", 0.25, meeting),
    ("k3", 0.3, thermo),
    ("k6", 0.35, pushback),
    ("k8", 0.3, mute),
    ("v1", 0.45, chart),
    ("v6", 0.35, vote),
    ("h1", 0.5, half),
    ("h2", 0.25, argue),
    ("h3", 0.35, hat),
    ("h5", 0.4, four),
    ("f1", 0.4, fax),
    ("f3", 0.35, refuse),
    ("f4", 0.25, top),
    ("m1", 0.6, cold),
    ("m2", 0.45, liftoff),
    ("m3", 0.4, puff),
    ("m4", 0.35, plugged),
    ("m5", 0.25, held),
    ("m6", 0.4, flame),
    ("m7", 0.5, lost),
    ("t1", 0.3, inquiry),
    ("t2", 0.3, turned),
    ("x1", 0.5, back),
    ("x3", 0.4, reveal),
    ("x6", 0.35, sea),
    ("e1", 0.5, lesson),
    ("e2", 0.4, your),
    ("e3", 0.35, ending),
]
