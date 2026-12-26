#!/usr/bin/env python3
"""bash_hdpack.py - make an HD texture pack for Crash Bash (PS1, Europe) from your own disc. Python 3, standard library only.

  bash_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool
contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + bash-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the texture that the game uploads.
  T-index.png     red = palette index: one picture follows every palette (flashes, fades). Pass 1 only.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette). It wins over T-index."""
import sys, os, re, argparse, collections, multiprocessing, shutil, struct, tempfile, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bash_gfx as g
from dualpass import *
VERSION = 1      # raise it when the pictures change: the launcher then makes the pack again
IMAGES = 'bash-texture-replacements'
PAGE = 1024      # the AI works on pages of this size, filled with sprites
REACH = 12       # texels of a neighbour that both passes see around a picture
# a drawing: w, h, its indices, its palette, and what the models put around it: None, or for each border None or (art, its border, first, last)
class Art:
    def __init__(self, w, h, px, pal): self.w, self.h, self.px, self.pal, self.joints, self.around = w, h, px, pal, [{}, {}, {}, {}], None
crc_words = lambda p: zlib.crc32(struct.pack('<%dH' % len(p), *p))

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
            if k not in known: known[k] = len(arts); arts.append(Art(*k))
            here.setdefault((n, p), []).append(known[k])
            sheets.setdefault(zlib.crc32(data), dict(w=t['w'], h=h, data=data, put={}))['put'].setdefault((mode, pal), {})[0, 0, w, h] = known[k]
        for (n, p, side), others in joints.items():
            for (m, q, s, a, b), times in others.items():
                # a moving picture lies beside the first frame of its neighbour; every frame of it has the same neighbours
                for x in set(here.get((n, p), ())):
                    if (m, q) in here: z = x if (m, q) == (n, p) else here[m, q][0]; j = arts[x].joints[side]; j[z, s, a, b] = j.get((z, s, a, b), 0) + times
    for a in arts: surround(a, arts)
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
        for (z, s, first, last), _ in sorted(a.joints[side].items(), key=lambda v: (-v[1], v[0])):
            d = [v for v in map(step, border(a, side), beside(a, side, arts[z], s, first, last)) if v is not None]
            if len(d) * 2 >= (a.h if side < 2 else a.w) and sum(d) <= 9 * len(d): best = z, s, first, last; break
        a.around.append(best and [beside(a, side, arts[best[0]], *best[1:], k) for k in range(REACH)])

def edge(a): return REACH if any(a.around) else PAD

def wide(a):
    """the colours of the drawing with its surroundings: the neighbours where there are some, else its border repeated"""
    e = edge(a); w, h = a.w, a.h; col = [a.pal[i] for i in a.px]; left, right, top, bottom = a.around; out = []; clamp = lambda v, n: min(max(v, 0), n - 1)
    for y in range(-e, h + e):
        r = clamp(y, h)
        if y < 0 and top: mid = top[-1 - y]
        elif y >= h and bottom: mid = bottom[y - h]
        else: mid = col[r * w:(r + 1) * w]
        out += [left[k][r] for k in range(e - 1, -1, -1)] if left and 0 <= y < h else [mid[0]] * e
        out += mid; out += [right[k][r] for k in range(e)] if right and 0 <= y < h else [mid[-1]] * e
    return out

def inside(big, W, a, n, step=1):
    """cut the border off a picture n times larger"""
    e = edge(a); return [big[(y * W + e * n) * step:(y * W + (e + a.w) * n) * step] for y in range(e * n, (e + a.h) * n)]

def plain(a):
    """pass 1, x4 -> rows of palette indices"""
    e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; pal = a.pal
    # a value is an index of the palette, or 1000 + a colour of a neighbour
    val = [1000 + c for c in wide(a)]; xs = [min(max(x, 0), a.w - 1) for x in range(-e, a.w + e)]
    for y in range(-e, a.h + e):
        for x in range(-e, a.w + e):
            if (0 <= x < a.w or not a.around[x >= a.w]) and (0 <= y < a.h or not a.around[2 + (y >= a.h)]): val[(y + e) * W + x + e] = a.px[min(max(y, 0), a.h - 1) * a.w + xs[x + e]]
    near = nearness(lambda v: v - 1000 if v >= 1000 else pal[v]); big = scale2x(scale2x(val, W, H, near), W * 2, H * 2, near); memo = {}
    def own(v):                                       # a neighbour's colour that came in: the nearest one of this palette
        if v < 1000: return v
        if v not in memo:
            c = v - 1000; f = lambda q: (q & 31, q >> 5 & 31, q >> 10 & 31); r = f(c)
            memo[v] = min(set(a.px), key=lambda i: ((pal[i] == 0) != (c == 0), sum((p - q) ** 2 for p, q in zip(f(pal[i]), r))))
        return memo[v]
    return [bytes(map(own, r)) for r in inside(big, W * 4, a, 4)]

