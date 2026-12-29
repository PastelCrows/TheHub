# -*- coding: utf-8 -*-
"""Static pre-flight for the whole fleet. Everything checkable WITHOUT launching the game.

WHY. A launch costs minutes; a broken image path costs seconds to find. This exists so a test
session is spent on things that actually need the game running, not on faults a script could have
caught first.

It earned its place immediately. On its first run the check at (D) found **The Hub's title screen
was broken**: the working layout `hub_title.txt` had `is_enabled = false` while four
`hub_title_still_*.txt` layouts were enabled and pointed at `hub_still_1..4.png`, which do not
exist anywhere in the instance. That was left behind by parked menu work (item 13) and would have
been the first thing seen on launch. Fixed, and the check stays.

WHAT IT CANNOT DO. It never launches anything, never reads a log, and never proves behaviour.
Mixins that apply, spawns that fire, performance, and anything about how the game *feels* need
`SMOKE-TEST.md`, which is the in-game half of this.

SEVERITY. Three levels, and the distinction matters:
  * **FAIL** - the game or a feature is broken now. Fix before launching.
  * **WARN** - suspicious but possibly intended. Read it, decide, move on.
  * **PASS** - checked and sound.

Exit code is 1 if anything FAILed, else 0.

    python smoke_test.py                       # every instance
    python smoke_test.py --instance "The Hub"
    python smoke_test.py --cobblemon           # the Cobblemon pack, with the deep checks
    python smoke_test.py --verbose
"""
import collections
import io
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))

try:
    import tomllib
except Exception:
    tomllib = None

VERBOSE = "--verbose" in sys.argv
RESULTS = collections.Counter()
FAILLOG = []


def load_jsonc(text):
    """Parse JSON the way mod loaders actually do: tolerate a BOM and `//` / `/* */` comments.

    The first run of this tool reported 4 FAILs and **all four were this**: `lithostitched.json`,
    `wild_battle_api_rules.json` and `cobblemon_battle_tower/bp_shop_items.json` are JSONC - they
    carry `//` comments, which mods ship deliberately because their own parsers accept them - and
    `cobblemon-additions`' `village_pokemon.json` simply opens with a UTF-8 BOM.

    So strict `json.loads` is the wrong oracle here, and a checker that invents four failures is
    worse than no checker. Comments are stripped with a tiny state machine rather than a regex,
    because a naive `//` strip also eats the middle of `"https://..."`.
    """
    if text[:1] == "﻿":
        text = text[1:]
    out = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True; out.append(c); i += 1; continue
        if c == "/" and i + 1 < n:
            if text[i + 1] == "/":
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if text[i + 1] == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    i += 1
                i += 2
                continue
        out.append(c); i += 1
    stripped = "".join(out)
    # trailing commas are the other thing lenient parsers forgive
    stripped = re.sub(r",(\s*[}\]])", r"\1", stripped)
    return json.loads(stripped)


def report(level, inst, check, msg):
    RESULTS[level] += 1
    if level == "FAIL":
        FAILLOG.append("%s | %s | %s" % (inst, check, msg))
    if level != "PASS" or VERBOSE:
        print("    [%-4s] %-26s %s" % (level, check, msg))


def mc_dir(inst):
    for sub in ("minecraft", ".minecraft"):
        p = os.path.join(PRISM, inst, sub)
        if os.path.isdir(p):
            return p
    return None


