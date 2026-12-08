# Casual Mode

A small Minecraft Java Edition datapack that makes survival friendlier for players who mostly want to build.

**Spend less time grinding. Spend more time playing.**

The full technical specification is in [SPEC.md](SPEC.md).

## Features

1. **Unbreakable equipment.** Every damageable item (tools, weapons, armor, shields, elytra, bows, fishing rods, shears and so on) becomes unbreakable once it is in your inventory. Enchantments, names and other properties are kept.
2. **Faster plant growth (3x).** The random tick speed is set to 9 instead of the vanilla 3. See the side effects below.
3. **More experience (2.5x).** Every XP orb is worth 2.5x on average.
4. **More ore (3x).** Ore blocks drop three times their base amount. Fortune then works as in vanilla. Silk Touch still gives one block. Ore generation is unchanged.
5. **More mob drops (2x).** Item drops from all mobs, bosses included, are doubled. Drop chances are unchanged.
6. **Faster smelting (1.5x).** Furnaces, blast furnaces and smokers cook 1.5x faster, and fuel burns 1.5x faster, so one coal still smelts 8 items. This works for all fuel, wherever it comes from.
7. **More End Cities (about 3x).** Newly generated End terrain has about three times as many End Cities (and End Ships).
8. **Faster tools (1.5x).** Pickaxes, axes, shovels, hoes, swords and shears break blocks 1.5x faster. This is the tool's base speed, so Efficiency, Haste and other effects apply on top of it. The change is applied when the tool is in your inventory.

### Side effects of faster growth

Setting the random tick speed to 9 speeds up everything that uses random ticks, not just crops. This includes leaf decay, ice and snow melting, copper oxidation, grass spread and farmland drying. Everything runs about 3x faster.

The setting is stored in the world. If you remove the datapack and want vanilla back, run:

```
/gamerule random_tick_speed 3
```

### What stays vanilla

Ore generation, hand mining speed, ordinary block drops (wood, stone, dirt, sand and so on), recipes, difficulty, combat, hostile mob spawning, villagers, biomes, terrain, all structures other than End Cities, minecarts, fishing and other non-mob loot, and shearing.

## Download

Release files are on the [GitHub Releases page](https://github.com/gnart-gnart/casual-mode/releases). Download the zip, for example:

```
CasualMode-1.0.0-mc26.3.zip
```

Do **not** unzip it. Minecraft reads the zip as it is.

## Install (Prism Launcher)

Requires a Minecraft Java Edition **26.3** instance. Use a **new world**. The End City change only applies to newly generated chunks.

### Option A: add it while creating the world (recommended)

1. Launch the instance and open **Singleplayer → Create New World**.
2. Open the **More** tab and click **Data Packs**.
3. Drag `CasualMode-1.0.0-mc26.3.zip` onto the Minecraft window, then confirm. Check that Casual Mode is in the *Selected* column.
4. Click **Done**, then **Create New World**.

### Option B: add it to an existing world in Prism

1. In Prism, select the instance and click **Edit**.
2. Open the **Worlds** tab and select the world.
3. Click **Datapacks**, then add the zip.
4. Launch the world. Run `/reload` if it was already open, then check with `/datapack list` that the pack is enabled.

If the **Datapacks** button isn't in your Prism version, use Option C.

### Option C: copy the file by hand

1. In Prism, select the instance and click **Folder** (or right-click → **Folder**) to open the instance folder.
2. Go to `minecraft/saves/<your world>/datapacks/`. In some older instances the folder is `.minecraft/` instead of `minecraft/`.
3. Copy the zip into `datapacks/`.
4. Launch the world and run `/reload` (or restart it). Confirm with `/datapack list`.

### Existing worlds and the End

Adding the pack to an existing world works for everything except terrain that is already generated. End Cities only appear in End chunks generated **after** the pack is enabled. If you haven't visited the End yet, you're fine.

## Install (vanilla launcher or server)

Put the zip in `<world>/datapacks/` (for a server, the world folder named in `server.properties`), then start the world or run `/reload`.

## Project structure

```
casual-mode/
├── README.md                  This file
├── SPEC.md                    Full technical specification
├── src/datapack/              The datapack source (this is what gets zipped)
├── tools/
│   ├── generate.py            Creates loot tables, fuel modifiers and the End City override from Mojang's 26.3 data
│   └── build.py               Zips src/datapack into dist/
├── tests/                     Helpers for running a local 26.3 test server (server.sh, rcon.py)
├── docs/
│   ├── TEST_REPORT.md         Acceptance test results
│   └── LIMITATIONS.md         Known limitations
├── build/                     Scratch output (not committed)
└── dist/                      Built release zips (not committed)
```

### Where release files are

- **Published releases:** attached to GitHub Releases, tagged like `v1.0.0`.
- **Local builds:** `dist/CasualMode-<version>-mc26.3.zip` after you run the build.

### Building from source

Requires Python 3.10 or newer (standard library only).

```
python3 tools/build.py
```

The generated datapack files are committed, so you don't need Minecraft files to build. To regenerate them you need Mojang's 26.3 `server.jar` and Java 21 or newer:

```
python3 tools/generate.py --server-jar /path/to/server.jar
```

The server jar is never committed to this repository. See [docs/TEST_REPORT.md](docs/TEST_REPORT.md) for what has been tested and [docs/LIMITATIONS.md](docs/LIMITATIONS.md) for known limits.

## Compatibility

- Minecraft Java Edition 26.3 (data pack format 121).
- Vanilla datapack. No mods, plugins or resource pack needed.
- The pack overrides vanilla ore loot tables, mob loot tables, the End City structure set and the furnace speed and fuel files. Other datapacks that change the same files will conflict with it.

## Design philosophy

This isn't Creative mode. It makes survival more enjoyable for people who love building, and the interesting parts of Minecraft stay interesting.

**Build more. Grind less. Enjoy survival.**
