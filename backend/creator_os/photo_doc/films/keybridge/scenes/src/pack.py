"""Makes the renders small enough for the repository.    python pack.py FOLDER_WITH_THE_RENDERS FOLDER_WITH_THE_MODEL SCENES_FOLDER COLLAPSE.npz

Light goes into eight bits with even steps (`panel.pack`), the model's pictures into two short films."""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6]))
from creator_os.photo_doc.films.tricks.panel import pack  # noqa: E402

FROM, MODEL, TO, FALL = (Path(x) for x in sys.argv[1:5])
for f in sorted(FROM.glob("*.npy")):
    x, name = np.load(f).astype(np.float32), f.stem.replace("_", "-")
    if name == "cabin-in":
        cv2.imwrite(str(TO / "cabin-alpha.png"), np.clip(x[..., 3] * 255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    cv2.imwrite(str(TO / f"{name}.webp"), pack(x[..., :3]), [cv2.IMWRITE_WEBP_QUALITY, 97 if name.split("-")[-1] in ("night", "empty", "gone") else 90])
fall = np.load(FALL)
q, alive, bars = fall["q"], fall["alive"], fall["bars"]
snaps, falls = [], []
for j in np.flatnonzero(~alive[-1]):  # when each bar of the model breaks, and where: the film lets us hear it
    k = int(np.argmin(alive[:, j]))
    snaps.append([round(k / 30, 3), round(float(q[k, bars[j, :2], 0].mean()) / 403, 2)])
for j in range(int(fall["n"])):  # and when each joint reaches the water
    wet = np.flatnonzero(q[:, j, 1] < 3)
    if len(wet):
        falls.append([round(int(wet[0]) / 30, 3), round(float(q[wet[0], j, 0]) / 403, 2)])
(TO / "places.json").write_text(json.dumps({"phone": json.loads((FROM / "cabin_in.json").read_text()), "snaps": sorted(snaps), "splashes": sorted(falls)}))


def between(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The picture halfway from a to b, worked out from how everything moves. Good enough where only a ship glides."""
    g, h = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b))
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    y, x = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(np.float32)
    u, v = flow.calc(g, h, None), flow.calc(h, g, None)
    one, two = (cv2.remap(im, x - f[..., 0] / 2, y - f[..., 1] / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for im, f in ((a, u), (b, v)))
    return cv2.addWeighted(one, 0.5, two, 0.5, 0)


for name in ("small", "big", "tall-small", "tall-big"):
    have = {int(f.stem): f for f in (MODEL / f"model_{name}").glob("*.jpg")}
    if not have:
        continue
    last, kept = max(have), {}
    read = lambda i: kept.setdefault(i, cv2.imread(str(have[i])))  # noqa: B023, E731
    h, w = read(0).shape[:2]
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                            "-g", "15", str(TO / f"model-{name}.mp4")], stdin=subprocess.PIPE)
    for i in range(last + 1):
        out.stdin.write((read(i) if i in have else between(read(i - 1), read(i + 1))).tobytes())
        for old in [k for k in kept if k < i - 1]:
            del kept[old]
    out.stdin.close()
    out.wait()
print(sum(f.stat().st_size for f in TO.glob("*.*")) // 1000, "kB")
