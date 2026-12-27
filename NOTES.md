# Crash Bash (Europe): notes

Facts of the disc and of its code. Addresses are of the European program SCES_028.34; the USA disc (SCUS-94570) has others.
"Read" means read in the code or on the disc; a fact seen in the running game says so.

## Disc

- One MODE2 data track, no CD audio: 221,868,864 bytes, 94,332 sectors. Volume SCES_02834.
- MD5 ef75663472df99309eba029d0172610a, SHA-1 253c05e9e8dbe9251f31b3512fd251390483cb59, CRC-32 2fa7f930.
- SYSTEM.CNF: BOOT = SCES_028.34, TCB 4, EVENT 16, STACK 801FFF00.
- `CRASHBSH/CRASHBSH.DAT` (110,321,664 bytes, sector 239) holds the whole game. `BASHY` is 31,752,000 zero bytes. `SPYRO3/` is a demo of
  Spyro 3 with its own program, started by the game: out of scope.
- Five languages on the disc: English, French, German, Italian, Spanish.

## Code

- Program: 0x80010000 to 0x8007A800, entry 0x8002E4BC. It clears 0x800701D8 to 0x8007A498 at start.
- File table at 0x8004EA64: 1,349 pairs {sector, size}; offset in CRASHBSH.DAT = sector x 2048. (USA: 992 pairs at 0x8004E110.)
- Fifteen parts are code. The engine, part 1348, loads at 0x8007A498, inside the program's last page, hence `overlay_region_floor`. Its first
  four words are the functions through which the program calls it. Its code ends at 0x80096B0C; its file goes on to 0x800D599C, over the slot.
- The fourteen others share the slot at 0x800B29B8, one at a time. 0x8009DB24 points to the table entry of the one loaded; the word at
  0x800B29B8 is its number. The engine's own table of them is at 0x8009D9C0.

| Part | Number | Name | | Part | Number | Name |
|---|---|---|---|---|---|---|
| 1083 | 0x6C | titles: menus of all modes | | 1084 | 0x66 | race |
| 1082 | scrambled | hub: warp rooms, credits | | 1085 | scrambled | arkenoid (Ballistix) |
| 1089 | 0x60 | bash (Crate Crush) | | 1086 | scrambled | pogo |
| 1088 | 0x61 | papu | | 1087 | scrambled | tank |
| 1080 | 0x68 | dino | | 848 | scrambled | polar |
| 1078 | 0x6A | n2o | | 1081 | 0x67 | spin |
| 1077 | 0x6B | chase | | 1079 | 0x69 | bonk |

The names are those of crash_bash_decomp. `titles` and `hub` were recognised by their text. The others follow from the order of the numbers
(the USA ones plus three) and from sizes close to the USA ones: to be confirmed on the screen.

`python3 tools/study/make_overlay_recipe.py` writes `aot/overlays.json` from the disc; `--check` compares.

## Copy protection (LibCrypt)

- 0x8002E578 to 0x8002E880 reads the position data (subchannel Q) of sixteen sectors, listed at 0x8002E5A8, and builds a 16-bit value in the
  coprocessor register r3.
- After loading 848, 1082, 1085, 1086 or 1087, the engine (0x80092494 to 0x80092514) restores their first 0x2000 bytes with that value.
- A .cue/.bin image has no subchannel. psxrecomp reads one from an `.sbi` file with the name of the .cue, beside it. Without it the five
  parts stay scrambled; the title menus and the nine other parts are not scrambled.
- Measured without the file (Mac mini, 2026-12-26): the four levels of Crate Crush open. Adventure mode shows its first pictures, then
  "loading" for ever: the memory no longer changes and the hub's first bytes are noise. Polar Push stands still in the same way. Pogo
  Pandemonium and Ballistix stop the program (unknown dispatch at 0x800B2C38 and 0x800B2DD0). Seen with `tools/run/arenas.sh`, before the
  message below existed.
- On a new memory card Battle mode opens Crate Crush, Polar Push, Pogo Pandemonium and Ballistix, four levels each. The others are locked until a
  card with an Adventure save is read. The save screens are in the engine; the only way to them that was seen is Adventure mode.
- Memory card (`tools/run/card.py`; names from `card.c` of crash_bash_decomp, MIT; the European addresses read in SCES_028.34): the save is one block, `BESCES-02834`, built at
  0x80066DAC. From 0x200 four slots of 8 + 0x194 bytes: characters, then a copy of the game's state (0x8005C3F0); in the state one byte for each level at 0xEC, not 0 when it is won in
  Adventure mode. At 0x87C the sum of the words from 0x200 to 0x870. Status at 0x80066DA4: 2 card read, 0x10 a save is there, 0x20 room for one; request at 0x80066DA8 (1 = write), then a wait at
  0x80068DAC that counts down all the time. The seven arenas' lists are at 0x800BD510: {levels, count}, a level is {1 open or 2 to be won, number, ...}.
