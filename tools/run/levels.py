#!/usr/bin/env python3
"""levels.py [seconds in each level] [rounds] [speed] [won]: the four levels of Crate Crush in one session of the game, and what its memory does.
  GAME_HD=work/hd/pass2 GAME_WIDE=1 IR=4x tools/run/run.sh build-release tools/run/levels.py 180 2
They are the levels the game opens without an .sbi. A saved state of the menu that chooses the level brings the script back to it: no picture is
forgotten by the program, only the console's memory goes back. Random buttons on the four pads. Pictures in logs/shots, readings of macOS's vmmap,
heap and footprint at the end of each level in logs/mem (they stop the game for a moment: no speed or sound measured in that run counts).
speed: no memory is read; for each level the speed, the sound gaps and the seconds of sound that the device read.
won: also the eight levels of Crash Dash and Medieval Mayhem. They are locked, so GAME_CARDS has to name a folder with the card that card.py save made.
Exit 0 = every level was reached, all look different, no code was met that nobody translated."""
import os, random, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
LONG = float(sys.argv[1]) if len(sys.argv) > 1 else 180; ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 2; SPEED = 'speed' in sys.argv[3:]
TABLE, LOADED, MENU, TEXT, CUPS = 0x8004EA64, 0x8009DB24, 0x8009D980, 0x8009FFD8, 0x8005C4BC          # NOTES.md
MAIN, PLAYERS, FRANCAIS, BASH = 0x800BBDB8, 0x800BBDCC, 0x800B37D0, 1089
MEM = f'{W}/logs/mem'; os.makedirs(MEM, exist_ok=True); [os.remove(f'{MEM}/{f}') for f in os.listdir(MEM)]
PID = subprocess.run(['lsof', '-t', '-nP', '-iTCP:4373', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()[0]
ALL = [(0, n, BASH, f'Crate Crush {n + 1}') for n in range(4)]              # arena, level, part of the game, name
if 'won' in sys.argv[3:]: ALL += [(5, n, 1084, f'Crash Dash {n + 1}') for n in range(4)] + [(6, n, p, f'Medieval Mayhem {n + 1}') for n, p in enumerate((1081, 1080, 1079, 1077))]
out = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
def sound(): a = call('audio_stats'); h = a['taps'][2]; return a['out']['underruns'], h['frames'] / h['rate']
def memory():                                    # what ps shows, and what the Activity Monitor shows (with the graphics memory), in MB
    m = re.search(r'phys_footprint: +([\d.]+) ([KMG])B', out('footprint', PID)); k = dict(K=1 / 1024, M=1, G=1024)
    return int(out('ps', '-o', 'rss=', '-p', PID)) // 1024, round(float(m[1]) * k[m[2]]) if m else None
def probe(name):
    if SPEED: return
    for tool, a in (('vmmap', ['-summary']), ('heap', ['-s']), ('footprint', [])): open(f'{MEM}/{name}-{tool}.txt', 'w').write(out(tool, *a, PID))
def slot(op):
    r = call('savestate', op=op, slot=1)
    if not r.get('ok'): fail(f'state {op}: {r}')
    for _ in range(20):
        frames(5)
        if not call('savestate_status').get('pending'): return
    fail(f'state {op} never done: {call("savestate_status")}')
def hd(): return {k: v for k, v in call('hd_textures').items() if isinstance(v, (int, float)) and k != 'id'}

def offsets():                                   # the drawing offsets in force (GP0 E5), read 60 times over about two seconds: {offset: times}
    seen = {}
    for _ in range(60): o = tuple(call('gpu_state')['draw_offset']); seen[o] = seen.get(o, 0) + 1; time.sleep(0.03)
    return seen

for p in range(1, 5): put(p)
reach('language', lambda: u32(TEXT) == FRANCAIS, 'START'); press('DOWN'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(100)
press('DOWN'); reach('players', lambda: u32(MENU) == PLAYERS, 'CROSS')
for _ in range(3): press('DOWN')
press('CROSS', after=250)
for p in range(1, 5): press('CROSS', p, after=40)
frames(250); shot('choose-level'); slot('save'); print('memory in the menu', memory(), 'HD', hd(), 'drawing offsets', offsets(), flush=True); probe('0-menu')
rng = random.Random(1); looks = {}; top = [0, 0]; t0 = time.time()
for r in range(ROUNDS):
    for level, (arena, line, part, name) in enumerate(ALL):
        bash = lambda: u32(LOADED) == TABLE + 8 * part
        if r or level: slot('load'); frames(30)
        for _ in range(arena): press('RIGHT', after=60)
        for _ in range(line): press('DOWN', after=40)
        if arena: press('CIRCLE', after=100)                                    # takes the won level from the memory card
        shot(f'{r + 1}-{level + 1}-chosen')
        for _ in range(2): press('CROSS', after=250)
        for _ in range(0 if arena else 2): press('LEFT')                                        # two cups win the battle, the fewest the game offers
        reach(f'level-{level + 1}', bash, 'CROSS', patience=200); t = last = time.time(); seen = 0; f0 = frame(); g0, s0 = sound()
        while time.time() - t < LONG:
            if not bash(): fail(f'{name}: the game left the battle')
            for p in range(1, 5): put(p, rng.choice(['UP', 'DOWN', 'LEFT', 'RIGHT', 'UP+LEFT', 'DOWN+RIGHT', 'UP+RIGHT', 'DOWN+LEFT', 'CROSS', 'SQUARE', 'CIRCLE', 'UP+CROSS']))
            frames(rng.randint(6, 24))
            if not arena and max(ram(CUPS, 4)) >= 2:                                         # won: only Cross, other buttons could leave
                for p in range(1, 5): put(p)
                for _ in range(40):
                    if not bash() or not any(ram(CUPS, 4)): break
                    press('CROSS', after=100)
            if time.time() - last > 30:
                last = time.time(); m = (0, 0) if SPEED else memory(); top = [max(a, b or 0) for a, b in zip(top, m)]; seen += 1
                if not SPEED: say(f'round {r + 1} level {level + 1}, {(last - t0) / 60:.1f} min: {m[0]} MB in ps, {m[1]} MB footprint')
                if seen == (2 if LONG >= 90 else 1):
                    p = shot(f'{r + 1}-{level + 1}-played'); looks.setdefault(level, pixels(p))
        if SPEED:
            d = time.time() - t; v = (frame() - f0) / d; g, s = sound(); say(f'SPEED {name}: {v:.2f} VBlanks a second in {d:.0f} s, sound gaps {g - g0}, {s - s0:.0f} s of sound read')
            if s - s0 < 0.97 * d: fail('the device did not read the sound: its gaps say nothing')
        for p in range(1, 5): put(p)
        probe(f'{r + 1}-level{level + 1}'); print('HD', hd(), 'drawing offsets', offsets(), flush=True)
print(f'HIGHEST: {top[0]} MB in ps, {top[1]} MB footprint, {ROUNDS} rounds of the levels, {(time.time() - t0) / 60:.0f} minutes'); report()
for a in range(len(ALL)):
    for b in range(a):
        if same(looks[a], looks[b], 0.3): fail(f'levels {b + 1} and {a + 1} look the same')
print('ROUTE OK: levels')
