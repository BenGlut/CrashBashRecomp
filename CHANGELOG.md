# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.5.0 - 2026-12-28

- Newest shared framework (`kit-common-next` 042dc5e4): the setup also accepts another pressing of the European disc when its game program is the same (not tried: we have one
  pressing), and the HD textures, the generated program and the screens that the console draws interlaced are handled by newer code.
- HD textures: the pack now holds all five full-screen pictures of the start. The European game shows two of them (Sony, Universal), so nothing changes on screen, and a pack
  made before stays good.

## 0.4.0 - 2026-12-28

- A new version unzipped over an older folder is noticed: the program says which version the folder holds and asks for **Generate & rebuild**. Before, it started the old game
  without a word. Saves, settings, mods and the HD pack stay. (The check was written for Crash Bandicoot 3 and is the same in every game.) Everything is compiled again then,
  whatever the dates of the files are (written for Grand Theft Auto).
- Newest shared framework (`kit-common` cf630a4c): an update also works in a folder that was moved or renamed; the setup downloads its tools with a Python that has no
  certificates; two text functions of OpenBIOS are corrected; on macOS, code that is compiled while the game runs no longer stops the sound for a moment the first time it is used
  (found and measured in Resident Evil 2).
- The message for a missing `.sbi` file names all that runs without it: Crate Crush, as a Tournament too, and Crash Dash and Medieval Mayhem with a saved game that has won
  them. It said "only Crate Crush". After the last cup of a Tournament it says that the Tournament's ending needs the file.
- Tried for the first time, nothing had to change: the memory card (a script filled the save in the memory and asked for it; the game wrote the card and read it back after a new start), the eight levels of Crash Dash and Medieval
  Mayhem, unlocked by such a card, and Tournament, won over the four levels of Crate Crush.

## 0.3.0 - 2026-12-27

- The words of the pause are back: its menu, rules, options and questions, the menu at the end of a match, and the title of the rules before each match.
  They were missing in 0.2.1 (0.1.0 and 0.2.0 were not looked at). They come one picture later than the game writes them. Not seen yet: the message for a pad pulled out and the
  label of the demo, which use the same repair.
- HD textures: the two full-screen pictures of the start (Sony, Universal) are in HD too. The game sends them straight to the screen, which the framework did not look at. The
  three other pictures named in 0.2.0 are on the disc, but the European game never shows them.
- Widescreen 16:9: the frames and portraits of the menus keep their shape. They were a third wider.
- PLAY works at once after the HD pack is made. In 0.2.0 and 0.2.1 the launcher could refuse ("Mod catalog or saved selections changed after loading") until it was opened again: the pack is about
  7,900 files, and the framework stopped at 4,096.
- Playable Replays, which recorded games in `replays`, in the folder of the memory cards, without being asked, is off until it is turned on in MODS. Files already there may be deleted.
- Correction: "30 minutes, no gap in the sound", said of 0.2.1, proved nothing. The test did not check that the sound device took any sound. It does now, and the measure was
  made again for this version.
- Newest shared framework (`kit-common` 42f840c9) and HD tool: an HD pack that was stopped keeps what the AI has finished.

## 0.2.1 - 2026-12-26

Nothing new to play: the game code is the same, the framework under it is newer (`kit-common` 4136b79e, seven corrections made for the other games).

- Memory: the program no longer carries the tables in which the engine keeps its last events for developers. They took up to 600 MB and filled little
  by little, so the game grew while you played. Now it takes at most about 840 MB with HD textures and 380 MB without (menus and the four levels of
  Crate Crush, Mac mini M4). Counted as 0.2.0 was: 650 MB instead of 1.2 GB, 220 MB instead of 0.8 GB. Found on Gran Turismo 2 first.
- Building the game: data that looks like code is no longer compiled, and a very large file of generated code is cut into several.
- On Apple Silicon and other ARM computers, the check of the code that the game loads from the disc uses the processor's own instructions.
- When the game meets code that was not translated, the crash report gives the real number. Before, it always said zero.
- HD textures: the golden cup was counted too, every texture of it is replaced.

## 0.2.0 - 2026-12-26

Two options, both off until you turn them on in the launcher (Mods).

- HD Textures (from your disc): the textures of the menus, characters and arenas 4 times larger, made on your computer from your own disc. A first pass rounds the outlines, a second one
  (Real-ESRGAN, an AI) smooths them. Seen in the menus, the choice of characters and the four levels of Crate Crush; in the first level in all five languages.
  Five full-screen pictures of the start (logos, legal notice, the big Crash Bash logo) stay as on the disc.
- Widescreen 16:9: more of the arena at both sides. Texts, timer, faces and health bars keep their shape; the frames, portraits
  and small pictures of the menus are a third wider. Seen in the same places.
- The launcher's mods can be changed without the `.sbi` file of the disc: before, every switch was refused and the message gave no reason.
- The framework is the one the other games use (`kit-common` fe461d25).

## 0.1.0 - 2026-12-26

First version, for the European disc (SCES-02834).

- Battle mode: Crate Crush with one to four players, on a multitap that is already plugged in. A script played a battle of four players to its
  golden cup on a Mac mini M4, at full speed.
- The launcher warns when the disc's `.sbi` file is missing. Without it Adventure mode, Polar Push, Pogo Pandemonium and Ballistix do not run: if one
  is chosen, a message says what is missing and the game closes.
  With it, nothing was tested yet; saving neither, because only Adventure mode saves.
- An icon of our own.
- In psxrecomp: a game that asks a pad for its DualShock mode through a multitap keeps its pads.
