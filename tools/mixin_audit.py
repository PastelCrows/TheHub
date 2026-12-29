# -*- coding: utf-8 -*-
"""For every mixin we ship: does its target still exist in the installed jars?

WHY. This project carries ten mixins across eight `hub*` mods, each written against a specific
build of a specific third-party jar, and all declared `require = 0` so a launch succeeds whether
they bind or not. That is the right setting - a HUD fix should not take the game down - but it
means **a mixin that no longer matches anything fails silently**, and the pack keeps shipping a
fix that does nothing. Two changes this session made that concrete: `gravels_extended_battles`
jumped 22 releases, and three mods were swapped to Kewz's patched builds.

WHAT IT RESOLVES, AND WHAT IT CANNOT. For each `@Mixin(targets = "...")` it finds the class in
the installed jars, checks each injector's named method exists, and where an `@At` carries a
`target =` or `@Constant` a value, looks for that member or constant in the method's bytecode:

    LIVE      class, method and injection point all present
    NO POINT  method is there, the instruction/constant is not - a silent no-op
    NO METHOD class is there, method is gone
    NO CLASS  target class is in no installed jar

LIVE means the mixin CAN bind, not that it is correct. This is a dead-code detector, not a
validator.

THREE BUGS IT HAD FIRST, all of which invented failures. Worth recording because the first run
flagged six mixins and **four of the six were this tool, not the mixins**:

  1. The javap signature regex demanded the line end in `);`, so any method with a `throws`
     clause was invisible - `registerMoveTemplate(JsonObject) throws
     ReflectiveOperationException;` was reported NO METHOD while sitting right there.
  2. Numeric constants were compared as source text. javap renders float `0.0` as `fconst_0`,
     so `@Constant(floatValue = 0.0F)` never matched.
  3. An `@At target=` is an `owner;name(desc)` string, usually assembled from concatenated
     source literals. Searching for the whole mangled string found nothing; the MEMBER NAME is
     what appears in javap's instruction comments.
  Plus `<init>` targets, which javap prints as `ClassName(...)` rather than `<init>`.

    python mixin_audit.py
    python mixin_audit.py --instance "The Hub"
"""
import io
import os
import re
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
JAVAP = os.path.join(os.path.expandvars("%APPDATA%"), "PrismLauncher", "java",
                     "java-runtime-delta", "bin", "javap.exe")

MIXIN_RE = re.compile(r'@Mixin\s*\(\s*targets\s*=\s*"([^"]+)"', re.S)
INJECTOR_RE = re.compile(
    r'@(Inject|Redirect|ModifyConstant|ModifyVariable|ModifyArg|Overwrite)\s*\((.*?)\)\s*'
    r'(?:private|public|protected)', re.S)
# Must tolerate a `throws` clause - see bug 1 in the module docstring.
SIG = re.compile(r"^\s{2,4}\S.*\(.*\)\s*(?:throws [\w.,$ ]+)?;\s*$")
AT_TARGET = re.compile(r'target\s*=\s*"((?:[^"\\]|\\.)*(?:"\s*\+\s*"(?:[^"\\]|\\.)*)*)"', re.S)
CONSTANT = re.compile(r'@Constant\s*\(\s*\w+Value\s*=\s*([^\s,)]+)')


def src_dirs():
    for d in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, d, "src")
        if d.startswith("mod-src-") and os.path.isdir(p):
            yield d, p


def installed_classes(inst):
    """class name -> (jar label, entry, open zip). Nested jars included."""
    idx = {}
    mods = os.path.join(PRISM, inst, "minecraft", "mods")

    def walk(data, label):
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
        except Exception:
            return
        for n in z.namelist():
            if n.endswith(".class"):
                idx.setdefault(n[:-6].replace("/", "."), (label, n, z))
            elif n.endswith(".jar") and n.startswith(("META-INF/jarjar/", "META-INF/jars/")):
                try:
                    walk(z.read(n), label + " > " + n.rsplit("/", 1)[-1])
                except Exception:
                    pass

    for j in sorted(os.listdir(mods)):
        if j.endswith(".jar"):
            walk(io.open(os.path.join(mods, j), "rb").read(), j)
    return idx


def disasm(z, entry):
    tmp = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "Temp", "claude", "mxa.class")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    io.open(tmp, "wb").write(z.read(entry))
    out = subprocess.run([JAVAP, "-p", "-c", "-constants", tmp], capture_output=True,
                         text=True, encoding="utf-8", errors="replace").stdout
    try:
        os.remove(tmp)
    except OSError:
        pass
    return out


def method_body(text, name, simple_class):
    """Bytecode of one member. `<init>` matches javap's `ClassName(...)` rendering."""
    want_ctor = name.startswith("<init>")
    body, grab = [], False
    for l in text.split("\n"):
        if SIG.match(l) or re.match(r"^\s{2,4}static \{\};", l):
            if name == "<clinit>":
                grab = "static {}" in l
            elif want_ctor:
                grab = (simple_class + "(") in l
            else:
                grab = ((" " + name + "(") in l or ("." + name + "(") in l)
            continue
        if grab:
            body.append(l)
    return "\n".join(body)