# --------------------------------------------------------------------------- A
def check_instance(inst, mc):
    """Loader/MC version, and whether every jar is a readable zip."""
    pack = os.path.join(PRISM, inst, "mmc-pack.json")
    ver = {}
    if os.path.isfile(pack):
        try:
            d = json.load(io.open(pack, encoding="utf-8"))
            for c in d.get("components", []):
                nm = c.get("cachedName")
                if nm in ("Minecraft", "Fabric Loader", "NeoForge", "Forge", "Quilt Loader"):
                    ver[nm] = c.get("version")
            report("PASS", inst, "mmc-pack.json",
                   ", ".join("%s %s" % (k, v) for k, v in sorted(ver.items())))
        except Exception as e:
            report("FAIL", inst, "mmc-pack.json", "does not parse: %s" % e)
    else:
        report("WARN", inst, "mmc-pack.json", "absent")

    mods = os.path.join(mc, "mods")
    if not os.path.isdir(mods):
        report("WARN", inst, "mods dir", "absent")
        return ver, []
    jars = [j for j in sorted(os.listdir(mods)) if j.endswith(".jar")]
    disabled = [j for j in sorted(os.listdir(mods)) if j.endswith(".disabled")]

    # A corrupt or part-downloaded jar is a hard crash at boot and is invisible by eye.
    bad = []
    for j in jars:
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
            if z.testzip() is not None:
                bad.append(j)
        except Exception:
            bad.append(j)
    if bad:
        report("FAIL", inst, "jar integrity",
               "%d unreadable/corrupt: %s" % (len(bad), ", ".join(bad[:4])))
    else:
        report("PASS", inst, "jar integrity", "%d jars all readable" % len(jars))
    if disabled:
        report("PASS", inst, "disabled jars",
               "%d: %s" % (len(disabled), ", ".join(d[:46] for d in disabled[:3])))
    return ver, jars


def check_duplicate_modids(inst, mc, jars):
    """Two top-level jars claiming one modId is a boot failure.

    Only `[[mods]]` blocks count. An earlier version of this logic matched `modId` inside
    `[[dependencies]]` too and reported `minecraft` and `neoforge` as collisions - 7 findings,
    all noise. Nested (JarJar) jars are also skipped: the loader resolves those by version.
    """
    mods = os.path.join(mc, "mods")
    owners = collections.defaultdict(list)
    for j in jars:
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        for meta in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
            if meta not in z.namelist():
                continue
            try:
                txt = z.read(meta).decode("utf-8", "replace")
            except Exception:
                continue
            # keep only the [[mods]] sections
            for block in re.split(r"(?m)^\s*\[\[", txt)[1:]:
                if not block.lstrip().lower().startswith("mods]]"):
                    continue
                m = re.search(r'(?m)^\s*modId\s*=\s*["\']([^"\']+)', block)
                if m:
                    owners[m.group(1)].append(j)
            break
        else:
            if "fabric.mod.json" in z.namelist():
                try:
                    d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
                    if d.get("id"):
                        owners[d["id"]].append(j)
                except Exception:
                    pass
    dupes = {k: v for k, v in owners.items() if len(set(v)) > 1}
    if dupes:
        for k, v in sorted(dupes.items())[:6]:
            report("FAIL", inst, "duplicate modId",
                   "%s claimed by %s" % (k, ", ".join(sorted(set(v)))[:90]))
    else:
        report("PASS", inst, "duplicate modId", "%d modIds, none claimed twice" % len(owners))


# --------------------------------------------------------------------------- B
def check_configs(inst, mc):
    """Every config JSON/TOML must parse. A malformed one is silently reset or crashes."""
    cfg = os.path.join(mc, "config")
    if not os.path.isdir(cfg):
        report("WARN", inst, "config dir", "absent")
        return
    njson = ntoml = 0
    badj, badt = [], []
    for root, _dirs, files in os.walk(cfg):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, cfg)
            if f.endswith(".json"):
                njson += 1
                try:
                    load_jsonc(io.open(p, encoding="utf-8", errors="replace").read())
                except Exception as e:
                    badj.append("%s (%s)" % (rel, str(e)[:40]))
            elif f.endswith(".toml") and tomllib:
                ntoml += 1
                try:
                    with open(p, "rb") as fh:
                        tomllib.load(fh)
                except Exception as e:
                    badt.append("%s (%s)" % (rel, str(e)[:40]))
    if badj:
        report("FAIL", inst, "config json parse",
               "%d of %d bad: %s" % (len(badj), njson, "; ".join(badj[:3])))
    else:
        report("PASS", inst, "config json parse", "%d parse" % njson)
    if badt:
        report("FAIL", inst, "config toml parse",
               "%d of %d bad: %s" % (len(badt), ntoml, "; ".join(badt[:3])))
    elif tomllib:
        report("PASS", inst, "config toml parse", "%d parse" % ntoml)
    else:
        report("WARN", inst, "config toml parse", "no tomllib in this python; skipped")


