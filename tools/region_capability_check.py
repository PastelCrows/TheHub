# -*- coding: utf-8 -*-
"""Do the four region-identity capabilities actually exist? Checked across the whole instance.

WHY. The eleven region specs (`reference/region-00-index.md`) each depend on Cobblemon being able
to do something, and four of those were written down as unverified. One of them decides whether a
whole region is worth building:

  1. **Regional forms** - Alolan and Hisuian variants as distinct, SPAWNABLE, MODELLED forms.
     Hisui's entire identity is Hisuian variants on Sinnoh's terrain; without models it is
     indistinguishable from Sinnoh. Alola is merely degraded.
  2. **Paradox Pokemon** - Area Zero's exclusive spawn list needs them.
  3. **Weather-driven spawns** - Galar's Wild Area changes encounters with the sky.
  4. **Size modifier** - Hisui's alpha Pokemon are oversized specimens.

THE AUTHORITY PROBLEM. A species JSON existing proves nothing. Base Cobblemon 1.8.4 ships
**1,025 species files** - the entire national dex - including every paradox Pokemon, and most of
them have no model at all. `greattusk` has a cry, a dex entry and a species file, and **no
geometry**. That is exactly the trap item 69 already paid for: 70% of spawnable species had no 3D
model, and the roster was stripped to the modelled ones.

So the test is **model evidence, not declaration**, and it runs across EVERY jar in the instance -
not just base Cobblemon - because addons are the whole reason this might come out differently.
Cobblemon's own asset layout is the authority:

    assets/cobblemon/bedrock/pokemon/models/<NNNN_name>/*.geo.json     geometry
    assets/cobblemon/bedrock/pokemon/posers/<NNNN_name>/*.json         animation binding
    assets/cobblemon/bedrock/pokemon/resolvers/<NNNN_name>/*.json      which model for which aspect

**Resolvers are the key for forms.** A regional form is not a separate species file - it is an
`aspect` on the base species, and the resolver says which geometry that aspect maps to. So the
question "does Hisuian Growlithe have a model" is really "does any resolver for growlithe name a
hisui aspect". A `forms` entry with no matching resolver is a declaration with nothing behind it.

    python region_capability_check.py
    python region_capability_check.py --instance "The Hub"
    python region_capability_check.py --verbose
"""
import collections
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))

SPECIES = re.compile(r"^data/cobblemon/species/(?:[^/]+/)*([^/]+)\.json$")
MODEL = re.compile(r"^assets/cobblemon/bedrock/pokemon/models/([^/]+)/(.+)\.geo\.json$")
POSER = re.compile(r"^assets/cobblemon/bedrock/pokemon/posers/([^/]+)/(.+)\.json$")
RESOLVER = re.compile(r"^assets/cobblemon/bedrock/pokemon/resolvers/([^/]+)/(.+)\.json$")

# Paradox Pokemon by national dex number - names in files have no underscores, which is why a
# filename guess found zero on the first pass. Dex number is the stable key.
PARADOX = {
    984: "Great Tusk", 985: "Scream Tail", 986: "Brute Bonnet", 987: "Flutter Mane",
    988: "Slither Wing", 989: "Sandy Shocks", 990: "Iron Treads", 991: "Iron Bundle",
    992: "Iron Hands", 993: "Iron Jugulis", 994: "Iron Moth", 995: "Iron Thorns",
    1005: "Roaring Moon", 1006: "Iron Valiant", 1009: "Walking Wake", 1010: "Iron Leaves",
    1020: "Gouging Fire", 1021: "Raging Bolt", 1022: "Iron Boulder", 1023: "Iron Crown",
}

REGIONAL_ASPECTS = ["alolan", "alola", "hisuian", "hisui", "galarian", "galar",
                    "paldean", "paldea"]


