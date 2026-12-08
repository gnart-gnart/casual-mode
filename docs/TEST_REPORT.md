# Test Report — Casual Mode 1.1.0 (Minecraft 26.4)

Tested on a local headless 26.4 server (`tests/server.sh`), driven over RCON. No game client was used, so everything that needs a real player is listed as **manual** below.

## Checked on the server

| Check | Result |
|---|---|
| Pack loads (format 129, `min_format`/`max_format`) with no errors in the log, including all generated loot tables, providers and the structure set | Pass |
| Update 26.3 to 26.4: regenerating from the 26.4 server jar changed only one file (new `entities/frostbite.json`, doubled). Ore, furnace, fuel, End City and tool data were identical to 26.3 | Pass |
| Tool speed: the `faster_tool` modifier turned a diamond pickaxe (Efficiency III) from speed 8.0 to 12.0, kept the enchantment and set the marker. The inventory pass predicate matches an unmarked shears and not a marked tool | Pass |
| Ore on 26.4: diamond ore mined with a pickaxe dropped 3 diamonds. XP orbs of 17 and 1 became 43 and 2 or 4 | Pass |
| Frostbite (new in 26.4) drops rotten flesh and ice balls at doubled counts | Pass |
| `/datapack list` shows `file/casual_mode` enabled | Pass |
| `gamerule random_tick_speed` is 9 after startup; `function casual_mode:load` can be re-run | Pass |
| `casual_mode.tmp` scoreboard objective is created | Pass |
| Unbreakable: the item predicate and modifier add `unbreakable` once to a diamond pickaxe, keeping its name and enchantment. A second check matches nothing. (Tested on an armor stand's main hand.) | Pass |
| XP: orbs of value 1, 17 and 50 became 2, 42 and 125 on their own, got tag `casual_mode.xp_done`, and kept those values | Pass |
| Ore loot: `/loot spawn ... mine` on a diamond ore gave 3 diamonds | Pass (one sample) |
| Smelting: a furnace, a smoker and a blast furnace, each with 9 items and 1 coal, each produced exactly 8 results within 1150 ticks (a vanilla furnace needs 1600) | Pass |
| Generator is deterministic: running it twice leaves `git status` clean | Pass |
| Release zip builds, with `pack.mcmeta` at the root; building twice gives identical bytes | Pass |

## Checked by generator audit

`build/generation_audit.txt` (not committed) lists every change. It shows:

- 19 ore tables overridden with the expected base counts.
- Mob loot: every table under `entities/` scanned. Tables with items are overridden. The guardian and elder guardian fish drops use doubled `rolls`.
- 18 fuel burn time providers rewritten (furnace: `ceil(vanilla × 2/3)`, smoker and blast furnace: `ceil(vanilla / 3)`).
- End City structure set: spacing 11, separation 10, frequency 0.9, `legacy_type_2`.

## Manual checks for the project owner

These need a real player and were not run:

- [ ] Inventory trigger: pick up or craft a tool, armor piece, elytra, bow and so on. Each should show "Unbreakable" after the next inventory change.
- [ ] Existing items in the inventory, hotbar, armor slots and offhand get the component.
- [ ] Crops, saplings, sugar cane and so on grow noticeably faster.
- [ ] Mining ores, killing mobs and smelting give more XP.
- [ ] Mining ores gives about 3x the base amount. Silk Touch still gives a single block. Ancient debris with Silk Touch gives one.
- [ ] Mobs drop about double (zombie rotten flesh, skeleton bones, creeper gunpowder, and so on).
- [ ] Furnaces feel faster and fuel runs out faster. Lava bucket as fuel leaves an empty bucket.
- [ ] End Cities are noticeably more common in a newly generated End.
- [ ] No console errors on `/reload`.

## Not measured

- Plant growth rate, mob drop averages, and the actual End City frequency ratio were not measured statistically. The design follows the SPEC and the generator audit, but real numbers were not collected.
- Server performance with several players was not measured.
