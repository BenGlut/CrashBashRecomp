#!/usr/bin/env python3
"""loudness_check.py <folder of loudness.py>: is the menu's music as loud as the console plays it? Needs numpy.
The music is notes played by the sound chip. This plays the same notes again (key-on and key-off, pitch, volume, envelope, samples from the sound memory)
with a second, small model of the chip written from the public documentation (psx-spx), without echo, and compares its level with what the game gave."""
import json, sys, wave
import numpy as np
D = sys.argv[1]; s = json.load(open(f'{D}/state.json')); R = open(f'{D}/spu_ram.bin', 'rb').read(); N = 6 * 44100; HZ = 49.7505
def tap(n): w = wave.open(f'{D}/tap{n}.wav'); return np.frombuffer(w.readframes(N), '<i2').reshape(-1, 2).astype(float)
F = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]
def samples(at, want):                    # ADPCM blocks from the key-on address, with the loop
    out = []; h1 = h2 = 0; loop = at
    while len(out) < want:
        b = R[at:at + 16]
        if len(b) < 16: break
        sh, f, fl = b[0] & 15, min(b[0] >> 4 & 7, 4), b[1]
        if fl & 4: loop = at
        for x in b[2:]:
            for v in (x & 15, x >> 4):
                v = (v - 16 if v > 7 else v) << 12 >> min(sh, 12); v += (h1 * F[f][0] + h2 * F[f][1] + 32) >> 6; v = max(-32768, min(32767, v)); h2, h1 = h1, v; out.append(v)
        at += 16
        if fl & 1:
            if not fl & 2: break
            at = loop
    return np.array(out[:want], float)
def envelope(lo, hi, off, n):             # one level per sample; key-off after <off> samples
    e = np.zeros(n); lv = 0; st = 0; wait = 0
    for i in range(n):
        if i == off: st = 3; wait = 0
        e[i] = lv
        if wait > 0: wait -= 1; continue
        ex, down, sh, k = [(lo >> 15, 0, lo >> 10 & 31, 7 - (lo >> 8 & 3)), (1, 1, lo >> 4 & 15, -8),
                           (hi >> 15, hi >> 14 & 1, hi >> 8 & 31, (-8 + (hi >> 6 & 3)) if hi >> 14 & 1 else 7 - (hi >> 6 & 3)), (hi >> 5 & 1, 1, hi & 31, -8)][st]
        c = 1 << max(0, sh - 11); d = k << max(0, 11 - sh)
        if ex and not down and lv > 0x6000: c *= 4
        if ex and down: d = d * lv >> 15
        lv = max(0, min(0x7FFF, lv + d)); wait = c - 1
        if st == 0 and lv == 0x7FFF: st = 1
        elif st == 1 and lv <= ((lo & 15) + 1) * 0x800: st = 2
        elif st == 3 and lv == 0: break
    return e
ev = [e for e in s['events']['events'] if e['kind'] in ('KEYON', 'KEYOFF')]; end = s['voices'][1].get('frame') or max(e['frame'] for e in s['events']['events'])
mix = np.zeros((N, 2)); notes = 0; h = lambda e, k: int(e[k], 16); t = lambda e: int((e['frame'] - end) / HZ * 44100) + N
vol = lambda v: ((v & 0x7FFF) << 1 ^ 0x8000) / 32768 - 1 if not v & 0x8000 else 0
for i, e in enumerate(ev):
    if e['kind'] != 'KEYON': continue
    rest = [x for x in ev[i + 1:] if x['v'] == e['v']]; stop = next((t(x) for x in rest if x['kind'] == 'KEYON'), N); off = next((t(x) for x in rest if x['kind'] == 'KEYOFF'), 1 << 30)
    a, z = t(e), min(stop, N)
    if z <= 0 or z <= a: continue
    n = z - a; env = envelope(h(e, 'adsr_lo'), h(e, 'adsr_hi'), off - a, n); p = np.arange(n) * h(e, 'pitch') / 4096; w = samples(h(e, 'addr'), int(p[-1]) + 2)
    if len(w) < 2: continue
    y = np.interp(p, np.arange(len(w)), w, right=0) * env / 32768; k = max(0, -a); notes += 1
    for c, r in enumerate(('vol_l', 'vol_r')): mix[a + k:z, c] += y[k:] * vol(h(e, r))
db = lambda x: 20 * np.log10(max(np.sqrt((x ** 2).mean()), 1) / 32768)
v, out, host = tap(3), tap(0), tap(2); mine, game = db(mix), db(v)
print(f'{notes} notes. The second model {mine:.1f} dB, the game\'s 24 voices {game:.1f} dB, after the main volume and echo {db(out):.1f} dB, to the speakers {db(host):.1f} dB; peak {abs(host).max():.0f}')
sec = [(float(round(db(mix[i:i + 44100]), 1)), float(round(db(v[i:i + 44100]), 1))) for i in range(0, N, 44100)]; print('second by second (model, game):', sec)
sys.exit(0 if abs(mine - game) < 1 and abs(db(host) - db(out)) < 1 else 'FAILED: more than 1 dB apart')
