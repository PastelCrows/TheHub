# -*- coding: utf-8 -*-
"""Compile and install a purpose-written mod for one of the instances.

TWO PROFILES, ONE CLASSPATH IMPLEMENTATION. This started as the PocketQuests build and now
also builds hubtmfilter for the Cobblemon instance. The classpath resolution is the entire
value of this script - which jars, which exact versions, read out of Prism rather than
guessed - so a second mod gets a profile here instead of a second copy of that logic.

    python build_mod.py                 # pocketquests -> The Hub
    python build_mod.py hubtmfilter     # hubtmfilter  -> Cobblemon NeoForge


Written down because the first several builds were ad hoc javac invocations reconstructed from
memory each time, and the classpath is the whole trick. Notes worth keeping:

  client-...-srg.jar   Prism keeps a fully deobfuscated Minecraft here, with official Mojang
                       names for classes AND methods. This is what makes real mixins possible
                       at all; without it you are guessing at names.
  mergetool-...-api    supplies net.neoforged.api.distmarker.Dist, which nothing else carries.
  loader-...jar        FancyModLoader, for @Mod and FMLEnvironment.
  -proc:none           the Mixin jar ships an annotation processor that wants a full Gradle
                       environment and fails the build if it is allowed to run.

VERSIONS ARE READ FROM PRISM, NOT GUESSED. The first draft of this script globbed the libraries
tree and took the last match by string sort, which is wrong in a way that looks right: it picked
datafixerupper 8.0.16 over 10.0.21 only because "8" sorts after "10", and it picked sponge-mixin
0.17.5 when the pack actually RUNS 0.16.4. So instead the instance names its components in
mmc-pack.json and Prism's meta cache lists each component's exact library coordinates - the same
list it builds the real launch classpath from. Compiling against anything else is guesswork.

The srg jar is the one exception and is still globbed: it is generated locally by Prism rather
than being a declared library, so it appears in no manifest.

Mods being PATCHED are deliberately absent from the classpath: HorrorMessagesMixin names its
target as a string via @Mixin(targets=...), so the horror mod is not needed to compile against,
and that keeps the build from breaking when that mod is updated or removed.
"""
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
PRISM = os.path.expandvars(r"%APPDATA%\PrismLauncher")
LIB = os.path.join(PRISM, "libraries")
OUT = os.path.join(HERE, "_build")

