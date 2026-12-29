# -*- coding: utf-8 -*-
"""Compile and package a Fabric client mod, with no Gradle and no Loom.

WHY SEPARATE FROM build_mod.py. That script is NeoForge-shaped all the way through: it reads
`META-INF/neoforge.mods.toml`, verifies `modId`/version agreement against the jar name, resolves
`[[mixins]]` configs and puts Cobblemon and KotlinForForge on the classpath. A Fabric mod has a
different manifest (`fabric.mod.json`), a different entrypoint contract
(`net.fabricmc.api.ClientModInitializer`), and - the part that actually matters - a different
mapping situation.

THE MAPPING SITUATION. A NeoForge mod here compiles against Prism's srg jar, which carries real
Mojang names, so mixins can reference `Pokemon.getDisplayName` directly. Fabric mods are
published in INTERMEDIARY (`net.minecraft.class_310`), and producing those names normally needs
Loom's remapping step plus a refmap. Neither exists here.

So a mod built by this script must not reference Minecraft at COMPILE time at all. It gets
`fabric-loader` on the classpath - which is a stable, never-remapped API - and reaches the game
by reflection at runtime. The mod source is responsible for finding its own members
structurally rather than by hardcoded intermediary name; see `HubRegDump` for why that is not
just caution (composing Mojang's `client.txt` with FabricMC's intermediary mapping without
descriptors resolved `Minecraft.getInstance` to a FIELD, which would have shipped a mod that
silently did nothing).

Consequently this does not and cannot build mixin-based Fabric mods. If one is ever needed, that
is the point at which Loom becomes unavoidable.

VERIFY STEP. Checks the jar actually contains the entrypoint class named by `fabric.mod.json`,
because a packaging slip produces a jar Fabric loads and then fails on with a
ClassNotFoundException at the entrypoint - late, and in the game's log rather than here.

    python build_fabric_mod.py regdump
    python build_fabric_mod.py regdump --install "Kewz's Cobblemon"
"""
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
LIBS = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "libraries"))
JAVA = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "java",
                                       "java-runtime-delta", "bin"))

PROFILES = {
    "regdump": {"src": "mod-src-regdump", "id": "hubregdump"},
}


def find_loader():
    """Newest fabric-loader jar Prism has cached. It is not remapped, so any recent one works."""
    base = os.path.join(LIBS, "net", "fabricmc", "fabric-loader")
    if not os.path.isdir(base):
        return None
    best = None
    for v in sorted(os.listdir(base)):
        for f in os.listdir(os.path.join(base, v)):
            if f.endswith(".jar") and "sources" not in f:
                best = os.path.join(base, v, f)
    return best


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or args[0] not in PROFILES:
        sys.stderr.write("usage: build_fabric_mod.py <%s> [--install <instance>]\n"
                         % "|".join(sorted(PROFILES)))
        return 2
    prof = PROFILES[args[0]]
    src = os.path.join(ROOT, prof["src"], "src")
    res = os.path.join(ROOT, prof["src"], "res")
    manifest = json.load(io.open(os.path.join(res, "fabric.mod.json"), encoding="utf-8"))

    loader = find_loader()
    if not loader:
        print("no fabric-loader jar found under %s" % LIBS)
        return 1
    javac = os.path.join(JAVA, "javac.exe")
    if not os.path.isfile(javac):
        print("no javac at %s" % javac)
        return 1
    print("loader    : %s" % os.path.basename(loader))

    out = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude",
                       "fabricbuild", prof["id"])
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    sources = []
    for dirpath, _, files in os.walk(src):
        sources += [os.path.join(dirpath, f) for f in files if f.endswith(".java")]
    print("sources   : %d" % len(sources))

    r = subprocess.run([javac, "-encoding", "UTF-8", "-cp", loader, "-d", out] + sources,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("\ncompile FAILED\n" + (r.stdout or "") + (r.stderr or ""))
        return 1
    print("compiled  : ok")

    jarname = "%s-%s.jar" % (prof["id"], manifest["version"])
    jarpath = os.path.join(ROOT, prof["src"], jarname)
    with zipfile.ZipFile(jarpath, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, _, files in os.walk(out):
            for f in files:
                p = os.path.join(dirpath, f)
                z.write(p, os.path.relpath(p, out).replace("\\", "/"))
        for dirpath, _, files in os.walk(res):
            for f in files:
                p = os.path.join(dirpath, f)
                z.write(p, os.path.relpath(p, res).replace("\\", "/"))
    print("jar       : %s  (%d entries, %.1f KB)"
          % (jarname, len(zipfile.ZipFile(jarpath).namelist()),
             os.path.getsize(jarpath) / 1024.0))

    print("\nVERIFY")
    z = zipfile.ZipFile(jarpath)
    names = z.namelist()
    ok = True
    for check, present in [("fabric.mod.json", "fabric.mod.json" in names)]:
        print("   %-44s %s" % (check, present))
        ok = ok and present
    for ep in manifest.get("entrypoints", {}).get("client", []):
        want = ep.replace(".", "/") + ".class"
        present = want in names
        print("   entrypoint class present: %-18s %s" % (ep.split(".")[-1], present))
        ok = ok and present
    mj = json.loads(z.read("fabric.mod.json").decode("utf-8"))
    same = ("%s-%s.jar" % (mj["id"], mj["version"])) == jarname
    print("   %-44s %s" % ("fabric.mod.json matches jar name", same))
    ok = ok and same
    # no Minecraft class may be referenced at compile time, or the mapping assumption is broken
    bad = []
    for n in names:
        if n.endswith(".class"):
            d = z.read(n)
            if b"net/minecraft/" in d:
                bad.append(n)
    print("   %-44s %s" % ("no compile-time net/minecraft refs",
                           "yes" if not bad else "NO: " + ", ".join(bad[:3])))
    print("\n   BUILD %s" % ("OK" if ok else "INCOMPLETE"))

    if "--install" in sys.argv:
        inst = sys.argv[sys.argv.index("--install") + 1]
        md = os.path.join(PRISM, inst, "minecraft", "mods")
        if not os.path.isdir(md):
            print("\nno mods dir for instance %r" % inst)
            return 1
        shutil.copy2(jarpath, os.path.join(md, jarname))
        print("\ninstalled : %s -> %s/mods" % (jarname, inst))
    else:
        print("\nnot installed. Copy %s into the instance's mods/ folder,\n"
              "or re-run with --install \"<instance name>\"." % jarname)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
