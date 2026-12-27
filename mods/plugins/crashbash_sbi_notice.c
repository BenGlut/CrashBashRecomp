/* A message when a part of the game cannot run because the .sbi file of the disc is missing (package crash-bash.sbi-notice).
 *
 * The disc is protected with LibCrypt. Without its subchannel data five parts of the game stay scrambled: they hang while they
 * load, or stop the program without a word (NOTES.md, "Copy protection"). This plugin only reads: the engine keeps a pointer to the table
 * entry of the part it loads. When that part is one of the five and the drive has no .sbi, it says so and closes the game as the window's
 * close button does. It neither touches the protection nor gives a value for it. */
#include <SDL3/SDL.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#include "cdrom.h"
#include "mod_plugins.h"

#define FILE_TABLE  0x8004EA64u /* 1,349 pairs {sector, size} */
#define PART_ENTRY  0x8009DB24u /* address of the pair of the part in the slot */

#define TITLES 1083u /* the menus of all modes */
#define HUB    1082u /* warp rooms and credits. Chosen in the menus: Adventure mode. Loaded after a battle: the end of a Tournament */

static const struct { uint32_t part; const char *name; } k_parts[] = {
    {HUB, "Adventure mode"}, {848u, "Polar Push"}, {1086u, "Pogo Pandemonium"}, {1085u, "Ballistix"}, {1087u, "Tank Wars"},
};
static int s_told;
static uint32_t s_before; /* the part that was in the slot before */

static void start(void) { s_told = 0; s_before = 0; }

static void tell_missing(const char *name)
{
    char text[768];
    SDL_Event quit;
    SDL_Window **windows;
    int count = 0, hidden;
    snprintf(text, sizeof text,
             "%s needs the .sbi file of your disc, and there is none beside your .cue file.\n\n"
             "This disc is copy protected. Without that file these run: Crate Crush, in Battle Mode and as a Tournament up to its last cup; and in "
             "Battle Mode Crash Dash and Medieval Mayhem, if your memory card holds a saved game with these levels won. "
             "The game closes now: start it again to play them.\n\nREADME.md explains it.", name);
    fprintf(stderr, "crash-bash: %s\n", text);
    fflush(stderr);
    windows = SDL_GetWindows(&count);
    /* A test runs with a hidden window: nobody could click. CRASHBASH_NOTICE_BOX=1 opens the box all the same (tools/run/sbi_notice.sh). */
    hidden = (!windows || count == 0 || (SDL_GetWindowFlags(windows[0]) & SDL_WINDOW_HIDDEN) != 0) && !getenv("CRASHBASH_NOTICE_BOX");
    if (!hidden && !SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_WARNING, "Crash Bash: the .sbi file is missing", text, NULL))
        fprintf(stderr, "crash-bash: no message box: %s\n", SDL_GetError());
    SDL_free(windows);
    SDL_zero(quit);
    quit.type = SDL_EVENT_QUIT;
    SDL_PushEvent(&quit);
}

static void vblank(void)
{
    uint32_t entry, i;
    if (s_told || !psx_mod_game_started() || cdrom_has_sbi()) return;
    entry = psx_mod_read_word(PART_ENTRY);
    for (i = 0; i < sizeof k_parts / sizeof k_parts[0]; i++)
        if (entry == FILE_TABLE + 8u * k_parts[i].part) {
            s_told = 1;
            tell_missing(k_parts[i].part == HUB && s_before && s_before != FILE_TABLE + 8u * TITLES ? "The end of the Tournament" : k_parts[i].name);
            return;
        }
    s_before = entry;
}

PSX_MOD_CONSTRUCTOR(crashbash_sbi_notice_register)
{
    psx_mod_register_activation_plugin("crash-bash.sbi-notice", start);
    psx_mod_register_vblank_plugin("crash-bash.sbi-notice", vblank);
}
