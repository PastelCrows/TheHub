# -*- coding: utf-8 -*-
"""Source the content mods Kewz's server has and our Cobblemon instance does not.

WHERE THE LIST COMES FROM. Not guesswork and not a mod-folder diff - it is derived from his
SERVER's own item registry, captured by `hubregdump` on a live join and preserved at
`reference/kewz-server-registries-20261106.json` (item 58). His server registers 13,438 items;
grouping them by namespace and subtracting every namespace our instance provides anything for
leaves 23 namespaces and 1,566 items with no counterpart here. That is the list below, in
descending item count, plus the two biome mods from the same dump.

Two entries from that measurement are deliberately NOT here: `modid` is
`cobblemon_battle_extras`' placeholder namespace and we already run that mod, and `lavender` is
a library that will arrive as a dependency if anything needs it.

THE LOADER PROBLEM. Kewz runs Fabric and we run NeoForge, so "he has it" does not imply we can.
Each name is resolved against Modrinth and classified honestly:

    AVAILABLE   a NeoForge 1.21.1 build exists -> downloadable
    WRONG LOADER  the project exists but ships no NeoForge 1.21.1 build
    NOT FOUND   no Modrinth project matches the namespace

NOT FOUND is not the same as nonexistent: a namespace is not a slug (the trap already recorded
in `modpack-gap-measurement`), and some of these are CurseForge-only or bundled inside another
mod. Those need resolving by hand rather than being quietly dropped.

Dependencies are checked by reading each downloaded jar's own `neoforge.mods.toml` against what
is installed, never the registry metadata - the trap that nearly added `emi_letsdo_compat`,
whose Modrinth entry declared no requirements while its manifest demanded EMI.

    python add_content_mods.py            # report only, downloads nothing
    python add_content_mods.py --apply
"""
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"
MC = "1.21.1"
LOADER = "neoforge"

# namespace -> what it is, for the report. Order is the item count from the dump.
WANTED = [
    ("terralith", "95 biomes - the biome gap"),
    ("cliffbranch", "32 biomes - the biome gap"),
    ("pokeblocks", "360 items"),
    ("lumymon", "213 items + 2 biomes"),
    ("modernlights", "193 items"),
    ("cobblecuisine", "175 items"),
    ("moarconcrete", "160 items"),
    ("casinorocket", "98 items"),
    ("megastorm", "70 items"),
    ("serene_shrubbery", "57 items"),
    ("terracottastairs", "51 items"),
    ("camping", "46 items"),
    ("cobbleversebadges", "40 items"),
    ("cobblemon_beams", "31 items"),
    ("conveyorbelts", "20 items"),
    ("faismythicalmonstrosities", "15 items"),
    ("villager-news-addon-port", "12 items"),
    ("playingcards", "10 items"),
    ("cobblecoop", "5 items"),
    ("cobblemonbattlepositions", "4 items"),
    ("cobbledollars_villagers_overhaul_rca", "1 item"),
    ("cobblepcenhanced", "1 item"),
    ("ultro_personalitytest", "1 item"),
]
AMBIENT = {"neoforge", "minecraft", "forge", "java"}


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2)
    return None


def norm(x):
    return (x or "").lower().replace("-", "_")


def resolve(name):
    """A Modrinth project for this namespace: slug first, then search. Namespace != slug."""
    p = api("https://api.modrinth.com/v2/project/%s" % urllib.parse.quote(name))
    if p:
        return p
    for q in (name, name.replace("_", " "), name.replace("_", "-")):
        hits = api("https://api.modrinth.com/v2/search?limit=6&query=%s&facets=%s"
                   % (urllib.parse.quote(q),
                      urllib.parse.quote('[["project_type:mod"]]')))
        for h in (hits or {}).get("hits", []):
            if norm(h["slug"]) == norm(name) or norm(h["title"]) == norm(name):
                return api("https://api.modrinth.com/v2/project/%s" % h["project_id"])
        if (hits or {}).get("hits"):
            # keep the best guess but mark it, never silently accept a fuzzy match
            return dict(api("https://api.modrinth.com/v2/project/%s"
                            % hits["hits"][0]["project_id"]) or {}, _fuzzy=True)
    return None


