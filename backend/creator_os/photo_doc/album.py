"""The photographs of one film under a camera that can go anywhere on them.

    album = Album(HERE)                       every picture in the film's `photos/` and `scenes/`, by name
    f = album.photo("ship", 900, 500, 1600)   1600 pixels of it fill the frame, around (900, 500)
    x, y = album.on("ship", (900, 500, 1600), 1210, 330)   where a point of the photograph is on the screen

Old photographs come from many scans, brown, blue and grey. Those named in `silver` all get the same slightly warm grey, so that a film
looks like one film. Nothing else in them is changed."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from . import kit

Camera = tuple[float, float, float]  # the middle, and how many pixels of the picture fill the frame


class Album:
    def __init__(self, home: Path, silver: tuple[str, ...] = (), con: float = 1.0) -> None:
        self.home, self.silver, self.con = home, silver, con
        self._kept: dict[str, list[np.ndarray]] = {}

    def levels(self, name: str) -> list[np.ndarray]:
        """A picture in halves, quarters and so on, so that a wide view of a large one doesn't flicker."""
        if name not in self._kept:
            im = cv2.imread(str(next(x for x in sorted(self.home.glob(f"*/{name}.*")) if x.suffix in (".jpg", ".webp", ".png"))))
            if name in self.silver:
                g = cv2.convertScaleAbs(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), alpha=self.con, beta=128 * (1 - self.con)).astype(np.float32)
                im = np.clip(g[..., None] * np.float32([0.945, 0.985, 1.0]), 0, 255).astype(np.uint8)
            out = [im]
            while out[-1].shape[1] > 900:
                out.append(cv2.pyrDown(out[-1]))
            if len(self._kept) > 7:
                self._kept.pop(next(iter(self._kept)))
            self._kept[name] = out
        return self._kept[name]

    def held(self, name: str, cx: float, cy: float, wide: float) -> Camera:
        """The camera stops at the edges of the picture."""
        h, w = self.levels(name)[0].shape[:2]
        wide = min(wide, w, h * kit.W / kit.H)
        high = wide * kit.H / kit.W
        return min(max(cx, wide / 2), w - wide / 2), min(max(cy, high / 2), h - high / 2), wide

    def view(self, name: str, cx: float, cy: float, wide: float, edge: int = cv2.BORDER_REPLICATE) -> np.ndarray:
        """`wide` pixels of the picture fill the frame, around (cx, cy), wherever that is."""
        levels, j = self.levels(name), 0
        while j + 1 < len(levels) and wide / 2**j / kit.W > 1.6:
            j += 1
        k = kit.W / wide * 2**j
        m = np.float32([[k, 0, kit.W / 2 - k * cx / 2**j], [0, k, kit.H / 2 - k * cy / 2**j]])
        return cv2.warpAffine(levels[j], m, (kit.W, kit.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=edge)

    def photo(self, name: str, cx: float, cy: float, wide: float) -> np.ndarray:
        return self.view(name, *self.held(name, cx, cy, wide))

    def on(self, name: str, cam: Camera, x: float, y: float) -> tuple[float, float]:
        """Where a point of the photograph is on the screen."""
        cx, cy, wide = self.held(name, *cam)
        return (x - cx) * kit.W / wide + kit.W / 2, (y - cy) * kit.W / wide + kit.H / 2


def drift(T: float, a: float, b: float, one: Camera, two: Camera) -> Camera:
    """The camera from one place to another over the whole shot, evenly."""
    k = min(max((T - a) / max(0.1, b - a), 0.0), 1.0)
    return one[0] + (two[0] - one[0]) * k, one[1] + (two[1] - one[1]) * k, one[2] * (two[2] / one[2]) ** k
