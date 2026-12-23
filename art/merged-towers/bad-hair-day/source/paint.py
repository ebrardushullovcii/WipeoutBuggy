"""Paints the colour map (4096) and the roughness/metal map (2048) of the new parts: python paint.py

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
FONTS = os.path.join(HOME, '..', '..', 'screens', 'fonts')
S = 4096 // GRID                       # one tile
B = S * 2                              # drawn twice as large
K = B / 1000                           # drawings use 0 to 1000

COLOUR = dict(
    navy='22384c', cream='f6e9c8', orange='f07f1e', teal='12938f', red='d8342a', yellow='f2b90f', gold='e2a42a',
    steel='a3b5b8', brass='d1913e', rub='17222d', wood='a86238', white='fdf8ee', dark='0f1720', copper='b8623a',
    hair='6a2fd0', hair2='9a3fe0', zap='ff9800', leather='c23a2c', cape='f6e9c8', glove='f7c21c', cable='f07f1e',
    pink='f58ab0', sock='f6e9c8', feather='fbf8f0', blue='2f6fc4', lidred='d8342a', lidgold='d99a26', violet='4b2a9a',
    bolt='ffa400', arc='8f4dff', heat='ff4d08', plasma='b27aff', bulb='fff0b8', pinkbulb='ff6fae', dial='22384c', hotair='12938f',
    refunds='22384c', prices='22384c', before='f6e9c8', after='f6e9c8', voltume='5a35b8', hold='f07f1e',
    badge='f58ab0', ball='fdf8ee', comb='14a39a', swirl='f6e9c8', towel='f58ab0', ink='22384c', grin='2a1656')
ROUGH = dict(navy=150, cream=140, orange=125, teal=115, red=135, yellow=125, gold=85, steel=80, brass=85, rub=185, wood=175, white=110, dark=170, copper=95,
             hair=120, hair2=120, zap=95, leather=95, cape=175, glove=110, cable=130, pink=110, sock=215, feather=205, blue=70, lidred=120, lidgold=100, violet=110,
             bolt=90, arc=90, plasma=80, heat=110, bulb=90, pinkbulb=90, hotair=110, voltume=90, hold=80, ball=80, comb=80, badge=90, towel=215)
METAL = dict(steel=200, brass=175, gold=175, copper=190, hold=60)
CLEAN = {'bolt', 'arc', 'plasma', 'heat', 'bulb', 'pinkbulb'}
CLOTH = {'cape', 'sock', 'towel', 'leather'}
SIGNS = {'dial', 'hotair', 'refunds', 'prices', 'before', 'after', 'voltume', 'hold', 'badge'}
STRANDS = {'hair': ('2a0f6e', '6a2fd0', 'a86cf6', 'ecdcff'), 'hair2': ('4a1296', 'a23ce6', 'dd7cf8', 'ffe6fb')}      # root, body, light, tip


def colour(c):
    return '#' + COLOUR.get(c, c)


def rgb(c):
    c = colour(c)
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f')


def font(size, name='BowlbyOne-Regular'):
    return ImageFont.truetype('%s/%s.ttf' % (FONTS, name), size)


class Tile:
    """A small drawing board with 0 to 1000 on both sides."""

    def __init__(self, name, seed):
        self.name = name
        self.image = Image.new('RGB', (B, B), colour(name))
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c, turn=0):
        f = font(300)
        l, t, r, b = f.getbbox(words)
        mask = Image.new('L', (r - l, b - t))
        ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
        mask = mask.resize((int(width * K), int(height * K)), Image.LANCZOS)
        if turn: mask = mask.rotate(turn, Image.BICUBIC, expand=True)
        w, h = mask.size
        x, y = int(x * K - w / 2), int(y * K - h / 2)
        self.image.paste(colour(c), (x, y, x + w, y + h), mask)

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
        for inset, r, c in rings: self.box(inset, inset, 1000 - inset, 1000 - inset, c, r)


def star(x, y, r, q, n=5, turn=0):
    return [(x + (r if i % 2 == 0 else q) * sin(pi * i / n + turn), y - (r if i % 2 == 0 else q) * cos(pi * i / n + turn)) for i in range(2 * n)]


def flash(x, y, s):
    return [(x + s * a, y + s * b) for a, b in ((.10, -1), (-.55, .12), (-.08, .12), (-.22, 1), (.55, -.22), (.06, -.22), (.42, -1))]


def scissors(t, x, y, s, c):
    for d in (-1, 1):
        t.line([(x - d * .34 * s, y - s), (x + d * .22 * s, y + .35 * s)], c, .17 * s)
        t.oval(x + d * .36 * s, y + .68 * s, .34 * s, c)
        t.oval(x + d * .36 * s, y + .68 * s, .18 * s, t.name)
    t.oval(x, y - .1 * s, .07 * s, t.name)


def person(t, y, wild):
    """The same surfer twice. Neither picture is flattering."""
    skin, line = 'f0b184', '22384c'
    if wild:
        for k in range(23):
            a = pi * (-.62 + 1.24 * k / 22)
            r = 400 if k % 2 else 330
            t.shape([(500 + 150 * sin(a - .14), y - 150 * cos(a - .14)), (500 + r * sin(a), y - r * cos(a)), (500 + 150 * sin(a + .14), y - 150 * cos(a + .14))], 'f2b90f' if k % 2 else 'e0940f')
    else:                                                                    # flat, wet and sad
        t.oval(500, y - 40, 218, 'e0940f', 225)
        t.box(286, y - 40, 714, y + 200, 'e0940f', 60)
    t.oval(500, y + 20, 178, skin, 196)
    if not wild:
        t.shape([(330, y - 60), (420, y - 190), (600, y - 190), (672, y - 60), (560, y - 96), (500, y - 30), (440, y - 96)], 'e0940f')
    for d in (-1, 1):
        t.oval(500 + d * 74, y + 5, 56 if wild else 46, 'white')
        t.oval(500 + d * (74 if not wild else 66), y + (22 if not wild else 5), 15 if wild else 21, line)
        if not wild: t.box(500 + d * 74 - 50, y - 46, 500 + d * 74 + 50, y - 4, skin)
    t.oval(500, y + 66, 24, 'e08a62')
    if wild:
        t.box(415, y + 104, 585, y + 156, line, 24)
        for k in range(4): t.box(424 + 40 * k, y + 110, 456 + 40 * k, y + 150, 'white', 6)
    else:
        t.line([(500 + 62 * cos(a), y + 158 - 34 * sin(a)) for a in [pi * i / 14 for i in range(15)]], line, 13)


def art(t):
    name, q = t.name, t.random.uniform
    if name in STRANDS:
        y = np.linspace(1, 0, B)                                             # 0 at the root, 1 at the tip
        root, body, light, tip = (rgb(c) for c in STRANDS[name])
        a = np.stack([np.interp(y, (0, .22, .62, .86, 1), [v[i] for v in (root, body, body * .55 + light * .45, light, tip)]) for i in range(3)], 1)
        t.image = Image.fromarray(np.repeat(a[:, None], B, 1).astype('uint8'))
        soft = Image.new('L', (B, B))
        deep = Image.new('L', (B, B))
        for board, many, strong in ((soft, 40, 135), (deep, 46, 150)):
            d = ImageDraw.Draw(board)
            for _ in range(many):                                            # painted strands from the root to the tip
                x, p, w = q(0, 1000), q(0, 6), q(4, 17)
                y0, y1 = q(-100, 500), q(560, 1100)
                d.line([((x + 13 * sin(v / 170 + p)) * K, v * K) for v in range(int(y0), int(y1), 20)], int(q(.4, 1) * strong), int(w * K))
        t.image.paste(Image.new('RGB', (B, B), '#' + STRANDS[name][2]), (0, 0), soft)
        t.image.paste(Image.new('RGB', (B, B), '#' + STRANDS[name][0]), (0, 0), deep.point(lambda v: v * .62))
        t.draw = ImageDraw.Draw(t.image)
    if name == 'zap':
        t.box(0, 0, 1000, 210, 'ffd02e')
        for _ in range(26):
            x = q(0, 1000)
            t.line([(x, q(0, 300)), (x + q(-15, 15), q(500, 1000))], t.random.choice(['f07c00', 'ffb91c']), q(5, 13))
    if name == 'wood':
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name == 'cape':
        for x in range(0, 1000, 250): t.box(x, 0, x + 125, 1000, 'teal')
        t.box(0, 930, 1000, 1000, 'orange')
    if name == 'towel':
        for y in (120, 200, 820): t.box(0, y, 1000, y + 42, 'white')
    if name == 'sock':
        for y in range(60, 1000, 210): t.box(0, y, 1000, y + 100, 'red')
        t.box(0, 0, 1000, 60, 'teal')
    if name == 'cable':
        for y in range(0, 1000, 100): t.box(0, y, 1000, y + 30, 'c9620f')
    if name == 'ball':
        for k, c in enumerate(('red', 'white', 'yellow', 'white', 'teal', 'white')): t.box(k * 1000 / 6, 0, (k + 1) * 1000 / 6, 1000, c)
        t.box(0, 0, 1000, 70, 'white'); t.box(0, 930, 1000, 1000, 'white')
    if name == 'dial':                                                       # the switch on his handle
        t.frame((0, 0, 'rub'), (26, 60, 'cream'), (52, 46, 'navy'))
        for y, words, w, c in ((185, 'COOL', 330, '8fd6e6'), (440, 'HOT', 270, 'orange')): t.text(660, y, words, w, 128, c)
        t.box(400, 590, 935, 930, 'red', 40)
        t.text(667, 700, 'OOPS', 440, 150, 'white')
        for x in (510, 667, 824): t.shape(flash(x, 850, 58), 'yellow')
    if name == 'hotair':                                                     # along the barrel
        t.box(0, 60, 1000, 940, 'cream', 90); t.box(22, 110, 978, 890, 'red', 70)
        t.text(500, 380, 'HOT AIR', 860, 380, 'cream')
        t.text(420, 735, 'TURBO 9000', 640, 180, 'yellow')
        t.shape(flash(850, 735, 105), 'yellow')
    if name == 'refunds':                                                    # the back of the big sign
        t.box(0, 0, 1000, 1000, 'navy')
        t.text(500, 270, 'NO REFUNDS', 900, 300, 'yellow')
        t.text(500, 560, 'IT GROWS BACK', 720, 130, 'cream')
        t.text(500, 760, 'PROBABLY', 330, 95, 'pink')
    if name == 'prices':                                                     # board on the ground
        t.frame((0, 0, 'wood'), (45, 20, 'dark'))
        t.text(500, 150, 'TODAY', 420, 120, 'pink')
        for y, a, b in ((330, 'WASH', '5'), (470, 'DRY', '8'), (610, 'FRY', 'FREE')):
            t.text(110 + len(a) * 36, y, a, len(a) * 72, 92, 'cream'); t.text(880 - len(b) * 34, y, b, len(b) * 68, 92, 'yellow')
        t.line([(100, 720), (900, 720)], 'cream', 8)
        t.text(500, 800, 'WALK-INS WELCOME', 780, 76, 'cream'); t.text(500, 895, 'WALK-OUTS RARE', 660, 70, 'orange')
    if name in ('before', 'after'):
        wild = name == 'after'
        t.frame((0, 0, 'navy'), (30, 30, 'cream'), (60, 20, 'f58ab0' if wild else '8fd6e6'))
        person(t, 500 if wild else 460, wild)
        t.box(60, 780, 940, 940, 'red' if wild else 'teal', 20)
        t.text(500, 860, name.upper() + ('!' if wild else ''), 560, 112, 'cream')
    if name == 'voltume':                                                    # shampoo
        t.box(0, 120, 1000, 880, 'cream'); t.box(0, 150, 1000, 850, 'violet')
        for x in (250, 750):
            t.text(x, 330, 'VOLT-UME', 430, 150, 'yellow'); t.text(x, 520, 'SHAMPOO', 330, 90, 'cream')
            t.text(x, 730, 'NOW WITH 9000 VOLTS', 420, 62, 'pink')
            t.shape(flash(x, 622, 48), 'yellow')
    if name == 'hold':                                                       # hair spray
        t.box(0, 90, 1000, 910, 'cream'); t.box(0, 115, 1000, 885, 'orange')
        for x in (250, 750):
            t.text(x, 300, 'MEGA', 330, 170, 'cream'); t.text(x, 500, 'HOLD', 330, 170, 'cream')
            t.text(x, 690, 'EVERYONE STICKS', 400, 70, 'navy'); t.text(x, 790, 'TOGETHER', 260, 70, 'navy')
    if name == 'badge':
        t.oval(500, 500, 500, 'navy'); t.oval(500, 500, 455, 'cream'); t.oval(500, 500, 420, 'badge')
        scissors(t, 500, 480, 250, 'navy')
    if name == 'swirl':
        t.oval(500, 500, 700, 'cream')
        t.line([(500 + 16 * a * cos(a), 500 + 16 * a * sin(a)) for a in [k / 12 for k in range(0, 300)]], 'violet', 62)
    if name == 'heat':
        t.box(0, 0, 1000, 330, 'ff8a1e')
    if name == 'arc':
        t.box(330, 0, 670, 1000, 'd8bcff')
    if name == 'bolt':
        t.box(330, 0, 670, 1000, 'ffd53a')


def finish(t, seed):
    """Brush marks, chips, sun and sand. Returns colour and roughness/metal."""
    name = t.name
    rnd = np.random.RandomState(seed)

    def noise(w, h):
        return np.array(Image.fromarray(rnd.normal(size=(h, w)).astype('f')).resize((S, S), Image.BICUBIC))
    a = np.asarray(t.image.resize((S, S), Image.LANCZOS)).astype('f')
    y = np.linspace(0, 1, S)[:, None] * np.ones((1, S))
    broad, mid, small, fine, streak = noise(8, 8), noise(60, 60), noise(400, 400), noise(S, S), noise(225, 8)
    edge = np.exp(-np.minimum(y, 1 - y) * 24)
    rough = ROUGH.get(name, 130) + 8 * mid + 6 * broad
    if name in CLEAN:
        a = a * (1 + .012 * broad)[:, :, None]
    elif name in STRANDS or name in ('feather', 'glove', 'ball', 'comb', 'pink', 'swirl'):
        a = a * (1 + .03 * broad + .02 * mid + .004 * fine)[:, :, None]
    elif name in CLOTH:
        x = np.linspace(0, 1, S)[None, :] * np.ones((S, 1))
        a = a * (1 + .028 * np.sin(x * S * .95) * np.sin(y * S * .95) + .01 * fine + .05 * broad + .04 * mid)[:, :, None]
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .006 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.3 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.45) * 4, 0, 1) * (.3 if sign else .7)
        if name not in ('rub', 'dark', 'cable', 'copper'):
            a += (np.array((168, 108, 64) if name == 'cream' else (150, 86, 48)) - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 2, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


if __name__ == '__main__':
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)): sheet.paste(tile, (i % GRID * S, i // GRID * S))
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/BadHairDay_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/BadHairDay_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
