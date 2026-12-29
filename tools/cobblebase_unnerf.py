# -*- coding: utf-8 -*-
"""Undo Cobblebase 1.3.0's "Balance & Immersion" pass without downgrading the mod.

WHICH NERF. Not 2.0's min/max pasture caps - that was a wrong guess, see item 50. The pass the
dev actually labelled balance is in **1.3.0** (2026-04-04), and 2.0's notes do not mention it
because "everything since 1.5 has been consolidated into one release":

    - Standardized cooldowns - All jobs use 300s base cooldown
    - Harvester cooldown - 60s base
    - All loot table item counts halved - reduced item spam across 27 loot tables
    - Mining: 1 drop per cooldown - no more burst looting after cooldown
    - Growth Aura nerfed - pulse 3s -> 30s, crops per pulse 2-16 -> 1-3
    - Honey loot reduced

So the version the original request asked for - "whatever is before 2.0" - would NOT have helped:
1.5.4 already carries all of it. The last build without it is 1.2.0.

THE METHOD. Diff 1.2.0 against 1.3.0 to isolate exactly what that one release changed, then
apply those specific values onto the INSTALLED build. Restoring 1.2.0's files wholesale would
also revert seven months of unrelated work - new jobs, Cobblemon 1.8 item renames, new loot
entries. Only the measured 1.3.0 delta is undone.

TWO OUTPUTS, both of which the mod already supports - no mixin needed:

  * `<world>/cobblebase_job_overrides.json` - `JobConfigOverrides` reads this as a
    `Map<String, JobOverride>` with per-skill `cooldownSeconds`, `searchRadius`, `enabled` and
    `tuning`. Keys are full skill ids, because `SkillRegistry.register` does
    `skills[skill.id] = skill` and `id` is the JSON's own `"cobblebase:harvester"` form.
  * `datapacks/cobblebase-unnerf.zip` - a datapack overriding `data/cobblebase/loot_table/*`.
    Goes in the INSTANCE's `datapacks/`, which `config/global_packs.toml` lists under
    `[datapacks] required`, so GlobalPacks applies it to every world automatically rather than
    one save at a time.

A caveat the radius half of this cannot fix: `JobOverride.searchRadius` is only consulted for
BUFF executors. `SkillRegistry.getEffectiveRadius` sends every active job straight to
`CobblebaseConfig.jobSearchRadius(pos)`, so an active job's radius comes from Pasture Range and
nothing else - that is handled separately by raising `pastureRangeMax`.

    python cobblebase_unnerf.py --dry
    python cobblebase_unnerf.py
"""
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
INST = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft")
CACHE = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "cobblebase")
UA = "hub-pack-tools/1.0 (https://github.com/PastelCrows/TheHub)"

PRE = "1.2.0+1.7.0"      # last build before the balance pass
POST = "1.3.0+1.7.0"     # the balance pass itself
LOOT = "data/cobblebase/loot_table/"
SKILLS = "data/cobblebase/skills/"

# Entries Cobblemon 1.8 renamed, so a pre-nerf count can still be matched to the entry it
# belongs to. Measured from the 1.5.4 -> 2.0.1 loot-table diff, not guessed: the only one
# that affects a HALVED count is the nugget, which became a tag entry.
RENAMES = {
    "cobblemon:nugget": "c:nuggets",
    "cobblemon:linking_cord": "cobblemon:link_cable",
    "cobblemon:candied_berries": "cobblemon:candied_berry",
    "cobblemon:x_defense": "cobblemon:x_defence",
    "cobblemon:old_amber": "cobblemon:old_amber_fossil",
}


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())


def jar_for(version):
    """Cached NeoForge build of one cobblebase version."""
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, "cobblebase-%s.jar" % version.replace("+", "_"))
    if os.path.isfile(dst) and os.path.getsize(dst) > 0:
        return dst
    for v in api("https://api.modrinth.com/v2/project/cobblebase/version"):
        if v["version_number"] == version and "neoforge" in [l.lower() for l in v["loaders"]]:
            f = ([x for x in v["files"] if x.get("primary")] or v["files"])[0]
            req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
            io.open(dst, "wb").write(urllib.request.urlopen(req, timeout=240).read())
            return dst
    return None


