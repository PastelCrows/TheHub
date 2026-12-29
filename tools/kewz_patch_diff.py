# -*- coding: utf-8 -*-
"""For each Kewz-customised jar, work out what the patch IS and whether it is still needed.

The recipe, proven by hand on fightorflight (item 42):

  1. Diff the Kewz jar against the upstream release at the SAME base version. That difference
     is the patch - usually a handful of entries out of hundreds, not a whole mod.
  2. Split it into plumbing (fabric.mod.json, mixin refmaps, manifests) and behaviour (.class).
  3. Hash-compare each changed class against the LATEST upstream release. Classes upstream has
     since touched are probably fixed there; classes it has never touched are still outstanding.
  4. Only what survives step 3 is real porting work.

Step 3 says PROBABLY. Upstream changing a class is not proof it fixed the same thing - it is
strong enough to order the work, not to skip verifying the ones that matter.

Only jars whose base mod we actually run on NeoForge are considered; porting a patch to a mod
we do not have has no destination (item 41).

Kewz's instance is READ-ONLY. Downloads are cached in the scratchpad.

    python kewz_patch_diff.py --list        # what it would examine
    python kewz_patch_diff.py               # run it
    python kewz_patch_diff.py --only gravelmon
"""
import hashlib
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
KEWZ = os.path.join(PRISM, "Kewz's Cobblemon", "minecraft", "mods")
OURS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
# Cache filenames include the LOADER. Without it, a NeoForge build downloaded on an
# earlier run is silently reused as though it were the Fabric one, and every class
# in the mod reports as changed.
CACHE = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "kewzdiff")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"

PLUMBING = re.compile(r"(fabric\.mod\.json|refmap|MANIFEST\.MF|\.mixins\.json|"
                      r"mods\.toml|quilt\.mod\.json|\.sha256|\.md5)$", re.I)
# data/ and assets/ are DATAPACK and RESOURCE PACK content. They are loader-agnostic and
# reproducible without compiling anything - which is exactly the distinction that made 27 of
# his datapacks portable in an afternoon. Counting them as "behaviour to port" overstated the
# work badly: lively-mons alone showed 72 "outstanding classes" that are all species JSON.
DATAISH = re.compile(r"^(data|assets)/", re.I)

# Modrinth's search cannot find everything. These were identified by hand.
PROJECT_OVERRIDE = {
    "fightorflight": "cTdIg5HZ",      # Fight or Flight REBORN, not the original project
}


def norm(x):
    return x.lower().replace("-", "_")


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (attempt + 1))
        except Exception:
            time.sleep(2)
    return None


def fetch(url, name):
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, name)
    if os.path.isfile(dst) and os.path.getsize(dst) > 0:
        return dst
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=240) as r, io.open(dst, "wb") as f:
            f.write(r.read())
    except Exception:
        return None
    return dst


def meta(path):
    """(modid, display name, version) from whichever manifest the jar carries."""
    try:
        z = zipfile.ZipFile(path)
    except Exception:
        return None, None, None
    try:
        d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
        return d.get("id"), d.get("name"), d.get("version")
    except Exception:
        pass
    try:
        t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
        mid = re.search(r'modId\s*=\s*"([^"]+)"', t)
        ver = re.search(r'version\s*=\s*"([^"]+)"', t)
        nm = re.search(r'displayName\s*=\s*"([^"]+)"', t)
        return (mid.group(1) if mid else None, nm.group(1) if nm else None,
                ver.group(1) if ver else None)
    except Exception:
        return None, None, None


def base_version(v):
    """Strip Kewz's suffix: '0.11.0+c182r1' -> '0.11.0', '2.3.0+kewz.x' -> '2.3.0'."""
    if not v:
        return None
    return re.split(r"[+\-]kewz|\+", v)[0]


def find_project(modid, name):
    if norm(modid or "") in PROJECT_OVERRIDE:
        return PROJECT_OVERRIDE[norm(modid)], norm(modid)
    for q in [x for x in (modid, name) if x]:
        hits = api("https://api.modrinth.com/v2/search?limit=5&query="
                   + urllib.parse.quote(q)
                   + "&facets=" + urllib.parse.quote('[["project_type:mod"]]'))
        for h in (hits or {}).get("hits", []):
            if norm(h["slug"]) == norm(modid or "") or norm(h["title"]) == norm(name or ""):
                return h["project_id"], h["slug"]
        if hits and hits.get("hits"):
            return hits["hits"][0]["project_id"], hits["hits"][0]["slug"]
    return None, None


def entries(path):
    z = zipfile.ZipFile(path)
    return {n: hashlib.sha1(z.read(n)).hexdigest()
            for n in z.namelist() if not n.endswith("/")}


def installed_modids():
    ids = set()
    for j in os.listdir(OURS):
        if not j.endswith(".jar"):
            continue
        mid, _, _ = meta(os.path.join(OURS, j))
        if mid:
            ids.add(norm(mid))
    return ids


