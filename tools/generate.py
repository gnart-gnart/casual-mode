#!/usr/bin/env python3
"""Generate the data-derived files of the Casual Mode datapack.

Reads the vanilla 26.3 data (produced by Mojang's data generator) and writes
transformed copies into src/datapack/. Python 3.10+, standard library only.

Usage:
    python3 tools/generate.py --server-jar /path/to/server.jar
    python3 tools/generate.py --vanilla-dir build/vanilla     # reuse existing output

Output is deterministic: JSON is written with sorted keys, 2-space indent and a
trailing newline, so running the script twice yields byte-identical files.
See SPEC.md for the rules implemented here.
"""

from __future__ import annotations

import argparse
import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "src" / "datapack"
BUILD = ROOT / "build"

NAMESPACE = "casual_mode"

# --- Feature constants (SPEC.md section 3) -----------------------------------

ORE_MULTIPLIER = 3
MOB_MULTIPLIER = 2
RANDOM_TICK_SPEED = 9  # used by the hand-written load function; listed for reference

ORE_TABLES = [
    "coal_ore", "deepslate_coal_ore",
    "iron_ore", "deepslate_iron_ore",
    "copper_ore", "deepslate_copper_ore",
    "gold_ore", "deepslate_gold_ore",
    "redstone_ore", "deepslate_redstone_ore",
    "lapis_ore", "deepslate_lapis_ore",
    "diamond_ore", "deepslate_diamond_ore",
    "emerald_ore", "deepslate_emerald_ore",
    "nether_gold_ore", "nether_quartz_ore",
    "ancient_debris",
]

TOOL_SPEED_MULTIPLIER = 1.5
TOOL_MARKER = "casual_mode_fast_tool"  # custom_data flag: item already sped up
UNLIMITED_SPEED = 1e30  # rule speeds above this (swords on bamboo etc.) are left alone

SILK_TOUCH_CONDITION = "minecraft:tool/can_silk_touch"

# Smelting: furnaces run at 1.5x. Smokers and blast furnaces ("fast cooking")
# are 2x vanilla furnaces in 26.3, so they run at 3.0x here.
NORMAL_SPEED = 1.5
FAST_SPEED = 3.0

# Vanilla XP orb values (ExperienceOrb.getExperienceValue) and our replacements.
# (value, [(outcome, weight), ...]) -- weights are out of 4 for the three smallest
# tiers (so that no outcome equals a vanilla tier) and out of 2 for the rest.
XP_TIERS = [
    (1, [(2, 3), (4, 1)]),
    (3, [(8, 3), (6, 1)]),
    (7, [(18, 3), (16, 1)]),
    (17, [(42, 1), (43, 1)]),
    (37, [(92, 1), (93, 1)]),
    (73, [(182, 1), (183, 1)]),
    (149, [(372, 1), (373, 1)]),
    (307, [(767, 1), (768, 1)]),
    (617, [(1542, 1), (1543, 1)]),
    (1237, [(3092, 1), (3093, 1)]),
    (2477, [(6192, 1), (6193, 1)]),
]

EQUIPMENT_SLOTS = (
    [f"hotbar.{i}" for i in range(9)]
    + [f"container.{i}" for i in range(27)]
    + ["armor.head", "armor.chest", "armor.legs", "armor.feet", "weapon.offhand"]
)


class GenerationError(Exception):
    """Raised when vanilla data does not have the shape the rules expect."""


# --- helpers -----------------------------------------------------------------

