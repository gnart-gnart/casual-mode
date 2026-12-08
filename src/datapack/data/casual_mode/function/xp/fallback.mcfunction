# Runs as an orb whose Value is not a vanilla tier (for example from /summon).
# New value = floor(5v / 2), plus 1 with probability 1/2 when 5v is odd, capped at 32767.
scoreboard players operation #t casual_mode.tmp = #v casual_mode.tmp
scoreboard players set #c5 casual_mode.tmp 5
scoreboard players set #c2 casual_mode.tmp 2
scoreboard players set #cap casual_mode.tmp 32767
scoreboard players operation #t casual_mode.tmp *= #c5 casual_mode.tmp
scoreboard players operation #m casual_mode.tmp = #t casual_mode.tmp
scoreboard players operation #m casual_mode.tmp %= #c2 casual_mode.tmp
scoreboard players operation #t casual_mode.tmp /= #c2 casual_mode.tmp
execute if score #m casual_mode.tmp matches 1 store result score #r casual_mode.tmp run random value 0..1
execute if score #m casual_mode.tmp matches 1 if score #r casual_mode.tmp matches 1 run scoreboard players add #t casual_mode.tmp 1
scoreboard players operation #t casual_mode.tmp < #cap casual_mode.tmp
execute store result entity @s Value short 1 run scoreboard players get #t casual_mode.tmp
