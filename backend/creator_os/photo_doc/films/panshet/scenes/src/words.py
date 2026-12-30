"""Where every printed word stands on the pages that the film quotes (tesseract finds them). Writes scenes/words.json: page, rows, words as [x0, y0, x1, y1, text].

The film cuts whole words out of the page and lays them out in short lines; the text here only helps to choose them and is never shown."""
import csv
import io
import json
import subprocess
from pathlib import Path

import cv2

FILM = Path(__file__).resolve().parents[2]
out = {}
for name in ("doc_radio_answer", "doc_army_speech", "doc_gazette_medal", "doc_book_b", "doc_book_c", "doc_second_dam", "doc_table_dead", "doc_radio_question"):
    im = cv2.imread(str(FILM / "photos" / f"{name}.jpg"))
    k = 3 if im.shape[1] < 1000 else 2
    cv2.imwrite("/tmp/words.png", cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC))
    t = subprocess.run(["tesseract", "/tmp/words.png", "-", "--psm", "6", "tsv"], capture_output=True, text=True, check=True).stdout
    rows = {}
    for r in csv.DictReader(io.StringIO(t), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["level"] == "5" and r["text"].strip():
            x, y, w, h = (int(r[q]) / k for q in ("left", "top", "width", "height"))
            rows.setdefault((int(r["block_num"]), int(r["par_num"]), int(r["line_num"])), []).append([round(x, 1), round(y, 1), round(x + w, 1), round(y + h, 1), r["text"]])
    out[name] = [rows[q] for q in sorted(rows)]
(FILM / "scenes" / "words.json").write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
for n, rows in out.items():
    print("==", n)
    for i, r in enumerate(rows):
        print(i, " ".join(f"{j}:{q[4]}" for j, q in enumerate(r)))