def main():
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].lower()
    listing = "--list" in sys.argv

    ours = installed_modids()
    targets = []
    for j in sorted(os.listdir(KEWZ)):
        if not (j.endswith(".jar") and "kewz" in j.lower()):
            continue
        mid, nm, ver = meta(os.path.join(KEWZ, j))
        if not mid or norm(mid) not in ours:
            continue
        if only and only not in j.lower() and only not in norm(mid):
            continue
        targets.append((j, mid, nm, ver))

    print("%d Kewz jars whose base mod we run\n" % len(targets))
    if listing:
        for j, mid, nm, ver in targets:
            print("  %-26s %-16s %s" % (norm(mid)[:26], base_version(ver) or "?", j[:52]))
        return 0

    outstanding, superseded, unresolved = [], [], []
    for j, mid, nm, ver in targets:
        base = base_version(ver)
        pid, slug = find_project(mid, nm)
        if not pid or not base:
            unresolved.append((mid, "no Modrinth project or version"))
            print("  %-24s UNRESOLVED" % norm(mid)[:24])
            continue
        vers = api("https://api.modrinth.com/v2/project/%s/version" % pid) or []
        # MUST match the loader too. Kewz's jars are Fabric; picking whichever build
        # happened to match the version number first meant diffing a Fabric jar against a
        # NEOFORGE one, which reports the entire mod as changed. fightorflight came back as
        # 112 changed classes that way, against 3 when diffed correctly.
        # Version + loader + GAME VERSION. Matching only the first two compared Kewz's
        # 1.21.1 build of packed_packs against upstream's 26.2 build of the same version
        # number, which differs by a whole Minecraft release - nested jars, compat modules
        # and all. Reported as 72 classes of "work" that were a target mismatch.
        same = [v for v in vers
                if v["version_number"].split("+")[0] == base
                and any(l.lower() == "fabric" for l in v.get("loaders", []))
                and "1.21.1" in v.get("game_versions", [])]
        if not same:
            unresolved.append((mid, "upstream %s not published" % base))
            print("  %-24s upstream %s not found (slug %s)" % (norm(mid)[:24], base, slug))
            continue
        fab = [v for v in vers
               if any(l.lower() == "fabric" for l in v.get("loaders", []))
               and "1.21.1" in v.get("game_versions", [])]
        latest = (fab or vers)[0]
        a = fetch(([f for f in same[0]["files"] if f.get("primary")]
                   or same[0]["files"])[0]["url"],
                  "%s-%s-fabric.jar" % (norm(mid), base))
        b = fetch(([f for f in latest["files"] if f.get("primary")]
                   or latest["files"])[0]["url"],
                  "%s-%s-%s.jar" % (norm(mid),
                                    latest["version_number"].replace("/", "_"),
                                    "-".join(sorted(latest.get("loaders", [])))))
        if not a:
            unresolved.append((mid, "download failed"))
            continue
        try:
            k, up = entries(os.path.join(KEWZ, j)), entries(a)
        except Exception as e:
            unresolved.append((mid, "unreadable: %s" % e))
            continue
        changed = sorted(n for n in set(k) & set(up) if k[n] != up[n])
        added = sorted(set(k) - set(up))
        touched = changed + added
        plumb = [n for n in touched if PLUMBING.search(n)]
        dataish = [n for n in touched if not PLUMBING.search(n) and DATAISH.search(n)]
        beh = [n for n in touched
               if not PLUMBING.search(n) and not DATAISH.search(n)]
        still = beh
        if b and b != a:
            try:
                newest = entries(b)
                # A class KEWZ WROTE cannot have been superseded upstream - upstream has never
                # had it. The original filter was `n in newest and ...`, which silently dropped
                # every such class from the outstanding list: GravelmonBallCompat and its three
                # nested classes vanished from the catchrate_display report and surfaced only
                # because another class's two-line diff referenced a type absent from both jars.
                # The four earlier bugs here all INFLATED the count; this one hid work.
                still = [n for n in beh
                         if n not in up                        # Kewz authored it
                         or n not in newest                    # upstream has since deleted it
                         or newest[n] == up.get(n)]            # upstream never touched it
            except Exception:
                pass
        shared = len(set(k) & set(up)) or 1
        recompile = len(changed) / float(shared) > 0.25
        if recompile:
            beh = [n for n in added if not PLUMBING.search(n) and not DATAISH.search(n)]
            still = beh
        print("  %-24s %scode:%-4d data:%-4d plumbing:%-3d | upstream %-12s | "
              "code still outstanding: %d"
              % (norm(mid)[:24], "RECOMPILE " if recompile else "",
                 len(beh), len(dataish), len(plumb),
                 latest["version_number"][:12], len(still)))
        for n in still[:4]:
            print("        ~ " + n)
        rec = (norm(mid), still, beh, dataish)
        (outstanding if still else superseded).append(rec)
        time.sleep(0.2)

    print("\n" + "=" * 92)
    print("outstanding (real porting work) : %d" % len(outstanding))
    print("probably superseded upstream    : %d" % len(superseded))
    print("unresolved                      : %d" % len(unresolved))
    data_only = [r for r in superseded + outstanding if r[3] and not r[1]]
    print("datapack/resource only (no compiling) : %d" % len(data_only))
    for mid, _, _, d in data_only:
        print("    %-26s %d data/asset entries" % (mid[:26], len(d)))
    for mid, why in unresolved:
        print("    %-26s %s" % (norm(mid)[:26], why))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_kewz_patch_diff.json")
    io.open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(
        {"outstanding": [{"mod": m, "classes": c, "data": d}
                         for m, c, _, d in outstanding],
         "superseded": [{"mod": m, "was": b, "data": d} for m, _, b, d in superseded],
         "unresolved": [{"mod": m, "why": w} for m, w in unresolved]}, indent=2))
    print("\nwrote " + out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
