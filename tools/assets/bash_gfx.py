"""bash_gfx.py: the pictures of Crash Bash (Europe, SCES-02834), read from the player's own disc image. Python 3, standard library only.

The layout of a texture set is described in docs/ASSETS.md of crash_bash_decomp (jake-r-r-w, MIT) for the USA disc. The European one was checked against it
and against what the running game sends to video memory (NOTES.md, "Textures").
  set     u32 8, u32 size, u16 pictures, u16 palettes, u32 offset of the first picture, i32 offset of the palettes, u32, u32 offset of the moving textures, u32 (an offset counts from its own field)
  palette u32 n (16 or 256), then n 16 bit colours
  picture u16 w (words of video memory), u16 h, u16, u16, u32 0, u16 palette << 1 | 8 bit flag (0x7FFF: none), u16 flags, i32 frames, then w * h * 2 bytes
          The last picture of a set often has no palette of its own: the model says which one.
  moving  i32 tracks, i32 scrolls. Tracks: i32 n, then n times i32 frame table, i32 picture, i32 frames, i32 speed, i32 position. Table: i32 a frame
The part after a texture set is the model that wears it. Its faces say which borders of two pictures lie side by side in the game.
  model   0x24 texture coordinates, 0x54 u32 meshes, 0x58 mesh headers of 0x34 bytes
  mesh    +8 u16 faces, +0x10 vertices, +0x14 strips, +0x18 coordinates of a face, +0x1C pictures: bits 0-8, 9-14 faces - 1, 15 = the last picture, with
          this palette"""
import collections, os, re, struct, zlib
PROGRAM, TABLE, PARTS = 'SCES_028.34', 0x8004EA64, 1349
SCREENS, SCREEN = (138, 139, 140, 141, 142), (512, 256)   # the five full-screen pictures of the start. This version of the game shows 140 and 141 (Universal, Sony); nothing in it names 138, 139 or 142

