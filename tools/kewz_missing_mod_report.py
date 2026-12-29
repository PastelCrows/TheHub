# -*- coding: utf-8 -*-
"""Which of Kewz's mods that we lack can actually be added on NeoForge 1.21.1?

The backlog tracked the mod gap as "13 originals, 33 recompiles". The real gap is 121 modIds,
of which only ~44 are Kewz-authored. The rest are ordinary third-party mods - and the useful
question for each is not "is it missing" but "does a NeoForge 1.21.1 build even exist".

Kewz's jars are on disk, so each one can be identified exactly by sha512 through Modrinth's
version_files endpoint - no guessing from names, which is how you end up with the wrong mod.
Once the project is known, its version list says whether NeoForge 1.21.1 is supported.

Output is three buckets:
  ADDABLE    - a NeoForge 1.21.1 build exists; this is the shortlist worth acting on
  FABRIC     - on Modrinth but no NeoForge 1.21.1 build; needs Sinytra or a port, or drop it
  UNKNOWN    - hash not on Modrinth (CurseForge-only, or Kewz's own build)

Kewz's instance is READ-ONLY - jars are only hashed, never moved.

    python kewz_missing_mod_report.py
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

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"
HERE = os.path.dirname(os.path.abspath(__file__))


def api(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data,
                                 headers={"User-Agent": UA,
                                          "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            return None
        except Exception:
            time.sleep(2)
    return None


def jar_modids(path):
    try:
        z = zipfile.ZipFile(path)
    except Exception:
        return []
    out = []
    for member in ("META-INF/neoforge.mods.toml", "fabric.mod.json"):
        try:
            t = z.read(member).decode("utf-8", "replace")
        except Exception:
            continue
        if member.endswith("json"):
            try:
                out.append(json.loads(t).get("id", ""))
            except Exception:
                pass
        else:
            for b in re.split(r"^\s*\[\[mods\]\]", t, flags=re.M)[1:]:
                b = re.split(r"^\s*\[\[", b, flags=re.M)[0]
                m = re.search(r'modId\s*=\s*"([^"]+)"', b)
                if m:
                    out.append(m.group(1))
        break
    return [x for x in out if x]


def norm(mid):
    """Same mod, different loader, different id punctuation.

    Cloth Config declares `cloth-config` on Fabric and `cloth_config` on NeoForge; so does
    sodium-extra. Comparing ids literally reports both as missing when we already have them,
    which inflated the gap. Same family as the slugs-are-not-modIds lesson.
    """
    return mid.lower().replace("-", "_")


def index(inst):
    md = os.path.join(PRISM, inst, "minecraft", "mods")
    out = {}
    for j in sorted(os.listdir(md)):
        if j.endswith(".jar"):
            for m in jar_modids(os.path.join(md, j)):
                out.setdefault(norm(m), os.path.join(md, j))
    return out


def main():
    kewz = index("Kewz's Cobblemon")
    ours = set(index("Cobblemon NeoForge"))
    missing = sorted(set(kewz) - ours)
    # one entry per JAR, not per modId - a jar providing three ids is one decision
    jars = {}
    for m in missing:
        jars.setdefault(kewz[m], []).append(m)
    # Kewz's own builds are a separate workstream (his originals and recompiles)
    jars = {j: ids for j, ids in jars.items() if "kewz" not in os.path.basename(j).lower()}
    print("missing modIds: %d across %d non-Kewz jars\n" % (len(missing), len(jars)))

    hashes = {}
    for j in jars:
        h = hashlib.sha512()
        with io.open(j, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        hashes[h.hexdigest()] = j

    found = api("https://api.modrinth.com/v2/version_files",
                {"hashes": list(hashes), "algorithm": "sha512"}) or {}
    print("identified on Modrinth by hash: %d of %d\n" % (len(found), len(hashes)))

    addable, fabric_only, unknown = [], [], []
    for h, j in sorted(hashes.items(), key=lambda kv: os.path.basename(kv[1]).lower()):
        name = os.path.basename(j)
        v = found.get(h)
        if not v:
            unknown.append((name, jars[j]))
            continue
        pid = v["project_id"]
        vers = api("https://api.modrinth.com/v2/project/%s/version"
                   "?loaders=%%5B%%22neoforge%%22%%5D&game_versions=%%5B%%221.21.1%%22%%5D"
                   % pid)
        if vers:
            # "A NeoForge build exists" is not the same as "we can run it". EMI addons are
            # the case in point: four of them build for NeoForge, and we deliberately do not
            # have EMI - it NPE-looped world creation alongside JEI and was removed.
            missing_deps = []
            for d in vers[0].get("dependencies", []):
                if d.get("dependency_type") != "required" or not d.get("project_id"):
                    continue
                dp = api("https://api.modrinth.com/v2/project/" + d["project_id"])
                time.sleep(0.12)
                slug = norm(dp.get("slug", "")) if dp else ""
                if slug and slug not in ours and slug.replace("_", "") not in {
                        o.replace("_", "") for o in ours}:
                    missing_deps.append(dp.get("slug"))
            addable.append((name, jars[j], pid, vers[0]["version_number"], missing_deps))
        else:
            fabric_only.append((name, jars[j], pid))
        time.sleep(0.12)

    print("=" * 94)
    ready = [a for a in addable if not a[4]]
    blocked = [a for a in addable if a[4]]
    print("ADDABLE and dependency-clean: %d" % len(ready))
    for n, ids, pid, ver, _ in ready:
        print("  %-52s %-16s %s" % (n[:52], ver[:16], ",".join(ids)[:26]))
    print("\nNeoForge build exists but we lack a required dependency: %d" % len(blocked))
    for n, ids, pid, ver, md in blocked:
        print("  %-52s needs: %s" % (n[:52], ", ".join(md)[:34]))
    print("\nNo NeoForge 1.21.1 build (Fabric-only): %d" % len(fabric_only))
    for n, ids, pid in fabric_only:
        print("  %-52s %s" % (n[:52], ",".join(ids)[:30]))
    print("\nNot identified by hash (CurseForge-only or a custom build): %d" % len(unknown))
    for n, ids in unknown:
        print("  %-52s %s" % (n[:52], ",".join(ids)[:30]))

    out = os.path.join(HERE, "_kewz_missing_report.json")
    io.open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(
        {"addable": [{"jar": n, "modids": i, "project": p, "latest": v,
                      "missing_deps": md} for n, i, p, v, md in addable],
         "fabric_only": [{"jar": n, "modids": i, "project": p}
                         for n, i, p in fabric_only],
         "unknown": [{"jar": n, "modids": i} for n, i in unknown]}, indent=2))
    print("\nwrote " + out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
