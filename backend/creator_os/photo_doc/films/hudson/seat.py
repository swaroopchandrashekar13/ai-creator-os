"""The captain's seat in time: where the plane is, how it shakes, and what the instruments show, so many seconds after the birds.

The words are those of the cockpit voice recorder (NTSB AAR-10/03, Appendix B). The thud is at 15:27:11.4 on it, and every line stands here with its
distance from that. The film shows each at its own second, so the viewer's 35 seconds are the real ones."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from ..tricks.panel import ease
from .board import METRE, STRIKE, Cam, Eye, State, cockpit

CAPTAIN, OTHER, TOWER = "CAPTAIN", "FIRST OFFICER", "CONTROLLER"
SAID = [  # seconds after the thud, how long it stands, who, what
    (2.6, 0.9, OTHER, "“uh oh.”"),
    (3.6, 2.9, CAPTAIN, "“we got one rol-|both of ’em rolling back.”"),
    (7.1, 2.4, CAPTAIN, "“ignition, start.”"),
    (9.9, 1.7, CAPTAIN, "“I’m starting the APU.”"),
    (11.8, 0.75, CAPTAIN, "“my aircraft.”"),
    (12.6, 2.2, OTHER, "“your aircraft.”"),
    (16.6, 3.4, CAPTAIN, "“get the QRH...|loss of thrust on both engines.”"),
    (21.5, 2.0, CAPTAIN, "“mayday mayday mayday.”"),
    (23.5, 3.2, CAPTAIN, "“...hit birds,|we’ve lost thrust...”"),
]
CHIMES = (11.0, 13.0, 15.1, 18.6, 24.3, 30.0)  # 15:27:22.4, 24.4, 26.5, then from 15:27:30 about every 5.7 seconds
WIDE = Cam(1520, 1030, 0.66)  # both windows, and the clock


def smoothly(a: float, b: float, t: float) -> float:
    k = min(max((t - a) / (b - a), 0.0), 1.0)
    return k * k * (3 - 2 * k)


def heading(t: float) -> float:
    """North by north-west until he has the controls, then a long turn to the left, towards the river."""
    return 338.0 - 84.0 * smoothly(11.5, 39.0, t)


@lru_cache(None)
def _track() -> tuple[np.ndarray, np.ndarray]:
    ts = np.arange(-40.0, 80.0, 0.1)
    h = np.radians([heading(t) for t in ts])
    step = 100.0 * 0.1 * METRE
    x, y = np.cumsum(np.sin(h)) * step, -np.cumsum(np.cos(h)) * step
    j = int(np.argmin(np.abs(ts)))
    return ts, np.stack([x - x[j] + STRIKE[0], y - y[j] + STRIKE[1]], 1)


def eye(t: float) -> Eye:
    """Where the captain's eyes are. 2,750 feet at the birds and 3,060 at the most are the report's; the rest lies between them."""
    ts, track = _track()
    x, y = (float(np.interp(t, ts, track[:, j])) for j in (0, 1))
    high = float(np.interp(t, (-40, 0, 19, 36, 60), (640, 838, 933, 880, 760)))
    rate = math.radians(heading(t - 0.25) - heading(t + 0.25)) / 0.5
    roll = 0.45 * math.degrees(math.atan(100 * rate / 9.81))
    return Eye(x, y, high, heading(t), 4.6 - 3.7 * smoothly(1.2, 13.0, t), roll)


def shake(t: float) -> tuple[float, float]:
    """The blow, and then the rumble that is on the recording for almost a minute. Before it a plane that climbs through calm air."""
    if t < 0:
        return 0.9 * math.sin(t * 2.3), 0.9 * math.sin(t * 1.9 + 1)
    hit = 30 * math.exp(-t / 0.42) + 9 * math.exp(-t / 1.6)
    k = hit + 1.5
    return (k * (0.6 * math.sin(t * 71) + 0.4 * math.sin(t * 43 + 1) + 0.25 * math.sin(t * 17)),
            k * (0.7 * math.sin(t * 83 + 2) + 0.35 * math.sin(t * 51) + 0.25 * math.sin(t * 13 + 1)) - 26 * math.exp(-t / 0.20))


def state(t: float, stop: float = 35.0) -> State:
    """The instruments. The clock starts with the blow and stops when the viewer's time is up."""
    if t < 0:
        return State()
    again = 5.0 * (ease(7.4, 7.9, t) - ease(8.3, 9.4, t))  # the attempt to start them again, which doesn't work
    left = 34 + 50 * math.exp(-max(0.0, t - 0.7) / 2.4)
    right = 16 + 68 * math.exp(-max(0.0, t - 0.5) / 2.1)
    light = max([0.0, *(1 - 0.55 * ease(c + 0.5, c + 1.4, t) for c in CHIMES if t >= c)][-1:])
    return State(min(t + 0.02, stop), left + 0.5 * again + 0.5 * math.sin(t * 9), right + again + 0.4 * math.sin(t * 7), light)


def seat(t: float, i: int, cam: Cam, dark: float = 1.0, stop: float = 35.0) -> np.ndarray:
    """The picture from the captain's seat, t seconds after the birds."""
    return cockpit(cam, eye(t), state(t, stop), i, shake(t), dark)


def said(t: float) -> tuple[str, str, float] | None:
    """Who is speaking on the recording at this second, what, and how far the words have come up."""
    now = [x for x in SAID if x[0] <= t < x[0] + x[1]]
    return (now[-1][2], now[-1][3], ease(now[-1][0], now[-1][0] + 0.12, t)) if now else None
