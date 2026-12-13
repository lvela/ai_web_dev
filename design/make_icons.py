"""Generate the favicon set from the robot head designs.

    python3 design/make_icons.py

Output:
  src/favicon.ico                  16 (hand-drawn) + 32 + 48, for browsers that ask for /favicon.ico
  src/images/favicon-16.png        hand-drawn on the pixel grid, used by browser tabs on standard screens
  src/images/favicon-32.png        drawn from the vector shapes, used on high-res screens
  src/images/apple-touch-icon.png  180px, full-bleed square (iOS rounds the corners itself)
  src/images/robot-head.svg        nav/footer icon (copied from design/icons/head.svg)

The favicons are the bare head with no background (design/icons/head-favicon.svg);
the home-screen icon keeps the red tile (design/icons/head-tile.svg). Both use a 64-unit grid.
"""

import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "design" / "icons"
OUT = ROOT / "src" / "images"
SS = 8  # supersampling for smooth vector edges

INK = (30, 27, 38, 255)
RUBY = (204, 52, 45, 255)
WHITE = (255, 255, 255, 255)

# 16x16, drawn pixel by pixel: W = white head, K = ink outline and visor, . = transparent.
# No background tile, so the head fills the square; the ink outline keeps it visible on light tabs.
# Each eye is a 5-pixel arch, the smallest shape that still reads as the logo's smile.
PIXELS_16 = """\
................
..KKKKKKKKKKKK..
.KWWWWWWWWWWWWK.
KWWWWWWWWWWWWWWK
KWWKKKKKKKKKKWWK
KWKKKKKKKKKKKKWK
KWKKKKKKKKKKKKWK
KWKKKWKKKKWKKKWK
KWKKWKWKKWKWKKWK
KWKKWKWKKWKWKKWK
KWKKKKKKKKKKKKWK
KWWKKKKKKKKKKWWK
KWWWWWWWWWWWWWWK
.KWWWWWWWWWWWWK.
..KKKKKKKKKKKK..
................"""


def pixel_icon():
    rows = PIXELS_16.splitlines()
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    palette = {".": (0, 0, 0, 0), "W": WHITE, "K": INK}
    im = Image.new("RGBA", (16, 16))
    im.putdata([palette[c] for row in rows for c in row])
    return im


def tile_icon(size, rounded=True):
    """Head on a red tile, same shapes as design/icons/head-tile.svg (home-screen icon)."""
    k = size * SS / 64
    im = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(u0, v0, u1, v1):
        return (u0 * k, v0 * k, u1 * k, v1 * k)

    if rounded:
        d.rounded_rectangle(box(0, 0, 64, 64), radius=14 * k, fill=RUBY)
    else:
        d.rectangle(box(0, 0, 64, 64), fill=RUBY)
    d.rounded_rectangle(box(7, 10, 57, 54), radius=16.5 * k, fill=WHITE, outline=INK, width=round(3 * k))
    d.rounded_rectangle(box(14, 19, 50, 45), radius=10 * k, fill=INK)
    for cx in (24, 40):  # eyes: arch radius 4, stroke 4, short legs with round ends
        d.arc(box(cx - 6, 33 - 6, cx + 6, 33 + 6), start=180, end=360, fill=WHITE, width=round(4 * k))
        for lx in (cx - 4, cx + 4):
            d.rectangle(box(lx - 2, 33, lx + 2, 35), fill=WHITE)
            d.ellipse(box(lx - 2, 35 - 2, lx + 2, 35 + 2), fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def favicon_icon(size):
    """Bare head on a transparent background, same shapes as design/icons/head-favicon.svg."""
    k = size * SS / 64
    im = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(u0, v0, u1, v1):
        return (u0 * k, v0 * k, u1 * k, v1 * k)

    d.rounded_rectangle(box(1.25, 5.25, 62.75, 58.75), radius=19.75 * k, fill=WHITE, outline=INK, width=round(3.5 * k))
    d.rounded_rectangle(box(10, 16, 54, 48), radius=12 * k, fill=INK)
    for cx in (22, 42):  # eyes: arch radius 5, stroke 5, short legs with round ends
        d.arc(box(cx - 7.5, 34 - 7.5, cx + 7.5, 34 + 7.5), start=180, end=360, fill=WHITE, width=round(5 * k))
        for lx in (cx - 5, cx + 5):
            d.rectangle(box(lx - 2.5, 34, lx + 2.5, 36), fill=WHITE)
            d.ellipse(box(lx - 2.5, 36 - 2.5, lx + 2.5, 36 + 2.5), fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    px16 = pixel_icon()
    v32 = favicon_icon(32)
    v48 = favicon_icon(48)

    px16.save(OUT / "favicon-16.png")
    v32.save(OUT / "favicon-32.png")
    tile_icon(180, rounded=False).save(OUT / "apple-touch-icon.png")
    # Save from the largest frame; Pillow uses the appended images for the matching sizes.
    v48.save(ROOT / "src" / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[v32, px16])
    shutil.copy(ICONS / "head.svg", OUT / "robot-head.svg")
    print("wrote favicon.ico, favicon-16.png, favicon-32.png, apple-touch-icon.png, robot-head.svg")


if __name__ == "__main__":
    main()
