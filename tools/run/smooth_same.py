#!/usr/bin/env python3
"""smooth_same.py <folder>: study of 50 pictures a second. The way of tour.py to a battle with four players, then the same buttons for 20 s. It keeps the count of
the game's steps and the whole memory at three moments, and 60 pictures in a row. Run it with GAME_SMOOTH=1 and twice without, then compare the folders."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
D = os.path.abspath(sys.argv[1]); ARENA = next((int(a) for a in sys.argv[2:] if a.isdigit()), 0); os.makedirs(D, exist_ok=True); HD = bool(os.environ.get('GAME_HD'))
def ok(r, what):
    if not r.get('ok'): sys.exit(f'FAILED: {what}: {r}')
    return r
now = {p: NONE for p in range(1, 5)}
def step(n):
    while n > 0: k = min(n, 200); ok(call('step', frames=k, buttons=hex(now[1]), port=1, wait=True), 'step'); n -= k
def hold(keys, port=1):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    now[port] = b; ok(call('set_input', port=port, buttons=hex(b), connected=1), 'pad')
def tap(keys, port=1, after=20): hold(keys, port); step(6); hold('', port); step(after)
last = {}
def stop(name):
    global last; r = call('hd_textures') if HD else {}; f = frame(); part = {k: r.get(k, 0) - last.get(k, 0) for k in ('draw_queries', 'matched_draws', 'applied_draws')}
    ok(call('screenshot_hires', path=f'{D}/{name}.png'), 'picture'); last = r
    n = part['draw_queries']; print(f'{name:12s} frame {f}' + (f"  {part['matched_draws']} of {n} draws matched ({100 * part['matched_draws'] / max(n, 1):.1f} %), {part['applied_draws']} replaced" if HD else ''), flush=True)
ok(call('pause'), 'pause')
if frame() > 300: sys.exit(f'FAILED: paused too late, frame {frame()}')
for p in range(1, 5): hold('', p)
ok(call('turbo', enabled=1), 'turbo'); step(300 - frame()); step(2000); pass; tap('DOWN', after=60); tap('CROSS', after=700); pass
tap('DOWN', after=60); tap('CROSS', after=200)
for _ in range(3): tap('DOWN')
step(60); tap('CROSS', after=400); pass
for p in range(1, 5): tap('CROSS', p)
step(300); pass
for _ in range(ARENA): tap('DOWN', after=40)
for n in (200, 200, 900): tap('CROSS', after=n)
pass
for n in (60,) * 7 + (400,): tap('CROSS', after=n)               # up to six pages of explanations; one press too many is a jump
if u32(0x8009DB24) != 0x8004EA64 + 8 * 1089: stop('failed'); sys.exit('FAILED: this is not Crate Crush')

COUNT = 0x8005D274; a, f = u32(COUNT), frame()
def keep(n):
    with open(f'{D}/ram{n}.bin', 'wb') as out:
        for at in range(0x80000000, 0x80200000, 0x4000): out.write(ram(at, 0x4000))
    print(f'moment {n}: frame {frame()}, {u32(COUNT) - a} steps in {frame() - f} VBlanks', flush=True)
keep(0)
for i in range(60): step(1); ok(call('screenshot_file', path=f'{D}/p{i:02d}.png'), 'picture')
keep(1); WAYS = ('UP', 'RIGHT+CROSS', 'LEFT', 'DOWN+SQUARE', 'RIGHT+CIRCLE', 'UP+LEFT', 'DOWN+CROSS')
for k in range(24):
    for p in range(1, 5): hold(WAYS[(k * 3 + p * 5) % 7], p)
    step(40)
    if k == 11: keep(2)
keep(3); report(); print('SAME OK')