def before(a):
    """pass 1 at x2 on the padded colours -> RGB rows for a page of the AI"""
    e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; big = scale2x(fill(wide(a), W, H), W, H, nearness(lambda v: v)); tab = {v: c16(v)[:3] for v in set(big)}
    return [b''.join([tab[v] for v in big[y * W * 2:(y + 1) * W * 2]]) for y in range(H * 2)]

def after(job):
    """the AI's picture of one drawing, padded, RGB x4 -> RGBA rows, with its average colours and a sharp transparency"""
    a, rgb = job; e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; b = [bytearray(rgb[k::3]) for k in range(3)]; col = wide(a); look = [c16(v) for v in fill(list(col), W, H)]
    look = [v for r in inside(look, W, a, 1) for v in r]; o = e * 4
    keep_colour(b, W * 4, o * W * 4 + o, a.w * 4, a.h * 4, means([bytes([v[k] for v in look]) for k in range(3)], a.w, 0, a.w, a.h, 16))
    draw = outline(col, W, H)
    if draw: draw = inside(draw, W * 4, a, 4)
    rows = []
    for y in range(a.h * 4):
        r = bytearray(b'\xff' * (a.w * 16)); s = (y + o) * W * 4 + o
        for k in range(3): r[k::4] = b[k][s:s + a.w * 4]
        if draw:
            for x, v in enumerate(draw[y]):
                if not v: r[x * 4:x * 4 + 4] = b'\0\0\0\0'
                elif v == 2: r[x * 4 + 3] = 127     # see-through, over a texel that is empty on the disc
        rows.append(bytes(r))
    return rows

def pages(arts):
    """place every padded drawing on pages, x2 -> [(height, [(number, x, y)])]"""
    out = []; x = y = row = 0; now = []
    for n in sorted(range(len(arts)), key=lambda n: (-arts[n].h - 2 * edge(arts[n]), -arts[n].w)):
        w, h = (arts[n].w + 2 * edge(arts[n])) * 2, (arts[n].h + 2 * edge(arts[n])) * 2
        if x + w > PAGE: x = 0; y += row; row = 0
        if y + h > PAGE: out.append(now); now = []; x = y = row = 0
        now.append((n, x, y)); x += w; row = max(row, h)
    return out + [now]

def write_page(job):
    path, items = job; b = bytearray(b'\x80\x80\x80\xff' * (PAGE * PAGE))
    for a, x, y in items:
        w = (a.w + 2 * edge(a)) * 2
        for r, row in enumerate(before(a)):
            s = ((y + r) * PAGE + x) * 4
            for k in range(3): b[s + k:s + k + w * 4:4] = row[k::3]
    png(path, PAGE, PAGE, bytes(b)); return 1

def read_page(job):
    """-> [(number, RGBA rows or None when the card returned a damaged picture)]"""
    src, dst, items = job; W, H, c, b = read_png(dst); sw, sh, sc, sb = read_png(src); out = []
    if (W, H) != (PAGE * 2, PAGE * 2): raise ValueError('unexpected size: ' + dst)
    for n, a, x, y in items:
        w, h = (a.w + 2 * edge(a)) * 2, (a.h + 2 * edge(a)) * 2
        cut = lambda d, S, c, m: b''.join(d[((y * m + r) * S + x * m) * c:((y * m + r) * S + (x + w) * m) * c] for r in range(h * m))
        big, small = cut(b, W, c, 2), cut(sb, sw, sc, 1)
        if c == 4: big = b''.join(big[i:i + 3] for i in range(0, len(big), 4))
        out.append((n, None if damaged([big[k::3] for k in range(3)], w * 2, (w, h, sc, small), 2 * edge(a)) else after((a, big))))
    return out

def write_sheet(job):
    """one picture of a sheet: base = the sheet with square texels, then the drawings, the largest last"""
    path, w, h, data, mode, pal, put = job; tw = w * (2 if mode else 4); W = tw * 4
    px = data if mode else bytes(v for b in data for v in (b & 15, b >> 4)); size = 1 if pal is None else 4; tab = None if pal is None else [c16(c) for c in pal]; rows = []
    for y in range(h):
        r = px[y * tw:(y + 1) * tw]; r = b''.join([(bytes((v,)) if tab is None else tab[v]) * 4 for v in r]); rows += [bytearray(r) for _ in range(4)]
    for (x, y, aw, ah), art in sorted(put, key=lambda p: p[0][2] * p[0][3]):
        for r, row in enumerate(art): rows[y * 4 + r][x * 4 * size:(x + aw) * 4 * size] = row
    b = b''.join(rows)
    if pal is None: v = bytearray(b'\0\0\0\xff' * len(b)); v[::4] = b; b = bytes(v)
    png(path, W, h * 4, b); return 1

