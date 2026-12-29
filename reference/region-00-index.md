# The eleven regions — index and build order

All eleven specced. Each region is 3,000 × 3,000 blocks of authored area, its own continent in one
world ocean. Pipeline in `region-build-pipeline.md`; per-region detail in the files below.

## The regions

| # | Region | Settlements | Routes | Confidence | The one thing that defines it |
|---|---|---|---|---|---|
| 1 | [Kanto](region-01-kanto-spec.md) | 10 + Plateau | 28 | **verified** (39 checks) | the reference region; everything documented |
| 2 | [Johto](region-02-johto-spec.md) | 10 + Plateau | 22 | **verified** (33 checks) | Mt. Silver facing Kanto across the ocean |
| 3 | [Hoenn](region-03-hoenn-spec.md) | 16 | 34 | topology confirmed | **half of it is ocean** |
| 4 | [Sinnoh](region-04-sinnoh-spec.md) | 14 | 30 | topology confirmed | **Mt. Coronet bisects the region** |
| 5 | [Unova](region-05-unova-spec.md) | 14 | 23 | topology confirmed, 1 source error found | **a ring**; bridges, not towns |
| 6 | [Kalos](region-06-kalos-spec.md) | 15 | 22 | topology confirmed | a **star** around Lumiose; 3 clean biome bands |
| 7 | [Alola](region-07-alola-spec.md) | ~14 sites | — | islands confirmed | **4 islands** — already the project's own shape |
| 8 | [Galar](region-08-galar-spec.md) | 11 | 10 (no detail) | cities confirmed, routes not | the **Wild Area** already works like Minecraft |
| 9 | [Paldea](region-09-paldea-spec.md) | 10 | none (open world) | compass hints only | **Area Zero** — the project's centrepiece |
| 10 | [Hisui](region-10-hisui-spec.md) | 1 village + 5 areas | none | areas confirmed | **it is Sinnoh's terrain** — reuse the heightmap |
| 11 | [Orre](region-11-orre-spec.md) | 6 | **none in canon** | positions mostly invented, by design | desert; the space between towns is **ours to invent** |

Confidence degrades at region 3 for a specific reason: the Pokémon 3D wiki's compass-quadrant
tables, which gave Kanto and Johto their cross-checks, only cover those two regions. From Hoenn on
the backbone is Pikapedia's verbatim route descriptions plus Pokémonism's location lists. Each spec
states its own confidence rather than pretending to uniformity.

## Build order — this is not dex order

| when | region | why there |
|---|---|---|
| 1st | **Kanto** | the strictest reference. Proves the pipeline against something that can be got wrong |
| 2nd | **Orre** | no canon terrain at all. Proves the pipeline with the brakes off |
| then | Hoenn, Unova, Kalos, Alola, Galar, Paldea | any order |
| late | **Sinnoh** | must precede Hisui |
| last | **Hisui** | **duplicates Sinnoh's finished heightmap** |

**Kanto then Orre** covers both kinds of work — faithful reproduction and free design — before
committing to the other nine.

**Sinnoh before Hisui is the one hard constraint.** Hisui is Sinnoh's land in an earlier era, so its
terrain is a copy of Sinnoh's with the cities stripped. Building Hisui first means doing that
terrain twice — the only avoidable mistake available in the plan.

## rad-gyms: all 18 type entrances get a home

| region | types first claimed |
|---|---|
| Kanto | rock, water, electric, grass, poison, psychic, fire, ground |
| Johto | flying, bug, normal, ghost, fighting, steel, ice, dragon |
| Kalos | **fairy** (Valerie) |
| Alola | **dark** (Nanu) — the last one |

Hoenn, Sinnoh, Unova, Galar and Paldea reuse types already claimed. **Nothing in rad-gyms is
surplus**, and Unova's Striaton uses three entrances on one building (grass/fire/water).

Two regions do not use gyms at all: **Hisui** (pre-gym era — five open-field Noble Pokémon arenas
instead) and **Orre** (Colosseums — and `structure_inventory.py`'s 15 arena/stadium pieces beyond
rad-gyms finally have a home). **Galar's gyms are stadiums**, so there the entrance is the front
door of a much larger build, and it competes with Orre for those same 15 pieces.

## Effort, roughly

Not all regions cost the same, and it is not proportional to location count.

**Cheapest:** Hisui (duplicated terrain), Orre (barren desert, invented freely), Alola (mostly
ocean), Hoenn (half ocean despite having the most locations).

**Dearest:** Kanto (strict reference, dense route network), Unova (bridges are all hand-built),
Kalos (15 settlements and four signature structures), Galar (stadium interiors).

**Best value for impact:** Paldea. Area Zero is the most dramatic location in any region, it is
*terrain* rather than architecture, and terrain is the cheap half of the pipeline.

