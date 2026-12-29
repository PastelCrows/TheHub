# -*- coding: utf-8 -*-
"""Render a 512x512 pixel-art icon for every Prism instance.

THE GRID IS 64x64, upscaled 8x with NEAREST. 512/64 is exact, so no pixel is ever resampled.
The first pass of this was 32x32; doubling it is what buys the detail - room for a real tonal
ramp, texture grain and separate lit/shadow faces instead of one flat colour per form. The
outline stayed 2px so the icons keep exactly the weight they had at 32x32 with a 1px outline.

THE COLOURS COME FROM THE GAME. They were being picked by eye before, and they were wrong - the
ghast was a warm cream when a real ghast is neutral grey-white. tools/mc_palette.py reads the
actual textures out of the 1.21.1 client jar and writes mc_palette.json; this file uses those
ramps. Two notes carried over from that extraction:

  * grass and foliage textures are near-grey in the file and get multiplied by a biome colormap
    at runtime, so mc_palette.py applies the plains colormap before reporting them
  * water_still.png is greyscale for the same reason, but its tint comes from the biome's
    water_color, which is not in the client jar and has no biome JSON on this machine to read.
    WATER IS THE ONE CHOSEN COLOUR HERE, not a measured one.

Everything else - ghast, creeper, dirt, stone, sand, oak, netherrack, lantern, gold, the
inventory chrome - is measured.

    python build_pixel_icons.py                 # render to tools/_pixel
    python build_pixel_icons.py --sheet         # also write a contact sheet
    python build_pixel_icons.py --install       # copy to Prism and set iconKey
    python build_pixel_icons.py --only "The Hub"
"""
import io
import json
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
except ImportError:
    print("Pillow is required: python -m pip install pillow")
    raise SystemExit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_pixel")
PRISM = os.path.expandvars(r"%APPDATA%\PrismLauncher")
ICONS = os.path.join(PRISM, "icons")
INSTANCES = os.path.join(PRISM, "instances")

G = 64
SCALE = 8
INK = "#17131F"
EDGE = 2

try:
    MC = json.load(io.open(os.path.join(HERE, "mc_palette.json"), encoding="utf-8"))
except Exception:
    print("mc_palette.json missing - run: python mc_palette.py")
    raise SystemExit(1)


def P(name):
    if name not in MC:
        raise KeyError("no ramp %r - add it to WANTED in mc_palette.py" % name)
    return MC[name]


def soft(ramp, t=0.55):
    """Compress a ramp toward its base step.

    Whether grain reads as TEXTURE or as STATIC is a function of how far apart the ramp steps
    are. Stone and dirt measure out tight and look right raw; gold (#CC8E27 to #FEFFBD) and the
    ghast (#9D9999 to #F0F0F0) measure out wide, and speckling across that much range looks
    like untuned TV. This keeps the real hues and just narrows the spread.
    """
    base = rgb(ramp[max(0, len(ramp) - 2)])
    return [mix(c, base, t) for c in ramp]


# Not Minecraft textures, so these are chosen rather than measured.
POKE_RED = ["#8E1C20", "#C2282C", "#E0353A", "#F0585C"]
POKE_WHITE = ["#BFBFBF", "#DEDEDE", "#F0F0F0", "#FFFFFF"]
WATER = ["#2B5FA8", "#3F76E4", "#4C86EE", "#6FA2F2"]      # see module docstring
EYE_RED = ["#6B1410", "#A41808", "#C0392B", "#E05A3A"]


# ---------------------------------------------------------------- colour

def rgb(c):
    if not isinstance(c, str):
        return tuple(c[:3])
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(c, to, t):
    return tuple(int(round(a + (x - a) * t)) for a, x in zip(rgb(c), to))


def light(c, t=0.3):
    return mix(c, (255, 255, 255), t)


def dark(c, t=0.3):
    return mix(c, (0, 0, 0), t)


# Grain weighting. One index dominates heavily - roughly 70% base, 20% one step down, 10% one
# step up. Spreading evenly across the ramp (the first attempt) is not texture, it is STATIC:
# the creeper came out looking like untuned TV. Minecraft textures are mostly one colour with a
# minority of speckle, so the base index is n-2, which on every measured ramp is the canonical
# colour of that block - #7F7F7F for stone, #966C4A for dirt.
_W = {
    1: (0,),
    2: (0, 0, 0, 0, 0, 0, 0, 1, 1, 1),
    3: (1, 1, 1, 1, 1, 1, 1, 0, 0, 2),
    4: (2, 2, 2, 2, 2, 2, 2, 1, 1, 3),
    5: (3, 3, 3, 3, 3, 3, 3, 2, 2, 4),
    6: (4, 4, 4, 4, 4, 4, 4, 3, 3, 5),
}


