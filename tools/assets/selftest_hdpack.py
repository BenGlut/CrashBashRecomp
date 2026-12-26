#!/usr/bin/env python3
"""selftest_hdpack.py: make a small disc image with made-up pictures (no game data), run bash_hdpack.py on it as the launcher does, and check
the pack. Used by the kit tests. With --ai it also downloads Real-ESRGAN and runs pass 2; without a usable graphics card it must keep pass 1."""
import os, random, re, struct, subprocess, sys, tempfile, time, zlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
import bash_hdpack as tool, bash_gfx as g, dualpass as d
TOOL = os.path.join(here, 'bash_hdpack.py'); cpp = os.path.join(here, '..', '..', 'mods', 'plugins', 'crashbash_hd_textures.cpp')
if os.path.isfile(cpp):
    v = int(re.search(r'kToolVersion = (\d+)', open(cpp, encoding='utf-8').read()).group(1))
    assert v == tool.VERSION, 'kToolVersion (%d) and VERSION (%d) differ: the launcher would make the pack at every start' % (v, tool.VERSION)

grey = [0] + [i * 2 * 0x421 for i in range(1, 16)]; red = [0] + [i * 2 for i in range(1, 16)]; rnd = random.Random(1)
def nibbles(px): return bytes(px[i] | px[i + 1] << 4 for i in range(0, len(px), 2))
ramp = [[1 + (x + s) * 14 // 64 for y in range(32) for x in range(32)] for s in (0, 32)]                       # one slope of grey over two pictures
ball = [(3 if x < 12 else 9) if (x - 11.5) ** 2 + (y - 11.5) ** 2 < 130 else 0 for y in range(24) for x in range(24)]
noise = [rnd.randrange(1, 16) for _ in range(256)]; frames = [[1 + (v + k) % 15 for v in ramp[0]] for k in (3, 5)]
def texture_set():
    """two halves of a slope, a ball, and a last picture without a palette of its own; the first picture moves (two frames)"""
    pal = b''.join(struct.pack('<I16H', 16, *p) for p in (grey, grey, red)); pics = b''
    for w, h, p, px in ((32, 32, 0, ramp[0]), (32, 32, 1, ramp[1]), (24, 24, 2, ball), (16, 16, None, noise)):
        pics += struct.pack('<HHHHIHHi', w // 4, h, 0, 0, 0, 0xFFFE if p is None else p << 1, 0, 1) + nibbles(px)
    first = 0x20 + len(pal); at = first + len(pics); size = len(nibbles(ramp[0])); track = struct.pack('<ii', 8, 0) + struct.pack('<i', 1) + struct.pack('<5i', 20, 0, 2, 128, 0) + struct.pack('<ii', 8, 4 + size)
    b = struct.pack('<IIHHIiIII', 8, 0, 4, 3, first - 0xC, 0x10, 0, at, 0) + pal + pics + track + b''.join(map(nibbles, frames)); return b[:4] + struct.pack('<I', len(b)) + b[8:]
def model():
    """two squares side by side, the left one with picture 0 and the right one with picture 1, then a face with the last picture and palette 1"""
    vert = b''.join(struct.pack('<4h', x, y, 0, 0) for x, y in ((0, 0), (0, 9), (9, 0), (9, 9), (9, 0), (9, 9), (18, 0), (18, 9), (50, 0), (50, 9), (59, 0)))
    uv = struct.pack('<11H', 0, 31 << 8, 31, 31 | 31 << 8, 0, 31 << 8, 31, 31 | 31 << 8, 0, 15 << 8, 15)
    strips = struct.pack('<4H', 2 << 8, 2 << 8, 1 << 8, 0xFFFF); index = struct.pack('<5H', 0, 1, 4, 5, 8); runs = struct.pack('<3H', 0 | 1 << 9, 1 | 1 << 9, 0x8001); h = 0x58; at = h + 0x34; head = bytearray(0x34)
    struct.pack_into('<H', head, 8, 5); body = b''
    for o, b in ((0x10, bytes(0x14) + vert), (0x14, strips), (0x18, index), (0x1C, runs)): struct.pack_into('<i', head, o, at + len(body) - h - o); body += b
    top = bytearray(0x58); struct.pack_into('<I', top, 0, 0x0C160029); struct.pack_into('<I', top, 0x54, 1); struct.pack_into('<i', top, 0x24, at + len(body) - 0x24); return bytes(top + head) + body + uv
def image(path):
    """a raw disc image with the program (its table of parts) and the folder CRASHBSH"""
    data = [texture_set(), model()]; base = g.TABLE - 0x800; exe = bytearray(2048 + 0x800 + 8 * g.PARTS); struct.pack_into('<I', exe, 0x18, base); dat = b''
    for i, b in enumerate(data): struct.pack_into('<II', exe, 2048 + 0x800 + 8 * i, len(dat) // 2048, len(b)); dat += b.ljust(-(-len(b) // 2048) * 2048, b'\0')
    sec = {}; where = {}; at = 30
    for n, b in ((g.PROGRAM, bytes(exe)), ('CRASHBSH.DAT', dat)):
        where[n] = at, len(b)
        for i in range(0, len(b), 2048): sec[at] = b[i:i + 2048]; at += 1
    def entry(name, lba, size, folder): n = name.encode(); r = struct.pack('<BBIIII7sBBBHHB', 0, 0, lba, 0, size, 0, b'\0' * 7, 2 if folder else 0, 0, 0, 1, 0, len(n)) + n; r += b'\0' * (len(r) & 1); return bytes([len(r)]) + r[1:]
    def folder(lba, items): sec[lba] = b''.join(entry(*i) for i in [('\0', lba, 2048, True), ('\1', 20, 2048, True)] + items)
    folder(20, [('CRASHBSH', 21, 2048, True), (g.PROGRAM + ';1', *where[g.PROGRAM], False)]); folder(21, [('CRASHBSH.DAT;1', *where['CRASHBSH.DAT'], False)]); sec[16] = b'\1CD001\1\0' + b'\0' * 148 + entry('\0', 20, 2048, True)
    with open(path, 'wb') as f:
        for n in range(at): f.write(b'\0' * 24 + sec.get(n, b'').ljust(2048, b'\0') + b'\0' * 280)

def launch(disc, out, *more):                          # the launcher keeps stdin open until the player cancels
    return subprocess.Popen([sys.executable, '-I', '-B', TOOL, disc, '--out', out, '--jobs', '2', '--launcher', *more], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def main():
    with tempfile.TemporaryDirectory() as t:
        disc = os.path.join(t, 'disc.bin'); image(disc); arts, sheets = tool.collect(g.Disc(disc)); by = {a.px: a for a in arts}
        assert len(sheets) == 6 and len(arts) == 6, 'found %d pictures and %d drawings: 4 of the set and 2 frames' % (len(sheets), len(arts))
        left, right = by[tuple(ramp[0])], by[tuple(ramp[1])]; W = 32 + 2 * d.REACH
        assert left.around[1] and right.around[0] and not left.around[0] and not left.around[2], 'the two halves of the slope are not neighbours, or have too many'
        row = d.wide(left)[(d.REACH + 9) * W:(d.REACH + 10) * W]; assert row[-d.REACH:] == [grey[v] for v in ramp[1][9 * 32:9 * 32 + d.REACH]], 'the picture does not go on in its neighbour'
        assert by[tuple(noise)].pal == tuple(grey), 'the last picture does not have the colours that the model says'
        assert by[tuple(frames[1])].more[1], 'a frame of a moving picture has lost its neighbours'
        out = os.path.join(t, 'pack'); t0 = time.time(); p = launch(disc, out, *sys.argv[1:]); lines = p.stdout.read().splitlines(); assert p.wait(600) == 0 and lines[-1].startswith(b'@1.000 '), lines[-3:]
        made = os.path.join(out, tool.TOOL.images); names = sorted(os.listdir(made)); print('whole run: %d pictures, %.1f s, last %r' % (len(names), time.time() - t0, lines[-1]))
        assert d.info(tool.TOOL, out)[0] == tool.VERSION and d.untouched(tool.TOOL, out) and os.path.isfile(os.path.join(out, 'status.txt'))
        find = lambda px: d.read_png(os.path.join(made, next(n for n in names if n.startswith('%08x-' % zlib.crc32(nibbles(px)))))); both = d.info(tool.TOOL, out)[1] == 2
        for crc, s in sheets.items():
            w, h, c, b = d.read_png(os.path.join(made, next(n for n in names if n.startswith('%08x-' % crc)))); assert (w, h) == (s['w'] * 16, s['h'] * 4), 'the picture is not 4 times larger'
        w, h, c, b = find(ball); ink = lambda X, Y: b[(Y * w + X) * c + (3 if both else 0)] != 0
        steps = {sum(ink(X, Y) for X in range(96)) for Y in range(48)}; assert len(steps) > 12, 'the outline of a round picture is not rounded'          # 24 rows of square texels give 12 widths at most
        a, b = find(ramp[0]), find(ramp[1]); jump = max(abs(a[3][(y * 128 + 127) * a[2]] - b[3][y * 128 * b[2]]) for y in range(128)); assert jump <= (16 if both else 1), 'a line between two neighbours: %d' % jump
        try_out = os.path.join(t, 'cancel'); p = launch(disc, try_out); p.stdout.readline(); t0 = time.time(); p.stdin.close(); p.stdout.read(); rc = p.wait(20); left = os.path.isdir(try_out) and os.listdir(try_out)
        assert rc != 0 and not left, 'cancel: rc %d, left behind %r' % (rc, left); print('cancel: rc %d after %.1f s, nothing left' % (rc, time.time() - t0))
        theirs = os.path.join(t, 'theirs', tool.TOOL.images); os.makedirs(theirs); open(os.path.join(theirs, 'mine.png'), 'w').close(); p = launch(disc, os.path.dirname(theirs)); p.stdout.read()
        assert p.wait(60) != 0 and os.listdir(theirs) == ['mine.png'], 'a pack that the tool did not make was touched'
        extra = os.path.join(made, '12345678-index.png'); open(extra, 'w').close(); os.utime(extra, (time.time() + 60,) * 2); p = launch(disc, out); p.stdout.read()
        assert p.wait(60) == 0 and any(f.startswith('your-pictures-') for f in os.listdir(out)), 'a picture that the player added was not kept aside'
        if '--ai' in sys.argv: assert b'pass 2 (AI)' in lines[-1] or b'Pass 2 left out' in lines[-1], lines[-1]
    print('bash_hdpack self test: OK')
if __name__ == '__main__': main()
