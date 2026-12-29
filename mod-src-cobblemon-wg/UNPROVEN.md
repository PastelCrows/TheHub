# hubworldgenfix — built, NOT installed

This mod compiles and verifies, and it is deliberately **not** in the instance.

**The reason changed on 2026-11-07.** It used to be "the bug does not reproduce". It is now
"the bug reproduces and this mod does not fix it", which is a stronger reason to keep it out.

## What it does

Replaces jigsaw `pool` identifiers that are not valid resource locations with `minecraft:empty`,
at HEAD of `StructureTemplate.load`. Port of the generic half of Kewz's `kewz-worldgen-compat`.

## What is established

Scanning all **1,928 structure `.nbt` files across 303 jars**, four carry the pool literally
`"minecraft:"` — a namespace with an empty path, which `ResourceLocation.tryParse` rejects:

```
legendarymonuments:traditional_village/pagoda/burned_tower_2.nbt
legendarymonuments:traditional_village/pagoda/burned_tower_3.nbt
legendarymonuments:traditional_village/pagoda/burned_tower_4.nbt
legendarymonuments:turnback_cave/connectors/connector.nbt
```

His other remap, `bca:feature/berries` → `bca:general/berries`, is **not** implemented: the BCA
mod is not in this pack, and a remap for a mod nobody runs is dead code pretending to be a fix.

## Inert on template load — still true

```
/place template legendarymonuments:traditional_village/pagoda/burned_tower_4
   -> Loaded template "...burned_tower_4" at 0, -60, 0      (no error)
```

`StructureTemplate.load` keeps block-entity NBT as an opaque `CompoundTag`; the `pool` string is
only parsed into a `ResourceLocation` later, during jigsaw assembly.

## But the malformation DOES fire during ASSEMBLY — tested 2026-11-07

The earlier note said the assembly path could not be reached because console stdin was
unreliable. Two things were wrong with that:

1. **`--via-datapack` already solves delivery.** It runs commands from a load function, the same
   mechanism the Coliseum test uses. Verified — `say` markers appear in order in the log.
2. **The real blocker was unloaded chunks.** `/place` silently does nothing when the target chunk
   is not loaded, and a headless server with no players keeps only spawn chunks. Placing at
   700,700 wrote no region file at all. `forceload add 688 688 720 720` first makes it work:
   `r.1.1.mca` then appears at **2.99 MB**, the largest region in the world.

A third limitation worth recording: **Minecraft suppresses command feedback inside functions**
regardless of `sendCommandFeedback`, so `/place` output never reaches the log. `say` markers and
the resulting region files are the observable evidence, not command output.

With the `worldgen-jigsaw` profile placing `traditional_village/dojo`,
`traditional_village/pagoda` and `turnback_cave` at forceloaded coordinates:

```
[lithostitched]: Couldn't find template pool reference: minecraft: (Jigsaw block location: 704, -10, 718)
```

**46 of these in one run**, every one the bare `minecraft:` malformation. So it IS reached, and
the four files are not inert after all — on the assembly path they fail to attach their jigsaw
pieces, so the pagoda's burned towers and turnback_cave's connectors silently do not generate.
WARN level, structure still builds, content quietly missing.

## And the mod does not fix it

Installed into the test server and re-run. The first result looked like a win: 46 down to 32.

**It was noise.** Jigsaw assembly is random, so the same configuration was run repeatedly:

| run | mod | warnings |
|---|---|---|
| 1 | absent | 46 |
| 2 | present | 32 |
| 3 | present | **58** |
| 4 | present | 39 |

A run *with* the mod produced **more** warnings than the run without it. The counts are
run-to-run variance; the mod makes no measurable difference.

It targets the wrong seam. The warning comes from **lithostitched**, the jigsaw library, which
evidently resolves a jigsaw block's `pool` from the placed block entity rather than from the
template at `StructureTemplate.load` time — so repairing the string as the template loads never
reaches the value lithostitched actually reads.

## Verdict

**Still not installed, and now for a better reason.** The defect is real and reproducible; this
mod is simply not a fix for it. Installing a mixin on vanilla's structure loader that
demonstrably changes nothing is the liability this file warned about from the start — the TM
filter was installed precisely because its effect WAS demonstrated (17 of 704, matching the
static prediction exactly).

## If this is ever picked up again

The target is wrong, not the idea. The right seam is wherever lithostitched reads the jigsaw
block's `pool` — look for its template-pool resolution rather than vanilla's
`StructureTemplate.load`. The `worldgen-jigsaw` profile in `tools/test_server.py` reproduces the
46 warnings on demand, so a candidate fix can be measured the same way. **Run it at least three
times per configuration**: a single before/after comparison on a random process is exactly how
the 32 nearly got written down as a success.
