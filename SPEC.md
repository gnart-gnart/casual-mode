
# Builder-First Survival — Technical Specification

## 1. Project Overview

Develop a Minecraft Java Edition 26.3 datapack that makes survival more enjoyable for a player whose primary activity is building.

The datapack should reduce repetitive resource gathering, equipment maintenance, waiting, and progression grinding while preserving the core vanilla survival experience.

The objective is not to create a comprehensive gameplay overhaul. Implement only the features explicitly specified in this document.

### Design Philosophy

- Building should be the primary focus.
- Resource acquisition should be substantially less tedious.
- Equipment maintenance should effectively disappear.
- Farming and smelting should require less waiting.
- Exploration should be somewhat more rewarding.
- Vanilla gameplay mechanics should otherwise remain intact.

### Target Environment

- Minecraft Java Edition 26.3.
- Vanilla datapack.
- No mods, plugins, or external server dependencies.
- No resource pack required.
- New worlds and newly generated chunks are sufficient.
- Existing-world retroactive compatibility is not required.

The implementation agent must verify the exact datapack format, registry names, component syntax, and available data-driven features for the target Minecraft version.

Do not assume that older Minecraft datapack examples remain valid.

---

## 2. Feature Requirements

### 2.1 Infinite Equipment Durability

**Requirement: Every damageable item must be unbreakable.**

This applies universally to vanilla damageable items, including:

- Pickaxes
- Axes
- Shovels
- Hoes
- Swords
- Bows
- Crossbows
- Tridents
- Fishing rods
- Shears
- Shields
- Armor
- Elytra
- Flint and steel
- Carrot on a stick
- Warped fungus on a stick
- Any other damageable vanilla item

The list is illustrative, not exhaustive.

#### Implementation requirements

1. Apply the appropriate unbreakable item component to all damageable items.
2. Cover existing player-held items as well as newly obtained items.
3. Cover items obtained through crafting, loot, trading, mob drops, fishing, and other normal acquisition methods.
4. Preserve all existing item properties, including:
   - Enchantments
   - Custom names
   - Lore
   - Attributes
   - Existing components
   - Other item metadata
5. Do not reset or otherwise modify unrelated item properties.
6. Ensure equipment does not lose durability during normal gameplay.

Items inside unopened containers do not need to be proactively modified. They must become unbreakable when acquired by a player.

The implementation must not repeatedly overwrite or duplicate item components.

---

### 2.2 Targeted Plant Growth: 3x

**Requirement: All applicable growable crops and plants must grow approximately 3x faster.**

This includes, but is not limited to:

- Wheat
- Carrots
- Potatoes
- Beetroot
- Melon stems
- Pumpkin stems
- Nether wart
- Cocoa beans
- Sweet berry bushes
- Torchflower crops
- Pitcher plants
- Saplings
- Bamboo
- Sugar cane
- Cactus
- Kelp
- Chorus plants
- Cave vines
- Twisting vines
- Weeping vines
- Other vanilla plants with natural growth or progression mechanics.

The implementation agent must audit the target version for additional applicable plants.

#### Critical constraint: NO GLOBAL RANDOM TICK SPEED CHANGES

The datapack must NEVER modify the global `randomTickSpeed` gamerule.

This is a hard requirement.

Do not use global random tick speed as a shortcut, fallback, or temporary implementation.

The following unrelated mechanics must retain vanilla behavior:

- Fire spread
- Leaf decay
- Ice melting
- Snow melting
- Copper oxidation
- Other unrelated random-tick mechanics

#### Implementation requirements

Implement targeted growth acceleration.

The expected natural growth rate of applicable plants should be approximately 3x vanilla.

Growth acceleration must respect vanilla environmental and biological requirements wherever applicable, including:

- Light requirements
- Hydration
- Valid substrates
- Biome restrictions
- Growth conditions
- Maximum growth stages
- Plant-specific behavior

Do not force plants to grow in conditions where vanilla would prevent growth.

Do not bypass maximum growth stages or create duplicate crops.

Plants that spread or propagate rather than progress through growth stages should retain their normal mechanics, with appropriate acceleration where practical.

#### Technical investigation

The implementation agent must investigate an efficient approach compatible with vanilla datapack limitations.

Potential approaches include targeted scheduled functions and bounded processing of eligible blocks.

Avoid scanning excessively large areas or performing expensive block checks across the entire world every tick.

If a reliable targeted implementation cannot be achieved with reasonable performance, document the limitation and request approval before changing the design.