def _idx(x, y, seed, n):
    h = (x * 374761393 + y * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = (h ^ (h >> 16)) & 0xFFFFFFFF
    tbl = _W.get(n, tuple(range(n)))
    return tbl[h % len(tbl)]


# ---------------------------------------------------------------- canvas

class C(object):
    """A 64x64 pixel canvas. ImageDraw does no antialiasing, so this IS the sprite."""

    def __init__(self):
        self.img = Image.new("RGBA", (G, G), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self._m = 0

    # -- primitives -------------------------------------------------
    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], fill=rgb(c) + (255,))

    def px(self, x, y, c):
        if 0 <= x < G and 0 <= y < G:
            self.img.putpixel((int(x), int(y)), rgb(c) + (255,))

    def clear(self, x0, y0, x1, y1):
        """Punch back to transparent. px() with a transparent colour paints opaque BLACK,
        because rgb() drops the alpha - that bug put black squares on the shield rim."""
        self.d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))

    def line(self, x0, y0, x1, y1, c, w=1):
        self.d.line([x0, y0, x1, y1], fill=rgb(c) + (255,), width=w)

    def disc(self, cx, cy, r, c):
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(c) + (255,))

    def ell(self, x0, y0, x1, y1, c):
        self.d.ellipse([x0, y0, x1, y1], fill=rgb(c) + (255,))

    def poly(self, pts, c):
        self.d.polygon([(int(x), int(y)) for x, y in pts], fill=rgb(c) + (255,))

    def stamp(self, rows, pal, ox=0, oy=0, zoom=1):
        """Paint an ASCII sprite. '.' and ' ' are transparent; any other char is a palette key.

        Used where a shape must be exact rather than approximated - a real Minecraft item
        texture transcribed pixel for pixel and scaled up by a whole number.
        """
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in ". ":
                    continue
                self.rect(ox + x * zoom, oy + y * zoom,
                          ox + x * zoom + zoom - 1, oy + y * zoom + zoom - 1, pal[ch])

    # -- materials --------------------------------------------------
    def mark(self):
        """A unique sentinel colour.

        Materials are painted by drawing a shape in a sentinel and then swapping that exact
        colour for grain. Sentinels must be unique per shape: if two faces of a block shared
        one, texturing the first would re-texture pixels of the second and the lit/shadow
        faces would blend into each other.
        """
        self._m += 1
        return (254, self._m, 1)

    def texture(self, base, ramp, seed=1):
        """Replace every pixel of exactly `base` with grain from `ramp`."""
        b = rgb(base) + (255,)
        cols = [rgb(x) + (255,) for x in ramp]
        n = len(cols)
        px = self.img.load()
        for y in range(G):
            for x in range(G):
                if px[x, y] == b:
                    px[x, y] = cols[_idx(x, y, seed, n)]

    def mat(self, draw, ramp, seed=1):
        """Draw a shape as a material: `draw` is called with the colour to fill."""
        m = self.mark()
        draw(m)
        self.texture(m, ramp, seed)

    # -- finishing --------------------------------------------------
    def shade(self, lit=0.24, shadow=0.28):
        """Top-lit, bottom-shaded, per column. What stops flat pixel art reading as a sticker:
        every solid run picks up a light direction."""
        px = self.img.load()
        ink = rgb(INK)
        for x in range(G):
            runs, start = [], None
            for y in range(G):
                solid = px[x, y][3] == 255 and px[x, y][:3] != ink
                if solid and start is None:
                    start = y
                elif not solid and start is not None:
                    runs.append((start, y - 1))
                    start = None
            if start is not None:
                runs.append((start, G - 1))
            for y0, y1 in runs:
                if y1 - y0 < 2:
                    continue
                px[x, y0] = light(px[x, y0][:3], lit) + (255,)
                px[x, y0 + 1] = light(px[x, y0 + 1][:3], lit * 0.45) + (255,)
                px[x, y1] = dark(px[x, y1][:3], shadow) + (255,)

    def ao(self, t=0.20, w=1):
        """Ambient occlusion: darken the band just inside the silhouette.

        Pixel art reads as cut paper when every form is evenly lit right up to its outline.
        A darker lip inside the edge makes the form look like it has thickness under the
        outline rather than being a flat shape with a border drawn round it.
        """
        a = self.img.split()[3]
        eroded = a
        for _ in range(w):
            eroded = eroded.filter(ImageFilter.MinFilter(3))
        ring = ImageChops.subtract(a, eroded)
        rp, px = ring.load(), self.img.load()
        for y in range(G):
            for x in range(G):
                if rp[x, y] and px[x, y][3]:
                    px[x, y] = dark(px[x, y][:3], t) + (255,)

    def outline(self, c=INK, w=EDGE):
        a = self.img.split()[3]
        grown = a
        for _ in range(w):
            grown = grown.filter(ImageFilter.MaxFilter(3))
        lay = Image.new("RGBA", (G, G), rgb(c) + (0,))
        lay.putalpha(ImageChops.subtract(grown, a))
        out = Image.new("RGBA", (G, G), (0, 0, 0, 0))
        out.alpha_composite(lay)
        out.alpha_composite(self.img)
        self.img = out
        self.d = ImageDraw.Draw(self.img)


def tile(bg, ramp=None):
    c = C()
    c.d.rounded_rectangle([0, 0, G - 1, G - 1], radius=9,
                          fill=rgb(bg) + (255,), outline=rgb(INK) + (255,), width=EDGE)
    if ramp:
        c.texture(bg, ramp, seed=99)
        c.d.rounded_rectangle([0, 0, G - 1, G - 1], radius=9,
                              outline=rgb(INK) + (255,), width=EDGE)
    return c


def vignette(c, t=0.13):
    """Dithered corner darkening on the tile.

    A flat background is the giveaway that a tile was generated rather than painted. This is
    dithered rather than smooth on purpose: a true gradient at 64px would band, and dithering
    is what a pixel artist would actually do.
    """
    px = c.img.load()
    for y in range(G):
        for x in range(G):
            if not px[x, y][3]:
                continue
            d = math.hypot(x - 31.5, y - 31.5) / 45.0
            if d < 0.45:
                continue
            amt = (d - 0.45) / 0.55
            if (_idx(x, y, 7, 6) / 5.0) < amt:
                px[x, y] = dark(px[x, y][:3], t) + (255,)


def antialias(img, ink=INK):
    """Soften outline staircases against the background.

    Every diagonal in this set is a hard stair step. Dropping a half-tone pixel into the
    notch of each step is exactly what a pixel artist does by hand, and it is the single
    biggest thing separating these from looking machine-generated. Only OUTER corners are
    touched - the flat interiors stay crisp.
    """
    inkc = rgb(ink)
    px = img.load()
    hits = []
    for y in range(1, G - 1):
        for x in range(1, G - 1):
            if not px[x, y][3] or px[x, y][:3] == inkc:
                continue
            n = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
            ink_n = [p for p in n if px[p][3] and px[p][:3] == inkc]
            if len(ink_n) == 2:
                (ax, ay), (bx, by) = ink_n
                if ax != bx and ay != by:          # perpendicular pair = a corner notch
                    hits.append((x, y))
    for x, y in hits:
        px[x, y] = mix(px[x, y][:3], inkc, 0.5) + (255,)


def tile_mask():
    m = Image.new("L", (G, G), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, G - 1, G - 1], radius=9, fill=255)
    return m


# ---------------------------------------------------------------- subjects

