#!/usr/bin/env python3
"""route.py title|battle|soak|sound|walk [seconds of the match]: drive the running game (port 4373) by what its memory says. Exit 0 = the goal was seen in memory.

title   French is chosen, the main menu is there, all four pads of the multitap reach the game one after the other
battle  the same, then Battle Mode, four players, Crate Crush in its first arena, played with random buttons on the four pads until one has the two cups that win it
soak    the same for the whole time, one battle after the other; fails when a half minute is slow, has a sound gap or meets unknown code
sound   the same as soak with the volume at 0 in settings.toml: stops at the first sample that is not silent, fails when the sound device drops or misses any
walk    the same as battle, and the 2 MB of memory are kept now and then in logs/ram (never in a commit)

Pictures in logs/shots. Pressing until the memory says yes is in steps.py."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
GOAL = sys.argv[1] if len(sys.argv) > 1 else ''; LONG = float(sys.argv[2]) if len(sys.argv) > 2 else 1200
if GOAL not in ('title', 'battle', 'soak', 'sound', 'walk'): sys.exit(__doc__)
TABLE, LOADED, SLOT, PADS, MENU, LANGUAGE, TEXT, CUPS = 0x8004EA64, 0x8009DB24, 0x800B29B8, 0x800527F0, 0x8009D980, 0x8004EA28, 0x8009FFD8, 0x8005C4BC     # NOTES.md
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

def memory():                                                     # megabytes of the game's program
    import subprocess; pid = subprocess.run(['lsof', '-t', '-nP', '-iTCP:4373', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()
    return int(subprocess.run(['ps', '-o', 'rss=', '-p', pid[0]], capture_output=True, text=True).stdout or 0) // 1024 if pid else 0
FLIPS = 0x8005D274                                                # one more for each new picture
for p in range(1, 5): put(p)
def loud():
    if GOAL == 'sound' and call('audio_stats')['taps'][2]['nonzero']: sys.exit('FAILED: the sound is not silent')
loud(); print('video:', call('vblank_rate').get('video_standard'))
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
if GOAL in ('battle', 'soak', 'sound'):                                    # fewer cups to win: four random players are equal, most rounds are a draw
    for _ in range(2): press('CROSS', one, after=250)             # arena, kind of battle
    for _ in range(2): press('LEFT', one)                        # two is the fewest the game offers
    shot('cups-to-win')
reach('crate-crush', lambda: overlay() == 'bash', 'CROSS', port=one, patience=200)       # arena, kind of battle, number of cups
if GOAL == 'walk': dump('match-0')
NEED = 2 if GOAL in ('battle', 'soak', 'sound') else 3; rng = random.Random(1); t0 = last = time.time(); f0 = f1 = frame(); p1 = u32(FLIPS); n = 0; bad = []; won = [0] * 4; battles = 0; gaps = lambda: call('audio_stats')['out'].get('underruns'); drops = lambda: call('audio_stats')['out']['overflow_drops']; g0, d0 = gaps(), drops(); h = call('audio_stats')['taps'][2]; h0 = h['frames'] / h['rate']
while time.time() - t0 < LONG and overlay() == 'bash':
    for p in range(4): put(found[p], rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+RIGHT', 'DOWN+LEFT', 'CROSS', 'SQUARE', 'CIRCLE', 'UP+CROSS']))
    loud(); frames(rng.randint(6, 24)); cups = list(ram(CUPS, 4))
    if cups != won:
        say('cups', cups)
        if max(cups) >= NEED:
            battles += 1
            for p in range(1, 5): put(p)
            for k in range(4): frames(150); shot(f'golden-cup-{k}')
            say('BATTLE WON by player', cups.index(max(cups)) + 1)
            if GOAL == 'battle': break
            for k in range(40):                                              # only Cross: other buttons could choose to leave in the menu that comes after the cup
                if overlay() != 'bash' or not any(ram(CUPS, 4)): break
                press('CROSS', one, after=100)
                if k < 4: shot(f'after-cup-{k}')
            cups = list(ram(CUPS, 4)); say('next battle', cups)
        elif not any(cups) and 0 < max(won) < NEED: fail(f'the cups went from {won} to 0 and no winner was seen')
        won = cups
    if time.time() - last > (30 if GOAL == 'soak' else 10):
        v = (frame() - f1) / (time.time() - last); new = (u32(FLIPS) - p1) / (time.time() - last); last, f1, p1 = time.time(), frame(), u32(FLIPS); n += 1; g = gaps(); say(f'match {v:.2f} VBlanks a second, {new:.1f} new pictures, {memory()} MB, sound gaps {g}, unknown code {call("dispatch_stats")["miss_total"]}')
        if v < 49: bad.append(f'{v:.1f} VBlanks a second at {last - t0:.0f} s')
        if g: bad.append(f'{g} sound gaps at {last - t0:.0f} s, {time.strftime("%Y-%m-%d %H:%M:%S")}')
        if GOAL != 'soak' or n % 4 == 0: shot(f'match-{n}')
        if GOAL == 'walk': dump(f'match-{n}')
for p in range(1, 5): put(p)
shot('end'); say(f'{(time.time() - t0) / 60:.1f} minutes, {(frame() - f0) / (time.time() - t0):.2f} VBlanks a second, battles won: {battles}, overlay {overlay()}'); report()
if GOAL == 'sound':
    g, d = gaps() - g0, drops() - d0; h = call('audio_stats')['taps'][2]; s = h['frames'] / h['rate'] - h0; print(f'sound device: {g} gaps, {d} samples dropped, {s:.0f} s of sound read in {time.time() - t0:.0f} s')
    if os.environ.get('SDL_AUDIODRIVER') == 'dummy': print('test device: it takes no sound as a real one does, so only silence was checked')
    else:
        if s < 0.97 * (time.time() - t0): fail('the device did not read the sound: its gaps say nothing')
        if g or d: fail('the sound device does not keep up')
if GOAL in ('soak', 'sound') and overlay() != 'bash': fail('the game left the battle')
if GOAL == 'soak' and bad: fail('; '.join(bad[:8]))
if GOAL == 'battle' and not battles: fail(f'no winner after {LONG:.0f} s')
print('ROUTE OK:', GOAL)
