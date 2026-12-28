#!/usr/bin/env python3
"""bash_hdpack.py - make an HD texture pack for Crash Bash (PS1, Europe) from your own disc. Python 3, standard library only.

  bash_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + bash-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the texture that the game uploads.
  T-index.png     red = palette index: one picture follows every palette (flashes, fades). Pass 1 only.
  T-00000000.png  a full-screen picture of the start, which has no palette.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette). It wins over T-index."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bash_gfx as g, dualpass as d
VERSION = 2      # raise it when the pictures change: the launcher then makes the pack again

def collect(disc, parts=None):
    """-> (arts, sheets): sheets = {crc: dict(w, h, data, put={(mode, palette): {(x, y, w, h): number of the art}})}, mode 0: 16 colours, 1: 256"""
    arts = []; known = {}; sheets = {}
    for i in parts or range(g.PARTS):
        part = disc.part(i); found = g.texture_set(part)
        if not found: continue
        pals, pics, _ = found; worn, joints = g.joints(disc.part(i + 1) if i + 1 < g.PARTS else b'', pics); here = {}
        look = [(n, t['pal'], t['data']) for n, t in enumerate(pics)] + [(n, p, pics[n]['data']) for n, p in worn] + [(n, pics[n]['pal'], d) for n, d in g.moving(part, pics)]
        for n, p, data in look:
            if p is None or p >= len(pals): continue
            t = pics[n]; w = g.width(t); h = t['h']; pal = pals[p]; mode = t['bits'] // 8; px = tuple(g.pixels(dict(t, data=data)))
            if len(pal) != (256 if mode else 16) or not any(pal[v] for v in px): continue
            k = w, h, px, pal
            if k not in known: known[k] = len(arts); arts.append(d.Art(*k, more=[{}, {}, {}, {}]))
            here.setdefault((n, p), []).append(known[k])
            sheets.setdefault(zlib.crc32(data), dict(w=t['w'], h=h, data=data, put={}))['put'].setdefault((mode, pal), {})[0, 0, w, h] = known[k]
        for (n, p, side), others in joints.items():
            for (m, q, s, a, b), times in others.items():
                # a moving picture lies beside the first frame of its neighbour; every frame of it has the same neighbours
                for x in set(here.get((n, p), ())):
                    if (m, q) in here: z = x if (m, q) == (n, p) else here[m, q][0]; j = arts[x].more[side]; j[z, s, a, b] = j.get((z, s, a, b), 0) + times
    for a in arts: surround(a, arts)
    for i in g.SCREENS:
        px = (parts is None or i in parts) and g.screen(disc.part(i))
        if px: data = struct.pack('<%dH' % len(px), *px); w = g.SCREEN[0]; h = len(px) // w; sheets[zlib.crc32(data)] = dict(w=w, h=h, data=data, put={(2, None): d.direct(w, h, [v or 0x8000 for v in px], arts)})
    return arts, sheets

def border(a, side, depth=0):
    """the colours along one border, `depth` texels inside"""
    w, h, px, pal = a.w, a.h, a.px, a.pal
    if side < 2: x = min(depth, w - 1); x = x if side == 0 else w - 1 - x; return [pal[px[y * w + x]] for y in range(h)]
    y = min(depth, h - 1); y = y if side == 2 else h - 1 - y; return [pal[v] for v in px[y * w:(y + 1) * w]]

def beside(a, side, art, s, first, last, depth=0):
    """the neighbour's colours that lie along this border, `depth` texels away from it"""
    line = border(art, s, depth); n = (a.h if side < 2 else a.w) - 1; return [line[min(max(round(first + (last - first) * t / max(n, 1)), 0), len(line) - 1)] for t in range(n + 1)]

def step(p, q): return None if not p or not q else abs((p & 31) - (q & 31)) + abs((p >> 5 & 31) - (q >> 5 & 31)) + abs((p >> 10 & 31) - (q >> 10 & 31))

def surround(a, arts):
    """a.around: the most usual neighbour at each border, when the drawing goes on in it"""
    a.around = []
    for side in range(4):
        best = None
        for (z, s, first, last), _ in sorted(a.more[side].items(), key=lambda v: (-v[1], v[0])):
            steps = [v for v in map(step, border(a, side), beside(a, side, arts[z], s, first, last)) if v is not None]
            if len(steps) * 2 >= (a.h if side < 2 else a.w) and sum(steps) <= 9 * len(steps): best = z, s, first, last; break
        a.around.append(best and [beside(a, side, arts[best[0]], *best[1:], k) for k in range(d.REACH)])

def read(source, only, say):
    arts, sheets = collect(g.Disc(source), only and [int(v) for v in only.split(',')])
    for s in sheets.values(): (mode, _), put = next(iter(s['put'].items())); s['index'] = (mode, put) if mode < 2 else None
    return arts, sheets

TOOL = d.Tool('Crash Bash', 'bash_hdpack.py', VERSION, 'bash-texture-replacements', read, __doc__, only=('--parts', 'only these parts of CRASHBSH.DAT, for a test: 40,42'))
if __name__ == '__main__': d.run(TOOL)
