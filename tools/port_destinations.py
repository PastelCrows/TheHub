# -*- coding: utf-8 -*-
"""Step 0 of any port: does the patched class HAVE a destination in our NeoForge jar?

WHY THIS EXISTS. `kewz_patch_diff.py` answers "what did Kewz change" by diffing his Fabric jar
against the Fabric upstream at the same version. That is the right question for identifying a
patch and the wrong one for costing it, because a Fabric jar's class paths are not a NeoForge
jar's class paths. cobblebase's fifteen outstanding classes all sit under
`notlown/cobblebase/fabric/client/gui/`; if the NeoForge build keeps its GUI somewhere else, or
multiplatforms it into a common package, then "15 classes to port" is measuring a destination
that may not exist.

For each outstanding class this reports one of:

  EXACT      same path exists in our jar - mixin target is literal, port is real work
  MOVED      same simple name exists at a different path - target needs rewriting, still real
  ABSENT     no class of that name - the patch has nowhere to land (Fabric-only code, or a
             feature Kewz added that our build never had)

ABSENT is not "done". It means the work is either unnecessary or a from-scratch feature port,
and those two cost wildly different amounts - so it gets listed, never silently dropped.

Reads the class lists from `_kewz_patch_diff.json`, so it stays in step with that measurement.

    python port_destinations.py                       # every outstanding mod
    python port_destinations.py ridetraining cobblebase
"""
import io
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
OURS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
HERE = os.path.dirname(os.path.abspath(__file__))


def norm(x):
    return x.lower().replace("-", "_")


def modid_of(path):
    try:
        z = zipfile.ZipFile(path)
        t = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
    except Exception:
        return None
    m = re.search(r'modId\s*=\s*"([^"]+)"', t)
    return norm(m.group(1)) if m else None


def our_jar(modid):
    """The installed NeoForge jar declaring this modId. Read the manifest, never the filename -
    slugs are not modIds, which has cost real time more than once."""
    for j in sorted(os.listdir(OURS)):
        if j.endswith(".jar") and modid_of(os.path.join(OURS, j)) == norm(modid):
            return os.path.join(OURS, j)
    return None


def classify(classes, jarpath):
    z = zipfile.ZipFile(jarpath)
    have = [n for n in z.namelist() if n.endswith(".class")]
    byname = {}
    for n in have:
        byname.setdefault(n.rsplit("/", 1)[-1], []).append(n)
    exact, moved, absent = [], [], []
    for c in classes:
        if c in have:
            exact.append(c)
            continue
        alt = byname.get(c.rsplit("/", 1)[-1], [])
        if alt:
            moved.append((c, alt[0]))
        else:
            absent.append(c)
    return exact, moved, absent


def main():
    want = [norm(a) for a in sys.argv[1:] if not a.startswith("--")]
    data = json.load(io.open(os.path.join(HERE, "_kewz_patch_diff.json"), encoding="utf-8"))
    rows = [e for e in data["outstanding"] if not want or norm(e["mod"]) in want]
    tot = {"EXACT": 0, "MOVED": 0, "ABSENT": 0}
    for e in sorted(rows, key=lambda r: -len(r["classes"])):
        jar = our_jar(e["mod"])
        print("== %-26s %d outstanding class(es)" % (e["mod"], len(e["classes"])))
        if not jar:
            print("   no installed NeoForge jar declares this modId - nothing to port into\n")
            continue
        print("   into %s" % os.path.basename(jar))
        ex, mv, ab = classify(e["classes"], jar)
        tot["EXACT"] += len(ex)
        tot["MOVED"] += len(mv)
        tot["ABSENT"] += len(ab)
        for c in ex:
            print("   EXACT   %s" % c)
        for c, a in mv:
            print("   MOVED   %s" % c)
            print("             -> %s" % a)
        for c in ab:
            print("   ABSENT  %s" % c)
        print()
    print("=" * 78)
    print("EXACT %d   MOVED %d   ABSENT %d" % (tot["EXACT"], tot["MOVED"], tot["ABSENT"]))
    print("\nEXACT+MOVED is the real porting surface. ABSENT is Fabric-only code or a feature")
    print("Kewz added that our build never shipped - decide each one, do not assume it is done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
