"""Paints the colour map (4096) and the roughness/metal map (2048): python paint.py

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached. Cloth gets a weave and folds instead of chips.
"""
import os
import random
from math import cos, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
FONT = os.path.join(HOME, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
S = 4096 // GRID                       # one tile
B = S * 2                              # drawn twice as large
K = B / 1000                           # drawings use 0 to 1000

COLOUR = dict(
    navy='1e3359', cream='fff0cf', red='ee3a30', white='fffaf0', teal='18a5a4', gold='eb9f28', rub='14202e', wood='b46236', dark='0c1420',
    skin='ffc51f', blush='ff9a3c', plaid='f2542c', steel='acc4cd', plain='f2542c', tealcloth='14a7a2', creamcloth='fff3d8', tie='1f63c4', shirt='fffaf0',
    mouth='7c1426', tooth='fffdf4', tongue='ff7d8c', hairorange='ff8a1e', hairred='f0382f', hairpink='ff5c97',
    cardboard='c89a62', ply='d9ab6c', glint='ffffff', amber='ffc33a', name='fffaf0', real='c89a62', must='ffcb2e', sea='c89a62', made='1e3359', car='18a5a4', carright='18a5a4', price='ffcb2e')
CLOTH = {'skin', 'blush', 'plaid', 'plain', 'tealcloth', 'creamcloth', 'tie', 'shirt', 'hairorange', 'hairred', 'hairpink'}
ROUGH = dict(navy=110, steel=90, cream=120, red=95, white=95, teal=105, gold=80, rub=70, wood=175, dark=190, mouth=150, tooth=70, tongue=95, cardboard=220, real=220, sea=220, ply=200, amber=70, glint=40,
             name=110, must=120, made=120, car=140, carright=140, price=110, **{n: 118 for n in CLOTH})
METAL = dict(gold=165, steel=195)
CLEAN = CLOTH | {'amber', 'glint', 'mouth', 'tooth', 'tongue', 'rub'}
SIGNS = {'name', 'real', 'must', 'sea', 'made', 'car', 'carright', 'price', 'cardboard', 'ply'}


def colour(c):
    return '#' + COLOUR.get(c, c)


class Tile:
    """A small drawing board with 0 to 1000 on both sides."""

    def __init__(self, name, seed):
        self.name = name
        self.image = Image.new('RGB', (B, B), colour(name))
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c):
        f = ImageFont.truetype(FONT, 300)
        l, t, r, b = f.getbbox(words)
        mask = Image.new('L', (r - l, b - t))
        ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
        w, h = int(width * K), int(height * K)
        self.image.paste(colour(c), (int(x * K - w / 2), int(y * K - h / 2), int(x * K - w / 2) + w, int(y * K - h / 2) + h), mask.resize((w, h), Image.LANCZOS))

    def box(self, x0, y0, x1, y1, c, r=0):
        self.draw.rounded_rectangle([q * K for q in (x0, y0, x1, y1)], r * K, fill=colour(c))

    def oval(self, x, y, r, c, ry=None):
        ry = ry or r
        self.draw.ellipse([q * K for q in (x - r, y - ry, x + r, y + ry)], colour(c))

    def shape(self, points, c):
        self.draw.polygon([(x * K, y * K) for x, y in points], colour(c))

    def line(self, points, c, w):
        self.draw.line([(x * K, y * K) for x, y in points], colour(c), max(1, int(w * K)), joint='curve')

    def frame(self, *rings):
        for inset, r, c in rings: self.box(inset, inset, 1000 - inset, 1000 - inset, c, r)


def wheel(t, x, y, r):
    t.oval(x, y, r, 'rub'); t.oval(x, y, r * .62, 'gold'); t.oval(x, y, r * .40, 'cream'); t.oval(x, y, r * .15, 'navy')


def the_car(t, left):
    """Half of a car, painted by somebody who has seen one once. The whole picture is 2000 wide."""
    o = 0 if left else -1000
    box = lambda x0, y0, x1, y1, c, r=0: t.box(x0 + o, y0, x1 + o, y1, c, r)
    shape = lambda p, c: t.shape([(x + o, y) for x, y in p], c)
    line = lambda p, c, w: t.line([(x + o, y) for x, y in p], c, w)
    oval = lambda x, y, r, c, ry=None: t.oval(x + o, y, r, c, ry)
    shape([(0, 480), (420, 405), (1580, 405), (2000, 470), (2000, 1000), (0, 1000)], 'teal')
    shape([(640, 420), (740, 105), (1390, 105), (1545, 420)], 'navy')
    shape([(690, 415), (775, 145), (1030, 145), (1030, 415)], 'bfeefd'); shape([(1075, 415), (1075, 145), (1370, 145), (1485, 415)], 'bfeefd')
    for a in (770, 1200): shape([(a, 400), (a + 90, 160), (a + 150, 160), (a + 60, 400)], 'white')
    line([(40, 640), (1960, 640)], 'cream', 44); line([(40, 700), (1960, 700)], 'red', 26)
    line([(1052, 430), (1052, 800)], 'navy', 12); line([(655, 430), (655, 760)], 'navy', 12)
    box(930, 500, 1010, 528, 'gold', 12)
    oval(1905, 545, 62, 'gold'); oval(1905, 545, 44, 'fff6b8')                         # one light works
    line([(1850, 455), (1960, 480)], 'navy', 20)
    line([(1790, 760), (1870, 790), (1960, 770)], 'navy', 16)                           # it smiles, too
    oval(70, 545, 40, 'red')
    box(0, 800, 2000, 850, 'cream', 0)
    for x in (465, 1575): oval(x, 860, 178, 'navy'); wheel(t, x + o, 850, 150)
    for x, y, w in ((300, 560, -8), (1330, 570, 6)):                                    # tape, where it broke
        shape([(x - 90, y - 26 + w), (x + 90, y - 26 - w), (x + 90, y + 26 - w), (x - 90, y + 26 + w)], 'e8e2d0')