def s_hub(p):
    """Twelve spokes off a core - one per arch in the hall, eleven live, one sealed."""
    gold = soft(P("gold_block"))
    c = C()
    am = P("amethyst_block")
    cx = cy = 31.5
    # Radius 26 with 5px nodes, not radius 23 with 7px ones. Twelve nodes sit ~12px apart on
    # that circle; at the old size each one was 7px plus a 2px outline plus AO, so they touched
    # and the whole thing fused into a rosette with the spokes lost inside it.
    for a in range(0, 360, 30):
        r = math.radians(a)
        c.line(cx, cy, cx + 25 * math.cos(r), cy + 25 * math.sin(r), gold[1], w=3)
    # Eleven lit ways out and ONE SEALED - which is what the hall actually is. It also fixes
    # the read: a perfectly regular starburst is a decoration, but break the symmetry once and
    # the eye starts counting, and a thing with twelve numbered exits is a hub.
    for i, a in enumerate(range(0, 360, 30)):
        r = math.radians(a)
        nx, ny = cx + 26 * math.cos(r), cy + 26 * math.sin(r)
        ramp = [dark(z, .55) for z in gold] if i == 9 else gold
        c.mat(lambda col, nx=nx, ny=ny: c.disc(nx, ny, 3, col), ramp, seed=3 + i)
    c.mat(lambda col: c.disc(cx, cy, 13, col), gold[:3], seed=20)
    c.disc(cx, cy, 10, dark(am[0], .45))                        # the portal's dark throat
    c.mat(lambda col: c.disc(cx, cy, 8, col), am[:3], seed=21)
    c.mat(lambda col: c.disc(cx, cy, 4, col), [light(am[2], .35), light(am[2], .55)], seed=22)
    return c


def s_cobblemon(p):
    """A pokeball. Not a Minecraft texture, so these are chosen colours."""
    c = C()
    c.mat(lambda col: c.ell(6, 6, 57, 57, col), POKE_WHITE, seed=7)
    c.mat(lambda col: c.d.pieslice([6, 6, 57, 57], 180, 360, fill=rgb(col) + (255,)),
          POKE_RED, seed=8)
    c.rect(6, 28, 57, 35, INK)
    # The button is WHITE with a dark ring and an inner ring. A pokeball has no red centre -
    # that was an invention.
    c.disc(31.5, 31.5, 11, INK)
    c.mat(lambda col: c.disc(31.5, 31.5, 8, col), POKE_WHITE[1:], seed=9)
    c.disc(31.5, 31.5, 4.5, dark(POKE_WHITE[0], .35))
    c.mat(lambda col: c.disc(31.5, 31.5, 3, col), POKE_WHITE[2:], seed=10)
    for x, y in ((16, 14), (17, 13), (18, 12), (19, 12), (20, 11), (21, 11), (22, 11)):
        c.px(x, y, POKE_RED[3])                             # specular along the top-left
    return c


def s_skyblock(p):
    """A floating island with an oak tree."""
    grass, dirt, log, leaf = P("grass_block_top"), P("dirt"), P("oak_log"), P("oak_leaves")
    c = C()
    # Island dropped ~13px and the canopy pulled in off the tile edge, which buys a real
    # length of visible trunk. Before, the leaves touched the top and the trunk was a stub.
    steps = ((8, 54), (9, 53), (10, 52), (12, 50), (15, 47), (18, 44),
             (22, 40), (25, 37), (28, 34))
    c.mat(lambda col: [c.rect(x0, 49 + i, x1, 49 + i, col)
                       for i, (x0, x1) in enumerate(steps)], dirt, seed=11)
    c.mat(lambda col: c.rect(7, 42, 55, 48, col), grass, seed=12)
    c.mat(lambda col: c.rect(29, 27, 34, 44, col), log, seed=13)
    canopy = ((27, 36), (23, 40), (21, 42), (20, 43), (20, 43), (21, 42), (23, 40), (27, 36))
    c.mat(lambda col: [c.rect(x0, 6 + i * 3, x1, 8 + i * 3, col)
                       for i, (x0, x1) in enumerate(canopy)], leaf, seed=14)
    return c


def s_caveblock(p):
    """A cave mouth in a rock mound, with a torch. No ore - none generates in Caveblock."""
    stone, deep, tor, mag = P("stone"), P("deepslate"), P("oak_log"), P("magma")
    c = C()
    # A MOUNTAIN: one clear summit, a lower shoulder, straight faceted slopes, snow cap, and
    # a ridge splitting a lit side from a shadowed one. Two things were wrong before - a sine
    # dome has no summit, and the second attempt had so many vertices it read as rubble and
    # went so dark on the right that it swallowed the cave mouth whole.
    c.mat(lambda col: c.poly([(2, 60), (16, 32), (22, 38), (33, 12), (45, 33),
                              (51, 27), (62, 60)], col),
          [light(z, .18) for z in stone], seed=15)           # lit, left of the ridge
    c.mat(lambda col: c.poly([(33, 12), (45, 33), (51, 27), (62, 60), (33, 60)], col),
          [dark(z, .22) for z in stone], seed=27)            # shadowed, right of the ridge
    c.mat(lambda col: c.poly([(33, 12), (39, 22), (33, 26), (27, 21)], col),
          ["#E4EBF2", "#F2F6FA", "#FFFFFF"], seed=26)        # snow cap
    cob = P("cobblestone")
    for bx, by, bw in ((9, 36, 7), (15, 48, 6), (46, 44, 7), (52, 33, 5), (22, 22, 5)):
        c.mat(lambda col, bx=bx, by=by, bw=bw: c.rect(bx, by, bx + bw, by + bw - 2, col),
              cob, seed=bx)                                  # cobble patches break the dome up
    c.mat(lambda col: c.d.rounded_rectangle([23, 37, 44, 60], radius=9,
                                            fill=rgb(col) + (255,)),
          [dark(z, .55) for z in deep[:2]], seed=16)
    c.mat(lambda col: c.rect(25, 55, 42, 60, col), deep[2:], seed=17)   # floor
    # Stalactites back, but BURIED in the dark rather than drawn over it - barely a shade
    # lighter than the cave, so they're felt more than seen. Drawn in full contrast earlier
    # they turned the opening into a row of fangs.
    fade = mix(deep[0], rgb(stone[0]), .30)
    for x, d in ((26, 7), (31, 10), (36, 6), (39, 8)):
        c.poly([(x, 38), (x + 4, 38), (x + 2, 38 + d)], fade)
    # Torch INSIDE the mouth, on the cave wall. It was planted in the middle of solid
    # mountainside next to the opening - a torch floating in rock. Nothing else was wrong,
    # which is why it was hard to point at: every shape was right, one was in the wrong place.
    c.mat(lambda col: c.rect(38, 46, 41, 58, col), tor, seed=18)        # torch
    c.mat(lambda col: c.d.rounded_rectangle([36, 38, 43, 47], radius=3,
                                            fill=rgb(col) + (255,)), mag[2:], seed=19)
    c.rect(38, 41, 41, 44, mag[3])
    # Light pool: the torch was lighting nothing, which is what made the cave read as a flat
    # black hole rather than a space with something burning in it.
    px = c.img.load()
    for y in range(G):
        for x in range(G):
            if not px[x, y][3]:
                continue
            d = math.hypot(x - 39.5, y - 43) / 24.0
            if d < 1.0 and not (36 <= x <= 43 and 38 <= y <= 58):
                px[x, y] = mix(px[x, y][:3], rgb(mag[3]), 0.30 * (1.0 - d)) + (255,)
    return c


