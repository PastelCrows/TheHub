# -*- coding: utf-8 -*-
"""Make each standalone's DEFAULT world the right one, with no player choice involved.

These packs ship as presets: the player takes the defaults and should get the intended world.
So a gamemode that needs non-default terrain must change what the default IS, rather than add
a world type the player has to find in a menu.

HOW. The create-world screen starts on the world preset `minecraft:normal`. Overriding that
preset - `kubejs/data/minecraft/worldgen/world_preset/normal.json` - changes what the Default
button generates. Netherbound already does this (it even swaps the overworld and nether
dimension types), so the route is proven in this pack.

The Hub is the authority on what each gamemode's world should be: `hub/dimension/<x>.json`,
`<x>_nether.json` and `<x>_end.json`. This reads those three, copies across any hub-namespaced
noise settings they depend on, and writes the standalone a matching preset.

The per-pocket nether and end settings are NOT vanilla - they carry deliberate tweaks
(size_horizontal, size_vertical, sea_level, legacy_random_source) - so parity means carrying
them over too, not just the overworld.

    python ship_world_presets.py --dry      # show what would change
    python ship_world_presets.py            # write it
"""
import glob
import io
import json
import os
import shutil
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
HUB = os.path.join(PRISM, "The Hub", "minecraft")
HUB_DIM = os.path.join(HUB, "kubejs", "data", "hub", "dimension")
HUB_NS = os.path.join(HUB, "kubejs", "data", "hub", "worldgen", "noise_settings")

# instance -> (hub pocket name, namespace to write into)
#
# Only the two the audit found genuinely broken. The rest either already match, or get their
# world from a mod that does not go through the preset at all (SkyblockBuilder, OneBlock,
# Lost Cities) - and overriding minecraft:normal under those could fight the mod, so they are
# deliberately left alone until each one is checked individually.
TARGETS = [
    ("The Gauntlet", "gauntlet", "gauntlet"),
    ("Horror", "horror", "horror"),
    # Lost Cities needs NO preset to function - lostcities-common.toml maps
    # "minecraft:overworld=default", so the mod hooks the ordinary overworld and its existing
    # save is correct. The only gap against the Hub is large_biomes, plus the per-pocket
    # nether/end. Namespace is "lostcitiespack", not "lostcities", because the mod owns that
    # namespace and we should not be writing into it.
    # Verified headless (test_server.py --profile lc-large): with large_biomes the world still
    # produces LostCityWorldGenData.dat, i.e. cities still generate.
    ("Lost Cities", "lostcities", "lostcitiespack"),
    # Survival's overworld already matches (plain minecraft:overworld); this is purely to pick
    # up the Hub's tweaked nether and end terrain.
    ("Survival", "survival", "survival"),
]


# Packs whose world comes from a MOD preset rather than from a Hub pocket dimension.
#
# These were the worst of the lot: SkyblockBuilder and OneBlock each ship a world preset AND a
# tag that puts it in the world-type menu - but a tag only ADDS a menu entry, it does not change
# which one is selected. So Default gave a plain overworld and the pack simply did not work.
# It had already happened in practice: both of Oceanblock's saves are ordinary overworlds.
#
# The body is read out of the mod jar rather than hardcoded, so it cannot drift from the mod.
#
# Verified on a headless server before shipping (tools/test_server.py --profile sb-default):
# with this body installed as minecraft:normal and level-type left on minecraft:normal, the
# generated level.dat records skyblockbuilder:noise_based / skyblockbuilder:sky_overworld -
# identical to booting the mod's own preset id directly. That mattered because SkyblockBuilder's
# preset is `{"type": "skyblockbuilder:skyblock"}`, which is NOT the vanilla WorldPreset shape;
# LibX supplies the codec that accepts it.
FROM_MOD = [
    ("Skyblock", "SkyblockBuilder-*.jar",
     "data/skyblockbuilder/worldgen/world_preset/skyblock.json"),
    ("Caveblock", "SkyblockBuilder-*.jar",
     "data/skyblockbuilder/worldgen/world_preset/skyblock.json"),
    ("Oceanblock", "SkyblockBuilder-*.jar",
     "data/skyblockbuilder/worldgen/world_preset/skyblock.json"),
    ("One Chunk", "SkyblockBuilder-*.jar",
     "data/skyblockbuilder/worldgen/world_preset/skyblock.json"),
    ("One Block", "oneblock-*.jar",
     "data/oneblock/worldgen/world_preset/oneblock.json"),
]


