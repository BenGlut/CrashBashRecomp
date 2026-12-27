/* 16:9: asks the engine for a wider picture. How the sides are filled is set in game.toml, [widescreen]. Off unless the player turns the
 * mod on. The engine gives texts, the timer and the fruits their shape back (auto_ui_squash). The faces of the four players and their
 * health bars, the frames of the menus and the portraits lie in deeper layers, which it leaves alone: they are narrowed here, in the drawing
 * packets, just before they are drawn. */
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

/* A frame of the menus: five rectangles made one after the other, the inside, then its left, right, top and bottom edges. */
#define PIECE 44u
#define FRAMES 32
typedef struct { uint32_t at; int32_t left, right, top, bottom, in_left, in_right, twice_middle; int group, solid; } Frame;

static int piece(uint32_t p, int32_t x[2], int32_t y[2])
{
    if (psx_mod_read_word(p) >> 24 != 10u || psx_mod_read_word(p + 4) >> 24 != 0xE1u) return 0;
    const uint32_t op = psx_mod_read_word(p + 12) >> 24;
    if ((op & 0xFDu) != 0x38u || !rectangle(p + 16, 8)) return 0;
    x[0] = half(p + 16); x[1] = half(p + 24); y[0] = half(p + 18); y[1] = half(p + 34);
    return x[0] < x[1] && y[0] < y[1] ? (int)op : 0;
}

static int frame(uint32_t p, uint32_t end, Frame* f)
{
    int32_t x[5][2], y[5][2]; int op = 0;
    if (p + 5u * PIECE > end) return 0;
    for (uint32_t i = 0; i < 5; ++i) {
        const int o = piece(p + i * PIECE, x[i], y[i]);
        if (!o || (i && o != op)) return 0;
        op = o;
    }
    if (x[1][1] != x[0][0] || x[2][0] != x[0][1] || y[3][1] != y[0][0] || y[4][0] != y[0][1]) return 0;
    if (x[3][0] != x[1][0] || x[3][1] != x[2][1] || x[4][0] != x[1][0] || x[4][1] != x[2][1]) return 0;
    *f = (Frame){ p, x[1][0], x[2][1], y[3][0], y[4][1], x[0][0], x[0][1], 0, -1, op == 0x38 };
    return 1;
}

/* A letter (shaded) or a small picture, drawn dot for dot: as large as its texture. -> the bytes from one corner to the next, or 0 */
static uint32_t sprite(uint32_t p, uint32_t end, int32_t box[4])
{
    const uint32_t words = psx_mod_read_word(p) >> 24, step = words == 9u ? 8u : words == 12u ? 12u : 0u;
    if (!step || p + 4u + 4u * words > end || psx_mod_read_word(p + 4) >> 24 != (step == 8u ? 0x2Cu : 0x3Cu) || !rectangle(p + 8, step)) return 0;
    const uint32_t uv = psx_mod_read_word(p + 12), across = psx_mod_read_word(p + 12 + step), down = psx_mod_read_word(p + 12 + 2 * step);
    box[0] = half(p + 8); box[1] = half(p + 8 + step); box[2] = half(p + 10); box[3] = half(p + 10 + 2 * step);
    if (box[1] - box[0] < 7 || box[3] - box[2] < 7) return 0;
    return box[1] - box[0] == (int32_t)(across & 255u) - (int32_t)(uv & 255u) &&
           box[3] - box[2] == (int32_t)(down >> 8 & 255u) - (int32_t)(uv >> 8 & 255u) ? step : 0;
}

static int32_t closer(int32_t x, int32_t twice_middle)
{
    const int32_t d = 2 * x - twice_middle;
    return (twice_middle >> 1) + (d >= 0 ? (3 * d + 4) / 8 : -((4 - 3 * d) / 8));
}

/* The engine narrows the nearest layer that draws something, and a panel just behind it: not a second time what is narrowed here. */
static void settled(uint32_t command) { psx_mod_anchor_hud_primitive_projected(command - 4u, 0); }

