"""Captured pictures to the film's photos folder: straightened out, cut, and saved once. Nothing in them is added or removed."""
import cv2, numpy as np, os, glob
WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")  # the captured pages and pictures, as they came
C, O = WORK + "cap/", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/photos/"
os.makedirs(O, exist_ok=True); Q = [cv2.IMWRITE_JPEG_QUALITY, 93]
def put(name, f): cv2.imwrite(O + name + ".jpg", f, Q); print(name, f.shape[1], f.shape[0], os.path.getsize(O + name + ".jpg") // 1024, "KB")
r = lambda n: cv2.imread(C + n)
def up(f, k=2.0):
    """Enlarged once, carefully, so that the film does not have to do it for every frame."""
    g = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); return cv2.addWeighted(g, 1.35, cv2.GaussianBlur(g, (0, 0), 2.2), -0.35, 0)
# the same place before and after: lined up with each other to a fraction of a pixel, or the blinking would jump
a, b, q = r("before.png"), r("after.png"), r("ratio.png")
g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32)[80:1000, 60:1040] for x in (a, b)]
(dx, dy), how = cv2.phaseCorrelate(g[0], g[1], cv2.createHanningWindow(g[0].shape[::-1], cv2.CV_32F)); print("before to after: shift", round(dx, 2), round(dy, 2), "match", round(how, 3))
b = cv2.warpAffine(b, np.float32([[1, 0, -dx], [0, 1, -dy]]), (1096, 1096), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
q = cv2.resize(q, (1096, 1096), interpolation=cv2.INTER_CUBIC)
put("before", up(a)); put("after", up(b)); put("ratio", up(q)); put("ejecta", up(r("ejecta.png"), 1.6)); put("region", up(r("region.png"), 1.75))
put("vikram", r("c2.jpg")); put("newlander", r("clean02.jpg")); put("rover", up(r("rover.png"), 1.6))
l, m = r("ohrc_l.jpg"), r("ohrc_r.jpg"); put("above", np.hstack([l, m])); put("abovenear", r("ohrc_zoom.jpg"))
put("landing", np.vstack([cv2.resize(r(f"land/{k:02d}.jpg"), (1200, 900), interpolation=cv2.INTER_AREA) for k in range(12)]))
put("answer", r("pib_descent.png")); put("notfound", r("nasa_not_found.png")); put("tip", r("lroc_search.png"))
import shutil; shutil.copy(O + "../../columbia/photos/launch.jpg", O + "columbia.jpg")
