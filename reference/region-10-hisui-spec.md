# Hisui — build spec at 3,000 blocks

Region ten, from Pokémon Legends: Arceus. **"Sinnoh's ancient past. A wild frontier where humans
and Pokémon were only beginning to coexist."**

Hisui is the odd one in a different way from Orre: it is not a *new* place, it is **the same
landmass as Sinnoh at an earlier time**. That single fact is worth more than anything else in this
document, because it means Hisui is the cheapest of the eleven regions to build.

## Hisui reuses Sinnoh's heightmap

Hisui *is* Sinnoh. Same mountains, same coastlines, same rivers — "Coronet Highlands: **the ancient
Mt. Coronet range**". What differs is entirely what humans have built on it: Hisui has one village
where Sinnoh has fourteen cities.

So the build is:

1. Build Sinnoh's heightmap (region 4). The terrain is the expensive, authored part.
2. **Duplicate it** for Hisui.
3. Strip every settlement but one.
4. Repaint biomes wilder, and add the five area boundaries plus Jubilife Village.

**Two regions for roughly 1.2 regions of terrain work.** Nothing else in the project offers that,
and it only works if Sinnoh is built *before* Hisui — which is the single most important sequencing
note in the whole region plan.

A nice consequence: a player who knows both will **recognise the land**. Standing in the Coronet
Highlands and realising it is Mt. Coronet before the cities existed is exactly the payoff canon
intends, and here it is literally true rather than merely implied.

### One decision this forces

Under the continent plan, Hisui and Sinnoh are **two separate continents with identical terrain**.
That is strange on a map — two islands of the same shape in one ocean — but it is also the only
option that preserves both regions. The alternatives are worse: merging them is impossible (they
are the same place at different times), and dropping one loses a region.

**Recommendation: keep both, and lean into it.** Place them at opposite ends of the world ocean so
the resemblance is a discovery rather than an obvious duplication. If you want it explained in
world, the Hub's own framing already covers it — these are pocket dimensions, and two dimensions
showing the same land at different times is the most natural thing in the world.

## Hisui has no gyms, no routes, and no towns

It has **one settlement** and **five open areas**. That is the whole region.

| | Place | Description (quoted) |
|---|---|---|
| — | **Jubilife Village** | "The original settlement that would one day become Jubilife City. Galaxy Team headquarters." |
| 1 | **Obsidian Fieldlands** | "Open grasslands rich in early Pokémon — and the territory of Kleavor." |
| 2 | **Crimson Mirelands** | "Sweeping wetlands stalked by Lord Ursaluna." |
| 3 | **Cobalt Coastlands** | "A rugged coastline where Lord Basculegion patrols the waters." |
| 4 | **Coronet Highlands** | "The ancient Mt. Coronet range, home of Lord Electrode." |
| 5 | **Alabaster Icelands** | "Snowy plains and frozen lakes where Lady Avalugg roams." |

**rad-gyms does not apply to Hisui at all.** There are no gyms in the pre-gym era — the challenges
are **Noble Pokémon**, fought in open fields rather than buildings. That saves eight gym placements
and costs five arena-scale clearings instead, which is terrain work, not architecture.

### A source discrepancy worth flagging

Pikapedia names the Lord/Lady of each area, but at least two look like they conflate **noble
Pokémon** with **ride Pokémon**. Canon's nobles are generally given as Kleavor (Obsidian
Fieldlands), Lilligant (Crimson Mirelands), Arcanine (Cobalt Coastlands), Electrode (Coronet
Highlands) and Avalugg (Alabaster Icelands) — while **Ursaluna and Basculegion are the rideable
mounts**, not nobles.

Both versions are recorded here and neither is asserted. It only matters when the five noble
arenas get populated, and it needs one check against a primary source first. Kleavor, Electrode
and Avalugg agree across both and are safe.

## Grid layout, 0,0 = south-west corner

North = +Z. **These are Sinnoh's coordinates**, deliberately — the five areas are placed over the
corresponding parts of the shared landmass.

