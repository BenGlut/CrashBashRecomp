Crash Bash Recompiled 0.2.1 (European disc, SCES-02834): the 0.2.0 game on the newest framework of our other games. Nothing new to play. Still early work: scripts played
it, no person has yet.

**New in 0.2.1**
- Building the game: data that looks like code is no longer compiled, and a very large file of generated code is cut into several.
- On Apple Silicon and other ARM computers, the check of the code that the game loads from the disc uses the processor's own instructions.
- When the game meets code that was not translated, the crash report gives the real number. Before, it always said zero.

**Since 0.2.0, off until you turn them on in the launcher (MODS)**
- **HD Textures (from your disc)**: made once on your computer from your own disc, with a progress bar, then press PLAY. The first pass rounds the outlines; the second is an AI
  (Real-ESRGAN, about 50 MB, downloaded once from its own page) that draws the textures 4 times larger. About 2 minutes on an Apple M4, 4 on an M1, and 210 MB. Without a graphics card
  for it, or with "Pass 2" unticked, the first pass alone is used. No texture of the game is in the kit.
- **Widescreen 16:9**: more of the arena at both sides; faces, health bars, timer and texts keep their shape.

**You need your own disc**, as a `.cue` file with its `.bin`. **No BIOS file is needed**: the free OpenBIOS is in the kit.

**Copy protection:** with the `.cue` and `.bin` alone only Crate Crush in Battle mode runs. The rest needs the `.sbi` file made from the same disc, beside the `.cue`; if you
choose such a part without it, a message says so and the game closes. This project gives no such file.

1. Download the kit of your system and unzip it. `README.md` lists the build tools to install first (Windows: none).
2. Open **Crash_Bash**, choose your `.cue`, click **Generate & rebuild**, then play.

| Tested | macOS (Apple Silicon) | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | yes, without a disc | not tested |
| Kit set up from a disc | yes | not tested | not tested |
| HD switch: both passes, first pass alone, PLAY, off again | yes | first pass only, on a made-up texture, no disc | first pass only, on a made-up texture, no disc |
| HD textures and 16:9 in the menus and the four levels of Crate Crush | yes (built from source) | not tested | not tested |
| 30 minutes at full speed with HD and 16:9, no sound gap | yes (built from source, commit c7af17a: the same game code) | not tested | not tested |

Known issues:
- HD textures: the five full-screen pictures of the start (Sony, Universal, Eurocom, the legal notice and the big Crash Bash logo) stay as on the disc.
- 16:9: the frames, portraits and small pictures of the menus are a third wider than in 4:3.
- Memory: about 1.2 GB with HD on, 0.8 GB without. After 30 minutes it still grew by about 1 MB a minute.
- HD needs OpenGL and an internal resolution of 4x or more; the second pass needs a graphics card with Vulkan or Metal.

**Not tested:** everything that needs the `.sbi`, saving, a real controller, play by a person. Tell us what you see: open an issue with your system and the place in the game.

Unofficial fan project, not connected to the owners of Crash Bash. Keep the built game for yourself.
