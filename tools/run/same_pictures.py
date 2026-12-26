#!/usr/bin/env python3
"""same_pictures.py <folder> <folder>: two runs of tour.py, picture by picture: the same dots, or how many differ and by how much. Exit 0 = all the same."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass
A, B = sys.argv[1:3]; bad = 0; names = sorted(n for n in os.listdir(A) if n.endswith('.png'))
if not names or names != sorted(n for n in os.listdir(B) if n.endswith('.png')): sys.exit(f'FAILED: not the same list of pictures in {A} and {B}')
for n in names:
    (w, h, c, a), (w2, h2, c2, b) = (dualpass.read_png(os.path.join(d, n)) for d in (A, B))
    if (w, h, c) != (w2, h2, c2): print(f'{n}: {w}x{h} and {w2}x{h2}'); bad += 1; continue
    if a == b: print(f'{n}: the same, {w}x{h}'); continue
    d = [max(abs(x - y) for x, y in zip(a[i:i + c], b[i:i + c])) for i in range(0, len(a), c) if a[i:i + c] != b[i:i + c]]; bad += 1
    print(f'{n}: {len(d)} dots of {w * h} differ ({100 * len(d) / (w * h):.3f} %), by {max(d)} at most')
print(f'{len(names) - bad} of {len(names)} pictures are the same'); sys.exit(bad > 0)
