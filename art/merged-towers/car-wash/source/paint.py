"""Paints the colour map (4096) and the roughness/metal map (2048) of the new parts: python paint.py

Needs Pillow and NumPy. The recipe is the one of Whistler and the Speed Trap: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, pi, sin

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
    pink='f0588f', aqua='2fb9c4', yellow='f6c21c', cream='f6e9c8', navy='22384c', teal='12938f', orange='f07f1e', red='d8342a', gold='e2a42a', steel='a3b5b8',
    white='fdf8ee', dark='0f1720', rub='17222d', wood='a86238', foam='fbfcff', shade='d3e8f4', sponge='f7cf3d', scour='2f9a5a', glove='f2649a', cuff='fbd0df', cap='f27aa6',
    towel='58c7c9', porcelain='fbf7ec', hair='9a4a26', eyelid='ee9a2c', cloth_pink='f24f8c', cloth_aqua='25b7c8', cloth_white='fff6ea', cloth_yellow='f9c51e',
    bulb='fff0bd', go='38e070', wait='ff4030', lens='1c5f78', tile='bfe6e6', hazard='f6c21c', menu='17324a', wax='7a3a1c', thanks='f0588f', wet='f6c21c', scrub='22384c',
    shampoo='2fb9c4', lane='2c4256', free='f6c21c', check='fdf8ee', soap='f9a8c4', brass='d1913e', chrome='cfdadd')
ROUGH = dict(pink=120, aqua=120, yellow=120, cream=140, navy=150, teal=125, orange=125, red=130, gold=80, steel=95, white=110, dark=170, rub=185, wood=175,
             foam=215, shade=215, sponge=225, scour=235, glove=80, cuff=90, cap=70, towel=235, porcelain=45, hair=42, eyelid=125, cloth_pink=215, cloth_aqua=215,
             cloth_white=215, cloth_yellow=215, bulb=90, go=70, wait=70, lens=25, tile=60, menu=130, wax=95, free=95, soap=55, brass=80, chrome=50, lane=170, shampoo=70)
METAL = dict(gold=175, steel=190, brass=180, chrome=225)
CLEAN = {'foam', 'shade', 'porcelain', 'bulb', 'go', 'wait', 'lens', 'glove', 'cuff', 'cap', 'chrome', 'soap'}
CLOTH = {'towel'} | {n for n in NAMES if n.startswith('cloth')}
SIGNS = {'menu', 'wax', 'thanks', 'wet', 'scrub', 'shampoo', 'free', 'check', 'hazard'}


def colour(c):
    return '#' + COLOUR.get(c, c)


class Tile:
    """A small drawing board with 0 to 1000 on both sides."""

    def __init__(self, name, seed):
        self.name = name
        self.image = Image.new('RGB', (B, B), colour(name))
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c, turn=0):
        f = ImageFont.truetype(FONT, 300)
        l, t, r, b = f.getbbox(words)
        mask = Image.new('L', (r - l, b - t))
        ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
        mask = mask.resize((int(width * K), int(height * K)), Image.LANCZOS)
        if turn: mask = mask.rotate(turn, Image.BICUBIC, expand=True)
        w, h = mask.size
        self.image.paste(colour(c), (int(x * K - w / 2), int(y * K - h / 2), int(x * K - w / 2) + w, int(y * K - h / 2) + h), mask)

    def box(self, x0, y0, x1, y1, c, r=0):
        self.draw.rounded_rectangle([q * K for q in (x0, y0, x1, y1)], r * K, fill=colour(c))

    def oval(self, x, y, r, c, ry=None):
        ry = ry or r
        self.draw.ellipse([q * K for q in (x - r, y - ry, x + r, y + ry)], colour(c))

    def shape(self, points, c):
        self.draw.polygon([(x * K, y * K) for x, y in points], colour(c))

    def line(self, points, c, w):
        self.draw.line([(x * K, y * K) for x, y in points], colour(c), max(1, int(w * K)), joint='curve')
        for x, y in (points[0], points[-1]): self.oval(x, y, w / 2, c)

    def frame(self, *rings):
        for inset, r, c in rings:
            self.box(inset, inset, 1000 - inset, 1000 - inset, c, r)


def star(x, y, r, q, n=5, turn=0):
    return [(x + (r if i % 2 == 0 else q) * sin(pi * i / n + turn), y - (r if i % 2 == 0 else q) * cos(pi * i / n + turn)) for i in range(2 * n)]


def bubbles(t, spots, c='bfe9ee', shine='ffffff'):
    for x, y, r in spots:
        t.oval(x, y, r, c)
        t.oval(x - r * .32, y - r * .36, r * .24, shine)


def art(t):
    name, q = t.name, t.random.uniform
    if name == 'wood':
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name == 'hair':                                                       # combed, oiled and proud of it
        for _ in range(120):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 8 * sin(y / 150 + p), y) for y in range(0, 1010, 10)], t.random.choice(['7e3819', '8d4120', 'b05a30', 'c26c3c', 'a24e28']), t.random.randint(4, 14))
    if name == 'cap':                                                        # white dots, the same in every row
        for j in range(-1, 6):
            for i in range(-1, 6): t.oval(100 + 200 * i + (100 if j % 2 else 0), 110 + 195 * j, 47, 'fff6f2')
    if name == 'towel':
        for y in (150, 400, 650, 900): t.box(0, y - 62, 1000, y + 62, 'fdf6e6')
    if name == 'sponge':
        for _ in range(170):
            x, y, r = q(0, 1000), q(0, 1000), q(6, 30)
            t.oval(x, y, r, 'd9a51c', r * q(.6, 1)); t.oval(x + r * .12, y + r * .22, r * .72, 'c48f12', r * .55)
    if name == 'scour':
        for _ in range(1500):
            x, y, a = q(0, 1000), q(0, 1000), q(0, pi)
            t.line([(x, y), (x + 26 * cos(a), y + 26 * sin(a))], t.random.choice(['24854b', '3fae69', '1f7341']), 4)
    if name == 'hazard':
        for x in range(-1000, 1400, 250): t.shape([(x, 1000), (x + 1000, 0), (x + 1125, 0), (x + 125, 1000)], 'rub')
    if name == 'check':
        for a in range(8):
            for b in range(2):
                if (a + b) % 2: t.box(a * 125, b * 500, a * 125 + 125, b * 500 + 500, 'aqua')
    if name == 'tile':                                                       # bathroom tiles
        for a in range(4):
            for b in range(4): t.box(a * 250 + 9, b * 250 + 9, a * 250 + 241, b * 250 + 241, 'aqua' if (a + b) % 2 else 'fdf8ee', 16)
    if name == 'lens':
        t.oval(330, 300, 130, 'bff2f6', 90); t.oval(620, 660, 60, '7fd0dc', 40)
    if name == 'menu':
        t.frame((0, 0, 'cream'), (22, 30, 'menu'))
        t.box(22, 22, 978, 205, 'pink', 26); t.box(22, 120, 978, 205, 'pink')
        t.text(500, 113, 'SURFER WASH', 860, 118, 'cream')
        for y, what, w, how, v in ((300, 'QUICK RINSE', 500, '1 SURFER', 300), (430, 'DELUXE', 310, '10 SURFERS', 340), (560, 'THE WORKS', 440, 'A WHOLE ROAD', 400)):
            t.text(62 + w / 2, y, what, w, 74, 'yellow'); t.text(945 - v / 2, y + 6, how, v, 52, 'cream')
            t.line([(65, y + 62), (940, y + 62)], '35536d', 5)
        t.shape(star(500, 795, 192, 164, 18), 'red')
        t.text(500, 725, 'INCLUDES', 225, 42, 'cream'); t.text(500, 795, 'FREE', 265, 82, 'yellow'); t.text(500, 872, 'WAX', 190, 60, 'cream')
        t.text(150, 800, 'KIDS', 180, 56, 'aqua'); t.text(150, 868, 'WASHED TOO', 210, 36, 'cream')
        t.text(850, 800, 'NO', 110, 56, 'aqua'); t.text(850, 868, 'REFUNDS', 200, 40, 'cream')
    if name == 'wax':                                                        # the lid of the tin
        t.oval(500, 500, 500, 'gold'); t.oval(500, 500, 470, 'wax'); t.oval(500, 500, 432, 'f3dfb0'); t.oval(500, 500, 416, 'wax')
        t.text(500, 255, "GUSTO'S", 470, 100, 'yellow'); t.text(500, 395, 'MOUSTACHE', 740, 112, 'cream'); t.text(500, 545, 'WAX', 420, 140, 'yellow')
        for s in (-1, 1):                                                    # his moustache
            t.shape([(500, 660), (500 + s * 90, 640), (500 + s * 200, 690), (500 + s * 270, 660), (500 + s * 285, 600), (500 + s * 310, 640), (500 + s * 290, 730), (500 + s * 200, 775), (500 + s * 90, 760), (500, 715)], 'f3dfb0')
        t.text(500, 845, 'EXTRA STIFF', 300, 50, 'yellow')
    if name == 'thanks':                                                     # the way out
        t.frame((0, 0, 'cream'), (16, 0, 'thanks'))
        t.text(500, 250, 'ALL CLEAN!', 860, 270, 'cream'); t.text(500, 680, 'NOW GET DIRTY AGAIN', 900, 200, 'yellow')
    if name == 'wet':
        t.frame((0, 0, 'rub'), (22, 40, 'wet'))
        t.text(500, 115, 'CAUTION', 760, 120, 'rub'); t.text(500, 815, 'CLEAN', 520, 105, 'rub'); t.text(500, 925, 'SURFERS', 620, 80, 'rub')
        t.oval(330, 300, 58, 'rub')                                          # a surfer who has never been this slippery
        t.line([(375, 385), (470, 560)], 'rub', 92); t.line([(400, 420), (540, 330)], 'rub', 36); t.line([(380, 420), (240, 480)], 'rub', 36)
        t.line([(470, 560), (640, 500), (760, 420)], 'rub', 46); t.line([(470, 570), (620, 620), (770, 590)], 'rub', 46)
        for x, y in ((230, 660), (420, 690), (610, 700)): t.line([(x, y), (x + 110, y - 14)], 'rub', 18)
    if name == 'scrub':                                                      # on the back of the brush that runs down the road
        t.frame((0, 0, 'cream'), (20, 0, 'scrub'))
        t.text(500, 210, "HOW'S MY", 640, 200, 'cream'); t.text(500, 500, 'SCRUBBING?', 900, 250, 'yellow'); t.text(500, 800, 'CALL SOMEBODY ELSE', 880, 140, 'pink')
    if name == 'shampoo':                                                    # printed all around the bottle, twice
        for x in (250, 750):
            t.box(x - 225, 120, x + 225, 880, 'fdf8ee', 60); t.box(x - 205, 140, x + 205, 860, 'pink', 48)
            t.text(x, 270, 'EXTRA', 330, 130, 'cream'); t.text(x, 440, 'TEARS', 350, 150, 'yellow'); t.text(x, 590, 'SHAMPOO', 340, 74, 'cream')
            t.oval(x, 735, 74, 'fdf8ee')                                      # and it means it
            for s in (-1, 1):
                t.oval(x + s * 27, 725, 12, 'rub'); t.line([(x + s * 48, 690), (x + s * 14, 704)], 'rub', 9)
                t.oval(x + s * 30, 766, 11, 'aqua', 22)
            t.line([(x - 22, 778), (x, 766), (x + 22, 778)], 'rub', 9)
    if name == 'lane':                                                       # arrows for the car: they mean speed
        t.box(0, 0, 60, 1000, 'cream'); t.box(940, 0, 1000, 1000, 'cream')
        for y in (60, 390, 720):
            t.shape([(150, y + 210), (500, y), (850, y + 210), (850, y + 330), (500, y + 120), (150, y + 330)], 'aqua')
            t.shape([(150, y + 246), (500, y + 36), (850, y + 246), (850, y + 290), (500, y + 80), (150, y + 290)], 'yellow')
    if name == 'free':
        t.image.paste(colour('red'), (0, 0, B, B)); t.oval(500, 500, 440, 'free'); t.oval(500, 500, 410, 'red')
        t.text(500, 430, 'FREE', 640, 220, 'yellow'); t.text(500, 645, 'WAX', 420, 150, 'cream')


def finish(t, seed):
    """Brush marks, chips, sun and sand. Returns colour and roughness/metal."""
    name = t.name
    rnd = np.random.RandomState(seed)

    def noise(w, h):
        return np.array(Image.fromarray(rnd.normal(size=(h, w)).astype('f')).resize((S, S), Image.BICUBIC))
    a = np.asarray(t.image.resize((S, S), Image.LANCZOS)).astype('f')
    y = np.linspace(0, 1, S)[:, None] * np.ones((1, S))
    x = y.T
    broad, mid, small, fine, streak = noise(8, 8), noise(60, 60), noise(400, 400), noise(S, S), noise(225, 8)
    edge = np.exp(-np.minimum(y, 1 - y) * 24)
    rough = ROUGH.get(name, 130) + 8 * mid + 6 * broad
    if name in CLEAN:
        a = a * (1 + .014 * broad)[:, :, None]
        if name == 'foam':                                                    # small bubbles in the foam, a little bluer lower down
            pits = np.clip(noise(110, 110) - .9, 0, 1) + .6 * np.clip(noise(48, 48) - 1.1, 0, 1)
            a = a - (np.array((58, 26, 10)) * np.clip(pits, 0, 1)[:, :, None]) - np.array((26, 9, 2)) * (y ** 2)[:, :, None]
    elif name in CLOTH:
        weave = .05 * np.clip(noise(260, 260), -1.5, 1.5) + .05 * fine + .05 * broad
        if name == 'towel': weave = weave + .09 * np.clip(noise(190, 190), -1.3, 1.3)
        else: weave = weave - .46 * y ** 2.2 + .05 * np.sin(x * 90)          # the root of a strip sits in the shadow of all the others
        a = a * (1 + weave)[:, :, None]
    elif name in ('sponge', 'scour', 'hair'):
        a = a * (1 + .04 * broad + .03 * fine)[:, :, None]
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS or name == 'lane'
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.35 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.45) * 4, 0, 1) * (.35 if sign else .7)
        under = np.array((168, 108, 64) if name in ('cream', 'hazard') else (150, 86, 48))
        if name not in ('rub', 'dark', 'tile', 'eyelid', 'white'):
            a += (under - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


if __name__ == '__main__':
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)):
            sheet.paste(tile, (i % GRID * S, i // GRID * S))
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/CarWash_Paint.jpg', quality=95, subsampling=0)
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/CarWash_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