# Each profile names its source tree, its instance, and the mods it compiles AGAINST. A mod we
# PATCH never belongs here: PocketQuests names its horror target as a string via
# @Mixin(targets=...) precisely so the build does not depend on that mod existing.
PROFILES = {
    "pocketquests": {
        "src": "mod-src",
        "instance": "The Hub",
        "mod_deps": ["ftb-quests-neoforge-*.jar", "ftb-library-neoforge-*.jar",
                     "architectury-*-neoforge.jar"],
        "expect": ["pocketquests/PocketEffects.class", "pocketquests/PocketQuests.class"],
    },
    "hubtmfilter": {
        "src": "mod-src-cobblemon",
        "instance": "Cobblemon NeoForge",
        # Cobblemon IS on this classpath, unlike the patched mods above, because the mixin names
        # TechnicalMachines as a real class rather than a string and the filter calls its API.
        "mod_deps": ["Cobblemon-neoforge-*.jar", "architectury-*-neoforge.jar",
                     "kotlinforforge-*.jar"],
        "expect": ["hubtmfilter/TmFilter.class", "hubtmfilter/HubTmFilter.class"],
    },
    "hubworldgenfix": {
        "src": "mod-src-cobblemon-wg",
        "instance": "Cobblemon NeoForge",
        # Pure vanilla target - no mod needs to be on the classpath for this one.
        "mod_deps": [],
        "expect": ["hubworldgenfix/PoolRepair.class", "hubworldgenfix/HubWorldgenFix.class"],
    },
    "hubchunkyfix": {
        "src": "mod-src-chunkyfix",
        "instance": "The Hub",
        # Distant Horizons is NOT on this classpath: the mixin names its target as a string via
        # @Mixin(targets=...) and ChunkyReady reaches Chunky by reflection, so neither mod has to
        # be present to compile - which also keeps the build working when either is updated.
        "mod_deps": [],
        "expect": ["hubchunkyfix/ChunkyReady.class", "hubchunkyfix/HubChunkyFix.class"],
    },
    "hubtypesheet": {
        "src": "mod-src-typesheet",
        "instance": "Cobblemon NeoForge",
        # Fight or Flight IS on the classpath: the mixin names MoveSlotsRender as a real class
        # rather than a string, and TypeSheet calls Cobblemon's ElementalTypes.all().
        "mod_deps": ["fightorflight-neoforge-*.jar", "Cobblemon-neoforge-*.jar",
                     "architectury-*-neoforge.jar", "kotlinforforge-*.jar"],
        "expect": ["hubtypesheet/TypeSheet.class", "hubtypesheet/HubTypeSheet.class"],
    },
    "hubmoveweight": {
        "src": "mod-src-moveweight",
        "instance": "Cobblemon NeoForge",
        # Mega Showdown is NOT on the classpath: the mixin names it via @Mixin(targets=...)
        # as a string, so the build does not break when that mod updates, and the fix is a
        # no-op rather than a hard failure if it is ever removed.
        "mod_deps": [],
        "expect": ["hubmoveweight/HubMoveWeight.class"],
    },
    "hubraidtypes": {
        "src": "mod-src-raidtypes",
        "instance": "Cobblemon NeoForge",
        # Cobblemon only, for ElementalTypes. Raid Dens is targeted by string.
        "mod_deps": ["Cobblemon-neoforge-*.jar", "architectury-*-neoforge.jar",
                     "kotlinforforge-*.jar"],
        "expect": ["hubraidtypes/TypeStrip.class", "hubraidtypes/HubRaidTypes.class"],
    },
    "hubnospin": {
        "src": "mod-src-nospin",
        "instance": "Cobblemon NeoForge",
        "mod_deps": [],
        "expect": ["hubnospin/HubNoSpin.class"],
    },
    "hubapidrift": {
        "src": "mod-src-apidrift",
        "instance": "Cobblemon NeoForge",
        "mod_deps": ["Cobblemon-neoforge-*.jar", "architectury-*-neoforge.jar",
                     "kotlinforforge-*.jar"],
        "expect": ["hubapidrift/HubApiDrift.class"],
    },
    "hubcobblebase": {
        "src": "mod-src-cobblebase",
        "instance": "Cobblemon NeoForge",
        # Targets Cobblebase's own classes by string, so only the loader deps are needed to
        # compile - no Cobblemon API types appear in the mixin.
        "mod_deps": ["cobblebase-neoforge-*.jar", "kotlinforforge-*.jar"],
        "expect": ["hubcobblebase/HubCobblebase.class"],
    },
    "hubregdumpneo": {
        "src": "mod-src-regdump-neo",
        # Installed per-instance on demand rather than everywhere: it only needs to run once
        # per pack to produce that pack's registry dump.
        "instance": "The Hub",
        # Pure reflection - no Minecraft class is referenced at compile time, which is also why
        # one source serves both mappings.
        "mod_deps": [],
        "expect": ["hubregdumpneo/HubRegDumpNeo.class"],
    },
    "hublure": {
        "src": "mod-src-lure",
        "instance": "Cobblemon NeoForge",
        # Cobblemon IS on the classpath here, unlike most profiles: this mod calls its spawner
        # API directly (PokeSnackSpawnerFactory, FixedAreaSpawner, SpawnCause) rather than
        # targeting it by string through a mixin, so the real types are needed to compile.
        # That also means a Cobblemon update can break the BUILD rather than failing silently
        # at runtime, which for once is the preferable direction.
        "mod_deps": ["Cobblemon-neoforge-*.jar", "architectury-*-neoforge.jar",
                     "kotlinforforge-*.jar"],
        # No BlockEntity: BlockEntityType.BlockEntitySupplier is package-private in the 1.21.1
        # srg jar, so its Builder cannot be called from outside Minecraft. LureBlock uses
        # scheduled ticks instead, which is deterministic AND persisted - see its javadoc.
        "expect": ["hublure/HubLure.class", "hublure/LureBlock.class"],
    },
    "hubclientperf": {
        "src": "mod-src-clientperf",
        "instance": "Cobblemon NeoForge",
        # Pure vanilla target. Benefits EVERY instance, so this one gets copied around after
        # building rather than living in one pack.
        "mod_deps": [],
        "expect": ["hubclientperf/HubClientPerf.class"],
    },
}
# A misspelled profile used to fall through to "pocketquests" and report BUILD OK, having
# built and installed a completely different mod - `build_mod.py apidrift` instead of
# `hubapidrift` silently rebuilt PocketQuests into The Hub and said nothing. Same silent
# false-pass shape as the two test_server.py defects: the run succeeds, on the wrong subject.
if len(sys.argv) > 1 and sys.argv[1] not in PROFILES:
    sys.stderr.write("unknown profile %r" % sys.argv[1] + chr(10)
                     + "known profiles: " + ", ".join(sorted(PROFILES)) + chr(10))
    raise SystemExit(2)
