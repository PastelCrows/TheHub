# Galar — build spec at 3,000 blocks

Region eight. Based on the **United Kingdom**, and oriented **south to north**: you start at
Postwick in the far south and finish at Wyndon, the capital, in the far north. A single long
journey up the map, which is the simplest overall shape of the eleven.

**Confidence — lower on routes, higher on everything else.** Pikapedia gives city descriptions,
gym types and landmarks, but **no route descriptions at all** for Galar. That is partly the
source and partly the region: Galar's numbered routes are short connectors, and the memorable
geography is the **Wild Area** plus the named locations. Settlement order and the overall
south-to-north progression are solid; the routes below are the canon sequence without
per-route detail.

## Galar's Wild Area already works the way Minecraft does

This is the find, and it changes how Galar should be built.

The **Wild Area** is a large open zone in the middle of the region with a free camera, **visible
roaming Pokémon**, and spawns that **change with the weather**. No route corridors, no scripted
encounters — you wander and what you meet depends on where you are and what the sky is doing.

That is *already* how a Cobblemon Minecraft world behaves. Every other region has to be adapted
from corridor-based encounters into open terrain. **Galar's centre needs no adaptation at all** —
it is the one canon Pokémon location that was designed with the same assumptions.

Two consequences worth acting on:

1. **Galar is the cheapest region to make feel right.** Build a big open middle, paint biomes,
   let weather drive spawns, and it is faithful by default.
2. **Weather-driven spawns are confirmed available** — `isRaining`, `isThundering`, `moonPhase`
   and `timeRange`, all already used by shipped spawn data. So the Wild Area is not a prototype
   risk; it is buildable today with a datapack. Details in the spawn section below.

## The eleven settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Postwick | — | a small **farming village**; Leon and Hop's home |
| 2 | Wedgehurst | — | the regional **research station** |
| 3 | Motostoke | **Fire** | Kabu; a **steam-powered industrial city** — opens the challenge |
| 4 | Turffield | **Grass** | Milo; a farming town with mysterious **geoglyphs** |
| 5 | Hulbury | **Water** | Nessa; seaside **fishing port**, famous restaurant |
| 6 | Hammerlocke | **Dragon** | Raihan; **Galar's largest city, split by an ancient vault** |
| 7 | Stow-on-Side | **Fighting** *or* **Psychic** | Bea or Allister — **version exclusive**; built into a mountainside |
| 8 | Ballonlea | **Fairy** | Opal; "a glowing town in a glowing forest" |
| 9 | Circhester | **Rock** *or* **Ice** | Gordie or Melony — **version exclusive**; snowy resort with **hot springs** |
| 10 | Spikemuth | **Dark** | Piers; a **run-down former gym town**, Marnie's home |
| 11 | Wyndon | — | the **gleaming capital**; Wyndon Stadium hosts the Champion Cup |

### The version-exclusive gyms are a free win

Stow-on-Side is Fighting **or** Psychic, and Circhester is Rock **or** Ice, depending on Sword or
Shield. We are not bound to pick one. **Build both pairs** — two gym entrances per city — and
Galar gets ten gyms instead of eight at no extra design cost, using rad-gyms entrances that
already exist.

### Galar's gyms are stadiums, and that is the architectural brief

Every Galar gym is a **football stadium** with a roaring crowd — not a building with a themed door.
This is the one region where the rad-gyms entrance is the *least* of the build: what Galar needs is
large stadium shells, with the type-themed entrance as the front door.

`tools/structure_inventory.py` buckets `gym` on a regex including **arena / coliseum / colosseum /
stadium** and found **15 pieces beyond rad-gyms' 18**. Orre wants those too (it is built out of
Colosseums), so check whether there are enough to serve both — and if not, Galar's stadiums are
the better place to spend hand-building effort, because the crowd-filled bowl is the whole point.

## Grid layout, 0,0 = south-west corner

North = +Z. One long south-to-north journey, with the Wild Area occupying the middle.

