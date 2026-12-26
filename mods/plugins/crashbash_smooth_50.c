/* Study, not for a release: 50 pictures a second in Crate Crush. The game's main loop (0x80026E98) calls update, then render, and render ends with a wait of
 * two VBlanks. Here every second update is left out and each picture waits one VBlank: the game computes 25 steps a second as before and draws twice. */
#include "mod_plugins.h"
#include "cpu_state.h"

#define FN_UPDATE 0x800103CCu
#define FN_FLIP 0x80027060u           /* a0 = VBlanks from one picture to the next */
#define PICTURES 0x8005D274u          /* counts the flips; the update reads it */
#define LOADED 0x8009DB24u            /* the part of the disc table in the overlay slot */
#define BASH (0x8004EA64u + 8u * 1089u)

static int s_added, s_on;

static int update(struct CPUState* cpu, uint32_t address)
{
    (void)cpu; (void)address;
    s_on = psx_mod_read_word(LOADED) == BASH;
    if (s_on) psx_mod_set_guest_cycle_scale_gate(1);
    if (s_on && !s_added) {
        s_added = 1;
        psx_mod_write_word(PICTURES, psx_mod_read_word(PICTURES) - 1u);
        return 1;
    }
    s_added = 0;
    return 0;
}

static int flip(struct CPUState* cpu, uint32_t address)
{
    (void)address;
    psx_mod_set_guest_cycle_scale_gate(0);
    if (s_on && cpu->gpr[4] == 2u) cpu->gpr[4] = 1u;
    return 0;
}

static void activate(void)
{
    s_added = 1; s_on = 0;
    psx_mod_set_function_replacement(FN_UPDATE, update);
    psx_mod_set_function_replacement(FN_FLIP, flip);
}

PSX_MOD_CONSTRUCTOR(crashbash_register_smooth) { (void)psx_mod_register_activation_plugin("crash-bash.smooth-50", activate); }