PROFILE = sys.argv[1] if len(sys.argv) > 1 else "pocketquests"
_P = PROFILES[PROFILE]
SRC = os.path.join(os.path.dirname(HERE), _P["src"])
INST = os.path.join(PRISM, "instances", _P["instance"])
HUB = os.path.join(INST, "minecraft")

# artifact ids we need on the compile classpath, resolved out of Prism's meta cache
NEEDED = {
    "datafixerupper": "datafixer",
    "brigadier":      "brigadier",
    "gson":           "gson",
    "bus":            "eventbus",
    "mergetool":      "distmarker",
    "loader":         "fml",
    "sponge-mixin":   "mixin",
    "slf4j-api":      "slf4j",
}
# The NeoForge jar itself, which carries every net.neoforged.neoforge.* event class. It is not a
# plain library coordinate (the meta cache lists it as a jarMod / launch artifact), so it is
# resolved against the NeoForge component version straight from mmc-pack.json. Leaving it out is
# what made the first build fail with "package net.neoforged.neoforge.common does not exist".
NEOFORGE_JAR = "net/neoforged/neoforge/%s/neoforge-%s-universal.jar"
MOD_DEPS = _P["mod_deps"]


def natural(v):
    """1.21.1 < 8.0.16 < 10.0.21 - the ordering string sort gets wrong."""
    return [int(p) if p.isdigit() else p for p in re.split(r"[.+\-]", v)]


def coord_to_path(coord):
    """group:artifact:version[:classifier] -> libraries/group/path/artifact/version/file.jar"""
    parts = coord.split(":")
    group, artifact, version = parts[0], parts[1], parts[2]
    classifier = parts[3] if len(parts) > 3 else None
    name = "%s-%s%s.jar" % (artifact, version, "-" + classifier if classifier else "")
    return os.path.join(LIB, os.path.join(*group.split(".")), artifact, version, name)