def installed_ids():
    ids = set()
    for j in os.listdir(MODS):
        if not j.endswith(".jar"):
            continue
        try:
            t = zipfile.ZipFile(os.path.join(MODS, j)).read(
                "META-INF/neoforge.mods.toml").decode("utf-8", "replace")
        except Exception:
            continue
        for m in re.finditer(r'modId\s*=\s*"([^"]+)"', t):
            ids.add(norm(m.group(1)))
    return ids


def required_of(path):
    try:
        t = zipfile.ZipFile(path).read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
    except Exception:
        return []
    out = []
    for blk in re.split(r"^\s*\[\[dependencies\.[^\]]+\]\]", t, flags=re.M)[1:]:
        blk = re.split(r"^\s*\[\[", blk, flags=re.M)[0]
        mid = re.search(r'modId\s*=\s*"([^"]+)"', blk)
        kind = re.search(r'type\s*=\s*"(\w+)"', blk)
        mand = re.search(r'mandatory\s*=\s*(true|false)', blk)
        if not mid:
            continue
        req = (kind.group(1) if kind else (mand.group(1) if mand else "required"))
        if req in ("required", "true"):
            out.append(norm(mid.group(1)))
    return out


def main():
    apply = "--apply" in sys.argv
    have = installed_ids()
    avail, wrong, missing = [], [], []

    for name, why in WANTED:
        if norm(name) in have:
            print("%-38s already installed" % name)
            continue
        p = resolve(name)
        if not p:
            missing.append((name, why, "no Modrinth project"))
            print("%-38s NOT FOUND" % name)
            continue
        fuzzy = " (fuzzy match: %s)" % p.get("slug") if p.get("_fuzzy") else ""
        vers = api("https://api.modrinth.com/v2/project/%s/version" % p["id"]) or []
        ok = [v for v in vers
              if MC in v.get("game_versions", [])
              and LOADER in [l.lower() for l in v.get("loaders", [])]]
        if not ok:
            loaders = sorted({l for v in vers for l in v.get("loaders", [])})
            wrong.append((name, why, p.get("slug"), ",".join(loaders)))
            print("%-38s WRONG LOADER  (%s has: %s)%s"
                  % (name, p.get("slug"), ",".join(loaders)[:40], fuzzy))
            continue
        v = ok[0]
        f = ([x for x in v["files"] if x.get("primary")] or v["files"])[0]
        avail.append((name, why, p.get("slug"), v["version_number"], f))
        print("%-38s AVAILABLE  %-20s %6.2f MB%s"
              % (name, v["version_number"][:20], f["size"] / 1048576.0, fuzzy))
        time.sleep(0.15)

    print("\n" + "=" * 86)
    print("available for NeoForge %s : %d" % (MC, len(avail)))
    print("exists but wrong loader   : %d" % len(wrong))
    print("no Modrinth project       : %d" % len(missing))
    for n, why, slug, loaders in wrong:
        print("    %-34s %-22s loaders: %s" % (n, slug or "?", loaders[:30]))
    for n, why, msg in missing:
        print("    %-34s %s" % (n, msg))

    if not apply:
        print("\nreport only - nothing downloaded. Re-run with --apply.")
        return 0

    added = []
    for name, why, slug, ver, f in avail:
        dst = os.path.join(MODS, f["filename"])
        if os.path.exists(dst):
            print("already present: %s" % f["filename"])
            added.append(dst)
            continue
        req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r, io.open(dst, "wb") as out:
            out.write(r.read())
        print("downloaded %s" % f["filename"])
        added.append(dst)
        time.sleep(0.2)

    print("\n== dependency check, read from each jar's own manifest ==")
    have = installed_ids()
    unsat = []
    for p in added:
        miss = [d for d in required_of(p) if d not in have and d not in AMBIENT]
        print("   %-54s %s" % (os.path.basename(p)[:54],
                               "ok" if not miss else "MISSING: " + ", ".join(miss)))
        if miss:
            unsat.append((os.path.basename(p), miss))
    print("\n%d jar(s) added." % len(added))
    if unsat:
        print("UNSATISFIED DEPENDENCIES - resolve or remove before launching:")
        for j, m in unsat:
            print("   %-54s %s" % (j[:54], ", ".join(m)))
    else:
        print("All declared requirements satisfied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
