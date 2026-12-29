# The region build pipeline — item 24, answered

The region project has been blocked since it started on "what tool?" — hand-placing 35,156 chunks
per region is not viable. **The answer is already installed**, in a different instance, and the
whole pipeline uses nothing that has to be bought, learned from scratch, or written.

## The tool: Axiom 6.1.3

`Creative Maximum` has **Axiom 6.1.3 for MC 1.21.1**. Verified against the official
documentation, Axiom ships exactly the tools this project needs:

| need | Axiom tool |
|---|---|
| continent shape and mountains from a drawn map | **Heightmap → Elevation**, "Load Heightmap" loads an image file |
| slopes and cliff edges | Heightmap → Slope |
| **biomes, which drive every Cobblemon spawn** | **Painting → Biome Painter** |
| routes and roads | Drawing → **Path** |
| caves, rock faces, coastlines | Rock, Sculpt Draw, Weld, Melt, Shatter, Distort |
| water bodies | Fluid → Floodfill, Fluid Ball |
| reusable town pieces | **Blueprint Browser** |
| big moves | Builder → Move, Clone, Stack, Extrude |
| labelling the map while building | Text Annotations |

Biome Painter is the one that matters most and the one that was least certain. Cobblemon spawning
is biome-driven; without it, an authored region would need its biomes assigned some other way.

## The catch, and why it does not bite

**Axiom is Fabric-only** — confirmed from its Modrinth platform listing, and the same constraint
that already forced the creative instances onto Fabric. The regions' destination is NeoForge.

But both sides are **Minecraft 1.21.1**, and a saved world is just files. Terrain carries over
fine; the real trap is that chunks store **biomes by resource-location string**, so a chunk naming
a biome the destination does not register fails to load.

`tools/world_transfer_check.py` tests exactly that, one-way (everything the source can write must
exist in the destination — extra mods on the destination are irrelevant):

```
Creative Maximum -> Cobblemon NeoForge    overworld: SAFE   (0 missing of 138 biomes)
Creative Maximum -> The Hub               all dims:  SAFE   (0 missing, every registry)
```

Both share **Terralith 2.6.2**, which is why the biome sets nest. The only mismatch anywhere is
**Nullscape**'s 8 End biomes, present in the sculpting instance and absent from Cobblemon NeoForge
— irrelevant, since regions are Overworld. Drop Nullscape from `Creative Maximum` if you want the
question gone permanently.

Still unproven statically: biomes registered in code rather than JSON. Confirm by opening one
transferred world and watching the log once.

## The pipeline

1. **Research** → a region spec. Done for Kanto: `reference/region-01-kanto-spec.md`.
2. **Draw a heightmap** — a greyscale 3000×3000 image, 1 px per block. Continent outline,
   mountains, valleys, lake and sea beds. This is the step where the canon map gets traced, and it
   happens in an image editor, not in Minecraft.
3. **Load it in Axiom** (`Creative Maximum`) → the region's terrain exists in one operation.
4. **Paint biomes** over it with Biome Painter, following the spec. This is also the Cobblemon
   spawn layer, so it is worth doing deliberately rather than by eye.
5. **Cut the routes** with the Path tool; carve caves and coastlines with the sculpt brushes.
6. **Transfer the world** to `Cobblemon NeoForge` / `The Hub`. Verified safe above.
7. **Place the mod structures** on the NeoForge side with `/place template` — rad-gyms entrances,
   `cobblemon-additions` village shells, `AioStructures` Pokémon Centers. These are the pieces
   that only exist on NeoForge, which is why this step comes after the handoff, not before.
8. **Generate the spawn datapack** — `SpawningCondition` takes `minX/maxX/minZ/maxZ`, and each
   region owns a known box, so region-locked species is pure datapack output with no code.

Steps 2–5 are the authored work. Steps 6–8 are mechanical and scriptable, and 8 is already
understood well enough to generate.

## What this changes about the estimate

The old number was 35,156 chunks per region "where somebody decided what goes there". That was
always pessimistic, and the heightmap step collapses most of it: terrain for an entire region is
one image and one operation. What stays genuinely hand-made is towns, route paths, cave interiors
and landmark placement — the 10–20% dense fraction, and the part that is actually fun.

## Open

* **Axiom on NeoForge under Sinytra Connector: assessed, and the answer is probably no.**
  `Cobblemon NeoForge` has Connector 2.0.0-beta.17 + Forgified Fabric API, so it was worth
  checking whether Axiom could just run there and make the transfer disappear. Reading the jar
  says don't count on it:

  | what the jar declares | why it is friction under Connector |
  |---|---|
  | **102 mixins** (21 common, 81 client) | large collision surface, mostly in rendering |
  | **5 Sodium-compat mixins** + a **mixin plugin** (`AxiomMixinPlugin`) | the plugin picks `MixinSodiumRegionChunkRenderer` **or** `MixinLevelRendererWithoutSodium` by detecting the Fabric mod id `sodium`. This instance runs `sodium-neoforge-0.8.13`. If the detection answers wrong, Axiom applies both sets or neither |
  | `preLaunch` entrypoint | runs before Minecraft classes load; Connector's support is unclear |
  | `accessWidener` v1, **intermediary**, 69 lines | Connector must translate it to an access transformer |
  | bundled **ImGui + SDL natives**, with `MixinWindow` / `MixinSDLEventHandler` / `MixinNativeImage` | Axiom owns its own window and input layer |

  The Sodium plugin branch is the sharp edge: it is a runtime either/or decision keyed on a
  Fabric mod id, in an instance whose Sodium is the NeoForge port. Axiom's declared
  `breaks: sodium <=0.5.0` is *satisfied* here (0.8.13), so that is not the problem — the problem
  is which branch the plugin takes.

  **So the transfer path stays the plan.** It is verified and needs nothing to work. Trying Axiom
  under Connector is still cheap, and if it loads it is a real simplification, so fold it into the
  next batch test rather than treating it as its own errand. Expect it to fail.

* **Commercial License** appears in Axiom's docs. These packs are personal-only, so this is
  almost certainly irrelevant, but worth a glance before leaning on Axiom for all eleven regions.
* **Heightmap sourcing.** Tracing 11 canon maps by hand is real work. Worth checking whether any
  of the existing Pokémon-region Minecraft projects publish heightmaps that can be referenced.

## Sources

Axiom tool list and heightmap loading: [AxiomDocumentation SUMMARY](https://github.com/Moulberry/AxiomDocumentation/blob/master/src/SUMMARY.md)
and [elevation.md](https://github.com/Moulberry/AxiomDocumentation/blob/master/src/tools/heightmap/elevation.md), Moulberry.
Loader support: [Axiom on Modrinth](https://modrinth.com/mod/axiom/versions) — Platforms lists Fabric only.
