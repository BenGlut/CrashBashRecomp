<h1 align="center">Crash Bash Recompiled</h1>

<p align="center">
  <b>The 2000 PlayStation party game, running as a native program on your computer.</b><br>
  Crate Crush for one to four players, in high resolution. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/crash-bash/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/crash-bash/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/crash-bash/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/crash-bash/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/CrashBashRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/CrashBashRecomp?label=version&color=e4589f" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/CrashBashRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/CrashBashRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Four characters fight with crates in the jungle. A line moves across the picture: the resolution of the console on its left, four times that with HD textures on its right" width="880">
</p>

<p align="center"><sub>Recorded from this port, 25 pictures a second as on the console. Left of the line: the resolution of the console. Right: 4x with <b>DualPass HD</b>, made from your own disc.</sub></p>

<div align="center">

| <img src="docs/readme/players.svg" width="36" height="36" alt=""> | <img src="docs/readme/resolution.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/start.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **1 to 4 players** | **High resolution** | **Original speed** | **No BIOS to find** |

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

**The disc you need:** `Crash Bash (Europe) (En,Fr,De,Es,It)`, reference SCES-02834. The reference is printed on the disc and on its box.

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/crash-bash/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/crash-bash/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/crash-bash/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/crash-bash/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/crash-bash/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/crash-bash/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/crash-bash/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/crash-bash/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/crash-bash/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/crash-bash/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game, and for most of it the `.sbi` file of your disc too.** This project contains no game code or
> data from the disc. The game is built on your computer from your disc image.
>
> The European disc is copy protected (LibCrypt), and a `.cue` with its `.bin` does not hold that protection.
>
> | Beside each other in one folder | What you can play |
> |---|---|
> | `.cue` and `.bin` | **Crate Crush**, its four levels, in Battle mode and as a Tournament up to its last cup, one to four players |
> | The same, and a memory card with a saved game that has won them | **Crash Dash** and **Medieval Mayhem** too, four levels each, in Battle mode |
> | `.cue`, `.bin` and the `.sbi` made from the same disc | Meant for the whole game, but **not tested yet** |
>
> **Without the `.sbi`, Adventure mode, Polar Push, Pogo Pandemonium, Ballistix and Tank Wars do not run**: if you choose one, a message says what is
> missing and the game closes. The same happens after the last cup of a
> Crate Crush Tournament: its ending is protected too. The launcher shows that the file is missing before you play. This project does not remove the protection and does not give the file.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Four players](#four-players)
- [Controls](#controls)
- [HD textures and 16:9](#hd-textures-and-169)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title of the game with its stars"> | <img src="docs/screenshots/menu.jpg" alt="The main menu, with Crash on his stand"> | <img src="docs/screenshots/characters.jpg" alt="The choice of the eight characters"> |
| <img src="docs/screenshots/battle1.jpg" alt="Four characters fight with crates in the jungle"> | <img src="docs/screenshots/pause.jpg" alt="The pause menu over the battle"> | <img src="docs/screenshots/cup.jpg" alt="The golden cup of the winner and the menu after the match"> |

<p align="center"><sub>Pictures from this port at 4x, the kit's own setting: four times the resolution of the console, in 4:3. The last two have the HD textures on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Crate Crush** | Battles of four players won to the golden cup in its first level, Jungle Bash. The three other levels open; they were not played. A Tournament was won, all four levels one after the other (a script gave two cups to each player in every level); its ending needs the `.sbi` |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Crash Dash, Medieval Mayhem** | The eight levels open with four players once a memory card has unlocked them, and ran for two minutes each with random buttons |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **Memory card** | The game writes a saved game, and reads it back after a new start. In this test a script filled the save in the memory and asked for it: the game's own save screen, in Adventure mode, was not seen |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Four players** | One multitap in port 1, already plugged in: all four controllers reach the game |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The original speed of the European disc, measured during 30 minutes of battles |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | No gap in the four levels of Crate Crush, a minute each, on the real sound device of a MacBook Pro M1 with the volume at zero, nor in 30 minutes of battles on a Mac mini M4 with a test device in place of the speakers; the level of the menu's music was compared with a second model of the console's sound chip |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | All five, from the menus to a battle |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD textures** | Off by default. One switch in the launcher makes them on your computer from your own disc, in 2 to 4 minutes |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **16:9** | Off by default. More of the arena at both sides; faces, texts and the boxes of the menus keep their shape |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **With an `.sbi`** | Adventure mode, its save screen and the other mini-games: **not tested yet** |

This is an **early version**. A script played it on macOS (Apple Silicon), and the first seconds of a Crate Crush battle on a Windows 11 PC
(Core i5-6500, Intel HD Graphics 530; speed and sound were not measured there); no person has played it yet, and a real controller is not
tested. [ROADMAP.md](ROADMAP.md) lists every check and what comes next. Tell us how far you get:
[open an issue](https://github.com/BenGlut/CrashBashRecomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | Built from the kit on a Windows 11 PC; a battle started and played for a few seconds | Built automatically, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/CrashBashRecomp/releases/latest)**. Unzip yours into a folder of
its own, for example `Documents/CrashBash`. To update a game that is installed already, see the end of step 4.

### 2. Have your disc image ready

You need the **European (PAL) disc, SCES-02834**, as a `.cue` file with its `.bin` file. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive. If your tool also makes an **`.sbi`** file, keep it in the same folder, with
the same name as the `.cue`: `My disc.cue`, `My disc.bin`, `My disc.sbi`.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04** (tried on a fresh one with the kit of Micro Machines V3: installed, built and started):

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Crash_Bash`** (`Crash_Bash.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: about **2 minutes** on an M4 Mac, **4 minutes** on an M1. The folder grows to about 0.7 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

"**SBI File: Missing**" in that window, and a message "**Missing SBI**" when the game starts, mean that a part of the game does not run: see the top of
this page. Click OK and play.

To reach it: choose your language with **Cross** (`X` on the keyboard), then **Battle Mode**, the number of players, the characters, and
**Crate Crush**, the first arena.

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Crash_Bash`**: the window names the
version it found. Click **Generate & rebuild…** again; your saves, settings, mods and HD textures stay. It works
in a folder that you moved or renamed, too.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/CrashBash
> ```

## Four players

The multitap is already plugged into port 1, as the game wants it. In the launcher, open the tabs **Player 1** to **Player 4** and give each
player their own controller. With fewer players, the game plays the other characters.

## Controls

The buttons of the original pad, on the keyboard. The game shows them before each battle:

| Pad | Key | In Crate Crush |
|:---:|:---:|---|
| D-pad | Arrow keys | Move; choose in the menus |
| Circle | `S` | Pick up a crate, press again to throw it |
| Square | `Z` | Kick a crate |
| Cross | `X` | Jump; confirm in the menus |
| Triangle | `A` | Back |
| Start | `Enter` | Skip the first screens |

Throw or kick crates at the others. A **TNT** crate counts down once it is kicked or picked up; do not touch the green **Nitro** crates. Fruit
gives health back. The last one standing wins the round, or the one with the most health when the time is up.

Every key can be changed in the launcher.

## HD textures and 16:9

Two options of the launcher, under **MODS**. Both are off until you turn them on, and neither needs the `.sbi` file.

<p align="center"><img src="docs/screenshots/hd-pair.jpg" alt="The same moment twice: on the left the textures of the disc, on the right the HD textures" width="880"></p>
<p align="center"><sub>The same moment of a battle at 4x. Left: the textures of the disc. Right: HD textures.</sub></p>

**HD Textures (from your disc)** draws the textures of the menus, characters and arenas 4 times larger. They are made on your computer, from your own disc: none is in the kit.
The two full-screen pictures of the start (Sony, Universal) are made too.

1. Turn the switch on and wait for the progress bar: about **2 minutes** on an M4 Mac, **4 minutes** on an M1, once. It needs about 210 MB of disk.
2. Click **▶ PLAY**.

Two passes make them. The first rounds the outlines. The second is an AI, [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN): the launcher downloads it once
from its own page (about 50 MB) and runs it on your computer. It needs a graphics card with Vulkan or Metal; without one, the first pass is used alone. You can also
untick **Pass 2** before you turn the switch on. HD textures need OpenGL and an internal resolution of 4x or more, which are the kit's own settings.

**Widescreen 16:9** shows more of the arena at both sides. Faces, health bars, timer, texts, and the frames and portraits of the menus keep their shape.
The two full-screen pictures of the start stay in 4:3, with a black band at each side.

With both on, 30 minutes of battles ran at the original speed on a Mac mini M4, and each of the four levels for a minute on a MacBook Pro M1, without a gap in the sound. The game takes at most
about 860 MB of memory with HD textures and 350 MB without, in the menus and the four levels of Crate Crush; playing the four levels a second time took no more.

Both were looked at in the menus and in all levels of Crate Crush, Crash Dash and Medieval Mayhem. In 16:9 the scenery of some levels ends before the edge of the
picture: black or pale corners in three levels of Crash Dash and Medieval Mayhem, black sides in a fourth. The mini-games that need the `.sbi` were not seen.

## Troubleshooting

<details>
<summary><b>"The .sbi file is missing", and the game closes</b></summary>

Your disc image has no `.sbi` file, and you chose a part of the game that the copy protection scrambles: Adventure mode, Polar Push, Pogo
Pandemonium, Ballistix or Tank Wars. Start the game again and choose Crate Crush. With an `.sbi` made from your own disc beside the `.cue`, tell us
[how far you get](https://github.com/BenGlut/CrashBashRecomp/issues).
</details>

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European version, SCES-02834, is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder, with their
names unchanged.
</details>

<details>
<summary><b>"No module named 'tomli'" (or 'tomllib'), or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>Can I save?</b></summary>

The save screen is in Adventure mode, which needs the `.sbi`: it was not seen yet. The game does write to the memory card and read it back. Without the `.sbi`, a card that
holds a saved game of the European version is still of use: in Battle mode, on a locked level, press **Circle** and the levels won in that game open. The memory cards are files in the folder you
unzipped: in `saves`, or in `build-release/saves` if you changed settings in the setup window.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/CrashBashRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/CrashBashRecomp
```

```bash
cd CrashBashRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Crash_Bash
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then compiled for your
computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). [NOTES.md](NOTES.md) explains how the disc, the
fifteen parts of the game, the multitap and the copy protection work.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `aot/` | Configuration of the game, list of its functions, recipe of its parts |
| `tools/` | Checks, the scripts that play the game, measures; `tools/assets/` makes the HD textures |
| `mods/` | The switches of the launcher: HD textures, 16:9, the message about the `.sbi` |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`ROADMAP.md`](ROADMAP.md), [`CHANGELOG.md`](CHANGELOG.md) | How the game works; what was tested and what comes next; what each version brought |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[crash_bash_decomp](https://github.com/jake-r-r-w/crash_bash_decomp)** by jake-r-r-w (MIT): names and facts of the game's code, and the
  layout of its textures.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** by Xintao Wang and others (BSD-3-Clause): the second pass of the HD textures.
- Two other projects on this game were read for facts, and no code was taken from them:
  [psx-crash-bash](https://github.com/SomeoneIsWorking/psx-crash-bash) and [BashRecomp](https://github.com/NyperYuhgard/BashRecomp).

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Crash Bash. Names and pictures belong to their owners.
No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
