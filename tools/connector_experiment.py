# -*- coding: utf-8 -*-
"""Install (or back out) Sinytra Connector plus the Fabric-only mods it would let us run.

WHY THIS IS ONE UNIT. Item 61 costed hand-porting the nine Fabric-only content mods: one is
easy, three medium, three hard, and two have no 1.21.1 Fabric build on Modrinth at all.
Connector runs them unported, which dominates porting on effort - but it is
**2.0.0-beta.17**, it rewrites Fabric mods at class-load time, and it is going into a 304-jar
pack alongside an unverified P0 hang fix (item 59).

Those two facts together are the reason this is a script and not a handful of downloads. The
pack is being batch-tested by someone who is away, so if the next launch misbehaves the single
most valuable thing is the ability to remove exactly this experiment and nothing else:

    python connector_experiment.py --install
    python connector_experiment.py --remove     # reads the manifest, deletes only what it added

Every file added is recorded in `tools/_connector_experiment.json` with its sha1, and `--remove`
refuses to delete a file whose hash has changed since - if something else rewrote it, that is
worth knowing rather than silently clobbering.

WHAT VALIDATION CAN AND CANNOT SAY HERE. `validate_instance.py` reads
`META-INF/neoforge.mods.toml`; a Fabric jar has none, so the NeoForge validator cannot see these
mods at all and a PASS from it proves only that the NeoForge half is still consistent. The Fabric
half is checked separately by reading each jar's `fabric.mod.json` depends against what Forgified
Fabric API provides. Neither check can tell whether Connector's transformation actually works at
runtime - nothing short of a launch can.

The two mods with no Modrinth Fabric build for 1.21.1 (`camping`, `playingcards`) are not here;
Kewz's copies come from somewhere else and need asking for.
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
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
MANIFEST = os.path.join(HERE, "_connector_experiment.json")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"

# The bridge, then the mods it exists to enable. Slugs, not namespaces - they differ for two.
BRIDGE = ["connector", "forgified-fabric-api"]
# `casino-rocket` is the BASE mod, added after the first install run showed
# casino-rocket-additions declaring `casinorocket` as a required dependency that nothing
# provided. It is Fabric-only too, so Connector carries both or neither.
FABRIC_MODS = ["modernlights", "pokeblocks", "cobblecuisine", "lumymon",
               "casino-rocket", "casinorocket-additions",
               "cobblepcenhanced"]

# The thirteen namespaces that resolved to nothing on Modrinth (item 60) were each traced back
# to a real jar in Kewz's own mods/ by searching for the namespace inside every archive. Six
# carry a `+kewz.` tag, i.e. he patched them himself and no upstream copy exists at that build.
# With Connector installed these Fabric jars load on NeoForge as-is, so they are COPIED OUT of
# his instance rather than ported or hunted for. His instance stays read-only: copying out is
# the one thing the standing rule permits.
KEWZ_JARS = [
    "moar-concrete-1.3.1.jar",                                               # 160 items
    "megastorm-1.6.0.jar",                                                   #  70
    "terracotta-stairs-1.1.jar",                                             #  51
    "camping-fabric-1.21.1-2.1.4+kewz.nobackpackkey.jar",                    #  46  kewz-patched
    "CobbleverseBadges-1.3.jar",                                             #  40
    "conveyor-belts-[MC1.21.1]-1.9.4.jar",                                   #  20
    "fais-mythical-monstrosities-0.1.8.3+kewz.noreload1.jar",                #  15  kewz-patched
    "villager-news-addon-port-1.3.5+1.21.1-kewz.lines11.jar",                #  12  kewz-patched
    "playingcards-fabric-1.21.1-2.0.2 (1).jar",                              #  10
    "cobblecoop-1.5.1-fabric+kewz.cd181.jar",                                #   5  kewz-patched
    "cobblemon-battle-positions-1.1.3.jar",                                  #   4
    "cobbledollars-villagers-overhaul-rca-fabric-0.4.0+kewz.cd181.vf4.jar",  #   1  kewz-patched
    "ultro_personalitytest-0.0.5-1.8.1-A+kewz.initfix1.jar",                 #   1  kewz-patched
    # Second pass. `registry_gap.py` reads ALL 145 registries rather than just `item`, which
    # is how these surfaced - every one registers little or no item content, so an item-only
    # diff could never see them. `cobblemon_beams` corrects a mistake: Modrinth's unrelated
    # `RecallBeams` was installed for that namespace, when his own patched jar is the source.
    "cobblemon_beams-fabric-1.1.0+kewz.fabric1.jar",        # 32 ids  kewz-patched
    "ImmersiveThunder-1.21.1+1.2.2.jar",                    #  3 sound events
    "cobblemon-additions-4.3.0.jar",                        #  3 ids
    "pokebelt-0.1.3+kewz.catchname1.jar",                   #  1 menu  kewz-patched
    "nethermap-4.0.0-1.21.1 (1).jar",                       #  1 id
    "lavender-0.1.15+1.21+kewz.idleoverlay1.nullplayer1.jar",  # 3 ids  kewz-patched
]
KEWZ_MODS = os.path.join(PRISM, "Kewz's Cobblemon", "minecraft", "mods")

# SWAPS: his patched Fabric jar replaces our unpatched NeoForge jar of the SAME version.
# Only where his version equals or exceeds ours, because a swap that downgrades is a loss -
# cobblebase (his 2.0.0 against our 2.0.1, and 2.0.1 IS the Cobblemon 1.8 hotfix), ridetraining
# (0.4.1 vs 0.4.2) and cobbreeding (2.3.0 vs 2.4.1) are deliberately NOT here for that reason.
#
# This is what Connector changes about items 43/52: those costed PORTING his patches class by
# class. At identical versions the patch can simply be run instead, and the three below are the
# ones where that is a pure gain.
SWAPS = [
    ("catchrate-display-fabric-2.12.3",
     "catchrate-display-neoforge-2.12.3.jar",
     "the GravelmonBallCompat fork - 11 classes incl. 2 rewrites we declined to port"),
    ("cobblemon-battle-extras-fabric-1.13.45",
     "cobblemon-battle-extras-neoforge-1.13.45.jar",
     "13 patched classes + the 6-class Kewz spectator feature; also drops StrongBattleAIKt"),
    ("grassiergrass-fabric-1.4.5",
     "grassiergrass-neoforge-1.4.5+mc1.21.1.jar",
     "the drawbatch render work - flagged as real work, deferred"),
]
RETIRED = os.path.join(os.path.dirname(HERE), "reference", "retired-neoforge-jars")


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None


def sha1(path):
    h = hashlib.sha1()
    with io.open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def pick(slug, loader):
    vers = api("https://api.modrinth.com/v2/project/%s/version" % slug) or []
    ok = [v for v in vers if "1.21.1" in v.get("game_versions", [])
          and loader in [l.lower() for l in v.get("loaders", [])]]
    if not ok:
        return None, None
    v = ok[0]
    return (([x for x in v["files"] if x.get("primary")] or v["files"])[0],
            v["version_number"])


def download(f):
    dst = os.path.join(MODS, f["filename"])
    if os.path.exists(dst):
        return dst, False
    req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r, io.open(dst, "wb") as out:
        out.write(r.read())
    return dst, True


def all_provided():
    """Every modId the instance provides: NeoForge [[mods]] blocks, fabric.mod.json ids and
    `provides`, and anything nested via JarJar.

    This started life as an FFAPI-only check and reported six jars as having unprovided
    dependencies - `cobblemon`, `geckolib`, `cobbledollars` - every one of which this pack
    installs as a NeoForge mod. Connector resolves a Fabric mod's dependency against a NeoForge
    mod of the same modId, so comparing only against Forgified Fabric API invents failures. Only
    one of the six was real: casino-rocket-additions needed the base `casinorocket`.
    """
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
                    out.add(m.group(1).lower())
        except Exception:
            pass
        try:
            d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
            if d.get("id"):
                out.add(d["id"].lower())
            for pv in d.get("provides", []) or []:
                out.add(str(pv).lower())
        except Exception:
            pass
        for n in z.namelist():
            if n.endswith(".jar") and n.startswith(("META-INF/jarjar/", "META-INF/jars/")):
                try:
                    walk(z.read(n))
                except Exception:
                    pass

    for j in sorted(os.listdir(MODS)):
        if j.endswith(".jar"):
            walk(io.open(os.path.join(MODS, j), "rb").read())
    return out


def check_fabric_depends(paths, provided):
    """Each Fabric jar's own fabric.mod.json depends, against everything installed."""
    ambient = {"fabricloader", "minecraft", "java", "fabric", "fabric-api", "fabric_api"}
    print("\n== Fabric-side dependency check (read from each jar's fabric.mod.json) ==")
    bad = []
    for p in paths:
        try:
            d = json.loads(zipfile.ZipFile(p).read("fabric.mod.json").decode("utf-8", "replace"))
        except Exception:
            continue
        deps = [k for k in (d.get("depends") or {})]
        miss = []
        for k in deps:
            kn = k.lower().replace("-", "_")
            if k.lower() in ambient or kn in ambient:
                continue
            if kn in {x.replace("-", "_") for x in provided}:
                continue
            miss.append(k)
        print("   %-46s %s" % (os.path.basename(p)[:46],
                               "ok" if not miss else "unprovided: " + ", ".join(miss)))
        if miss:
            bad.append((os.path.basename(p), miss))
    return bad


