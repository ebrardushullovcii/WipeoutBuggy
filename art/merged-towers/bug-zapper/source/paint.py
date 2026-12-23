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
    navy='1e3359', cream='fff0cf', red='ee3a30', white='fffaf0', teal='18a5a4', steel='acc4cd', gold='eb9f28', orange='f98a24', rub='14202e', wood='b46236', dark='0c1420', hazard='f2b90f',
    purple='5b2bb0', plum='341a6b', pink='f7569f', ply='dda667', card='c9945a', fleece='fff6e6', scorch='2a1d1c', foam='21b8b0', lilac='c79bff', violet='6a22ff', rose='ff1f7e', sky='58c8ff',
    amber='ffc33a', glint='ffffff', chart='fffaf0', thanks='341a6b', lost='18a5a4', lots='14202e', out='fffaf0', moth='c9945a', badge='eb9f28', wing='f7569f', velvet='5b2bb0')
ROUGH = dict(navy=110, cream=120, red=95, white=95, teal=105, steel=90, gold=80, orange=105, rub=180, wood=175, dark=170, hazard=130, purple=95, plum=110, pink=120, ply=190, card=220, fleece=235,
             scorch=225, foam=200, lilac=80, violet=80, rose=80, sky=80, amber=70, glint=40, chart=110, thanks=120, lost=110, lots=90, out=130, moth=215, badge=90, wing=165, velvet=165)
METAL = dict(steel=195, gold=165)
CLEAN = {'lilac', 'violet', 'rose', 'sky', 'amber', 'glint', 'fleece', 'foam', 'scorch', 'badge'}
SIGNS = {'chart', 'thanks', 'lost', 'lots', 'out', 'moth', 'hazard'}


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


def no_surfing(t, x, y, r, c='red'):
    """A surfer on a board, crossed out."""
    k = r / 100
    t.oval(x, y, r, c); t.oval(x, y, r * .80, 'white')
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    t.oval(x + 6 * k, y - 42 * k, 13 * k, 'navy')
    t.line(p((4, -28), (-2, 8)), 'navy', 20 * k); t.line(p((-34, -30), (2, -20), (38, -34)), 'navy', 11 * k)
    t.line(p((-2, 6), (-22, 22), (-16, 42)), 'navy', 12 * k); t.line(p((-2, 6), (20, 20), (18, 42)), 'navy', 12 * k)
    t.oval(x, y + 48 * k, 48 * k, 'orange', 9 * k)
    t.line(p((-60, -60), (60, 60)), c, 18 * k)


