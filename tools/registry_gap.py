# -*- coding: utf-8 -*-
"""Every namespace Kewz's server registers ANYWHERE, against what our instance provides.

WHY THIS REPLACES THE ITEM-COUNT VERSION. Item 58 measured the gap off his server's `item`
registry, which closed 23 namespaces and read as near-complete. It was not: a mod that registers
no items is invisible to that method. Chasing his audio turned up `presencefootsteps` (455 sound
events) and `leahs-immersive-thunder` (10) - both real mods we lack, neither of which appears in
an item diff because neither adds an item.

So this reads **all 145 registries** out of the `hubregdump` capture and unions the namespaces,
then subtracts every namespace our instance provides anything for. Sound mods, QoL mods, pure
worldgen mods and anything else that registers only non-item content shows up here and nowhere
else.

Each remaining namespace is reported with the registries it appears in, because that is what
tells you what kind of mod it is - `sound_event` only means an audio mod, `attribute` plus
`mob_effect` means mechanics, `worldgen/biome` means terrain.

    python registry_gap.py
    python registry_gap.py --dump <path to registries json>
"""
import collections
import io
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
DEFAULT_DUMP = os.path.join(ROOT, "reference", "kewz-server-registries-20261106.json")

# Namespaces that are never a mod to go and install, each for a measured reason.
IGNORE = {
    "minecraft", "c", "forge", "neoforge", "fabric",
    # `cobblemon_battle_extras` ships under this placeholder namespace and we run that mod.
    "modid",
    # Minecraft's own command library, not a mod.
    "brigadier",
    # Libraries that exist only inside the FABRIC builds of mods we run on NeoForge - found by
    # searching his nested jars: `porting_lib` comes from sophisticatedcore's nine bundled
    # modules, `team_reborn_energy` from ftb-quests, oritech, poke-power and sophisticatedcore.
    # Our NeoForge builds use NeoForge's own capability and energy APIs instead, so these
    # namespaces legitimately cannot exist on our side. A loader difference, not a gap.
    "porting_lib", "team_reborn_energy",
}


def norm(x):
    return (x or "").lower().replace("-", "_")


def ours_provided():
    """Every modId and content namespace our instance supplies, nested jars included."""
    out = set()

    def walk(data):
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
        except Exception:
            return
        try:
            t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
            for blk in re.split(r"^\s*\[\[mods\]\]", t, flags=re.M)[1:]:
                blk = re.split(r"^\s*\[\[", blk, flags=re.M)[0]
                m = re.search(r'modId\s*=\s*"([^"]+)"', blk)
                if m:
                    out.add(norm(m.group(1)))
        except Exception:
            pass
        try:
            d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
            if d.get("id"):
                out.add(norm(d["id"]))
            for p in d.get("provides", []) or []:
                out.add(norm(str(p)))
        except Exception:
            pass
        for n in z.namelist():
            if n.endswith(".jar") and n.startswith(("META-INF/jarjar/", "META-INF/jars/")):
                try:
                    walk(z.read(n))
                except Exception:
                    pass
            m = re.match(r"(?:data|assets)/([^/]+)/", n)
            if m:
                out.add(norm(m.group(1)))

    for j in sorted(os.listdir(MODS)):
        if j.endswith(".jar"):
            walk(io.open(os.path.join(MODS, j), "rb").read())
    for sub in ("resourcepacks", "datapacks"):
        d = os.path.join(os.path.dirname(MODS), sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p) and f.lower().endswith((".zip", ".jar")):
                walk(io.open(p, "rb").read())
    return out


def main():
    dump = DEFAULT_DUMP
    if "--dump" in sys.argv:
        dump = sys.argv[sys.argv.index("--dump") + 1]
    if not os.path.isfile(dump):
        print("no registry dump at %s - run hubregdump on a live join first" % dump)
        return 1
    regs = json.load(io.open(dump, encoding="utf-8"))["registries"]

    where = collections.defaultdict(set)      # namespace -> registries it appears in
    counts = collections.Counter()            # namespace -> total ids
    for key, ids in regs.items():
        short = key.split("/", 1)[-1].rstrip("]") if "/" in key else key
        short = short.replace("minecraft:", "")
        for i in ids:
            ns = i.split(":")[0]
            if ns in IGNORE:
                continue
            where[ns].add(short)
            counts[ns] += 1

    have = ours_provided()
    missing = sorted((ns for ns in where if norm(ns) not in have),
                     key=lambda n: -counts[n])

    print("his server registers content under %d namespaces (across %d registries)"
          % (len(where), len(regs)))
    print("our instance provides %d modIds/namespaces" % len(have))
    print("\nnamespaces we provide NOTHING for: %d\n" % len(missing))
    print("%-34s %6s  %s" % ("namespace", "ids", "registries"))
    print("-" * 92)
    for ns in missing:
        rs = sorted(where[ns])
        print("%-34s %6d  %s" % (ns[:34], counts[ns], ", ".join(rs)[:48]))
    print("\ntotal ids behind the gap: %d" % sum(counts[n] for n in missing))
    print("\nA namespace seen only in `sound_event` is an audio mod; one in `worldgen/biome` is")
    print("terrain; one in `item`+`block` is content. That is the column to read before")
    print("deciding whether a gap is worth closing - an item-only diff misses the first two")
    print("entirely, which is why this tool exists.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
