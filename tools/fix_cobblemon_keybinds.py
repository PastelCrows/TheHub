# -*- coding: utf-8 -*-
"""Resolve the Cobblemon instance's keybind pileups, and bind what was unreachable.

These ship as presets, so a key bound seven times is seven features the player cannot reach and
will never know to go fix. `keybind_audit.py` measured 67 shadowed actions here against 9 in
Kewz's pack - he had done this work and we had not.

EVERY MOVE BELOW IS JUSTIFIED BY A MEASUREMENT, not a preference of mine:

  * FLEET  - the other eleven NeoForge instances already agree on this key, and Cobblemon is
             the lone outlier. Checked per action, not assumed.
  * KEWZ   - his pack's value, where the action exists in both and nothing in ours contests it.
  * FREE   - the action was shadowed and had to go somewhere; destination taken from the 12 keys
             this instance leaves unused. F3 is deliberately not in that pool (vanilla debug).
  * UNBIND - the mod is a duplicate being removed.

Three facts drove the awkward ones:

  1. `key.ftbquests.quests` was `unknown` here and `u` in all thirteen other packs that have it.
     The quest book was unbound. That is the defect that started this.
  2. `key.jei.showUses` is `u` in all fourteen packs, so `u` carrying the quest book AND a JEI
     key is the fleet norm, not a conflict - JEI's bindings only fire with its overlay focused.
  3. Fight or Flight's command mode was `unknown` for both keys, so the mod's headline feature
     had no way to be used at all.

WHAT HAS TO BE CLOSED. `options.txt` is written by Minecraft, not by Prism, so the blocker is
the GAME, not the launcher: a running client holds its own copy of every binding in memory and
flushes it on exit, which would silently discard these writes. `prismlauncher.exe` being open is
a different risk and a narrower one - it owns `instance.cfg` (the trap that undid the icon
`iconKey` writes), which this script never touches. So the guard faults on java and only warns
on the launcher, and the change is re-audited afterwards either way.

    python fix_cobblemon_keybinds.py --dry
    python fix_cobblemon_keybinds.py
"""
import io
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
INST = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft")
OPTS = os.path.join(INST, "options.txt")
K = "key.keyboard."

# action -> (new key, why). `None` means leave the binding alone and is never written.
MOVES = [
    # -- the quest book, unbound here and on `u` in every other pack ------------------
    ("key.ftbquests.quests",                     K + "u",             "FLEET 13 packs"),
    ("gui.xaero_waypoints_key",                  K + "o",             "FLEET 11 packs"),
    ("key.shouldersurfing.swap_shoulder",        K + "insert",        "FREE (was on u)"),
    ("key.cobblemon.hideparty",                  K + "home",          "FREE (frees o)"),

    # -- k was bound SEVEN times. iris keeps it: `k` on 8 instances ------------------
    ("key.cobblebase.settings",                  K + "f6",            "FREE (was on k)"),
    ("key.catchrate.toggle_hud",                 K + "f7",            "FREE (was on k)"),
    ("key.cobblemon_smartphone.open",            K + "f8",            "FREE (was on k)"),
    ("key.companion_bonds.open_contest_tracker", K + "f10",           "FREE (was on k)"),
    ("key.fancytoasts.config_menu",              K + "f12",           "FREE (was on k)"),
    ("key.ridetraining.move_quest_hud",          K + "f4",            "FREE (was on k)"),

    # -- Fight or Flight command mode had NO keys at all ----------------------------
    ("key.fightorflight.cmdmode.attack",          K + "semicolon",    "KEWZ"),
    ("key.fightorflight.cmdmode.attack_position", K + "apostrophe",   "KEWZ"),

    # -- c was bound five times; ok_zoomer is a duplicate of justzoom ----------------
    ("key.ok_zoomer.zoom",                       K + "unknown",       "UNBIND dupe"),
    ("chunkloaders.keys.open_screen",            K + "keypad.divide", "KEWZ"),
    ("key.cobblemon_smartphone.scanner",         K + "period",        "FREE (was on c)"),
]

DELETE_JAR = "ok_zoomer-neo-10.0.0-beta.13.jar"


def running():
    """(blocking, advisory). A running client would flush its own bindings over ours on exit;
    the launcher alone only owns instance.cfg, which this does not edit."""
    try:
        out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    except Exception:
        return [], []
    block = [p for p in ("javaw.exe", "java.exe") if p in out]
    warn = [p for p in ("prismlauncher.exe",) if p in out]
    return block, warn


def main():
    dry = "--dry" in sys.argv
    block, warn = running()
    if block and not dry:
        print("REFUSING: %s is running - the client flushes its own bindings on exit "
              "and would discard these writes." % ", ".join(block))
        return 1
    if warn:
        print("note: %s is open. It owns instance.cfg, which this does not touch; "
              "options.txt belongs to the game, which is not running.\n" % ", ".join(warn))

    raw = io.open(OPTS, encoding="utf-8", errors="replace").read()
    lines = raw.split("\n")
    have = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^key_(\S+?):(\S+)\s*$", ln.rstrip())
        if m:
            have[m.group(1)] = (i, m.group(2))

    changes, missing = [], []
    for act, new, why in MOVES:
        if act not in have:
            missing.append(act)
            continue
        i, old = have[act]
        if old == new:
            continue
        changes.append((act, old, new, why, i))

    print("%-44s %-16s -> %-16s %s" % ("action", "was", "now", "why"))
    for act, old, new, why, _ in changes:
        print("%-44s %-16s -> %-16s %s"
              % (act[:44], old.replace(K, "")[:16], new.replace(K, "")[:16], why))
    for a in missing:
        print("NOT PRESENT in options.txt, skipped: %s" % a)

    jar = os.path.join(INST, "mods", DELETE_JAR)
    print("\nduplicate jar: %s  %s"
          % (DELETE_JAR, "present" if os.path.isfile(jar) else "already gone"))

    if dry:
        print("\ndry run - nothing written")
        return 0

    for act, old, new, why, i in changes:
        lines[i] = "key_%s:%s" % (act, new)
    io.open(OPTS, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("\nwrote %d binding change(s) to options.txt" % len(changes))

    if os.path.isfile(jar):
        os.remove(jar)
        print("deleted %s" % DELETE_JAR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