def art(t):
    name, q = t.name, t.random.uniform
    if name in ('wood', 'ply'):
        for _ in range(70 if name == 'wood' else 46):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + (6 if name == 'wood' else 15) * sin(y / (108 if name == 'wood' else 190) + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e'] if name == 'wood' else ['d29a5c', 'e6b67c', 'c98d50', 'ecc088']), t.random.randint(2, 7))
        if name == 'ply':
            for _ in range(4):
                x, y = q(80, 920), q(80, 920)
                for r, c in ((26, 'c08448'), (17, 'a96d36'), (9, '8b552a')): t.oval(x, y, r, c, r * 1.7)
    if name == 'hazard':
        for x in range(-1000, 1400, 250): t.shape([(x, 1000), (x + 1000, 0), (x + 1125, 0), (x + 125, 1000)], 'rub')
    if name == 'scorch':
        for _ in range(240):
            x, y = q(0, 1000), q(0, 1000)
            t.oval(x, y, q(8, 40), t.random.choice(['2a1d1c', '3b2a26', '1b1416', '4a352c']))
    if name == 'wing':                                               # brush strokes from the root of the wing to its edge
        for _ in range(120):
            y, x = q(0, 1000), q(-200, 900)
            t.line([(x, y), (x + q(120, 420), y + q(-30, 30))], t.random.choice(['ff8fc0', 'f05a9c', 'ff7db4', 'f86aa8']), q(6, 26))
    if name == 'velvet':
        for _ in range(90):
            y, x = q(0, 1000), q(-200, 900)
            t.line([(x, y), (x + q(120, 420), y + q(-30, 30))], t.random.choice(['5a2f9e', '4a2488', '6a3cb2']), q(6, 26))
    if name == 'chart':                                              # like at the optician's: the smaller it gets, the closer you have to come
        t.frame((0, 0, 'rub'), (16, 50, 'purple'), (44, 36, 'white'))
        t.text(500, 190, 'OOOH!', 760, 210, 'purple')
        t.text(500, 385, 'PRETTY LIGHT', 780, 118, 'pink'); t.text(500, 525, 'COME CLOSER', 600, 88, 'navy')
        t.text(500, 632, 'A LITTLE CLOSER', 460, 60, 'navy'); t.text(500, 712, 'JUST ONE MORE STEP', 340, 40, 'navy'); t.text(500, 770, 'NEARLY THERE', 160, 24, 'navy')
        t.shape([(520, 805), (440, 880), (492, 880), (462, 945), (568, 860), (512, 860), (556, 805)], 'gold')
    if name == 'thanks':
        t.frame((0, 0, 'rub'), (16, 50, 'purple'), (44, 36, 'plum'))
        t.text(500, 210, 'BZZT!', 700, 230, 'amber')
        t.text(500, 440, 'THANK YOU', 740, 130, 'white'); t.text(500, 590, 'FOR YOUR VISIT', 740, 96, 'white')
        t.line([(120, 690), (880, 690)], 'pink', 10)
        t.text(500, 775, 'FLIP-FLOPS CAN BE', 640, 66, 'cream'); t.text(500, 865, 'COLLECTED IN FRONT', 680, 66, 'cream')
    if name == 'lost':
        t.box(0, 0, 1000, 1000, 'cream'); t.box(0, 60, 1000, 940, 'teal')
        t.text(500, 330, 'LOST +', 760, 360, 'white'); t.text(500, 710, 'FRIED', 760, 380, 'amber')
    if name == 'lots':
        t.frame((0, 0, 'gold'), (22, 30, 'rub'))
        t.text(500, 235, 'ZAPPED TODAY', 850, 190, 'cream')
        for k, w in enumerate('LOTS'):
            x = 158 + 228 * k
            t.box(x - 100, 400, x + 100, 910, 'white', 24); t.box(x - 100, 648, x + 100, 660, 'steel')
            t.text(x, 655, w, 140, 380, 'red')
    if name == 'out':
        t.frame((0, 0, 'rub'), (14, 30, 'white'))
        t.text(500, 200, 'LIGHTS', 800, 220, 'purple'); t.text(500, 460, 'OUT', 560, 240, 'purple')
        t.line([(90, 630), (910, 630)], 'pink', 12)
        t.text(500, 725, 'WE ARE JUST AS', 700, 84, 'navy'); t.text(500, 850, 'SAD AS YOU', 640, 110, 'navy')
    if name == 'moth':                                               # his old sign. He only had to change one word
        for y in range(0, 1000, 26): t.line([(0, y), (1000, y)], 'c08a52', 4)
        t.text(500, 200, 'TOTALLY THE', 860, 190, 'navy'); t.text(330, 460, 'REAL', 460, 210, 'red')
        t.text(760, 480, 'TANK', 330, 170, 'navy')
        t.line([(570, 420), (950, 540)], 'red', 34); t.line([(580, 545), (945, 415)], 'red', 34)
        t.box(60, 650, 940, 940, 'white', 16); t.text(500, 795, 'MOTH!', 760, 230, 'pink')
        for x in (40, 860): t.shape([(x, 640), (x + 110, 620), (x + 120, 690), (x + 10, 710)], 'acb8bd')
    if name == 'badge':
        t.oval(500, 500, 500, 'gold'); no_surfing(t, 500, 500, 440)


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
        if name in ('fleece', 'foam'): a = a * (1 + .035 * np.clip(noise(150, 150), -1.5, 1.5))[:, :, None]
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.3 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.5) * 4, 0, 1) * (.3 if sign else .65)
        if name not in ('rub', 'dark'):
            a += (np.array((178, 128, 84) if name in ('cream', 'white', 'hazard', 'chart', 'out', 'ply', 'moth') else (150, 86, 48)) - a) * chips[:, :, None]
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
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/BugZapper_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/BugZapper_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
