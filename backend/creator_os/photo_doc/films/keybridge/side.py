"""The whole bridge as a map that lives: the traffic, the two police cars, the road crew and the ship, second by second.

Time counts from the order on the radio. The cars are ours, but not what happens to them: the last one leaves the bridge as both ends are closed, 28 seconds
after the order (accident report, p. 47). The crew stands where the report puts it, on spans 18, 20 and 22."""
from __future__ import annotations

import math

import numpy as np

from ..tricks import panel as p
from . import board as g

NORTH, SOUTH, V = 1040.0, -585.0, 33.0  # where the police cars stand; how fast the traffic is, in metres a second
SHUT = {NORTH: 14.5, SOUTH: 21.8}
UP = (-118, -96, -77, -60, -44, -25.5, 23, 25.5, 30, 38, 52)  # when somebody comes to the south end, and to the north end
DOWN = (-124, -101, -83, -66, -52, -36, -24.5, 16, 19, 27, 35, 44, 61)
CREW = (92.0, 104.0, 118.0, 131.0, 484.0, 497.0)  # the vehicles in which they had their break
WALKS = 548.0  # the inspector, on the last part that fell
WHITE_, TAIL = (0.86, 0.95, 1.0), (0.10, 0.12, 1.0)


def _xy(m: np.ndarray, x: float, high: float = 1.5) -> tuple[float, float]:
    return p.seen(m, g.at(x, g.road(x) + high))


def traffic(f: np.ndarray, m: np.ndarray, t: float, k: float = 1.0) -> None:
    z = m[0, 0]
    for goes, begin, when in ((1, SOUTH, UP), (-1, NORTH, DOWN)):
        waiting = 0
        for e in when:
            if t < e - 12:
                continue
            x = begin + goes * V * (t - e)
            if e >= SHUT[begin]:  # he comes to a closed road and stands behind the others
                last = begin - goes * (26 + 15 * waiting)
                waiting += 1
                d = max(0.0, (last - begin) * goes - V * (t - e))
                x = last - goes * d if d > 60 else last - goes * 60 * _brake((V * (t - e) - (last - begin) * goes + 60) / 60)
            if not -800 < x < 1240:
                continue
            q = _xy(m, x, 1.2 + (1.2 if goes > 0 else 0))
            g.glow(f, q[0] + goes * 3 * z, q[1], max(3.4, 3.0 * z), WHITE_, 0.95 * k)
            g.glow(f, q[0] - goes * 5 * z, q[1], max(2.4, 2.0 * z), TAIL, 0.9 * k)


def _brake(u: float) -> float:
    """From full speed to a stop, over twice the distance's time."""
    u = min(max(u, 0.0), 2.0) / 2
    return 1 - (2 * u - u * u)


def police(f: np.ndarray, m: np.ndarray, T: float, where: float, k: float = 1.0) -> tuple[float, float]:
    """A police car: blue and red take turns, slowly. Gives its place on the screen."""
    x, y = _xy(m, where, 3)
    s = math.sin(T * 2 * math.pi / 1.7)
    r = 5.0 * m[0, 0] ** 0.6
    g.glow(f, x - 5, y, r * 2.2, (1.0, 0.25, 0.05), k * (0.25 + 0.75 * max(0.0, s)))
    g.glow(f, x + 5, y, r * 2.2, (0.10, 0.08, 1.0), k * (0.25 + 0.75 * max(0.0, -s)))
    return x, y


def crew(f: np.ndarray, m: np.ndarray, T: float, k: float = 1.0, walks: float = WALKS, at: tuple[float, ...] = CREW) -> list[tuple[float, float]]:
    """The vehicles with their yellow lamps, and one small white light for the inspector."""
    z = m[0, 0]
    out = []
    for j, x in enumerate(at):
        q = _xy(m, x, 3)
        g.glow(f, *q, max(4.6, 3.6 * z), (0.10, 0.62, 1.0), k * (0.62 + 0.38 * math.sin(T * 3.1 + j * 1.9)))
        out.append(q)
    q = _xy(m, walks, 2)
    g.glow(f, *q, max(4.4, 3.0 * z), (1.0, 1.0, 1.0), k)
    return [*out, q]