def scan(inst):
    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    if not os.path.isdir(mods):
        return None
    out = {
        "species": {},          # name -> {dex, forms, jar}
        "model_dirs": set(),     # NNNN_name dirs that have geometry
        "resolver_text": collections.defaultdict(list),  # dir -> [raw resolver json text]
        "jars": 0,
        "mod_ids": set(),
    }
    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar"):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, j))
        except Exception:
            continue
        out["jars"] += 1
        for n in z.namelist():
            m = SPECIES.match(n)
            if m:
                try:
                    d = json.loads(z.read(n).decode("utf-8", "replace"))
                except Exception:
                    continue
                nm = (d.get("name") or m.group(1)).lower()
                out["species"][nm] = {
                    "dex": d.get("nationalPokedexNumber"),
                    "forms": [f.get("name") for f in (d.get("forms") or []) if f.get("name")],
                    "jar": j,
                }
                continue
            m = MODEL.match(n)
            if m:
                out["model_dirs"].add(m.group(1).lower())
                continue
            m = RESOLVER.match(n)
            if m:
                try:
                    out["resolver_text"][m.group(1).lower()].append(
                        z.read(n).decode("utf-8", "replace").lower())
                except Exception:
                    pass
    return out


def has_model(name, dex, model_dirs):
    """Cobblemon names model dirs `NNNN_name`; match on either half to stay robust."""
    nm = name.lower().replace(" ", "").replace("-", "")
    for d in model_dirs:
        if d.endswith("_" + nm) or d == nm:
            return True
    if dex:
        pre = "%04d_" % dex
        for d in model_dirs:
            if d.startswith(pre):
                return True
    return False


def resolver_mentions(name, dex, resolvers, needles):
    """Does any resolver for this species name one of these aspects?"""
    nm = name.lower().replace(" ", "").replace("-", "")
    keys = [d for d in resolvers
            if d.endswith("_" + nm) or d == nm
            or (dex and d.startswith("%04d_" % dex))]
    hits = set()
    for k in keys:
        for txt in resolvers[k]:
            for nd in needles:
                if nd in txt:
                    hits.add(nd)
    return hits


