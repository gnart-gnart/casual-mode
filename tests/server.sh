#!/usr/bin/env bash
# Start (or stop) a throw-away Minecraft 26.3 test server in build/server.
#
#   tests/server.sh start [seed] [--vanilla]   # --vanilla: run without the Casual Mode pack
#   tests/server.sh sync                       # copy src/datapack into the world; then /reload
#   tests/server.sh stop
#   tests/server.sh reset                      # delete the test world
#
# Needs build/server.jar (see tools/generate.py --server-jar). RCON listens on
# 127.0.0.1:25575 with password "casualtest" (used by tests/rcon.py).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIR="$ROOT/build/server"
JAR="$ROOT/build/server.jar"

write_properties() {
  printf '%s\n' \
    "online-mode=false" \
    "enable-rcon=true" \
    "rcon.port=25575" \
    "rcon.password=casualtest" \
    "level-seed=$1" \
    "level-name=world" \
    "view-distance=8" \
    "simulation-distance=8" \
    "spawn-protection=0" \
    "gamemode=creative" \
    "difficulty=normal" \
    "allow-flight=true" \
    "max-tick-time=-1" \
    "sync-chunk-writes=false" \
    "pause-when-empty-seconds=-1" \
    "enable-command-block=true" > "$DIR/server.properties"
}

case "${1:-}" in
  start)
    seed="${2:-casualmode}"
    mode="${3:-}"
    mkdir -p "$DIR/world/datapacks"
    echo "eula=true" > "$DIR/eula.txt"
    write_properties "$seed"
    rm -rf "$DIR/world/datapacks/casual_mode"
    if [ "$mode" != "--vanilla" ]; then
      cp -r "$ROOT/src/datapack" "$DIR/world/datapacks/casual_mode"
    fi
    cd "$DIR"
    nohup java -Xmx3G -jar "$JAR" nogui > "$DIR/server.log" 2>&1 &
    echo $! > "$DIR/server.pid"
    for _ in $(seq 1 240); do
      if grep -q 'RCON running' "$DIR/server.log" 2>/dev/null; then echo "server ready"; exit 0; fi
      sleep 1
    done
    echo "server did not start; see $DIR/server.log" >&2
    exit 1
    ;;
  sync)
    # Copy the current source pack into the running world (then run /reload).
    rm -rf "$DIR/world/datapacks/casual_mode"
    cp -r "$ROOT/src/datapack" "$DIR/world/datapacks/casual_mode"
    echo "pack copied"
    ;;
  stop)
    if [ -f "$DIR/server.pid" ]; then
      python3 "$ROOT/tests/rcon.py" stop >/dev/null 2>&1 || true
      for _ in $(seq 1 90); do
        kill -0 "$(cat "$DIR/server.pid")" 2>/dev/null || break
        sleep 1
      done
      rm -f "$DIR/server.pid"
    fi
    echo "server stopped"
    ;;
  reset)
    rm -rf "$DIR/world"
    echo "world deleted"
    ;;
  *)
    echo "usage: $0 start [seed] [--vanilla] | sync | stop | reset" >&2
    exit 2
    ;;
esac
