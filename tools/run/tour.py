#!/usr/bin/env python3
"""tour.py <folder> [arena 0 to 3] [lang=0 to 4] [dump] [clock] [options] [results] [gold]: menus, characters, then one level of Crate Crush with four players, always the same pictures: every step is counted in frames
from the start, so a run with the HD pack and one without show the same moments. At each stop: a picture, and what the engine replaced of what it drew since the last stop.
  GAME_HD=remote/hd/pass1 IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/tour.py logs/tour/hd 0
dump: also what the game drew, texture by texture, in the pack's folder dumps/ (tools/run/hd_seen.py reads it; never in a commit). clock: twelve more pictures, six frames apart.
level=5,0 to 6,3: a level of Crash Dash or Medieval Mayhem in place of Crate Crush; they are locked, so GAME_CARDS has to name a folder with the card that card.py save made. play=<seconds>:
it then goes on with random buttons, counted every 1500 frames. adventure: the game's own load screen first (Adventure mode, load a game), and back.
prims: with each picture the drawing packets of the game's two lists, in drawing order, <name>.json: [address, layer, words]. menus: stop after the choice of the arena.
options: the screen of the options too; boxes, with options: also its music and pad screens, and the pause of the battle; second: one second of it and one after it, every picture, pause-00.png to 49; pauses: its other screens. results: the battle goes on to the golden cup, counted every 1500 frames; gold: from two cups each, written into the memory, so that the next one won is the golden one. count=<file>: the draws of each stop, for docs/hd-coverage.json."""
import json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
D = os.path.abspath(sys.argv[1]); ARENA = next((int(a) for a in sys.argv[2:] if a.isdigit()), 0); os.makedirs(D, exist_ok=True); HD = bool(os.environ.get('GAME_HD')); LANG = next((int(a[5:]) for a in sys.argv if a.startswith('lang=')), 1)
def ok(r, what):
    if not r.get('ok'): sys.exit(f'FAILED: {what}: {r}')
    return r
LEVEL = next(([int(x) for x in a[6:].split(',')] for a in sys.argv if a.startswith('level=')), None); PLAY = next((int(a[5:]) for a in sys.argv if a.startswith('play=')), 0)
PART = 1089 if not LEVEL else 1084 if LEVEL[0] == 5 else (1081, 1080, 1079, 1077)[LEVEL[1]]
now = {p: NONE for p in range(1, 5)}
def step(n):
    while n > 0: k = min(n, 200); ok(call('step', frames=k, buttons=hex(now[1]), port=1, wait=True), 'step'); n -= k
def hold(keys, port=1):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    now[port] = b; ok(call('set_input', port=port, buttons=hex(b), connected=1), 'pad')
def tap(keys, port=1, after=20): hold(keys, port); step(6); hold('', port); step(after)
last = {}; seen = {}
def stop(name):
    global last; r = call('hd_textures') if HD else {}; f = frame(); part = {k: r.get(k, 0) - last.get(k, 0) for k in ('draw_queries', 'matched_draws', 'applied_draws')}
    ok(call('screenshot_hires', path=f'{D}/{name}.png'), 'picture'); last = r
    n = part['draw_queries']; seen[name] = [part['matched_draws'], n]; print(f'{name:12s} frame {f}' + (f"  {part['matched_draws']} of {n} draws matched ({100 * part['matched_draws'] / max(n, 1):.1f} %), {part['applied_draws']} replaced" if HD else ''), flush=True)
if 'prims' in sys.argv:                            # read in the game's memory, as crashbash_widescreen.c sees and changes them
    usual = stop
    def packets(ram, a):
        """one list: 4096 heads, drawn from the last to the first; the packets lie anywhere in the memory"""
        import struct
        out = []; at = (a & 0x1FFFFF) + 0x3FFC; low = at - 0x3FFC; layer = 4095
        for _ in range(60000):                     # not for ever: a list the game is still making can come back on itself
            if low <= at < low + 0x4000: layer = (at - low) // 4
            tag, = struct.unpack_from('<I', ram, at); n = tag >> 24
            if n: out.append([hex(0x80000000 | at), layer, ['%08x' % v for v in struct.unpack_from('<%dI' % n, ram, at + 4)]])
            at = tag & 0x1FFFFC
            if tag & 0xFFFFFF == 0xFFFFFF or at > 0x1FFF00: break
        return out
    def ram(): return bytes.fromhex(ok(call('read_ram', addr='0x80000000', len=0x200000), 'read_ram')['hex'])
    def stop(name): usual(name); m = ram(); json.dump([packets(m, a) for a in (0x8005D374, 0x8005D374 + 16396)], open(f'{D}/{name}.json', 'w'))
ok(call('pause'), 'pause')
if frame() > 300: sys.exit(f'FAILED: paused too late, frame {frame()}')
for p in range(1, 5): hold('', p)
if 'dump' in sys.argv: ok(call('hd_textures', dump=1), 'dump')
ok(call('turbo', enabled=1), 'turbo'); step(300 - frame()); step(2000); stop('language')
for _ in range(LANG): tap('DOWN', after=60)
if not LANG: step(66)
tap('CROSS', after=700); stop('menu')
if 'options' in sys.argv:
    for _ in range(3): tap('DOWN', after=60)
    tap('CROSS', after=400); stop('options')
    if 'boxes' in sys.argv:
        tap('CROSS', after=300); stop('music'); tap('TRIANGLE', after=300); tap('DOWN', after=60); tap('CROSS', after=300); stop('pad'); tap('TRIANGLE', after=300)
    tap('TRIANGLE', after=400)
    for _ in range(3): tap('UP', after=60)
    stop('menu again')
