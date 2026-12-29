# Smoke test

Updated **2026-11-08**. Covers every instance. Extends the 2026-11-05 list rather than replacing
it — everything that was in it is still here.

**The rule this list exists to enforce:** validation proves a dependency graph closes, and the
title screen proves mods construct. Neither proves a world loads. Both P0 bugs in the last round
lived in that gap. So **every instance has a world-creation gate, and it comes before anything
else.**

Mark each line pass / fail / skipped. A fail is more useful than a guess — paste the log line.

---

## −1. Static pre-flight — do this first, it costs seconds

```
python tools/smoke_test.py                      # all 18 instances
python tools/smoke_test.py --cobblemon          # deep Cobblemon checks
python tools/mixin_audit.py                     # is every injector still live?
python tools/loot_ref_audit.py                  # dead loot item refs
python tools/region_capability_check.py          # regional forms / paradox / weather / alphas
```

There is no point spending a launch on something a script already caught.

**Current state as of 2026-11-08: `PASS 112  WARN 22  FAIL 0` across all instances.** Nothing is
statically broken. The 22 warnings are all keybind clashes plus three notes worth knowing:

- **Knock-off Hermitcraft** has 16 datapack zips but **no `global_packs.toml`** — so they apply
  **per-world only**, not automatically to every world. If a HermitCraft datapack seems absent,
  that is why.
- **The Hub** and **Netherbound** have empty `datapacks/` directories.
- `smoke_test.py` found and we fixed **The Hub's broken title screen** (see §3a).

Gates to confirm before the game is worth launching:

- [ ] `smoke_test.py` reports **FAIL 0**
- [ ] `mixin_audit.py` shows no injector as **NO POINT / NO METHOD / NO CLASS**
- [ ] `loot_ref_audit.py` reports no dead item references

A `mixin_audit` failure means a mod updated underneath one of our mixins. It will not crash —
it will silently do nothing, which is worse.

**Close Prism entirely before any `--install` step.** Prism rewrites `instance.cfg` on exit.

---

## 0. Gate: does a world load at all?

Do this first for every instance. If it fails, stop testing that instance and report — nothing
after it is meaningful.

| Instance | World creates | First minute without crash | Notes |
|---|---|---|---|
| The Hub | ☐ | ☐ | Chunky removed; was `IllegalStateException: Chunky is not loaded` |
| Cobblemon NeoForge | ☐ | ☐ | EMI stack removed; was a 6,218-NPE loop. Watch for `hubtmfilter removed 17 of … TMs` in the log — that is the TM filter proving itself |
| Skyblock | ☐ | ☐ | |
| Caveblock | ☐ | ☐ | |
| Oceanblock | ☐ | ☐ | Expect an atoll, **not** a survival spawn |
| Netherbound | ☐ | ☐ | Expect a nether start, **not** void-on-a-tree |
| One Block | ☐ | ☐ | reported fine previously |
| One Chunk | ☐ | ☐ | |
| Lost Cities | ☐ | ☐ | Expect **cities** |
| Survival | ☐ | ☐ | reported fine previously |
| The Gauntlet | ☐ | ☐ | |
| Horror | ☐ | ☐ | **crashes on launch** — expected to fail until diagnosed |
| Creative Forge | ☐ | ☐ | reported fine |
| Creative Modern | ☐ | ☐ | reported fine |
| Creative Maximum | ☐ | ☐ | also: does the content actually appear? **Now also the region sculpting instance** — confirm Axiom opens |
| Knock-off HermitCraft | ☐ | ☐ | |

---

## 1. Starting kits — the `count` fix

Fixed but unplayed. Open the starting chest and check quantities, which should now be:

| Instance | Expected |
|---|---|
| Caveblock | oak_log **4**, oak_sapling **4**, dirt **16**, ice **2**, lava_bucket 1, torch **32**, wheat_seeds **4**, bone_meal **16**, bread **8** |
| Skyblock | ice 1, lava_bucket 1, sand **32**, melon_slice 1, pumpkin_seeds 1, sugar_cane 1, cactus 1, bamboo 1, obsidian **10** |
| One Chunk | oak_sapling **4**, lava_bucket 1, torch **32**, wheat_seeds **4**, bone_meal **16**, bread **8**, obsidian **10**, dirt **16** |
| Oceanblock | atoll chest, counts as authored |

