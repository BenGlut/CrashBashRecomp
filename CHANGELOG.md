# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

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
