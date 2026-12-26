"""The faces of the instruments, and the night outside. Drawn with cairo at 1024 x 1024, white on black, the way the real ones are printed."""
import math, os
import cairocffi as cairo
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); N = 1024; R = N / 2
INK = (0.93, 0.92, 0.87)


def face(bg=(0.012, 0.012, 0.013)):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(s); c.set_source_rgb(*bg); c.paint(); c.translate(R, R); return s, c


def text(c, s, x, y, size, col=INK, font="B612", bold=True):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(x - e[0] - e[2] / 2, y - e[1] - e[3] / 2); c.set_source_rgb(*col); c.show_text(s)


def tick(c, deg, r0, r1, w, col=INK):
    a = math.radians(deg); c.set_line_width(w); c.set_source_rgb(*col); c.move_to(r0 * math.cos(a), -r0 * math.sin(a)); c.line_to(r1 * math.cos(a), -r1 * math.sin(a)); c.stroke()


def save(s, name): s.write_to_png(os.path.join(HERE, "faces", name))


def alt_angle(ft):
    """2,500 feet at the lower right, zero at the lower left: the pointer falls to the left over the top, like a fuel gauge running out."""
    return 225.0 - ft / 2500.0 * 270.0


def altimeter():
    s, c = face()
    for ft in range(0, 2501, 50):
        big = ft % 500 == 0; mid = ft % 100 == 0
        tick(c, alt_angle(ft), 398 if big else 424 if mid else 442, 474, 13 if big else 7 if mid else 4)
    for ft in range(0, 2501, 500):
        a = math.radians(alt_angle(ft)); text(c, str(ft), 318 * math.cos(a), -318 * math.sin(a), 74 if ft else 92)
    text(c, "ALTITUDE", 0, -118, 62); text(c, "FEET", 0, 300, 50)
    c.set_source_rgb(0.0, 0.0, 0.0); c.rectangle(-150, 122, 300, 108); c.fill(); c.set_source_rgb(0.34, 0.34, 0.33); c.set_line_width(5); c.rectangle(-150, 122, 300, 108); c.stroke()
    save(s, "alt.png")


def airspeed(needle=True):
    """With its needle painted on for the tests in which nobody looks at it; without one for test 5, where it moves."""
    s, c = face(); an = lambda k: 90 - (k - 60) / 400 * 330
    for k in range(60, 441, 10): tick(c, an(k), 400 if k % 20 == 0 else 432, 474, 9 if k % 20 == 0 else 5)
    for k in range(60, 441, 40): a = math.radians(an(k)); text(c, str(k), 322 * math.cos(a), -322 * math.sin(a), 62)
    text(c, "AIRSPEED", 0, -120, 50); text(c, "KNOTS", 0, 150, 46)
    if needle: a = math.radians(an(180)); c.save(); c.rotate(-a); c.set_source_rgb(*INK); c.move_to(420, 0); c.line_to(330, 17); c.line_to(-90, 13); c.line_to(-90, -13); c.line_to(330, -17); c.close_path(); c.fill(); c.restore(); c.arc(0, 0, 46, 0, 7); c.set_source_rgb(0.05, 0.05, 0.05); c.fill()
    save(s, "air.png" if needle else "air0.png")


def clock():
    s, c = face()
    for m in range(60): tick(c, 90 - m * 6, 408 if m % 5 == 0 else 440, 474, 11 if m % 5 == 0 else 5)
    for h in range(1, 13): a = math.radians(90 - h * 30); text(c, str(h), 330 * math.cos(a), -330 * math.sin(a), 92)
    for ang, ln, wd in ((90 - (11 + 41.7 / 60) * 30, 230, 24), (90 - 41.7 * 6, 352, 17)):  # 11:42 at night, as in the report
        c.save(); c.rotate(-math.radians(ang)); c.set_source_rgb(*INK); c.rectangle(-46, -wd / 2, ln + 46, wd); c.fill(); c.restore()
    c.arc(0, 0, 30, 0, 7); c.set_source_rgb(*INK); c.fill(); save(s, "clock.png")


