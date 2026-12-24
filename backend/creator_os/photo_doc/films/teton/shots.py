"""The Teton Dam film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

The four photographs hole1 to hole4 lie on one another (they share one set of coordinates), so the camera can stay still while the hole
grows. Nothing in them was added or removed."""

from pathlib import Path

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403
from ...parts import *  # noqa: F403
from ...scenes import Seep, Still

BASED_ON = (_colour, _parts, _scenes)
PHOTOS = Path(__file__).parent / "photos"
SCENES = Path(__file__).parent / "scenes"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
WATER, MUD, PAPER = (150, 205, 235), (214, 158, 98), (232, 226, 210)
REAL = "Real photograph, US Bureau of Reclamation. "
AUDIT = "Audit by the US General Accounting Office, 1977"

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.92) for n in ("hole1", "hole2", "hole3", "hole4", "breach", "rexburg", "build")}
P["aerial"] = ColourPhoto(PHOTOS / "aerial.jpg", sat=0.0)
P["after"] = ColourPhoto(PHOTOS / "after.jpg", sat=0.0, con=0.98)
P["vajont"] = ColourPhoto(PHOTOS / "vajont.jpg", sat=0.0)
DOC = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.0, con=0.94, lift=-16, sharpen=0.1) for n in ("page51", "page52", "page67")}
ROOM = {n: Still(SCENES / f"{n}.jpg") for n in ("folder", "phone", "glasses", "drain", "tape")}
SEEP = Seep(SCENES / "seep")
_w = cv2.imread(str(SCENES / "wells.webp"), cv2.IMREAD_UNCHANGED)
WELL_A = cv2.merge([cv2.bitwise_not(_w[..., 3])] * 3)
WELL = cv2.multiply(_w[..., :3], cv2.merge([_w[..., 3]] * 3), scale=1 / 255)
SHORE = np.load(SCENES / "shore.npz")
ink = INK

_b = cv2.GaussianBlur(cv2.resize(P["hole2"].m[0][300:1300, 100:1878], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 18)
BD = ColourPhoto.__new__(ColourPhoto)
BD.m, BD.h, BD.w = [_b], 360, 640


def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def board(T, i, dark=0.26):
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 470), i, NIGHT, dark)


def paper(n, cam, i, dark=0.96):
    """A page of the audit, lying on the desk."""
    return develop_colour(DOC[n].at(*cam), i, _colour.DAY, dark)


def rebuilt(n, cam, i, dark=1.0, dx=0.0, dy=0.0):
    """A reconstruction, printed like the photographs so that the film keeps one look. Its label tells them apart."""
    return develop_colour(ROOM[n].at(*cam, dx, dy), i, _colour.DAY, dark)


def seep(T, i, cam, **how):
    return develop_colour(SEEP.frame(T, cam=cam, **how), i, _colour.DAY, 1.04)


def hole(T, i, cam, keys, dark=1.0):
    """The same view of the dam, from one photograph to the next: [(when, number), ...]."""
    n = keys[0][1]
    f = P[f"hole{n}"].at(*cam)
    for t, m in keys[1:]:
        k = ease(t, t + 0.9, T)
        if k > 0:
            f = mix(f, P[f"hole{m}"].at(*cam), k)
    return develop_colour(f, i, _colour.DAY, dark)


def marker(cam, x0, y0, x1, y1, k, col=YEL):
    """A highlighter pen on the real page: the words stay readable."""
    (a, b), (c, d) = M(cam, [(x0, y0), (x1, y1)])
    ink.fill(rect(a, b, (c - a) * k, d - b), col, 0.42)


SEEPS = "Reconstruction, simplified: a cut through the edge of the dam"


# ---------------------------------------------------------------- the first fifteen seconds
def hook(T, a, b, i):
    """The strongest thing there is comes first, and it is real: a hole in a dam, growing."""
    cam = path(T, [(a, 1235, 575, 1130), (a + 3.2, 1245, 570, 1060), (b, 1150, 700, 1880)])
    f = hole(T, i, cam, [(a, 2), (a + 1.5, 3), (a + 3.0, 4)])
    ink.clear(i)
    typed("5 June 1976", 64, 150, 84, T, a + 0.1)
    tag(T, a - 1, "Real photographs, US Bureau of Reclamation. Teton Dam, Idaho")
    return ink.onto(f)


def gone(T, a, b, i):
    f = pic("breach", path(T, [(a, 700, 640, 1360), (b, 690, 610, 1180)]), i)
    ink.clear(i)
    typed("The report arrived the next day.", 64, 150, 84, T, word("o2", "day") - 0.1)
    tag(T, a - 1, REAL + "5 June 1976")
    return ink.onto(f)


