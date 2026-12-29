# Orre — build spec at 3,000 blocks

Region eleven, from Pokémon Colosseum and XD: Gale of Darkness. **Mostly desert**, based on the
**Arizona desert**, with a post-apocalyptic feel. Cipher and Team Snagem operate here.

Orre is the odd one out three times over, and each one turns out to be good news.

## 1. Orre has no routes — and that is a gift

In canon you travel between towns **by motorbike, choosing a destination from a map**. The towns
are "scattered among dunes, canyons and a volcano", and the space between them was never drawn.

Every other region constrains us: Kanto's Route 5 has a canon shape, and getting it wrong is
getting it wrong. **Orre has no such thing.** The towns are canon and distinctive; the land between
them is genuinely ours to invent, because canon never showed it.

So Orre is the region to build when you want to *design* rather than *reproduce*. Dunes, canyons,
a volcano, a few roads between oases — all canon-compatible by definition. It is also the region
where the heightmap step pays off most, since nothing about the terrain has to match a reference.

**Recommendation: build Orre second, right after Kanto.** Kanto proves the pipeline against a
strict reference; Orre proves it with the brakes off. Between them they cover both kinds of work
before committing to the other nine.

## 2. Orre has no gyms — it has Colosseums

No gym leaders, no badges. Instead: **Phenac Colosseum, Pyrite Colosseum, Under Colosseum, Realgam
Tower Colosseum, Tower Colosseum, Orre Colosseum** and the **Deep Colosseum**.

This lines up with something already inventoried. `tools/structure_inventory.py` buckets `gym`
by a regex that includes **arena / coliseum / colosseum / stadium**, and found **15 such pieces
beyond rad-gyms' 18 gym entrances**. Those 15 never had an obvious home — Kanto through Paldea all
want *gyms*. **They belong here.** Orre is the region built out of arenas.

Worth running `python tools/structure_inventory.py --category gym` and reading the 15 names before
building, since the bucket is keyword-matched and some will be false hits.

## 3. Orre has almost no wild Pokémon — which needs a real decision

In Colosseum there are **no wild Pokémon at all**; you obtain Pokémon by **snagging** them from
other trainers. XD softened this with **Poké Spots** — three places on the map (Rock, Oasis, Cave)
where wild Pokémon can be found, and nowhere else.

For a Cobblemon region that is a problem: a region with no spawns is a dead region.

**Recommendation: build the Poké Spot concept as the region's identity.** An almost-barren desert
with a handful of designated oases where life concentrates — Rock, Oasis and Cave as canon names,
plus a few more if needed. That is:

* **canon-faithful** — it is literally XD's mechanic
* **mechanically distinct** — Orre is the one region where you hunt for the spawn points instead
  of wading through grass, which makes it feel different from the other ten rather than just
  looking different
* **cheap** — barren desert is the least work per block of any terrain in the project
* **already supported** — `SpawningCondition`'s `minX/maxX/minZ/maxZ` makes tight spawn boxes
  trivial, so a 60-block oasis with its own species list needs no code

The alternative — give Orre ordinary desert spawns everywhere — is less work still, but throws away
the one thing that makes the region interesting.

## The settlements

| Place | What it is |
|---|---|
| **Phenac City** | an **oasis city built around water** — the first real town; the visual opposite of everything around it |
| **Pyrite Town** | **south-western Orre**; a run-down shantytown, criminal hideout, the hub of both games |
| **Agate Village** | a **lush green town** of senior citizens; a **Celebi relic** in its grove |
| **Gateon Port** | **western Orre**; the principal way in and out of the region (XD only) |
| **The Under** | an **underground town** beneath Pyrite |
| **Outskirt Stand** | a lone diner in the desert; where Colosseum opens |

Phenac and Agate being green, in a region that is otherwise dust, is Orre's whole visual thesis.
**Build those two properly** and the desert does the rest of the work by contrast.

## Landmarks