## Things to build rather than place

The structure inventory covers ordinary towns well. These are the ones nothing ships:

| region | build |
|---|---|
| Hoenn | **Fortree** in the canopy, **Sootopolis** in a crater, **Pacifidlog** floating |
| Johto | **Ecruteak's two towers** (intact beside burned), the **Glitter Lighthouse** |
| Kalos | **Prism Tower**, the **Tower of Mastery**, Coumarine's **monorail**, Couriway's **waterfall** |
| Unova | every **bridge** — Skyarrow, Driftveil Drawbridge, Tubeline, Village, Marvelous |
| Alola | **Seafolk Village** (moored boat-homes), **Po Town** (build it well, then wreck it), **Aether Paradise** |
| Galar | **Glimwood Tangle** + Ballonlea glowing inside it; stadium bowls |
| Paldea | **Area Zero** — a terraced crater at the continent's centre |
| Unova | Nacrene's gym **inside a museum**, Mistralton's **inside a hangar** |
| Orre | **Phenac** and **Agate** — green, against a region of dust |

## Open questions that span regions

**Four Cobblemon capability checks — ALL FOUR NOW ANSWERED.** Run
`python tools/region_capability_check.py`.

| # | capability | verdict |
|---|---|---|
| 1 | **Regional forms** | **YES.** Resolver-bound models exist: Alolan **21 of 23**, Hisuian **16 of 27**, Galarian **18 of 23**, Paldean **5 of 5**. **Hisui is viable.** |
| 2 | **Paradox Pokémon** | **PARTIAL.** All 20 species files ship, but only **6 of 20 have geometry**. Area Zero gets six paradox species, not twenty. |
| 3 | **Weather-driven spawns** | **YES, fully — and better than hoped.** |
| 4 | **Size / alphas** | **YES.** `cobblemonalphas-1.4.1` and `CobblemonSizeVariationNeoforge-1.4.0` are both already installed. |

On (3), `SpawningCondition` carries `isRaining`, `isThundering`, `moonPhase` and `timeRange` — and
all four are *already used by shipped spawn data* (1,759 uses of `timeRange`, 657 of `isRaining`,
92 of `moonPhase`, 64 of `isThundering`), so the JSON spellings are confirmed against real files
rather than read off a class. **Galar's Wild Area is pure datapack, no code.** There is no
`isSnowing`, but Minecraft snow *is* rain in a cold biome, so `isRaining` in a snowy band covers it.

On (1), the test that matters is not a `forms` entry — base Cobblemon declares regional forms it has
no model for. It is whether a **resolver** binds that aspect to geometry. Hisuian Growlithe, for
instance, is declared and **unmodelled**; the 16 that count are ones with resolver evidence.

### Two bonus findings from the same pass

**All six coordinate fields exist** — `minX`, `maxX`, `minY`, `maxY`, `minZ`, `maxZ`, all `Float`,
plus a `dimensions` list. Worth stating because **no shipped spawn file anywhere uses `minZ` or
`maxZ`** — they are in the API but unexercised, so the region boxes are the first thing to use
them. Full 3D boxes work; just expect to be the first caller.

**Cobblemon already does region-locking by coordinate.** `0422_shellos.json` uses `minX`/`maxX` to
separate Shellos's east and west sea forms. The exact technique the eleven regions need has a
working precedent shipped in the mod.

Two further condition keys turned up that the pack can already use: **`sereneSeasons`**
(e.g. `["WINTER"]` — SereneSeasons is installed) and **`lunarEvent`**
(e.g. `enhancedcelestials:blood_moon`).

**One design decision, raised twice and now unavoidable: water traversal.** Hoenn's 16 sea routes
and Alola's four islands both need the player to cross open ocean routinely. Canon uses Ride
Pokémon; we have no Ride system. Boats are cheap, a Cobblemon water mount is faithful. This affects
how far apart Alola's islands and Hoenn's eastern islands should sit, so it wants deciding before
either is built.

**Smaller, per-region, all recommended and none urgent:**

* Kanto's **Sevii Islands** — phase 2, after mainland Kanto (decided)
* Unova's **B2W2 routes 19–23** + Aspertia/Floccesy/Virbank — include; one dead corner filled
* Galar's **Isle of Armor** and **Crown Tundra** — include; unlike Sevii these carry real content
* Hisui and Sinnoh being **two continents of identical shape** — keep both, place them at opposite
  ends of the ocean so the resemblance is a discovery
* Paldea's **Pokémon League** position and its **Path of Legends / Starfall Street** sites — the
  only placements in the eleven with no source behind them
* Hisui's **noble Pokémon per area** — Pikapedia appears to conflate nobles with ride mounts
