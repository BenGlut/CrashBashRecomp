#!/usr/bin/env python3
"""film.py <folder> [seconds]: film one battle of Crate Crush, one player against three of the game's own: every guest picture (f0000.png and up, native
size), the sound of the same moment (sound.wav), stills, take.txt. Start it through run.sh with PSX_X_DEBUG_PAUSE=1.
Good play is searched: from a save state, two seconds at a time, many ways to move are tried at full speed and the best one is kept (own health up, the
others' down, read from the four bars on the screen, and much ground covered). Then the whole is played once picture by picture, and once more at a stretch for the sound.
The buttons are kept in inputs.txt. film.py <folder> of=<take>: no search, the buttons of that take from the save state it left (same program, same card folder).
arena=1 to 3: another level of Crate Crush than the first, Jungle Bash.
level=5,0 to 6,3: a level of Crash Dash or Medieval Mayhem; they are locked, so GAME_CARDS has to name a folder with the card that card.py save made. There the search looks only at
the ground covered: it does not know who is winning.
With IR=4x in front of run.sh: the same pictures at another resolution. STATE=1: the search again from the save state that is there."""
from concurrent.futures import ThreadPoolExecutor
import hashlib, os, random, struct, sys, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
ARENA = next((int(a[6:]) for a in sys.argv[2:] if a.startswith('arena=')), 0); OF = next((a[3:] for a in sys.argv[2:] if a.startswith('of=')), ''); IR = os.environ.get('IR', 'native'); SHOT = 'screenshot_file' if IR == 'native' else 'screenshot_hires'
D = os.path.abspath(sys.argv[1]); SEC = next((int(a) for a in sys.argv[2:] if a.isdigit()), 30); ST = D + '/stills'; os.makedirs(ST, exist_ok=True)
TABLE, LOADED, SLOT, MENU, TEXT, CUPS = 0x8004EA64, 0x8009DB24, 0x800B29B8, 0x8009D980, 0x8009FFD8, 0x8005C4BC; MAIN, PLAYERS, FRANCAIS = 0x800BBDB8, 0x800BBDCC, 0x800B37D0
LEVEL = next(([int(x) for x in a[6:].split(',')] for a in sys.argv if a.startswith('level=')), None)
PART = 1089 if not LEVEL else 1084 if LEVEL[0] == 5 else (1081, 1080, 1079, 1077)[LEVEL[1]]
bash = lambda: u32(LOADED) - TABLE == 8 * PART and (LEVEL or u32(SLOT) == 0x60)
def ok(r, what):
    if not r.get('ok'): sys.exit(f'FAILED: {what}: {r}')
    return r
def small(path):                                  # the debug server writes a PNG without compression: 6 MB at 4x
    d = open(path, 'rb').read(); i, z, head = 8, b'', b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if k == b'IHDR': head = c
        elif k == b'IDAT': z += c
    part = lambda k, c: struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c))
    with open(path + '.new', 'wb') as f: f.write(d[:8] + part(b'IHDR', head) + part(b'IDAT', zlib.compress(zlib.decompress(z), 4)) + part(b'IEND', b''))
    os.replace(path + '.new', path)
POOL = ThreadPoolExecutor(3); JOBS = []
def shoot(path, what='picture'):
    ok(call(SHOT, path=path), what)
    if IR != 'native':
        JOBS.append(POOL.submit(small, path))
        if len(JOBS) > 12: JOBS.pop(0).result()
