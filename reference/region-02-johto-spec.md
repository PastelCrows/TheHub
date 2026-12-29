# Johto — build spec at 3,000 blocks

Region two, same format and scale as `region-01-kanto-spec.md`. **A separate continent from
Kanto** (decided) — see the seam section at the end for what that costs and what it buys.

**Confidence.** Same method as Kanto, and it held up again: the Pokémon 3D wiki tags every Johto
location with a compass quadrant, and all 11 settlements plus all 22 routes agree with the grid
below. Pokémonism's Johto index cross-checks the location list. Metric placement — exact distances
and coast shape — is still a first pass to nudge against a canon map.

Johto runs **east–west**, wider than it is deep, with Kanto off its eastern coast. New Bark Town
sits in the far south-east; the journey runs west and then north.

## The ten settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | New Bark Town | — | start; the lab |
| 2 | Cherrygrove City | — | first stop west |
| 3 | Violet City | **Flying** (1st) | Sprout Tower |
| 4 | Azalea Town | **Bug** (2nd) | Slowpoke Well, Ilex Forest |
| 5 | Goldenrod City | **Normal** (3rd) | the big city — Radio Tower, dept. store, Underground |
| 6 | Ecruteak City | **Ghost** (4th) | **Bell/Tin Tower** and the **Burned Tower** |
| 7 | Olivine City | **Steel** (6th) | port, **Glitter Lighthouse**; ferry to Vermilion |
| 8 | Cianwood City | **Fighting** (5th) | across water from Olivine |
| 9 | Mahogany Town | **Ice** (7th) | Team Rocket HQ beneath it |
| 10 | Blackthorn City | **Dragon** (8th) | **Dragon's Den** |

Plus **Indigo Plateau** at the eastern edge, and **Mt. Silver** beside it.

**Gym coverage holds.** Johto needs flying, bug, normal, ghost, fighting, steel, ice and dragon.
With Kanto's eight (rock, water, electric, grass, poison, psychic, fire, ground) that is **16 of
rad-gyms' 18 type entrances** — the two regions between them use nearly the whole set, and only
dark and fairy are left for the other nine regions to claim. Still placement, not construction.

## Grid layout, 0,0 = south-west corner

North = +Z. `Q` is the canon quadrant — all eleven match.

| Place | Q | X | Z | why there |
|---|---|---|---|---|
| New Bark Town | SE | 2,500 | 400 | far south-east; the start, nearest Kanto |
| Cherrygrove City | SE | 2,000 | 500 | west along the coast |
| Violet City | C | 1,700 | 1,300 | north-west, inland |
| Azalea Town | S | 1,500 | 600 | south of Violet, past Union Cave |
| Goldenrod City | S | 1,100 | 700 | west of Azalea; the centre of gravity |
| Ecruteak City | C | 1,100 | 1,400 | due north of Goldenrod |
| Olivine City | W | 500 | 1,100 | west coast, port |
| Cianwood City | W | 250 | 600 | its own island, south-west of Olivine |
| Mahogany Town | NE | 1,900 | 2,100 | north-east, east of Ecruteak |
| Blackthorn City | NE | 2,400 | 1,900 | far north-east, past the Ice Path |
| Indigo Plateau | B | 2,850 | 900 | **eastern** edge — the Kanto-facing border |
| Mt. Silver | B | 2,700 | 1,150 | just west of the Plateau, as in canon |

## Routes

