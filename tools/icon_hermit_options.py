# -*- coding: utf-8 -*-
"""Four candidate subjects for the Knock-off HermitCraft icon.

The lamp post was agreed early and has stopped feeling right. These reuse the real generator -
same tile, same grain, same shading, AO, outline and anti-aliasing - so what is on the sheet is
exactly what would be installed, not a sketch of it.

    python icon_hermit_options.py        # writes tools/_pixel/_hermit_options.png
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PIL import Image, ImageChops                      # noqa: E402
import build_pixel_icons as B                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_pixel")


def opt_crab():
    """A hermit crab. HermitCraft is named after hermits, and this is the only candidate that
    is specific to the series rather than to Minecraft generally - every other option here
    would suit half the packs in the set. Also the only non-cube silhouette in the running."""
    c = B.C()
    shell = B.P("bricks")
    claw = ["#A83C28", "#C44A30", "#DC5E3C", "#EC7E52"]
    # Shell FIRST, crab on top. Drawing the crab first and the shell over it hid every part
    # that makes it a crab - claws, legs and eyes all vanished and it read as a bare snail
    # shell. A hermit crab is the animal in FRONT and the shell behind it.
    cx, cy, r0 = 42, 27, 17
    for i in range(7):
        rr = r0 * (0.80 ** i)
        ox, oy = cx + (r0 - rr) * 0.52, cy - (r0 - rr) * 0.30
        ramp = shell if i % 2 == 0 else [B.dark(z, .22) for z in shell]
        c.mat(lambda col, ox=ox, oy=oy, rr=rr: c.disc(ox, oy, rr, col), ramp, seed=20 + i)
    c.mat(lambda col: [c.rect(x, 50, x + 4, 60, col) for x in (30, 36, 42)], claw, seed=2)
    c.mat(lambda col: c.disc(26, 46, 9, col), claw, seed=5)                  # body
    for px_, py_, r in ((10, 42, 7), (17, 55, 5)):                           # two pincers
        c.mat(lambda col, px_=px_, py_=py_, r=r: c.disc(px_, py_, r, col), claw, seed=3)
        # the V notch is what makes a blob read as a claw rather than a dot
        c.d.polygon([(px_ - r - 2, py_ - r), (px_ + 1, py_ - 1),
                     (px_ - r - 2, py_ + 2)], fill=(0, 0, 0, 0))
    c.mat(lambda col: [c.rect(x, 30, x + 3, 40, col) for x in (16, 23)], claw, seed=4)
    for x in (16, 23):                                                        # eyes on stalks
        c.rect(x - 1, 26, x + 4, 31, "#F2EEE8")
        c.rect(x, 27, x + 2, 29, "#1A1520")
    return c


def opt_shulker():
    """A shulker box - the hermit's storage and shop block."""
    c = B.C()
    sh = B.P("purple_shulker_box")
    c.mat(lambda col: c.rect(10, 28, 53, 56, col), sh, seed=5)               # base
    c.mat(lambda col: c.rect(7, 14, 56, 30, col), [B.light(z, .16) for z in sh], seed=6)
    c.mat(lambda col: c.rect(24, 8, 39, 16, col), [B.light(z, .30) for z in sh], seed=7)
    c.rect(26, 34, 37, 41, B.dark(sh[0], .45))                               # latch
    return c


def opt_diamond():
    """A diamond - the hermit currency and the whole point of the shopping district."""
    c = B.C()
    # soft(): the measured diamond ramp runs nearly to white, and grain across that much
    # range covered the gem in white static instead of reading as facets.
    dm = B.soft(B.P("diamond"), .60)
    c.mat(lambda col: c.poly([(32, 6), (56, 26), (32, 58), (8, 26)], col), dm, seed=8)
    c.mat(lambda col: c.poly([(32, 6), (44, 26), (32, 36), (20, 26)], col),
          [B.light(z, .26) for z in dm], seed=9)                             # crown facet
    c.poly([(8, 26), (20, 26), (32, 58)], B.dark(dm[0], .28))                # pavilion shadow
    c.rect(26, 14, 31, 17, "#FFFFFF")                                        # glint
    return c


def opt_sign():
    """A shop sign: a hanging board with a diamond price on it.

    Replaces a barrel-and-counter stall that had too many parts - at 64px the sign, barrel and
    crate merged and it read as a cupboard. One object, one message: this is a shop.
    """
    c = B.C()
    plank, dm = B.P("oak_planks"), B.soft(B.P("diamond"), .60)
    # HANGING, not mounted on a post. A board centred on a single stem read as a monitor on
    # a stand; hung from a crossbar it reads as a shop sign.
    c.mat(lambda col: c.rect(8, 6, 55, 11, col), B.P("oak_log"), seed=10)    # crossbar
    c.mat(lambda col: [c.rect(x, 11, x + 3, 18, col) for x in (18, 42)],
          [B.dark(z, .30) for z in plank], seed=11)                          # hangers
    c.mat(lambda col: c.rect(12, 17, 51, 46, col), plank, seed=12)           # board
    c.rect(12, 17, 51, 19, B.dark(plank[0], .35))
    c.rect(12, 44, 51, 46, B.dark(plank[0], .35))
    c.mat(lambda col: c.poly([(31, 22), (42, 31), (31, 42), (20, 31)], col), dm, seed=13)
    c.poly([(20, 31), (26, 31), (31, 42)], B.dark(dm[0], .28))
    return c


OPTIONS = [
    ("hermit crab", opt_crab, "#D9F0DE"),
    ("shulker box", opt_shulker, "#E4DCF2"),
    ("diamond", opt_diamond, "#CFEAF0"),
    ("shop sign", opt_sign, "#EFE2C8"),
]


def render(fn, bgc):
    if B.MASK is None:
        B.MASK = B.tile_mask()
    base = B.tile(bgc, None)
    B.vignette(base)
    sub = fn()
    sub.shade()
    sub.ao()
    sub.outline()
    base.img.alpha_composite(sub.img)
    B.antialias(base.img)
    base.img.putalpha(ImageChops.multiply(base.img.split()[3], B.MASK))
    return base.img.resize((B.G * B.SCALE, B.G * B.SCALE), Image.NEAREST)


def main():
    os.makedirs(OUT, exist_ok=True)
    cell = 264
    sheet = Image.new("RGBA", (cell * len(OPTIONS), cell + 44), (248, 248, 251, 255))
    for i, (name, fn, bgc) in enumerate(OPTIONS):
        im = render(fn, bgc)
        im.save(os.path.join(OUT, "_hermit_%d.png" % (i + 1)))
        t = im.resize((cell - 16, cell - 16), Image.NEAREST)
        sheet.paste(t, (i * cell + 8, 8), t)
        s = im.resize((32, 32), Image.LANCZOS)          # the size that decides legibility
        sheet.paste(s, (i * cell + cell // 2 - 16, cell + 6), s)
        print("  %d  %s" % (i + 1, name))
    sheet.save(os.path.join(OUT, "_hermit_options.png"))
    print("\nsheet: tools/_pixel/_hermit_options.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
