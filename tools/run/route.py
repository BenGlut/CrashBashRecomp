#!/usr/bin/env python3
"""route.py title|battle|walk [seconds of the match]: drive the running game (port 4373) by what its memory says. Exit 0 = the goal was seen in memory.

title   French is chosen, the main menu is there, all four pads of the multitap reach the game one after the other
battle  the same, then Battle Mode, four players, Crate Crush in its first arena, played with random buttons on the four pads
walk    the same as battle, and the 2 MB of memory are kept now and then in logs/ram (never in a commit)

Pictures in logs/shots. Pressing until the memory says yes is in steps.py."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
GOAL = sys.argv[1] if len(sys.argv) > 1 else ''; LONG = float(sys.argv[2]) if len(sys.argv) > 2 else 300
if GOAL not in ('title', 'battle', 'walk'): sys.exit(__doc__)
TABLE, LOADED, SLOT, PADS, MENU, LANGUAGE, TEXT = 0x8004EA64, 0x8009DB24, 0x800B29B8, 0x800527F0, 0x8009D980, 0x8004EA28, 0x8009FFD8     # NOTES.md
MAIN, PLAYERS, FRANCAIS = 0x800BBDB8, 0x800BBDCC, 0x800B37D0      # MENU points to a menu (0 before the first); TEXT to the second line on the screen
NAMES = {848: 'polar', 1077: 'chase', 1078: 'n2o', 1079: 'bonk', 1080: 'dino', 1081: 'spin', 1082: 'hub', 1083: 'titles',
         1084: 'race', 1085: 'arkenoid', 1086: 'pogo', 1087: 'tank', 1088: 'papu', 1089: 'bash'}
def overlay():
    i, rest = divmod(u32(LOADED) - TABLE, 8)
    return None if rest or not 0 <= i < 1349 else NAMES.get(i, i)
def held(pad): return u32(PADS + 0x58 * pad + 0x40)
def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(ram(0x80000000 + a, 0x1000))

for p in range(1, 5): put(p)
print('video:', call('vblank_rate').get('video_standard'))
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START')
press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS')
frames(100); shot('main-menu'); say('language number', u32(LANGUAGE))
if u32(LANGUAGE) != 1: fail('the game is not in French')
found = {}                                                        # which pad of the debug server is which pad of the game?
for port in range(1, 5):
    rest = [held(p) for p in range(4)]; put(port, 'LEFT'); frames(15); now = [held(p) for p in range(4)]; put(port); frames(15)      # LEFT does nothing here
    for p in range(4):
        if now[p] != rest[p]: found[p] = port
if sorted(found) != [0, 1, 2, 3]: fail(f'only the pads {sorted(found)} of 0 to 3 reach the game; packet {ram(0x80065674, 34).hex()}')
print('FOUR PADS reach the game:', found, flush=True); one = found[0]
f, t = frame(), time.time(); time.sleep(5); print(f'speed: {(frame() - f) / (time.time() - t):.1f} VBlanks a second,', call('vblank_rate')['video_standard'])
if GOAL == 'title': report(); print('ROUTE OK: title'); sys.exit(0)

press('DOWN', one); reach('players', lambda: u32(MENU) == PLAYERS, 'CROSS', port=one)
for _ in range(3): press('DOWN', one)
shot('four-players'); press('CROSS', one, after=250); shot('characters')
for p in range(4): press('CROSS', found[p], after=40)
frames(250); shot('arena')
reach('crate-crush', lambda: overlay() == 'bash', 'CROSS', port=one, patience=200)       # arena, kind of battle, number of cups
if GOAL == 'walk': dump('match-0')
rng = random.Random(1); t0 = time.time(); f0 = frame(); n = 0; last = 0
while time.time() - t0 < LONG and overlay() == 'bash':
    for p in range(4): put(found[p], rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+RIGHT', 'DOWN+LEFT', 'CROSS', 'SQUARE', 'CIRCLE', 'UP+CROSS']))
    frames(rng.randint(6, 24))
    if time.time() - last > 10:
        last = time.time(); n += 1; shot(f'match-{n}'); say('match', f'{(frame() - f0) / (time.time() - t0):.2f} VBlanks a second, slot id {u32(SLOT):#x}')
        if GOAL == 'walk': dump(f'match-{n}')
for p in range(1, 5): put(p)
done = overlay() != 'bash'; frames(200); shot('end'); say('overlay', overlay(), '| the battle', 'was played to its end' if done else 'was not finished')
if GOAL == 'battle' and not done: fail(f'no winner after {LONG:.0f} s')
report(); print('ROUTE OK:', GOAL)
