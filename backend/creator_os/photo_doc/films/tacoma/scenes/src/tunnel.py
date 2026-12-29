"""A wind tunnel in the computer: the cross-section of the first Tacoma Narrows Bridge in a steady wind, free to twist.

The air is a lattice Boltzmann fluid (D2Q9, recursively regularised, Smagorinsky), the deck a moving solid in it (Noble and Torczynski's
partially saturated cells). Nobody tells the deck how to move: at every step the pressure of the air on it is added up to a turning
moment, and the deck answers with the real bridge's inertia, stiffness and damping. The wind comes in perfectly steady.
"""
import math, sys, time, json, argparse
import numpy as np
from numba import njit, prange

# The bridge in metres, kilograms, seconds
WIDTH, GIRDER = 11.9, 2.44           # 39 ft, 8 ft
INERTIA = 177_730.0                  # kg m2 per metre of bridge (deck and cables), Billah and Scanlan 1991
AIR = 1.25
TWIST = 0.2                          # one twist in five seconds
CX = np.array([0, 1, 0, -1, 0, 1, -1, -1, 1]); CY = np.array([0, 0, 1, 0, -1, 1, 1, -1, -1])
WE = np.array([4/9] + [1/9]*4 + [1/36]*4, np.float32); OPP = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])


@njit(fastmath=True)
def cover(x, y, B, D, t, kind):
    """How much of a cell at (x, y) in the deck's own axes is steel, 0 to 1."""
    def box(px, py, cx, cy, hx, hy):
        dx, dy = abs(px - cx) - hx, abs(py - cy) - hy
        return min(max(dx, dy), 0.0) + math.hypot(max(dx, 0.0), max(dy, 0.0))
    d = box(x, y, 0, 0, B/2, t/2)
    if kind == 0:      # solid girders at both edges
        d = min(d, box(x, y, -B/2 + t/2, 0, t/2, D/2), box(x, y, B/2 - t/2, 0, t/2, D/2))
    elif kind == 1:    # an open truss: only its thin chords, top and bottom, the wind goes through between them
        for s in (-1, 1):
            for v in (-1, 1):
                d = min(d, box(x, y, s*(B/2 - t/2), v*D/2, t/2, t/2))
    elif kind == 2:    # the same girders with holes in them, as Farquharson proposed on 2 November 1940
        for s in (-1, 1):
            for v in (-1, 1):
                d = min(d, box(x, y, s*(B/2 - t/2), v*(D/2 - t/4), t/2, t/4))
    elif kind == 3:    # the bridge of 1950, simplified: open sides and slots in the road
        d = box(x, y, 0, 0, B*0.03, t/2)
        for s in (-1, 1):
            d = min(d, box(x, y, s*B*0.24, 0, B*0.13, t/2), box(x, y, s*(B/2 - t/2), 0, t/2, t/2))
            for v in (-1, 1):
                d = min(d, box(x, y, s*(B/2 - t/2), v*D/2, t/2, t/2))
    return min(1.0, max(0.0, 0.5 - d))


@njit(fastmath=True, inline='always')
def rest(k, r, u, v):
    """The air's equilibrium, up to the fourth order: with fewer terms a fast wind in thin air grew ripples of three cells by itself (29 December 2026)."""
    hx, hy = CX[k]*CX[k] - 1/3, CY[k]*CY[k] - 1/3
    return WE[k]*r*(1 + 3*(CX[k]*u + CY[k]*v) + 4.5*(hx*u*u + hy*v*v + 2*CX[k]*CY[k]*u*v) + 13.5*(hx*CY[k]*u*u*v + hy*CX[k]*u*v*v) + 20.25*hx*hy*u*u*v*v)


