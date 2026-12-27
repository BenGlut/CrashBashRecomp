#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4373 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh crashbash-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; CARDS="${GAME_CARDS:-saves-test}"
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER="${GAME_AUDIO:-dummy}" SDL_AUDIODRIVER="${GAME_AUDIO:-dummy}" PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off
[ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0      # IR=4x: four times the console's resolution, for films and pictures
# GAME_HD=<pack folder>: with the option "HD Textures (from your disc)" on, as the launcher sets it, and this pack. GAME_WIDE=1: with the 16:9 option.
# The option file is put back at the end. GAME_CARDS=<folder>: other memory cards than saves-test.
listening() { lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1; }
for _ in $(seq 360); do listening || break; sleep 5; done            # a run in another folder: wait for it, half an hour at most
listening && { echo "port 4373 is in use"; exit 1; }
rm -rf logs/shots logs/walk; mkdir -p logs/shots "$CARDS"           # only now: another run may still have written there
MODS="$DIR/mods"; PACK="$MODS/texture-packs/SCES-02834-dualpass"
option() { printf '\n[[package]]\nid = "crash-bash.%s"\n\n[[feature]]\npackage_id = "crash-bash.%s"\nid = "%s"\nenabled = true\n' $1 $1 $1 >> "$MODS/state.toml"; }
options_off() { [ -n "${GAME_HD:-}${GAME_WIDE:-}" ] || return 0; [ -z "${GAME_HD:-}" ] || rm -f "$PACK"; mv -f "$MODS/state.toml.before" "$MODS/state.toml"; }
if [ -n "${GAME_HD:-}${GAME_WIDE:-}" ]; then
  if [ -n "${GAME_HD:-}" ]; then GAME_HD="$(cd "$GAME_HD" && pwd)"; [ -f "$GAME_HD/Hashes.ini" ] && [ ! -e "$PACK" ] || { echo "no pack in $GAME_HD, or one is there already"; exit 1; }; fi
  mkdir -p "$MODS/texture-packs"; [ -f "$MODS/state.toml" ] || echo 'format_version = 2' > "$MODS/state.toml"; cp "$MODS/state.toml" "$MODS/state.toml.before"
  [ -z "${GAME_HD:-}" ] || { ln -s "$GAME_HD" "$PACK"; option hd-textures; }; [ -z "${GAME_WIDE:-}" ] || option widescreen
fi
CUE="$(ls ISO/*.cue | head -1)"; G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }; options_off' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./Crash_Bash --no-launcher "$1" --game game.toml --disc "$W/$CUE" --memcard-dir "$W/$CARDS" --debug-port 4373 ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
tail -20 logs/game.log; exit $RC
