"""Adds Whistler's baby to the two maps of tower-babies: python paint.py
The upper three quarters stay exactly as they are, so this folder's maps fit all three babies. Needs Pillow and NumPy. The lettering is the game's own font."""
import os
from math import cos, pi, radians, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from regions import BABIES_SOURCE, OWN, SWATCHES

HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); K = 4
random = np.random.default_rng(9)
colour, surface = (Image.open(os.path.join(BABIES_SOURCE, 'maps', name)).convert('RGB') for name in ('Babies_Paint.png', 'Babies_ORM.png'))


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return '%02x%02x%02x' % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


class Art:
    """One region, drawn four times as large. Coordinates are pixels of the finished map."""
    def __init__(self, name, bottom, top=None):
        self.box = OWN[name]; self.w, self.h = self.box[2:]; self.im = Image.new('RGB', (self.w * K, self.h * K), rgb(bottom)); self.d = ImageDraw.Draw(self.im)
        if top:
            for y in range(self.h * K): self.d.line((0, y, self.w * K, y), rgb(mix(top, bottom, y / (self.h * K))))
    def oval(self, x, y, a, b, c): self.d.ellipse([v * K for v in (x - a, y - b, x + a, y + b)], rgb(c))
    def shape(self, points, c): self.d.polygon([(x * K, y * K) for x, y in points], rgb(c))
    def text(self, x, y, size, words, c, turn=0):
        layer = Image.new('RGBA', self.im.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).text((x * K, y * K), words, rgb(c) + (255,), font=ImageFont.truetype(FONT, int(size * K)), anchor='mm')
        layer = layer.rotate(turn, Image.Resampling.BICUBIC, center=(x * K, y * K)); self.im.paste(layer, (0, 0), layer)
    def done(self, rough, grain=1.6):
        a = np.asarray(self.im.resize((self.w, self.h), Image.Resampling.LANCZOS)).astype('f4'); n = random.normal(0, 1, (self.h // 6 + 1, self.w // 6 + 1)).astype('f4')
        n = np.asarray(Image.fromarray(n).resize((self.w, self.h), Image.Resampling.BICUBIC)); a *= 1 + .01 * grain * n[..., None]; x, y = self.box[:2]
        colour.paste(Image.fromarray(a.clip(0, 255).astype('u1')), (x, y)); surface.paste((255, int(rough * 255), 0), (x, y, x + self.w, y + self.h))


for name, (low, high, rough) in SWATCHES.items(): Art(name, low, high).done(rough)

# his father's bathing suit, one size smaller
a = Art('suit', 'fff3d6')
for k in range(5): a.d.rectangle([0, (k * 40 + 6) * K, 192 * K, (k * 40 + 26) * K], rgb('dc3528'))
a.done(.6)

# his father's sign says NO RUNNING!
a = Art('bibwhistler', 'fff0d2', 'fffaf0'); a.text(128, 82, 74, 'NO', 'e02e22'); a.text(128, 146, 31, 'CRAWLING!', '17304e', 3)
a.d.arc([v * K for v in (92, 166, 164, 206)], 205, 335, rgb('17304e'), 5 * K); a.done(.6)

# a strict eye, but still a baby's
a = Art('eyepup', 'fffdf8'); c = 112
a.oval(c, c, 78, 78, '0b1626')
for k in range(40): t = 1 - k / 40; a.oval(c, c, 72 * t, 72 * t, mix('0d3a5e', '3f9fd0', (k / 40) ** .7))
for k in range(48): t = tau * k / 48; a.d.line([v * K for v in (c + 46 * cos(t), c + 46 * sin(t), c + 68 * cos(t), c + 68 * sin(t))], rgb(('1a5580', '6cc4ea')[k % 2]), int(1.6 * K))
a.oval(c, c, 46, 48, '060b16'); a.oval(c - 26, c - 30, 21, 21, 'ffffff'); a.oval(c + 26, c + 28, 9, 9, 'e8f6ff'); a.done(.32, .4)

# the emblem: a life ring with a plaster on it. No red cross, that is a protected sign
a = Art('emblem', '17304e'); c = 80; a.oval(c, c, 75, 75, 'fff3d6'); r = 62
for k in range(8): a.d.pieslice([v * K for v in (c - r, c - r, c + r, c + r)], k * 45 - 22.5, k * 45 + 22.5, fill=rgb(('fffdf6', 'dc3528')[k % 2]))
a.oval(c, c, 33, 33, '17304e'); a.oval(c, c, 28, 28, 'fff3d6'); u = (cos(radians(-38)), sin(radians(-38))); at = lambda s, t: (c + 25 + u[0] * s - u[1] * t, c + 25 + u[1] * s + u[0] * t)
for length, width, tone in ((36, 16, '17304e'), (36, 13, 'eab088')): a.shape([at(-length, -width), at(length, -width), at(length, width), at(-length, width)], tone); a.oval(*at(-length, 0), width, width, tone); a.oval(*at(length, 0), width, width, tone)
a.shape([at(-13, -13), at(13, -13), at(13, 13), at(-13, 13)], 'd0885c'); a.done(.5, .6)

colour.save(HERE + '/maps/Babies_Paint.png'); surface.save(HERE + '/maps/Babies_ORM.png')