- Seen with such a card and no `.sbi` (0.3.0 kit, Mac mini, 2026-12-27): CIRCLE on a locked level of Battle mode takes the won levels from the card. Crash Dash (part 1084) and Medieval Mayhem
  (1081, 1080, 1079, 1077) then run; Tank Wars (1087) is one of the five scrambled parts. Tournament plays the four levels of Crate Crush, then
  the game loads the hub (1082) by itself for its ending: seen without a button pressed after the last scoreboard (0.4.0 trial kit, Mac mini, 2026-12-28). The load screen (Adventure mode, load a game) gives the state back; from the
  script's save the game then goes to the title, not to Adventure mode, because that state was taken in the main menu.
- psxrecomp warns about this disc when no file was loaded (since `kit-common` 1513ecec, and in our pin): the launcher shows "SBI File: Missing".
- `mods/plugins/crashbash_sbi_notice.c` (package `crash-bash.sbi-notice`, on by default) reads the word at 0x8009DB24. When one of the five parts is
  asked for and the drive has no `.sbi`, it shows a message and closes the game. `tools/run/sbi_notice.sh` tries the four ways to them, and `box`
  opens the message itself. psxrecomp shows a message of its own ("Missing SBI") at each start.
- This port does not remove the protection and carries no value or file for it. The file has to come from the player's own disc.

## Multitap: four players

- PadInitMtap at 0x8002ED74, called from 0x80027CC8. The packet of port 1 is at 0x80065674, port 2 at 0x800656A8.
- With a multitap in port 1 the reader (0x80027B40) takes its pads A to D as players 1 to 4, then port 2 as the next pad.
- Pads: eight records of 0x58 bytes at 0x800527F0, buttons held at +0x40, pressed at +0x48. `pads_update` is 0x800137D0.
- psxrecomp has a multitap, but compiles it only with MAX_PLAYERS 5 or more (`runtime/src/sio.c`) and says nothing below: hence 5 in
  `CMakeLists.txt` with `players = 4` in `game.toml`. The debug server drives pads 1 to 5.
- The game's pad library asks each pad once for its DualShock mode (command 43h) inside the exchange of the four pads. psxrecomp then
  answered with four bytes for ever and the game saw no pad: corrected in `runtime/src/sio.c`, with a test (`tools/run/test_sio.sh`).

## Start and menus (measured on the Mac mini, 2026-12-26)

- OpenBIOS starts the game (entry at VBlank 121). Order: legal screen, Universal, Eurocom, title logo, language, main menu. With START and CROSS
  pressed all along the main menu comes about 2200 VBlanks after the start. While a logo loads, the game does not read its pads.
- Menu shown: 0x8009D980 points to its record of 0x14 bytes in the titles part, and is 0 before the first menu: 0x800BBDB8 Select Game Type,
  0x800BBDCC number of players, 0x800BBDE0 Adventure Mode. Language: 0x8004EA28 (0 English, 1 French). While the language list shows,
  0x8009FFD8 points to its second line (0x800B37D0). The line chosen in Select Game Type is at 0x800BC5C4. 0x8005ADC8 looks like a menu number and is not one.
- Crate Crush: the cups won by players 1 to 4 are four bytes at 0x8005C4BC, set back to 0 when a new battle starts. A round lasts 90 s; a draw gives no cup.
- Region: 0x8002D194 reads the letter at 0xBFC7FF52 of the BIOS ('E' Europe, 'A' America, else Japan). OpenBIOS holds 0 there, so the game takes
  the Japanese branch, runs at 60 Hz for a moment, then sets PAL 50 Hz by itself. What else depends on it was not looked for.

## Textures (measured on the Mac mini, 2026-12-26)

- Texture sets are the even parts 0 to 1346 that start with the word 8: 408 sets, 16,362 pictures, 3,496 different ones, all of 16 or 256 colours. The part
  after a set is the model that wears it. The layout is in `tools/assets/bash_gfx.py`; it comes from the documents of crash_bash_decomp (MIT) and holds
  for every set of the European disc.
- 363 pictures, the last of their set, have no palette of their own: the model says which one. 86 sets hold moving textures: 1,129 frames, sent one after the
  other to the same place, and 108 textures that scroll by copies inside video memory.
- The game sends each picture as it is on the disc, so a pack finds it by its CRC-32. `tools/assets/bash_hdpack.py` makes the pack from the disc
  (`dualpass.py` holds the two passes, shared with other games): 3,775 pictures for pass 1, 4,140 more for pass 2.
