# -*- coding: utf-8 -*-
"""Does clicking "Create New World" with DEFAULTS give each standalone the right world?

WHY. These packs ship as presets - the player takes the defaults and should get the intended
experience. That makes "pick Amplified from the world type menu" a non-answer: if correct
operation depends on the player knowing something, it is not finished.

The Hub states, per gamemode, what the world is supposed to be: kubejs/data/hub/dimension/<x>.json
is the authority. This compares each standalone against its Hub counterpart and reports whether
the standalone's DEFAULT world type matches.

WHAT "DEFAULT" MEANS. The create-world screen starts on the world preset `minecraft:normal`
unless something overrides it. Vanilla's normal.json is plain overworld noise. So a pack whose
gamemode needs anything else must either override `minecraft:normal` itself or supply a
dimension through a mod that does not go through the preset at all (SkyblockBuilder, OneBlock).
Overriding `minecraft:normal` is the route that needs no player action.

    python audit_world_presets.py
"""
import hashlib
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
HUB = os.path.join(PRISM, "The Hub", "minecraft")

# standalone instance -> the Hub pocket dimension that defines what its world should be
PAIRS = [
    ("Skyblock", "skyblock"),
    ("Caveblock", "caveblock"),
    ("Oceanblock", "oceanblock"),
    ("One Block", "oneblock"),
    ("One Chunk", "onechunk"),
    ("Netherbound", "netherbound"),
    ("Lost Cities", "lostcities"),
    ("Survival", "survival"),
    ("The Gauntlet", "gauntlet"),
    ("Horror", "horror"),
]

# Mods that hand the player a world without going through the world-preset menu at all. If one
# of these is installed and configured, a plain `minecraft:normal` is not evidence of a problem.
BYPASS = {
    "skyblockbuilder": "SkyblockBuilder supplies its own world",
    "oneblock": "OneBlock supplies its own dimension type",
    "lostcities": "Lost Cities hooks worldgen directly",
}


def jload(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except Exception:
        return None


def settings_fingerprint(mc, ns_dir, settings):
    """Resolve a custom `<ns>:<name>` to a hash of the file it names.

    Comparing the ID strings alone reports a false gap the moment a Hub setting is copied into
    a standalone under its own namespace: `hub:horror_terrain` and `horror:horror_terrain` are
    different strings and the same terrain. What matters is the content.
    """
    if not isinstance(settings, str) or ":" not in settings:
        return None
    ns, name = settings.split(":", 1)
    if ns == "minecraft":
        return None
    p = os.path.join(mc, "kubejs", "data", ns, "worldgen", "noise_settings", name + ".json")
    if not os.path.isfile(p):
        return None
    return hashlib.sha1(io.open(p, "rb").read()).hexdigest()[:12]


def describe(gen):
    if not gen:
        return "?"
    t = gen.get("type", "?")
    s = gen.get("settings", None)
    if isinstance(s, str):
        return "%s / %s" % (t, s)
    if isinstance(s, dict):
        return "%s / flat(biome=%s, layers=%d)" % (t, s.get("biome", "?"),
                                                   len(s.get("layers", [])))
    return t


def hub_target(name):
    d = jload(os.path.join(HUB, "kubejs", "data", "hub", "dimension", name + ".json"))
    if not d:
        return None, None
    gen = d.get("generator") or {}
    return describe(gen), settings_fingerprint(HUB, None, gen.get("settings"))


def standalone_default(mc):
    """What the Default button actually generates, and where that comes from."""
    over = os.path.join(mc, "kubejs", "data", "minecraft", "worldgen",
                        "world_preset", "normal.json")
    if os.path.isfile(over):
        d = jload(over)
        if d:
            # A mod preset can be a bare {"type": ...} with no dimensions map (LibX supplies
            # the codec for it). Report that instead of "?" - an unreadable cell hides whether
            # an override is present at all, which is the one thing this audit exists to show.
            if "dimensions" not in d and d.get("type"):
                return ("preset " + d["type"], "overrides minecraft:normal", None)
            ow = d.get("dimensions", {}).get("minecraft:overworld", {})
            gen = ow.get("generator") or {}
            return (describe(gen), "overrides minecraft:normal",
                    settings_fingerprint(mc, None, gen.get("settings")))
    return ("minecraft:noise / minecraft:overworld",
            "vanilla default (nothing overrides it)", None)


def mods_of(mc):
    md = os.path.join(mc, "mods")
    if not os.path.isdir(md):
        return ""
    return " ".join(os.listdir(md)).lower()


def main():
    if not os.path.isdir(HUB):
        print("Hub instance not found: " + HUB)
        return 1
    gaps = []
    print("%-14s %-42s %-42s" % ("instance", "Hub says it should be", "default actually gives"))
    print("-" * 104)
    for inst, dim in PAIRS:
        mc = os.path.join(PRISM, inst, "minecraft")
        if not os.path.isdir(mc):
            print("  %-12s  MISSING INSTANCE" % inst)
            continue
        want, want_fp = hub_target(dim)
        want = want or "?"
        got, src, got_fp = standalone_default(mc)
        mods = mods_of(mc)
        bypass = [why for key, why in BYPASS.items() if key in mods]
        # equal if the ids match, OR both resolve to byte-identical terrain files
        ok = (want == got) or (want_fp is not None and want_fp == got_fp)
        mark = "ok " if ok else ("via" if bypass else "GAP")
        print("%-4s %-14s %-42s %-42s" % (mark, inst, want, got))
        if not ok:
            if bypass:
                print("     %s- %s" % (" " * 10, bypass[0]))
            else:
                gaps.append((inst, want, got, src))
    print("")
    if not gaps:
        print("no gaps: every standalone's Default button matches its Hub counterpart")
        return 0
    print("%d gap(s) where the player would have to choose the right world type:\n" % len(gaps))
    for inst, want, got, src in gaps:
        print("  %s" % inst)
        print("     wants : %s" % want)
        print("     gets  : %s   (%s)" % (got, src))
        print("     fix   : ship kubejs/data/minecraft/worldgen/world_preset/normal.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