☐ Any chest still showing 1 of everything → the fix didn't take; say which instance.

---

## 2. Known-open bugs — confirm they're still broken (or quietly fixed)

| Item | Instance | Check |
|---|---|---|
| No ores anywhere | Caveblock | ☐ dig out and look; also check if ore features are present at all |
| Phantom advancements on first block placed | all except The Hub | ☐ place one block, watch for 2 unearned advancements |
| No coliseum | The Gauntlet | ☐ |
| Not cities | Lost Cities | ☐ |
| Void start on a tree | Netherbound | ☐ |
| Survival spawn instead of atoll | Oceanblock | ☐ |
| Crash on launch | Horror | ☐ attach the crash report |

---

## 3. Cross-instance parity

| Check | |
|---|---|
| Each standalone has the Hub's shaders for its own gamemode | ☐ |
| Each standalone has the Hub's texture packs for itself | ☐ |
| Every instance has a custom icon in Prism | ☐ |
| Main menu matches the intended design | ☐ |

### 3a. The Hub's main menu — **fixed 2026-11-08, needs eyes**

This was **broken** and is the one item here with a brand-new fix. The working layout
`hub_title.txt` had `is_enabled = false` while four `hub_title_still_*.txt` layouts were enabled
and pointed at `hub_still_1..4.png` — which do not exist anywhere in the instance. Left behind by
parked menu work (item 13). The working layout is re-enabled and the four stills are disabled.

- [ ] Title screen shows background and wordmark, **no missing-texture checkerboard**
- [ ] Buttons are where they should be and clickable
- [ ] Pause and multiplayer screens render (`hub_pause.txt`, `hub_multiplayer.txt`)
- [ ] Loading screen shows the progress bar (`hub_loading.txt`)

FancyMenu does not log a useful error for a missing texture. If it looks wrong, re-run
`smoke_test.py --instance "The Hub"` — the `fancymenu assets` check names the exact layout and path.

---

## 4. The Hub specifically

Still largely unplayed. These have never been confirmed in game:

| Check | |
|---|---|
| Hub lobby spawns correctly | ☐ |
| All 11 portal blocks transit to the right pocket | ☐ |
| Return portal in each pocket goes home | ☐ |
| Crafting gate blocks a denied recipe (watch for `crafting gate LIVE:`) | ☐ |
| Quest book shows only the current pocket's chapters | ☐ |
| Lost Cities pocket generates cities | ☐ |
| Distant Horizons LOD renders (and no Chunky crash) | ☐ |
| Five FancyMenu screens render | ☐ |
| `hubregdumpneo` writes a registry dump ~15s into a world | ☐ |
| `hubchunkyfix` and `hubclientperf` load clean | ☐ |

`hubregdumpneo` gives the NeoForge packs their own registry authority, so `loot_ref_audit.py`
and `registry_gap.py` stop depending on a capture from Kewz's server.

---

# Cobblemon NeoForge — the deep pass

Roughly eight unverified changes are batched together here. **The ordering below is deliberate:
the first thing that fails tells you which change broke it.** Bisect order is at the end.

## 5. Boot and load

| Check | |
|---|---|
| Launches to the main menu without a crash | ☐ |
| **No `Mixin apply failed`** for `hubapidrift`, `hubcobblebase`, `hubtmfilter`, `hubclientperf`, `hubmoveweight`, `hubnospin`, `hubraidtypes`, `hubtypesheet` | ☐ |
| `hublure` loads (new, mixin-free — a registration error would show as a `DeferredRegister` failure) | ☐ |
| No `Failed to load datapack` / `Couldn't load data pack` | ☐ |
| A **new** world generates and you spawn in | ☐ |
| `POKE-BIOME_TESTER` (existing save) still loads | ☐ |
| No `Unknown biome` / `Failed to get element` spam | ☐ |
| Terralith biomes appear, not just vanilla | ☐ |
| `hubtmfilter removed 17 of … TMs` appears on world load | ☐ |

Both worlds matter: the **new** one tests the compiled mixin defaults, the **existing** one tests
that nothing we changed broke a save.

