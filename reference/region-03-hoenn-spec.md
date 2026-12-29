# Hoenn — build spec at 3,000 blocks

Region three. **16 settlements and 34 routes** — the biggest region so far, but see the water
section: roughly half of it is ocean, which makes it *cheaper* to build than Kanto, not dearer.

**Confidence — weaker than Kanto and Johto, and here is exactly how.** The Pokémon 3D wiki is a
Kanto/Johto game and **404s for Hoenn**, so the compass-quadrant cross-check that validated the
first two regions does not exist from gen 3 onward. What replaced it:

* **Connectivity is solid.** Pikapedia carries a verbatim description of every route 101–134, and
  most name their endpoints outright ("Cycling Road through tall grass between Slateport and
  Mauville"). All 34 are quoted in the table below and all 34 are consistent with this grid.
* **Gym types are solid** — Pikapedia names the leader and type for every city.
* **Four anchor facts** pin the layout: Littleroot is in the **south-west**; Rustboro is in the
  **west**, with Meteor Falls north, Petalburg Woods south and Rusturf Tunnel east; Mossdeep is
  an **island offshore to the east**; and **Mauville is the centre**, with exits east (118), south
  (110), west (117) and north (111) — four named directions from one city, which fixes the middle
  of the map precisely.
* **Hoenn is modelled on Kyushu** and is the water-heaviest region, which the grid reflects.

So: topology is confirmed, the centre is pinned, and the extremes are placed. The *relative*
positions of inland towns are reasoned from route adjacency rather than read off a map. Lower
confidence than regions 1–2; worth a canon-map pass before building, and still ample to design to.

## The sixteen settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Littleroot Town | — | start; Prof. Birch's lab |
| 2 | Oldale Town | — | first stop |
| 3 | Petalburg City | **Normal** (5th) | Norman — your father's gym |
| 4 | Rustboro City | **Rock** (1st) | Roxanne; **Devon Corp** high-rises |
| 5 | Dewford Town | **Fighting** (2nd) | tiny **island** town |
| 6 | Slateport City | — | port; **Contest Hall**, Oceanic Museum |
| 7 | Mauville City | **Electric** (3rd) | Wattson; the centre of the region |
| 8 | Verdanturf Town | — | springs; Rusturf Tunnel's east exit |
| 9 | Fallarbor Town | — | ash country |
| 10 | Lavaridge Town | **Fire** (4th) | Flannery; **hot springs**, below Mt. Chimney |
| 11 | Fortree City | **Flying** (6th) | Winona; **built in the treetops** |
| 12 | Lilycove City | — | "where the land ends and sea begins"; dept. store |
| 13 | Mossdeep City | **Psychic** (7th) | Tate & Liza; **Space Center**, on an island |
| 14 | Sootopolis City | **Water** (8th) | Wallace; **inside a crater**, Cave of Origin |
| 15 | Pacifidlog Town | — | **floats on the water** |
| 16 | Ever Grande City | — | the **Hoenn League** |

Hoenn's eight types — normal, rock, fighting, electric, fire, flying, psychic, water — are all
already claimed by Kanto or Johto, so rad-gyms still covers everything with zero new types used.

**Three settlements are architecturally unique and worth building rather than placing:** Fortree
in the canopy, Sootopolis inside a volcanic crater, and Pacifidlog floating on the sea. No
structure pack ships those.

## Grid layout, 0,0 = south-west corner

North = +Z. Land concentrates west and north; the south and east are open sea.

| Place | X | Z | why there |
|---|---|---|---|
| Littleroot Town | 500 | 350 | **south-west**, confirmed |
| Oldale Town | 500 | 650 | due north of Littleroot (Route 101) |
| Petalburg City | 300 | 900 | west coast, west of Oldale (Route 102) |
| Petalburg Woods | 350 | 1,150 | between Petalburg and Rustboro |
| Rustboro City | 400 | 1,550 | **west**, confirmed; the big western city |
| Meteor Falls | 600 | 1,950 | far north-west, **north of Rustboro**, confirmed |
| Fallarbor Town | 900 | 2,000 | north, ash country |
| Mt. Chimney | 1,150 | 1,850 | the volcano |
| Lavaridge Town | 1,100 | 1,700 | at the volcano's foot |
| Verdanturf Town | 900 | 1,250 | **west of Mauville** (Route 117); Rusturf exit |
| **Mauville City** | **1,350** | **1,250** | **the centre** — four exits, confirmed |
| Slateport City | 1,350 | 600 | **due south of Mauville** (Route 110, Cycling Road) |
| Dewford Town | 650 | 200 | island in the southern sea |
| Fortree City | 1,800 | 1,750 | north-centre-east, up Route 119 |
| Lilycove City | 2,200 | 1,500 | east coast |
| Mt. Pyre | 2,250 | 1,100 | island south of Lilycove |
| Mossdeep City | 2,600 | 1,300 | **island offshore east**, confirmed |
| Sootopolis City | 2,450 | 900 | island crater, reached underwater |
| Ever Grande City | 2,800 | 500 | far south-east; the League |
| Pacifidlog Town | 1,900 | 300 | southern sea, floating |
| Sky Pillar | 1,500 | 150 | far south, end of the current chain |

Mauville at dead centre with Slateport due south and Verdanturf due west is not a guess — those
are two of its four named exits, and they fix the grid's middle.

## Routes

Descriptions are Pikapedia's, quoted. `W` marks a water route.

| Route | W | Connects / description |
|---|---|---|
| 101 | | "A short grass strip between Littleroot Town and Oldale Town." |
| 102 | | "A breezy path west of Oldale leading to Petalburg City." |
| 103 | | "A coastal stretch north of Oldale Town." |
| 104 | | "A flowery road through Petalburg Woods toward Rustboro." |
| 105 | **W** | "An ocean route west of Petalburg Woods — Surf required." |
| 106 | **W** | "A sea route leading to Granite Cave and Dewford Town." |
| 107 | **W** | "Open sea east of Dewford with diving spots." |
| 108 | **W** | "An abandoned ship rests in the middle of this sea route." |
| 109 | | "A sandy beach south of Slateport City." |
| 110 | | "Cycling Road through tall grass between Slateport and Mauville." |
| 111 | | "A desert route north of Mauville requiring the Go-Goggles." |
| 112 | | "A volcanic ash trail leading up Mt. Chimney." |
| 113 | | "A glass workshop sits among the falling volcanic ash." |
| 114 | | "A river route west of Fallarbor Town near Meteor Falls." |
| 115 | | "A coastal cliff path between Rustboro and Meteor Falls." |
| 116 | | "A short forest road outside Rustboro and Rusturf Tunnel." |
| 117 | | "A tranquil meadow with the Day Care between Mauville and Verdanturf." |
| 118 | | "A grassy river crossing east of Mauville." |
| 119 | | "A long rainy route through tall grass north to Fortree City." |
| 120 | | "A misty plateau north of Fortree where the Kecleon hides." |
| 121 | | "A scenic path leading east to Lilycove City." |
| 122 | **W** | "A sea route surrounding Mt. Pyre's island." |
| 123 | | "A garden route between Mt. Pyre and Lilycove." |
| 124 | **W** | "An open sea route east of Lilycove with diving sites." |
| 125 | **W** | "Sea route surrounding Shoal Cave near Mossdeep." |
| 126 | **W** | "Underwater route near Sootopolis City — Dive required." |
| 127 | **W** | "Open sea east of Mossdeep with diving spots." |
| 128 | **W** | "Deep ocean leading to Ever Grande City." |
| 129 | **W** | "Sea route on the way to Pacifidlog Town." |
| 130 | **W** | "Mirage Island appears on rare days along this sea route." |
| 131 | **W** | "A sea route west of Pacifidlog Town." |
| 132 | **W** | "Strong ocean currents push trainers along this route." |
| 133 | **W** | "Continues the current chain leading to the Sky Pillar." |
| 134 | **W** | "The final stretch of currents arriving at the Sky Pillar." |

Plus two named non-numbered routes: **Jagged Pass** and **Fiery Path**, both on Mt. Chimney.

## Half of Hoenn is ocean — and that is good news

**16 of 34 routes are water.** The whole south-east quadrant is open sea with islands in it. For
a build, ocean is nearly free: it is water level plus a seabed, and the seabed only needs detail
where Dive routes (126, and the diving spots on 107/124/127) actually go.

So despite having the most locations of any region so far, Hoenn's **authored land area is
smaller than Kanto's**. The dense work concentrates in the western landmass and the three
architecturally unusual cities.

What the water does cost is **traversal feel**. Sea routes crossed by Surf in the handhelds are
long swims in Minecraft. Worth deciding early whether boats, a Cobblemon water mount, or
something else carries the player — it affects how far apart the eastern islands should sit.

## Landmarks

| Landmark | Location |
|---|---|
| Petalburg Woods | inside Route 104 |
| Rusturf Tunnel | links Route 116 and Verdanturf |
| Granite Cave | on Route 106, near Dewford |
| Abandoned Ship | in Route 108 |
| New Mauville | beneath Mauville |
| Fiery Path / Jagged Pass | Mt. Chimney |
| Mt. Chimney | between Routes 112 and 113 |
| Meteor Falls | Routes 114/115, far north-west |
| Desert Ruins | in Route 111's desert |
| Team Magma Hideout | Mt. Chimney area |
| Safari Zone | off Route 121 |
| Mt. Pyre | island on Routes 122/123 |
| Shoal Cave | on Route 125 |
| Seafloor Cavern | underwater, east |
| Cave of Origin | Sootopolis City |
| Island Cave / Ancient Tomb | regi chambers |
| Southern Island | southern sea |
| Mirage Island | Route 130 — appears rarely |
| Sky Pillar | end of Routes 132–134 |
| Victory Road | before Ever Grande |

## Spawn locking

Same pattern: a known 3,000 box, `minX/maxX/minZ/maxZ`, with `gen3` covering dex 252–386.
[Pokémonism's Hoenn index](https://pokemonism.com/locations/region/hoenn) has the per-location
encounter lists.

Hoenn is the first region where **water spawns matter structurally** — half its routes are sea,
so the datapack needs the surface/underwater distinction to be right or the ocean will feel dead.

## Sources

Route and city descriptions, verbatim, and gym types: [Hoenn Map — Pikapedia](https://pikapedia.com/world-map/hoenn).
Location list: [Pokémonism Hoenn](https://pokemonism.com/locations/region/hoenn).
Anchor geography (Littleroot south-west, Rustboro west with its three neighbours, Mossdeep
offshore east, Mauville central with four named exits, Kyushu basis): [Hoenn — Ultimate Pop Culture Wiki](https://ultimatepopculture.fandom.com/wiki/Hoenn).

Not available: the Pokémon 3D wiki has no Hoenn page (404), so no quadrant cross-check exists for
this region or any later one. Bulbapedia 403s as before.
