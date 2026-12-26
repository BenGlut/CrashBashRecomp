# Roadmap

State on 2026-12-26: version 0.2.1. Scripts played it; no person has yet.

## Proven, with where and how

"Kit" is a macOS kit made by GitHub, from commit 45ab50d, bc342ac, d4bd12b (0.2.0) or 53a8fee (0.2.1), set up from the disc through its own window. Mac mini M4 and MacBook Pro M1, macOS.

| What | Where |
|---|---|
| The kit builds the game and opens it by itself, in 122 s (M4); a kit made on the MacBook did it in 243 s (M1) | both Macs |
| OpenBIOS starts the game: logos, title, language menu, main menu; menus in English and French | kit, Mac mini |
| Crate Crush, Jungle Bash: a battle of four players on one multitap, played to the golden cup, 0 unknown code, 0 sound gaps, 49.75 pictures a second | kit, Mac mini |
| The three other levels of Crate Crush open with four players | Mac mini, program built from source |
| Without an `.sbi`: Adventure mode, Polar Push, Pogo Pandemonium and Ballistix each say what is missing in a message box, and the game closes without an error after OK; a message says it at each start too | kit bc342ac, Mac mini |
| 30 minutes of battles without a stop, 4 of them won: no half minute below 49.7 pictures a second, 0 sound gaps, 0 unknown code, 2828 instructions interpreted | kit, Mac mini |
| Real sound device, the game's volume at zero: 0 gaps and 0 lost samples in 30 minutes of battles, 49.55 pictures a second or more | kit, Mac mini. Also 2 minutes on the MacBook, with a kit made there |
| Level of the menu's music: within 0.1 dB of a second model of the sound chip that plays the same notes | Mac mini, program built from source |
| The 0.2.0 kit without an `.sbi`: built in 241 s, a battle to the golden cup, HD textures switched on by a click (Real-ESRGAN downloaded, both passes in 3 min 42), PLAY with every texture of the counted scenes replaced, off again, first pass alone | kit d4bd12b, MacBook Pro M1 |
| HD textures, both passes: every visible texture replaced from the language list to a battle of four players in the four levels of Crate Crush, 0 unknown code; in the first level in all five languages | Mac mini, program built from source |
| The 0.2.1 kit builds the game and opens it by itself in 133 s; a battle to the golden cup, 0 unknown code, 0 sound gaps | kit 53a8fee, Mac mini |
| 30 minutes of battles with HD textures at 4x and 16:9: 49.59 pictures a second or more, 0 sound gaps, 0 lost samples | kit 53a8fee, Mac mini, real sound device at volume zero |
| Memory in the menus and the four levels of Crate Crush: 837 MB at most with HD textures and 16:9 (the levels twice, 19 minutes, no growth in the second round), 379 MB without | Mac mini; with HD the kit 53a8fee, without it the program built from source |
| 16:9: the same places, in the same battles, the sides filled; faces, bars, timer and texts keep their shape (looked at again in the first and the last level) | Mac mini, program built from source |

"0 sound gaps" in the other runs on the Mac mini means that the game always had sound ready. The silent test device used there takes about 5 % less sound than
the game makes, and the rest is dropped. The real device dropped nothing.

The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc. The HD texture tool of the Windows and Linux kits made its
first pass there from a made-up texture; the second pass could not run, for want of a graphics card, and the tool went on without it.

## Not tested

- Everything that needs the `.sbi` file of the disc: Adventure mode, saving and loading, Polar Push, Pogo Pandemonium, Ballistix, and the mini-games
  that a new memory card keeps closed (Tank Wars, Crash Dash, Medieval Mayhem and the last arenas). Tournament mode was not opened.
- The three other levels of Crate Crush were opened with four players, not played. Battles with two or three players.
- German, Italian and Spanish after the first battle. A real controller. The game on Windows and on Linux.
- HD textures and 16:9 in the mini-games that need the `.sbi`.
- What a real console sounds like: the music was compared with a second model of the sound chip, not with a recording.

## Next, in this order

Each step is finished when it is proven, and written in the table above with where and how.

1. **An `.sbi` made from the player's own disc**: Adventure mode opens, a game is saved, the program is closed, and the saved game is loaded.
2. **Each other mini-game**, first level, with four players.
3. **16:9 in the menus**: frames, portraits and small pictures in their own shape. More pictures a second is studied, not promised.
4. **A person plays**, with real controllers. Windows and Linux with a real disc: players' reports.