static void narrow_frames(uint32_t first, uint32_t end)
{
    Frame f[FRAMES]; int n = 0;
    for (uint32_t p = first; p + 5u * PIECE <= end && n < FRAMES; p += 4)
        if (frame(p, end, &f[n])) { p += 5u * PIECE - 4; ++n; }
    if (!n) return;
    const int32_t width = (int32_t)psx_mod_display_width();
    /* Frames that touch are one group (the portraits, the column of levels), narrowed around its middle. A band that leaves the picture
     * is not narrowed: it has to reach the side. */
    for (int i = 0; i < n; ++i) if (f[i].left >= 0 && f[i].right <= width) f[i].group = i;
    for (int changed = 1; changed;) {
        changed = 0;
        for (int i = 0; i < n; ++i) for (int k = 0; k < n; ++k)
            if (f[i].group >= 0 && f[k].group >= 0 && f[k].group < f[i].group && f[i].left <= f[k].right && f[k].left <= f[i].right &&
                f[i].top <= f[k].bottom && f[k].top <= f[i].bottom) { f[i].group = f[k].group; changed = 1; }
    }
    for (int i = 0; i < n; ++i) {
        if (f[i].group < 0) continue;
        int32_t left = f[i].left, right = f[i].right;
        for (int k = 0; k < n; ++k) if (f[k].group == f[i].group) { if (f[k].left < left) left = f[k].left; if (f[k].right > right) right = f[k].right; }
        f[i].twice_middle = left + right;
        for (uint32_t c = 0; c < 20; ++c) {
            const uint32_t at = f[i].at + c / 4 * PIECE + 16 + c % 4 * 8;
            psx_mod_write_half(at, (uint16_t)closer(half(at), left + right));
        }
        psx_mod_counter_add("crash-bash.widescreen frames", 1);
    }
    /* A band that ends at a narrowed frame still ends there. */
    for (int i = 0; i < n; ++i) for (int k = 0; k < n && f[i].group < 0; ++k) {
        if (f[k].group < 0 || f[i].top > f[k].bottom || f[k].top > f[i].bottom) continue;
        const int before = f[i].left < 0 && f[i].right >= f[k].left && f[i].right <= f[k].in_left;
        if (!before && !(f[i].right > width && f[i].left <= f[k].right && f[i].left >= f[k].in_right)) continue;
        for (uint32_t c = 0; c < 20; ++c) {
            const uint32_t at = f[i].at + c / 4 * PIECE + 16 + c % 4 * 8; const int32_t x = half(at);
            if (before ? x >= f[i].in_right : x <= f[i].in_left) psx_mod_write_half(at, (uint16_t)closer(x, f[k].twice_middle));
        }
        break;
    }
    for (int i = 0; i < n; ++i) for (uint32_t c = 0; c < 5; ++c) settled(f[i].at + c * PIECE + 12);
    /* The window in which the 3D of a frame is drawn: the same place as its inside. */
    for (uint32_t p = first; p + 28u <= end; p += 4) {
        const uint32_t from = psx_mod_read_word(p + 4), to = psx_mod_read_word(p + 8);
        if (psx_mod_read_word(p) >> 24 != 6u || from >> 24 != 0xE3u || to >> 24 != 0xE4u) continue;
        for (int i = 0; i < n; ++i) {
            if (f[i].group < 0 || (int32_t)(from & 1023u) != f[i].in_left || (int32_t)(to & 1023u) + 1 != f[i].in_right) continue;
            psx_mod_write_word(p + 4, (from & ~1023u) | (uint32_t)closer(f[i].in_left, f[i].twice_middle));
            psx_mod_write_word(p + 8, (to & ~1023u) | (uint32_t)(closer(f[i].in_right, f[i].twice_middle) - 1));
            break;
        }
    }
    /* The pictures made just before the first frame of a solid group: the portraits, and the tags of the players over them. */
    for (int i = 0; i < n; ++i) {
        if (f[i].group != i || !f[i].solid) continue;
        for (uint32_t p = f[i].at - 40u; p >= first && p < end && psx_mod_read_word(p) >> 24 == 9u; p -= 40u) {
            if (psx_mod_read_word(p + 4) >> 24 != 0x2Cu || !rectangle(p + 8, 8)) break;
            for (uint32_t c = 0; c < 4; ++c) psx_mod_write_half(p + 8 + c * 8, (uint16_t)closer(half(p + 8 + c * 8), f[i].twice_middle));
            settled(p + 4);
            psx_mod_counter_add("crash-bash.widescreen portraits", 1);
        }
    }
    /* What lies in a box one can see through, letters, buttons, faces, is narrowed with it. Left to the engine, each word would keep its own
     * middle and leave the box. The scores of the pause go one dot under theirs. */
    int boxes = 0;
    for (int i = 0; i < n; ++i) boxes += f[i].group >= 0 && !f[i].solid;
    for (uint32_t p = first; boxes && p + 40u <= end; p += 4) {
        int32_t box[4]; const uint32_t step = sprite(p, end, box);
        if (!step) continue;
        for (int i = 0; i < n; ++i) {
            if (f[i].group < 0 || f[i].solid || box[0] < f[i].left || box[1] > f[i].right || box[2] < f[i].top - 4 || box[3] > f[i].bottom + 4) continue;
            for (uint32_t c = 0; c < 4; ++c) psx_mod_write_half(p + 8 + c * step, (uint16_t)closer(half(p + 8 + c * step), f[i].twice_middle));
            settled(p + 4);
            psx_mod_counter_add("crash-bash.widescreen box contents", 1);
            break;
        }
        p += 4 * (psx_mod_read_word(p) >> 24);           /* with the 4 of the loop: the next packet */
    }
}

static void before_flip(struct CPUState* cpu, uint32_t address)
{
    (void)cpu; (void)address;
    psx_mod_counter_add("crash-bash.widescreen pictures", 1);      /* read by the debug server: stays at nothing with the mod off */
    const uint32_t list = psx_mod_read_word(LIST);
    if (list < 0x80010000u || list > 0x801FBFF0u || (list & 3u)) return;
    uint32_t p = psx_mod_read_word(list + 0x4000u); const uint32_t end = psx_mod_read_word(list + 0x4008u);
    if (p < 0x80010000u || end > 0x80200000u || (p & 3u)) return;
    narrow_frames(p, end);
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