# --------------------------------------------------------------------------- C
def check_datapacks(inst, mc):
    """Datapack zips must open, carry pack.mcmeta, and be reachable by GlobalPacks."""
    dp = os.path.join(mc, "datapacks")
    if not os.path.isdir(dp):
        return
    zips = [f for f in sorted(os.listdir(dp)) if f.endswith(".zip")]
    if not zips:
        report("WARN", inst, "datapacks", "directory exists but is empty")
        return
    bad, nometa, badmeta = [], [], []
    for f in zips:
        try:
            z = zipfile.ZipFile(os.path.join(dp, f))
            if z.testzip() is not None:
                bad.append(f); continue
        except Exception:
            bad.append(f); continue
        names = z.namelist()
        meta = [n for n in names if n.endswith("pack.mcmeta")]
        if not meta:
            nometa.append(f); continue
        try:
            load_jsonc(z.read(meta[0]).decode("utf-8", "replace"))
        except Exception:
            badmeta.append(f)
    if bad:
        report("FAIL", inst, "datapack zips", "%d corrupt: %s" % (len(bad), ", ".join(bad[:4])))
    if nometa:
        report("FAIL", inst, "datapack pack.mcmeta",
               "%d missing: %s" % (len(nometa), ", ".join(nometa[:4])))
    if badmeta:
        report("FAIL", inst, "datapack pack.mcmeta",
               "%d unparseable: %s" % (len(badmeta), ", ".join(badmeta[:4])))
    if not (bad or nometa or badmeta):
        report("PASS", inst, "datapack zips", "%d zips, all valid" % len(zips))

    # GlobalPacks must actually be told to load the folder, or none of it applies.
    gp = os.path.join(mc, "config", "global_packs.toml")
    if os.path.isfile(gp):
        txt = io.open(gp, encoding="utf-8", errors="replace").read()
        m = re.search(r"(?ms)^\s*\[datapacks\](.*?)(?=^\s*\[|\Z)", txt)
        body = m.group(1) if m else ""
        if re.search(r'required\s*=\s*\[[^\]]*["\']datapacks/', body):
            report("PASS", inst, "GlobalPacks wiring", "datapacks/ listed under [datapacks] required")
        else:
            report("FAIL", inst, "GlobalPacks wiring",
                   "%d zips present but datapacks/ is NOT in [datapacks] required - none apply" % len(zips))
    else:
        report("WARN", inst, "GlobalPacks wiring",
               "%d datapack zips but no global_packs.toml; they apply per-world only" % len(zips))


# --------------------------------------------------------------------------- D
def check_fancymenu(inst, mc):
    """Every image an ENABLED layout references must exist. This is the one that caught a real bug.

    FancyMenu does not fail loudly on a missing texture - you get a broken menu and no error that
    points at the cause. And a disabled layout's missing assets do not matter at all, so the
    enabled flag has to be read rather than assumed.
    """
    cust = os.path.join(mc, "config", "fancymenu", "customization")
    if not os.path.isdir(cust):
        return
    layouts = [f for f in sorted(os.listdir(cust)) if f.endswith(".txt")]
    if not layouts:
        return
    enabled, missing, checked = [], [], 0
    for f in layouts:
        txt = io.open(os.path.join(cust, f), encoding="utf-8", errors="replace").read()
        m = re.search(r"(?m)^\s*is_enabled\s*=\s*(true|false)", txt)
        on = (m.group(1) == "true") if m else True
        if not on:
            continue
        enabled.append(f)
        for raw in re.findall(r"(?m)^\s*\w*image_path\s*=\s*(.+?)\s*$", txt):
            path = re.sub(r"^\[source:\w+\]", "", raw.strip())
            if not path or path.lower() in ("none", "null"):
                continue
            if re.match(r"^\w+:", path):     # a resource location, not a file
                continue
            checked += 1
            full = os.path.join(os.path.dirname(mc), "minecraft", path.lstrip("/\\"))
            alt = os.path.join(mc, path.lstrip("/\\"))
            if not (os.path.isfile(full) or os.path.isfile(alt)):
                missing.append("%s -> %s" % (f, path))
    if missing:
        report("FAIL", inst, "fancymenu assets",
               "%d referenced image(s) missing: %s" % (len(missing), "; ".join(missing[:3])))
    else:
        report("PASS", inst, "fancymenu assets",
               "%d enabled layout(s), %d image refs all resolve" % (len(enabled), checked))