def art(t):
    name, q = t.name, t.random.uniform
    if name in ('wood', 'ply'):
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e'] if name == 'wood' else ['cf9d5c', 'e3b97e', 'c79250']), t.random.randint(2, 8))
    if name in ('cardboard', 'real', 'sea'):
        for x in range(0, 1000, 26): t.line([(x, 0), (x, 1000)], 'c29259', 7)
    if name == 'plaid':                                                 # the loudest jacket money can rent
        for x in (0, 500):
            t.box(x + 150, 0, x + 350, 1000, 'd63324')
        for y in (0, 500):
            for x0, x1 in ((0, 150), (350, 650), (850, 1000)): t.box(x0, y + 150, x1, y + 350, 'd63324')
            for x in (0, 500): t.box(x + 150, y + 150, x + 350, y + 350, '9c1f2c')
        for x in (0, 500):
            t.box(x + 50, 0, x + 74, 1000, 'ffd04a'); t.box(x + 426, 0, x + 450, 1000, 'ffd04a')
            t.box(0, x + 50, 1000, x + 74, 'ffd04a'); t.box(0, x + 426, 1000, x + 450, 'ffd04a')
            t.box(x + 243, 0, x + 257, 1000, 'fff0cf'); t.box(0, x + 243, 1000, x + 257, 'fff0cf')
    if name == 'tie':
        for y in range(-1, 9):
            for x in range(-1, 6): t.oval(x * 200 + (100 if y % 2 else 0) + 50, y * 125 + 60, 46, 'ffd04a', 29)
    if name == 'name':
        t.box(0, 0, 1000, 330, 'red')
        t.text(500, 172, "HI! I'M", 640, 190, 'white'); t.text(500, 660, 'WALTER', 860, 440, 'navy')
    if name == 'must':
        t.frame((0, 0, 'navy'), (22, 40, 'must'))
        t.text(500, 170, 'EVERYTHING', 860, 180, 'red'); t.text(500, 400, 'MUST', 700, 230, 'navy'); t.text(500, 660, 'GO!', 560, 240, 'navy')
    if name == 'sea':
        t.text(500, 500, 'INTO THE SEA', 900, 620, 'navy')
    if name == 'real':
        t.text(500, 290, 'TOTALLY REAL', 900, 330, 'navy'); t.text(500, 700, 'CARS', 640, 400, 'red')
    if name == 'made':
        t.frame((0, 0, 'gold'), (22, 40, 'navy'))
        t.text(500, 235, 'MADE', 700, 230, 'cream'); t.text(500, 500, 'YOU', 560, 230, 'cream'); t.text(500, 765, 'LOOK!', 760, 240, 'ffcb2e')
    if name == 'price':
        t.text(500, 400, '$1', 640, 560, 'navy'); t.text(500, 830, 'OR LESS', 800, 180, 'red')
    if name in ('car', 'carright'): the_car(t, name == 'car')


def finish(t, seed):
    """Brush marks, chips, sun and salt. Returns colour and roughness/metal."""
    name = t.name
    rnd = np.random.RandomState(seed)

    def noise(w, h):
        return np.array(Image.fromarray(rnd.normal(size=(h, w)).astype('f')).resize((S, S), Image.BICUBIC))
    a = np.asarray(t.image.resize((S, S), Image.LANCZOS)).astype('f')
    y = np.linspace(0, 1, S)[:, None] * np.ones((1, S))
    broad, mid, small, fine, streak = noise(8, 8), noise(60, 60), noise(400, 400), noise(S, S), noise(225, 8)
    edge = np.exp(-np.minimum(y, 1 - y) * 24)
    rough = ROUGH.get(name, 120) + 8 * mid + 6 * broad
    if name in CLEAN:
        a = a * (1 + .014 * broad + .008 * mid + .006 * fine)[:, :, None]
        if name in CLOTH:                                               # thin nylon: a fine weave and soft folds, mostly along the tube
            x = np.linspace(0, 1, S)[None, :] * np.ones((S, 1))
            weave = np.sin(x * tau * S / 5) * np.sin(y * tau * S / 5)
            folds = np.clip(noise(26, 3), -1.6, 1.6) * .6 + np.clip(noise(12, 9), -1.6, 1.6) * .5
            a = a * (1 + .012 * weave + .040 * folds)[:, :, None]
            rough = rough + 10 * folds
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.3 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.5) * 4, 0, 1) * (.3 if sign else .65)
        if name not in ('rub', 'dark'):
            a += (np.array((178, 128, 84) if name in ('cream', 'white') else (150, 86, 48)) - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)): sheet.paste(tile, (i % GRID * S, i // GRID * S))
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/Walter_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Walter_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