Do not substitute a global random tick speed modification.

---

### 2.3 Experience Multiplier: 2.5x

**Requirement: All experience orb values must be multiplied by 2.5.**

Use a centralized XP multiplier.

This should affect experience obtained from all normal vanilla sources that produce experience orbs, including:

- Mining
- Killing mobs
- Smelting
- Fishing
- Breeding animals
- Trading
- Other vanilla XP-producing activities

#### Implementation requirements

1. Detect newly spawned experience orbs.
2. Multiply their XP values by 2.5.
3. Ensure each orb is processed exactly once.
4. Preserve normal orb collection and merging behavior.
5. Avoid repeatedly multiplying already-processed orbs.
6. Handle fractional results correctly.

Because experience orb values are integers, use probabilistic rounding or an equivalent method.

For example:

- An orb worth 1 XP should yield 2 or 3 XP with equal probability.
- An orb worth 2 XP should yield 5 XP.
- An orb worth 3 XP should yield 7 or 8 XP with equal probability.

The long-term average must equal 2.5 times vanilla XP.

This multiplier must be independent of mob item drops.

Direct administrative XP commands do not need to be modified.

---

### 2.4 Ore Drop Multiplier: 2.5x

**Requirement: All vanilla ore blocks must yield 2.5x their normal item drops.**

This applies to all ore types, including:

#### Overworld
- Coal Ore
- Copper Ore
- Iron Ore
- Gold Ore
- Redstone Ore
- Lapis Lazuli Ore
- Diamond Ore
- Emerald Ore

Include both regular and deepslate variants.

#### Nether
- Nether Quartz Ore
- Nether Gold Ore
- Ancient Debris

Include all relevant variants in the target version.

#### Important distinction

This feature modifies ore drops ONLY.

Do not modify:

- Ore generation frequency
- Ore vein size
- Ore distribution
- Ore placement
- World-generation configurations

The earlier proposed 1.25x ore generation increase has been explicitly removed from scope.

#### Fortune behavior

The 2.5x multiplier must naturally increase both normal and Fortune-enchanted yields.

Do not implement a separate Fortune multiplier or modify Fortune enchantment strength.

The desired conceptual order is:

    Vanilla base ore quantity
        × 2.5
        → Fortune calculation
        → Final drop quantity

Use appropriate probabilistic rounding to handle fractional quantities.

The average output must be 2.5x the corresponding vanilla output at each Fortune level.

#### Silk Touch

Silk Touch behavior must remain unchanged.

Mining an ore block with Silk Touch should still yield one ore block, not multiple copies.

Preserve normal ore XP behavior. XP is modified separately by the centralized XP multiplier.

---

### 2.5 Mob Item Drops: 2x

**Requirement: All vanilla mob item drops must yield twice their normal quantity.**

Apply this to all vanilla mob loot tables, including hostile, passive, neutral, and boss mobs where applicable.

Examples include:

- Rotten flesh
- Bones
- String
- Gunpowder
- Ender pearls
- Leather
- Meat
- Feathers
- Wool
- Arrows
- Mob-specific drops
- Rare mob drops
- Other vanilla mob loot

#### Implementation requirements

1. Double item quantities produced by vanilla mob loot tables.
2. Preserve existing drop probabilities.
3. Preserve loot conditions.
4. Preserve looting enchantment behavior.
5. Preserve special drop mechanics.
6. Do not change XP drops through this system.

The XP multiplier remains independently responsible for experience.

Do not indiscriminately double all item drops in the game. Only mob loot is in scope.

---

### 2.6 Smelting Speed: 1.5x

**Requirement: Smelting and cooking operations should complete 1.5x faster.**

The following devices should be covered:

- Furnace
- Blast Furnace
- Smoker

Apply the change to all applicable vanilla recipes processed by these devices.

#### Cooking duration

New cooking duration:

    Vanilla cooking duration / 1.5

This corresponds to approximately 66.67% of the original cooking time.

#### Fuel duration

Fuel burn duration must also be reduced proportionally:

    New fuel duration = Vanilla fuel duration / 1.5

This is intentional.

The objective is to increase processing speed without increasing the number of items smelted per unit of fuel.

For example:

- A piece of coal normally smelts 8 items.
- After the change, it must still smelt 8 items.
- Those 8 items should finish processing 1.5x faster.

Apply the fuel adjustment consistently to applicable vanilla fuel sources.

Preserve container remainder behavior, such as buckets.

