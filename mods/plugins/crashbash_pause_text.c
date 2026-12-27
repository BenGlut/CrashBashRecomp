/* The texts of the pause (package crash-bash.pause-text, always on). The game writes them at the start of its work on a picture, before it has
 * chosen the drawing list of that picture: they go into the list it has just sent. The console was still drawing that list, so they were seen.
 * Here a list is drawn whole at the moment it is sent, and they came too late. So the place where they go moves to the next list as soon as
 * the present one is sent. This only writes that one pointer. */
#include <stdint.h>
#include "cpu_state.h"
#include "mod_plugins.h"

#define FN_FLIP 0x80027060u           /* ends a picture: sends the drawing list, then takes the other one and empties it */
#define LIST 0x8005D270u              /* the list in work */
#define SCREEN 0x8005D27Cu            /* 0: nothing to show yet, the list is not sent */
#define PLACE 0x80057FA8u             /* where flat texts and pictures go: a head of one of the two lists */
#define FIRST 0x8005D374u             /* the two lists, 4096 heads each */
#define SIZE 0x400Cu

static void before_flip(struct CPUState* cpu, uint32_t address)
{
    (void)cpu; (void)address;
    const uint32_t list = psx_mod_read_word(LIST), place = psx_mod_read_word(PLACE);
    if (!psx_mod_read_word(SCREEN) || (list != FIRST && list != FIRST + SIZE) || place < list || place >= list + 0x4000u) return;
    psx_mod_write_word(PLACE, list == FIRST ? place + SIZE : place - SIZE);
    psx_mod_counter_add("crash-bash.pause text", 1);
}

static void activate(void) {}

PSX_MOD_CONSTRUCTOR(crashbash_register_pause_text)
{
    (void)psx_mod_register_activation_plugin("crash-bash.pause-text", activate);
    (void)psx_mod_register_function_entry_plugin("crash-bash.pause-text", FN_FLIP, before_flip);
}