| Place | X | Z | note |
|---|---|---|---|
| Postwick | 1,400 | 200 | far south — the start |
| Slumbering Weald | 1,250 | 300 | the misty wood beside Postwick |
| Wedgehurst | 1,350 | 450 | |
| **Wild Area** | **1,500** | **900** | the open middle — large, not a point |
| Rolling Fields | 1,400 | 800 | inside the Wild Area |
| Watchtower Ruins | 1,600 | 850 | inside the Wild Area |
| Galar Mine | 1,350 | 1,050 | |
| Motostoke | 1,250 | 1,200 | industrial, steam |
| Hulbury | 1,600 | 1,350 | seaside, east |
| Turffield | 900 | 1,450 | farmland, west |
| **Hammerlocke** | 1,500 | 1,750 | largest city, central, split by the vault |
| Stow-on-Side | 1,100 | 2,000 | into the mountainside |
| Glimwood Tangle | 950 | 2,150 | the glowing forest |
| Ballonlea | 850 | 2,200 | inside Glimwood Tangle |
| Circhester | 1,700 | 2,250 | snow, hot springs |
| Spikemuth | 2,200 | 1,900 | east, run-down, gated |
| **Wyndon** | 1,600 | 2,700 | far north — the capital |
| **Isle of Armor** | 2,500 | 400 | DLC; island in the south-east sea |
| **Crown Tundra** | 800 | 2,700 | DLC; far north-west, snowbound |

## Routes

Galar's routes are numbered 1–10 and function as short connectors between the places above,
running broadly south to north. No per-route descriptions are available, so rather than invent
them, the build order is the settlement sequence:

Postwick → Wedgehurst → **Wild Area** → Motostoke → Turffield → Hulbury → back through the
Wild Area → Hammerlocke → Stow-on-Side → Ballonlea → Circhester → Spikemuth → Wyndon.

The Wild Area being crossed **twice**, in the middle of the journey, is canon and worth preserving:
it is the hub the whole region pivots on, not a zone you pass once.

## The two DLC areas fit the plan unusually well

**Isle of Armor** is an island and **Crown Tundra** is a snowbound highland, both reached
separately from the mainland. Under the continent plan they are simply two more pieces of Galar's
continent — an offshore island and a northern extremity — needing no special handling.

**Recommendation: include both.** They cost two sub-areas and they are where a large share of
Galar's distinctive content lives. Unlike Kanto's Sevii Islands (deferred to phase 2), these are
not post-game filler — Crown Tundra in particular carries the legendary content.

## Landmarks

| Landmark | Location |
|---|---|
| **Wild Area** | the open middle of the region |
| Rolling Fields | within the Wild Area |
| Watchtower Ruins | within the Wild Area |
| **Slumbering Weald** | beside Postwick — misty, story-critical |
| Galar Mine | between Motostoke and the Wild Area |
| Turffield geoglyphs | Turffield — hillside line figures |
| Hammerlocke Vault | inside Hammerlocke, splitting the city |
| **Glimwood Tangle** | the glowing forest around Ballonlea |
| Circhester hot springs | Circhester |
| Wyndon Stadium | Wyndon — the Champion Cup |
| **Isle of Armor** | DLC — island, south-east |
| **Crown Tundra** | DLC — far north-west |

**Glimwood Tangle and Ballonlea are the atmospheric centrepiece** — a bioluminescent forest with a
town glowing inside it. Minecraft has the blocks for this and nothing in the structure inventory
does it, so it is a hand build and worth it.

## Spawn locking

A 3,000 box, `gen8` covering dex 810–905.

**CHECKED — weather spawns are fully supported, so the Wild Area is the most mechanically
interesting zone in the project, for near-zero build cost.**

`SpawningCondition` carries **`isRaining`**, **`isThundering`**, **`moonPhase`** and **`timeRange`**
alongside `canSeeSky` and the light fields. Better still, all four are **already used by shipped
spawn data** — 1,759 uses of `timeRange`, 657 of `isRaining`, 92 of `moonPhase`, 64 of
`isThundering` — so the JSON spellings are confirmed against real working files rather than read
off a class.

**The Wild Area is pure datapack. No code.** There is no `isSnowing`, but Minecraft snow *is* rain
in a cold biome, so `isRaining: true` inside a snowy band covers it.

Two bonus keys the pack can use here: **`sereneSeasons`** (e.g. `["WINTER"]` — SereneSeasons is
installed) and **`lunarEvent`** (e.g. `enhancedcelestials:blood_moon`).

[Pokémonism's Galar index](https://pokemonism.com/locations/region/galar) for encounter lists.

## Sources

City descriptions, gym types and landmark list: [Galar Map — Pikapedia](https://pikapedia.com/world-map/galar).
That source carries **no route descriptions** for Galar, which is recorded above rather than
filled in by guesswork.
Location cross-check and encounter data: [Pokémonism Galar](https://pokemonism.com/locations/region/galar).
