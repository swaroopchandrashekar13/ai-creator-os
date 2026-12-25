"""The Chandrayaan film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

The pictures of the Moon are NASA's, the photographs of the landers and the picture taken by the rover are ISRO's, and the passages are
cut out of the real pages; no word in them is changed. The ground in the reconstructions is our own invention (scenes/src/moon.c), and
so is the table with the two laptops. The lander is a simplified model after ISRO's photographs. Nobody is shown."""

import json
from pathlib import Path

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403
from ...parts import *  # noqa: F403
from ...parts import Passage, loupe, plate, shade
from ...scenes import Cut, Flight, Monitor, Still, jet, put

BASED_ON = (_colour, _parts, _scenes)
PHOTOS = Path(__file__).parent / "photos"
SCENES = Path(__file__).parent / "scenes"
FLOWN = {"areas": "choose"}  # flights that are not called like their shot
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
PLACES = json.loads((SCENES / "places.json").read_text(encoding="utf-8"))  # where the engines and the screens are in the rendered pictures
PAPER, GREEN = (232, 226, 210), (150, 214, 160)
PIB, CHAIR = "Department of Space, answer in parliament, 20 November 2019", "S. Somanath, chairman of ISRO, 10 July 2023"
PAGE = lambda s: "From the real page, enlarged: " + s
ink = INK

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.92) for n in ("vikram", "newlander", "columbia")}
MOON = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=1.0, con=1.0, lift=0, sharpen=0) for n in ("before", "after", "ratio", "ejecta", "region", "rover", "above", "abovenear")}
_roll = cv2.imread(str(PHOTOS / "landing.jpg"))


def _photo(m):
    c = ColourPhoto.__new__(ColourPhoto)
    c.m, c.h, c.w = [m], m.shape[0], m.shape[1]
    return c


LANDING = [_photo(_roll[900 * k : 900 * (k + 1)]) for k in range(12)]  # twelve pictures from the real film of the landing, in order
CLIP = {  # (row, first word, last word) on the page, for each line on the screen
    "answer": Passage(PHOTOS / "answer.jpg", [[(2, 8, 13)], [(2, 14, 14), (3, 0, 4)], [(3, 5, 8)]], 74),
    "hard": Passage(PHOTOS / "answer.jpg", [[(5, 5, 10)], [(6, 0, 5)], [(6, 6, 7)]], 66),
    "notfound": Passage(PHOTOS / "notfound.jpg", [[(8, 0, 4)], [(8, 5, 8)], [(8, 9, 14), (9, 0, 0)]], 70),
    "tip": Passage(PHOTOS / "tip.jpg", [[(10, 3, 4)], [(10, 5, 6), (11, 0, 1)], [(11, 2, 5)], [(11, 6, 7)]], 60),
}

CRUISE, RUSH, BELOW = Cut(SCENES / "cruise.webp"), Cut(SCENES / "rush.webp"), Cut(SCENES / "below.webp")
TURN = [Cut(SCENES / "turn" / f"{k:02d}.webp") for k in range(27)]  # from lying on its side (84 degrees) to upright and past it, four degrees apart
TABLE = Still(SCENES / "laptops.jpg")
grown = lambda q: np.mean(q, 0) + (np.asarray(q, float) - np.mean(q, 0)) * 1.012  # a little larger than the glass, or its white edge shows
SCREENS = [Monitor(TABLE, grown(PLACES[k]), (1280, 800)) for k in ("left", "right")]
FLY = {p.stem: Flight(p) for p in SCENES.glob("*.mp4")}
MARKS = {p.stem: {k: v for k, v in np.load(p).items()} for p in SCENES.glob("*.npz")}
BD = _photo(cv2.GaussianBlur(cv2.resize(MOON["region"].m[0][300:1379], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 16))


# ------------------------------------------------------------------------------------------------ pictures
def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def moon(n, cam, i, dark=1.0):
    """A real picture of the Moon, exactly as it was taken; the camera only moves closer."""
    return develop_colour(MOON[n].at(*cam), i, _colour.DAY, dark)


def board(T, i, dark=0.42):
    """Out of focus, dark blue: something to lay a page on."""
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 520), i, NIGHT, dark)


def rebuilt_flight(n, t):
    """The invented ground, t seconds into that flight. A flight that is over stands still."""
    return FLY[n].at(int(round(t * 30))).copy()


def burning(f, to, spots, k, T, length, wide, seed=0):
    """Fire at every engine; `to` says where a point of the rendered lander is on the screen."""
    for j, (n, tip) in enumerate(spots):
        jet(f, to(*n), to(*tip), length, wide, k, T, seed + j)


def rebuilt_cruise(T, f, x, y, size, k, tilt=0.0):
    """Vikram on its side, braking: its engines point to where it is going."""
    q = 4 * math.sin(T * 0.9) + 2 * math.sin(T * 1.7)
    g, to = put(CRUISE, f, x, y + q, size, tilt + 0.5 * math.sin(T * 0.7))
    s = size / CRUISE.w
    burning(f, to, PLACES["cruise"], k, T, 620 * s, 120 * s)
    f, _ = put(CRUISE, f, x, y + q, size, tilt + 0.5 * math.sin(T * 0.7))
    return f


def rebuilt_table(T, i, cam, left=None, right=None, dark=1.0):
    """Two laptops at night. What stands on their screens are the real pictures."""
    f = SCREENS[0].at(left if left is not None else np.zeros((800, 1280, 3), np.uint8), *cam)
    q = SCREENS[1]
    g = q.at(right if right is not None else np.zeros((800, 1280, 3), np.uint8), *cam)
    m = cv2.absdiff(g, q.room.at(*cam))  # only the second screen is taken from the second drawing
    cut = int((kit.W / cam[2]) * (TABLE.w / 2 - cam[0]) + kit.W / 2)
    if 0 < cut < kit.W:
        f[:, cut:] = g[:, cut:]
    elif cut <= 0:
        f = g
    del m
    return develop_colour(f, i, _colour.DAY, dark)


