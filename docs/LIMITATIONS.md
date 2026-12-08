# Known Limitations

## By design

- **Random tick speed is global.** The pack sets `random_tick_speed` to 9, so everything that uses random ticks runs 3x faster, not just plants (leaf decay, ice and snow melting, copper oxidation, grass spread, farmland drying). The setting stays in the world after the pack is removed. Run `/gamerule random_tick_speed 3` to restore vanilla.
- **Redstone Fortune.** Ores with an additive Fortune bonus (redstone) get their base count tripled, but the Fortune bonus stays vanilla. Their ratio at higher Fortune is below 3x.
- **Ancient debris.** The vanilla table has no Silk Touch branch. The pack adds one so Silk Touch gives 1 block. Normal mining gives 3.
- **Unbreakable gear is applied through the inventory.** Items in chests, ender chests, item frames and mob hands change when a player picks them up. The slot the cursor holds is not covered, and an item can lose durability if it is used in the same tick it is picked up (not expected in practice).
- **XP outcome table.** The three smallest orb sizes use a 3/4 : 1/4 split instead of an equal split. The average is exactly 2.5x. This keeps processed orbs from merging with unprocessed ones.
- **Mob drops** are doubled only for `entities/` loot tables. `gameplay/` loot, shearing loot and the equipment mobs wear are unchanged. The Wither's loot table is empty in vanilla, so its nether star (added by game code) is not doubled.
- **Tool speed is applied through the inventory.** Like unbreakable gear, a tool changes when it is in a player's inventory, so containers, the cursor slot and tools from other datapacks or mods are not covered. Efficiency adds its vanilla bonus on top of the faster base and is not multiplied. Hand mining is unchanged.
- **Music discs.** The creeper and ghast music disc drops are doubled with every other `entities/` drop, because the rules treat all item entries the same.

## Other

- **End Cities.** The real frequency ratio was not measured. The target is "about 3x" (2.5x–3.5x acceptable). Only newly generated End chunks are affected.
- **Other datapacks** that override the same ore, mob, fuel or End City files conflict with this pack.
- **Not tested with a real player or client.** See `TEST_REPORT.md` for the manual checks.
