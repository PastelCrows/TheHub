# -*- coding: utf-8 -*-
"""How much of a Fabric-only mod is actually loader-specific? Cost a port before committing to it.

WHY. Nine of the content mods Kewz's server has (item 60) ship no NeoForge build, holding about
870 of the 1,566 items we lack. "We could probably port them relatively easily" is a reasonable
guess, and this is what would make it a measurement instead.

A content mod is mostly loader-AGNOSTIC: `assets/` models, textures, lang, and `data/` recipes,
loot tables and tags are the same bytes on either loader. What has to be rewritten is the
registration and event code, and what makes a port genuinely hard is mixins - those target
specific method signatures and reference Fabric's own classes.

So each jar is split four ways:

    data/assets    reusable as-is
    registry-ish   classes that only touch registries/DeferredRegister-equivalents - mechanical
    mixins         .mixins.json configs and the classes they name - the expensive part
    other code     everything else, which has to be read to be costed

and the Fabric API modules it depends on are listed, because a mod leaning on
`fabric-object-builder-api` is a different job from one leaning on `fabric-rendering-v1`.

The verdict column is deliberately coarse. A jar with no mixins and few classes is a port
somebody can finish in an evening; a jar with rendering mixins is not, whatever the item count
says.

ALSO CHECKS THE OTHER ROUTE. Sinytra Connector 2.0.0-beta.17 exists for 1.21.1, which runs
Fabric mods on NeoForge with no porting at all. `--connector` reports whether our instance could
take it: the blocker is duplicate modIds, since Iris already nests four Fabric API modules and
owo-lib provides `fabric_api`.

    python fabric_port_cost.py
    python fabric_port_cost.py --connector
"""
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

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
CACHE = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "fabricport")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"

# slug -> (namespace, items) from item 60's measurement. Slug, not namespace, because the two
# differ for several of these - casinorocket ships as casinorocket-additions.
TARGETS = [
    ("pokeblocks", "pokeblocks", 360),
    ("lumymon", "lumymon", 213),
    ("modernlights", "modernlights", 193),
    ("cobblecuisine", "cobblecuisine", 175),
    ("casinorocket-additions", "casinorocket", 98),
    ("camping", "camping", 46),
    ("cobblemon-recall-beams", "cobblemon_beams", 31),
    ("playingcards", "playingcards", 10),
    ("cobblepcenhanced", "cobblepcenhanced", 1),
]

REGISTRY_HINTS = (b"net/minecraft/core/Registry", b"net/minecraft/class_2378",
                  b"RegistryKey", b"class_5321", b"Registries", b"class_7923")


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


def fetch(slug):
    os.makedirs(CACHE, exist_ok=True)
    vers = api("https://api.modrinth.com/v2/project/%s/version" % slug) or []
    ok = [v for v in vers if "1.21.1" in v.get("game_versions", [])
          and "fabric" in [l.lower() for l in v.get("loaders", [])]]
    if not ok:
        return None, None
    v = ok[0]
    f = ([x for x in v["files"] if x.get("primary")] or v["files"])[0]
    dst = os.path.join(CACHE, f["filename"])
    if not (os.path.isfile(dst) and os.path.getsize(dst) > 0):
        req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
        io.open(dst, "wb").write(urllib.request.urlopen(req, timeout=300).read())
    return dst, v["version_number"]


def profile(path):
    z = zipfile.ZipFile(path)
    names = [n for n in z.namelist() if not n.endswith("/")]
    data = [n for n in names if n.startswith(("data/", "assets/"))]
    classes = [n for n in names if n.endswith(".class")]
    cfgs = [n for n in names if n.endswith(".mixins.json")]
    mixin_classes = set()
    for c in cfgs:
        try:
            d = json.loads(z.read(c).decode("utf-8", "replace"))
        except Exception:
            continue
        pkg = (d.get("package") or "").replace(".", "/")
        for key in ("mixins", "client", "server"):
            for m in d.get(key, []) or []:
                mixin_classes.add("%s/%s.class" % (pkg, m.replace(".", "/")))
    mixins = [c for c in classes if c in mixin_classes]
    rest = [c for c in classes if c not in mixin_classes]
    registryish = 0
    for c in rest:
        try:
            b = z.read(c)
        except Exception:
            continue
        if any(h in b for h in REGISTRY_HINTS):
            registryish += 1
    deps = {}
    try:
        fm = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
        deps = fm.get("depends", {}) or {}
    except Exception:
        pass
    fabdeps = sorted(k for k in deps if k.startswith("fabric") and k != "fabricloader")
    return {"entries": len(names), "data": len(data), "classes": len(classes),
            "mixin_cfgs": len(cfgs), "mixins": len(mixins),
            "other": len(rest) - registryish, "registryish": registryish,
            "fabdeps": fabdeps,
            "size": os.path.getsize(path)}