def shown(n, cam):
    """A real picture on a laptop screen."""
    cx, cy, w = cam
    s = 1280 / w
    f = cv2.warpAffine(MOON[n].m[0], np.float32([[s, 0, 640 - s * cx], [0, s, 400 - s * cy]]), (1280, 800), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return cv2.convertScaleAbs(f, alpha=1.25, beta=6)


def middle(n):
    """Where a passage starts, to stand in the middle."""
    return (kit.W - CLIP[n].w) / 2


def lay(T, f, n, x, y, t0, t1=1e9):
    """Words from the page, on the picture."""
    return CLIP[n].lay(f, x, y, ease(t0, t0 + 0.45, T) * (1 - ease(t1 - 0.3, t1, T)))


def pen(T, n, x, y, t0, t1, lines=None, al=1.0):
    """The highlighter goes over them while they are said."""
    CLIP[n].read(x, y, clamp((T - t0) / max(0.05, t1 - t0)), lines, al=al)


def ring(p, r, k, col=YEL, w=8):
    q = np.linspace(-math.pi / 2, 1.5 * math.pi, 90)
    ink.line(np.stack([p[0] + r * np.cos(q), p[1] + r * np.sin(q)], 1), k, col, w, 1, 0)


def outline(mark, j, col, k=1.0, w=7, fill=0.0, al=1.0):
    """The edge of a landing area on the ground, in picture j of its flight."""
    p = mark[min(j, len(mark) - 1)]
    p = p[np.isfinite(p).all(1)]
    if len(p) > 2:
        p = np.clip(p, -4000, 6000)
        if fill > 0:
            ink.fill(p, col, fill * al)
        ink.line(p, k, col, w, al, 0)
    return p


def height(T, a, km, lost=False, al=1.0):
    """How high it still is: a line from 30 kilometres down to the ground, and one dot."""
    x, y0, y1 = 1790, 190, 860
    k = al * ease(a, a + 0.5, T)
    at = lambda h: y1 - (y1 - y0) * h / 30.0
    ink.line([(x, y0), (x, y1)], 1, WHT, 5, 0.75 * k, 0)
    for h, s in ((30, "30 km"), (0, "the Moon")):
        ink.line([(x - 16, at(h)), (x + 16, at(h))], 1, WHT, 5, 0.75 * k, 0)
        ink.text(s, x - 40, at(h) + 15, 46, WHT, 1, "type", "r", 0.9 * k)
    dot((x, at(km)), 17, RED if lost else YEL, k)
    return at(km)


# ---------------------------------------------------------------- the first fifteen seconds
HIT = (1092, 1092)  # where Vikram hit the ground, in the three pictures that show the same place


def hook(T, a, b, i):
    """The real picture, full screen, and a magnifying glass that does not find it either."""
    cam = path(T, [(a - 1.0, 1096, 1110, 1980), (b, 1090, 1100, 1560)])
    g = MOON["after"].at(*cam)
    s = word("o1", "can") - 0.3
    k = ease(s, s + 0.5, T)
    if k > 0:
        t = T - s
        u, v = 640 + 330 * t, 640 - 210 * math.sin(1.15 * t + 0.4)
        near = MOON["after"].at(cam[0] + (u - kit.W / 2) * cam[2] / kit.W, cam[1] + (v - kit.H / 2) * cam[2] / kit.W, cam[2] / 2.3)
        g = loupe(g, near, u, v, 215 * (0.7 + 0.3 * k), k)
    f = shade(develop_colour(g, i, _colour.DAY), 330, 0.72)
    ink.clear(i)
    typed("India’s lost Moon lander is in this picture", 64, 150, 76, T, a - 0.4)
    typed("Can you see it?", 64, 246, 76, T, s, YEL)
    tag(T, a - 1, "Real picture, NASA’s Lunar Reconnaissance Orbiter, 11 November 2019")
    return ink.onto(f)


def chennai(T, a, b, i):
    n = word("o2", "then") - 0.3
    if T < n:
        f = shade(moon("region", path(T, [(a, 760, 760, 1330), (n + 1, 980, 900, 1220)]), i, 0.92), 330, 0.72)
        ink.clear(i)
        typed("NASA’s team: not found", 64, 150, 82, T, word("o2", "couldn") - 0.4)
        tag(T, a, "Real picture, NASA. The planned landing region, 87 km across")
        return ink.onto(f)
    f = rebuilt_table(T, i, path(T, [(n, 1104, 560, 2140), (b, 1104, 500, 1760)]), shown("after", (1096, 1096, 1500)), shown("before", (1096, 1096, 1500)))
    ink.clear(i)
    typed("Chennai, India", 64, 150, 82, T, n + 0.1)
    typed("found it at home", 64, 246, 66, T, word("o2", "home") - 0.3, YEL)
    tag(T, n - 1, "Reconstruction of how he worked, with NASA’s real pictures on the screens")
    return ink.onto(f)


def braked(T, a, b, i):
    f = rebuilt_flight("braked", T - a)
    f = rebuilt_cruise(T, f, 1220 - 14 * (T - a), 560, 1500, ease(a - 0.6, a + 0.3, T))
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.62)
    ink.clear(i)
    typed("It braked", 64, 170, 104, T, word("o3", "braked") - 0.25)
    typed("too well", 64, 290, 104, T, word("o3", "too") - 0.1, YEL)
    tag(T, a, "Reconstruction, simplified")
    return ink.onto(f)


def first(T, a, b, i):
    f = moon("after", path(T, [(a, 1100, 1080, 1420), (b, 1110, 1080, 1300)]), i)
    ink.clear(i)
    asked(T, 1, "Where is it?", a + 0.1)
    tag(T, a, "Real picture, NASA")
    return ink.onto(f)


def rebuilt_below(T, i, cam, k, dark=1.0, sky=0.0):
    """The five engines from below. Behind them there is nothing."""
    f = np.full((kit.H, kit.W, 3), (12, 9, 8), np.uint8)
    f = BELOW.over(f, *cam)
    s = kit.W / cam[2]
    to = lambda u, v: ((u - cam[0]) * s + kit.W / 2, (v - cam[1]) * s + kit.H / 2)
    if k > 0:
        burning(f, to, PLACES["below"], k, T, 420 * s * (0.75 + 0.35 * min(1.3, k)), 150 * s, 3)
    return develop_colour(f, i, _colour.DAY, dark)


def second(T, a, b, i):
    f = rebuilt_below(T, i, path(T, [(a, 960, 560, 1760), (b, 960, 580, 1620)]), 0.8)
    ink.clear(i)
    asked(T, 2, "How can good brakes crash it?", a + 0.1)
    tag(T, a, "Reconstruction, simplified")
    return ink.onto(f)


def third(T, a, b, i):
    f = moon("rover", path(T, [(a, 720, 560, 1330), (b, 690, 540, 1200)]), i)
    ink.clear(i)
    asked(T, 3, "What did India change?", a + 0.1)
    tag(T, a, "Real photograph, ISRO, August 2023")
    return ink.onto(f)


