"""Recolor the original logo to the site palette and export web assets.

    python3 design/recolor_logo.py

Input:  design/logo-original.png  (pink #FC026D / black / white)
Output: src/images/logo.png       full logo with "AI Web Dev" text, transparent background
        src/images/logo-mark.webp robot and window only (no text), for the homepage hero
        (the favicon and nav icons come from design/make_icons.py)

Each pixel is treated as a blend of the three source colors (white, black, pink)
and rebuilt from the same blend of the new colors, so anti-aliased edges stay smooth.
The white background connected to the image edge becomes transparent.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "logo-original.png"
OUT = ROOT / "src" / "images"

# Source colors -> site palette (frontend/styles/index.css)
OLD = np.array([[255, 255, 255], [0, 0, 0], [252, 2, 109]], dtype=float)  # white, black, pink
NEW = np.array([[255, 255, 255], [30, 27, 38], [204, 52, 45]], dtype=float)  # white, --ink, --ruby



def unmix(rgb):
    """Barycentric weights of each pixel over the 3 source colors (sum to 1, clipped >= 0)."""
    # Solve [W K P] * w = rgb with sum(w) = 1 via least squares on an augmented system.
    A = np.vstack([OLD.T, np.ones(3)])  # 4x3
    flat = rgb.reshape(-1, 3)
    b = np.hstack([flat, np.ones((flat.shape[0], 1))]).T  # 4xN
    w, *_ = np.linalg.lstsq(A, b, rcond=None)
    w = np.clip(w.T, 0, None)
    w /= w.sum(axis=1, keepdims=True)
    return w.reshape(rgb.shape[0], rgb.shape[1], 3)


def background_mask(rgb):
    """Near-white pixels connected to the image border (the outer background)."""
    near_white = Image.fromarray(((rgb.min(axis=2) > 235) * 255).astype(np.uint8))
    filled = near_white.copy()
    from PIL import ImageDraw

    # Flood from the border with a sentinel value, then keep only sentinel pixels.
    w, h = filled.size
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if filled.getpixel((x, y)) == 255:
            ImageDraw.floodfill(filled, (x, y), 128)
    return np.array(filled) == 128


# ── Head replacement ────────────────────────────────────────────────
# The original illustration's head is redrawn with the exact shapes of the
# medium "robot head" icon (64-unit grid, same as design/icons/head.svg),
# so the full logo, the nav icon and the favicon all share one robot.
# Units below are that 64-unit grid; HEAD_SCALE maps them onto the
# original 1254px artwork, centred where the old head was.
HEAD_SCALE = 7.6  # px per unit -> head body ~365px wide, like the original
HEAD_CX = 630  # original x of the head's centre line (antenna)
HEAD_Y0 = 91  # original y of unit 0
WINDOW_TOP = 505  # the window's top outline starts here; the head tucks behind it
SS = 4  # supersampling factor for smooth edges

INK = (30, 27, 38, 255)
RUBY = (204, 52, 45, 255)
WHITE = (255, 255, 255, 255)


def draw_head(region):
    """Draw the medium head on a transparent layer covering `region` (x0, y0, x1, y1)."""
    from PIL import ImageDraw

    x0, y0, x1, y1 = region
    layer = Image.new("RGBA", ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def pt(u, v):
        return ((HEAD_CX + (u - 32) * HEAD_SCALE - x0) * SS, (HEAD_Y0 + v * HEAD_SCALE - y0) * SS)

    def box(u0, v0, u1, v1):
        return (*pt(u0, v0), *pt(u1, v1))

    def r(units):
        return units * HEAD_SCALE * SS

    # Antenna: stick, then ball (ink ring, ruby centre)
    d.rectangle(box(30, 9, 34, 18), fill=INK)
    d.ellipse(box(32 - 6.25, 7 - 6.25, 32 + 6.25, 7 + 6.25), fill=INK)
    d.ellipse(box(32 - 3.75, 7 - 3.75, 32 + 3.75, 7 + 3.75), fill=RUBY)
    # Ear pieces (behind the head)
    d.rounded_rectangle(box(4, 30, 12, 44), radius=r(4), fill=INK)
    d.rounded_rectangle(box(52, 30, 60, 44), radius=r(4), fill=INK)
    # Head: white with a 4-unit ink outline
    d.rounded_rectangle(box(8, 15, 56, 60), radius=r(17), fill=WHITE, outline=INK, width=round(r(4)))
    # Visor
    d.rounded_rectangle(box(15, 23, 49, 52), radius=r(11), fill=INK)
    # Eyes: white arches (radius 3.5, stroke 4) with short legs and round ends
    for cx in (25, 39):
        d.arc(box(cx - 5.5, 38 - 5.5, cx + 5.5, 38 + 5.5), start=180, end=360, fill=WHITE, width=round(r(4)))
        for lx in (cx - 3.5, cx + 3.5):
            d.rectangle(box(lx - 2, 38, lx + 2, 40), fill=WHITE)
            d.ellipse(box(lx - 2, 40 - 2, lx + 2, 40 + 2), fill=WHITE)

    return layer.resize((x1 - x0, y1 - y0), Image.LANCZOS)


def replace_head(rgba):
    """Erase the illustration's head and draw the medium head behind the window and hands."""
    h, w = rgba.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]

    # Keep: the window, the gripping fist, and the peace-sign hand (they sit in front of the head).
    window = ys >= WINDOW_TOP
    fist = (xs < 456) & (ys >= 452)
    peace = ((ys < 415) & (xs >= 852)) | ((ys >= 415) & (xs >= 826))
    keep = window | fist | peace

    # Erase the old head, antenna, ears and shoulders.
    head_zone = (xs >= 395) & (xs <= 870) & (ys >= 80) & (ys < WINDOW_TOP)
    base = rgba.copy()
    base[head_zone & ~keep, 3] = 0

    # New head, clipped so it disappears behind the window's top edge.
    region = (380, 60, 880, WINDOW_TOP)
    head = np.zeros_like(rgba)
    head[region[1]:region[3], region[0]:region[2]] = np.array(draw_head(region))

    # Head under the kept artwork: composite base over head.
    out = Image.alpha_composite(Image.fromarray(head, "RGBA"), Image.fromarray(base, "RGBA"))
    return np.array(out)


