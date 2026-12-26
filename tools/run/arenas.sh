#!/bin/bash
# arenas.sh "<right> <down>"...: opens each arena of Battle mode with four players and leaves pictures and one memory capture in logs/arenas/<right>-<down>.
# On a new memory card: right 0 = Crate Crush, 1 = Polar Push, 2 = Pogo Pandemonium, 3 = Ballistix; down 0 to 3 = its four levels.
cd "$(dirname "$0")/../.."; mkdir -p logs/arenas
for a in "$@"; do set -- $a; s=""; for ((i = 0; i < $1; i++)); do s+="RIGHT 40 "; done; for ((i = 0; i < $2; i++)); do s+="DOWN 40 "; done
  tools/run/run.sh build-release tools/run/walk.py "2300 DOWN 60 CROSS 700 DOWN 60 CROSS 200 DOWN DOWN DOWN 60 CROSS 300 100 CROSS@1 CROSS@2 CROSS@3 CROSS@4 300 $s CROSS 200 CROSS 200 CROSS 900 CROSS 60 CROSS 60 CROSS 60 CROSS 400 UP 100 RIGHT 300 ram:end" > logs/arenas/$1-$2.log 2>&1
  echo "$1-$2 exit $?"; rm -rf logs/arenas/$1-$2; mkdir logs/arenas/$1-$2; ls logs/walk/*.png | tail -9 | while read f; do cp "$f" logs/arenas/$1-$2/; done; cp logs/ram/end.bin logs/arenas/$1-$2/ 2>/dev/null; done