def cards(T, a, b, i):
    """Four pieces of evidence, face down, and the choice at the end of them."""
    f = board(T, i)
    ink.clear(i)
    for n in range(4):
        t = word("q4", "evidence") - 0.2 + 0.26 * n
        k = ease(t, t + 0.35, T)
        x, y = 170 + 300 * n, 290 + 24 * (1 - k)
        ink.fill(rect(x + 8, y + 12, 250, 380), (0, 0, 0), 0.38 * k)
        ink.fill(rect(x, y, 250, 380), PAPER, 0.97 * k)
        ink.fill(rect(x, y, 250, 12), RED, k)
        ink.text(str(n + 1), x + 125, y + 230, 150, (34, 32, 34), 1, "type", "m", k, 0.0)
        ink.text("EVIDENCE", x + 125, y + 330, 38, RED, 1, "label", "m", k, 0.0)
    t = word("q4", "charge") - 0.6
    k = ease(t, t + 0.4, T)
    ink.line(loop(rect(1410, 290, 340, 380)), k, YEL, 8, 1, 0)
    typed("A or B?", 1580, 505, 84, T, t, YEL, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 1: the way down
def ready(T, a, b, i):
    f = shade(pic("vikram", path(T, [(a, 610, 520, 1215), (b, 640, 480, 1010)]), i), 340, 0.45, True)
    ink.clear(i)
    evidence(T, a + 0.2, 1, "The way down", "Department of Space, 20 November 2019")
    t = word("d1", "vikram") - 0.2
    typed("Vikram", 64, kit.H - 200, 120, T, t)
    typed("the lander of Chandrayaan-2", 64, kit.H - 122, 58, T, t + 0.4, YEL)
    tag(T, a, "Real photograph, ISRO, before the launch in July 2019. It stands on top of its orbiter")
    return ink.onto(f)


def parachute(T, a, b, i):
    k = word("d2", "engines") - 0.55
    f = rebuilt_flight("parachute", T - a)
    f = rebuilt_cruise(T, f, 1330 - 26 * (T - a), 470 + 6 * (T - a), 620, ease(k, k + 0.7, T), 6)
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.5)
    ink.clear(i)
    typed("no air", 64, 160, 90, T, word("d2", "air") - 0.3)
    typed("no parachute", 64, 270, 90, T, word("d2", "parachute") - 0.3)
    typed("only the engines", 64, 380, 90, T, k, YEL)
    tag(T, a, "Reconstruction, simplified")
    return ink.onto(f)


def down(T, a, b, i):
    """Two numbers for the start, two for the end of the first phase. In between, the dot."""
    s, e = word("d3", "thirty"), word("d4", "seven")
    k = ease(s, e + 0.5, T)
    km = math.exp(math.log(30) + (math.log(7.4) - math.log(30)) * k)
    f = rebuilt_flight("down", T - a)
    f = rebuilt_cruise(T, f, 1130, 560 + 30 * k, 880, 1.0, 10 - 8 * k)
    f = shade(develop_colour(f, i, _colour.DAY), 380, 0.6)
    ink.clear(i)
    height(T, a + 0.2, km)
    q = word("d4", "down") - 0.3
    o = 1 - ease(e - 0.7, e - 0.3, T)
    typed("30 km up", 64, 160, 92, T, s - 0.3, WHT, "l", o)
    typed("6,059 km/h", 64, 270, 92, T, word("d3", "six") - 0.3, YEL, "l", o)
    typed("7.4 km up", 64, 160, 92, T, e - 0.2)
    typed("526 km/h", 64, 270, 92, T, q, YEL)
    typed("as planned", 64, 372, 70, T, word("d4", "exactly") - 0.2, GREEN)
    tag(T, a, "Reconstruction. Numbers: " + PIB + ": 1683 and 146 m/s")
    return ink.onto(f)


def silence(T, a, b, i):
    """The picture stops where the signal stopped."""
    s = word("d5", "stopped")
    k = ease(s, s + 0.25, T)
    km = 7.2 + (2.1 - 7.2) * ease(a, s, T)
    f = rebuilt_flight("silence", T - a)
    f = rebuilt_cruise(min(T, s), f, 1130, 580, 880, 1.0, 2)
    if k > 0:
        g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.convertScaleAbs(mix(f, g, k), alpha=1 - 0.58 * k)
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.6)
    ink.clear(i)
    height(T, a - 1, km, T > s)
    typed("2.1 km up", 64, 160, 92, T, word("d5", "two") - 0.2)
    typed("no signal", 64, 280, 104, T, s, RED)
    tag(T, a, "Reconstruction. ISRO, 7 September 2019")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 2: the pictures
def flyover(T, a, b, i):
    """The camera goes over the place the way the spacecraft did."""
    c, x, y = word("s1", "but") - 0.3, middle("notfound"), 560
    f = moon("region", path(T, [(a, 640, 560, 1260), (b, 1180, 1220, 1260, 1)]), i, 1 - 0.42 * ease(c, c + 0.5, T))
    f = lay(T, shade(f, 330, 0.5), "notfound", x, y, c)
    ink.clear(i)
    evidence(T, a + 0.2, 2, "The pictures", "NASA’s Lunar Reconnaissance Orbiter, 2019")
    typed("17 September 2019", 1856, 150, 76, T, a + 0.4, WHT, "r")
    pen(T, "notfound", x, y, word("s1", "couldn") - 0.3, ends("s1"))
    tag(T, a, "Real picture, NASA. The planned landing region, 87 km across", c)
    tag(T, c, PAGE("NASA, 26 September 2019"))
    return ink.onto(f)


def laptops(T, a, b, i):
    """The new picture on one screen, the old one on the other, and the same place in both."""
    n, o, h = word("s2", "new") - 0.35, word("s2", "old") - 0.35, word("s2", "nights") - 0.9
    w = 1500 - 420 * ease(o + 0.5, b, T)
    u, v = 1096 + 120 * math.sin(0.5 * (T - a)), 1096 + 60 * math.cos(0.4 * (T - a))
    f = rebuilt_table(T, i, path(T, [(a, 1104, 600, 2150), (o + 0.6, 1104, 520, 1900), (b, 1104, 470, 1640)]),
                      shown("after", (u, v, w)) if T > n else None, shown("before", (u, v, w)) if T > o else None)
    f = shade(f, 300, 0.4, True)
    ink.clear(i)
    q = word("s2", "engineer") - 0.2
    typed("Shanmuga Subramanian", 64, kit.H - 190, 84, T, q)
    typed("engineer in Chennai, in his spare time", 64, kit.H - 118, 54, T, q + 0.4, YEL)
    typed("4 or 5 nights", 1856, 130, 72, T, h, WHT, "r")
    tag(T, a, "Reconstruction of how he worked, with NASA’s real pictures on the screens")
    return ink.onto(f)


