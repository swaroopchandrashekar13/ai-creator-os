"""The Columbia film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

The launch film is NASA's own, frame by frame (their frame numbers are in the picture). The shuttle in the reconstructions is NASA's own
3D model, at true scale, and the piece of foam flies from the place where it came off to the panel it hit. Passages of the report are
cut out of its pages as they are printed; no word in them is changed. The crew is named, not shown."""

import json
from pathlib import Path

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403
from ...parts import *  # noqa: F403
from ...parts import Clipping, Passage, plate, shade
from ...scenes import Cut, Monitor, Still

BASED_ON = (_colour, _parts, _scenes)
PHOTOS = Path(__file__).parent / "photos"
SCENES = Path(__file__).parent / "scenes"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
PLACES = json.loads((SCENES / "places.json").read_text(encoding="utf-8"))  # where things are in the rendered pictures, in their pixels
FOAM, PAPER = (236, 158, 92), (232, 226, 210)
BOARD_ = "Report of the Columbia Accident Investigation Board, 2003, page "

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.92) for n in ("liftoff", "launch", "hangar", "panel", "atlantis")}
P["challenger"] = ColourPhoto(PHOTOS / "challenger.jpg", sat=0.85)
ink = INK


def _photo(m):
    c = ColourPhoto.__new__(ColourPhoto)
    c.m, c.h, c.w = [m], m.shape[0], m.shape[1]
    return c


FRAMES = (4912, 4913, 4914, 4915, 4916, 4917, 4919, 4920, 4921, 4922, 4923, 4924, 4925, 4926, 4928, 4929)
_roll = cv2.imread(str(PHOTOS / ("film" + ".jpg")))
FILM = [_photo(_roll[480 * k : 480 * (k + 1)]) for k in range(len(FRAMES))]
# where the foam, and then the cloud, is in each real frame: found by comparing the frames with each other
SEEN = {4917: (217, 141, 15), 4919: (224, 151, 15), 4920: (233, 166, 16), 4921: (235, 184, 17), 4924: (226, 255, 38), 4925: (205, 266, 42), 4926: (205, 300, 54)}

PAGE = lambda n: "From the real page, enlarged: " + BOARD_ + str(n)
SLIDE = Clipping(PHOTOS / "slide.jpg", 1240)
CLIP = {  # (row, first word, last word) on the page, for each line on the screen
    "printed": Passage(PHOTOS / "printed.jpg", [[(0, 9, 15)], [(0, 16, 16), (1, 0, 2)], [(1, 3, 8)]], 72),
    "unknown": Passage(PHOTOS / "unknown.jpg", [[(0, 1, 8)], [(0, 9, 12)], [(0, 13, 15), (1, 0, 1)]], 78),
    "rule": Passage(PHOTOS / "rule.jpg", [[(0, 0, 4)], [(0, 5, 6), (1, 0, 5)], [(1, 6, 8), (2, 0, 0)], [(2, 1, 8)], [(2, 9, 9), (3, 0, 6)], [(4, 0, 6)]], 58),
    "safe": Passage(PHOTOS / "slide.jpg", [[(7, 1, 10)], [(7, 11, 14)]], 64),
    "cancelled": Passage(PHOTOS / "cancelled.jpg", [[(3, 12, 15), (4, 0, 3)], [(4, 4, 9)], [(4, 10, 14)], [(5, 0, 2)]], 70),
    "prove": Passage(PHOTOS / "prove.jpg", [[(2, 0, 5)], [(2, 6, 10)], [(2, 11, 15), (3, 0, 1)], [(3, 2, 4)]], 66),
    "wrong": Passage(PHOTOS / "wrong.jpg", [[(0, 0, 8)], [(0, 9, 13)], [(1, 0, 7)], [(1, 8, 13), (2, 0, 0)]], 58),
    "posters": Passage(PHOTOS / "posters.jpg", [[(0, 11, 15)], [(1, 0, 3)], [(1, 4, 10)], [(1, 11, 15)]], 58),
    "chain": Passage(PHOTOS / "chain.jpg", [[(0, 9, 15)], [(0, 16, 18), (1, 0, 2)]], 76),
    "partly": Passage(PHOTOS / "partly.jpg", [[(3, 11, 15)], [(3, 16, 16), (4, 0, 6)]], 76),
    "mention": Passage(PHOTOS / "mention.jpg", [[(1, 11, 17)], [(1, 18, 19), (2, 0, 6)], [(2, 7, 16)]], 64),
    "concern": Passage(PHOTOS / "concern.jpg", [[(5, 1, 6)], [(5, 7, 10)], [(5, 11, 14)], [(5, 15, 15), (6, 0, 2)]], 60),
}

COLUMBIA, EARTH = Cut(SCENES / "orbit.webp"), Still(SCENES / "earth.jpg")
RESCUE, ENTRY, SIZE, STRIKE = Cut(SCENES / "rescue.webp"), Still(SCENES / "entry.jpg"), Still(SCENES / "size.jpg"), Still(SCENES / "strike.jpg")
BITS = [Cut(SCENES / "foam" / f"{k:02d}.webp") for k in range(24)]
DESK = Monitor(Still(SCENES / "desk.jpg"), PLACES["desk"], (1280, 1024))
MAIL = {n: cv2.imread(str(SCENES / f"{n}.png")) for n in ("mail", "mail_far", "desktop")}
WING = PLACES["wing"]  # the front edge and the tip of the left wing in orbit.webp

BD = _photo(cv2.GaussianBlur(cv2.resize(EARTH.m[500:1300, 200:1622], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 20))
_rng = np.random.default_rng(7)
_dust = sum(w * cv2.normalize(cv2.GaussianBlur(_rng.random((512, 512), np.float32), (0, 0), q), None, 0, 1, cv2.NORM_MINMAX) for w, q in ((0.45, 44), (0.33, 20), (0.22, 9)))
_dust = cv2.normalize(_dust, None, 0, 1, cv2.NORM_MINMAX)
_r = np.hypot(*np.meshgrid(np.linspace(-1, 1, 512), np.linspace(-1, 1, 512)))
DUST = cv2.GaussianBlur((np.clip(1.35 * (1 - _r) - 0.85 * (1 - _dust), 0, 1) ** 1.1).astype(np.float32), (0, 0), 3)


def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def board(T, i, dark=0.40):
    """Out of focus, dark blue: something to lay a page on."""
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 520), i, NIGHT, dark)


