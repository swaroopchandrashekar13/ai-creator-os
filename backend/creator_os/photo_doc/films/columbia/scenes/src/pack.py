"""Rendered pictures to the film's folder: scenes to jpg, cut-outs to webp with transparency, and where things are in them (places.json)."""
import cv2, json, re, glob, os, sys
WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")  # where the large files are: models, captured pages, renders
I, O, LOG = WORK + "final/", os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/", open(WORK + "queue.log").read()
os.makedirs(O + "foam", exist_ok=True); done = []
for n, o in (("strike", "strike"), ("entry", "entry"), ("size", "size"), ("desk", "desk"), ("desk_tall", "desk_tall"), ("orbit_bg", "earth")):
    a = cv2.imread(I + n + ".png")
    if a is not None: cv2.imwrite(O + o + ".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 93]); done.append(o)
for n, o in (("orbit_fg", "orbit"), ("rescue_fg", "rescue"), ("orbit_tall_fg", "orbit_tall"), ("rescue_tall_fg", "rescue_tall")):
    a = cv2.imread(I + n + ".png", -1)
    if a is not None: cv2.imwrite(O + o + ".webp", a, [cv2.IMWRITE_WEBP_QUALITY, 92]); done.append(o)
for p in sorted(glob.glob(I + "foam/*.png")): cv2.imwrite(O + "foam/" + os.path.basename(p)[:-3] + "webp", cv2.imread(p, -1), [cv2.IMWRITE_WEBP_QUALITY, 90])
P = {"ice": [513, 882], "lens": 31 / 36 * 2304}
def last(pat): m = re.findall(pat, LOG); return eval(m[-1]) if m else None
for k in ("desk", "desk_tall"):
    v = last(r"SCREEN %s (\[.*\])" % k)
    if v: P[k] = [list(p) for p in v]
v = re.findall(r"PATH strike ramp (\(.*?\)) panel (\(.*?\))", LOG)
if v: P["ramp"], P["panel"] = list(eval(v[-1][0])), list(eval(v[-1][1]))
w = last(r"WING orbit_fg (\[.*\])"); t = last(r"WING orbit_tall_fg (\[.*\])"); e = last(r"WING entry (\[.*\])")
mid = lambda q: [round((q[0][0] + q[3][0] + q[4][0]) / 3), round((q[0][1] + q[3][1] + q[4][1]) / 3)]
if w: P["wing"] = mid(w)
if t: P["wing_tall"] = mid(t)
if e: P["sensors"] = [[round(p[0]), round(p[1])] for p in e[1:]]
json.dump(P, open(O + "places.json", "w"), indent=1); print(done, len(glob.glob(O + "foam/*")), P)
