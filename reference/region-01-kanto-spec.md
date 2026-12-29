# Kanto — build spec at 3,000 blocks

The prototype region. Scale fixed at **3,000 x 3,000 blocks** of traversable area; everything
past the border treeline is ordinary worldgen, as is the ocean between continents.

**Confidence note — now largely resolved.** Bulbapedia returned 403 and two wikis rate-limited,
so no canon map image was fetched. Instead the layout was checked a different way, which turned
out to be better: the Pokémon 3D wiki labels every Kanto location with its **compass quadrant**
(Western / Central / Northern / Eastern / Southern / Regional Border), for all eleven settlements
*and* all 28 routes. Every one of them agrees with the grid and route table below — 39 independent
checks, zero contradictions. Route endpoints for 1, 2, 11, 12, and 13–21 are separately confirmed
against Bulbapedia route pages and the Dragonflycave FRLG walkthrough.

What remains unverified is only **metric** placement — exact distances and the shape of coastlines
and mountain edges. Quadrants and topology are solid; the numbers below are a sane first pass to
be nudged against a canon map when the build tool is picked. Nothing here should block starting.

## The ten settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Pallet Town | — | start; small, two houses + lab |
| 2 | Viridian City | **Ground** (8th) | gym locked until late |
| 3 | Pewter City | **Rock** (1st) | museum |
| 4 | Cerulean City | **Water** (2nd) | |
| 5 | Vermilion City | **Electric** (3rd) | port, S.S. Anne |
| 6 | Lavender Town | — | Pokémon Tower |
| 7 | Celadon City | **Grass** (4th) | department store, Game Corner |
| 8 | Saffron City | **Psychic** (6th) | Silph Co.; the central hub |
| 9 | Fuchsia City | **Poison** (5th) | Safari Zone |
| 10 | Cinnabar Island | **Fire** (7th) | island; Pokémon Mansion |

Plus **Indigo Plateau** — the Elite Four, past Victory Road, in the far north-west.

## Grid layout, 0,0 = south-west corner

Coordinates are the centre of each settlement on the 3,000 x 3,000 plane. North = +Z.

`Q` is the canon quadrant from the Pokémon 3D wiki — all eleven match.

| Place | Q | X | Z | why there |
|---|---|---|---|---|
| Pallet Town | W | 600 | 300 | south-west coast |
| Viridian City | W | 600 | 800 | due north of Pallet |
| Pewter City | W | 600 | 1,700 | north again, past the forest |
| Cerulean City | N | 1,500 | 1,900 | north-centre, east of Pewter |
| Saffron City | C | 1,500 | 1,300 | dead centre — everything routes through it |
| Celadon City | C | 1,000 | 1,300 | due west of Saffron |
| Lavender Town | E | 2,100 | 1,300 | due east of Saffron |
| Vermilion City | C | 1,500 | 750 | due south of Saffron, on the coast |
| Fuchsia City | S | 1,900 | 400 | southern coast, east |
| Cinnabar Island | S | 700 | 150 | island off the south-west |
| Indigo Plateau | B | 250 | 2,100 | far north-west, past Victory Road |

Spacing lands around 500–900 blocks between neighbours — roughly 90–160 seconds at sprint,
which is the "journey" feel the 3,000 scale was chosen for.

## Routes

`Q` is the canon compass quadrant (W/C/N/E/S/B for border) — the cross-check column. All 28 agree
with the grid.

| Route | Q | Connects | Build note |
|---|---|---|---|
| 1 | W | Pallet → Viridian | gentle grass, the tutorial road |
| 2 | W | Viridian → Pewter | **through Viridian Forest**; Diglett's Cave north entrance |
| 3 | W | Pewter → Mt. Moon | rising ground |
| 4 | N | Mt. Moon → Cerulean | |
| 5 | C | Cerulean → Saffron (north gate) | Underground Path 5–6 entrance |
| 6 | C | Saffron (south gate) → Vermilion | Underground Path 5–6 other end |
| 7 | C | Saffron (west gate) → Celadon | Underground Path 7–8 entrance |
| 8 | E | Saffron (east gate) → Lavender | Underground Path 7–8 other end |
| 9 | N | Cerulean → Rock Tunnel west entrance | |
| 10 | N | Rock Tunnel → Lavender | Power Plant sits off it |
| 11 | E | Vermilion → east, to Route 12 | **Diglett's Cave south terminus** — shortcut to Pewter |
| 12 | E | Route 11 → Lavender (north) and Route 13 (south) | "Silence Bridge"; piers over water |
| 13 | E | Route 12 → south | maze-ish, winding |
| 14 | E | Route 13 → west | continues the maze |
| 15 | S | Route 14 → Fuchsia, from the north | |
| 16 | C | Celadon → west, Cycling Road north end | |
| 17 | C | Cycling Road — long north–south descent | the one real "highway" |
| 18 | S | Cycling Road south → Fuchsia | |
| 19 | S | Fuchsia → south, open water | surf |
| 20 | S | Route 19 → west, Seafoam Islands → Cinnabar | |
| 21 | S | Cinnabar → Pallet, open water | |
| 22 | W | Viridian → Victory Road approach | |
| 23 | B | Victory Road → Indigo Plateau | badge checkpoint gates |
| 24 | N | Cerulean → Nugget Bridge, north | |
| 25 | N | north of 24, to Bill's house | dead end |
| 26–28 | B | Johto border, past Victory Road | out of scope unless Johto adjoins |