@njit(parallel=True, fastmath=True)
def step(f, g, NX, NY, tau0, U, xc, yc, th, om, B, D, t, kind, rmax, ux, uy, cs2):
    c, s = math.cos(th), math.sin(th)
    fx = np.zeros(NY); fy = np.zeros(NY); mo = np.zeros(NY)
    for j in prange(NY):
        fl = np.empty(9, np.float32); fe = np.empty(9, np.float32)
        for i in range(NX):
            for k in range(9):
                a, b = i - CX[k], j - CY[k]
                if b < 0: b += NY
                elif b >= NY: b -= NY
                if a < 0 or a >= NX: a = i
                fl[k] = f[k, b, a]
            if i == 0:  # steady wind comes in
                for k in range(9):
                    fl[k] = rest(k, 1.0, U, 0.0)
            r = 0.0; vx = 0.0; vy = 0.0
            for k in range(9):
                r += fl[k]; vx += fl[k]*CX[k]; vy += fl[k]*CY[k]
            vx /= r; vy /= r
            pxx = 0.0; pyy = 0.0; pxy = 0.0
            for k in range(9):
                fe[k] = rest(k, r, vx, vy)
                n = fl[k] - fe[k]; pxx += n*CX[k]*CX[k]; pyy += n*CY[k]*CY[k]; pxy += n*CX[k]*CY[k]
            Q = math.sqrt(pxx*pxx + pyy*pyy + 2*pxy*pxy)
            tau = 0.5*(tau0 + math.sqrt(tau0*tau0 + 25.46*cs2*Q/r))
            if i > NX - 60: tau = max(tau, 0.5 + 0.004*(i - NX + 60))  # a soft end, so that whirls leave quietly
            X, Y = i - xc, j - yc
            e = 0.0
            if X*X + Y*Y < rmax*rmax:
                e = cover(c*X + s*Y, -s*X + c*Y, B, D, t, kind)
            w = e*(tau - 0.5)/((1 - e) + (tau - 0.5)) if e > 0 else 0.0
            keep = 1 - 1/tau
            if w > 0:
                sx, sy = -om*Y, om*X
                ax = 0.0; ay = 0.0
            for k in range(9):
                hx, hy = CX[k]*CX[k] - 1/3, CY[k]*CY[k] - 1/3
                p = WE[k]*(4.5*(hx*pxx + hy*pyy + 2*CX[k]*CY[k]*pxy) + 13.5*(hx*CY[k]*(2*vx*pxy + vy*pxx) + hy*CX[k]*(2*vy*pxy + vx*pyy))
                           + 20.25*hx*hy*(vy*vy*pxx + vx*vx*pyy + 4*vx*vy*pxy))
                out = fe[k] + keep*p
                if w > 0:
                    es = rest(k, r, sx, sy)
                    o = fl[OPP[k]] - fl[k] + es - fe[OPP[k]]
                    out = (1 - w)*out + w*(fl[k] + o)
                    ax += w*o*CX[k]; ay += w*o*CY[k]
                g[k, j, i] = out
            if w > 0:
                fx[j] -= ax; fy[j] -= ay; mo[j] -= X*ay - Y*ax
            ux[j, i] = vx; uy[j, i] = vy
    for k in range(9):      # the far end copies its neighbour
        g[k, :, NX-1] = g[k, :, NX-2]
    return fx.sum(), fy.sum(), mo.sum()


@njit(parallel=True, fastmath=True)
def drift(px, py, ux, uy, NX, NY, dt):
    for n in prange(px.size):
        x, y = px[n], py[n]
        if x < 0: continue
        i, j = int(x), int(y)
        if i >= NX - 2 or j < 1 or j >= NY - 2: px[n] = -1; continue
        a, b = x - i, y - j
        px[n] = x + dt*((1-a)*(1-b)*ux[j, i] + a*(1-b)*ux[j, i+1] + (1-a)*b*ux[j+1, i] + a*b*ux[j+1, i+1])
        py[n] = y + dt*((1-a)*(1-b)*uy[j, i] + a*(1-b)*uy[j, i+1] + (1-a)*b*uy[j+1, i] + a*b*uy[j+1, i+1])