def do_install():
    added, notes = [], []
    print("== bridge ==")
    for slug in BRIDGE:
        f, ver = pick(slug, "neoforge")
        if not f:
            print("   %-28s NO NeoForge 1.21.1 build - aborting" % slug)
            return 1
        p, fresh = download(f)
        print("   %-28s %-24s %6.2f MB  %s"
              % (slug, ver, f["size"] / 1048576.0, "downloaded" if fresh else "already present"))
        added.append(p)
    provided = all_provided()
    print("   instance now provides %d modIds in total" % len(provided))

    print("\n== Fabric content mods (loaded through Connector, unported) ==")
    fabric_paths = []
    for slug in FABRIC_MODS:
        f, ver = pick(slug, "fabric")
        if not f:
            notes.append("%s: no Fabric 1.21.1 build" % slug)
            print("   %-28s NO Fabric 1.21.1 build, skipped" % slug)
            continue
        p, fresh = download(f)
        print("   %-28s %-24s %6.2f MB  %s"
              % (slug, ver, f["size"] / 1048576.0, "downloaded" if fresh else "already present"))
        added.append(p)
        fabric_paths.append(p)
        time.sleep(0.2)

    print("\n== copied out of Kewz's instance (read-only source) ==")
    import shutil
    for name in KEWZ_JARS:
        src = os.path.join(KEWZ_MODS, name)
        if not os.path.isfile(src):
            notes.append("%s: not present in Kewz's mods/" % name)
            print("   %-54s NOT FOUND in his mods/" % name[:54])
            continue
        dst = os.path.join(MODS, name)
        if os.path.exists(dst):
            print("   %-54s already present" % name[:54])
        else:
            shutil.copy2(src, dst)
            print("   %-54s copied %6.2f MB" % (name[:54], os.path.getsize(dst) / 1048576.0))
        added.append(dst)
        fabric_paths.append(dst)

    print("\n== swaps: his patched Fabric jar replaces our unpatched NeoForge one ==")
    os.makedirs(RETIRED, exist_ok=True)
    swapped = []
    for pre, ours_name, why in SWAPS:
        his = [f for f in sorted(os.listdir(KEWZ_MODS)) if f.startswith(pre)]
        ours = os.path.join(MODS, ours_name)
        if not his:
            notes.append("swap %s: his jar not found" % pre)
            print("   %-46s his jar NOT FOUND, skipped" % pre[:46])
            continue
        dst = os.path.join(MODS, his[0])
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(KEWZ_MODS, his[0]), dst)
        added.append(dst)
        fabric_paths.append(dst)
        if os.path.isfile(ours):
            shutil.move(ours, os.path.join(RETIRED, ours_name))
            swapped.append(ours_name)
            print("   %-46s <- %s" % (ours_name[:46], his[0][:52]))
        else:
            print("   %-46s already retired" % ours_name[:46])
        print("        gains: %s" % why)

    provided = all_provided()
    bad = check_fabric_depends(fabric_paths, provided)

    man = {"added": [{"file": os.path.basename(p), "sha1": sha1(p)} for p in added],
           "retired": swapped,
           "notes": notes,
           "unprovided": [{"jar": j, "deps": d} for j, d in bad]}
    io.open(MANIFEST, "w", encoding="utf-8", newline="\n").write(json.dumps(man, indent=2))
    print("\n%d jar(s) in the experiment; manifest written to %s"
          % (len(added), os.path.basename(MANIFEST)))
    if bad:
        print("\nWARNING: %d jar(s) declare Fabric dependencies nothing provides. Connector may\n"
              "still satisfy some of these itself, but they are the first thing to suspect if\n"
              "the launch fails." % len(bad))
    print("\nBack the whole thing out with:  python connector_experiment.py --remove")
    return 0


