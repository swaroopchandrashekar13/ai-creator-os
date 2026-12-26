"""The camera flights of the Chandrayaan film. Each one lasts exactly as long as its shot, so this runs after the voice is recorded.

    python flights.py [name ...] [--draft]      from backend/, with PYTHONPATH; needs ./moon and the two tiles beside this file

--draft: small, three pictures a second, and timed by a hum instead of the voice, to look at the shots before the voice is there.

For every flight it writes scenes/NAME.mp4, and scenes/NAME.npz with where the landing areas are on the screen in every picture."""
import math, os, subprocess, sys, time
from pathlib import Path
import numpy as np
from creator_os.photo_doc import kit, produce, narration as nar

HERE = Path(__file__).resolve().parent
SCENES = Path(produce.__file__).parent / "films" / "chandrayaan" / "scenes"
RMOON, YAW, FPS = 1737400.0, 40.0, 30
S = np.array([5200.0, 6400.0])  # the middle of the small square, on low.tile
fwd = lambda y: np.array([math.sin(math.radians(y)), math.cos(math.radians(y))])
right = lambda y: np.array([math.cos(math.radians(y)), -math.sin(math.radians(y))])
lerp = lambda a, b, k: a + (b - a) * k
_tiles = {}


def ground(tile, p):
    """Heights in metres under points (n, 2)."""
    if tile not in _tiles:
        n, cell = np.fromfile(HERE / tile, np.int32, 1)[0], np.fromfile(HERE / tile, np.float32, 2)[1]
        _tiles[tile] = np.memmap(HERE / tile, np.float32, "r", 8, (n, n)), float(cell), int(n)
    h, cell, n = _tiles[tile]
    q = np.atleast_2d(p) / cell
    i = np.floor(q).astype(int)
    u, v = (q - i).T
    g = lambda dx, dy: h[(i[:, 1] + dy) % n, (i[:, 0] + dx) % n]
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v


def screen(pose, pts, W, H):
    """Where points on the ground (n, 3) are in the picture; the same sums as in moon.c. Behind the camera: nan."""
    x, y, z, yaw, pitch, roll, fov = pose
    a, e, r, g = math.radians(yaw), math.radians(pitch), math.radians(roll), math.tan(math.radians(fov) / 2)
    F = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    R = np.array([math.cos(a), -math.sin(a), 0.0])
    U = np.cross(R, F)
    R, U = R * math.cos(r) + U * math.sin(r), U * math.cos(r) - R * math.sin(r)
    v = np.asarray(pts, float) - (x, y, z)
    v[:, 2] -= (v[:, 0] ** 2 + v[:, 1] ** 2) / (2 * RMOON)
    d = v @ F
    d = np.where(d > 5, d, np.nan)
    return np.stack([(v @ R / (d * g) + 1) * W / 2, (H - W * (v @ U) / (d * g)) / 2], 1).astype(np.float32)


def area(tile, middle, wide, deep, yaw=YAW, n=48):
    """The edge of a landing area, laid on the ground: from the near left corner, clockwise."""
    r, f = right(yaw) * wide / 2, fwd(yaw) * deep / 2
    c = [middle - r - f, middle - r + f, middle + r + f, middle + r - f, middle - r - f]
    p = np.concatenate([np.linspace(c[k], c[k + 1], n, endpoint=k == 3) for k in range(4)])
    return np.column_stack([p, ground(tile, p) + 1.5])


def travel(speed):
    """Distance covered, from the speed in every picture."""
    return np.concatenate([[0], np.cumsum(speed)[:-1]]) / FPS


# ------------------------------------------------------------------------------------------------ one function a flight: t is the time in the shot, d how long it lasts
def level(t, start, high, speed, pitch, tile, fov=60.0, yaw=YAW):
    """Flying to the left, seen from the side."""
    p = np.asarray(start, float) - np.outer(travel(speed), right(yaw))
    return np.column_stack([p, high, np.full(len(t), yaw), pitch, np.zeros(len(t)), np.full(len(t), fov)]), tile, {}


def parachute(t, d):
    return level(t, (30000, 20000), lerp(44000, 39000, t / d), np.full(len(t), 1900.0), lerp(-21.0, -20.0, t / d), "high.tile")


def down(t, d):
    a, b = kit.word("d3", "thirty"), kit.word("d4", "seven") + 0.5
    k = np.array([kit.ease(a, b, x) for x in t])
    high = np.exp(lerp(math.log(30000), math.log(7400), k)) * lerp(1.04, 0.98, t / d)
    return level(t, (24000, 62000), high, lerp(2300, 330, k), lerp(-17.5, -13.0, k), "high.tile")


