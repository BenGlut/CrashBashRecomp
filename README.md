# Crash Bash Recompiled

The European Crash Bash (SCES-02834) of the PlayStation, translated to native code with [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**State: nothing was built or played yet.** The project folder, the settings and the study of the disc are ready. [NOTES.md](NOTES.md) has the
facts and the commands, [CHANGELOG.md](CHANGELOG.md) the versions.

First goal: the unmodified game reaches its title menus, then one mini-game with four players.

## What it needs

- Your own European disc as CUE/BIN. No game data is in this repository, and none can be asked for here.
- For Adventure mode and four of the mini-games, probably also the disc's `.sbi` file (its copy protection), made from the same disc. The
  reason is in the [notes](NOTES.md#copy-protection-libcrypt). Not tested yet.

## Licence and thanks

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. psxrecomp and recomp-ui keep their own licences.
Names and facts of the game's code come from [crash_bash_decomp](https://github.com/jake-r-r-w/crash_bash_decomp) (MIT).

Unofficial fan project. Crash Bash belongs to its owners.
