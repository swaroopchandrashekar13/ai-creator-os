"""Finished renders into the film's folder: python pack.py FOLDER   (from backend/, with PYTHONPATH)

FOLDER holds VIEW_PASS.npy as field.py, joint.py and table.py write them. What has no final yet is taken from FOLDER/../draft. The haze of the
morning is worked in here, because it only depends on how far away a thing is; the flame stays apart, because it moves."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from creator_os.photo_doc.films.tricks.panel import bloom, pack, tone

OUT = Path(__file__).resolve().parents[1]
HAZE = np.float32([0.36, 0.29, 0.30])


def main(folder: Path) -> None:
    said = []

    def load(name: str) -> np.ndarray:
        f = folder / f"{name}.npy"
        if not f.exists():
            f = folder.parent / "draft" / f"{name}.npy"
            said.append(f"{name} (draft)")
        return np.load(f).astype(np.float32)

    def save(name: str, x: np.ndarray) -> None:
        cv2.imwrite(str(OUT / f"{name}.webp"), pack(x), [cv2.IMWRITE_WEBP_QUALITY, 95])

    def picture(name: str, x: np.ndarray, ev: float) -> None:
        cv2.imwrite(str(OUT / f"{name}.jpg"), tone(x + bloom(x), ev), [cv2.IMWRITE_JPEG_QUALITY, 94])

    for view, name in (("wide", "field"), ("tall", "fieldtall")):
        base, flame, m = load(f"{view}_base"), load(f"{view}_burner"), load(f"{view}_mist")[..., :1] * 0.80
        base, flame = base * (1 - m) + HAZE * m, flame * (1 - m)
        save(name, base)
        save(f"{name}-burner", flame)
        if view == "wide":
            picture("fieldprint", base + 0.62 * flame, 0.55)
    save("up", load("up_base"))
    save("up-burner", load("up_burner"))
    gas = load("jwide_gas")
    for which, name in (("base", "joint"), ("burnt", "burnt")):
        x = load(f"jwide_{which}")
        save(name, x)
        save(f"{name}-gas", gas)
        if which == "burnt":
            picture("jointprint", x + 0.22 * gas, 0.75)
    picture("table", load("table_base"), 1.0)
    marks = next(p for p in (folder / "jwide_marks.json", folder.parent / "draft" / "jwide_marks.json") if p.exists())
    d = json.loads(marks.read_text())
    (OUT / "places.json").write_text(json.dumps({k: [round(v[0] / d["size"][0], 5), round(v[1] / d["size"][1], 5)] for k, v in d.items() if k != "size"}, indent=1), encoding="utf-8")
    print(", ".join(said) or "all final")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
