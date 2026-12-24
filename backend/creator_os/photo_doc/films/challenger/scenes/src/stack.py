"""Two pieces of a booster, the ring between them. The upper piece is rendered by itself, so the film can lower it.
python stack.py lower|upper|both out.png W H samples"""
from base import *
from room import lathe, box
def build(part, w, h, n):
    s = reset(w, h, n, exposure=.25); s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"
    white = mat("white", (.70, .70, .68), .42, bump=.05, scale=6, rough_var=.10); steel = mat("st", (.50, .50, .51), .34, 1.0, .10, 5, .12, stretch=(1, 1, 20)); rub = mat("rub", (.010, .010, .011), .40, 0, .08, 60); inner = mat("inner", (.10, .085, .07), .8); pin = mat("pin", (.35, .35, .36), .3, 1)
    R = 1.85; N = 256
    if part != "upper":
        lathe("lo", [(R, -5), (R, -.62)], white, n=N); lathe("lo2", [(R, -.62), (R + .035, -.60), (R + .035, -.02), (R + .025, 0), (R - .05, 0), (R - .055, -.10)], steel, n=N); lathe("lo3", [(R - .055, -.10), (R - .10, -.10), (R - .10, .10), (R - .16, .11), (R - .16, -5)], steel, n=N); lathe("prop", [(R - .17, -.5), (.55, -.5), (.55, -5)], inner, n=N)
        lathe("ring", [(R - .10 + .034 + .034 * math.cos(u), .035 + .034 * math.sin(u)) for u in [2 * math.pi * k / 16 for k in range(17)]], rub, n=N)
        for k in range(90): u = 2 * math.pi * k / 90; lathe("pin", [(.0001, .018), (.026, .016), (.028, 0)], pin, ((R + .035) * math.cos(u), (R + .035) * math.sin(u), -.22), 16, (0, math.pi / 2, u))
    if part != "lower":
        lathe("up", [(R, .62), (R, 6)], white, n=N); lathe("up2", [(R - .02, .0), (R + .012, .02), (R + .03, .60), (R, .62)], steel, n=N); lathe("up3", [(R - .02, 0), (R - .06, .02), (R - .06, 6)], steel, n=N)
    key = light("AREA", (-7, -8, 6), (0, 0, 0), 1500, (1, .90, .76), 3.5); light("AREA", (8, -3, 2.5), (0, 0, 0), 620, (.60, .78, 1), 2, 6); light("AREA", (0, 4, 7), (0, 0, 0), 500, (.8, .9, 1), 4)
    camera((1.3, -12.0, 3.0), (0, 0, -.05), 74, None); return s
if __name__ == "__main__":
    part, out, w, h, n = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); build(part, w, h, n); print(part, round(shoot(out), 1), flush=True)
