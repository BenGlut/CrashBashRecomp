#!/usr/bin/env python3
"""loudness.py: keep the sound of the main menu for a comparison: 6 s of what each stage gives (logs/sound/tap*.wav), the voices and the sound memory."""
import json, os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from dbg import call, frames
W = os.path.abspath(os.path.join(H, '..', '..')); D = f'{W}/logs/sound'; os.makedirs(D, exist_ok=True)
if subprocess.run([sys.executable, f'{H}/route.py', 'title']).returncode: sys.exit(1)
frames(400); v = [call('spu_voices')]
print(call('pause'))
v.append(call('spu_voices')); st = call('spu_status'); ev = call('spu_events', count=4096)
for t in (0, 2, 3): print(t, call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=str(call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=0, count=1)['tap_total'] - 6 * 44100), count=str(6 * 44100)))
ram = b''.join(bytes.fromhex(call('spu_ram', addr=a, len=4096)['hex']) for a in range(0, 0x80000, 4096)); open(f'{D}/spu_ram.bin', 'wb').write(ram)
v.append(call('spu_voices')); json.dump(dict(voices=v, status=st, events=ev), open(f'{D}/state.json', 'w')); print('main', st['main_l'], st['main_r'], 'cd', st['cd_l'], 'ram', len(ram))
