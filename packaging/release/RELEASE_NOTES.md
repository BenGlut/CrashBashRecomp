Crash Bash Recompiled 0.2.1 (European disc, SCES-02834): the 0.2.0 game with much less memory used. Nothing new to play. Scripts played it, no person has yet.

**New in 0.2.1**
- **Memory: half a gigabyte less.** At most about 840 MB with HD textures and 380 MB without (menus and the four levels of Crate Crush, Mac mini M4). 0.2.0 kept tables for developers that filled up while you played.
- Crash reports count untranslated code correctly; newest framework.

**Options, off until you turn them on in MODS**
- **HD Textures (from your disc)**: an AI (Real-ESRGAN, a 50 MB download) draws the textures 4 times larger, once, in 2 to 4 minutes.
- **Widescreen 16:9**: more of the arena at both sides.

**You need your own disc**, as a `.cue` file with its `.bin`. **No BIOS file is needed.**

**Copy protection:** with these alone, only Crate Crush in Battle mode runs. The rest needs the `.sbi` file made from the same disc, beside the `.cue`. We do not provide it.

1. Unzip the kit of your system. `README.md` lists the build tools to install first (Windows: none).
2. Open **Crash_Bash**, choose your `.cue`, click **Generate & rebuild**, then play.

| Tested (kits of GitHub run 51997046241) | macOS | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | without a disc | – |
| Set up from a disc, one battle won | yes | – | – |
| HD and 16:9, four levels | yes | – | – |
| 30 minutes at full speed, no sound gap | yes | – | – |

– means not tested. The HD switch was last tried in 0.2.0; its tool is the same.

**Known issues**
- HD leaves five full-screen pictures of the start as on the disc.
- In 16:9 the frames and portraits of the menus are a third wider.
- HD needs OpenGL, 4x resolution or more, and Vulkan or Metal for its AI.

**Not tested:** everything that needs the `.sbi`, saving, a real controller. Please open an issue.

Unofficial fan project, not connected to the owners of Crash Bash. Keep the built game for yourself.
