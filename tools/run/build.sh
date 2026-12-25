#!/bin/bash
# build.sh [measure]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh crashbash-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
set -eo pipefail
cd "$(dirname "$0")/../.."; mkdir -p logs
DIR=build-release; EXTRA=(); [ "$1" = measure ] && { DIR=build-measure; EXTRA=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
export CMAKE_BUILD_PARALLEL_LEVEL=4; T=$(date +%s)
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Crash_Bash --no-pgo --no-toolchain-download ${EXTRA[@]+"${EXTRA[@]}"} 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Crash_Bash)" -ge "$T" ] || { echo "$DIR/Crash_Bash is not new" >&2; exit 1; }
echo "BUILD done"