# --------------------------------------------------------------------------- E
def check_keybinds(inst, mc):
    """Two actions on one key means one of them silently does nothing."""
    opts = os.path.join(mc, "options.txt")
    if not os.path.isfile(opts):
        return
    binds = collections.defaultdict(list)
    for line in io.open(opts, encoding="utf-8", errors="replace"):
        m = re.match(r"^key_([^:]+):(.+)$", line.strip())
        if not m:
            continue
        action, key = m.group(1), m.group(2).strip()
        if key in ("key.keyboard.unknown", ""):
            continue
        binds[key].append(action)
    clashes = {k: v for k, v in binds.items() if len(v) > 1}
    if clashes:
        worst = sorted(clashes.items(), key=lambda kv: -len(kv[1]))[:3]
        report("WARN", inst, "keybind clashes",
               "%d keys bound more than once (e.g. %s)"
               % (len(clashes), "; ".join("%s x%d" % (k.split(".")[-1], len(v)) for k, v in worst)))
    else:
        report("PASS", inst, "keybind clashes", "%d bound keys, none shadowed" % len(binds))


# --------------------------------------------------------------------------- F
HUB_JARS_EXPECTED = {
    "Cobblemon NeoForge": ["hubapidrift", "hubcobblebase", "hubtmfilter", "hubclientperf",
                           "hubmoveweight", "hubnospin", "hubraidtypes", "hubtypesheet",
                           "hublure"],
    "The Hub": ["hubchunkyfix", "hubclientperf", "hubregdumpneo"],
}


def check_custom_mods(inst, mc, jars):
    """Our own jars: present, and each declares the mixin config it was built around."""
    want = HUB_JARS_EXPECTED.get(inst)
    if not want:
        return
    mods = os.path.join(mc, "mods")
    found = {}
    for j in jars:
        m = re.match(r"^(hub[a-z]+)-", j)
        if m:
            found[m.group(1)] = j
    absent = [w for w in want if w not in found]
    if absent:
        report("FAIL", inst, "custom hub jars", "expected but absent: %s" % ", ".join(absent))
    else:
        report("PASS", inst, "custom hub jars", "%d present: %s"
               % (len(found), ", ".join(sorted(found))))

    # A mixin mod whose mixin json is missing from its own jar does nothing, silently.
    for mid, j in sorted(found.items()):
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        names = z.namelist()
        cfgs = [n for n in names if re.match(r"^[\w.]*mixins?\.json$", n)]
        classes = [n for n in names if n.endswith(".class")]
        if not cfgs:
            report("PASS", inst, "mixins:%s" % mid,
                   "no mixin config (%d classes) - mixin-free mod" % len(classes))
            continue
        total = 0
        for c in cfgs:
            try:
                d = load_jsonc(z.read(c).decode("utf-8", "replace"))
            except Exception:
                report("FAIL", inst, "mixins:%s" % mid, "%s does not parse" % c)
                break
            total += sum(len(d.get(k, [])) for k in ("mixins", "client", "server"))
        else:
            if total == 0:
                report("FAIL", inst, "mixins:%s" % mid,
                       "%s declares zero mixins - the mod is inert" % cfgs[0])
            else:
                report("PASS", inst, "mixins:%s" % mid,
                       "%d mixin(s) in %s" % (total, ", ".join(cfgs)))