**Two canon chokepoints**, both a sleeping Snorlax: one on **Route 12** (blocking the bridge south
of Lavender) and one on **Route 16** (blocking the Celadon end of Cycling Road). They are the
region's only hard gates, which makes them the natural places to put progression locks if that is
ever wanted — and otherwise just two distinctive landmarks worth building.

One source ambiguity, resolved in favour of canon: the Dragonflycave walkthrough's phrasing
implies Route 21 starts at Seafoam. Canon splits it as above — Route 20 spans Seafoam to Cinnabar,
Route 21 spans Cinnabar to Pallet. Worth a second look if the water routes get built early.

## Landmarks and where they sit

| Landmark | Location |
|---|---|
| Viridian Forest | inside Route 2 |
| Mt. Moon | between Routes 3 and 4 |
| Rock Tunnel | between Routes 9 and 10 |
| Power Plant | off Route 10 |
| Pokémon Tower | in Lavender Town |
| Safari Zone | in Fuchsia City |
| Seafoam Islands | on Route 20, between Fuchsia and Cinnabar |
| Pokémon Mansion | on Cinnabar Island |
| Victory Road | between Routes 22/23, before Indigo Plateau |
| Cerulean Cave | behind Cerulean City (post-game) |
| Diglett's Cave | links Route 2 and Route 11 |
| Silph Co. | in Saffron City |
| Underground Paths | 5↔6 and 7↔8, under Saffron |

## What we already own for this (from `tools/structure_inventory.py`)

The structure inventory lines up with Kanto unusually well:

* **`rad-gyms` ships one gym entrance per Pokémon type — 18 of them.** Kanto needs rock, water,
  electric, grass, poison, psychic, fire and ground. **All eight exist.** Eight gyms, placed not
  built.
* **`cobblemon-additions` has 14 type-themed villages** (dark / fairy / fighting / ice / default,
  in small / mid / large). Town shells for the ten settlements, themed to the local gym.
* **`AioStructures`** has `wildpokcenter*` (Pokémon Centers) and `movelab`, plus caves, ruins and
  campsites — the civic furniture every town needs.
* **Cobblemon's own 1,235 NBT pieces** include `habitats/village_*` and `ruins/*`.
* **159 cave pieces** across the pack for Mt. Moon, Rock Tunnel, Diglett's Cave, Seafoam and
  Victory Road.

So the per-town job is: place a village shell, swap in the right rad-gym entrance, add a Pokémon
Center, then hand-place the distinctive bits (Silph Co., the Game Corner, Pokémon Tower, the
Safari Zone fence).

## Spawn locking, free

`SpawningCondition` supports `minX/maxX/minZ/maxZ` natively. With Kanto occupying a known
3,000-block box and the `gen1` label covering exactly dex 1–151 (verified, item 69), region-locked
spawns are pure datapack generation — no code. Kanto's box is the first test of that.

## Open before building

1. **Nudge the metric placement against a canon map** — quadrants and topology are confirmed;
   only exact distances and coastline shape are not. Low priority, and not a blocker.
2. **Pick the tool.** Hand-placing 35,156 chunks is not viable; item 24 called for a world-map
   design application and that choice is still open.
3. **Decide the border treeline treatment** — how thick, and whether it is built or a terrain
   feature, since it is the seam between authored and generated.
4. **Water level and terrain style** — Kanto is "forests and plains, few notable landscape
   features", which suits default-ish terrain and makes it the easiest of the eleven to start on.

## DECIDED: Kanto and Johto are separate continents

In canon they are one landmass — Routes 26–28, Tohjo Falls and Mt. Silver are the seam, and you
walk between them. **Decision: split them**, like the other nine.

