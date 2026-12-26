#!/bin/bash
# closeup.sh <out.png> <picture name> <x> <y> <w> <h> <scale> <folder>...: the same part of the same picture of several takes (tour.py), one below the other.
F="$(command -v ffmpeg || echo /opt/homebrew/bin/ffmpeg)"; out="$1" name="$2" crop="$5:$6:$3:$4" z="$7"; shift 7; in=(); f=""; o=""; n=0
for d in "$@"; do in+=(-i "$d/$name.png"); f+="[$n]crop=${crop},scale=iw*${z}:ih*${z}:flags=neighbor,pad=iw:ih+6:0:0:white[v$n];"; o+="[v$n]"; n=$((n + 1)); done
"$F" -v error -y "${in[@]}" -filter_complex "$f${o}vstack=$n" "$out"
