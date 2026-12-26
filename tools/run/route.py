#!/usr/bin/env python3
"""route.py title|battle [seconds]: drive the running game (port 4373) by what its memory says. Exit 0 = the goal was seen in memory.

title   the first language is taken, the main menu (Select Game Type) is there, and all four pads of the multitap reach the game, one after the other
battle  the same, then Battle Mode, four players, Crate Crush

The menus after the main menu are pressed through, not read yet. Every step leaves a picture in logs/shots."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
GOAL = sys.argv[1] if len(sys.argv) > 1 else 'title'; LIMIT = float(sys.argv[2]) if len(sys.argv) > 2 else 150
if GOAL not in ('title', 'battle'): sys.exit(__doc__)
TABLE, LOADED, SLOT, PADS, MENU = 0x8004EA64, 0x8009DB24, 0x800B29B8, 0x800527F0, 0x8009D980      # NOTES.md, "Code" and "Multitap"
MAIN, PLAYERS = 0x800BBDB8, 0x800BBDCC                                          # what MENU points to; 0 before the first menu
NAMES = {848: 'polar', 1077: 'chase', 1078: 'n2o', 1079: 'bonk', 1080: 'dino', 1081: 'spin', 1082: 'hub', 1083: 'titles',
         1084: 'race', 1085: 'arkenoid', 1086: 'pogo', 1087: 'tank', 1088: 'papu', 1089: 'bash'}
NONE, START, CROSS, DOWN, LEFT = 0xFFFF, 0xFFF7, 0xBFFF, 0xFFBF, 0xFF7F           # active low
def u32(a): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(a), len=4)['hex']), 'little')
def overlay():
    p = u32(LOADED); i, rest = divmod(p - TABLE, 8)
    return None if rest or not 0 <= i < 1349 else NAMES.get(i, i)
def held(pad): return u32(PADS + 0x58 * pad + 0x40)
def put(port, b):                                                              # the pad stays plugged in: a missing one opens a warning
    r = call('set_input', port=port, buttons=hex(b), connected=1)
    if not r.get('ok'): sys.exit(f'FAILED: pad {port}: {r}')
def press(b, port=1): put(port, b); frames(6); put(port, NONE); frames(30)
shots = 0
def shot(n):
    global shots; shots += 1; picture(f'{W}/logs/shots/{GOAL}-{shots:02d}-{n}.png')
def fail(why):
    shot('failed'); print('packet of port 1:', call('read_ram', addr='0x80065674', len=34).get('hex'), '| pads:', call('sio_state'))
    print('FAILED:', why, '| overlay', overlay(), '| slot id', hex(u32(SLOT)), '| menu', hex(u32(MENU))); print(call('dispatch_stats')); sys.exit(1)

for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
for port in range(1, 5): put(port, NONE)
print('video:', call('vblank_rate')); t0 = time.time(); seen = None
n = 0
while time.time() - t0 < LIMIT:                                                # legal screen, logos, language: START, then CROSS (takes the first language)
    m = u32(MENU)
    if m != seen: print(f'{time.time() - t0:6.1f}s frame={call("frame")["frame"]} overlay {overlay()} menu {m:#x}', flush=True); seen = m
    if m == MAIN: break
    if m: fail('another menu came first')
    if n % 4 == 0: shot('way')
    press((START, CROSS)[n % 2], 1); n += 1
else: fail('the main menu never came')
frames(150); shot('main-menu'); print('MAIN MENU: look at logs/shots', flush=True)
print('packet of port 1:', call('read_ram', addr='0x80065674', len=34).get('hex'))

rest = [held(p) for p in range(4)]; found = {}                                 # which pad of the debug server is which pad of the game?
for port in range(1, 5):
    put(port, LEFT); frames(15); now = [held(p) for p in range(4)]; put(port, NONE); frames(15)      # LEFT does nothing in a vertical menu
    for p in range(4):
        if now[p] != rest[p]: found[p] = port
    print(f'debug port {port}: held {[hex(x) for x in now]}')
print('game pad -> debug port:', found, '| multitap:', call('sio_state'))
if sorted(found) != [0, 1, 2, 3]: fail(f'only the pads {sorted(found)} of 0 to 3 reach the game')
print('FOUR PADS reach the game', flush=True); one = found[0]
a = call('audio_wav', path=f'{W}/logs/title.wav'); print('sound:', a, call('audio_stats')); f, t = call('frame')['frame'], time.time(); time.sleep(5)
print(f'speed: {(call("frame")["frame"] - f) / (time.time() - t):.1f} VBlanks a second;', call('vblank_rate')['video_standard'])
print('unknown dispatches:', call('dispatch_stats')); print('code run by the interpreter:', call('dirty_ram_stats'))
if GOAL == 'title': print('ROUTE OK'); sys.exit(0)

def step(name, *buttons):
    for port, b in buttons: press(b, port)
    frames(50); shot(name); print(f'{name}: overlay {overlay()}', flush=True)
step('battle-mode', (one, DOWN), (one, CROSS)); step('four-players', *[(one, DOWN)] * 3, (one, CROSS))
step('characters', *[(found[p], CROSS) for p in range(4)])
while time.time() - t0 < LIMIT and overlay() != 'bash': step('go-on', (one, CROSS))
if overlay() != 'bash': fail('Crate Crush was not loaded')
frames(500); shot('crate-crush'); f, t = call('frame')['frame'], time.time(); time.sleep(5)
print(f'CRATE CRUSH loaded, id {u32(SLOT):#x}; {(call("frame")["frame"] - f) / (time.time() - t):.1f} VBlanks a second')
print('code run by the interpreter:', call('dirty_ram_stats')); print('unknown dispatches:', call('dispatch_stats')); print('ROUTE OK')
