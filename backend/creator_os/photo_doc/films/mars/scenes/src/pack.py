"""Rendered pictures to the film's folder: cut-outs to webp with transparency, and where things are in them (places.json).
Finals where they exist, previews where they don't (python pack.py)."""
import glob
import json
import os

import cv2
import numpy as np

WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
SIZE = dict(hero=(1900, 1600), brake=(1800, 1300), near=(1920, 1080))
os.makedirs(O + "door", exist_ok=True)
said = []
for n, size in SIZE.items():
    f = WORK + f"final/{n}.png"
    ok = os.path.exists(f)
    a = cv2.imread(f if ok else WORK + f"t_{n}.png", -1)
    cv2.imwrite(O + n + ".webp", a if ok else cv2.resize(a, size, interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_WEBP_QUALITY, 92])
    said.append(n + ("" if ok else " (preview)"))
done = {int(os.path.basename(p)[:2]): p for p in glob.glob(WORK + "final/door/*.png")}
rough = {int(os.path.basename(p)[:2]): p for p in glob.glob(WORK + "t_door/*.png")}
for k in range(13):
    a = cv2.imread(done.get(k) or rough[min(rough, key=lambda j: abs(j - k))], -1)
    cv2.imwrite(O + f"door/{k:02d}.webp", a if k in done else cv2.resize(a, (1150, 1150), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_WEBP_QUALITY, 90])
P = json.load(open(WORK + "places.json"))
q = sorted(int(k) for k in P["door"])
if len(q) < 13:  # previews: the places between the few states that were drawn
    old = P["door"]
    P["door"] = {str(k): {n: np.array([np.interp(k, q, [old[str(j)][n][u][v] for j in q]) for u in (0, 1) for v in (0, 1)]).reshape(2, 2).tolist() for n in old["0"]} for k in range(13)}
json.dump(P, open(O + "places.json", "w"), indent=1)
print(said, f"door {len(done)}/13")
