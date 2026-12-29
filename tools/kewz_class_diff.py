# -*- coding: utf-8 -*-
"""Show WHAT each outstanding Kewz class actually changes, normalised.

`kewz_patch_diff.py` says which classes differ. `javap_diff.py` makes one such difference
readable. This runs the second over every class the first found, for one mod, so the question
"what is this patch" gets a measured answer instead of a guess from the class name.

Both sides are Kewz's loader (Fabric) at the SAME base version, which is the only comparison
that isolates his edit - see the four inflation bugs recorded against kewz_patch_diff.

Output per class is the normalised changed-line count plus the lines themselves. A count in the
single digits is a constant or a call swap and is portable as a mixin. A count in the hundreds
means the class was rewritten and the mixin approach does not apply.

    python kewz_class_diff.py ridetraining
    python kewz_class_diff.py catchrate_display --full
"""
import io
import json
import os
import re
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
KEWZ = os.path.join(PRISM, "Kewz's Cobblemon", "minecraft", "mods")
CACHE = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "kewzdiff")
JAVAP = os.path.join(os.path.expandvars("%APPDATA%"), "PrismLauncher", "java",
                     "java-runtime-delta", "bin", "javap.exe")
HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "classdiff")


def norm(x):
    return x.lower().replace("-", "_")


def kewz_jar(modid):
    """Kewz's instance is READ-ONLY - this only ever opens jars for reading."""
    for j in sorted(os.listdir(KEWZ)):
        if not (j.endswith(".jar") and "kewz" in j.lower()):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(KEWZ, j))
            d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
        except Exception:
            continue
        if norm(d.get("id") or "") == norm(modid):
            return os.path.join(KEWZ, j), d.get("version")
    return None, None


def upstream_jar(modid, version):
    """The cached same-version Fabric build that kewz_patch_diff already downloaded."""
    base = re.split(r"[+\-]kewz|\+", version or "")[0]
    want = "%s-%s-fabric.jar" % (norm(modid), base)
    p = os.path.join(CACHE, want)
    if os.path.isfile(p):
        return p
    # kewz_patch_diff names the latest build with its own version; accept any same-base file
    for f in sorted(os.listdir(CACHE)):
        if f.startswith("%s-%s" % (norm(modid), base)) and f.endswith("-fabric.jar"):
            return os.path.join(CACHE, f)
    return None


def disasm(jar, entry, tag):
    os.makedirs(SCRATCH, exist_ok=True)
    cf = os.path.join(SCRATCH, tag + ".class")
    io.open(cf, "wb").write(zipfile.ZipFile(jar).read(entry))
    out = subprocess.run([JAVAP, "-p", "-c", cf], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    tf = os.path.join(SCRATCH, tag + ".txt")
    io.open(tf, "w", encoding="utf-8", newline="\n").write(out or "")
    return tf


def main():
    mods = [norm(a) for a in sys.argv[1:] if not a.startswith("--")]
    full = "--full" in sys.argv
    data = json.load(io.open(os.path.join(HERE, "_kewz_patch_diff.json"), encoding="utf-8"))
    for e in data["outstanding"]:
        if mods and norm(e["mod"]) not in mods:
            continue
        kj, ver = kewz_jar(e["mod"])
        uj = upstream_jar(e["mod"], ver)
        print("== %s   kewz %s" % (e["mod"], ver))
        if not kj or not uj:
            print("   missing jar (kewz=%s upstream=%s)\n" % (bool(kj), bool(uj)))
            continue
        kz, uz = zipfile.ZipFile(kj), zipfile.ZipFile(uj)
        for cls in e["classes"]:
            if not cls.endswith(".class"):
                print("   %-58s not a class (data)" % cls.rsplit("/", 1)[-1][:58])
                continue
            if cls not in kz.namelist():
                print("   %-58s absent in kewz jar" % cls.rsplit("/", 1)[-1][:58])
                continue
            if cls not in uz.namelist():
                print("   %-58s NEW - Kewz wrote this class" % cls.rsplit("/", 1)[-1][:58])
                continue
            a = disasm(uj, cls, "up")
            b = disasm(kj, cls, "kw")
            r = subprocess.run([sys.executable, os.path.join(HERE, "javap_diff.py"), a, b],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace").stdout
            head = r.split("\n")[0] if r else "(javap_diff produced nothing)"
            print("   %-58s %s" % (cls.rsplit("/", 1)[-1][:58], head))
            if full:
                for ln in r.split("\n")[1:]:
                    if ln.strip()[:1] in "+-":
                        print("        " + ln[:150])
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
