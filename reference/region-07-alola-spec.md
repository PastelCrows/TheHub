# Alola — build spec at 3,000 blocks

Region seven, and **the easiest of the eleven to fit the plan.** The whole project is "11
continents in one giant ocean, One Piece style" — and Alola is already an archipelago in an ocean.
Its continent is a cluster of four islands rather than one landmass, which is not a compromise:
it is the design, in miniature, exactly as canon drew it.

Modelled on Hawaii. **No gyms** — Alola runs on **trials** and **Island Kahunas** instead, which
turns out to matter a great deal (see below).

**Confidence.** Pikapedia lists locations grouped by island, which is the right axis here — for an
archipelago, *which island* is the geography, and that is stated outright for every location. The
positions of islands relative to each other, and of locations within each island, are reasoned.
No route list exists to cross-check, because Alola barely has routes in the usual sense.

## The four islands, plus two

| Island | Role | Kahuna | Grand trial type |
|---|---|---|---|
| **Melemele** | the start | Hala | **Fighting** |
| **Akala** | the middle, busiest | Olivia | **Rock** |
| **Ula'ula** | the largest; the League | Nanu | **Dark** |
| **Poni** | the last, wildest | Hapu | **Ground** |

Plus **Aether Paradise**, an artificial island laboratory in the sea, and **Exeggutor Island**, a
tiny rock off Poni where the Alolan Exeggutor stretch up.

## Alola completes the rad-gyms set — all 18 types

Across the eleven regions **every one of rad-gyms' 18 type entrances gets a home**, and Alola is
what closes the set: **dark** (Nanu) is the last type to be claimed by any region. Fairy arrives
one region earlier, with Kalos's Valerie; Galar later uses both again.

| Alola challenge | Type | Site |
|---|---|---|
| Ilima's trial | Normal | **Verdant Cavern**, Melemele |
| Lana's trial | Water | **Brooklet Hill**, Akala |
| Kiawe's trial | Fire | **Wela Volcano Park**, Akala |
| Mallow's trial | Grass | **Lush Jungle**, Akala |
| Sophocles' trial | Electric | Hokulani Observatory, Ula'ula |
| Acerola's trial | Ghost | Thrifty Megamart, Ula'ula |
| Mina's trial | **Fairy** | Poni |
| Hala's grand trial | Fighting | Iki Town, Melemele |
| Olivia's grand trial | Rock | Konikoni City, Akala |
| Nanu's grand trial | **Dark** | Malie City, Ula'ula |
| Hapu's grand trial | Ground | **Vast Poni Canyon**, Poni |

Worth knowing before anyone considers trimming rad-gyms: nothing in it is surplus.

**But the entrances fit differently here.** A rad-gym entrance is a *gym building*; an Alolan trial
site is a **place in the wild** — a cave, a volcano slope, a jungle, a pond system, a canyon. So on
Alola the type-themed entrance should mark a trial site's *entrance* set into terrain, not stand as
a civic building in a town. Same assets, different framing, and the framing is most of what makes
Alola read as Alola.

## Grid layout, 0,0 = south-west corner

North = +Z. The chain runs **north-west to south-east**, as Hawaii does. Everything between the
islands is open ocean — which is most of the 3,000 box, and free.

| Place | Island | X | Z |
|---|---|---|---|
| Iki Town | Melemele | 550 | 2,400 |
| Hau'oli City | Melemele | 700 | 2,150 |
| Verdant Cavern | Melemele | 450 | 2,250 |
| Hau'oli Cemetery | Melemele | 820 | 2,080 |
| Heahea City | Akala | 1,050 | 1,750 |
| Royal Avenue | Akala | 1,200 | 1,650 |
| Lush Jungle | Akala | 1,300 | 1,560 |
| Wela Volcano Park | Akala | 1,380 | 1,720 |
| Brooklet Hill | Akala | 1,150 | 1,480 |
| Konikoni City | Akala | 1,250 | 1,380 |
| **Aether Paradise** | (artificial) | 1,650 | 1,250 |
| Malie City | Ula'ula | 1,950 | 1,800 |
| Tapu Village | Ula'ula | 2,080 | 2,000 |
| **Mount Lanakila** | Ula'ula | 2,100 | 2,150 |
| Po Town | Ula'ula | 2,200 | 1,620 |
| Seafolk Village | Poni | 1,850 | 800 |
| Vast Poni Canyon | Poni | 2,000 | 650 |
| Altar of the Sunne/Moone | Poni | 2,100 | 520 |
| Resolution Cave | Poni | 1,920 | 430 |
| Exeggutor Island | (islet) | 2,350 | 480 |

The **Pokémon League sits at Mount Lanakila's summit** — so Alola's endgame is a mountain peak on
the largest island, not a separate plateau. That is a better silhouette than any other region's
League and worth the vertical build.

## What Alola has instead of routes

Alola's numbered routes exist but are short connectors between named places, and the memorable
geography is the named places themselves. For a build that is a simplification: **per island, a
coastal road and a couple of inland paths**, rather than Kanto's 28-route network.

What replaces route-building is **water traversal**. Four islands means the player is crossing
open ocean constantly, and canon handles it with Ride Pokémon (Lapras, Sharpedo, Mantine). Our
pack has no Ride system, so this needs a decision — the same one Hoenn's sea routes raised, and
Alola makes it unavoidable rather than optional. Boats are the cheap answer; a Cobblemon water
mount is the faithful one.

## Three things worth building rather than placing

* **Seafolk Village** — a floating village of boat-homes. Nothing in the structure inventory is a
  village made of moored boats.
* **Po Town** — a run-down former *resort* occupied by Team Skull. The point is that it is a nice
  town gone to ruin, which is a deliberate two-pass build: build it well, then wreck it.
* **Aether Paradise** — an artificial island laboratory. Clean white architecture floating in open
  sea, the visual opposite of everything else in the region.

## Spawn locking

A 3,000 box as usual, but Alola is the first region where the **box should be subdivided**: four
islands means four sub-boxes, each with its own species list, plus open-ocean spawns between them.
`minX/maxX/minZ/maxZ` handles that directly — one condition per island rather than one per region.

`gen7` covers dex 722–809. Alola's real draw is **regional forms** (Alolan Rattata, Raichu,
Marowak, Exeggutor and the rest), which are *not* gen-7 dex numbers — they are earlier species with
Alolan variants.

**CHECKED and fine:** `tools/region_capability_check.py` finds **21 of 23 declared Alolan forms have
resolver-bound models** — the best coverage of any region's variants. The test is resolvers rather
than `forms` entries, since base Cobblemon declares forms it has no model for.

[Pokémonism's Alola index](https://pokemonism.com/locations/region/alola) for encounter lists.

## Sources

Locations grouped by island, with descriptions: [Alola Map — Pikapedia](https://pikapedia.com/world-map/alola).
Trial captains, Kahunas and their types are canon and widely documented; the trial *sites* above
come from the same Pikapedia descriptions ("Ilima's trial site on Melemele", "Lana's Water-type
trial site on Akala", and so on). Sophocles' and Mina's sites are not in that source and are from
general knowledge — worth confirming before building those two.
