#!/bin/bash
# sbi_notice.sh <built folder> [box] [name]...: chooses each part of the game that needs the .sbi file, with a disc that has none. Each time the game must say what is
# missing and close by itself, not stop without a word. For the names: Adventure, Polar, Pogo, Ballistix (no name = all four). A game run: heavy_lock.sh.
# box: also opens the message box itself (Ballistix), looks at it for a moment, and stops the game. For a Mac with nobody in front of it.
cd "$(dirname "$0")/../.."; B="$1"; shift; ls ISO/*.sbi >/dev/null 2>&1 && { echo "this disc has an .sbi file: nothing to test"; exit 1; }
BATTLE="2300 DOWN 60 CROSS 700 DOWN 60 CROSS 200 DOWN DOWN DOWN 60 CROSS 300 100 CROSS@1 CROSS@2 CROSS@3 CROSS@4 300"; GO="CROSS 200 CROSS 200 CROSS 900 CROSS 300 CROSS 300"; BAD=0
BOX=0; [ "$1" = box ] && { BOX=1; shift; }
for n in ${@:-Adventure Polar Pogo Ballistix}; do
  case $n in Adventure) s="2300 DOWN 60 CROSS 700 CROSS 200 CROSS 300 CROSS 300 CROSS 600 CROSS 600 CROSS 600 CROSS 900";; Polar) s="$BATTLE RIGHT 40 $GO";;
    Pogo) s="$BATTLE RIGHT 40 RIGHT 40 $GO";; Ballistix) s="$BATTLE RIGHT 40 RIGHT 40 RIGHT 40 $GO";; *) echo "unknown: $n"; exit 1;; esac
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