class Tunnel:
    def __init__(self, D=16, U=0.1, Re=3000, kind=0, long=48, high=25, wind=18.8, twist=TWIST, damp=0.005, at=0.27, depth=None):
        self.scale = GIRDER/D                       # metres in a cell
        self.D, self.B, self.t = D, WIDTH/self.scale, max(3.0, D*0.16)
        self.NX, self.NY = int(long*D), int(high*D)
        self.U, self.kind, self.tau = U, kind, 0.5 + 3*U*D/Re
        self.xc, self.yc = self.NX*at, self.NY/2 + 0.37
        q = np.zeros((9, self.NY, self.NX), np.float32)
        for k in range(9):
            q[k] = rest(k, 1.0, U, 0.0)
        self.f, self.g = q, q.copy()
        self.ux = np.full((self.NY, self.NX), U, np.float32); self.uy = np.zeros((self.NY, self.NX), np.float32)
        self.th = self.om = 0.0
        self.I = INERTIA/(AIR*self.scale**4)        # in units of air density 1
        self.ref = twist
        self.set_wind(wind); self.damp = damp; self.free = True
        self.rmax = math.hypot(self.B/2, self.D/2) + 3

    def set_wind(self, wind):
        """The lattice wind stays the same; a stronger wind means that the bridge is slower beside it."""
        self.wind = wind; self.dt = self.U*self.scale/wind      # seconds in a step
        self.w0 = 2*math.pi*self.ref*self.dt

    def go(self):
        F = step(self.f, self.g, self.NX, self.NY, self.tau, self.U, self.xc, self.yc, self.th, self.om, self.B, self.D, self.t,
                 self.kind, self.rmax, self.ux, self.uy, 0.0196)
        self.f, self.g = self.g, self.f
        if self.free:
            self.om += F[2]/self.I - self.w0**2*self.th - 2*self.damp*self.w0*self.om
            self.th += self.om
        return F


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--D', type=int, default=10); p.add_argument('--wind', type=float, default=18.8)
    p.add_argument('--kind', type=int, default=0); p.add_argument('--secs', type=float, default=60); p.add_argument('--start', type=float, default=3.0)
    p.add_argument('--hold', type=float, default=8); p.add_argument('--fixed', action='store_true'); p.add_argument('--Re', type=float, default=3000); p.add_argument('--high', type=int, default=25)
    a = p.parse_args()
    T = Tunnel(D=a.D, kind=a.kind, wind=a.wind, Re=a.Re, high=a.high); T.free = False; T.th = math.radians(a.start); n = 0; log = []; s = time.time()
    while n*T.dt < a.hold + a.secs:
        if n*T.dt >= a.hold and not a.fixed: T.free = True
        F = T.go(); n += 1
        if n % 10 == 0: log.append((n*T.dt, math.degrees(T.th), F[1], F[2]))
    L = np.array(log); cost = time.time() - s
    if a.fixed:
        k = L[:, 0] > a.hold; y = L[k, 2] - L[k, 2].mean(); fr = np.fft.rfftfreq(y.size, L[1, 0] - L[0, 0]); sp = abs(np.fft.rfft(y*np.hanning(y.size)))
        print('pushes a second', fr[1:][sp[1:].argmax()], 'steps/s', n/cost)
    else:
        th = L[L[:, 0] > a.hold]; up = [(th[i, 0], th[i, 1]) for i in range(1, len(th)-1) if th[i-1, 1] < th[i, 1] >= th[i+1, 1]]
        big = []
        for q in up:
            if not big or q[0] - big[-1][0] > 2: big.append(q)
        print(f'kind {a.kind} wind {a.wind}', 'peaks', ' '.join(f'{q[1]:.1f}' for q in big), '| s apart', round(np.mean(np.diff([q[0] for q in big])), 2) if len(big) > 1 else '-', '| steps/s', round(n/cost))