| Place | X | Z | the Sinnoh land it occupies |
|---|---|---|---|
| **Jubilife Village** | 700 | 800 | where **Jubilife City** will stand |
| **Obsidian Fieldlands** | 900 | 1,100 | the south-west lowlands, toward Floaroma |
| **Crimson Mirelands** | 1,600 | 800 | the southern wetlands — Pastoria's Great Marsh |
| **Cobalt Coastlands** | 2,300 | 650 | the eastern coast, toward Sunyshore |
| **Coronet Highlands** | 1,400 | 1,500 | **Mt. Coronet** itself, the central spine |
| **Alabaster Icelands** | 1,150 | 2,400 | the far north — Snowpoint's snowfields |

Each area is a **zone, not a point**: the coordinates are centres, and the five together should
cover most of the 3,000 box with Jubilife Village small at the south-west.

The mapping is not arbitrary. Crimson Mirelands over the Great Marsh and Alabaster Icelands over
Snowpoint are the same terrain serving the same purpose in both eras, which is what makes the
shared-heightmap approach hold together rather than just saving effort.

## What makes Hisui feel different from Sinnoh

Same land, so the difference has to come from everything else:

* **No roads.** Sinnoh has 30 routes; Hisui has none. Paths are worn tracks at most.
* **No cities.** One village, built of wood and canvas, against fourteen stone-and-glass cities.
* **Wilder biomes.** Bigger trees, no farmland, no lighting, no fences. The Biome Painter does most
  of this, and what it cannot do is mostly *absence* — which is free.
* **Scale of the wild.** Hisui's draw is **alpha Pokémon** — oversized specimens roaming open
  country. **Already covered:** `cobblemonalphas-1.4.1` and `CobblemonSizeVariationNeoforge-1.4.0`
  are both installed, so this is a config problem, not a build one. Hisui is where those two mods
  finally earn their place.

## Spawn locking

A 3,000 box. **`gen8` applies loosely** — Legends: Arceus is gen 8, and the Hisui dex is mostly
earlier species plus **Hisuian regional forms** (Hisuian Growlithe, Typhlosion, Samurott,
Zoroark and the rest) and a few new evolutions (Kleavor, Ursaluna, Sneasler, Overqwil).

**CHECKED, and Hisui is viable.** `tools/region_capability_check.py` confirms **16 Hisuian forms
have resolver-bound models** (of 27 declared). This was the single biggest risk in the eleven-region
plan — Hisui's whole identity is Hisuian variants, and without models it would be
indistinguishable from Sinnoh in the one way that counts.

The test that mattered was **resolvers, not `forms` entries**: base Cobblemon declares regional
forms it has no model for — **Hisuian Growlithe is declared and unmodelled** — so a `forms` entry
proves nothing. The 16 that count have a resolver binding the `hisui` aspect to geometry.

**Alpha Pokémon are also covered**: `cobblemonalphas-1.4.1` and `CobblemonSizeVariationNeoforge`
are both already installed, so Hisui's oversized specimens need no new work.

The five areas map cleanly onto five sub-boxes with five species lists, and the biome contrast
between Fieldlands, Mirelands, Coastlands, Highlands and Icelands is already the spawn axis.

[Pokémonism's Hisui index](https://pokemonism.com/locations/region/hisui) for encounter lists.

## Build order note

**Hisui must come after Sinnoh.** The whole saving depends on duplicating Sinnoh's finished
heightmap. Building Hisui first would mean doing the terrain twice, which is the one avoidable
mistake available in the region plan.

## Sources

Area names and descriptions, Jubilife Village, and the Sinnoh relationship, quoted:
[Hisui Map — Pikapedia](https://pikapedia.com/world-map/hisui).
Five-area division and Jubilife Village as Galaxy Team HQ, corroborated:
[Pokémon Legends: Arceus — Hisui Region, Serebii](https://www.serebii.net/legendsarceus/hisuiregion.shtml)
and [Pokémon Legends: Arceus — Wikipedia](https://en.wikipedia.org/wiki/Pok%C3%A9mon_Legends:_Arceus).
The noble-Pokémon discrepancy is flagged above and unresolved.
