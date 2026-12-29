# -*- coding: utf-8 -*-
"""Give our Cobblemon the resource-pack layer Kewz's pack has.

THE GAP. Kewz enables 94 resource packs in a deliberate order - 71 files plus mod-provided
ones. Our Cobblemon had `resourcePacks:[]` and an EMPTY resourcepacks folder. None of the
mon-model packs (CavsCobbleMons, LackingMons, TDmon, MelloMons, MysticMons, Pokemans...),
none of the Cobblemon interface work, none of the Fresh/Let's Do/punchy visual layer. That
is roughly 3.5 GB of assets and it is the single largest piece of the parity gap - and it is
precisely the "pack built AROUND the Pokémon content" half, not the mon content itself.

ORDER IS THE POINT. A resource pack list is a priority stack: later entries win. Copying the
files without reproducing Kewz's exact order would give a different result from his pack, so
the order in his options.txt is treated as the spec and preserved entry for entry.

WHAT GETS DROPPED. His pack is Fabric and ours is NeoForge, so some entries name mods that
cannot exist for us (continuity, punchy, vanillabackport...). Those are filtered by checking
the entry's namespace against our installed modIds. A FILE pack for a mod we lack is kept -
it is inert, costs nothing, and stays in place if that mod is added later.

Kewz's instance is READ-ONLY. This only ever reads from it.

    python sync_cobblemon_resourcepacks.py --dry     # report, copy nothing
    python sync_cobblemon_resourcepacks.py           # copy and write options.txt
"""
import io
import json
import os
import re
import shutil
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
SRC = os.path.join(PRISM, "Kewz's Cobblemon", "minecraft")
DST = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft")


def enabled_list(mc):
    p = os.path.join(mc, "options.txt")
    for l in io.open(p, encoding="utf-8"):
        if l.startswith("resourcePacks:"):
            return json.loads(l.split(":", 1)[1].strip())
    return []


def our_modids():
    md = os.path.join(DST, "mods")
    ids = set()
    for j in sorted(os.listdir(md)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(md, j))
        except Exception:
            continue
        try:
            t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
        except Exception:
            continue
        # Only [[mods]] blocks declare what a jar PROVIDES; a [[dependencies.x]] block also
        # carries a modId and counting those would claim mods we do not have.
        for b in re.split(r"^\s*\[\[mods\]\]", t, flags=re.M)[1:]:
            b = re.split(r"^\s*\[\[", b, flags=re.M)[0]
            m = re.search(r'modId\s*=\s*"([^"]+)"', b)
            if m:
                ids.add(m.group(1))
    return ids


def main():
    dry = "--dry" in sys.argv
    if not os.path.isdir(SRC):
        print("Kewz instance not found: " + SRC)
        return 1

    order = enabled_list(SRC)
    mods = our_modids()
    sdir = os.path.join(SRC, "resourcepacks")
    ddir = os.path.join(DST, "resourcepacks")

    keep, copied, skipped, missing, bytes_ = [], [], [], [], 0
    for entry in order:
        if entry == "fabric":
            skipped.append((entry, "loader pack - we are NeoForge"))
            continue
        if entry == "vanilla":
            keep.append(entry)
            continue
        if entry.startswith("file/"):
            name = entry[5:]
            src = os.path.join(sdir, name)
            if not os.path.exists(src):
                missing.append(name)
                continue
            keep.append(entry)
            dst = os.path.join(ddir, name)
            if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src):
                continue
            sz = os.path.getsize(src) if os.path.isfile(src) else 0
            bytes_ += sz
            copied.append((name, sz))
            if not dry:
                os.makedirs(ddir, exist_ok=True)
                if os.path.isdir(src):
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
            continue
        # mod-provided pack: "<modid>:<path>" or "<modid>/<path>"
        ns = re.split(r"[:/]", entry)[0]
        if ns in mods:
            keep.append(entry)
        else:
            skipped.append((entry, "no such mod on NeoForge side"))

    print("Kewz enables      : %d entries" % len(order))
    print("we can satisfy    : %d" % len(keep))
    print("dropped           : %d" % len(skipped))
    for e, why in skipped:
        print("    %-46s %s" % (e, why))
    if missing:
        print("enabled but absent from Kewz's folder: %d" % len(missing))
        for m in missing:
            print("    " + m)
    print("\nfiles to copy     : %d  (%.1f MB)" % (len(copied), bytes_ / 1048576.0))

    if dry:
        print("\ndry run - nothing copied, options.txt untouched")
        return 0

    opt = os.path.join(DST, "options.txt")
    lines = io.open(opt, encoding="utf-8").read().split("\n")
    new = "resourcePacks:" + json.dumps(keep, ensure_ascii=False)
    for i, l in enumerate(lines):
        if l.startswith("resourcePacks:"):
            lines[i] = new
            break
    else:
        lines.append(new)
    io.open(opt, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("\nwrote %d entries to %s" % (len(keep), opt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
