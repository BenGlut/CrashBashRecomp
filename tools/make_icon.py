#!/usr/bin/env python3
"""make_icon.py: draws assets/psxrecomp.png and .ico (needs Pillow). Our own drawing: four players, four colours, one box in the middle.
Nothing in it comes from the game. The runtime looks for these two file names."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); N = 2048; C = N // 2
COLOURS = ((255, 205, 60), (238, 84, 190), (92, 214, 108), (244, 82, 66))
def mask(draw):
    m = Image.new('L', (N, N), 0); draw(ImageDraw.Draw(m)); return m
def shade(top, bottom):
    g = Image.new('RGB', (1, N)); [g.putpixel((0, y), tuple(int(a + (b - a) * y / N) for a, b in zip(top, bottom))) for y in range(N)]
    return g.resize((N, N))
def shadow(im, m, drop):
    s = Image.new('RGBA', (N, N), (6, 14, 30, 0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(24)).point(lambda v: v * 6 // 10)); im.alpha_composite(s, (0, drop))
im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); im.paste(shade((20, 60, 96), (12, 26, 58)), (0, 0), mask(lambda d: d.rounded_rectangle((90, 90, N - 90, N - 90), 420, fill=255)))
for (sx, sy), c in zip(((-1, -1), (1, -1), (-1, 1), (1, 1)), COLOURS):              # a player in each corner: an arrow head that runs to the middle
    x, y = C + sx * 520, C + sy * 520; a = math.atan2(-sy, -sx); p = lambda r, t: (x + r * math.cos(a + t), y + r * math.sin(a + t))
    m = mask(lambda d: (d.polygon((p(330, 0), p(235, 2.2), p(95, math.pi), p(235, -2.2)), fill=255)))
    m = m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: 255 if v > 127 else 0); shadow(im, m, 26); im.paste(Image.new('RGB', (N, N), c), (0, 0), m)
def box(d): d.rounded_rectangle((C - 330, C - 330, C + 330, C + 330), 70, fill=255)
m = mask(box).rotate(12, Image.BICUBIC); shadow(im, m, 34); im.paste(shade((255, 246, 226), (222, 196, 150)), (0, 0), m)
def boards(d):
    d.rounded_rectangle((C - 250, C - 250, C + 250, C + 250), 30, outline=255, width=34); d.line((C - 220, C + 220, C + 220, C - 220), fill=255, width=70)
im.paste(Image.new('RGB', (N, N), (112, 74, 44)), (0, 0), mask(boards).rotate(12, Image.BICUBIC))
im.resize((512, 512), Image.LANCZOS).save(f'{W}/psxrecomp.png', optimize=True)
im.resize((256, 256), Image.LANCZOS).save(f'{W}/psxrecomp.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
