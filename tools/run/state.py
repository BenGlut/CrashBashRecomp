#!/usr/bin/env python3
"""state.py save|load: does a state saved by an older version still load? Same GAME_CARDS folder for both (the engine keeps the states beside the memory cards).
  GAME_CARDS=work/oldstate tools/run/run.sh <older built folder> tools/run/state.py save     a battle of Crate Crush, slot 3
  GAME_CARDS=work/oldstate tools/run/run.sh <newer built folder> tools/run/state.py load     from the language list straight into that battle, then two minutes of random buttons
Exit 0 = the battle is there again, goes on at full speed and meets no unknown code. The pictures "saved-after" and "loaded" have to be compared by eye."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
GOAL = sys.argv[1] if len(sys.argv) > 1 else ''
if GOAL not in ('save', 'load'): sys.exit(__doc__)
TABLE, LOADED, MENU, TEXT, CUPS, MAIN, PLAYERS, FRANCAIS = 0x8004EA64, 0x8009DB24, 0x8009D980, 0x8009FFD8, 0x8005C4BC, 0x800BBDB8, 0x800BBDCC, 0x800B37D0     # NOTES.md
bash = lambda: u32(LOADED) == TABLE + 8 * 1089
def slot(op):
    r = call('savestate', op=op, slot=3)
    if not r.get('ok'): fail(f'state {op}: {r}')
    for _ in range(40):
        frames(2)
        if not call('savestate_status').get('pending'): return print(op, call('savestate_status'))
    fail(f'state {op} never done')
def play(seconds):
    rng = random.Random(1); t = time.time(); f = frame()
    while time.time() - t < seconds:
        for p in range(1, 5): put(p, rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'CROSS', 'SQUARE', 'CIRCLE']))
        frames(20)
    for p in range(1, 5): put(p)
    return (frame() - f) / (time.time() - t)
for p in range(1, 5): put(p)
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START')
if GOAL == 'save':
    press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(100); press('DOWN'); reach('players', lambda: u32(MENU) == PLAYERS, 'CROSS')
    for _ in range(3): press('DOWN')
    press('CROSS', after=250)
    for p in range(1, 5): press('CROSS', p, after=40)
    frames(250); [press('CROSS', after=250) for _ in range(2)]; reach('crate-crush', bash, 'CROSS', patience=200)
    for _ in range(8): press('CROSS', after=60)                    # the pages of explanations
    play(20); shot('saved'); slot('save'); shot('saved-after'); print('STATE OK: save'); sys.exit(0)
if bash(): fail('the battle is there before the state')
slot('load'); frames(10); shot('loaded')
if not bash(): fail('the battle did not come back')
v = play(120); shot('two-minutes-later'); print(f'{v:.2f} VBlanks a second')
if not bash(): fail('the game left the battle')
if v < 49: fail('slow')
report(); print('STATE OK: load')
