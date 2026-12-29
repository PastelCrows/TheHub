# hublure — the Lure Beacon

**Built and installed. Not yet verified in game** — nothing about spawn density can be proven
without a launch.

Item 68. The request, verbatim:

> we've got the mega torch mod I think from kewzs pack... why don't we just make our own custom
> version of one of them that heavily increases spawns in a specific area, give it a custom
> crafting recipe, boom, throw one of those in the area we build the farm, anywhere, and it bumps
> the spawn rates

## What it is

One block, `hublure:lure_beacon`. Place it in a farm; Cobblemon spawn density inside its area goes
up permanently. Craftable. Nothing else.

```
G A G      G = any gold ingot      (c:ingots/gold)
B L B      A = any amethyst        (c:gems/amethyst)
G A G      B = cobblemon:poke_bait
           L = cobblemon:lure_ball
```

| | value | a Poke Snack | the world |
|---|---|---|---|
| horizontal radius | **12** | 8 | — |
| vertical radius | **8** | 8 | — |
| Pokémon per chunk | **8.0** | 2.0 (config) | 1.0 |
| expires? | **no** | yes, after N spawns | — |
| spawn attempt every | **40 ticks** (2s) | random ticks | — |
| needs a player within | **64 blocks** | a player to eat it | — |

## Why it isn't reverse engineering

Cobblemon already ships this block — it is the Poke Snack. Reading `PokeSnackBlockEntity` gave the
design, and gave a public factory that does the hard part. The whole spawn is four lines:

```java
PokeSnackSpawnerFactory.Context ctx = new PokeSnackSpawnerFactory.Context(
        level, pos, HORIZONTAL_RADIUS, VERTICAL_RADIUS, MAX_POKEMON_PER_CHUNK, name, baitEffects);
FixedAreaSpawner spawner = PokeSnackSpawnerFactory.INSTANCE.create(ctx);
spawner.run(new SpawnCause(spawner, player), 1);
```

That is the exact sequence `PokeSnackBlockEntity.attemptSpawn` uses, **read out of its bytecode**
rather than guessed.

**Going through Cobblemon's own factory is the important decision.** It means a lured spawn
inherits the real spawn pool, bucket weights and influence builders — so it still obeys every
biome, light, weather and structure condition the normal pipeline does. The block raises *density*
and nothing else. Dense, not lawless.

## Why not the config edit

The obvious route is raising global `pokemonPerChunk` from 1.0. Rejected deliberately: it
multiplies wild spawns across the **entire world** to fix one 20-block square. A lure gives the
farm its density and leaves everywhere else alone.

## API verified before writing anything

Kotlin API drift has already cost this project five crashes, so every call was checked in bytecode
first:

* `FixedAreaSpawner` has a **real 8-arg JVM constructor**, not only the synthetic
  default-argument one — so javac can reach it. (We use the factory anyway.)
* `FixedAreaSpawner.run(SpawnCause, Integer)` is `getZoneInput` + `runForArea` in one call.
* `SpawnCause`'s 2-arg constructor `checkNotNullParameter`s **only** `spawner` — the entity is
  genuinely nullable, so a lure *could* fire with no player at all. We require one anyway, for
  performance and level scaling.
* 1.21.1 datapack folders are singular: `data/<ns>/recipe/`, `data/<ns>/loot_table/blocks/`.
  Confirmed against Cobblemon's own files, not recalled.
* 1.21.1 recipe results use `"result": {"id": ...}`, not `{"item": ...}`. Confirmed against
  `data/cobblemon/recipe/ability_shield.json`.

## Why there is no BlockEntity

The first draft had one, for a deterministic ticker. **It could not be registered.**
`BlockEntityType.Builder.of` takes a `BlockEntityType.BlockEntitySupplier`, and in the 1.21.1 srg
jar that nested interface is **package-private** — so no lambda outside
`net.minecraft.world.level.block.entity` can be passed to it. The build failed with
`BlockEntitySupplier has private access in BlockEntityType`.

Found by the compiler, which is the cheap way to find it.

**Scheduled ticks turned out to be better anyway, not a workaround:**

* **Deterministic.** `level.scheduleTick(pos, this, 40)` fires after exactly 40 ticks.
  `randomTick` — what the Poke Snack uses — fires on a per-section lottery governed by the
  `randomTickSpeed` gamerule, so a Snack-style farm's throughput silently depends on a setting
  unrelated to this mod.
* **Persisted.** Scheduled ticks live in the chunk's tick list and are restored on load, so a lure
  survives a restart with no NBT of our own.
* **No state to save.** A lure has nothing to remember.

The cost: the spawner object is rebuilt each attempt rather than cached. At one attempt every two
seconds per block that is cheaper than a ticking BlockEntity would have been.

## Two deliberate safety choices

**The tick re-arms first, unconditionally.** `scheduleTick` is the first statement in `tick`, before
any early return or possible throw. If it were at the tail, a transient failure would silently stop
the block **forever** — and a farm that quietly dies is the worst failure mode this could have.

**Spawn failures are caught and logged once.** The factory reaches third-party influence code
through its `influenceBuilders` list. This mod has no business crashing a world because some other
mod's influence threw, and a throw every two seconds per lure would fill the log faster than
anything else in the pack.

## Tuning

The three numbers are compiled in, not config-driven — a NeoForge `ModConfigSpec` is more API
surface to get wrong, and this mod's value is that it compiles and works. Edit the constants at the
top of `HubLure.java` and re-run:

```
python tools/build_mod.py hublure
```

**`MAX_POKEMON_PER_CHUNK` is a density cap, not a rate.**
`Spawner.calculateSpawnActionsForArea` counts entities already nearby and declines to exceed the
cap. So raising it does not spawn faster forever — it raises the ceiling of how many may stand
around at once. 8.0 over a 25×25 footprint is ~2.4 chunks, so on the order of twenty Pokémon
resident in the farm.

If a farm feels starved, raise that first. If the server starts to hurt, lower it first.

## Textures

Generated by `tools/build_lure_textures.py` — deep purple body with warm gold inlay, and a gold
aperture on the top face, since that is the face you see when it is sitting on the floor of a farm.
Re-run that script and rebuild to change the look.

## What still needs a launch

* Does it spawn at all
* Rate and density — needs measuring in one place over time, which is also what item 68's farm
  work needs generally
* Whether the recipe shows in JEI/EMI/REI
* Whether the block and item models render (textures are generated, never seen)
* Whether `requiresCorrectToolForDrops` + the loot table actually return the block

The smoke-test entry is §7f of `SMOKE-TEST.md`.
