# Runs every tick. Only unprocessed experience orbs are touched (SPEC 3.3).
execute as @e[type=minecraft:experience_orb,tag=!casual_mode.xp_done] run function casual_mode:xp/process
