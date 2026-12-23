"""Paints the colour map (4096) and the roughness/metal map (2048): python paint.py

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import sin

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
    navy='1e3359', cream='fff0cf', red='ee3a30', white='fffaf0', teal='18a5a4', steel='acc4cd', gold='eb9f28', orange='f98a24', rub='14202e', wood='b46236', dark='0c1420', mint='53d8c6',
    snow='f2faff', frost='bfeefd', ice='5fd0fb', beak='ff9a1c', tongue='f0607e', cobalt='0a74bd', fleece='fffdf6', amber='ffc33a', bluelamp='08a2ee', glint='ffffff', mitten='ffc021',
    waffle='e8a650', toast='c87b30', berry='ff7fae', vanilla='fff1d2', choco='6b3a22', card='c99a63', pink='f0468c', lemon='ffd84a', real='c99a63', prices='1e3359', lost='1e3359', sold='fffaf0',
    plate='f0468c', hat='fffaf0', sample='fffaf0', cardboard='b98850', lick='ffb3cf', cold='0a74bd')
ROUGH = dict(navy=110, cream=120, red=95, white=95, teal=105, steel=90, gold=80, orange=105, rub=180, wood=175, dark=170, mint=100, snow=165, frost=90, ice=45, beak=105, tongue=60, cobalt=80,
             fleece=235, amber=70, bluelamp=60, glint=40, mitten=215, waffle=170, toast=175, berry=92, vanilla=92, choco=80, card=205, pink=100, lemon=95, real=205, prices=120, lost=120, sold=140,
             plate=110, hat=190, sample=120, cardboard=210, lick=50, cold=100)
METAL = dict(steel=195, gold=165)
CLEAN = {'amber', 'bluelamp', 'glint', 'ice', 'frost', 'snow', 'tongue', 'fleece', 'beak', 'mitten', 'berry', 'vanilla', 'lick', 'waffle', 'toast', 'choco', 'lemon', 'hat'}
SIGNS = {'real', 'prices', 'lost', 'sold', 'plate', 'sample', 'cold'}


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


def cone(t, x, y, h, c):
    """A small ice cream, for the price list."""
    w = h * .26
    t.shape([(x - w, y - h * .45), (x + w, y - h * .45), (x, y)], 'waffle')
    for k, q in ((1.12, .48), (.86, .66), (.52, .82)): t.oval(x, y - h * q, w * k, c, h * .13)


def corrugated(t):
    for y in range(0, 1010, 26): t.line([(0, y), (1000, y)], 'c08f58', 7)


def scrawl(t, x, y, words, width, height, c, seed):
    """Painted by somebody who was in a hurry: every letter sits a bit differently."""
    r = random.Random(seed)
    step = width / len(words)
    for k, q in enumerate(words):
        if q != ' ': t.text(x - width / 2 + step * (k + .5), y + r.uniform(-.06, .06) * height, q, step * (.90 if q not in 'IL' else .62), height * r.uniform(.92, 1.06), c)


def art(t):
    name, q = t.name, t.random.uniform
    if name == 'wood':
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name in ('ice', 'frost'):
        for _ in range(46):
            x, y = q(0, 1000), q(0, 1000)
            t.shape([(x, y), (x + q(5, 60), y + q(-90, 120)), (x + q(20, 90), y + q(20, 110))], t.random.choice(['8fe4ff', 'dff7ff', '46bdf3'] if name == 'ice' else ['e6faff', 'a6e4fb', 'd2f4ff']))
    if name == 'tongue':
        for _ in range(420):
            x, y = q(0, 1000), q(0, 1000)
            t.oval(x, y, q(6, 12), t.random.choice(['f8839b', 'e04c6c', 'f56f8a']))
    if name in ('berry', 'vanilla'):                                    # soft ribs from the star nozzle, and in the pink one some real fruit
        for k in range(9): t.line([(0, 60 + 110 * k), (1000, 60 + 110 * k)], 'ff87b4' if name == 'berry' else 'fff4da', 40)
        for k in range(9): t.line([(0, 112 + 110 * k), (1000, 112 + 110 * k)], 'fb77a8' if name == 'berry' else 'fdebc8', 14)
        if name == 'berry':
            for _ in range(46): t.oval(q(0, 1000), q(0, 1000), q(5, 13), t.random.choice(['e2447c', 'd93670']))
    if name in ('waffle', 'toast'):
        for _ in range(240):
            x, y = q(0, 1000), q(0, 1000)
            t.oval(x, y, q(4, 16), t.random.choice(['dc9440', 'f0b565', 'd68b38'] if name == 'waffle' else ['b96c26', 'd38a3e', 'aa6020']))
    if name == 'card': corrugated(t)
    if name == 'real':
        corrugated(t)
        scrawl(t, 500, 200, 'TOTALLY', 860, 230, 'navy', 3); scrawl(t, 500, 495, 'REAL', 640, 260, 'red', 4); scrawl(t, 500, 800, 'ICE CREAM', 920, 230, 'navy', 5)
    if name == 'prices':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 105, 'FREE SAMPLES', 840, 110, 'berry')
        for k, (words, w, price, c) in enumerate((('ONE LICK', 400, 'FREE', 'white'), ('TWO LICKS', 440, 'FREE', 'white'), ('LETTING GO', 480, '$99', 'amber'))):
            y = 290 + 140 * k
            t.text(70 + w / 2, y, words, w, 88, c)
            for x in range(int(w) + 100, 700, 34): t.oval(x, y + 32, 6, c)
            t.text(825, y, price, 210, 96, c)
        t.line([(70, 660), (930, 660)], 'gold', 8)
        for x, h, c in ((150, 200, 'berry'), (300, 230, 'vanilla'), (460, 200, 'mint')): cone(t, x, 945, h, c)
        t.text(745, 760, 'STAFF PICK:', 330, 52, 'cream'); t.text(745, 860, 'DO NOT', 330, 84, 'cream')
    if name == 'lost':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 170, 'LOST TONGUES', 850, 150, 'cream'); t.text(500, 330, 'ARE KEPT FOR', 640, 82, 'cream'); t.text(500, 530, '30 DAYS', 800, 230, 'berry')
        t.text(500, 760, 'PLEATHE ATHK', 760, 110, 'amber'); t.text(500, 890, 'THE PENGUIN', 700, 100, 'amber')
    if name == 'sold':
        t.frame((0, 0, 'rub'), (14, 30, 'white'))
        t.text(500, 230, 'SOLD', 800, 270, 'red'); t.text(500, 540, 'OUT', 700, 270, 'red')
        t.line([(90, 715), (910, 715)], 'navy', 10)
        t.text(500, 800, 'AND KNOCKED', 720, 90, 'navy'); t.text(500, 905, 'OUT', 260, 80, 'navy')
    if name == 'plate':
        t.frame((0, 0, 'navy'), (22, 60, 'plate'))
        t.text(500, 390, '05', 640, 440, 'white'); t.text(500, 780, 'BIG PHONY', 780, 130, 'white')
    if name == 'hat':
        t.box(0, 640, 1000, 800, 'red'); t.box(0, 850, 1000, 900, 'navy')
    if name == 'sample':
        t.frame((0, 0, 'red'), (40, 40, 'white'))
        t.text(500, 430, 'FREE*', 820, 380, 'red'); t.text(500, 790, '*NOT REALLY', 740, 105, 'navy')
    if name == 'cardboard':
        for y in range(0, 1010, 40): t.line([(0, y), (1000, y)], 'a87642', 12)
    if name == 'cold':
        t.frame((0, 0, 'white'), (40, 40, 'cold'))
        t.text(500, 330, 'EXTRA', 760, 230, 'white'); t.text(500, 680, 'COLD', 760, 330, 'frost')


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
        if name in ('fleece', 'snow'): a = a * (1 + (.035 if name == 'fleece' else .02) * np.clip(noise(150, 150), -1.5, 1.5))[:, :, None]
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.3 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.5) * 4, 0, 1) * (.3 if sign else .65)
        if name not in ('rub', 'dark'):
            a += (np.array((178, 128, 84) if name in ('cream', 'white', 'vanilla') else (150, 86, 48)) - a) * chips[:, :, None]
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
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/Free_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Free_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