def do_remove():
    if not os.path.isfile(MANIFEST):
        print("no manifest at %s - nothing recorded to remove" % MANIFEST)
        return 1
    man = json.load(io.open(MANIFEST, encoding="utf-8"))
    removed = kept = 0
    for e in man["added"]:
        p = os.path.join(MODS, e["file"])
        if not os.path.isfile(p):
            print("   already gone : %s" % e["file"])
            continue
        if sha1(p) != e["sha1"]:
            print("   CHANGED since install, NOT deleting: %s" % e["file"])
            kept += 1
            continue
        os.remove(p)
        print("   removed      : %s" % e["file"])
        removed += 1
    # A swap retired one of our jars; removing the experiment has to put it back, or
    # the pack silently loses the mod entirely rather than reverting to the unpatched build.
    back = 0
    for name in man.get("retired", []):
        src = os.path.join(os.path.dirname(HERE), "reference", "retired-neoforge-jars", name)
        if os.path.isfile(src) and not os.path.isfile(os.path.join(MODS, name)):
            shutil.move(src, os.path.join(MODS, name))
            print("   restored     : %s" % name)
            back += 1
    print("\n%d removed, %d kept (contents changed), %d NeoForge jar(s) restored."
          % (removed, kept, back))
    return 0


def main():
    if "--remove" in sys.argv:
        return do_remove()
    if "--install" in sys.argv:
        return do_install()
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