def compare(T, a, b, i):
    """Before, after, and then both in turn: whoever wants to can play."""
    s = starts("s4") - 0.05
    go = ends("s4") + 0.9
    new = T >= s and (T < go or int((T - go) / 0.75) % 2 == 1)
    cam = path(T, [(a, 1096, 1096, 1560), (go, 1096, 1096, 1300), (b, 1096, 1096, 1040)])
    f = moon("after" if new else "before", cam, i)
    ink.clear(i)
    plate("AFTER" if new else "BEFORE", 90, 160, 110, T, a - 1 if T >= s else a + 0.05, YEL if new else WHT)
    tag(T, a, "Real pictures, NASA. The same place before and after the crash, lined up")
    return ink.onto(f)


def divide(T, a, b, i):
    """One picture divided by the other, the way it is written; and then the result fills the screen."""
    d, g, r = word("s5", "divide") - 0.4, word("s5", "grey") - 0.5, starts("s6") - 0.35
    k = ease(r, r + 0.8, T)
    f = board(T, i, 0.36)
    q = 500
    for n, x, t in (("after", 130, a - 0.1), ("before", 750, a + 0.1), ("ratio", 1370 * (1 - k), g)):
        al = ease(t, t + 0.4, T)
        if al <= 0:
            continue
        if n == "ratio":
            w, h = round(q + (kit.W - q) * k), round(q + (kit.H - q) * k)
            y = round(270 * (1 - k))
            z = 1500 - 420 * ease(r + 0.4, b, T)
            c = MOON[n].at(1096, 1096, z)[:, kit.W // 2 - kit.H // 2 : kit.W // 2 + kit.H // 2] if w < kit.H else MOON[n].at(1096, 1096, z)
            m, x = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA), round(x)
        else:
            w = h = q
            y, m = 270, cv2.resize(MOON[n].at(1096, 1096, 1500)[:, kit.W // 2 - kit.H // 2 : kit.W // 2 + kit.H // 2], (q, q), interpolation=cv2.INTER_AREA)
        e = f[y : y + h, x : x + w]
        e[:] = cv2.addWeighted(m, al, e, 1 - al, 0)
    ink.clear(i)
    o = 1 - ease(r, r + 0.3, T)
    typed("after", 380, 230, 60, T, a, WHT, "m", o)
    typed("before", 1000, 230, 60, T, a + 0.2, WHT, "m", o)
    typed("what changed", 1620, 230, 60, T, g, YEL, "m", o)
    typed("÷", 690, 560, 150, T, d, YEL, "m", o)
    typed("=", 1310, 560, 150, T, g - 0.3, YEL, "m", o)
    h = word("s6", "hit") - 0.5
    z = 1500 - 420 * ease(r + 0.4, b, T)
    p = M((1096, 1096, z), [HIT])[0]
    ring(p, 250, ease(h, h + 0.6, T))
    if T > h:
        plate("Vikram hit the ground here", 960, 960, 66, T, h + 0.3, WHT, "m")
    tag(T, a, "Real pictures, NASA. The division is NASA’s own; the ring is ours")
    return ink.onto(f)


IMPACT, SPECK = (926, 548), (834, 283)  # in ejecta.jpg: NASA's marks for the impact and for the first piece that was found
KM = 1904 / 1190 * 280  # a kilometre there, in its pixels


def speck(T, a, b, i):
    """NASA's own map of the crash. The letter S stands for his name."""
    g, d, m = word("s7", "here") - 0.6, word("s7", "dot") - 0.4, word("s7", "seven") - 0.3
    n = starts("s8") - 0.3
    cam = path(T, [(a, 952, 640, 1500), (g + 0.8, 930, 440, 960), (n, 930, 440, 930), (n + 0.8, 985, 470, 920), (b, 985, 470, 900)])
    f = moon("ejecta", cam, i, 1 - 0.35 * ease(n, n + 0.4, T))
    x, y = kit.W - CLIP["tip"].w - 60, 50  # beside his dot, and clear of the words that NASA printed on the map
    f = lay(T, f, "tip", x, y, n)
    ink.clear(i)
    p, q = M(cam, [IMPACT, SPECK])
    ring(q, 62, ease(g, g + 0.5, T))
    k = ease(m, m + 0.7, T)
    if k > 0:
        u = (q - p) / np.hypot(*(q - p))
        ink.arrow(p + 46 * u, q - 78 * u, k, 0, YEL, 8, 30)
        plate("750 m", (p[0] + q[0]) / 2 + 60, (p[1] + q[1]) / 2 + 30, 74, T, m + 0.2, YEL)
    plate("one bright dot", q[0] - 100, q[1] - 30, 64, T, d, WHT, "r")
    pen(T, "tip", x, y, n + 0.4, ends("s8") + 0.6)
    tag(T, a, "Real picture with NASA’s own marks: green is debris, blue is disturbed soil", n)
    tag(T, n, PAGE("NASA / Arizona State University, 2 December 2019"))
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 3: the answer
def parliament(T, a, b, i):
    n = starts("a2") - 0.3
    if T < n:
        f = moon("ratio", path(T, [(a, 1096, 1096, 1080), (n + 1, 1096, 1096, 1300)]), i, 0.80)
        ink.clear(i)
        typed("Why did it crash?", 960, 560, 130, T, word("a1", "why") - 0.3, WHT, "m")
        tag(T, a, "Real picture, NASA")
        return ink.onto(f)
    x, y, c, z = middle("answer"), 330, word("a2", "reduction") - 0.35, starts("a3") - 0.1
    f = lay(T, board(T, i), "answer", x, y, n + 0.7)
    ink.clear(i)
    evidence(T, n + 0.1, 3, "The answer in parliament", "Press Information Bureau, 20 November 2019")
    pen(T, "answer", x, y, c, ends("a2"), (1, 2))
    typed("It braked too hard.", 960, 850, 116, T, z, YEL, "m")
    tag(T, n, PAGE(PIB))
    return ink.onto(f)


def engines(T, a, b, i):
    """The same five engines, and then more fire than the plan had."""
    h = word("b1", "harder") - 0.3
    k = 0.62 * ease(a - 0.4, a + 0.4, T) + 0.75 * ease(h, h + 0.8, T)
    f = rebuilt_below(T, i, path(T, [(a, 960, 560, 1900), (b, 960, 590, 1560)]), k)
    f = shade(f, 330, 0.6)
    ink.clear(i)
    typed("5 engines", 64, 160, 96, T, word("b1", "five") - 0.3)
    typed("harder than expected", 64, 276, 80, T, h, YEL)
    tag(T, a, "Reconstruction, simplified. " + CHAIR)
    return ink.onto(f)


def errors(T, a, b, i):
    """Two lines that start together. Nothing else is on this chart."""
    f = board(T, i, 0.36)
    ink.clear(i)
    p, e = word("b2", "plan") - 0.9, word("b2", "second") - 0.4
    x = np.linspace(0, 1, 80)
    plan = np.stack([230 + 1400 * x, 300 + 520 * x**1.7], 1)
    real = plan + np.stack([-330 * x**2.4, 70 * x**2.0], 1)
    k, q = ease(p, p + 1.2, T), clamp((T - e) / max(0.5, ends("b2") - e + 0.3))
    ink.line([(150, 900), (1770, 900)], 1, DIM, 6, 0.7, 0)
    ink.text("the Moon", 1760, 965, 46, DIM, 1, "type", "r", 0.9)
    for j in range(0, 78, 4):
        if j / 80 < k:
            ink.line(plan[j : j + 3], 1, WHT, 7, 0.95, 0)
    typed("Strong engines: a good thing?", 960, 560, 92, T, a + 0.1, WHT, "m", 1 - ease(p - 0.3, p, T))
    typed("the plan", plan[60][0] + 60, plan[60][1] - 30, 64, T, p + 0.6)
    if q > 0:
        ink.line(real, q, YEL, 9, 1, 0)
        dot(real[min(79, int(79 * q))], 18, YEL)
        typed("Vikram", real[52][0] - 60, real[52][1] + 70, 64, T, e + 1.2, YEL, "r")
        for j in (24, 40, 56, 72):
            g = ease(e + (ends("b2") - e) * j / 80, e + (ends("b2") - e) * j / 80 + 0.4, T)
            ink.line([plan[j], real[j]], g, RED, 6, 0.9, 0)
        typed("the error", 1345, 862, 58, T, ends("b2") - 0.9, RED)
    tag(T, a, "Drawn by us, not to scale. " + CHAIR)
    return ink.onto(f)


def rebuilt_turn(T, f, angle, x, y, size, k):
    """Vikram, turned by `angle` degrees from upright; 84 is lying on its side."""
    q = min(26.0, max(0.0, (84 - angle) / 4))
    j = int(round(q))
    rest = (j - q) * 4  # what lies between two rendered states is turned in the picture
    s = size / 820
    _, to = put(TURN[j], f, x, y, size, -rest)
    burning(f, to, PLACES["turn"][str(j)], k, T, 560 * s, 96 * s, 5)
    g, _ = put(TURN[j], f, x, y, size, -rest)
    return g


def gauge(T, a, x, y, v, hit):
    """How fast it turns, and the line that the software does not let it cross."""
    k = ease(a, a + 0.5, T)
    r = 170
    q = np.linspace(math.pi, 2 * math.pi, 60)
    ink.fill(np.concatenate([np.stack([x + (r + 34) * np.cos(q), y + (r + 34) * np.sin(q)], 1), [(x + r + 34, y + 56), (x - r - 34, y + 56)]]), (12, 13, 17), 0.55 * k)
    arc = np.stack([x + r * np.cos(q), y + r * np.sin(q)], 1)
    ink.line(arc, 1, WHT, 8, 0.85 * k, 0)
    ink.line(arc[42:], 1, RED, 14, 0.95 * k, 0)
    m = math.pi * (1 + 0.70)
    ink.line([(x + 0.80 * r * math.cos(m), y + 0.80 * r * math.sin(m)), (x + 1.16 * r * math.cos(m), y + 1.16 * r * math.sin(m))], 1, RED, 12, k, 0)
    n = math.pi * (1 + v)
    ink.line([(x, y), (x + 0.92 * r * math.cos(n), y + 0.92 * r * math.sin(n))], 1, RED if hit else YEL, 11, k, 0)
    dot((x, y), 14, WHT, k)
    ink.text("turning speed", x, y + 40, 38, WHT, 1, "label", "m", 0.9 * k, 0.0)


def turn(T, a, b, i):
    """It starts to turn, faster and faster, until the software says no. The pale outline is where it had to be."""
    s, n = word("b3", "turn") - 0.3, word("b3", "software") - 0.1
    h = word("b3", "let") - 0.4
    u = max(0.0, T - s)
    m = h - s
    need = 84 - 74 * clamp(u / (m * 1.15)) ** 1.6
    is_ = 84 - 74 * clamp(u / (m * 1.15)) ** 1.6 if T < n else None
    if is_ is None:  # from here on it turns no faster than it is allowed to
        v0 = 84 - 74 * clamp((n - s) / (m * 1.15)) ** 1.6
        is_ = v0 - 4.2 * (T - n)
    v = 0.12 + 0.58 * clamp(u / max(0.4, n - s)) ** 1.3 + 0.012 * math.sin(T * 9) * (T > n)
    f = rebuilt_flight("turn", T - a)
    x, y, size = 1010, 560, 900
    if T > n:
        g, _ = put(TURN[min(26, max(0, round((84 - need) / 4)))], f, x, y, size)
        f = cv2.addWeighted(f, 1 - 0.30 * ease(n, n + 0.5, T), g, 0.30 * ease(n, n + 0.5, T), 0)
    f = rebuilt_turn(T, f, is_, x, y, size, 1.0)
    f = shade(develop_colour(f, i, _colour.DAY), 340, 0.6)
    ink.clear(i)
    gauge(T, s - 0.2, 1660, 330, v, T > n)
    typed("It had to turn", 64, 160, 90, T, s)
    typed("the software: no", 64, 270, 90, T, n, RED)
    c = word("b4", "nobody") - 0.3
    typed("“we never expected", 64, kit.H - 210, 66, T, c, YEL)
    typed("such high rates”", 64, kit.H - 132, 66, T, c, YEL)
    tag(T, a, "Reconstruction, simplified; the angles are not measured. " + CHAIR)
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 4: the target
def target(T, a, b, i):
    j = int(round((T - a) * 30))
    f = shade(develop_colour(rebuilt_flight("target", T - a), i, _colour.DAY), 330, 0.45)
    ink.clear(i)
    s, w = word("t2", "square") - 0.5, word("t2", "five") - 0.3
    k = ease(s, s + 0.8, T)
    if k > 0:
        p = outline(MARKS["target"]["small"], j, YEL, k, 9, 0.10 * k)
        if T > w and len(p) > 100:
            c, d = p[:48].mean(0), p[-48:].mean(0)  # its left and its near edge
            q0, q1 = p[-1], p[-48]
            n = np.array([0.0, 70.0])
            ink.arrow((q0 + q1) / 2 + n, q0 + n, ease(w, w + 0.4, T), 0, WHT, 6, 24)
            ink.arrow((q0 + q1) / 2 + n, q1 + n, ease(w, w + 0.4, T), 0, WHT, 6, 24)
            plate("500 m", d[0], d[1] + 160, 84, T, w, WHT, "m")
            del c
    evidence(T, a + 0.2, 4, "The target", CHAIR)
    tag(T, a, "Reconstruction: our own ground, the square is to scale")
    return ink.onto(f)


def rush(T, a, b, i):
    j = int(round((T - a) * 30))
    f = rebuilt_flight("rush", T - a)
    k = word("t3", "sped") - 0.2
    y = 520 + 40 * ease(k, b, T) + 5 * math.sin(T * 2.3)
    x, size = 840 + 10 * math.sin(T * 1.1), 760
    ink.clear(i)
    outline(MARKS["rush"]["small"], j, YEL, 1, 8, 0.10)
    f = ink.onto(develop_colour(f, i, _colour.DAY, 1.0, False))
    _, to = put(RUSH, f, x, y, size, 1.2 * math.sin(T * 1.7))
    burning(f, to, PLACES["rush"], 0.85 + 0.5 * ease(k, k + 0.6, T), T, 420, 84, 9)
    f, _ = put(RUSH, f, x, y, size, 1.2 * math.sin(T * 1.7))
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.55)
    ink.clear(i)
    typed("still too far away", 64, 160, 84, T, word("t3", "too") - 0.4, WHT, "l", 1 - ease(k - 0.4, k - 0.1, T))
    typed("so it sped up", 64, 160, 104, T, k, YEL)
    tag(T, a, "Reconstruction, simplified. " + CHAIR)
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.22, b - 0.04, T))


