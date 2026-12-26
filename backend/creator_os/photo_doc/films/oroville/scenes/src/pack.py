"""Makes the rendered pictures small enough for the repository.    python pack.py FOLDER_OF_CUTS TABLE.png ..

A state becomes `hill05.webp` and, for its water, `hill05.png`: half as large, 16 bits, blue = what kind, green = how far across, red = how far down."""
import json
import sys
from pathlib import Path

import cv2

FROM, TABLE, TO = (Path(x) for x in sys.argv[1:4])
places = {}
for f in sorted(FROM.glob("*.json")):
    name = f.stem
    if not (FROM / f"{name}.png").exists():
        continue
    places[name] = json.loads(f.read_text())
    cv2.imwrite(str(TO / f"{name}.webp"), cv2.imread(str(FROM / f"{name}.png")), [cv2.IMWRITE_WEBP_QUALITY, 88])
    w = FROM / f"{name}-w.png"
    if w.exists() and name != "hilldry":
        q = cv2.imread(str(w), cv2.IMREAD_UNCHANGED)[1::2, 1::2, :3]  # every second pixel; an average would mix the water with nothing
        cv2.imwrite(str(TO / f"{name}.png"), q, [cv2.IMWRITE_PNG_COMPRESSION, 9])
(TO / "places.json").write_text(json.dumps(places, indent=1) + "\n")
if TABLE.exists():
    cv2.imwrite(str(TO / "table.jpg"), cv2.imread(str(TABLE)), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(len(places), "states", sum(x.stat().st_size for x in TO.glob("*.*")) // 1000, "kB")
