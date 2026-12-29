# -*- coding: utf-8 -*-
"""Does this jar reference Cobblemon members that no longer exist?

WHY. `validate_instance` passes a mod set whose jar metadata is consistent. It says nothing
about whether the BYTECODE names fields and methods the dependency has since removed - that
surfaces as NoSuchFieldError / NoSuchMethodError when the code path first runs, which can be
hours into play. Two mods in this pack are in exactly that state (item 47/48).

The check: read every CONSTANT_Fieldref and CONSTANT_Methodref in the jar whose owner is a
Cobblemon class, then look the member up in the installed Cobblemon jar, walking superclasses
and interfaces. Anything unresolved is a latent crash.

Written to answer "is it safe to downgrade cobblebase to the pre-2.0 build", where the
candidate targets Cobblemon 1.7 and the pack runs 1.8.4.

    python check_api_drift.py <jar> [--against <cobblemon jar>]
"""
import io
import os
import struct
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
# `com/cobblemon/` alone is too broad: Cobblemon Vocalized ships `com/cobblemon/vocalized/...`,
# so a raid-dens soft-compat class referencing a mod we deliberately do not install reported as
# four deleted Cobblemon classes. Only Cobblemon's own namespace is checkable against its jar.
OWNER_PREFIX = "com/cobblemon/mod/"
# Every class inherits these. The resolver walks supers, but a Cobblemon INTERFACE has no
# super_class entry and a class chain ends at Object, so without this `hashCode()I` on
# SpawnDetail or `equals` on Stat read as removed members. Eleven of the first sweep's
# twenty-six "latent crashes" were this.
OBJECT_MEMBERS = {
    ("hashCode", "()I"), ("equals", "(Ljava/lang/Object;)Z"),
    ("toString", "()Ljava/lang/String;"), ("getClass", "()Ljava/lang/Class;"),
    ("clone", "()Ljava/lang/Object;"), ("finalize", "()V"),
    ("notify", "()V"), ("notifyAll", "()V"),
    ("wait", "()V"), ("wait", "(J)V"), ("wait", "(JI)V"),
}


def parse_pool(data):
    """Constant pool entries. Long and Double occupy two slots - the classic off-by-one."""
    if data[:4] != b"\xca\xfe\xba\xbe":
        return None
    n = struct.unpack(">H", data[8:10])[0]
    pool, i, idx = {}, 10, 1
    while idx < n:
        tag = data[i]
        if tag == 1:
            ln = struct.unpack(">H", data[i + 1:i + 3])[0]
            pool[idx] = ("utf8", data[i + 3:i + 3 + ln].decode("utf-8", "replace"))
            i += 3 + ln
        elif tag in (7, 8, 16, 19, 20):
            pool[idx] = ("ref1", struct.unpack(">H", data[i + 1:i + 3])[0])
            i += 3
        elif tag in (9, 10, 11, 12):
            a, b = struct.unpack(">HH", data[i + 1:i + 5])
            pool[idx] = ({9: "field", 10: "method", 11: "imethod", 12: "nat"}[tag], (a, b))
            i += 5
        elif tag == 15:
            i += 4
        elif tag in (5, 6):
            i += 9
            idx += 1
        else:
            i += 5
        idx += 1
    return pool


def refs(data):
    """(kind, owner, name, descriptor) for every member reference in one class."""
    pool = parse_pool(data)
    if not pool:
        return []
    def utf(ix):
        e = pool.get(ix)
        return e[1] if e and e[0] == "utf8" else None
    def cls(ix):
        e = pool.get(ix)
        return utf(e[1]) if e and e[0] == "ref1" else None
    out = []
    for kind, val in pool.values():
        if kind not in ("field", "method", "imethod"):
            continue
        owner = cls(val[0])
        nat = pool.get(val[1])
        if not owner or not nat or nat[0] != "nat":
            continue
        out.append((kind, owner, utf(nat[1][0]), utf(nat[1][1])))
    return out


