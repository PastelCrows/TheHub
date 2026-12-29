# Backlog

Everything outstanding across all instances, with status. Updated 2026-11-05 after the
full-instance test pass.

Status key: **DONE** verified · **FIXED** changed but not yet played · **OPEN** not started ·
**DIAG** cause known, fix not written · **BIG** project-sized

**Standing rule:** any task given and not finished in the same response is written here
immediately. The user drafts tasks elsewhere and deletes them the moment they are sent, so this
file is the only copy. Nothing is "remembered for later" outside it.

---

## P0 — stopped you playing

| # | Item | Status | Notes |
|---|---|---|---|
| 1 | Cobblemon hangs forever on world creation, endless log, eats disk | **FIXED** | EMI NPE-loop. `VanillaPlugin.addRecipeSafe` → `ClientLevel.registryAccess()` before the level exists; Reliable EMI's retry wrapper made one NPE into 6,218. EMI + 5 addons + remi removed; JEI stays. **My fault** — I added EMI alongside JEI and claimed they coexist without testing. |
| 2 | The Hub crashes on world creation | **DONE** | `IllegalStateException: Chunky is not loaded`. Chunky registers its provider in `onServerStarting`, which NeoForge fires AFTER `loadLevel()` — but `loadLevel()` generates the start region, so DH's chunk-load handler calls `ChunkyProvider.get()` first. DH's guard sets `listenerBound = true` *before* the attempt, so it also never retried. **First attempt removed Chunky, which deleted the feature we chose it for — reversed.** Now fixed properly with `hubchunkyfix`: cancels the bind attempt while Chunky is unregistered, so DH retries on the next chunk. Verified A/B on the headless server — control crashes 4×, with the fix `Done (3.570s)!`, 0 occurrences, world created, and DH still logs `Registered mod compatibility accessor for: [chunky]`. |
| 3 | Standalone Horror crashes on launch | **FIXED** | `cave_dweller-1.4-rc2` hard-references `me.fzzyhmstrs.fzzy_config` **46 times** while declaring only neoforge + minecraft. Mod construction failed → Sodium bailed → resource reload failed → recovery screen → `utilitarian` read its config before load → crash. Installed fzzy-config 0.7.7. **Same undeclared-dependency class as Beachparty→Curios.** Verified: reaches the title screen, 0 crash reports. |

**Launcher gotcha found while verifying #3:** a stale `prismlauncher.exe` silently refuses
`--launch` — no log, no `javaw`, which reads exactly like a crash. Kill it and relaunch before
concluding anything from a silent launch.

**The process failure behind #1 and #2:** I verified mods reached the *title screen* and reported
them working. Neither bug is visible there. World creation is a different code path. The smoke
test below now has a world-creation gate for every instance.

---

## P1 — wrong content / wrong world

| # | Item | Status | Notes |
|---|---|---|---|
| 4 | Starting chests give 1 of everything (Caveblock, One Chunk, Skyblock, Oceanblock) | **FIXED** | 1.20.5 renamed item NBT `Count` (byte) → `count` (int); old key silently defaults to 1. **70 stacks across 16 files** — including 8 copies inside The Hub that a narrower scan had missed. Caveblock now gets 4 logs / 2 ice as authored. |
| 5 | Caveblock: no ores spawning anywhere | **ANSWERED + FIXED** | **Ores are by design** — the overworld is void and ores come from Ex Deorum sieving, same as Skyblock. Verified: Ex Deorum 3.12, 846 sieve recipes, a `recipe/ores` set, and PocketQuests' Ex Deorum gate is Hub-only so nothing is denied in the standalone. BALANCE.md already said Caveblock owns Ex Deorum legitimately. **But a real bug sat behind it:** the gate chain is sapling → tree → leaves → crook → silkworm → infested_leaves → crook → string → string_mesh → sieve, there are ZERO meshless sieve recipes, and the template was a 15×7×15 hollow shell (755 air / 152 stone) with only 44 of 225 columns having 6 clear — too tight for the oak that gates everything. Rebuilt as a 19³ solid-stone cube with a 9³ chamber (8 clear above the floor) and a dirt patch, chest carried over verbatim. Now matches README's "carved pocket in solid rock", and mining outward yields stone (itself siftable via hammer → gravel → sand) instead of void. |
| 6 | Lost Cities standalone "still isn't cities" | **FIXED** | Its `config/lostcities/common.toml` mapped profiles only to `lostcities:lostcity` and `lostworlds:abyss` — never to the overworld, which IS the pocket in the standalone. The played world confirms it: `level.dat` says overworld generator `minecraft:noise`, preset `minecraft:overworld` (plain vanilla). Added `minecraft:overworld=default`. **Needs a NEW world** — worldgen profiles do not retrofit. |
| 7 | Netherbound: void start on top of a tree | **FIXED (not a worldgen bug)** | The preset is correct — verified on a clean server, which generated `overworld type=minecraft:the_nether, settings=minecraft:nether`. The played world says why: `level.dat` overworld generator = **`exdeorum:void`**. It was created with Ex Deorum's **Void world type** instead of Default. Ex Deorum adds `exdeorum:void_world` to the `#minecraft:normal` tag that fills the world-type cycle button, so every pack carrying it offers a one-click way to generate the wrong world. Removed from the menu in all 6 affected instances via a `remove` tag override. **Needs a new world, created on Default.** |
| 8 | Oceanblock standalone: regular survival spawn | **FIXED** | `dimensions.json5` had `isCustom: false` on all three dimensions, so SkyblockBuilder never took over and the world generated vanilla — confirmed by `level.dat` (`minecraft:noise`, overworld preset). Every other SkyblockBuilder config was byte-identical to Skyblock, which works; only this differed. Flipped all 3 to `true`. The atoll is self-contained (228 blocks of sand/grass/tree/chest, no water needed) so it works in void. **Needs a new world.** |
| 9 | Phantom advancements on first block placed — **every instance except The Hub** | **FIXED** | Your bet was right. `fix_advancements.py` had the Hub's path hardcoded; it now walks every instance. **16 override files across 8 instances** (Caveblock, Creative Forge, Netherbound, Oceanblock, One Block, One Chunk, Skyblock, The Hub). The 7 instances without Cyclic came back genuinely clean. |
| 10 | Gauntlet has no coliseum | **DONE — verified headless** | **Cause: the builder had the Hub's path hardcoded**, so it could only ever produce `hub:coliseum` for the Hub's gauntlet POCKET dimension. The standalone had neither the structure nor anything to place it. `build_coliseum.py` now takes `--instance`/`--ns`; `gauntlet:coliseum` is built into the standalone and `kubejs/server_scripts/coliseum.js` places it. Placement proven on a fresh world (`test_server.py --profile gauntlet-coliseum`). |

---

## P2 — parity between instances

| # | Item | Status | Notes |
|---|---|---|---|
| 11 | No standalone has the Hub's shaders or texture packs | **PART DONE** | Worldgen parity is item 34 (done). Visual parity: Horror's own pack is now enabled, Cobblemon's whole 3.5 GB pack layer is in (item 35). Remaining: Faithful 64x for the nine 1.21.1 standalones, and the shaders decision. See below. |
| 12 | Custom instance icons for **every** instance | **DONE** | Reference style supplied: Kewz's Cobblemon icon — a rounded **hexagon** with a thick near-black outline, flat **isometric** blocks inside, a tight two-colour palette with lit/mid/shadow faces, and a small hexagon at the centre. Wanted for all instances, **including new designs for The Hub and our Cobblemon** (current ones replaced). Built `tools/build_instance_icons.py` — generated, not hand-drawn, so the set cannot drift and a new instance gets a matching icon for free. Kewz's instance keeps his own icon since it IS the reference. All 16 subjects now drawn and picked — see the table below. Installed 2026-11-06: 16 PNGs in `icons/`, `iconKey` set on all 16 instances, Kewz's left on `KCobblemon`. **Superseded in direction by item 33** — kept as the fallback set while the pixel-art version is tried. |
| 13 | Vanilla-style main menu with a rotating still of the hub | **OPEN** | FancyMenu layouts already authored; this is a different, simpler direction than the current gothic hall. |
| 14 | Knock-off HermitCraft: Faithful64 layered on top + shaders | **DONE** | Faithful 64x Release 15 (min_format 79, max 100) covers 26.3, whose resource format is 97 - read from the 26.3 client's own version.json. Layered UNDER VanillaTweaks so the HermitCraft pack still wins. Shaders: `enableShaders` was already true but `shaderPack=` was EMPTY, i.e. on with nothing selected; now BSL, matching the Hub. |
| 15 | Creative Maximum: confirm all content actually loads | **STRUCTURALLY CLEAN** | 91 jars, 239 mods (146 nested), 0 duplicate ids, 0 missing depends, 0 missing language adapters. Whether the creative inventory actually contains what it should still needs a launch - validation cannot answer that. |

---

## P3 — Cobblemon parity (ongoing)

| # | Item | Status | Notes |
|---|---|---|---|
| 16 | His 27 datapacks | **DONE** | 1,533 files ported. |
| 17 | His 8 no-compile recompiles | **DONE** | 4 as a datapack, 4 as repackaged `mod-ports/` jars. |
| 18 | 20 mods he runs that the hash-based gap measurement was blind to | **DONE** | Found by comparing modIds instead of hashes. |
| 19 | `hubtmfilter` (his `kewz-tm-filter`) | **DONE** | Verified end-to-end on the headless server: removed 17 of 704, exactly the static prediction. |
| 20 | `hubworldgenfix` (his `kewz-worldgen-compat`) | **SHELVED** | Built, not installed. The malformation is real in 4 files but inert through template load *and* full jigsaw assembly. See `mod-src-cobblemon-wg/UNPROVEN.md`. |
| 21 | `kewz-client-perf` — mixin 1 of 6: `NonNullList.clear()` | **DONE** | The headline fix. Vanilla is genuinely O(n²): `clear()` with a null default calls `AbstractList.clear()` → `removeRange` → one-at-a-time removal, each shifting the backing ArrayList. **Measured: 56× at n=1,000, 235× at 50,000, 725× at 100,000.** Shipped as `hubclientperf`, installed in all 13 NeoForge instances. Both of his guards kept (`defaultValue == null`, exact-class check) and why they matter is written into the source. |
| 21a | `kewz-client-perf` mixins 2–3: Cobblemon texture-exists cache | **DONE** | `ClientDistributionUtilsKt.exists(ResourceLocation)` at HEAD+RETURN with a cache, plus `ReloadableResourceManager.createReload` at RETURN to invalidate it. Cobblemon-specific; needs its own optional mixin config. |
| 21b | `kewz-client-perf` mixins 4–5: ETF NBT tick cache | **DONE** | `EtfNbtTickCacheMixin` + `MinecraftTickMixin`, in his optional `etf` config. ETF is installed here. |
| 21c | `kewz-client-perf` mixin 6: Xaero VRAM query | **DONE** | `XaeroVramQueryMixin`, his optional `xaero` config. Xaero's is installed here. |
| 21d | Verify the perf win in game | **OPEN** | All 6 mixins confirmed APPLYING on the client (named in debug.log, 0 failures, 0 crash reports) — but applying is not the same as faster. Still needs a felt before/after on opening the creative inventory. |
| 22 | Remaining 13 of his originals | **OPEN - rescoped, see item 41** | 1 he hasn't finished himself (`native-tm-teaching`, "Runtime validation pending"). **Correction (item 64): "Subtle Effects absent" was wrong** - `subtle_effects` registers 29 sound events on his SERVER, it is simply absent from his client, which is all that had been measured. Atmospherics still looks moot. |
| 23 | His 33 code recompiles | **6 of 13 mods ported, see items 44-49** | The real figure is not 33 or 49: it is the jars whose BASE MOD we actually run. |

---

## P4 — the region project

| # | Item | Status | Notes |
|---|---|---|---|
| 24 | 11 regions, each **exact** to its game counterpart, scaled up huge for Minecraft | **BIG** | Confirmed shape: normal worldgen fills the blank space between regions; ocean separates each region into its own continent. To be built with a **Minecraft world-map design application**, not hand-placed. Needs: pick the tool, establish a scale factor, source canon region maps, decide how authored terrain and generated terrain meet at the coastlines. |
| 25 | Region-locked spawns | **OPEN** | Generated, not authored — `gen1` label is exactly 151 = Kanto. Cheapest real step and already specified. |
| 26 | Region hub with 11 overworld teleports | **OPEN** | Same-world teleports, not portals — continents stay reachable by boat/flight. |
| 27 | Mystery Dungeon as a pocket *inside* the Pokémon pocket | **OPEN** | The only piece needing real dimension machinery. |
| 28 | Gyms / Elite Four / champions / legendary quests | **BIG** | RCT + Rad Gyms + Cobblemon Quests are installed. |

**Established about his world — CORRECTED, see items 56 and 58.** The earlier claim that he has
"no custom biome set (zero custom biome definitions)" was **wrong**, and wrong in an instructive
way: it measured his CLIENT instance, where biomes defined by server-side datapacks cannot appear
as files. A live registry dump shows his server carries **214 biomes** — Terralith 95,
Cliffbranch 32, bloomingnature 16, lumymon 2, plus vanilla's 65 and four single-biome mods. The
two tag bugfixes were all that was visible, not all that exists.

What remains true: his saves folder IS empty, the 11-region map is server-side on
`kewz.modded.fun`, and the world is ours to design — which he has confirmed is the plan, with
migration to his later. Terralith and Cliffbranch are now installed here (item 60), so the biome
palette the regions would be drawn from matches his.

---

## Tooling built along the way

| Tool | What it does |
|---|---|
| `tools/test_server.py` | Headless NeoForge server: generates worlds, resolves missing deps from the loader's own error messages, runs commands via a `minecraft:load` datapack function. **This is how world-load behaviour gets tested without a GUI.** |
| `tools/fix_stack_counts.py` | Finds and fixes pre-1.20.5 `Count` keys in any structure NBT, instance-wide. |
| `tools/build_mod.py` | Profiles: `pocketquests`, `hubtmfilter`, `hubworldgenfix`. Classpath resolved from Prism's meta cache, never globbed. |
| `tools/validate_instance.py` | Dependency/conflict validation. Keeps the highest provided version; strips embedded game versions when comparing. |
| `tools/cobblemon_gap.py` | Gap vs his pack, with per-version verification and Connector-requiring builds counted as unavailable. |
| `tools/repack_kewz_mods.py` | Replays his data/asset edits onto our NeoForge jars (removals a datapack cannot express). |
| `tools/test_server.py --profile` | Named profiles (`tm`, `chunky`, `chunky-control`) each with their own source instance, seed set and world — so a fix can be proven by running the pair with and without it. |
| `tools/find_undeclared_deps.py` | Catches the bug class that has now broken two instances: a mod that USES a library it never DECLARES. Parses class constant pools, so it sees what a mod actually calls rather than what it claims. Validated against the real case — it flags cave_dweller→fzzy_config (46 refs, 0 declarations). |

## Standing lesson

Validation proves a dependency graph closes. The title screen proves mods construct. **Neither
proves a world loads.** Both P0 bugs lived in the gap between those, and both were mine.

---

## Discovered mid-work (logged per the standing rule)

| # | Item | Status | Notes |
|---|---|---|---|
| 31 | `minecraft/datapacks/` dead duplicates | **FIXED - and the diagnosis was partly wrong** | The old note said "no instance has the globalpacks mod". **Two do**, and deleting on that basis would have destroyed live content. Details below. |
| 32 | Three fixed worldgen items all need NEW worlds | **NOT AN ITEM — closed** | Lost Cities, Netherbound and Oceanblock are config/worldgen fixes; existing worlds keep their old generator because `level.dat` records it at creation. This sat OPEN on an assumption that was never true: **every save in this fleet is disposable.** All 20 of them are called `New World`, `New World (1)`, `test`, or a throwaway like `POKE-BIOME_TESTER`, across 15 instances under constant construction. Nothing needs retrofitting; the next world created picks the fixes up. See the note under "Worlds are disposable" below. |

| 33 | Icons v2: **512×512 pixel art** | **DONE (signed off round 5)** | `tools/build_pixel_icons.py`. **64×64** logical grid upscaled 8× with NEAREST (512/64 is exact, nothing is resampled). Started at 32×32; doubling it is what bought the detail — room for a real tonal ramp, texture grain, and separate lit/shadow faces. Outline stayed at the same visual weight (2px at 64 = 1px at 32). **Colours are measured from the game** via `tools/mc_palette.py` — see the section below. **Did not use `claude-pxl`:** it compiles ASCII sprite grids to upscaled PNGs, which Pillow already does (ImageDraw does not antialias, so drawing at 32×32 IS pixel art). Cloning it was blocked by the auto-mode classifier anyway, and avoiding it kept the Prism plumbing shared with the vector generator. Both generators install the same way; whichever ran last is the set Prism shows. |

## Default world types (item 34) - "It Just Works"

These ship as presets, so "pick Amplified from the world type menu" is a non-answer: if correct
operation depends on the player knowing something, it is not finished. `tools/audit_world_presets.py`
compares every standalone's **Default** button against its Hub pocket dimension, which is the
authority on what each gamemode's world should be.

    python tools/audit_world_presets.py      # report
    python tools/ship_world_presets.py --dry # show what would change
    python tools/ship_world_presets.py       # write it

**Done:** The Gauntlet (was plain overworld, now `minecraft:amplified`) and Horror (was plain
overworld, now `horror:horror_terrain`). Both got their nether and end carried over too - the
Hub's per-pocket nether/end are NOT vanilla, they differ in `size_horizontal`, `size_vertical`,
`sea_level` and `legacy_random_source`, so parity means copying them, not assuming vanilla
matches. Netherbound already did this and was the pattern to copy. All the Hub noise settings
are self-contained (no cross-references), so renamespacing is just a file copy.

| # | Item | Status | Notes |
|---|---|---|---|
| 34 | Skyblock / Caveblock / Oceanblock / One Chunk / One Block defaulted to a NORMAL OVERWORLD | **FIXED - verified headless** | A world-preset TAG only adds a menu entry; it does not change which one is selected. All five now override `minecraft:normal` with their mod's own preset body, read out of the mod jar so it cannot drift. |

**The finding.** SkyblockBuilder and OneBlock each ship a world preset AND a tag at
`data/minecraft/tags/worldgen/world_preset/normal.json` listing it. **A tag only ADDS the entry
to the world-type menu - it does not change which entry is selected.** The default stayed
`minecraft:normal` (plain overworld), so on five packs the Default button produced an ordinary
world and the pack did not work at all.

This was not theoretical. Reading `level.dat` out of the existing saves:

| instance | save | generator it actually used |
|---|---|---|
| Skyblock | New World, Skyblock | `skyblockbuilder:noise_based` (correct - world type was picked by hand) |
| Caveblock | New World | `skyblockbuilder:noise_based` (correct) |
| One Chunk | New World | `skyblockbuilder:noise_based` (correct) |
| One Block | New World, One Block | `oneblock:oneblock` (correct) |
| **Oceanblock** | **New World, New World (1)** | **`minecraft:noise` / `multi_noise` - a PLAIN OVERWORLD** |
| **Lost Cities** | **test** | **`minecraft:noise` / `multi_noise` - a PLAIN OVERWORLD** |

Oceanblock's two worlds are the bug caught in the act: the pack is built around SkyblockBuilder
(its `templates.json5` is authored around a water surface at y65 and ocean monuments) and both
test worlds were ordinary overworlds.

**Verified before shipping, because the shape was suspicious.** SkyblockBuilder's preset body is
`{"type": "skyblockbuilder:skyblock"}`, which is NOT the vanilla `WorldPreset` shape (a
`dimensions` map, no `type` field), and the mod has no mixin on that codec - **LibX** supplies
it, which is why `skyblockbuilder.mixins.json` showed nothing. Two headless runs settled it
(`tools/test_server.py`):

* `--profile sb-native` - boot with `level-type=skyblockbuilder:skyblock`. Started clean;
  `level.dat` recorded `skyblockbuilder:noise_based` / `skyblockbuilder:sky_overworld`, so the
  registry parsed that file and the codec accepts the `type` form.
* `--profile sb-default` - same body installed AS `minecraft:normal`, `level-type` left on
  `minecraft:normal`, i.e. exactly what Default gives a player. Log shows
  `Found new data pack file/presetoverride`, and `level.dat` recorded the **same** generator
  pair. Proven.

OneBlock's preset needed no such care - it is a plain vanilla `dimensions` map.

**Harness bug found and fixed along the way:** `write_config()` only ran on `--setup`, so a bare
`--run --profile X` kept the PREVIOUS profile's `level-name` and `level-type` and quietly booted
the old world while reporting a pass. The first `sb-default` run did exactly that - it loaded
`sbnative`. `write_config()` now runs on every boot. Same family as item 29.

**Lost Cities turned out NOT to be broken.** `lostcities-common.toml` maps
`dimensionsWithProfiles = ["minecraft:overworld=default"]`, so the mod hooks the ordinary
overworld - no world preset involved, and its plain-overworld save is correct. The only real
gap against the Hub was `minecraft:large_biomes` plus the per-pocket nether/end, which is now
shipped. Verified headless (`--profile lc-large`): with large_biomes the world still produces
`LostCityWorldGenData.dat`, so cities still generate. Namespace is `lostcitiespack`, not
`lostcities`, because the mod owns that one.

**Survival** also picked up the Hub's tweaked nether/end terrain; its overworld already matched.

### Two harness defects found while doing this - both silent false passes

`tools/test_server.py` applied the profile to `SRC_MODS`/`WORLD` but only wrote
`server.properties` and seeded mods **on `--setup`**. A bare `--run --profile X` therefore:

1. kept the PREVIOUS profile's `level-name`/`level-type`, so it booted the old world. The first
   `sb-default` run did this - it loaded `sbnative`.
2. kept the PREVIOUS profile's JARS. An `lc-large` run reported "server started, 0 errors"
   while the server was actually running **SkyblockBuilder with no Lost Cities jar at all** -
   which read as "large_biomes breaks Lost Cities" and was completely wrong.

Both now happen on every invocation. Seeding deliberately sits in `main()` and NOT in
`run_once()`, because `run_once` is called once per dependency-resolution round and re-seeding
each round would delete the dependencies the previous round just resolved. A profile can also
now declare `config: [...]` to carry named config files from the source instance - behaviour
driven by config needs the config, or the test measures the mod's defaults instead of the pack.

This is the same family as item 29, and the lesson is worth keeping: **a harness that reports
success without proving what it actually ran is worse than no harness**, because it converts an
unknown into a confident wrong answer.

## Ports complete so far (items 44-49)

Six of the thirteen mods on the item-43 list are done. All are surgical mixins against the
installed NeoForge builds - nothing is a repackaged jar, so mod updates do not undo them.

| mod | what it fixes | severity |
|---|---|---|
| `hubtypesheet` | move-slots HUD type icons sampled a 648px sheet that is really 1116 | wrong visuals |
| `hubraidtypes` | same bug at 18px in Raid Dens' Jade + WTHIT tooltips (324 vs 558) | wrong visuals |
| `hubmoveweight` | datapack moves defaulted to AI weight 0 - never chosen in battle | silent gameplay loss |
| `hubnospin` | Reactive Music's thread busy-spins a core whenever no song is loaded | performance |
| `hubapidrift` (quests) | `PokedexEntryProgress.CAUGHT`/`.ENCOUNTERED` no longer exist | **NoSuchFieldError** |
| `hubapidrift` (tower) | 11-arg `MoveTemplate` ctor; 1.8.2 made it 12 | **NoSuchMethodError** |

Instance validates clean at 302 jars, 0 duplicate modIds, 0 missing required.

**Three decisions worth recording, not just the code:**

* **Derive, do not copy the magic number.** Kewz hardcoded 1116 and 558; both are
  `typeCount * iconPx` and both go stale the next time a mod adds a type, so ours asks
  `ElementalTypes.all().size()`. Same for move weight: 50 is not Kewz's taste, it is the
  value Cobblemon's own `Moves` loader uses for exactly this field.
* **`required: false` plus string targets** wherever the target is another mod, so removing
  that mod makes the fix a no-op instead of a failed launch. `require = 0` on the API-drift
  injectors specifically, because a future rebuilt jar will not contain the broken
  instructions at all and the redirect should then find nothing quietly.
* **`@At("HEAD")` was wrong for the spin fix.** Mixin relocates back-edge labels onto the
  original first instruction, so a HEAD injection parks once and leaves the loop spinning.
  It is injected on the loop-head read of `kill` instead, which every iteration passes.

**Not ported, deliberately:**

* `cobbreeding` `summarypos` - a cosmetic button nudge with no provable defect behind it.
* `grassiergrass` `drawbatch` - genuine new rendering work (a `kewz$drawSection` helper and
  a shader unbind), not a constant change.
* `gravels_extended_battles` - Kewz REMOVES 766 lines of items and 273 of blocks. That is
  content curation, not a fix, and should be a deliberate choice rather than a port.

**None of the six is verified in game.** Every one targets a client or gameplay path a
dedicated server will not exercise. What is verified: the target class, method and
instruction exist in the installed jar; the mixin compiles against it; and `require` is set
so a mismatch fails loudly rather than silently.

## Batch pass over the port list (items 46-48)

Ran `javap_diff.py` across six more mods at once. The decodes, and what each turned out to be:

| mod | the change | verdict |
|---|---|---|
| cobblemonraiddens | `sipush 324` -> `558` in `getElementalTypeIcon`, twice (Jade + WTHIT) | **PORTED** - same bug as hubtypesheet at 18px |
| reactivemusic | adds `LockSupport.parkNanos(2_000_000L)` at the top of `PlayerThread.run()` | real perf fix, **next** |
| cobblemon_battle_tower | calls the **11-arg** `MoveTemplate` ctor; Kewz adds `ldc 50.0f` and calls the 12-arg one. Also `getAfterDispatches()` -> `getDispatches()` | **CRASH - see below** |
| cobblemon_quests | `PokedexEntryProgress.CAUGHT` -> `OWNED`, `ENCOUNTERED` -> `SEEN` | **CRASH - see below** |
| grassiergrass | adds a `kewz$drawSection` helper and a shader unbind - genuine draw-batching work | real work, deferred |
| gravels_extended_battles | **removes** 766 lines from GEBItems and 273 from GEBBlocks - type gem blocks and items | deliberate content stripping, not a fix - skip |

### item 46: hubraidtypes - PORTED

Cobblemon Raid Dens hardcodes the type strip as **324** (18 icons x 18px) in both its Jade and
WTHIT tooltip integrations. GEB raises the count to 31, so the strip is really 558. Our
`cobblemonraiddens-neoforge-0.13.5` still has 324 in both classes, so the bug is live.

Derived from the registry (`typeCount * 18`) rather than hardcoding 558, same reasoning as
hubtypesheet. Both classes targeted by string with `required: false` and `defaultRequire: 0`,
because Raid Dens ships the Jade and WTHIT integrations separately - a missing target has to
be a skipped mixin, not a failed launch.

### items 47 and 48: two LATENT CRASHES, found by accident

I predicted compat tags would be free because upstream rebuilds pick them up. **That is only
true when upstream actually rebuilt.** For these two it never did, and our NeoForge builds are
the same stale versions Kewz had to patch:

* **cobblemon_quests 1.2.0** reads `PokedexEntryProgress.CAUGHT` and `.ENCOUNTERED`.
  Cobblemon 1.8.4 defines only `UNREGISTERED, SEEN, OWNED`. That is a **NoSuchFieldError** the
  moment a quest checks pokedex progress.
* **cobblemon_battle_tower 1.11.23** calls `MoveTemplate.<init>` with the 11-argument
  signature. 1.8.4's constructor takes 12 - the trailing `float weight` added in 1.8.2. That
  is a **NoSuchMethodError** when the tower registers its moves.

Neither is cosmetic and neither shows up in any static validator - `validate_instance` passes
clean, because jar metadata is consistent; it is the *bytecode* that references members which
no longer exist. Worth remembering: a mod set can validate perfectly and still be built
against an API that is gone.

Both are fixable by mixin (`@Redirect` on the GETSTATIC for the enum; a constructor redirect
for the ctor) but neither is a one-line `@ModifyConstant`, so they are the next real jobs.

## Second port: hubmoveweight (item 45)

The `mega_showdown` entry from item 43. One class, one instruction.

**Datapack-defined moves were invisible to the battle AI.** Mega Showdown's
`NewMove.createMoveTemplate` reads a move's JSON and passes `MoveTemplate`'s last constructor
argument - `weight`, the AI's move-selection weight. When the JSON omits it the default was
**0.0f**, and weight zero means the move is never chosen. So every custom move added by a
datapack was defined, legal, and never used by a wild or trainer Pokemon. With Gravelmon and
the fakemon packs that is a lot of moves.

**50 is Cobblemon's number, not a guess.** Cobblemon's own `Moves` loader builds the identical
null-check and defaults the same field to `50.0f`:

    875: pop
    876: ldc_w        // float 50.0f
    879: fstore 22

so this makes the datapack path agree with the mod it extends. Kewz reached the same value in
his `preservation` build; that it matches is corroboration, not the reason.

**Still present in our newer build:** mega_showdown 1.3.3+1.8.4 has exactly one `fconst_0` in
`createMoveTemplate`. `require = 1` will fail loudly if that stops being true.

Targeted by STRING via `@Mixin(targets = ...)` with `required: false` on the config, so Mega
Showdown is not needed on the compile classpath and its removal would be a no-op rather than
a hard failure - same approach as hubchunkyfix.

    python tools/build_mod.py hubmoveweight

### A tool that made this readable: `tools/javap_diff.py`

The raw `javap -c` diff of NewMove was **88 changed lines**, because inserting one instruction
renumbers every bytecode offset after it. Normalising away offsets and constant-pool indices
reduced it to **2**:

    -fconst_0
    +ldc # // float 50.0f

Worth using for every remaining port - a raw offset diff makes a one-instruction change look
like a rewrite.

### Deferred: cobbreeding (`summarypos`)

Decoded cleanly - `new ToggleNeuterButton(x - 16, y + 31, 19, 19, ...)` becomes
`(x - 22, y + 0, ...)`, moving the neuter toggle on the summary screen. Our NeoForge 2.4.1
still has 16/31, so upstream never moved it. But this is a **cosmetic reposition with no
provable defect behind it** - presumably it collided with something in his UI stack, and
whether it collides in ours is a question only looking at the screen can answer. Not ported.

## First port done: hubtypesheet (item 44)

The `fightorflight` / `sheetfix` entry from item 43, ported. One class in, one class out.

**What the bug is.** `MoveSlotsRender.renderMoveSlot` blits type icons from
`cobblemon:textures/gui/types.png` and passes the sheet width to the 11-argument
`GuiGraphics.blit(..., int textureWidth, int textureHeight)` as a hardcoded **648** - eighteen
36px icons, correct for vanilla Cobblemon and nothing else.

**Measured in this pack, not assumed:** Cobblemon's own `types.png` is **648x36**; Gravels
Extended Battles ships **1116x36** (31 types) and that asset wins. So the blit normalises its
U coordinates against a width 42% too small and every type icon in the move-slots HUD samples
the wrong part of the sheet. The bug is live here right now.

**How it was found.** `javap -p -c` on Kewz's class against upstream 0.11.0 - no decompiler
needed. The entire patch is two instructions:

    -     113: sipush        648
    +     113: sipush        1116
    -     218: sipush        648
    +     218: sipush        1116

**Ours derives the number instead of hardcoding it.** Kewz hardcoded 1116, which has the same
shape of flaw as the 648 it replaces - right until the type count changes again. The sheet is
generated at `typeCount * 36`, which holds for both known cases (18*36=648, 31*36=1116), so
`TypeSheet.width()` asks `ElementalTypes.all().size()` and multiplies. Falls back to the
original on any throwable: this runs in a render loop and a slightly wrong icon beats a crash.

`@ModifyConstant(method = "renderMoveSlot", constant = @Constant(intValue = 648), require = 2)` -
`require = 2` so a future version that changes the shape fails the load loudly instead of
silently doing nothing.

Client-only mixin config, since `renderMoveSlot` is a HUD renderer.

    python tools/build_mod.py hubtypesheet

Built, installed, instance revalidated: 298 jars, 0 duplicate modIds, 0 missing required,
VALIDATION PASSED.

**Not verified in game** - a client-only HUD mixin cannot be exercised by a dedicated server.
What is verified: the target class, method and both constants exist in the installed
`fightorflight-neoforge-0.11.1.jar`; the mixin compiles against it; `require = 2` will fail
loudly if they ever stop matching.

## The Kewz port list, measured (item 43)

`tools/kewz_patch_diff.py` applies the item-42 recipe to all 32 jars whose base mod we run:
diff against the upstream build at the same version, loader AND game version; split the patch
into code / data / plumbing; hash-compare the changed classes against the latest upstream.

**The real list is 13 mods and 59 classes.** Five of them are a single class.

