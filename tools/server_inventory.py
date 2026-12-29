# -*- coding: utf-8 -*-
"""Produce a compact manifest of a MINECRAFT SERVER's content, to diff against our instance.

WHY THIS EXISTS, AND WHY IT HAS TO RUN THERE. A Minecraft client cannot see most of a server's
pack. Biomes, worldgen, structures, loot tables, recipes and advancements are registry data
loaded from server-side datapacks and sent to the client as synced registries at join time -
they never exist as files on the client, so no amount of reading a client instance will
enumerate them.

That is the mistake this tool was written to stop repeating: "not even Kewz has custom biomes"
was a measurement of his CLIENT instance, where server-side biome JSON cannot appear by design.
The honest statement was "no custom biome files exist in the half of his pack I can see."

Measured for scale, his client instance vs ours, and the content is already close:

    mods 1.2G/1.2G   resourcepacks 3.5G/3.5G   shaderpacks 204M/205M
    showdown 107M/107M   datapacks 2.3M/1.8M

His remaining bulk is runtime cache and personal play data - `dreamdisplays` media,
`cobble-music-updater` downloads, `xaero` map tiles, logs, `inventory-particles` and `fancymenu`
asset caches. So a server reported at ~160GB is not content missing from the client; it is
worldgen, structure NBT, server-only mods and almost certainly world backups.

WHAT THIS WRITES. One JSON file, names and sizes and hashes only - no payloads, so it stays
small enough to send over chat and contains nothing private:

  * every jar in `mods/`: filename, size, sha1, sha512, and the modId/version from its manifest
  * every datapack in `world/datapacks/` and any global pack folders, with a per-namespace
    count of `worldgen/biome`, `worldgen/*`, `structure`, `loot_table`, `recipe`, `tags`
  * the registry counts the server itself reports, if a `--reports` dump or
    `generated/reports/registries.json` is present
  * `config/` file names and sizes (not contents - configs can hold tokens)
  * the top-level directory sizes, so the weight is attributed rather than guessed

Pair it with `--reports`, which is the decisive one for biomes:

    java -jar <server>.jar --reports      # writes generated/reports/*.json, then exits

RUN IT ON THE SERVER, from the server directory:

    python server_inventory.py                 # writes server_inventory.json here
    python server_inventory.py --out X.json
    python server_inventory.py --root /path/to/server

Then on our side, to see the gap:

    python server_inventory.py --compare server_inventory.json
"""
import hashlib
import io
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Datapack subtrees worth counting separately - these are the ones a client never sees as files.
KINDS = ["worldgen/biome", "worldgen/configured_feature", "worldgen/placed_feature",
         "worldgen/structure", "worldgen/structure_set", "worldgen/template_pool",
         "worldgen/noise_settings", "worldgen/world_preset", "worldgen/density_function",
         "structure", "loot_table", "recipe", "advancement", "tags", "dimension",
         "dimension_type", "function", "predicate", "item_modifier"]


def digest(path):
    h1, h5 = hashlib.sha1(), hashlib.sha512()
    with io.open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h1.update(b)
            h5.update(b)
    return h1.hexdigest(), h5.hexdigest()


def mod_meta(path):
    """(modId, version, loader) from whichever manifest the jar carries."""
    try:
        z = zipfile.ZipFile(path)
    except Exception:
        return None, None, None
    try:
        d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"))
        return d.get("id"), str(d.get("version")), "fabric"
    except Exception:
        pass
    for entry, loader in (("META-INF/neoforge.mods.toml", "neoforge"),
                          ("META-INF/mods.toml", "forge")):
        try:
            t = z.read(entry).decode("utf-8", "replace")
        except Exception:
            continue
        mid = re.search(r'modId\s*=\s*"([^"]+)"', t)
        ver = re.search(r'version\s*=\s*"([^"]+)"', t)
        return (mid.group(1) if mid else None, ver.group(1) if ver else None, loader)
    return None, None, None


def pack_profile(path):
    """Per-namespace counts of each datapack subtree, for a folder or a zip."""
    prof = {}

    def note(rel):
        parts = rel.replace("\\", "/").split("/")
        if len(parts) < 3 or parts[0] != "data":
            return
        ns = parts[1]
        rest = "/".join(parts[2:])
        for kind in KINDS:
            if rest.startswith(kind + "/"):
                prof.setdefault(ns, {}).setdefault(kind, 0)
                prof[ns][kind] += 1
                return
        prof.setdefault(ns, {}).setdefault("other", 0)
        prof[ns]["other"] += 1

    if os.path.isdir(path):
        for root, _, files in os.walk(path):
            for f in files:
                note(os.path.relpath(os.path.join(root, f), path))
    else:
        try:
            for n in zipfile.ZipFile(path).namelist():
                if not n.endswith("/"):
                    note(n)
        except Exception:
            return {}
    return prof


