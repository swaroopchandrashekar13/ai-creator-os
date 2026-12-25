"""Rendered pictures to the film's folder: cut-outs to webp with transparency, the table to jpg, and where things are in them (places.json).
Finals where they exist, previews where they don't (python pack.py)."""
import cv2, json, re, glob, os, numpy as np
WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")  # where the large files are: models, captured pages, renders
R, O = WORK, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
SIZE = dict(cruise=(1700, 1250), rush=(1000, 1000), below=(1920, 1080), laptops=(2208, 1242)); os.makedirs(O + "turn", exist_ok=True); said = []
def best(n):
    f = R + "final/" + n + ".png"; ok = os.path.exists(f); return cv2.imread(f if ok else R + "t_" + n + ".png", -1), ok
for n in ("cruise", "rush", "below"):
    a, ok = best(n); a = a if ok else cv2.resize(a, SIZE[n], interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + n + ".webp", a, [cv2.IMWRITE_WEBP_QUALITY, 92]); said.append(n + ("" if ok else " (preview)"))
a, ok = best("laptops"); a = a[..., :3] if ok else cv2.resize(a[..., :3], SIZE["laptops"], interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + "laptops.jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 93]); said.append("laptops" + ("" if ok else " (preview)"))
have = {int(os.path.basename(p)[:2]): p for p in glob.glob(R + "final/turn/*.png")}; rough = {int(os.path.basename(p)[:2]): p for p in glob.glob(R + "t_turn/*.png")}
for k in range(27):
    src = have.get(k) or rough[min(rough, key=lambda j: abs(j - k))]; a = cv2.imread(src, -1)
    if k not in have: a = cv2.resize(a, (820, 820), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(O + f"turn/{k:02d}.webp", a, [cv2.IMWRITE_WEBP_QUALITY, 90])
said.append(f"turn {len(have)}/27")
P = json.load(open(R + "places.json"))
if len(P["turn"]) < 27:  # previews: the places between the few states that were drawn
    q = sorted(int(k) for k in P["turn"]); P["turn"] = {str(k): (lambda a, b, r: (np.array(P["turn"][str(a)]) * (1 - r) + np.array(P["turn"][str(b)]) * r).tolist())(*(lambda a: (a, min(q[-1], a + 6), (k - a) / 6 if a < q[-1] else 0))(max(j for j in q if j <= k))) for k in range(27)}
log = "".join(open(f).read() for f in glob.glob(R + "queue*.log")); w = re.findall(r"SCREEN wide (\d) (\[.*\])", log)
s = {k: eval(v) for k, v in w[-2:]} if w else {"0": [(59.8, 114.1), (305.2, 106.1), (311.6, 254.3), (68.2, 267.1)], "1": [(435.1, 106.7), (682.6, 117.0), (672.2, 271.6), (427.0, 255.1)]}
z = 1 if w else 3; P["left"], P["right"] = ([[x * z, y * z] for x, y in s[k]] for k in "01")
json.dump(P, open(O + "places.json", "w"), indent=1); print(said)