def braked(t, d):
    return level(t, (9000, 3000), lerp(1700, 1400, t / d), np.full(len(t), 210.0), np.full(len(t), -13.0), "low.tile")


def silence(t, d):
    e = kit.word("d5", "stopped") + 0.05
    t = t[t <= e]
    k = t / e
    return level(t, (3600, 9800), np.exp(lerp(math.log(4200), math.log(2100), k)), lerp(230, 110, k), lerp(-12.0, -13.5, k), "low.tile")


def turn(t, d):
    k = t / d
    return level(t, (7600, 11200), lerp(1750, 1000, k), lerp(130, 80, k), np.full(len(t), -12.0), "low.tile")


def target(t, d):
    k = np.array([kit.ease(-d * 0.6, d * 1.6, x) for x in t])
    k = (k - k[0]) / (k[-1] - k[0])
    yaw, away, high = lerp(24, 52, k), lerp(1500, 1120, k), lerp(1050, 790, k)
    p = np.stack([S - fwd(y) * r for y, r in zip(yaw, away)])
    o = float(ground("low.tile", S[None])[0])
    return np.column_stack([p, high + o, yaw, -np.degrees(np.arctan2(high, away)) + 1.0, np.zeros(len(t)), np.full(len(t), 50.0)]), "low.tile", {"small": area("low.tile", S, 500, 500)}


def rush(t, d):
    """Low over the ground, towards the square, faster and faster. It ends before it gets there."""
    f = kit.word("t3", "sped") - 0.2
    k = np.clip(t / f, 0, 1) * 0.52 + np.clip((t - f) / max(0.3, d - f), 0, 1) ** 1.6 * 0.48
    away = lerp(2350, 520, k)
    p = S - np.outer(away, fwd(YAW))
    high = 430 * (1 - k) ** 1.25 + 9 + np.maximum(ground("low.tile", p), ground("low.tile", p + fwd(YAW) * 25))
    return np.column_stack([p, high, np.full(len(t), YAW), lerp(-15.0, -7.0, k**1.5), 2.0 * np.sin(t * 1.3), np.full(len(t), 64.0)]), "low.tile", {"small": area("low.tile", S, 500, 500)}


BIG = S + right(YAW) * 900 + fwd(YAW) * 350  # the small square lies inside the large one, off its middle


def areas(t, d):
    """Close to the small square first; then the camera backs off until the large one fits. Both stand in the upper part of the picture:
    what they are called stands below them."""
    a = kit.starts("v3") - 0.35
    t = t[t <= a + 3.5]  # then it has arrived, and the picture stands still while you think
    k = np.array([kit.ease(a, a + 3.4, x) for x in t])
    near, wide = 1560.0, 7500.0  # how far from what it looks at
    r = near * (0.92 + 0.08 * np.array([kit.ease(0, a, x) for x in t])) * (wide / near) ** k  # never quite still, even before it goes
    q = np.clip((r / near - 1) / (wide / near - 1), 0, 1)
    look = S - fwd(YAW) * 165 + np.outer(q, BIG - fwd(YAW) * 640 - S + fwd(YAW) * 165)
    pitch = lerp(-46.0, -52.0, k)
    e = np.radians(pitch)
    p = look - (r * np.cos(e))[:, None] * fwd(YAW)
    o = float(ground("low.tile", S[None])[0])
    return np.column_stack([p, -r * np.sin(e) + o, np.full(len(t), YAW), pitch, np.zeros(len(t)), np.full(len(t), 46.0)]), "low.tile", {"small": area("low.tile", S, 500, 500), "large": area("low.tile", BIG, 4000, 2500, n=90)}


# ------------------------------------------------------------------------------------------------ the same for the Shorts, for a picture that stands upright
def braked_tall(t, d):
    return level(t, (9000, 3000), lerp(1700, 1350, t / d), np.full(len(t), 210.0), np.full(len(t), -13.0), "low.tile", 40.0)


def turn_tall(t, d):
    k = t / d
    return level(t, (7600, 11200), lerp(1750, 1050, k), lerp(130, 80, k), np.full(len(t), -12.0), "low.tile", 40.0)


