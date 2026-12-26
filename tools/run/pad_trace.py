#!/usr/bin/env python3
"""pad_trace.py: what goes over the pad port from the start to the language menu (needs the program of build.sh measure).
Prints the first pad exchanges of each new shape, then what the game holds. Raw answers in logs/pad."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); os.makedirs(f'{W}/logs/pad', exist_ok=True)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
def ram(a, n): return call('read_ram', addr=hex(a), len=n).get('hex')
def bytes_new():
    """The bytes since the last call, oldest first."""
    global seen
    # The answer is cut above about 256 kB: 900 bytes at a time, memory card bytes left out.
    for n in (900, 600, 400, 300, 200, 200, 200):
        try: t = call('sio_trace', count=n).get('entries', []); break
        except ValueError: pass   # an answer cut in the middle
    else: return []
    new = [e for e in t if e['seq'] > seen]
    if new and seen >= 0 and new[0]['seq'] > seen + 1: print('missed', new[0]['seq'] - seen - 1, 'bytes')
    if new: seen = new[-1]['seq']
    return new
seen, shapes, polls, cur = -1, {}, 0, []
END = int(os.environ.get('END', '600')); PRESS = int(os.environ.get('PRESS', '0'))
for p in range(1, 5): call('set_input', port=p, buttons='0xffff', connected=1)
out = open(f'{W}/logs/pad/polls.txt', 'w')
while (f := call('frame')['frame']) < END:
    for e in bytes_new():
        tx, rx = e['tx'][2:], e['rx'][2:]
        # An address byte opens an exchange unless the last answer says the reply goes on.
        if tx in ('01', '81') and (not cur or len(cur) not in (2, 4) or cur[-1][1] == 'FF' and len(cur) > 2):
            if cur:
                line = ' '.join(f'{a}>{b}' for a, b in cur); shape = ' '.join(a for a, b in cur) + '/' + ' '.join(b for a, b in cur[:4]); polls += 1
                out.write(f'{f} {line}\n')
                if shape not in shapes and cur[0][0] == '01' and len(shapes) < 40: print(f'frame {f} poll {polls}: {line}')
                shapes[shape] = shapes.get(shape, 0) + 1
            cur = []
        cur.append((tx, rx))
    frames(2)
out.close(); print(polls, 'exchanges,', len(shapes), 'shapes')
print('packet', ram(0x80065674, 34), 'port 2', ram(0x800656a8, 34)); print('pads', call('pad_status')); picture(f'{W}/logs/pad/menu.png')
json.dump(shapes, open(f'{W}/logs/pad/shapes.json', 'w'), indent=1)
