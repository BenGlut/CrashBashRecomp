#!/usr/bin/env python3
"""joint_check.py <disc.cue> <pack folder>: do two pictures that touch on a model still meet in the pack? For every joint where the drawing goes on (the
colours of the originals are close), the step between the two borders in the pack, less the step on the disc. 0 to 255. Reads only."""
import collections, os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bash_gfx as g, bash_hdpack as tool, dualpass as d
disc, pack = sys.argv[1:3]; arts, sheets = tool.collect(g.Disc(disc)); made = os.path.join(pack, tool.IMAGES); file = {}
for crc, s in sheets.items():
    for (_, pal), put in s['put'].items():
        for n in put.values(): file[n] = '%08x-%08x.png' % (crc, tool.crc_words(pal)), '%08x-index.png' % crc
memo = {}
def rim(n, side):
    """the outer line of the picture at this border: (r, g, b) or None where it is empty, 4 for a texel"""
    if n not in memo:
        p = next(os.path.join(made, f) for f in file[n] if os.path.exists(os.path.join(made, f))); w, h, c, b = d.read_png(p); tab = [d.c16(v) for v in arts[n].pal]
        dot = (lambda x, y: tab[b[(y * w + x) * c]]) if p.endswith('index.png') else (lambda x, y: b[(y * w + x) * c:(y * w + x) * c + 4])
        memo[n] = [[dot(0, y) for y in range(h)], [dot(w - 1, y) for y in range(h)], [dot(x, 0) for x in range(w)], [dot(x, h - 1) for x in range(w)]]
    return memo[n][side]
total = collections.defaultdict(list)
for n, a in enumerate(arts):
    for side in range(4):
        for (z, s, first, last), times in a.joints[side].items():
            old = [tool.step(p, q) for p, q in zip(tool.border(a, side), tool.beside(a, side, arts[z], s, first, last))]; known = [v for v in old if v is not None]
            if len(known) * 2 < len(old) or sum(known) > 9 * len(known): continue
            p, q = rim(n, side), rim(z, s); own = [tool.border(a, side), tool.beside(a, side, arts[z], s, first, last)]; err = []; size = len(old) * 4 - 1; more = []
            for t in range(size + 1):
                at = (first + (last - first) * t / size) * 4 + 1.5; e, f = p[t], q[min(max(round(at if last >= first else at), 0), len(q) - 1)]; u, v = (d.c16(o[t // 4]) for o in own)
                if e[3] and f[3] and u[3] and v[3]: err.append(sum(abs((e[k] - f[k]) - (u[k] - v[k])) for k in range(3)) / 3); more.append(sum(abs(e[k] - f[k]) for k in range(3)) / 3)
            if err: main = a.around[side] is not None and max(a.joints[side].items(), key=lambda j: (j[1], ))[0] == (z, s, first, last); total['usual neighbour' if main else 'other neighbour'].append((sum(err) / len(err), sum(more) / len(more), sum(map(sum, [[known and sum(known) / len(known) * 255 / 31 / 3]])), n, z, side))
for k, v in total.items():
    v.sort(); m = [x[0] for x in v]; print('%s: %d joints, step added by the pack: middle %.1f, nine in ten under %.1f, worst %.1f | step in the pack %.1f, on the disc %.1f' % (k, len(v), m[len(m) // 2], m[len(m) * 9 // 10], m[-1], sum(x[1] for x in v) / len(v), sum(x[2] for x in v) / len(v)))
    for x in v[-3:]: print('   ', [round(q, 1) for q in x[:3]], [file[i][0] for i in x[3:5]], 'border', x[5])