def s_oceanblock(p):
    """A palm on a sandbar. The water blue is chosen, not measured - see the docstring."""
    sand, log = P("sand"), P("oak_log")
    # Lifted off the measured oak_leaves ramp: real oak is a dark forest green and
    # the crown came out as a black mass. A palm reads tropical.
    leaf = [light(z, .22) for z in P("oak_leaves")]
    leaf = [mix(z, (120, 200, 70), .35) for z in leaf]
    c = C()
    c.mat(lambda col: c.rect(2, 32, 61, 61, col), WATER, seed=20)
    # Deep water below, so the sea has a bottom instead of being one flat blue field.
    c.mat(lambda col: c.rect(2, 52, 61, 61, col), [dark(w, .26) for w in WATER], seed=24)
    for y in (36, 43, 57):                                  # wave highlights, broken up
        c.line(7, y, 19, y, WATER[3])
        c.line(42, y + 2, 55, y + 2, WATER[3])
    c.mat(lambda col: c.poly([(14, 49), (20, 43), (43, 43), (49, 49), (49, 53), (14, 53)],
                             col), sand, seed=21)
    for x in range(13, 51, 3):                              # foam along the shoreline
        c.px(x, 42 if 20 <= x <= 43 else 48, "#DCEBF5")
        c.px(x + 1, 42 if 20 <= x <= 43 else 48, "#DCEBF5")
    # A palm, not a lollipop. The trunk LEANS on a curve, and the fronds are tapered and
    # droop - round blobs on a straight stick read as a cloud on a pole.
    c.mat(lambda col: [c.rect(28 + int(9 * (i / 24.0) ** 2), 45 - i,
                              32 + int(9 * (i / 24.0) ** 2), 45 - i, col)
                       for i in range(26)], log, seed=22)
    # Pulled up and shortened. The fronds were ending exactly on the waterline, so
    # the palm looked welded to the horizon instead of standing in front of it.
    crown = (37, 16)
    for dx, dy, droop in ((-20, -2, 8), (-14, -8, 6), (14, -8, 6), (20, -2, 8),
                          (-4, -11, 3), (6, -11, 3)):
        def frond(col, dx=dx, dy=dy, droop=droop):
            for k in range(9):
                t = k / 8.0
                x = crown[0] + dx * t
                y = crown[1] + dy * t + droop * t * t
                w = max(0, int(3.2 * (1 - t)))
                c.rect(x - w, y - w, x + w, y + w, col)
        c.mat(frond, leaf, seed=23 + abs(dx))
    c.mat(lambda col: c.disc(crown[0], crown[1], 3, col), P("oak_log"), seed=29)
    return c


def iso(c, cx, top, w, h, top_ramp, side, strip=None, seed=30):
    """An isometric block: diamond top, two sides at different light levels, optional grass
    strip along the upper edge of each side."""
    hh = w // 2
    c.mat(lambda col: c.poly([(cx, top), (cx + w, top + hh), (cx, top + 2 * hh),
                              (cx - w, top + hh)], col), top_ramp, seed=seed)
    c.mat(lambda col: c.poly([(cx - w, top + hh), (cx, top + 2 * hh),
                              (cx, top + 2 * hh + h), (cx - w, top + hh + h)], col),
          side, seed=seed + 1)
    c.mat(lambda col: c.poly([(cx + w, top + hh), (cx, top + 2 * hh),
                              (cx, top + 2 * hh + h), (cx + w, top + hh + h)], col),
          [dark(x, .30) for x in side], seed=seed + 2)
    if strip:
        c.mat(lambda col: c.poly([(cx - w, top + hh), (cx, top + 2 * hh),
                                  (cx, top + 2 * hh + 5), (cx - w, top + hh + 5)], col),
              strip, seed=seed + 3)
        c.mat(lambda col: c.poly([(cx + w, top + hh), (cx, top + 2 * hh),
                                  (cx, top + 2 * hh + 5), (cx + w, top + hh + 5)], col),
              [dark(x, .30) for x in strip], seed=seed + 4)


def s_oneblock(p):
    """One grass block, isometric - the way Minecraft itself draws a block."""
    c = C()
    # h=30, not 20. At 20 the side was shallower than the top face was deep, so the block
    # read as a slab.
    iso(c, 31, 3, 26, 30, P("grass_block_top"), P("dirt"),
        strip=P("grass_block_side")[1:], seed=30)
    return c