Do not independently increase fuel efficiency.

Campfire cooking is outside the required scope unless the implementation agent determines it can be included without introducing unrelated behavior changes.

---

### 2.7 End City Frequency: 3x

**Requirement: End Cities should become approximately 3x more common.**

This is the ONLY structure or world-generation frequency modification.

All other structures, biomes, and world-generation features must retain vanilla generation settings.

#### Implementation requirements

1. Modify End City placement to achieve approximately 3x the vanilla frequency.
2. Preserve biome restrictions.
3. Preserve the normal structure-generation process.
4. Preserve End City internal layouts and loot.
5. Preserve the normal relationship between End Cities and End Ships.

End Ships are generated as part of End City generation. Do not independently modify their placement or generation probability.

End Ships should therefore appear more frequently as a natural consequence of generating more End Cities.

#### Measurement

The 3x target refers to expected End City frequency over sufficiently large samples of newly generated End terrain.

Do not assume a particular spacing change automatically produces precisely 3x the frequency.

Test actual generation statistically.

---

## 3. Explicit Non-Goals

The following changes are NOT part of this project.

Do not implement them unless the project owner explicitly approves a scope change.

### World generation
- No increased ore generation.
- No increased ore vein sizes.
- No changes to biome frequency.
- No changes to terrain generation.
- No changes to cave generation.
- No changes to structure frequency other than End Cities.

### Resource gathering
- No increased drops from ordinary building blocks.
- No increased wood drops.
- No increased stone drops.
- No increased dirt drops.
- No increased sand or gravel drops.
- No increased clay drops.
- No general block-drop multiplier.

An ordinary block must never produce multiple copies of itself or its normal drop merely because of this datapack.

Ore drops are the explicit exception.

### Gameplay
- No changes to global random tick speed.
- No changes to difficulty.
- No changes to hostile mob spawning.
- No changes to combat balance.
- No changes to recipes.
- No changes to crafting requirements.
- No separate Fortune enchantment buff.
- No minecart modifications.
- No changes to transportation mechanics.
- No changes to villager behavior.
- No additional gameplay systems or custom items.

Minecart experimental features will be enabled separately by the player.

---

## 4. Technical Architecture

The implementation should be organized into logical, maintainable components.

Suggested organization:

    datapack/
    ├── pack.mcmeta
    └── data/
        ├── minecraft/
        │   └── tags/
        │       └── function/
        └── builder_survival/
            ├── function/
            │   ├── load.mcfunction
            │   ├── tick.mcfunction
            │   ├── equipment/
            │   ├── growth/
            │   └── experience/
            ├── item_modifier/
            ├── loot_table/
            │   ├── blocks/
            │   └── entities/
            └── worldgen/
                ├── structure_set/
                └── other_required_registries/

This is a suggested logical organization, not a requirement to use these exact directories if the target version uses different registry paths.

### General implementation rules

- Use vanilla datapack functionality wherever possible.
- Avoid external dependencies.
- Prefer data-driven changes over repetitive command execution.
- Keep scheduled functions lightweight.
- Avoid unnecessary per-tick entity or block processing.
- Preserve vanilla behavior outside the explicitly modified mechanics.
- Use namespaced identifiers for all custom resources.
- Avoid overriding unrelated vanilla data.
- Make the datapack reload-safe.
- Avoid duplicate event registration or repeated item modification.
- Document unavoidable technical limitations.

### Performance

The datapack should not create noticeable server performance degradation.

In particular:

- Growth processing must be spatially bounded and efficient.
- Equipment processing must not repeatedly rewrite unchanged items.
- XP processing must not repeatedly scale the same orb.
- Loot-table modifications should use data-driven functions where possible.

---

## 5. Compatibility and World Requirements

The datapack targets Minecraft Java Edition 26.3.

The implementation agent must verify the actual target version's:

- Datapack format version
- Registry names
- Function directory conventions
- Item component syntax
- Loot-table function syntax
- World-generation registry structure
- Structure placement configuration
- Recipe cooking-time support

Do not copy outdated examples without verification.

### Existing worlds

Existing worlds do not need to be supported retroactively.

World-generation changes are expected to affect newly generated chunks only.

New worlds are the recommended environment for testing and use.

---

## 6. Acceptance Tests

The implementation is not complete until the following tests pass.

### Equipment