def footage(n, cam, i, dark=1.0):
    """One real frame of the launch film."""
    return develop_colour(FILM[n].at(*cam), i, _colour.DAY, dark)


def rolling(T, t0, each):
    """Which frame of the launch film is on at T, if it starts at t0 and shows each one for `each` seconds."""
    return min(len(FILM) - 1, max(0, int((T - t0) / each)))


def rebuilt_orbit(T, i, cam, drift=0.0, dark=1.0, shuttle=True):
    """Columbia over open ocean. The Earth slides by underneath; it is a picture of its own."""
    cx, cy, w = cam
    f = EARTH.at(1200 + 0.55 * (cx - 1152) + drift, 675 + 0.55 * (cy - 648) + 0.35 * drift, 1500 + 0.38 * (w - 2000))
    if shuttle:
        f = COLUMBIA.over(f, cx, cy, w)
    return develop_colour(f, i, _colour.DAY, dark)


def rebuilt_desk(T, i, cam, shown, dark=1.0):
    return develop_colour(DESK.at(shown, *cam), i, _colour.DAY, dark)


def rebuilt(n, cam, i, dark=1.0):
    return develop_colour({"entry": ENTRY, "size": SIZE, "strike": STRIKE}[n].at(*cam), i, _colour.DAY, dark)


def on_screen(n, at=None, send=0.0, close=0.0):
    """What stands on the engineer's screen: the window, a cursor at `at`, and how strongly the button under it lights up."""
    f = MAIL[n].copy()
    for k, (x0, y0, x1, y1), c in ((send, (24, 62, 232, 126), (120, 214, 255)), (close, (1234, 7, 1270, 38), (120, 120, 240))):
        if k > 0:
            s = f[y0:y1, x0:x1]
            s[:] = cv2.addWeighted(s, 1 - 0.45 * k, np.full_like(s, c), 0.45 * k, 0)
    if at:
        q = np.float32([(0, 0), (0, 50), (12, 40), (20, 58), (29, 54), (21, 37), (37, 36)]) * 1.25 + np.float32(at)
        cv2.fillPoly(f, [np.int32(q * 8)], (252, 252, 252), cv2.LINE_AA, 3)
        cv2.polylines(f, [np.int32(q * 8)], True, (20, 20, 24), 3, cv2.LINE_AA, 3)
    return f


def middle(n):
    """Where a passage starts, to stand in the middle."""
    return (kit.W - CLIP[n].w) / 2


def lay(T, f, n, x, y, t0):
    """Words from the page, on the picture."""
    return CLIP[n].lay(f, x, y, ease(t0, t0 + 0.45, T))


def pen(T, n, x, y, t0, t1, lines=None):
    """The highlighter goes over them while they are said."""
    CLIP[n].read(x, y, clamp((T - t0) / max(0.05, t1 - t0)), lines)


def viewfinder(p, half, al, cross=0.0):
    """The corners of a photograph that nobody took."""
    (x, y), (a, b) = p, half
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        ink.line([(x + u * a, y + v * (b - 46)), (x + u * a, y + v * b), (x + u * (a - 46), y + v * b)], 1, YEL, 8, al, 0)
    if cross > 0:
        ink.line([(x - a * 0.80, y - b * 0.76), (x + a * 0.80, y + b * 0.76)], cross, RED, 9, al, 0)


def flight(u):
    """Where the piece of foam is in strike.jpg on its way from the tank (0) to the wing (1), and how far from the camera."""
    (x0, y0, z0), (x1, y1, z1) = PLACES["ramp"], PLACES["panel"]
    z = (1 - u) * z0 + u * z1
    return ((1 - u) * z0 * x0 + u * z1 * x1) / z, ((1 - u) * z0 * y0 + u * z1 * y1) / z, z


def rebuilt_strike(T, i, t0, t1, dark=1.0, spin=16, wide=2200, near=1050, high=0):
    """The piece at its true size, slowed down. The camera goes with it. `high` is how much of the height is used, in a Short."""
    u = clamp((T - t0) / (t1 - t0)) ** 1.7
    x, y, z = flight(u)
    k = ease(t0 - 1.2, t0 + 0.2, T)
    cx, cy, w = 1152 + (x + 0.11 * near - 1152) * k, 648 + (y + 0.04 * near - 648) * k, wide * (near / wide) ** k
    s, h = kit.W / w, w * (high or kit.H) / kit.W / 2
    cx, cy = min(max(cx, w / 2), STRIKE.w - w / 2), min(max(cy, h), STRIKE.h - h)
    f = STRIKE.at(cx, cy, w)
    at = lambda px, py: ((px - cx) * s + kit.W / 2, (py - cy) * s + kit.H / 2)
    if u < 1:
        f = BITS[int(u * spin * 3) % 24].stamp(f, *at(x, y), 1.55 * 20 * PLACES["lens"] / z * s)
    else:
        q = clamp((T - t1) / 1.5)
        for n, (dx, dy, r, d) in enumerate(((0, 0, 60, 0), (46, 34, 90, 0.05), (110, 74, 120, 0.12), (176, 122, 130, 0.2))):
            g = clamp((q - d) / (1 - d))
            if g > 0:
                puff(f, *at(x + dx * (0.4 + 1.2 * g), y + dy * (0.4 + 1.2 * g)), r * (0.5 + 1.5 * out(0, 1, g)) * s, 0.85 * (1 - g) ** 1.4)
    return develop_colour(f, i, _colour.DAY, dark), at(x, y), u


def puff(f, x, y, r, al, col=(150, 190, 226)):
    """A cloud of crushed foam."""
    n = int(2 * r)
    x, y = int(x - r), int(y - r)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(f.shape[1], x + n), min(f.shape[0], y + n)
    if n < 4 or a1 <= a0 or b1 <= b0 or al <= 0:
        return
    m = cv2.resize(DUST, (n, n), interpolation=cv2.INTER_LINEAR)[b0 - y : b1 - y, a0 - x : a1 - x]
    m = cv2.merge([cv2.convertScaleAbs(m, alpha=255 * al)] * 3)
    s = f[b0:b1, a0:a1]
    s[:] = cv2.add(cv2.multiply(s, cv2.bitwise_not(m), scale=1 / 255), cv2.multiply(np.full_like(s, col), m, scale=1 / 255))


