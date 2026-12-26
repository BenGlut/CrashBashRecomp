#!/bin/bash
# test_sio.sh: the framework's pad port test, alone (one, five and eight pads). A few seconds; compiles, so it goes through the lock.
set -e; cd "$(dirname "$0")/../../psxrecomp/runtime"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
for n in 2 5 8; do cc -std=gnu11 -w -O1 -Iinclude -DPSX_MAX_PLAYERS=$n tests/test_sio_digital_command.c src/sio.c -o "$T/t$n"; echo "pads $n"; "$T/t$n"; done
