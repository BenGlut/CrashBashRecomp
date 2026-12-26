#!/usr/bin/env python3
"""tour.py <folder> [arena 0 to 3] [lang=0 to 4] [dump] [clock]: menus, characters, then one level of Crate Crush with four players, always the same pictures: every step is counted in frames
from the start, so a run with the HD pack and one without show the same moments. At each stop: a picture, and what the engine replaced of what it drew since the last stop.
  GAME_HD=remote/hd/pass1 IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/tour.py logs/tour/hd 0
dump: also what the game drew, texture by texture, in the pack's folder dumps/ (tools/run/hd_seen.py reads it; never in a commit). clock: twelve more pictures, six frames apart."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
D = os.path.abspath(sys.argv[1]); ARENA = next((int(a) for a in sys.argv[2:] if a.isdigit()), 0); os.makedirs(D, exist_ok=True); HD = bool(os.environ.get('GAME_HD')); LANG = next((int(a[5:]) for a in sys.argv if a.startswith('lang=')), 1)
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
if 'dump' in sys.argv: ok(call('hd_textures', dump=1), 'dump')
ok(call('turbo', enabled=1), 'turbo'); step(300 - frame()); step(2000); stop('language')
for _ in range(LANG): tap('DOWN', after=60)
if not LANG: step(66)
tap('CROSS', after=700); stop('menu')
tap('DOWN', after=60); tap('CROSS', after=200)
for _ in range(3): tap('DOWN')
step(60); tap('CROSS', after=400); stop('characters')
for p in range(1, 5): tap('CROSS', p)
step(300); stop('arenas')
for _ in range(ARENA): tap('DOWN', after=40)
for n in (200, 200, 900): tap('CROSS', after=n)
stop('explained')
for n in (60,) * 7 + (400,): tap('CROSS', after=n)               # up to six pages of explanations; one press too many is a jump
if u32(0x8009DB24) != 0x8004EA64 + 8 * 1089: stop('failed'); sys.exit('FAILED: this is not Crate Crush')
stop('battle1')
for k in range(2, 5):
    for keys, port in (('UP', 1), ('RIGHT+CROSS', 2), ('LEFT', 3), ('DOWN+SQUARE', 4)): hold(keys, port)
    step(60)
    for keys, port in (('RIGHT+CIRCLE', 1), ('UP', 2), ('DOWN+CROSS', 3), ('LEFT', 4)): hold(keys, port)
    step(90); stop(f'battle{k}')
r = call('hd_textures') if HD else {}; print({k: v for k, v in r.items() if k not in ('id', 'ok', 'root')})
if 'clock' in sys.argv:
    for k in range(12): step(6); ok(call('screenshot_hires', path=f'{D}/clock{k:02d}.png'), 'picture')
print('counted by the mods:', {c['name']: c['count'] for c in call('mod_counters').get('counters', [])})
report(); print('TOUR OK')
