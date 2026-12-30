"""What the film has to know of the two sand runs: scenes/runs.json.   python runs.py alone=RUN.npz bags=RUN.npz

Pictures and their step, when the water went over, the height of the top at the beginning, the lowest place of the top over time, and when each bag was thrown."""
import json
import sys
from pathlib import Path

import numpy as np

out = {}
for a in sys.argv[1:]:
    name, file = a.split("=")
    d = np.load(file)
    log = d["log"]                                      # time, lowest place, grains gone, bags, depth of the water over the top
    keep = slice(None, None, 6)
    thrown = [round(float(log[np.argmax(log[:, 3] >= n), 0]), 2) for n in range(1, int(log[-1, 3]) + 1)]
    out[name] = {"pictures": len(d["x"]), "every": round(float(d["every"]), 4), "over": round(float(d["over"]), 1), "crest": round(float(d["crest"]), 1),
                 "t": [round(float(v), 1) for v in log[keep, 0]], "low": [round(float(v), 1) for v in log[keep, 1]], "thrown": thrown}
    print(name, {k: (v if not isinstance(v, list) else len(v)) for k, v in out[name].items()})
FILE = Path(__file__).resolve().parents[1] / "runs.json"
FILE.write_text(json.dumps(out) + "\n")
