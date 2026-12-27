"""Has the screen changed? Cheap enough to ask several times a second."""

from __future__ import annotations

from PIL import Image

GRID = (160, 100)


def fingerprint(img: Image.Image) -> bytes:
    small = img.convert("L").resize(GRID, Image.Resampling.BOX)
    return small.crop((0, 4, *GRID)).tobytes()  # without the menu bar, where the clock ticks


def changed_cells(a: bytes, b: bytes) -> int:
    if len(a) != len(b):
        return max(len(a), len(b))
    return sum(abs(p - q) > 10 for p, q in zip(a, b, strict=True))


def settled(a: bytes, b: bytes) -> bool:
    return changed_cells(a, b) <= 4  # a blinking caret or a small spinner


def unchanged(a: bytes, b: bytes) -> bool:
    return changed_cells(a, b) == 0
