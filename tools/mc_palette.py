# -*- coding: utf-8 -*-
"""Pull real colour ramps out of Minecraft's own texture files.

WHY. The icon colours were being chosen by eye, and they were wrong - the ghast and the pokeball
most obviously. Minecraft's textures are right here in the client jar, so there is no reason to
guess: this reads the actual PNGs and reports, per texture, the colours that are actually in it,
ordered by how much of the texture they cover.

Grass and foliage are the exception and are deliberately NOT taken at face value. Their textures
are near-grey and get multiplied by a biome colormap at runtime, so the file colour is not what
you see in game - see the leaves-and-grass note in memory. For those this applies the plains
colormap value the same way the game does.

    python mc_palette.py                      # the textures the icons need
    python mc_palette.py --list ghast         # find texture paths matching a word
    python mc_palette.py --tex entity/ghast/ghast.png --n 8
"""
import io
import json
import os
import sys
import zipfile
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image
except ImportError:
    print("Pillow is required: python -m pip install pillow")
    raise SystemExit(1)

JAR = os.path.expandvars(
    r"%APPDATA%\PrismLauncher\libraries\com\mojang\minecraft"
    r"\1.21.1\minecraft-1.21.1-client.jar")
PRE = "assets/minecraft/textures/"

# Texture -> how many ramp steps the icons want from it.
WANTED = [
    ("entity/ghast/ghast.png", 5),
    ("block/grass_block_top.png", 4),
    ("block/grass_block_side.png", 4),
    ("block/dirt.png", 4),
    ("block/stone.png", 4),
    ("block/cobblestone.png", 4),
    ("block/sand.png", 4),
    ("block/oak_log.png", 4),
    ("block/oak_planks.png", 4),
    ("block/oak_leaves.png", 4),
    ("entity/creeper/creeper.png", 4),
    ("block/netherrack.png", 4),
    ("block/magma.png", 4),
    ("block/lantern.png", 5),
    ("block/torch.png", 4),
    ("block/iron_block.png", 4),
    ("block/deepslate.png", 4),
    ("block/light_gray_concrete.png", 3),
    ("block/gray_concrete.png", 3),
    ("block/gold_block.png", 4),
    ("block/amethyst_block.png", 4),
    ("block/redstone_block.png", 3),
    # water_still.png is GREYSCALE in the file: like grass it is multiplied by the biome's
    # water_color at runtime. That colour is not in the client jar and no biome JSON exists on
    # this machine to read it from, so the icons pick a water blue deliberately rather than
    # pretending it was measured.
    ("block/water_still.png", 4),
    ("gui/container/inventory.png", 6),
    ("block/mossy_cobblestone.png", 4),
    ("block/spruce_planks.png", 4),
    ("item/diamond.png", 4),
    ("block/purple_shulker_box.png", 4),
    ("block/barrel_side.png", 4),
    ("block/bricks.png", 4),
]

# Entity sheets carry grey padding and unused regions in the same file as the mob. Sampling
# those as if they were mob colour turned the creeper pale mint. For these, ignore near-grey
# pixels and keep only the ones that actually carry hue. NOT applied to the ghast, which is
# legitimately a neutral grey-white and would come back empty.
SATURATED = {"entity/creeper/creeper.png"}
SAT_MIN = 24

# Textures whose file colour is grey and only becomes green via the biome colormap.
TINTED = {
    "block/grass_block_top.png": "colormap/grass.png",
    "block/grass_block_side.png": "colormap/grass.png",
    "block/oak_leaves.png": "colormap/foliage.png",
}


def hx(c):
    return "#%02X%02X%02X" % tuple(c[:3])


def load(zf, path):
    with zf.open(PRE + path) as f:
        return Image.open(io.BytesIO(f.read())).convert("RGBA")


def colormap_sample(zf, path, temp=0.8, down=0.4):
    """The colormap pixel the game would use.

    Minecraft indexes these 256x256 maps by temperature and downfall, with downfall scaled by
    temperature, and the lower-right triangle unused. Plains is temperature 0.8, downfall 0.4.
    """
    img = load(zf, path)
    t = max(0.0, min(1.0, temp))
    d = max(0.0, min(1.0, down)) * t
    x = int((1.0 - t) * 255)
    y = int((1.0 - d) * 255)
    return img.getpixel((x, y))[:3]


def ramp(img, n, tint=None, saturated=False):
    """The n most common opaque colours, darkest first, optionally biome-tinted.

    `saturated` drops near-grey pixels, for entity sheets whose unused regions are grey.
    """
    px = [p for p in img.getdata() if p[3] > 128]
    if saturated:
        px = [c for c in px if max(c[:3]) - min(c[:3]) >= SAT_MIN]
    if not px:
        return []
    if tint:
        px = [(c[0] * tint[0] // 255, c[1] * tint[1] // 255, c[2] * tint[2] // 255, 255)
              for c in px]
    common = Counter(px).most_common(40)
    # Spread the picks across the brightness range rather than taking the top n, which on a
    # low-contrast texture returns n near-identical colours.
    common.sort(key=lambda kv: sum(kv[0][:3]))
    if len(common) <= n:
        picks = [c for c, _ in common]
    else:
        step = (len(common) - 1) / float(n - 1) if n > 1 else 0
        picks = [common[int(round(i * step))][0] for i in range(n)]
    return [hx(c) for c in picks]


def main():
    if not os.path.isfile(JAR):
        print("client jar not found: " + JAR)
        return 1
    zf = zipfile.ZipFile(JAR)

    if "--list" in sys.argv:
        i = sys.argv.index("--list")
        word = sys.argv[i + 1].lower() if i + 1 < len(sys.argv) else ""
        hits = [n[len(PRE):] for n in zf.namelist()
                if n.startswith(PRE) and n.endswith(".png") and word in n.lower()]
        for h in sorted(hits)[:80]:
            print("  " + h)
        print("\n%d match" % len(hits))
        return 0

    if "--tex" in sys.argv:
        i = sys.argv.index("--tex")
        tex = sys.argv[i + 1]
        n = 6
        if "--n" in sys.argv:
            n = int(sys.argv[sys.argv.index("--n") + 1])
        print(tex)
        print("  " + "  ".join(ramp(load(zf, tex), n, None, tex in SATURATED)))
        return 0

    out = {}
    for tex, n in WANTED:
        try:
            img = load(zf, tex)
        except KeyError:
            print("  MISSING  " + tex)
            continue
        tint = None
        if tex in TINTED:
            tint = colormap_sample(zf, TINTED[tex])
        key = os.path.splitext(os.path.basename(tex))[0]
        out[key] = ramp(img, n, tint, tex in SATURATED)
        note = "  (biome-tinted %s)" % hx(tint) if tint else ""
        print("  %-26s %s%s" % (key, "  ".join(out[key]), note))

    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mc_palette.json")
    io.open(dest, "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=2, sort_keys=True))
    print("\nwrote " + dest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