def s_onechunk(p):
    """A chunk column, cut through real Minecraft strata.

    Not just a taller block with lines ruled on it: a chunk goes grass, then a few dirt, then
    a long run of stone, then deepslate at the bottom. Drawing the actual layers is what makes
    this read as a slice of world rather than as One Block stretched.
    """
    c = C()
    # h=36 not 42: the bottom vertex sits at top + 2*hh + h, and 42 put it at y=65,
    # off the tile, so the deepslate layer was cut away entirely.
    # Narrower and taller than One Block. At the same height and nearly the same
    # width the two were a matched pair rather than a block and a COLUMN.
    cx, top, w, h, hh = 31, 2, 16, 42, 8
    bands = ((0, 4, P("grass_block_side")[1:]),
             (4, 12, P("dirt")),
             (12, 28, P("stone")),
             # deep[:3]: the full ramp bases on #646464, which is stone grey and
             # made the bottom layer indistinguishable from the one above it
             (28, h, P("deepslate")[:3]))
    c.mat(lambda col: c.poly([(cx, top), (cx + w, top + hh), (cx, top + 2 * hh),
                              (cx - w, top + hh)], col), P("grass_block_top"), seed=40)
    for i, (d0, d1, ramp) in enumerate(bands):
        c.mat(lambda col, d0=d0, d1=d1: c.poly(
            [(cx - w, top + hh + d0), (cx, top + 2 * hh + d0),
             (cx, top + 2 * hh + d1), (cx - w, top + hh + d1)], col), ramp, seed=41 + i * 2)
        c.mat(lambda col, d0=d0, d1=d1: c.poly(
            [(cx + w, top + hh + d0), (cx, top + 2 * hh + d0),
             (cx, top + 2 * hh + d1), (cx + w, top + hh + d1)], col),
            [dark(z, .30) for z in ramp], seed=42 + i * 2)
    return c


def s_netherbound(p):
    """A ghast: a cube head with square tentacles hanging under it."""
    gh, mag = P("ghast"), P("magma")
    c = C()
    # A lava floor gives the tile a light source and says nether outright.
    c.mat(lambda col: c.rect(0, 56, 63, 63, col), mag[2:], seed=57)
    c.mat(lambda col: c.rect(0, 55, 63, 57, col), [mag[3]], seed=58)
    # gh[1:4], not gh[1:]: including #FFFFFF blew the body out to flat white under the
    # top-lighting pass. A ghast is grey-white, not white.
    body, ink = soft(gh[1:4], .45), gh[0]

    # A GHAST HEAD IS A CUBE. Rounding it was wrong, and so was chamfering it - a chamfer is
    # still not a square, it just rounds the corners in two steps instead of a curve. This is
    # a plain 42x42 square, which is what the model actually is.
    X0, Y0, SZ = 12, 2, 40

    # Tentacles are square prisms hanging straight down, all the same width, varying only in
    # length. Tapering them turned them into claws, which is what looked "even weirder" -
    # a ghast's tentacles are blocky, not organic.
    behind = [dark(z, .12) for z in body]
    # Long enough to read as hanging. At 5px the short ones barely cleared the body
    # and looked like notches cut in its underside.
    for i, (x, ln) in enumerate(((14, 12), (22, 7), (30, 14), (38, 8), (46, 11))):
        c.mat(lambda col, x=x, ln=ln: c.rect(x, Y0 + SZ - 2, x + 5, Y0 + SZ + ln, col),
              behind, seed=50 + i)
    c.mat(lambda col: c.rect(X0, Y0, X0 + SZ - 1, Y0 + SZ - 1, col), body, seed=56)

    # The REAL face, read off ghast.png: on the 16x16 front face the eyes are 3x1 slits at
    # row 5, columns 3-5 and 10-12, and the mouth is a 2x1 at row 12, columns 7-8. Mapped
    # onto the square and given a little height so it survives at icon size.
    u = SZ / 16.0
    c.rect(X0 + int(3 * u), Y0 + int(5 * u), X0 + int(6 * u), Y0 + int(5 * u) + 4, ink)
    c.rect(X0 + int(10 * u), Y0 + int(5 * u), X0 + int(13 * u), Y0 + int(5 * u) + 4, ink)
    c.rect(X0 + int(7 * u), Y0 + int(12 * u), X0 + int(9 * u), Y0 + int(12 * u) + 4, ink)
    return c


def s_lostcities(p):
    """A ruined skyline, a faded row behind for depth."""
    pale, deep, moss = P("light_gray_concrete"), P("gray_concrete"), P("mossy_cobblestone")
    c = C()
    back = ((4, 26, 10), (18, 18, 9), (38, 22, 10), (52, 30, 8))
    near = ((8, 32, 12), (22, 12, 13), (38, 36, 11), (48, 24, 12))
    c.mat(lambda col: [c.rect(x, t, x + w, 59, col) for x, t, w in back],
          [mix(z, (78, 94, 107), .45) for z in pale], seed=60)   # haze into the sky
    c.mat(lambda col: [c.rect(x, t, x + w, 59, col) for x, t, w in near], pale, seed=61)
    for x, t, w in near:                                    # windows
        for wy in range(t + 4, 56, 6):
            for wx in range(x + 2, x + w - 2, 5):
                c.rect(wx, wy, wx + 2, wy + 3, deep[0])
    c.mat(lambda col: c.poly([(22, 12), (28, 12), (28, 16), (33, 14), (35, 12), (35, 17),
                              (22, 17)], col), moss, seed=62)
    c.mat(lambda col: c.rect(48, 24, 60, 28, col), moss, seed=63)
    # Vines hanging off ledges and moss creeping up the faces: the thing that makes a grey
    # skyline read as ABANDONED rather than merely grey.
    c.mat(lambda col: [c.rect(x, y, x + 1, y + h, col)
                       for x, y, h in ((10, 36, 9), (16, 33, 6), (26, 17, 11), (31, 20, 7),
                                       (41, 39, 8), (50, 29, 10), (57, 26, 6))],
          moss, seed=65)
    c.mat(lambda col: [c.rect(x, y, x + 3, y + 2, col)
                       for x, y in ((9, 50), (13, 44), (24, 48), (36, 24), (44, 52),
                                    (52, 41), (20, 29))], moss, seed=66)
    # Bite chunks out of the tower edges and drop rubble at the base. Intact rectangles read
    # as a bar chart; these are supposed to be ruins.
    for x, y, w, h in ((19, 20, 3, 4), (34, 30, 3, 3), (46, 40, 4, 3), (8, 44, 3, 4),
                       (58, 33, 3, 3)):
        c.d.rectangle([x, y, x + w, y + h], fill=(0, 0, 0, 0))
    c.mat(lambda col: [c.rect(x, y, x + w, 59, col)
                       for x, y, w in ((3, 55, 6), (16, 57, 5), (31, 56, 7), (45, 57, 6),
                                       (55, 55, 5))], pale, seed=64)
    return c