def pack_1(arts, sheets, out, say, pool, p0, p1):
    rows = say.pool(pool.imap(plain, arts), len(arts), p0, p0 + (p1 - p0) * .8, 'Pass 1: clean-up'); jobs = []
    for crc, s in sheets.items():
        (m, _), put = next(iter(s['put'].items())); jobs.append((os.path.join(out, '%08x-index.png' % crc), s['w'], s['h'], s['data'], m, None, [(k, rows[n]) for k, n in put.items()]))
    say.pool(pool.imap_unordered(write_sheet, jobs), len(jobs), p0 + (p1 - p0) * .8, p1, 'Pass 1: pictures'); return rows

def pack_2(exe, arts, sheets, rows, out, say, tmp, pool, p0, p1, p2, gpu=None):
    """-> (pictures, damaged drawings, what failed or None, note or None)"""
    src = os.path.join(tmp, 'src'); os.makedirs(src); page = pages(arts); name = lambda i: '%04d.png' % i
    n = len(say.pool(pool.imap_unordered(write_page, [(os.path.join(src, name(i)), [(arts[k], x, y) for k, x, y in p]) for i, p in enumerate(page)]), len(page), p0, p1, 'Preparing pass 2'))
    say(p1, 'Pass 2: testing the graphics card', True); found = cards(exe, say, tmp); what = []
    if gpu is not None: todo = [(gpu, dict(found).get(gpu, 'graphics card %d' % gpu))]
    else: todo = found[:1] + [c for c in found if c[1] != found[0][1]][:1] or [(None, 'the graphics card')]
    for turn, (card, title) in enumerate(todo):
        if turn: say(p1, 'Pass 2: testing ' + title, True)
        dst = os.path.join(tmp, 'dst-%d' % turn); os.makedirs(dst); why = try_card(exe, card, say, tmp); hd = {}
        if not why:
            done = lambda: len(os.listdir(dst)); say(p1, 'Pass 2: AI', True)
            code, err = ask_ai(exe, card, src, dst, say, lambda: say(p1 + (p2 - p1) * done() / n, 'Pass 2: AI: %d of %d' % (done(), n)))
            if LOST.decode() in err: why = 'the graphics card stopped (Vulkan error -4) after %d of %d pictures' % (done(), n)
            elif code or done() != n: why = 'Real-ESRGAN failed (%d of %d pictures): %s' % (done(), n, last(code, err))
            else:
                for part in say.pool(pool.imap_unordered(read_page, [(os.path.join(src, name(i)), os.path.join(dst, name(i)), [(k, arts[k], x, y) for k, x, y in p]) for i, p in enumerate(page)]), n, p2, p2 + (.95 - p2) * .6, 'Finishing'): hd.update(part)
                bad = sum(v is None for v in hd.values())
                if bad * 20 > max(len(arts), 20): why = 'the graphics card returned damaged pictures (%d of %d)' % (bad, len(arts))
        if not why: break
        what.append((title, why)); print('pass 2 on %s: %s' % (title, why), file=sys.stderr, flush=True)
    else: return 0, 0, '. '.join('%s: %s' % w for w in what) + '. Pass 2 needs a graphics card with Vulkan or Metal', None
    def art(k, pal):
        if hd[k]: return hd[k]
        tab = [c16(c) for c in pal]; return [b''.join([tab[v] for v in r]) for r in rows[k]]
    jobs = ((os.path.join(out, '%08x-%08x.png' % (crc, crc_words(pal))), s['w'], s['h'], s['data'], m, pal, [(k, art(q, pal)) for k, q in put.items()]) for crc, s in sheets.items() for (m, pal), put in s['put'].items())
    total = sum(len(s['put']) for s in sheets.values()); say.pool(pool.imap_unordered(write_sheet, jobs), total, p2 + (.95 - p2) * .7, .98, 'Pass 2: pictures'); say.card = title
    return total, bad, None, '%s was used, because %s failed: %s' % (title, what[0][0], what[0][1]) if what else None

def head(out):
    try:
        with open(os.path.join(out, 'Hashes.ini'), encoding='utf-8', errors='replace') as f: return f.read(400)
    except OSError: return ''
def is_ours(out): return 'made by bash_hdpack.py' in head(out)
def info(out):
    """(version, passes) of a pack that this tool made, else (0, 0)"""
    m = re.search(r'version=(\d+) passes=(\d)', head(out)); return (int(m[1]), int(m[2])) if m and is_ours(out) else (0, 0)
