#!/bin/bash
# sbi_notice.sh <built folder> [box|window] [name]...: chooses each part of the game that needs the .sbi file, with a disc that has none. Each time the game must say what is
# missing and close by itself, not stop without a word. For the names: Adventure, Polar, Pogo, Ballistix (no name = all four). A game run: heavy_lock.sh.
# window: what a player sees: the game in a real window, from the launcher's PLAY. Each message box is written down, looked at (logs/box) and its button pressed
#   by tools/run/box_click.m; then the game must have closed by itself with exit code 0. Silent. macOS only.
# box: also opens the message box itself (Ballistix), looks at it for a moment, and stops the game. For a Mac with nobody in front of it.
cd "$(dirname "$0")/../.."; B="$1"; shift; ls ISO/*.sbi >/dev/null 2>&1 && { echo "this disc has an .sbi file: nothing to test"; exit 1; }
BATTLE="2300 DOWN 60 CROSS 700 DOWN 60 CROSS 200 DOWN DOWN DOWN 60 CROSS 300 100 CROSS@1 CROSS@2 CROSS@3 CROSS@4 300"; GO="CROSS 200 CROSS 200 CROSS 900 CROSS 300 CROSS 300"; BAD=0
REAL=0; [ "$1" = window ] && { REAL=1; shift; }
BOX=0; [ "$1" = box ] && { BOX=1; shift; }
window() { # <name> <steps>
  local n="$1" L="$W/logs/box/$1" CUE="$W/$(ls ISO/*.cue | head -1)" P w c; rm -rf "$L"; mkdir -p "$L"
  lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1 && { echo "port 4373 is in use"; return 1; }
  ( cd "$B" && export PSX_VSYNC=0 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="wait:60;shot:$L/launcher.png;play" BOX_DIR="$L"
    DYLD_INSERT_LIBRARIES="$W/work/box_click.dylib" exec ./Crash_Bash --debug-port 4373 --disc "$CUE" ) > "$L/game.log" 2>&1 & P=$!
  for _ in $(seq 120); do lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1 && break; kill -0 $P 2>/dev/null || break; sleep 0.5; done
  "$PY" tools/run/walk.py "$2" > "$L/walk.txt" 2>&1 & w=$!
  for _ in $(seq 300); do kill -0 $P 2>/dev/null || break; sleep 1; done
  kill $w 2>/dev/null; wait $w 2>/dev/null; grep "^BOX\|^crash-bash:\|FAIL-FAST" "$L/game.log" | cut -c1-420
  kill -0 $P 2>/dev/null && { echo "FAILED $n: the game is still open"; tail -3 "$L/walk.txt"; kill $P; wait $P 2>/dev/null; return 1; }
  wait $P; c=$?; [ $c = 0 ] && grep -q "^crash-bash: $n" "$L/game.log" && grep -q "^BOX.*$n.* needs the .sbi" "$L/game.log" && ! grep -q "FAIL-FAST" "$L/game.log" || { echo "FAILED $n: exit code $c"; tail -5 "$L/game.log" | cut -c1-250; return 1; }
  echo "OK $n: the box was there, its button was pressed, the game closed by itself, exit code 0"
}
if [ $REAL = 1 ]; then source tools/run/env.sh; B="$(cd "$B" && pwd)"; clang -dynamiclib -fobjc-arc -framework Cocoa -o work/box_click.dylib tools/run/box_click.m || exit 1; fi
for n in ${@:-Adventure Polar Pogo Ballistix}; do
  case $n in Adventure) s="2300 DOWN 60 CROSS 700 CROSS 200 CROSS 300 CROSS 300 CROSS 600 CROSS 600 CROSS 600 CROSS 900";; Polar) s="$BATTLE RIGHT 40 $GO";;
    Pogo) s="$BATTLE RIGHT 40 RIGHT 40 $GO";; Ballistix) s="$BATTLE RIGHT 40 RIGHT 40 RIGHT 40 $GO";; *) echo "unknown: $n"; exit 1;; esac
  [ $REAL = 1 ] && { window $n "$s" || BAD=1; continue; }
  tools/run/run.sh "$B" tools/run/walk.py "$s" > logs/notice-$n.txt 2>&1; cp logs/game.log logs/notice-$n.log
  if ! grep -q "crash-bash: $n.* needs the .sbi file" logs/notice-$n.log; then echo "FAILED $n: no message"; tail -4 logs/notice-$n.txt; BAD=1
  elif grep -q "FAIL-FAST" logs/notice-$n.log; then echo "FAILED $n: the program stopped by an error"; BAD=1
  elif lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1; then echo "FAILED $n: the game is still open"; BAD=1
  else echo "OK $n: $(grep -m1 'crash-bash:' logs/notice-$n.log)"; fi
done
[ "$BOX" = 1 ] || exit $BAD
seen() { osascript -l JavaScript -e 'ObjC.import("CoreGraphics"); ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo(1, 0))).filter(w => w.kCGWindowOwnerPID == '$1').map(w => w.kCGWindowBounds.Width + " x " + w.kCGWindowBounds.Height).join(", ")'; }
rm -f logs/game.log; CRASHBASH_NOTICE_BOX=1 tools/run/run.sh "$B" tools/run/walk.py "$BATTLE RIGHT 40 RIGHT 40 RIGHT 40 $GO" > logs/notice-box.txt 2>&1 & R=$!
for _ in $(seq 120); do sleep 2; grep -q "crash-bash:" logs/game.log 2>/dev/null && break; done; sleep 5; G="$(lsof -t -nP -iTCP:4373 -sTCP:LISTEN)"
W="$([ -n "$G" ] && seen "$G")"; [ -n "$G" ] && kill "$G"; wait $R; grep "no message box" logs/game.log
[ -n "$W" ] && echo "OK box: a window of $W is open and the game waits for the player" || { echo "FAILED box: no window"; BAD=1; }
exit $BAD
