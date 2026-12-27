"""Short 3 of the Titanic film, shot by shot: the answer to the last warning."""
from __future__ import annotations

import cv2
import numpy as np

from ... import album
from ...kit import starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import WHITE, YELLOW, dim, ease, write
from . import board as g
from . import tall
from .board import drift, lay, photo
from .tall import JOB, LOW, TOP, W, banded, link, say, shades, still, table, under

BASED_ON = (p, g, tall, upright, album)
TAIL = 1.6
PHONES = g.Cam(430.0, 519.0, 1.86)  # the headphones in the middle of the frame
MADE = "Reconstruction, not a copy of the ship’s desk"
TOLD = "Real words, from the hearing before the US Senate, 1912"


def answered(T, a, b, i):
    ids = ("w1",)
    t = word("w1", "thats") - 0.12
    if T < t:
        cam = g.Cam(PHONES.x, PHONES.y, PHONES.z * (1 + 0.02 * T))
        f = dim(table(T, i, cam, 23 * 60, None, 300, 600), 0.45)
        write(f, "“Shut up,", W / 2, 1130, 220, YELLOW)
        write(f, "I am busy.”", W / 2, 1350, 220, YELLOW)
        under(f, MADE)
        under(f, TOLD, y=1544)
        return f
    f = still("ship", drift(T, t, b, (1500, 840, 925), (1420, 800, 850)), i, 620, 640)
    say(f, T, t, 99, "The Titanic’s answer", TOP - 40, 118)
    say(f, T, t, 99, "to its last", TOP + 90, 118)
    say(f, T, t, 99, "ICE WARNING", TOP + 260, 176, YELLOW)
    under(f, "Real photograph: Southampton, 10 April 1912")
    return f


def stopped(T, a, b, i):
    ids = ("w2",)
    s, n, q, w = word("w2", "that") - 0.1, word("w2", "because") - 0.1, word("w2", "say") - 0.12, word("w2", "we") - 0.1
    if T < q:
        f = photo("californian", *drift(T, a, q, (880, 440, 460), (800, 430, 420)))
        f = cv2.multiply(cv2.convertScaleAbs(f, alpha=0.66), np.full_like(f, (255, 218, 188)), scale=1 / 255)
        f = shades(p.film(f, i, 0.7), 560, 640, 0.86)
        say(f, T, -1, s, "The Californian", TOP + 40, 150, YELLOW)
        say(f, T, s, n, "Stopped", TOP - 10, 170)
        say(f, T, s, n, "for the night.", TOP + 150, 150)
        say(f, T, n, 99, "Ice as far", TOP - 10, 170, YELLOW)
        say(f, T, n, 99, "as they could see.", TOP + 150, 130, YELLOW)
        under(f, "Real photograph, darkened by us: the next morning")
        under(f, "US National Archives", y=1544)
        return f
    f = dim(table(T, i, g.Cam(PHONES.x, PHONES.y, PHONES.z), 23 * 60, None, 300, 600), 0.45)
    say(f, T, q, 99, "“Say, old man,", 1060, 156)
    say(f, T, w, 99, "we are stopped and", 1200, 124)
    say(f, T, w, 99, "surrounded by ice.”", 1330, 124)
    under(f, MADE)
    under(f, TOLD, y=1544)
    return f


def sending(T, a, b, i):
    ids = ("w3",)
    n = word("w3", "and") - 0.1
    f = still("operator", drift(T, a, b, (330, 420, 428), (300, 430, 390)), i, 560, 700)
    say(f, T, -1, n, "He was sending the", TOP - 10, 120)
    say(f, T, -1, n, "passengers’ telegrams.", TOP + 120, 116, YELLOW)
    say(f, T, n, 99, "He couldn’t hear", TOP - 10, 130)
    say(f, T, n, 99, "with someone talking.", TOP + 120, 116)
    under(f, "Real photograph: a radio man on another ship. Library of Congress")
    return f


def bed(T, a, b, i):
    ids = ("g3",)
    h, k, t = word("g3", "half") - 0.12, word("g3", "he", 1) - 0.12, word("g3", "bed")
    f = table(T, i, PHONES, 23 * 60, None, 420, 620)
    f = dim(f, 0.66 * ease(t - 0.1, t + 0.5, T))
    say(f, T, -1, h, "Radio men", 1140, 150)
    say(f, T, -1, h, "talked like that.", 1290, 140)
    say(f, T, h, k, "11:35 PM", 1220, 220, YELLOW)
    say(f, T, k, 99, "Headphones off.", 1140, 150)
    say(f, T, k, 99, "Good night.", 1290, 150)
    under(f, MADE)
    return f


def hit(T, a, b, i):
    ids = ("w4",)
    far = 760 * (330 / 760) ** ease(-0.3, b, T)
    f = g.in_frame(g.night(T + 40, far, 1090, 1.35), 1075, 540, 607 - 14 * T)
    f = shades(p.film(f, i, 0.4), 500, 560, 0.55)
    say(f, T, -1, 99, "A few minutes later:", TOP + 10, 124)
    say(f, T, word("w4", "iceberg") - 0.35, 99, "the iceberg", TOP + 170, 170, YELLOW)
    under(f, "Reconstruction, computer animation, simplified")
    return f


def came(T, a, b, i):
    ids = ("w5",)
    n, s = word("w5", "but") - 0.1, word("w5", "seven") - 0.1
    f = banded("lifeboat", 790 + 20 * T / b, 415, 1100 - 14 * T, i)
    say(f, T, -1, n, "The Carpathia was", TOP - 10, 124)
    say(f, T, -1, n, "much further away.", TOP + 120, 124)
    say(f, T, n, s, "It heard the call.", TOP - 10, 130)
    say(f, T, n, s, "And it came.", TOP + 130, 150, YELLOW)
    say(f, T, s, 99, "711 people", TOP - 10, 170, YELLOW)
    say(f, T, s, 99, "were saved.", TOP + 140, 150)
    under(f, "Real photograph: a lifeboat of the Titanic. US National Archives")
    return f


def end(T, a, b, i):
    ids = ("w6",)
    w = word("w6", "you") - 0.1

    def lie(f, c):
        lay(f, c, "mesaba", (1440, 985 + LOW, 0.4))
        for j, key in enumerate(("e", "a")):
            lay(f, c, key, (1452 - 30 * j, 985 + LOW + 150 + 60 * j, -3.0 + 5 * j), 1 - ease(w - 0.6 + 0.1 * j, w - 0.2 + 0.1 * j, T))

    f = table(T, i, JOB, 23 * 60 + 40, lie, 520, 760, 0.88)
    say(f, T, -1, w, "Another warning", TOP - 20, 136)
    say(f, T, -1, w, "lay on the desk.", TOP + 120, 136, YELLOW)
    say(f, T, w, 99, "Since 9:40 PM.", TOP + 50, 150, YELLOW)
    link(f, T, w + 0.2, 1370)
    under(f, "Reconstruction. The words are real: British report, 1912", y=600)
    return f


SHOTS = [("w1", 0.08, answered), ("w2", 0.12, stopped), ("w3", 0.12, sending), ("g3", 0.12, bed), ("w4", 0.15, hit), ("w5", 0.12, came), ("w6", 0.15, end)]