def close(T, a, b, i):
    c, x, y = word("t4", "less") - 0.4, middle("hard"), 660
    cam = path(T, [(a, 1096, 1215, 1060), (b, 1096, 1250, 1240)])
    f = moon("ratio", cam, i, 0.95)
    f = lay(T, f, "hard", x, y, c)
    ink.clear(i)
    p = M(cam, [HIT])[0]
    ring(p, 190, ease(a + 0.2, a + 0.8, T))
    pen(T, "hard", x, y, c + 0.3, ends("t4") + 0.2)
    tag(T, a, "Real picture, NASA. " + PAGE(PIB))
    return ink.onto(f)


def nothing(T, a, b, i):
    """What did what, in that explanation. There is no fourth line saying what broke."""
    f = board(T, i, 0.36)
    ink.clear(i)
    for n, (s, d) in enumerate((("the engines", "pushed"), ("the software", "kept to its limit"), ("the lander", "flew to its target"))):
        t = a + 0.25 + 0.75 * n
        y = 270 + 150 * n
        typed(s, 760, y, 78, T, t, WHT, "r")
        typed(d, 830, y, 78, T, t + 0.2, GREEN)
    s = word("t5", "as") - 0.3
    typed("It all made sense, as long as", 960, 790, 74, T, s, WHT, "m")
    typed("everything went to plan.", 960, 890, 74, T, s + 0.3, YEL, "m")
    tag(T, a, "After the explanation by " + CHAIR)
    return ink.onto(f)


