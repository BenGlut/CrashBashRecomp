Crash Bash Recompiled 0.3.0 (European disc, SCES-02834): the words of the pause are back, and 16:9 menus have the right shape. Scripts played it, no person has yet.

**New in 0.3.0**
- **The pause has its words again.** 0.2.1 showed empty boxes in the pause, its rules, options and questions and the menu after a match, and no "Rules" title before it. The words come one picture later than the game writes them. Not seen: the message for a pad pulled out, the demo's label.
- **16:9:** frames and portraits of the menus are no longer a third wider.
- **HD:** the Sony and Universal pictures of the start too, and PLAY works as soon as the pack is made.
- Playable Replays no longer records games unless you turn it on in MODS; old files in `replays` may be deleted.

**Updating: unzip into a new folder; over the old one, the old game would still start.**

**Options, off until you turn them on in MODS**
- **HD Textures (from your disc)**: an AI (Real-ESRGAN, a 50 MB download) draws the textures 4 times larger, once, in a few minutes. Needs OpenGL, 4x or more, and Vulkan or Metal.
- **Widescreen 16:9**: more of the arena at both sides.

**You need your own disc**, as a `.cue` file with its `.bin`. **No BIOS file is needed.**

**Copy protection:** with these alone, only Crate Crush in Battle mode runs. The rest needs the disc's `.sbi` file beside the `.cue`. We do not provide it.

1. Unzip your system's kit. `README.md` lists the build tools to install first (Windows: none).
2. Open **Crash_Bash**, choose your `.cue`, click **Generate & rebuild**, then play.

| Tested | macOS | Windows | Linux |
|---|---|---|---|
| Kit opens | yes | without a disc | – |
| Set up from a disc, a battle won | yes | – | – |
| HD, 16:9, four levels: full speed, no sound gap | yes | – | – |

The macOS kit was built on our Mac mini.

**Not tested:** what needs the `.sbi`, saving, a real controller. Please open an issue.

Unofficial fan project, not connected to the owners of Crash Bash. Keep the built game to yourself.