def horizon():
    s, c = face(); c.save(); c.arc(0, 0, 410, 0, 7); c.clip(); c.rotate(math.radians(-7))
    c.set_source_rgb(0.05, 0.17, 0.30); c.rectangle(-600, -600, 1200, 600); c.fill(); c.set_source_rgb(0.16, 0.085, 0.035); c.rectangle(-600, 0, 1200, 600); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(-600, 0); c.line_to(600, 0); c.stroke()
    for k in (-2, -1, 1, 2): c.set_line_width(5); c.move_to(-90, k * 84); c.line_to(90, k * 84); c.stroke()
    c.restore(); c.set_source_rgb(0.95, 0.62, 0.10); c.set_line_width(17); c.move_to(-250, 0); c.line_to(-90, 0); c.line_to(-90, 42); c.stroke(); c.move_to(250, 0); c.line_to(90, 0); c.line_to(90, 42); c.stroke(); c.arc(0, 0, 13, 0, 7); c.fill()
    for d in (30, 60, 90, 120, 150): tick(c, d, 420, 470, 9)
    save(s, "att.png")


def compass():
    s, c = face(); c.save(); c.rotate(math.radians(-240))
    for d in range(0, 360, 5): tick(c, 90 - d, 396 if d % 10 == 0 else 420, 446, 7 if d % 10 == 0 else 4)
    c.restore()
    for d in range(0, 360, 30):
        a = math.radians(90 - (d - 240)); c.save(); c.translate(330 * math.cos(a), -330 * math.sin(a)); c.rotate(math.radians(d - 240)); text(c, {0: "N", 90: "E", 180: "S", 270: "W"}.get(d, str(d // 10)), 0, 0, 66); c.restore()
    c.set_source_rgb(0.95, 0.62, 0.10); c.move_to(0, -470); c.line_to(-26, -505); c.line_to(26, -505); c.close_path(); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(15); c.move_to(0, -210); c.line_to(0, 210); c.move_to(-120, 20); c.line_to(120, 20); c.move_to(-56, 170); c.line_to(56, 170); c.stroke(); save(s, "hdg.png")


def sky():
    """A clear night without a moon, as the report has it: stars, and no light below them."""
    r = np.random.default_rng(401); h, w = 1700, 3000; f = np.zeros((h, w, 3), np.float32)
    y = np.linspace(0, 1, h)[:, None]
    f += np.array([0.0042, 0.0032, 0.0026], np.float32) * (0.35 + 0.65 * np.clip(1 - np.abs(y - 0.60) / 0.6, 0, 1))[..., None]
    n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 60); n /= n.std(); band = np.exp(-(((np.arange(w)[None] - w * 0.30) * 0.45 + (y * h - h * 0.25)) / 210.0) ** 2)
    f += (np.clip(0.6 + 0.5 * n, 0, 2) * band * 0.0068)[..., None] * np.array([1.05, 0.98, 0.92], np.float32)
    for _ in range(2600):
        x_, y_ = r.uniform(4, w - 5), r.uniform(4, h * 0.66); m = r.pareto(1.35) * 0.020 + 0.012; m = min(m, 1.6) * float(np.clip((h * 0.66 - y_) / 160, 0, 1)); tint = np.array([1 + r.uniform(-0.05, 0.25), 1.0, 1 + r.uniform(-0.2, 0.12)], np.float32)
        x0, y0 = int(x_), int(y_); gx = np.exp(-((np.arange(x0 - 3, x0 + 4) - x_) ** 2) / 0.9); gy = np.exp(-((np.arange(y0 - 3, y0 + 4) - y_) ** 2) / 0.9); f[y0 - 3 : y0 + 4, x0 - 3 : x0 + 4] += (gy[:, None] * gx[None])[..., None][: f[y0 - 3 : y0 + 4, x0 - 3 : x0 + 4].shape[0], : f[y0 - 3 : y0 + 4, x0 - 3 : x0 + 4].shape[1]] * m * tint
    g = np.clip(f, 0, 1) ** (1 / 2.2); cv2.imwrite(os.path.join(HERE, "faces", "sky.png"), (g * 65535).astype(np.uint16))


for d in (altimeter, airspeed, clock, horizon, compass, sky): d()
airspeed(False)
