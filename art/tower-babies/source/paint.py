"""Paints the babies' colour map and their roughness/metal map (green is roughness, blue is metal): python paint.py
Needs Pillow and NumPy. The lettering is the game's own font."""
import importlib.util
import os
from math import cos, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from regions import COPIED, NEW, PX

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', '..'); LAST = os.path.join(ART, 'last-weapons', 'source')
spec = importlib.util.spec_from_file_location('last_regions', os.path.join(LAST, 'regions.py')); last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); K = 4
random = np.random.default_rng(8)
colour = Image.new('RGB', (1024, 1024), '#1c3a58'); surface = Image.new('RGB', (1024, 1024), (255, 110, 0))
old = {'colour': Image.open(LAST + '/maps/Weapons6_Paint.png').convert('RGB'), 'surface': Image.open(LAST + '/maps/Weapons6_ORM.png').convert('RGB')}


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c)
def mix(a, b, t): return tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def copy(name, source=None):
    x, y, w, h = last.R[source or name]; X, Y, W, H = PX[name]
    for new, key in ((colour, 'colour'), (surface, 'surface')): new.paste(old[key].crop((x, y, x + w, y + h)).resize((W, H), Image.Resampling.LANCZOS), (X, Y))


class Art:
    """One region, drawn four times as large. Coordinates are pixels of the finished map."""
    def __init__(self, name, bottom, top=None):
        self.name = name; self.w, self.h = PX[name][2:]; self.im = Image.new('RGB', (self.w * K, self.h * K), rgb(bottom)); self.d = ImageDraw.Draw(self.im)
        if top:
            for y in range(self.h * K): self.d.line((0, y, self.w * K, y), mix(top, bottom, y / (self.h * K)))
    def oval(self, x, y, a, b, c): self.d.ellipse([v * K for v in (x - a, y - b, x + a, y + b)], rgb(c))
    def ring(self, x, y, r, c, w): self.d.ellipse([v * K for v in (x - r, y - r, x + r, y + r)], outline=rgb(c), width=int(w * K))
    def shape(self, points, c): self.d.polygon([(x * K, y * K) for x, y in points], rgb(c))
    def line(self, points, c, w):
        self.d.line([(x * K, y * K) for x, y in points], rgb(c), int(w * K), joint='curve')
        for x, y in (points[0], points[-1]): self.oval(x, y, w / 2, w / 2, c)
    def text(self, x, y, size, words, c, turn=0, edge=0, edgecolour='0b1b30'):
        layer = Image.new('RGBA', self.im.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).text((x * K, y * K), words, rgb(c) + (255,), font=ImageFont.truetype(FONT, int(size * K)), anchor='mm', stroke_width=int(edge * K), stroke_fill=rgb(edgecolour) + (255,))
        layer = layer.rotate(turn, Image.Resampling.BICUBIC, center=(x * K, y * K)); self.im.paste(layer, (0, 0), layer)
    def done(self, rough, metal=0, grain=1.6):
        a = np.asarray(self.im.resize((self.w, self.h), Image.Resampling.LANCZOS)).astype('f4'); n = random.normal(0, 1, (self.h // 6 + 1, self.w // 6 + 1)).astype('f4')
        n = np.asarray(Image.fromarray(n).resize((self.w, self.h), Image.Resampling.BICUBIC)); a *= 1 + .01 * grain * n[..., None]
        colour.paste(Image.fromarray(a.clip(0, 255).astype('u1')), PX[self.name][:2]); surface.paste((255, int(rough * 255), int(metal * 255)), (*PX[self.name][:2], PX[self.name][0] + self.w, PX[self.name][1] + self.h))


def crown(a, x, y, s, c='ffd23c', dark='b8740a', gems=('e23a4c', '2fe6cc', 'e23a4c')):
    a.shape([(x - s, y + s * .55), (x - s * 1.12, y - s * .45), (x - s * .5, y + s * .02), (x, y - s * .8), (x + s * .5, y + s * .02), (x + s * 1.12, y - s * .45), (x + s, y + s * .55)], c)
    a.line([(x - s, y + s * .5), (x + s, y + s * .5)], dark, s * .13)
    for k, g in enumerate(gems): a.oval(x + (k - 1) * s * .58, y + s * .24, s * .12, s * .12, g)
    for px, py in ((-1.12, -.5), (0, -.88), (1.12, -.5)): a.oval(x + px * s, y + py * s, s * .15, s * .15, c)


for name in COPIED: copy(name)
for name, (low, high, rough, metal) in NEW.items(): Art(name, low, high).done(rough, metal)
copy('eyevio'); surface.paste((255, 82, 0), (PX['eyevio'][0], PX['eyevio'][1], PX['eyevio'][0] + 224, PX['eyevio'][1] + 224))      # soft enough not to mirror a lamp in the pupil

# Glare's iris, out to its dark edge. The white around it is the eyeball itself
a = Art('amber', '3a1a04'); c = 160
for k in range(60): t = 1 - k / 60; a.oval(c, c, 146 * t, 146 * t, mix('d9780a', 'ffd84a', (k / 60) ** .8))
for k in range(120):
    t = tau * k / 120 + random.uniform(-.02, .02); p, q = 146 * random.uniform(.50, .64), 146 * random.uniform(.80, .97)
    a.line([(c + p * cos(t), c + p * sin(t)), (c + q * cos(t), c + q * sin(t))], mix('ffc02a', ('b85c04', 'fff0a0')[k % 2], .55), 2)
a.ring(c, c, 100, 'c8700a', 3); a.oval(c, c, 74, 76, '0a0a18'); a.oval(c - 42, c - 48, 30, 30, 'ffffff'); a.oval(c + 38, c + 44, 13, 13, 'f2fbff'); a.done(.32, 0, .4)

# the striped body: two light and two dark stripes side by side, the model winds them around
a = Art('spiral', '0f2440', '1c3a5c')
for k in (0, 1): a.shape([(k * 64, 0), (k * 64 + 32, 0), (k * 64 + 32, 128), (k * 64, 128)], 'f7eccd')
a.done(.45)

a = Art('ermine', 'e6e2da', 'ffffff')
for j in range(4):
    for i in range(5): x, y = i * 32 + (16 if j % 2 else 0), 18 + j * 32; a.shape([(x, y - 9), (x + 5, y + 5), (x + 2, y + 9), (x - 2, y + 9), (x - 5, y + 5)], '131e30')
a.done(.85)

# bibs: her mother counts the days since her last blink
a = Art('bibglare', '0f2440', '17375a'); a.text(128, 46, 25, 'DAYS SINCE', 'ffd23c'); a.text(128, 76, 25, 'LAST NAP', 'fff4d8')
a.d.rounded_rectangle([v * K for v in (52, 98, 204, 214)], 16 * K, rgb('fff4d8')); a.d.line([v * K for v in (52, 156, 204, 156)], rgb('d8c79c'), 2 * K); a.text(90, 154, 82, '0', '0f2440'); a.text(166, 154, 82, '9', 'e23a2c'); a.d.line([v * K for v in (128, 98, 128, 214)], rgb('0f2440'), 5 * K); a.done(.6)
a = Art('bibgurgle', 'fff2d6', 'fffaf0'); crown(a, 128, 66, 34); a.text(128, 126, 50, 'I DID', '4a2cb8', 4); a.text(128, 178, 50, 'IT!', 'e23a4c', -3)
for x, y, s in ((52, 150, 5), (206, 172, 6), (66, 186, 4), (196, 74, 5), (58, 74, 5)): a.shape([(x, y - 2 * s), (x + .6 * s, y - .6 * s), (x + 2 * s, y), (x + .6 * s, y + .6 * s), (x, y + 2 * s), (x - .6 * s, y + .6 * s), (x - 2 * s, y), (x - .6 * s, y - .6 * s)], 'ffb01c')
a.done(.6)
a = Art('crest', '3a1f9a', '5a3cd0'); a.d.rounded_rectangle([v * K for v in (9, 9, 247, 151)], 14 * K, outline=rgb('ffc63a'), width=5 * K); a.oval(128, 80, 74, 54, 'fff4d8'); a.d.ellipse([v * K for v in (54, 26, 202, 134)], outline=rgb('ffc63a'), width=5 * K); crown(a, 128, 80, 34); a.done(.25)

a = Art('paper', 'eceae4', 'ffffff')
for y in (4, 88, 172): a.d.line([v * K for v in (0, y, 96, y)], rgb('c4c0b8'), K); [a.oval(6 + 12 * i, y, 1.6, 1.6, '9a968e') for i in range(8)]
for y in (46, 130, 214): crown(a, 48, y, 17, 'a98be8', '8a68d8', ('fffdf6',) * 3)
a.done(.85, 0, .6)

# the light bulb: a filament bent into a heart
a = Art('filament', 'ff9000', 'ff9000')
for k in range(40): t = 1 - k / 40; a.oval(96, 96, 92 * t, 92 * t, mix('ff9000', 'ffd91e', (k / 40) ** .8))
heart = [(96 + 38 * sin(t) ** 3, 88 - 38 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in (tau * i / 60 for i in range(61))]; a.line(heart, 'c8260c', 13); a.done(.12, 0, .3)

os.makedirs(HERE + '/maps', exist_ok=True); colour.save(HERE + '/maps/Babies_Paint.png'); surface.save(HERE + '/maps/Babies_ORM.png')
