# Kalos — build spec at 3,000 blocks

Region six. Based on **France**, and shaped like a **star**: Lumiose City sits at the centre and
the routes radiate outward, the way Paris's roads do. Canon divides it into **Central, Coastal and
Mountain Kalos**, which is a useful three-band structure for biome painting.

**Confidence.** Pikapedia carries all 22 route descriptions — and uniquely, Kalos's routes have
**proper names** as well as numbers (Vaniville Pathway, Rivière Walk, Mamoswine Road), which are
quoted below and are far more descriptive of terrain than a number is. Gym types stated for every
city. Same caveat as regions 3–5: topology confirmed, inland positions reasoned, one source error
expected somewhere.

## The fifteen settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Vaniville Town | — | "the bud town"; the start |
| 2 | Aquacorde Town | — | on a riverbank; first starter choice |
| 3 | Santalune City | **Bug** | Viola; "City of Beauty", photo studio |
| 4 | **Lumiose City** | **Electric** | Clemont, **atop Prism Tower**; "City of Light", the largest city in Kalos and the hub of the star |
| 5 | Camphrier Town | — | Shabboneau Castle |
| 6 | Cyllage City | **Rock** | Grant; "city of cycling roads" |
| 7 | Geosenge Town | — | mysterious stones; **Team Flare's hidden weapon** |
| 8 | Shalour City | **Fighting** | Korrina; the **Tower of Mastery**, Mega Evolution's seat |
| 9 | Coumarine City | **Grass** | Ramos, in a **treetop garden**; city divided by a **monorail** |
| 10 | Laverre City | **Fairy** | Valerie; the gym is **hidden in a forest** |
| 11 | Dendemille Town | — | between **windmills**; gateway to Frost Cavern |
| 12 | Anistar City | **Psychic** | Olympia; an enormous **sundial** at its heart |
| 13 | Snowbelle City | **Ice** | Wulfric; "everlasting winter" — the final Kalos gym |
| 14 | Couriway Town | — | beside an **enormous waterfall** |
| 15 | Kiloude City | — | post-game; Battle Maison and Friend Safari |

**Kalos is where `fairy` enters the project.** Valerie's gym is the first fairy type across the
eleven regions — it had been the one rad-gyms entrance with no home through Kanto, Johto, Hoenn,
Sinnoh and Unova. Alola's Mina later uses it again.

### Four worth building rather than placing

* **Prism Tower** — Lumiose's Eiffel Tower, with the gym *at the top*. The region's one
  unmistakable silhouette, and it should be visible from most of Central Kalos.
* **The Tower of Mastery** — Shalour's Mega Evolution shrine, out on the water.
* **Coumarine's monorail** — a city split in two halves joined by a rail line. Infrastructure, not
  architecture, and nothing ships it.
* **Couriway's waterfall** — the town is built beside it; the waterfall *is* the location.

## Grid layout, 0,0 = south-west corner

North = +Z. **Routes radiate from Lumiose** — that star is the layout, so place Lumiose first.

| Place | X | Z | band |
|---|---|---|---|
| Vaniville Town | 1,400 | 250 | far south — the start |
| Aquacorde Town | 1,400 | 500 | Central |
| Santalune Forest | 1,350 | 700 | Central |
| Santalune City | 1,300 | 900 | Central |
| **Lumiose City** | **1,500** | **1,400** | **Central — the hub** |
| Camphrier Town | 1,050 | 1,150 | Central |
| Connecting Cave | 900 | 1,200 | Central/Coastal seam |
| Cyllage City | 600 | 1,250 | Coastal |
| Reflection Cave | 800 | 1,500 | Coastal |
| Geosenge Town | 850 | 1,600 | Coastal |
| Shalour City | 450 | 1,700 | Coastal — west coast |
| Coumarine City | 700 | 2,150 | Coastal — north-west |
| Dendemille Town | 1,450 | 2,100 | Mountain |
| Frost Cavern | 1,400 | 2,350 | Mountain |
| Laverre City | 1,900 | 2,200 | Mountain |
| Pokémon League | 2,100 | 2,550 | Mountain — far north-east |
| Anistar City | 2,200 | 1,700 | Mountain |
| Terminus Cave | 2,350 | 1,350 | Mountain |
| Couriway Town | 2,300 | 1,100 | Mountain |
| Snowbelle City | 1,850 | 850 | Mountain — south-east |
| Pokémon Village | 1,700 | 650 | hidden, in the Winding Woods |
| Kiloude City | 2,650 | 500 | far south-east; post-game |