def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def as_list(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def clean_generated(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)


def scale_number(value, factor):
    """Scale an int or float, keeping the type."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise GenerationError(f"cannot scale non-number {value!r}")
    return value * factor


def scale_provider(provider, factor):
    """Scale a number provider so that its average is multiplied by `factor`."""
    if isinstance(provider, (int, float)) and not isinstance(provider, bool):
        return scale_number(provider, factor)
    if not isinstance(provider, dict):
        raise GenerationError(f"unsupported number provider {provider!r}")
    kind = provider.get("type")
    out = dict(provider)
    if kind == "minecraft:uniform":
        out["min"] = scale_number(provider["min"], factor)
        out["max"] = scale_number(provider["max"], factor)
    elif kind == "minecraft:constant":
        out["value"] = scale_number(provider["value"], factor)
    elif kind == "minecraft:binomial":
        out["n"] = scale_number(provider["n"], factor)
    else:
        raise GenerationError(f"unsupported number provider type {kind!r}")
    return out


# --- vanilla data --------------------------------------------------------------

def ensure_vanilla(server_jar: Path | None, vanilla_dir: Path, force: bool) -> Path:
    data = vanilla_dir / "data" / "minecraft"
    if data.is_dir() and not force:
        return vanilla_dir
    if server_jar is None:
        raise GenerationError(
            "no vanilla data found; pass --server-jar <path> (Mojang 26.3 server.jar)"
        )
    if vanilla_dir.exists():
        shutil.rmtree(vanilla_dir)
    vanilla_dir.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "java", "-DbundlerMainClass=net.minecraft.data.Main", "-jar", str(server_jar),
        "--server", "--reports", "--output", str(vanilla_dir),
    ]
    print("running data generator:", " ".join(cmd))
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, cwd=BUILD.parent)
    return vanilla_dir


# --- ore drops (SPEC 3.4) --------------------------------------------------------

def generate_ores(vanilla: Path, audit: list[str]) -> None:
    out_dir = PACK / "data" / "minecraft" / "loot_table" / "blocks"
    clean_generated(out_dir)
    audit.append("== ore loot tables (x%d base count) ==" % ORE_MULTIPLIER)
    for name in ORE_TABLES:
        table = load_json(vanilla / "data" / "minecraft" / "loot_table" / "blocks" / f"{name}.json")
        if name == "ancient_debris":
            new = transform_ancient_debris(table)
            audit.append(f"{name}: added Silk Touch branch (1 block), normal drop count 1 -> 3")
        else:
            new, note = transform_ore(table, name)
            audit.append(f"{name}: {note}")
        write_json(out_dir / f"{name}.json", new)


def transform_ore(table: dict, name: str):
    new = copy.deepcopy(table)
    try:
        entry = new["pools"][0]["entries"][0]
        if len(new["pools"]) != 1 or len(new["pools"][0]["entries"]) != 1:
            raise KeyError("unexpected pool layout")
        if entry["type"] != "minecraft:alternatives" or len(entry["children"]) != 2:
            raise KeyError("expected alternatives with 2 children")
        silk, drop = entry["children"]
        if silk.get("condition") != SILK_TOUCH_CONDITION:
            raise KeyError("first child is not the Silk Touch branch")
        if drop["type"] != "minecraft:item" or "condition" in drop:
            raise KeyError("second child is not an unconditional item")
    except (KeyError, IndexError) as exc:
        raise GenerationError(f"ore table {name} has an unexpected structure ({exc}); see SPEC V8")
    modifiers = as_list(drop.get("modifier"))
    for fn in modifiers:
        if fn["type"] == "minecraft:set_count":
            if fn.get("add"):
                raise GenerationError(f"{name}: set_count with add is not supported")
            old = copy.deepcopy(fn["count"])
            fn["count"] = scale_provider(fn["count"], ORE_MULTIPLIER)
            note = f"set_count {json.dumps(old, sort_keys=True)} -> {json.dumps(fn['count'], sort_keys=True)}"
            break
    else:
        modifiers.insert(0, {"type": "minecraft:set_count", "count": ORE_MULTIPLIER})
        note = f"inserted set_count {ORE_MULTIPLIER}"
    drop["modifier"] = modifiers
    return new, note


def transform_ancient_debris(table: dict) -> dict:
    new = copy.deepcopy(table)
    pool = new["pools"][0]
    if len(new["pools"]) != 1 or len(pool["entries"]) != 1:
        raise GenerationError("ancient_debris has an unexpected structure; see SPEC V8")
    vanilla_entry = pool["entries"][0]
    if vanilla_entry["type"] != "minecraft:item" or vanilla_entry["name"] != "minecraft:ancient_debris":
        raise GenerationError("ancient_debris entry is not the plain item; see SPEC V8")
    if "modifier" in vanilla_entry or "condition" in vanilla_entry:
        raise GenerationError("ancient_debris entry has functions or conditions; see SPEC V8")
    pool["entries"] = [{
        "type": "minecraft:alternatives",
        "children": [
            {
                "type": "minecraft:item",
                "condition": SILK_TOUCH_CONDITION,
                "name": "minecraft:ancient_debris",
            },
            {
                "type": "minecraft:item",
                "modifier": [{"type": "minecraft:set_count", "count": ORE_MULTIPLIER}],
                "name": "minecraft:ancient_debris",
            },
        ],
    }]
    return new


# --- mob drops (SPEC 3.5) --------------------------------------------------------

ITEM_ENTRY_TYPES = {"minecraft:item", "minecraft:tag"}
COMPOSITE_ENTRY_TYPES = {"minecraft:alternatives", "minecraft:group", "minecraft:sequence"}
IGNORED_ENTRY_TYPES = {"minecraft:empty", "minecraft:dynamic"}


class MobTransform:
    """Applies the SPEC 3.5 doubling rules to one loot table."""

    def __init__(self, name: str, audit: list[str]):
        self.name = name
        self.audit = audit
        self.changed = False
        self.scaled: set[int] = set()  # id() of function objects already scaled

    def note(self, text: str) -> None:
        self.changed = True
        self.audit.append(f"  {self.name}: {text}")

    def run(self, table: dict) -> dict:
        new = copy.deepcopy(table)
        table_mods = as_list(new.get("modifier"))
        for pool in new.get("pools", []):
            self.transform_pool(pool, table_mods)
        return new

    def transform_pool(self, pool: dict, table_mods: list) -> None:
        pool_mods = as_list(pool.get("modifier"))
        outside_refs = []
        item_entries = []
        self.collect(pool["entries"], [], outside_refs, item_entries)
        if outside_refs:
            if item_entries:
                raise GenerationError(
                    f"{self.name}: pool mixes item entries with a reference outside entities/; "
                    "needs a manual decision (SPEC 3.5 rule 5)"
                )
            pool["rolls"] = scale_provider(pool["rolls"], MOB_MULTIPLIER)
            self.note(f"rolls doubled for reference(s) outside entities/: {', '.join(outside_refs)}")
            return
        for entry, ancestors in item_entries:
            self.transform_entry(entry, ancestors, pool_mods, table_mods)

    def collect(self, entries, ancestors, outside_refs, item_entries) -> None:
        for entry in entries:
            kind = entry["type"]
            if kind in ITEM_ENTRY_TYPES:
                item_entries.append((entry, list(ancestors)))
            elif kind in COMPOSITE_ENTRY_TYPES:
                self.collect(entry.get("children", []), ancestors + [entry], outside_refs, item_entries)
            elif kind == "minecraft:loot_table":
                value = entry.get("value")
                if not isinstance(value, str):
                    raise GenerationError(f"{self.name}: inline loot_table entry is not supported")
                if not value.startswith("minecraft:entities/"):
                    outside_refs.append(value)
            elif kind in IGNORED_ENTRY_TYPES:
                continue
            else:
                raise GenerationError(f"{self.name}: unsupported entry type {kind}")

    def transform_entry(self, entry: dict, ancestors: list, pool_mods: list, table_mods: list) -> None:
        # Execution order: entry, parents (innermost first), pool, table.
        chain = [as_list(entry.get("modifier"))]
        for parent in reversed(ancestors):
            chain.append(as_list(parent.get("modifier")))
        chain.append(pool_mods)
        chain.append(table_mods)
        ordered = [fn for level in chain for fn in level]

        last_set_count = None
        for fn in ordered:
            if fn["type"] == "minecraft:set_count":
                if fn.get("add"):
                    raise GenerationError(f"{self.name}: set_count with add is not supported")
                last_set_count = fn
        item_label = entry.get("name") or entry.get("items") or entry["type"]
        if last_set_count is not None:
            if id(last_set_count) not in self.scaled:
                old = json.dumps(last_set_count["count"], sort_keys=True)
                last_set_count["count"] = scale_provider(last_set_count["count"], MOB_MULTIPLIER)
                self.scaled.add(id(last_set_count))
                self.note(f"{item_label}: set_count {old} -> {json.dumps(last_set_count['count'], sort_keys=True)}")
        else:
            modifiers = as_list(entry.get("modifier"))
            modifiers.insert(0, {"type": "minecraft:set_count", "count": MOB_MULTIPLIER})
            entry["modifier"] = modifiers
            self.note(f"{item_label}: inserted set_count {MOB_MULTIPLIER}")

        for fn in as_list(entry.get("modifier")):
            if fn["type"] == "minecraft:enchanted_count_increase" and id(fn) not in self.scaled:
                old = json.dumps(fn["count"], sort_keys=True)
                fn["count"] = scale_provider(fn["count"], MOB_MULTIPLIER)
                if "limit" in fn:
                    fn["limit"] = scale_number(fn["limit"], MOB_MULTIPLIER)
                self.scaled.add(id(fn))
                self.note(f"{item_label}: enchanted_count_increase {old} -> {json.dumps(fn['count'], sort_keys=True)}"
                          + (f", limit {fn['limit']}" if "limit" in fn else ""))


def generate_mobs(vanilla: Path, audit: list[str]) -> None:
    src_dir = vanilla / "data" / "minecraft" / "loot_table" / "entities"
    out_dir = PACK / "data" / "minecraft" / "loot_table" / "entities"
    clean_generated(out_dir)
    audit.append("== mob loot tables (x%d item quantity) ==" % MOB_MULTIPLIER)
    files = sorted(src_dir.rglob("*.json"))
    changed = 0
    for path in files:
        rel = path.relative_to(src_dir)
        name = rel.with_suffix("").as_posix()
        table = load_json(path)
        transform = MobTransform(name, audit)
        # Audit lines for a table are appended as they are produced; rewind if unchanged.
        mark = len(audit)
        new = transform.run(table)
        if transform.changed:
            changed += 1
            write_json(out_dir / rel, new)
        else:
            del audit[mark:]
            audit.append(f"  {name}: unchanged (no item entries)")
    audit.append(f"tables scanned: {len(files)}, tables overridden: {changed}")


# --- smelting (SPEC 3.6) ---------------------------------------------------------

EXPECTED_FACTOR_RIGHT = {
    "type": "minecraft:conditional",
    "condition": "minecraft:block/fast_cooking",
    "on_false": "minecraft:cooking/normal_burn_time_reduction_factor",
    "on_true": "minecraft:cooking/fast_burn_time_reduction_factor",
}


def ceil_div(numerator: int, denominator: int) -> int:
    return -(-numerator // denominator)


def generate_smelting(vanilla: Path, audit: list[str]) -> None:
    src_int = vanilla / "data" / "minecraft" / "context_int_provider" / "cooking"
    out_int = PACK / "data" / "minecraft" / "context_int_provider" / "cooking"
    out_float = PACK / "data" / "minecraft" / "context_float_provider" / "cooking"
    clean_generated(out_int)
    clean_generated(out_float)
    audit.append("== smelting (furnace x%s, smoker/blast furnace x%s) ==" % (NORMAL_SPEED, FAST_SPEED))

    # Sanity-check the vanilla values we are replacing.
    src_float = vanilla / "data" / "minecraft" / "context_float_provider" / "cooking"
    expect = {
        src_float / "normal_speed_multiplier.json": 1.0,
        src_float / "fast_speed_multiplier.json": 2.0,
        src_int / "normal_burn_time_reduction_factor.json": 1,
        src_int / "fast_burn_time_reduction_factor.json": 2,
    }
    for path, value in expect.items():
        if load_json(path) != value:
            raise GenerationError(f"{path.name} is not the expected vanilla value {value}; see SPEC V4")

    write_json(out_float / "normal_speed_multiplier.json", NORMAL_SPEED)
    write_json(out_float / "fast_speed_multiplier.json", FAST_SPEED)
    audit.append(f"normal_speed_multiplier: 1.0 -> {NORMAL_SPEED}")
    audit.append(f"fast_speed_multiplier: 2.0 -> {FAST_SPEED}")

    count = 0
    for path in sorted(src_int.glob("time_*.json")):
        data = load_json(path)
        if (
            not isinstance(data, dict)
            or data.get("type") != "minecraft:div"
            or not isinstance(data.get("left"), int)
            or data.get("right") != EXPECTED_FACTOR_RIGHT
        ):
            raise GenerationError(f"{path.name} does not have the expected fuel time shape; see SPEC V4")
        vanilla_time = data["left"]
        normal = ceil_div(vanilla_time * 2, 3)  # vanilla / 1.5, rounded up
        fast = ceil_div(vanilla_time, 3)        # vanilla / 3.0, rounded up
        new = {
            "type": "minecraft:conditional",
            "condition": "minecraft:block/fast_cooking",
            "on_false": normal,
            "on_true": fast,
        }
        write_json(out_int / path.name, new)
        audit.append(f"{path.stem}: vanilla {vanilla_time} -> furnace {normal}, smoker/blast furnace {fast}")
        count += 1
    audit.append(f"fuel time providers overridden: {count}")


# --- End Cities (SPEC 3.7) -------------------------------------------------------

END_CITY_SPACING = 11
END_CITY_SEPARATION = 10
END_CITY_FREQUENCY = 0.9
END_CITY_REDUCTION = "legacy_type_2"


def generate_end_cities(vanilla: Path, audit: list[str]) -> None:
    src = vanilla / "data" / "minecraft" / "worldgen" / "structure_set" / "end_cities.json"
    out = PACK / "data" / "minecraft" / "worldgen" / "structure_set" / "end_cities.json"
    data = load_json(src)
    placement = data["placement"]
    expected = {"type": "minecraft:random_spread", "salt": 10387313, "separation": 11,
                "spacing": 20, "spread_type": "triangular"}
    if placement != expected:
        raise GenerationError(f"vanilla end_cities placement changed: {placement}; see SPEC V7")
    placement["spacing"] = END_CITY_SPACING
    placement["separation"] = END_CITY_SEPARATION
    placement["frequency"] = END_CITY_FREQUENCY
    placement["frequency_reduction_method"] = END_CITY_REDUCTION
    write_json(out, data)
    audit.append("== end cities ==")
    audit.append(f"spacing 20 -> {END_CITY_SPACING}, separation 11 -> {END_CITY_SEPARATION}, "
                 f"frequency 1.0 -> {END_CITY_FREQUENCY}, reduction method -> {END_CITY_REDUCTION}")


# --- functions (SPEC 3.1, 3.3) ---------------------------------------------------

def generate_equipment() -> None:
    lines = [
        "# GENERATED by tools/generate.py. Do not edit by hand.",
        "# Makes every damageable item in the player's inventory unbreakable, once.",
        "# Runs as the player. Matches items with max_damage that are not yet unbreakable.",
    ]
    for slot in EQUIPMENT_SLOTS:
        lines.append(
            f"execute if items entity @s {slot} *[minecraft:max_damage,!minecraft:unbreakable] "
            f"run item modify entity @s {slot} {NAMESPACE}:make_unbreakable"
        )
    write_text(PACK / "data" / NAMESPACE / "function" / "equipment" / "unbreakable_pass.mcfunction",
               "\n".join(lines) + "\n")


def generate_tool_speed(vanilla: Path, audit: list[str]) -> None:
    items_dir = vanilla / "reports" / "minecraft" / "components" / "item"
    if not items_dir.is_dir():
        raise GenerationError(f"missing item component reports: {items_dir}")
    audit.append("== tool speed (x%s) ==" % TOOL_SPEED_MULTIPLIER)
    functions = []
    for path in sorted(items_dir.glob("*.json")):
        tool = load_json(path).get("components", {}).get("minecraft:tool")
        if tool is None:
            continue
        tool = copy.deepcopy(tool)
        changed = 0
        for rule in tool.get("rules", []):
            speed = rule.get("speed")
            if speed is not None and speed < UNLIMITED_SPEED:
                rule["speed"] = round(speed * TOOL_SPEED_MULTIPLIER, 4)
                changed += 1
        if not changed:
            continue
        item = f"minecraft:{path.stem}"
        functions.append({
            "type": "minecraft:filtered",
            "item_filter": {"items": item},
            "on_pass": [
                {"type": "minecraft:set_components", "components": {"minecraft:tool": tool}},
                {"type": "minecraft:set_custom_data", "tag": {TOOL_MARKER: True}},
            ],
        })
        audit.append(f"{item}: {changed} rule speed(s) x{TOOL_SPEED_MULTIPLIER}")
    if not functions:
        raise GenerationError("no tool items found in item component reports")
    write_json(PACK / "data" / NAMESPACE / "item_modifier" / "faster_tool.json",
               {"type": "minecraft:sequence", "functions": functions})

    lines = [
        "# GENERATED by tools/generate.py. Do not edit by hand.",
        "# Speeds up every tool in the player's inventory by 1.5x, once.",
        "# Runs as the player. Matches items with a tool component that are not yet marked.",
    ]
    for slot in EQUIPMENT_SLOTS:
        lines.append(
            f"execute if items entity @s {slot} *[minecraft:tool,!minecraft:custom_data={{{TOOL_MARKER}:1b}}] "
            f"run item modify entity @s {slot} {NAMESPACE}:faster_tool"
        )
    write_text(PACK / "data" / NAMESPACE / "function" / "equipment" / "tool_speed_pass.mcfunction",
               "\n".join(lines) + "\n")


def generate_xp() -> None:
    directory = PACK / "data" / NAMESPACE / "function" / "xp"
    for old in directory.glob("tier_*.mcfunction"):
        old.unlink()
    obj = f"{NAMESPACE}.tmp"
    for value, outcomes in XP_TIERS:
        total = sum(weight for _, weight in outcomes)
        if sum(outcome * weight for outcome, weight in outcomes) * 2 != 5 * value * total:
            raise GenerationError(f"XP tier {value}: outcomes do not average 2.5x")
        lines = [
            "# GENERATED by tools/generate.py. Do not edit by hand.",
            f"# Vanilla orb value {value}: replace with the SPEC 3.3 outcome table.",
            f"execute store result score #r {obj} run random value 0..{total - 1}",
        ]
        # Outcomes are assigned to consecutive roll ranges.
        start = 0
        for outcome, weight in outcomes:
            end = start + weight - 1
            rng = f"{start}" if start == end else f"{start}..{end}"
            lines.append(
                f"execute if score #r {obj} matches {rng} run data modify entity @s Value set value {outcome}s"
            )
            start = end + 1
        lines.append(f"scoreboard players set #done {obj} 1")
        write_text(directory / f"tier_{value}.mcfunction", "\n".join(lines) + "\n")

    process = [
        "# GENERATED by tools/generate.py. Do not edit by hand.",
        "# Runs as one unprocessed experience orb. Replaces its Value once (SPEC 3.3).",
        f"tag @s add {NAMESPACE}.xp_done",
        f"scoreboard players set #done {obj} 0",
        f"execute store result score #v {obj} run data get entity @s Value",
    ]
    for value, _ in XP_TIERS:
        process.append(f"execute if score #v {obj} matches {value} run function {NAMESPACE}:xp/tier_{value}")
    process.append(f"execute if score #done {obj} matches 0 run function {NAMESPACE}:xp/fallback")
    write_text(directory / "process.mcfunction", "\n".join(process) + "\n")


# --- main --------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--server-jar", type=Path, help="Mojang 26.3 server.jar (used if vanilla data is missing)")
    parser.add_argument("--vanilla-dir", type=Path, default=BUILD / "vanilla",
                        help="directory holding the data generator output (default: build/vanilla)")
    parser.add_argument("--regenerate", action="store_true", help="rerun the data generator even if output exists")
    args = parser.parse_args()

    try:
        vanilla = ensure_vanilla(args.server_jar, args.vanilla_dir, args.regenerate)
        audit: list[str] = []
        generate_ores(vanilla, audit)
        generate_mobs(vanilla, audit)
        generate_smelting(vanilla, audit)
        generate_end_cities(vanilla, audit)
        generate_equipment()
        generate_tool_speed(vanilla, audit)
        generate_xp()
    except GenerationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    BUILD.mkdir(exist_ok=True)
    (BUILD / "generation_audit.txt").write_text("\n".join(audit) + "\n", encoding="utf-8")
    print("generated; audit written to build/generation_audit.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
