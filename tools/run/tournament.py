#!/usr/bin/env python3
"""tournament.py [cups]: Tournament mode, Crate Crush, four players with random buttons, to its end. No .sbi file is needed for it. Pictures in logs/shots.
cups: at the start of each level two cups each are written into the memory, so that the next one won wins the level; without it every cup is won (long)."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
MENU, TEXT, MAIN, FRANCAIS, TABLE, LOADED, CUPS = 0x8009D980, 0x8009FFD8, 0x800BBDB8, 0x800B37D0, 0x8004EA64, 0x8009DB24, 0x8005C4BC     # NOTES.md
part = lambda: (u32(LOADED) - TABLE) // 8; cups = lambda: list(ram(CUPS, 4))
for p in range(1, 5): put(p)
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START'); press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(100)
for _ in range(2): press('DOWN', after=40)
press('CROSS', after=200)
for _ in range(3): press('DOWN')
press('CROSS', after=300)
for p in range(1, 5): press('CROSS', p, after=40)
frames(250); shot('tournaments'); press('CROSS', after=200); shot('options')
reach('crate-crush', lambda: part() == 1089, 'CROSS', patience=200); rng = random.Random(1); won = 0; wins = []; written = False; end = time.time() + 2400; k = 0
while time.time() < end:                                          # the cups go back to 0 when the next level starts; the menus are loaded again at the end
    now, c = part(), cups()
    if now != 1089: say('part', now, 'after', won, 'levels won'); break
    if max(c) >= 3:
        for p in range(1, 5): put(p)
        won += 1; wins.append(c); say('level', won, 'won, cups', c); shot(f'level-{won}-won'); written = False; stop = time.time() + 60
        while part() == 1089 and max(cups()) >= 3 and time.time() < stop: press('CROSS', after=60)
        shot('next'); continue
    if 'cups' in sys.argv and max(c) == 1 and not written: written = True; [call('write_ram', addr=hex(CUPS + p), val='0x2') for p in range(4)]; say('two cups each written')
    for p in range(1, 5): put(p, rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+CIRCLE', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'DOWN+SQUARE', 'CROSS']))
    frames(30); k += 1
    if k % 60 == 0: shot('play'); say('cups', c)
else: fail(f'the tournament did not end: {wins}')
for i in range(6): frames(200); shot(f'after-{i}')
if won < 4: fail(f'only {won} levels won')
 print('cups at the end of each level:', wins); report(); print('TOURNAMENT OK')