## Routes

Pikapedia's descriptions, quoted. The **names** are canon and do real work here — several describe
the terrain outright, which is exactly what a build spec wants.

| Route | Name | Description |
|---|---|---|
| 1 | Vaniville Pathway | "The very first short walk a Kalos trainer takes." |
| 2 | Avance Trail | "A gentle road north of Aquacorde Town." |
| 3 | Ouvert Way | "A scenic road leading into Santalune City." |
| 4 | Parterre Way | "A formal-garden road into Lumiose City." |
| 5 | Versant Road | "Where roller skates are first received." |
| 6 | Palais Lane | "Leads to Parfum Palace." |
| 7 | Rivière Walk | "A bridge route between Camphrier and Cyllage." |
| 8 | Muraille Coast | "A windy seaside trail." |
| 9 | Spikes Passage | "The Glittering Cave entrance." |
| 10 | Menhir Trail | "Ancient stones line this path." |
| 11 | Miroir Way | "The Reflection Cave entrance." |
| 12 | Fourrage Road | "A pastoral route to Coumarine City." |
| 13 | Lumiose Badlands | "A dusty desert outside Lumiose." |
| 14 | Laverre Nature Trail | "A misty marsh route." |
| 15 | Brun Way | "A foggy forest road." |
| 16 | Mélancolie Path | "An autumn-leaf road." |
| 17 | Mamoswine Road | "Snow so deep only Mamoswine can cross." |
| 18 | Vallée Étroite Way | "A narrow canyon route." |
| 19 | Grande Vallée Way | "A grand valley scattered with flowers." |
| 20 | Winding Woods | "A maze of fall-colored trees." |
| 21 | Dernière Way | "The final road before the League." |
| 22 | Detour Way | "A scenic post-game route to Kiloude." |

**Route 4 is a formal garden** and **Route 13 is desert directly outside the largest city** —
those two next to each other say more about Kalos's character than any amount of description.
Lumiose is a metropolis with manicured parterres on one side and badlands on the other.

## Three bands, which the Biome Painter wants

Canon's own division maps straight onto biome work:

* **Central Kalos** — temperate, gardens, forest, the metropolis. South and centre.
* **Coastal Kalos** — sea cliffs, beaches, caves. West.
* **Mountain Kalos** — snow, deep valleys, canyons, the League. North and east.

Three bands, painted once, and every route above already states which it belongs to. Kalos is the
cleanest region so far for step 4 of the pipeline.

## Landmarks

| Landmark | Location |
|---|---|
| **Prism Tower** | Lumiose City — the gym is at the top |
| Parfum Palace | off Route 6 |
| Santalune Forest | between Aquacorde and Santalune |
| Shabboneau Castle | Camphrier Town |
| Connecting Cave | between Camphrier and Cyllage |
| **Tower of Mastery** | Shalour City |
| Glittering Cave | on Route 9 — Team Flare's fossil dig |
| Reflection Cave | mirror-walled, between Shalour and Lumiose |
| Frost Cavern | north of Dendemille — Abomasnow |
| Terminus Cave | east, between Anistar and Couriway — **Zygarde** |
| **Pokémon Village** | hidden deep in the Winding Woods — a refuge for abandoned Pokémon |
| Team Flare's weapon | beneath Geosenge Town |
| Victory Road | before the League |

**Pokémon Village is worth special care.** A hidden refuge for abandoned Pokémon, reachable only
through a maze of autumn woods, is the most atmospheric location in the region and the kind of
thing that justifies a hand-built region existing at all.

## Spawn locking

A 3,000 box, `gen6` covering dex 650–721 — the **smallest native dex of any region** at 72 species.
Kalos canonically leans heavily on earlier generations, so its spawn tables should too: the three
bands above are the natural axis, with `gen6` species concentrated rather than exclusive.

[Pokémonism's Kalos index](https://pokemonism.com/locations/region/kalos) for encounter lists.

## Sources

Route names and descriptions, city descriptions, gym types and landmark descriptions, all quoted:
[Kalos Map — Pikapedia](https://pikapedia.com/world-map/kalos).
Location cross-check and encounter data: [Pokémonism Kalos](https://pokemonism.com/locations/region/kalos).
