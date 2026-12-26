# Roadmap

State on 2026-12-26: version 0.1.0 is being prepared. Scripts played it; no person has yet.

## Proven, with where and how

"Kit" is a macOS kit made by GitHub, from commit 45ab50d or bc342ac, set up from the disc through its own window. Mac mini M4 and MacBook Pro M1, macOS.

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

"0 sound gaps" in the other runs on the Mac mini means that the game always had sound ready. The silent test device used there takes about 5 % less sound than
the game makes, and the rest is dropped. The real device dropped nothing.

The Windows kit was unpacked and its program and tools started on a clean Windows, without a disc.

## Not tested

- Everything that needs the `.sbi` file of the disc: Adventure mode, saving and loading, Polar Push, Pogo Pandemonium, Ballistix, and the mini-games
  that a new memory card keeps closed (Tank Wars, Crash Dash, Medieval Mayhem and the last arenas). Tournament mode was not opened.
- The three other levels of Crate Crush were opened with four players, not played. Battles with two or three players.
- German, Italian and Spanish. A real controller. The game on Windows and on Linux.
- What a real console sounds like: the music was compared with a second model of the sound chip, not with a recording.

## Next, in this order

Each step is finished when it is proven, and written in the table above with where and how.

1. **An `.sbi` made from the player's own disc**: Adventure mode opens, a game is saved, the program is closed, and the saved game is loaded.
2. **Each other mini-game**, first level, with four players.
3. **Measures for the additions**: how often the game draws a new picture, its textures, its 3D; then more pictures a second, 16:9 and HD textures, each off
   by default.
4. **A person plays**, with real controllers. Windows and Linux with a real disc: players' reports.
