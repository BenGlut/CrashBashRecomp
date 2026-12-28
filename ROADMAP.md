# Roadmap

State on 2026-12-28: version 0.5.0. Scripts played it; no person has yet.

## Proven, with where and how

"Kit" is a macOS kit from commit 45ab50d, bc342ac, d4bd12b (0.2.0), 53a8fee (0.2.1), made by GitHub, a51c179 (0.3.0), made on the Mac mini, 17cb610 (0.4.0) or fac0b00 (0.5.0), made by GitHub, set up from the disc through its own window. Mac mini M4 and MacBook Pro M1, macOS.

| What | Where |
|---|---|
| The kit builds the game and opens it by itself, in 122 s (M4); a kit made on the MacBook did it in 243 s (M1) | both Macs |
| OpenBIOS starts the game: logos, title, language menu, main menu; menus in English and French | kit, Mac mini |
| Crate Crush, Jungle Bash: a battle of four players on one multitap, played to the golden cup, 0 unknown code, 0 sound gaps, 49.75 pictures a second | kit, Mac mini |
| The three other levels of Crate Crush open with four players | Mac mini, program built from source |
| Without an `.sbi`: Adventure mode, Polar Push, Pogo Pandemonium and Ballistix each say what is missing in a message box, and the game closes without an error after OK; a message says it at each start too | kit bc342ac, Mac mini |
| 30 minutes of battles without a stop, 4 of them won: no half minute below 49.7 pictures a second, 0 sound gaps, 0 unknown code, 2828 instructions interpreted | kit, Mac mini |
| Level of the menu's music: within 0.1 dB of a second model of the sound chip that plays the same notes | Mac mini, program built from source |
| The 0.2.0 kit without an `.sbi`: built in 241 s, a battle to the golden cup, HD textures switched on by a click (Real-ESRGAN downloaded, both passes in 3 min 42), PLAY with every texture of the counted scenes replaced, off again, first pass alone | kit d4bd12b, MacBook Pro M1 |
| HD textures, both passes: every visible texture replaced from the language list to a battle of four players in the four levels of Crate Crush, 0 unknown code; in the first level in all five languages | Mac mini, program built from source |
| The 0.2.1 kit builds the game and opens it by itself in 133 s; a battle to the golden cup, 0 unknown code, 0 sound gaps | kit 53a8fee, Mac mini |
| The 0.3.0 kit builds the game and opens it by itself in 111 s; a battle to the golden cup, 0 unknown code | kit a51c179, Mac mini |
| The words of the pause, its rules, options and questions, of the menu after a match and the title of the rules, in 4:3 and 16:9; read in French and English | kit a51c179, Mac mini |
| PLAY at once after the HD pack is made, twice; every texture replaced at nine stops, the two pictures of the start too | kit a51c179, Mac mini (Real-ESRGAN was copied there, its download was not tried again) |
| HD textures and 16:9, 60 s in each of the four levels: 49.73 pictures a second or more, 0 sound gaps, the device read all the sound | kit a51c179, MacBook Pro M1, real sound device at volume zero |
| 30 minutes of battles with HD textures at 4x and 16:9: 49.71 pictures a second or more, 0 sound gaps, 3 battles won, 0 unknown code | kit a51c179, Mac mini, test sound device |
| The 0.4.0 kit over a 0.3.0 installed after the kit was made, and over a 0.3.0 in a moved folder: everything compiled again (the same code size and names as a fresh setup); saves, settings, mods and HD pack kept; a battle won afterwards | kit 17cb610, Mac mini M6 |
| A saved state made by 0.3.0 loads in 0.4.0: the same picture, the battle goes on at 49.75 pictures a second, 0 unknown code | kit 17cb610, Mac mini M6 |
| A new player's setup: built and opened by itself in 101 s | kit 17cb610, Mac mini M4 |
| 30 minutes of battles as a first play (nothing compiled by an earlier game), HD 4x and 16:9: 49.75 pictures a second on average, no half minute below 49.71, 0 sound gaps with the device reading all the sound, 4 battles won, 0 unknown code | kit 17cb610, Mac mini M4, test sound device |
| HD textures counted again: every texture replaced on the start screens, in the menus, a battle and the pause of level 1 and up to the golden cup, 4:3 and 16:9 (the other levels were not counted again: the engine's runtime sources, the HD mod and the pack tool are those of 0.3.0) | kit 17cb610, Mac mini M6 |
| On the 0.3.0 game updated to 0.4.0: the memory card is written and read back, the first level of Crash Dash and the third of Medieval Mayhem open with it, and a state saved by 0.3.0 loads; 0 unknown code | kit 17cb610, Mac mini M6 |
| The 0.5.0 kit over the public 0.4.0: everything compiled again; saves, settings, mods and HD pack kept; a battle won with 0 unknown code and 0 sound gaps; the memory card written and read back, and a state saved by 0.4.0 loads and runs at 49.75 pictures a second | kit fac0b00, Mac mini M6 |
| A new player's setup: built and opened by itself in 116 s and 146 s; the kit's HD tool makes 7920 pictures, both passes, the five pictures of the start among them | kit fac0b00, two Mac mini M4 |
| 30 minutes of battles as a first play (nothing compiled by an earlier game), HD 4x and 16:9: 49.75 pictures a second on average, no half minute below 49.69, 0 sound gaps, 4 battles won, 0 unknown code | kit fac0b00, Mac mini M4, test sound device |
| HD textures at 4x and 16:9, five minutes of battles on a real sound device: 49.75 pictures a second, no ten-second reading below 49.71, 0 sound gaps, 0 samples dropped, the device read all 300 s | kit fac0b00, Mac mini M4, real sound device at volume zero |
| HD textures counted again with the new framework: every matched texture replaced on the start screens, the menus, a battle and the pause of level 1 up to the golden cup, the four levels of Crate Crush and, opened with random buttons, the eight of Crash Dash and Medieval Mayhem (levels in 16:9). Without an HD picture: 96 draws of 9.9 million in level 1, 0.2 % in level 4 | kit fac0b00, Mac mini M6 |
| Memory card: the game writes a saved game (`BESCES-02834`) and, after a new start of the program, reads the same bytes back; its load screen shows it and loads it. The script filled the first place of the save in the memory (every locked level of Battle mode won) and asked for the save, because the save screen is in Adventure mode; finding the card, the file, the sum, writing and reading are the game's | kit f166376 (0.3.0), Mac mini |
| Without an `.sbi`, with that card: Circle on a locked level unlocks, and the four levels of Crash Dash and the four of Medieval Mayhem open and run with four players, 0 unknown code. Tank Wars asks for the `.sbi`: message, and the game closes. Tournament, Crate Crush, with random buttons: the four levels won one after the other, 0 unknown code (the script wrote two cups for each player in every level; on 2026-12-27 two levels were won without that). Then the game loads the protected hub for the ending: message, and the game closes | trial kit 7347054, Mac mini M6 |
| HD textures in those eight levels, the load screen too, two minutes each with random buttons, 4:3 and 16:9: every texture replaced (16 runs) | kit f166376, Mac mini |
| Memory in the menus and the four levels of Crate Crush: 860 MB at most with HD textures and 16:9 (the levels twice, 20 minutes, no growth in the second round), 349 MB without | kit a51c179, Mac mini |
| 16:9: the same places, in the same battles, the sides filled; faces, bars, timer and texts keep their shape (looked at again in the first and the last level) | Mac mini, program built from source |

"0 sound gaps" in the other runs on the Mac mini means that the game always had sound ready. The silent test device used there takes about 5 % less sound than
the game makes, and the rest is dropped. Two lines about 30 minutes on a real sound device are gone: nobody had
checked that the device read the sound. In a run of 40 s with the 0.3.0 kit the same device read all of it, without a gap.

The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc. The HD texture tool of the Windows and Linux kits made its
first pass there from a made-up texture; the second pass could not run, for want of a graphics card, and the tool went on without it.

## Not tested

- Everything that needs the `.sbi` file of the disc: Adventure mode and its save screen, Polar Push, Pogo Pandemonium, Ballistix, Tank Wars and the last arenas.
- The eight levels of Crash Dash and Medieval Mayhem: a round won, the results, the speed and the sound on a real device. With an `.sbi`: the ending of a Tournament.
- The three other levels of Crate Crush were opened with four players, not played. Battles with two or three players.
- German, Italian and Spanish after the first battle. A real controller. The game on Windows and on Linux.
- HD textures and 16:9 in the mini-games that need the `.sbi`.
- The message for a pad that is pulled out and the label of the demo, which 0.3.0 should have repaired with the pause.
- What a real console sounds like: the music was compared with a second model of the sound chip, not with a recording.

## Next, in this order

Each step is finished when it is proven, and written in the table above with where and how.

1. **An `.sbi` made from the player's own disc**: Adventure mode opens, a game is saved, the program is closed, and the saved game is loaded.
2. **Each other mini-game**, first level, with four players.
3. **More pictures a second** is studied, not promised.
4. **A person plays**, with real controllers. Windows and Linux with a real disc: players' reports.
