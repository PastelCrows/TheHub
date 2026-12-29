# -*- coding: utf-8 -*-
"""Strip species that have no 3D model, the way Kewz does, from our own jars.

WHY. Measured in item 69: our pack defines 4,971 species of which **3,459 are labelled
`not_modeled`**, and all 3,459 have spawn entries - about 70% of everything that can spawn.
Sampling 200 of them against gravelmon's own assets found 0 geo models and 0 posers but 200
textures, so they are dex entries with sprites that render through Cobblemon's substitute model
in the world. Kewz ships the same mods cut to modeled-only: his gravelmon is 47 species against
our 3,561, and his jar tags say so outright - `+kewz.nomodel1`, `+kewz.newonly1`, `+kewz.strip1`.

Decision taken: match his roster. "No point in a Dex entry for something I can't actually see
and won't care to catch."

WHY STRIP OUR JARS RATHER THAN COPY HIS. His are Fabric and a version behind (gravelmon
Alpha.7 against our Alpha.8) and carry his pack's own edits. Stripping ours keeps the newer
build, keeps a core content mod running natively on NeoForge instead of through Connector, and
makes exactly the removal we intend rather than inheriting someone else's.

WHY NOT A DATAPACK. A datapack REPLACES a species file rather than merging, so hiding 3,459
species that way means emitting 3,459 complete species definitions - every stat block, evolution
and form - which is both enormous and a fork of the same data by another name. Cobblemon's
`Species.implemented` flag would hide them from the Pokedex GUI, but it is not established that
it stops spawning, and the ask was for them gone rather than hidden.

THE CHECK THAT MATTERS. Removing a species that a KEPT species evolves into leaves a dangling
reference, and a lenient codec will swallow it quietly rather than complain - the failure mode
already recorded against datapack fields in this project. So every evolution and pre-evolution
reference among the survivors is resolved before anything is written, and a species that a
survivor needs is KEPT even if it has no model. Spawn entries for it are still removed, so it
stays reachable by evolving rather than by walking into one.

Originals are preserved under `reference/original-jars/`, and `--restore` puts them back.

    python strip_unmodeled_species.py --dry
    python strip_unmodeled_species.py
    python strip_unmodeled_species.py --restore
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
MODS = os.path.join(PRISM, "Cobblemon NeoForge", "minecraft", "mods")
BACKUP = os.path.join(ROOT, "reference", "original-jars")
LABEL = "not_modeled"

SPECIES = re.compile(r"^data/([^/]+)/species/(.+)\.json$")
SPAWNS = re.compile(r"^data/([^/]+)/spawn_pool_world/(.+)\.json$")


def running():
    try:
        out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    except Exception:
        return []
    return [p for p in ("javaw.exe", "java.exe") if p in out]


def norm(s):
    """Normalised species key.

    References use the showdown id form - no spaces, no punctuation - while `name` keeps them,
    so `mimejr` has to match `Mime Jr.` and `kommoo` has to match `Kommo-o`. Lowercasing alone
    reported twenty dangling references that were all vanilla species sitting right there.
    """
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def survey():
    """(jar -> {entry: species json}), name -> modeled?, and every evolution reference."""
    jars = {}
    modeled, unmodeled = set(), set()
    needed = set()                       # species names a survivor depends on
    for j in sorted(os.listdir(MODS)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(MODS, j))
        except Exception:
            continue
        found = {}
        for n in z.namelist():
            if not SPECIES.match(n):
                continue
            try:
                d = json.loads(z.read(n))
            except Exception:
                continue
            found[n] = d
            nm = norm(d.get("name"))
            if not nm:
                continue
            # NB: labels are compared with plain lowercase, NOT norm() - norm strips
            # punctuation, so `not_modeled` would become `notmodeled` and never match. That
            # bug made the tool report 0 unmodeled species out of 4,971.
            if LABEL in [str(x).strip().lower() for x in (d.get("labels") or [])]:
                unmodeled.add(nm)
            else:
                modeled.add(nm)
        if found:
            jars[j] = found
    # Evolution chains must be closed TRANSITIVELY. A first pass kept only what a modeled
    # species directly points at, which left `virilis` in but dropped its own target
    # `lupercalis`, and the same for directick/iotlander and seavior/salsei - six dangling
    # references. Keeping a species means keeping everything reachable from it.
    links = {}
    for j, found in jars.items():
        for n, d in found.items():
            k = norm(d.get("name"))
            if not k:
                continue
            out = set()
            for ev in (d.get("evolutions") or []):
                r = ev.get("result")
                if isinstance(r, str):
                    t = norm(r.split()[0] if " " in r else r)
                    # gravelmon's Evolotto evolves into "random", a keyword not a species
                    if t and t != "random":
                        out.add(t)
            pre = d.get("preEvolution")
            if isinstance(pre, str):
                t = norm(pre.split()[0] if " " in pre else pre)
                if t:
                    out.add(t)
            links[k] = out
    frontier = set(modeled)
    seen = set()
    while frontier:
        cur = frontier.pop()
        if cur in seen:
            continue
        seen.add(cur)
        for nxt in links.get(cur, ()): 
            needed.add(nxt)
            if nxt not in seen:
                frontier.add(nxt)
    return jars, modeled, unmodeled, needed


def main():
    if "--restore" in sys.argv:
        if not os.path.isdir(BACKUP):
            print("no backups at %s" % BACKUP)
            return 1
        n = 0
        for f in sorted(os.listdir(BACKUP)):
            if not f.endswith(".jar.orig"):
                continue
            dst = os.path.join(MODS, f[:-5])
            shutil.copy2(os.path.join(BACKUP, f), dst)
            print("   restored %s" % f[:-5])
            n += 1
        print("\n%d jar(s) restored" % n)
        return 0

    dry = "--dry" in sys.argv
    up = running()
    if up and not dry:
        print("REFUSING: %s is running - rewriting mod jars under a live game is unsafe."
              % ", ".join(up))
        return 1

    jars, modeled, unmodeled, needed = survey()
    keep_anyway = sorted(unmodeled & needed)
    drop = unmodeled - set(keep_anyway)

    print("species defined      : %d" % (len(modeled) + len(unmodeled)))
    print("modeled              : %d" % len(modeled))
    print("unmodeled            : %d" % len(unmodeled))
    print("unmodeled but KEPT   : %d  (a modeled species evolves to/from them)"
          % len(keep_anyway))
    for s in keep_anyway[:12]:
        print("      keep %s" % s)
    if len(keep_anyway) > 12:
        print("      ... and %d more" % (len(keep_anyway) - 12))
    print("to remove            : %d" % len(drop))

    plan = []
    for j, found in jars.items():
        z = zipfile.ZipFile(os.path.join(MODS, j))
        rm_species = [n for n, d in found.items() if norm(d.get("name")) in drop]
        # Judge spawn entries against the FINAL species set, not just this jar's removals: a
        # species defined in one jar can be spawned by a file in another, which left eight
        # species (cerebug, salsei, prodifry and friends) with live spawn entries and no
        # definition. Anything not surviving, or surviving only to complete an evolution
        # chain, gets no wild spawns.
        no_spawn = drop | set(keep_anyway)
        edit_spawns, rm_spawns = {}, []
        for n in z.namelist():
            if not SPAWNS.match(n):
                continue
            try:
                d = json.loads(z.read(n))
            except Exception:
                continue
            entries = d.get("spawns") or []
            kept = [e for e in entries
                    if norm(str(e.get("pokemon", "")).split()[0]
                            if " " in str(e.get("pokemon", "")) else e.get("pokemon"))
                    not in no_spawn]
            if len(kept) == len(entries):
                continue
            if kept:
                nd = dict(d)
                nd["spawns"] = kept
                edit_spawns[n] = nd
            else:
                rm_spawns.append(n)
        if rm_species or edit_spawns or rm_spawns:
            plan.append((j, rm_species, edit_spawns, rm_spawns))

    print("\n%-52s %8s %8s %8s" % ("jar", "species-", "spawnfix", "spawn-"))
    print("-" * 82)
    for j, rs, es, rsp in plan:
        print("%-52s %8d %8d %8d" % (j[:52], len(rs), len(es), len(rsp)))

    if dry:
        print("\ndry run - nothing written")
        return 0

    os.makedirs(BACKUP, exist_ok=True)
    for j, rs, es, rsp in plan:
        src = os.path.join(MODS, j)
        bak = os.path.join(BACKUP, j + ".orig")
        if not os.path.exists(bak):
            shutil.copy2(src, bak)
        drop_set = set(rs) | set(rsp)
        tmp = src + ".tmp"
        with zipfile.ZipFile(src) as zin, \
                zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename in drop_set:
                    continue
                if item.filename in es:
                    zout.writestr(item, json.dumps(es[item.filename], indent=2)
                                  .encode("utf-8"))
                    continue
                zout.writestr(item, zin.read(item.filename))
        # Windows sometimes refuses the rename: prismlauncher.exe holds transient handles on
        # mod jars for its mod list. Retry, then fall back to overwriting the bytes in place,
        # which needs no rename. The .tmp is always removed so mods/ is never left littered -
        # a stray .jar.tmp is harmless to the loader but confusing to read.
        done = False
        for attempt in range(5):
            try:
                os.replace(tmp, src)
                done = True
                break
            except PermissionError:
                time.sleep(2)
        if not done:
            io.open(src, "wb").write(io.open(tmp, "rb").read())
            os.remove(tmp)
        print("   rewrote %-50s (-%d species, -%d spawn files, %d edited)%s"
              % (j[:50], len(rs), len(rsp), len(es), "" if done else "  [in-place]"))

    print("\nbackups in %s   restore with --restore" % os.path.relpath(BACKUP, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