**If it hangs before the menu** rather than crashing, that is the shape of the P0 bug — take a
`jstack` and look for the render thread in `Font.width`.

**If a mixin apply fails**, the message names the mod. Pull that one jar out, relaunch, carry on,
then fix it with `tools/javap_diff.py`.

## 6. ⚠ THE P0 HANG — Cobbledex move pages. Highest priority in this document.

The original symptom was **967 seconds of render-thread CPU**: Cobbledex's TM/move pages
multiplied by emojiful's `Font.width` regex. `hubtmfilter-1.1.0.jar` is the demonstrated fix
(17 of 704 entries filtered, matching the static prediction exactly).

- [ ] Open the Cobbledex
- [ ] Open a Pokémon with a **large movepool** — Mew, Smeargle, Clefable, Blissey
- [ ] Click into its **Moves / TM** page
- [ ] Renders in **under a second**. No freeze, no stutter
- [ ] Scroll the full move list top to bottom — still smooth
- [ ] Repeat on three more Pokémon
- [ ] Open the REI/EMI/JEI Cobbledex panel for one of them
- [ ] JEI opens and indexes without freezing
- [ ] Creative inventory opens without a long freeze

Related config, **verified on disk but not asserted as the fix**: `emojiful.json` has
`renderEmoji: true`, `emojiAutocomplete: true`, `enableLoadTwemoji: false`;
`cobbledex-rei-emi-jei.json` has `showMoves: true`, `showLegacyMoves: true`.

If it hangs, the fastest narrowing: set `showLegacyMoves: false`, retest; then
`renderEmoji: false`, retest. Whichever clears it names the side needing the real fix.

## 7. Cobblebase un-nerf — four pieces

