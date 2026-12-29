# -*- coding: utf-8 -*-
"""Bring across Kewz's config tuning for mods we actually share.

Config is where a Cobblemon pack stops being a mod list and starts being a designed
experience - battle positions, stylish battles, raid icons, mount mastery HUD, team rocket.
We had none of it: 57 config entries exist in his pack for mods we also run.

THREE RULES, because config is the riskiest layer to copy:

  1. Only for mods we SHARE. A config for a mod we lack is noise at best.
  2. Only where we have NO file of that name. Nothing of ours is ever overwritten, so this
     can only add tuning, never silently revert a decision already made in this pack.
  3. Never loader- or mixin-level files. His pack is Fabric and ours is NeoForge; a wrong
     value in a mixin or config-api file breaks the boot rather than changing a number.
     Those are listed and skipped.

Kewz's instance is READ-ONLY - this only reads from it.

    python sync_cobblemon_configs.py --dry
    python sync_cobblemon_configs.py
"""
import json
import os
import re
import shutil
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
SRC = os.path.join(PRISM, "Kewz's Cobblemon", "minecraft", "config")
DST = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "config")

# Anything that changes how the game LOADS rather than how it plays.
UNSAFE = re.compile(r"mixin|ferritecore|forgeconfigapiport|embeddium|sodium|iris|oculus|"
                    r"fabric|connector|kotlin|architectury|cloth|modmenu|yosbr", re.I)


def modids(inst):
    md = os.path.join(PRISM, inst, "minecraft", "mods")
    ids = set()
    for j in os.listdir(md):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(md, j))
        except Exception:
            continue
        for member in ("META-INF/neoforge.mods.toml", "fabric.mod.json"):
            try:
                t = z.read(member).decode("utf-8", "replace")
            except Exception:
                continue
            if member.endswith("json"):
                try:
                    ids.add(json.loads(t).get("id", ""))
                except Exception:
                    pass
            else:
                for b in re.split(r"^\s*\[\[mods\]\]", t, flags=re.M)[1:]:
                    b = re.split(r"^\s*\[\[", b, flags=re.M)[0]
                    m = re.search(r'modId\s*=\s*"([^"]+)"', b)
                    if m:
                        ids.add(m.group(1))
            break
    return {i for i in ids if i}


def main():
    dry = "--dry" in sys.argv
    shared = modids("Kewz's Cobblemon") & modids("Cobblemon NeoForge")
    ours = set(os.listdir(DST)) if os.path.isdir(DST) else set()

    take, skip_unsafe, skip_nomod = [], [], []
    for e in sorted(os.listdir(SRC)):
        if e in ours:
            continue                       # rule 2: never overwrite
        stem = re.split(r"[.\-]", e)[0].lower()
        # A bare startswith is too loose: "sereneseasonsplus" matched the mod "sereneseasons"
        # and pulled in a config for a mod we do not have. Require an exact match, or a
        # prefix that ends on a separator.
        def owns(m):
            m = m.lower()
            return stem == m or re.match(re.escape(m) + r"[_\-.]", stem) is not None
        owner = next((m for m in shared if owns(m)), None)
        if not owner:
            skip_nomod.append(e)
            continue
        src_path = os.path.join(SRC, e)
        if os.path.isfile(src_path) and os.path.getsize(src_path) == 0:
            skip_nomod.append(e)      # an empty file is not tuning
            continue
        if e.endswith(('.bak', '.old', '.tmp')):
            skip_nomod.append(e)          # stale backups, not tuning
            continue
        if UNSAFE.search(e):
            skip_unsafe.append((e, owner))
            continue
        take.append((e, owner))

    print("shared mods: %d" % len(shared))
    print("\nwill copy %d config entries:" % len(take))
    for e, o in take:
        print("    %-44s (%s)" % (e, o))
    print("\nskipped as loader/mixin level (%d) - a wrong value here breaks boot:"
          % len(skip_unsafe))
    for e, o in skip_unsafe:
        print("    %-44s (%s)" % (e, o))
    print("\nskipped, mod not installed here: %d" % len(skip_nomod))

    if dry:
        print("\ndry run - nothing copied")
        return 0
    for e, _ in take:
        a, b = os.path.join(SRC, e), os.path.join(DST, e)
        if os.path.isdir(a):
            shutil.copytree(a, b)
        else:
            shutil.copy2(a, b)
    print("\ncopied %d entries into %s" % (len(take), DST))
    print("NOT yet verified in game - boot the instance and check the log for config errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