def main():
    inst = "Cobblemon NeoForge"
    if "--instance" in sys.argv:
        inst = sys.argv[sys.argv.index("--instance") + 1]
    verbose = "--verbose" in sys.argv

    d = scan(inst)
    if d is None:
        print("no mods dir for %r" % inst)
        return 1

    print("instance: %s   %d jars   %d species files   %d model dirs\n"
          % (inst, d["jars"], len(d["species"]), len(d["model_dirs"])))

    # ---- 1. regional forms -------------------------------------------------
    print("=" * 74)
    print("1. REGIONAL FORMS  (gates Hisui entirely; degrades Alola)")
    print("=" * 74)
    declared = {}
    for nm, s in d["species"].items():
        for f in s["forms"]:
            fl = f.lower()
            if any(a in fl for a in ("alola", "hisui", "galar", "paldea")):
                declared.setdefault(fl.replace("n", "") if False else fl, []).append(nm)
    tally = collections.Counter()
    for nm, s in d["species"].items():
        for f in s["forms"]:
            fl = f.lower()
            for key in ("alola", "hisui", "galar", "paldea"):
                if key in fl:
                    tally[key] += 1
    print("species DECLARING a regional form:")
    for k in ("alola", "hisui", "galar", "paldea"):
        print("    %-8s %d" % (k, tally[k]))

    # now the real test: does a resolver bind that aspect to geometry?
    modelled = collections.Counter()
    examples = collections.defaultdict(list)
    for nm, s in d["species"].items():
        for f in s["forms"]:
            fl = f.lower()
            for key in ("alola", "hisui", "galar", "paldea"):
                if key not in fl:
                    continue
                hits = resolver_mentions(nm, s["dex"], d["resolver_text"], [key])
                if hits:
                    modelled[key] += 1
                    if len(examples[key]) < 6:
                        examples[key].append(nm)
    print("\nof those, how many have a RESOLVER binding that aspect to a model:")
    for k in ("alola", "hisui", "galar", "paldea"):
        tot = tally[k]
        got = modelled[k]
        pct = (100.0 * got / tot) if tot else 0.0
        flag = "OK" if pct > 50 else ("PARTIAL" if got else "NONE")
        print("    %-8s %3d of %3d  (%5.1f%%)  %-7s  %s"
              % (k, got, tot, pct, flag, ", ".join(examples[k][:4])))

    # ---- 2. paradox --------------------------------------------------------
    print("\n" + "=" * 74)
    print("2. PARADOX POKEMON  (Area Zero's exclusive spawn list)")
    print("=" * 74)
    present = modelled_par = 0
    missing = []
    for dex, nm in sorted(PARADOX.items()):
        key = nm.lower().replace(" ", "")
        sp = d["species"].get(nm.lower()) or d["species"].get(key)
        if sp is None:
            continue
        present += 1
        if has_model(nm, dex, d["model_dirs"]):
            modelled_par += 1
        else:
            missing.append("%d %s" % (dex, nm))
    print("species files present : %d of %d" % (present, len(PARADOX)))
    print("with geometry         : %d of %d" % (modelled_par, len(PARADOX)))
    if missing and verbose:
        print("  unmodelled:")
        for m in missing:
            print("      %s" % m)
    elif missing:
        print("  unmodelled (%d): %s%s"
              % (len(missing), ", ".join(missing[:6]),
                 " ..." if len(missing) > 6 else ""))

    # ---- 3 & 4. mod-provided capabilities ---------------------------------
    print("\n" + "=" * 74)
    print("3. & 4. MOD-PROVIDED CAPABILITIES")
    print("=" * 74)
    mods = os.path.join(PRISM, inst, "minecraft", "mods")
    jars = [j for j in sorted(os.listdir(mods)) if j.endswith(".jar")]
    # Match the mod NAME only. The first pass searched the whole filename for "alpha" and
    # "scal", and so reported DetailArmorBar-5.3.3-alpha.1, cobbleloots-...-alpha.2, gravelmon
    # -Alpha.8 and ScalableLux (a lighting mod) as providers - eight false hits out of nine.
    # `-alpha.N`, `-beta`, `-rc` are RELEASE CHANNELS, not features. Sixth checker in this
    # project whose first pass was a draft; the pattern is always "matched too much".
    VERSION_NOISE = re.compile(r"[-_.+](alpha|beta|rc|snapshot|pre)[-_.0-9]*", re.I)

    def name_only(j):
        """Filename with the version tail and release-channel words stripped."""
        base = VERSION_NOISE.sub("", j[:-4])
        return re.split(r"[-_+][0-9]", base)[0]

    for label, pat, need_cobblemon in [
            ("size variation / scaling", r"sizevariation|sizevar", False),
            ("alphas (oversized spawns)", r"alphas", True),
            ("weather / seasons in world", r"weather|climate|season", False)]:
        hit = []
        for j in jars:
            nm = name_only(j)
            if not re.search(pat, nm, re.I):
                continue
            if need_cobblemon and "cobblemon" not in nm.lower():
                continue
            hit.append(j)
        print("  %-28s %s" % (label, ", ".join(hit) if hit else "nothing matching"))

    print("\nName matches on jar filenames with version tails stripped - a hint, not a verdict.")
    print("A mod called 'alphas' still has to be read to know what it actually spawns. But a")
    print("match means the capability probably does not need building from scratch.")
    print("\nThe weather row finds Minecraft weather/season mods, NOT Cobblemon spawn conditions -")
    print("a different thing. It is here only to show what weather state the world already")
    print("tracks, which is what a weather-conditioned spawn would have to read.")
    print("\nWeather spawn conditions live in Cobblemon's own SpawningCondition, not a mod:")
    print("`canSeeSky` and `minSkyLight` are established; rain/snow/thunder needs a decompile")
    print("of the condition class to confirm, which this static pass cannot do.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