Three are mixins in `hubcobblebase` (so the fix survives a **new world**, since both of
Cobblebase's settings files are per-world) and one is a datapack.

### 7a. Pasture range — `PastureRangeDefaultMixin`

Compiled default raised **10 → 24**. Verified in bytecode: `pastureRangeMax` is the only `10` in
that constructor, so the `@ModifyConstant` is unambiguous.

- [ ] In a **brand new** world, open the Cobblebase admin panel
- [ ] **Pasture Range Max reads 24**, not 10
- [ ] A gatherer or builder actually reaches ~24 blocks from the pasture

The new world is the whole point — the old save reads 24 because its file was edited.

### 7b. Job cooldowns — `JobCooldownDefaultsMixin`

Twenty cooldowns seeded at 1.2.0 values. **Gap-fill only** — never overwrites an existing
override, so a saved file or an admin choice always wins.

- [ ] In a **new** world: harvester is **10s**, not 60s
- [ ] Fishing is **60s**, not 300s
- [ ] The twelve finders are **240s**, not 300s
- [ ] In `POKE-BIOME_TESTER` the saved overrides are untouched (brew_fuel 80, finders 240)

### 7c. Growth aura — `GrowthAuraMixin`

Pulse interval `600L → 60L`; `getCropsPerPulse` returns 2/4/6/10/16 by tier.

- [ ] Place a growth aura pasture beside a crop field
- [ ] Crops tick up roughly **every 3 seconds**, not every 30
- [ ] Higher tiers affect more crops per pulse

### 7d. Pasture drops — `datapacks/cobblebase-unnerf.zip`

29 loot tables. Handles both halved `set_count` **and** the tables where 1.3.0 *deleted*
`set_count` entirely (the mining nerf).

- [ ] `/datapack list` shows `cobblebase-unnerf` **enabled**
- [ ] Gatherer/miner stack sizes feel pre-2.0, not halved
- [ ] Mining drops are present at all (the deleted-function case)

### 7e. Max working Pokémon — nothing to do, and why

You named this as one of the two nerfs. **Checked, and there is no nerf to undo in 2.0.1.**
`maxWorkingPokemonPerPasture` defaults to **0**, and `BaseManager.isWorkerOverCap` returns
`false` whenever the value is `<= 0` — so **0 means uncapped**. Nothing in the pack sets it
otherwise, and the existing save has it at 0 too.

- [ ] Admin panel shows **Max Working Pokémon = 0 / unlimited**
- [ ] More than ten Pokémon can work one pasture at once

If that cap *is* biting in play, it is being set somewhere I have not found — say so and it
becomes a real bug rather than a closed question.

What most likely *felt* like a working-Pokémon nerf is **7a**: 1.3.0 clamped every active job's
radius to 10 (gatherer and builder from 24, harvester and irrigator from 20), which makes most of
a pasture's Pokémon useless without reducing their number.

### 7f. The Lure Beacon — `hublure`, brand new, never run

Item 68 — the Pokémon farm block. **Built and installed today; nothing about it is verified.**
Full detail in `mod-src-lure/NOTES.md`.

Craft it: gold ingots in the corners, amethyst top and bottom centre, `cobblemon:poke_bait` left
and right, `cobblemon:lure_ball` in the middle.

- [ ] The recipe appears in JEI/EMI/REI and can be crafted
- [ ] The **item model renders** (purple with gold inlay — generated, never seen)
- [ ] The **block model renders** when placed, and the top face shows the gold aperture
- [ ] It emits light (level 10 — so it does not become a dark spot that spawns hostiles on itself)
- [ ] Mining it with a pickaxe **returns the block** (loot table + `requiresCorrectToolForDrops`)
- [ ] **Pokémon spawn near it, noticeably more than 20 blocks away**
- [ ] Spawns still look *legal* — right species for the biome, not nonsense. The whole design goes
      through Cobblemon's own factory specifically so density rises and nothing else does
- [ ] Stand 70+ blocks away: spawning **stops** (64-block activation range)
- [ ] Break and replace it: spawning resumes
- [ ] Leave and rejoin the world: **it is still spawning** (scheduled ticks are persisted)
- [ ] No `lure spawn attempt failed` in the log (logged once per session if it happens)

The most informative single check is the second-to-last: scheduled-tick persistence across a
reload is the one behaviour with no fallback if it is wrong.

If density feels weak, `MAX_POKEMON_PER_CHUNK` in `HubLure.java` is the knob — it is a *cap* on
residents, not a rate, so a full farm declines further spawns by design. Edit and re-run
`python tools/build_mod.py hublure`.

## 8. Latent API crashes — `hubapidrift`

Six mixins guarding five verified crash paths from Kotlin API drift. **Latent** — they crash only
when the specific feature is used, which is why they went unnoticed.

- [ ] **Cobblemon Quests** — open the quest book, complete a Dex quest (`CobblemonQuestsDexMixin`, `CobblemonTaskDexMixin`)
- [ ] **Battle Tower** — start a run, use a move, finish a battle (`BattleTowerMoveMixin`, `BattleTowerDispatchMixin`)
- [ ] **Battle Extras** — enter a battle, names render on the HUD (`BattleExtrasDisplayNameMixin`)
- [ ] **Myths & Legends** — trigger a force-spawn (`MythsForceSpawnMixin`)

A `NoSuchMethodError` or `AbstractMethodError` in any of these means that target drifted again;
`tools/javap_diff.py` finds the new signature. `BattleExtrasDamageMixin` was **deleted on purpose**
(now in `reference/removed-mixins/`) — do not expect it.

## 9. Connector + the 14 Kewz jars

Sinytra Connector 2.0.0-beta.17 + Forgified Fabric API 0.116.15, running Fabric mods on NeoForge.

- [ ] Connector loads; **no** `Failed to transform` for any `+kewz.` jar
- [ ] Catch-rate display appears when throwing a ball
- [ ] Beams render on a legendary spawn
- [ ] Pokébelt opens
- [ ] Battle Extras tooltips show
- [ ] `cobblecoop` and `cobbledollars-villagers-overhaul` load clean
- [ ] Grassier grass renders
- [ ] No mod is missing that you expect from Kewz's pack

`tools/connector_experiment.py --remove` is the reversible undo — it moves our retired NeoForge
jars back out of `reference/retired-neoforge-jars/`. Use that rather than pulling jars by hand.

## 10. Unmodeled species strip

Kewz's method: roster cut to modelled species only, with a transitive evolution closure so no
line ends in a gap.

- [ ] Dex shows no entry that renders blank or as a missing model
- [ ] Every visible evolution chain completes
- [ ] Wild spawns are all things you can actually see
- [ ] No `Failed to load model` spam on spawn
- [ ] Pokémon spawn at all, and spawn variety looks sane

## 11. Legendary Monuments loot

Four tables were silently dropped at load because they named removed Cobblemon items. Fixed by
`datapacks/hub-legendarymonuments-lootfix.zip` (`tomato_berry` → `tamato_berry`, two `_sprout`
ids dropped). **A dropped table generates nothing at all** — empty chests were the symptom.

- [ ] `/datapack list` shows `hub-legendarymonuments-lootfix` enabled
- [ ] No `Couldn't parse loot table` for `legendarymonuments:` at startup
- [ ] Find or `/place` a Legendary Monuments structure — **its chests are not empty**

## 12. Keybinds

15 changes applied; 1,064 shadowed bindings found fleet-wide.

- [ ] Quest book opens on **U**
- [ ] Zoom works on **Z**
- [ ] Minimap top-right, showing the biome name
- [ ] No Cobblemon action silently dead (party, pokédex, throw, ride, summon)

`smoke_test.py` still reports **38 keys bound more than once** here (and 10–50 per instance
fleet-wide). That is expected residual, not a regression — most are harmless because they are on
different screens. Only chase one if an action you actually want is dead.

---

## 13. Known issues — do NOT chase these

Everything here is already characterised. Seeing it is not a new bug and not a regression.

| what you will see | status |
|---|---|
| `[lithostitched]: Couldn't find template pool reference: minecraft:` — **dozens per run** | **Real, known, unfixed** (item 76). Four `legendarymonuments` NBT files carry a literal `minecraft:` pool. Counts swing **32–58 run to run** — that is variance, not progress. Pagoda burned towers and turnback_cave connectors silently fail to attach. `hubworldgenfix` targets the wrong seam and is deliberately **not installed** |
| 38 duplicate keybinds (10–50 elsewhere) | expected residual (§12) |
| `//` comments in `lithostitched.json`, `wild_battle_api_rules.json`, `bp_shop_items.json` | JSONC, intentional. `smoke_test.py` parses it correctly |
| UTF-8 BOM on `cobblemon-additions`' `village_pokemon.json` | upstream, harmless |
| `cobblemon-novalidation` absent | **disabled on purpose** — it was a certain crash |
| no `hub_still_*.png` | menu stills **disabled on purpose** until the hub redesign (item 13) |
| HermitCraft datapacks not auto-applying | no `global_packs.toml` there — they are per-world only |
| Horror crashes on launch | known, undiagnosed (§0) |

---

## 14. Bisect order, if the Cobblemon boot breaks

Pull in this order — likeliest culprit and cheapest loss first. Relaunch after each.

1. **`hubcobblebase`** — 3 mixins, two of them `@ModifyConstant` on obfuscated Kotlin defaults.
   Highest drift risk, lowest cost to lose.
2. **`hubapidrift`** — 6 mixins across 4 third-party mods. Most surface area.
3. **`hubtmfilter`** — but if removing it brings the hang back, that is a *result*, not a failure.
4. **The 14 `+kewz.` Fabric jars** — `connector_experiment.py --remove`.
5. **Connector + Forgified Fabric API** themselves.
6. **The datapacks** — rename `datapacks/` to `datapacks.off/` to drop all 31 at once.

A crash that survives all six is upstream, not ours.

---

## What this cannot tell you

- **Performance feel.** Needs ~21 days of ordinary play, not a test session.
- **Spawn rates.** Needs measurement over time in one place; the Pokémon-farm work (item 68)
  depends on it.
- **The summary screen.** Needs eyes. Established *not* to be a mixin conflict (item 75), so
  whatever is off is cosmetic.
- **Whether Axiom runs under Connector.** Worth trying while you are in there (region pipeline),
  but expect it to fail — 102 mixins, a `preLaunch` entrypoint, and Sodium-compat mixins chosen by
  a plugin keyed on the Fabric mod id `sodium`, in an instance running `sodium-neoforge`.

## How to report

For any fail, the useful thing is:

1. which instance
2. what you did
3. the matching log line, or the crash report path

`latest.log` and `crash-reports/` are both under
`%APPDATA%\PrismLauncher\instances\<name>\minecraft\`.

A fail with a log line is worth more than ten passes.
