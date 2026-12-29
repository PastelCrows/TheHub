# -*- coding: utf-8 -*-
"""Give the standalones the Hub's look: Faithful 64x enabled, and shaders actually on.

These ship as presets, so a texture pack sitting in a folder unselected is the same as not
having it. The Hub is the reference: `Faithful 64x - Release 6.zip` enabled, Iris running
`BSL_v10.1.8.zip` with `enableShaders=true`.

TWO GROUPS, because they are not all capable of the same thing:

  * Nine 1.21.1 standalones get Faithful. Horror is excluded - it has its own authored
    `horror-desaturated` pack, which is its whole visual identity - and Cobblemon is excluded
    because it carries Kewz's 87-entry stack instead.
  * Shaders are only switched on where Iris is actually installed. Six instances
    (Skyblock, Caveblock, Oceanblock, One Block, One Chunk, Netherbound) run **Embeddium**,
    which is mutually exclusive with the Hub's Sodium+Iris, so they cannot take shaders
    without a renderer swap. That is a real change with real risk and is NOT done here.

    python ship_visual_parity.py --dry
    python ship_visual_parity.py
"""
import io
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
HUB = os.path.join(PRISM, "The Hub", "minecraft")
FAITHFUL = "Faithful 64x - Release 6.zip"
SHADER = "BSL_v10.1.8.zip"

# 1.21.1 standalones that should look like the Hub
TEXTURE = ["Skyblock", "Caveblock", "Oceanblock", "One Block", "One Chunk",
           "Netherbound", "Lost Cities", "Survival", "The Gauntlet"]
# everything that should run the Hub's shader, Horror and Cobblemon included
SHADERS = ["Skyblock", "Caveblock", "Oceanblock", "One Block", "One Chunk", "Netherbound",
           "Lost Cities", "Survival", "The Gauntlet", "Horror", "Cobblemon NeoForge"]


def has_iris(mc):
    md = os.path.join(mc, "mods")
    if not os.path.isdir(md):
        return False
    return any(f.lower().startswith(("iris", "oculus")) for f in os.listdir(md))


def set_option(mc, key, value):
    p = os.path.join(mc, "options.txt")
    if not os.path.isfile(p):
        return False
    lines = io.open(p, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        if l.startswith(key + ":"):
            lines[i] = key + ":" + value
            break
    else:
        lines.append(key + ":" + value)
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return True


def current_packs(mc):
    p = os.path.join(mc, "options.txt")
    if not os.path.isfile(p):
        return None
    for l in io.open(p, encoding="utf-8"):
        if l.startswith("resourcePacks:"):
            return json.loads(l.split(":", 1)[1].strip())
    return []


def main():
    dry = "--dry" in sys.argv
    src_rp = os.path.join(HUB, "resourcepacks", FAITHFUL)
    src_sp = os.path.join(HUB, "shaderpacks", SHADER)
    for p in (src_rp, src_sp):
        if not os.path.exists(p):
            print("missing source: " + p)
            return 1

    print("== Faithful 64x ==")
    for inst in TEXTURE:
        mc = os.path.join(PRISM, inst, "minecraft")
        if not os.path.isdir(mc):
            print("  %-14s MISSING INSTANCE" % inst)
            continue
        dst = os.path.join(mc, "resourcepacks", FAITHFUL)
        packs = current_packs(mc)
        if packs is None:
            print("  %-14s no options.txt - skipped" % inst)
            continue
        entry = "file/" + FAITHFUL
        # Keep anything already enabled; Faithful goes UNDER mod_resources so mod textures
        # still win, which is how the Hub has it ordered.
        want = [e for e in packs if e not in ("vanilla", entry)]
        want = ["vanilla", entry] + want
        if "mod_resources" not in want:
            want.append("mod_resources")
        need_copy = not os.path.exists(dst)
        print("  %-14s %s  -> %s" % (inst, "copy" if need_copy else "present", want))
        if not dry:
            if need_copy:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src_rp, dst)
            set_option(mc, "resourcePacks", json.dumps(want, ensure_ascii=False))

    print("\n== shaders (BSL, matching the Hub) ==")
    blocked = []
    for inst in SHADERS:
        mc = os.path.join(PRISM, inst, "minecraft")
        if not os.path.isdir(mc):
            continue
        if not has_iris(mc):
            blocked.append(inst)
            print("  %-18s NO IRIS - runs Embeddium; needs a renderer swap, skipped" % inst)
            continue
        dst = os.path.join(mc, "shaderpacks", SHADER)
        need_copy = not os.path.exists(dst)
        print("  %-18s %s  enableShaders=true  shaderPack=%s"
              % (inst, "copy BSL" if need_copy else "BSL present", SHADER))
        if dry:
            continue
        if need_copy:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src_sp, dst)
        cfg = os.path.join(mc, "config", "iris.properties")
        os.makedirs(os.path.dirname(cfg), exist_ok=True)
        lines = []
        if os.path.isfile(cfg):
            lines = io.open(cfg, encoding="utf-8").read().split("\n")
        out, seen = [], set()
        for l in lines:
            if l.startswith("enableShaders="):
                out.append("enableShaders=true"); seen.add("e")
            elif l.startswith("shaderPack="):
                out.append("shaderPack=" + SHADER); seen.add("s")
            else:
                out.append(l)
        if "e" not in seen:
            out.append("enableShaders=true")
        if "s" not in seen:
            out.append("shaderPack=" + SHADER)
        io.open(cfg, "w", encoding="utf-8", newline="\n").write("\n".join(out))

    if blocked:
        print("\nshaders NOT enabled on %d instance(s): %s" % (len(blocked), ", ".join(blocked)))
        print("  They run Embeddium 1.0.15, which is mutually exclusive with Sodium+Iris.")
        print("  Giving them shaders means swapping the renderer, not flipping a flag.")
    print("\ndry run - nothing written" if dry else "\ndone")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
