/* 16:9: asks the engine for a wider picture. How the sides are filled is set in game.toml, [widescreen]. Off unless the player turns the
 * mod on. The engine gives texts, the timer and the fruits their shape back (auto_ui_squash). The faces of the four players and their
 * health bars lie in a deeper layer, which it leaves alone: they are narrowed here, in the drawing packets, just before they are drawn. */
#include <stdint.h>
#include "cpu_state.h"
#include "mod_plugins.h"

#define FN_FLIP 0x80027060u           /* ends a picture: sends the drawing list, then waits */
#define LIST 0x8005D270u              /* the picture in work: 4096 list heads, +0x4000 its first packet, +0x4008 the next free one */
#define FACE_W 63
#define FRUIT_X 6                     /* middle of the fruit, from the left of the face: a group is narrowed around it, so its parts stay together */

static int32_t half(uint32_t a) { return (int16_t)psx_mod_read_half(a); }

/* Four corners, left and right in turn, step bytes apart: is it a rectangle? */
static int rectangle(uint32_t at, uint32_t step)
{
    return half(at) == half(at + 2 * step) && half(at + step) == half(at + 3 * step) &&
           half(at + 2) == half(at + step + 2) && half(at + 2 * step + 2) == half(at + 3 * step + 2);
}

static void narrow(uint32_t at, uint32_t step, int32_t middle)
{
    for (int i = 0; i < 4; ++i, at += step) {
        const int32_t x = (half(at) - middle) * 3;
        psx_mod_write_half(at, (uint16_t)(middle + (x >= 0 ? x + 2 : x - 2) / 4));
    }
}

/* A piece of a health bar: drawing mode, then a shaded rectangle under the face. */
static int bar(uint32_t p, uint32_t end, int32_t left, int32_t top)
{
    if (p + 44u > end || psx_mod_read_word(p) >> 24 != 10u || psx_mod_read_word(p + 4) >> 24 != 0xE1u) return 0;
    if (psx_mod_read_word(p + 12) >> 24 != 0x38u || !rectangle(p + 16, 8)) return 0;
    const int32_t x = half(p + 16), y = half(p + 18);
    return x >= left && x <= left + FACE_W + 20 && y >= top + 20 && y <= top + 44;
}

static void before_flip(struct CPUState* cpu, uint32_t address)
{
    (void)cpu; (void)address;
    psx_mod_counter_add("crash-bash.widescreen pictures", 1);      /* read by the debug server: stays at nothing with the mod off */
    const uint32_t list = psx_mod_read_word(LIST);
    if (list < 0x80010000u || list > 0x801FBFF0u || (list & 3u)) return;
    uint32_t p = psx_mod_read_word(list + 0x4000u); const uint32_t end = psx_mod_read_word(list + 0x4008u);
    if (p < 0x80010000u || end > 0x80200000u || (p & 3u)) return;
    /* A face is a textured rectangle of 64 x 32 followed at once by its bar. */
    for (; p + 84u <= end; p += 4) {
        if (psx_mod_read_word(p) >> 24 != 9u || psx_mod_read_word(p + 4) >> 24 != 0x2Cu || !rectangle(p + 8, 8)) continue;
        const int32_t left = half(p + 8), top = half(p + 10);
        if (half(p + 16) - left != FACE_W || !bar(p + 40, end, left, top)) continue;
        narrow(p + 8, 8, left + FRUIT_X);
        for (p += 40; bar(p, end, left, top); p += 44) narrow(p + 16, 8, left + FRUIT_X);
        p -= 4;
        psx_mod_counter_add("crash-bash.widescreen faces", 1);
    }
}

static void activate(void) { (void)psx_mod_set_fixed_display_aspect(16, 9); }

PSX_MOD_CONSTRUCTOR(crashbash_register_widescreen)
{
    (void)psx_mod_register_activation_plugin("crash-bash.widescreen", activate);
    (void)psx_mod_register_function_entry_plugin("crash-bash.widescreen", FN_FLIP, before_flip);
}
