#!/bin/bash
# sound_job.sh <built folder> [seconds] [levels.py, 60, 1, speed]: does a real sound device keep up with the game? In silence: volume 0 in settings.toml, proved first on the test device.
# It measures sound: start it through the shared alone.sh.
cd "$(dirname "$0")/../.."; B="$1"; T="$B/settings.toml"; [ -e "$T" ] && cp "$T" "$T.keep"; trap 'rm -f "$T"; [ -e "$T.keep" ] && mv "$T.keep" "$T"' EXIT; printf '[audio]\nvolume = 0\n' > "$T"
echo "== test device, silence only"; tools/run/run.sh "$B" tools/run/route.py sound 15 2>&1 | grep -v audiodiag | tee logs/sound-job.txt | tail -6 | cut -c1-250; R=${PIPESTATUS[0]}; [ "$R" = 0 ] || { echo "the silence test failed: the real device is not tried"; exit "$R"; }
echo "== real device"; R=(route.py sound "${2:-120}"); [ $# -gt 2 ] && R=("${@:3}"); GAME_AUDIO=coreaudio tools/run/run.sh "$B" tools/run/"${R[@]}" 2>&1 | grep "SPEED\|HD\|seconds\|sound\|minutes\|ROUTE\|FAILED" | cut -c1-250; R=${PIPESTATUS[0]}; grep -i 'audio\|sdl' logs/game.log | grep -v 'overflow\|audiodiag' | head -5 | cut -c1-200; exit $R