| Landmark | What it is |
|---|---|
| **Realgam Tower** | Cipher's tower and its Colosseum — the endgame of Colosseum |
| **Citadark Isle** | a volcanic island fortress — the endgame of XD |
| Shadow Pokémon Laboratory | Cipher's lab |
| Team Snagem's Base | the hideout the first game opens by destroying |
| Cipher Key Lair | XD's mid-game stronghold |
| Mt. Travail | mountain, near Agate |
| Pokémon HQ Lab | the research base |
| Kaminko's House | the inventor's manor |
| Deep Colosseum | post-game battle arena |
| Poké Spots: Rock / Oasis / Cave | the only wild encounters in the region |

## Grid layout, 0,0 = south-west corner

North = +Z. **These are proposals, not canon** — Orre's map is a point-to-point travel screen, so
only Pyrite ("south-western") and Gateon Port ("western") have stated positions. Everything else
is placed for a good build rather than to match a reference, which is the point of this region.

| Place | X | Z | note |
|---|---|---|---|
| Gateon Port | 300 | 1,500 | **west**, confirmed — the way in |
| Pyrite Town | 650 | 600 | **south-west**, confirmed |
| The Under | 650 | 600 | directly beneath Pyrite |
| Outskirt Stand | 1,000 | 350 | lone diner, southern desert |
| Phenac City | 900 | 1,900 | northern oasis — green against dust |
| Pokémon HQ Lab | 1,250 | 1,650 | central |
| Kaminko's House | 1,450 | 1,900 | north-central |
| Mt. Travail | 1,900 | 2,200 | north-east mountains |
| Agate Village | 2,050 | 2,350 | far north-east — the green grove |
| Shadow Pokémon Laboratory | 1,700 | 1,100 | central desert |
| Cipher Key Lair | 2,300 | 1,500 | eastern |
| **Realgam Tower** | 1,500 | 800 | south-central — visible from everywhere |
| **Citadark Isle** | 2,600 | 400 | volcanic island, south-east sea |
| Poké Spot: Rock | 1,150 | 1,200 | |
| Poké Spot: Oasis | 1,800 | 1,750 | |
| Poké Spot: Cave | 2,100 | 950 | |

Realgam Tower at south-centre on open desert means it is **visible from most of the region** — a
single landmark on a flat horizon, which is the most that terrain this empty can give you and
worth placing deliberately.

## Spawn locking

A 3,000 box, but inverted from every other region: instead of region-wide spawns with local
variation, Orre is **near-zero spawns with tight boxes at the Poké Spots**. That is the simplest
datapack of the eleven — a handful of small `minX/maxX/minZ/maxZ` conditions and nothing else.

No `genN` label applies; Orre has no native dex. Canon Orre is populated by **Shadow Pokémon
snagged from trainers**, drawn from gens 1–3. So the Poké Spot species lists are a free choice —
recommendation: gens 1–3 only, which keeps it period-accurate and gives Orre a distinct roster
without any new mechanics.

**Shadow Pokémon themselves are out of scope.** They are a battle mechanic (a Shadow typing, purging,
heart gauges) with no Cobblemon equivalent, and building one would be a mod, not a region. Noted
and dropped deliberately — if it ever gets picked up it belongs with the farm/lure work, not here.

## Sources

Region overview, Arizona-desert basis, post-apocalyptic tone, motorbike map travel, and the four
main settlements with their stated positions: [Orre — Pokémon Wiki](https://pokemon.fandom.com/wiki/Orre)
and [A Traveler's Guide to the World of Pokémon: Orre](https://en.wikibooks.org/wiki/A_Traveler's_Guide_to_the_World_of_Pok%C3%A9mon/Regions/Orre).
Location list including Realgam Tower, Citadark Isle, Mt. Travail, Cipher Key Lair, Kaminko's House
and the Shadow Pokémon Laboratory: the same sources.

Bulbapedia's Orre page 403s like the rest of the site. Positions for most locations do not exist in
any source because the game has no overworld map between towns — that absence is recorded above as
a feature, not a gap.
