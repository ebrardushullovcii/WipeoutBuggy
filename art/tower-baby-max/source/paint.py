"""Paints the two maps: python paint.py    Needs Pillow and NumPy. The lettering is the game's own font."""
import os
from math import cos, pi, radians, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from regions import BABIES_SOURCE, COPIED, PX, SWATCHES, babies

HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); K = 4; random = np.random.default_rng(10)
theirs = [Image.open(os.path.join(BABIES_SOURCE, 'maps', name)).convert('RGB') for name in ('Babies_Paint.png', 'Babies_ORM.png')]; colour, surface = Image.new('RGB', (1024, 1024), (120, 120, 120)), Image.new('RGB', (1024, 1024), (255, 140, 0))
for name in COPIED:
    x, y, w, h = babies.PX[name]
    for a, b in zip((colour, surface), theirs): a.paste(b.crop((x, y, x + w, y + h)), PX[name][:2])


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return '%02x%02x%02x' % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


class Art:
    """One region, drawn four times as large. Coordinates are pixels of the finished map."""
    def __init__(self, name, bottom, top=None):
        self.box = PX[name]; self.w, self.h = self.box[2:]; self.im = Image.new('RGB', (self.w * K, self.h * K), rgb(bottom)); self.d = ImageDraw.Draw(self.im)
        if top:
            for y in range(self.h * K): self.d.line((0, y, self.w * K, y), rgb(mix(top, bottom, y / (self.h * K))))
    def oval(self, x, y, a, b, c): self.d.ellipse([v * K for v in (x - a, y - b, x + a, y + b)], rgb(c))
    def box_(self, x0, y0, x1, y1, r, c): self.d.rounded_rectangle([v * K for v in (x0, y0, x1, y1)], r * K, rgb(c))
    def line(self, points, w, c): self.d.line([(x * K, y * K) for x, y in points], rgb(c), int(w * K), 'curve')
    def shape(self, points, c): self.d.polygon([(x * K, y * K) for x, y in points], rgb(c))
    def text(self, x, y, size, words, c, turn=0):
        layer = Image.new('RGBA', self.im.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).text((x * K, y * K), words, rgb(c) + (255,), font=ImageFont.truetype(FONT, int(size * K)), anchor='mm')
        layer = layer.rotate(turn, Image.Resampling.BICUBIC, center=(x * K, y * K)); self.im.paste(layer, (0, 0), layer)
    def done(self, rough, grain=1.6, metal=0):
        a = np.asarray(self.im.resize((self.w, self.h), Image.Resampling.LANCZOS)).astype('f4'); n = random.normal(0, 1, (self.h // 6 + 1, self.w // 6 + 1)).astype('f4')
        n = np.asarray(Image.fromarray(n).resize((self.w, self.h), Image.Resampling.BICUBIC)); a *= 1 + .01 * grain * n[..., None]; x, y = self.box[:2]
        colour.paste(Image.fromarray(a.clip(0, 255).astype('u1')), (x, y)); surface.paste((255, int(rough * 255), int(metal * 255)), (x, y, x + self.w, y + self.h))


for name, (low, high, rough, metal) in SWATCHES.items(): Art(name, low, high).done(rough, 1.6, metal)

# his father's eyes: big, blue and sure of everything. A bit wetter
a = Art('eyemax', 'fffdf8'); c = 160; a.oval(c, c, 112, 112, '0b1d4a')
for k in range(48): t = 1 - k / 48; a.oval(c, c, 104 * t, 104 * t, mix('1546b8', '62b4ff', (k / 48) ** .75))
for k in range(44): t = tau * k / 44; a.line([(c + 64 * cos(t), c + 64 * sin(t)), (c + 98 * cos(t), c + 98 * sin(t))], 2.2, ('2a66d8', '8fcfff')[k % 2])
a.oval(c, c, 62, 64, '070b18'); a.oval(c - 38, c - 44, 34, 34, 'ffffff'); a.oval(c + 38, c + 42, 15, 15, 'eef8ff'); a.oval(c + 50, c - 30, 8, 8, 'dff0ff'); a.done(.28, .3)

# MAX VOLUME is his father. He is still at the other end of the dial
a = Art('bibmax', 'fdf3dc', 'fffaf0'); a.text(160, 210, 78, 'MIN', 'e8562c'); a.text(160, 268, 42, 'VOLUME', '1c3d86')
for s in (-1, 1): a.line([(160 + s * 128, 30), (160 + s * 134, 160), (160 + s * 104, 262)], 5, '7fa9ee')
a.done(.7)

# the cone, in rings, seen from the front
a = Art('cone', '161a24'); c = 128
for r, tone in ((126, '0c0f16'), (112, '232935'), (104, '141821'), (92, '272e3b'), (84, '161b25'), (72, '2a3240'), (64, '181d28'), (52, '2c3443'), (44, '1a202b')): a.oval(c, c, r, r, tone)
a.oval(c, c, 36, 36, 'b9811c'); a.oval(c, c, 32, 32, 'f0b935'); a.oval(c - 10, c - 11, 10, 9, 'ffe28a'); a.done(.5, .6)

# speaker cloth, the colour of a face
a = Art('baffle', 'e9bd92', 'f8d8b4')
for y in range(0, 256, 8):
    for x in range(0, 256, 8): a.oval(x + (4 if y // 8 % 2 else 0), y + 4, 1.7, 1.7, 'c98f62')
a.done(.85, 1)

# quilted powder blue, one size smaller
a = Art('quilt', '6c98ea', '9cc2ff')
for k in range(-8, 9):
    for s in (1, -1): a.line([(k * 42 + 128 - 160 * s, -32), (k * 42 + 128 + 160 * s, 288)], 2.4, '557fd4')
a.done(.75)

# a very small paisley tie
a = Art('tie', 'e9682a', 'ff9048')
for i, (x, y) in enumerate(((34, 40), (92, 66), (44, 108), (96, 140), (36, 176), (88, 214))):
    a.oval(x, y, 15, 18, 'ffd27a'); a.oval(x, y + 1, 10, 13, 'd8481c'); a.oval(x, y + 3, 4.5, 6, 'fff0c8')
a.done(.6)

# the little plate on his back
a = Art('label', '1c3d86'); a.box_(8, 8, 248, 152, 14, 'fff6e2'); a.text(128, 52, 25, 'BABY MONITOR', '1c3d86'); a.text(128, 92, 21, 'HE HEARS YOU.', 'e8562c'); a.text(128, 122, 21, 'YOU HEAR HIM.', 'e8562c'); a.done(.5, .6)

os.makedirs(HERE + '/maps', exist_ok=True); colour.save(HERE + '/maps/Baby_Max_Paint.png'); surface.save(HERE + '/maps/Baby_Max_ORM.png')