def first(T, a, b, i):
    f = rebuilt("folder", path(T, [(a, 880, 500, 1640), (b, 880, 510, 1480)]), i, 0.92)
    ink.clear(i)
    asked(T, 1, "What was in the report?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def second(T, a, b, i):
    f = pic("aerial", path(T, [(a, 900, 720, 1050), (b, 915, 700, 940)]), i, dark=0.82)
    ink.clear(i)
    asked(T, 2, "Why did the warning come so late?", a + 0.1)
    tag(T, a, REAL + "21 May 1976")
    return ink.onto(f)


def third(T, a, b, i):
    f = rebuilt("phone", path(T, [(a, 820, 500, 1560), (b, 810, 510, 1400)]), i, 0.95, dx=-10 + 20 * T / b)
    ink.clear(i)
    asked(T, 3, "When would you have made the call?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def cards(T, a, b, i):
    """Four pieces of evidence, face down, and the choice at the end of them."""
    f = develop_colour(cv2.GaussianBlur(ROOM["folder"].at(500, 700, 900), (0, 0), 14), i, _colour.DAY, 0.50)
    ink.clear(i)
    for n in range(4):
        t = word("q4", "evidence") - 0.2 + 0.28 * n
        k = ease(t, t + 0.35, T)
        x, y = 250 + 370 * n, 250 + 24 * (1 - k)
        ink.fill(rect(x + 10, y + 14, 310, 400), (0, 0, 0), 0.35 * k)
        ink.fill(rect(x, y, 310, 400), PAPER, k)
        ink.fill(rect(x, y, 310, 12), RED, k)
        ink.text("EVIDENCE", x + 155, y + 90, 46, RED, 1, "label", "m", k, shadow=0.0)
        ink.text(str(n + 1), x + 155, y + 270, 190, (34, 32, 34), 1, "type", "m", k, shadow=0.0)
    typed("Call now, or wait?", 960, 850, 120, T, word("q4", "your") - 0.1, WHT, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 1: the cracks
def dam(T, a, b, i):
    h, e = word("r1", "ninety") - 0.2, word("r1", "earth") - 0.3
    cam = path(T, [(a, 800, 735, 1480), (h, 900, 700, 1080), (b, 930, 675, 900)])
    f = pic("aerial", cam, i)
    ink.clear(i)
    c = word("r1", "dam") - 0.2
    ink.line(M(cam, smooth([(596, 716), (720, 690), (960, 646), (1196, 598)])), ease(c, c + 0.9, T), YEL, 9)
    typed("Teton Dam, Idaho", 64, 150, 84, T, c)
    typed("93 metres high (305 ft)", 64, 240, 60, T, h, YEL)
    typed("made of earth", 64, 320, 60, T, e, YEL)
    tag(T, a, REAL + "21 May 1976, 15 days before")
    return ink.onto(f)


def soil(T, a, b, i):
    """What the viewer needs to know, in one picture: rock, soil, rock."""
    d, n = word("r2", "dust") - 0.5, word("r2", "holds") - 0.2
    cam = path(T, [(a, 720, 405, 1440), (d + 0.6, 740, 330, 860), (n + 0.6, 735, 350, 900), (b, 720, 395, 1200)])
    f = seep(T, i, cam)
    ink.clear(i)
    al = 1 - ease(d - 0.4, d, T)
    for x, s in ((190, "rock"), (730, "the soil of the dam"), (1260, "rock")):
        typed(s, *SEEP.to(cam, x, 250), 64, T, a + 0.3, WHT, "m", al)
    typed("as fine as dust, packed hard", 960, 250, 72, T, d, WHT, "m", 1 - ease(n - 0.3, n, T))
    tag(T, a, SEEPS)
    return ink.onto(f)


def cracked(T, a, b, i):
    cam = path(T, [(a, 520, 400, 1000), (b, 250, 395, 500)])
    f = seep(T, i, cam, lamp=1.0)
    ink.clear(i)
    typed("cracks", 1290, 270, 84, T, word("c1", "cracks") - 0.4, YEL, "m")
    tag(T, a, SEEPS)
    return ink.onto(f)


def cement(T, a, b, i):
    """The building site, then the place that was left open."""
    c, o = word("c2", "but") - 0.25, word("c2", "open") - 0.3
    if T < c:
        f = pic("build", path(T, [(a, 720, 660, 1420), (c, 690, 560, 1150)]), i)
        ink.clear(i)
        tag(T, a, REAL + "The building site, about 1972")
        return ink.onto(f)
    cam = path(T, [(c, 520, 410, 800), (b, 440, 412, 470)])
    f = seep(T, i, cam)
    ink.clear(i)
    x, y = SEEP.to(cam, 372, 424)
    typed("an open crack, never filled", 960, 250, 76, T, o, YEL, "m")
    ink.arrow((x + 120, 290), (x + 6, y - 60), ease(o + 0.2, o + 0.6, T), 0, YEL, 9, 30)
    tag(T, c - 1, SEEPS)
    evidence(T, ends("c2") - 0.9, 1, "Open cracks, next to the soil", AUDIT + ", page 43", x=1000, y=780)
    return ink.onto(f)


def grain(T, a, b, i):
    """Water comes in clear, and leaves brown."""
    w, t, g = word("c3", "water") - 0.1, word("c3", "takes") - 0.2, word("c3", "grain") - 0.3
    cam = path(T, [(a, 500, 412, 760), (t, 560, 410, 800), (b, 760, 408, 1060)])
    f = seep(T, i, cam, reach=0.27 * ease(w - 0.4, w + 1.4, T) + 0.75 * ease(t - 0.4, t + 1.7, T), grow=0.05 * ease(t - 0.8, t, T) + 0.36 * ease(t, b + 0.3, T), mud=ease(t - 0.2, t + 1.2, T))
    ink.clear(i)
    typed("water", *SEEP.to(cam, 250, 330), 64, T, w, WATER, "m", 1 - ease(t - 0.3, t + 0.1, T))
    typed("soil, leaving with the water", 960, 230, 76, T, g, MUD, "m")
    tag(T, a, SEEPS)
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 2: the lake
def lake(T, a, b, i):
    f = pic("aerial", path(T, [(a, 1060, 760, 960), (b, 1120, 780, 780)]), i)
    ink.clear(i)
    typed("The lake", 64, 150, 84, T, word("f1", "lake") - 0.3)
    tag(T, a, REAL + "21 May 1976")
    return ink.onto(f)


def bar(T, x, w, y, h, t0, col, sec=0.9):
    k = ease(t0, t0 + sec, T)
    if k > 0:
        ink.fill(rect(x, y - h * k, w, h * k), col, 0.86)
        ink.line([(x, y - h * k), (x + w, y - h * k)], 1, WHT, 7, k, 0)


def fill(T, a, b, i):
    """How fast the lake was meant to rise, and how fast it did."""
    f = pic("aerial", path(T, [(a, 1120, 780, 780), (b, 1140, 790, 700)]), i, NIGHT, 0.46)
    ink.clear(i)
    p, s, m = word("f2", "thirty") - 0.4, word("f3", "snow") - 0.2, word("f3", "metre") - 0.9
    y = 850
    ink.line([(330, y), (1590, y)], ease(a, a + 0.6, T), WHT, 6, 1, 0)
    bar(T, 470, 330, y, 133, p, (110, 170, 205))
    typed("30 cm", 635, y - 178, 104, T, p + 0.2, WATER, "m")
    typed("the plan, per day", 635, y + 74, 56, T, p + 0.3, WHT, "m")
    typed("limit raised", 635, y - 310, 56, T, word("f3", "raised") - 0.3, DIM, "m")
    bar(T, 1120, 330, y, 540, m, (196, 88, 70), 1.4)
    typed("over 1.2 m", 1285, y - 585, 104, T, m + 0.5, RED, "m")
    typed("on two days", 1285, y + 74, 56, T, m + 0.3, WHT, "m")
    typed("Not named as the cause. But it left less time.", 960, 112, 60, T, ends("f3") - 1.1, YEL, "m")
    tag(T, a, "Numbers: audit, pages 57 to 59 (1 foot a day; more than 4 feet). Real photograph behind, darkened")
    return ink.onto(f)


def drain(T, a, b, i):
    p = word("f4", "painting") - 0.3
    f = rebuilt("drain", path(T, [(a, 800, 495, 1600), (b, 760, 530, 1330)]), i, dx=-14 + 28 * T / b)
    ink.clear(i)
    typed("The main drain", 64, 150, 84, T, word("f4", "drain") - 0.2)
    typed("Painting to end: 10 June", 64, 235, 60, T, p, YEL)
    tag(T, a, "Reconstruction, simplified")
    evidence(T, p + 0.8, 2, "Too fast, and no way to let it out", AUDIT + ", pages 57 to 60", x=64, y=770)
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 3: the wells
PX, Z0 = 112.4, 0.085  # the camera of scenes/src/still.py: screen pixels per 10 metres, and the height in the middle of the picture
WX = (-0.9, 2.3, 5.5)
RISE = ((-1.90, 2.13), (-3.45, 3.60), (-4.40, 4.60))  # where the water stood, and how far it rose: 70, 118 and 151 feet
SKY = cv2.resize(np.float32([(150, 126, 100), (206, 192, 176), (150, 150, 148)])[:, None], (W, 300), interpolation=cv2.INTER_LINEAR).clip(0, 255).astype(np.uint8)
SKY = np.concatenate([SKY[:150], np.repeat(SKY[150:151], H - 150, 0)])
_h = smooth([(-20, 118), (180, 92), (420, 112), (700, 84), (980, 108), (1300, 88), (1620, 112), (1940, 96)], 300)
cv2.fillPoly(SKY, [np.int32(np.concatenate([_h, [(1940, 420), (-20, 420)]]) * 16)], (92, 104, 106), cv2.LINE_AA, 4)
DEEP = cv2.resize(np.float32([(116, 92, 46), (70, 54, 26), (34, 27, 15)])[:, None], (W, H), interpolation=cv2.INTER_LINEAR).clip(0, 255).astype(np.uint8)
FACE = cv2.resize(np.float32([(202, 190, 172), (176, 158, 126), (158, 138, 102)])[:, None], (W, 620), interpolation=cv2.INTER_LINEAR).clip(0, 255).astype(np.uint8)


def ypx(z):
    return H / 2 - (z - Z0) * PX


def ground(T, days):
    """The lake and the wells on one day between 13 May (0) and 1 June (1), before the camera moves over them."""
    z = -1.32 + 1.83 * days
    x, s = SHORE["x"], SHORE["z"]
    dry = s > z
    edge = float(x[np.argmax(dry)])
    far = lambda q: ((W / 2 + edge * PX * q), H / 2 - (4.1 - Z0) * PX + (4.1 - z) * PX * q)  # the same shore, further away
    top = np.array([(0, ypx(z)), far(1.0), far(0.52), far(0.10), (0, far(0.10)[1])])
    f = SKY.copy()
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(top * 16)], 255, cv2.LINE_AA, 4)
    y0, y1 = int(far(0.10)[1]), int(ypx(z)) + 1
    g = f.copy()
    g[y0:y1] = cv2.resize(FACE, (W, y1 - y0), interpolation=cv2.INTER_LINEAR)
    m = cv2.merge([m] * 3)
    f = cv2.add(cv2.multiply(g, m, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(m), scale=1 / 255))
    f = cv2.add(WELL, cv2.multiply(f, WELL_A, scale=1 / 255))
    cut = cv2.multiply(m, cv2.cvtColor(np.uint8(np.arange(W) < W / 2 + edge * PX)[None].repeat(H, 0) * 255, cv2.COLOR_GRAY2BGR), scale=1 / 255)
    f = cv2.add(cv2.multiply(g, cut, scale=0.90 / 255), cv2.multiply(f, cv2.addWeighted(cv2.bitwise_not(cut), 1, cut, 0.10, 0), scale=1 / 255))
    k = ~dry & (np.arange(len(x)) <= np.argmax(dry))
    body = np.concatenate([[(0, H), (0, ypx(z))], [(W / 2 + edge * PX, ypx(z))], np.stack([W / 2 + x[k] * PX, H / 2 - (s[k] - Z0) * PX], 1)[::-1]])
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(body * 16)], 255, cv2.LINE_AA, 4)
    y = int(ypx(z))
    d = np.roll(DEEP, y, 0)
    m = cv2.merge([m] * 3)
    f = cv2.add(cv2.multiply(d, m, scale=0.95 / 255), cv2.multiply(f, cv2.addWeighted(cv2.bitwise_not(m), 1, m, 0.05, 0), scale=1 / 255))
    u = np.arange(0, int(W / 2 + edge * PX), 6)
    cv2.polylines(f, [np.int32(np.stack([u, ypx(z) + 1.6 * np.sin(u * 0.045 + T * 2.1) + 1.2 * np.sin(u * 0.11 - T * 3.0)], 1) * 16)], False, (232, 224, 206), 4, cv2.LINE_AA, 4)
    for c, (z0, up) in zip(WX, RISE):
        t, l, r = int(ypx(z0 + up * days)), int(W / 2 + (c - 0.150) * PX), int(W / 2 + (c + 0.150) * PX)
        g = np.linspace(0, math.pi, r - l)[None, :, None]
        col = np.float32((214, 178, 118)) * (0.45 + 0.75 * np.sin(g) ** 1.4) + 34 * np.exp(-(((g - 1.0) / 0.22) ** 2))
        f[t:H, l:r] = np.broadcast_to(col, (H - t, r - l, 3)).clip(0, 255).astype(np.uint8)
        cv2.ellipse(f, ((l + r) // 2, t), ((r - l) // 2, 5), 0, 0, 360, (240, 226, 200), -1, cv2.LINE_AA)
    return f


def wells(T, a, b, i):
    """Nineteen days in ten seconds. The number that matters is the one on the right."""
    w, l, o = word("w2", "wells") - 0.3, word("w3", "lake") - 0.3, word("w4", "wells") - 0.4
    days = ease(l - 0.2, word("w3", "eighteen") + 0.1, T)  # it has all happened when she says how much
    cam = path(T, [(a, 960, 500, 1700), (w + 0.6, 1130, 520, 1420), (l, 960, 540, 1880), (b, 960, 540, 1900)])
    s = W / cam[2]
    f = cv2.warpAffine(ground(T, days), np.float32([[s, 0, W / 2 - s * cam[0]], [0, s, H / 2 - s * cam[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = develop_colour(f, i, _colour.DAY, 1.02)
    ink.clear(i)
    typed("the wells", 64, 150, 84, T, w, WHT, al=1 - ease(l - 0.4, l, T))
    d = round(13 + 19 * days)
    typed(f"{d} May" if d < 32 else "1 June", 1850, 110, 64, T, l, WHT, "r")
    x, y0, y1 = 150, ypx(-1.32), ypx(-1.32 + 1.83 * days)
    q = M(cam, [(x, y0), (x, y1)])
    ink.arrow(q[0], q[1], ease(l + 0.2, l + 0.4, T), 0, WHT, 8, 26)
    typed(f"+{round(18 * days)} m", 190, 480, 104, T, l + 0.3, WHT)
    typed("the lake", 190, 545, 52, T, l + 0.3, WHT)
    m = word("w4", "forty") - 0.3
    z0, up = RISE[2]
    q = M(cam, [(960 + 5.5 * PX + 62, ypx(z0)), (960 + 5.5 * PX + 62, ypx(z0 + up * days))])
    ink.arrow(q[0], q[1], ease(o, o + 1.4, T), 0, YEL, 9, 30)
    k = ease(m, m + 0.4, T)
    ink.fill(rect(1640, 590, 262, 158), (14, 14, 16), 0.62 * k)
    typed("+46 m", 1771, 676, 92, T, m, YEL, "m")
    typed("this well", 1771, 730, 46, T, m + 0.2, YEL, "m")
    tag(T, a, "Reconstruction, simplified. Three of the wells; the rises are from the audit, pages 52 and 53")
    return ink.onto(f)


def alarmed(T, a, b, i):
    """The auditors' own map of the same wells."""
    n, m = word("w5", "alarmed") - 0.3, word("w5", "never") - 0.3
    cam = path(T, [(a, 700, 560, 1150), (n, 760, 610, 820), (b, 800, 640, 700)])
    f = paper("page52", cam, i, 0.94)
    ink.clear(i)
    marker(cam, 108, 728, 408, 766, ease(a + 0.3, a + 1.2, T))
    ink.ring(*M(cam, [(898, 630)])[0], 48 * W / cam[2], 34 * W / cam[2], ease(a + 0.8, a + 1.4, T), RED, 9, tilt=0)
    strip(T, a - 1)
    tag(T, a - 1, "The real map of the wells, with their rises in feet. " + AUDIT + ", page 52")
    k = ease(m, m + 0.4, T)
    ink.fill(rect(0, 0, W, 190), (18, 18, 20), 0.80 * k)
    typed("How much is too much? Nobody had told them.", 960, 122, 76, T, m, WHT, "m")
    return ink.onto(f)


def into(T, a, b, i):
    f = rebuilt("folder", path(T, [(a, 880, 505, 1700), (b, 890, 510, 1500)]), i, 0.95)
    ink.clear(i)
    typed("Once a month, to the designers in Denver", 64, 960, 60, T, a + 0.2, WHT)
    tag(T, a, "Reconstruction")
    evidence(T, word("w6", "report") + 0.1, 3, "The wells rose faster than the lake", AUDIT + ", pages 50 to 53")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 4: the water itself
def clear(T, a, b, i):
    c = word("m1", "clear") - 0.3
    f = rebuilt("glasses", path(T, [(a, 625, 480, 1240), (b, 570, 490, 1020)]), i, 1.12)
    ink.clear(i)
    typed("Thursday, 3 June 1976", 1080, 200, 72, T, word("m1", "thursday") - 0.1)
    typed("clear", 1080, 330, 130, T, c, WATER)
    typed("it isn’t carrying anything", 1080, 420, 50, T, word("m2", "clear") - 0.1)
    tag(T, a, "Reconstruction, to show the difference")
    return ink.onto(f)


def muddy(T, a, b, i):
    m, q = word("m3", "muddy") - 0.3, word("m4", "mud") - 0.6
    f = rebuilt("glasses", path(T, [(a, 570, 490, 1020), (m, 1130, 485, 1120), (b, 1190, 500, 760)]), i, 1.12)
    ink.clear(i)
    al = 1 - ease(q - 0.4, q, T)
    typed("Saturday, 5 June, 7 to 8 am", 64, 200, 72, T, word("m3", "saturday") - 0.1, WHT, al=al)
    typed("muddy", 64, 330, 130, T, m, MUD, al=al)
    k = ease(q, q + 0.4, T)
    ink.fill(rect(0, H - 300, W, 300), (12, 12, 14), 0.62 * k)
    typed("Where does the mud come from?", 960, H - 135, 100, T, q, WHT, "m")
    tag(T, a, "Reconstruction, to show the difference", q)
    return ink.onto(f)


def inside(T, a, b, i):
    """The same place as before, and what the mud means."""
    f = seep(T + 20, i, path(T, [(a, 720, 405, 1080), (b, 720, 405, 1440)]), reach=1.0, grow=0.42 + 0.58 * ease(a, b, T), mud=1.0)
    ink.clear(i)
    tag(T, a - 1, SEEPS)
    evidence(T, ends("m5") - 0.4, 4, "The mud is the dam", "Audit, page 66: muddy water")
    return ink.onto(f)


# ---------------------------------------------------------------- the decision
def office(T, a, b, i):
    f = rebuilt("phone", path(T, [(a, 880, 495, 1730), (b, 860, 505, 1480)]), i, 0.96, dx=-20 + 40 * T / b)
    ink.clear(i)
    typed("Saturday, 9:30 am", 64, 150, 84, T, word("v1", "half") - 0.2)
    typed("You are in charge", 64, 240, 64, T, word("v1", "engineer") - 0.3, YEL)
    tag(T, a, "Reconstruction. The office at the dam")
    return ink.onto(f)


KM = lambda e, n: (1600 + 63 * e, 330 - 63 * n)  # kilometres east and north of the dam, to the screen
TOWNS = (("Wilford", (-11.2, 0.4), (0, -46), "m"), ("Sugar City", (-16.7, -4.2), (0, -46), "m"), ("Rexburg", (-20.1, -9.4), (46, 18), "l"))
RIVER = ([(3.4, 0.5), (0, 0), (-3, 0.55), (-6.5, 0.15), (-9.0, -0.6)], [(-9.0, -0.6), (-13, 1.0), (-19, 1.4), (-26, -0.6)], [(-9.0, -0.6), (-13.2, -3.4), (-17.2, -6.6), (-20.4, -8.7), (-26, -11.4)])


def valley(T, a, towns, flood=0.0, al=1.0):
    """A plain map: the dam, the river, three towns. `flood` spreads down the valley from the dam."""
    if flood > 0:
        fan = [(0, 0.25), (-6, 0.7), (-9, 2.2), (-15, 3.6), (-26, 3.2), (-26, -13.5), (-21, -12.0), (-15, -7.6), (-10, -3.0), (-6, -0.4), (0, -0.25)]
        lim = -26.5 * flood
        ink.fill(smooth([KM(max(e, lim), n) for e, n in fan], 160), MUD, 0.42 * al)
    for r in RIVER:
        ink.line(smooth([KM(*p) for p in r], 60), ease(a - 0.2, a + 0.8, T), WATER, 9, 0.9 * al)
    x, y = KM(0, 0)
    ink.line([(x, y - 62), (x, y + 62)], ease(a, a + 0.3, T), WHT, 20, al, 0)
    typed("Teton Dam", x, y - 92, 60, T, a + 0.1, WHT, "m", al)
    for k, (s, p, (dx, dy), an) in enumerate(TOWNS):
        t = towns + 0.35 * k
        x, y = KM(*p)
        dot((x, y), 20, WHT, al * ease(t, t + 0.3, T))
        typed(s, x + dx, y + dy, 64, T, t, WHT, an, al)
    ink.line([(1400, 960), (1400 + 63 * 5, 960)], ease(a, a + 0.4, T), DIM, 5, al, 0)
    typed("5 km", 1557, 940, 40, T, a + 0.2, DIM, "m", al)


def below(T, a, b, i):
    f = board(T, i, 0.36)
    ink.clear(i)
    n = word("v2", "nobody") - 0.2
    valley(T, a, word("v2", "three") - 0.3)
    typed("not warned yet", 1290, 740, 84, T, n, YEL, "m")
    tag(T, a, "Map drawn by us, simplified")
    return ink.onto(f)


def weigh(T, a, b, i):
    """Both mistakes, side by side."""
    f = board(T, i, 0.24)
    ink.clear(i)
    c, n, w, l = word("v3", "call") - 0.2, word("v3", "nothing") - 0.6, word("v4", "wait") - 0.2, word("v4", "late") - 0.4
    for x, t, s, t2, s2, t3, s3, col in ((190, c, "Call now", word("v3", "holds") - 0.5, "and the dam holds:", n, "a panic for nothing", YEL), (1010, w, "Wait", w + 0.35, "and it doesn’t hold:", l, "too late", RED)):
        k = ease(t, t + 0.4, T)
        ink.fill(rect(x, 290, 720, 440), PAPER, 0.10 * k)
        ink.line(loop(rect(x, 290, 720, 440)), k, WHT, 6, 1, 0)
        typed(s, x + 360, 430, 116, T, t, WHT, "m")
        typed(s2, x + 360, 535, 60, T, t2, DIM, "m")
        typed(s3, x + 360, 650, 60, T, t3, col, "m")
    return ink.onto(f)


KNOWN = ("open cracks", "filled too fast", "wells rising", "mud")


def vote(T, a, b, i):
    """The evidence stays on the table while you decide."""
    f = board(T, i, 0.22)
    ink.clear(i)
    l, w, e = word("v5", "call") - 0.1, word("v5", "wait") - 0.1, ends("v6") + 0.25
    c = starts("v7")
    for n, s in enumerate(KNOWN):
        k = ease(a + 0.15 * n, a + 0.15 * n + 0.4, T)
        x = 110 + 435 * n
        ink.fill(rect(x, 190, 400, 170), PAPER, 0.96 * k)
        ink.fill(rect(x, 190, 400, 10), RED, k)
        ink.text(f"EVIDENCE {n + 1}", x + 200, 250, 36, RED, 1, "label", "m", k, 0.0)
        ink.text(s, x + 200, 320, 42, (34, 32, 34), 1, "type", "m", k, 0.0)
    for t, x, s in ((l, 200, "Call now"), (w, 1120, "Wait")):
        k = ease(t, t + 0.4, T)
        ink.fill(rect(x, 510, 600, 240), PAPER, 0.10 * k)
        ink.line(loop(rect(x, 510, 600, 240)), k, WHT, 7, 1, 0)
        typed(s, x + 300, 668, 122, T, t, WHT, "m")
    left = 5 - (T - e)
    if T > e - 0.3 and left > 0:
        v = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(left / 5), 70)
        ink.line(np.stack([960 + 84 * np.cos(v), 630 + 84 * np.sin(v)], 1), 1, YEL, 10, ease(e - 0.3, e, T), 0)
        ink.text(str(int(math.ceil(min(5, left)))), 960, 662, 90, YEL, 1, "type", "m", ease(e - 0.3, e, T))
    typed("Write it in the comments first", 960, 920, 76, T, c, YEL, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- what he did
def offices(T, a, b, i):
    """First his own offices, then the thought of the valley, and what spoke against it."""
    c = starts("h2") - 0.3
    o, w, p, m = word("h1", "called") - 0.1, word("h2", "warning") - 0.3, word("h2", "emergency") - 0.4, word("h2", "panic") - 0.6
    if T < c:
        f = rebuilt("phone", path(T, [(a, 760, 480, 1080), (c, 750, 485, 960)]), i, 0.80, dx=-8 + 16 * T / b)
        ink.clear(i)
        typed("Robert Robison, engineer in charge", 64, 150, 68, T, word("h1", "robert") - 0.1)
        typed("9:30 to 10:00: calls Boise and Denver", 64, 235, 56, T, o, YEL)
        tag(T, a, "Reconstruction. Times from the audit, page 66")
        return ink.onto(f)
    f = pic("aerial", path(T, [(c, 420, 640, 780), (b, 380, 590, 980)]), i, NIGHT, 0.62)
    ink.clear(i)
    typed("Warn the valley?", 960, 390, 124, T, w, WHT, "m")
    typed("not an emergency yet", 960, 560, 76, T, p, DIM, "m")
    typed("it could start a panic", 960, 670, 76, T, m, DIM, "m")
    tag(T, c, REAL + "21 May 1976, darkened. His reasons: his own account to the investigators")
    return ink.onto(f)


def burst(T, a, b, i):
    w, c = word("h4", "water") - 0.3, word("h4", "sheriffs") - 0.6
    cam = path(T, [(a, 1190, 800, 1880), (w, 1250, 640, 1150), (b, 1250, 610, 960)])
    f = hole(T, i, cam, [(a, 1)])
    ink.clear(i)
    typed("about 10:30 am", 64, 150, 84, T, a + 0.2)
    typed("10:43: he calls the sheriffs", 64, 235, 60, T, c, YEL)
    tag(T, a, REAL + "Later that morning")
    return ink.onto(f)


def sheriff(T, a, b, i):
    """What the sheriff told the auditors, on their own page."""
    d = word("h5", "immediate") - 0.7
    cam = path(T, [(a, 720, 330, 1240), (d, 800, 560, 1080), (b, 810, 610, 960)])
    f = paper("page67", cam, i)
    ink.clear(i)
    marker(cam, 640, 228, 1250, 292, 0.0)
    marker(cam, 466, 624, 1176, 656, ease(d, d + 1.2, T))
    strip(T, a - 1)
    tag(T, a - 1, "The real page. " + AUDIT + ", page 67")
    return ink.onto(f)


REEL = ((555, 285, 257), (1205, 285, 257))  # the middle of each reel in the picture, and how far out it turns


def radio(T, a, b, i):
    """The reels turn; everything else in the picture stands still."""
    c, t = word("h6", "radio") - 0.25, word("h6", "tape") - 0.2
    if T < c:
        cam = path(T, [(a, 1190, 800, 1880), (c, 1190, 790, 1760)])
        f = hole(T, i, cam, [(a - 2, 1)])
        ink.clear(i)
        typed("The sheriff sends a man to look.", 64, 150, 76, T, a + 0.2)
        tag(T, a, REAL + "Later that morning")
        return ink.onto(f)
    src = ROOM["tape"].m.copy()
    for k, (x, y, r) in enumerate(REEL):
        n = r + 4
        p = src[y - n : y + n, x - n : x + n]
        q = cv2.warpAffine(p, cv2.getRotationMatrix2D((n, n), 40 * (T - c) * (1.0 if k == 0 else 1.25), 1), (2 * n, 2 * n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = np.zeros((2 * n, 2 * n), np.uint8)
        cv2.circle(g, (n, n), r, 255, -1, cv2.LINE_AA)
        g = cv2.merge([g] * 3)
        src[y - n : y + n, x - n : x + n] = cv2.add(cv2.multiply(q, g, scale=1 / 255), cv2.multiply(p, cv2.bitwise_not(g), scale=1 / 255))
    cx, cy, w = path(T, [(c, 880, 480, 1700), (b, 880, 470, 1420)])
    s = W / w
    f = cv2.warpAffine(src, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    f = develop_colour(f, i, _colour.DAY, 1.0)
    ink.clear(i)
    k = ease(t, t + 0.4, T)
    ink.fill(rect(0, H - 270, W, 270), (12, 12, 14), 0.62 * k)
    typed("The recorded programme went on first.", 960, H - 140, 84, T, t, WHT, "m")
    tag(T, c, "Reconstruction. From the audit, page 67")
    return ink.onto(f)


def smaller(T, a, b, i):
    """The idea of the film in one picture: the words shrink each time somebody passes them on."""
    f = board(T, i, 0.22)
    ink.clear(i)
    t = [a + 0.1, word("h7", "warning") - 0.1, word("h7", "passed") + 0.1, word("h7", "smaller") - 0.4]
    rows = (("The engineer", "Get ready to move people.", 100, WHT, 290), ("One sheriff", "Someone should go and look.", 68, WHT, 470), ("The radio", "After this programme.", 44, WHT, 620), ("In the valley", "Is it serious?", 28, YEL, 740))
    for t0, (who, s, z, col, y) in zip(t, rows):
        typed(who, 150, y, 40, T, t0, DIM)
        typed(s, 520, y, z, T, t0 + 0.15, col)
    ink.text("The words are ours. What each of them did is in the audit, pages 66 and 67", 64, H - 54, 34, WHT, 1, "label", alpha=0.8 * ease(a, a + 0.5, T))
    return ink.onto(f)


# ---------------------------------------------------------------- that morning
STILL = (1235, 575, 1130)  # the part of the view that all four photographs show


def leaking(T, a, b, i):
    """Two yellow machines in the first photograph. In the second they are not there any more."""
    t, s, g = word("p2", "two") - 0.3, word("p2", "slid") - 0.3, word("p2", "both") - 0.2
    cam = path(T, [(a, 1190, 805, 1930), (t - 0.2, 1190, 780, 1760), (t + 1.2, 1160, 455, 800), (s - 0.2, 1160, 450, 760), (s + 1.0, *STILL), (b, *STILL)])
    f = hole(T, i, cam, [(a - 2, 1), (s, 2)])
    ink.clear(i)
    al = 1 - ease(s - 0.3, s + 0.2, T)
    if al > 0:
        for k, (x, y) in enumerate(((1090, 362), (1221, 306))):
            ink.ring(*M(cam, [(x, y)])[0], 62, 46, ease(t + 0.7 + 0.25 * k, t + 1.2 + 0.25 * k, T), YEL, 8, tilt=0, alpha=al)
        typed("probably the two bulldozers", 64, 930, 76, T, t + 1.3, YEL, al=al)
    typed("both drivers got out", 64, 150, 76, T, g, WHT)
    tag(T, a, "Real photographs, US Bureau of Reclamation. 5 June 1976, before noon")
    return ink.onto(f)


def climbing(T, a, b, i):
    c = word("p3", "climbing") - 0.4
    f = hole(T, i, STILL, [(a - 2, 2), (c - 0.3, 3), (b - 1.0, 4)])
    ink.clear(i)
    tag(T, a - 1, "Real photographs, US Bureau of Reclamation. Lined up by us, in the order in which the hole grew")
    return ink.onto(f)


def broke(T, a, b, i):
    """Said once, then the picture and the water, and nothing else."""
    c = word("p4", "broke") - 0.15
    if T < c:
        f = hole(T, i, path(T, [(a, *STILL), (c, 1150, 640, 1560)]), [(a - 2, 4)])
        ink.clear(i)
        typed("11:57 am", 64, 150, 104, T, word("p4", "three") - 0.2)
        tag(T, a - 1, "Real photographs, US Bureau of Reclamation. 5 June 1976")
        return ink.onto(f)
    f = pic("breach", path(T, [(c, 700, 600, 1060), (b, 694, 660, 1370)]), i)
    ink.clear(i)
    tag(T, c, REAL + "5 June 1976")
    return ink.onto(f)


def minutes(T, a, b, i):
    """How long the warning was, and how long it could have been."""
    f = pic("after", path(T, [(a, 820, 640, 1560), (b, 800, 620, 1420)]), i, NIGHT, 0.40)
    ink.clear(i)
    X = lambda m: 250 + (m - 570) * (1420 / 147)  # 9:30 is minute 570
    y, s, h = 600, word("p5", "seventy") - 0.3, word("p6", "half") - 0.4
    ink.line([(170, y), (1750, y)], ease(a, a + 0.6, T), WHT, 6, 1, 0)
    for m, t, u, v, an in ((643, word("p5", "first") - 0.2, "10:43", "the call", "m"), (717, word("p5", "moment") - 0.3, "11:57", "the dam is gone", "m"), (570, h, "9:30", "your decision", "m")):
        dot((X(m), y), 20, WHT if m != 570 else YEL, ease(t, t + 0.3, T))
        typed(u, X(m), y + 92, 64, T, t, WHT if m != 570 else YEL, an)
        typed(v, X(m), y + 150, 44, T, t + 0.15, DIM, an)
    k = ease(s, s + 1.0, T)
    ink.line([(X(643), y - 46), (X(643) + (X(717) - X(643)) * k, y - 46)], 1, WHT, 22, min(1, 3 * k), 0)
    typed("74 minutes", (X(643) + X(717)) / 2, y - 110, 92, T, s + 0.3, WHT, "m")
    k = ease(h + 0.3, h + 1.5, T)
    if k > 0:
        ink.line([(X(717), y - 250), (X(717) + (X(570) - X(717)) * k, y - 250)], 1, YEL, 22, min(1, 3 * k), 0)
    typed("147 minutes", (X(570) + X(717)) / 2, y - 310, 92, T, word("p6", "twice") - 0.3, YEL, "m")
    tag(T, a, REAL + "6 June 1976, darkened. Times: Bureau of Reclamation")
    return ink.onto(f)


def flood(T, a, b, i):
    """The map, then the valley itself. The number is said once and stays on the screen quietly."""
    c, e = word("a1", "towns") + 0.45, starts("a1") + 0.2
    n = word("a1", "eleven") - 0.2
    if T < c:
        f = board(T, i, 0.30)
        ink.clear(i)
        valley(T, a - 2, a - 2, ease(a + 0.1, c + 0.3, T))
        tag(T, a - 1, "Map drawn by us, simplified. The flooded area is only sketched")
        return ink.onto(f)
    f = pic("rexburg", path(T, [(c, 552, 470, 1080), (b, 552, 500, 960)]), i, dark=1 - 0.30 * ease(n - 0.3, n + 0.5, T))
    ink.clear(i)
    typed("11 people died.", 960, 560, 104, T, n, WHT, "m")
    tag(T, c, REAL + "Rexburg, 5 June 1976. Photo: P. Aberle")
    return ink.onto(f)


def out_in_time(T, a, b, i):
    f = pic("rexburg", path(T, [(a, 552, 560, 960), (b, 552, 640, 1080)]), i, dark=0.96)
    ink.clear(i)
    d, w = word("a2", "daylight") - 0.3, word("a2", "warning") - 0.3
    typed("daylight", 64, 150, 76, T, d)
    typed("a warning, in the end", 64, 235, 76, T, w)
    tag(T, a - 1, REAL + "Rexburg, 5 June 1976. Photo: P. Aberle")
    return ink.onto(f)


# ---------------------------------------------------------------- the report
def again(T, a, b, i):
    f = rebuilt("folder", path(T, [(a, 880, 505, 1700), (b, 880, 505, 1380)]), i, 0.95)
    ink.clear(i)
    n = word("x1", "numbers") - 0.3
    typed("The lake: +18 m", 64, 150, 76, T, n, WHT)
    typed("One well: +46 m", 64, 245, 76, T, n + 0.5, YEL)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def page(T, a, b, i):
    """The sentence the film began with, where it was printed; then the one that hurts."""
    w, e, o = word("x2", "arrived") - 0.4, starts("x3") - 0.2, word("x3", "opening") - 0.6
    cam = path(T, [(a, 745, 900, 1340), (w, 745, 1080, 1100), (e, 745, 1090, 1060), (e + 1.6, 745, 1262, 1070), (b, 745, 1275, 1040)])
    f = paper("page51", cam, i)
    ink.clear(i)
    marker(cam, 468, 1083, 1058, 1113, ease(w, w + 1.4, T))
    marker(cam, 260, 1301, 1222, 1331, ease(o, o + 1.2, T))
    marker(cam, 260, 1329, 790, 1358, ease(o + 1.2, o + 1.9, T))
    strip(T, a - 1)
    tag(T, a - 1, "The real page. " + AUDIT + ", page 51")
    return ink.onto(f)


def slow_way(T, a, b, i):
    f = rebuilt("folder", path(T, [(a, 880, 505, 1500), (b, 880, 505, 1700)]), i, 0.55)
    ink.clear(i)
    w, s, y = word("x4", "written") - 0.2, word("x4", "sent") - 0.2, word("x4", "slow") - 0.4
    typed("Written down.", 960, 400, 104, T, w, WHT, "m")
    typed("Sent.", 960, 540, 104, T, s, WHT, "m")
    typed("One day late.", 960, 690, 124, T, y, YEL, "m")
    tag(T, a - 1, "Reconstruction")
    return ink.onto(f)


# ---------------------------------------------------------------- the one thing to take home
def lesson(T, a, b, i):
    d, c, h = word("e1", "don") - 0.2, word("e1", "call") - 0.15, word("e1", "worried") - 0.4
    f = rebuilt("phone", path(T, [(a, 880, 500, 1700), (b, 820, 500, 1240)]), i, 0.96 - 0.20 * ease(c - 0.5, c, T), dx=-24 + 48 * T / b)
    ink.clear(i)
    typed("Don’t leave it in the report.", 960, 210, 92, T, d, WHT, "m")
    typed("Call.", 960, 900, 190, T, c, YEL, "m")
    typed("And say how worried you are.", 960, 1000, 68, T, h, WHT, "m")
    tag(T, a, "Reconstruction", c)
    return ink.onto(f)


def your(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    typed("When would you have called?", 960, 300, 112, T, a + 0.2, WHT, "m")
    for k, (u, v) in enumerate((("7 to 8 am", "the first mud"), ("9:30 am", "the leak grows"), ("10:43 am", "when he called"))):
        t = word("e2", "when") + 0.35 * k
        x = 180 + 540 * k
        ink.line(loop(rect(x, 450, 480, 260)), ease(t, t + 0.4, T), WHT, 6, 1, 0)
        typed(u, x + 240, 575, 78, T, t, WHT, "m")
        typed(v, x + 240, 660, 50, T, t + 0.1, DIM, "m")
    return ink.onto(f)


def ending(T, a, b, i):
    s = word("e3", "standing") - 0.3
    f = pic("vajont", path(T, [(a, P["vajont"].w / 2, P["vajont"].h * 0.46, P["vajont"].w * 0.96), (b, P["vajont"].w / 2, P["vajont"].h * 0.50, P["vajont"].w * 0.80)]), i, dark=0.72)
    ink.clear(i)
    typed("Watch next: Vajont, 1963", 64, 170, 92, T, a + 0.3)
    typed("the dam that never broke", 64, 265, 64, T, s, YEL)
    tag(T, a, "Real photograph, US Army, 1963")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, hook),
    ("o2", 0.12, gone),
    ("q1", 0.25, first),
    ("q2", 0.2, second),
    ("q3", 0.2, third),
    ("q4", 0.35, cards),
    ("r1", 0.4, dam),
    ("r2", 0.3, soil),
    ("c1", 0.35, cracked),
    ("c2", 0.25, cement),
    ("c3", 0.4, grain),
    ("f1", 0.5, lake),
    ("f2", 0.25, fill),
    ("f4", 0.35, drain),
    ("w1", 0.45, wells),
    ("w5", 0.4, alarmed),
    ("w6", 0.3, into),
    ("m1", 0.5, clear),
    ("m3", 0.4, muddy),
    ("m5", 0.25, inside),
    ("v1", 0.5, office),
    ("v2", 0.3, below),
    ("v3", 0.35, weigh),
    ("v5", 0.35, vote),
    ("h1", 0.5, offices),
    ("h4", 0.35, burst),
    ("h5", 0.4, sheriff),
    ("h6", 0.3, radio),
    ("h7", 0.35, smaller),
    ("p1", 0.5, leaking),
    ("p3", 0.35, climbing),
    ("p4", 0.35, broke),
    ("p5", 0.3, minutes),
    ("a1", 0.5, flood),
    ("a2", 0.4, out_in_time),
    ("x1", 0.5, again),
    ("x2", 0.25, page),
    ("x4", 0.35, slow_way),
    ("e1", 0.5, lesson),
    ("e2", 0.4, your),
    ("e3", 0.35, ending),
]
