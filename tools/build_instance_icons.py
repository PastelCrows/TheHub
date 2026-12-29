# -*- coding: utf-8 -*-
"""Render a themed icon for every Prism instance.

HOW THIS ARRIVED HERE. The first version copied the GEOMETRY of the supplied reference - Kewz's
Cobblemon icon - and recoloured it sixteen times. That shape is a pokeball built from isometric
blocks; it is a Cobblemon icon and it means nothing on Lost Cities. The brief was the LOOK, not
the shape. The second version drew sixteen different subjects but rendered them flat, which read
as papery at any size.

SUBJECTS are one per pack, each a thing you can name in a word: a ghast, an eye, a creeper, a
lantern on a post.

STYLE - one house treatment on all sixteen, which is what makes them a set when no two shapes
match:

  * a rounded-square container with a soft radial lift, so the subject sits on something.
    A rounded square and NOT a hexagon: the hexagon is Kewz's mark, and reusing it would make
    our packs look like forks of his
  * one outline colour and weight on every form
  * every fill is a vertical gradient, lit from above
  * per form: a contact shadow under it, an inner shadow just inside its edge for thickness,
    and a TOP HIGHLIGHT along its upper edge

That highlight is the piece that was missing. Gradient and shading alone still read as printed
shapes; the lit edge where the light actually lands is what makes a form read as a solid object.

    python build_instance_icons.py                 # render to tools/_icons
    python build_instance_icons.py --sheet         # also write a contact sheet
    python build_instance_icons.py --install       # copy to Prism and set iconKey
    python build_instance_icons.py --only "The Hub"
"""
import io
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
OUT = os.path.join(HERE, "_icons")
PRISM = os.path.expandvars(r"%APPDATA%\PrismLauncher")
ICONS = os.path.join(PRISM, "icons")
INSTANCES = os.path.join(PRISM, "instances")

SS = 2
SIZE = 512
W = SIZE * SS
INK = (0x20, 0x1C, 0x29)
STROKE = int(W * 0.019)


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


# ---------------------------------------------------------------- effects

def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def L(fn):
    """One mask layer from a draw callback.

    Subjects are built as MASKS rather than as pixels, so the whole house style can be changed
    in one place without touching a single drawing.
    """
    img = layer()
    fn(ImageDraw.Draw(img))
    return img


def vgrad(top, bottom):
    g = Image.new("RGB", (1, W))
    px = g.load()
    for y in range(W):
        px[0, y] = mix(top, bottom, y / (W - 1.0))
    return g.resize((W, W), Image.BILINEAR).convert("RGBA")


def fill(mask, top, bottom):
    out = layer()
    out.paste(vgrad(top, bottom), (0, 0), mask.split()[3])
    return out


def contact_shadow(mask, dy, blur, opacity=100):
    a = mask.split()[3].point(lambda v: opacity if v else 0)
    sh = layer()
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = layer()
    out.paste(sh, (int(W * 0.005), int(dy)))
    return out


def inner_shadow(mask, blur, opacity=90):
    a = mask.split()[3]
    rim = ImageChops.subtract(a, a.filter(ImageFilter.GaussianBlur(blur)))
    out = layer()
    out.putalpha(rim.point(lambda v: int(v * opacity / 255)))
    return out


def top_highlight(mask, blur, opacity=125):
    """A lit band along the upper edge, got by subtracting the mask from a copy nudged DOWN,
    which leaves exactly the top lip of the form."""
    a = mask.split()[3]
    down = Image.new("L", (W, W), 0)
    down.paste(a, (0, int(W * 0.015)))
    lip = ImageChops.subtract(a, down).filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", (W, W), (255, 255, 255, 0))
    out.putalpha(lip.point(lambda v: int(v * opacity / 255)))
    return out


