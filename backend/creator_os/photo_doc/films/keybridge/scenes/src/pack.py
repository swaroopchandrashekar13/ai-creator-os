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
    cv2.imwrite(str(TO / f"{name}.webp"), pack(x[..., :3]), [cv2.IMWRITE_WEBP_QUALITY, 88 if name.endswith("night") else 82])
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
for name in ("small", "big", "tall-small", "tall-big"):
    if (MODEL / f"model_{name}").exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(MODEL / f"model_{name}" / "%04d.jpg"), "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-g", "15", str(TO / f"model-{name}.mp4")], check=True)
print(sum(f.stat().st_size for f in TO.glob("*.*")) // 1000, "kB")