def resolve_classpath():
    """Read the instance components, then each component's library list from the meta cache."""
    pack = json.load(io.open(os.path.join(INST, "mmc-pack.json"), encoding="utf-8"))
    components = [(c["uid"], c["version"]) for c in pack["components"]
                  if not c.get("dependencyOnly")]

    coords = []
    for uid, version in components:
        meta = os.path.join(PRISM, "meta", uid, version + ".json")
        if not os.path.exists(meta):
            print("   note: no meta for %s %s" % (uid, version))
            continue
        d = json.load(io.open(meta, encoding="utf-8"))
        for key in ("libraries", "mavenFiles", "jarMods"):
            for l in (d.get(key) or []):
                if l.get("name"):
                    coords.append(l["name"])

    # newest version per needed artifact, compared properly
    best = {}
    for c in coords:
        p = c.split(":")
        if len(p) < 3 or p[1] not in NEEDED:
            continue
        slot = NEEDED[p[1]]
        if slot not in best or natural(p[2]) > natural(best[slot].split(":")[2]):
            best[slot] = c

    cp, missing = [], []
    mc_version = dict(components).get("net.minecraft", "")
    srg = sorted(glob.glob(os.path.join(
        LIB, "net", "minecraft", "client", mc_version + "-*", "client-*-srg.jar")))
    if srg:
        cp.append(srg[-1])
        print("   %-11s %s" % ("minecraft", os.path.basename(srg[-1])))
    else:
        missing.append(("minecraft", "client-%s-*-srg.jar" % mc_version))

    nf_version = dict(components).get("net.neoforged", "")
    nf = os.path.join(LIB, NEOFORGE_JAR % (nf_version, nf_version))
    if os.path.exists(nf):
        cp.append(nf)
        print("   %-11s %s" % ("neoforge", os.path.basename(nf)))
    else:
        missing.append(("neoforge", nf))

    for slot in sorted(set(NEEDED.values())):
        coord = best.get(slot)
        if coord is None:
            missing.append((slot, "not listed by any component"))
            continue
        path = coord_to_path(coord)
        if not os.path.exists(path):
            missing.append((slot, coord + " -> " + path))
            continue
        cp.append(path)
        print("   %-11s %s" % (slot, os.path.basename(path)))

    for pat in MOD_DEPS:
        hits = sorted(glob.glob(os.path.join(HUB, "mods", pat)))
        if hits:
            cp.append(hits[-1])
            print("   %-11s %s" % ("moddep", os.path.basename(hits[-1])))
        else:
            missing.append(("moddep", pat))
    return cp, missing


def version_of():
    toml = io.open(os.path.join(SRC, "res", "META-INF", "neoforge.mods.toml"),
                   encoding="utf-8").read()
    return re.search(r'version="([^"]+)"', toml).group(1)


def distribute(jar):
    """Copy a built jar into every NeoForge instance.

    EXISTS BECAUSE DOING THIS BY HAND LOST THE JAR. build_mod.py wipes _build at the start of
    every run, so a jar built under one profile does not survive the next profile's build. A
    hand-rolled copy loop that ran after building a DIFFERENT profile found no jar, and because
    it removed the old version before copying the new one, it uninstalled the mod from all
    thirteen instances instead of updating it.

    So the copy happens here, immediately after a verified build, from the path just produced -
    and the old version is only removed once the new file is confirmed to exist.
    """
    if not os.path.exists(jar):
        print("   nothing to distribute: %s is missing" % jar)
        return 0
    base = os.path.basename(jar)
    stem = base.split("-")[0]
    insts = os.path.join(PRISM, "instances")
    count = 0
    for name in sorted(os.listdir(insts)):
        inst = os.path.join(insts, name)
        mods = os.path.join(inst, "minecraft", "mods")
        if not os.path.isdir(mods):
            continue
        if name == "Kewz's Cobblemon":
            continue                       # read-only: his pack, analysis only
        pack = os.path.join(inst, "mmc-pack.json")
        try:
            if "neoforge" not in io.open(pack, encoding="utf-8").read().lower():
                continue
        except Exception:
            continue
        shutil.copy2(jar, os.path.join(mods, base))
        for old in os.listdir(mods):
            if old.startswith(stem + "-") and old.endswith(".jar") and old != base:
                os.remove(os.path.join(mods, old))
        count += 1
        print("   + %s" % name)
    print("   distributed to %d NeoForge instance(s)" % count)
    return count