- [ ] Newly crafted tools do not lose durability.
- [ ] Existing inventory tools become unbreakable.
- [ ] Armor does not lose durability.
- [ ] Elytra does not lose durability.
- [ ] Bows and crossbows do not lose durability.
- [ ] Fishing rods and other utility items do not lose durability.
- [ ] Enchantments and item metadata remain intact.
- [ ] Items obtained from loot and trading are covered.
- [ ] No repeated component duplication or corruption occurs.

### Growth

- [ ] Wheat grows approximately 3x faster.
- [ ] Carrots, potatoes, and beetroot grow approximately 3x faster.
- [ ] Nether wart grows approximately 3x faster.
- [ ] Sugar cane, cactus, bamboo, and kelp are covered.
- [ ] Saplings and other applicable plants are covered.
- [ ] Other applicable vanilla growable plants are audited.
- [ ] Growth conditions are preserved.
- [ ] No plants exceed their valid growth stages.
- [ ] Global randomTickSpeed is never modified.
- [ ] Fire spread and leaf decay retain vanilla behavior.
- [ ] Performance remains acceptable with multiple players.

### Experience

- [ ] XP from mining is multiplied by 2.5 on average.
- [ ] XP from mob kills is multiplied by 2.5 on average.
- [ ] XP from smelting is multiplied by 2.5 on average.
- [ ] Other vanilla XP orb sources are covered.
- [ ] No orb is processed more than once.
- [ ] Orb merging does not produce incorrect multipliers.
- [ ] Fractional values are handled correctly.

### Ore drops

- [ ] All Overworld ores yield 2.5x drops on average.
- [ ] Deepslate variants are covered.
- [ ] Nether Quartz Ore is covered.
- [ ] Nether Gold Ore is covered.
- [ ] Ancient Debris is covered.
- [ ] Fortune naturally benefits from the increased quantities.
- [ ] No separate Fortune buff is applied.
- [ ] Silk Touch behavior remains unchanged.
- [ ] Ore generation remains vanilla.

### Mob drops

- [ ] All vanilla mob loot tables are audited.
- [ ] Common item drops are doubled.
- [ ] Rare item drops retain their original probabilities.
- [ ] Looting continues to work.
- [ ] XP remains independently multiplied by 2.5.
- [ ] Non-mob block drops remain unchanged.

### Smelting

- [ ] Furnace cooking duration is reduced to 2/3 of vanilla.
- [ ] Blast Furnace cooking duration is reduced to 2/3 of vanilla.
- [ ] Smoker cooking duration is reduced to 2/3 of vanilla.
- [ ] Fuel duration is reduced proportionally.
- [ ] Coal still smelts 8 items.
- [ ] Other fuels preserve their vanilla items-per-fuel ratios.
- [ ] Container remainders remain functional.

### End Cities

- [ ] End City frequency is approximately 3x vanilla.
- [ ] End Ships naturally occur with generated End Cities.
- [ ] End City internal generation remains intact.
- [ ] Other structure frequencies remain vanilla.
- [ ] Other biome and terrain generation remains vanilla.

### General

- [ ] Datapack loads without errors.
- [ ] Datapack reloads without errors.
- [ ] No global random tick speed modifications exist.
- [ ] No unintended ordinary block-drop duplication exists.
- [ ] No unrelated vanilla mechanics are modified.
- [ ] Performance is acceptable.

---

## 7. Implementation Deliverables

The implementation agent must produce:

1. A complete, installable datapack.
2. A human-readable README.md.
3. This technical SPEC.md, updated only if implementation details require clarification or an approved change.
4. A testing report documenting acceptance-test results.
5. A list of any incomplete requirements or technical limitations.

The datapack must be ready to place into a Minecraft world's `datapacks` directory.

### Scope Control

Do not add features based on personal preference or assumptions.

If an implementation requirement is technically infeasible, report the specific blocker and propose alternatives for approval.

Do not silently substitute a different mechanic.

The project's success is defined by accurately implementing the requirements in this document, not by adding more features.

---

## 8. Final Design Summary

| Feature | Target |
|---|---:|
| All damageable items | Unbreakable |
| All applicable plant growth | 3x |
| All XP orb values | 2.5x |
| All ore block drops | 2.5x |
| All vanilla mob item drops | 2x |
| Furnace cooking speed | 1.5x |
| Blast Furnace cooking speed | 1.5x |
| Smoker cooking speed | 1.5x |
| Fuel burn duration | 1/1.5x |
| End City frequency | 3x |
| Everything else | Vanilla |

**The datapack should make building easier, not fundamentally change what Minecraft is.**