if 'adventure' in sys.argv:
    tap('CROSS', after=200); stop('adventure'); tap('DOWN', after=60); tap('CROSS', after=400); stop('load a game')
    for k in ('RIGHT', 'DOWN', 'LEFT', 'UP'): tap(k, after=30)
    stop('load slots'); tap('TRIANGLE', after=400); tap('TRIANGLE', after=400); stop('menu after load')
tap('DOWN', after=60); tap('CROSS', after=200)
for _ in range(3): tap('DOWN')
step(60); tap('CROSS', after=400); stop('characters')
for p in range(1, 5): tap('CROSS', p)
step(300); stop('arenas')
if 'menus' in sys.argv: report(); sys.exit(print('TOUR OK'))
for _ in range(LEVEL[0] if LEVEL else 0): tap('RIGHT', after=60)
for _ in range(LEVEL[1] if LEVEL else ARENA): tap('DOWN', after=60 if LEVEL else 40)
if LEVEL: stop('locked'); tap('CIRCLE', after=100); stop('unlocked')
for n in (200, 200, 900): tap('CROSS', after=n)
stop('explained')
for n in (60,) * 7 + (400,): tap('CROSS', after=n)               # up to six pages of explanations; one press too many is a jump
if u32(0x8009DB24) != 0x8004EA64 + 8 * PART: stop('failed'); sys.exit('FAILED: this is not the level that was chosen')
stop('battle1')
for k in range(2, 5):
    for keys, port in (('UP', 1), ('RIGHT+CROSS', 2), ('LEFT', 3), ('DOWN+SQUARE', 4)): hold(keys, port)
    step(60)
    for keys, port in (('RIGHT+CIRCLE', 1), ('UP', 2), ('DOWN+CROSS', 3), ('LEFT', 4)): hold(keys, port)
    step(90); stop(f'battle{k}')
if PLAY:
    rng = random.Random(3)
    for k in range(1, PLAY + 1):
        for p in range(1, 5): hold(rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+CIRCLE', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'DOWN+SQUARE', 'CROSS']), p)
        step(50)
        if k % 30 == 0: stop(f'play {k} s')
    [hold('', p) for p in range(1, 5)]
def second(name): [(step(1), ok(call('screenshot_hires', path=f'{D}/{name}-{k:02d}.png'), 'picture')) for k in range(50 if 'second' in sys.argv else 0)]
if 'boxes' in sys.argv:
    [hold('', p) for p in range(1, 5)]; tap('START', after=100); stop('pause'); second('pause'); tap('START', after=60); stop('after'); second('after')
if 'pauses' in sys.argv:                           # every screen of the pause; TRIANGLE goes back
    def go(*keys): [tap(k, after=30) for k in keys]
    tap('START', after=60); go('DOWN', 'DOWN', 'CROSS'); stop('pause options'); go('CROSS'); stop('pause sound'); go('TRIANGLE', 'DOWN', 'CROSS'); stop('pause pad'); go('TRIANGLE', 'TRIANGLE')
    stop('pause back'); go('DOWN', 'DOWN', 'DOWN', 'CROSS'); stop('pause leave'); go('TRIANGLE', *['DOWN'] * 4, 'CROSS'); stop('pause quit'); go('TRIANGLE', 'DOWN', 'CROSS'); stop('pause rules')
    go(*['CROSS'] * 8); stop('after rules')
if 'results' in sys.argv:
    cups = lambda: list(ram(0x8005C4BC, 4)); r = random.Random(3); left = 9
    if 'gold' in sys.argv: [ok(call('write_ram', addr=hex(0x8005C4BC + p), val='0x2'), 'cups') for p in range(4)]; print('cups written', cups())
    for k in range(1, 700 if 'gold' in sys.argv else 200):
        for p in range(1, 5): hold(r.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+CIRCLE', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'DOWN+SQUARE']) if max(cups()) < 3 else '', p)
        step(50 if max(cups()) < 3 else 150)
        if max(cups()) == 3: left -= 1; stop(f'golden cup {9 - left}')
        elif k % 30 == 0: stop(f'round, frame {frame()}'); print('  cups', cups())
        if not left: break
    else: print('no golden cup')
r = call('hd_textures') if HD else {}; print({k: v for k, v in r.items() if k not in ('id', 'ok', 'root')})
if 'clock' in sys.argv:
    for k in range(12): step(6); ok(call('screenshot_hires', path=f'{D}/clock{k:02d}.png'), 'picture')
print('counted by the mods:', {c['name']: c['count'] for c in call('mod_counters').get('counters', [])})
[open(a[6:], 'w').write(json.dumps(seen)) for a in sys.argv if a.startswith('count=')]
report(); print('TOUR OK')
