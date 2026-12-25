"""Thumbnails: a real photograph in its natural colour, and two to four words that open a question.

films/<film>/thumbnail.py says which photograph, which part of it and which words; the tools are here. A film can have the words in
Hindi too. That picture goes with the Hindi title in Studio, so a viewer who reads the title in Hindi reads the picture in Hindi."""
from __future__ import annotations

import importlib
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

from .kit import FONTS, YEL

W, H = 1280, 720  # what YouTube asks for
FACES = {"en": "anton.ttf", "hi": "khand.ttf"}
Words = tuple[tuple[str, tuple[int, int], int], tuple[str, tuple[int, int], int]]  # two lines: the words, their left top corner, their size


def photo(film: str, name: str, x: float, y: float, width: float) -> np.ndarray:
    """The part of a film's photograph that begins at x, y and is this wide, all in the photograph's own pixels."""
    source = cv2.imread(str(Path(__file__).parent / "films" / film / "photos" / f"{name}.jpg"))
    k = W / width
    return cv2.warpAffine(source, np.float32([[k, 0, -x * k], [0, k, -y * k]]), (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


def grade(im: np.ndarray, colour: float = 0.85, contrast: float = 1.12, lift: float = 0.0, vignette: float = 0.28) -> np.ndarray:
    """Restrained: a little more contrast and clarity, slightly less colour, soft dark corners."""
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.addWeighted(cv2.createCLAHE(1.6, (6, 6)).apply(lab[..., 0]), 0.55, lab[..., 0], 0.45, 0)
    im = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    im = cv2.addWeighted(im, colour, cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 1 - colour, 0)
    im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 2.2), -0.5, 0)
    im = cv2.convertScaleAbs(im, alpha=contrast, beta=128 * (1 - contrast) + lift)
    yy, xx = np.mgrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    return np.clip(im * (1 - vignette * np.clip(xx**2 * 0.75 + yy**2 * 0.75 - 0.28, 0, 1)).astype(np.float32)[..., None], 0, 255).astype(np.uint8)


def shade(im: np.ndarray, side: str, amount: float, reach: float) -> np.ndarray:
    """Darken one side (l, r, t, b) softly, so that the words stand on something calm."""
    g = np.linspace(0, 1, W if side in "lr" else H, dtype=np.float32)
    m = 1 - amount * np.clip(1 - (g[::-1] if side in "rb" else g) / reach, 0, 1) ** 1.25
    return (im * (m[None, :, None] if side in "lr" else m[:, None, None])).astype(np.uint8)


def halves(left: np.ndarray, right: np.ndarray, top: int, bottom: int) -> np.ndarray:
    """Two pictures with a slanted white line between them, from `top` on the upper edge to `bottom` on the lower one."""
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array([(0, 0), (top, 0), (bottom, H), (0, H)])], 255, cv2.LINE_AA)
    im = np.where(m[..., None] > 127, left, right)
    cv2.line(im, (top, 0), (bottom, H), (255, 255, 255), 12, cv2.LINE_AA)
    return im


def loupe(im: np.ndarray, near: np.ndarray, x: int, y: int, r: int) -> np.ndarray:
    """A round window at x, y that shows the middle of a second, closer picture."""
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    a = (m / 255.0)[..., None]
    near = cv2.warpAffine(near, np.float32([[1, 0, x - W / 2], [0, 1, y - H / 2]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    im = (near * a + im * (1 - a)).astype(np.uint8)
    for w, colour in ((21, (12, 14, 18)), (13, (235, 240, 244))):
        cv2.circle(im, (x * 16, y * 16), r * 16, colour, w, cv2.LINE_AA, 4)
    return im


def font(language: str, size: int) -> ImageFont.FreeTypeFont:
    """Hindi letters change their shape next to each other, and only the raqm layout knows how."""
    if language == "hi" and not features.check("raqm"):
        raise RuntimeError("The Hindi letters need FriBiDi. On Linux: sudo apt install libfribidi0")
    return ImageFont.truetype(str(FONTS / FACES[language]), size, layout_engine=ImageFont.Layout.RAQM if language == "hi" else None)


def write(im: np.ndarray, text: Words, language: str = "en") -> np.ndarray:
    """The first line in white, the second in the channel's yellow, on a soft shadow that keeps the photograph visible."""
    for (line, at, size), colour in zip(text, ((255, 255, 255), YEL), strict=True):
        f, shadow = font(language, size), Image.new("L", (W, H), 0)
        ImageDraw.Draw(shadow).text(at, line, font=f, fill=255, stroke_width=max(3, size // 34))
        dark = 1 - 0.62 * np.clip(cv2.GaussianBlur(np.array(shadow), (0, 0), size / 9) / 255.0 * 1.5, 0, 1)
        pil = Image.fromarray((cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) * dark[..., None]).astype(np.uint8))
        d = ImageDraw.Draw(pil)
        d.text((at[0] + 3, at[1] + 4), line, font=f, fill=(0, 0, 0))
        d.text(at, line, font=f, fill=colour)
        im = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return im


def credit(im: np.ndarray, source: str) -> np.ndarray:
    """What the photograph is and whose, small, in the corner that YouTube leaves free."""
    pil, f = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)), ImageFont.truetype(str(FONTS / "barlow-condensed.ttf"), 19)
    d = ImageDraw.Draw(pil)
    d.text((15, H - 11), source, font=f, fill=(0, 0, 0), anchor="ls")
    d.text((14, H - 12), source, font=f, fill=(225, 225, 225), anchor="ls")
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def draw(film: str) -> dict[str, np.ndarray]:
    """The film's thumbnail in every language it has words for."""
    m = importlib.import_module(f"{__package__}.films.{film}.thumbnail")
    picture = m.picture()
    return {language: credit(write(picture, text, language), m.SOURCE) for language, text in m.WORDS.items()}


def make(film: str, folder: Path) -> list[Path]:
    """Write thumbnail.jpg and, for another language, thumbnail-hi.jpg into the film's folder."""
    done = []
    for language, im in draw(film).items():
        done.append(folder / ("thumbnail.jpg" if language == "en" else f"thumbnail-{language}.jpg"))
        cv2.imwrite(str(done[-1]), im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    return done
