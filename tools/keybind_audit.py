# -*- coding: utf-8 -*-
"""Which keys are bound more than once in each instance?

WHY. These ship as presets - the player never opens Controls to untangle them. A key bound to
six actions is six actions the player cannot reach, and it is invisible until they press it.
Found while porting ridetraining: its defaults sit on J and K, and K was already carrying
Iris shader toggle, cobblebase settings, catchrate HUD, companion bonds, fancytoasts config
and the smartphone.

Copying Kewz's answer does not work either. His recompile moved ridetraining to Y and
left-bracket, which are free in HIS pack and taken in ours (Xaero minimap settings, raid-den
accept, sophisticated-core transfer). Parity on the VALUE is wrong; parity on the INTENT -
no conflicts - is right.

Reads `options.txt`, which is where Minecraft stores the resolved binding, so this measures
what the player will actually get rather than what each mod requested.

`key.keyboard.unknown` is an intentionally-unbound action and is never a conflict.

    python keybind_audit.py                        # every instance
    python keybind_audit.py "Cobblemon NeoForge"
    python keybind_audit.py --free "Cobblemon NeoForge"   # also list unused keys
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))

# Letters, digits and the punctuation/function keys a player will actually reach for.
# Deliberately excludes modifiers and the numpad: binding mod actions there reads as broken.
POOL = ([("key.keyboard.%s" % c) for c in "abcdefghijklmnopqrstuvwxyz"]
        + [("key.keyboard.%d" % d) for d in range(10)]
        + ["key.keyboard.f%d" % n for n in range(1, 13)]
        + ["key.keyboard.minus", "key.keyboard.equal", "key.keyboard.left.bracket",
           "key.keyboard.right.bracket", "key.keyboard.semicolon", "key.keyboard.apostrophe",
           "key.keyboard.comma", "key.keyboard.period", "key.keyboard.slash",
           "key.keyboard.backslash", "key.keyboard.grave.accent", "key.keyboard.insert",
           "key.keyboard.home", "key.keyboard.end", "key.keyboard.page.up",
           "key.keyboard.page.down", "key.keyboard.delete"])


def read_binds(path):
    """action -> key, for every `key_<action>:<key>` line."""
    out = {}
    for ln in io.open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"^key_(\S+?):(\S+)\s*$", ln.rstrip())
        if m:
            out[m.group(1)] = m.group(2)
    return out


def conflicts(binds):
    by = {}
    for act, key in binds.items():
        if key == "key.keyboard.unknown":
            continue
        by.setdefault(key, []).append(act)
    return {k: sorted(v) for k, v in by.items() if len(v) > 1}


def main():
    show_free = "--free" in sys.argv
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    insts = want or sorted(
        d for d in os.listdir(PRISM)
        if os.path.isfile(os.path.join(PRISM, d, "minecraft", "options.txt")))
    grand = 0
    for inst in insts:
        p = os.path.join(PRISM, inst, "minecraft", "options.txt")
        if not os.path.isfile(p):
            print("%-26s no options.txt" % inst)
            continue
        binds = read_binds(p)
        con = conflicts(binds)
        worst = sum(len(v) - 1 for v in con.values())
        grand += worst
        print("%-26s %4d bindings, %2d contested key(s), %d action(s) shadowed"
              % (inst[:26], len(binds), len(con), worst))
        for key in sorted(con, key=lambda k: -len(con[k])):
            print("    %-30s x%d" % (key.replace("key.keyboard.", ""), len(con[key])))
            for a in con[key]:
                print("         %s" % a)
        if show_free:
            used = set(binds.values())
            free = [k for k in POOL if k not in used]
            print("    FREE (%d): %s" % (len(free), ", ".join(
                k.replace("key.keyboard.", "") for k in free)))
        print()
    print("=" * 78)
    print("%d action(s) unreachable across %d instance(s)" % (grand, len(insts)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