def index_members(jar):
    """owner -> (declared members, super name, interface names) for every class in the jar.

    The supers matter. An earlier version indexed only DECLARED members, so every inherited
    member reported as removed: `setPos(DDD)V` on a Cobblemon entity is declared by vanilla
    `Entity`, and the checker called it a latent crash. A checker that invents failures is as
    useless as one that invents successes, so resolution now walks the chain - and stops
    HONESTLY when the chain leaves this jar, reporting UNKNOWN rather than MISSING.
    """
    z = zipfile.ZipFile(jar)
    idx = {}
    for n in z.namelist():
        if not n.endswith(".class"):
            continue
        data = z.read(n)
        pool = parse_pool(data)
        if not pool:
            continue
        # walk the class file past the pool to reach fields and methods
        i = 10
        k = 1
        cnt = struct.unpack(">H", data[8:10])[0]
        while k < cnt:
            tag = data[i]
            if tag == 1:
                i += 3 + struct.unpack(">H", data[i + 1:i + 3])[0]
            elif tag in (7, 8, 16, 19, 20):
                i += 3
            elif tag in (9, 10, 11, 12):
                i += 5
            elif tag == 15:
                i += 4
            elif tag in (5, 6):
                i += 9
                k += 1
            else:
                i += 5
            k += 1
        def utf(ix):
            e = pool.get(ix)
            return e[1] if e and e[0] == "utf8" else None
        def cls_at(ix):
            e = pool.get(ix)
            return utf(e[1]) if e and e[0] == "ref1" else None
        # access_flags(2) this_class(2) super_class(2), then the interface table
        sup = cls_at(struct.unpack(">H", data[i + 4:i + 6])[0])
        i += 6
        ic = struct.unpack(">H", data[i:i + 2])[0]
        ifaces = [cls_at(struct.unpack(">H", data[i + 2 + 2 * k:i + 4 + 2 * k])[0])
                  for k in range(ic)]
        i += 2 + 2 * ic
        members = set()
        for _ in range(2):                      # fields then methods
            c = struct.unpack(">H", data[i:i + 2])[0]
            i += 2
            for _ in range(c):
                nm = utf(struct.unpack(">H", data[i + 2:i + 4])[0])
                ds = utf(struct.unpack(">H", data[i + 4:i + 6])[0])
                members.add((nm, ds))
                ac = struct.unpack(">H", data[i + 6:i + 8])[0]
                i += 8
                for _ in range(ac):
                    ln = struct.unpack(">I", data[i + 2:i + 6])[0]
                    i += 6 + ln
        idx[n[:-6]] = (members, sup, [x for x in ifaces if x])
    return idx


def resolve(have, owner, name, desc):
    """"found" | "missing" | "unknown" for one member reference.

    "unknown" means the inheritance chain left this jar - the member may well be declared by
    vanilla Minecraft or another library we are not indexing - so it is not evidence of drift
    and must not be reported as a crash.
    """
    if (name, desc) in OBJECT_MEMBERS:
        return "found"
    seen = set()
    stack = [owner]
    left_jar = False
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        ent = have.get(cur)
        if ent is None:
            # java/lang/Object terminates the chain legitimately; anything else is a type we
            # simply do not have indexed.
            if cur != "java/lang/Object":
                left_jar = True
            continue
        members, sup, ifaces = ent
        if (name, desc) in members:
            return "found"
        if sup:
            stack.append(sup)
        stack.extend(ifaces)
    return "unknown" if left_jar else "missing"


def main():
    jar = sys.argv[1]
    target = None
    if "--against" in sys.argv:
        target = sys.argv[sys.argv.index("--against") + 1]
    if not target:
        md = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
        target = os.path.join(md, [f for f in os.listdir(md)
                                   if f.startswith("Cobblemon-neoforge")][0])
    print("jar      : %s" % os.path.basename(jar))
    print("against  : %s\n" % os.path.basename(target))

    have = index_members(target)
    z = zipfile.ZipFile(jar)
    seen, missing, unknown = set(), {}, {}
    for n in z.namelist():
        if not n.endswith(".class"):
            continue
        for kind, owner, name, desc in refs(z.read(n)):
            if not owner.startswith(OWNER_PREFIX) or (owner, name, desc) in seen:
                continue
            seen.add((owner, name, desc))
            if owner not in have:
                missing.setdefault("class gone: " + owner, set()).add(n)
                continue
            verdict = resolve(have, owner, name, desc)
            if verdict == "missing":
                missing.setdefault("%s %s%s" % (owner, name, desc), set()).add(n)
            elif verdict == "unknown":
                unknown.setdefault("%s %s%s" % (owner, name, desc), set()).add(n)
    print("distinct Cobblemon member references: %d" % len(seen))
    print("not decidable from this jar alone    : %d  (inherited from vanilla or a library)"
          % len(unknown))
    if not missing:
        print("\nALL RESOLVE - no API drift against this Cobblemon build")
        return 0
    print("\nUNRESOLVED: %d  (each is a latent NoSuchField/NoSuchMethodError)\n"
          % len(missing))
    for k in sorted(missing)[:40]:
        print("   %s" % k[:110])
        for u in sorted(missing[k])[:2]:
            print("        used by %s" % u)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