def outline(mask, width=None, colour=INK):
    width = width or STROKE
    a = mask.split()[3]
    grown = a
    for _ in range(max(1, width // 2)):
        grown = grown.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", (W, W), tuple(colour) + (0,))
    out.putalpha(ImageChops.subtract(grown, a))
    return out


def paint(img, layers):
    for mask, colour in layers:
        col = rgb(colour)
        img.alpha_composite(contact_shadow(mask, W * 0.015, W * 0.010))
        img.alpha_composite(fill(mask, light(col, 0.26), dark(col, 0.16)))
        img.alpha_composite(inner_shadow(mask, W * 0.010))
        img.alpha_composite(top_highlight(mask, W * 0.006))
        img.alpha_composite(outline(mask))
    return img


def container(bg):
    img = layer()
    m, r = W * 0.05, int(W * 0.255)
    ImageDraw.Draw(img).rounded_rectangle([m, m, W - m, W - m], radius=r,
                                          fill=rgb(bg) + (255,))
    glow = Image.new("L", (W, W), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.14, W * 0.06, W * 0.86, W * 0.80], fill=72)
    glow = glow.filter(ImageFilter.GaussianBlur(W * 0.09))
    lift = Image.new("RGBA", (W, W), (255, 255, 255, 0))
    lift.putalpha(glow)
    shaped = layer()
    shaped.paste(lift, (0, 0), img.split()[3])
    img.alpha_composite(shaped)
    img.alpha_composite(outline(img, int(STROKE * 2.0)))
    return img


# ---------------------------------------------------------------- drawing shorthands

def rr(d, x0, y0, x1, y1, r=0.03):
    d.rounded_rectangle([W * x0, W * y0, W * x1, W * y1], radius=W * r, fill=(255,) * 4)


def ell(d, x0, y0, x1, y1):
    d.ellipse([W * x0, W * y0, W * x1, W * y1], fill=(255,) * 4)


def pg(d, pts):
    d.polygon([(W * x, W * y) for x, y in pts], fill=(255,) * 4)


def clip(mask, to):
    """mask AND to - used where a form has to stay inside another one."""
    return ImageChops.multiply(mask, to)


# ---------------------------------------------------------------- subjects

def s_hub(p):
    """Twelve spokes off a core: one per arch in the hall, eleven live and one sealed."""
    _dark, gold = p
    c, R, nr = W * 0.5, W * 0.335, W * 0.050
    ang = [math.radians(a) for a in range(0, 360, 30)]
    spokes = L(lambda d: [d.line([(c, c), (c + R * math.cos(a), c + R * math.sin(a))],
                                 fill=(255,) * 4, width=int(W * 0.022)) for a in ang])
    nodes = L(lambda d: [d.ellipse([c + R * math.cos(a) - nr, c + R * math.sin(a) - nr,
                                    c + R * math.cos(a) + nr, c + R * math.sin(a) + nr],
                                   fill=(255,) * 4) for a in ang])
    core = L(lambda d: ell(d, .365, .365, .635, .635))
    eye = L(lambda d: ell(d, .440, .440, .560, .560))
    return [(spokes, dark(gold, .38)), (nodes, gold), (core, dark(gold, .22)),
            (eye, light(gold, .48))]


def s_cobblemon(p):
    """A pokeball - the one pack where the reference's own subject is the right answer."""
    red, white = p
    ball = L(lambda d: ell(d, .18, .18, .82, .82))
    top = L(lambda d: d.pieslice([W * .18, W * .18, W * .82, W * .82], 180, 360,
                                 fill=(255,) * 4))
    band = clip(L(lambda d: rr(d, 0, .455, 1, .545, .004)), ball)
    btn = L(lambda d: ell(d, .415, .415, .585, .585))
    core = L(lambda d: ell(d, .452, .452, .548, .548))
    return [(ball, white), (top, red), (band, "#332C3C"), (btn, white),
            (core, light(red, .12))]


def s_skyblock(p):
    """A floating island: rock underside, grass cap, one two-tier tree."""
    _sky, grass = p
    # Chunkier rock and a shorter canopy, so the trunk has somewhere to be visible: at the
    # first sizing the canopy hung over it and the tree looked detached from the island.
    rock = L(lambda d: pg(d, [(.215, .565), (.785, .565), (.670, .720), (.525, .860),
                              (.370, .740)]))
    trunk = L(lambda d: rr(d, .458, .315, .542, .560, .012))
    cap = L(lambda d: rr(d, .205, .488, .795, .592, .030))
    # wider tiers: narrow ones stacked into something that read as an arrow, not a tree
    low = L(lambda d: pg(d, [(.50, .185), (.735, .360), (.265, .360)]))
    up = L(lambda d: pg(d, [(.50, .088), (.690, .240), (.310, .240)]))
    return [(rock, "#8A5A33"), (trunk, "#7A5230"), (cap, grass),
            (low, dark(grass, .16)), (up, light(grass, .12))]


def s_caveblock(p):
    """A cave mouth with stalactites and a wall torch.

    The ore dots are gone. Ores do not generate in Caveblock by design - the pack hands you a
    cobble generator instead - so speckling the walls with ore was the icon telling a lie about
    the pack. Stalactites say cave just as fast and are true.
    """
    stone, flame = p
    # Three attempts to show the cave as a wall or as an interior both failed the same way: a
    # grey rock and a grey hole look identical, so one reads as a dome and the other as a jaw.
    # What a cave icon needs is a SILHOUETTE - a rock mound against the open background - with
    # the dark opening cut into it. Then the eye knows instantly which part is solid.
    mound = L(lambda d: pg(
        d, [(.065, .840)] +
        [(.065 + .87 * (k / 48.0), .840 - .485 * math.sin(math.pi * (k / 48.0)) ** .42)
         for k in range(49)] + [(.935, .840)]))
    # Run the opening past the base and clip it to the mound, so its bottom corners are square
    # and it sits ON the ground. Left whole, the rounded rect was an egg floating in a hill.
    mouth = clip(L(lambda d: rr(d, .360, .440, .624, .960, .132)), mound)
    tites = clip(L(lambda d: [pg(d, [(x, .43), (x + .098, .43), (x + .049, y)])
                              for x, y in ((.372, .600), (.506, .562))]), mouth)
    torch = L(lambda d: rr(d, .712, .612, .768, .800, .020))
    # a teardrop, not the pentagon that read as an arrowhead
    fl = L(lambda d: pg(d, [(.740, .430), (.776, .492), (.793, .554), (.780, .607),
                            (.740, .628), (.700, .607), (.687, .554), (.704, .492)]))
    core = L(lambda d: pg(d, [(.740, .506), (.762, .558), (.755, .600),
                              (.725, .600), (.718, .558)]))
    return [(mound, stone), (mouth, dark(stone, .78)), (tites, light(stone, .05)),
            (torch, "#7A5230"), (fl, flame), (core, light(flame, .50))]


def s_oceanblock(p):
    """A palm on a sandbar in open water."""
    water, sand = p
    sea = L(lambda d: rr(d, .14, .52, .86, .85, .05))
    isle = L(lambda d: pg(
        d, [(.27, .715)] +
        [(.27 + .46 * (k / 32.0), .715 - .125 * math.sin(math.pi * (k / 32.0)))
         for k in range(33)] + [(.73, .715)]))
    trunk = L(lambda d: pg(d, [(.478, .675), (.522, .675), (.572, .385), (.528, .382)]))
    fronds = L(lambda d: [ell(d, .545 + dx - .105, .378 + dy - .052,
                              .545 + dx + .105, .378 + dy + .052)
                          for dx, dy in ((-.125, .015), (.125, .015), (0, -.05))])
    return [(sea, water), (isle, sand), (trunk, "#7A5230"), (fronds, "#4FA85E")]


def s_onechunk(p):
    """One chunk: a tall column of ground, the way a 16x16 reads from a distance."""
    grass, dirt = p
    body = L(lambda d: rr(d, .325, .215, .675, .85, .030))
    cap = L(lambda d: rr(d, .325, .215, .675, .335, .030))
    strata = L(lambda d: [rr(d, .325, y, .675, y + .024, .004) for y in (.475, .635)])
    return [(body, dirt), (cap, grass), (strata, dark(dirt, .42))]


def s_oneblock(p):
    """One block. Just the one."""
    grass, dirt = p
    body = L(lambda d: rr(d, .225, .315, .775, .815, .045))
    cap = L(lambda d: rr(d, .225, .315, .775, .455, .045))
    return [(body, dirt), (cap, grass)]


def s_netherbound(p):
    """A ghast."""
    body = L(lambda d: rr(d, .195, .155, .805, .615, .135))
    tent = L(lambda d: [rr(d, .255 + i * .125, .56, .325 + i * .125,
                           .70 + (i % 2) * .095, .030) for i in range(4)])
    eyes = L(lambda d: [rr(d, .322 + i * .218, .315, .438 + i * .218, .398, .014)
                        for i in range(2)])
    mouth = L(lambda d: rr(d, .408, .458, .592, .528, .014))
    return [(tent, "#D4CEC4"), (body, "#EFEBE4"), (eyes, "#241F2C"), (mouth, "#241F2C")]


def s_lostcities(p):
    """A ruined skyline, with a faded row behind it for depth."""
    concrete, moss = p
    base = .82
    near = ((.195, .45, .135), (.350, .265, .145), (.520, .49, .13), (.670, .355, .135))
    far = ((.145, .395, .105), (.295, .315, .095), (.600, .365, .115), (.760, .44, .095))
    back = L(lambda d: [rr(d, x, t, x + w, base, .008) for x, t, w in far])
    front = L(lambda d: [rr(d, x, t, x + w, base, .010) for x, t, w in near])
    win = L(lambda d: [d.rectangle([W * (x + dx), W * (t + .055 + r * .080),
                                    W * (x + dx + .032), W * (t + .097 + r * .080)],
                                   fill=(255,) * 4)
                       for x, t, w in near
                       for dx in (.028, .076) if dx + .032 <= w
                       for r in range(max(0, int((base - t) / .080) - 1))])
    # one tower sheared off, moss over another: bars alone read as a bar chart
    scar = L(lambda d: (pg(d, [(.350, .265), (.495, .265), (.495, .325),
                               (.425, .292), (.350, .340)]),
                        rr(d, .670, .355, .805, .405, .008)))
    return [(back, light(concrete, .42)), (front, concrete),
            (win, dark(concrete, .58)), (scar, moss)]


def s_survival(p):
    """A creeper."""
    grass, _wood = p
    head = L(lambda d: rr(d, .215, .19, .785, .81, .045))
    eyes = L(lambda d: [rr(d, .300 + i * .250, .345, .440 + i * .250, .485, .012)
                        for i in range(2)])
    mouth = L(lambda d: (rr(d, .412, .490, .588, .630, .012),
                         rr(d, .340, .558, .440, .722, .012),
                         rr(d, .560, .558, .660, .722, .012)))
    return [(head, grass), (eyes, "#1C2A1A"), (mouth, "#1C2A1A")]


def s_gauntlet(p):
    """A dented, cracked shield - it is a run-based combat gauntlet, so it should look used."""
    blood, brass = p
    pts = [(.26, .19), (.74, .19), (.74, .51)]
    pts += [(.74 - .24 * (k / 24.0), .51 + .31 * math.sin((k / 24.0) * math.pi / 2))
            for k in range(25)]
    pts += [(.50 - .24 * (k / 24.0), .82 - .31 * math.sin((k / 24.0) * math.pi / 2))
            for k in range(25)]
    shield = L(lambda d: pg(d, pts))
    # Two bites, both small. The first version took the whole top-right corner off, which left
    # a four-sided shape that read as a pennant rather than as a damaged shield.
    shield = ImageChops.subtract(shield, L(lambda d: ell(d, .705, .215, .820, .330)))
    shield = ImageChops.subtract(shield, L(lambda d: ell(d, .232, .128, .316, .212)))
    # A full-height crack straight down the middle, outlined, became a thick dark bar with a
    # round boss on it: a sword on a banner. Keep the damage off-centre and short.
    crack = L(lambda d: pg(d, [(.322, .455), (.372, .560), (.330, .620), (.392, .735),
                               (.352, .742), (.286, .618), (.330, .556), (.292, .458)]))
    boss = L(lambda d: ell(d, .423, .383, .577, .537))
    rivet = L(lambda d: [ell(d, x - .022, y - .022, x + .022, y + .022)
                         for x, y in ((.318, .258), (.648, .598))])
    return [(shield, brass), (crack, dark(brass, .62)), (boss, blood),
            (rivet, dark(brass, .30))]


def s_horror(p):
    """One eye, open in the dark. An ellipse reads as a lens cap; the almond reads as an eye."""
    dusk, blood = p
    lid = L(lambda d: pg(
        d, [(.13 + .74 * (k / 40.0), .50 - .175 * math.sin(math.pi * (k / 40.0)))
            for k in range(41)] +
           [(.87 - .74 * (k / 40.0), .50 + .175 * math.sin(math.pi * (k / 40.0)))
            for k in range(41)]))
    iris = L(lambda d: ell(d, .392, .342, .608, .658))
    # A slit, not an oval: the oval read as a printed letter O sitting in a red ring.
    pup = L(lambda d: ell(d, .472, .368, .528, .632))
    glint = L(lambda d: ell(d, .418, .388, .458, .428))
    return [(lid, light(dusk, .72)), (iris, blood), (pup, "#171220"), (glint, "#FFFFFF")]


def palette_grid(swatches):
    """A full inventory - the creative-mode answer.

    Minecraft ships no creative icon. Of the four things people actually recognise as creative
    mode - the full inventory, infinite supply, flight, instant building - only the full
    inventory survived being drawn at 32px, so all three creative packs share it and are told
    apart by colour cast: warm for Forge, cool for Modern, full spectrum for Maximum.
    """
    def make(_p):
        out = [(L(lambda d: rr(d, .145, .145, .855, .855, .060)), "#F6F4F7")]
        for i, c in enumerate(swatches):
            gx, gy = i % 3, i // 3
            out.append((L(lambda d, gx=gx, gy=gy: rr(
                d, .225 + gx * .190, .225 + gy * .190,
                .375 + gx * .190, .375 + gy * .190, .020)), c))
        return out
    return make


def s_hermitcraft(p):
    """A lantern on a wooden post.

    The first version drew an iron cage with vertical bars and read as a parking meter. A
    lantern is a glowing body between two dark iron plates, with a handle on top - the light
    has to be the biggest thing in it.
    """
    green, gold = p
    # Narrow it. At the first width the hood was wider than it was tall and the whole thing
    # read as a bedside lamp; a lamp POST is tall and slim.
    base = L(lambda d: rr(d, .352, .810, .648, .878, .024))
    post = L(lambda d: rr(d, .468, .372, .532, .820, .016))
    handle = L(lambda d: rr(d, .474, .058, .526, .116, .024))
    hood = L(lambda d: pg(d, [(.372, .198), (.628, .198), (.576, .104), (.424, .104)]))
    glow = L(lambda d: rr(d, .398, .188, .602, .392, .034))
    tray = L(lambda d: rr(d, .382, .380, .618, .436, .018))
    return [(base, "#6E4728"), (post, "#8A5A33"), (handle, dark(green, .45)),
            (glow, gold), (hood, dark(green, .30)), (tray, dark(green, .30))]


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
    "Knock-off Hermitcraft": s_hermitcraft,
    "Creative Forge": palette_grid(["#E8832E", "#F2B33D", "#C06028", "#8C97A3", "#EFA94C",
                                    "#A8672E", "#D9D2C6", "#E8832E", "#6E7A8A"]),
    "Creative Modern": palette_grid(["#3D8FD6", "#6FB6E8", "#2E6FA8", "#DCE6EF", "#4FA8E0",
                                     "#8FC9F0", "#B2C6D8", "#3D8FD6", "#EAF0F6"]),
    "Creative Maximum": palette_grid(["#E8564C", "#F2B33D", "#7FC24A", "#3D8FD6", "#9B6BE8",
                                      "#3FC9A5", "#E8832E", "#D6D2DA", "#5BC8F5"]),
}

