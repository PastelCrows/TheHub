# -*- coding: utf-8 -*-
"""Can a world built in one instance be opened in another? Compares the datapack-side registries.

WHY. The region project (items 24-28) needs a terrain sculpting tool, and the best one the fleet
owns is **Axiom 6.1.3**, in `Creative Maximum`. Axiom is **Fabric-only** - confirmed from its
Modrinth platform listing - and the region's destination (`Cobblemon NeoForge`, `The Hub`) is
NeoForge. Both are Minecraft **1.21.1**, so the obvious move is: sculpt in the Fabric instance,
hand the world over, place mod structures on the NeoForge side.

That only works if the destination can read what the source wrote. Terrain blocks are the easy
part; the trap is **biomes and dimensions**, which modern chunks store as a palette of resource
location STRINGS. A chunk naming a biome the destination does not register does not silently
degrade - it fails to load.

THE DIRECTION MATTERS, and it is easy to get backwards. The requirement is not that the two
instances match. It is that everything the SOURCE can write is registered in the DESTINATION:

    source_biomes - destination_biomes == {}        -> safe to carry the world over
    destination_biomes - source_biomes != {}        -> fine, irrelevant, just unused capacity

So this prints a one-way subset test, not a diff. Extra mods on the destination are not a problem
and are not reported as one.

WHAT IT CANNOT SEE. Biomes, dimensions and worldgen registered in CODE rather than JSON. Most
biome mods ship JSON (it is the supported path), but a mod that registers biomes programmatically
is invisible here, so a clean report means "nothing found wrong", not "proven safe". The one real
authority for a live registry is `hubregdump`; this is the cheap static pass that comes first.

SCOPE. The first run reported NOT SAFE on 10 ids, and all ten were **End** content from Nullscape
- which the region project will never touch, because regions are Overworld. A checker that fails
a transfer over biomes the build can never place is the false-positive trap this project has paid
for five times, so `--dimension overworld` narrows the verdict to ids the Overworld can actually
name. The filter is by **provider**: a jar that ships its own `dimension/the_end.json` or
`dimension/the_nether.json` is an End or Nether mod, and its biomes are attributed there. That is
provenance, not proof - a mod could do both - so the full list is always still printed below the
verdict.

    python world_transfer_check.py --from "Creative Maximum" --to "Cobblemon NeoForge"
    python world_transfer_check.py --from "Creative Maximum" --to "The Hub" --dimension overworld
"""
import collections
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))

# Registries whose entries a saved chunk or level.dat can name by string.
KINDS = [
    ("biome",      r"^data/([^/]+)/worldgen/biome/(.+)\.json$"),
    ("dimension",  r"^data/([^/]+)/dimension/(.+)\.json$"),
    ("dim_type",   r"^data/([^/]+)/dimension_type/(.+)\.json$"),
]


VANILLA_END = {
    "minecraft:the_end", "minecraft:end_barrens", "minecraft:end_highlands",
    "minecraft:end_midlands", "minecraft:small_end_islands",
}
VANILLA_NETHER = {
    "minecraft:nether_wastes", "minecraft:crimson_forest", "minecraft:warped_forest",
    "minecraft:soul_sand_valley", "minecraft:basalt_deltas",
}


def collect(inst):
    """{kind: {id}} from every jar in an instance, plus the jar each id came from.

    Also returns, per jar, which non-Overworld dimension it overrides - the signal used to
    attribute its biomes to the End or the Nether rather than failing an Overworld transfer.
    """
    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    if not os.path.isdir(mods):
        return None, None, None
    out = collections.defaultdict(set)
    origin = {}
    jar_scope = {}
    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        names = z.namelist()
        for n in names:
            if re.search(r"/dimension/the_end\.json$", n):
                jar_scope[j] = "end"
            elif re.search(r"/dimension/the_nether\.json$", n) and j not in jar_scope:
                jar_scope[j] = "nether"
        for n in names:
            for kind, pat in KINDS:
                m = re.match(pat, n)
                if m:
                    rid = "%s:%s" % (m.group(1), m.group(2))
                    out[kind].add(rid)
                    origin.setdefault((kind, rid), j)
    return out, origin, jar_scope


def scope_of(rid, jar, jar_scope):
    """Which dimension can name this id? Vanilla names are certain; mod names go by provider."""
    if rid in VANILLA_END or rid.endswith(":the_end"):
        return "end"
    if rid in VANILLA_NETHER or rid.endswith(":the_nether"):
        return "nether"
    return jar_scope.get(jar, "overworld")


def main():
    src = dst = None
    if "--from" in sys.argv:
        src = sys.argv[sys.argv.index("--from") + 1]
    if "--to" in sys.argv:
        dst = sys.argv[sys.argv.index("--to") + 1]
    if not src or not dst:
        print(__doc__)
        return 2

    only = None
    if "--dimension" in sys.argv:
        only = sys.argv[sys.argv.index("--dimension") + 1].lower()

    a, a_from, a_scope = collect(src)
    b, _, _ = collect(dst)
    if a is None:
        print("no mods dir for source %r" % src)
        return 1
    if b is None:
        print("no mods dir for destination %r" % dst)
        return 1

    print("SOURCE      %s" % src)
    print("DESTINATION %s" % dst)
    print("SCOPE       %s\n" % (only if only else "all dimensions"))
    print("%-11s %8s %8s %9s" % ("registry", "source", "dest", "missing"))
    print("-" * 42)

    blockers = collections.defaultdict(list)
    out_of_scope = collections.defaultdict(list)
    for kind, _ in KINDS:
        miss = a[kind] - b[kind]
        print("%-11s %8d %8d %9d" % (kind, len(a[kind]), len(b[kind]), len(miss)))
        for rid in sorted(miss):
            jar = a_from[(kind, rid)]
            sc = scope_of(rid, jar, a_scope)
            row = "%-9s %s %s" % (kind, rid, "" if sc == "overworld" else "[%s]" % sc)
            if only and sc != only:
                out_of_scope[jar].append(row)
            else:
                blockers[jar].append(row)

    print()
    if not blockers:
        print("SAFE for %s. Everything %r can write into a %s chunk is registered in %r."
              % (only or "all dimensions", src, only or "any", dst))
        if out_of_scope:
            n = sum(len(v) for v in out_of_scope.values())
            print("\n%d id(s) differ outside that scope and are therefore harmless here:" % n)
            for j in sorted(out_of_scope):
                print("  %-44s %d id(s)" % (j[:44], len(out_of_scope[j])))
            print("They matter only if a build ever happens in that dimension. If you want the")
            print("question gone for good, drop those mods from the sculpting instance.")
        print("\nStill not proven: anything registered in code rather than JSON. Confirm by")
        print("opening a transferred world once and watching the log for unknown-biome errors.")
        return 0

    print("NOT SAFE. %d id(s) the source can write are absent from the destination:\n"
          % sum(len(v) for v in blockers.values()))
    for j in sorted(blockers):
        print("  %s" % j)
        for e in sorted(blockers[j])[:10]:
            print("      %s" % e)
        if len(blockers[j]) > 10:
            print("      ... and %d more" % (len(blockers[j]) - 10))
    print("\nTwo fixes, either works:")
    print("  * add the offending mod to the destination, or")
    print("  * remove it from the source so it can never place those biomes.")
    print("The second is usually right for a build instance: a sculpting instance wants FEWER")
    print("worldgen mods than its destination, not more.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