- Joints: two faces of a model that share an edge say which borders lie side by side. 2,167 borders go on in their neighbour; both passes see 12 texels of it.
  `tools/assets/joint_check.py` measures the step between two borders over 4,464 joints, 0 to 255, on average: disc 5.9 (usual neighbour) and 8.3 (another one),
  pass 1 5.8 and 8.2, both passes 4.0 and 7.2.
- Counted with both passes in the four levels of Crate Crush, French: every draw replaced in the first three; in the fourth 0.1 to 0.6 % stay, all of one
  picture of 64 x 16 without a visible dot.
- The pack takes 9 s for pass 1 and 1 min 48 for both on a Mac mini M4; 20 s and 3 min 38 on a MacBook with an M1.
- Speed and sound, macOS kit of 0.3.0, both passes at 4x and 16:9. MacBook Pro M1, real sound device, volume zero, 60 s in each of the four levels: 49.74, 49.77, 49.74 and
  49.73 pictures a second, 0 gaps, the device read 411 s of sound in the run. Mac mini M4, 30 minutes of battles on the test device: 49.71
  or more in 59 readings, 0 gaps, 3 battles won, 0 unknown code; it read 1,799 s of audible sound in a run of 1,898 s, its usual 95 %.
- A count of 0 gaps means something only if the device read the sound: `route.py sound` and `levels.py` compare the frames read with the time that passed. That was
  not looked at for "30 minutes, 0 gaps" of 0.2.1. The real device of the Mac mini does read when `sound_job.sh` starts it (`GAME_AUDIO=coreaudio`): 40 s of sound in 40 s, 0 gaps.
- Memory, `tools/run/levels.py`, macOS kit of 0.3.0, Mac mini M4. macOS's `footprint` (what the Activity Monitor shows): with HD and 16:9, the four levels twice in 20 minutes,
  691 to 813 MB, peak 860; the second round is below the first. Without HD, the four levels once: 275 to 299 MB, peak 349. 0.2.1 had peaks of 837 and 379. `ps` says less, because it
  leaves out what macOS compresses: it fell from 674 to 336 MB while the game played on. Use `footprint`.
  0.2.0 grew because of the engine's histories for developers, 664 MB of tables written little by little.
- `tools/run/tour.py` counts what the engine replaces, from the language list to a battle of four players. `count=` writes them for `docs/hd-coverage.json`.
- Every part of `CRASHBSH.DAT` and the program were looked at. Outside the 408 sets, only parts 138 to 142 hold pictures: TGA, 512 x 256 or 512 x 240, 16 bit without a palette. They are
  the legal notice, the big logo, Universal, Sony and Eurocom, sent to the screen at the start; the engine does not count them as textures and the pack leaves them.
  Of the 16,362 pictures in the sets the tool leaves 98: 72 are copies of one test pattern of 16 x 16 without a palette (25 sets hold nothing else), 26 have no visible dot.

The launcher refused every mod switch for a right disc without its `.sbi`: its disc check answers "warning", and only "right" opened the mods. Corrected in our
recomp-ui branch (`crash-bash-kit`), with a line in its test `launcher_mod_gate_test.c`.

## 16:9 (looked at on the Mac mini, 2026-12-26)

`mods/plugins/crashbash_widescreen.c` asks for 16:9, and `[widescreen] native_wide = false` in game.toml compresses the 3D before the game sees it. The arena goes on
at both sides without a hole, in the menus and in Crate Crush. The game played the same way as in 4:3 in the pictures compared. In Crash Dash and Medieval Mayhem
(looked at on 2026-12-27) faces, bars, scores and timer keep their shape, but the scenery ends before the edge in four levels: Crash Dash 2 (a black corner at the right) and 3 (black at both sides), Medieval
Mayhem 1 (black at the lower right) and 4 (pale and black corners at the top). The game draws nothing there.

What is drawn flat would be a third wider. `auto_ui_squash` with `auto_ui_anchor = "in_place"` gives texts, timer and fruits their shape back, each where it is (`edges`
moves the texts of the menus). Faces and health bars lie deeper in the picture's list, where the framework does not look: the mod walks the list just before the game shows it
(0x80027060), finds each face (64 x 32, at line 13) with the bar right behind it, and narrows both around the middle of the fruit. The mod counts its calls (`mod_counters` of the debug server; `tour.py` prints them): 2,986 pictures and 3,292 faces from the language list to a battle in 16:9.

