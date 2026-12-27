#!/usr/bin/env python3
"""tournament.py [cups]: Tournament mode, Crate Crush, four players with random buttons, to its end. No .sbi file is needed for it. Pictures in logs/shots.
cups: at the start of each level two cups each are written into the memory, so that the next one won wins the level; without it every cup is won (long)."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
MENU, TEXT, MAIN, FRANCAIS, TABLE, LOADED, CUPS = 0x8009D980, 0x8009FFD8, 0x800BBDB8, 0x800B37D0, 0x8004EA64, 0x8009DB24, 0x8005C4BC     # NOTES.md
part = lambda: (u32(LOADED) - TABLE) // 8; cups = lambda: list(ram(CUPS, 4)); level = lambda: list(ram(0x8005C426, 2))      # arena and level in the game's state
for p in range(1, 5): put(p)
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START'); press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(100)
for _ in range(2): press('DOWN', after=40)
press('CROSS', after=200)
for _ in range(3): press('DOWN')
press('CROSS', after=300)
for p in range(1, 5): press('CROSS', p, after=40)
frames(250); shot('tournaments'); press('CROSS', after=200); shot('options')
reach('crate-crush', lambda: part() == 1089, 'CROSS', patience=200); rng = random.Random(1); seen = []; end = time.time() + 1500; written = None; k = 0
while time.time() < end:
    now, c = part(), cups()
    if not seen or seen[-1] != (now, *level()): seen.append((now, *level())); say('part, arena, level', seen[-1], 'cups', c); shot(f'level-{len(seen)}'); written = None
    if now == 1083 and len(seen) > 1: break                       # back in the menus
    if 'cups' in sys.argv and now == 1089 and max(c) == 1 and written is None: written = seen[-1]; [call('write_ram', addr=hex(CUPS + p), val='0x2') for p in range(4)]; say('two cups each written')
    if max(c) >= 3:
        for p in range(1, 5): put(p)
        frames(200); shot('won'); press('CROSS', after=60); continue
    for p in range(1, 5): put(p, rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+CIRCLE', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'DOWN+SQUARE', 'CROSS']))
    frames(30); k += 1
    if k % 60 == 0: shot('play'); say('cups', c)
else: fail(f'the tournament did not end: {seen}')
frames(200); shot('after'); print('levels seen:', seen); report(); print('TOURNAMENT OK')
