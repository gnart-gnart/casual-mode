# Runs as a player whenever their inventory changes (SPEC 3.1).
# Revoke first so the advancement can trigger again.
advancement revoke @s only casual_mode:inventory_changed
function casual_mode:equipment/unbreakable_pass
function casual_mode:equipment/tool_speed_pass
