"""Paints the colour map (4096), the roughness/metal map (2048) and the slush (1024, repeats in both directions): python paint.py

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, hypot, pi, sin, tau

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
    snow='f2faff', frost='bfeefd', ice='5fd0fb', beak='ff9a1c', tongue='0a6fd0', cobalt='0a74bd', fleece='fffdf6', hazard='f2b90f', cup='fff4dc', amber='ffc33a', bluelamp='08a2ee', glint='ffffff',
    letgo='fffaf0', menu='1e3359', order='fffaf0', flavor='0584cf', gauge='fffaf0', back='1e3359', mitten='ffc021')
ROUGH = dict(navy=110, cream=120, red=95, white=95, teal=105, steel=90, gold=80, orange=105, rub=180, wood=175, dark=170, mint=100, snow=165, frost=90, ice=45, beak=105, tongue=55, cobalt=80,
             fleece=235, cup=105, hazard=130, amber=70, bluelamp=60, glint=40, letgo=110, menu=120, order=140, flavor=100, gauge=70, back=120, mitten=215)
METAL = dict(steel=195, gold=165)
CLEAN = {'amber', 'bluelamp', 'glint', 'ice', 'frost', 'snow', 'tongue', 'fleece', 'cup', 'beak', 'gauge', 'mitten'}
SIGNS = {'letgo', 'menu', 'order', 'flavor', 'back', 'hazard'}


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


def cup_with_straw(t, x, y, h, c='ee3a30'):
    """A small slushie, for the menu."""
    w = h * .30
    t.line([(x + w * .1, y - h * .55), (x + w * .5, y - h * .98), (x + w * 1.1, y - h * 1.0)], c, max(9, h * .06))
    t.oval(x, y - h * .62, w * .92, 'bluelamp', h * .24)
    t.shape([(x - w, y - h * .60), (x + w, y - h * .60), (x + w * .72, y), (x - w * .72, y)], 'white')
    t.shape([(x - w * .92, y - h * .40), (x + w * .92, y - h * .40), (x + w * .83, y - h * .2), (x - w * .83, y - h * .2)], c)


def art(t):
    name, q = t.name, t.random.uniform
    if name == 'wood':
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name == 'hazard':
        for x in range(-1000, 1400, 250): t.shape([(x, 1000), (x + 1000, 0), (x + 1125, 0), (x + 125, 1000)], 'rub')
    if name in ('ice', 'frost'):
        for _ in range(46):
            x, y = q(0, 1000), q(0, 1000)
            t.shape([(x, y), (x + q(5, 60), y + q(-90, 120)), (x + q(20, 90), y + q(20, 110))], t.random.choice(['8fe4ff', 'dff7ff', '46bdf3'] if name == 'ice' else ['e6faff', 'a6e4fb', 'd2f4ff']))
    if name == 'tongue':                                             # everybody who has a blue one gets a blue tongue
        for _ in range(500):
            x, y = q(0, 1000), q(0, 1000)
            t.oval(x, y, q(5, 11), t.random.choice(['2b92ea', '0558b0', '3aa2f2']))
    if name == 'letgo':
        t.frame((0, 0, 'rub'), (16, 60, 'red'), (62, 40, 'white'))
        t.text(500, 235, 'DO NOT', 700, 210, 'red'); t.text(500, 500, 'LET GO', 700, 210, 'red')
        t.shape([(190, 690), (590, 690), (590, 610), (830, 755), (590, 900), (590, 820), (190, 820)], 'navy')
    if name == 'menu':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 92, "TODAY'S FLAVORS", 860, 82, 'cream')
        for k, (words, w) in enumerate((('BLUE', 330), ('BLUE', 330), ('ALSO BLUE', 560))):
            y = 225 + 122 * k
            t.oval(120, y, 44, 'bluelamp'); t.oval(105, y - 14, 12, 'white')
            t.text(200 + w / 2, y, words, w, 88, 'white')
        t.shape([(780, 180), (850, 250), (960, 110), (985, 135), (852, 305), (755, 205)], 'amber')
        t.line([(70, 560), (930, 560)], 'gold', 8)
        t.text(500, 618, 'SIZES', 300, 66, 'cream')
        for x, h, words, w in ((130, 110, 'S', 50), (290, 150, 'M', 66), (480, 195, 'L', 50), (770, 262, 'THE ROAD', 330)):
            cup_with_straw(t, x, 915, h, 'amber' if words == 'THE ROAD' else 'red'); t.text(x, 951, words, w, 50, 'amber' if words == 'THE ROAD' else 'cream')
    if name == 'order':                                                 # every slushie machine has this sign
        t.frame((0, 0, 'rub'), (14, 30, 'white'))
        t.text(500, 210, 'OUT OF', 800, 230, 'red'); t.text(500, 500, 'ORDER', 830, 260, 'red')
        t.line([(90, 672), (910, 672)], 'navy', 10)
        t.text(500, 760, 'STAFF HAS', 600, 90, 'navy'); t.text(500, 882, 'BRAIN FREEZE', 800, 100, 'navy')
    if name == 'flavor':
        for y in (70, 930): t.line([(0, y), (1000, y)], 'cream', 36)
        t.text(500, 500, 'FLAVOR: BLUE', 860, 440, 'white')
    if name == 'gauge':
        t.oval(500, 500, 500, 'rub'); t.oval(500, 500, 455, 'white')
        for k in range(28):
            a = pi * .78 + pi * 1.44 * k / 27
            t.line([(500 + 330 * cos(a), 500 + 330 * sin(a)), (500 + 415 * cos(a), 500 + 415 * sin(a))], 'cobalt' if k > 17 else 'red' if k < 5 else 'navy', 22)
        t.text(500, 760, 'BRRR', 330, 110, 'cobalt')
    if name == 'back':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 300, 'NO', 380, 250, 'cream'); t.text(500, 600, 'REFUNDS', 820, 230, 'amber'); t.text(500, 830, 'IT WAS BLUE. AS PROMISED.', 860, 80, 'cream')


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
            a += (np.array((178, 128, 84) if name in ('cream', 'white', 'hazard') else (150, 86, 48)) - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


def slush(n=1024):
    """Half frozen and very blue: swirls from the paddle, crushed ice and a few bubbles. No edges, so the game can move it."""
    y, x = np.indices((n, n)) / n
    r = np.random.RandomState(12)
    h = np.zeros((n, n))
    for _ in range(46):                                             # wobble, made of waves that fit the picture
        fx, fy = r.randint(-4, 5), r.randint(-4, 5)
        h += np.sin(tau * (fx * x + fy * y + r.rand())) / (1 + hypot(fx, fy))
    h /= h.std()
    band = .5 + .5 * np.sin(tau * (2 * x + 1 * y) + h * 1.15)         # broad lighter ribbons
    thin = np.exp(-(np.sin(tau * (2 * x + 1 * y) / 1 + h * 1.15 + 1.1) / .13) ** 2)
    stops = np.array(((0, 92, 176), (0, 140, 214), (18, 184, 238), (118, 228, 252)), 'f')
    t = np.clip(band * 2.7 + .12 * h, 0, 2.999)
    i = t.astype(int)
    a = stops[i] + (stops[i + 1] - stops[i]) * (t - i)[:, :, None]
    a += (np.array((176, 234, 255), 'f') - a) * (thin * .42 * (band > .5))[:, :, None]
    points = r.rand(2100, 2)                                         # crushed ice: cells with a random shade
    near = np.full((n, n), 9., 'f'); second = near.copy(); who = np.zeros((n, n), int)
    for k, (px, py) in enumerate(points):
        w = 40
        cx, cy = int(px * n), int(py * n)
        ys, xs = np.arange(cy - w, cy + w + 1), np.arange(cx - w, cx + w + 1)
        d = np.hypot((xs - px * n)[None, :], (ys - py * n)[:, None]) / n
        at = np.ix_(ys % n, xs % n)
        old, old2 = near[at], second[at]
        second[at] = np.where(d < old, old, np.minimum(old2, d))
        near[at] = np.minimum(old, d)
        w_ = who[at]; w_[d < old] = k; who[at] = w_
    shade = r.normal(size=len(points))[who]
    a *= (1 + .055 * shade)[:, :, None]
    a += (np.array((214, 246, 255), 'f') - a) * (np.clip(shade - 1.55, 0, 1) * .85)[:, :, None]
    a += 26 * np.exp(-((second - near) * n / 1.5) ** 2)[:, :, None] * (.4 + .6 * band)[:, :, None]
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(HERE + '/maps/Slushie_Slush.png')


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)): sheet.paste(tile, (i % GRID * S, i // GRID * S))
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/Slushie_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Slushie_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
    slush()
