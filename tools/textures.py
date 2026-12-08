#!/usr/bin/env python3
"""Writes the particle textures into textures/: a soft dot and a four-point spark.

Run `python3 tools/textures.py` after changing one; the PNGs are committed.
Needs Pillow.
"""

import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SIZE = 64


def write(name, alpha):
    img = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = (x + 0.5) / SIZE * 2 - 1, (y + 0.5) / SIZE * 2 - 1
            img.putpixel((x, y), (255, 255, 255, int(255 * max(0.0, min(1.0, alpha(dx, dy))))))
    (ROOT / "textures").mkdir(exist_ok=True)
    img.save(ROOT / "textures" / f"{name}.png")


def main():
    # A round dot, bright in the middle and soft at the edge.
    write("dot", lambda dx, dy: max(0.0, 1 - math.hypot(dx, dy)) ** 1.5)
    # A twinkle: two thin crossed rays and a small bright heart.
    write("spark", lambda dx, dy: max((1 - abs(dx)) ** 6 * max(0, 1 - abs(dy) * 8),
                                      (1 - abs(dy)) ** 6 * max(0, 1 - abs(dx) * 8),
                                      (1 - math.hypot(dx, dy) * 3) ** 2 if math.hypot(dx, dy) < 0.33 else 0))


if __name__ == "__main__":
    main()
