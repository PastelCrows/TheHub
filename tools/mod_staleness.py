# -*- coding: utf-8 -*-
"""How far behind is each installed mod? Report only - it upgrades nothing.

WHY. `gravels_extended_battles` was sitting on 2.0.0-Alpha.15 while Alpha.37 was published for
NeoForge 1.21.1 - **twenty-two releases** of a core battle mod, found only by accident while
comparing against Kewz's copy. Nothing in this project was watching for that, so the same is
probably true elsewhere.

HOW. Each jar's sha512 is looked up on Modrinth's `version_file` endpoint, which identifies the
exact release, then the project's NeoForge 1.21.1 versions are listed and the installed one
located in that list. "Behind by N" means N newer NeoForge 1.21.1 releases exist.

THE GUARD THAT MATTERS. **A jar whose hash does not resolve must never be treated as
upgradable.** Three kinds of jar land there:

  * **LOCALLY MODIFIED** - jars this project rewrote on purpose. `strip_unmodeled_species.py`
    cut 3,463 modelless species out of gravelmon, SpaceworldMons, lasers-fakemon and
    silents-minemons (item 69), and `CobbleverseBadges` had its invalid `fabric.mod.json`
    repaired (item 63). **Upgrading gravelmon would restore 3,468 unmodeled spawning species**
    and silently undo that work. These are detected by name against
    `reference/original-jars/` and reported as DO-NOT-UPGRADE.
  * **Kewz's own builds** - anything with `+kewz.` in the filename exists nowhere upstream at
    that build, so there is no newer version to find and replacing it would lose his patch.
  * **our own mods** - `hub*` jars built by `build_mod.py`.

Everything else with an unresolved hash is simply not on Modrinth (CurseForge-only, or a jar
whose bytes differ from the published release) and needs a human look rather than an assumption.

    python mod_staleness.py
    python mod_staleness.py --instance "The Hub"
    python mod_staleness.py --behind 5        # only things 5+ releases back
"""
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
ORIGINALS = os.path.join(ROOT, "reference", "original-jars")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"
MC = "1.21.1"
LOADER = "neoforge"
CACHE = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "staleness.json")


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(1.5 * (attempt + 1))
        except Exception:
            time.sleep(1.5)
    return None


def sha512(path):
    h = hashlib.sha512()
    with io.open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def modified_locally():
    """Jar names this project rewrote, from the backups it kept."""
    out = set()
    if os.path.isdir(ORIGINALS):
        for f in os.listdir(ORIGINALS):
            if f.endswith(".jar.orig"):
                out.add(f[:-5])
    return out


def main():
    inst = "Cobblemon NeoForge"
    if "--instance" in sys.argv:
        inst = sys.argv[sys.argv.index("--instance") + 1]
    min_behind = 1
    if "--behind" in sys.argv:
        min_behind = int(sys.argv[sys.argv.index("--behind") + 1])

    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    if not os.path.isdir(mods):
        print("no mods dir for %r" % inst)
        return 1
    touched = modified_locally()
    cache = {}
    if os.path.isfile(CACHE):
        try:
            cache = json.load(io.open(CACHE, encoding="utf-8"))
        except Exception:
            cache = {}

    jars = sorted(f for f in os.listdir(mods) if f.endswith(".jar"))
    print("%s: %d jars\n" % (inst, len(jars)))

    behind, current, skipped, unknown = [], 0, [], []
    for j in jars:
        p = os.path.join(mods, j)
        if j in touched:
            skipped.append((j, "LOCALLY MODIFIED - upgrading would undo that work"))
            continue
        if "+kewz." in j or ".kewz." in j:
            skipped.append((j, "Kewz build - no upstream equivalent at this version"))
            continue
        if j.startswith("hub"):
            skipped.append((j, "built here by build_mod.py"))
            continue
        h = cache.get(j) or sha512(p)
        cache[j] = h
        v = api("https://api.modrinth.com/v2/version_file/%s?algorithm=sha512" % h)
        if not v:
            unknown.append(j)
            continue
        vers = api("https://api.modrinth.com/v2/project/%s/version" % v["project_id"]) or []
        line = [x for x in vers
                if MC in x.get("game_versions", [])
                and LOADER in [l.lower() for l in x.get("loaders", [])]]
        ids = [x["id"] for x in line]
        if v["id"] not in ids:
            # installed build is not in the NeoForge 1.21.1 line at all
            unknown.append(j + "  (installed release is not a NeoForge %s build)" % MC)
            continue
        n = ids.index(v["id"])
        if n == 0:
            current += 1
        else:
            behind.append((n, j, v["version_number"], line[0]["version_number"],
                           line[0]["date_published"][:10]))
        time.sleep(0.12)

    io.open(CACHE, "w", encoding="utf-8", newline="\n").write(json.dumps(cache))

    behind.sort(key=lambda r: -r[0])
    shown = [r for r in behind if r[0] >= min_behind]
    # Version numbers are printed in FULL. Truncating them to 18 characters made
    # `collective-1.21.1-8.65-fabric+forge+neo` read as `1.21.1-8.65-fabric` - i.e. a Fabric
    # jar sitting in a NeoForge instance, which looked like a real bug and was not: it is a
    # multi-loader jar carrying neoforge.mods.toml, mods.toml AND fabric.mod.json. A truncated
    # version string is a misleading one.
    print("%-44s %-30s %-30s %6s  %s"
          % ("mod", "installed", "newest", "behind", "newest dated"))
    print("-" * 124)
    for n, j, cur, new, when in shown:
        print("%-44s %-30s %-30s %6d  %s" % (j[:44], cur, new, n, when))

    print("\nup to date            : %d" % current)
    print("behind by 1 or more   : %d" % len(behind))
    print("not resolvable on Modrinth : %d" % len(unknown))
    for j in unknown[:12]:
        print("    %s" % j[:92])
    print("\ndeliberately skipped  : %d" % len(skipped))
    for j, why in skipped:
        print("    %-52s %s" % (j[:52], why))
    print("\nREPORT ONLY - nothing was changed. A big gap is a prompt to look, not proof an")
    print("upgrade is safe: check the mod's own dependency ranges and run check_api_drift.py")
    print("against the candidate before swapping anything in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
