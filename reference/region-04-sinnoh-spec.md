# Sinnoh — build spec at 3,000 blocks

Region four. **14 settlements, 30 routes**, and one feature that dominates everything:
**Mt. Coronet bisects the region**, north to south. Sinnoh is modelled on Hokkaido.

**Confidence.** Same method as Hoenn — Pikapedia's verbatim route descriptions carry the
connectivity and name every gym type; Pokémonism cross-checks locations. No quadrant table exists
past gen 2. Topology confirmed; inland relative positions reasoned from route adjacency.
Mt. Coronet's central north–south spine is explicit in the source and anchors the whole layout.

## The fourteen settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Twinleaf Town | — | start; rival Barry's home |
| 2 | Sandgem Town | — | Prof. Rowan's lab |
| 3 | Jubilife City | — | Global Trade Station, Pokétch Co. |
| 4 | Oreburgh City | **Rock** | Roark; the **coal mine** |
| 5 | Floaroma Town | — | flowers always in bloom |
| 6 | Eterna City | **Grass** | Gardenia; the **Old Chateau** |
| 7 | Hearthome City | **Ghost** | Fantina; Contest Hall, Amity Square |
| 8 | Solaceon Town | — | Day Care, the **Lost Tower** |
| 9 | Veilstone City | **Fighting** | Maylene; Game Corner |
| 10 | Pastoria City | **Water** | Crasher Wake; the **Great Marsh** safari |
| 11 | Celestic Town | — | ancient mythology; Cynthia's grandmother |
| 12 | Canalave City | **Steel** | Byron; the **Canalave Library** |
| 13 | Snowpoint City | **Ice** | Candice; **Snowpoint Temple** |
| 14 | Sunyshore City | **Electric** | Volkner; **Vista Lighthouse** |

Plus the **Pokémon League** past Victory Road, and the post-game **Battle Zone** (Survival,
Resort and Fight Areas) in the far north-east.

Badge order differs between Diamond/Pearl and Platinum — Fantina moves — so no order is given
here. Types are what matter for gym placement, and all eight (rock, grass, ghost, fighting,
water, steel, ice, electric) are in rad-gyms already.

## Grid layout, 0,0 = south-west corner

North = +Z. **Mt. Coronet runs up the middle**; everything else is east or west of it.

| Place | X | Z | why there |
|---|---|---|---|
| Twinleaf Town | 400 | 400 | south-west; the start |
| Sandgem Town | 700 | 350 | east of Twinleaf, on the coast |
| Jubilife City | 700 | 800 | due north of Sandgem |
| Canalave City | 300 | 850 | **west coast** — sea route from Jubilife |
| Oreburgh City | 1,100 | 750 | east of Jubilife, through Oreburgh Gate |
| Floaroma Town | 650 | 1,250 | north of Jubilife, past Ravaged Path |
| Eterna Forest | 750 | 1,600 | west of Eterna; the Old Chateau is inside |
| Eterna City | 900 | 1,650 | north-west quadrant |
| **Mt. Coronet** | **1,400** | **1,400** | **the central spine, running north–south** |
| Hearthome City | 1,500 | 1,000 | east of Coronet's southern end |
| Solaceon Town | 1,750 | 1,300 | north-east of Hearthome |
| Veilstone City | 2,100 | 1,200 | east |
| Pastoria City | 1,500 | 500 | south-east, on the marsh |
| Celestic Town | 1,250 | 1,850 | north, on Coronet's **west** side |
| Snowpoint City | 1,100 | 2,500 | **far north** — blizzard country |
| Sunyshore City | 2,400 | 600 | east coast, sunshine and surf |
| Pokémon League | 2,700 | 900 | far east, past Victory Road |
| Battle Zone | 2,400 | 2,300 | far north-east; post-game |

## Routes

Descriptions are Pikapedia's, quoted. `W` marks a water route.

