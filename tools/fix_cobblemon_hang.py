# -*- coding: utf-8 -*-
"""Fix the Cobblemon instance's 17-minute world load and apparent freeze (item 59).

DIAGNOSIS, from a live jstack rather than from the log. The log is a wall of Inventory Particles
"Skipping rendering of 1 items because it took too long!" every 20 seconds, which looks like the
culprit and is not: that worker shows cpu=640ms against elapsed=1504s, asleep in a
`Thread.sleep` wait loop (`ItemRenderBatcher.awaitAngGet`) waiting for the render thread.

The render thread is the problem. It had burned **967,515 ms of CPU** and was RUNNABLE in:

    java.util.regex.Pattern$Start.match
    emojiful/EmojiFontHelper.getEmojiFormattedString
    emojiful/EmojiFontHelper.width
    Font.handler$ben000$emojiful$widthString      <- emojiful's mixin on Font.width
    cobbledex_rei_emi_jei/SpawnDisplayHelper.wrapText
    cobbledex_rei_emi_jei/PanelLayout.wrapped
    cobbledex_rei_emi_jei/SpawnDisplayHelper.buildTmRecipeLayout
    cobbledex_rei_emi_jei/MechanicPageBuilder.buildTmRecipe
    cobbledex_rei_emi_jei/TmRecipeDex.toHandle

Two mods multiplying each other. cobbledex builds every TM recipe page eagerly at plugin
registration (EMI/JEI/REI convention, not a bug); each page word-wraps text; every wrap calls
`Font.width` once per candidate break; and emojiful intercepts EVERY `Font.width` call to run a
regex per loaded emoji over the string. Cobblemon's TM list turns that into minutes of render
thread. The server thread's "Can't keep up! 692 ticks behind" is starvation, a symptom.

THE FIX IS TWO CONFIG FLAGS. Both mods stay installed, both keep their features elsewhere:

  * `cobbledex-rei-emi-jei.json` -> `showTmRecipes` and `showTmEntries` false.
    Removes the unbounded work itself. Cost: no TM pages in the EMI/JEI dex. TMs still work in
    game; `simpletms` and `cobblemon_move_tutor` provide the actual mechanic.
  * emojiful -> `short_emoji_replacement` / `emojiReplacement` false.
    That option is "Replace short versions of emoji like :) into :smile:", which is precisely
    why emojiful has to scan arbitrary measured text at all. Emoji still render from `:name:`
    form. `twemoji` was already false, which is the larger emoji set.

Why both rather than one: the first removes the caller, the second removes the per-call cost.
Neither was verified in game - a single test run is 17+ minutes - so doing both maximises the
chance the pack is playable on the next launch, and each is a one-line revert.

If TM pages are wanted back later, the real fix is a mixin caching or short-circuiting
`EmojiFontHelper.width` for strings that cannot contain an emoji, in the `hubclientperf` shape.

WHY IT REFUSES TO RUN WHILE THE GAME IS UP. Both files are rewritten by their mods on exit, so
an edit made now would be silently reverted - the trap already recorded for NeoForge configs.

    python fix_cobblemon_hang.py --dry
    python fix_cobblemon_hang.py
"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
CFG = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "config")

JSON_EDITS = {
    "cobbledex-rei-emi-jei.json": {"showTmRecipes": False, "showTmEntries": False},
    "emojiful.json": {"emojiReplacement": False},
}
TOML_EDITS = {
    "emojiful-client.toml": {"short_emoji_replacement": "false"},
}


def running():
    try:
        out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    except Exception:
        return []
    return [p for p in ("javaw.exe", "java.exe") if p in out]


def main():
    dry = "--dry" in sys.argv
    up = running()
    if up and not dry:
        print("REFUSING: %s is running. Both mods rewrite these files on exit, so the edit\n"
              "would be silently reverted. Close Minecraft and re-run." % ", ".join(up))
        return 1

    changed = 0
    for name, edits in JSON_EDITS.items():
        p = os.path.join(CFG, name)
        if not os.path.isfile(p):
            print("%-34s not present, skipped" % name)
            continue
        d = json.load(io.open(p, encoding="utf-8"))
        for k, v in edits.items():
            if k not in d:
                print("%-34s %-26s key absent, skipped" % (name, k))
                continue
            if d[k] == v:
                print("%-34s %-26s already %s" % (name, k, v))
                continue
            print("%-34s %-26s %s -> %s" % (name, k, d[k], v))
            d[k] = v
            changed += 1
        if not dry:
            io.open(p, "w", encoding="utf-8", newline="\n").write(
                json.dumps(d, indent=2) + "\n")

    for name, edits in TOML_EDITS.items():
        p = os.path.join(CFG, name)
        if not os.path.isfile(p):
            print("%-34s not present, skipped" % name)
            continue
        text = io.open(p, encoding="utf-8").read()
        for k, v in edits.items():
            m = re.search(r"^(\s*)%s\s*=\s*(\S+)\s*$" % re.escape(k), text, re.M)
            if not m:
                print("%-34s %-26s key absent, skipped" % (name, k))
                continue
            if m.group(2) == v:
                print("%-34s %-26s already %s" % (name, k, v))
                continue
            print("%-34s %-26s %s -> %s" % (name, k, m.group(2), v))
            text = text[:m.start()] + "%s%s = %s" % (m.group(1), k, v) + text[m.end():]
            changed += 1
        if not dry:
            io.open(p, "w", encoding="utf-8", newline="\n").write(text)

    print("\n%d value(s) %s" % (changed, "would change (dry run)" if dry else "changed"))
    if not dry and changed:
        print("Launch and time the world load. If it is still minutes, the remaining cost is\n"
              "emojiful's Font.width interception on other text and needs the mixin, not config.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