**Mt. Silver survives the split intact.** It is a discrete location, and canonically it is
**Johto's** — west of Victory Road and Indigo Plateau, entered from Route 28. So it goes on the
Johto continent's **eastern** edge — the side facing Kanto — and keeps everything: the peak, the cave, the Red fight at the
summit. Nothing about it depends on Kanto being walkable from it.

Better still, the split gives it a staging the canon walk never had: **put Mt. Silver on Johto's
east coast, facing Kanto across the ocean.** Visible from Kanto's Indigo Plateau, reachable only
by ferry — the hardest thing in the game, in sight from the end of the first region.

### What the split actually costs

Only the walk, and specifically three pieces:

| lost | what it was |
|---|---|
| Route 27 → Tohjo Falls → Route 26 | the continuous traverse out of New Bark Town; two routes and a waterfall cave |
| Route 28's approach | the short walk from the Plateau west to Mt. Silver |
| **Indigo Plateau as one shared place** | the real structural loss — see below |

Tohjo Falls is worth keeping as a landmark somewhere on Johto's east coast; it does not need to
connect anything to be a good cave.

### The one thing that needs a call: Indigo Plateau

In canon **both regions' Victory Roads lead to the same Indigo Plateau** — Kanto's via Routes
22/23, Johto's via Route 26. Split, that single building cannot serve both.

**Recommendation: give each continent its own Victory Road and Plateau.** Kanto's is already
specced (X 250, Z 2,100). Johto gets its own at its own eastern edge, beside Mt. Silver. In a Minecraft pack where
each continent should feel complete and finishable on its own terms, two endgames is a feature,
not a compromise — and it is the only option that does not leave one region without an Elite Four.

## Sources

Quadrants and the full location list: [Places/Kanto — Pokémon 3D Wiki](https://wiki.pokemon3d.net/index.php/Places/Kanto).
Route endpoints: [Kanto Route 1](https://bulbapedia.bulbagarden.net/wiki/Kanto_Route_1),
[Route 2](https://bulbapedia.bulbagarden.net/wiki/Kanto_Route_2),
[Route 11](https://bulbapedia.bulbagarden.net/wiki/Kanto_Route_11),
[Route 12](https://bulbapedia.bulbagarden.net/wiki/Kanto_Route_12) — Bulbapedia; and the
[FireRed/LeafGreen walkthrough](https://www.dragonflycave.com/kanto/frlg-walkthrough/) —
Dragonflycave, for Routes 13–21 and the Cycling Road chain.
Location list cross-check: [Kanto Region Map and All Locations](https://game8.co/games/Pokemon-FireRed-LeafGreen/archives/582182) — Game8.

Blocked and not used: Bulbapedia's main Kanto page (403), pokemon.fandom (402), pokedb.org (429),
pokemmo wikis (402 / access denied).

## A second scope question: the Sevii Islands

Pokémonism's Kanto index lists **83 locations**, well past the 52 in this document. The extra
31 are almost entirely the **Sevii Islands** — FireRed/LeafGreen's post-game archipelago: One
through Five Island, Birth Island, Navel Rock, Mt. Ember, Icefall Cave, Lost Cave, Berry Forest,
Treasure Beach, Resort Gorgeous, Trainer Tower, Tanoby Ruins and its seven Chambers, Kindle Road,
Cape Brink, Bond Bridge, Memorial Pillar, Sevault Canyon, Pattern Bush, Green Path, Water Path.

They are canonically Kanto's, reached by ferry from Vermilion, and geographically **separate
islands** — which makes them unusually cheap to add later. An archipelago in the ocean south-east
of the Kanto continent costs nothing structurally and needs no change to anything above.

**Recommendation: leave them out of the first pass, add them as a second phase if Kanto turns out
fun to build.** They are the one piece of this region that is genuinely optional, and the ferry
from Vermilion is already a canon hook sitting there whenever you want it.

## Where the encounter data comes from

For the spawn datapack (pipeline step 8), [Pokémonism's Kanto index](https://pokemonism.com/locations/region/kanto)
carries **per-location wild encounter lists with rates** — 83 locations, each with its own page.
That is canon-accurate species-per-route, which is exactly the input a region-locked spawn
datapack wants, and far better than assigning species by biome and hoping.

**One caveat that matters:** it is an *encounter database*, not a gazetteer. Its "Towns & Cities"
lists only 8, and **Pewter City and Lavender Town are absent** — because they have no wild
encounters. So use it for species, and use the tables above for geography. The two complement
each other; neither is complete alone.
