#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4373 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh crashbash-first tools/run/run.sh build-release tools/run/first_run.py
cd "$(dirname "$0")/../.."; W="$PWD"; DIR="$1"; SCRIPT="$2"; shift 2; mkdir -p logs/shots saves-test
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION=native PSX_SUPERSAMPLE=1.0 PSX_AA_MODE=off
if lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1; then echo "port 4373 is in use"; exit 1; fi
cd "$DIR" || exit 1
./Crash_Bash --no-launcher --hidden-window --game game.toml --disc "$W/$(cd "$W"; ls ISO/*.cue | head -1)" --memcard-dir "$W/saves-test" --debug-port 4373 > "$W/logs/game.log" 2>&1 &
G=$!; trap 'kill $G 2>/dev/null; wait $G 2>/dev/null' EXIT
cd "$W"; python3 "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