def main():
    print("%s build  ->  %s" % (PROFILE, _P["instance"]))
    cp, missing = resolve_classpath()
    if missing:
        print("\n   MISSING classpath entries, build aborted:")
        for n, p in missing:
            print("      %-11s %s" % (n, p))
        return 1

    ver = version_of()
    classes = os.path.join(OUT, "classes")
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(classes)

    sources = []
    for root, _dirs, files in os.walk(os.path.join(SRC, "src")):
        sources += [os.path.join(root, f) for f in files if f.endswith(".java")]
    print("\n   sources   : %d" % len(sources))

    # every path goes in QUOTED: the project lives under "Custom Games" and javac splits an
    # argfile on whitespace, so an unquoted path becomes two bogus flags.
    argfile = os.path.join(OUT, "sources.txt")
    io.open(argfile, "w", encoding="utf-8").write(
        "\n".join('"%s"' % s.replace("\\", "/") for s in sources))

    cmd = ["javac", "-nowarn", "-proc:none", "-encoding", "UTF-8",
           "--release", "21", "-cp", os.pathsep.join(cp), "-d", classes, "@" + argfile]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        print("\n   COMPILE FAILED\n")
        print((r.stdout or "")[-6000:])
        print((r.stderr or "")[-6000:])
        return 1
    notes = [l for l in (r.stderr or "").splitlines() if l.strip()]
    print("   compiled  : ok%s" % ("  (%d notes)" % len(notes) if notes else ""))
    for l in notes:                  # printed, not just counted - a silent note is a wasted one
        print("      %s" % l.strip())

    jar = os.path.join(OUT, "%s-%s.jar" % (PROFILE, ver))
    with zipfile.ZipFile(jar, "w", zipfile.ZIP_DEFLATED) as z:
        n = 0
        for base in (classes, os.path.join(SRC, "res")):
            for root, _dirs, files in os.walk(base):
                for f in files:
                    full = os.path.join(root, f)
                    z.write(full, os.path.relpath(full, base).replace("\\", "/"))
                    n += 1
    print("   jar       : %s  (%d entries, %d KB)"
          % (os.path.basename(jar), n, os.path.getsize(jar) // 1024))

    # ---- install, removing older versions so two never load at once ----
    dest = os.path.join(HUB, "mods")
    for f in os.listdir(dest):
        if f.startswith(PROFILE + "-") and f != os.path.basename(jar):
            os.remove(os.path.join(dest, f))
            print("   removed   : %s" % f)
    shutil.copy2(jar, dest)
    print("   installed : %s -> %s/mods" % (os.path.basename(jar), _P["instance"]))

    # ---- verify the INSTALLED jar contains what it claims ----
    print("\nVERIFY")
    z = zipfile.ZipFile(os.path.join(dest, os.path.basename(jar)))
    names = z.namelist()
    # Every config the mods.toml declares, not just <profile>.mixins.json. hubclientperf ships
    # four - one required vanilla config plus three required:false ones for Cobblemon, ETF and
    # Xaero - and checking only the first would have reported BUILD OK while silently shipping a
    # jar whose other three configs pointed at classes that were not in it.
    toml_text = z.read("META-INF/neoforge.mods.toml").decode("utf-8")
    configs = re.findall(r'config="([^"]+)"', toml_text)
    # The toml is the authority on what the mod declares. Defaulting to
    # "<profile>.mixins.json" when it declares none assumed every mod here has mixins, so a
    # mixin-free mod could never report BUILD OK - hubregdumpneo is pure reflection with no
    # mixins at all and was failing verification for a config it correctly does not ship.
    if not configs:
        print("   no [[mixins]] declared - nothing to verify")
    ok = True
    for cfg in configs:
        if cfg not in names:
            print("   mixin config MISSING from jar : %s" % cfg)
            ok = False
            continue
        mx = json.loads(z.read(cfg).decode("utf-8"))
        pkg = mx["package"].replace(".", "/")
        tag = "" if mx.get("required", True) else "  (optional)"
        print("   config %s%s" % (cfg, tag))
        for m in list(mx.get("mixins", [])) + list(mx.get("client", [])):
            present = "%s/%s.class" % (pkg, m) in names
            print("      mixin declared and present : %-30s %s" % (m, present))
            ok = ok and present
    for need in list(_P.get("expect", [])) + ["META-INF/neoforge.mods.toml"]:
        print("   %-42s %s" % (need, need in names))
        ok = ok and need in names
    toml = z.read("META-INF/neoforge.mods.toml").decode("utf-8")
    vok = ('version="%s"' % ver) in toml
    print("   mods.toml version matches jar name   : %s" % vok)
    z.close()
    ok = ok and vok
    print("\n   %s" % ("BUILD OK" if ok else "BUILD INCOMPLETE"))

    if ok and "--distribute" in sys.argv:
        print("\nDISTRIBUTE")
        distribute(jar)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