def main():
    rgb = np.array(Image.open(SRC).convert("RGB"), dtype=float)
    weights = unmix(rgb)
    bg = background_mask(rgb)

    # Edge band: pixels near the background get alpha from how "un-white" they are.
    bg_img = Image.fromarray((bg * 255).astype(np.uint8))
    near_bg = np.array(bg_img.filter(ImageFilter.MaxFilter(7))) > 0

    ink = weights[..., 1:2]
    pink = weights[..., 2:3]
    color = weights @ NEW  # recolored, opaque

    # In the edge band, drop the white component into transparency instead.
    edge = near_bg & ~bg
    non_white = (ink + pink)[..., 0]
    edge_color = (ink * NEW[1] + pink * NEW[2]) / np.maximum(ink + pink, 1e-6)

    alpha = np.ones(rgb.shape[:2])
    alpha[bg] = 0
    alpha[edge] = non_white[edge]
    color[edge] = edge_color[edge]

    rgba = np.dstack([color, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    rgba = replace_head(rgba)
    full = Image.fromarray(rgba, "RGBA")
    full = full.crop(full.getbbox())

    OUT.mkdir(parents=True, exist_ok=True)
    full.thumbnail((800, 800), Image.LANCZOS)
    full.save(OUT / "logo.png", optimize=True)
    print("wrote logo.png")

    # Mark only: everything above the transparent gap that separates the art from the text.
    full_rgba = Image.fromarray(rgba, "RGBA")
    full_rgba = full_rgba.crop(full_rgba.getbbox())
    a = np.array(full_rgba)[..., 3]
    empty = ~(a > 10).any(axis=1)
    first_ink = int(np.argmin(empty))
    gap = first_ink + int(np.argmax(empty[first_ink:]))  # first transparent row below the art
    mark = full_rgba.crop((0, 0, full_rgba.width, gap))
    mark = mark.crop(mark.getbbox())
    mark.thumbnail((800, 800), Image.LANCZOS)
    # WebP at q90 looks the same as PNG for this flat art at about a sixth of the size.
    mark.save(OUT / "logo-mark.webp", "WEBP", quality=90, alpha_quality=100, method=6)
    print(f"wrote logo-mark.webp {mark.size}")


if __name__ == "__main__":
    main()