class Disc:
    """a raw image (2352 bytes a sector) of one data track"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            m = re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())
            if not m: raise ValueError('no FILE line in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), m.group(1))
        self.f = open(path, 'rb')
        root = self.read(16, 2048)
        if root[1:6] != b'CD001': raise ValueError(path + ' is not a raw (2352 bytes per sector) disc image')
        self.files = {}; self.walk(*struct.unpack_from('<I4xI', root, 158), '')
        if PROGRAM not in self.files: raise ValueError('this is not Crash Bash (Europe), SCES-02834')
        exe = self.read(*self.files[PROGRAM]); at = TABLE - struct.unpack_from('<I', exe, 0x18)[0] + 2048
        self.parts = [struct.unpack_from('<II', exe, at + 8 * i) for i in range(PARTS)]
        self.dat = self.files['CRASHBSH/CRASHBSH.DAT'][0]
    def read(self, lba, size):
        n = (size + 2047) // 2048; self.f.seek(lba * 2352); raw = self.f.read(n * 2352)
        return b''.join(raw[i * 2352 + 24:i * 2352 + 2072] for i in range(n))[:size]
    def walk(self, lba, size, name):
        d = self.read(lba, size); p = 0
        while p < size:
            n = d[p]
            if not n: p = (p // 2048 + 1) * 2048; continue
            at, length = struct.unpack_from('<I4xI', d, p + 2); s = d[p + 33:p + 33 + d[p + 32]]
            if s not in (b'\0', b'\1'):
                full = name + s.decode('ascii', 'replace').split(';')[0]
                if d[p + 25] & 2: self.walk(at, length, full + '/')
                else: self.files[full] = at, length
            p += n
    def part(self, i): s, n = self.parts[i]; return self.read(self.dat + s, n)

def texture_set(d):
    """(palettes, pictures) of one part, or None when it is no texture set. A picture: at, w (words), h, bits (4, 8 or 16), palette, flags, frames, f4, f6, data"""
    if len(d) < 0x20 or struct.unpack_from('<I', d)[0] != 8: return None
    size, n, np, first, pal = struct.unpack_from('<IHHIi', d, 4); first += 0xC; pal += 0x10
    if size > len(d) or not 0x20 <= first <= size or not 0 <= pal < size: return None
    pals = []; p = pal
    for _ in range(np):
        c = struct.unpack_from('<I', d, p)[0]
        if c not in (16, 256): raise ValueError('palette of %d colours at 0x%X' % (c, p))
        pals.append(struct.unpack_from('<%dH' % c, d, p + 4)); p += 4 + 2 * c
    out = []; p = first
    for i in range(n):
        w, h, a, b, z, ref, flags, frames = struct.unpack_from('<HHHHIHHi', d, p)
        if not w or not h or w > 1024 or h > 512 or p + 20 + w * h * 2 > len(d): raise ValueError('picture %d of %d at 0x%X: %d x %d' % (i, n, p, w, h))
        k = None if ref == 0x7FFF else ref >> 1
        out.append(dict(at=p, w=w, h=h, bits=16 if k is None else 8 if ref & 1 else 4, pal=k, ref=ref, flags=flags, frames=frames, f4=a, f6=b, data=d[p + 20:p + 20 + w * h * 2]))
        p += 20 + w * h * 2
    return pals, out, dict(end=p, size=size, anim=struct.unpack_from('<I', d, 0x18)[0], pal=pal)

def screen(d):
    """a full-screen picture (TGA, 16 bits, last row first) as the game sends it to the display (0x800185FC): first row first, red and blue swapped, cut to
    the display -> the colours of its dots, or None"""
    w, h = SCREEN
    if len(d) < 18 or d[1:3] != b'\0\2' or d[16] != 16: return None
    have = struct.unpack_from('<2H', d, 12)
    h = min(h, have[1])                               # 139 is 240 rows high
    if have[0] != w or len(d) < 18 + w * have[1] * 2: return None
    px = struct.unpack_from('<%dH' % (w * have[1]), d, 18); return [v >> 10 & 31 | v & 0x3E0 | (v & 31) << 10 for y in range(h) for v in px[(have[1] - 1 - y) * w:(have[1] - y) * w]]

def moving(d, pics):
    """the frames of the moving textures: [(number of the picture they take the place of, data)]"""
    s32 = lambda o: struct.unpack_from('<i', d, o)[0]; at = s32(0x18); out = []
    if not at or not s32(at): return out
    at += s32(at)
    for r in range(at + 4, at + 4 + 20 * s32(at), 20):
        n = s32(r + 4); size = len(pics[n]['data'])
        for f in range(s32(r + 8)):
            q = r + s32(r) + 4 * f; q += s32(q); out.append((n, d[q:q + size]))
    return out

def faces(d):
    """every textured face of a model: (mesh, [(vertex, u, v)] * 3, its picture word)"""
    if len(d) < 0x58 or struct.unpack_from('<H', d, 2)[0] != 0x0C16: return
    u16 = lambda o: struct.unpack_from('<H', d, o)[0]; own = lambda o: o + struct.unpack_from('<i', d, o)[0]; uv = own(0x24)
    for k in range(struct.unpack_from('<I', d, 0x54)[0]):
        h = 0x58 + 0x34 * k; n = u16(h + 8); vert = own(h + 0x10) + 0x14; strip = own(h + 0x14); index = own(h + 0x18); run = own(h + 0x1C); words = []
        while len(words) < n: w = u16(run); run += 2; words += [w] * (1 + (w >> 9 & 63))
        f = v = 0
        while f < n and u16(strip) != 0xFFFF:
            s = u16(strip); strip += 2
            for i in range(0 if s & 1 else s >> 8):
                q = uv + 2 * u16(index + 2 * (f + i)); yield k, [(struct.unpack_from('<3h', d, vert + 8 * (v + i + j)), d[q + 2 * j], d[q + 2 * j + 1]) for j in range(3)], words[f + i]
            f += s >> 8; v += (s >> 8) + 2

LEFT, RIGHT, TOP, BOTTOM = range(4)
def joints(d, pics):
    """-> (the (picture, palette) that the model wears, joints). A joint: two borders that share an edge of the model, {(picture, palette, border): {(picture,
    palette, border, first, last): times}}; first and last = the place on the neighbour's border beside the two ends of this one"""
    edges = collections.defaultdict(list); worn = set(); out = collections.defaultdict(collections.Counter)
    for k, f, word in faces(d):
        n = len(pics) - 1 if word & 0x8000 else word & 511; pal = word & 511 if word & 0x8000 else pics[n]['pal']; worn.add((n, pal)); w, h = width(pics[n]), pics[n]['h']
        for x in range(3):
            (a, u, v), (b, p, q) = sorted((f[x], f[(x + 1) % 3]))
            if u == p and v != q: side = LEFT if u <= 1 else RIGHT if u >= w - 2 else None; ends = v, q
            elif v == q and u != p: side = TOP if v <= 1 else BOTTOM if v >= h - 2 else None; ends = u, p
            else: side = None; ends = 0, 0
            edges[k, a, b].append((n, pal, side, ends))
    for e in edges.values():
        if len(e) != 2 or e[0][2] is None or e[1][2] is None: continue
        for (n, pal, side, (a, b)), (m, own, s, (c, e_)) in (e, e[::-1]):
            size = pics[n]['h'] if side < 2 else width(pics[n]); at = lambda t: round(c + (t - a) * (e_ - c) / (b - a)); out[n, pal, side][m, own, s, at(0), at(size - 1)] += 1
    return worn, out

def pixels(t):
    """row-major values: palette numbers, or 15 bit colours"""
    d = t['data']
    if t['bits'] == 16: return struct.unpack('<%dH' % (len(d) // 2), d)
    if t['bits'] == 8: return tuple(d)
    return tuple(v for b in d for v in (b & 15, b >> 4))
def width(t): return t['w'] * 16 // t['bits']
def c16(v): return bytes((((v & 31) * 255 + 15) // 31, ((v >> 5 & 31) * 255 + 15) // 31, ((v >> 10 & 31) * 255 + 15) // 31, 255 if v else 0))
def png(path, w, h, rgba):
    raw = b''.join(b'\0' + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))
    part = lambda k, c: struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c))
    with open(path, 'wb') as f: f.write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + part(b'IDAT', zlib.compress(raw, 6)) + part(b'IEND', b''))
