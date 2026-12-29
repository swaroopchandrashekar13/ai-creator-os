"""Puts what was computed into the film's folder, small.    python pack.py WORK    (WORK holds run/, solid/, slots/, swing/, paper/, drive/)"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

WORK, OUT = Path(sys.argv[1]), Path(__file__).resolve().parents[1]
FF = ["ffmpeg", "-v", "error", "-y"]
X = ["-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
for d in ("solid", "slots", "swing", "paper"):
    if (WORK / d).exists():
        (OUT / d).mkdir(exist_ok=True)
        for f in sorted((WORK / d).glob("*.png")):
            cv2.imwrite(str(OUT / d / f"{f.stem}.webp"), cv2.imread(str(f), cv2.IMREAD_UNCHANGED), [cv2.IMWRITE_WEBP_QUALITY, 88])
made = {}
for f in sorted((WORK / "run").glob("*.npz")):
    q = np.load(f)
    log = q["log"]
    t, turn = log[:, 0], log[:, 2]
    # the turning moment without its slow part: its peaks are the pushes
    k = np.ones(45) / 45
    y = turn - np.convolve(turn, k, "same")
    y = np.convolve(y, np.hanning(13) / np.hanning(13).sum(), "same")
    peaks = [i for i in range(8, len(y) - 8) if y[i] == y[i - 8 : i + 9].max() and y[i] > 0.4 * y.std()]
    made[f.stem] = {"before": 3.0, "angle": [round(float(a), 3) for a in log[:, 1]], "pushes": [round(float(t[i]), 3) for i in peaks]}
    for v in ("wide", "tall"):
        subprocess.run([*FF, "-i", str(WORK / "run" / f"{f.stem}-{v}.mp4"), "-vf", "scale=1280:-2" if v == "wide" else "scale=810:-2", *X, "-crf", "25", "-tune", "grain", str(OUT / f"{f.stem}-{v}.mp4")], check=True)
if made:
    (OUT / "tunnel.json").write_text(json.dumps(made))
for d in ("drive", "drive-tall"):
    if (WORK / d).exists():
        subprocess.run([*FF, "-framerate", "30", "-i", str(WORK / d / "%04d.png"), *X, "-crf", "17", str(OUT / f"{d}.mp4")], check=True)
