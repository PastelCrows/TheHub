# Paldea — build spec at 3,000 blocks

Region nine. Based on the **Iberian Peninsula**, and the first **fully open-world** Pokémon
region — no route corridors at all. Its defining feature is **Area Zero**, a colossal crater at
the dead centre of the map.

**Confidence.** Pikapedia gives city descriptions and gym types. Paldea has **no numbered routes**
to cross-check against, which is canon rather than a gap. Positions are reasoned from the stated
compass hints ("eastern Paldea", "central-north", "southernmost"). The Pokémon League's location
is the one item below marked unconfirmed.

## Paldea is open-world, which means it needs the *least* adaptation after Galar

Like Galar's Wild Area but for the entire region: free roaming, visible Pokémon in the field,
no corridor encounters. For this project that is the second-easiest region to make feel faithful,
because Minecraft already works that way.

It also means **Paldea has no routes to build**. The work is terrain and towns, and the connective
tissue is just open country — which is exactly what the heightmap step produces for free.

## The ten settlements

| # | Place | Gym type | Notes |
|---|---|---|---|
| 1 | Cabo Poco | — | **southernmost coastal town**; the player's house |
| 2 | Mesagoza | — | **Paldea's largest city**, with the Academy at its centre |
| 3 | Cortondo | **Bug** | Katy; "picturesque town famous for **olives**" |
| 4 | Artazon | **Grass** | Brassius; "a town devoted to the **arts**" |
| 5 | Levincia | **Electric** | Iono; "a **neon-lit metropolis** in eastern Paldea" |
| 6 | Cascarrafa | **Water** | Kofu; "an **oasis city** with a stunning waterfall plaza" |
| 7 | Porto Marinada | — | coastal market town around a **saltwater auction house** |
| 8 | Medali | **Normal** | Larry; a **culinary** town, central-north |
| 9 | Montenevera | **Ghost** | Ryme; "a snowy mountain town" |
| 10 | Alfornada | **Psychic** | Tulip; "a remote, peaceful mountain town" |

Plus **Glaseado Mountain** — "Paldea's tallest peak, snow-capped, with **Grusha's Ice-type gym at
its base**" — the eighth gym, which belongs to a mountain rather than a town.

All eight types (bug, grass, electric, water, normal, ghost, psychic, ice) are long since claimed
by earlier regions, so rad-gyms covers Paldea with nothing new needed.

### Mesagoza is the hub and it is not a gym town

Paldea's largest city has **no gym** — it has the **Academy**, which is the story's centre instead.
That is unusual and worth preserving: build Mesagoza as the biggest settlement in the region with
a school at its heart, and let the gyms live in the smaller towns around it.

## Area Zero is the build

**"A massive crater at the heart of Paldea — home of the paradox Pokémon."**

The Great Crater of Paldea is a vast hole in the middle of the continent, descending through
distinct layers to a research station at the bottom. Minecraft is unusually good at exactly this:
a 600-block-wide crater with terraced depths, reachable only over the rim, is both spectacular and
well within what Axiom's sculpt and heightmap tools do.

**Recommendation: make Area Zero the centrepiece of the whole eleven-region project.** It is the
single most visually dramatic location in any region, it sits at a continent's dead centre where
it cannot be missed, and unlike a stadium or a tower it is *terrain* — which is the cheap half of
the pipeline. High impact, low cost, and nothing else in the eleven regions competes with it.

## Grid layout, 0,0 = south-west corner

North = +Z. Roughly circular, with the crater at the centre and the coast to the south and west.

| Place | X | Z | note |
|---|---|---|---|
| Cabo Poco | 1,500 | 200 | **southernmost**, confirmed; the start |
| Inlet Grotto | 1,400 | 280 | by Cabo Poco |
| Poco Path Lighthouse | 1,600 | 300 | by Cabo Poco |
| **Mesagoza** | 1,500 | 700 | largest city, south-centre; the Academy |
| Alfornada | 700 | 450 | south-west mountains; remote |
| Cortondo | 1,050 | 800 | west of Mesagoza; olive country |
| Porto Marinada | 500 | 1,150 | **west coast**; the auction market |
| Cascarrafa | 800 | 1,300 | west; oasis and waterfall plaza |
| Artazon | 1,800 | 950 | east of Mesagoza |
| Levincia | 2,400 | 1,100 | **eastern Paldea**, confirmed; neon metropolis |
| **Area Zero / Great Crater** | **1,500** | **1,400** | **the heart of Paldea**, confirmed |
| Medali | 1,550 | 1,700 | **central-north**, confirmed |
| Zapapico | 2,100 | 1,600 | east-central |
| Montenevera | 2,000 | 2,300 | north-east; snowy mountains |
| Glaseado Mountain | 1,600 | 2,400 | **the tallest peak**; Grusha's gym at its base |
| Pokémon League | 1,300 | 1,900 | *unconfirmed* — north-central, flagged below |

**The League's position is the one thing here not supported by a source.** Paldea's League HQ is
not described in the material fetched, so it is placed north-central as a reasonable guess. Worth
one check before building; everything else above has at least a compass hint behind it.

## The three story paths

Paldea's story splits into three parallel campaigns, which is a useful structure for a build
because it groups the content:

| Path | What it is | Where it lives |
|---|---|---|
| **Victory Road** | the eight gyms | the towns above |
| **Path of Legends** | **Titan Pokémon** — giant specimens guarding Herba Mystica | out in the open country, five sites |
| **Starfall Street** | **Team Star** bases | five hideouts, scattered |

Those last two are ten additional non-town locations spread across open terrain. For a build that
is good news: they give the empty country between towns a reason to exist, which open-world regions
otherwise struggle with. Place them deliberately rather than leaving the midlands blank.

Their exact sites are not in the source material and need a pass before building.

## Spawn locking

A 3,000 box, `gen9` covering dex 906–1025.

Paldea raises one genuinely new spawn question: **paradox Pokémon**. Area Zero's whole identity is
ancient and future forms found nowhere else, which makes it the strongest case in the project for
a **tight spawn box with an exclusive species list** — a crater at the centre of a continent where
the encounters are unlike anything on the surface. `minX/maxX/minZ/maxZ` plus `minY/maxY` handles
it exactly, and the depth dimension matters here more than anywhere except Mt. Coronet.

**CHECKED, with a caveat.** All **20 paradox species files ship**, but only **6 have geometry** —
`greattusk` has a cry, a dex entry and a species file and **no model**, the same shape as the
unmodelled-species problem from item 69.

So Area Zero gets **six** paradox species, not twenty. Thin, but still an exclusive list nothing
else in the project has, and worth rechecking after any Cobblemon update — paradox models are
exactly the kind of thing that lands over time.

[Pokémonism's Paldea index](https://pokemonism.com/locations/region/paldea) for encounter lists.

## Sources

City descriptions, gym types, Area Zero and Glaseado Mountain: [Paldea Map — Pikapedia](https://pikapedia.com/world-map/paldea).
That source does **not** cover the three story paths, which are recorded above from general
knowledge and flagged as needing confirmation.
Location cross-check and encounter data: [Pokémonism Paldea](https://pokemonism.com/locations/region/paldea).