HOME = (985, 420, 1010)  # the camera in front of the screen
NEARLY = (1008, 540, 1720)


# ---------------------------------------------------------------- the first fifteen seconds
def hook(T, a, b, i):
    """Her spacecraft, and then the screen with the email. The two things this film is about, in the first five seconds."""
    n = word("o1", "nasa") - 0.35
    if T < n:
        f = shade(rebuilt_orbit(T, i, path(T, [(a - 1.0, 1160, 640, 2260), (n + 1, 1210, 650, 1900)]), 14 * T))
        ink.clear(i)
        typed("Columbia, 22 January 2003", 64, 150, 84, T, a - 0.3)
        typed("day 7 in space", 64, 240, 64, T, a + 0.2, YEL)
        tag(T, a - 1, "Reconstruction, with NASA’s 3D model of the shuttle")
        return ink.onto(f)
    f = rebuilt_desk(T, i, path(T, [(n, *NEARLY), (b, 985, 450, 1200)]), on_screen("mail_far"))
    ink.clear(i)
    tag(T, n - 1, "Reconstruction. An office at NASA in Houston")
    return ink.onto(f)


def unsent(T, a, b, i):
    n, p, x, y = word("o2", "never") - 0.5, word("o2", "printed"), middle("printed"), 620
    f = rebuilt_desk(T, i, path(T, [(a, 985, 450, 1200), (b, 985, 440, 1130)]), on_screen("mail_far", (176, 104)), 1 - 0.45 * ease(a, a + 0.5, T))
    f = lay(T, f, "printed", x, y, a + 0.1)
    ink.clear(i)
    pen(T, "printed", x, y, p, word("o2", "colleague") + 0.4, (1, 2))
    pen(T, "printed", x, y, n + 0.1, ends("o2"), (0, 0))
    tag(T, a, "Reconstruction. " + PAGE(157))
    return ink.onto(f)


def lost(T, a, b, i):
    f = shade(pic("hangar", path(T, [(a, 960, 690, 1900), (b, 960, 640, 1560)]), i, dark=0.92))
    ink.clear(i)
    typed("1 February 2003", 64, 150, 84, T, a + 0.2)
    tag(T, a, "Real photograph, NASA. What was found of Columbia, laid out in a hangar")
    return ink.onto(f)