def ship_from_mod(dry):
    for inst, jarpat, inner in FROM_MOD:
        mc = os.path.join(PRISM, inst, "minecraft")
        if not os.path.isdir(mc):
            print("%-12s MISSING INSTANCE" % inst)
            continue
        jars = glob.glob(os.path.join(mc, "mods", jarpat))
        if not jars:
            print("%-12s no jar matching %s" % (inst, jarpat))
            continue
        try:
            body = json.loads(zipfile.ZipFile(jars[0]).read(inner))
        except Exception as e:
            print("%-12s could not read %s from %s (%s)"
                  % (inst, inner, os.path.basename(jars[0]), e))
            continue
        out = os.path.join(mc, "kubejs", "data", "minecraft", "worldgen",
                           "world_preset", "normal.json")
        kind = body.get("type") or "dimensions map"
        print("%-12s <- %-28s  %s" % (inst, os.path.basename(jars[0]), kind))
        if dry:
            print("             would write %s" % out)
        else:
            jdump(out, body)
            print("             wrote %s" % out)


def jload(p):
    return json.load(io.open(p, encoding="utf-8"))


def jdump(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="\n").write(
        json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def entry(pocket, suffix, ns, mc, dry, copied):
    """One dimension entry for the preset, carrying its noise settings across if custom."""
    src = os.path.join(HUB_DIM, pocket + suffix + ".json")
    if not os.path.isfile(src):
        return None
    d = jload(src)
    gen = d.get("generator", {})
    settings = gen.get("settings")
    if isinstance(settings, str) and settings.startswith("hub:"):
        name = settings.split(":", 1)[1]
        nsrc = os.path.join(HUB_NS, name + ".json")
        if not os.path.isfile(nsrc):
            print("    MISSING noise settings: " + nsrc)
            return None
        dst = os.path.join(mc, "kubejs", "data", ns, "worldgen", "noise_settings",
                           name + ".json")
        if not dry:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(nsrc, dst)
        copied.append("%s:%s  (%d KB)" % (ns, name, os.path.getsize(nsrc) // 1024))
        gen = dict(gen)
        gen["settings"] = "%s:%s" % (ns, name)
    return {"type": d.get("type"), "generator": gen}


def main():
    dry = "--dry" in sys.argv
    if not os.path.isdir(HUB_DIM):
        print("Hub dimension folder not found: " + HUB_DIM)
        return 1

    for inst, pocket, ns in TARGETS:
        mc = os.path.join(PRISM, inst, "minecraft")
        if not os.path.isdir(mc):
            print("%-14s MISSING INSTANCE" % inst)
            continue
        print("%s  (hub pocket '%s' -> namespace '%s')" % (inst, pocket, ns))
        copied = []
        dims = {}
        for key, suffix in (("minecraft:overworld", ""),
                            ("minecraft:the_nether", "_nether"),
                            ("minecraft:the_end", "_end")):
            e = entry(pocket, suffix, ns, mc, dry, copied)
            if e is None:
                print("    %-22s no hub counterpart - leaving vanilla" % key)
                continue
            dims[key] = e
            print("    %-22s %s / %s" % (key, e["generator"].get("type"),
                                         e["generator"].get("settings", "-")))
        if "minecraft:overworld" not in dims:
            print("    SKIPPED: no overworld definition")
            continue
        # Any dimension not carried over keeps vanilla, so fill the gaps from vanilla shapes.
        dims.setdefault("minecraft:the_nether", {
            "type": "minecraft:the_nether",
            "generator": {"type": "minecraft:noise",
                          "biome_source": {"type": "minecraft:multi_noise",
                                           "preset": "minecraft:nether"},
                          "settings": "minecraft:nether"}})
        dims.setdefault("minecraft:the_end", {
            "type": "minecraft:the_end",
            "generator": {"type": "minecraft:noise",
                          "biome_source": {"type": "minecraft:the_end"},
                          "settings": "minecraft:end"}})
        out = os.path.join(mc, "kubejs", "data", "minecraft", "worldgen",
                           "world_preset", "normal.json")
        for c in copied:
            print("    copied noise settings  %s" % c)
        if dry:
            print("    would write %s\n" % out)
        else:
            jdump(out, {"dimensions": dims})
            print("    wrote %s\n" % out)

    print("")
    ship_from_mod(dry)

    print("")
    print("dry run - nothing written" if dry else "done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