def constant_forms(raw):
    """Every rendering javap might use for a numeric constant."""
    out = {raw}
    t = raw.rstrip("LlFfDd")
    try:
        f = float(t)
    except ValueError:
        return out
    if f == int(f):
        i = int(f)
        out |= {"fconst_%d" % i, "dconst_%d" % i, "iconst_%d" % i, "lconst_%d" % i,
                "bipush %d" % i, "sipush %d" % i, "ldc %d" % i, str(i)}
    out |= {"%.1f" % f, repr(f)}
    return out


def wanted_point(args):
    """What to look for, as (mode, needles).

    `mode` is "all" when every needle must appear on the SAME bytecode line, "any" when one
    rendering of a constant is enough.

    The owner has to be checked alongside the member name. Matching the name alone reported
    `BattleExtrasDamageMixin` as LIVE after its target jar was swapped: the mixin redirects
    `StrongBattleAIKt.getDamageMultiplier`, that class is absent from the new jar, but the
    replacement calls an identically named method on `AIUtility` - same name, different owner,
    so a name-only test says LIVE for a mixin that cannot bind. javap writes both in one
    instruction comment (`// Method com/.../AIUtility.getDamageMultiplier:(...)D`), so
    requiring them on the same line is exact.
    """
    at = AT_TARGET.search(args)
    if at:
        joined = re.sub(r'"\s*\+\s*"', "", at.group(1))
        own = re.search(r"L([\w/$]+);", joined)
        owner = own.group(1).rsplit("/", 1)[-1] if own else None
        meth = re.search(r";([A-Za-z_$<][\w$<>]*)\s*\(", joined)
        if meth:
            return ("all", {x for x in (owner, meth.group(1)) if x})
        # a FIELD target is `Lowner;name:Desc` - no parentheses. javap may omit the owner for
        # a same-class field access, so the field NAME alone is the only reliable needle.
        fld = re.search(r";([A-Za-z_$][\w$]*)\s*:", joined)
        if fld:
            return ("any", {fld.group(1)})
        return ("any", {owner}) if owner else None
    c = CONSTANT.search(args)
    return ("any", constant_forms(c.group(1))) if c else None


def main():
    inst = "Cobblemon NeoForge"
    if "--instance" in sys.argv:
        inst = sys.argv[sys.argv.index("--instance") + 1]
    idx = installed_classes(inst)
    print("%s: %d classes indexed\n" % (inst, len(idx)))

    # Which of our own mods are actually installed here? `hubtypesheet` ships only to Cobblemon
    # and `hubchunkyfix` only to The Hub, so auditing one instance otherwise reports NO CLASS
    # for every mixin belonging to a mod that was never meant to be there - fifteen false
    # alarms out of seventeen when run against The Hub.
    mods_dir = os.path.join(PRISM, inst, "minecraft", "mods")
    present = {f[:-4].split("-")[0].lower()
               for f in os.listdir(mods_dir) if f.endswith(".jar")}

    rows = []
    for mod, src in src_dirs():
        own = mod.replace("mod-src-", "")
        guess = own if own.startswith("hub") else "hub" + own
        if guess.lower() not in present and own.lower() not in present:
            rows.append((mod, "(all)", "-", "N/A not installed here"))
            continue
        for dirpath, _, files in os.walk(src):
            for f in files:
                if not f.endswith(".java"):
                    continue
                text = io.open(os.path.join(dirpath, f), encoding="utf-8").read()
                m = MIXIN_RE.search(text)
                if not m:
                    continue
                target = m.group(1)
                hit = idx.get(target)
                if not hit:
                    rows.append((mod, f[:-5], "-", "NO CLASS"))
                    continue
                _, entry, z = hit
                dis = disasm(z, entry)
                simple = target.rsplit(".", 1)[-1].rsplit("$", 1)[-1]
                for inj in INJECTOR_RE.finditer(text):
                    args = inj.group(2)
                    mm = re.search(r'method\s*=\s*"([^"]+)"', args)
                    meth = mm.group(1) if mm else "?"
                    body = method_body(dis, meth.split("(")[0], simple)
                    if not body.strip():
                        rows.append((mod, f[:-5], meth, "NO METHOD"))
                        continue
                    want = wanted_point(args)
                    ok = True
                    if want:
                        mode, needles = want
                        if mode == "all":
                            ok = any(all(w in line for w in needles)
                                     for line in body.split("\n"))
                        else:
                            ok = any(w in body for w in needles)
                    if ok:
                        rows.append((mod, f[:-5], meth, "LIVE"))
                    else:
                        rows.append((mod, f[:-5], meth,
                                     "NO POINT (%s)" % "+".join(sorted(want[1]))[:24]))

    print("%-14s %-30s %-32s %s" % ("mod", "mixin", "method", "verdict"))
    print("-" * 108)
    tally = {}
    for mod, mx, meth, verdict in rows:
        k = verdict.split(" ")[0] if verdict == "LIVE" else verdict.split(" (")[0]
        tally[k] = tally.get(k, 0) + 1
        print("%-14s %-30s %-32s %s" % (mod.replace("mod-src-", "")[:14], mx[:30],
                                        meth[:32], verdict))
    print("\n" + "   ".join("%s %d" % (k, v) for k, v in sorted(tally.items())))
    print("\nLIVE means the mixin CAN bind, not that it is correct. NO POINT and NO METHOD are")
    print("silent no-ops - the launch succeeds and the fix never happens, which is exactly why")
    print("require = 0 needs a checker behind it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
