"""Finished renders into the film's folder: eight bits a colour, and one list of where the dials and lamps are in each picture.

python pack.py FOLDER      (from backend/, with PYTHONPATH). FOLDER holds VIEW_PASS.npy and marks_VIEW.json as cockpit.py and rounds.py
write them. What has no final yet is taken from FOLDER/../draft, so the film can be cut while Blender still works."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from creator_os.photo_doc.films.tricks.panel import pack

OUT = Path(__file__).resolve().parents[1]
NAMES = {"wide": "gear", "walt": "altitude", "wlamp": "bulb", "2w": "radio", "3w": "valve", "3wd": "pressed", "4w": "engines", "4wc": "small", "5w": "stall", "6w": "score",
         "tall": "geartall", "talt": "altitudetall", "tlamp": "bulbtall", "2t": "radiotall", "3t": "valvetall", "3td": "pressedtall", "4t": "enginestall", "4tc": "smalltall",
         "5t": "stalltall", "6t": "scoretall"}


def main(folder: Path) -> None:
    done = OUT / "places.json"
    places, said = json.loads(done.read_text()) if done.exists() else {}, []
    for view, name in NAMES.items():
        final, draft = sorted(folder.glob(f"{view}_*.npy")), sorted((folder.parent / "draft").glob(f"{view}_*.npy"))
        for f in {p.name: p for p in (*draft, *final)}.values():
            which = f.stem.split("_", 1)[1]
            target = OUT / f"{name}{'' if which == 'base' else '-' + which}.webp"
            if not target.exists() or target.stat().st_mtime < f.stat().st_mtime or (f in final and cv2.imread(str(target)).shape[1] < 1000):
                x = np.load(f).astype(np.float32)
                cv2.imwrite(str(target), pack(x), [cv2.IMWRITE_WEBP_QUALITY, 95])
                said.append(f"{target.stem} {x.shape[1]}{'' if f in final else ' (draft)'}")
        marks = folder / f"marks_{view}.json"
        if marks.exists():
            places[name] = {k: v if k == "size" else [[round(x, 1), round(y, 1)] for x, y in v] for k, v in json.loads(marks.read_text()).items()}
    done.write_text(json.dumps(places, indent=1), encoding="utf-8")
    print(", ".join(said) or "nothing new")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
