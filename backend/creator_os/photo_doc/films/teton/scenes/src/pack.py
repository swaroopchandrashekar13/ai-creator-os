"""Make the renders small enough to keep with the film, and write down where the gap and the shore are, so that the film can paint the
water in the right place. python -I pack.py renders out"""
import glob, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def project(x, z, eye, aim, lens, w, h, y=-1.5):
    e, a = np.array(eye, float), np.array(aim, float); f = (a - e) / np.linalg.norm(a - e); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    q = np.stack([x - e[0], np.full_like(x, y - e[1]), z - e[2]], 1); s = lens / 36 * w / (q @ f); return w / 2 + (q @ r) * s, h / 2 - (q @ u) * s
def gap(out, w=1440, h=810):
    import types; sys.modules["bpy"] = types.ModuleType("bpy"); b = types.ModuleType("base"); b.math = __import__("math"); sys.modules["base"] = b; import crack
    x = np.linspace(-9.2, 9.2, 4000); m, H = crack.mid(x), []; eye, aim = (0, -15.5, .55), (0, 0, -.10); px, pm = project(x, m, eye, aim, 38.5, w, h); col = np.arange(w)
    for s in range(crack.N + 1): t = project(x, m + crack.half(x, s), eye, aim, 38.5, w, h)[1]; H.append(np.interp(col, px, pm - t))
    so = project(np.array([crack.L, crack.Rr]), np.array([-.25, -.25]), eye, aim, 38.5, w, h)[0]; np.savez_compressed(out + "/gap.npz", mid=np.interp(col, px, pm).astype("f4"), half=np.array(H, "f4"), soil=so.astype("f4")); return crack
def whole(f, out):
    """In the first state the soil has no seam: the two halves it was made of still show as a hair line, so close it."""
    d = np.load(out + "/seep/gap.npz"); m = np.zeros(f.shape[:2], np.uint8); a, b = int(d["soil"][0]) + 16, int(d["soil"][1]) - 16
    for x in range(a, b): y = int(round(float(d["mid"][x]))); m[y - 5 : y + 6, x] = 255; f[y - 5 : y + 6, x, 3] = 255
    g = cv2.inpaint(f[..., :3], m, 6, cv2.INPAINT_TELEA); n = np.random.default_rng(1).normal(0, 7, f.shape[:2])[..., None]; k = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255; f[..., :3] = np.clip(g + k * cv2.GaussianBlur(n.astype("f4"), (0, 0), .9)[..., None], 0, 255).astype("u1"); return f
def main(src, out):
    os.makedirs(out + "/seep", exist_ok=True); crack = gap(out + "/seep")
    for p in sorted(glob.glob(src + "/crack/s*.png")): cv2.imwrite(f"{out}/seep/{os.path.basename(p)[:-4]}.webp", whole(cv2.resize(cv2.imread(p, -1), (1440, 810), interpolation=cv2.INTER_AREA), out) if p.endswith("s00.png") else cv2.resize(cv2.imread(p, -1), (1440, 810), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90])
    x = np.linspace(-9.8, 9.8, 400); k = np.clip((x + 6.9) / 3.6, 0, 1); k = k * k * (3 - 2 * k); z = -5.2 + 7.75 * k + .10 * crack.wob(x, 77, .8) * (.3 + .7 * (1 - k)) + .22 * crack.wob(x, 78, 1.9) * k * (1 - k) * 4; np.savez_compressed(out + "/shore.npz", x=x.astype("f4"), z=z.astype("f4"))
    for p in sorted(glob.glob(src + "/stills/*.png")):
        n = os.path.basename(p)[:-4]; a = cv2.imread(p, -1)
        if n.endswith("_z"): cv2.imwrite(f"{out}/{n}.png", cv2.resize(((a if a.ndim == 2 else a[..., 0]) / (257 if a.dtype == np.uint16 else 1)).clip(0, 255).astype("u1"), (480, 270), interpolation=cv2.INTER_AREA))
        elif n == "wells": cv2.imwrite(f"{out}/wells.webp", a, [cv2.IMWRITE_WEBP_QUALITY, 90])
        else: cv2.imwrite(f"{out}/{n}.jpg", a[:1340, :, :3] if n == "glasses_tall" else a[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 93])
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
