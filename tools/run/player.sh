#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|update|battle|soak>: what a new player does with the kit, in a hidden window and silent.
# Heavy: tools/heavy_lock.sh crashbash-player ...; soak measures speed and sound: start it through the shared alone.sh.
#  setup   unzip, open the program, click Generate & rebuild (at SETUP_CLICK="x,y"; "none" = only a picture of the window), wait until the built game opens by itself; then battle (NO_BATTLE=1: without it, for update too)
#  update  <new folder> holds an older kit, built: the new kit goes over it, as a player may do. The program must ask for the build and give the new version; cards,
#          settings, mods and HD pack must stay as they were; the second start must go straight to the game. Then battle. The message moves the button: SETUP_CLICK=none first
#  battle  open the built program, press PLAY, then the route: French, main menu, four players, Crate Crush to the golden cup
#  soak    the same way in, then 30 minutes (SOAK_MIN) of battles at normal speed, on the silent test device
# The new folder goes under remote/, which git and shared/remote.sh leave alone. KIT_PATH: the PATH of a computer whose build tools a login shell does not see.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/player"; mkdir -p "$L"; CUE="$W/$(ls ISO/*.cue | head -1)"; B="$K/build-release"; : "${SETUP_CLICK:=374,783}"; [ "$SETUP_CLICK" = none ] && SETUP_CLICK=""
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0
command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ >/dev/null 2>&1 & }     # with a sleeping screen the launcher draws nothing and gets no click
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
port() { lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1; }
game() { # <name> <route>...: PLAY in the window, the route, then stop the game
  local n="$1"; shift; for _ in $(seq 360); do port || break; sleep 5; done; port && { echo "port 4373 is in use"; exit 1; }
  ( cd "$B" && PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1 LNG_SCRIPT="wait:60;shot:$L/$n.png;play" exec ./Crash_Bash --debug-port 4373 --disc "$CUE" ) > "$L/$n.log" 2>&1 & R=$!
  for _ in $(seq 120); do port && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  uptime; "$PY" tools/run/route.py "$@"; local c=$?; uptime; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; echo "$n: exit $c"; [ $c = 0 ] || { grep -v 'overflow dropped' "$L/$n.log" | tail -5 | cut -c1-300; exit 1; }
}
build_it() { # in the kit's folder: the program, the click, the build, until the built game opens; T = when it began
  S="wait:120;shot:$L/setup1.png"; [ -n "$SETUP_CLICK" ] && S="$S;click:$SETUP_CLICK;wait:600;shot:$L/setup2.png;wait:54000" || S="$S;quit"
  env -i KIT_PATH="$KIT_PATH" PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_FORCE_USABLE_BOUNDS=1920x1080 LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" zsh -lc 'export PATH="${KIT_PATH:-$PATH}"; echo "python3: $(python3 --version)"; exec ./Crash_Bash --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ -z "$SETUP_CLICK" ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  for i in $(seq 240); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break; [ $i = 36 ] && [ ! -d build-release ] && { echo "nothing is being built after 3 minutes: see $L/setup2.png"; break; }; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" && echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
}
kept() { # the mods: which are on, not the order of the lines, which the launcher writes anew
  ( cd "$K" && for f in saves/card1.mcd saves/card2.mcd build-release/settings.toml; do [ -e $f ] && shasum $f || echo "- $f"; done
  "$PY" -c 'import json, sys, tomllib; print("mods:", json.dumps({k: sorted(v, key=str) if isinstance(v, list) else v for k, v in tomllib.load(open(sys.argv[1], "rb")).items()}, sort_keys=True))' build-release/mods/state.toml; find build-release/mods/texture-packs -type f 2>/dev/null | sort | xargs shasum | shasum ); }
# the built program: size of its code and sum of its names. The version file can say a new number over an old program (ninja goes by dates)
program() { echo "program: code $(size -m "$K/build-release/Crash_Bash" | awk '/Section __text:/ {print $3; exit}') bytes, names $(nm -j "$K/build-release/Crash_Bash" | sort | shasum | cut -c1-16)"; }
case "$3" in
setup) [ -e "$K" ] && { echo "$K exists"; exit 2; }; mkdir -p "$K" && unzip -q "$Z" -d "$K" || exit 1; Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"; mkdir -p "$K"; K="$(cd "$K" && pwd)"; echo "zip $(shasum -a 256 "$Z" | cut -c1-16)"; cd "$K" || exit 1; echo "VERSION $(cat VERSION)"; T=$(date +%s)
  build_it
  head -1 "$L/setup.log"; ls -la build-release/Crash_Bash; program; du -sh .
  kill $R; wait $R 2>/dev/null; R=""; pkill -f "$K/build-release/"; cd "$W"; [ -n "${NO_BATTLE:-}" ] && { echo "SETUP OK"; exit 0; }; exec "$W/tools/run/player.sh" "$Z" "$K" battle;;
update) [ -d "$B" ] || { echo "$K holds no built game"; exit 2; }; K="$(cd "$K" && pwd)"; O="$(cat "$K/build-release/psx_game_version.txt")"; echo "the folder holds $O"
  kept > "$L/before.txt"; P0="$(program)"; echo "before: $P0"; unzip -qo "$Z" -d "$K" || exit 1; cd "$K" || exit 1; V="$(cat VERSION)"; echo "the new kit is $V"; T=$(date +%s); build_it; grep "codegen_setup:" "$L/setup.log" || { echo "FAILED: the program did not ask for the update"; exit 1; }
  kill $R; wait $R 2>/dev/null; R=""; pkill -f "$K/build-release/"; sleep 2; [ "$(cat build-release/psx_game_version.txt)" = "$V" ] || { echo "FAILED: the built game is $(cat build-release/psx_game_version.txt)"; exit 1; }
  P1="$(program)"; echo "after: $P1"; [ "$P0" != "$P1" ] || { echo "FAILED: the old program is still there"; exit 1; }
  kept > "$L/after.txt"; cat "$L/after.txt"; diff "$L/before.txt" "$L/after.txt" || { echo "FAILED: the player's files changed"; exit 1; }
  env -u LNG_SCRIPT LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:120;shot:$L/second.png;quit" ./Crash_Bash --disc "$CUE" > "$L/second.log" 2>&1
  grep -q "game config .*build-release" "$L/second.log" && ! grep "codegen_setup:" "$L/second.log" || { echo "FAILED: the second start did not go to the game"; exit 1; }; echo "UPDATE OK: $O to $V"; cd "$W"; [ -n "${NO_BATTLE:-}" ] && exit 0; exec "$W/tools/run/player.sh" "$Z" "$K" battle;;
battle) game battle battle 1200; find "$K" -name "card1.mcd" -exec ls -la {} \;;;
soak) code() { echo "compiled code in the cache $1: $(find "$K/build-release/cache" -type f \( -name "*.dylib" -o -name "*.so" \) | wc -l | tr -d ' ') files"; }
  code "before (right after the setup = a first play)"; game soak soak $(( ${SOAK_MIN:-30} * 60 )); r=$?; code after; exit $r;;
*) sed -n 2,9p "$0"; exit 2;;
esac