def check_cobblemon_data(inst, mc, jars):
    """Cobblemon's own data must parse, and our datapacks must not shadow it with broken JSON."""
    mods = os.path.join(mc, "mods")
    # Identify the base mod by EVIDENCE, not filename. Matching `^Cobblemon-(neo|)forge` reported
    # "no base Cobblemon jar found" on Kewz's instance, which is Fabric and names its jar
    # differently - a false warning about the one instance most certainly running Cobblemon.
    # The base mod is whichever jar ships the bulk of the species registry.
    base, best = None, 0
    for j in jars:
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        n = sum(1 for x in z.namelist()
                if re.match(r"^data/cobblemon/species/.*\.json$", x))
        if n > best:
            base, best = j, n
    if base is None or best < 500:
        report("WARN", inst, "cobblemon core",
               "no jar ships a full species registry (best was %d entries)" % best)
        return
    report("PASS", inst, "cobblemon core", "%s (%d species)" % (base, best))

    # Every spawn/species json we or anyone ships must parse - a bad one drops silently.
    nbad = ntot = 0
    bad = []
    for src, opener in ([(j, os.path.join(mods, j)) for j in jars]
                        + [(f, os.path.join(mc, "datapacks", f))
                           for f in (sorted(os.listdir(os.path.join(mc, "datapacks")))
                                     if os.path.isdir(os.path.join(mc, "datapacks")) else [])
                           if f.endswith(".zip")]):
        try:
            z = zipfile.ZipFile(opener)
        except Exception:
            continue
        for n in z.namelist():
            if not re.match(r"^data/[^/]+/(species|spawn_pool_world)/.*\.json$", n):
                continue
            ntot += 1
            try:
                load_jsonc(z.read(n).decode("utf-8", "replace"))
            except Exception:
                nbad += 1
                if len(bad) < 4:
                    bad.append("%s::%s" % (src, n))
    if nbad:
        report("FAIL", inst, "cobblemon data parse",
               "%d of %d species/spawn files bad: %s" % (nbad, ntot, "; ".join(bad)))
    else:
        report("PASS", inst, "cobblemon data parse",
               "%d species/spawn files parse" % ntot)


def main():
    only = None
    if "--instance" in sys.argv:
        only = sys.argv[sys.argv.index("--instance") + 1]
    if "--cobblemon" in sys.argv:
        only = "Cobblemon NeoForge"

    if not os.path.isdir(PRISM):
        print("no Prism instances directory at %s" % PRISM)
        return 2
    insts = [d for d in sorted(os.listdir(PRISM))
             if os.path.isdir(os.path.join(PRISM, d)) and not d.startswith(".")]
    if only:
        insts = [i for i in insts if i == only]
        if not insts:
            print("no instance named %r" % only)
            return 2

    print("STATIC PRE-FLIGHT - nothing is launched, nothing proves behaviour.")
    print("Pair with SMOKE-TEST.md for the in-game half.\n")

    for inst in insts:
        mc = mc_dir(inst)
        if mc is None:
            continue
        print("%s" % inst)
        print("-" * 78)
        ver, jars = check_instance(inst, mc)
        if jars:
            check_duplicate_modids(inst, mc, jars)
        check_configs(inst, mc)
        check_datapacks(inst, mc)
        check_fancymenu(inst, mc)
        check_keybinds(inst, mc)
        if inst in HUB_JARS_EXPECTED:
            check_custom_mods(inst, mc, jars)
        if "cobblemon" in inst.lower():
            check_cobblemon_data(inst, mc, jars)
        print()

    print("=" * 78)
    print("PASS %d    WARN %d    FAIL %d" % (RESULTS["PASS"], RESULTS["WARN"], RESULTS["FAIL"]))
    if FAILLOG:
        print("\nFAILURES - fix these before spending a launch:")
        for f in FAILLOG:
            print("  %s" % f)
        return 1
    print("\nNothing statically broken. Go run SMOKE-TEST.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
