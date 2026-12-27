#!/usr/bin/env python3
"""tournament.py [cups]: Tournament mode, Crate Crush, four players with random buttons, to its last cup. Its ending needs the .sbi file: without it the game has to say so and close. Pictures in logs/shots.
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
reach('crate-crush', lambda: part() == 1089, 'CROSS', patience=200); rng = random.Random(1); won = 0; wins = []; end = time.time() + 2400; k = 0
while time.time() < end:                                          # the cups go back to 0 when the next level starts; the menus are loaded again at the end
    now, c = part(), cups()
    if now != 1089: say('part', now, 'after', won, 'levels won'); break
    if max(c) >= 3:
        for p in range(1, 5): put(p)
        won += 1; wins.append(c); say('level', won, 'won, cups', c); shot(f'level-{won}-won'); stop = time.time() + 60
        if won == 4: break                                        # the end is looked at without a button, below
        while part() == 1089 and max(cups()) >= 3 and time.time() < stop: press('CROSS', after=60)
        shot('next'); continue
    if 'cups' in sys.argv and max(c) < 2: [call('write_ram', addr=hex(CUPS + p), val='0x2') for p in range(4)]; say('two cups each written')
    for p in range(1, 5): put(p, rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+CIRCLE', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'DOWN+SQUARE', 'CROSS']))
    frames(30); k += 1
    if k % 60 == 0: shot('play'); say('cups', c)
else: fail(f'the tournament did not end: {wins}')
# The end. One button at a time, and only when nothing moved for 8 seconds: a CROSS too many would choose Adventure mode in the main menu.
if won < 4: fail(f'only {won} levels won')
seen = []; crosses = 0; still = time.time(); end = time.time() + 180
try:
    while time.time() < end:
        now = (part(), hex(u32(MENU)))
        if not seen or seen[-1] != now: seen.append(now); say('end: part, menu', now, 'CROSS pressed', crosses); shot(f'end-{now[0]}'); still = time.time()
        if now[1] == hex(MAIN): break
        if time.time() - still > 8: shot('end-still'); press('CROSS', after=2); crosses += 1; still = time.time()
        frames(5)
    shot('end')
except (OSError, KeyError, ValueError, SystemExit) as e: print('the program stopped at the end:', repr(e)[:200])
print('cups at the end of each level:', wins, '| the end:', seen, crosses, 'CROSS'); told = 'crash-bash: The end of the Tournament needs' in open(f'{W}/logs/game.log', errors='replace').read()
print('without the .sbi file: the message for the ending, and the game closed' if told else 'no message'); sys.exit(0 if seen and (told or seen[-1][1] == hex(MAIN)) else 'FAILED: no message and no main menu')
