# Rules for this repository

Crash Bash (Europe, SCES-02834) translated to native code with psxrecomp. [NOTES.md](NOTES.md) explains the game and holds the commands,
[CHANGELOG.md](CHANGELOG.md) what each version brought.

- **Nothing leaves this computer yet**: no public repository, no push, no message, before the owner's yes.
- **No game data**, BIOS, disc image, `.sbi` file, memory capture or extracted texture in any commit, kit or issue. Pictures of the running game are fine.
- **The copy protection is not removed.** No key, no patch, no ready-made `.sbi` here: see NOTES.md.
- **Never edit generated code.** A correction goes in the configuration, then a mod, then the framework. Before a framework fix, look for an
  open pull request that already does it, and keep its author's name.
- **Say what was measured**, on which system, and what was not tested. "Played" means played; a kit that was only built and checked is "built".
- **One branch, one layout**: `main` has the kit layout (`CMakeLists.txt`, `codegen_setup.c`), and kits are made from it.
- `MAX_PLAYERS` stays at 5 or more: below, psxrecomp leaves the multitap out without a message.
- Other projects: crash_bash_decomp is MIT, used with credit. psx-crash-bash (GPL-3.0) and BashRecomp (no licence): facts only, no code.
- Heavy jobs (generate, build, any run of the game) go through `tools/heavy_lock.sh`, one at a time. Debug port 4373. Runs are silent.
- Commits by BenGlut with the GitHub noreply address, no co-author line. Before a commit is shared: `python3 tools/checks.py`, and
  `python3 tools/study/make_overlay_recipe.py --check` after a change of `aot/overlays.json`.
- `tools/checks.py`, `tools/hooks/pre-push`, `.github/workflows/checks.yml` and `.github/ISSUE_TEMPLATE/` are copies from
  BenGlut/DragonBallFinalBoutRecomp: ask for changes there.

## The public site

`site/game.toml` holds this game's facts for the players' site. The game is not on the site before its first release. When a change alters
anything a player sees or does, update that file in the same commit, with what was measured and on which system. Never put game data, a place
to download games, a private address, or the name of a tool used to write this project in it.