# ---------------------------------------------------------------- the decision
def incharge(T, a, b, i):
    f = shade(pic("newlander", path(T, [(a, 950, 640, 1880), (b, 930, 600, 1560)]), i, _colour.DAY, 0.92), 340, 0.75)
    ink.clear(i)
    typed("You are in charge.", 64, 160, 96, T, word("v1", "charge") - 0.6)
    typed("One lander. One try.", 64, 270, 72, T, word("v1", "one") - 0.3, YEL)
    tag(T, a, "Real photograph, ISRO. The next lander, 2023")
    return ink.onto(f)


def letter(T, s, p, k, col, r=70):
    """A big letter on a dark disc, standing at its area."""
    if k <= 0:
        return
    q = np.linspace(0, 2 * math.pi, 60)
    ink.fill(np.stack([p[0] + r * np.cos(q), p[1] + r * np.sin(q)], 1), (14, 16, 22), 0.80 * k)
    ink.line(np.stack([p[0] + r * np.cos(q), p[1] + r * np.sin(q)], 1), 1, col, 7, k, 0)
    ink.text(s, p[0], p[1] + 0.40 * r, round(1.25 * r), col, 1, "type", "m", k, 0.0)


CYAN = (120, 206, 240)


def two_areas(T, j, ka, kb, w=8, only=None):
    """A and B on the same ground, to scale."""
    m = MARKS["areas"]
    j = min(j, len(m["small"]) - 1)
    s, g = m["small"][j], m["large"][j]
    if kb > 0:
        outline(m["large"], j, CYAN, kb, w, 0.10 * kb * (1.6 if only == "B" else 1))
    if ka > 0:
        outline(m["small"], j, YEL, ka, w, 0.14 * ka)
    return s, g


def choose(T, a, b, i):
    j = int(round((T - a) * 30))
    f = shade(develop_colour(rebuilt_flight("areas", T - a), i, _colour.DAY), 400, 0.62, True)
    ink.clear(i)
    v, o = starts("v2"), starts("v3") - 0.35
    k = ease(o, o + 3.4, T)
    s, g = two_areas(T, j, ease(v - 0.2, v + 0.5, T), ease(o + 1.7, o + 3.0, T))
    letter(T, "A", s[:-1].mean(0), ease(v, v + 0.4, T), YEL, 80 - 30 * k)
    letter(T, "B", g[90:180].mean(0) + (0, 90), ease(o + 2.4, o + 2.9, T), CYAN)
    e = 1 - ease(o - 0.1, o + 0.3, T)
    typed("500 × 500 metres", 64, 895, 74, T, word("v2", "small") - 0.3, YEL, "l", e)
    typed("+ easy to check", 840, 895, 62, T, word("v2", "check") - 0.3, WHT, "l", e)
    typed("− you must hit it exactly", 840, 975, 62, T, word("v2", "hit") - 0.3, WHT, "l", e)
    q = o + 1.8
    typed("4 × 2.5 kilometres", 64, 895, 74, T, max(q, word("v3", "forty") - 0.3), CYAN)
    typed("+ easy to reach", 840, 895, 62, T, max(q, word("v3", "easy") - 0.3))
    typed("− it must find a safe place", 840, 975, 62, T, max(q, word("v3", "find") - 0.3))
    tag(T, a, "Reconstruction: our own ground, both areas are to scale")
    return ink.onto(f)


