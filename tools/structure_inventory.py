# -*- coding: utf-8 -*-
"""What buildable content do the installed mods already ship? Groundwork for the region project.

WHY. The region plan (items 24-28) is to hand-craft the traversable parts of 11 Pokemon regions
and let worldgen handle the borders and ocean - but explicitly **not** to hand-build the
structures:

    "the structures do not need hand crafted top to bottom lol, just their placement and maybe
     their loot"

So the first question is what already exists. A gym that can be placed is an afternoon; a gym
that has to be built is a week, times eleven regions.

WHAT IT COUNTS. Three different things, which are easy to conflate:

  * **structures** - `worldgen/structure/*.json`, a thing worldgen can place on its own
  * **template pools** - `worldgen/template_pool/*.json`, jigsaw building blocks
  * **NBT pieces** - `structure/**.nbt`, the raw buildings, placeable by hand with
    `/place template` regardless of whether worldgen ever uses them

The third is the one that matters most here. A mod may ship two hundred `.nbt` buildings and
expose only a handful as worldgen structures; for hand-placing a town, every piece is usable.

Names are bucketed by keyword into the categories a Pokemon region needs. That is a rough guide,
not a classification - a file called `tower_3.nbt` could be anything - so counts are a shopping
list to look through, never an inventory to trust blindly.

    python structure_inventory.py
    python structure_inventory.py --instance "The Hub"
    python structure_inventory.py --category town
"""
import collections
import io
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))

# What a Pokemon region is made of, in the order a build would need it.
CATEGORIES = [
    ("town",      r"(village|town|city|hamlet|settlement|plaza|market|square)"),
    ("building",  r"(house|home|cottage|shop|inn|tavern|store|hut|cabin|barn|farm|stable)"),
    ("gym",       r"(gym|arena|dojo|coliseum|colosseum|stadium|amphitheater|battle)"),
    ("civic",     r"(center|centre|hall|lab|library|museum|school|hospital|station|office)"),
    ("cave",      r"(cave|cavern|mine|grotto|tunnel|underground|den|burrow)"),
    ("ruin",      r"(ruin|temple|shrine|monument|tomb|crypt|sanctum|altar|pyramid|obelisk)"),
    ("tower",     r"(tower|spire|lighthouse|windmill|watchtower|keep|castle|fort)"),
    ("water",     r"(dock|pier|harbor|harbour|boat|ship|bridge|well|fountain|lake|island)"),
    ("route",     r"(road|path|route|gate|checkpoint|sign|fence|camp|rest)"),
    ("nature",    r"(tree|grove|garden|flower|bush|rock|boulder|geyser|waterfall)"),
]


def bucket(name):
    low = name.lower()
    for cat, pat in CATEGORIES:
        if re.search(pat, low):
            return cat
    return None


def main():
    inst = "Cobblemon NeoForge"
    if "--instance" in sys.argv:
        inst = sys.argv[sys.argv.index("--instance") + 1]
    want = None
    if "--category" in sys.argv:
        want = sys.argv[sys.argv.index("--category") + 1]

    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    if not os.path.isdir(mods):
        print("no mods dir for %r" % inst)
        return 1

    per_mod = collections.defaultdict(lambda: collections.Counter())
    cat_examples = collections.defaultdict(list)
    totals = collections.Counter()
    nbt_by_ns = collections.Counter()

    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r"^data/([^/]+)/worldgen/structure/(.+)\.json$", n)
            if m:
                per_mod[j]["structure"] += 1
                totals["structure"] += 1
                continue
            m = re.match(r"^data/([^/]+)/worldgen/template_pool/(.+)\.json$", n)
            if m:
                per_mod[j]["pool"] += 1
                totals["pool"] += 1
                continue
            m = re.match(r"^data/([^/]+)/structures?/(.+)\.nbt$", n)
            if m:
                ns, path = m.group(1), m.group(2)
                per_mod[j]["nbt"] += 1
                totals["nbt"] += 1
                nbt_by_ns[ns] += 1
                c = bucket(path)
                if c:
                    totals[c] += 1
                    if len(cat_examples[c]) < 6:
                        cat_examples[c].append("%s:%s" % (ns, path))

    print("%s\n" % inst)
    print("%-54s %9s %6s %6s" % ("mod", "nbt pieces", "struct", "pools"))
    print("-" * 80)
    rows = sorted(per_mod.items(), key=lambda kv: -kv[1]["nbt"])
    for j, c in rows:
        if c["nbt"] or c["structure"]:
            print("%-54s %9d %6d %6d" % (j[:54], c["nbt"], c["structure"], c["pool"]))
    print("\nTOTAL   %d nbt pieces, %d worldgen structures, %d template pools"
          % (totals["nbt"], totals["structure"], totals["pool"]))

    print("\n%-12s %7s  examples" % ("category", "pieces"))
    print("-" * 80)
    named = 0
    for cat, _ in CATEGORIES:
        if want and cat != want:
            continue
        named += totals[cat]
        print("%-12s %7d  %s" % (cat, totals[cat], ", ".join(cat_examples[cat])[:58]))
    print("\n%d of %d nbt pieces fall in a named category; the rest are unlabelled or"
          % (named, totals["nbt"]))
    print("named something a keyword does not catch - worth browsing, not worth trusting.")
    print("\nAnything here can be hand-placed with /place template regardless of whether its")
    print("mod exposes it to worldgen - which is the point for authored regions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
