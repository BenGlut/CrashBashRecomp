#!/usr/bin/env python3
"""card.py save | load [arena,level] | menu: the memory card, as far as it can be tried without the .sbi file. Use a card folder of its own: GAME_CARDS=work/cards tools/run/run.sh ...
Exit 0 = seen in the game's memory.

save  main menu, card in slot 1. The save screen itself is in Adventure mode, which needs the .sbi, so this script does what that screen does: it puts the game's state in slot 1 of
      the save (with every level of Battle mode marked as won, to have something to load) and asks for the save. Finding the card, the file, its title, its sum and the writing are
      the game's own code.
load  a new start of the program with that card. The game reads it by itself; then, with buttons only: Battle mode, four players, a locked arena, CIRCLE ("unlock the levels of
      the memory card"), CROSS, and the battle has to open.
menu  the same card in the game's own load screen: Adventure mode, load a game, first slot. The state that was saved has to be the game's state again. The game then
      goes to the title: the state that "save" copies was taken in the main menu. A save made in Adventure mode would go there, and ask for the .sbi.
Names and layout: card.c of crash_bash_decomp (MIT). The European game's save is 8 bytes longer for each slot; addresses read in its code, see NOTES.md."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
GOAL = sys.argv[1] if len(sys.argv) > 1 else ''; WANT = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '5,0').split(',')]
if GOAL not in ('save', 'load', 'menu'): sys.exit(__doc__)
MENU, LANGUAGE, TEXT, MAIN, PLAYERS, FRANCAIS, TABLE, LOADED = 0x8009D980, 0x8004EA28, 0x8009FFD8, 0x800BBDB8, 0x800BBDCC, 0x800B37D0, 0x8004EA64, 0x8009DB24     # NOTES.md
STATE, SIZE, WON = 0x8005C3F0, 0x194, 0xEC                        # the game's state; a byte for each level at WON: won in Adventure mode
STATUS, REQUEST, DELAY, SAVE, SUM = 0x80066DA4, 0x80066DA8, 0x80068DAC, 0x80066DAC, 0x80066DAC + 0x87C     # card.c; status: 2 read, 0x10 a save is there, 0x20 room for one
SLOT = SAVE + 0x200; ARENAS = 0x800BD510                          # 7 records {levels, count}; a level: {1 open or 2 to be won, number, ...} of 16 bytes
def poke(a, data):                                                # up to 1,024 bytes between two pictures of the game
    for i in range(0, len(data), 1024):
        r = call('write_bulk', addr=hex(a + i), hex=bytes(data[i:i + 1024]).hex())
        if not r.get('ok'): fail(f'write: {r}')
def word(n): return n.to_bytes(4, 'little')
def status(): return u32(STATUS)
def slots(): return ram(SLOT, 4 * (SIZE + 8))
def total(b): return sum(int.from_bytes(b[i:i + 4], 'little') for i in range(0, len(b), 4)) & 0xFFFFFFFF
def levels():
    out = []
    for i in range(7):
        p, n = u32(ARENAS + 8 * i), u32(ARENAS + 8 * i + 4); out.append([(u32(p + 16 * k), u32(p + 16 * k + 4)) for k in range(n)])
    return out
for p in range(1, 5): put(p)
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START')
press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(200)
if u32(LANGUAGE) != 1: fail('the game is not in French')
print('card status', hex(status())); L = levels(); print('levels {1 open, 2 to be won}, number:', L)
KEEP = f'{W}/logs/card-saved.json'
if GOAL == 'save':
    if not status() & 2 or not status() & 0x30: fail('the game finds no card, or a card without room')
    state = bytearray(ram(STATE, SIZE))
    for a in L:
        for kind, k in a:
            if kind == 2: state[WON + k] = 1
    poke(SLOT, bytes([1, 0, 0, 0, 0, 0, 0, 0]) + state); poke(STATUS, word(status() | 0x80) + word(1)); poke(DELAY, word(1))      # the end is card_save(): status, request, then the wait, which counts down all the time
    for _ in range(200):
        frames(5)
        if u32(REQUEST) == 0: break
    else: fail(f'the save does not end: status {hex(status())}')
    if status() != 0x12: fail(f'status {hex(status())} after the save')
    b = slots(); json.dump({'slots': b.hex(), 'sum': u32(SUM)}, open(KEEP, 'w')); shot('saved')
    print('saved: sum', hex(u32(SUM)), 'right' if u32(SUM) == total(ram(SAVE + 0x200, 0x670)) else fail('the sum is wrong')); print('CARD OK: save'); sys.exit(0)
old = json.load(open(KEEP))
if not status() & 0x10: fail(f'the game does not find the save: status {hex(status())}')
if slots().hex() != old['slots'] or u32(SUM) != old['sum']: fail('the save that was read is not the one that was written')
print('the game read the save back: four slots the same, sum the same')
if GOAL == 'menu':
    want = bytes.fromhex(old['slots'])[8:8 + SIZE][WON:WON + 0x21]; got = lambda: ram(STATE + WON, 0x21)
    press('CROSS', after=200); shot('adventure'); press('DOWN', after=60); press('CROSS', after=300); shot('load-a-game')
    if got() == want: fail('the state is there before the choice')
    press('CROSS', after=1)
    for _ in range(300):
        try:
            if got() == want: print('CROSS: the game has the saved levels again'); break
        except (OSError, ValueError, KeyError): fail('the game closed before the state was seen')
        frames(1)
    else: fail('the saved state never came back')
    try:
        for i in range(12): frames(60); shot(f'after-{i}')
    except (OSError, ValueError, KeyError, SystemExit) as e: fail(f'the program closed: {type(e).__name__}')
    print('CARD OK: menu'); sys.exit(0)
press('DOWN'); reach('players', lambda: u32(MENU) == PLAYERS, 'CROSS')
for _ in range(3): press('DOWN')
press('CROSS', after=250)
for p in range(1, 5): press('CROSS', p, after=40)
frames(250); shot('arenas'); a, l = WANT; kind, number = L[a][l]
for _ in range(a): press('RIGHT', after=60)
for _ in range(l): press('DOWN', after=60)
shot('locked'); won = lambda: ram(STATE + WON + number, 1)[0]; print('level', WANT, 'kind', kind, 'number', number, 'won before:', won())
if kind != 2 or won(): fail('this level is not locked')
press('CIRCLE', after=100); shot('unlocked')
if not won(): fail('CIRCLE did not take the level from the card')
print('won after CIRCLE:', won()); before = u32(LOADED)
reach('battle', lambda: u32(LOADED) != before, 'CROSS', patience=200); part = (u32(LOADED) - TABLE) // 8; print('part of the game:', part)
for i in range(6): press('CROSS', after=300); shot(f'battle-{i}')
report(); print('CARD OK: load, part', part)