The frames and portraits of the menus lie deeper too (0.3.0). A frame is five rectangles made one after the other: the inside, then left, right, top and bottom. The mod
narrows it by a quarter around its own middle; frames that touch (the characters, the column of levels) are narrowed as one, with the portraits and the J1 to J4 tags made just
before them, and with the window in which the 3D of a frame is drawn. A band that runs off the picture keeps its length, and still ends at the frame it touches. Letters,
buttons and faces that lie in a box one can see through (found by their size, the same as their texture's) are narrowed with it: left to the framework, each word keeps its
own middle and leaves the box, as in the options of the sound and the scores of the pause. What is done here is marked for the framework
(`psx_mod_anchor_hud_primitive_projected`): without the mark it narrows again a dark inside less than half as wide as the picture, seen in the options and the main menu.

The texts of the pause (0.3.0, `mods/plugins/crashbash_pause_text.c`, on by default). The game writes them while it works out the next picture, before the drawing pass chooses that
picture's list, through a pointer (0x80057FA8) that still names the list it has just sent. The console was still drawing that list, so they were seen. The framework holds the game
until a list is drawn (`hold_cpu_for_gpu_linked_list`), so they came too late and no picture of 50 in a row had them, at 4:3 and 16:9, 1x and 4x, 0.2.1 too. The mod moves the
pointer to the next list when one is sent; the text comes one picture later than on the console.
In the decompilation (crash_bash_decomp) one function only draws at that moment, `DrawPauseMenu`: the pause, its rules, options, sound and pad screens, the two questions before leaving,
the title of the rules before a match, the message for a pad pulled out, the label of the demo, and the menu at the end of a match. Every other text is drawn after the list is chosen.
Seen on the Mac mini (2026-12-27), at 4:3 and 16:9: the text is in each of 50 pictures in a row, and in all these screens but the pad message and the demo. The other screens of the tour,
the battle and the second after the pause are the same as before, dot for dot.

With the mod off it is never called, and the nine pictures of the same tour in 4:3 are those of the 0.1.0 kit, dot for dot (`tools/run/same_pictures.py`).
The timer's colon blinks: it is missing in half of the pictures, in 4:3 too.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4373. The disc is read from `ISO/`, which git ignores.

```bash
tools/heavy_lock.sh crashbash-gen tools/run/generate.sh
tools/heavy_lock.sh crashbash-build tools/run/build.sh
tools/heavy_lock.sh crashbash-build tools/run/build.sh dev                                           # in build-dev/, with the engine's histories: film.py, loudness.py
tools/heavy_lock.sh crashbash-title tools/run/run.sh build-release tools/run/route.py title
tools/heavy_lock.sh crashbash-walk tools/run/run.sh build-release tools/run/walk.py "2300 CROSS 700"
tools/heavy_lock.sh crashbash-battle tools/run/run.sh build-release tools/run/route.py battle
tools/heavy_lock.sh crashbash-soak tools/run/run.sh build-release tools/run/route.py soak 1800      # 30 minutes of battles
tools/heavy_lock.sh crashbash-levels env GAME_HD=work/hd/pass2 GAME_WIDE=1 IR=4x tools/run/run.sh build-release tools/run/levels.py 180 2    # memory, four levels
tools/heavy_lock.sh crashbash-sound env PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-dev tools/run/loudness.py && tools/run/loudness_check.py logs/sound
tools/heavy_lock.sh crashbash-player tools/run/player.sh <kit.zip> <new folder> setup                # then battle, then soak
tools/heavy_lock.sh crashbash-notice tools/run/sbi_notice.sh build-release box                       # the message about the missing .sbi
tools/heavy_lock.sh crashbash-film env PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-dev tools/run/film.py logs/film 30
tools/heavy_lock.sh crashbash-hdpack python3 tools/assets/bash_hdpack.py ISO/*.cue --out work/hd/pass2 --ai                    # pass 1 only without --ai
tools/heavy_lock.sh crashbash-tour env GAME_HD=work/hd/pass2 IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/tour.py logs/tour/hd 0 dump
python3 tools/run/hd_seen.py ISO/*.cue work/hd/pass2                                                 # what was drawn and is not in the pack
tools/heavy_lock.sh crashbash-launcher tools/run/launcher_hd.sh look                                 # then on, play, off: the launcher's switch
alone.sh crashbash-sound tools/run/sound_job.sh build-release 120                                    # the real sound device, silent (alone.sh is shared)
tools/heavy_lock.sh crashbash-build-measure tools/run/build.sh measure
tools/heavy_lock.sh crashbash-measure tools/run/run.sh build-measure tools/run/battle_then_measure.py
```

## Other projects

- [crash_bash_decomp](https://github.com/jake-r-r-w/crash_bash_decomp), MIT: decompilation of the USA disc. The names of the parts and the
  meaning of several functions come from it.
- [psx-crash-bash](https://github.com/SomeoneIsWorking/psx-crash-bash), GPL-3.0: facts only, no code taken.
- [BashRecomp](https://github.com/NyperYuhgard/BashRecomp), no licence: no code taken.
