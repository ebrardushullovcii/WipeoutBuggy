"""Paints the slide's colour map, its roughness/metal map and the flowing water: python paint.py -> maps/Flume_*.png
The enamel recipe is the one of the other towers: brushed colour, darker edges, a little rust and chipped paint. Needs Pillow and NumPy."""
import os
import random
from math import *
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES

HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../../screens/fonts/BowlbyOne-Regular.ttf'
S, BIG = 820, 4096
PAL = dict(purple='6a35b8', lime='86c21c', cream='fff0c6', orange='ff8420', navy='203648', gold='f2a600', steel='9fb7b9', porcelain='f6f1e6', inside='bfeee6', tongue='f0707c',
           ruler='f7c325', numbers='f7c325', tall='fff0c6', toilet='6a35b8', you='f04b26', floaty='ff8420', velvet='7a1fa0', glove='fffaf0', rubber='141f2b', teal='109d9e',
           wood='ab5830', red='f04b26', white='fffaf0', yellow='f2c400', mask='8fe3ee')
ROUGH = dict(purple=78, lime=78, cream=120, orange=90, navy=109, gold=72, steel=83, porcelain=46, inside=60, tongue=105, ruler=150, numbers=150, tall=120, toilet=110, you=110,
             floaty=70, velvet=235, glove=165, rubber=170, teal=110, wood=180, red=95, white=60, yellow=90, mask=30)
METAL = dict(steel=205, gold=190)
CLEAN = {'tongue', 'floaty', 'velvet', 'glove', 'rubber', 'mask', 'white', 'porcelain', 'inside', 'tall', 'toilet', 'you'}      # no rust on these