# (two subject colours, container background)
THEME = {
    "The Hub":               (("#2E2142", "#F2B33D"), "#6E49C6"),
    "Cobblemon NeoForge":    (("#E8564C", "#F7F5F8"), "#F3E7D6"),
    "Skyblock":              (("#5BC8F5", "#7FC24A"), "#DCF2FA"),
    "Caveblock":             (("#8C8FA3", "#F0A93C"), "#E3E1E8"),
    "Oceanblock":            (("#2196B0", "#EBD9A3"), "#D6EFF2"),
    "One Chunk":             (("#7FC24A", "#A9743F"), "#EAF4DC"),
    "One Block":             (("#7FC24A", "#A9743F"), "#EDE6F8"),
    "Netherbound":           (("#5A2A24", "#F2642E"), "#3C2026"),
    "Lost Cities":           (("#A7AFB8", "#4E8C63"), "#E4E7EA"),
    "Survival":              (("#5FBF55", "#9A6637"), "#EDF2E2"),
    "The Gauntlet":          (("#B8342F", "#D9A93C"), "#F2E6D2"),
    "Horror":                (("#6B5A82", "#C0392B"), "#241E2E"),
    "Creative Forge":        (("#E8832E", "#8C97A3"), "#EFE7DD"),
    "Creative Modern":       (("#3D8FD6", "#FFFFFF"), "#E6EDF4"),
    "Creative Maximum":      (("#9B6BE8", "#3FC9A5"), "#F0ECF8"),
    "Knock-off Hermitcraft": (("#3F9E63", "#F5CE5C"), "#EAF6EC"),
}
DEFAULT = (("#8A8FA3", "#C9C6D6"), "#ECECEF")


