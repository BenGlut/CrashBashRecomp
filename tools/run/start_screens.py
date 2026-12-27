#!/usr/bin/env python3
"""start_screens.py <folder> [last frame] [all] [each=1055-1075]: the screens from power-on to the language list, without a button pressed: which upload lies on display, and whether it is
still whole. Any build; the HD pack must be on, because the engine follows uploads only then.
  GAME_HD=work/hd/pass1 IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/start_screens.py logs/start
One line at each change: the display's place and size, then the upload under its first pixel (hash, size, the part still untouched, 1 = in the pack). 20 frames later the high-resolution picture, and what the window shows (its shape in 16:9).
all: a picture every 4 frames too, in <folder>/all, to look at the fades one by one. each: these frames one at a time and at normal speed, <frame>-shown.png: what the window shows, which a player sees; the
other pictures are taken between two images, so an upload that has just arrived can stand there before the image that replaces it."""
import sys
from steps import *
D = os.path.abspath(sys.argv[1]); LAST = int(sys.argv[2]) if len(sys.argv) > 2 else 2200; ALL = 'all' in sys.argv[3:]; EACH = next(([int(n) for n in a[5:].split('-')] for a in sys.argv if a.startswith('each=')), None); os.makedirs(D + '/all' * ALL, exist_ok=True); was = None; due = {}
def step(n): r = call('step', frames=n, wait=True); r.get('ok') or sys.exit(f'FAILED: step: {r}')
call('pause'); call('turbo', enabled=1)
while frame() < LAST:
    d = call('gpu_state'); place = d['display_x'], d['display_y'], d['width'], d['height']; u = call('hd_uploads', x=place[0], y=place[1])
    if not u.get('ok'): sys.exit(f'FAILED: hd_uploads: {u}')
    on = [(v['hash'], v['w'], v['h'], tuple(v['rect']), v['in_pack']) for v in u['uploads']]; now = place, d['depth'], d['disabled'], tuple(on)
    if now != was: print(f'frame {frame()}: display {place} depth {d["depth"]} {"off" if d["disabled"] else "on"}  uploads {on}', flush=True); due[frame() + 20] = on
    was = now
    if EACH and EACH[0] - 4 <= frame() < EACH[1]:
        call('turbo', enabled=0)
        while frame() < EACH[1]:
            step(1); u = call('hd_uploads', x=place[0], y=place[1])['uploads']; n = call('hd_textures').get('displayed_pictures')
            picture(f'{D}/{frame():05d}-shown.png'); print(f'  frame {frame()}: HD pictures shown so far {n}, uploads on display {[v["hash"] for v in u]}', flush=True)
        call('turbo', enabled=1); continue
    step(4)
    if ALL and not d['disabled']: call('screenshot_hires', path=f'{D}/all/{frame():05d}.png')
    for f in [f for f in due if f <= frame()]:
        if due.pop(f) and not d['disabled']: call('screenshot_hires', path=f'{D}/{frame():05d}.png'); picture(f'{D}/{frame():05d}-window.png')
r = call('hd_textures'); print({k: r.get(k) for k in ('draw_queries', 'matched_draws', 'applied_draws', 'displayed_pictures')}); print('ROUTE OK: start screens')