| mod | classes | what |
|---|---|---|
| cobbreeding | 1 | PokemonSummaryMixin |
| fightorflight | 1 | MoveSlotsRender (the `sheetfix` from item 42) |
| grassiergrass | 1 | GrassDrawDispatcher (the `drawbatch` tag) |
| mega_showdown | 1 | NewMove |
| reactivemusic | 1 | PlayerThread |
| cobblemon_battle_tower | 2 | BattleTower, BattleTowerManager |
| cobblemon_quests | 2 | CobblemonQuestsEventHandler, CobblemonTask |
| cobblemonraiddens | 2 | RaidCrystalComponents |
| gravels_extended_battles | 3 | conditions.js, GEBBlocks, GEBItems |
| ridetraining | 4 | QuestOverlayHud, RepeatingMilestoneLoot, RideTrainingClientMod |
| catchrate_display | 7 | BallContextFactory, BallMultiplierCalculator, CatchRateFormula |
| cobblebase | 15 | BaseSettingsModal, BuffsPanel, CobblebaseScreen |
| cobblemon_battle_extras | 19 | BattleEntityOverlayRenderer, BattleInfoPanelRenderer |

Plus **11 superseded upstream** (nothing to do), **7 pure data/resource** (species JSON and
models, no compiling), and **8 unresolved** - upstream not on Modrinth at that version, listed
in `_kewz_patch_diff.json`, which need identifying by hand.

So the backlog's "33 code recompiles, the long pole" is really **59 classes across 13 mods**,
and over a third of the mods need one class each.

### FOUR bugs in this tool, every one of which inflated the answer

| # | bug | effect |
|---|---|---|
| 1 | `data/` and `assets/` counted as code | lively-mons: 72 "classes" that were all species JSON |
| 2 | loader not matched when choosing upstream | Fabric diffed against NeoForge; fightorflight 112 vs 3 |
| 3 | cache key omitted the loader | the stale NeoForge jar was reused after fixing #2; mega_showdown stayed at 208 |
| 4 | game version not matched | packed_packs 2.2.4+1.21.1 compared against 2.2.4+**26.2** - a whole Minecraft release apart |

And a fifth thing that is not a bug but a limit: **a full RECOMPILE changes every class file**
even where the source is identical, so hash-diffing says nothing. dreamdisplays reported 4190
changed classes whose only real difference was a differently-shaded commons-compress. The tool
now detects a recompile (>25% of shared entries differ) and falls back to reporting only ADDED
entries. dreamdisplays 4190 -> 1, grassiergrass 47 -> 1, packed_packs 72 -> 1.

Every one of these was caught because fightorflight had been diffed BY HAND first and the tool
disagreed with the known answer. A measurement tool with no fixed point to check itself against
will produce confident numbers and no warning that they are wrong.

## Worked example: what a Kewz patch actually contains (item 42)

Took `fightorflight-fabric-0.11.0+kewz.sheetfix1.c182r1.jar` apart against upstream, to test
whether the tag-reading reframing in item 41 survives contact with a real jar. It does.

**The whole patch is three entries** out of 269:

| entry | what it is |
|---|---|
| `fabric.mod.json` | version string + depends bump - pure plumbing |
| `PokemonAttackEffect.class` | gains a reference to `com.cobblemon.mod.common.item.WearableBlockItem`, a Cobblemon class - this is the `c182r1` tag, a recompile against Cobblemon 1.8.2 |
| `MoveSlotsRender.class` | **zero** string differences, pure bytecode - this is `sheetfix` |

**Then the question that decides the work: has upstream since fixed it?** We run
`fightorflight-neoforge-0.11.1`, released a month AFTER the 0.11.0 Kewz patched. Comparing all
three builds by entry hash:

* `PokemonAttackEffect` **changed upstream between 0.11.0 and 0.11.1** - so the Cobblemon 1.8.2
  compat is already ours, for free, exactly as item 41 predicted for `c##`/`c182r#` tags.
* `MoveSlotsRender` is **unchanged upstream between 0.11.0 and 0.11.1**, and Kewz's differs
  from both. So **`sheetfix` is a genuine outstanding fix that upstream has never made**.

So this jar is one real port, not two, and not the "whole mod" the raw count implied.

**The repeatable recipe**, worth following for the other 21 rather than guessing:

1. Diff the Kewz jar against the upstream release at the SAME version - that is the patch.
2. Separate plumbing (`fabric.mod.json`, mixin refmaps) from behaviour (`.class`).
3. Hash-compare the changed classes against the LATEST upstream release. Anything upstream has
   since touched is probably free; anything untouched is still outstanding.
4. Only what survives step 3 needs decompiling.

Note step 3 can only say "probably free" - upstream changing a class is not proof it fixed the
same thing. It is strong enough to order the work, not to skip verification.

## The Kewz recompile backlog, rescoped (item 41)

The number has been quoted three ways - 33, 49, 74 - and all three overstate the work, because
they count jars rather than jars that matter.

| cut | count |
|---|---|
| Kewz-customised jars in his pack | 74 |
| classifier's "needs a real port" | 49 |
| **jars whose BASE MOD we actually run on NeoForge** | **25** |
| of those, carrying at least one behaviour change | **22** |

**The 49 are mostly moot.** Porting Kewz's patch to a mod we do not have, and in most cases
cannot have (45 of his mods have no NeoForge build at all), is work with no destination. Those
only become real if the base mod is ported first - which is a different, larger job.

**A lot of his customisation is not features.** His filenames encode what he changed, and
decoding the tag vocabulary across all 74 jars shows the most common tags are compatibility
rebuilds, not behaviour: `cd#` (12), `c182r#` (8), `loader#` (3), `fabric#` (2) - Cobblemon
version bumps and Fabric loader plumbing. **On NeoForge we get that for free from the upstream
NeoForge builds**, and the Fabric loader ones do not apply at all.

What is left is the real list - 22 mods we run where he changed behaviour. Ordered as they
come out, with his own tags:

| mod | his behaviour tags | ours |
|---|---|---|
| ridetraining | keys, tmfilter, ui, items, fps | **tmfilter done** (`hubtmfilter`), fps partly (`hubclientperf`) |
| cobblebase | ui, fps | fps partly |
| companion_bonds | selectors, petfix, bubble, auras | fps partly |
| gravels_extended_battles | alphaboost, notypes, fixes, dexfix, strip | |
| cobblemon_battle_extras | stage3, sheetfix | |
| mega_showdown | preservation4, strip2 | |
| gravelmon | balls, forms | |
| cobblemon_battle_tower | stage1 | |
| catchrate_display | grav, kit | |
| cobblemonintegrations | ec2.3 | |
| fightorflight / cobblemonraiddens | sheetfix | |
| cobblemon_alatia | dex | |
| cobbreeding | summarypos | |
| dreamdisplays / papi | perf | |
| fancymenu | mcefmemo | |
| grassiergrass | drawbatch | |
| bloomingnature | notrader | |
| packed_packs | defaultprofile | |
| reactivemusic | nospin | |
| zamega | preservation | |

Three (`more_cobblemon_tweaks`, `catchindicator`, `cobblemon_quests`) carry only compat tags,
so there may be nothing to port at all - confirm before spending time on them.

`sheetfix` appears 6 times across different mods, so it is likely one shared fix applied
repeatedly rather than six separate jobs; worth decompiling once.

## Fleet validation sweep (2026-11-06)

Every instance, both loaders, plus configs. All green.

