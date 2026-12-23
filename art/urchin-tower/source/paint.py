"""Paints the colour map (4096) and the roughness/metal map (2048): python paint.py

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
FONT = os.path.join(HOME, '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
S = 4096 // GRID                       # one tile
B = S * 2                              # drawn twice as large
K = B / 1000                           # drawings use 0 to 1000

COLOUR = dict(
    ink='23202f', mauve='b79bb0', tip='fff8e8', iron='5d6672', woodtip='e8b878', lead='2a2a33', hair='d9d6dc',
    knit='f08a2c', sock='fff0cf', apron='fff0cf', quilt='18a5a4', gown='1d1b28', gold='eb9f28', steel='acc4cd',
    cream='fff0cf', teal='18a5a4', orange='f98a24', navy='1e3359', red='d9553a', wood='b46236', rope='d9b27a',
    white='fffaf0', iris='1f8f8c', lidskin='8c7196', blush='e88f8a', mouth='5a1f2a', rub='14202e', yellow='ffc531',
    grass='5fa845', brick='d98a5a', roof='1e5b6a', slate='2b4a48', sun='ffd873', leaf='3f7f3c', plank='e3b982',
    days='fffaf0', plate='1e3359', chart='fff0cf', clock='fffaf0', hop='6fb7b0', **{'class': 'ffd98a'}, abc='fff0cf',
    window='ffe2a0', lantern='ffb545', screen='8fe8ff', napface='b79bb0', peepface='b79bb0', crossface='b79bb0', bean='fff0cf')
ROUGH = dict(ink=105, mauve=165, tip=95, iron=95, woodtip=185, lead=110, hair=215, knit=225, sock=220, apron=205, quilt=215, gown=200, gold=80, steel=85, cream=120, teal=105, orange=105, navy=110, red=115,
             wood=175, rope=220, white=80, iris=40, lidskin=165, blush=170, mouth=140, rub=180, yellow=110, grass=225, brick=200, roof=140, slate=190, sun=120, leaf=210, plank=185, days=130, plate=110,
             chart=170, clock=100, hop=195, abc=150, window=70, lantern=90, screen=40, napface=165, peepface=150, crossface=150, bean=215, **{'class': 150})
METAL = dict(steel=195, gold=165, iron=200)
CLEAN = {'mauve', 'white', 'iris', 'lidskin', 'blush', 'mouth', 'window', 'lantern', 'screen', 'napface', 'peepface', 'crossface', 'hair', 'knit', 'sock', 'apron', 'quilt', 'gown', 'bean', 'tip'}
SIGNS = {'days', 'plate', 'chart', 'clock', 'class', 'abc', 'hop'}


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

    def curve(self, x0, y0, x1, y1, bow, c, w):
        """A line that bows down (or up with a minus), with round ends."""
        pts = [(x0 + (x1 - x0) * t / 20, y0 + (y1 - y0) * t / 20 + bow * sin(pi * t / 20)) for t in range(21)]
        self.line(pts, c, w)
        for p in (pts[0], pts[-1]): self.oval(*p, w / 2, c)

    def flower(self, x, y, r, c, heart='gold', n=5, turn=0.):
        for i in range(n): self.oval(x + r * .62 * cos(tau * i / n + turn), y + r * .62 * sin(tau * i / n + turn), r * .46, c)
        self.oval(x, y, r * .34, heart)


def eyes(t, kind):
    if kind == 'nap':
        for x in (270, 730): t.curve(x - 115, 420, x + 115, 420, 95, 'ink', 34)
    elif kind == 'peep':
        for x in (270, 730):
            t.oval(x, 400, 150, 'white', 180); t.oval(x + (20 if x < 500 else -20), 430, 82, 'ink'); t.oval(x + (45 if x < 500 else 5), 390, 28, 'white')
        t.curve(420, 700, 580, 700, 55, 'mouth', 26)
    else:
        for x, s in ((270, 1), (730, -1)):
            t.oval(x, 430, 140, 'white', 150); t.oval(x + 34 * s, 450, 62, 'ink')
            t.shape([(x - 190, 200), (x + 190, 200), (x + 190, 200 + (190 if s > 0 else 60)), (x - 190, 200 + (60 if s > 0 else 190))], 'mauve')
            t.line([(x - 150 * s, 270), (x + 140 * s, 400)], 'ink', 52)
        t.curve(380, 780, 620, 780, -80, 'mouth', 34)
    for x in (110, 890): t.oval(x, 640, 82, 'blush', 58)


def art(t):
    name, q, pick = t.name, t.random.uniform, t.random.choice
    if name in ('wood', 'plank', 'woodtip'):
        shades = dict(wood=['9c4823', 'b76233', 'c8773e'], plank=['d3a469', 'e9c48f', 'cf9c60'], woodtip=['dca767', 'f0c68c', 'd49a58'])[name]
        for _ in range(64):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 8 * sin(y / 118 + p), y) for y in range(0, 1010, 10)], pick(shades), t.random.randint(2, 7))
    if name == 'rope':
        for x in range(-1000, 1100, 92): t.line([(x, 1000), (x + 1000, 0)], 'b98c52', 18)
    if name in ('knit', 'hair'):                                    # rows of knitting
        a, b = ('d97218', 'ffa04a') if name == 'knit' else ('bdb8c4', 'f1eef2')
        for y in range(0, 1000, 62):
            for x in range(0, 1000, 50):
                t.line([(x, y), (x + 25, y + 46)], a, 13); t.line([(x + 50, y), (x + 25, y + 46)], b, 13)
    if name == 'sock':
        for y in range(0, 1000, 250): t.box(0, y, 1000, y + 125, 'teal' if y % 500 else 'orange')
    if name in ('apron', 'bean'):
        k = 1. if name == 'apron' else 1.55
        spots = []
        while len(spots) < (24 if name == 'apron' else 13):
            x, y = q(70, 930), q(70, 930)
            if all((x - a) ** 2 + (y - b) ** 2 > (175 * k) ** 2 for a, b in spots): spots.append((x, y))
            elif q(0, 1) < .003: break
        for i, (x, y) in enumerate(spots):
            for s in (-1, 1): t.oval(x + s * 62 * k, y + 52 * k, 26 * k, 'leaf', 14 * k)
            t.flower(x, y, 74 * k, ('orange', 'teal', 'red')[i % 3], 'gold', 5, i)
        if name == 'bean':
            for x in (0, 1000): t.line([(x, 0), (x, 1000)], 'orange', 16)
    if name == 'quilt':
        c = ['teal', 'cream', 'orange', 'navy', 'sun', 'red', 'cream', '6fc2b8', 'f7b069']
        for j in range(5):
            for i in range(5):
                a, b = c[(i * 2 + j * 3) % 9], c[(i * 4 + j * 5 + 3) % 9]
                x, y = i * 200, j * 200
                t.box(x, y, x + 200, y + 200, a)
                if a == b: b = 'cream'
                if (i + j) % 4 == 0: t.shape([(x, y), (x + 200, y), (x, y + 200)], b)
                elif (i + j) % 4 == 1: t.flower(x + 100, y + 100, 74, b, 'gold')
                elif (i + j) % 4 == 2: t.shape([(x + 100, y + 20), (x + 180, y + 100), (x + 100, y + 180), (x + 20, y + 100)], b)
                else: [t.box(x + k, y, x + k + 25, y + 200, b) for k in range(12, 200, 50)]
                for a0 in range(10, 200, 30):
                    t.line([(x + a0, y + 9), (x + a0 + 14, y + 9)], 'white', 5); t.line([(x + 9, y + a0), (x + 9, y + a0 + 14)], 'white', 5)
    if name == 'gown':
        for x in range(0, 1000, 77): t.line([(x + 10 * sin(y / 140 + x), y) for y in range(0, 1010, 20)], pick(['27243a', '15131e', '302c44']), q(10, 34))
    if name == 'iron':
        for y in (90, 500, 910):
            t.box(0, y - 52, 1000, y + 52, '4a525e')
            for x in range(62, 1000, 125): t.oval(x + 4, y + 6, 32, '343b46'); t.oval(x, y, 28, '8d98a5')
    if name == 'grass':
        for _ in range(900):
            x, y = q(0, 1000), q(0, 1000)
            t.line([(x, y), (x + q(-16, 16), y - q(20, 46))], pick(['4f973a', '6fba52', '7fc55e', '478a35']), q(5, 11))
    if name == 'brick':
        for j in range(12):
            for i in range(-1, 6):
                x, y = i * 200 + (100 if j % 2 else 0), j * 83.4
                t.box(x + 5, y + 5, x + 195, y + 79, pick(['d98a5a', 'cf7d4e', 'e29766', 'd4845a', 'c97548']), 8)
        # mortar shows between them
    if name == 'roof':
        for j in range(9):
            for i in range(-1, 8):
                x, y = i * 143 + (71 if j % 2 else 0), j * 118
                t.oval(x + 71, y + 74, 71, pick(['1e5b6a', '246a7a', '194e5c', '2a7484']), 74)
                t.box(x, y, x + 142, y + 74, pick(['1e5b6a', '246a7a', '194e5c']))
    if name == 'iris':
        t.oval(500, 500, 500, '0e4e55')
        for i in range(60): t.line([(500, 500), (500 + 440 * cos(tau * i / 60), 500 + 440 * sin(tau * i / 60))], pick(['2bb3a6', '1f8f8c', '52cfbf', '188077']), 26)
        t.oval(500, 500, 250, '0c1018'); t.oval(330, 310, 120, 'white'); t.oval(650, 680, 55, 'dff6f0')
    if name == 'lidskin':
        for y in range(700, 1000, 60): t.line([(0, y), (1000, y)], '7c6286', 10)
    if name == 'red':
        pass
    if name == 'days':
        t.box(0, 0, 1000, 1000, 'orange'); t.box(26, 26, 974, 974, 'white', 26)
        t.text(500, 165, 'DAYS WITHOUT', 860, 150, 'navy'); t.text(500, 345, 'AN OUCH', 620, 160, 'navy')
        t.box(280, 470, 720, 930, 'navy', 40); t.box(300, 490, 700, 910, 'cream', 30); t.text(500, 700, '0', 230, 330, 'red')
        t.box(300, 694, 700, 706, 'navy')
    if name == 'plate':
        t.box(0, 0, 1000, 1000, 'orange'); t.box(34, 34, 966, 966, 'navy', 40)
        t.text(500, 360, '11', 430, 460, 'cream'); t.text(500, 770, 'AUNTIE OUCH', 830, 170, 'orange')
        for x in (90, 910):
            for y in (90, 910): t.oval(x, y, 26, 'steel')
    if name == 'chart':
        t.box(0, 0, 1000, 1000, 'teal'); t.box(30, 10, 970, 990, 'cream')
        for i in range(21):
            y = 980 - i * 48
            t.box(30, y - 7, 380 if i % 5 == 0 else 230, y + 7, 'navy')
            if i % 5 == 0: t.text(520, y, str(i // 5 * 5 or 0), 130 if i > 5 else 80, 66, 'red')
    if name == 'clock':
        t.oval(500, 500, 500, 'gold'); t.oval(500, 500, 440, 'white')
        for i in range(12):
            a = tau * i / 12
            t.line([(500 + 400 * sin(a), 500 - 400 * cos(a)), (500 + (300 if i % 3 == 0 else 345) * sin(a), 500 - (300 if i % 3 == 0 else 345) * cos(a))], 'navy', 40 if i % 3 == 0 else 22)
        t.line([(500, 500), (500, 190)], 'navy', 34); t.line([(500, 500), (690, 610)], 'red', 44); t.oval(500, 500, 44, 'navy')
    if name == 'hop':                                                # hopscotch in chalk
        for _ in range(500): x, y = q(0, 1000), q(0, 1000); t.oval(x, y, q(4, 26), pick(['68aea7', '79c0b8', '62a59e']))
        for k, (x, y) in enumerate(((500, 890), (500, 730), (330, 570), (670, 570), (500, 410), (330, 250), (670, 250), (500, 90))):
            w = 80 if k in (0, 1, 4, 7) else 85
            t.line([(x - w * 1.9, y - 78), (x + w * 1.9, y - 78), (x + w * 1.9, y + 78), (x - w * 1.9, y + 78), (x - w * 1.9, y - 78)], 'white', 15)
            t.text(x, y, str(k + 1), 62, 92, ('orange', 'yellow', 'red', 'navy')[k % 4])
    if name == 'class':
        t.box(0, 0, 1000, 1000, 'orange'); t.box(20, 60, 980, 940, 'cream', 30)
        t.text(500, 330, "SCHOOL'S", 860, 330, 'navy'); t.text(500, 700, 'OUT', 520, 330, 'red')
    if name == 'abc':
        c = ('orange', 'teal', 'yellow', 'red')
        for j in range(2):
            for i in range(2):
                k = i + j * 2
                t.box(i * 500, j * 500, i * 500 + 500, j * 500 + 500, c[k]); t.box(i * 500 + 40, j * 500 + 40, i * 500 + 460, j * 500 + 460, 'cream', 40)
                t.text(i * 500 + 250, j * 500 + 250, 'OUCH'[k], 250, 290, c[k])
    if name == 'window':
        t.box(0, 0, 1000, 1000, 'fff0c0')
        for k in range(10): t.box(0, 1000 - k * 55, 1000, 1000, ('ffe2a0', 'ffd98a', 'ffce75')[k % 3])
    if name == 'lantern':
        for k in range(12): t.oval(500, 500, 640 - k * 50, 'ff%02x%02x' % (150 + k * 8, 50 + k * 12))
    if name == 'screen':
        t.box(0, 0, 1000, 1000, 'c9f6ff'); t.box(80, 60, 920, 240, '58c8ff', 60)
        for y, w, c in ((320, 560, 'white'), (470, 420, 'yellow'), (620, 620, 'white'), (770, 340, 'yellow')): t.box(80 if c == 'white' else 920 - w, y, 80 + w if c == 'white' else 920, y + 110, c, 50)
    if name in ('napface', 'peepface', 'crossface'): eyes(t, name[:-4])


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
        a = a * (1 + .016 * broad + .010 * mid + .008 * fine)[:, :, None]
        if name in ('hair', 'knit', 'sock', 'apron', 'quilt', 'gown', 'bean'): a = a * (1 + .035 * np.clip(noise(150, 150), -1.5, 1.5))[:, :, None]
    elif name == 'ink':                                              # black, but alive: blue and plum brush strokes
        a = a * (1 + .10 * broad + .07 * mid + .05 * small + .03 * fine)[:, :, None]
        a[:, :, 0] += 7 * np.clip(noise(12, 30), -1, 2); a[:, :, 2] += 11 * np.clip(noise(12, 30), -1, 2)
        rough = rough + 14 * np.clip(small, -1, 2)
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.15 * edge + .14 * drip) * (.3 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.5) * 4, 0, 1) * (.3 if sign else .6)
        if name not in ('rub', 'grass', 'lead', 'slate'):
            a += (np.array((178, 128, 84) if name in ('cream', 'yellow', 'days', 'chart', 'plank', 'sun') else (150, 86, 48)) - a) * chips[:, :, None]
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
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/Ouch_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Ouch_ORM.png')
    paint.resize((1500, 1500), Image.LANCZOS).save(HOME + '/work/atlas.png')
