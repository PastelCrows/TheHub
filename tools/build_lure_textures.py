# -*- coding: utf-8 -*-
"""Generates the two 16x16 block textures for the Lure Beacon (item 68).

WHY A GENERATOR AND NOT TWO HAND-DRAWN FILES. Same reason as `build_pixel_icons.py`: the palette
is the design decision, and it is far easier to adjust a named colour here than to repaint pixels.
Re-run this and rebuild the mod to change the look.

PALETTE. The user's stated aesthetic - deep purple, warm gold, gothic/elegant. So the block reads
as a carved amethyst-and-gold fixture rather than a tech device: a dark purple stone body with
gold inlay, and a gold aperture on top where the lure "looks" upward.

The top face is the one a player sees most of the time (these sit on the ground in a farm), so it
carries the distinctive mark. The side is quieter, with just enough inlay to read as the same
object from eye level.

    python build_lure_textures.py
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "mod-src-lure", "res",
                   "assets", "hublure", "textures", "block")

# deep purple body, warm gold inlay
PURPLE_DARK = (34, 20, 48, 255)
PURPLE_MID = (58, 34, 82, 255)
PURPLE_LIT = (84, 52, 116, 255)
GOLD_DEEP = (122, 82, 24, 255)
GOLD_MID = (186, 134, 42, 255)
GOLD_BRIGHT = (242, 196, 92, 255)


def noise(x, y):
    """Deterministic stone mottling. A fixed hash, so the texture is reproducible."""
    h = (x * 73856093) ^ (y * 19349663)
    return (h >> 4) & 7


def body(x, y):
    n = noise(x, y)
    if n < 2:
        return PURPLE_DARK
    if n < 6:
        return PURPLE_MID
    return PURPLE_LIT


def side():
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = body(x, y)
    # a gold band near the top, broken so it does not look machined
    for x in range(16):
        if x % 5 != 3:
            px[x, 3] = GOLD_MID
            px[x, 4] = GOLD_DEEP
    # two short vertical inlays
    for y in range(6, 13):
        px[4, y] = GOLD_DEEP if y % 3 else GOLD_MID
        px[11, y] = GOLD_DEEP if y % 3 else GOLD_MID
    # darken the bottom row so stacked blocks still read as separate
    for x in range(16):
        px[x, 15] = PURPLE_DARK
    return img


def top():
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = body(x, y)
    # gold border
    for i in range(16):
        for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
            px[x, y] = GOLD_DEEP
    for i in range(1, 15):
        for (x, y) in ((i, 1), (i, 14), (1, i), (14, i)):
            px[x, y] = GOLD_MID
    # the aperture: a bright gold diamond, brightest at the centre
    cx = cy = 7.5
    for y in range(16):
        for x in range(16):
            d = abs(x - cx) + abs(y - cy)
            if d <= 2.0:
                px[x, y] = GOLD_BRIGHT
            elif d <= 3.5:
                px[x, y] = GOLD_MID
            elif d <= 4.5:
                px[x, y] = GOLD_DEEP
    # four dark notches so the diamond reads as set INTO the stone
    for (x, y) in ((7, 3), (8, 3), (7, 12), (8, 12), (3, 7), (3, 8), (12, 7), (12, 8)):
        px[x, y] = PURPLE_DARK
    return img


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for name, img in (("lure_beacon_side", side()), ("lure_beacon_top", top())):
        p = os.path.join(OUT, name + ".png")
        img.save(p)
        print("  %-22s %s  (%d bytes)" % (name + ".png", img.size, os.path.getsize(p)))
    print("\nwritten to %s" % OUT)
    print("Re-run `python tools/build_mod.py hublure` to pick these up.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
