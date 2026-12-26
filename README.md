# Crash Bash Recompiled

![The icon of this project: four players around a box](assets/psxrecomp.png)

Crash Bash for the PlayStation (2000, European disc SCES-02834), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game is built on your computer, from your own disc.

> [!IMPORTANT]
> **You need your own disc, and for most of the game its `.sbi` file too.** This disc has a copy protection (LibCrypt) that a `.cue` with its
> `.bin` does not hold. This project does not remove it and gives no file for it.
>
> | With | You can play |
> |---|---|
> | `.cue` and `.bin` | Battle mode: Crate Crush, one to four players |
> | the same, and the `.sbi` made from the same disc | made to run the whole game: **not tested yet** |
>
> Without the `.sbi`, Adventure mode and Polar Push stay stuck while they load, and Pogo Pandemonium and Ballistix stop the program.

No PlayStation BIOS is needed: the free OpenBIOS is in the kit. No code, picture or sound from the disc is in this repository or in the kit.

## Play

1. Make an image of your own disc: a `.cue` file with its `.bin` file. If your tool also makes the `.sbi`, put it beside them with the same
   name as the `.cue`: `My disc.cue`, `My disc.sbi`.
2. Install the build tools. macOS: `xcode-select --install`, then `brew install cmake ninja python`. Linux: CMake, Ninja, Python 3.11 or newer
   and a C and C++ compiler. Windows: the kit fetches its own.
3. Unzip the kit, open **Crash_Bash**, choose your `.cue`, and click **Generate & rebuild**. The game is built once, then it starts.

**Four players** sit on one multitap in port 1, as on the console; it is already plugged in. Give each player a controller in the launcher.
Your memory cards are in the kit's folder, in `saves` or in `build-release/saves`.

## What was tested

| What | State |
|---|---|
| The kit, as a new player (macOS, M1) | By a script: unzipped, built in 4 minutes from its own window, started, one battle won |
| Logos, language, main menu | Reached on a Mac (M4) by a script, in English and in French |
| Four controllers on the multitap | All four reach the game (script) |
| Crate Crush, four players, Jungle Bash | Played to the golden cup by a script; 30 minutes without a stop on a Mac mini (M4) at the console's speed, no gap in the sound |
| Crate Crush, the three other levels | Opened with four players, not played |
| Adventure mode, Polar Push, Pogo Pandemonium, Ballistix, with the `.sbi` | **Not tested** |
| Saving and loading (only Adventure mode saves) | **Not tested** |
| Level of the music in the main menu | Within 0.1 dB of a second model of the sound chip that plays the same notes |
| Play by a person, sound on a speaker | Not tested |
| Windows, Linux | Not tested |

There is no widescreen, no HD texture and no added picture rate in this version: the game runs as on the console.

## Build from source

```bash
git clone --recursive https://github.com/BenGlut/CrashBashRecomp
cd CrashBashRecomp
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Crash_Bash
```

[NOTES.md](NOTES.md) explains how the game is made and how it was tested, [CHANGELOG.md](CHANGELOG.md) what each version brought.

## Thanks

- [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), the translator and its runtime, and
  [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), the setup window.
- [OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios) of the PCSX-Redux project (MIT).
- [crash_bash_decomp](https://github.com/jake-r-r-w/crash_bash_decomp) by jake-r-r-w (MIT): names and facts of the game's code.
- Two other projects on this game, read for facts, no code taken: [psx-crash-bash](https://github.com/SomeoneIsWorking/psx-crash-bash) and
  [BashRecomp](https://github.com/NyperYuhgard/BashRecomp).

Unofficial fan project, not connected to the owners of Crash Bash. Licence: [LICENSE](LICENSE), PolyForm Noncommercial 1.0.0, for this project's
own work only; psxrecomp and recomp-ui keep their own.