def paint(i):
    name = NAMES[i]; rng = random.Random(40 + i); rs = np.random.RandomState(900 + i); C = lambda c: '#' + PAL.get(c, c)
    noise = lambda w, h: np.array(Image.fromarray(rs.normal(size=(h, w)).astype('f')).resize((S, S), Image.Resampling.BICUBIC))
    Y, X = np.indices((S, S)) / S; im = Image.new('RGB', (S * 2, S * 2), C(name)); d = ImageDraw.Draw(im); K = S * 2 / 1000

    def text(x, y, t, w, h, c):
        f = ImageFont.truetype(FONT, 300); l, tt, r, b = f.getbbox(t); g = Image.new('L', (r - l, b - tt)); ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255)
        w, h = int(w * K), int(h * K); x, y = int(x * K - w / 2), int(y * K - h / 2); im.paste(C(c), (x, y, x + w, y + h), g.resize((w, h), Image.Resampling.LANCZOS))
    rr = lambda a, b, c, e, r, col: d.rounded_rectangle([k * K for k in (a, b, c, e)], r * K, fill=C(col))
    line = lambda p, c, w: d.line([(a * K, b * K) for a, b in p], C(c), max(1, int(w * K)))
    oval = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], C(c))

    def frame(*colours):
        for a, c in zip((0, 18, 44), colours): rr(a, a * 1.9, 1000 - a, 1000 - a * 1.9, 40 if a else 0, c)
    if name == 'ruler':                                 # five metres: a long line for each metre, short ones between. v runs up
        for k in range(20): y = 1000 - k * 50; line([(0, y), (1000 if k == 0 else 520 if k % 4 == 0 else 330 if k % 2 == 0 else 190, y)], 'navy', 15 if k % 4 == 0 else 9)
        line([(0, 0), (1000, 0)], 'navy', 13)
    if name == 'numbers':
        for k, t in enumerate(('5', '10', '15', '20', '25')): text((k % 3 + .5) * 1000 / 3, (k // 3 + .5) * 500, t, 150 if k == 0 else 270, 330, 'red' if k == 4 else 'navy')
    if name == 'tall':
        frame('navy', 'orange', 'cream'); text(500, 235, 'YOU MUST BE', 790, 190, 'navy'); text(500, 515, 'THIS TALL', 850, 290, 'red'); text(500, 790, 'TO RIDE', 520, 170, 'navy')
    if name == 'toilet':
        frame('gold', 'white', 'purple')
        for y, t, w, h, c in ((190, 'KEEP ARMS', 720, 135, 'white'), (350, 'AND LEGS INSIDE', 850, 125, 'white'), (580, 'THE TOILET', 850, 230, 'yellow'), (810, 'AT ALL TIMES', 700, 115, 'white')): text(500, y, t, w, h, c)
    if name == 'you': frame('navy', 'cream', 'red'); text(500, 500, 'YOU', 760, 560, 'cream')
    if name == 'floaty':
        for k in range(4): rr(k * 250 + 125, 0, k * 250 + 250, 1000, 0, 'cream')
    if name == 'wood':
        for _ in range(60):
            x, ph = rng.uniform(0, 1000), rng.random() * 8; line([(x + 6 * sin(y / 108 + ph), y) for y in range(0, 1010, 10)], rng.choice(['9c4823', 'b76233', 'c8773e']), rng.randint(2, 7))
    if name == 'tongue':
        for _ in range(900): x, y, r = rng.uniform(0, 1000), rng.uniform(0, 1000), rng.uniform(3, 8); oval(x, y, r, r * .8, rng.choice(['f68790', 'e4606e', 'f8949b']))
    if name == 'porcelain':
        for _ in range(34):                             # hairline cracks in the glaze
            x, y, a = rng.uniform(0, 1000), rng.uniform(0, 1000), rng.uniform(0, tau); p = [(x, y)]
            for _ in range(8): a += rng.uniform(-.5, .5); x += 16 * cos(a); y += 16 * sin(a); p.append((x, y))
            line(p, 'e4dccb', 2)
    im = im.resize((S, S), Image.Resampling.LANCZOS)
    n, f, g, fine, s = noise(9, 9), noise(70, 70), noise(420, 420), noise(S, S), noise(225, 8)
    ed = np.minimum(Y, 1 - Y); edge = np.exp(-ed * 24); drip = np.clip((s * .51 + f * .1 + .2) * np.exp(-Y * 3), 0, 1); mass = n * .036 + f * .029 + g * .02 + fine * .014 + .02 * s
    if name in CLEAN or name in ('purple', 'lime', 'orange', 'yellow'): mass = mass * .55
    wear = g * .46 + fine * .18 + f * .36 + n * .15; rust = np.clip((wear + edge * 1.3 + drip * .6 - 1.95) * 2, 0, 1); chips = np.clip((wear + edge * 1.05 - 1.9) * 4, 0, 1)
    if name in CLEAN: rust, chips = rust * 0, chips * 0
    if name in ('ruler', 'numbers'): edge = edge * 0; drip = drip * 0; rust = rust * .15
    if name in ('purple', 'lime'): rust *= .35                  # a slide is fibreglass, only the bolts rust
    a = np.array(im).astype('f'); a *= (1 + mass - edge * (.06 if name in CLEAN else .16) - (.03 if name in CLEAN else .12) * drip)[:, :, None]
    if name == 'tongue': a *= (1 - .30 * np.exp(-((X - .5) / .035) ** 2) + .05 * np.exp(-((abs(X - .5) - .10) / .05) ** 2))[:, :, None]     # the furrow down the middle
    if name == 'velvet': a *= (1 + .10 * np.sin(X * 40 + n))[:, :, None]
    a += (np.array([154, 65, 30]) - a) * rust[:, :, None]; a += (np.array([226, 216, 184]) - a) * chips[:, :, None]
    o = np.stack([255 + 0 * n, ROUGH.get(name, 95) + 10 * f + 7 * n + 60 * rust + fine * 5, METAL.get(name, 0) + chips * 30], 2)
    u8 = lambda q: Image.fromarray(np.clip(q, 0, 255).astype('uint8')); return i, u8(a), u8(o)


def water(n=1024):
    """Foamy streaks that repeat in both directions, so the game can move them along the slide. V runs along the slide, U across it."""
    y, x = np.indices((n, n)) / n; rs = np.random.RandomState(7); h = np.zeros((n, n), 'f')
    for _ in range(70):
        fx, fy = rs.randint(2, 15), rs.randint(-2, 3); h += np.sin(tau * (fx * x + fy * y + .10 * np.sin(tau * (y * rs.randint(1, 3) + rs.rand()))) + rs.rand() * tau) / sqrt(fx)
    h /= h.std(); deep, light, foam = (np.array(c, 'f') for c in ((22, 142, 196), (86, 208, 228), (240, 253, 255)))
    t = np.clip(h * .42 + .45, 0, 1)[:, :, None]; a = deep + (light - deep) * t; k = np.clip((h - 1.15) * 2.4, 0, 1); bank = np.exp(-(np.minimum(x, 1 - x) / .055) ** 2) * (.85 + .3 * np.sin(tau * 9 * y + 2 * h))
    a += (foam - a) * np.clip(k + bank, 0, 1)[:, :, None]; Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(HERE + '/maps/Flume_Water.png')


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True); A = Image.new('RGB', (GRID * S, GRID * S)); O = Image.new('RGB', A.size)
    with Pool(4) as p:
        for i, a, o in p.imap_unordered(paint, range(len(NAMES))): A.paste(a, (i % GRID * S, i // GRID * S)); O.paste(o, (i % GRID * S, i // GRID * S))
    A.resize((BIG, BIG), Image.Resampling.LANCZOS).save(HERE + '/maps/Flume_Paint.png'); O.resize((BIG // 2, BIG // 2), Image.Resampling.BILINEAR).save(HERE + '/maps/Flume_ORM.png')
    os.makedirs(HERE + '/work', exist_ok=True); A.resize((1100, 1100)).save(HERE + '/work/map.png'); water()