def first(T, a, b, i):
    f = rebuilt_desk(T, i, path(T, [(a, 985, 440, 1130), (b, 985, 430, 1020)]), on_screen("mail_far"), 0.9)
    ink.clear(i)
    asked(T, 1, "What did the email say?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def second(T, a, b, i):
    f = rebuilt_desk(T, i, path(T, [(a, 840, 300, 700), (b, 830, 290, 620)]), on_screen("mail_far", (300 - 110 * ease(a + 0.2, a + 1.0, T), 190 - 86 * ease(a + 0.2, a + 1.0, T))), 0.9)
    ink.clear(i)
    asked(T, 2, "Why didn’t he send it?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def third(T, a, b, i):
    f = rebuilt_orbit(T, i, path(T, [(a, 1500, 760, 1240), (b, 1520, 770, 1120)]), 60 + 14 * T, 0.92)
    ink.clear(i)
    asked(T, 3, "Would you have sent it?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def cards(T, a, b, i):
    """Four pieces of evidence, face down, and the choice at the end of them."""
    f = board(T, i, 0.42)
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
    t = word("q4", "your") - 0.3
    k = ease(t, t + 0.4, T)
    ink.line(loop(rect(1410, 290, 340, 380)), k, YEL, 8, 1, 0)
    typed("Send it?", 1580, 505, 76, T, t, YEL, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 1: the film
def crowd(T, a, b, i):
    """People watching, seen from behind; the camera goes up the trail."""
    f = pic("launch", path(T, [(a, 442, 1100, 880), (b, 460, 700, 840)]), i)
    ink.clear(i)
    typed("16 January 2003", 64, 150, 84, T, word("r1", "sixteenth") - 0.2)
    typed("7 people on board", 64, 240, 64, T, word("r1", "seven") - 0.2, YEL)
    tag(T, a, "Real photograph, NASA. The launch of Columbia")
    return ink.onto(f)


def flying(T, a, b, i):
    f = shade(pic("liftoff", path(T, [(a, 637, 900, 1240), (a + 0.42 * (b - a), 790, 560, 940), (b, 815, 470, 900)]), i), 420, 0.72, True)
    ink.clear(i)
    typed("Kalpana Chawla", 64, 850, 104, T, a + 0.1)
    typed("flight engineer, on her second flight", 64, 940, 60, T, word("r2", "flight") - 0.1, YEL)
    tag(T, a, "Real photograph, NASA. Columbia, 16 January 2003")
    return ink.onto(f)


WIDE_SHOT, CLOSE = (320, 224, 636), (236, 232, 330)


def watch(T, a, b, i):
    """It runs before she has said what to look for: the viewer looks first."""
    go = ends("c1") + 0.35
    n = rolling(T, go, 0.1) if T < go + 2.0 else rolling(T, go + 2.0, 0.1)
    f = footage(n, path(T, [(a, *WIDE_SHOT), (go, 300, 222, 580)]), i)
    ink.clear(i)
    evidence(T, word("c1", "real") - 0.3, 1, "The launch film", "NASA camera ET208, 16 January 2003", x=1190, y=64)
    t = word("c1", "left") - 0.2
    cam = path(T, [(a, *WIDE_SHOT), (go, 300, 222, 580)])
    k = ease(t, t + 0.4, T) * (1 - ease(go - 0.2, go + 0.1, T))
    (x, y), = M(cam, [(262, 262)])
    ink.arrow((x - 330, y + 170), (x - 14, y + 8), k, 0, YEL, 10, 34)
    typed("left wing", x - 350, y + 200, 64, T, t, YEL, "r", 1 - ease(go - 0.2, go + 0.1, T))
    tag(T, a, "Real film frames, NASA. 82 seconds after launch; enlarged and slowed down")
    return ink.onto(f)


def again(T, a, b, i):
    go, each = word("c2", "here") - 0.1, 0.36
    n = rolling(T, go, each)
    cam = path(T, [(a, 300, 222, 580), (go + 0.2, *CLOSE), (b, 226, 238, 300)])
    f = footage(n, cam, i)
    ink.clear(i)
    m = FRAMES[n]
    if m in SEEN and T > go:
        (x, y, r) = SEEN[m]
        (x, y), = M(cam, [(x, y)])
        r *= kit.W / cam[2]
        ink.line(np.array([(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(-1.2, 5.2, 60)]), 1, YEL, 8, 1, 0)
        ink.text("foam" if m < 4922 else "it breaks up on the wing", x + r + 26, y + 18, 60, YEL, 1, "type", "l", 1)
    elif m in (4922, 4923) and T > go:
        typed("behind the wing", *(M(cam, [(236, 214)])[0] + (30, 0)), 60, T, go + each * 9 - 0.2, YEL)
    tag(T, a - 1, "Real film frames, NASA camera ET208. Enlarged, slowed down, lined up by us; the ring is ours")
    return ink.onto(f)


def hit(T, a, b, i):
    t0, t1 = word("c3", "came") - 0.5, word("c3", "hit") + 0.15
    f, (x, y), u = rebuilt_strike(T, i, t0, t1)
    f = shade(f, 260, 0.6, True)
    ink.clear(i)
    k = ease(t0 + 0.1, t0 + 0.5, T) * (1 - ease(t1 - 0.35, t1 - 0.1, T))
    if k > 0:
        ink.text("foam", x + 62, y - 26, 60, YEL, 1, "type", "l", k)
    typed("the left wing", 1856, 1026, 64, T, t1 + 0.2, YEL, "r")
    tag(T, a, "Reconstruction, slowed down, at true size, with NASA’s 3D models")
    return ink.onto(f)


def blind(T, a, b, i):
    f = footage(12, path(T, [(a, 226, 238, 420), (b, 226, 238, 380)]), i, 0.42)
    ink.clear(i)
    typed("Seen live by nobody", 96, 210, 84, T, a + 0.1)
    typed("0.2 seconds from the tank to the wing", 96, 296, 56, T, word("c4", "film") - 0.3, DIM)
    n = word("c5", "none") - 0.1
    for k, (u, v) in enumerate((("Camera 1", "lost sight of the shuttle"), ("Camera 2", "out of focus"), ("Camera 3", "saw only the top of the wing"))):
        t = n + 0.55 * k
        typed(u, 96, 500 + 120 * k, 72, T, t, YEL)
        typed(v, 520, 500 + 120 * k, 72, T, t + 0.15)
    tag(T, a - 1, "Real film frame, NASA. " + BOARD_ + "34 and 140")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 2: the size
def big(T, a, b, i):
    f = shade(rebuilt("size", path(T, [(a, 1500, 560, 1560), (b, 1480, 580, 1400)]), i), 330, 0.55, True)
    ink.clear(i)
    evidence(T, a + 0.1, 2, "The size of the foam", "Board report, pages 34 and 143")
    typed("about 50 × 40 × 15 cm", 64, 880, 72, T, word("f2", "small") - 0.2)
    typed("about 800 km/h", 64, 965, 72, T, word("f2", "eight") - 0.2, YEL)
    tag(T, a, "Reconstruction, at the size the engineers worked out in January 2003")
    return ink.onto(f)


def tool(T, a, b, i):
    """From the big piece down to the small one that the program knew, and back."""
    p, q = word("f4", "made") - 0.7, starts("f5") - 0.15
    f = rebuilt("size", path(T, [(a, 1480, 580, 1400), (p, 1440, 600, 1500), (p + 1.2, 700, 800, 900), (q, 690, 800, 860), (q + 1.3, 1140, 620, 2160), (b, 1140, 620, 2060)]), i)
    ink.clear(i)
    cam = path(T, [(a, 1480, 580, 1400), (p, 1440, 600, 1500), (p + 1.2, 700, 800, 900), (q, 690, 800, 860), (q + 1.3, 1140, 620, 2160), (b, 1140, 620, 2060)])
    typed("Light, but at 800 km/h?", 64, 170, 84, T, word("f3", "could") - 0.2, WHT, "l", 1 - ease(p - 0.2, p + 0.2, T))
    t = word("f4", "like") - 0.2
    (x, y), = M(cam, [PLACES["ice"]])
    typed("made for this", x, y - 60 - 90 * 900 / cam[2], 84, T, t, YEL, "m")
    typed("400 times bigger", *(M(cam, [(1560, 250)])[0]), 104, T, word("f5", "four") - 0.2, WHT, "m")
    tag(T, a - 1, "Reconstruction, both at true size. " + "Board report, page 143")
    return ink.onto(f)


def unsure(T, a, b, i):
    x, y = middle("unknown"), 420
    f = lay(T, board(T, i), "unknown", x, y, a + 0.05)
    ink.clear(i)
    typed("His managers got this email the same morning:", 960, 320, 64, T, a + 0.1, WHT, "m")
    pen(T, "unknown", x, y, starts("f6"), ends("f6") + 0.3, (0, 1))
    tag(T, a, PAGE(157))
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 3: the past
def rule(T, a, b, i):
    x, y, d, c = middle("rule"), 330, word("w2", "debris") - 0.6, starts("w2") - 0.55
    k = ease(c - 0.4, c + 0.3, T)
    f = board(T, i) if k >= 1 else mix(pic("liftoff", (640 + 8 * (T - a), 700, 1150), i, dark=0.62), board(T, i), k)
    f = lay(T, f, "rule", x, y, starts("w2") - 0.3)
    ink.clear(i)
    evidence(T, a + 0.1, 3, "What had happened before", "Board report, pages 122 to 125")
    pen(T, "rule", x, y, d, ends("w2") + 0.4, (1, 2))
    tag(T, a, "Real photograph, NASA. The launch of Columbia", c)
    tag(T, c, "NASA’s own rule. " + PAGE(122))
    return ink.onto(f)


SPOTS = [(250 + 72 * (k % 20) + 36, 420 + 100 * (k // 20)) for k in range(79)]


def often(T, a, b, i):
    """Every dot is a flight. Nothing else is on this chart."""
    f = board(T, i, 0.34)
    ink.clear(i)
    c = word("w3", "foam") - 0.2
    typed("79 flights with good pictures", 250, 250, 76, T, a + 0.1)
    for k, p in enumerate(SPOTS):
        al = ease(a + 0.2 + 0.006 * k, a + 0.5 + 0.006 * k, T)
        ink.line(np.array([(p[0] + 22 * math.cos(q), p[1] + 22 * math.sin(q)) for q in np.linspace(0, 6.4, 30)]), 1, WHT, 4, 0.8 * al, 0)
        g = ease(c + 0.014 * k, c + 0.25 + 0.014 * k, T) if k < 65 else 0
        if g > 0:
            dot(p, 24, FOAM, g)
    typed("foam came off on 65 of them", 250, 850, 76, T, c + 0.3, FOAM)
    typed("and none of them was lost to it", 250, 945, 60, T, word("w3", "never") - 0.2)
    tag(T, a, "Drawn by us. " + BOARD_ + "122")
    return ink.onto(f)


def before(T, a, b, i):
    f = shade(pic("atlantis", path(T, [(a, 590, 332, 1178), (b, 540, 304, 1060)]), i, dark=0.94), 430, 0.8, True)
    ink.clear(i)
    typed("7 October 2002", 64, 860, 72, T, a + 0.1)
    typed("missing: the same piece of foam", 64, 950, 72, T, word("w4", "same") - 0.3, YEL)
    tag(T, a, "Real photograph, NASA. The tank of Atlantis; the red arrows are the Board’s")
    return ink.onto(f)


def safe(T, a, b, i):
    """The whole page first, then the line that mattered, large."""
    s, x = word("w5", "safe") - 0.25, middle("safe")
    k = ease(s - 0.6, s - 0.1, T)
    f = SLIDE.lay(board(T, i), 340, 175, ease(a + 0.05, a + 0.5, T))
    f = lay(T, cv2.convertScaleAbs(f, alpha=1 - 0.55 * k) if k > 0 else f, "safe", x, 760, s - 0.4)
    ink.clear(i)
    pen(T, "safe", x, 760, s, word("w5", "concerns") + 0.5, (0, 0))
    typed("31 October 2002", 340, 120, 64, T, a + 0.2)
    tag(T, a, "Shown to the managers. " + PAGE(125))
    return ink.onto(f)


def used_to(T, a, b, i):
    """The same dots. What fades is the worry."""
    f = board(T, i, 0.34)
    ink.clear(i)
    w = word("w6", "less") - 0.3
    typed("65 times it went well", 250, 250, 76, T, a - 1)
    for k, p in enumerate(SPOTS[:65]):
        g = 1 - 0.86 * ease(a + 0.5 + 0.045 * k, a + 1.2 + 0.045 * k, T)
        dot(p, 24, FOAM, g)
    typed("and it stopped looking like a warning", 250, 850, 76, T, w)
    tag(T, a - 1, "Drawn by us. " + BOARD_ + "122")
    return ink.onto(f)


# ---------------------------------------------------------------- evidence 4: the picture that does not exist
def missing(T, a, b, i):
    c, n = word("m2", "picture") - 0.4, word("m1", "picture") - 0.3
    cam = path(T, [(a, 1152, 660, 2200), (c - 0.6, 1330, 700, 1560), (b, 1560, 750, 1000)])
    f = rebuilt_orbit(T, i, cam, 14 * T)
    ink.clear(i)
    evidence(T, a + 0.1, 4, "The missing picture", "Board report, pages 140 and 153")
    p = M(cam, [WING])[0]
    k = ease(c, c + 0.5, T)
    viewfinder(p, (300 * 1000 / cam[2] + 60, 190 * 1000 / cam[2] + 40), k)
    plate("one picture of this", p[0], p[1] + 190 * 1000 / cam[2] + 140, 64, T, c + 0.3, YEL, "m")
    tag(T, a, "Reconstruction. Columbia in space")
    return ink.onto(f)


def cancel(T, a, b, i):
    x, y, m, n = middle("cancelled"), 270, word("m3", "ask") - 0.2, word("m3", "ninety") - 0.3
    f = lay(T, board(T, i), "cancelled", x, y, a + 0.05)
    ink.clear(i)
    pen(T, "cancelled", x, y, m, m + 1.2, (0, 1))
    pen(T, "cancelled", x, y, n - 0.5, n + 0.6, (2, 3))
    typed("22 January 2003", x, 190, 72, T, a + 0.1)
    typed("asked, and cancelled: 90 minutes", 960, 860, 92, T, n, YEL, "m")
    tag(T, a, PAGE(153))
    return ink.onto(f)


def circle(T, a, b, i):
    """Two sentences that go round in a circle: that is all there is to see here."""
    x, y, s = middle("prove"), 130, word("m4", "show") - 0.2
    f = lay(T, board(T, i), "prove", x, y, a + 0.05)
    ink.clear(i)
    pen(T, "prove", x, y, s, s + 1.0, (0, 0))
    pen(T, "prove", x, y, s + 1.0, s + 2.2, (2, 3))
    t = starts("m5") - 0.1
    for q, (s1, xx) in enumerate((("To get the picture, prove the damage.", 490), ("To prove the damage, get the picture.", 1430))):
        k = ease(t + 0.5 * q, t + 0.5 * q + 0.4, T)
        ink.fill(rect(xx - 430, 710, 860, 150), PAPER, 0.10 * k)
        ink.line(loop(rect(xx - 430, 710, 860, 150)), k, YEL if q else WHT, 5, 1, 0)
        ink.text(s1, xx, 800, 44, YEL if q else WHT, 1, "type", "m", k)
    ink.arrow((700, 690), (1220, 690), ease(t + 0.4, t + 0.9, T), -0.16, WHT, 8, 30)
    ink.arrow((1220, 880), (700, 880), ease(t + 0.9, t + 1.4, T), -0.16, YEL, 8, 30)
    tag(T, a, PAGE(157))
    return ink.onto(f)


# ---------------------------------------------------------------- the decision
def day_seven(T, a, b, i):
    n = word("v2", "email") - 0.6
    at = (560 - 384 * ease(n, n + 1.2, T), 520 - 416 * ease(n, n + 1.2, T))
    f = rebuilt_desk(T, i, path(T, [(a, 770, 500, 1500), (b, 800, 440, 1390)]), on_screen("mail_far", at, 0.8 * ease(n + 1.0, n + 1.3, T)))
    ink.clear(i)
    typed("Day 7", 64, 200, 120, T, a + 0.1)
    typed("You are", 64, 320, 72, T, word("v1", "engineer") - 0.3, YEL)
    typed("the engineer", 64, 405, 72, T, word("v1", "engineer") - 0.3, YEL)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def weigh(T, a, b, i):
    """Both mistakes, side by side."""
    f = board(T, i, 0.34)
    ink.clear(i)
    s, h, w = word("v3", "send") - 0.2, word("v3", "heads") - 0.7, word("v3", "wrong") - 0.7
    d, p = word("v4", "don") - 0.2, word("v4", "seven") - 0.2
    for x, t, u, t2, s2, t3, s3, col in ((120, s, "Send it", h, "over your managers’ heads,", w, "and you could be wrong", YEL), (1000, d, "Don’t send it", p, "7 people come home", p + 0.7, "on that wing", RED)):
        k = ease(t, t + 0.4, T)
        ink.fill(rect(x, 290, 800, 440), PAPER, 0.10 * k)
        ink.line(loop(rect(x, 290, 800, 440)), k, WHT, 6, 1, 0)
        typed(u, x + 400, 430, 104, T, t, WHT, "m")
        typed(s2, x + 400, 545, 54, T, t2, WHT, "m")
        typed(s3, x + 400, 650, 60, T, t3, col, "m")
    return ink.onto(f)


KNOWN = ("foam hit the wing", "400 times bigger", "it happened before", "no picture")


def vote(T, a, b, i):
    """The evidence stays on the table while you decide."""
    f = board(T, i, 0.30)
    ink.clear(i)
    l, e = word("v5", "send") - 0.2, ends("v6") + 0.25
    c = starts("v7")
    for n, s in enumerate(KNOWN):
        k = ease(a + 0.12 * n, a + 0.12 * n + 0.4, T)
        x = 110 + 435 * n
        ink.fill(rect(x, 190, 400, 170), PAPER, 0.96 * k)
        ink.fill(rect(x, 190, 400, 10), RED, k)
        ink.text(f"EVIDENCE {n + 1}", x + 200, 250, 36, RED, 1, "label", "m", k, 0.0)
        ink.text(s, x + 200, 320, 38, (34, 32, 34), 1, "type", "m", k, 0.0)
    for t, x, s in ((l, 200, "Send it"), (l + 0.25, 1120, "Don’t send it")):
        k = ease(t, t + 0.4, T)
        ink.fill(rect(x, 510, 600, 240), PAPER, 0.10 * k)
        ink.line(loop(rect(x, 510, 600, 240)), k, WHT, 6, 1, 0)
        typed(s, x + 300, 658, 78, T, t, WHT, "m")
    k, left = ease(e - 0.3, e, T) * (1 - ease(c - 0.3, c, T)), clamp((e + 5 - T) / 5)
    if k > 0:
        q = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi, 90)
        ring = np.stack([960 + 74 * np.cos(q), 630 + 74 * np.sin(q)], 1)
        ink.line(ring, 1, DIM, 8, 0.35 * k, 0)
        ink.line(ring, left, YEL, 10, k, 0)
        ink.text(str(max(1, math.ceil(5 * left))), 960, 656, 76, WHT, 1, "type", "m", k)
    typed("Write it in the comments first.", 960, 905, 72, T, c + 0.05, YEL, "m")
    return ink.onto(f)


# ---------------------------------------------------------------- what he wrote
def his_words(T, a, b, i):
    s, t, w, e = starts("h2"), starts("h3"), word("h2", "answer"), ends("h3")
    f = board(T, i, 0.42)
    f = lay(T, f, "wrong", 160, 216, a + 0.1)
    f = lay(T, f, "posters", 160, 610, t - 0.45)
    ink.clear(i)
    typed("Rodney Rocha, NASA engineer", 160, 108, 70, T, a + 0.2)
    typed("22 January 2003. Not sent.", 160, 176, 50, T, a + 0.5, YEL)
    pen(T, "wrong", 160, 216, s, w + 0.2, (0, 1))
    CLIP["wrong"].read(160, 216, 0.10 * clamp((T - w - 0.2) / 0.3), (2, 2))  # the word is broken over two lines
    pen(T, "posters", 160, 610, t, word("h3", "safe") - 0.5, (0, 1))
    pen(T, "posters", 160, 610, word("h3", "safe") - 0.5, e, (2, 3))
    tag(T, a, PAGE(157))
    return ink.onto(f)


def why(T, a, b, i):
    t, x = word("h4", "later") - 0.4, middle("chain")
    f = rebuilt_desk(T, i, path(T, [(a, 985, 440, 1200), (b, 985, 430, 1080)]), on_screen("mail", (176, 104)), 0.62)
    f = lay(T, f, "chain", x, 740, t)
    ink.clear(i)
    pen(T, "chain", x, 740, t + 0.5, ends("h4"))
    tag(T, a, "Reconstruction. " + PAGE(157))
    return ink.onto(f)


def closed(T, a, b, i):
    """The window closes. Everybody has done this once."""
    c = word("h5", "closed") - 0.1
    k = ease(c - 1.3, c - 0.2, T)
    at = (176 + 1070 * k, 104 - 84 * k)
    f = rebuilt_desk(T, i, path(T, [(a, 985, 430, 1080), (b, *NEARLY)]), on_screen("mail" if T < c else "desktop", at, 0.0, ease(c - 0.3, c - 0.1, T) if T < c else 0.0))
    ink.clear(i)
    tag(T, a - 1, "Reconstruction")
    return ink.onto(f)


def somebody_else(T, a, b, i):
    x, y, p = middle("partly"), 430, word("h6", "partly")
    f = lay(T, board(T, i, 0.42), "partly", x, y, word("h6", "heard") - 0.8)
    ink.clear(i)
    typed("What the engineers did not know:", 960, 330, 72, T, word("h6", "something") - 0.3, WHT, "m")
    pen(T, "partly", x, y, p - 0.9, ends("h6") + 0.2)
    typed("another group had asked as well", 960, 790, 72, T, word("h6", "somebody") - 0.2, YEL, "m")
    tag(T, a, PAGE(157))
    return ink.onto(f)


# ---------------------------------------------------------------- what the crew was told
def to_crew(T, a, b, i):
    f = shade(rebuilt_orbit(T, i, path(T, [(a, 1090, 600, 2000), (b, 900, 600, 1500)]), 30 + 14 * T, 0.96), 330, 0.75)
    ink.clear(i)
    typed("23 January 2003, 11:13 pm", 64, 150, 84, T, a + 0.1)
    typed("an email to the crew", 64, 240, 64, T, word("k1", "crew") - 0.3, YEL)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def told(T, a, b, i):
    m, c, e = word("k2", "even") - 0.4, word("k2", "absolutely") - 0.6, ends("k2")
    f = board(T, i, 0.42)
    f = lay(T, f, "mention", 160, 250, a + 0.05)
    f = lay(T, f, "concern", 160, 600, c - 0.5)
    ink.clear(i)
    typed("Email to the commander and the pilot", 160, 170, 64, T, a + 0.1)
    pen(T, "mention", 160, 250, m, m + 1.3, (0, 0))
    pen(T, "concern", 160, 600, c, e, (2, 3))
    tag(T, a, PAGE(159))
    return ink.onto(f)


# ---------------------------------------------------------------- 1 February
def homeward(T, a, b, i):
    f = shade(rebuilt_orbit(T, i, path(T, [(a, 1120, 640, 1700), (b, 1180, 660, 2150)]), 60 + 14 * T, 1 - 0.25 * ease(a, b, T)))
    ink.clear(i)
    typed("1 February 2003", 64, 150, 84, T, a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def flicker(T):
    return 1.0 + 0.030 * math.sin(T * 7.1) + 0.025 * math.sin(T * 11.7 + 1.0) + 0.02 * math.sin(T * 17.3)


def hot(T, a, b, i):
    f = rebuilt("entry", path(T, [(a, 1152, 648, 2160), (b, 1420, 700, 1640)]), i, 0.98 * flicker(T))
    ink.clear(i)
    typed("about 1,600 °C (nearly 3,000 °F)", 64, 150, 84, T, word("p2", "sixteen") - 0.3)
    typed("at the front of the wing", 64, 240, 60, T, word("p2", "front") - 0.2, YEL)
    tag(T, a, "Reconstruction. The way home; no camera was near")
    return ink.onto(f)


def silent(T, a, b, i):
    """Four small lights go out. Nothing more is shown than was known in Houston at that moment."""
    s, n = word("p3", "silent") - 0.3, starts("p4") - 0.1
    cam = path(T, [(a, 1420, 700, 1640), (b, 1560, 740, 1240)])
    f = rebuilt("entry", cam, i, (0.98 - 0.30 * ease(n, n + 1.2, T)) * flicker(T))
    ink.clear(i)
    typed("8:54 am", 64, 150, 92, T, a + 0.1, WHT, "l", 1 - ease(n - 0.3, n, T))
    typed("4 sensors in the left wing", 64, 240, 60, T, word("p3", "four") - 0.2, YEL, "l", 1 - ease(n - 0.3, n, T))
    typed("8:59 am", 64, 150, 92, T, n)
    typed("no answer", 64, 240, 60, T, word("p4", "no") - 0.3, YEL)
    for k, p in enumerate(M(cam, PLACES["sensors"])):
        t = s + 0.12 * k
        on = ease(word("p3", "four") - 0.3, word("p3", "four"), T)
        dot(p, 15, YEL if T < t else (70, 72, 78), on)
    tag(T, a - 1, "Reconstruction; the places of the sensors are approximate. " + "Board report, page 39")
    return ink.onto(f)


SEVEN = ("Rick Husband", "William McCool", "Michael Anderson", "David Brown", "Kalpana Chawla", "Laurel Clark", "Ilan Ramon")


def names(T, a, b, i):
    """The orbit without the shuttle, and seven names. Nobody speaks."""
    t0 = ends("p5") + 1.0
    f = rebuilt_orbit(T, i, (1152, 560, 2000), 10 * T - 60, 0.66 - 0.22 * ease(t0, t0 + 2.0, T), shuttle=False)
    ink.clear(i)
    typed("16 minutes from home", 960, 540, 84, T, a + 0.2, WHT, "m", 1 - ease(t0 - 0.5, t0, T))
    tag(T, a - 1, "Reconstruction", t0 - 0.2)
    for k, s in enumerate(SEVEN):
        typed(s, 960, 270 + 104 * k, 72, T, t0 + 0.95 * k, WHT, "m", 1.0 - ease(b - 0.8, b - 0.1, T), 0.8)
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.5, b, T))


# ---------------------------------------------------------------- was it the foam, and could anyone have helped?
def floor(T, a, b, i):
    f = shade(pic("hangar", path(T, [(a, 960, 780, 1000), (b, 960, 700, 1300)]), i, dark=0.95), 380, 0.85)
    ink.clear(i)
    typed("Was it the foam?", 64, 150, 84, T, a + 0.1)
    typed("next: a test on a real wing panel", 64, 240, 60, T, word("x1", "investigators") - 0.2, YEL)
    tag(T, a, "Real photograph, NASA. The investigation, March 2003")
    return ink.onto(f)


def test(T, a, b, i):
    """No words on it at first. The picture says it."""
    w = word("x3", "forty") - 0.3
    cam = path(T, [(a, 671, 452, 1300), (w, 662, 450, 1000), (b, 655, 476, 860)])
    f = pic("panel", cam, i)
    ink.clear(i)
    (x0, y), (x1, _) = M(cam, [(478, 596), (838, 596)])
    ink.arrow(((x0 + x1) / 2, y), (x0, y), ease(w, w + 0.5, T), 0, YEL, 9, 30)
    ink.arrow(((x0 + x1) / 2, y), (x1, y), ease(w, w + 0.5, T), 0, YEL, 9, 30)
    plate("41 × 43 cm", (x0 + x1) / 2, y + 100, 84, T, w + 0.2, YEL, "m")
    tag(T, a, "Real photograph, Rick Stiles for the Accident Investigation Board, July 2003")
    return ink.onto(f)


def other(T, a, b, i):
    """Two shuttles crossed, open to each other, the way the report draws it."""
    cam = path(T, [(a, 1100, 640, 2300), (b, 1080, 640, 1950)])
    f = EARTH.at(1160 + 14 * T, 330 + 5 * T, 1560)
    f = develop_colour(RESCUE.over(f, *cam), i, _colour.DAY, 1.02)
    ink.clear(i)
    s, h, k = starts("x5"), word("x5", "hard") - 0.3, word("x5", "hole") - 0.3
    typed("Could anyone have helped?", 64, 150, 76, T, a + 0.1, WHT, "l", 1 - ease(s - 0.4, s - 0.1, T))
    typed("Columbia", 110, 400, 64, T, word("x5", "shuttle") + 0.2)
    typed("Atlantis", 1330, 1010, 64, T, word("x5", "shuttle") - 0.2)
    typed("“challenging", 1860, 500, 58, T, h, YEL, "r")
    typed("but feasible”", 1860, 572, 58, T, h, YEL, "r")
    typed("only if known", 1860, 670, 50, T, k, WHT, "r")
    typed("before day 7", 1860, 732, 50, T, k, WHT, "r")
    tag(T, a, "Reconstruction, after the drawing in the report, page 174")
    return ink.onto(f)


DAY = lambda d: 200 + 95 * (d - 1)


def days(T, a, b, i):
    """One line with a dot for every day."""
    f = board(T, i, 0.34)
    ink.clear(i)
    ink.line([(DAY(1), 560), (DAY(17), 560)], ease(a, a + 0.5, T), DIM, 8, 0.7, 0)
    for d in range(1, 18):
        dot((DAY(d), 560), 12, WHT, ease(a + 0.03 * d, a + 0.3 + 0.03 * d, T))
    ink.line([(DAY(1), 560), (DAY(6.6), 560)], ease(a + 0.6, a + 1.2, T), YEL, 14, 1, 0)
    typed("a rescue could still be tried", DAY(3.8), 700, 48, T, a + 0.8, YEL, "m")
    e, q = word("x6", "email") - 0.2, word("x6", "first") - 0.2
    typed("day 7: the email", DAY(7) - 10, 440, 68, T, e, WHT)
    ink.line([(DAY(7), 470), (DAY(7), 536)], ease(e, e + 0.3, T), WHT, 7, 1, 0)
    dot((DAY(7), 560), 24, WHT, ease(e, e + 0.3, T))
    typed("day 2: the first request", DAY(2) - 40, 300, 68, T, q, YEL)
    ink.line([(DAY(2), 330), (DAY(2), 536)], ease(q, q + 0.4, T), YEL, 7, 1, 0)
    dot((DAY(2), 560), 24, YEL, ease(q, q + 0.3, T))
    typed("1 February", DAY(17) + 40, 700, 48, T, a + 0.9, DIM, "r")
    tag(T, a, "Drawn by us. " + BOARD_ + "140, 157 and 174")
    return ink.onto(f)


# ---------------------------------------------------------------- the one thing to take home
def lesson(T, a, b, i):
    c, d = word("e2", "question") + 0.2, word("e2", "anybody") - 0.35
    cam = path(T, [(a, 1500, 760, 1500), (d, 1540, 750, 1120), (b, 1540, 750, 1060)])
    f = rebuilt_orbit(T, i, cam, 14 * T - 80, 1 - 0.40 * ease(c - 0.6, c, T))
    ink.clear(i)
    p = M(cam, [WING])[0]
    al = 1 - ease(c - 0.6, c - 0.1, T)
    viewfinder(p, (290 * 1000 / cam[2] + 60, 180 * 1000 / cam[2] + 40), ease(a + 0.2, a + 0.6, T) * al, ease(word("e1", "nobody", 1) - 0.1, word("e1", "nobody", 1) + 0.6, T))
    typed("Did anybody look?", 960, 560, 170, T, d, YEL, "m")
    tag(T, a, "Reconstruction", c)
    return ink.onto(f)


def your(T, a, b, i):
    f = rebuilt_desk(T, i, path(T, [(a, 985, 440, 1240), (b, 985, 430, 1140)]), on_screen("mail", (176, 104), 0.5 + 0.5 * math.sin(T * 2.4)), 0.92)
    ink.clear(i)
    asked(T, "?", "Would you have sent it?", a + 0.1)
    tag(T, a, "Reconstruction")
    return ink.onto(f)


def ending(T, a, b, i):
    s = word("e4", "no") - 0.3
    f = pic("challenger", path(T, [(a, 635, 560, 1220), (b, 635, 820, 1100)]), i, dark=0.74)
    ink.clear(i)
    typed("Watch next: Challenger, 1986", 64, 170, 92, T, a + 0.3)
    typed("the engineers who said no", 64, 265, 64, T, s, YEL)
    tag(T, a, "Real photograph, NASA. Ice on the launch tower, 28 January 1986")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, hook),
    ("o2", 0.2, unsent),
    ("o3", 0.25, lost),
    ("q1", 0.3, first),
    ("q2", 0.2, second),
    ("q3", 0.2, third),
    ("q4", 0.35, cards),
    ("r1", 0.4, crowd),
    ("r2", 0.3, flying),
    ("c1", 0.4, watch),
    ("c2", 0.15, again),
    ("c3", 0.3, hit),
    ("c4", 0.35, blind),
    ("f1", 0.5, big),
    ("f3", 0.3, tool),
    ("f6", 0.35, unsure),
    ("w1", 0.5, rule),
    ("w3", 0.35, often),
    ("w4", 0.35, before),
    ("w5", 0.3, safe),
    ("w6", 0.35, used_to),
    ("m1", 0.5, missing),
    ("m3", 0.35, cancel),
    ("m4", 0.3, circle),
    ("v1", 0.5, day_seven),
    ("v3", 0.35, weigh),
    ("v5", 0.35, vote),
    ("h1", 0.5, his_words),
    ("h4", 0.4, why),
    ("h5", 0.3, closed),
    ("h6", 0.4, somebody_else),
    ("k1", 0.5, to_crew),
    ("k2", 0.3, told),
    ("p1", 0.5, homeward),
    ("p2", 0.4, hot),
    ("p3", 0.35, silent),
    ("p5", 0.35, names),
    ("x1", 0.5, floor),
    ("x2", 0.25, test),
    ("x4", 0.5, other),
    ("x6", 0.35, days),
    ("e1", 0.5, lesson),
    ("e3", 0.4, your),
    ("e4", 0.35, ending),
]
