#!/usr/bin/env python3
"""start_trace.py [last picture]: what the game sends to the graphics chip from power-on to the language list, without a button pressed. Needs the
engine's histories: tools/run/build.sh dev, then tools/run/run.sh build-dev tools/run/start_trace.py
One line for each run of pictures that sent the same kinds of commands: uploads (place and size), copies, fills, the first drawings. Pictures in logs/shots."""
import collections, sys
from steps import *
LAST = int(sys.argv[1]) if len(sys.argv) > 1 else 2200; at = shown = 0
xy = lambda v: (v & 1023, v >> 16 & 511); size = lambda v: (((v & 0xFFFF) - 1 & 1023) + 1, ((v >> 16) - 1 & 511) + 1)

def look(n):
    r = call('gpu_frame_dump', frame=n, count=4096)
    if not r.get('ok'): fail(f'no history: {r}')
    ops = collections.Counter(); more = []
    for e in r['entries']:
        op = int(e['op'], 16); w = [int(v, 16) for v in e['w']]; ops[f'{op:02X}'] += 1
        if 0xA0 <= op < 0xC0: more.append(f'upload {size(w[2])} to {xy(w[1])} from {e["func"]}')
        elif 0x80 <= op < 0xA0: more.append(f'copy {size(w[3])} {xy(w[1])} to {xy(w[2])}')
        elif op == 2: more.append(f'fill {xy(w[1])} {size(w[2])} {w[0] & 0xFFFFFF:06x}')
        elif 0x20 <= op < 0x80 and len(more) < 12: more.append('draw ' + ' '.join(f'{v:08x}' for v in w[:10]))
    return tuple(sorted(ops)), dict(ops), more

was = None
while at < LAST:
    now = frame()
    if now >= shown + 60:
        d = call('gpu_state'); shown = now; say('display', d['display_x'], d['display_y'], d['width'], d['height'], 'depth', d['depth'], 'off' if d['disabled'] else 'on'); shot(f'at-{now}')
    while at < min(now - 1, LAST):
        kinds, ops, more = look(at)
        if kinds != was or any(m.startswith('upload') for m in more): print(f'picture {at}:', ops); [print('    ', m) for m in more[:24]]
        was = kinds; at += 1
    frames(10)
print('ROUTE OK: trace')