CREEPER = [
    "........",
    ".##..##.",
    ".##..##.",
    "...##...",
    "..####..",
    "..####..",
    "..#..#..",
    "........",
]


def s_survival(p):
    """A creeper: the canonical 8x8 face at 6x, on a grained creeper-green head."""
    cr = P("creeper")
    # Interpolate between the DARK green and the dominant bright green. Ramping toward the
    # ramp's pale top end gave a mint creeper: even after the grey padding was filtered out,
    # the brightest measured greens are highlights, not the body colour.
    greens = [cr[0], mix(cr[0], rgb(cr[1]), .45), mix(cr[0], rgb(cr[1]), .80), cr[1]]
    c = C()
    # Straight on, floating. Turning the head to three-quarters read as wrong because nobody
    # ever sees a creeper that way - the face IS the creeper, and skewing it off-axis fights
    # the one thing that makes it instantly recognisable. Keep the margin though: full-bleed
    # was the original problem, and a head with space around it still has a silhouette.
    c.mat(lambda col: c.rect(7, 7, 56, 56, col), greens, seed=70)
    c.line(7, 7, 56, 7, light(greens[3], .22))               # lit top edge
    c.line(7, 56, 56, 56, dark(greens[0], .25))              # shadowed bottom edge
    face = dark(cr[0], .55)
    for y, row in enumerate(CREEPER):
        for x, ch in enumerate(row):
            if ch == "#":
                c.rect(8 + x * 6, 8 + y * 6, 13 + x * 6, 13 + y * 6, face)
    return c


def s_gauntlet(p):
    """A battered shield with two swords crossed behind it."""
    gold, iron = soft(P("gold_block")), P("iron_block")
    c = C()

    # WHY THE BLADES LOOKED LIKE THEY FLOATED. At 45 degrees a sword only crosses a centred
    # shield near its corners, so the piece showing above the rim was a short stub nowhere
    # near the hilt below - two disconnected slivers the eye refuses to join. Standing the
    # swords up steeper puts a long run of blade clear above the shield's shoulders and the
    # hilts clear below its point, so each sword reads as one object passing behind.
    def sword(hx, hy, tx, ty, seed):
        L = math.hypot(tx - hx, ty - hy)
        ux, uy = (tx - hx) / L, (ty - hy) / L
        px_, py_ = -uy, ux
        gx, gy = hx + ux * 0.17 * L, hy + uy * 0.17 * L     # where the grip ends
        c.mat(lambda col: c.line(gx, gy, tx, ty, col, w=5), iron, seed=seed)
        c.mat(lambda col: c.poly([(tx + px_ * 2.5, ty + py_ * 2.5),
                                  (tx - px_ * 2.5, ty - py_ * 2.5),
                                  (tx + ux * 5, ty + uy * 5)], col),
              [light(z, .22) for z in iron], seed=seed + 1)                 # point
        c.mat(lambda col: c.line(gx + px_ * 7, gy + py_ * 7,
                                 gx - px_ * 7, gy - py_ * 7, col, w=3),
              [dark(z, .18) for z in gold], seed=seed + 2)                  # crossguard
        c.mat(lambda col: c.line(hx, hy, gx, gy, col, w=4), P("oak_log"), seed=seed + 3)
        c.mat(lambda col: c.disc(hx, hy, 3, col), [dark(z, .18) for z in gold],
              seed=seed + 4)                                                # pommel

    sword(8, 58, 52, 8, 90)
    sword(56, 58, 12, 8, 96)

    # Heater shield, 30 wide (17..46), straight to the shoulders then curving to a point.
    # The shield starts at y=24, not at the top of the tile. That is what lets a long run of
    # blade show ABOVE its shoulders: with the shield reaching the top edge the swords could
    # only exit through its corners, which is why they looked like two floating slivers.
    rows = []
    for i in range(35):
        t = max(0.0, (i - 14) / 20.0)
        rows.append(min(13, int(14 * (t ** 1.6))))          # >13 inverts a 28-wide row
    # Raised 4px so the shield sits centred ON the sword cross rather than hanging
    # below it.
    c.mat(lambda col: [c.rect(18 + ins, 20 + i, 45 - ins, 20 + i, col)
                       for i, ins in enumerate(rows)], gold, seed=80)

    # DAMAGE instead of a boss. The round red centre was pure heraldry and said nothing about
    # the pack; a shield that has been through a run of fights should look like it.
    # Damage has to be BITES, not holes. Three 10px ellipses punched through a 28-wide
    # shield left it looking chewed through rather than battle-worn - the silhouette has to
    # survive, so the cuts only nick the rim.
    c.d.ellipse([41, 17, 48, 24], fill=(0, 0, 0, 0))        # nick out of the right rim
    c.d.ellipse([15, 22, 21, 28], fill=(0, 0, 0, 0))        # nick out of the left rim
    deep = dark(gold[0], .50)
    for x, y, w, h in ((27, 27, 1, 4), (28, 31, 1, 4), (26, 35, 1, 4), (27, 39, 1, 3)):
        c.rect(x, y, x + w, y + h, deep)                     # crack, off-centre
    for x, y, w, h in ((34, 26, 4, 1), (36, 34, 5, 1), (32, 42, 4, 1), (23, 38, 4, 1)):
        c.rect(x, y, x + w, y + h, dark(gold[0], .26))       # scrapes
    return c