def held(T, a, i, dark=1.0, near=0.0):
    """The last picture of that flight: both areas in view, coming a little closer."""
    f, z = FLY["areas"].at(10**6), 1 + 0.004 * (T - a) + near
    f = cv2.warpAffine(f, np.float32([[z, 0, kit.W / 2 * (1 - z)], [0, z, kit.H / 2 * (1 - z)]]), (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return develop_colour(f, i, _colour.DAY, dark), lambda p: (np.asarray(p, float) - (kit.W / 2, kit.H / 2)) * z + (kit.W / 2, kit.H / 2)


def both(T, at, ka=1.0, kb=1.0, fb=0.10, fa=0.14):
    m = MARKS["areas"]
    s, g = at(m["small"][-1]), at(m["large"][-1])
    ink.fill(g, CYAN, fb * kb)
    ink.line(g, 1, CYAN, 8, kb, 0)
    ink.fill(s, YEL, fa * ka)
    ink.line(s, 1, YEL, 8, ka, 0)
    letter(T, "A", s[:-1].mean(0), ka, YEL, 50)
    letter(T, "B", g[90:180].mean(0) + (0, 90), kb, CYAN)
    return s, g


def vote(T, a, b, i):
    """Both areas stay in view while you decide."""
    f, at = held(T, a, i, 0.86)
    f = shade(f, 380, 0.7, True)
    ink.clear(i)
    both(T, at)
    e, c = ends("v5") + 0.25, starts("v6")
    k, left = ease(e - 0.3, e, T) * (1 - ease(c - 0.3, c, T)), clamp((e + 5 - T) / 5)
    if k > 0:
        x, y, r = 1720, 190, 96
        q = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi, 90)
        circle = np.stack([x + r * np.cos(q), y + r * np.sin(q)], 1)
        ink.fill(circle, (12, 13, 17), 0.62 * k)
        ink.line(circle, 1, DIM, 9, 0.35 * k, 0)
        ink.line(circle, left, YEL, 12, k, 0)
        ink.text(str(max(1, math.ceil(5 * left))), x, y + 34, 100, WHT, 1, "type", "m", k)
    o = 1 - ease(c - 0.4, c - 0.1, T)
    typed("A: small and known", 480, 940, 72, T, a + 0.1, YEL, "m", o)
    typed("B: 40 times as big", 1440, 940, 72, T, a + 0.35, CYAN, "m", o)
    typed("Write A or B in the comments first.", 960, 940, 80, T, c + 0.05, WHT, "m")
    tag(T, a, "Reconstruction: our own ground, both areas are to scale")
    return ink.onto(f)


# ---------------------------------------------------------------- what India did
def chose(T, a, b, i):
    f, at = held(T, a, i, 0.92, 0.035)
    f = shade(f, 380, 0.7, True)
    ink.clear(i)
    k = ease(word("w1", "b") - 0.2, word("w1", "b") + 0.4, T)
    both(T, at, 1 - 0.75 * k, 1.0, 0.10 + 0.14 * k)
    typed("India chose B", 64, 935, 108, T, word("w1", "b") - 0.3, CYAN)
    typed("4 × 2.5 km, 40 times the area", 1856, 930, 60, T, word("w1", "four") - 0.2, WHT, "r")
    tag(T, a, "Reconstruction, to scale. " + CHAIR)
    return ink.onto(f)


def quote(T, a, b, i):
    """His own words. They stand still, so they can be read."""
    f = pic("newlander", path(T, [(a, 940, 600, 1560), (b, 930, 560, 1320)]), i, _colour.DAY, 0.92 - 0.58 * ease(a + 0.3, a + 1.2, T))
    ink.clear(i)
    n = starts("w3") - 0.2
    typed("The question behind it", 160, 230, 66, T, word("w2", "question") - 0.3, DIM)
    typed("“Instead of a success-based design", 160, 380, 74, T, n)
    typed("in Chandrayaan-2,", 160, 475, 74, T, word("w3", "success") + 0.5)
    typed("we are doing a failure-based design", 160, 600, 74, T, word("w3", "we") - 0.2, YEL)
    typed("in Chandrayaan-3.", 160, 695, 74, T, word("w3", "failure") + 0.5, YEL)
    typed("What all can fail, and how to protect it.”", 160, 850, 74, T, starts("w4") - 0.2)
    tag(T, a, CHAIR + ". Real photograph of the lander: ISRO, 2023")
    return ink.onto(f)


def whatif(T, a, b, i):
    f = shade(pic("newlander", path(T, [(a, 900, 560, 1180), (b, 910, 540, 1020)]), i, _colour.DAY, 0.46), 330, 0.4)
    ink.clear(i)
    for n, (s, w, k) in enumerate((("a sensor fails?", "sensor", 0), ("an engine fails?", "engine", 0), ("our calculation is wrong?", "calculation", 0))):
        t = word("w5", w, k) - 0.35
        typed("What if", 200, 340 + 170 * n, 84, T, t, WHT)
        typed(s, 560, 340 + 170 * n, 84, T, t + 0.1, YEL)
    tag(T, a, "Real photograph, ISRO. The next lander, 2023")
    return ink.onto(f)


def stronger(T, a, b, i):
    """What he said had changed, pointed out on the photograph of the lander."""
    cam = path(T, [(a, 940, 610, 1880), (b, 935, 630, 1780)])
    f = pic("newlander", cam, i, _colour.DAY, 0.92)
    ink.clear(i)
    for s, w, spot, at, start in (("more fuel", "fuel", (610, 430), (300, 250), (300, 285)), ("for a harder landing", "harder", (470, 830), (436, 610), (452, 645)),
                                  ("more solar panels", "panels", (1330, 420), (1552, 230), (1552, 265)), ("power, however it lands", "power", None, (1528, 420), None)):
        t = word("w6", w) - 0.5
        plate(s, at[0], at[1], 66 if spot else 54, T, t, YEL if spot else WHT, "m")
        if spot:
            ink.arrow(start, M(cam, [spot])[0], ease(t + 0.1, t + 0.6, T), 0.10, YEL, 9, 32)
    tag(T, a, "Real photograph, ISRO, 2023. " + CHAIR)
    return ink.onto(f)


# ---------------------------------------------------------------- 23 August 2023
def rolling(T, t0, t1):
    """Which picture of the landing is on, and how far the next one has come up."""
    u = clamp((T - t0) / (t1 - t0)) * 11.0
    k = min(10, int(u))
    return k, ease(0.72, 1.0, u - k), u


def landing(T, a, b, i):
    """The real film, as twelve pictures; each one grows a little, the way the ground did."""
    r = word("l1", "real") - 0.6
    k, q, u = rolling(T, r - 1.2, b - 0.8)
    z = lambda j: LANDING[j].at(600 + 10 * (u - j), 450, 1200 - 60 * clamp((u - j + 0.3) / 1.6))
    f = z(k) if q <= 0 else cv2.addWeighted(z(k), 1 - q, z(k + 1), q, 0)
    f = shade(develop_colour(f, i, _colour.DAY), 330, 0.55 * (1 - ease(ends("l1"), ends("l1") + 1.5, T)))
    ink.clear(i)
    o = 1 - ease(ends("l1") + 0.4, ends("l1") + 1.2, T)
    typed("23 August 2023", 64, 160, 96, T, a + 0.3, WHT, "l", o)
    typed("This is real.", 64, 268, 72, T, r, YEL, "l", o)
    tag(T, a, "Real pictures from the lander’s own camera, 23 August 2023. ISRO, film by semeion.photo (CC BY 2.0)")
    return ink.onto(f)


def landed(T, a, b, i):
    n = word("l2", "fourth") - 0.4
    f = develop_colour(LANDING[11].at(600, 450, 1140 + 10 * (T - a)), i, _colour.DAY, 1 - 0.66 * ease(n - 0.2, n + 0.5, T))
    ink.clear(i)
    typed("It landed.", 960, 560, 170, T, word("l2", "landed") - 0.25, WHT, "m", 1 - ease(n - 0.3, n, T))
    for k, (s, c) in enumerate((("Soviet Union", WHT), ("United States", WHT), ("China", WHT), ("India", YEL))):
        t = n + 0.12 * k + (0.35 if k == 3 else 0)
        typed(str(k + 1), 560, 330 + 140 * k, 96, T, t, RED, "r")
        typed(s, 620, 330 + 140 * k, 96, T, t, c)
    typed("the first near the south pole", 620, 850, 56, T, word("l2", "first") - 0.2, YEL)
    tag(T, a, "Real picture from the lander’s own camera, ISRO")
    return ink.onto(f)


def drove(T, a, b, i):
    f = moon("rover", path(T, [(a, 760, 690, 1500), (b, 660, 620, 1240)]), i)
    ink.clear(i)
    tag(T, a, "Real photograph, ISRO. Vikram on the Moon, taken by its rover, 30 August 2023")
    return ink.onto(f)


DOT = (1160 / 1.0, 636)  # the lander in above.jpg
LANDER_NEAR = (596, 428)  # and in abovenear.jpg


def fromabove(T, a, b, i):
    """The bright dot first. Whose camera it was is written in the picture itself."""
    s = starts("l5") - 0.35
    if T < s:
        cam = path(T, [(a, 640, 560, 1000), (word("l4", "dot"), 610, 500, 640), (s + 1, 606, 480, 560)])
        cam = (cam[0], max(cam[1], cam[2] * kit.H / kit.W / 2 + 296), cam[2])  # the caption above the lander stays out of view
        f = moon("abovenear", cam, i)
        ink.clear(i)
        p = M(cam, [LANDER_NEAR])[0]
        d = word("l4", "bright") - 0.2
        ring(p, 120, ease(d, d + 0.5, T))
        typed("Who took this?", 960, 990, 90, T, word("l4", "know") - 0.3, WHT, "m")
        tag(T, a, "Real picture, ISRO, 23 August 2023")
        return ink.onto(f)
    cam = path(T, [(s, 1240, 760, 1240), (s + 1.4, 1385, 990, 960), (b, 1395, 1002, 900)])
    f = moon("above", cam, i)
    ink.clear(i)
    q = M(cam, [(1284, 1057), (1798, 1057), (1798, 1158), (1284, 1158)])
    t = word("l5", "chundra") + 0.2
    ink.line(loop(q), ease(t, t + 0.7, T), YEL, 9, 1, 0)
    typed("the mission that lost its lander", 960, 170, 84, T, word("l5", "orbiter") - 0.6, WHT, "m")
    tag(T, s, "Real picture with ISRO’s own text; the yellow frame is ours")
    return ink.onto(f)


# ---------------------------------------------------------------- the lesson
def lesson(T, a, b, i):
    f = moon("rover", path(T, [(a, 800, 760, 1560), (b, 760, 720, 1330)]), i, 0.50)
    ink.clear(i)
    s = word("e2", "don") - 0.3
    o = 1 - ease(s - 0.4, s, T)
    typed("1", 330, 380, 120, T, a + 0.1, RED, "r", o)
    typed("a very good plan", 400, 370, 88, T, word("e1", "very") - 0.3, WHT, "l", o)
    t = word("e1", "second") - 0.3
    typed("2", 330, 620, 120, T, t, RED, "r", o)
    typed("a very good plan", 400, 610, 88, T, t + 0.1, WHT, "l", o)
    typed("+ a plan for the day it goes wrong", 400, 730, 78, T, word("e1", "also") - 0.1, YEL, "l", o)
    typed("What has to go right?", 960, 420, 100, T, word("e2", "what") - 0.3, DIM, "m")
    typed("What will I do if it doesn’t?", 960, 620, 118, T, word("e2", "what", 1) - 0.25, YEL, "m")
    tag(T, a, "Real photograph, ISRO, August 2023")
    return ink.onto(f)


def your(T, a, b, i):
    f, at = held(T, a, i, 0.80, 0.02)
    ink.clear(i)
    both(T, at)
    asked(T, "?", "A or B?", a + 0.1)
    tag(T, a, "Reconstruction, to scale")
    return ink.onto(f)


def ending(T, a, b, i):
    s = word("e4", "email") - 0.6
    f = shade(pic("columbia", path(T, [(a, 442, 760, 860), (b, 450, 560, 800)]), i, _colour.DAY, 0.80), 340, 0.6)
    ink.clear(i)
    typed("Next: Kalpana Chawla’s last flight", 64, 170, 88, T, a + 0.3)
    typed("and an email that was never sent", 64, 265, 64, T, s, YEL)
    tag(T, a, "Real photograph, NASA. The launch of Columbia, 16 January 2003")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, hook),
    ("o2", 0.25, chennai),
    ("o3", 0.35, braked),
    ("q1", 0.3, first),
    ("q2", 0.2, second),
    ("q3", 0.2, third),
    ("q4", 0.35, cards),
    ("d1", 0.5, ready),
    ("d2", 0.35, parachute),
    ("d3", 0.4, down),
    ("d5", 0.4, silence),
    ("s1", 0.5, flyover),
    ("s2", 0.35, laptops),
    ("s3", 0.4, compare),
    ("s5", 0.4, divide),
    ("s7", 0.4, speck),
    ("a1", 0.5, parliament),
    ("b1", 0.45, engines),
    ("b2", 0.3, errors),
    ("b3", 0.4, turn),
    ("t1", 0.5, target),
    ("t3", 0.4, rush),
    ("t4", 0.35, close),
    ("t5", 0.4, nothing),
    ("v1", 0.5, incharge),
    ("v2", 0.35, choose),
    ("v4", 0.35, vote),
    ("w1", 0.5, chose),
    ("w2", 0.35, quote),
    ("w5", 0.4, whatif),
    ("w6", 0.35, stronger),
    ("l1", 0.5, landing),
    ("l2", 0.5, landed),
    ("l3", 0.4, drove),
    ("l4", 0.5, fromabove),
    ("e1", 0.5, lesson),
    ("e3", 0.4, your),
    ("e4", 0.35, ending),
]
