#!/usr/bin/env python3
"""measure.py [seconds]: the four first measurements, wherever the game is now. Needs the program of `build.sh measure`.
Raw answers go to logs/measure/*.json; the counts a second are printed. Started by battle_then_measure.py, after the battle route."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); S = float(sys.argv[1]) if len(sys.argv) > 1 else 10
PCS = {'pads_update': 0x800137D0, 'pad packet reader': 0x80027B40}
os.makedirs(f'{W}/logs/measure', exist_ok=True)
def keep(name, **kw):
    r = call(name, **kw); json.dump(r, open(f'{W}/logs/measure/{name}.json', 'w'), indent=1); return r
r = call('pc_probe_arm', pcs=','.join(map(hex, PCS.values())), n=1)
if not r.get('ok'): sys.exit(f'FAILED: {r} (is this the program of build.sh measure?)')
call('perf', reset=1); f, t = call('frame')['frame'], time.time(); time.sleep(S)
d = time.time() - t; n = call('frame')['frame'] - f; slots = keep('pc_probe_dump')['slots']
if not any(s['count'] for s in slots): sys.exit('FAILED: no call was counted')
print(f'VBlanks a second {n / d:.1f}')
for name, s in zip(PCS, slots): print(f'{name}: {s["count"] / d:.1f} a second, {s["count"] / n:.2f} for one VBlank')
print('perf:', keep('perf', window_ms=int(S * 1000)))
last = call('frame')['frame']; keep('gpu_timeline', **{'from': last - 8, 'to': last}); keep('gte_frame_stats', frames=120); keep('gpu_opcodes'); keep('gpu_state')
print('raw answers: logs/measure')