def container_clip():
    """The container silhouette, outline included.

    Every subject is clipped to this. Caveblock's hill ran past the tile's bottom corners and
    squared them off, so that one icon had a different outline from the other fifteen - which
    is exactly the kind of thing that stops a set looking like a set.
    """
    grow = int(STROKE * 2.0) // 2
    m, r = W * 0.05 - grow, int(W * 0.255) + grow
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle([m, m, W - m, W - m], radius=r, fill=255)
    return mask


CLIP = None


def render(name):
    global CLIP
    if CLIP is None:
        CLIP = container_clip()
    pal, bg = THEME.get(name, DEFAULT)
    img = container(bg)
    fn = SUBJECT.get(name)
    if fn:
        paint(img, fn(pal))
    img.putalpha(ImageChops.multiply(img.split()[3], CLIP))
    return img.resize((SIZE, SIZE), Image.LANCZOS)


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
    # Kewz's pack keeps his own icon: it is his, and it is the reference this set learned from.
    names = [n for n in instances() if n != "Kewz's Cobblemon"]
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
            t = im.resize((cell - 16, cell - 16), Image.LANCZOS)
            cs.paste(t, ((i % cols) * cell + 8, (i // cols) * cell + 8), t)
        for i, (_n, im) in enumerate(made):      # the 32px strip that decides legibility
            t = im.resize((32, 32), Image.LANCZOS)
            cs.paste(t, (14 + i * 40, cell * rows + 12), t)
        cs.save(os.path.join(OUT, "_contact.png"))
        print("\ncontact sheet: tools/_icons/_contact.png")

    print("")
    print(("installed and iconKey set on %d" % len(made)) if install
          else ("rendered %d to %s" % (len(made), OUT)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
