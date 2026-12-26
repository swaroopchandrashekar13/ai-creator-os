"""Faces for the panels of the other tests."""
import sys; sys.argv=[sys.argv[0]]
src=open("faces.py").read(); exec(src[:src.index("for d in (altimeter")])
def engine(name, title, top, big, small, unit, red=None, fmt=str):
    s, c = face(); an = lambda v: 210 - v / top * 240
    n = int(round(top / small))
    for i in range(n + 1):
        v = i * small; b = abs(v / big - round(v / big)) < 1e-6; tick(c, an(v), 392 if b else 428, 474, 14 if b else 7)
    for i in range(int(top / big) + 1):
        v = i * big; a = math.radians(an(v)); text(c, fmt(v), 300 * math.cos(a), -300 * math.sin(a), 96)
    if red: tick(c, an(red), 380, 488, 20, (0.90, 0.10, 0.07))
    text(c, title, 0, 214, 110); text(c, unit, 0, 330, 70)
    c.set_source_rgb(0, 0, 0); c.rectangle(-170, 40, 340, 0.1); c.fill(); save(s, name)
engine("n1.png", "N1", 100, 20, 5, "%", 97, lambda v: str(int(v))); engine("n2.png", "N2", 100, 20, 5, "%", 98, lambda v: str(int(v))); engine("egt.png", "EGT", 1000, 200, 50, "°C", 930, lambda v: str(int(v / 100)))
s, c = face(); an = lambda v: 210 - v / 5 * 240
for i in range(11): tick(c, an(i / 2), 340 if i % 2 == 0 else 400, 474, 26 if i % 2 == 0 else 14)
for v in range(6): a = math.radians(an(v)); text(c, str(v), 238 * math.cos(a), -238 * math.sin(a), 150)
save(s, "vib.png")
s, c = face((0.004, 0.004, 0.005)); save(s, "ball.png")
s, c = face(); an = lambda v: 225 - v / 40 * 270
for v in range(0, 41): tick(c, an(v), 398 if v % 10 == 0 else 424 if v % 5 == 0 else 444, 474, 13 if v % 10 == 0 else 7 if v % 5 == 0 else 4)
for v in range(0, 41, 10): a = math.radians(an(v)); text(c, str(v), 318 * math.cos(a), -318 * math.sin(a), 108)
text(c, "ALTITUDE", 0, -118, 62); text(c, "x 1000 FEET", 0, 300, 46); save(s, "alt40.png")