def dir_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def collect(root):
    # Guard the root. Without this a mistyped or wrong-style path (a Git-Bash `/c/...` on
    # Windows, say) finds no mods/, no datapacks/ and no config/, and the tool reports a
    # perfectly well-formed EMPTY inventory whose only content is "not found" notes. That reads
    # as "the server has nothing", which is the worst possible answer from an inventory tool -
    # the same silent-false-pass shape as the build_mod profile fallback and the two
    # test_server defects.
    if not os.path.isdir(root):
        raise SystemExit("not a directory: %s\n(on Windows use C:/path form, not /c/path)"
                         % root)
    looks_like = [d for d in ("mods", "config", "world", "libraries", "saves")
                  if os.path.isdir(os.path.join(root, d))]
    if not looks_like:
        raise SystemExit("%s has no mods/, config/, world/, libraries/ or saves/ - this does "
                         "not look like a Minecraft server or instance directory" % root)
    out = {"root": os.path.abspath(root), "looks_like": looks_like, "mods": [],
           "datapacks": [], "config": [], "sizes": {}, "registries": None, "notes": []}

    md = os.path.join(root, "mods")
    if os.path.isdir(md):
        for f in sorted(os.listdir(md)):
            p = os.path.join(md, f)
            if not (f.endswith(".jar") and os.path.isfile(p)):
                continue
            s1, s5 = digest(p)
            mid, ver, loader = mod_meta(p)
            out["mods"].append({"file": f, "size": os.path.getsize(p), "sha1": s1,
                                "sha512": s5, "modId": mid, "version": ver,
                                "loader": loader})
    else:
        out["notes"].append("no mods/ directory found")

    # datapacks live per world, plus whatever global-pack mod is in use
    seen = set()
    for cand in ["world/datapacks", "datapacks", "global_packs/required_data",
                 "global_packs/optional_data", "kubejs/data",
                 "config/openloader/data", "moonlight-global-datapacks"]:
        d = os.path.join(root, cand)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            key = os.path.abspath(p)
            if key in seen:
                continue
            seen.add(key)
            out["datapacks"].append({
                "where": cand, "name": f,
                "size": os.path.getsize(p) if os.path.isfile(p) else dir_size(p),
                "sha1": digest(p)[0] if os.path.isfile(p) else None,
                "namespaces": pack_profile(p)})
    if not out["datapacks"]:
        out["notes"].append("no datapacks found in any known location")

    cd = os.path.join(root, "config")
    if os.path.isdir(cd):
        for r, _, files in os.walk(cd):
            for f in files:
                p = os.path.join(r, f)
                out["config"].append({"path": os.path.relpath(p, cd).replace("\\", "/"),
                                      "size": os.path.getsize(p)})

    # the decisive artefact for biomes, if `--reports` was run
    reg = os.path.join(root, "generated", "reports", "registries.json")
    if os.path.isfile(reg):
        try:
            d = json.load(io.open(reg, encoding="utf-8"))
            out["registries"] = {k: len(v.get("entries", {})) for k, v in d.items()}
            out["notes"].append("registries.json present - biome counts are exact")
        except Exception as e:
            out["notes"].append("registries.json unreadable: %s" % e)
    else:
        out["notes"].append("no generated/reports/registries.json - run the server jar once "
                            "with --reports for exact biome and registry counts")

    for e in sorted(os.listdir(root)):
        p = os.path.join(root, e)
        if os.path.isdir(p):
            out["sizes"][e] = dir_size(p)
        elif os.path.isfile(p):
            out["sizes"][e] = os.path.getsize(p)
    return out


def summarise(inv, label):
    print("== %s" % label)
    print("   mods      : %d jars, %.2f GB"
          % (len(inv["mods"]), sum(m["size"] for m in inv["mods"]) / 1073741824.0))
    print("   datapacks : %d" % len(inv["datapacks"]))
    agg = {}
    for dp in inv["datapacks"]:
        for ns, kinds in dp["namespaces"].items():
            for k, n in kinds.items():
                agg[k] = agg.get(k, 0) + n
    for k in sorted(agg, key=lambda x: -agg[x])[:10]:
        print("        %-34s %d" % (k, agg[k]))
    if inv.get("registries"):
        for k in sorted(inv["registries"]):
            if "biome" in k or "dimension" in k:
                print("   registry %-30s %d" % (k, inv["registries"][k]))
    for n in inv["notes"]:
        print("   note: %s" % n)


def main():
    args = sys.argv[1:]
    if "--compare" in args:
        other = json.load(io.open(args[args.index("--compare") + 1], encoding="utf-8"))
        prism = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
        mine = collect(os.path.join(prism, "Cobblemon NeoForge", "minecraft"))
        summarise(other, "THEIRS (from the manifest)")
        print()
        summarise(mine, "OURS (Cobblemon NeoForge)")
        theirs = {m["sha512"] for m in other["mods"] if m.get("sha512")}
        ours = {m["sha512"] for m in mine["mods"] if m.get("sha512")}
        byid = {}
        for m in mine["mods"]:
            if m.get("modId"):
                byid.setdefault(m["modId"].lower().replace("-", "_"), m)
        missing = [m for m in other["mods"] if m.get("sha512") not in ours]
        notours = [m for m in missing
                   if (m.get("modId") or "").lower().replace("-", "_") not in byid]
        print("\n%d of their jars are not byte-identical to one of ours." % len(missing))
        print("%d of those declare a modId we do not have AT ALL:" % len(notours))
        for m in notours[:40]:
            print("   %-46s %-22s %s" % (m["file"][:46], m.get("modId"), m.get("version")))
        print("\n(the rest are version or build differences - feed them to"
              " kewz_patch_diff.py)")
        return 0

    root = args[args.index("--root") + 1] if "--root" in args else "."
    out = args[args.index("--out") + 1] if "--out" in args else "server_inventory.json"
    inv = collect(root)
    io.open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(inv, indent=1))
    summarise(inv, "inventory of %s" % inv["root"])
    print("\nwrote %s  (%.1f KB) - names, sizes and hashes only, no file contents"
          % (out, os.path.getsize(out) / 1024.0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
