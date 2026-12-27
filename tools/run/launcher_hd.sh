#!/bin/bash
# launcher_hd.sh look | on | onplay | play | off | pass1: the switch "HD Textures (from your disc)" of the launcher's Mods page, pressed as a player does, in a copy of the build and
# with a hidden window. Look first: the pictures give the place of the switch for CLICK=x,y. ESRGAN=<folder>: Real-ESRGAN that is on this computer already
# (the download itself is not tried then). KIT=<folder>: a kit that is set up already, used as it is, not a copy. pass1: a new pack with "Pass 2" unticked first, at OPTION=x,y. play: the launcher's PLAY, then tour.py counts the HD pictures.
# onplay: on, then PLAY at once in the same launcher, which past 4096 files under mods/ was refused up to 0.2.1, then the same tour.
W="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$W" || exit 1; L="$W/work/launch${KIT:+-kit}"; S="$L/shots"; CUE="$W/$(ls ISO/*.cue | head -1)"; export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_TEST_HIDDEN=1 LNG_FORCE_USABLE_BOUNDS=1920x1080
command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ >/dev/null 2>&1 & }     # with a sleeping screen the launcher draws nothing and gets no click
B="$L/build-release"; [ "$1" = look ] && rm -rf "$L"                 # a new copy each time
if [ -n "$KIT" ]; then B="$KIT/build-release"; mkdir -p "$S"; elif [ ! -d "$B" ]; then mkdir -p "$S" "$L/tools"; cp -cR build-release "$L/" && rm -rf "$L/build-release/mods/texture-packs" "$L/build-release/mods/state.toml"*; ln -s "$W/tools/assets" "$L/tools/assets"; fi
cd "$B" || exit 1; PACK=mods/texture-packs/SCES-02834-dualpass
run() { local t; t=$(date +%s); LNG_SCRIPT="$2" ./Crash_Bash --disc "$CUE" > "$L/$1.log" 2>&1; echo "$1: exit $?, $(( $(date +%s) - t )) s"; }
state() { grep -A3 'crash-bash.hd-textures"' mods/state.toml; cat "$PACK/status.txt"; ls "$PACK/bash-texture-replacements" | wc -l; }
case "$1" in
look) run look "wait:120;view:mods;wait:60;shot:$S/look1.png;mod-select:1;wait:60;shot:$S/look2.png;quit"; ls "$S";;
on|onplay|play) if [ "$1" != play ] && [ -n "$ESRGAN" ]; then C=mods/cache/crash-bash-hd/realesrgan-ncnn-vulkan-20220424; mkdir -p "$C" && cp -R "$ESRGAN/." "$C/"; fi
  if [ "$1" = on ]; then run on "wait:120;view:mods;wait:60;click:$CLICK;wait:900;shot:$S/on1.png;wait-ready;wait:60;shot:$S/on2.png;quit"; grep -i "hdpack\|prepar" "$L/on.log" | tail -4 | cut -c1-250; state; exit; fi
  GO="wait:60;play"; [ "$1" = onplay ] && GO="wait:120;view:mods;wait:60;click:$CLICK;wait:900;wait-ready;wait:60;shot:$S/onplay.png;play"
  port() { lsof -nP -iTCP:4373 -sTCP:LISTEN >/dev/null 2>&1; }; for _ in $(seq 360); do port || break; sleep 5; done; port && { echo "port 4373 is in use"; exit 1; }
  PSX_VSYNC=0 PSX_INTERNAL_RESOLUTION="${IR:-4x}" PSX_DEBUG_SERVER=1 PSX_X_DEBUG_PAUSE=1 PSX_X_INPUT_INJECT_FULL=1 PSX_HIDDEN_WINDOW=1 LNG_SCRIPT="$GO" ./Crash_Bash --debug-port 4373 --disc "$CUE" > "$L/$1.log" 2>&1 & R=$!
  trap 'kill $R 2>/dev/null; wait $R 2>/dev/null' EXIT; for _ in $(seq 2400); do port && break; kill -0 $R 2>/dev/null || break; sleep .5; done
  echo "files under mods/: $(find mods | wc -l)"; grep -i "changed after loading\|refused" "$L/$1.log" && exit 1; [ "$1" = onplay ] && state
  # --hidden-window would skip the launcher, and a click beside the switch makes no pack: both looked like a pass once
  grep -q "\[dbg\] script" "$L/$1.log" || { echo "FAILED: the launcher was not shown"; exit 1; }; [ -s "$PACK/status.txt" ] || { echo "FAILED: no HD pack"; exit 1; }
  cd "$W" && GAME_HD=1 "${PY:-python3}" tools/run/tour.py "$S/$1" 0; r=$?; grep "preloaded" "$L/$1.log" | cut -c1-200; exit $r;;
pass1) rm -rf "$PACK" mods/state.toml*
  run pass1 "wait:120;view:mods;wait:60;click:190,${CLICK#*,};wait:60;click:$OPTION;wait:60;shot:$S/pass1-1.png;click:$CLICK;wait:900;wait-ready;wait:60;shot:$S/pass1-2.png;quit"; grep -i "hdpack\|prepar" "$L/pass1.log" | tail -4 | cut -c1-250; state; grep -q "pass 2" "$PACK/status.txt" && { echo "FAILED: pass 2 was made"; exit 1; };;
off) run off "wait:120;view:mods;wait:60;click:$CLICK;wait:120;shot:$S/off1.png;quit"; state;;
*) sed -n 2,5p "$0"; exit 2;;
esac
