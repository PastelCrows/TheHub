# Handoff: The Hub (Minecraft modpack)

Every pack joined into one: a hub, and ten pocket dimensions with their own rules, quests and looks. Minecraft 1.21.1, NeoForge.

For picking this project up again, by me or any AI. Written 30 December 2026. "Tested" below means: a fresh copy from GitHub, in a new folder on this PC, with nothing left over from earlier.

## Install and run (Windows)

It is installed in Prism Launcher as **The Hub**. Start it there, with 12 GB of memory: that setting has gone back by itself before. **Make a new world**, as several fixes only work in one.

The instance itself is in `%APPDATA%\PrismLauncher\instances\The Hub`; this folder holds its sources and tools. To give it to someone else, see `SHARING.md`.

## Tested on 30 December 2026

- `verify_skins`, `verify_balance` and `verify_testkits`: all pass.
- `check_incompatible` on the live instance: 258 mod files, clean.

## Not tested, or known to be wrong

- **The game was not started.** The checks only read files, and cannot see most problems.
- `tools\verify_all.py` was left out on purpose: some of its parts also change settings in the instance.
- The README says 247 mod files; there are 258 now.
- `reference\original-jars` and `reference\retired-neoforge-jars` are mods by other people, and are not on GitHub on purpose.
- `SESSION-HANDOFF.md` is an older one, from 29 October 2026. `BACKLOG.md` is newer.

## Next steps, in order

1. Work through `SMOKE-TEST.md` in a new world.
2. Confirm everything marked **FIXED** in `BACKLOG.md`: it was changed, but never played.
3. Then the big ones: a better hub, the arena of The Gauntlet, the Pokémon regions.

## Decisions to keep, and why

- Checks passing never means it works. Creating a world is where the worst bugs showed up.
- Kewz's pack is left out on purpose. It is a friend's.
- Say *skyblock nether*, never just "the nether": every pocket has its own.

## Read next

- `README.md`: how it all works
- `BACKLOG.md`: everything open
- `SMOKE-TEST.md`
- The separate packs: a README in each `Minecraft *` folder next to this one
- https://wiki.pastelcrows.dev/wiki/games-i-make-minecraft-hub.html
