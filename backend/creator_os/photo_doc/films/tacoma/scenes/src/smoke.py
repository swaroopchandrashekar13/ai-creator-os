"""Runs the wind tunnel (tunnel.py) and films it: lines of smoke come in with the wind, thirty pictures a second, in the bridge's own time.

    python smoke.py OUT NAME --kind 0 --start 7 --hold 6 --secs 90 [--fixed] [--D 16]

It writes NAME-wide.mp4 (1920 x 1080), NAME-tall.mp4 (1080 x 1920), both only the smoke, grey on black, and NAME.npz: for every picture the time, the angle of the deck
in degrees, the turning moment and the lift of the air. The deck itself is rendered in Blender (deck.py) and laid over it at the same angle."""
import argparse, math, subprocess, time
from pathlib import Path
import cv2, numpy as np
from numba import njit, prange
from tunnel import Tunnel

FPS = 30
# what the camera sees, in heights of the girder: left edge and top edge from the middle of the deck, and the width
VIEWS = {"wide": (1920, 1080, -7.0, 21.0), "tall": (1080, 1920, -3.7, 7.4)}


LEFT, RIGHT, HALF = 7.6, 14.6, 6.8    # how far the smoke is followed, in heights of the girder


@njit(parallel=True, fastmath=True)
def carry(a, b, ux, uy, x0, y0, z, dt):
    """Moves the smoke with the air: every point looks back where it came from (Catmull-Rom, so that thin lines stay thin)."""
    h, w = a.shape
    for j in prange(h):
        cx, cy = np.empty(4), np.empty(4)
        for i in range(w):
            x, y = x0 + i/z, y0 + j/z
            u, v = at(ux, x, y), at(uy, x, y)
            p, q = x - 0.5*dt*u, y - 0.5*dt*v
            u, v = at(ux, p, q), at(uy, p, q)
            p, q = (x - dt*u - x0)*z, (y - dt*v - y0)*z
            if p < 1 or q < 1 or p >= w - 3 or q >= h - 3:
                b[j, i] = a[min(max(int(q), 0), h - 1), min(max(int(p), 0), w - 1)]; continue
            m, n = int(p), int(q); s, t = p - m, q - n
            for c, r in ((cx, s), (cy, t)):
                c[0] = ((-0.5*r + 1)*r - 0.5)*r; c[1] = (1.5*r - 2.5)*r*r + 1; c[2] = ((-1.5*r + 2)*r + 0.5)*r; c[3] = (0.5*r - 0.5)*r*r
            k = 0.0; lo = 9.0; hi = -9.0
            for g in range(4):
                for f in range(4):
                    e = a[n - 1 + g, m - 1 + f]; k += cy[g]*cx[f]*e
                    if 0 < g < 3 and 0 < f < 3: lo = min(lo, e); hi = max(hi, e)
            b[j, i] = min(hi, max(lo, k))


@njit(fastmath=True, inline="always")
def at(f, x, y):
    i, j = int(x), int(y); a, b = x - i, y - j
    return (1-a)*(1-b)*f[j, i] + a*(1-b)*f[j, i+1] + (1-a)*b*f[j+1, i] + a*b*f[j+1, i+1]


def film(path, w, h):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast",
                             "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)


def main():
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("name"); p.add_argument("--kind", type=int, default=0); p.add_argument("--start", type=float, default=7.0)
    p.add_argument("--hold", type=float, default=6.0); p.add_argument("--secs", type=float, default=90.0); p.add_argument("--fixed", action="store_true"); p.add_argument("--D", type=int, default=16)
    p.add_argument("--wind", type=float, default=18.8); p.add_argument("--smooth", type=float, default=0.0, help="seconds in which the start angle is taken up")
    a = p.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    T = Tunnel(D=a.D, kind=a.kind, wind=a.wind, high=25); T.free = False; T.th = math.radians(a.start)
    D = a.D; z = 88/D; x0, y0 = T.xc - LEFT*D, T.yc - HALF*D
    sm = np.zeros((int(2*HALF*D*z), int((LEFT + RIGHT)*D*z)), np.float32); nx = sm.copy()
    y = (np.arange(sm.shape[0])/z - HALF*D)/D
    comb = sum(np.exp(-0.5*((y - (r + 0.5)*0.46)/0.075)**2) for r in range(-16, 16)).astype(np.float32)[:, None]
    every = 10
    films = {k: film(out/f"{a.name}-{k}.mp4", v[0], v[1]) for k, v in VIEWS.items()}
    n = shown = 0; log = []; F = np.zeros(3); acc = np.zeros(3); m = 0; t0 = time.time(); warm = T.NX/T.U*1.15   # steps until the smoke has crossed the whole tunnel
    n0 = int(max(warm, a.hold/T.dt))
    while True:
        clock = (n - n0)*T.dt                       # 0 is the moment in which the deck is let go
        if clock >= a.secs: break
        if clock >= 0 and not a.fixed: T.free = True
        acc += T.go(); m += 1; n += 1
        if n % every == 0:
            carry(sm, nx, T.ux, T.uy, x0, y0, z, float(every)); sm, nx = nx, sm
            sm[:, :12] = comb
        if clock >= -3.0 and (clock + 3.0)*FPS >= shown:   # three seconds before the start belong to the film
            for name, (w, h, left, wide) in VIEWS.items():
                k = w/(wide*88)     # pixels of the film in one of the smoke
                M = np.array([[k, 0, -(left + LEFT)*88*k], [0, -k, h/2 + HALF*88*k]], np.float32)   # up is up
                img = cv2.warpAffine(sm, M, (w, h), flags=cv2.INTER_CUBIC)
                films[name].stdin.write((255*np.clip(img, 0, 1)).astype(np.uint8).tobytes())
            F = acc/m; log.append((clock, math.degrees(T.th), F[2], F[1])); acc[:] = 0; m = 0; shown += 1
            if shown % 300 == 0: print(a.name, round(clock, 1), "s", round(max(abs(q[1]) for q in log[-160:]), 1), "deg", round(n/(time.time() - t0)), "steps/s", flush=True)
    for f in films.values(): f.stdin.close(); f.wait()
    np.savez(out/f"{a.name}.npz", log=np.array(log, np.float32), D=D, hold=3.0); print(a.name, "DONE", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