| | instances | result |
|---|---|---|
| `validate_instance.py` (NeoForge) | 12 | **12/12 PASS** - 0 duplicate modIds, 0 missing required, 0 real conflicts |
| `validate_fabric.py` | 3 | **3/3 PASS** - 0 duplicate ids, 0 missing depends, 0 missing language adapters |
| `validate_configs.py` | 15 | **0 malformed** (the single fleet-wide hit is in Kewz's read-only instance) |

Jar counts: Hub 257, Cobblemon 297, Survival/Gauntlet 166, Lost Cities 165, Creative Forge
140, the five block-packs 125 each, Netherbound 124, Creative Maximum 91, Horror 85, Creative
Modern 72, HermitCraft 27.

**Loaders and versions are not uniform, which matters when copying anything between packs:**
12 instances are NeoForge 21.1.265 on 1.21.1; Creative Maximum is **Fabric on 1.21.1**;
Creative Modern and Knock-off HermitCraft are **Fabric on 26.3**.

**Stray instance:** `1.21.1(1)` - Fabric 1.21.1, **0 jars**, no content. It looks like an
accidental creation. Left alone rather than deleted, but it should probably go.

## Validating the Cobblemon changes without a launch (item 40)

The instance had taken 3.5 GB of resource packs, 205 MB of shaders, 53 configs and 4 mods
since its last known-good boot, and nobody was at the machine to launch it. What could be
checked, was:

| check | result |
|---|---|
| `validate_instance.py` - duplicate modIds, required deps with versionRange evaluated | **PASSED** - 297 jars, 322 mods (40 via JarJar), 0 dupes, 0 missing, 0 real conflicts |
| `check_incompatible.py` | **CLEAN** - 3 declarations ruled out by version range |
| `find_undeclared_deps.py` | 35 candidates, all the usual guarded REI/EMI/Distant Horizons integrations |
| `validate_configs.py` (new) | **457 parsed, 0 malformed** |

**A full-set headless boot is impossible, and that is worth knowing rather than retrying.**
Sodium runs an LWJGL check at the TRANSFORMATION-SERVICE layer - before mod loading - and a
dedicated server has no LWJGL, so it dies instantly with
`NoClassDefFoundError: org/lwjgl/Version`. Filtering by `clientSideOnly=true` does not help:
only 4 of 297 jars declare it, and Sodium is not one of them. And even if it booted, it would
not read the configs that were actually changed, because most of them are client side.

**`tools/validate_configs.py` took three iterations, every one of which produced FALSE
POSITIVES before it produced anything true:**

1. `json.loads` on `.json5` - flagged 8 files for unquoted keys and trailing commas, both
   legal in JSON5.
2. Regex transforms over the whole text - flagged all 11 dreamdisplays lang files, because
   `"displayListEntry": "... Owner: {1}, Location: [{2}...], URL: {5}"` contains ", Location:"
   inside a STRING and the bare-key regex rewrote it. String literals are masked out first now.
3. Treating every `.cfg` as key=value - flagged 55 files across the instances. Placebo and
   Apotheosis use a brace-block format (`general {` ... `}`) and Forge's old list syntax
   (`S:list <` ... `>`), both perfectly valid.

Every instance now reports 0 malformed. The one remaining hit in the whole fleet is
`iris_shader_folder.properties` in **Kewz's** instance, which is read-only and not ours.

The lesson is the same one as the harness false-passes, pointing the other way: a checker that
invents failures is as useless as one that invents successes, and either way the number it
prints is worthless until the first few hits have been chased down individually.

## Mods added from the Kewz gap (item 39)

`tools/add_kewz_mods.py` - 4 installed, all dependency-clean when checked against the jars
themselves rather than the registry:

| mod | version |
|---|---|
| Cubes Without Borders | 5.0.0+1.21.0.neoforge |
| DetailArmorBar Reconstructed | 5.3.3-alpha.1 |
| Ixeris | 4.6.11+1.21.1-neoforge |
| PastureLoot | 2.0.0+1.21.1-neoforge |

**The shortlist was 5 and is 4.** `emi_letsdo_compat` looked dependency-clean because
Modrinth's metadata for that version lists no required projects. Its own `fabric.mod.json`
declares `"emi": ">=1.1.13"`, and EMI is deliberately absent. **Read the jar, not the
registry** - registry dependency data is incomplete often enough to matter.

**Two more measurement traps, both the same shape as slugs-are-not-modIds:**

* **A modId is not a Modrinth slug.** Deriving slugs from modIds silently resolved only two
  of four; the other two returned nothing and would have been quietly dropped. The report
  already captured real project IDs - use those.
* **The same FEATURE can exist under a different modId.** `pasture_loot` showed as missing
  because this pack had `pasturelootnf` - a community NeoForge **port of the same mod**, which
  credits "DrEmixam (Original mod's author)". No duplicate-modId clash, so nothing would have
  errored; it would just have doubled pasture loot silently. A duplicate-modId sweep of the
  whole instance is clean (0), but that check alone would NOT have caught this.

  Resolved in favour of the official build - 2.0.0 with 41 classes against the port's 0.1.0
  with 4 - which is also why the port existed: there was no NeoForge build at the time. The
  port is renamed `.disabled` rather than deleted, so it is one rename from coming back.

## The mod gap, measured properly (item 38)

The backlog said "13 originals, 33 recompiles". `tools/kewz_missing_mod_report.py` identifies
every one of Kewz's jars we lack **by sha512 through Modrinth's version_files endpoint** -
never by name, which is how you end up installing the wrong mod - and then asks the question
that actually matters: does a NeoForge 1.21.1 build exist, and can we satisfy its dependencies?

| bucket | count | meaning |
|---|---|---|
| **addable, dependency-clean** | **5** | the shortlist worth acting on |
| NeoForge build exists, dependency blocked | 8 | needs something we deliberately lack |
| Fabric-only, no NeoForge build | 45 | needs Sinytra, a port, or dropping |
| not on Modrinth by hash | ~21 | CurseForge-only or Kewz's own builds |
| Kewz-authored jars | 44 | the originals/recompiles workstream (items 22, 23) |

**The 5:** `cubes_without_borders`, `detailabreconst`, `emi_letsdo_compat`, `ixeris`,
`pasture_loot`. Treat `emi_letsdo_compat` with suspicion - it is an EMI compat mod and we have
no EMI, so its Modrinth metadata simply does not declare EMI as required. Verify before adding.

**The 8 blocked:** three need **EMI**, which is deliberately absent - it NPE-looped Cobblemon
world creation alongside JEI and was removed. Two need `yacl`, two need
`forgified-fabric-api`/`connector`, one needs `do-a-barrel-roll` (so it unblocks if that is
added first).

**A measurement bug found and fixed, same family as the slugs-are-not-modIds lesson.** The
first run reported 125 missing modIds. The same mod declares a DIFFERENT id depending on
loader - Cloth Config is `cloth-config` on Fabric and `cloth_config` on NeoForge, likewise
sodium-extra - so a literal id comparison reported mods as missing that are already installed.
Normalising `-` to `_` drops the gap to 121 and removed two false entries from the shortlist.

Full data: `tools/_kewz_missing_report.json`, `tools/_kewz_missing_mods.txt`.

## Kewz parity: whole LAYERS were untracked (items 36, 37)

The backlog tracked the Kewz gap as "13 originals, 33 recompiles". Comparing the instances
layer by layer found two more, both larger than what was on the list:

| layer | Kewz | ours before | after |
|---|---|---|---|
| mods | 385 | 297 | 297 (the tracked gap) |
| resourcepacks | 106 files | **0** | 71 (item 35) |
| shaderpacks | 204 MB, 19 packs | **0** | 205 MB (item 36) |
| config | 1460 files | 459 | 576 (item 37) |

| # | Item | Status | Notes |
|---|---|---|---|
| 36 | Kewz's curated SHADER MENU | **DONE** | Not just packs - a designed menu. |
| 37 | Kewz's config tuning for mods we share | **DONE, needs an in-game check** | 53 entries. |

**Item 36.** His shaderpacks folder is a user-facing menu, not a dump: seven category dividers
(`---------- Start Here ----------`, Performance, Eye Candy, Realistic, Maximum) and packs
renamed in plain language - "Balanced - Good Graphics + 60 FPS", "Best Performance
(Vanilla-like)", quality tiers from Low through Max. That curation IS the pack-design quality
worth copying, so it came over verbatim, with his active choice
(`Low Quality (Complementary)`). Cobblemon's reference is Kewz, not the Hub - it is not a Hub
pocket dimension, so it does not follow the Hub's BSL.

**Item 37** - `tools/sync_cobblemon_configs.py`, three rules because config is the riskiest
layer: only for mods we SHARE, only where we have no file of that name (**never overwrite**),
and never loader/mixin-level files (his pack is Fabric, ours NeoForge - a wrong value there
breaks the boot rather than changing a number; 3 skipped on that rule).

Two bugs found in my own tool while checking it:

* **A bare `startswith` match is too loose.** `sereneseasonsplus.json` matched the mod
  `sereneseasons` and pulled in a config for a mod we do not have. A prefix now only counts
  when it ends on a separator.
* Empty source files are skipped - they are not tuning.

**And a mis-diagnosis worth recording.** I saw a 0-byte `more_cobblemon_tweaks.json` on our
side against 28 bytes on his and concluded the copy had been truncated. It had not: the rule
is never-overwrite, so that file was **ours already**, pre-existing and empty, and had been
skipped. Deleting it and taking his was a rule-2 violation - defensible, since an empty config
is worse than a real one, but it was done on a wrong premise.

Two "integrity checks" I wrote also failed to isolate the copied set - both compared every
same-named file, including the 459 configs we already had, which are *supposed* to differ.
Files the tool writes are byte-identical by construction (`shutil.copy2`); the meaningful
check is that no config is now 0 bytes, and none is.

**Not verified in game.** 576 config files now, up from 459. Boot the Cobblemon instance and
watch for config parse errors; a dedicated-server test would not exercise the client-side ones,
which is most of them.

## Resource packs: present is not the same as ENABLED (items 11, 14, 35)

Same defect family as the dead datapacks - content sitting in the right folder, doing nothing.

| # | Item | Status | Notes |
|---|---|---|---|
| 35 | Our Cobblemon had NO resource packs at all | **FIXED** | Kewz enables **94**; we had `resourcePacks:[]` and an empty folder. |

**Item 35 - the largest single piece of the Kewz gap, and it was not on the list.** The backlog
tracked "13 originals, 33 recompiles" and said nothing about resource packs. Kewz enables 94
entries; ours had zero. That is every mon-model pack (CavsCobbleMons, LackingMons, TDmon,
MelloMons, MysticMons, Pokemans, GlitchDex...), the Cobblemon interface work, and the whole
Fresh / Let's Do / punchy visual layer - **3.5 GB**, and squarely the "built AROUND the Pokémon
content" half rather than the mon content itself.

`tools/sync_cobblemon_resourcepacks.py` copies it. Two things it is careful about:

* **Order is the spec.** A resource pack list is a priority stack - later entries win - so
  copying the files without reproducing Kewz's exact order produces a different pack. His
  options.txt order is preserved entry for entry; verified afterwards as his list minus
  exactly the dropped entries.
* **Fabric-only entries are dropped, file packs are not.** His pack is Fabric and ours is
  NeoForge, so `continuity`, `punchy`, `vanillabackport`, `diagonalblocks`,
  `generated/fragmentum_layer` and the `fabric` loader pack cannot apply - filtered by
  checking each entry's namespace against our installed modIds. 87 of 94 survive. A FILE pack
  for a mod we lack is KEPT: it is inert, costs nothing, and works if that mod is added later.

Kewz's instance is read-only; this only reads from it. Both instances are MC 1.21.1, so the
packs are version-compatible.

**Horror's own pack was not enabled.** `horror-desaturated` - 2,303 authored textures,
"desaturated, darkened, higher contrast, light sources keep their colour" - sat in
`resourcepacks/` with `resourcePacks:[]`. The entire visual identity of the pack was switched
off. Now `["vanilla","mod_resources","file/horror-desaturated"]`.

**Shipped after sign-off:**

* **Faithful 64x on the nine 1.21.1 standalones**, enabled, ordered `vanilla` -> Faithful ->
  `mod_resources` so mod textures still win, which is how the Hub has it. Horror keeps
  `horror-desaturated` and Cobblemon keeps Kewz's 87-entry stack - neither should be
  overwritten with a generic pack.
* **Shaders on with BSL** (the Hub's choice) for Lost Cities, Survival, The Gauntlet, Horror,
  Cobblemon and HermitCraft.
* **26.3 packs downloaded** for HermitCraft: `Faithful 64x - Release 15.zip` (enabled) and
  `ThalyrusII_v0.6a.zip`, a medieval pack, installed but not enabled so it can be switched to.
  Both verified against 26.3's real resource format of **97**: Faithful declares
  `min_format 79 / max_format 100`, Thalyrus `min_format 69` and no upper bound. Note modern
  packs no longer carry `pack_format` at all - reading only that key reports `None` and tells
  you nothing.

  Side finding: the Hub's `Excalibur_V26.3_01.zip` is pack_format **75**, below 97, so despite
  the name it is already out of date for 26.3. Conquest has no 26.3 build at all.

**DEFERRED by decision (2026-11-06): six instances keep Embeddium, no shaders for now.**

Skyblock, Caveblock, Oceanblock, One Block, One Chunk and Netherbound run **Embeddium
1.0.15**, which is mutually exclusive with the Hub's **Sodium + Iris**. There is no
Embeddium-compatible shader loader for 1.21.1 NeoForge, so giving them shaders means replacing
the renderer in six packs - a change that can disturb anything depending on Embeddium's API,
and worth doing deliberately rather than as part of a visual pass.

**Previously open, now decided:**

* **Faithful 64x for the nine 1.21.1 standalones.** The Hub enables
  `Faithful 64x - Release 6.zip` (pack_format 34 = 1.21.1, so it fits every standalone except
  HermitCraft). None of them have any resource pack at all. Shipping it is ~150 MB and makes
  them match the Hub - but it is a visual call across nine packs.
* **Shaders are installed but switched OFF.** Lost Cities, Survival and The Gauntlet each have
  BSL + Complementary Reimagined + Complementary Unbound with
  `enableShaders=false, shaderPack=ComplementaryReimagined_r5.9.3.zip`. Horror and The Hub have
  `enableShaders=true`. Turning them on everywhere is a performance trade - Survival targets
  55-60 fps - so this is deliberately NOT changed unilaterally.
* **Item 14 (HermitCraft Faithful64) is blocked on an asset.** That instance is **MC 26.3**,
  and the only Faithful on disk is pack_format 34 (1.21.1). The one 26.3-era pack available is
  `Excalibur_V26.3_01.zip` (pack_format 75), which is not Faithful. A 26.3-compatible Faithful
  has to be downloaded; it cannot be sourced from what is already here.

## Instance-level datapacks (item 31)

**The previous diagnosis was wrong in a way that would have caused damage.** It said no
instance had a loader mod, so instance-level `datapacks/` was dead everywhere. In fact:

| instance | datapacks | loader mod | verdict |
|---|---|---|---|
| Cobblemon NeoForge | 28 Kewz packs | `globalpacks-neoforge-1.21.1-21.0.6.jar` | **LIVE - do not touch** |
| Knock-off HermitCraft | 16 Vanilla Tweaks packs | `datapack-injector-fabric-1.1.0+26.3.jar` | **LIVE - do not touch** |
| Netherbound | `netherbound_worldgen` | none | dead |
| The Hub | `hub_worldgen` | none | dead |

Deleting on the old note would have removed 44 files of live content from two packs.

**Nor were the dead ones pure duplicates.** Netherbound's was (1 file + pack.mcmeta). The
Hub's had 12 identical files, **23 that differed**, and **1 with no counterpart at all**. The
23 differences were all the dead copy being a STALE EARLIER SNAPSHOT - its `gauntlet.json`
lacked `minecraft:amplified`, its `skyblock.json` lacked `structure_overrides` - so the live
kubejs copies were strictly further along and nothing was lost by deleting.

**The orphan was the real find.** `data/minecraft/worldgen/world_preset/normal.json` - a flat
void overworld - existed ONLY inside the unloaded folder. Meanwhile the Hub's menu tag reads:

> "Drops Ex Deorum's void world type from the create-world screen. In this pack Default is the
> only correct choice; a raw void start skips the pack's own world preset and starting island."

...and `kubejs/data/minecraft/worldgen/world_preset/` was an **empty directory**. So The Hub
had the worst version of the item-34 bug: Default produced a plain overworld, *and* the void
option the player could otherwise have picked had been deliberately removed from the menu. The
preset is now installed where it actually loads.

Safe to do because `hub_firstjoin.js`, `hub_respawn.js` and `hub_return.js` all move the player
into `hub:hub` - a void overworld strands nobody.

**Verified** (`test_server.py --profile hub-default`): the generated `level.dat` records
`minecraft:flat`, biome `minecraft:the_void`, no layers. Note the seed set needs `oneblock-*.jar`
as well as KubeJS, because `hub/dimension/oneblock.json` names the `oneblock:oneblock` chunk
generator and one dimension failing to parse aborts the entire registry load.

**Lesson worth keeping: an empty directory is evidence.** `worldgen/world_preset/` existing but
empty is what a half-finished move looks like, and it had been sitting there since 27 Oct.

## test_server.py - what it can do now

Three capabilities were added while verifying items 10 and 34, and they are the difference
between the harness proving something and merely appearing to:

| profile key | effect |
|---|---|
| `level_type` | sets `level-type` in server.properties (colon escaped, or the id truncates) |
| `preset_override` | writes a world_preset datapack INTO the world folder before first boot, so the DEFAULT path can be tested rather than a hand-picked world type |
| `config: [...]` | carries named config files from the source instance - behaviour driven by config needs the config, or the test measures the mod's defaults |
| `kubejs: True` | carries the instance's kubejs folder (minus client_scripts) so data and server_scripts load |
| `dwell: N` | seconds to stay up after startup, for anything that runs on a schedule |

**Three defects fixed in the harness itself, all of which caused silent false passes:**

1. `write_config()` ran only on `--setup`, so `--run --profile X` booted the PREVIOUS
   profile's world.
2. `seed_mods()` ran only on `--setup`, so it booted the previous profile's JARS. One run
   reported "started, 0 errors" while testing SkyblockBuilder instead of Lost Cities.
3. The post-startup dwell sat inside `if commands:`, so it never ran for any profile that
   tests something SCHEDULED - the server stopped 1.4s after Done while the thing under test
   fires at tick 200.

Always confirm what actually ran - `fml.LoadingModList` in the generated `level.dat`, and the
level name in the log - before trusting a green result.

## Coliseum for the standalone Gauntlet (item 10)

Same 67x67x11 octagonal arena as the Hub's: sand floor, blackstone wall, three tiers of
seating, four entrance tunnels, off-centre cover (the centre stays clear or a Gateway cannot
spawn its waves), and the north staging alcove that quest chapter 01 "Between Runs" is about.

    python tools/build_coliseum.py                                        # Hub -> hub:coliseum
    python tools/build_coliseum.py --instance "The Gauntlet" --ns gauntlet

In game: a fresh world places it automatically and moves world spawn to `0 65 19`, just inside
the south entrance. `/coliseum` places it by hand (full restart needed after a script change -
`/kubejs reload server_scripts` does not register commands).

**It will not flatten a world you have already played.** The persistent flag alone cannot tell
a new world from an existing one - both have it unset the first time the script runs - so the
guard reads `server.overworld().getGameTime()`, which is saved with the world. The try/catch
around it returns "not fresh" on purpose: if the binding were unavailable, the safe answer is
to leave an existing world alone. This matters here because the instance already has two
substantial saves (44 MB and 21 MB).

Both method names were checked against the game's own class files rather than assumed -
`overworld` and `getGameTime` are present with those exact names in
`libraries/net/minecraft/client/1.21.1-.../client-...-srg.jar`.

A stone collar is filled round the pad rim before placement. The Hub's version never needed
one because its pocket dimension is inland amplified terrain, but this is the real overworld
and spawn can be coastal - clearing a 67x67 air column beside an ocean just lets the sea in.
The collar survives the template because the structure holds only the 7640 blocks that were
explicitly set, with no air entries, so `/place template` never reopens what it does not cover.

**Verified on a fresh world**, `test_server.py --profile gauntlet-coliseum`, which carries the
instance's kubejs folder in and dwells long enough for the scheduled placement to run:

    [gauntlet] world age probe: 0 ticks
    [gauntlet] levelled the coliseum pad and collared the rim
    [gauntlet] placed the Coliseum at -33 63 -33
    [gauntlet] world spawn set to the south entrance, 0 65 19

Those are the script's own messages, and `runCommandSilent` swallows failures, so the region
files were read directly as well. Arena blocks (`polished_blackstone_bricks`,
`smooth_sandstone`, `suspicious_sand`, `gilded_blackstone`, `redstone_lamp`) are present in the
centre chunks, seating blocks (`smooth_stone`, `stone_bricks`) in the outer ring, and chunks
(2,2)/(3,3) are empty - which is the octagon clipping its diagonal corners, exactly as built.
`level.dat` records spawn at 0 65 19.

**The world-age guard was broken and the test is what caught it.** `server.overworld().getGameTime()`
throws under KubeJS even though the method exists on the Java class - verifying a method in the
jar is NOT verifying the script can call it. The fallback did its job (refused to auto-place
rather than guessing) but the feature did nothing. Probed the alternatives in-game:

| expression | result |
|---|---|
| `level.getGameTime()` | throws - not exposed by the KubeJS binding |
| `server.runCommandSilent('time query gametime')` | `undefined` - this KubeJS does not return command results |
| `server.getTickCount()` | works, but it is SERVER UPTIME: reads 0 on every boot, including old worlds |
| **`level.getLevelData().getGameTime()`** | **works, and is the value saved in level.dat** |

Note how close `getTickCount()` came to being a plausible wrong answer - it returns a number,
it does not throw, and on a fresh world it reads 0 just like the right one.

### Parity note for item 11

The Hub's gauntlet pocket dimension is **amplified** (`minecraft:amplified` noise settings in
`hub/dimension/gauntlet.json`). The standalone's overworld is whatever world type gets picked
at creation, so by default the two do not match and the scouting chapter reads differently.
Either ship a world preset or tell the player to choose Amplified.

## Icon subjects — agreed list (item 12)

All sixteen drawn. One house treatment on every tile: rounded-square container with a soft
radial lift, one outline colour and weight, a vertical gradient fill, and per form a contact
shadow, an inner shadow and a **top highlight**. The highlight is what the earlier flat set was
missing — shading alone reads as printed shapes; the lit upper edge is what makes a form read
as a solid object. Rendered at 512 (was 256, where the curves showed).

| Pack | Subject | Status |
|---|---|---|
| Knock-off HermitCraft | lantern on a wooden post | **DRAWN** |
| The Gauntlet | shield, two bites out of the rim, off-centre crack, boss, rivets | **DRAWN** |
| Survival | creeper face | **DRAWN** |
| Skyblock | floating island, two-tier tree | **DRAWN** |
| One Chunk | tall ground column with strata | **DRAWN** |
| One Block | one plain grass block | **DRAWN** |
| Oceanblock | palm on a sandbar | **DRAWN** |
| Lost Cities | skyline with a faded row behind, one sheared tower, moss | **DRAWN** |
| Caveblock | cave mouth in a rock mound, stalactites, torch. **Ore dots removed** | **DRAWN** |
| Cobblemon | pokeball | **DRAWN** |
| Netherbound | **ghast** (picked) | **DRAWN** |
| Horror | **eye** (picked, kept) — slit pupil | **DRAWN** |
| Creative Forge / Modern / Maximum | **palette grid ×3** (picked), told apart by colour cast: warm / cool / full spectrum | **DRAWN** |
| The Hub | **nexus, 12 spokes** (picked) — one per arch in the hall | **DRAWN** |

### Icon colours come from the game (`tools/mc_palette.py`)

Colours were being chosen by eye and were wrong — the ghast was a warm cream when a real ghast
is neutral grey-white. `mc_palette.py` reads the actual textures out of the **1.21.1 client
jar** (`%APPDATA%/PrismLauncher/libraries/com/mojang/minecraft/1.21.1/`) and writes
`mc_palette.json`, which the generator consumes. Re-run it if the pinned MC version changes.

    python tools/mc_palette.py                 # refresh every ramp the icons use
    python tools/mc_palette.py --list ghast    # find texture paths
    python tools/mc_palette.py --tex block/stone.png --n 8

Three traps it has to work around, all of which produced wrong colours first time:

* **Grass and foliage are near-grey in the file.** They are multiplied by a biome colormap at
  runtime, so the file colour is not the in-game colour. `mc_palette.py` applies the plains
  colormap (temperature 0.8, downfall 0.4) the way the game indexes it. Same lesson as
  `leaves-grass-biome-tint` in memory.
* **Entity sheets contain grey padding.** The creeper came out pale mint because `#B3CEAE` and
  `#E4E4E4` from unused regions were being sampled as creeper colour. Entity textures in
  `SATURATED` drop near-grey pixels. The ghast is deliberately NOT in that set — it is
  legitimately grey and would come back empty.
* **`water_still.png` is greyscale**, tinted at runtime from the biome's `water_color`. That
  value is not in the client jar and there is no biome JSON on this machine to read it from, so
  **the water blue is the one chosen colour in the set**, not a measured one. Everything else
  — ghast, creeper, dirt, stone, sand, oak, netherrack, lantern, gold, inventory chrome — is
  measured.

Even after extraction, a measured ramp is not automatically usable:

* The brightest greens in the creeper texture are **highlights, not body colour**. The ramp is
  built by interpolating between the dark green and the dominant green instead.
* Whether grain reads as texture or as **static** depends on how far apart the ramp steps are.
  Stone and dirt measure tight and look right raw; gold (`#CC8E27`→`#FEFFBD`) and ghast
  (`#9D9999`→`#F0F0F0`) measure wide and need `soft()`, which keeps the hues and narrows the
  spread.
* Grain weighting must be lopsided — about 70% base / 20% down / 10% up. Spreading evenly
  across a ramp is not texture, it is noise.

### Round 5 (small corrections)

* **A ghast head is a CUBE.** Rounding was wrong and so was chamfering - a chamfer is still
  not a square, it just rounds the corners in two steps instead of a curve. It is a plain
  40x40 square now, which is what the model is. Its tentacles are square prisms hanging
  straight down, all one width, varying only in length: **tapering them turned them into
  claws**, which is what read as "even weirder" than the drips they replaced.
* **Palm fronds were ending exactly on the waterline**, welding the tree to the horizon.
  Crown raised and fronds shortened so they sit clear of it. They also came off the measured
  `oak_leaves` ramp, which is a dark forest green - the crown was a black mass - and are now
  lifted toward a tropical green.
* **The shield sits centred ON the sword cross**, raised 4px. It was hanging below the X.
* **Shop sign floats too** - it is an object, so `NO_BG` was the consistent call.

### Figure/ground + accuracy pass (feedback round 4)

**Backgrounds: objects float, scenes keep their tile.** A scene needs a tile because it needs a
ground and a sky - an island, a shoreline, a mountain, a skyline are all drawn AGAINST
something. An object is just itself, and floats better in the instance list. `NO_BG` holds
Cobblemon, Survival, One Block, One Chunk, The Hub and The Gauntlet. **Horror is a deliberate
exception** - the eye is an object, but the whole icon is an eye opening in the dark, and the
dark IS the icon. Note anti-aliasing is skipped for floating icons: AA blends a background
pixel toward the ink, and with no background there is nothing to blend with.

* **Knock-off HermitCraft is now a hanging shop sign** (lamp post dropped). The diamond is the
  REAL `item/diamond.png`, transcribed pixel for pixel and stamped at 2x - a diamond is not a
  rhombus, it is a cut gem with a flat crown and a pointed pavilion.
* **The Gauntlet**: the boss was pure heraldry and meant nothing, so it is damage now. And the
  reason the blades looked like they floated is geometric: **at 45 degrees a sword only crosses
  a centred shield near its corners**, so all that showed above the rim was a stub nowhere near
  the hilt below. Fix is to start the shield at y=24 instead of the top edge, which leaves a
  long run of blade clear above its shoulders. Damage must also be BITES, not holes - three
  10px ellipses through a 28-wide shield left it looking chewed through.
* **One Block** was reading as a half slab: the side was shallower than the top face was deep.
* **One Chunk** lost the top-face grid (the strata already say chunk) and went narrower and
  taller - at matching height and width it and One Block were a matched pair, not a block and
  a COLUMN.
* **Skyblock** island dropped ~13px and the canopy pulled off the top edge, which buys a real
  length of visible trunk.
* **Oceanblock** has an actual palm: the trunk LEANS on a curve and the fronds are tapered and
  droop. Round blobs on a straight stick read as a cloud on a pole.
* **Netherbound** ghast is angular - chamfered corners, not radius-9 rounding, because a ghast
  is a cube and rounding it off was what made it a cartoon blob. Tentacles taper, are shaded
  rather than blacked out (at 30% darker they read as table legs), and stop CLEAR of the lava
  so it floats.
* **Lost Cities** got vines off the ledges and moss up the faces - what makes a grey skyline
  read as abandoned rather than merely grey.
* **Caveblock**: the torch was planted in solid mountainside beside the opening - a torch
  floating in rock. It is inside the cave now. Worth remembering as a diagnosis: every shape
  was correct and one was in the wrong place, which is exactly the kind of fault that is
  obvious as "something's off" and very hard to point at.

### Accuracy pass (feedback round 3)

* **Ghast face was invented.** Read the real layout off `ghast.png`: on the 16x16 front face
  the eyes are **3x1 slits at row 5, columns 3-5 and 10-12**, and the mouth is a **2x1 at row
  12, columns 7-8**. Big square eyes and a letterbox mouth are why it read as a skull.
* **Pokeball button is white.** The red centre dot was an invention; it is now white with a
  dark ring.
* **One Chunk cuts real strata** - grass, dirt, stone, deepslate - instead of ruled lines on
  a stretched block. Two gotchas: `h=42` put the bottom vertex at y=65, off the tile, so the
  deepslate was clipped away entirely (36 is the limit at this geometry); and the full
  deepslate ramp bases on `#646464`, which is stone grey, so it needs `[:3]` to actually look
  like deepslate.
* **Creeper is straight-on again.** Three-quarters felt wrong because nobody ever sees a
  creeper that way - the face IS the creeper, and skewing it off-axis fights the one thing
  that makes it instantly recognisable. It keeps the floating margin.
* **Caveblock is a mountain** - one summit, a shoulder, faceted slopes, snow cap, and a ridge
  splitting lit from shadowed. Stalactites are back but **buried**: barely a shade above the
  cave colour, so they are felt rather than seen. Drawn at full contrast they are fangs.
* **The Gauntlet is two CROSSED swords behind a smaller shield.** One sword behind a full-size
  shield cannot work - the shield hides the blade and all that shows is a hilt at one corner
  and a stub at the other, which reads as a stick. Crossing two and shrinking the shield
  leaves four blade ends past the rim, and four ends is what makes the eye complete the
  swords. (Shield is 32 wide now, so the taper table clamps at 15, not 21.)
* **The Hub has eleven lit nodes and ONE SEALED** - what the hall actually is. It also fixes
  the read: a perfectly regular starburst is a decoration, but break the symmetry once and
  the eye starts counting, and a thing with twelve numbered exits is a hub.

### Knock-off HermitCraft - candidates (lamp post rejected; **picked: hanging shop sign**)

`tools/icon_hermit_options.py` renders four through the real generator, so the sheet is what
would install: `tools/_pixel/_hermit_options.png`. **Awaiting pick.**

| # | Subject | Note |
|---|---|---|
| 1 | **hermit crab** (recommended) | the only candidate specific to the series rather than to Minecraft generally, and the only non-cube silhouette in the running |
| 2 | shulker box | hermit storage and shop block; clean, but would suit several packs |
| 3 | diamond | hermit currency; very legible, but generic Minecraft |
| 4 | hanging shop sign | the shopping district in one object |

Two failed first drafts worth not repeating: the crab's shell drawn as **concentric rings on a
flat ellipse** is a dartboard and the whole icon read as a tick - it needs shrinking discs whose
centres drift, and the crab drawn IN FRONT of the shell, not behind it where every claw, leg and
eye disappears. And a sign board centred on a single stem reads as a **monitor on a stand**; it
has to hang from a crossbar.

### Figure and ground (the pass after the quality pass)

Horror was singled out as the one that already looked right. Worth knowing WHY, because it is
the diagnosis for the rest: it has **figure and ground** - a bright subject floating in dark
space with room around it. The icons that felt wrong failed that in one of three ways:

* **Full-bleed fills.** Survival was an edge-to-edge green field, so it had no silhouette at
  all. Now a creeper HEAD with a top and right face, floating with a margin.
* **Low contrast.** Lost Cities was pale concrete on a pale sky. The sky is now dusk
  (`#4E5E6B`) and the far towers haze toward it, so the ruins read against something.
  Netherbound got a lava floor: the ghast was a pale shape on flat maroon with nothing to
  place it, and lava gives the tile a light source as well as saying nether outright.
* **Repetition.** The three creative icons were literally the same picture in three tints -
  at a glance they were one icon repeated, not three packs. They now differ by GRID SIZE,
  which also means something: 2x2 Modern (few, large, clean), 3x3 Forge (the crafting grid),
  4x4 Maximum (more of everything). One Chunk and One Block had the same problem in miniature
  - two iso blocks differing only in height - so the chunk's top face is now subdivided into
  a grid, which says 16x16 and names the pack.

One bug worth keeping: grid lines across an isometric diamond must run between points that are
genuinely ON its edges and parallel to the other pair of edges. Endpoints that are merely close
draw an X across the face instead of a grid.

### What lifted the pixel set from "good" to finished

Three of these are global passes in `render()`, not per-icon work, which is why they lifted
everything at once:

* **Selective anti-aliasing** (`antialias`). Every diagonal in a pixel set is a hard stair
  step. Dropping one half-tone pixel into the notch of each step is what a pixel artist does
  by hand, and it is the single biggest thing separating generated art from drawn art. Only
  OUTER corners are touched - detected as a background pixel with exactly two *perpendicular*
  ink neighbours - so flat interiors stay crisp.
* **Ambient occlusion** (`C.ao`). A darker lip just inside the silhouette. Without it a form
  is evenly lit right up to its outline and reads as cut paper with a border drawn round it.
* **Dithered vignette** (`vignette`). Flat backgrounds are the giveaway that a tile was
  generated. Dithered rather than smooth on purpose: a true gradient at 64px would band.

Per-icon, the ones that were carrying the set:

* **Caveblock** - cobble patches to break up a flat dome, and a torch LIGHT POOL. The torch
  was lighting nothing, which is why the cave read as a flat black hole rather than a space
  with something burning in it.
* **Oceanblock** - a darker deep-water band so the sea has a bottom, plus foam on the shoreline.
* **Lost Cities** - chunks bitten out of the tower edges and rubble at the base. Intact
  rectangles read as a bar chart; these are meant to be ruins.
* **The Hub** - nodes moved out to radius 26 and shrunk to 5px. Twelve nodes sit ~12px apart
  on that circle, so at 7px plus outline plus AO they touched and the whole thing fused into
  a rosette with the spokes lost inside it.
* **Netherbound** - narrower body, longer separated tentacles. Filling the tile left no gap
  between them and the silhouette read as one lump.

### Pixel set (item 33) — what each icon is

Shared treatment: 32×32 rounded tile (radius 4 = a 2px corner notch), automatic 1px ink
outline so all sixteen share one edge weight, and a per-column top-lit / bottom-shaded pass -
that shading pass is what stops flat pixel art reading as a sticker.

Now that the packs are confirmed private use, these draw the REAL subject rather than an
invented stand-in: the canonical 8×8 creeper face tripled, a real pokeball, real isometric
Minecraft blocks.

| Pack | Pixel subject |
|---|---|
| The Hub | 12-spoke nexus, one node per arch |
| Cobblemon | pokeball |
| Survival | the canonical 8×8 creeper face at 3× |
| One Block | isometric grass block |
| One Chunk | the same block as a tall column, with strata |
| Netherbound | ghast, five tentacles |
| Skyblock | floating island, round canopy tree |
| Oceanblock | palm on a sandbar |
| Caveblock | cave mouth in a mound + torch. No ore, none generates in Caveblock |
| Lost Cities | skyline, faded row behind, one sheared top |
| Horror | eye with a slit pupil |
| The Gauntlet | heater shield, bitten rim, off-centre crack, boss |
| Knock-off HermitCraft | Minecraft lantern on a wooden post |
| Creative ×3 | 3×3 inventory grid, warm / cool / full-spectrum casts |

### Pixel-set bugs worth remembering

* `px()` with a transparent colour paints **opaque black** — `rgb()` drops the alpha. Punching
  a hole needs the `clear()` method. This put black squares on the shield rim.
* A 16-wide ASCII sprite at `zoom=2` is already 32 wide **before** its offset, so it ran off
  the tile. The ghast is drawn directly now.
* At 32px there is no room for both teeth and a readable opening: stalactites inside the cave
  mouth turned it into a claw.
* Sampled-curve polygons go lopsided at 32px, where half a pixel is a visible step. The shield
  uses a row-by-row taper table instead.
* Two subjects that are both "blob on a stick" (tree, lantern) stop reading as distinct icons.
  Skyblock's canopy was made taller and the lantern narrower to separate the silhouettes.

### Subjects that were tried and failed, so they are not tried again

| Pack | Failed attempt | Why |
|---|---|---|
| Caveblock | arch cut into a flat rock wall (×2) | rock and hole are the same grey, so it read as a dome |
| Caveblock | cave interior, teeth top and bottom | read as a jaw |
| The Gauntlet | full-height crack down the middle | with an outline it became a bar: a sword on a banner |
| HermitCraft | iron cage with vertical bars | read as a parking meter |
| HermitCraft | wide hood over a glow | read as a bedside lamp |
| Horror | round pupil in a red iris | read as a printed letter O |
| Netherbound | portal, wither skull, flame | purple rectangle / grey box / oval |
| The Hub | gothic arch | rejected as branding |
| Creative | infinity, flight, portal ring | binoculars / arrow / bullseye |

**Installed.** 16 PNGs in `%APPDATA%/PrismLauncher/icons/`, `iconKey` set on all 16
instances. Re-run after any edit with:

    python tools/build_instance_icons.py --install

The script refuses to run while `prismlauncher.exe` or `javaw.exe` is up, because Prism rewrites
`instance.cfg` on exit and would silently undo the `iconKey` writes.

## Tool debt

| # | Item | Status | Notes |
|---|---|---|---|
| 29 | `test_server.py` reuses a world across different seed sets | **FIXED** | A world keeps the generator and registry contents it was created with, so reusing one across a changed mod set produced 37 bogus "Unknown biome" errors - a failure that reads as a pack defect and is actually stale test state. The harness now stamps each world with a fingerprint of the profile name plus its seeded jar list, and deletes the world when that changes. Confirmed both ways: changed set deletes and regenerates, unchanged set keeps the world (and the coliseum's persistent flag then correctly reports "already placed"). |
| 30 | `hubworldgenfix` still shelved | **RESOLVED - stays shelved, better reason** | The jigsaw path was finally reached (item 76): the malformation fires **46 times per run** as `lithostitched: Couldn't find template pool reference: minecraft:`, so it is NOT inert. But the mod does not fix it - with it installed, three runs gave 32 / 58 / 39 against 46 without, i.e. pure variance. It targets `StructureTemplate.load`; lithostitched reads the pool from the placed block entity. See `UNPROVEN.md`. |

## Process notes earned the hard way

1. **Validation proves a graph closes. The title screen proves mods construct. Neither proves a
   world loads.** Both Cobblemon's hang and The Hub's crash lived in that gap.
2. **A mod chosen for a feature is not "unused" because nothing declares it.** Removing Chunky
   to stop a crash deleted the LOD pre-render it was installed for. Fix the interaction.
3. **A stale `prismlauncher.exe` refuses `--launch` silently** — no log, no `javaw`, reads as a
   crash.
4. **Measure before porting.** `hubtmfilter` predicted 17 and found 17. `hubclientperf` was
   benchmarked at 235×. `hubworldgenfix` could not be shown to fix anything and is shelved.

## Cobblebase: the 2.0 nerf, found properly (item 50)

> **Superseded in part by item 54.** The radius finding below is correct, but it is NOT the
> balance pass that was being asked about - that is in 1.3.0, not 2.0. Read item 54 first.

**The first attempt at this answered the wrong question.** Asked to match pre-2.0 pasture
settings, I read "Admin caps split - the single Pasture Range slider is now MIN + MAX pairs" in
the changelog, concluded the nerf was the min/max split, proved it was additive, and wrote
"RESOLVED, no change needed". The complaint was about **drops and max working Pokemon**. The
min/max split is additive, that part was right - and entirely beside the point.

### Max working Pokemon: not a nerf, verified in bytecode

`GeneralSettings$Settings.maxWorkingPokemonPerPasture` defaults to **0**, and both enforcement
sites in `BaseManager` - `wouldExceedWorkingCap` and `isWorkerOverCap` - open with:

    cap = settings.maxWorkingPokemonPerPasture
    if (cap <= 0) return false

So 0 means no cap. 2.0 *added* an optional admin slider (the GUI calls it "Max Working Pokemon
per Pasture", C2S coerced into `[0, 64]`) and shipped it switched off. 1.5.4 had no such field at
all. Nothing to undo. Confirmed from the bytecode rather than the changelog's "0 = unlimited",
because the changelog had already sent me the wrong way once.

### Drops: a real nerf, and it IS the pasture radius - just not the min/max part

The relevant changelog section is titled *"Pasture Range = Real Cap For Every Active Job"*:

> The admin's Pasture Range slider is now the hard cap for everything an active job does - scan
> range AND idle wander AND safety-teleport floor. Auras / passive buffs are intentionally exempt
> so balance-tuned effects keep their JSON-defined reach.

`SkillRegistry.getEffectiveRadius(skillId, pos)` implements exactly that:

    skill = skills[skillId] ?: return CobblebaseConfig.jobSearchRadius(pos)
    if (BaseManager.isBuffExecutor(skill.executor))
        return JobConfigOverrides.getEffectiveRadius(skill)   // buff: its own JSON radius
    else
        return CobblebaseConfig.jobSearchRadius(pos)          // active job: pasture range ONLY

An active job's own `searchRadius` from `data/cobblebase/skills/*.json` is **not consulted at
all** - not `min(json, range)`, just the range. `HarvesterExecutor.tick` and
`IrrigatorExecutor` call `jobSearchRadius(pos)` directly, same effect.

`BaseManager.BUFF_EXECUTORS`, read out of `<clinit>`: speed_boost, strength_boost,
resistance_boost, night_vision, water_breathing, jump_boost, haste_boost, saturation_boost,
lucky_charm, aura, growth. Everything else is an active job and gets clamped.

Seventeen skills declare a radius above the default cap of 10. Ten are buffs and exempt. **Seven
active jobs were silently cut to 10:**

| skill | executor | 1.5.4 radius | 2.0.1 JSON | effective at default cap | area left |
|---|---|---|---|---|---|
| gatherer | `gather_items` | 24 | 24 | **10** | ~17% |
| builder | `builder` | (new) | 24 | **10** | ~17% |
| harvester | `harvester` | 20 | 20 | **10** | 25% |
| irrigator | `irrigate` | 20 | 20 | **10** | 25% |
| diving | `generic_loot` | 15 | 15 | **10** | 44% |
| friend_recruiter | `recruiter` | 15 | 15 | **10** | 44% |
| scout | `scout` | 100 | 100 | **10** | 1% |

Gatherer and harvester are the drop producers, and a 24 -> 10 radius leaves roughly a sixth of
the area it used to sweep. That is the nerf.

### Fixed: `pastureRangeMax` 10 -> 24

`saves/POKE-BIOME_TESTER/cobblebase_general.json`:

| field | was | now | why |
|---|---|---|---|
| `pastureRangeMax` | 10 | **24** | the largest active-job JSON radius (gatherer, builder) |
| `pastureRangeMin` | 10 (my wrong pin) | **5** | back to the shipped default |
| `belowPastureReachMin` | 6 (my wrong pin) | **0** | back to the shipped default |
| `maxWorkingPokemonPerPasture` | 0 | 0 | already unlimited |

**The earlier pin was actively harmful.** Setting min = max = 10 as "cheap insurance" locked the
nerf in and removed the owner's ability to change it. Insurance against a problem that did not
exist, protecting the problem that did.

24 is the ceiling the validator allows room for (`[5, 31)`), and it un-clamps every active job.

### Two consequences to accept, and one that is still open

1. **Short-range jobs get buffed, not restored.** One number now governs all active jobs, so
   mining (JSON 10) also reaches 24. Exact per-job parity needs a mixin on
   `SkillRegistry.getEffectiveRadius` returning `min(skill.searchRadius, jobSearchRadius(pos))` -
   with max at 24 that reproduces builder 24 / gatherer 24 / harvester 20 / irrigator 20 /
   diving 15 / mining 10 precisely. Not built: whether mining *should* stay at 10 is a taste call.
2. **Pasture Range also caps idle wander and the safety-teleport floor**, so tethered Pokemon
   will roam up to 24 blocks. That coupling is 2.0's design and cannot be separated by config.
3. **Scout cannot be restored.** Its JSON asks for 100 and the cap validates to under 31.

### Still open: new worlds

`GeneralSettings` is per world (`<world>/cobblebase_general.json`, `LevelResource.ROOT`), and
`load()` falls back to the compiled defaults when the file is absent - so **a freshly created
world starts at `pastureRangeMax` 10 again, nerfed.** The cloth config's
`general.jobSearchRadius` is only consulted when the stored value is *outside* `[5, 31)`, and 10
is inside it, so there is no config-only way to change the default.

For a shipped preset that has to be right on first launch, this needs a one-constant mixin:
`@ModifyConstant` on `bipush 10` in `GeneralSettings$Settings`'s Kotlin default-argument
constructor (the `DefaultConstructorMarker` overload), where that constant is unique - the other
pushes are `iconst_1`, `iconst_5`, `iconst_0`, `bipush 6` and the mask values 8/16/32/64/128.

### Lesson

**A changelog is a description of a mechanism, not a measurement of its effect** - and worse, it
offers a plausible-sounding culprit that stops the search early. "Admin caps split into MIN + MAX
pairs" reads like a tightening and is not one; the actual nerf is four sections further down
under a heading that does not contain the word pasture range at all. The thing that settled it
was reading `getEffectiveRadius` and the skill JSON, i.e. the same discipline that was already
written down twice in this file and not applied here.

## Keybinds: 1064 unreachable actions across the fleet (item 51)

`tools/keybind_audit.py`, written after noticing ridetraining's recompile only moves two
keybind defaults. It parses `options.txt` - the resolved binding, i.e. what the player actually
gets - and reports keys bound more than once.

| instance | bindings | contested keys | shadowed actions |
|---|---|---|---|
| The Hub | 388 | 50 | 125 |
| Creative Forge | 288 | 44 | 84 |
| Caveblock / One Block / Skyblock | 256 | 42 | 80 |
| Lost Cities / Netherbound / Oceanblock / One Chunk | 253-323 | 39-42 | 79 |
| Survival / The Gauntlet | 323 | 39 | 79 |
| **Cobblemon NeoForge** | 265 | 39 | **67** |
| **Kewz's Cobblemon** | 246 | 9 | **9** |
| Horror | 34 | 0 | 0 |

Kewz had done this work and we had not. **But his method does not transfer**: he resolved it by
setting about forty mod actions to `unknown`, including `iris.keybind.toggleShaders` and
`iris.keybind.reload` - fine for him, wrong here, where shaders are enabled on every instance.
Adopting his values wholesale would unbind features this pack ships on purpose.

**Most reported conflicts are not bugs, and a blanket fixer would be destructive.** `left.shift`
carrying `key.sneak` + Create's shift-modifier + Jade's show-details is deliberate stacking;
FTB Quests' `gui_quest_panel.*` keys sit on WASD because they only fire inside its editor; every
`key.jei.*` binding is overlay-context. `key.jei.showUses` is on `u` in all fourteen packs that
have JEI, which is why the quest book can share `u` safely. The tool reports; it does not fix.

### What was actually fixed (Cobblemon NeoForge: 67 -> 57 shadowed)

`tools/fix_cobblemon_keybinds.py`, 15 changes, each justified by a measurement rather than taste:

* **`key.ftbquests.quests` was `unknown`.** The quest book was unbound - and it is `u` in all
  thirteen other packs that have FTB Quests. That is the defect that started this. Now `u`.
* **`k` was bound seven times**: Iris shader toggle, cobblebase settings, catchrate HUD,
  smartphone, companion bonds, fancytoasts config, ridetraining HUD move. Iris keeps `k` (it is
  `k` on eight instances); the other six moved to free function keys.
* **`c` was bound five times**, `u` three.
* **Fight or Flight command mode had no keys at all** - both `cmdmode.attack` and
  `cmdmode.attack_position` were `unknown`, so the mod's headline feature was unreachable. Set
  to semicolon and apostrophe, matching Kewz.
* **`ok_zoomer` deleted** - a straight duplicate of justzoom. justzoom is the fleet standard on
  twelve NeoForge instances, all on `z`; ok_zoomer existed only here (imported with the Kewz mod
  list), sat on `c` inside the five-way pileup, and had three of its four keys unbound. Checked
  first: no installed jar declares a dependency on it and it has no config. 302 -> 301 jars.
* `gui.xaero_waypoints_key` u -> `o`, which is the value on eleven other instances.

Keys came from the twelve this instance leaves unused. **F3 was deliberately kept free** (vanilla
debug). The guard was narrowed while doing this: `options.txt` is written by the *game*, so a
running client blocks the edit, whereas `prismlauncher.exe` only owns `instance.cfg` and merely
warrants a warning. Verified afterwards by re-auditing.

### What is left, and why it needs a decision rather than a tool

The residual pileups are **fleet-wide upstream defaults, not Cobblemon outliers** - `b` carries
xaero new-waypoint + justzoom options + sophisticated-backpacks + Tom's terminal on *every*
instance, `r` carries Iris reload + JEI show-recipe, `g` carries Curios + Oritech. Resolving
them in one instance would make that instance the odd one out.

And the arithmetic does not close: Cobblemon has **12 free keys for 57 shadowed actions**. Full
resolution is impossible without unbinding, and which features lose their key is a call about
what gets played, not something to infer. That is why Kewz unbound forty.

Checked and found NOT to be a bug: `key.fightorflight.moveslot1..4` are `unknown` here - and
also in Kewz's pack, so the move-slots HUD is display-only. `hubtypesheet` (item 44) still has a
job; there is no unreachable feature behind it.

## Port list, costed properly (item 52)

Two new tools, because "13 mods and 59 classes" was still measuring the wrong thing.

**`tools/port_destinations.py`** asks the question that has to come first: does the patched class
*have a destination* in our NeoForge jar? `kewz_patch_diff` compares his Fabric jar to the Fabric
upstream, which is correct for identifying a patch and wrong for costing one, because Fabric
class paths are not NeoForge class paths.

    EXACT 37   MOVED 15   ABSENT 7

* **cobblebase: all 15 are MOVED.** Every one is `notlown/cobblebase/fabric/client/gui/...`
  against our `notlown/cobblebase/neoforge/client/gui/...`. Mixin targets need rewriting, so the
  work is real but the class list overstated how literal it is.
* **cobblemon_battle_extras: 13 EXACT, 6 ABSENT** - and all six ABSENT are `name/modid/kewz/*`
  and `Kewz*Mixin`: `KewzClientPokemon`, `KewzSpectatorSync`, `KewzFaintSpectatorMixin`,
  `KewzReviveSpectatorMixin`, `KewzSpectateTeamSyncMixin`, `KewzSpectatorPartyStripMixin`. That
  is **a spectator-sync feature Kewz wrote himself**, not a compatibility fix. It is a feature
  port and should be the user's call, not something folded in silently.
* `gravels_extended_battles`' third entry is `conditions.js` - a script, not a class.

**`tools/kewz_class_diff.py`** then runs `javap_diff` over every outstanding class so "what is
this patch" gets an answer instead of a guess from the class name:

| class | normalised changed lines | verdict |
|---|---|---|
| `BallComparisonCalculator` | 2 | wires in his own `GravelmonBallCompat` |
| `RideTrainingClientMod` | 4 | two keybind defaults: J/K -> Y/left-bracket |
| `SpeciesCatchRateCache$ScanTarget` | 26 | |
| `BallContextFactory` | 28 | `safeGetLabels(Species)` -> `(Species, Set)` |
| `CatchRateFormula` | 49 | adds `GravelmonBallCompat.displayName` |
| `RepeatingMilestoneLoot` | 195 | rewrite |
| `SummaryScreenMixin` | 277 | **gutted**, 307 lines -> 60 |
| `SpeciesCatchRateCache` | 529 | rewrite |
| `QuestOverlayHud` | 630 | rewrite |
| `CatchRateHudRenderer` | 2926 | rewrite |

**catchrate_display is a fork, not a patch.** Kewz added a whole `GravelmonBallCompat` module
(`+$Ball`, `+$Rule`, `+$WhenMappings`), rewrote the species cache and rewrote the HUD renderer.
Porting it means porting his fork. Cost without it: Gravelmon balls show raw IDs and are left
out of the comparison list - cosmetic to moderate, and we do run Gravels Extended Battles. Not
worth a fork port yet; logged rather than attempted.

**ridetraining is two separate things.** The 4-line `RideTrainingClientMod` change is *only*
keybind defaults, and needs no code at all - a shipped `options.txt` reproduces it. The gutted
`SummaryScreenMixin` is the interesting half: he cut it from 307 lines to 60, and `cobbreeding`'s
`PokemonSummaryMixin` (the deferred `summarypos` item) injects into the same screen. Those two
are almost certainly **one conflict he resolved in two places**, which is why that deferral was
right to make.

### A FIFTH bug in kewz_patch_diff, and this one UNDERSTATED the work

The four recorded bugs all inflated the count. This one deflates it:

    still = [n for n in beh if n in newest and newest[n] == up.get(n)]

`n in newest` requires the class to exist in the latest *upstream* release. A class **Kewz wrote
himself** never does, so it is filtered out of "outstanding" entirely. `GravelmonBallCompat` and
its three nested classes were invisible in the report, and surfaced only because
`BallComparisonCalculator`'s two-line diff referenced a type absent from both the upstream jar
and ours. The six `Kewz*` spectator classes in battle_extras survived only because they are
*added* entries, which take a different path.

So the standing lesson gets a second half: **a measurement tool with no hand-verified fixed point
produces confident wrong numbers - and the errors do not all point the same way.** Four bugs
inflating and one deflating looked equally plausible from the inside.

## API drift sweep: five more latent crashes, one of them certain (item 53)

`check_api_drift.py` was written to answer one question (is the pre-2.0 cobblebase safe to
install) and had a flaw admitted at the time: it did not walk superclasses, so inherited members
reported as removed. Fixed, then run over the whole instance - every jar that references
`com/cobblemon/mod/`, 49 of 301.

**It took three passes to get a report worth reading, and the first two were noise.**

| pass | result | what was wrong |
|---|---|---|
| 1 | 26 "latent crashes" in 11 jars | no superclass walk |
| 2 | 26, still | the walk did not account for `java.lang.Object` |
| 3 | **11 in 4 jars** | - |

The fifteen that evaporated were two distinct false-positive classes, both worth remembering:

* **`java.lang.Object` members.** `hashCode()I`, `equals(Ljava/lang/Object;)Z`,
  `getClass()Ljava/lang/Class;` on a Cobblemon type. A Kotlin INTERFACE has no `super_class`
  entry and a class chain terminates at Object, so walking supers inside the jar never reaches
  them. Eleven of the twenty-six. `OBJECT_MEMBERS` now short-circuits.
* **A namespace that is not Cobblemon.** `OWNER_PREFIX` was `com/cobblemon/`, which also matches
  **Cobblemon Vocalized** (`com/cobblemon/vocalized/...`). cobblemonraiddens ships soft-compat
  classes for it; we deliberately do not install it, so four absent classes from an optional
  dependency were reported as deleted Cobblemon API. Narrowed to `com/cobblemon/mod/`.

The tool also rediscovered, unprompted, the 12-arg `MoveTemplate` constructor in
`cobblemon_battle_tower` - **the bug item 48 already fixed** via `hubapidrift`'s
`BattleTowerMoveMixin`. That is the hand-verified fixed point the standing lesson keeps asking
for: a measurement that reproduces a known answer before being trusted on unknown ones.

### Every survivor was then checked by hand against the Cobblemon 1.8.4 jar

| mod | reference | verification |
|---|---|---|
| **cobblemon-novalidation** | `PokemonP1.getNickname()Optional` | `PokemonP1` 1.8.4 declares 16 fields and **no nickname** at all |
| MythsAndLegends | `api/spawning/SpawnBucket` (+5 members) | only `SpawnBucketChosenEvent` and `SpawnBucketArgumentType` remain; the class is gone |
| cobblemon-battle-extras | `battles/ai/StrongBattleAIKt` | `StrongBattleAI.class` exists; the Kotlin top-level facade does not - upstream refactored into a new `battles/ai/strongBattleAI/` package |
| cobblemon-battle-extras | `Pokemon.getDisplayName()` | only `getDisplayName(boolean)` plus the `getDisplayName$default` bridge - a Kotlin default parameter was added, so the no-arg overload is gone |
| cobblemon_battle_tower | `PokemonBattle.getAfterDispatches()` | **no class in the entire Cobblemon jar mentions `afterDispatches`**, and `PokemonBattle` extends Object, so there is no supertype to inherit it from |

All three mods that could be updated **already run their newest build** (MythsAndLegends 1.9.0,
battle-extras 1.13.45, battle_tower 1.11.23), so none of this is fixable by bumping a version.

### cobblemon-novalidation: DISABLED, and this one was not latent

The others are latent - they fire when a particular code path runs. This one is not.

`PokemonP1Mixin` is an **`@Overwrite`** of `PokemonP1.into(Pokemon)` under
`"required": true` / `"defaultRequire": 1`. The target method **does** exist, so the mixin
applies cleanly and nothing complains at boot. But `@Overwrite` *replaces the whole method*, and
the replacement body calls `getNickname()` - which 1.8.4 does not have. `into` is the
codec-to-Pokemon conversion, so it runs on **every Pokemon read from disk or sync**: world load
with a party, opening a PC box, a wild encounter. First call, `NoSuchMethodError`, and the
original method is gone so there is no fallback.

Its upstream has exactly two releases, 1.0 and 1.1, both published 2025-12, i.e. **before
Cobblemon 1.8** - it was built against a `PokemonP1` that still had a nickname field. There is no
1.8-compatible build to move to.

Renamed to `.jar.disabled` rather than deleted (Prism lists it as a disabled mod; rename back to
restore). Justification for not treating this as the "fix, don't delete" case: **Kewz does not
ship this mod**, so nothing in the parity goal wants it, no installed jar declares a dependency
on it, it has no config, and the mod cannot function on this Cobblemon version by any
configuration. 301 -> 300 enabled jars.

### The three worth porting, scoped

Same shape as items 47/48, so `hubapidrift` is the destination rather than a new mod:

1. `Pokemon.getDisplayName()` -> `getDisplayName$default(pokemon, false, 1, null)`. A `@Redirect`
   on one INVOKEVIRTUAL in `PartyInfoSideRenderer`. Cheapest of the three.
2. `PokemonBattle.getAfterDispatches()` in `BattleTowerManager`. **Do not assume `getDispatches()`
   is the replacement** - read what the call site does with the list first. An after-dispatch
   queue draining into the main queue is a behaviour change, not a rename.
3. `StrongBattleAIKt` in `BattleMessageSubscriber` - find which top-level function it wants and
   where the `strongBattleAI/` refactor put it.

`MythsAndLegends` is the odd one out: six references in one class (`ForceSpawningUtils`) against
a spawning API Cobblemon reworked wholesale. That is a method rewrite, not a redirect, and needs
a decision about whether the force-spawn path is even reachable in normal play before paying for
it. Logged, not attempted.

**Unverified in game.** Everything here is static analysis plus hand-checking the jar. The
novalidation crash in particular is a prediction, a confident one, but the Cobblemon instance has
not been launched since any of this.

### Two of the three ported (item 53 follow-up) - into `hubapidrift`, not a new mod

| mixin | target | drift | replacement |
|---|---|---|---|
| `BattleExtrasDisplayNameMixin` | `PartyInfoSideRenderer.safePokemonDisplayName` | `Pokemon.getDisplayName()` gone | `getDisplayName(false)` |
| `BattleExtrasDamageMixin` | `BattleMessageSubscriber.getTypeEffectivenessMultiplier` | `StrongBattleAIKt` gone | `AIUtility.INSTANCE.getDamageMultiplier` |

Both `@Redirect`, both `require = 0`, both `remap = false`. Built, installed, instance validates
at **300 jars / 323 modIds / 0 conflicts**.

Three details that stopped these being wrong:

* **`false` is not a guessed default.** Kotlin removes the no-arg JVM method when a parameter
  gains a default, leaving only `getDisplayName(boolean)` and a `getDisplayName$default` bridge.
  The bridge cannot be called from Java - it is `ACC_SYNTHETIC` and javac refuses synthetic
  members - so the parameter has to be passed explicitly, and `false` was read out of
  `getDisplayName$default`'s own bytecode (`iconst_0` into slot 1 when the mask bit is set).
* **"safe" in `safePokemonDisplayName` does not cover the drifting call.** The name refers to a
  reflective nickname lookup wrapped in try/catch; the exception table covers offsets 14-48 and
  the broken call is at 53, in the fallback path. Unprotected.
  `getTypeEffectivenessMultiplier` has **no exception table at all**.
* **Target binding was verified against the bytecode, not assumed.** With `require = 0` a
  mistyped descriptor binds nothing and the launch still succeeds - a silent no-op. Both targets
  were confirmed present exactly once in the target methods before calling this done.

`PokemonBattle.getAfterDispatches()` in battle_tower deliberately NOT done: `getDispatches()`
looks like the obvious substitute and an after-dispatch queue is not necessarily the same queue.
That needs the call site read first.

### build_mod.py silently built the wrong mod

`python tools/build_mod.py apidrift` (the profile is `hubapidrift`) printed **BUILD OK** - having
rebuilt and reinstalled *PocketQuests into The Hub*, because the profile selector was:

    PROFILE = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in PROFILES else "pocketquests"

An unknown name fell through to the default. Third instance of this exact shape, after the two
`test_server.py` false passes: **the run succeeds, on the wrong subject.** Now exits 2 and lists
the known profiles.

## The Cobblebase nerf, actually found and actually undone (item 54)

Item 50 chased the pasture radius. The complaint was **pasture drops and max working Pokemon**,
and the dev's own balance pass is not in 2.0 at all - it is in **1.3.0** (2026-04-04), under a
heading titled `### Balance & Immersion`:

    - Standardized cooldowns - All jobs use 300s base cooldown
    - Harvester cooldown - 60s base
    - All loot table item counts halved - reduced item spam across 27 loot tables
    - Mining: 1 drop per cooldown - no more burst looting after cooldown
    - Growth Aura nerfed - pulse 3s -> 30s, crops per pulse 2-16 -> 1-3
    - Honey loot reduced - 40% 1 comb, 15% 2 combs

**Why it was missed twice.** 2.0's changelog never mentions it, because 2.0 opens with
"everything since 1.5 has been consolidated into one release" - the balance pass had already
shipped and was not restated. And the first search grepped the 2.0 changelog only, for words
like "nerf" and "loot", which hit `balance-tuned` twice in an unrelated sentence about auras.
Reading the version LIST and pulling all 14 changelogs found it immediately.

**It also means the original request could never have worked.** "Grab the version before 2.0" -
1.5.4 - already carries every one of these. The last build without them is **1.2.0**.

### Method: undo one release, not seven months

`tools/cobblebase_unnerf.py` diffs **1.2.0 against 1.3.0** to isolate exactly what that single
release changed, then applies those values onto the **installed 2.0.1**. Restoring 1.2.0's files
wholesale would also revert new jobs, new loot entries and the Cobblemon 1.8 item renames.

Both outputs use mechanisms the mod already has. **No mixin was needed.**

### 1. Cooldowns - `<world>/cobblebase_job_overrides.json`

`JobConfigOverrides.load` reads that file as a `Map<String, JobOverride>` (`cooldownSeconds`,
`searchRadius`, `enabled`, `tuning`). Keys are full skill ids, because `SkillRegistry.register`
does `skills[skill.id] = skill` and `id` is the JSON's own `cobblebase:harvester` form.

20 skills restored:

| skill | pre-1.3.0 | nerfed to | factor |
|---|---|---|---|
| harvester | **10s** | 60s | 6x |
| fishing | 60s | 300s | 5x |
| brew_fuel, furnace_fuel | 80s | 300s | 3.75x |
| lava_fill, snow_fill, water_fill | 90s | 300s | 3.3x |
| guard | 120s | 300s | 2.5x |
| all 12 `finder_*` | 240s | 300s | 1.25x |

`diving` was skipped on purpose: 1.3.0 removed it, and 2.0.1 reintroduced it at 360s against
1.2.0's 210s. That is a later decision, not this pass, so it is not ours to revert.

### 2. Loot counts - `datapacks/cobblebase-unnerf.zip`

29 loot tables, overriding `data/cobblebase/loot_table/*`. Dropped in the **instance's**
`datapacks/`, which `config/global_packs.toml` lists under `[datapacks] required`, so GlobalPacks
applies it to **every world** instead of one save at a time - the same route the 29 ported Kewz
packs already use.

Two distinct nerfs were in there, and the first version of the tool only caught one:

* **Halved counts** - e.g. `finder_bal_common` poke_ball `2-3` back to `3-5`, great_ball
  `1-1` back to `1-2`.
* **Deleted `set_count` functions** - this is how "Mining: 1 drop per cooldown" was actually
  implemented: 1.3.0 removed the function from every entry in the four mining tables, and an
  entry with no `set_count` drops exactly one. Those have to be **re-added**, not edited, and
  are keyed by `(pool, item)` because the function index they sat at no longer exists. Restored
  `mining_common` from "1 of each" to tumblestone 1-3, raw_copper 2-4, coal 2-4,
  cobblestone 4-8, gravel 2-4.

`cobblemon:nugget` needed a rename map entry (`c:nuggets`, now a tag entry) to match. Verified
afterwards: all 29 tables parse, and every one preserves the installed build's item set, so the
pack restores counts without reverting Cobblemon 1.8 renames or dropping newer entries.

### Max working Pokemon: there is no nerf to undo

`maxWorkingPokemonPerPasture` defaults to **0**, and both enforcement sites in `BaseManager`
(`wouldExceedWorkingCap`, `isWorkerOverCap`) open with `if (cap <= 0) return false`. 2.0 *added*
an optional admin slider and shipped it off; 1.5.4 had no such field. Read from the bytecode, not
the changelog, because the changelog had already misled this task once.

### What is still nerfed, and why config cannot reach it

* **Growth Aura** - FIXED with a mixin instead, see the Growth Aura section below. Its skill
  JSON is byte-identical between 1.2.0 and 1.3.0, so "pulse 3s -> 30s, crops 2-16 -> 1-3" lives
  in compiled constants and `tuning.growthMultiplier` (capped at 5.0) could not have reached it.
* **Honey.** The `honey_collect` loot table was deleted in a later release ("now produced by the
  Producer job"), so there is no table left to restore.
* **Swim speed cap, idle wander radius, cry cooldown.** Also from that pass, left alone - they
  read as immersion rather than throughput, and nothing asked for them back.

### Lesson, and it is the same one twice in a row

Item 50's lesson was "a changelog describes a mechanism, not its effect." This one is sharper:
**the changelog for the version you are on is not the changelog for the change you are chasing.**
A release that consolidates earlier work silently drops the earlier notes, so the only reliable
move is to enumerate every version and read them all - which cost one API call and would have
replaced two wrong answers.

### Growth Aura restored - `hubcobblebase` (item 54 follow-up)

The last piece of the 1.3.0 pass that config could not reach. `growth_aura.json` is
byte-identical between 1.2.0 and 1.3.0 (`cooldownSeconds` 0, `searchRadius` 10), so both nerfed
numbers are compiled constants in `GrowthAuraExecutor`. One mixin, two injectors:

| what | 1.2.0 | 2.0.1 | how it was read |
|---|---|---|---|
| `PULSE_INTERVAL` | **60L** (3s) | 600L (30s) | `private static final long` with a ConstantValue, so inlined - `ldc2_w 60` vs `ldc2_w 600` inside `tick` |
| `getCropsPerPulse(prof)` | **2 / 4 / 6 / 10 / 16**, default 2 | 1 / 1 / 2 / 2 / 3, default 1 | a `tableswitch` over proficiency 1-5 |

At proficiency 5 that is 16 crops every 3s against 3 every 30s - about a **50x** throughput cut,
which is why this one was worth a mixin rather than living with.

`@ModifyConstant` on the pulse, `@Inject` at HEAD on the crop count, both `require = 0` so a
future Cobblebase release that changes these quietly finds nothing instead of failing the launch.
Deliberately untouched: `STALE_TTL_TICKS` (1200, used by `cleanupStale`, not `tick`), 2.0's
`lastScanTime` cache, and the `growthMultiplier` tuning knob - that multiplier stacks on top of
the restored base, so a player who raises it still gets what they expect.

**Binding verified before calling it done**, because `require = 0` means a wrong constant is a
silent no-op: `long 600` occurs exactly once in `tick` and is the *only* long constant there, so
the `@ModifyConstant` match is unambiguous; `getCropsPerPulse(I)I` exists as
`private final int` and is invoked from `tick`, so the inject sits on a live path. Instance
validates at **301 jars / 324 modIds / 0 conflicts**, and the new jar references no Cobblemon
members at all (it targets Cobblebase by string), so there is no drift surface.

### Kewz did not do any of this - checked, and it is a deliberate divergence

Parity with Kewz is a standing goal, so his pack was checked before diverging:

* his `config/cobblebase.json` is stock apart from `mainButtonCorner: TOP_LEFT`, with
  `jobSearchRadius` at the default 10;
* he has **no world saves**, so no `cobblebase_general.json` and no
  `cobblebase_job_overrides.json` - meaning no working cap and no per-job overrides;
* and his recompiled `cobblebase-fabric-2.0.0+1.7.0.kewz.cd181.ui1.fps1.jar` is **byte-identical
  to upstream 2.0.0 across all 44 skill definitions and all 53 loot tables**.

So his patch is purely the GUI (the 15 `fabric/client/gui/` classes from item 52, matching the
`ui1`/`fps1` tags) and he plays with the 1.3.0 balance pass fully in place. The un-nerf is
therefore an intentional departure from Kewz parity, not a gap being closed - worth recording so
a future parity sweep does not "fix" it back.

### `getAfterDispatches` ported too - and why NOT to `getDispatches()`

`BattleTowerManager.isBossStartupStillInitializing` calls
`PokemonBattle.getAfterDispatches()`, which **no class in Cobblemon 1.8.4 mentions at all**;
`PokemonBattle` extends `Object`, so there is no supertype to inherit it from. Both call sites
(the null check and the `isEmpty`) are inside that one method and both are redirected.

The obvious substitute is the surviving `getDispatches()`, and here it would even behave
identically - the branch immediately before already returns true when that queue is non-empty,
so by the time the broken call is reached it is null or empty either way. It was still the wrong
answer to ship: "the after-dispatch queue is the dispatch queue" is a claim about Cobblemon's
battle model that is false, because the concept was removed rather than renamed. Returns
`Collections.emptyList()` instead, so the predicate falls through to the `stillSendingOut`
checks that follow rather than silently re-answering a question already asked.

`hubapidrift` now carries six mixins. Instance validates at 301 jars / 324 modIds / 0 conflicts.

**A limitation of `check_api_drift.py` worth knowing:** it reads constant-pool references, so a
reference a mixin redirects at runtime still shows as unresolved - the sweep reports
battle-extras 2 and battle_tower 2 even though all four are now handled. It has no notion of our
mixin coverage. The genuinely unhandled remainder is **MythsAndLegends' 6**, which is the
`SpawnBucket` spawning-API rework and needs a method rewrite rather than a redirect.

## Server-side parity: what a client can and cannot show (item 56)

**A claim made earlier in this project was wrong and needs retracting in writing:** "not even
Kewz has custom biomes." That was a measurement of his CLIENT instance, and biomes defined by
server-side datapacks *cannot* appear as files on a client - they are registry data, synced over
the wire at join. The honest sentence was "no custom biome files exist in the half of his pack I
can see." Kewz says the server carries well over a thousand custom biomes and ~160GB.

### Measured: the client halves are nearly at parity

| | Kewz client | Cobblemon NeoForge |
|---|---|---|
| mods | 1.2G / 385 files | 1.2G / 303 files |
| resourcepacks | 3.5G / 106 | 3.5G / 71 |
| shaderpacks | 204M | 205M |
| showdown | 107M | 107M |
| datapacks | 2.3M / 33 | 1.8M / 29 |
| config | 65M / 1460 | 5.5M / 576 |
| **biome definitions** | **23 in 7 namespaces** | **25 in 6 namespaces** |

Biome counts come from scanning `data/<ns>/worldgen/biome/*.json` in every jar and datapack in
each instance, JarJar included - 403 archives his side, 330 ours. `bloomingnature` supplies 16 of
them in both. **We are not behind on biomes; we are two ahead.**

His extra bulk is runtime cache and personal play data, not content: `dreamdisplays` 305M of
displayed media, `cobble-music-updater` 288M of downloads, `xaero` 126M of explored-world map
tiles, `logs` 31M, and 58M of the 65M config "gap" is `inventory-particles` 34M plus `fancymenu`
24M of asset caches. So ~160GB on the server is worldgen, structure NBT, server-only mods and
very likely world backups - none of which a client receives.

Xaero's cache does confirm the dimension set he has visited, which is modest: overworld (`null`),
`DIM-1`, `DIM1`, `cobblemonraiddens$raid_dimension`, `legendarymonuments$distortion_world`. Its
region files (`region.xaero` inside each `X_Z.zip`) carry readable namespaced ids, but they are
the BLOCK palette for rendering, not biomes - 121 ids in the largest region, all blocks.

### How to actually see the server-side half, cheapest first

1. **Nothing needed from him - the client is already sent the biomes.** A server must send the
   full biome registry at join, because that is how the client knows what colour to paint grass.
   F3 shows the biome you stand in; a small **client-side Fabric mod** that walks every synced
   registry on join and writes it to JSON would enumerate all of them in one command.
   *Limit worth stating up front:* the synced registries cover biome definitions, dimension
   types, damage types, enchantments, recipes, advancements and tags - but NOT configured or
   placed features, structures, noise settings, or loot tables. So this yields the biome LIST,
   not the map layout. His pack is Fabric, and `build_mod.py` only has NeoForge profiles, so this
   needs a Fabric build path adding.
2. **One log file.** His server's startup `latest.log` names every mod with version and every
   loaded datapack. `/datapack list` in chat does the same for packs.
3. **One command, and it is the decisive one.**
   `java -jar <server>.jar --reports` writes `generated/reports/registries.json` - every registry
   entry including every biome - then exits without touching the world.
4. **`tools/server_inventory.py`**, written for this. Run in the server directory, it emits a
   single JSON of names, sizes, sha1/sha512 and per-namespace counts of
   `worldgen/biome`, `worldgen/*`, `structure`, `loot_table`, `recipe` and `tags` for every
   datapack, plus top-level directory sizes so the weight is attributed rather than guessed. No
   file contents, so nothing private travels and it is small enough to send over chat. It reads
   `registries.json` if `--reports` was run. On our side `--compare <file>` diffs it against the
   Cobblemon instance by sha512 and reports which of their modIds we do not have at all.

It refuses to run on a directory with no `mods/`, `config/`, `world/`, `libraries/` or `saves/`:
a wrong path otherwise produces a well-formed EMPTY manifest whose only content is "not found"
notes, which reads as "the server has nothing" - the same silent-false-pass shape as the
`build_mod.py` profile fallback and the two `test_server.py` defects.

### Lesson

**State the scope of a measurement in the claim itself.** "Kewz has no custom biomes" and "no
custom biome files exist in his client instance" differ by the entire server-side half of a
multiplayer pack, and only the second one was ever measured.

## `hubregdump` - reading the server-side half from the client (item 57)

A client-side Fabric mod that walks every registry the SERVER synced and writes it to disk. Built
because item 56 established that server-side datapack biomes cannot appear as files on a client,
while the server is *obliged* to send the client its dynamic registries at join - that is how the
client knows what colour to paint grass in a biome it has never heard of. The data is in memory
the whole session; nothing needs asking of Kewz.

**Scope, stated in the mod's own output so it cannot be over-read:** the synced set is biome
definitions, dimension types, damage types, enchantments, recipes, advancements, chat types, trim
patterns and materials, painting and wolf variants, and tags. It does NOT include configured or
placed features, structures, noise settings, loot tables, or any worldgen placement. **The biome
LIST, never the map layout.**

### Why it is reflection, and why structural rather than by name

His pack is Fabric, so Minecraft is remapped to intermediary, and this is built with plain javac
- no Gradle, no Loom, so no mapping-aware compile step and no refmap. The mod therefore
references no Minecraft class at compile time (the builder asserts this: zero `net/minecraft/`
strings in the output classes) and reaches the game reflectively.

Only the six CLASS names are hardcoded, composed from Mojang's own `client.txt` for 1.21.1 and
FabricMC's `intermediary-1.21.1-v2`: `class_310` Minecraft, `class_638` ClientLevel, `class_5455`
RegistryAccess, `class_2378` Registry, `class_5321` ResourceKey, `class_2960` ResourceLocation.
Classes composed unambiguously.

**Members deliberately are not hardcoded, and that was not caution - the first attempt was
wrong.** Composing the two mappings for members needs descriptors to disambiguate, and without
them `Minecraft.getInstance` resolved to **`field_1704`** - a field, not the method. Shipping that
would have produced a mod that loads, runs, and silently dumps nothing. So every member is found
by shape, and the shapes were then pre-flighted offline against the real obfuscated 1.21.1
client jar:

| lookup | found | unique? |
|---|---|---|
| static no-arg method on Minecraft returning Minecraft | `static fgo Q()` | yes, 1 |
| field on Minecraft of type ClientLevel | `public fzf r` | yes, 1 |
| no-arg method returning RegistryAccess | `public ka H_()` on supertype `dcw` | yes, 1 |
| no-arg Stream methods on RegistryAccess | `c()` -> entries, `a()` -> ResourceKeys | **2** |
| entry accessors on `ka$d` | `a()` -> `akq`, `b()` -> `jz` | yes |
| no-arg Set methods on Registry | `f()` -> ResourceLocation, `g()` -> ResourceKey, `h()` -> Map.Entry | **3** |

The two ambiguous cases are why the mod probes instead of trusting the first match: it accepts a
Stream only if its first element exposes BOTH a ResourceKey accessor and a Registry accessor
(rejecting `a()`), and accepts a Set only if its first element is genuinely a ResourceLocation
(rejecting `g()` and `h()`). Reflection erases generics, so `getReturnType()` is the raw class
and the probes are what distinguish them. Validated against the real class files above rather
than assumed.

No event hook and no mixin: a daemon thread polls for a client level, waits 8s for the sync and
first chunks to settle, dumps once per session, and re-arms when the world goes away. That keeps
the dependency list at fabric-loader alone, which is never remapped.

Every resolution step is logged into both output files, so a failure names the step that failed
rather than yielding an empty dump - the same reason `server_inventory.py` refuses a root with no
`mods/`.

### Build path

`tools/build_fabric_mod.py` - separate from `build_mod.py`, which is NeoForge-shaped throughout
(neoforge.mods.toml, mixin configs, Cobblemon on the classpath). It cannot build mixin-based
Fabric mods, and that limit is the point: the moment one is needed, Loom becomes unavoidable.

Verify step checks the entrypoint class named by `fabric.mod.json` is actually in the jar,
because a packaging slip otherwise surfaces as a ClassNotFoundException in the game's log rather
than at build time.

    python tools/build_fabric_mod.py regdump
    -> mod-src-regdump/hubregdump-1.0.0.jar   (6.3 KB)

**Not installed.** Kewz's instance is read-only by standing rule, so the jar is left in
`mod-src-regdump/` to be copied in by hand, or installed with
`--install "Kewz's Cobblemon"` on request.

Outputs land in `<instance>/minecraft/hubregdump/`: `registries-<stamp>.json` (every registry,
every id) and `summary-<stamp>.txt` (counts per registry, chat-sized).

**Untested in game.** Every structural lookup is verified against 1.21.1's class files, but the
mod has never been loaded. Residual risk: a server that whitelists client mods could reject the
join - it declares `"environment": "client"`, sends no packets and changes no gameplay.

## The dump ran. What his server actually contains (item 58)

`hubregdump` worked first try on a live join to `kewz.modded.fun`. **145 registries** captured,
1.4 MB of ids. Both files preserved in `reference/kewz-server-registries-20261106*`.

The structural lookups all resolved, and one resolved to something I had not predicted:

    registry access via class_638.fabric_getDynamicRegistryManager()
    enumerating via net.minecraft.class_5455.method_40311() -> 145 registries

`fabric_getDynamicRegistryManager` is a Fabric-API-added method, not the vanilla `H_()` the
offline pre-flight found. Both return `RegistryAccess` and the shape-based lookup took whichever
came first, which is exactly why searching by shape rather than by name was the right call - a
hardcoded vanilla name would have been fine here too, but only by luck.

### Biomes: 214, and the gap is two mods

| namespace | biomes | present in his client files? |
|---|---|---|
| **terralith** | **95** | no |
| minecraft | 65 | vanilla |
| **cliffbranch** | **32** | no |
| bloomingnature | 16 | yes - we have it too |
| lumymon | 2 | no |
| cobblemonraiddens / legendarymonuments / streamsreflowing / terrablender | 4 | yes |

So 214 synced against the **23** a client-file scan found (item 56), and the difference is
almost entirely **Terralith (95) and Cliffbranch (32)** - 127 biomes from two mods that exist
only on his server. Confirmed absent from his client: no file, jar or datapack carries either
namespace, with one telling exception - `datapacks/kewz-container-compat.zip` references
`terralith`, i.e. he ships a client-side compat patch for a mod that lives server-side.

**Both are obtainable for our loader**, and cheaply:

| mod | 1.21.1 NeoForge build | size | dependency |
|---|---|---|---|
| Terralith | 2.6.2 | 2.7 MB | **Lithostitched** - already installed (1.8.1) |
| Cliffbranch | `4.0_(backport)+mod` | 3.5 MB | none declared |

Not installed, because this is the one change here that is not free: Terralith replaces overworld
noise settings, so it needs a **fresh world** - existing chunks keep their generation and new
ones seam at the border. Our only world is `POKE-BIOME_TESTER`, which is probably disposable, but
that is a call to make rather than assume. Secondary risks to verify in game: Terralith
coexisting with TerraBlender (we run TerraBlender 4.1.0.8 plus bloomingnature), `biomereplacer`
interactions, and whether Cobblemon's tag-keyed spawn rules pick up Terralith's biomes - it does
tag them into vanilla biome tags, so they should.

### Content parity, measured off the server's own item registry

His server registers **13,438 items**. Grouping by namespace and subtracting every namespace our
instance provides anything for leaves **23 namespaces and 1,566 items we have nothing for** -
so we already carry roughly **88%** of his item content by count, which is a far more useful
number than 6GB against 160GB.

| namespace | items | | namespace | items |
|---|---|---|---|---|
| pokeblocks | 360 | | cobblemon_beams | 31 |
| lumymon | 213 | | conveyorbelts | 20 |
| modernlights | 193 | | faismythicalmonstrosities | 15 |
| cobblecuisine | 175 | | villager-news-addon-port | 12 |
| moarconcrete | 160 | | playingcards | 10 |
| casinorocket | 98 | | cobblecoop | 5 |
| megastorm | 70 | | cobblemonbattlepositions | 4 |
| serene_shrubbery | 57 | | cobbledollars_villagers_overhaul_rca | 1 |
| terracottastairs | 51 | | cobblepcenhanced | 1 |
| camping | 46 | | ultro_personalitytest | 1 |
| cobbleversebadges | 40 | | lavender | 1 |

Two of those are noise rather than content: `modid` (2 items) is `cobblemon_battle_extras`'
placeholder namespace and we DO run that mod, and `lavender` is a library. So about **20 real
content mods**, which is a shopping list rather than a mystery.

For scale, the namespaces we DO match include his biggest: rechiseled 3628, cobblemon 757,
dawnoftimebuilder 579, bloomingnature 395, cobblefurnies 367, furniture 328, cobbreeding 326,
carved_wood 311, hearth_and_timber 307, mega_showdown 302.

### What this still cannot tell us

The synced set has no configured/placed features, no structures, no noise settings, no loot
tables and no worldgen placement. So "which biomes exist" is now answered exactly; "where they
go and what generates in them" is not, and that needs `--reports` on the server or
`tools/server_inventory.py`. The ~160GB remains attributable to worldgen, structure NBT,
server-only mods and backups.

`hubregdump` is left installed in his instance so further dumps need no rebuild. It is
client-side, sends no packets and changes no gameplay; his mod set revalidates at 371 jars /
606 mods provided / 0 missing depends.

## P0: Cobblemon instance takes forever to load a world, then "freezes" (item 59)

Reported 2026-11-07: "took absolutely forever to get into a world, immediately froze again, but
isnt truly frozen, log is doing stuff, its just a bunch of literally nothing happening."

**Not frozen. Two separate things, one of them a red herring.**

Evidence captured live and preserved: `reference/cobblemon-hang-jstack-20261107.txt` and
`reference/cobblemon-hang-log-tail-20261107.txt`.

### The red herring: Inventory Particles

The log is a wall of this, every ~20 seconds forever:

    [Inventory Particles]: Skipping rendering of 1 items because it took too long!
    Items took 20.538 seconds. Amount: 1
    Batching item images...

Easy to read as the culprit. It is not. `ForkJoinPool.commonPool-worker-5` shows
**cpu=640ms against elapsed=1504s** - it is asleep, not working. The stack is
`ParticlesConfigsManager.startLinkingFuture -> linkGroup -> linkSpawners ->
extractFamilySpawners -> getParticleTexturesData -> renderItemImage ->
ItemRenderBatcher.render -> renderItems -> renderPage -> awaitAngGet`, and `awaitAngGet`
(the mod's own typo) is a `Thread.sleep` wait loop at `ItemRenderBatcher.java:133`.

It is **waiting on the render thread** to rasterise item images, timing out at 20s, logging, and
retrying the next page forever. A victim of the real problem, and the loudest thing in the log.

### The actual cause: cobbledex TM pages x emojiful's Font.width mixin

The render thread has burned **967,515 ms of CPU over 1459s elapsed** and is `RUNNABLE` - doing
real work, not deadlocked:

    java.util.regex.Pattern$Start.match
    emojiful/EmojiFontHelper.getEmojiFormattedString(EmojiFontHelper.java:108)
    emojiful/EmojiFontHelper$1.load(EmojiFontHelper.java:64)          <- Guava cache miss
    com.google.common.cache... lockedGetOrLoad
    emojiful/EmojiFontHelper.width(EmojiFontHelper.java:337)
    net.minecraft.client.gui.Font.handler$ben000$emojiful$widthString <- the mixin
    net.minecraft.client.gui.Font.width
    cobbledex_rei_emi_jei/SpawnDisplayHelper.wrapText(:324)
    cobbledex_rei_emi_jei/PanelLayout.wrapped(:101)
    cobbledex_rei_emi_jei/SpawnDisplayHelper.buildTmRecipeLayout(:1909)
    cobbledex_rei_emi_jei/MechanicPageBuilder.buildTmRecipe(:374)
    cobbledex_rei_emi_jei/TmRecipeDex.toHandle$res(:603)

So: **cobbledex 2.32.14 builds every TM recipe page eagerly**, each page word-wraps text, every
wrap calls `Font.width` once per candidate break, and **emojiful 5.2.4 intercepts every single
`Font.width` call** to run a regex over the string and cache the result. With Cobblemon's TM
list that is a multiplication, and it is all on the render thread - which is why the client
appears hung and why Inventory Particles never gets serviced.

Meanwhile the server thread is fine and merely starved:
`ChunkMap.anyPlayerCloseEnoughForSpawning` in `tickChunks`, reporting
`Can't keep up! Running 34618ms or 692 ticks behind` - a consequence, not a cause.

### Candidate fixes, in preference order

1. **Short-circuit emojiful's width interception for strings that cannot contain an emoji.**
   Emojiful's syntax is `:name:`, so a string with no `:` can never match and the regex plus
   Guava cache round-trip is pure waste. A `@Inject` at HEAD returning the vanilla width when
   `indexOf(':') < 0` would skip the bulk of the calls. **Must first read emojiful's actual
   pattern** - if it also matches raw unicode emoji, the colon test is wrong and the fast path
   has to test for that instead. This is the `hubclientperf` shape of fix and keeps both mods.
2. Make cobbledex build TM pages lazily - its design builds all recipes at plugin registration,
   which is EMI/JEI/REI convention, so this is upstream behaviour rather than a bug.
3. Drop emojiful. It is cosmetic chat emoji, and Kewz runs it too, so parity argues for keeping
   it if fix 1 works.

### APPLIED - `tools/fix_cobblemon_hang.py`, four config values, no code

Reading emojiful's bytecode first paid off: the regex is not one pattern but **one per emoji**
(`Emoji.getRegex()`, compiled from `getRegexString()` with flags 66 = CASE_INSENSITIVE |
UNICODE_CASE, built by joining `Pattern.quote`d literals with `|`). So the cost is
`Font.width` calls x loaded emoji count, and the planned "skip if no colon" mixin was not even
needed, because both mods expose a switch for exactly this:

| file | key | was | now |
|---|---|---|---|
| `cobbledex-rei-emi-jei.json` | `showTmRecipes` | true | **false** |
| `cobbledex-rei-emi-jei.json` | `showTmEntries` | true | **false** |
| `emojiful.json` | `emojiReplacement` | true | **false** |
| `emojiful-client.toml` | `short_emoji_replacement` | true | **false** |

`short_emoji_replacement` is documented in the config as "Replace short versions of emoji like
:) into :smile:" - which is precisely *why* emojiful has to scan arbitrary measured text rather
than only `:name:` forms. `twemoji` was already false, which is the larger emoji set.

Both flips together because they address different halves: cobbledex's removes the caller doing
unbounded work, emojiful's removes the per-call cost. Each is a one-line revert, both mods keep
every other feature, and nothing was deleted.

The script refuses to run while java is up, because both mods rewrite these files on exit and
the edit would be silently reverted - the trap already recorded for NeoForge configs. Applied
after the client closed and read back to confirm all four stuck.

**Cost accepted:** no TM pages in the EMI/JEI dex. TMs still function in game; `simpletms` and
`cobblemon_move_tutor` provide the mechanic. If those pages are wanted back, the real fix is a
mixin caching or short-circuiting `EmojiFontHelper.width`, in the `hubclientperf` shape.

**Unverified.** A test run is 17+ minutes, so this has not been confirmed in game. If the load is
still minutes, the residue is emojiful intercepting `Font.width` on other text and it needs the
mixin after all.

## Closing the Kewz content gap: 3 of 23, and the reason is the loader (item 60)

`tools/add_content_mods.py` takes the 23 namespaces item 58 measured off his server's item
registry, resolves each against Modrinth and classifies it honestly rather than reporting only
the wins.

| outcome | count |
|---|---|
| **AVAILABLE** for NeoForge 1.21.1 | **3** |
| exists, but ships **no NeoForge build** | 9 |
| **no Modrinth project** at all | 11 |

### Installed (304 jars, 326 modIds, 0 conflicts)

| mod | version | what it closes |
|---|---|---|
| Terralith | 2.6.2 | **95 biomes** |
| Cliffbranch | `4.0_(backport)` | **32 biomes** |
| Serene Shrubbery | 2.4.0 | 57 items |

All three declare satisfied dependencies, read from their own manifests. Terralith's only
requirement, Lithostitched, was already installed at 1.8.1.

**Terralith replaces overworld noise settings, so it only takes effect in a NEW world** - which
is how this instance is used anyway (a fresh test world per session), so no migration needed.

### Fabric-only: the gap is structural, not an oversight

Nine exist on Modrinth with no NeoForge build: `pokeblocks` (360 items), `lumymon` (213),
`modernlights` (193), `cobblecuisine` (175), `casinorocket` (98, published as
`casinorocket-additions`), `camping` (46), `cobblemon_beams` (31, published as
`cobblemon-recall-beams`), `cobblepcenhanced` (1), and `playingcards` (10, which is tagged
`minecraft` i.e. datapack-only, so it may be portable as a datapack rather than a mod).

This is the same category as item 38's "45 Fabric-only, no NeoForge build" - it needs Sinytra, a
port, or accepting the gap, and it is not something more searching will fix. **~870 of the 1,566
missing items are behind this wall.**

Eleven resolve to nothing on Modrinth: `moarconcrete` (160), `megastorm` (70),
`terracottastairs` (51), `cobbleversebadges` (40), `conveyorbelts` (20),
`faismythicalmonstrosities` (15), `villager-news-addon-port` (12), `cobblecoop` (5),
`cobblemonbattlepositions` (4), `cobbledollars_villagers_overhaul_rca` (1),
`ultro_personalitytest` (1). **NOT FOUND is not nonexistent** - a namespace is not a slug, and
these are likely CurseForge-only, or Kewz-built, or bundled inside another mod. Left listed
rather than dropped; resolving them means checking CurseForge by hand or asking him.

Two namespaces from the measurement were excluded on purpose: `modid` is
`cobblemon_battle_extras`' placeholder and we run that mod, and `lavender` is a library that
arrives as a dependency if anything needs it.

### So where parity actually stands

Of the 1,566 items we lacked, these three mods recover **57**, and **127 biomes** - which was the
headline gap. The rest is 9 Fabric-only mods and 11 unidentified projects. Item count is a crude
proxy for how much a pack *feels* complete, and the biome half mattered far more than the item
half; that part is now closed.

## Costing the Fabric-only ports, and the Connector alternative (item 61)

"We could likely port all of them over to NeoForge relatively easily." Partly right, and
`tools/fabric_port_cost.py` is what turns that into a number: each Fabric jar is split into
data/assets (identical bytes on either loader, zero port cost), mixin classes (the expensive
part, since they target exact signatures and reference Fabric's own classes), and other code.

| mod | items | entries | data/assets | classes | mixins | verdict |
|---|---|---|---|---|---|---|
| modernlights | 193 | 1594 | **1561 (98%)** | 30 | **0** | **EASY** |
| pokeblocks | 360 | 2500 | 2098 (84%) | 395 | 1 | MEDIUM |
| casinorocket | 98 | 165 | 108 (65%) | 53 | 1 | MEDIUM |
| cobblemon_beams | 31 | 11 | 1 (9%) | 6 | 1 | MEDIUM |
| cobblecuisine | 175 | 1331 | 1136 (85%) | 191 | 5 | HARD |
| lumymon | 213 | 973 | 797 (82%) | 169 | **12** | HARD |
| cobblepcenhanced | 1 | 236 | 113 (48%) | 116 | **11** | HARD |
| camping | 46 | - | - | - | - | **no Fabric 1.21.1 build on Modrinth** |
| playingcards | 10 | - | - | - | - | **no Fabric 1.21.1 build on Modrinth** |

**EASY 1, MEDIUM 3, HARD 3**, and two whose 1.21.1 Fabric build is not on Modrinth at all -
meaning Kewz's copies come from somewhere else (CurseForge, or his own builds), so those need
asking rather than searching.

So the instinct holds for exactly one of them. `modernlights` is 98% data with thirty classes and
no mixins - a genuinely mechanical afternoon. `pokeblocks` is the biggest prize at 360 items and
only one mixin, but **395 classes** of registration code is not "relatively easy" by hand.
`lumymon` (12 mixins) and `cobblepcenhanced` (11) are real work for 213 and 1 items respectively.

### The better route: Sinytra Connector, which runs them unported

**Sinytra Connector 2.0.0-beta.17+1.21.1** and **Forgified Fabric API 0.116.15+2.3.6+1.21.1**
both exist for NeoForge 1.21.1. That takes all nine with zero porting, so it dominates
hand-porting on effort unless it fails.

Checked offline, without touching the working instance: the two jars would provide **47 modIds**
against the 323 ours already provides, colliding on **four** - `fabric_api_base`,
`fabric_block_view_api_v2`, `fabric_renderer_api_v1`, `fabric_rendering_data_attachment_v1`.
All four are provided on BOTH sides only as **nested JarJar modules** (ours inside Iris, Sodium
and owo-lib), and resolving duplicate nested modIds by version is precisely JarJar's job. So this
is very likely a non-issue rather than the hard load failure it first looked like.

**A bug in my own first pass, worth recording:** that collision check initially reported seven,
including `minecraft` and `neoforge`, because the regex matched every `modId = "..."` in the toml
including `[[dependencies]]` blocks. Provided modIds are only those declared inside `[[mods]]`.
`tools/add_content_mods.py` and `add_kewz_mods.py` share the same loose pattern in their
`installed_ids()` - harmless there, since they only test membership of real mod names, but it
should not spread.

### Recommendation, and why not right now

Connector is the high-leverage move and should be tried before any hand-porting. But it is beta
software that rewrites Fabric mods at load time, and **item 59's P0 hang fix is still
unverified**. Stacking an experimental loader bridge on top of an unconfirmed fix would make it
impossible to tell which change caused whatever happens next.

Order: confirm the world load is sane -> add Connector + Forgified Fabric API alone and confirm
the pack still loads -> then add the Fabric mods in one batch -> `validate_instance.py` between
each step, since it reports duplicate modIds and unsatisfied dependencies without a launch.

`modernlights` stays worth hand-porting regardless, as the one case where the port is cheaper
than the dependency.

## Connector installed, with the Fabric-only mods it enables (item 62)

Done as ONE reversible unit, because the pack is being batch-tested by someone away from the
machine and three unverified changes are now stacked: the item 59 hang fix, the item 60 biome
mods, and this. `tools/connector_experiment.py --remove` backs out exactly these ten jars and
nothing else, refusing to delete any whose sha1 has changed since install.

| | |
|---|---|
| Sinytra Connector | 2.0.0-beta.17+1.21.1 |
| Forgified Fabric API | 0.116.15+2.3.6+1.21.1 |
| modernlights | 3.0.0-beta1 (193 items) |
| pokeblocks | 1.5.0-1.21.1 (360 items) |
| cobblecuisine | 2.2.0-alpha1 (175 items) |
| lumymon | 0.6.6 (213 items + 2 biomes) |
| casinorocket | 1.0.0 (the base mod) |
| casino-rocket-additions | 1.0.2 (98 items) |
| cobblemon-recall-beams | 0.1.0-onecolor (31 items) |
| cobblepcenhanced | 1.7.5 |

**The predicted collision did not happen.** Item 61 flagged four `fabric_*` modIds provided on
both sides; JarJar resolved all four by version exactly as it is supposed to. Instance validates
at **314 jars / 369 modIds / 0 duplicate modIds / 0 conflicts**, with the JarJar-provided count
rising 38 -> 79. So Connector was structurally free; what remains is runtime risk only.

`casinorocket` was not in the original plan - the first install run surfaced
`casino-rocket-additions` requiring a base `casinorocket` that nothing provided. It is Fabric-only
too, so Connector carries both or neither.

### A checker that invented six failures, fixed before it could mislead

The script's first dependency pass compared each Fabric jar's `depends` against **Forgified
Fabric API only**, and reported six jars as having unprovided dependencies: `cobblemon`,
`geckolib`, `cobbledollars`. Every one of those is installed here as a NeoForge mod, and
Connector resolves a Fabric mod's dependency against a NeoForge mod of the same modId - so the
comparison was against the wrong set. Widened to every modId the instance provides (NeoForge
`[[mods]]` blocks, `fabric.mod.json` ids and `provides`, and anything nested), after which all
eight resolve and the one genuine miss - the Casino Rocket base mod - stands out instead of
hiding among five false ones.

That is the third variant of the same mistake in this file, after `check_api_drift`'s
`java.lang.Object` members and the `com/cobblemon/` namespace being too broad: **a dependency or
reference check is only as good as the set it compares against, and too narrow a set produces
confident noise.**

### What no check here can tell us

`validate_instance.py` reads `neoforge.mods.toml`, and a Fabric jar has none - so its PASS
proves the NeoForge half is still consistent and says nothing at all about these eight mods. The
Fabric-side check proves their declared dependencies exist. **Neither can tell whether
Connector's class-load transformation actually works**, and Connector is beta software that
rewrites Fabric mods in a pack with roughly forty mixin mods. Only a launch settles it.

### If the batch test fails, the order to bisect in

1. `python tools/connector_experiment.py --remove` - drops Connector, FFAPI and all eight Fabric
   mods. If the pack is healthy after this, the remaining suspects are small and separable.
2. Revert item 59's four config values (`showTmRecipes`, `showTmEntries`, `emojiReplacement`,
   `short_emoji_replacement`) - those only ever *reduce* work, so they are the least likely
   cause of a new failure but the easiest to undo.
3. Remove Terralith, Cliffbranch, Serene Shrubbery (item 60). Terralith is the one with
   worldgen reach, so a world-load failure points here before anywhere else.

Logged in this order deliberately: most-likely-culprit and largest-blast-radius first.

## The remaining 13 namespaces, closed by copying Kewz's own jars (item 63)

Item 60 listed 11 namespaces that "resolved to nothing on Modrinth" plus 2 with no 1.21.1 Fabric
build, and warned that NOT FOUND is not the same as nonexistent. It was not: searching for each
**namespace inside every archive in his mods/** identified the real jar for all thirteen.

| namespace | items | his jar | note |
|---|---|---|---|
| moarconcrete | 160 | `moar-concrete-1.3.1.jar` | on Modrinth as `moar-concrete`, no loader tags |
| megastorm | 70 | `megastorm-1.6.0.jar` | not on Modrinth |
| terracottastairs | 51 | `terracotta-stairs-1.1.jar` | |
| camping | 46 | `camping-fabric-1.21.1-2.1.4+kewz.nobackpackkey.jar` | **kewz-patched** |
| cobbleversebadges | 40 | `CobbleverseBadges-1.3.jar` | |
| conveyorbelts | 20 | `conveyor-belts-[MC1.21.1]-1.9.4.jar` | |
| faismythicalmonstrosities | 15 | `fais-mythical-monstrosities-0.1.8.3+kewz.noreload1.jar` | **kewz-patched** |
| villager-news-addon-port | 12 | `villager-news-addon-port-1.3.5+1.21.1-kewz.lines11.jar` | **kewz-patched**, 60 MB |
| playingcards | 10 | `playingcards-fabric-1.21.1-2.0.2 (1).jar` | |
| cobblecoop | 5 | `cobblecoop-1.5.1-fabric+kewz.cd181.jar` | **kewz-patched** |
| cobblemonbattlepositions | 4 | `cobblemon-battle-positions-1.1.3.jar` | |
| cobbledollars_villagers_overhaul_rca | 1 | `...-rca-fabric-0.4.0+kewz.cd181.vf4.jar` | **kewz-patched** |
| ultro_personalitytest | 1 | `ultro_personalitytest-0.0.5-1.8.1-A+kewz.initfix1.jar` | **kewz-patched** |

**Six carry a `+kewz.` tag**, so no upstream copy of that build exists anywhere - searching
harder would never have found them, which is why the earlier "not found" needed to stay on the
list instead of being written off.

**And with Connector already installed, these load as-is.** They were copied out of his instance
rather than ported or re-sourced. His instance stays read-only: copying out is the one operation
the standing rule permits, and nothing was written to it.

All thirteen pass the Fabric dependency check against everything the instance provides.

### One jar needed repairing: invalid JSON that Fabric tolerates

`CobbleverseBadges-1.3.jar`'s `fabric.mod.json` contains **literal newlines inside a JSON string
value** (its multi-paragraph `description`). That is invalid JSON; Fabric Loader's own parser
accepts it, which is why it runs fine on his pack, but Connector translating
`fabric.mod.json` -> NeoForge metadata might not, and the failure mode would be the mod silently
not loading - or worse, taking Connector's whole pass down with it.

Our copy was rewritten with the control characters escaped and nothing else changed: same 147
entries, re-read afterwards to confirm it now parses strictly. Its declared dependencies
(`fabricloader`, `minecraft`, `java`, `fabric-api`) are all satisfied. The untouched original is
kept at `reference/original-jars/CobbleverseBadges-1.3.jar.orig`, deliberately **outside**
`mods/` so no loader can pick up a `.jar.orig`.

### State of the instance

    327 jars   370 modIds   79 via JarJar   0 duplicate modIds   0 conflicts
    458 config files parsed, 0 malformed

The experiment manifest now covers **23 jars**, all removable with
`python tools/connector_experiment.py --remove`.

### Parity scoreboard

Of the 1,566 items Kewz's server had that we did not (item 58), the route is now:

| | items |
|---|---|
| recovered by NeoForge builds (Serene Shrubbery) | 57 |
| recovered via Connector from Modrinth Fabric builds | ~878 |
| recovered by copying his own jars | ~335 |
| **unaccounted** | **~300** (the long tail of 1-item namespaces and anything the item-count proxy miscounts) |

Plus **127 biomes** from Terralith and Cliffbranch, and 2 more from lumymon. Every item namespace
his server registers that we lacked now has a jar in the instance.

**None of this is verified in game.** Four unverified changes are now stacked - item 59's config
fix, item 60's three mods, item 62's Connector bridge, and item 63's thirteen copied jars - and
the bisect order in item 62 is the one to follow if the batch test fails.

## The AI voice work, and the measurement that had been wrong all along (item 64)

Asked how we would replicate Kewz's custom AI voice work, and whether it is even visible. It is -
in the `sound_event` registry of the item-58 dump, which carries **6,672 entries** against
vanilla's ~1,800.

### What the voice work actually is

| namespace | sound events | where it lives |
|---|---|---|
| **villager-news-addon-port** | **3,055** | `assets/.../sounds/voice/` - 3,055 syllable samples (`ba`, `baa`, `bab`, ...), **61.4 MB** |
| cobblebase | 996 | `pokemon.<species>.cry`, shipped as 996 `.ogg` INSIDE the jar |
| sounds | 208 | |
| cobblemon | 207 | |
| immersive_melodies | 88 | |
| cobblemonminigames | 87 | |

The villager-news bank is a **phoneme set**: the mod synthesises arbitrary villager speech by
concatenating syllable samples, which is why there are three thousand of them and why the jar is
60 MB. His build is tagged `+kewz.lines11`, so he has extended it - and since that jar was
already copied in item 63, **we have the entire thing**.

The 996 Pokemon cries needed nothing: they ship inside the cobblebase jar, and our 2.0.1 jar
contains exactly the same 996 `.ogg` files as his 2.0.0. `cobble-music-updater` (288 MB in his
instance) turned out to be an updater utility - `.exe`, `.ps1`, `.sig`, logs - not audio.

He does **not** run Cobblemon Vocalized; no `vocalized` namespace appears in any registry. The
only reference to it anywhere is cobblemonraiddens' optional compat classes, which is what made
`check_api_drift` report four "deleted Cobblemon classes" until `OWNER_PREFIX` was narrowed
(item 53).

### A flaw in every parity measurement before this one

Chasing the audio exposed it. Item 58 measured the gap off the **`item` registry**, which cannot
see a mod that registers no items. `presencefootsteps` (455 sound files) and
`leahs-immersive-thunder` are real mods we lacked and were invisible to every previous pass.

`tools/registry_gap.py` reads **all 145 registries**, unions the namespaces, and subtracts
everything our instance provides - and reports which registries each remaining namespace appears
in, because that is what identifies the kind of mod: `sound_event` alone means audio,
`worldgen/biome` means terrain, `item`+`block` means content.

    first run   12 namespaces / 95 ids missing
    after copying 6 more of his jars       7 / 55
    after lavender + narrowing IGNORE      3 / 40

### Closed in this pass

Six more jars copied out of his instance (Connector carries them): `cobblemon_beams` 1.1.0
**kewz-patched**, `ImmersiveThunder`, `cobblemon-additions`, `pokebelt` **kewz-patched**,
`nethermap`, `lavender` **kewz-patched**. Plus the **22 resourcepacks** he had and we did not -
50 MB, mostly cosmetic, but including **Vanilla Mashup** which supplies 372 replaced vanilla
sounds. Resourcepack count now 103 = 103.

**A mistake corrected:** `RecallBeams-0.1.0-onecolor.jar` had been installed off Modrinth for the
`cobblemon_beams` namespace. It is an unrelated mod - his namespace comes from his own
`cobblemon_beams-fabric-1.1.0+kewz.fabric1.jar`. The Modrinth jar was removed and his copied in.
Fuzzy slug matching found a plausible wrong answer, exactly the risk `add_content_mods.py`
flags with its `(fuzzy match: ...)` annotation.

### The three that remain, and why none is a shopping item

| namespace | ids | why |
|---|---|---|
| `subtle_effects` | 29 | **not in any client jar, even nested** - a server-side mod, uncopyable from here |
| `lootify` | 5 | same - server-side |
| `emi_letsdo_compat` | 6 | **deliberate.** EMI is excluded from this pack on purpose, having NPE-looped world creation alongside JEI |

And two namespaces were removed from the report as false gaps rather than closed:
`porting_lib` and `team_reborn_energy` exist only inside the **Fabric** builds of sophisticatedcore,
oritech, ftb-quests and poke-power. Our NeoForge builds of those same mods use NeoForge's own
capability and energy APIs, so those namespaces cannot exist on our side - a loader difference,
not a gap. `brigadier` is Minecraft's own command library.

### Where parity stands

    332 jars   370 modIds   0 duplicate modIds   0 conflicts
    audio      his 3,969 MB   ours 3,946 MB   (99.4%)
    registries 145 namespaces his side, 3 unmatched - 2 server-side, 1 deliberate
    biomes     214 his, Terralith + Cliffbranch + lumymon now installed
    resourcepacks 103 = 103

Everything his **client** registers that we lacked now has a jar here. What is left is the
server-side half that no client can see (item 56) - and `subtle_effects` and `lootify` are the
proof that it is still there.

**None of it verified in game.** Five unverified changes are stacked now; the item-62 bisect
order still applies, with item 63/64's copied jars removed by the same
`connector_experiment.py --remove`.

## MythsAndLegends force-spawn: guarded, not ported (item 65)

The last unhandled API drift from item 53, and the only one that could not be a redirect.

`ForceSpawningUtils.forceSpawnInternal` is built on Cobblemon's **old spawning pipeline** -
`PlayerSpawner.getMatchingSpawns`, `PlayerSpawner.chooseBucket`, `SpawnDetail.getBucket`,
`BestSpawnerConfig.getBuckets`, and the `api/spawning/SpawnBucket` class itself. Cobblemon 1.8
renamed none of it: it **replaced the pipeline** with `SpawningZoneInput`, `SpawningSelector`,
`FlatSelector` and `SpawnSelectionData`, and deleted `SpawnBucket` outright - verified absent
from the whole 1.8.4 jar.

**Reach, which decided the priority:** `forceSpawnInternal` is called from `KeyItem`,
`ZygardeCubeBundleItem` and the mod's commands. A key item's entire purpose is to force-spawn a
legendary, so using one is a `NoClassDefFoundError`. MythsAndLegends 1.9.0 is the newest build
and still ships it.

### Why a guard rather than a port

Bridging a removed *method* is a `@Redirect`. Bridging a removed *pipeline* means reimplementing
"pick a spawn matching this key item" against a selection model that changed shape - a feature
reimplementation that cannot be verified without using a key item in game. Writing a few hundred
speculative lines into a path that currently throws would trade a loud failure for a silent
wrong one.

`MythsForceSpawnMixin` instead cancels at HEAD when the deleted class is absent, returning
`InteractionResult.FAIL` and telling the player why rather than failing mutely - a key item that
does nothing and says nothing reads as a lost item.

Three facts make this safe and narrow:

* **Every reference to the dead API is inside `forceSpawnInternal` and its one lambda.** Checked
  per method: the public entry points, `executeSpawnAction` and `isSpawnDetailForKeyItem` are all
  clean. Cancelling at HEAD means the broken bytecode never executes.
* **The rest of the mod is untouched** - items, blocks, structures and ordinary datapack-driven
  legendary spawns all still work. Only the force-spawn shortcut is disabled.
* **It is self-disabling.** The check is a `Class.forName` on `SpawnBucket`, cached tri-state. If
  MythsAndLegends is ever rebuilt for 1.8, or a Cobblemon build restores the class, the lookup
  succeeds and the original method runs untouched.

Binding verified before calling it done: the exact descriptor
`(Level, ServerPlayer, String, Z, Z, CommandSourceStack, ItemStack)InteractionResult` matches
**once** in the target, the method is `private static` so the handler is too, and `SpawnBucket`
is confirmed absent so the guard actually trips.

`hubapidrift` now carries seven mixins. Instance validates at 332 jars / 370 modIds / 0 conflicts.

### Worth knowing: this was never a parity item

Kewz's server **does not run MythsAndLegends at all** - zero ids under that namespace across all
145 registries. His legendary content is `legendarymonuments` (121 ids), `cobblemonraiddens` (60)
and `faismythicalmonstrosities` (29), all of which we now have. So MythsAndLegends is our own
choice, and the question of whether to keep carrying a mod whose headline mechanic is disabled is
a content decision rather than a compatibility one. Flagged, not decided.

## Both Cobblebase fixes were evaporating every session (item 66)

Caught from an offhand remark: *"I start a new test world every time I open an instance as is
anyway."* Item 54's two fixes are stored **per world** -
`<world>/cobblebase_general.json` and `<world>/cobblebase_job_overrides.json`. A fresh world each
session meant **both were being thrown away on every launch**, and the entire 1.3.0 balance pass
came straight back: harvester at 60s instead of 10s, the twelve finders at 300s instead of 240s,
and every active job's radius clamped to 10 instead of 24.

The file edits were correct and almost worthless. Two mixins move them to a level that survives.

### `PastureRangeDefaultMixin` - changes the compiled default

`GeneralSettings.load` returns early when the world file is absent, leaving the Kotlin
default-argument constructor's values. `@ModifyConstant` on that synthetic constructor,
addressed by its exact descriptor
(`<init>(Ljava/lang/String;ZZIIIIIILkotlin/jvm/internal/DefaultConstructorMarker;)V`), turns the
`pastureRangeMax` default from **10 into 24** - the largest `searchRadius` any active job
declares, so nothing is clamped below its own JSON value.

Right level for the fix: a world that HAS a settings file still loads from it, and an admin
moving the slider in game still wins, because both of those assign the field rather than falling
back to the default. Verified an int constant of 10 occurs **exactly once** in that constructor -
the other pushes are the discord URL, two `iconst_1`, `iconst_5`, two `iconst_0`, `bipush 6`, and
mask values 1/2/4/8/16/32/64/128.

### `JobCooldownDefaultsMixin` - seeds the twenty cooldowns via the mod's own API

**A datapack cannot do this, and I assumed it could.** `SkillRegistry` loads definitions with
`Class.getResourceAsStream("/data/cobblebase/skills/_index.txt")` - the **classpath**, not
Minecraft's resource manager - so `data/cobblebase/skills/*.json` in a datapack is never read.
Checked before writing the datapack that would have done nothing.

So it injects at `@At("RETURN")` of `JobConfigOverrides.load`, which fires on both paths (early
return when no file exists, full run when one does), and calls the mod's own
`setOverride(String, JobOverride)` for the twenty skills. Values are 1.2.0's, read from that
build's skill JSON.

Two deliberate details:

* **It only fills gaps.** Any skill already carrying an override - from the world file or set by
  an admin - is skipped, so a real decision is never stomped.
* **`searchRadius` is passed null on purpose.** For an ACTIVE job,
  `SkillRegistry.getEffectiveRadius` ignores the per-job override entirely and reads Pasture
  Range; setting it here would be a no-op that merely looked like it worked. And `enabled` must
  be `true` - false would silently disable the job.

Each `setOverride` is individually wrapped so one bad id cannot cost the other nineteen or fail
world load.

`hubcobblebase` now carries three mixins. Instance validates at 332 jars / 370 modIds / 0
conflicts.

### Lesson

**A fix written to per-world state is only as durable as the world.** Worth asking, for anything
written outside `config/`: does this survive a new save? Three things in this file are
world-scoped - `cobblebase_general.json`, `cobblebase_job_overrides.json` and
`cobblebase_pasture_settings.json` - and the first two were silently temporary for a week.

## Worlds are disposable — stop treating that as a constraint (item 67)

Said plainly because it was repeated several times before it landed, and it changed the status of
real work:

> "We are constantly working on like 16 different instances/modpacks right now, why would I try
> to use a consistent world for literally anything yet, it's all under constant construction,
> test worlds literally labeled `test` or `New World` mean absolutely nothing in any universe."

Confirmed by looking: **every save across the fleet is a throwaway.** 15 instances, 20 worlds,
all named `New World`, `New World (1)`, `test`, `Skyblock`, `One Block` or `POKE-BIOME_TESTER`.

**What this changes.** "Needs a new world" is not a caveat worth raising and never a reason to
leave something open:

* **Item 32 is closed** — it existed only to track that items 6, 7 and 8 need fresh worlds. They
  are fixed; the next world created gets them.
* **Terralith (item 60) needs no migration note.** It replaces overworld noise settings, which is
  a non-event here.
* **Items 6, 7, 8** (Lost Cities profiles, Netherbound void preset, Oceanblock `isCustom`) are
  simply FIXED, with no asterisk.

**What this does NOT change**, and the distinction worth keeping: a fix stored *inside* a world
is still worthless, because the world goes away. That is the opposite conclusion and it is why
item 66's two mixins were needed. Disposable worlds mean "needs a new world" costs nothing, and
simultaneously mean "lives in the world" buys nothing. The first was being over-reported, the
second under-reported, and both for the same reason: not having internalised how the saves are
actually used.

The stale saves are worth deleting at some point simply because loading one shows pre-fix
worldgen and reads as a bug that was already fixed — but that is tidying, not a task, and
deleting someone's saves is not mine to do unasked.

## P1 — Pokemon mob farms must be buildable (item 68, REQUESTED, not started)

> "I want true poke-mob farms to be possible. I've been fighting making it work for a month on
> Kewz's pack, and it's because of all the insanely complicated spawning rules around Pokemon,
> but I feel like we can somehow tweak all of that, whether that means a patch, or a brand new
> mod, something, that will allow me to build essentially regular mob farms that work for
> Pokemon."

A month of fighting it on his pack is the useful signal here: it is not a config someone missed,
it is the architecture. Not started, but the groundwork below came out of reading the 1.8.4
spawning API for items 25 and 65, so it is worth writing down now rather than rediscovering.

### Why vanilla farm design cannot work, as far as the code goes

**Stated as hypotheses to verify, not findings.** What is confirmed is the shape of the API; the
causal claims about farms are inference from it and each needs testing.

1. **Cobblemon spawns around the PLAYER, not from world ticking.** `PlayerSpawner extends
   BasicSpawner` owns `ticksUntilNextSpawn`, `ticksBetweenSpawns`, `tickTimerMultiplier` and a
   `tick()`, and asks for candidate positions via `getZoneInput(...)`. Vanilla farms work by
   giving the *world* a large dark volume and letting per-chunk random ticks fill it. If
   throughput here is governed by one per-player timer, **building more platform cannot raise
   the rate** - the farm is rate-limited by the player object, not by area. This is the central
   suspicion and the first thing to measure.
2. **Position eligibility is typed, not just "is it dark".** The condition classes are
   `Grounded`, `Surface`, `Seafloor`, `Submerged` and `Fishing`, each with a `...TypeSpawningCondition`
   variant. A spawn asks for a *kind of place*, so a dark box may satisfy none of them.
3. **Conditions are far richer than vanilla's light check.** `SpawningCondition` exposes
   `minX/maxX`, `minY/maxY`, `minZ/maxZ`, `biomes`, `structures`, `dimensions`, `minLight/maxLight`,
   `minSkyLight/maxSkyLight`, `canSeeSky`, `moonPhase`, `timeRange`, `markers`, `appendages`.
   `canSeeSky` and the skylight pair are the likely killers for an enclosed build.
4. **Selection is weighted and pre-filtered.** `SpawningSelector`, `FlatSelector`,
   `FlatSpawnablePositionWeightedSelector`, `SpawnSelectionData`, plus `BiomePrecalculation`,
   `BucketPrecalculation` and `SpawnablePositionTypePrecalculation`. Even a legal position may
   lose every roll if the weighting is dominated by the surrounding natural terrain.
5. **Collection may not work either.** Vanilla farms lean on mobs pathing, falling, drowning or
   suffocating. Whether Cobblemon entities behave that way - or get teleported/recalled by
   safety logic - is untested. Note cobblebase already has `enableSafetyTeleport` and
   `enableUnstickTeleport`, so *something* in this pack actively rescues stuck Pokemon.

### Investigation order when this is picked up

1. **Measure the ceiling first.** Build a plain dark platform in a test world and count spawns
   per minute against open terrain. If a bigger platform does not help, hypothesis 1 is
   confirmed and everything else is secondary.
2. **Find the cap.** Read `BasicSpawner`/`PlayerSpawner` for the per-tick spawn budget and
   `BestSpawnerConfig` for the configurable side. Some of this may be plain config.
3. **Only then decide the mechanism.** In increasing cost:
   - **Config** - if `BestSpawnerConfig` exposes the rate and position caps.
   - **Datapack** - a custom spawn pool whose conditions deliberately *want* an enclosed box
     (`canSeeSky: false`, low skylight, a coordinate box, maybe a `structures` or `markers` hook)
     so a built farm is a first-class spawn site rather than a loophole. This is the most
     promising route: it works *with* the API instead of against it.
   - **Mixin** - raise or bypass the player-centric budget, or add a spawner tied to a block the
     player places. Heaviest, and the point at which "a brand new mod" is the honest description.
4. **A farm needs a sink, not just a source** - verify Pokemon can be funnelled and killed or
   captured in bulk, and check whether the two cobblebase teleport-rescue options interfere.

### Worth knowing before designing it

Cobblemon's own `pasture` and cobblebase's job system are the mod's *intended* answer to
automation, and cobblebase's 15 block-scanning jobs (item 54) are effectively a farm already.
Whether this request means "vanilla-style mob farms specifically" or "bulk Pokemon throughput by
any means" changes the design completely - and the quote says mob farms specifically, so that is
what to build toward unless told otherwise.

## 70% of our spawnable species have no 3D model — Kewz strips them (item 69, DECISION NEEDED)

Found while checking whether item 25's generation labels could drive region-locked spawns. They
can — `gen1` covers exactly dex 1-151, nine generations, 1,091 species files, zero
multi-labelled, so the backlog's premise was right. But the same census turned up something
bigger.

| | ours | Kewz |
|---|---|---|
| species definitions | **4,971** | 1,446 |
| labelled `not_modeled` | **3,459** | **0** |
| species with spawn entries | 4,913 | 1,298 |
| of those, unmodeled | **3,459 (70%)** | **0 (0%)** |

**Roughly 70% of the Pokemon that can spawn in our pack have no 3D model**, across 6,805 spawn
entries.

### What `not_modeled` actually means — checked, not assumed

Sampled 200 of them against gravelmon's own assets: **0 have a geo model, 0 have a poser, 200 of
200 have a texture.** For contrast, 40 of 40 modeled species have a geo model. So these are dex
entries with sprites and no in-world model, which means they spawn and render through Cobblemon's
substitute fallback. Not invisible, not crashing - just not the creature they claim to be.

### It is one mod, and he solved it by stripping

| jar | species | unmodeled |
|---|---|---|
| ours `gravelmon-neoforge-4.0.0-Alpha.8.jar` | **3,561** | **3,468** |
| his `gravelmon-fabric-4.0.0-Alpha.7+kewz.r1047.balls1.c182r1...jar` | **47** | **0** |

Same mod, same version family, cut from 3,561 species to 47 - the modeled ones. And he does it
everywhere: `silents-minemons-4.4.2+kewz.**nomodel1**`,
`cobblemon-horizon-mons-1.0.2+kewz.**newonly1**`, `SpaceworldMons-4.0+kewz....**strip1**`. Every
other species-bearing jar in his pack reports zero unmodeled.

This is the generalised form of the "`gravels_extended_battles` content stripping — user's call"
item that has been sitting in this file.

Note it is NOT `kewz-gravelmon-scrub.zip`, which we already ship: that pack is the custom-TYPE
scrubber (109 TMs, 2 tags, 1 species), nothing to do with models.

### Three options, and this is a content call rather than a bug fix

1. **Adopt his stripped jars.** Exact parity and the least work - and Connector now runs his
   Fabric builds, so they can be copied like item 63's thirteen. Costs: removes 3,468 species
   outright, and his gravelmon is Alpha.7 against our Alpha.8.
2. **Keep them, stop them spawning.** Generate a datapack overriding the ~6,805 spawn entries of
   `not_modeled` species to empty, leaving the species obtainable by other means and fully
   present in the dex. Mechanical, reversible, deletes nothing - and the `not_modeled` label
   makes the set trivially selectable. **This is the option I would build** if asked, because it
   is the only one that is reversible and keeps the dex intact.
3. **Leave it.** Defensible if the goal is the widest possible dex and the substitute model is
   acceptable in the wild.

**Not acted on.** Removing or silencing 3,459 species is not a call to make unattended, and
nothing here is broken - it is a question of whether 70% modelless wild encounters is the
intended pack.

### Also worth recording: item 25's blocker is the fakemon, not the labels

Region-locking by generation works for the 1,091 canonically-labelled species. The other 3,966
carry no generation label at all - they carry their source-pack labels instead (`fakemon` 1594,
`instagram` 818, `solarlightlunardark` 357, `atlas` 265, `deneb` 261, `sage` 243, `uranium` 154,
`kuria` 142 and so on). Those are usable as pseudo-regions if wanted, but which continent a
fakemon pack belongs to is an authoring decision with no data behind it. **If option 1 or 2 above
is taken, most of that problem disappears** - the region project only has to place species that
are actually modeled.

And `SpawningCondition` supports `minX/maxX/minY/maxY/minZ/maxZ` natively, so once the 11 boxes
from item 24 exist, the region lock is pure datapack generation with no code at all.

## Unmodeled species stripped — modeled-only roster (item 69, DONE)

Decision: *"stick to his method, strip them down to only modeled ones, no point in a Dex entry
for something I can't actually see and won't care to catch, I'm more interested in the real mons
anyway, fakemons being missing is a non-issue."*

`tools/strip_unmodeled_species.py` removes every species labelled `not_modeled` and its spawn
entries, from **our** jars rather than by adopting his.

| | before | after | Kewz |
|---|---|---|---|
| species defined | **4,971** | **1,518** | 1,446 |
| labelled `not_modeled` | 3,459 | **5** (evolution chains) | 0 |
| species with spawn entries | 4,913 | 1,455 | 1,298 |
| of those, unmodeled | **3,459 (70%)** | **0** | 0 |

`gravelmon` went 3,561 species -> 98. We land slightly ahead of his 1,446 because our Alpha.8
has more modeled species than his Alpha.7, which is the right side to be on.

### Why our jars rather than his

His are Fabric, a version behind, and carry his pack's own edits. Stripping ours keeps the newer
build, keeps a core content mod native on NeoForge instead of routed through Connector, and makes
exactly the removal intended rather than inheriting someone else's. Originals are in
`reference/original-jars/`; `--restore` puts them all back.

A datapack was considered and rejected: a datapack REPLACES a species file rather than merging,
so hiding 3,459 species means emitting 3,459 complete species definitions - a fork of the same
data by another name. `Species.implemented` would hide them from the Pokedex GUI but it is not
established that it stops spawning, and the ask was gone rather than hidden.

### Three bugs in this tool, all caught by its own output

1. **The keep-set was not a transitive closure.** It protected species a MODELED one points at,
   but not what *those* point at - leaving `virilis` in while dropping its target `lupercalis`,
   and the same for two more chains. Now walks the whole reachable graph from the modeled set.
2. **Names needed normalising, and then normalising broke the labels.** References use the
   showdown id form (`mimejr`, `kommoo`) while `name` keeps punctuation (`Mime Jr.`,
   `Kommo-o`), so plain lowercase reported **twenty** dangling references that were all vanilla
   species sitting right there. Adding `norm()` fixed that and immediately broke the label test,
   because it strips underscores and `not_modeled` became `notmodeled` - the tool then reported
   **0 unmodeled out of 4,971**, which was absurd enough to catch instantly. Labels now compare
   with plain lowercase, names with `norm()`.
3. **A Windows file lock.** `prismlauncher.exe` holds transient handles on mod jars for its mod
   list, so `os.replace` failed on one jar mid-run. Now retries, then falls back to rewriting
   bytes in place, and always removes the `.tmp`.

### Verified afterwards

    dangling evolution refs : 4 total — all 4 PRE-EXISTING, 0 caused by the strip
    orphaned spawn entries  : 8 — all pre-existing
    instance               : 332 jars, 370 modIds, 0 conflicts, VALIDATION PASSED

The pre-existing ones are upstream data bugs: `cerebug`, `iotlander`, `salsei`, `prodifry`,
`gallowgourd`, `jesteratus`, `pumpkit` and `zombark` are referenced by spawn files and evolutions
but **were never defined even in the unstripped jars** - confirmed by checking the restored
originals before applying. Not ours, not introduced here, and left alone.

`evolotto -> random` is excluded by name: gravelmon's Evolotto evolves into a random species and
`random` is a keyword, not a dangling reference.

### Knock-on effect

Item 25 (region-locked spawns) gets much easier. The blocker was 3,966 species with no generation
label and no principled region; the survivors are overwhelmingly the canonically-labelled ones,
so the region project now only has to place species that actually exist in 3D.

## Connector retires most of the port backlog (item 70)

Items 41, 43 and 52 costed **porting** Kewz's Fabric patches to NeoForge class by class. With
Connector installed (item 62) there is a third option those items never considered: where his
patched jar is the **same version** as our unpatched one, run his instead of rebuilding his work.

Compared every mod still carrying an unported patch:

| mod | his | ours | decision |
|---|---|---|---|
| catchrate_display | 2.12.3 `+kewz.grav2.kit1` | 2.12.3 | **SWAPPED** |
| cobblemon_battle_extras | 1.13.45 `+kewz.1.8.stage3.cd181` | 1.13.45 | **SWAPPED** |
| grassiergrass | 1.4.5 `+kewz.drawbatch1` | 1.4.5 | **SWAPPED** |
| cobblebase | 2.0.0+1.7.0 `+kewz.ui1.fps1` | **2.0.1+1.8.0** | no - ours is newer, and 2.0.1 IS the Cobblemon 1.8 hotfix |
| ridetraining | 0.4.1 `+kewz.keys1` | **0.4.2** | no - ours newer; his keybind half is already reproduced in `options.txt` |
| cobbreeding | 2.3.0 `+kewz.summarypos1` | **2.4.1** | no - ours newer; his patch is cosmetic |

**A swap that downgrades is a loss**, which is the whole reason the bottom three are excluded.

### What the three swaps buy, for free

* **catchrate_display** - the `GravelmonBallCompat` fork: 11 classes including a 529-line
  `SpeciesCatchRateCache` rewrite and a 2,926-line `CatchRateHudRenderer` rewrite. Item 52
  explicitly declined to port this ("a fork, not a patch"). Now simply runs.
* **cobblemon_battle_extras** - 13 patched classes plus the **6-class Kewz spectator feature**
  (`KewzSpectatorSync`, `KewzClientPokemon`, the faint/revive/team-sync mixins), which item 52
  flagged as "a feature Kewz wrote himself... should be the user's call". And his build is tagged
  `+kewz.1.8.stage3`: **`StrongBattleAIKt` is absent from it**, so he already fixed the API drift
  that item 53 found and item 62 worked around.
* **grassiergrass** - the `drawbatch` render work, which item 52 called "real work, deferred".

### Mechanics, and it is fully reversible

`connector_experiment.py` gained a `SWAPS` table. On install it copies his jar in and **moves**
ours to `reference/retired-neoforge-jars/`, recording it under `retired` in the manifest. On
`--remove` it deletes his and **moves ours back** - without that, backing the experiment out
would silently drop the mod entirely rather than reverting to the unpatched build.

    332 jars   367 modIds   0 duplicate modIds   0 conflicts   VALIDATION PASSED
    modIds provided by more than one top-level jar: 0

That last check matters specifically for swaps: leaving both loaders' builds in place would be a
duplicate modId and a hard load failure. Verified none.

### One uncertainty, stated rather than hidden

`hubapidrift`'s two battle-extras mixins now target a mod loaded **through Connector** rather
than natively. Whether NeoForge Mixin applies to Connector-transformed Fabric classes is not
something I can confirm without a launch. Both are `require = 0`, and
`BattleExtrasDamageMixin`'s target instruction no longer exists in his build anyway, so the
worst case is two silent no-ops rather than a failure. If the swap sticks, both mixins become
redundant and should be deleted rather than left to rot.

### Remaining port work after this

Genuinely small: `cobblebase` GUI (15 MOVED classes, and ours is newer so this is a port or
nothing), `ridetraining`'s gutted `SummaryScreenMixin` paired with `cobbreeding`'s `summarypos`
(one conflict he resolved in two places), and `gravels_extended_battles` content stripping -
which, after item 69, is the same question already answered for the fakemon and probably wants
the same treatment.

## GEB was 22 releases behind, and now there is a tool watching for that (item 71)

Found while evaluating whether to swap in Kewz's `gravels_extended_battles`. His is
**Alpha.16**, ours was **Alpha.15** - but **Alpha.37** was published for NeoForge 1.21.1 on
2026-10-29. So the swap would have been a *downgrade relative to what we could simply install*,
and the right move was an upgrade neither pack had.

Twenty-two releases of a core battle mod - types, moves, abilities, held items - and nothing in
this project was watching for it.

### Upgraded to Alpha.37, checked first

| check | result |
|---|---|
| what depends on GEB | only `gravelmon`, range `[2.0.0-Alpha.15,)` - satisfied |
| Alpha.37's own deps | Cobblemon `[1.8.0,)` (we run 1.8.4) and Architectury (13.0.11) |
| `types.png` | still 1116x36 = **31 icons**, so `hubtypesheet` and `hubraidtypes` stay correct |
| `check_api_drift.py` | **ALL RESOLVE** - 204 Cobblemon references, 0 unresolved |
| instance | 332 jars, 367 modIds, 0 conflicts, VALIDATION PASSED |

Old jar retired to `reference/retired-neoforge-jars/` rather than deleted.

**Not swapping to his GEB was the right call for a second reason**: his Fabric jar carries 367
classes against our 106, which is a large structural difference for the same mod, and GEB is core
battle mechanics rather than a HUD tweak - a much bigger bet through Connector than the three
swaps in item 70.

His `notypes` tag turned out not to mean what it sounds like: both jars ship the identical
1116x36 31-icon sheet, and his `fightorflight` carries `sheetfix` (648 -> 1116) which only makes
sense WITH 31 types. He strips custom-type *forms*, via `kewz-strip-custom-type-forms.zip` and
`kewz-gravelmon-scrub.zip` - **both of which we already ship.** So that half of the GEB question
was already closed.

### `tools/mod_staleness.py`

Report-only. Each jar's sha512 identifies its exact release on Modrinth, then counts how many
newer NeoForge 1.21.1 releases exist.

    332 jars:  257 up to date   28 behind by 1+   23 unresolvable   24 skipped

Only four are more than two releases back:

| mod | installed | newest | behind |
|---|---|---|---|
| fancymenu | 3.8.1 | 3.9.14 | **10** |
| CameraOverhaul | 2.0.0 | 2.1.2 | 8 |
| moonlight | 3.7.2 | 3.8.2 | 3 |
| sophisticatedcore | 1.5.23.2446 | 1.5.31.2460 | 3 |

**None upgraded, deliberately.** FancyMenu is the one to be careful with: this project has
authored FancyMenu layouts (item 13, the gothic hall main menu), and a ten-version jump in a GUI
layout engine is exactly the kind of change that silently breaks them. The other three are low
risk and low value, and bundling them into a batch that already carries six unverified changes
would only make a failure harder to attribute.

### The guard that makes the tool safe to trust

**A jar whose hash does not resolve must never be read as upgradable.** It correctly refused to
suggest anything for:

* **LOCALLY MODIFIED** - `gravelmon`, `SpaceworldMons`, `lasers-fakemon`, `silents-minemons`
  (stripped in item 69) and `CobbleverseBadges` (manifest repaired in item 63), detected by name
  against `reference/original-jars/`. **Upgrading gravelmon would have restored 3,468 unmodeled
  spawning species** and silently undone that work - the single most valuable thing this guard
  prevents.
* **Kewz builds** - 13 jars with `+kewz.` in the name, which exist nowhere upstream at that
  build, so replacing one loses his patch.
* **our own** - the 8 `hub*` mods from `build_mod.py`.

The 23 unresolvable ones are mostly Fabric jars now running through Connector, correctly reported
as "installed release is not a NeoForge 1.21.1 build" rather than as out of date.

## Fleet check and The Hub's staleness (item 72)

All thirteen NeoForge instances validated after a session spent almost entirely inside Cobblemon:

| instance | jars | | instance | jars |
|---|---|---|---|---|
| Cobblemon NeoForge | 332 | | Netherbound | 124 |
| The Hub | 257 | | Caveblock / Oceanblock / One Block / One Chunk / Skyblock | 125 each |
| Survival / The Gauntlet | 166 | | Creative Forge | 140 |
| Lost Cities | 165 | | Horror | 85 |

**0 duplicate modIds, 0 missing required, 0 real conflicts, VALIDATION PASSED on all thirteen.**

### The Hub: 210 of 257 current, 39 behind

| mod | installed | newest | behind |
|---|---|---|---|
| collective | 1.21.1-8.65-fabric+forge+neo | 1.21.1-8.83 | **18** |
| jei | 19.64.0.455 | 19.70.0.469 | **12** |
| industrialforegoing | 1.21-3.6.27 | 1.21-3.6.39 | 10 |
| create-enchantment-industry | 2.4.2 | 2.5.4b | 9 |
| LibX | 1.21.1-6.0.9 | 1.21.1-6.0.15 | 6 |
| sophisticatedcore | 1.5.18.2431 | 1.5.31.2460 | 6 |
| amendments / letmedespawn / sophisticatedstorage | | | 5 |
| integrateddynamics / modonomicon / sophisticatedbackpacks | | | 4 |

**Nothing upgraded.** Three of these are load-bearing in ways a blind bump would threaten:
`collective` and `LibX` are libraries with many dependents - and **LibX is what supplies the
codec letting `{"type":"skyblockbuilder:skyblock"}` work as a WorldPreset**, which items 6-8 and
34 all depend on. `jei` is wired into the quest book and recipe viewing. The Hub also carries
authored FancyMenu layouts and a 182-quest ladder. Upgrading any of it belongs in its own
session with a launch after each step, not bundled into a batch already carrying six unverified
Cobblemon changes.

The six unresolvable are the four FTB jars (CurseForge-distributed), `twilightforest`
(CurseForge), and `pocketquests` - our own mod, correctly unmatched.

### A false alarm worth recording, and the tool bug behind it

`collective-1.21.1-8.65-fabric` looked like a **Fabric jar installed in a NeoForge instance** -
a real bug if true. It is not: the full version number is
`1.21.1-8.65-fabric+forge+neo`, the jar carries `neoforge.mods.toml`, `mods.toml` AND
`fabric.mod.json`, and Modrinth lists it under all four loaders. Entirely correct where it sits.

The report had truncated the version to 18 characters, cutting `+forge+neo` off the end and
inventing the alarm. **Version strings are now printed in full** - a truncated version is a
misleading one, and this is the second time in this file that a display choice manufactured a
finding (the first being `javap_diff`'s offset noise).

## `mixin_audit.py` — a checker behind every `require = 0` (item 73)

Ten mixins across eight `hub*` mods, every one written against a specific build of a specific
third-party jar, and every injector declared `require = 0`. That setting is right - a HUD fix
should not take the game down - but it means **a mixin that stops matching fails silently** and
the pack keeps shipping a fix that never happens. Two changes this session made that live: GEB
jumped 22 releases (item 71) and three mods were swapped to Kewz's builds (item 70).

For each `@Mixin(targets=...)` it resolves the class in the installed jars, checks each
injector's method exists, and looks for the `@At` member or `@Constant` value in that method's
bytecode. Verdicts: **LIVE**, **NO POINT** (method there, instruction gone - a silent no-op),
**NO METHOD**, **NO CLASS**, and **N/A** where the mod is not installed in that instance.

### Result, and the one real dead mixin

    Cobblemon NeoForge:  LIVE 19   dead 0   N/A 3
    The Hub:             LIVE 2    NO CLASS 2   N/A 9

**`BattleExtrasDamageMixin` was dead and is deleted.** Swapping `cobblemon_battle_extras` to
Kewz's `+kewz.1.8.stage3` build removed `StrongBattleAIKt` entirely - he had already relocated
that call - so our redirect could never bind. Dropped from the mixin config, source kept in
`reference/removed-mixins/`, `hubapidrift` rebuilt at six mixins. Exactly the redundancy item 70
predicted and said "should be deleted rather than left to rot".

`BattleExtrasDisplayNameMixin` stays: it is LIVE against his build too, so that drift is still
his as well as ours.

**The Hub turned up something separate:** `hubclientperf` is installed there, but two of its four
mixins - `ClientDistributionUtilsMixin` and `ETFEntityRenderStateMixin` - report NO CLASS,
because the mods they target are not in The Hub. That mod was benchmarked at 235x and copied to
every instance; half of it is inert in at least one of them. Harmless, but it means the 235x
figure describes Cobblemon, not the fleet. Logged, not changed.

### Five bugs in this tool, and four of them invented failures

The first run flagged six mixins. **Four of the six were the tool.** Recording all five because
the pattern is now unmistakable in this file:

1. The javap signature regex demanded the line end in `);`, so any method with a `throws`
   clause was invisible - `registerMoveTemplate(JsonObject) throws
   ReflectiveOperationException;` reported NO METHOD while sitting right there.
2. Numeric constants were compared as source text, but javap renders float `0.0` as
   `fconst_0`, so `@Constant(floatValue = 0.0F)` never matched.
3. An `@At target=` is an `owner;name(desc)` string assembled from concatenated literals;
   searching for the whole mangled string found nothing.
4. `<init>` targets, which javap prints as `ClassName(...)`, never matched `<init>`.
5. Then fixing (3) by matching the member NAME alone created the **opposite** error - a false
   LIVE. `BattleExtrasDamageMixin` redirects `StrongBattleAIKt.getDamageMultiplier`; the
   replacement jar calls an identically named method on `AIUtility`, so the name matched and the
   mixin was declared live when it cannot bind. Fixed by requiring owner AND name on the **same
   bytecode line**, which is how javap writes an instruction comment.

Field targets needed the opposite treatment: javap may omit the owner for a same-class field
access, so `hubnospin`'s `PlayerThread;kill:Z` is matched on the field name alone.

**A checker that invents four failures out of six is worse than no checker**, and the only reason
it got caught is that each flag was chased into the bytecode instead of being believed. The rule
this file keeps relearning: verify the checker against a known answer before trusting it on an
unknown one.

## The 8 "unresolved" Kewz jars: 6 superseded, 2 at parity (item 74 — closes item 22)

`kewz_patch_diff` left eight jars unresolved because the **upstream version his patch was based
on was never published on Modrinth**, so there was nothing to diff against. Connector makes that
question moot: what matters is not what his patch contains but whether his build beats ours.

| mod | his | ours | verdict |
|---|---|---|---|
| more_cobblemon_tweaks | 1.3.3 | **1.3.6** | we are ahead |
| companion_bonds | 1.2.1 | **1.4.0** | we are ahead |
| cobblemonintegrations | 1.1.7 | **1.1.8** | we are ahead |
| papi | 1.2.1 | **1.3.0** | we are ahead |
| zamega | 1.7.7 | **1.8.2** | we are ahead |
| gravelmon | 4.0.0-Alpha.7 | **Alpha.8**, and stripped (item 69) | ahead twice over |
| cobblemon_alatia | 1.9.2 `+kewz.dex1` | 1.9.2 | **parity** |
| fancymenu | 3.8.1 `+kewz.mcefmemo1` | 3.8.1 | **parity** |

**Six of eight are superseded** - the same "probably superseded upstream" category item 42
established, now confirmed by version rather than by hash-diffing classes. Nothing to port.

The two at parity are deliberately left alone:

* **cobblemon_alatia** - his `+kewz.dex1` is a dex-registration fix at the identical version, so a
  swap is a real if small gain. Available whenever wanted; not added, because the pack already
  carries six unverified changes and this does not earn a seventh.
* **fancymenu** - his `+kewz.mcefmemo1` is an MCEF memory fix, also at parity. **Do not swap
  this one.** FancyMenu is the layout engine behind the authored main menu (item 13) and the
  pack is already ten releases behind upstream (item 72); changing its loader as well is the
  worst possible way to find out whether the layouts survive.

`gravelmon` is the one where swapping would be actively destructive: his is a release older AND
ours has had 3,454 modelless species cut out of it. `mod_staleness.py` already refuses to suggest
it; worth noting here too since this table is where someone would look.

## The summary-screen "conflict" is not a mixin conflict (item 75)

Item 52 read Kewz gutting `ridetraining`'s `SummaryScreenMixin` from 307 lines to 60 alongside
his `cobbreeding` `summarypos1` patch, and inferred "one conflict he resolved in two places".
Checked properly, both mixins do target the same class - 
`com.cobblemon.mod.common.client.gui.summary.Summary` - but **different methods**:

| mod | mixin | injects into |
|---|---|---|
| ridetraining | `SummaryScreenMixin` | `render` |
| cobbreeding | `PokemonSummaryMixin` | `init`, `switchSelection` |

Non-overlapping, neither an `@Overwrite`, so **Mixin applies both cleanly** - there is no
application conflict to resolve. What he fixed is a **layout overlap**: both draw onto the same
screen, so their widgets collide visually.

That means the deferral was right but the reason was wrong. It is not a compatibility problem
waiting to be ported, it is two mods drawing in the same place - which needs somebody to open the
summary screen and look, and cannot be settled from bytecode. Reclassified from "port" to
"cosmetic, needs a visual check", which is where `cobbreeding summarypos` already sat.

## Item 30 resolved: the jigsaw bug is real, the fix is not (item 76)

Three separate blockers stood between this project and testing jigsaw assembly. All three are now
known, and the `worldgen-jigsaw` profile in `tools/test_server.py` reproduces the defect on
demand.

### What was actually blocking it

`UNPROVEN.md` blamed unreliable console stdin. That was wrong on both counts:

1. **`--via-datapack` already solved delivery** - it runs commands from a load function, the same
   mechanism the Coliseum test uses. `say` markers prove every line executes, in order.
2. **The real blocker was unloaded chunks.** `/place` silently does nothing when the target chunk
   is not loaded, and a headless server with no players keeps only spawn chunks. Placing at
   700,700 wrote **no region file at all** - `r.1.1.mca` was simply absent. With
   `forceload add 688 688 720 720` first, it appears at **2.99 MB**, the largest region in the
   world. That absence/presence is the observable signal.
3. **Minecraft suppresses command feedback inside functions**, regardless of
   `sendCommandFeedback`. `/place` output never reaches the log, which is why the earlier attempt
   saw "no command output at all" and could not tell failure from success. `say` markers and
   region files are the evidence; command output is not available on this path.

### The defect is real

    [lithostitched]: Couldn't find template pool reference: minecraft: (Jigsaw block location: 704, -10, 718)

**46 per run**, every one the bare `minecraft:` malformation from those four `.nbt` files. So they
are NOT inert - on the assembly path they fail to attach their jigsaw pieces, meaning the
pagoda's burned towers and turnback_cave's connectors silently never generate. WARN level, the
structure still builds, the content is quietly missing.

### The mod does not fix it, and the first measurement said it did

With `hubworldgenfix` installed the count dropped 46 -> 32, which reads like a 30% win. **It was
noise.** Jigsaw assembly is random, so the same configuration was run three more times:

| run | mod | warnings |
|---|---|---|
| 1 | absent | 46 |
| 2 | present | 32 |
| 3 | present | **58** |
| 4 | present | 39 |

A run *with* the mod produced more warnings than the run without. The mod makes no measurable
difference, and it was removed from both the instance and the test server.

It targets the wrong seam: the warning comes from **lithostitched**, which resolves a jigsaw
block's `pool` from the placed block entity, not from the template at `StructureTemplate.load`
time - so repairing the string on load never reaches the value being read.

### The lesson, which this file keeps paying for

**A single before/after on a random process is not a measurement.** 46 -> 32 would have gone
into this file as a success, and installed a mixin that does nothing, if the same configuration
had not simply been run again. Anything measured against worldgen now needs **three runs per
configuration** minimum, and `UNPROVEN.md` says so at the point where someone would pick it up.

Also worth knowing from the same run: `legendarymonuments` adds **three custom dimensions**
(`reawakening_sanctum`, `distortion_world`, `hall_of_origin_world`), which is directly relevant
to item 27 wanting "real dimension machinery" - a mod already in the pack does it.

## Legendary Monuments ships 4 broken loot tables — fixed (item 77)

Noticed as background noise in the item-76 jigsaw runs and nearly dismissed as a test-seed
artifact: the server logs four

    Couldn't parse element ...loot_table]:legendarymonuments:chests/tower_spawner_dark
      - Unknown registry key in ...item]: cobblemon:black_apricorn_sprout

**It is not a test artifact.** Three Cobblemon item ids referenced by those tables exist nowhere:
not in any installed jar, and **not in Kewz's live 13,438-item server registry** either. They
were removed or renamed upstream in Cobblemon and Legendary Monuments 8.2 still points at them.

A loot table that fails to parse is **dropped entirely**, so those chests and spawners generate
completely empty.

### Bounded precisely

179 loot tables in the jar, 176 distinct `cobblemon:` item references, **3 dead**, affecting
**4 tables**:

| dead id | tables | fix |
|---|---|---|
| `cobblemon:tomato_berry` | 2 | **renamed to `cobblemon:tamato_berry`** |
| `cobblemon:black_apricorn_sprout` | 2 | removed |
| `cobblemon:blue_apricorn_sprout` | 2 | removed |

`tamato` is the real Pokemon berry and it **does** exist in the live registry - so
`tomato_berry` is a one-letter misspelling with an unambiguous target, which is the only case
here where substituting rather than deleting is defensible.

The two `_sprout` ids are deleted rather than guessed at, and that is safe for a specific
measured reason: **`cobblemon:black_apricorn` and `cobblemon:blue_apricorn` are already entries
in the very same pools.** The plain apricorns survived upstream; only the sprout items went. No
pool is left empty either - each had 9 or 10 entries and loses one or two.

### `datapacks/hub-legendarymonuments-lootfix.zip`

Four table overrides, 2.0 KB. Goes in the instance's `datapacks/`, which
`config/global_packs.toml` lists under `[datapacks] required`, so it applies to every world.

**Demonstrated, not assumed:**

    BEFORE (datapack absent) : 4 loot-table parse failures
    AFTER  (datapack present): 0
    [MinecraftServer]: Found new data pack file/hub-legendarymonuments-lootfix.zip, loading it automatically

Unlike item 76's jigsaw counts, loot-table parsing is deterministic - the tables either parse or
they do not - so a single before/after is a valid measurement here. That distinction is the whole
lesson from item 76 and it is worth being explicit about which kind of check is in front of you.

### Worth a wider sweep later

The same technique generalises: every mod's loot tables can be checked against a known-good item
registry, and the live dump from `hubregdump` is that registry. Legendary Monuments was checked
because it was already in the log; nothing says it is the only mod with dead references. Not done
yet - it needs the registry dump treated as the authority for ids our own pack registers, which
is close but not identical to his.

## Fleet-wide loot audit: Legendary Monuments really was the only one (item 78)

Item 77 fixed four broken tables found by accident in a log, and flagged that nothing proved it
was the only mod affected. `tools/loot_ref_audit.py` settles it.

    10,937 loot tables scanned, 19,501 item references judged
    1 jar, 3 dead ids, 4 loot tables that would be dropped

The three are exactly the ones item 77 already fixed. **The tool reproduces the known answer and
finds nothing else** - which is the only basis on which to believe a negative result.

### The authority problem, and the two rules it needed

Calling a reference dead requires knowing every item id the pack registers, and items are
registered in CODE - unreadable from the jars. The one real list is `hubregdump`'s capture of
Kewz's live server: 13,438 ids across 96 namespaces.

His pack is close to ours but not identical, and the first version of this tool got that wrong in
a way worth recording. Judging "namespace present in his registry, id absent" reported
**275 dead ids across 14 jars** - including `megashowdownores:depthrock_dynite_ore` and
`sophisticatedstorage:acacia_storage_connector`. Those are real items, from **our** versions of
mods he runs older builds of. A shared namespace does not imply a comparable item list.

So two rules, and both are needed:

1. **Cross-check against our own jars.** An item a mod registers almost always carries
   `models/item/<path>.json`, a block model, or an `item.<ns>.<path>` lang key - 67,852 ids
   collected that way. A reference must be absent from his registry **and** show no trace in our
   jars. That alone removed 272 of the 275.
2. **Skip namespaces his registry does not have at all.** 8 of them here - `supplementaries`
   (231 refs), `rad_gyms` (46), `cobblemonpokemonbadges` (34), `adorn`, `tsfitemcore`,
   `simpletms`, `chipped`, `casino_roulette` - mods he does not run, so there is no authority to
   judge them against. Reported as unjudgeable rather than guessed at.

Tag entries are ignored throughout: `"type": "minecraft:tag"` names a tag, not an item.

**Five tools in this file have now shipped a false-positive pass first** - `check_api_drift`
(Object members, namespace too broad), `kewz_patch_diff` (four inflating bugs, one hiding),
`validate_configs` (three classes), `mixin_audit` (four of six flags were its own), and this one
(275 of 275). The pattern is consistent enough to be a rule: **a checker's first run is a draft,
and the only way to grade it is a known answer.** Here that known answer existed because item 77
had already been found the hard way, in a log.

### Limit worth stating

This is only meaningful for the Cobblemon instance. Run against The Hub the same authority would
skip nearly everything - his pack shares almost no namespaces with the tech and magic mods there
- so a clean result would mean "could not judge", not "nothing wrong". A Hub audit needs a
registry dump from a Hub world, which `hubregdump` could produce if it were ever ported to
NeoForge.

## `hubregdumpneo` — a registry authority for the NeoForge packs (item 79)

Item 78 closed with a stated limit: `loot_ref_audit.py` is only meaningful for the Cobblemon
instance, because its authority is a dump of **Kewz's** server and his pack shares almost no
namespaces with The Hub's tech and magic mods. Run there, the audit would skip nearly everything
and a clean result would mean "could not judge", not "nothing wrong". That limit is now removable.

`hubregdumpneo` is the NeoForge sibling of the Fabric `hubregdump` (item 57): same daemon-thread
poll, same shape-based member discovery, same probe-the-candidates logic, writing the same
`hubregdump/registries-<stamp>.json` and summary.

### One source, either mapping

The Fabric build must name classes in intermediary (`net.minecraft.class_310`); NeoForge runs
with Mojang names (`net.minecraft.client.Minecraft`). Rather than maintain two diverging copies
of the same reflection, each role carries a **list of candidate class names** and the first that
loads wins:

    {"net.minecraft.client.Minecraft",  "net.minecraft.class_310"}
    {"net.minecraft.core.RegistryAccess", "net.minecraft.class_5455"}
    ...

So this file would run on Fabric too if its entrypoint were swapped. Everything that made the
Fabric version safe is carried over deliberately - members found by SHAPE rather than name
(composing mappings without descriptors once resolved `Minecraft.getInstance` to a *field*), and
the ambiguous candidates probed rather than trusted (`RegistryAccess` has two no-arg `Stream`
methods, `Registry` has three no-arg `Set` methods, and reflection erases the generics that would
distinguish them).

Installed into **The Hub** only. One dump per pack is all that is needed, and adding a mod to
twelve instances the day before they are batch-tested would muddy twelve tests at once for a
file that is read once. `python tools/build_mod.py hubregdumpneo` with the profile's `instance`
changed drops it anywhere else on demand.

The Hub validates at **257 jars / 0 duplicate modIds / 0 conflicts**.

### And a real bug in `build_mod.py`, found by being the first mixin-free mod

    configs = re.findall(r'config="([^"]+)"', toml_text)
    if not configs:
        configs = ["%s.mixins.json" % PROFILE]     # <- assumed every mod has mixins

Every `hub*` mod until now carried at least one mixin, so nothing had exercised the fallback. It
invents a required config name when the `mods.toml` declares none, which meant **a mixin-free mod
could never report BUILD OK** - `hubregdumpneo` failed verification for a file it correctly does
not ship. The toml is the authority on what a mod declares; with none declared there is nothing
to verify. Regression-checked against `hubcobblebase`, whose three mixins still verify.

## cobblebase's patch is a UI reskin — port list closed (item 80)

The last unported entry from items 43/52. We cannot swap to his jar: his is **2.0.0+1.7.0**
against our **2.0.1+1.8.0**, and 2.0.1 *is* the Cobblemon 1.8 compatibility hotfix. So it was
port or nothing. Measured with `kewz_class_diff`:

| class | changed lines |
|---|---|
| BaseSettingsModal | 1952 |
| HatcheryPanel | 1932 |
| DiscoveryPanel | 1791 |
| LogsPanel | 1647 |
| BuffsPanel | 1446 |
| CobblebaseScreen | 1385 |
| ScrollbarComponent | 49 |
| SkillButtonData | **2** |
| `CobblebaseScreen$Companion`, `$initCurrentTab$3`, `$initCurrentTab$4`, `DiscoveryPanel$CoordHitBox`, `SkillsPanel$MonView`, `$SortField`, `$renderBoxedMonGrid$BoxPlan` | **0** |

**Six of the fifteen changed nothing at all.** They appear in the patch list only because
recompiling shifted their bytes - constant pool order, line numbers - which is a refinement
worth noting about `kewz_patch_diff`: a **hash difference is not a behaviour difference**, and
`javap_diff` is the filter that separates them. The real patch surface is 9 classes, not 15.

### And the two small ones say what the whole patch is

* `SkillButtonData`: **adds `public int width`** - a layout field.
* `ScrollbarComponent`: replaces vanilla `GuiGraphics.fill(...)` with his own
  `Kit.nine(graphics, "scroll_track", ...)` - nine-slice sprite drawing through a new `Kit`
  helper class.

So his `+kewz.ui1.fps1` tag is exactly what it looks like: a **cosmetic reskin** of every
cobblebase panel onto a nine-slice texture kit he wrote, plus whatever `fps1` optimises inside
it. Not a compatibility fix, not a bug fix, and it depends on a `Kit` class and sprite assets
that have no counterpart in our build.

**Verdict: not ported, and nothing functional is lost.** Porting it would mean reimplementing a
UI reskin against a *newer* version of the GUI it was written for - roughly 11,000 changed lines
of panel code to reproduce a different look. Our 2.0.1 panels work; they just look like upstream
rather than like his.

### The Kewz port workstream is now closed

Items 22, 41, 42, 43 and 52 tracked "33 code recompiles, the long pole" and then "13 mods, 59
classes". Final disposition:

| outcome | mods |
|---|---|
| **ported** as mixins | fightorflight, mega_showdown, reactivemusic, cobblemon_quests (x2), cobblemonraiddens, cobblemon_battle_tower |
| **obtained by running his jar** via Connector (item 70) | catchrate_display, cobblemon_battle_extras, grassiergrass |
| **superseded** - we are on a newer build (items 74, 80) | more_cobblemon_tweaks, companion_bonds, cobblemonintegrations, papi, zamega, gravelmon, ridetraining, cobbreeding, cobblebase |
| **declined, with reasons** | cobblebase UI reskin (this item), `gravels_extended_battles` content strip (answered instead by item 69's modeled-only roster), the summary-screen overlap (item 75 - cosmetic, needs eyes) |
| **not a parity item** | MythsAndLegends (item 65 - he does not run it) |

Nothing is left in it that is both outstanding and worth doing.

## Pokemon farms: the ceiling is `pokemonPerChunk: 1.0` — and it is all config (item 68 advanced)

Item 68 guessed the blocker was a per-player spawn timer and listed "find the cap" as step 2.
Found, statically, no launch needed. `CobblemonConfig` exposes the entire throughput chain and
`config/cobblemon/main.json` shows the live values:

| setting | live value | what it does to a farm |
|---|---|---|
| **`pokemonPerChunk`** | **1.0** | **the hard ceiling: one Pokemon per chunk, however big the platform** |
| `minimumDistanceBetweenEntities` | 8.0 | no two spawns within 8 blocks, even inside one chunk |
| `maximumSpawnsPerPass` | 8 | at most 8 per attempt |
| `ticksBetweenSpawnAttempts` | 20.0 | one attempt per second |
| `minimumSpawningZoneDistanceFromPlayer` | 16.0 | **nothing spawns within 16 blocks of you** |
| `maximumSpawningZoneDistanceFromPlayer` | 64.0 | and nothing beyond 64 |
| `spawningZoneDiameter` / `spawningZoneHeight` | 8 / 16 | the size of each candidate zone |
| `despawnerNearDistance` / `FarDistance` | 32 / 96 | despawn radii |
| `despawnerMinAgeTicks` / `MaxAgeTicks` | 600 / 3600 | 30s grace, 3 minute life |

**That is why a month of building did not work, and the reason is better than the guess.** It is
not only the per-player timer: `pokemonPerChunk: 1.0` means a 16x16 platform supports **one**
Pokemon. Vanilla farms scale by adding dark volume; here the volume is irrelevant and the chunk
count is everything. `minimumDistanceBetweenEntities: 8.0` then stops you packing a chunk, and
`minimumSpawningZoneDistanceFromPlayer: 16.0` means standing in your own farm suppresses it.

### The good news: no mod required

Every number above is in `config/cobblemon/main.json`. A farm-friendly profile is a config edit,
which is the cheapest possible outcome and was listed as the best case in item 68's plan:

| setting | suggested | why |
|---|---|---|
| `pokemonPerChunk` | 1.0 -> **8.0** | the actual ceiling; 8 per chunk makes a 3x3-chunk farm worth building |
| `minimumDistanceBetweenEntities` | 8.0 -> **2.0** | lets a chunk actually hold its allowance |
| `maximumSpawnsPerPass` | 8 -> **24** | so the per-second pass can fill the raised cap |
| `minimumSpawningZoneDistanceFromPlayer` | 16.0 -> **8.0** | a collection point can sit closer to the spawn floor |
| `ticksBetweenSpawnAttempts` | 20.0 | leave alone - lowering it multiplies server work per tick |
| `despawnerMinAgeTicks` | 600 | leave alone - 30s is already enough to funnel |

**Not applied.** These change wild spawn density *everywhere*, not just in a farm - the whole
world gets eight times the Pokemon - and that is a gameplay decision rather than a fix. It also
interacts with the item-69 roster change and with performance, neither of which is measured yet.

### The targeted alternative, if world-wide density is unwanted

`SpawningCondition` supports `minX/maxX/minY/maxY/minZ/maxZ` (item 25). So a **custom spawn pool
scoped to a coordinate box** could give one built area high density while the rest of the world
keeps vanilla rates - a farm as a first-class spawn site rather than a global multiplier. More
work than a config edit, and it needs the farm's coordinates fixed in advance.

### What still needs a launch

The numbers above explain the ceiling but do not prove the throughput. Still unmeasured: actual
spawns per minute before and after, whether Pokemon can be funnelled and killed in bulk, and
whether cobblebase's `enableSafetyTeleport` / `enableUnstickTeleport` rescue mobs out of a
collection chute. Item 68's step 1 - count spawns on a plain platform versus open terrain -
remains the first thing to do in game.

## The lure-block farm: Cobblemon already ships the blueprint (item 68, designed)

Your idea - "make our own custom version of one of them that heavily increases spawns in a
specific area, give it a custom crafting recipe, throw one in the farm" - turns out to be the
right shape, and better supported than expected.

### What we have

| mod | what it gives |
|---|---|
| `torchmaster` | `megatorch`, `dreadlamp`, `feral_flare_lantern` blocks |
| `cobblemon-torchmaster-fix` 1.4.1 | 10 KB of pure compat, and it shows the seam |

The fix works by subscribing to **`CobblemonEvents.POKEMON_ENTITY_SPAWN`** at `Priority.LOWEST`,
checking `Pokemon.isWild()`, asking `TorchmasterEventHandler.onCheckSpawn(...)`, and calling
`SpawnEvent.cancel()` on `EventResult.DENY`. So Cobblemon has a clean cancellable spawn event -
perfect for *blocking*, and useless for *boosting*, because an event cannot create a spawn.

### The blueprint: `PokeSnackBlockEntity`

Cobblemon already has a block that spawns Pokemon around itself at its own density. It is the
Poke Snack, and reading it gives the whole design:

    RADIUS = 8                      an 8-block spawn area around the block
    RANDOM_TICKS_BETWEEN_SPAWNS = 2 driven by randomTick()
    SPAWNS_PER_BITE = 1
    amountSpawned                   it is CONSUMED after N spawns
    pokeSnackPokemonPerChunk = 2.0  its own density, against the world's 1.0

and it implements a full influence surface: `affectSpawnable`, `affectSpawn`, `affectWeight`,
`affectBucketWeights`, `normalizeBucketWeights`, `isAllowedPosition`, `injectSpawns`,
`isExpired`, plus `isLure()` and `getBaitEffects()` which bias **which** species appear.

So a lure block is "PokeSnackBlockEntity, permanent, bigger radius, higher density" - and
`Spawner.setMaxPokemonPerChunk(float)` is public, with `Spawner.calculateSpawnActions` the
default method that reads it.

### Two ways to get there

**Zero code, available now.** Raise `pokeSnackPokemonPerChunk` (live 2.0) and build the farm
around Poke Snacks. They already do exactly the job, in an 8-block radius, with bait effects to
bias species. The catch is `amountSpawned` - they expire, so a farm needs them resupplied, which
may actually suit a Pokemon farm fine.

**The real thing.** A `hublure` mod: block + block entity modelled on `PokeSnackBlockEntity`,
permanent (no `amountSpawned` decrement), radius and density from config, optional bait-effect
support, plus a crafting recipe. Everything it needs is public API or has a working in-tree
example, so this is ordinary mod work rather than reverse engineering - block registration,
a block entity with `randomTick`, a `Spawner` with a raised `maxPokemonPerChunk`, a model, lang
and a recipe.

**Not built yet** - it is a session's work and none of it can be verified without a launch. But
nothing about it is unknown any more, which is the part that usually sinks this kind of request.

Deliberately NOT doing the global `pokemonPerChunk: 1.0 -> 8.0` edit: a lure block gives the
farm high density without multiplying wild spawns across the entire world, which was the whole
objection to the config route.

## Region project: the shape, from your description (items 24-28)

Recorded verbatim in intent so the next session does not re-ask:

> Extensive research and mapping of all 11 real regions, then hand-craft 11 continents, one per
> region, all in one giant ocean, One Piece style. Hand-crafted means the **placement** of
> buildings, roads, gyms, safari zones, caves, lakes - not the structures themselves, which come
> from mods and only need placing and maybe their loot adjusted. **If you can physically traverse
> it in a Pokemon game, we built that spot.** What is NOT hand-crafted: the thick boundary of
> impassable trees/terrain that borders every region, those "mystery" zones, and the ocean
> between continents - all ordinary randomised worldgen.

That resolves the question item 24 flagged as open - "decide how authored terrain and generated
terrain meet at the coastlines" - and the answer is that **it does not need solving**. Build
inside an ordinary generated world: the traversable region is authored, the border treeline is a
built edge, and everything past it is simply untouched worldgen. No custom chunk generator, no
seam stitching.

What this still needs before building starts, and none of it needs a launch:

1. **A scale factor.** Canon maps are tile grids with no real distance; a Minecraft Kanto could
   be 2,000 or 20,000 blocks across. This decision drives everything else and should be settled
   against one region first.
2. **Traversable-area research per region** - which routes, towns, caves and water actually
   exist, from canon maps. 11 regions of this is the bulk of the project.
3. **A structure inventory.** We have a lot of mods shipping gyms, towns and set pieces
   (`legendarymonuments` alone has 67 structures and three custom dimensions). Knowing what
   exists decides what gets placed versus built.
4. **A tool.** Hand-placing at this scale is not viable; item 24 already says a world-map design
   application.

Spawn locking is already solved for free: `SpawningCondition` supports `minX/maxX/minZ/maxZ`
natively (item 25), so once the 11 continents have coordinate bounds, region-locked spawns are
pure datapack generation with no code.

## Item 13: vanilla-style rotating still — PARKED until the hub redesign

Decision taken: replace the gothic hall with a plain vanilla-shaped menu over a rotating still
of the hub.

### Done

Four layouts in `config/fancymenu/customization/`: `hub_title_still_1.txt` through `_4.txt`.
Each is deliberately minimal - `layout-meta`, an autoscale block, and one `menu_background` of
type `image`. **No custom elements and no repositioned buttons**, which is what "vanilla-style"
means here: vanilla draws its own title screen, we only replace what is behind it.

The rotation uses FancyMenu's own mechanism rather than anything invented:

    randommode = true
    randomgroup = hubstill
    randomonlyfirsttime = false

Four layouts sharing one random group means one is picked per menu open. Adding a fifth still is
a fifth file, nothing else.

`hub_title.txt` - the gothic hall - is **disabled, not deleted**: `is_enabled = false`, one flag
to put it back. Its assets (`hub_title_background.png`, `hub_wordmark.png`) are untouched.

### Blocked on exactly one thing: the images

Each layout points at `config/fancymenu/assets/hub_still_<n>.png`, and those do not exist yet.
The existing `hub_title_background.png` is a vector illustration of the gothic hall, not a photo
of the place, and the four files in `screenshots/` are UI debugging shots - an AE2 radial menu
with the HUD up - so none of them can serve.

### PARKED, and deliberately so

> "I haven't even begun on my hub redesign yet, no point in setting up to the early ugly
> version."

The stills are pictures **of the hub**, so they cannot be taken until the hub looks like what it
is going to look like. Shooting the current build would bake the early version into the menu and
guarantee redoing all four. **Nothing here is waiting on a decision - it is waiting on the hub.**

Pick this up when the redesign is done. The whole remaining job is then: take four screenshots
with F1, name them, drop them in. No editing, no layout work, no FancyMenu UI.

**The interim state is deliberate and fine.** The four layouts point at images that do not exist,
so FancyMenu falls back to **vanilla's panorama** - which is the vanilla-style direction already,
just without the hub in it. A missing background image is not an error and nothing logs. If the
gothic hall is wanted back meanwhile, it is one flag: `is_enabled = true` in
`config/fancymenu/customization/hub_title.txt`.

**Do not upgrade FancyMenu before this is finished** (item 72: we are pinned at 3.8.1, ten
releases behind). A layout-engine jump is exactly the thing that silently breaks authored menus,
and right now there are five of them in that folder - title, the four stills, plus loading,
multiplayer and pause.

**When the time comes, the file names are:**

    config/fancymenu/assets/hub_still_1.png
    config/fancymenu/assets/hub_still_2.png
    config/fancymenu/assets/hub_still_3.png
    config/fancymenu/assets/hub_still_4.png

16:9 is what the layout assumes (`basewidth 1920`, `baseheight 1080`); anything widescreen
scales. Drop them in and the menu works on the next launch with no further edits.

Until those exist the title screen will fall back to vanilla's panorama, which is harmless -
a missing background image is not a crash - so this is safe to leave in place meanwhile.

### Also decided this round

* **`hubregdumpneo` stays on The Hub only** - not spread to the other 11 instances.
* **Farms**: the lure-block design (item 68) rather than the global `pokemonPerChunk` bump,
  because a block gives the farm density without multiplying wild spawns worldwide.
* **Regions**: hand-crafted traversable areas, generated borders and ocean - which dissolves the
  authored/generated seam problem item 24 had flagged as open.

## Region project groundwork: structure inventory + scale math (items 24-28)

### We already own most of the buildings

`tools/structure_inventory.py` counts three different things that are easy to conflate:
worldgen structures (what the game places itself), template pools (jigsaw parts), and **NBT
pieces** - the raw buildings, hand-placeable with `/place template` whether or not worldgen ever
uses them. For an authored region the third is what matters.

    2,459 NBT pieces   255 worldgen structures   682 template pools

| mod | nbt pieces | note |
|---|---|---|
| Cobblemon | 1,235 | `habitats/village_*`, `ruins/*`, `fossils/*` |
| legendarymonuments | 461 | 38 structures, plus three custom dimensions |
| cobblemon-additions | 298 | **14 type-themed villages** - dark/fairy/fighting/ice, in small/mid/large |
| Terralith | 173 | |
| cliffbranch | 77 | |
| **rad-gyms** | 72 | **18 gym entrances, one per Pokemon type** |
| AioStructures | 34 | includes `movelab`, `wildpokcenter*` - Pokemon Centers |

By category: ruin 426, town 359, water 215, nature 160, cave 159, building 114, civic 54,
tower 36, gym 15 (plus rad-gyms' 18 proper gyms), route 46.

**rad-gyms shipping one gym per type is the single most useful thing in the pack for this** -
eight gyms per region is a solved problem, eleven times over. Type-themed villages and Pokemon
Centers mean towns are assembly rather than construction, which is exactly the plan.

### Scale: the cost is build time, not world size

| per region | across | town-to-town | sprint between | chunks/region | x11 |
|---|---|---|---|---|---|
| compact | 1,500 | ~430 blocks | **77 s** | 8,789 | 96,680 |
| journey | 3,000 | ~860 | **153 s** | 35,156 | 386,719 |
| big | 5,000 | ~1,430 | **255 s** | 97,656 | 1,074,219 |
| vast | 8,000 | ~2,290 | **408 s** | 250,000 | 2,750,000 |

World span for 11 continents with ocean gaps equal to one region width: 12k / 24k / 40k / 64k
blocks across. **None of that is large for Minecraft** - a vanilla world is 60,000,000 across -
so world size is not the constraint. Authored area is: at 3,000 the eleven regions cover
~387,000 chunks, and every one of them is a place somebody decided what goes there.

Mitigating that: a region is not uniformly dense. Towns and caves are built; routes are mostly
terrain with a path through them, and the impassable border and ocean are plain worldgen by
design. The dense fraction is maybe 10-20% of the authored area.

For reference on feel: handheld Pokemon routes are crossed in well under a minute, which
argues for the compact end; Minecraft players are used to more room, which argues for the other.
That trade is a taste call and is the next thing to settle.

### Still to decide before building

1. **Scale** - the number above. Settle it on one region, build that region, then commit.
2. **Which region first.** Kanto is the obvious prototype: 151 species, `gen1` labels already
   clean (item 25), and the most documented layout of the eleven.
3. **A tool** - hand-placing 387,000 chunks is not viable; item 24 already called for a
   world-map design application.
4. **The research itself** - canon maps, traversable extents, town and route lists per region.

## Kanto specced — the prototype region is ready to build (items 24-28)

`reference/region-01-kanto-spec.md`. Kanto at the **3,000-block "journey" scale** you picked:
11 settlements with grid coordinates, all 28 routes with endpoints, 13 landmarks, and which of
the inventoried NBT pieces serves each one.

### The verification worked out better than a map would have

Every map source was blocked - Bulbapedia 403 on its main Kanto page, pokemon.fandom 402,
pokedb.org 429, both pokemmo wikis refused. So no canon map image was ever fetched, and the
geography was going to be "from memory, check it yourself" - the weak kind of document.

The Pokemon 3D wiki saved it by accident: it tags **every** Kanto location with a compass
quadrant (Western / Central / Northern / Eastern / Southern / Regional Border) - all 11
settlements *and* all 28 routes. That is 39 independent assertions about where things are, and
**every one of them agrees** with the grid and the route table. Route endpoints for 1, 2, 11, 12
and 13-21 are separately confirmed from Bulbapedia route pages and the Dragonflycave FRLG
walkthrough.

What is still unverified is only **metric**: exact distances, coastline and mountain-edge shape.
Quadrants and topology are solid. That is a nudge against a map later, not a blocker now.

### The gym mapping is a clean hit

Kanto's eight gyms are rock, water, electric, grass, poison, psychic, fire, ground.
**rad-gyms ships an entrance for every one of them** (18 total, one per type). Eight gyms per
region is placement, not construction - and it holds for all eleven regions, since between them
they use most of the 18 types.

Per-town recipe: a `cobblemon-additions` village shell themed to the local gym type, the matching
rad-gym entrance, an `AioStructures` Pokemon Center, then hand-place only the distinctive bits -
Silph Co., the Game Corner, Pokemon Tower, the Safari Zone fence.

### Region-locked spawns cost nothing

`SpawningCondition` already supports `minX/maxX/minZ/maxZ`, and `gen1` covers exactly dex 1-151
(item 69). Kanto occupying a known 3,000-block box means its species lock is pure datapack
generation, no code. Kanto's box is the first test of that, and it generalises to all eleven.

### NEW DECISION, not urgent: Kanto and Johto are one landmass in canon

They adjoin directly - Routes 26-28, Tohjo Falls, Mt. Silver are the seam, and you walk between
them. The continent plan splits every region. Three options, written up in the spec:

1. **Split anyway** - consistent with the other nine, and the S.S. Anne / S.S. Aqua ferry is
   already canon as inter-region transport. Needs no decision at all.
2. **One double continent** - most faithful; Mt. Silver becomes a great hard border. Costs
   consistency and makes that continent 6,000 across.
3. **Split with a land-bridge isthmus** carrying Routes 26-28.

Only matters when Johto gets specced, but it is far cheaper to decide before Kanto's north-east
coast exists than after.

### Next

Ten regions to go, same format. Still blocking the actual build: the **tool** (item 24) - 35,156
chunks per region is not hand-placeable, and that choice has been open since the region project
started. Research can keep running ahead of it, since the specs are tool-independent.

## Item 24 ANSWERED: the region build tool was already installed

`reference/region-build-pipeline.md`. The region project has been blocked on "what tool?" since
it started - 35,156 chunks per region is not hand-placeable. The answer needed no new software:

**`Creative Maximum` has Axiom 6.1.3 for MC 1.21.1.**

Checked against Axiom's official documentation, it ships every tool this project needs:

| need | Axiom tool |
|---|---|
| continent shape + mountains from a drawn map | **Heightmap -> Elevation**, "Load Heightmap" takes an image file |
| **biomes - which drive every Cobblemon spawn** | **Painting -> Biome Painter** |
| routes and roads | Drawing -> **Path** |
| caves, cliffs, coastlines | Rock, Sculpt Draw, Weld, Melt, Shatter, Distort |
| water bodies | Fluid -> Floodfill, Fluid Ball |
| reusable town pieces | **Blueprint Browser** |

**Biome Painter is the important one.** Cobblemon spawning is biome-driven, so without it an
authored region would need its biomes assigned some other way. It exists.

### The Fabric problem, and why it does not bite

Axiom is **Fabric-only** (confirmed from its Modrinth platform listing - the same constraint that
already pushed the creative instances onto Fabric). The regions live on NeoForge.

But both sides are MC **1.21.1**, and a world is just files. Terrain carries fine; the trap is
that chunks store **biomes as resource-location strings**, so a chunk naming a biome the
destination doesn't register fails to load.

`tools/world_transfer_check.py` is the new one-way subset test - everything the SOURCE can write
must exist in the DESTINATION; extra mods on the destination are irrelevant and are not reported
as problems:

    Creative Maximum -> Cobblemon NeoForge    overworld: SAFE  (0 missing of 138 biomes)
    Creative Maximum -> The Hub               all dims:  SAFE  (0 missing, every registry)

Both carry **Terralith 2.6.2**, which is why the sets nest. The only mismatch anywhere is
**Nullscape**'s 8 End biomes - present in the sculpting instance, absent from Cobblemon NeoForge,
and irrelevant because regions are Overworld.

**The tool caught itself crying wolf, which is the point.** Its first run said NOT SAFE on 10
ids, all ten End-only. A checker that fails a transfer over biomes the build can never place is
exactly the false-positive trap this project has now paid for five times, so it grew a
`--dimension overworld` scope that attributes biomes to a dimension by their provider jar. The
full list still prints under the verdict - the scope narrows the verdict, it doesn't hide data.

### The pipeline

1. Research -> region spec (Kanto done)
2. **Draw a greyscale heightmap**, 3000x3000, 1 px per block - this is where the canon map gets
   traced, in an image editor
3. **Load it in Axiom** -> an entire region's terrain in one operation
4. **Paint biomes** - also the Cobblemon spawn layer, so do it deliberately
5. **Cut routes** with the Path tool; carve caves and coast with sculpt brushes
6. **Transfer the world** to the NeoForge side (verified safe)
7. **`/place template`** the mod structures there - rad-gyms, village shells, Pokemon Centers.
   After the handoff, because those mods only exist on NeoForge
8. **Generate the spawn datapack** - `minX/maxX/minZ/maxZ` per region, no code

Steps 2-5 are the authored work; 6-8 are mechanical and scriptable.

### This shrinks the estimate a lot

The old figure was 35,156 chunks per region "where somebody decided what goes there". The
heightmap step collapses most of that: terrain for a whole region is one image and one operation.
What stays hand-made is towns, route paths, cave interiors and landmark placement - the 10-20%
dense fraction, and the part that is actually fun.

### Axiom under Connector: assessed, expect it to fail

Worth checking, since Cobblemon NeoForge already runs Connector + FFAPI and it would delete the
transfer step. Reading Axiom's jar says don't count on it: **102 mixins** (81 client), a
`preLaunch` entrypoint, a 69-line **intermediary** access widener, bundled **ImGui + SDL natives**
with `MixinWindow`/`MixinSDLEventHandler`/`MixinNativeImage`, and - the sharp edge - **5
Sodium-compat mixins behind a mixin plugin** (`AxiomMixinPlugin`) that picks
`MixinSodiumRegionChunkRenderer` **or** `MixinLevelRendererWithoutSodium` by detecting the Fabric
mod id `sodium`. This instance runs `sodium-neoforge-0.8.13`. Axiom's declared
`breaks: sodium <=0.5.0` is satisfied; the question is which branch that plugin takes.

Fold the attempt into the next batch test rather than making it its own errand. The transfer path
is verified and needs nothing.

### Still open

* **Heightmap sourcing** - tracing 11 canon maps is real work. Worth checking whether existing
  Pokemon-region Minecraft projects publish heightmaps that can be referenced.
* **Axiom's "Commercial License"** page - these packs are personal-only so almost certainly moot,
  but worth one glance before leaning on Axiom for all eleven regions.

## Kanto has already been built in Minecraft, several times (DECISION NEEDED)

Found while looking for heightmap sources. Not acted on - downloading someone else's world is
your call, not mine, and it cuts against "we hand built that spot on Minecraft".

| project | where | scale / notes |
|---|---|---|
| **Cobblemon Kanto** | CurseForge, ~79K downloads | FireRed/LeafGreen recreated, built *for Cobblemon* - spawns, battles, story |
| **Cobblemon Johto** | CurseForge, ~146K downloads | Kanto **and** Johto |
| **Wild Kanto** | PlanetMinecraft, free | Cobblemon region map; terrain made in **WorldPainter from heightmaps** |
| **Kanto Project** | minecraftmaps.com | FRLG at **1 tile = 3 blocks**; all cities Pallet->Indigo, all routes walkable |
| **PokeAtlas Project** | CurseForge | Kanto with the command blocks and spawners to make it function |
| **Kanto (HGSS)** | MinecraftForum | **1 tile = 2x2 blocks**, pure vanilla |

### Why this is worth knowing even if the answer is "we build our own"

1. **It validates the 3,000 scale you picked.** Existing full-scale recreations land at 1 tile =
   2-3 blocks. 3,000 across is roughly 1 tile = 6 blocks - about double the most generous existing
   recreation. That is the "journey" feel you asked for, deliberately roomier than the handhelds,
   and it is a real number now rather than a guess.
2. **WorldPainter is a second tool option.** Wild Kanto's terrain came from heightmaps through
   WorldPainter, which is standalone - it writes a world without Minecraft running, which is
   arguably a better fit for step 2-3 than Axiom. Worth a look before committing. Its MC version
   support lags, which is the usual catch.
3. **Free reference.** Even building everything ourselves, loading one of these once and walking
   it would answer scale-feel questions faster than any amount of arithmetic.

### The decision

* **A - build all 11 ourselves.** What you described. These stay pure reference.
* **B - use one as a base for Kanto**, modify heavily, hand-build the other ten. Fastest route to
  a playable region; costs the "we built this" claim for Kanto specifically.
* **C - reference only, build our own, but steal the heightmap technique.** Download nothing,
  trace canon maps ourselves, use WorldPainter/Axiom the way Wild Kanto did.

**My read: C.** You were clear that hand-building the placement *is* the project, and the actual
bottleneck was never terrain - the heightmap step already solved that. What these projects give
us that we could not get otherwise is the scale sanity-check above, and that is now banked.
Nothing needs downloading.

### Also found: the encounter-data spine for all 11 regions

[Pokémonism](https://pokemonism.com/locations/region/kanto) indexes **83 Kanto locations in 6
categories with per-location wild encounter lists and rates**, one page each. That is
canon-accurate species-per-route - exactly the input the region-locked spawn datapack wants
(pipeline step 8), and much better than assigning species by biome and hoping. It fetches cleanly
where Bulbapedia 403s, so it is the research spine for regions 2-11.

**Caveat worth remembering:** it is an *encounter database*, not a gazetteer. Its "Towns & Cities"
lists 8 and omits **Pewter City and Lavender Town** - because neither has wild encounters. Use it
for species, use our specs for geography.

### And a second scope question, written into the Kanto spec

Pokemonism's 83 locations vs our 52: the extra 31 are almost all the **Sevii Islands**, FRLG's
post-game archipelago (One-Five Island, Birth Island, Navel Rock, Mt. Ember, Berry Forest, Tanoby
Ruins and its seven Chambers, and the rest). Canonically Kanto's, reached by ferry from Vermilion,
and **separate islands** - so unusually cheap to bolt on later. Recommended: leave out of pass 1,
add as phase 2 if Kanto is fun to build. The Vermilion ferry is already a canon hook.

## Region decisions, settled (items 24-28)

### 1. Existing Kanto maps: reference only

Download nothing. Trace canon maps ourselves and use the heightmap technique Wild Kanto proved.
Hand-building the placement is the project; terrain stopped being the bottleneck the moment the
heightmap step entered the pipeline. The one thing those projects gave us - a scale sanity-check
confirming 3,000 (existing full-scale recreations run 1 tile = 2-3 blocks; ours is ~6) - is banked
and needs nothing further.

### 2. Sevii Islands: phase 2

Out of Kanto pass 1. They are separate islands, so adding them to the ocean south-east of Kanto
later costs nothing structurally and changes nothing in the current spec. The Vermilion ferry is
already a canon hook. Revisit if Kanto turns out fun to build.

### 3. Kanto and Johto: separate continents, and Mt. Silver survives

You asked whether splitting them loses Mt. Silver. **It does not.** Verified: Mt. Silver is
**Johto's**, sitting west of Victory Road and Indigo Plateau, entered from Route 28. It is a
discrete location - it goes on Johto's **eastern** edge, the side facing Kanto, with the peak, the cave and the Red fight at
the summit fully intact. Nothing about it needed Kanto to be walkable from it.

**And the split gives it better staging than canon had:** put Mt. Silver on Johto's **east coast,
facing Kanto across the ocean**. Visible from Kanto's Indigo Plateau, reachable only by ferry -
the hardest thing in the game, in sight from the end of region one.

What the split actually costs is only the walk, in three pieces:

| lost | what it was |
|---|---|
| Route 27 -> Tohjo Falls -> Route 26 | the traverse out of New Bark Town; two routes and a waterfall cave |
| Route 28's approach | the short walk from the Plateau west to Mt. Silver |
| **Indigo Plateau as one shared place** | the real structural loss |

Tohjo Falls is worth keeping as a landmark on Johto's east coast regardless - it does not need to
connect anything to be a good cave.

**The one thing that needed a call: Indigo Plateau.** In canon both regions' Victory Roads lead to
the *same* Plateau (Kanto via Routes 22/23, Johto via Route 26). Split, one building cannot serve
both. **Decided: each continent gets its own Victory Road and Plateau.** Kanto's is specced at
X 250, Z 2,100; Johto gets its own at its own eastern edge, beside Mt. Silver. In a pack where each continent should
be completable on its own terms, two endgames is a feature - and it is the only option that does
not leave a region without an Elite Four.

### Next

Johto spec, region 2, same format as `reference/region-01-kanto-spec.md`. Now unblocked: the seam
question that was gating it is answered, and Mt. Silver + Tohjo Falls + its own Plateau are
confirmed as Johto content.

## Johto specced — region 2 of 11 (items 24-28)

`reference/region-02-johto-spec.md`. Same format and scale as Kanto. The quadrant-cross-check
method held up again: **all 11 settlements and all 22 routes** agree with the grid, checked
against the Pokemon 3D wiki, with Pokemonism's Johto index cross-checking the location list.

Johto runs **east-west**, wider than deep, with Kanto off its eastern coast. New Bark is far
south-east; the journey goes west then north.

### Gym coverage across two regions is nearly the whole set

Johto needs flying, bug, normal, ghost, fighting, steel, ice, dragon. With Kanto's rock, water,
electric, grass, poison, psychic, fire, ground that is **16 of rad-gyms' 18 type entrances**. Only
**dark and fairy** are left for the other nine regions to claim - so gym entrances are a solved
problem for the whole project, not just the first region.

### Correction: Mt. Silver faces Kanto from Johto's EAST coast

I had this backwards in the first write-up and have fixed it in both documents. **Kanto is east of
Johto**, so the Kanto-facing coast is Johto's eastern one - which is also exactly where canon puts
Mt. Silver (west of Indigo Plateau, and the Plateau is the border). The recommendation is
unchanged and now actually more canon-faithful: Mt. Silver at X 2,700 / Z 1,150, Indigo Plateau at
X 2,850 / Z 900, both on the eastern edge, visible from Kanto across the water.

### What the seam looks like in practice

Canon: New Bark -> Route 27 -> Tohjo Falls -> Route 26 -> Indigo Plateau -> Kanto. The split cuts
Routes 26 and 27 only. Everything else survives:

* **Mt. Silver** - eastern edge, peak/cave/Red fight intact, visible from Kanto's Plateau
* **Route 28** - kept as the Plateau-to-Mt.-Silver approach, now Johto-internal
* **Tohjo Falls** - kept as an east-coast landmark; a waterfall cave needs no onward connection
* **Johto's own Victory Road + Indigo Plateau** - per the split decision

The **Olivine <-> Vermilion ferry (S.S. Aqua)** is already canon and becomes the sanctioned route
between the continents - which is also how the other nine will connect to each other.

### Two things worth building rather than placing

**Ecruteak's two towers** - Bell/Tin Tower intact beside the Burned Tower - is the most
distinctive silhouette in the region. Same for Olivine's Glitter Lighthouse. Most of the rest is
assembly from the structure inventory.

### Next

Nine regions to go: Hoenn, Sinnoh, Unova, Kalos, Alola, Galar, Paldea, Hisui, Orre. The method is
now proven and cheap - Pokemon 3D wiki for quadrants, Pokemonism for locations and encounters,
one walkthrough source for route endpoints. Hoenn is next in dex order.

**Alola and Orre will need a different approach.** Alola is four islands, not a contiguous
landmass, and Orre is Colosseum/XD's desert region with no routes at all. Both fit the continent
plan fine; they just will not fill out these same tables.

## Five more regions specced: Hoenn, Sinnoh, Unova, Alola, Orre (items 24-28)

Seven of eleven now done. `reference/region-0{1,2,3,4,5,7}-*.md` and `region-11-orre-spec.md`.
Remaining: Kalos (6), Galar (8), Paldea (9), Hisui (10).

### The research method changed at gen 3, and degraded honestly

The Pokemon 3D wiki's compass-quadrant tables - the thing that gave Kanto 39 independent checks
and Johto 33 - **only exist for Kanto and Johto**. It 404s for Hoenn. So from region 3 on:

* **Pikapedia** (`pikapedia.com/world-map/<region>`) carries a **verbatim description of every
  route**, and most name their endpoints outright ("Cycling Road through tall grass between
  Slateport and Mauville"). It also names the **gym type for every city**. This is now the backbone.
* **Pokemonism** cross-checks the location list and carries the per-location encounter data.
* Anchor facts from general search pin the extremes and the centre.

Each spec states its own confidence explicitly. Regions 1-2 are verified; 3-5 have confirmed
topology with reasoned inland positions. That difference is written into each file rather than
smoothed over.

**And Pikapedia has now been caught in one error.** Its Route 9 description places Unova's Route 9
"outside Castelia City"; canon puts it in the **east**, between Opelucid and Route 10, carrying
Shopping Mall Nine (presumably where "shopping district" came from). Route 9 is placed per canon in
the spec, with the discrepancy recorded. Expect roughly one error per remaining region - these
descriptions are good evidence, not authority.

### ALL 18 rad-gyms type entrances get used, and Alola is what closes it

Running tally of gym types claimed:

| region | types |
|---|---|
| Kanto | rock, water, electric, grass, poison, psychic, fire, ground |
| Johto | flying, bug, normal, ghost, fighting, steel, ice, dragon |
| Hoenn | (all eight already claimed) |
| Sinnoh | (all eight already claimed) |
| Unova | (all already claimed; **Striaton uses three at once**) |
| **Alola** | **dark** (Nanu) and **fairy** (Mina) - the last two |

So **every one of rad-gyms' 18 entrances has a home**. Worth knowing before anyone considers
trimming that mod.

**Striaton's triple gym is a gift:** Cilan/Chili/Cress run one gym on type matchups - grass, fire,
water. Build it as **three rad-gym entrances side by side on one building**. Faithful and cheap.

### Hoenn: half of it is ocean, which makes it CHEAPER than Kanto

16 of 34 routes are water. The whole south-east quadrant is open sea with islands in it, and ocean
is nearly free to build - water level plus a seabed, detailed only where Dive routes go. So despite
having the most locations of any region so far (16 settlements), **Hoenn's authored land area is
smaller than Kanto's**.

What the water costs is traversal feel. Surf crossings are long swims in Minecraft. **This is now a
real open decision** - boats vs a Cobblemon water mount vs something else - and Alola makes it
unavoidable rather than optional, since Alola is four islands and the player crosses open ocean
constantly. Canon uses Ride Pokemon (Lapras, Sharpedo, Mantine); we have no Ride system.

### Sinnoh: build Mt. Coronet first and the rest follows

One mountain **bisects the region** north to south, crossed at three points, with the Spear Pillar
at the summit. It is a single enormous terrain feature doing the structural work eleven separate
landmarks do elsewhere - and a mountain range running the full height of the region is **one
brushstroke in a greyscale heightmap**. Everything else in Sinnoh is placed by which side of it
you are on.

Sinnoh is also the first region needing **altitude** in its spawns (`minY/maxY`, already supported):
Coronet's interior and summit are canonically different tables from its foothills.

Flagged in the spec: `turnback_cave` is one of the four `legendarymonuments` structures with the
malformed jigsaw pool (item 76). If Turnback Cave is hand-placed, place its connectors manually.

### Unova is a ring, and its signature work is bridges not towns

The journey is a circuit, not a branching tree - based on New York, with a bay in the middle. A
player walking Unova should feel they are going *around* something, so the interior must read as
water, not filler.

Which means **the distinctive builds are spans**: Skyarrow Bridge, Driftveil Drawbridge, Tubeline,
Village Bridge, Marvelous Bridge. No structure pack ships a 200-block suspension bridge, so Unova
is fewer buildings and more engineering than any other region.

Unova's dex is also **the only one self-contained in canon** - Black/White's original 156 use no
earlier species pre-postgame. If one region should feel like its own game, canon already did that
work here.

**Open:** whether to include B2W2's Routes 19-23 and Aspertia/Floccesy/Virbank in the south-west.
Recommendation yes - three extra settlements for one otherwise-dead corner.

### Alola fits the plan better than any other region

The whole project is "11 continents in one giant ocean". **Alola is already an archipelago in an
ocean** - four islands plus Aether Paradise and Exeggutor Island. Its continent being a cluster
rather than a landmass is not a compromise; it is the project's own design, in miniature, as canon
drew it.

One framing note that matters: a rad-gym entrance is a *gym building*, but an Alolan trial site is
**a place in the wild** - a cave, a volcano slope, a jungle, a pond system, a canyon. Same assets,
set into terrain instead of standing in a town. That framing is most of what makes Alola read as
Alola.

Three builds nothing in the inventory covers: **Seafolk Village** (a village of moored boat-homes),
**Po Town** (a nice resort gone to ruin - a deliberate two-pass build: build it well, then wreck
it), and **Aether Paradise** (clean white lab architecture in open sea, the visual opposite of
everything else).

**One risk worth checking early:** Alola's real draw is **regional forms** - Alolan Rattata,
Raichu, Marowak, Exeggutor - which are *not* gen-7 dex numbers but earlier species with variants.
Whether Cobblemon exposes those as distinct spawnable forms needs checking against the species
files before Alola's datapack is written. It is the one thing about the region that could be more
work than it looks.

### Orre is the odd one out three times, and all three are good news

**1. No routes - and that is a gift.** In canon you travel by **motorbike, picking a destination
from a map**; the towns are "scattered among dunes, canyons and a volcano" and the space between
them was **never drawn**. Every other region constrains us. Orre genuinely does not: the towns are
canon, the land between them is ours to invent, by definition canon-compatible.

**So build Orre second, right after Kanto.** Kanto proves the pipeline against a strict reference;
Orre proves it with the brakes off. Between them they cover both kinds of work before committing
to the other nine.

**2. No gyms - it has Colosseums.** Phenac, Pyrite, Under, Realgam Tower, Tower, Orre and Deep
Colosseums. And `structure_inventory.py` buckets `gym` on a regex including **arena/coliseum/
colosseum/stadium** - it found **15 such pieces beyond rad-gyms' 18**. Those 15 never had an
obvious home, because Kanto through Paldea all want *gyms*. **They belong here.** Orre is the
region built out of arenas. Run `python tools/structure_inventory.py --category gym` and read the
15 names first - the bucket is keyword-matched so some will be false hits.

**3. Almost no wild Pokemon - and this needed a real decision.** Colosseum has **zero** wild
Pokemon; you **snag** them from trainers. XD added **Poke Spots** - three places (Rock, Oasis,
Cave) with wild encounters, and nowhere else. A region with no spawns is a dead region in Cobblemon.

**Decided: build the Poke Spot concept as Orre's identity.** A near-barren desert with a handful of
oases where life concentrates. It is canon-faithful (literally XD's mechanic), **mechanically
distinct** - the one region where you hunt for spawn points instead of wading through grass, so it
*feels* different rather than just looking different - cheap (barren desert is the least work per
block in the project), and already supported by tight `minX/maxX/minZ/maxZ` boxes.

Orre's datapack is therefore the **simplest of the eleven**: near-zero spawns plus a few small
boxes. No `genN` label applies - Orre has no native dex, since canon populates it with Shadow
Pokemon snagged from trainers across gens 1-3. **Recommendation: gens 1-3 only** at the Poke Spots,
which keeps it period-accurate and gives Orre a distinct roster for free.

**Shadow Pokemon themselves: out of scope, deliberately.** A Shadow typing, purging and heart
gauges is a mod, not a region. Dropped on purpose; if ever picked up it belongs with the farm/lure
work.

Orre's visual thesis: **Phenac (an oasis city built around water) and Agate Village (a lush green
grove with a Celebi relic) are green, in a region that is otherwise dust.** Build those two
properly and the desert does the rest by contrast. And **Realgam Tower at south-centre on open
desert is visible from most of the region** - one landmark on a flat horizon is the most that
terrain this empty can give you.

### Next

Four to go: **Kalos, Galar, Paldea, Hisui**. Same Pikapedia + Pokemonism method. Hisui will want
care - it is Sinnoh's past, so it shares Sinnoh's landmass with different settlements, and that
relationship is worth being deliberate about rather than treating it as a twelfth unrelated map.

## ALL ELEVEN REGIONS SPECCED (items 24-28)

`reference/region-00-index.md` is the entry point - build order, effort estimates, the
cross-region open questions. Eleven spec files beside it.

Last four done this pass: **Kalos, Galar, Paldea, Hisui.**

### Build order is NOT dex order, and one constraint is hard

| when | region | why |
|---|---|---|
| 1st | **Kanto** | the strictest reference - proves the pipeline against something that can be got wrong |
| 2nd | **Orre** | no canon terrain at all - proves it with the brakes off |
| then | Hoenn, Unova, Kalos, Alola, Galar, Paldea | any order |
| late | **Sinnoh** | must precede Hisui |
| last | **Hisui** | duplicates Sinnoh's finished heightmap |

**Sinnoh before Hisui is the one hard constraint.**

### Hisui is nearly free, because it IS Sinnoh

Hisui is Sinnoh's land in an earlier era - "Coronet Highlands: **the ancient Mt. Coronet range**".
Same mountains, same coasts, same rivers. What differs is entirely what humans built: Hisui has
**one village** where Sinnoh has fourteen cities, and **no routes** where Sinnoh has thirty.

So: build Sinnoh's heightmap, **duplicate it**, strip the settlements, repaint the biomes wilder,
drop in Jubilife Village and the five areas. **Two regions for ~1.2 regions of terrain work** -
nothing else in the project offers that.

The five areas map onto Sinnoh's land deliberately, not arbitrarily: Crimson Mirelands over
Pastoria's Great Marsh, Alabaster Icelands over Snowpoint's snowfields, Coronet Highlands over
Mt. Coronet itself. Same terrain serving the same purpose in both eras - which is what makes the
shared heightmap hold together rather than just save effort.

A player who knows both will **recognise the land**, which is exactly the payoff canon intends.

**Decision taken:** Hisui and Sinnoh end up as two continents of identical shape. Odd on a map,
but merging is impossible (same place, different times) and dropping one loses a region. Keep both,
place them at opposite ends of the ocean so the resemblance is a discovery. The Hub's own framing
covers it anyway - two pocket dimensions showing the same land at different times is the most
natural thing in the world.

### Paldea's Area Zero should be the centrepiece of the whole project

"A massive crater at the heart of Paldea - home of the paradox Pokemon." A vast hole at the dead
centre of the continent, descending through layers to a station at the bottom.

Minecraft is unusually good at exactly this, and crucially **it is terrain, not architecture** -
the cheap half of the pipeline. Most dramatic location in any of the eleven regions, at a
continent's dead centre where it cannot be missed, for sculpt-tool cost. Nothing else competes.

Paldea is also **fully open-world with no routes at all**, so after Galar it needs the least
adaptation - the connective tissue is open country, which the heightmap step produces for free.
Note Mesagoza, Paldea's largest city, has **no gym** - it has the Academy. Worth preserving.

### Galar's Wild Area already works the way Minecraft does

Large open zone, free camera, **visible roaming Pokemon**, spawns that **change with the weather**.
No corridors, no scripted encounters - you wander and what you meet depends on where you are and
what the sky is doing. **That is already how a Cobblemon Minecraft world behaves.**

Every other region has to be adapted from corridor encounters into open terrain. Galar's centre
needs no adaptation at all, making it the cheapest region to make *feel* right. It is also
therefore the right place to prototype weather-driven spawns.

Two more Galar notes: its gyms are **football stadiums with crowds**, so the rad-gym entrance is
the front door of a much bigger build - and it competes with Orre for the same 15 arena/stadium
pieces in the inventory. And **the version-exclusive gyms are a free win**: Stow-on-Side is
Fighting *or* Psychic and Circhester is Rock *or* Ice depending on Sword/Shield. Build both pairs
and Galar gets ten gyms instead of eight at no design cost.

### Kalos is the cleanest region for biome painting

Canon already divides it into **Central / Coastal / Mountain Kalos**, and every route states which
band it belongs to. Three bands, painted once. Kalos's routes also have **proper names** as well as
numbers (Mamoswine Road - "snow so deep only Mamoswine can cross"; Lumiose Badlands; Winding Woods)
which describe terrain far better than a number does.

Kalos is shaped like a **star** with Lumiose at the centre and routes radiating out, Paris-style -
so place Lumiose first. Its character shows in two adjacent routes: **Route 4 is a formal garden
and Route 13 is desert**, both directly outside the largest city.

**Kalos is where `fairy` enters the project** - Valerie's gym, the first fairy type across six
regions.

### Four Cobblemon capability checks, each gating a region's identity

All are "read the species files / check the API" - none need the game running:

1. **Regional forms** (Alolan, Hisuian variants as distinct spawnable forms). **Hisui's entire
   viability depends on this** - without it Hisui is indistinguishable from Sinnoh in the one way
   that counts. Alola is merely degraded.
2. **Paradox Pokemon** - does Cobblemon ship them? Area Zero's exclusive list needs them.
3. **Weather-driven spawns** - `SpawningCondition` handles `canSeeSky` and `minSkyLight`; whether
   it reaches rain/snow/thunder decides whether Galar's Wild Area is the most interesting zone in
   the project or just a nice field.
4. **Size modifier** - Hisui's alpha Pokemon are oversized specimens.

### One design decision now unavoidable: water traversal

Raised by Hoenn (16 sea routes) and forced by Alola (four islands, constant ocean crossing). Canon
uses Ride Pokemon (Lapras, Sharpedo, Mantine); we have no Ride system. **Boats are cheap, a
Cobblemon water mount is faithful.** This affects how far apart Alola's islands and Hoenn's eastern
islands should sit, so it wants deciding before either gets built.

### Smaller decisions, all recommended, none urgent

* Unova's **B2W2 Routes 19-23** + Aspertia/Floccesy/Virbank - **include**; fills the one dead
  corner of the ring
* Galar's **Isle of Armor** + **Crown Tundra** - **include**; unlike Kanto's Sevii these carry real
  content, Crown Tundra especially (legendaries)
* Paldea's **Pokemon League** position and its **Path of Legends** / **Starfall Street** sites -
  the only placements across all eleven regions with no source behind them. Ten non-town locations
  that would give Paldea's open midlands a reason to exist
* Hisui's **noble Pokemon per area** - Pikapedia appears to conflate nobles with ride mounts
  (it lists Ursaluna and Basculegion, which are the rideable ones). Kleavor, Electrode and Avalugg
  agree across sources and are safe; the other two need a primary-source check

### Research method, for the record

Pokemon 3D wiki's quadrant tables **only exist for Kanto and Johto** - it 404s for Hoenn. From
region 3 on the backbone was **Pikapedia** (`pikapedia.com/world-map/<region>`, verbatim route
descriptions plus gym type per city) and **Pokemonism** (location lists and per-location encounter
data). Each spec records its own confidence rather than pretending to uniformity.

Pikapedia was caught in **one error** (Unova's Route 9 placed "outside Castelia" when canon puts it
in the east with Shopping Mall Nine) and **one probable error** (Hisui's nobles). It carries **no
route descriptions at all** for Galar. Treated as good evidence, never as authority - and every
place a spec rests on general knowledge instead of a source is flagged in that spec.

## All four region capability checks ANSWERED (items 24-28)

New tool: `tools/region_capability_check.py`. Scans every jar in the instance - 332 jars, 1,518
species files, 1,400 model dirs - plus a javap pass on `SpawningCondition`.

| # | capability | verdict |
|---|---|---|
| 1 | **Regional forms** | **YES.** Alolan **21/23**, Hisuian **16/27**, Galarian **18/23**, Paldean **5/5** have resolver-bound models. **Hisui is viable.** |
| 2 | **Paradox Pokemon** | **PARTIAL.** All 20 species files ship; only **6 of 20 have geometry.** |
| 3 | **Weather-driven spawns** | **YES, fully.** Better than hoped. |
| 4 | **Size / alphas** | **YES.** Both mods already installed. |

### 1. Regional forms: the test is resolvers, not `forms` entries

A `forms` entry proves nothing. Base Cobblemon 1.8.4 ships **1,025 species files - the entire
national dex** - and declares regional forms it has no model for. **Hisuian Growlithe is declared
and unmodelled**: growlithe's assets are `growlithe.geo.json`, one poser, one base resolver, and
nothing hisui-flavoured at all.

The real test is whether a **resolver** binds the aspect to geometry, because a regional form is an
`aspect` on the base species rather than its own file, and the resolver is what maps aspect to
model. Counting that way: Alolan 21/23, Hisuian 16/27, Galarian 18/23, Paldean 5/5.

**So Hisui is viable** - 16 Hisuian forms with real models is plenty for a region identity. That was
the single biggest risk in the whole eleven-region plan and it has landed on the right side.

### 2. Paradox: six, not twenty

My first probe found **0 of 20** - because I guessed filenames with underscores (`great_tusk`) and
the real files have none (`greattusk.json`). Looking up by **nationalPokedexNumber** instead found
all 20. Lesson, again: guess a filename and you get a confident wrong answer; use the stable key.

All 20 species files exist. Only **6 have geometry**. `greattusk` ships a cry, a dex entry and a
species file, and **no model** - same shape as the 70% unmodelled problem from item 69.

**So Area Zero gets six paradox species.** Thin but workable, and it is still an exclusive list
nothing else in the project has. Worth rechecking after any Cobblemon update, since paradox models
are exactly the kind of thing that lands over time.

### 3. Weather spawns: fully supported, and verified against shipped data

`javap` on `SpawningCondition` gives: **`isRaining`**, **`isThundering`**, **`moonPhase`**,
**`timeRange`**, plus `canSeeSky`, `minLight`/`maxLight`, `minSkyLight`/`maxSkyLight`.

And - the part that makes it trustworthy - **all four are already used by shipped spawn files**:

    timeRange     1759 uses   e.g. 'night'
    isRaining      657 uses
    moonPhase       92 uses
    isThundering    64 uses

So the JSON spellings are confirmed against real working files, not read off a class and hoped
for. **Galar's Wild Area is pure datapack, no code.** That was the thing that decided whether the
Wild Area is the most mechanically interesting zone in the project or just a nice field - it is the
former.

No `isSnowing` field exists, but Minecraft snow *is* rain in a cold biome, so `isRaining: true` in
a snowy band covers it.

### 4. Size / alphas: already installed

`cobblemonalphas-1.4.1.jar` and `CobblemonSizeVariationNeoforge-1.4.0+1.7.0.jar` are both in the
pack. Hisui's oversized alpha Pokemon need no new work.

**The checker cried wolf first, for the sixth time.** Its first pass matched `alpha` and `scal`
anywhere in a filename and reported **eight** providers: DetailArmorBar-5.3.3-**alpha**.1,
cobbleloots-...-**alpha**.2, gravelmon-...-**Alpha**.8, vcc-...-**alpha**.3, cobblecuisine-...-
**alpha**1, gravels_extended_battles-...-**Alpha**.37, and **Scal**ableLux (a lighting mod). Those
are **release channels, not features**. Fixed by stripping version tails before matching and
requiring cobblemon context: eight false hits down to one real one each. Same failure mode every
time - matched too much.

### Two bonus findings worth more than they look

**All six coordinate fields exist** - `minX`, `maxX`, `minY`, `maxY`, `minZ`, `maxZ`, all `Float`,
plus a **`dimensions`** list (`List<ResourceLocation>`, e.g. `["minecraft:overworld"]`, which is
directly relevant to the pocket-dimension design).

But **no shipped spawn file anywhere uses `minZ` or `maxZ`** - across all 332 jars. They are in the
API and unexercised, so the region boxes will be the first caller. Full 3D boxes work; just expect
to be first, and test one small box before generating eleven regions' worth.

**Cobblemon already region-locks by coordinate.** `0422_shellos.json` uses `minX`/`maxX` to split
Shellos's east and west sea forms. The exact technique the eleven regions need has a working
precedent shipped inside the mod - which is the best possible evidence that the approach is sound.

Two more usable condition keys turned up: **`sereneSeasons`** (e.g. `["WINTER"]` - SereneSeasons is
installed) and **`lunarEvent`** (e.g. `enhancedcelestials:blood_moon`). Both are free texture for
region spawn tables nobody had counted on.

## Smoke test rebuilt: static pre-flight tool + extended checklist

Two halves. `tools/smoke_test.py` is new; `SMOKE-TEST.md` extends the 2026-11-05 list rather than
replacing it - every per-instance expectation, kit count and known bug from the old one is still
there, including the rule it was written to enforce:

> validation proves a dependency graph closes, and the title screen proves mods construct.
> Neither proves a world loads. Both P0 bugs in the last round lived in that gap.

That is a better ordering principle than the one I was about to impose, so the world-creation gate
still comes first and the new Cobblemon depth was appended after it.

### IT FOUND A REAL BUG IMMEDIATELY - The Hub's title screen was broken

`hub_title.txt` (the working layout, pointing at the `hub_title_background.png` that exists) had
**`is_enabled = false`**, while all four `hub_title_still_*.txt` layouts were **enabled** and
pointed at `hub_still_1..4.png` - which **do not exist anywhere in the instance**.

That is my own leftover from the parked menu work (item 13), and it would have been the first
thing seen on launch. FancyMenu does not log a useful error for a missing texture, so it would
have looked like a mystery.

**Fixed:** working layout re-enabled, four stills disabled. The check that caught it stays, and it
reads the `is_enabled` flag rather than assuming - a disabled layout's missing assets do not
matter at all.

### Fleet result: PASS 112, WARN 22, FAIL 0

All 18 instances. The 22 warnings are keybind clashes (10-50 per instance) plus three real notes:

* **Knock-off Hermitcraft has 16 datapack zips but no `global_packs.toml`** - so they apply
  **per-world only**, not to every world. If a HermitCraft datapack ever seems absent, that is why.
* The Hub and Netherbound have empty `datapacks/` directories.

### What the tool checks

Jar integrity (byte-verifies every zip - catches part-downloads, invisible by eye), duplicate
modIds (`[[mods]]` blocks only), config JSON/TOML parse, datapack zip + `pack.mcmeta` validity,
**GlobalPacks wiring** (zips present but folder not listed = none apply), **FancyMenu image
resolution on enabled layouts only**, keybind shadowing, our custom hub jars present, each mixin
mod declaring a non-empty mixin config, and all 5,432 Cobblemon species/spawn files parsing.

### Two false positives, caught and fixed before shipping - seventh time

**(1) Four FAILs that were all JSONC.** First run failed `lithostitched.json`,
`wild_battle_api_rules.json`, `cobblemon_battle_tower/bp_shop_items.json` and
`cobblemon-additions`' `village_pokemon.json`. Three carry **`//` comments** - which mods ship
deliberately because their own parsers accept them - and the fourth simply opens with a **UTF-8
BOM**. Strict `json.loads` was the wrong oracle.

Fixed with a `load_jsonc` helper that strips BOM, `//` and `/* */` comments, and trailing commas.
Comments are stripped with a **small state machine, not a regex**, because a naive `//` strip also
eats the middle of `"https://..."`.

**(2) "no base Cobblemon jar found" - on Kewz's instance.** Matching `^Cobblemon-(neo|)forge`
missed it because that instance is **Fabric** and names its jar differently. A false warning about
the one instance most certainly running Cobblemon. Fixed by identifying the base mod **by
evidence** - whichever jar ships the bulk of the species registry (>=500 entries) - rather than by
filename.

Same failure mode both times, and the same as the previous six: **the oracle was wrong, not the
data.**

### Closed a question you raised: there is no max-working-Pokemon nerf

You said the cobblebase problem was "the pasture drops and max working Pokemon nerfs". I had only
addressed the first. Checked properly this time:

`GeneralSettings$Settings` does have a **`maxWorkingPokemonPerPasture`** field, and my
`PastureRangeDefaultMixin` does **not** touch it. But decompiling the synthetic constructor gives
its default as **0**, and `BaseManager.isWorkerOverCap` does `ifgt` on the value and returns
**false** whenever it is `<= 0`. **0 means uncapped.** Nothing in the pack sets it otherwise, and
`POKE-BIOME_TESTER/cobblebase_general.json` has it at 0 as well.

So there is nothing to un-nerf there in 2.0.1. The mixin was right to leave it alone.

Also confirmed while in the bytecode: the constructor's defaults are `pastureRangeMax` **10**,
`pastureRangeMin` 5, `maxWorkingPokemonPerPasture` **0**, `belowPastureReachMax` 6,
`belowPastureReachMin` 0. So `pastureRangeMax` **is** the only `10` in that constructor, exactly as
`PastureRangeDefaultMixin` claims - the `@ModifyConstant` is unambiguous and the mixin's own
docstring is accurate.

**What probably felt like a working-Pokemon nerf** is the radius clamp that 7a fixes: 1.3.0
clamped every active job's radius to 10 (gatherer and builder from 24, harvester and irrigator
from 20), which makes most of a pasture's Pokemon useless without reducing their number. Written
into the checklist as 7e so the question stays closed.

### Bisect order is in the doc

If the Cobblemon boot breaks: `hubcobblebase` -> `hubapidrift` -> `hubtmfilter` -> the 14 `+kewz.`
jars via `connector_experiment.py --remove` -> Connector + FFAPI -> rename `datapacks/` to
`datapacks.off/`. A crash surviving all six is upstream.

And a "do NOT chase these" table, so the 32-58 lithostitched jigsaw warnings per run (item 76,
real, known, unfixed, variance not progress) do not eat a testing session.

## hublure BUILT — the Pokemon farm block exists (item 68)

`mod-src-lure/`, notes in `mod-src-lure/NOTES.md`, installed as `hublure-1.0.0.jar`.
**BUILD OK. Nothing verified in game** - no claim about spawn density survives without a launch.

One block, `hublure:lure_beacon`. Place it in a farm, spawn density in its area goes up
permanently. Craftable. Nothing else. Exactly the shape you asked for a month ago.

```
G A G      G = any gold ingot   (c:ingots/gold)
B L B      A = any amethyst     (c:gems/amethyst)
G A G      B = cobblemon:poke_bait
           L = cobblemon:lure_ball
```

| | lure | Poke Snack | world |
|---|---|---|---|
| horizontal radius | **12** | 8 | - |
| Pokemon per chunk | **8.0** | 2.0 | 1.0 |
| expires | **no** | yes | - |
| attempt every | **40 ticks** | random ticks | - |

### The whole spawn is four lines, because Cobblemon ships this block already

It is the Poke Snack. Reading `PokeSnackBlockEntity`'s **bytecode** gave both the design and a
public factory that does the hard part:

    PokeSnackSpawnerFactory.Context ctx = new PokeSnackSpawnerFactory.Context(
        level, pos, HORIZONTAL_RADIUS, VERTICAL_RADIUS, MAX_POKEMON_PER_CHUNK, name, baitEffects);
    FixedAreaSpawner spawner = PokeSnackSpawnerFactory.INSTANCE.create(ctx);
    spawner.run(new SpawnCause(spawner, player), 1);

**Going through Cobblemon's own factory is the load-bearing decision.** A lured spawn inherits the
real spawn pool, bucket weights and influence builders - so it still obeys every biome, light,
weather and structure condition the normal pipeline does. The block raises **density and nothing
else**. Dense, not lawless. That is also why it should not need fighting the spawn rules that have
cost you a month: it does not bypass them, it just raises the ceiling locally.

Still deliberately NOT doing the global `pokemonPerChunk: 1.0 -> 8.0` edit, which would multiply
wild spawns across the entire world to fix one 20-block square.

### Every API call verified in bytecode before writing a line

Kotlin API drift has cost this project five crashes, so nothing here was recalled:

* `FixedAreaSpawner` has a **real 8-arg JVM constructor**, not only the synthetic default-argument
  one - so javac can reach it. (The factory is used anyway.)
* `FixedAreaSpawner.run(SpawnCause, Integer)` = `getZoneInput` + `runForArea`, one call.
* `SpawnCause`'s 2-arg ctor `checkNotNullParameter`s **only** `spawner` - the entity is genuinely
  nullable, so a lure *could* fire into an empty world. It requires a player anyway (below).
* 1.21.1 datapack folders are **singular**: `data/<ns>/recipe/`, `data/<ns>/loot_table/blocks/`.
  Checked against Cobblemon's own files.
* 1.21.1 recipes use `"result": {"id": ...}`, not `{"item": ...}`. Checked against
  `data/cobblemon/recipe/ability_shield.json`.
* `cobblemon:poke_bait` and `cobblemon:lure_ball` both exist. Checked against the lang file -
  and my first guesses (`cobblemon:lure`, `cobblemon:incense`) were both **absent**, so guessing
  would have shipped a dead recipe.

### The BlockEntity could not be registered, and the fallback is better

First draft had a ticking BlockEntity. **It does not compile:**
`BlockEntityType.Builder.of` takes a `BlockEntityType.BlockEntitySupplier`, and in the 1.21.1 srg
jar that nested interface is **package-private** - so no lambda outside
`net.minecraft.world.level.block.entity` can be passed. The build said
`BlockEntitySupplier has private access in BlockEntityType`.

Found by the compiler, which is the cheap way to find things.

**Scheduled ticks turned out better, not a workaround:**

* **Deterministic** - `level.scheduleTick(pos, this, 40)` fires after exactly 40 ticks. The Poke
  Snack uses `randomTick`, which fires on a per-section lottery governed by the `randomTickSpeed`
  gamerule - so a Snack-style farm's throughput silently depends on a setting unrelated to the mod.
  A farm is judged on predictable rate.
* **Persisted** - scheduled ticks live in the chunk tick list and restore on load, so a lure
  survives a restart with no NBT of our own.
* **No state to save** - a lure has nothing to remember. The BlockEntity was carrying weight it
  never needed.

Cost: the spawner is rebuilt per attempt rather than cached. At one attempt per 2s per block that
is cheaper than a ticking BlockEntity would have been.

### Two safety choices worth remembering

**The tick re-arms FIRST, unconditionally** - `scheduleTick` is the first statement in `tick()`,
before any early return or possible throw. At the tail, one transient failure would stop the block
**forever**, and a farm that quietly dies is the worst failure mode available here.

**Spawn failures are caught and logged once per session.** The factory reaches third-party
influence code through `influenceBuilders`; this mod has no business crashing a world because
another mod's influence threw, and a throw every 2s per lure would out-spam everything in the pack.

### Requires a player within 64 blocks

Not for correctness - `SpawnCause` accepts null. Two real reasons: an unattended lure would
otherwise run the whole pipeline forever for nobody (now it costs one distance test per 2s), and
the factory's influence builders include player-relative level logic, so handing it a real nearby
player is what makes lured Pokemon arrive at sensible levels.

### Tuning

Three constants at the top of `HubLure.java`; edit and re-run `python tools/build_mod.py hublure`.
Compiled in rather than a `ModConfigSpec` on purpose - that is more API surface to get wrong, and
this mod's value is that it compiles and works.

**`MAX_POKEMON_PER_CHUNK` is a density CAP, not a rate.**
`Spawner.calculateSpawnActionsForArea` counts nearby entities and declines to exceed it, so a full
farm stops spawning by design. Raising it raises the resident ceiling; it does not spawn faster
forever. 8.0 over a 25x25 footprint is ~2.4 chunks, so on the order of twenty resident Pokemon.

### Textures

`tools/build_lure_textures.py` generates both 16x16 faces - deep purple body, warm gold inlay, gold
aperture on the top face (the face you actually see on a farm floor). Generator rather than
hand-drawn for the same reason as `build_pixel_icons.py`: the palette is the decision.

### Test entry

`SMOKE-TEST.md` section **7f**, 11 checks. The most informative single one: **leave and rejoin the
world and confirm it is still spawning** - scheduled-tick persistence is the one behaviour with no
fallback if it is wrong.

Also added to `smoke_test.py`'s expected-jar list for the Cobblemon instance.