def still(name): shoot(f'{ST}/{name}.png', 'still ' + name)
def rows(path, n):
    """The first n (a part of the height) rows of a picture: width, height, rows of RGB bytes."""
    d = open(path, 'rb').read(); i, z = 8, b''
    while i < len(d):
        k, t = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + k]; i += 12 + k
        if t == b'IHDR': w, h, _, kind = struct.unpack('>IIBB', c[:10])
        elif t == b'IDAT': z += c
    assert kind == 2; line = 3 * w; raw = zlib.decompressobj().decompress(z, int(h * n + 1) * (line + 1)); out = []; old = bytearray(line)
    for y in range(int(h * n)):
        f = raw[y * (line + 1)]; r = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for x in range(line) if f else ():
            a = r[x - 3] if x > 2 else 0; b = old[x]; c = old[x - 3] if x > 2 else 0
            r[x] = r[x] + (a, b, (a + b) // 2, min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2])[f - 1] & 255
        out.append(r); old = r
    return w, h, out
def look(n): p = f'{D}/look.png'; ok(call('screenshot_file', path=p), 'picture'); return rows(p, n)
def bars():                                       # green pixels of the four health bars, 0 to 1
    if LEVEL: look(0.01); return [0] * 4
    w, h, r = look(0.21); best = [0] * 4
    for y in range(int(h * .155), int(h * .2)):
        for p, x0 in enumerate((.085, .27, .65, .835)):
            n = 0
            for x in range(int(w * x0), int(w * (x0 + .125))):
                R, G, B = r[y][3 * x:3 * x + 3]; n += G > 90 and G > R + 25 and G > B + 25
            best[p] = max(best[p], n / (w * .1))
    return best
def panel():                                      # a page of explanations lies over the arena: its yellow frame, pale over the snow
    w, h, r = look(0.8); return max(sum(r[y][3 * x] > 130 and r[y][3 * x + 1] > 130 and r[y][3 * x + 2] < min(r[y][3 * x:3 * x + 2]) - 25 for y in range(int(h * .3), int(h * .78))) for x in range(int(w * .08), int(w * .14))) > h * (.35 if LEVEL else .15)          # a level's wall can be as yellow as the frame, on 4 lines in 10
def step(n, keys=''):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    while n > 0: k = min(n, 200); ok(call('step', frames=k, buttons=hex(b), port=1, wait=True), 'step'); n -= k
def slot(op, n=1):
    ok(call('savestate', op=op, slot=n), 'state'); step(2)
    if call('savestate_status').get('pending'): step(2)
turbo = lambda on: ok(call('turbo', enabled=int(on)), 'turbo')

put(1); reach('language', lambda: u32(TEXT) == FRANCAIS, 'START'); still('language'); reach('main-menu', lambda: u32(MENU) == MAIN, 'CROSS'); frames(120); still('menu')
press('DOWN'); reach('players', lambda: u32(MENU) == PLAYERS, 'CROSS'); frames(60); still('players')
press('CROSS', after=250); still('characters'); press('CROSS', after=250); still('characters-2')
if LEVEL and not (OF or os.environ.get('STATE')):
    frames(100); [press('RIGHT', after=60) for _ in range(LEVEL[0])]; [press('DOWN', after=60) for _ in range(LEVEL[1])]; still('locked'); press('CIRCLE', after=100); still('unlocked')
if ARENA and not (OF or os.environ.get('STATE')): frames(100); [press('DOWN', after=60) for _ in range(ARENA)]; still('arena')
READY = OF or os.environ.get('STATE')
if READY: ok(call('pause'), 'pause'); put(1); slot('load'); step(100)           # the first load of a run does not always play the same
else:
    for i in range(12):
        if bash(): break
        press('CROSS', after=200); still(f'choose-{i}')
    reach('crate-crush', bash, 'CROSS'); end = time.time() + 40
    while not panel():                                # the arena loads and is shown first
        if time.time() > end: fail('no page of explanations')
        frames(10)
    for i in range(12):
        frames(25); still(f'page-{i}'); press('CROSS', after=30)
        if not any(panel() or frames(8) for _ in range(5)): break
    else: fail('the pages never end')
    end = time.time() + 20
    if LEVEL: frames(100)                              # no bars to wait for
    while not LEVEL and min(bars()) < .8 or panel():
        if time.time() > end: fail(f'the four bars are not there: {bars()}')
        frames(5)
    for i in range(4): still(f'before-{i}'); frames(50)
    say('the battle starts, bars', bars()); ok(call('pause'), 'pause'); put(1); still('start'); print(call('savestate_status'))
slot('load' if READY else 'save'); print(call('savestate_status')); rng = random.Random(int(os.environ.get('SEED', 7))); at = (.12, .75); SPEED = 1 / 130; best = []; turbo(1); t = time.time()
for part in range(0 if OF else SEC // 2):
    slot('save', 2); b0 = bars(); tries = []
    for k in range(int(os.environ.get('TRIES', 8))):
        slot('load', 2); way = []; n = 0; x, y = at; gone = 0; wide = k % 2                                     # x, y: about where the player is; it goes through the middle
        while n < 98:
            tx, ty = (rng.uniform(.2, .8), rng.uniform(.2, .8)) if wide else (x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4)); d = '+'.join(filter(None, ('UP' if ty < y - .1 else 'DOWN' if ty > y + .1 else '', 'LEFT' if tx < x - .1 else 'RIGHT' if tx > x + .1 else ''))) or 'UP'
            m = min(98 - n, rng.randint(10, 24)); way.append((m, d)); n += m; go = m * SPEED / (1.4 if '+' in d else 1)
            u = min(1, max(0, x + go * (('RIGHT' in d) - ('LEFT' in d)))); v = min(1, max(0, y + go * (('DOWN' in d) - ('UP' in d))))
            gone += abs(u - x) + abs(v - y); x, y = u, v
            if n < 92 and rng.random() < .6: a = rng.choice(['CIRCLE', 'CIRCLE', 'SQUARE', 'SQUARE', 'CROSS']); way.append((4, d + '+' + a)); n += 4
        for m, d in way: step(m, d)
        b = bars(); tries.append((round(3 * (b[0] - b0[0]) - sum(b[1:]) + sum(b0[1:]) + .25 * gone - (2 if b[0] < .35 else 0), 2), k, way, b, (x, y)))
    tries.sort(key=lambda x: -x[0]); s, k, way, b, at = tries[0]; slot('load', 2); [step(m, d) for m, d in way]; best += [(2, '')] + way; print(f'part {part}: {[x[0] for x in tries]} bars {[round(x, 2) for x in b]} {time.time() - t:.0f} s', flush=True)
turbo(0); print('cups', list(ram(CUPS, 4)))
if OF: best = [(int(l.split()[0]), l.split()[1].replace('-', '')) for l in open(f'{OF}/inputs.txt')]
open(f'{D}/inputs.txt', 'w').write(''.join(f"{m} {d or '-'}\n" for m, d in best))
memory = lambda: hashlib.sha256(ram(0x80050000, 0x1000) + ram(0x80052000, 0x1000) + ram(0x8005C000, 0x1000)).hexdigest()[:16]        # pads, cups and what is around them
def place(): return hashlib.sha256(ram(CUPS, 4) + ram(0x800527F0, 0x2C0) + open(f'{D}/look.png', 'rb').read()).hexdigest()[:16], bars()
tap = lambda: call('audio_wav', path=f'{D}/one.wav', tap=0, start=0, count=1).get('tap_total')      # None: a player's build records no sound
slot('load'); f0 = frame(); i = 0
for m, d in best:
    for _ in range(m): step(1, d); shoot(f'{D}/f{i:04d}.png'); i += 1
[j.result() for j in JOBS]; print('memory at the end', memory()); f1 = frame(); b1 = bars(); end = place(); print(i, 'pictures, guest frames', f0 + 1, 'to', f1, end)
if f1 - f0 != i: sys.exit('FAILED: pictures and guest frames differ')
slot('load'); a = tap(); [step(m, d) for m, d in best]; z = tap(); bars(); again = place(); print('played again', again, 'the same' if again == end else 'NOT THE SAME')
sound = None if a is None else ok(call('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(a), count=str(z - a)), 'sound')['frames'] / 44100; still('end'); print(f'sound {sound} s for {i / 49.75:.2f} s of pictures')
for x in ('one.wav', 'look.png'): os.path.exists(f'{D}/{x}') and os.remove(f'{D}/{x}')
open(f'{D}/take.txt', 'w').write(f"""what: {"" if LEVEL else "Crate Crush, "}{f'arena {LEVEL[0]}, level {LEVEL[1] + 1}' if LEVEL else 'Jungle Bash' if not ARENA else f'level {ARENA + 1}'}: one player and three of the game's own characters, 4:3, internal resolution {IR}, {'HD textures, both passes' if os.environ.get('GAME_HD') else 'original textures'}, English{', the buttons of ' + os.path.basename(OF.rstrip('/')) if OF else ''}
first guest frame: {f0 + 1}
pictures: {i}, one per guest frame, f0000.png to f{i - 1:04d}.png, 49.75 a second
sound: {'none, this build records no sound' if sound is None else f'sound.wav, 44100 Hz, {sound:.2f} s'}; the same buttons played again at a stretch from the same save state: {'the same play' if again == end else 'NOT the same play as the pictures'}
health bars at the end (player, then the others): {[round(x, 2) for x in b1]}
""")
report()
if again != end or sound is not None and abs(sound - i / 49.75) > .05: sys.exit('FAILED: sound and pictures are not the same moment')
print('FILM OK')