def verdict(p):
    if p["mixins"] == 0 and p["classes"] <= 40:
        return "EASY - no mixins, small code surface"
    if p["mixins"] == 0:
        return "MEDIUM - no mixins but %d classes" % p["classes"]
    if p["mixins"] <= 3:
        return "MEDIUM - %d mixin(s) to retarget" % p["mixins"]
    return "HARD - %d mixins" % p["mixins"]


def connector_check():
    print("== Sinytra Connector route: would our instance take it? ==")
    import collections
    prov = collections.defaultdict(list)

    def scan_bytes(b, label):
        try:
            z = zipfile.ZipFile(io.BytesIO(b))
        except Exception:
            return
        try:
            t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
            for m in re.finditer(r'modId\s*=\s*"([^"]+)"', t):
                prov[m.group(1).lower()].append(label)
        except Exception:
            pass

    for j in sorted(os.listdir(MODS)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(MODS, j))
        except Exception:
            continue
        try:
            t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
            for m in re.finditer(r'modId\s*=\s*"([^"]+)"', t):
                prov[m.group(1).lower()].append(j)
        except Exception:
            pass
        for n in z.namelist():
            if n.endswith(".jar") and n.startswith(("META-INF/jarjar/", "META-INF/jars/")):
                try:
                    scan_bytes(z.read(n), j + " > " + n.rsplit("/", 1)[-1])
                except Exception:
                    pass
    fab = {k: v for k, v in prov.items() if k.startswith("fabric")}
    print("   fabric modIds already provided here: %d" % len(fab))
    for k in sorted(fab):
        print("      %-40s <- %s" % (k, "; ".join(sorted(set(fab[k])))[:60]))
    print("\n   Forgified Fabric API ships these same modIds, so installing it alongside risks")
    print("   duplicate modIds - a hard NeoForge load failure. JarJar dedupes NESTED jars by")
    print("   modId and version, so it may resolve; the only way to know is to install both and")
    print("   run validate_instance.py, which reports duplicates without launching.")
    return 0


def main():
    if "--connector" in sys.argv:
        return connector_check()
    rows = []
    print("%-26s %6s %7s %7s %6s %6s  %s"
          % ("mod", "items", "entries", "data", "class", "mixin", "fabric API deps"))
    print("-" * 104)
    for slug, ns, items in TARGETS:
        path, ver = fetch(slug)
        if not path:
            print("%-26s %6d  no Fabric 1.21.1 build found on Modrinth" % (ns, items))
            continue
        p = profile(path)
        rows.append((ns, items, p))
        print("%-26s %6d %7d %7d %6d %6d  %s"
              % (ns, items, p["entries"], p["data"], p["classes"], p["mixins"],
                 ",".join(x.replace("fabric-", "") for x in p["fabdeps"])[:34]))
        time.sleep(0.15)

    print("\n%-26s %-44s %s" % ("mod", "verdict", "reusable data/assets"))
    print("-" * 104)
    easy = med = hard = 0
    for ns, items, p in rows:
        v = verdict(p)
        easy += v.startswith("EASY")
        med += v.startswith("MEDIUM")
        hard += v.startswith("HARD")
        pct = 100.0 * p["data"] / max(p["entries"], 1)
        print("%-26s %-44s %d of %d entries (%.0f%%)"
              % (ns, v, p["data"], p["entries"], pct))
    print("\nEASY %d   MEDIUM %d   HARD %d" % (easy, med, hard))
    print("\nThe data/assets column is the part that needs no porting at all - it is the same")
    print("bytes on either loader. A high percentage there with zero mixins is the profile of a")
    print("mod that is a mechanical port; mixins are what make one expensive.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
