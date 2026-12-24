"""Make the renders small enough to keep with the film: light as 8-bit pictures (gamma 2.2, white = 4), cover as a mask. python pack.py joint|stills out"""
import cv2, glob, os, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for p in sorted(glob.glob(f"{src}/*.png")):
    n = os.path.basename(p)[:-4]; a = cv2.imread(p, -1)
    if src.endswith("joint"):
        k, l = n.split("_"); x = a[..., :3].astype("f4")/65535
        cv2.imwrite(f"{out}/{n}.jpg", (255*np.clip(x, 0, 1)**(1/2.2)+.5).astype("u1"), [cv2.IMWRITE_JPEG_QUALITY, 90])
        if l == "cool": cv2.imwrite(f"{out}/{k}_cover.png", (a[..., 3]/257).astype("u1"))
    elif n.endswith("_z"): cv2.imwrite(f"{out}/{n}.png", cv2.resize(((a if a.ndim == 2 else a[..., 0])/257).astype("u1"), (480, 270), interpolation=cv2.INTER_AREA))
    elif n.startswith("st_"): cv2.imwrite(f"{out}/{n}.webp", a, [cv2.IMWRITE_WEBP_QUALITY, 92])
    elif n == "mute" and os.path.exists(f"{src}/mute_off.png"):  # Blender's film washes a bright red light out to pink: give the lamp its colour back
        b = cv2.imread(f"{src}/mute_off.png")[..., :3].astype("f4"); f = a[..., :3].astype("f4") if a.dtype == np.uint8 else a[..., :3].astype("f4")/257
        lit = cv2.GaussianBlur(np.clip(((f-b).max(2)-60)/60, 0, 1), (0, 0), 1.2)[..., None]; f *= 1-lit*np.float32((.80, .74, .0))
        cv2.imwrite(f"{out}/{n}.jpg", np.clip(f, 0, 255).astype("u1"), [cv2.IMWRITE_JPEG_QUALITY, 93])
    else: cv2.imwrite(f"{out}/{n}.jpg", a[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 93])