def untouched(folder):
    """true when the pack is as this tool left it: no other file and no picture newer than Hashes.ini, which is written last"""
    try:
        t = os.stat(os.path.join(folder, 'Hashes.ini')).st_mtime + 2
        return all(re.fullmatch(r'[0-9a-f]{8}-([0-9a-f]{8}|index)\.png', e.name) and e.stat().st_mtime <= t for e in os.scandir(os.path.join(folder, IMAGES)))
    except OSError: return False
def write_ini(folder, passes, failed=False, gpu=None, card=None):
    with open(os.path.join(folder, 'Hashes.ini'), 'w') as f:
        f.write('; Crash Bash HD textures, made by bash_hdpack.py from your own disc\n; version=%d passes=%d%s gpu=%s\n' % (VERSION, passes, ' ai=failed' if failed else '', 'auto' if gpu is None else gpu))
        if card: f.write('; pass 2 on: %s\n' % card)

def build(a, say, tmp, pool):
    """make the pictures in tmp/new; returns (number of passes, why pass 2 is missing or not complete, or None, worth another try)"""
    new = os.path.join(tmp, 'new'); os.makedirs(new); exe = why = None; again = False
    if a.ai:
        try:
            exe = find_ai(a.ai) if a.ai != 'download' else get_ai(a.ai_cache or os.path.join(a.out, 'tools'), say)
            if not exe: sys.exit('no realesrgan-ncnn-vulkan with models/%s-x2.bin in %s' % (MODEL, a.ai))
        except NoAI as e: why = str(e); again = isinstance(e, NoDownload)
    if why and a.launcher and is_ours(a.out): return 0, why, again           # a pass 1 pack is already there
    say(.1, 'Reading the disc', True)
    try: disc = g.Disc(a.source)
    except (OSError, ValueError, struct.error) as e: sys.exit(str(e))
    arts, sheets = collect(disc, a.parts and [int(v) for v in a.parts.split(',')]); rows = pack_1(arts, sheets, new, say, pool, .12, .4 if exe else .97)
    if not exe: return 1, why, again
    n, bad, err, note = pack_2(exe, arts, sheets, rows, new, say, tmp, pool, .4, .5, .75, a.gpu)
    if err: return 1, err, False
    note = [note] if note else []
    if bad: note.append('%d of %d drawings came back damaged from the graphics card and keep pass 1' % (bad, len(arts)))
    return 2, '. '.join(note) or None, False

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('source'); p.add_argument('--out', required=True); p.add_argument('--ai', nargs='?', const='download')
    p.add_argument('--gpu', type=int, help='graphics card for pass 2: 0, 1, 2... (default: the first real one, then another one when that one fails)')
    p.add_argument('--ai-cache', help='where the downloaded Real-ESRGAN is kept (default: <pack dir>/tools)')
    p.add_argument('--parts', help='only these parts of CRASHBSH.DAT, for a test: 40,42'); p.add_argument('--launcher', action='store_true', help=argparse.SUPPRESS)
    p.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2)); a = p.parse_args(); out = os.path.join(a.out, IMAGES); say = Report(a.launcher)
    if os.path.isdir(out) and os.listdir(out) and not is_ours(a.out): sys.exit(out + ' holds a pack that this tool did not make: choose another folder, or move it away')
    os.makedirs(a.out, exist_ok=True)
    for d in os.listdir(a.out):                       # left by a run that was cut short
        if d.startswith('bash-hd-'): shutil.rmtree(os.path.join(a.out, d), ignore_errors=True)
    with tempfile.TemporaryDirectory(prefix='bash-hd-', dir=a.out) as tmp, multiprocessing.Pool(a.jobs) as pool:
        passes, why, again = build(a, say, tmp, pool)
        if why: why = ('Pass 2 left out: ' if passes < 2 else '') + ' '.join(why.split())
        if why and not a.launcher: print(why, file=sys.stderr)
        if passes:
            say(.99, 'Installing the pack', True); new = os.path.join(tmp, 'new')
            if os.path.isdir(out):                    # pictures that the player changed are kept aside
                os.rename(out, os.path.join(tmp, 'old') if untouched(a.out) else os.path.join(a.out, 'your-pictures-%d' % time.time()))
            os.rename(new, out); write_ini(a.out, passes, why and passes < 2 and not again, a.gpu, say.card)
    n = len(os.listdir(out)); text = '%d HD pictures, %s' % (n, 'pass 1 and pass 2 (AI)' + (' on ' + say.card if say.card else '') if passes == 2 else 'pass 1 only')
    if why: text += '. ' + why[:240]
    with open(os.path.join(a.out, 'status.txt'), 'w') as f: f.write(text + '\n')
    say(1, text, True)

if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt: sys.exit('stopped')