def rush_tall(t, d):
    f = kit.word("s4", "sped") - 0.3
    k = np.clip(t / f, 0, 1) * 0.52 + np.clip((t - f) / max(0.3, d - f), 0, 1) ** 1.6 * 0.48
    away = lerp(2150, 520, k)
    p = S - np.outer(away, fwd(YAW))
    high = 430 * (1 - k) ** 1.25 + 9 + np.maximum(ground("low.tile", p), ground("low.tile", p + fwd(YAW) * 25))
    return np.column_stack([p, high, np.full(len(t), YAW), lerp(-14.0, -7.0, k**1.5), 2.0 * np.sin(t * 1.3), np.full(len(t), 44.0)]), "low.tile", {"small": area("low.tile", S, 500, 500)}


UPRIGHT = S + right(YAW) * 520 + fwd(YAW) * 1050


def areas_tall(t, d):
    a = kit.starts("s3") - 0.3
    t = t[t <= a + 2.9]
    k = np.array([kit.ease(a, a + 2.8, x) for x in t])
    near, wide = 1450.0, 4850.0
    r = near * (0.92 + 0.08 * np.array([kit.ease(0, a, x) for x in t])) * (wide / near) ** k
    q = np.clip((r / near - 1) / (wide / near - 1), 0, 1)
    look = S - fwd(YAW) * 40 + np.outer(q, UPRIGHT - fwd(YAW) * 260 - S + fwd(YAW) * 40)
    pitch = lerp(-48.0, -58.0, k)
    e = np.radians(pitch)
    p = look - (r * np.cos(e))[:, None] * fwd(YAW)
    o = float(ground("low.tile", S[None])[0])
    return np.column_stack([p, -r * np.sin(e) + o, np.full(len(t), YAW), pitch, np.zeros(len(t)), np.full(len(t), 40.0)]), "low.tile", {"small": area("low.tile", S, 500, 500), "large": area("low.tile", UPRIGHT, 2500, 4000, n=90)}


FLIGHTS = {f.__name__: (f, 0, (1920, 1080)) for f in (braked, parachute, down, silence, turn, target, rush, areas)}  # name: function, which Short (0: the film), size
FLIGHTS |= {f.__name__: (f, n, (1080, 1920)) for f, n in ((braked_tall, 1), (turn_tall, 2), (rush_tall, 2), (areas_tall, 3))}


def fly(name, quick=False):
    make, short, (W, H) = FLIGHTS[name]
    film = produce.Film("chandrayaan", short=short)
    if quick:
        sys.path.insert(0, str(Path(produce.__file__).parents[2] / "tests"))
        from test_photo_doc import table

        tl = table(film, Path("/tmp/hum"))
    else:
        _, _, _, tl = produce.narrate(film, nar.hired(), film.module("script").NARRATOR, None, None)
    film.open(tl)
    m = film.module("shots")
    shot = next(s for s in film.plan(tl) if s.name == getattr(m, "FLOWN", {}).get(name, name))
    kit.use_timeline(tl, shot.start)
    t = np.arange(shot.frames) / FPS
    poses, tile, marks = make(t, shot.end - shot.start)
    marks = {k: np.stack([screen(p, v, W, H) for p in poses]) for k, v in marks.items()}
    step, w, h, spp = (10, W // 3 // 2 * 2, H // 3 // 2 * 2, 1) if quick else (1, W * 5 // 6 // 2 * 2, H * 5 // 6 // 2 * 2, 2)
    text = "\n".join(" ".join(f"{v:.5f}" for v in p) for p in poses[::step])
    out, part = SCENES / f"{name}.mp4", SCENES / f"{name}.unfinished"  # the film opens every .mp4 here, so half a flight must not be called that
    out.parent.mkdir(exist_ok=True)
    t0 = time.time()
    src = subprocess.Popen([str(HERE / "moon"), "fly", str(HERE / tile), "-", str(w), str(h), str(spp)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(FPS / step), "-i", "-", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "26", "-g", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-f", "mp4", str(part)], stdin=src.stdout)
    src.stdout.close()
    src.stdin.write(text.encode())
    src.stdin.close()
    if enc.wait() or src.wait():
        part.unlink(missing_ok=True)
        raise SystemExit(f"{name} came out incomplete")
    os.replace(part, out)
    if marks:
        np.savez_compressed(SCENES / f"{name}.npz", **marks)
    print("FLOWN", name, len(poses[::step]), "pictures", round(time.time() - t0, 1), "s", os.path.getsize(out) // 1024, "KB", flush=True)
    return poses, marks


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or list(FLIGHTS)
    for n in names:
        fly(n, "--draft" in sys.argv)
