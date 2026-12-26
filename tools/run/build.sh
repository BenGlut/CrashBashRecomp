#!/bin/bash
# build.sh [measure|dev]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh crashbash-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
# dev: the program with the engine's diagnostic histories, in build-dev/: film.py and loudness.py need its last 95 seconds of sound.
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
[ "$1" = dev ] && { DIR=build-dev; EXTRA+=(--cmake-extra=-DPSX_BUILD_MODE=quick); }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Crash_Bash --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Crash_Bash)" -ge "$T" ] || { echo "$DIR/Crash_Bash is not new" >&2; exit 1; }
echo "BUILD done"