| Route | W | Connects / description |
|---|---|---|
| 201 | | "A short grass strip between Twinleaf Town and Sandgem Town." |
| 202 | | "A starter route north of Sandgem Town leading to Jubilife City." |
| 203 | | "An eastern road from Jubilife to Oreburgh Gate." |
| 204 | | "Connects Jubilife City north to Floaroma Town through Ravaged Path." |
| 205 | | "Runs along the Valley Windworks and Eterna Forest." |
| 206 | | "Cycling Road north of Oreburgh leading to Eterna." |
| 207 | | "A rocky climb up to Mt. Coronet's south entrance." |
| 208 | | "A bridge route between Mt. Coronet and Hearthome City." |
| 209 | | "A long route past the Lost Tower toward Solaceon Town." |
| 210 | | "A foggy mountain road leading north past the Café Cabin." |
| 211 | | "A path crossing Mt. Coronet to Celestic Town." |
| 212 | | "A muddy southern path with the Pokémon Mansion." |
| 213 | | "A beach route east of Pastoria with the Battle Resort villas." |
| 214 | | "A rocky road south of Veilstone with the Maniac Tunnel entrance." |
| 215 | | "A rainy slope west of Veilstone City." |
| 216 | | "A snow-covered path leading north toward Snowpoint." |
| 217 | | "A blizzard route through deep snow." |
| 218 | **W** | "A short sea route between Jubilife and Canalave." |
| 219 | **W** | "A southern sea route off Sandgem leading to the islands." |
| 220 | **W** | "Open sea west of Sinnoh — Surf required." |
| 221 | | "A grassy beach route on Pal Park's island." |
| 222 | | "A coastal road leading into Sunyshore City." |
| 223 | **W** | "A choppy sea route between Sunyshore and the Pokémon League." |
| 224 | | "A rocky cliff path past Victory Road." |
| 225 | | "A mountainous post-game route leading to the Survival Area." |
| 226 | | "A coastal cliff route past the Survival Area." |
| 227 | | "A volcanic ash trail near Stark Mountain." |
| 228 | | "A sandstorm route north of the Resort Area." |
| 229 | | "A grassy road around the Resort Area." |
| 230 | **W** | "A deep sea route enclosing northern Sinnoh." |

## Mt. Coronet is the build

One mountain, bisecting the region north to south, crossed at three different points by Routes
207/208 (south), 211 (middle, to Celestic) and the interior passage north toward Snowpoint, with
the **Spear Pillar** at the summit. That is a single enormous terrain feature doing the structural
work that eleven separate landmarks do elsewhere.

It is also the best possible case for the heightmap step: a mountain range running the full height
of the region is one brushstroke in a greyscale image, and everything else in Sinnoh is placed
relative to which side of it you are on. **Build Coronet first, then the rest follows.**

Sinnoh's other terrain character is **snow** — Routes 216/217 and Snowpoint are deep-snow, and
Route 230 encloses the north by sea. The north third of the region reads as a different biome
band entirely, which the Biome Painter handles directly.

## Landmarks

| Landmark | Location |
|---|---|
| **Mt. Coronet** | the central spine; Spear Pillar at the summit |
| Spear Pillar | Coronet's summit — Dialga and Palkia |
| Oreburgh Mine | beneath Oreburgh City |
| Ravaged Path | inside Route 204 |
| Valley Windworks | on Route 205 |
| Eterna Forest / Old Chateau | west of Eterna City |
| Wayward Cave | beneath Cycling Road (Route 206) |
| Lost Tower | on Route 209 |
| Café Cabin | on Route 210 |
| Great Marsh | Pastoria City |
| Maniac Tunnel | on Route 214 |
| Iron Island | west of Canalave — Riley |
| Canalave Library | Canalave City |
| Snowpoint Temple | beneath Snowpoint — Regigigas |
| Vista Lighthouse | Sunyshore City |
| Turnback Cave | beyond Sendoff Spring — Giratina |
| Stark Mountain | Battle Zone — Heatran |
| Victory Road | before the League |

**Note:** `turnback_cave` is one of the four `legendarymonuments` structures whose jigsaw pool is
malformed (item 76 / `mod-src-cobblemon-wg/UNPROVEN.md`) — its connector pieces silently fail to
attach. If Turnback Cave gets hand-placed here, place the connectors manually rather than relying
on jigsaw assembly.

## Spawn locking

Known 3,000 box, `minX/maxX/minZ/maxZ`, `gen4` covering dex 387–493.
[Pokémonism's Sinnoh index](https://pokemonism.com/locations/region/sinnoh) has the encounter
lists. Sinnoh is the first region needing a real **altitude** dimension to spawns — Coronet's
interior and summit are canonically different encounter tables from its foothills, and
`minY/maxY` is already supported.

## Sources

Route and city descriptions, verbatim, gym types, and landmark descriptions:
[Sinnoh Map — Pikapedia](https://pikapedia.com/world-map/sinnoh).
Location cross-check and encounter data: [Pokémonism Sinnoh](https://pokemonism.com/locations/region/sinnoh).