| Route | Q | Connects | Build note |
|---|---|---|---|
| 29 | SE | New Bark → Cherrygrove | the opening road |
| 30 | SE | Cherrygrove → north | Mr. Pokémon's house |
| 31 | C | Route 30 → Violet | Dark Cave's west entrance |
| 32 | C | Violet → south, to Union Cave | long; Ruins of Alph off it |
| 33 | S | Union Cave → Azalea | short |
| 34 | S | Azalea → Goldenrod | Ilex Forest at the Azalea end |
| 35 | C | Goldenrod → north | |
| 36 | C | Route 35 → Ecruteak junction | National Park off it |
| 37 | C | Route 36 → Ecruteak | short |
| 38 | C | Ecruteak → west | |
| 39 | W | Route 38 → Olivine | farmland |
| 40 | W | Olivine → Cianwood, by sea | surf |
| 41 | W | sea, Cianwood approach | **Whirl Islands** sit in it |
| 42 | C | Ecruteak → east, to Mahogany | Mt. Mortar off it |
| 43 | NE | Mahogany → north | **Lake of Rage** at the end |
| 44 | NE | Mahogany → east, to Blackthorn | via the **Ice Path** |
| 45 | NE | Blackthorn → south | mountainous |
| 46 | SE | Route 45 → Route 29 | the Dark Cave shortcut |
| 47–48 | W | Cianwood / Safari Zone approach | HGSS additions; optional |
| 26–27 | B | **cut by the split** — the old Kanto seam | see below |
| 28 | B | Plateau → Mt. Silver | kept, as Johto-internal |
| 23 | B | Victory Road → Indigo Plateau | Johto's own, per the split decision |

## Landmarks

| Landmark | Location |
|---|---|
| Sprout Tower | Violet City |
| Ruins of Alph | off Route 32, near Violet |
| Union Cave | between Routes 32 and 33 |
| Slowpoke Well | Azalea Town |
| Ilex Forest | between Azalea and Route 34 |
| National Park | off Route 36 |
| Radio Tower | Goldenrod City |
| Goldenrod Underground | beneath Goldenrod |
| **Bell Tower** (Tin Tower) | Ecruteak City |
| **Burned Tower** | Ecruteak City |
| Glitter Lighthouse | Olivine City |
| Whirl Islands | in Route 41 |
| Mt. Mortar | off Route 42 |
| Lake of Rage | north end of Route 43 |
| Team Rocket HQ | beneath Mahogany Town |
| Ice Path | within Route 44, before Blackthorn |
| Dragon's Den | behind Blackthorn City |
| Dark Cave | links Route 31 and Route 46 |
| **Mt. Silver** | eastern edge, beside Indigo Plateau |
| **Tohjo Falls** | east coast — see below |
| Victory Road | before Indigo Plateau |

Ecruteak having **two** towers, one intact and one burned, is the most distinctive silhouette in
the region and worth building properly rather than placing. Same for the Glitter Lighthouse.

## The Kanto seam, under the split

Canon runs New Bark → **Route 27** → **Tohjo Falls** → **Route 26** → Indigo Plateau → Kanto.
Splitting the continents cuts Routes 26 and 27.

What survives, and how:

* **Mt. Silver stays**, at the eastern edge beside the Plateau exactly as canon places it — peak,
  cave and the Red fight at the summit. Because it is on the Kanto-facing coast, it is **visible
  from Kanto's own Indigo Plateau across the ocean**: the hardest thing in the game, in sight from
  the end of region one, reachable only by ferry.
* **Route 28 stays** as the approach from the Plateau to Mt. Silver — now Johto-internal.
* **Tohjo Falls stays** as a landmark on the east coast. It no longer connects two regions, but a
  waterfall cave does not need to connect anything to be worth building.
* **Johto gets its own Victory Road and Indigo Plateau**, per the split decision, so the region is
  completable on its own terms.

Only the walk is lost: the Route 27 → Tohjo Falls → Route 26 traverse. The **Olivine ↔ Vermilion
ferry** (the S.S. Aqua) is already canon and becomes the sanctioned way between the two
continents — which is also how the other nine will connect.

## Spawn locking

Same as Kanto: `SpawningCondition` takes `minX/maxX/minZ/maxZ`, Johto owns a known 3,000 box, and
[Pokémonism's Johto index](https://pokemonism.com/locations/region/johto) carries per-location
encounter lists for the datapack. Note the `gen2` label covers dex 152–251.

## Sources

Quadrants and location list: [Places/Johto — Pokémon 3D Wiki](https://wiki.pokemon3d.net/index.php/Places/Johto).
Location cross-check and encounter data: [Pokémonism Johto](https://pokemonism.com/locations/region/johto).
Mt. Silver's placement west of Victory Road and Indigo Plateau, entered from Route 28:
[Mt. Silver — Pokémon 3D Wiki](https://wiki.pokemon3d.net/index.php/Mt._Silver).