def installed_jar():
    md = os.path.join(INST, "mods")
    for f in sorted(os.listdir(md)):
        if f.startswith("cobblebase-") and f.endswith(".jar"):
            return os.path.join(md, f)
    return None


def read_dir(jar, prefix):
    z = zipfile.ZipFile(jar)
    return {n[len(prefix):]: json.loads(z.read(n))
            for n in z.namelist() if n.startswith(prefix) and n.endswith(".json")}


def skills_by_id(jar):
    out = {}
    for name, d in read_dir(jar, SKILLS).items():
        out[d.get("id") or name] = d
    return out


def counts_of(table):
    """(item name, function index) -> count spec, plus each pool's rolls."""
    out, rolls = {}, {}
    for pi, pool in enumerate(table.get("pools", [])):
        rolls[pi] = pool.get("rolls")
        for entry in pool.get("entries", []):
            item = entry.get("name")
            for fi, fn in enumerate(entry.get("functions", []) or []):
                if fn.get("function") in ("set_count", "minecraft:set_count"):
                    out[(pi, item, fi)] = fn.get("count")
    return out, rolls


def main():
    dry = "--dry" in sys.argv
    pre, post, now = jar_for(PRE), jar_for(POST), installed_jar()
    if not (pre and post and now):
        print("could not resolve jars (pre=%s post=%s installed=%s)"
              % (bool(pre), bool(post), bool(now)))
        return 1
    print("pre-nerf   : %s" % os.path.basename(pre))
    print("the nerf   : %s" % os.path.basename(post))
    print("installed  : %s\n" % os.path.basename(now))

    # ---- 1. cooldowns the 1.3.0 pass changed ---------------------------------------
    sa, sb, sc = skills_by_id(pre), skills_by_id(post), skills_by_id(now)
    overrides, skipped = {}, []
    for sid in sorted(sc):
        if sid not in sa or sid not in sb:
            continue                                  # did not exist across the boundary
        ca, cb = sa[sid].get("cooldownSeconds"), sb[sid].get("cooldownSeconds")
        if ca is None or cb is None or ca == cb:
            continue                                  # 1.3.0 did not change this one
        cc = sc[sid].get("cooldownSeconds")
        if cc != cb:
            skipped.append((sid, ca, cb, cc))         # changed again since; leave it alone
            continue
        overrides[sid] = {"cooldownSeconds": ca, "searchRadius": None,
                          "enabled": True, "tuning": {}}
    print("cooldowns restored to pre-1.3.0 values: %d skill(s)" % len(overrides))
    for sid in sorted(overrides):
        print("   %-30s %4ss  (was nerfed to %ss)"
              % (sid, overrides[sid]["cooldownSeconds"], sc[sid].get("cooldownSeconds")))
    for sid, ca, cb, cc in skipped:
        print("   SKIPPED %-26s 1.2.0=%s 1.3.0=%s installed=%s - changed again since, "
              "not ours to revert" % (sid, ca, cb, cc))

    # ---- 2. loot counts the 1.3.0 pass halved --------------------------------------
    la, lb, lc = read_dir(pre, LOOT), read_dir(post, LOOT), read_dir(now, LOOT)
    rebuilt, unmatched, roll_fixes = {}, [], 0
    for name in sorted(lc):
        if name not in la or name not in lb:
            continue
        ca, ra = counts_of(la[name])
        cb, rb = counts_of(lb[name])
        nerfed = {k: ca[k] for k in ca if k in cb and ca[k] != cb[k]}
        # 1.3.0 did not only halve counts - for the four mining tables it DELETED the
        # set_count function from every entry, which is how "Mining: 1 drop per cooldown"
        # was implemented. An entry with no set_count drops exactly one. Those have to be
        # re-added, not edited, so they are tracked separately and keyed by (pool, item)
        # because the function index they used to sit at no longer exists.
        removed = {}
        for (pi, item, fi), spec in ca.items():
            if (pi, item, fi) not in cb and not any(k[0] == pi and k[1] == item for k in cb):
                removed[(pi, item)] = spec
        rolls_nerfed = {p: ra[p] for p in ra if p in rb and ra[p] != rb[p]}
        if not nerfed and not rolls_nerfed and not removed:
            continue
        table = json.loads(json.dumps(lc[name]))      # deep copy of the INSTALLED table
        applied = 0
        for pi, pool in enumerate(table.get("pools", [])):
            if pi in rolls_nerfed:
                pool["rolls"] = rolls_nerfed[pi]
                roll_fixes += 1
            for entry in pool.get("entries", []):
                item = entry.get("name")
                key2 = (pi, item)
                have_count = any(f.get("function") in ("set_count", "minecraft:set_count")
                                 for f in (entry.get("functions") or []))
                if key2 in removed and not have_count:
                    entry.setdefault("functions", []).append(
                        {"function": "set_count", "count": removed[key2]})
                    applied += 1
                for fi, fn in enumerate(entry.get("functions", []) or []):
                    if fn.get("function") not in ("set_count", "minecraft:set_count"):
                        continue
                    if (pi, item, fi) in nerfed:
                        fn["count"] = nerfed[(pi, item, fi)]
                        applied += 1
                        continue
                    # the entry may have been renamed since; match the old name to the new one
                    for old_name, new_name in RENAMES.items():
                        if new_name == item and (pi, old_name, fi) in nerfed:
                            fn["count"] = nerfed[(pi, old_name, fi)]
                            applied += 1
                            break
        after = counts_of(table)[0]
        missing = []
        for k2 in removed:
            if not any(a[0] == k2[0] and a[1] == k2[1] for a in after):
                missing.append((k2[0], k2[1], 0))
        for k in nerfed:
            pi, item, fi = k
            alt = (pi, RENAMES.get(item, item), fi)
            if after.get(k) == nerfed[k] or after.get(alt) == nerfed[k]:
                continue
            missing.append(k)
        if applied:
            rebuilt[name] = table
        for k in missing:
            unmatched.append((name, k[1]))
    print("\nloot tables rewritten: %d   pool rolls restored: %d" % (len(rebuilt), roll_fixes))
    for name in sorted(rebuilt)[:8]:
        print("   %s" % name)
    if len(rebuilt) > 8:
        print("   ... and %d more" % (len(rebuilt) - 8))
    if unmatched:
        print("\n%d (table, item) pair(s) could NOT be matched in the installed build - most"
              % len(unmatched))
        print("likely renamed by Cobblemon 1.8 or removed. Left at the installed value:")
        for name, item in unmatched[:12]:
            print("   %-30s %s" % (name[:30], item))

    if dry:
        print("\ndry run - nothing written")
        return 0

    # ---- 3. write both artefacts ---------------------------------------------------
    saves = os.path.join(INST, "saves")
    worlds = [d for d in sorted(os.listdir(saves))
              if os.path.isdir(os.path.join(saves, d))] if os.path.isdir(saves) else []
    for w in worlds:
        p = os.path.join(saves, w, "cobblebase_job_overrides.json")
        if os.path.isfile(p):
            shutil.copy2(p, p + ".bak")
            print("\nbacked up existing overrides -> %s.bak" % os.path.basename(p))
        io.open(p, "w", encoding="utf-8", newline="\n").write(
            json.dumps(overrides, indent=2, sort_keys=True) + "\n")
        print("wrote %s" % p)
    if not worlds:
        print("\nno worlds yet - job overrides are per world and will need writing on creation")

    dp = os.path.join(INST, "datapacks", "cobblebase-unnerf.zip")
    os.makedirs(os.path.dirname(dp), exist_ok=True)
    with zipfile.ZipFile(dp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack.mcmeta", json.dumps({
            "pack": {"pack_format": 48,
                     "description": "Restores Cobblebase loot counts to pre-1.3.0 values"}
        }, indent=2))
        for name, table in sorted(rebuilt.items()):
            z.writestr(LOOT + name, json.dumps(table, indent=2))
    print("wrote %s  (%d entries, %.1f KB)"
          % (dp, len(rebuilt) + 1, os.path.getsize(dp) / 1024.0))
    print("\nInstance `datapacks/` is listed under [datapacks] required in"
          " config/global_packs.toml, so this applies to every world without being enabled"
          " per save.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