def s_horror(p):
    """One eye, open in the dark."""
    c = C()
    lid = ["#B9AEC4", "#D4CBDC", "#E6E0EC", "#F4F0F8"]
    top = [(4 + 56 * (k / 56.0), 32 - 15 * math.sin(math.pi * (k / 56.0))) for k in range(57)]
    bot = [(60 - 56 * (k / 56.0), 32 + 15 * math.sin(math.pi * (k / 56.0))) for k in range(57)]
    c.mat(lambda col: c.poly(top + bot, col), lid, seed=90)
    # A plain iris with one darker rim. Radial fibres at this size just blur it - there is no
    # room for twelve lines inside a 26px disc.
    c.disc(31.5, 31.5, 13, EYE_RED[0])
    c.mat(lambda col: c.disc(31.5, 31.5, 11, col), EYE_RED[1:], seed=91)
    c.ell(28, 20, 35, 43, "#140F1C")                        # slit pupil
    c.rect(24, 24, 26, 26, "#FFFFFF")                       # glint
    c.px(27, 23, "#FFFFFF")
    return c


def palette_grid(swatches, n=3, gap=3):
    """A real Minecraft inventory: #C6C6C6 panel, #8B8B8B slots, dark top-left and white
    bottom-right bevels.

    The three creative packs differ by GRID SIZE, not only by colour. Three tiles that were
    the same picture in three tints did not read as three packs - at a glance they were one
    icon repeated. The grid now says which pack it is: 2x2 for Modern (few, large, clean),
    3x3 for Forge (the standard crafting grid), 4x4 for Maximum (more of everything).
    """
    def make(_p):
        inv = P("inventory")                 # #000000 #373737 #555555 #8B8B8B #C6C6C6 #FFFFFF
        panel, dk, lt, slot = inv[4], inv[1], inv[5], inv[3]
        c = C()
        c.rect(4, 4, 59, 59, panel)
        c.line(4, 4, 59, 4, lt)
        c.line(4, 4, 4, 59, lt)
        c.line(4, 59, 59, 59, dk)
        c.line(59, 4, 59, 59, dk)
        s = (56 - (n + 1) * gap) // n
        off = 4 + (56 - (n * s + (n + 1) * gap)) // 2 + gap
        for i in range(n * n):
            col = swatches[i % len(swatches)]
            gx, gy = i % n, i // n
            x0, y0 = off + gx * (s + gap), off + gy * (s + gap)
            x1, y1 = x0 + s - 1, y0 + s - 1
            c.rect(x0, y0, x1, y1, slot)
            c.line(x0, y0, x1, y0, dk)                      # slot bevel, MC order
            c.line(x0, y0, x0, y1, dk)
            c.line(x0, y1, x1, y1, lt)
            c.line(x1, y0, x1, y1, lt)
            # Flat item with one lit edge, not grain: a small swatch cannot carry speckle,
            # it just reads as noise in a box.
            m = max(2, s // 5)
            c.rect(x0 + m, y0 + m, x1 - m, y1 - m, col)
            c.line(x0 + m, y0 + m, x1 - m, y0 + m, light(col, .28))
            c.line(x0 + m, y1 - m, x1 - m, y1 - m, dark(col, .28))
        return c
    return make


# The REAL 16x16 diamond item texture, read straight out of item/diamond.png. A diamond is
# not a rhombus - it is a cut gem with a flat crown, angled shoulders and a pointed pavilion,
# and nothing hand-approximated looks right next to the real thing.
DIAMOND = [
    "................",
    "................",
    "......aaaa......",
    ".....abbbca.....",
    "....abddecfg....",
    "...abdeecedfg...",
    "...abdbcbcddg...",
    "..abdbddeehfhg..",
    "..abdcdeeeifhg..",
    "..abbfeeedihhg..",
    "..acddhhhhffig..",
    "...gdhffffhfg...",
    "...gjhffffheg...",
    "....giddeefg....",
    ".....gggggg.....",
    "................",
]
DIAMOND_PAL = {
    "a": "#11727A", "b": "#FFFFFF", "c": "#D5FFF6", "d": "#4AEDD9", "e": "#A1FBE8",
    "f": "#20C5B5", "g": "#145E53", "h": "#1AAAA7", "i": "#1C919A", "j": "#2CE0D8",
}


def s_hermitcraft(p):
    """A hanging shop sign with a diamond price - the shopping district in one object.

    Hangs from a crossbar rather than sitting on a post: a board centred on a single stem
    reads as a monitor on a stand. The diamond is the REAL item texture stamped at 2x, not a
    drawn rhombus.
    """
    plank, log = P("oak_planks"), P("oak_log")
    c = C()
    c.mat(lambda col: c.rect(6, 5, 57, 11, col), log, seed=110)        # crossbar
    c.mat(lambda col: [c.rect(x, 11, x + 3, 17, col) for x in (17, 43)],
          [dark(z, .30) for z in plank], seed=111)                     # hangers
    c.mat(lambda col: c.rect(10, 16, 53, 53, col), plank, seed=112)    # board
    c.rect(10, 16, 53, 18, dark(plank[0], .38))                        # board edging
    c.rect(10, 51, 53, 53, dark(plank[0], .38))
    c.rect(10, 16, 12, 53, dark(plank[0], .30))
    c.rect(51, 16, 53, 53, dark(plank[0], .30))
    c.stamp(DIAMOND, DIAMOND_PAL, ox=16, oy=19, zoom=2)
    return c


SUBJECT = {
    "The Hub": s_hub,
    "Cobblemon NeoForge": s_cobblemon,
    "Skyblock": s_skyblock,
    "Caveblock": s_caveblock,
    "Oceanblock": s_oceanblock,
    "One Chunk": s_onechunk,
    "One Block": s_oneblock,
    "Netherbound": s_netherbound,
    "Lost Cities": s_lostcities,
    "Survival": s_survival,
    "The Gauntlet": s_gauntlet,
    "Horror": s_horror,
    "Knock-off Hermitcraft": s_hermitcraft,   # hanging shop sign
    # 3x3 = the crafting grid; 2x2 = few and large; 4x4 = more of everything.
    "Creative Forge": palette_grid(["#E8832E", "#F2B33D", "#C06028", "#8C97A3", "#EFA94C",
                                    "#A8672E", "#D9D2C6", "#E8832E", "#6E7A8A"], n=3),
    "Creative Modern": palette_grid(["#3D8FD6", "#6FB6E8", "#2E6FA8", "#BFD6EA"],
                                    n=2, gap=5),
    "Creative Maximum": palette_grid(["#E8564C", "#F2B33D", "#7FC24A", "#3D8FD6", "#9B6BE8",
                                      "#3FC9A5", "#E8832E", "#5BC8F5", "#F27BB0", "#C0D860",
                                      "#7A5BB5", "#2FAE8F", "#F0A93C", "#6FB6E8", "#D6D2DA",
                                      "#B8475E"], n=4, gap=2),
}


def bg(name):
    """Tile background, and optionally a ramp so the background has grain too."""
    return {
        # dark slate: a white-bottomed pokeball disappears on a cream tile
        "Cobblemon NeoForge":    ("#2A3042", None),
        "The Hub":               (P("amethyst_block")[1], P("amethyst_block")[:3]),
        "Skyblock":              ("#9FD8F2", None),
        "Caveblock":             ("#C8C6CF", None),
        "Oceanblock":            ("#A9DCE6", None),
        "One Chunk":             ("#CFE6B4", None),
        "One Block":             ("#D7CCEF", None),
        "Netherbound":           (P("netherrack")[1], P("netherrack")[:3]),
        # dusk sky: pale concrete on a pale sky had no figure/ground at all
        "Lost Cities":           ("#4E5E6B", None),
        "Survival":              ("#D2E4BB", None),
        "The Gauntlet":          ("#E7D2AE", None),
        "Horror":                ("#1E1826", None),
        "Creative Forge":        ("#E0D2BE", None),
        "Creative Modern":       ("#CCDCEC", None),
        "Creative Maximum":      ("#DCD2F0", None),
        "Knock-off Hermitcraft": ("#CCE8D4", None),
    }.get(name, ("#DEDEE3", None))


# Objects float free; scenes keep their tile.
#
# A scene needs a tile because it needs a ground and a sky - an island, a shoreline, a
# mountain and a skyline are all drawn AGAINST something, and cutting the tile away would
# leave them hanging in nothing. An object is just itself, and a pokeball or a creeper head
# floating in the instance list reads better than one sitting on a coloured coaster.
#
# Horror is the deliberate exception: the eye is an object, but the whole point of it is an
# eye opening in the dark, and the dark IS the icon.
NO_BG = {
    "Cobblemon NeoForge", "Survival", "One Block", "One Chunk", "The Hub",
    "The Gauntlet", "Knock-off Hermitcraft",
}

MASK = None


def render(name):
    global MASK
    if MASK is None:
        MASK = tile_mask()
    floating = name in NO_BG
    base = C() if floating else tile(*bg(name))
    if not floating:
        vignette(base)
    fn = SUBJECT.get(name)
    if fn:
        sub = fn(None)
        sub.shade()
        sub.ao()
        sub.outline()
        base.img.alpha_composite(sub.img)
    if not floating:
        # AA blends a background pixel toward the ink. With no background there is nothing to
        # blend with, and stair steps on a free-standing sprite are correct pixel art anyway.
        antialias(base.img)
        base.img.putalpha(ImageChops.multiply(base.img.split()[3], MASK))
    return base.img.resize((G * SCALE, G * SCALE), Image.NEAREST)


# ---------------------------------------------------------------- prism

def instances():
    if not os.path.isdir(INSTANCES):
        return []
    return [n for n in sorted(os.listdir(INSTANCES))
            if os.path.isfile(os.path.join(INSTANCES, n, "instance.cfg"))]


def safe_key(name):
    return "hub_" + re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()


def set_icon_key(inst, key):
    cfg = os.path.join(INSTANCES, inst, "instance.cfg")
    lines = io.open(cfg, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        if l.startswith("iconKey="):
            lines[i] = "iconKey=" + key
            break
    else:
        for i, l in enumerate(lines):
            if l.startswith("[General]"):
                lines.insert(i + 1, "iconKey=" + key)
                break
    io.open(cfg, "w", encoding="utf-8", newline="\n").write("\n".join(lines))


def main():
    install = "--install" in sys.argv
    sheet = "--sheet" in sys.argv
    only = None
    if "--only" in sys.argv:
        i = sys.argv.index("--only")
        if i + 1 < len(sys.argv):
            only = sys.argv[i + 1]

    os.makedirs(OUT, exist_ok=True)
    names = [n for n in instances() if n != "Kewz's Cobblemon"]   # his icon is his
    if only:
        names = [n for n in names if n == only] or [only]
    if not names:
        print("no instances found")
        return 1

    if install:
        import subprocess
        try:
            tl = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
            if "javaw.exe" in tl or "prismlauncher.exe" in tl:
                print("Prism or a game is running - close both, or instance.cfg is overwritten.")
                return 1
        except Exception:
            pass

    made = []
    for name in names:
        img = render(name)
        key = safe_key(name)
        img.save(os.path.join(OUT, key + ".png"))
        made.append((name, img))
        print("  %-24s %s" % (name[:24], "ok" if name in SUBJECT else "NO SUBJECT"))
        if install:
            os.makedirs(ICONS, exist_ok=True)
            img.save(os.path.join(ICONS, key + ".png"))
            set_icon_key(name, key)

    if sheet and made:
        cell, cols, strip = 236, 4, 56
        rows = (len(made) + cols - 1) // cols
        cs = Image.new("RGBA", (cell * cols, cell * rows + strip), (248, 248, 251, 255))
        for i, (_n, im) in enumerate(made):
            t = im.resize((cell - 16, cell - 16), Image.NEAREST)
            cs.paste(t, ((i % cols) * cell + 8, (i // cols) * cell + 8), t)
        for i, (_n, im) in enumerate(made):      # the 32px strip that decides legibility
            t = im.resize((32, 32), Image.LANCZOS)
            cs.paste(t, (14 + i * 40, cell * rows + 12), t)
        cs.save(os.path.join(OUT, "_contact.png"))
        print("\ncontact sheet: tools/_pixel/_contact.png")

    print("")
    print(("installed and iconKey set on %d" % len(made)) if install
          else ("rendered %d to %s" % (len(made), OUT)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
