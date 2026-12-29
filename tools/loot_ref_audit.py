# -*- coding: utf-8 -*-
"""Which loot tables reference items that do not exist? They are silently dropped.

WHY. Legendary Monuments 8.2 ships four loot tables pointing at `cobblemon:tomato_berry`,
`cobblemon:black_apricorn_sprout` and `cobblemon:blue_apricorn_sprout` - ids Cobblemon removed or
renamed. A loot table that fails to parse is **dropped entirely**, so those chests and spawners
generate completely empty, and the only visible symptom is one line in the server log at startup
(item 77). Nothing says Legendary Monuments is the only mod with dead references; it was simply
the one that happened to be in a log that was being read for another reason.

THE AUTHORITY PROBLEM, and the rule that solves it. To call a reference dead you need to know
every item id the pack registers, and items are registered in CODE - you cannot read them off
the jars. The one real list available is `hubregdump`'s capture of Kewz's live server
(13,438 ids, `reference/kewz-server-registries-*.json`), and his pack is close to ours but not
identical: we run mods he does not, so his registry lacks their items.

So a reference is only judged when the judgement is sound:

  * absent from the live registry AND from our own jars' assets -> **DEAD**
  * namespace absent from the live registry            -> **SKIPPED** (our-only mod, cannot judge)
  * `"type": "minecraft:tag"` entries                  -> ignored, a tag is not an item

That asymmetry is deliberate. Reporting every id his registry lacks would flag all of
MythsAndLegends, rad_gyms and the other mods he does not run, and a checker that invents
failures is worse than no checker - the lesson this project has now paid for five times.

    python loot_ref_audit.py
    python loot_ref_audit.py --instance "The Hub"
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
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
REFDIR = os.path.join(ROOT, "reference")
LOOT = re.compile(r"^data/([^/]+)/loot_tables?/(.+)\.json$")


def live_items():
    """Item ids from the newest hubregdump capture."""
    dumps = sorted(f for f in os.listdir(REFDIR)
                   if f.startswith("kewz-server-registries") and f.endswith(".json"))
    if not dumps:
        return None, None
    d = json.load(io.open(os.path.join(REFDIR, dumps[-1]), encoding="utf-8"))
    key = [k for k in d["registries"] if k.endswith("minecraft:item]")]
    if not key:
        return None, None
    ids = set(d["registries"][key[0]])
    return ids, {i.split(":")[0] for i in ids}


def asset_evidence(mods):
    """ids our OWN jars show evidence of registering, from models and lang keys.

    The live registry alone is not a sufficient authority, and the first run of this tool proved
    it: judging "namespace present, id absent" flagged **275** ids across 14 jars, including
    `megashowdownores:depthrock_dynite_ore` and `sophisticatedstorage:acacia_storage_connector`.
    Those are real items - from OUR versions of mods he runs older builds of. A shared namespace
    does not mean a comparable item list.

    So a reference must be absent from his registry AND show no trace in our own jars. An item
    a mod registers almost always carries `models/item/<path>.json`, a block model, or an
    `item.<ns>.<path>` lang key, and that is cheap to collect.
    """
    seen = set()
    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r"^assets/([^/]+)/models/(?:item|block)/(.+)\.json$", n)
            if m:
                seen.add("%s:%s" % (m.group(1), m.group(2)))
                continue
            if n.endswith("/lang/en_us.json"):
                try:
                    d = json.loads(z.read(n).decode("utf-8", "replace"))
                except Exception:
                    continue
                for k in d:
                    mk = re.match(r"^(?:item|block)\.([^.]+)\.(.+)$", k)
                    if mk:
                        seen.add("%s:%s" % (mk.group(1), mk.group(2).replace(".", "/")))
    return seen


def item_refs(table):
    """Every ITEM id an entry names. Tag entries are not items and are skipped."""
    out = []

    def walk(node):
        if isinstance(node, dict):
            t = node.get("type")
            nm = node.get("name")
            if isinstance(nm, str) and ":" in nm:
                # an entry with no explicit type defaults to item; a tag entry is not an item
                if t in (None, "item", "minecraft:item"):
                    out.append(nm)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(table)
    return out


def main():
    inst = "Cobblemon NeoForge"
    if "--instance" in sys.argv:
        inst = sys.argv[sys.argv.index("--instance") + 1]
    ids, namespaces = live_items()
    if not ids:
        print("no registry dump in reference/ - run hubregdump on a live join first")
        return 1
    print("authority: %d item ids across %d namespaces\n" % (len(ids), len(namespaces)))

    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    ours = asset_evidence(mods)
    print("our jars show asset evidence for %d ids\n" % len(ours))
    dead = collections.defaultdict(lambda: collections.defaultdict(set))
    skipped_ns = collections.Counter()
    tables = checked = 0

    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        for n in z.namelist():
            if not LOOT.match(n):
                continue
            tables += 1
            try:
                t = json.loads(z.read(n))
            except Exception:
                continue
            for ref in item_refs(t):
                ns = ref.split(":")[0]
                if ns not in namespaces:
                    skipped_ns[ns] += 1
                    continue
                checked += 1
                if ref not in ids and ref not in ours:
                    dead[j][ref].add(n)

    print("%d loot tables scanned, %d item references judged" % (tables, checked))
    print("namespaces skipped as unjudgeable: %d" % len(skipped_ns))
    if skipped_ns:
        print("    %s" % ", ".join("%s(%d)" % (k, v)
                                   for k, v in skipped_ns.most_common(8)))
    print()
    if not dead:
        print("No loot table references a missing item in a namespace we can judge.")
        return 0

    total_tables = set()
    print("%-50s %-40s %s" % ("jar", "dead item id", "tables"))
    print("-" * 104)
    for j in sorted(dead):
        for ref in sorted(dead[j]):
            total_tables |= {(j, t) for t in dead[j][ref]}
            print("%-50s %-40s %d" % (j[:50], ref[:40], len(dead[j][ref])))
    print("\n%d jar(s), %d dead id(s), %d loot table(s) that will be DROPPED at load"
          % (len(dead), sum(len(v) for v in dead.values()), len(total_tables)))
    print("\nA dropped table generates nothing. Fix shape: a datapack overriding just those")
    print("tables - rename where the intended id is unambiguous, delete where the pool already")
    print("carries an equivalent. See datapacks/hub-legendarymonuments-lootfix.zip.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
