# -*- coding: utf-8 -*-
"""Install the NeoForge 1.21.1 builds of Kewz mods we can actually run.

Shortlist comes from kewz_missing_mod_report.py. One name was dropped from it by hand after
checking the JAR rather than the API: `emi_letsdo_compat` looked dependency-clean because
Modrinth's metadata for that version lists no required projects, but its fabric.mod.json
declares `"emi": ">=1.1.13"` - and EMI is deliberately absent from this pack, having
NPE-looped world creation alongside JEI. Trust the jar's own manifest over the registry.

After downloading, every jar's neoforge.mods.toml is read back and its required dependencies
checked against what is installed, so a mod cannot be added that quietly needs something we
do not have.

    python add_kewz_mods.py --dry
    python add_kewz_mods.py
"""
import io
import json
import os
import re
import sys
import time
import urllib.request
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"

# Modrinth PROJECT IDS, taken from _kewz_missing_report.json. Guessing slugs from
# modIds silently resolved only half of them - the modId is not the slug, which is
# the same trap as slugs-are-not-modIds in the other direction.
WANT = [
    ("ETlrkaYF", "cubes_without_borders"),
    ("Si9Uim4y", "detailabreconst"),
    ("p8RJPJIC", "ixeris"),
    ("XP2jcAo0", "pasture_loot"),
]
# loader/platform ids that are satisfied by the environment, not by a jar
AMBIENT = {"neoforge", "minecraft", "forge", "java"}


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def installed_ids():
    ids = set()
    for j in os.listdir(MODS):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(MODS, j))
            t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
        except Exception:
            continue
        for b in re.split(r"^\s*\[\[mods\]\]", t, flags=re.M)[1:]:
            b = re.split(r"^\s*\[\[", b, flags=re.M)[0]
            m = re.search(r'modId\s*=\s*"([^"]+)"', b)
            if m:
                ids.add(m.group(1).lower().replace("-", "_"))
    return ids


def required_of(path):
    """Required dependency modIds declared by the jar itself."""
    try:
        z = zipfile.ZipFile(path)
        t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
    except Exception:
        return []
    out = []
    for blk in re.split(r"^\s*\[\[dependencies\.[^\]]+\]\]", t, flags=re.M)[1:]:
        blk = re.split(r"^\s*\[\[", blk, flags=re.M)[0]
        mid = re.search(r'modId\s*=\s*"([^"]+)"', blk)
        req = re.search(r'(?:type\s*=\s*"(\w+)"|mandatory\s*=\s*(true|false))', blk)
        if not mid:
            continue
        kind = (req.group(1) or req.group(2)) if req else "required"
        if kind in ("required", "true"):
            out.append(mid.group(1).lower().replace("-", "_"))
    return out


def main():
    dry = "--dry" in sys.argv
    have = installed_ids()
    added, problems = [], []
    for slug, label in WANT:
        try:
            vers = api("https://api.modrinth.com/v2/project/%s/version"
                       "?loaders=%%5B%%22neoforge%%22%%5D"
                       "&game_versions=%%5B%%221.21.1%%22%%5D" % slug)
        except Exception as e:
            problems.append((slug, "lookup failed: %s" % e))
            continue
        if not vers:
            problems.append((slug, "no NeoForge 1.21.1 version"))
            continue
        v = vers[0]
        f = ([x for x in v["files"] if x.get("primary")] or v["files"])[0]
        dst = os.path.join(MODS, f["filename"])
        print("%-24s %-22s %6.2f MB  %s"
              % (label, v["version_number"][:22], f["size"] / 1048576.0,
                 f["filename"][:38]))
        if dry:
            continue
        if os.path.exists(dst):
            print("    already present")
            added.append(dst)
            continue
        req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r, io.open(dst, "wb") as out:
            out.write(r.read())
        added.append(dst)
        time.sleep(0.2)

    if dry:
        print("\ndry run - nothing downloaded")
        return 0

    # verify against the jars themselves, not the registry metadata
    print("\n== dependency check, read from each downloaded jar ==")
    have = installed_ids()
    bad = False
    for p in added:
        miss = [d for d in required_of(p) if d not in have and d not in AMBIENT]
        print("  %-46s %s" % (os.path.basename(p)[:46],
                              "ok" if not miss else "MISSING: " + ", ".join(miss)))
        if miss:
            bad = True
    for slug, why in problems:
        print("  %-46s %s" % (slug, why))
    print("\n%d jars added. %s" % (len(added),
          "UNSATISFIED DEPENDENCIES - remove or resolve before launching."
          if bad else "All declared requirements satisfied."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
