"""Paints Norbert's three maps: python paint.py -> maps/Norbert_Paint.png (4096), Norbert_ORM.png (2048), Norbert_Signs.png (4096)

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, hypot, pi, sin, tau
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES, SIGNS

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
FONT = os.path.join(HOME, '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
S = 4096 // GRID

COLOUR = dict(
    slate='71889a', slatedark='3d5163', tusk='f3e4bf', cream='f6e7c4', navy='203454', orange='f07f22', green='0b6a45', greendark='084a33', white='fdf8ec', teal='17918c', steel='a3b5bb', gold='e8a321',
    wood='b0683a', rub='16212c', concrete='b9b3a4', stone='cfc5af', road='434a54', kerb='f6e7c4', yellow='f0b916', blue='1a62b8', red='d93a2b', mouth='4a1620', tongue='d9716a', belly='f4e8d0', paper='faf3e0',
    iron='4b545d', rust='9a4f28', leaf='4d8f35', soil='6b452c', canvas='0b6a45', brolly='f07f22', dirt='d2b48a', grass='6fa23c', plate='0b6a45', askme='f0b916', guide='0b6a45', tickets='f5c56b', chevron='1a62b8',
    nine='fdf8ec', resting='f6e7c4', stopword='e0261c', cloth='0d6d48', lens='8fd6e8', dark='0e1620', tire='1d232b', amber='ffc451', redlight='ff4a30', lamp='fff0b8', sky='8fcdea', flounder='c79a63', fishorange='f58a2c',
    fishteal='2aa79f', fishyellow='f4c22b', check='fdf8ec', white2='fdf8ec', paint='fdf8ec', bark='7a5232', hazard='f0b916', seat='17918c', rail='f07f22')
ROUGH = dict(slate=165, slatedark=165, belly=165, tusk=115, white=100, steel=95, gold=80, iron=135, rust=205, rub=185, tire=205, concrete=215, stone=205, road=215, soil=230, leaf=190, grass=205, canvas=195, brolly=165,
             cloth=205, paper=215, lens=45, dark=170, mouth=140, tongue=110, wood=180, paint=70, white2=60, tickets=205, seat=150, flounder=150, fishorange=120, fishteal=120, fishyellow=120, dirt=225)
METAL = dict(steel=195, gold=170, iron=150)
CLEAN = {'amber', 'redlight', 'lamp', 'stopword', 'white2', 'lens', 'paint', 'mouth', 'tongue', 'dark', 'belly', 'sky'}
CLOTH = {'cloth', 'canvas', 'brolly', 'seat', 'paper', 'tickets'}
SMALL_SIGNS = {'plate', 'askme', 'guide', 'chevron', 'nine', 'resting', 'check', 'hazard'}


def colour(c):
    return '#' + COLOUR.get(c, c)


class Board:
    """A drawing board, 1000 units wide."""

    def __init__(self, w, h, base, seed):
        self.k, self.w, self.h = 2 * w / 1000, w, h
        self.image = Image.new('RGB', (w * 2, h * 2), colour(base))
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c, turn=0):
        """Words in the game's own font, squeezed into width x height around a middle."""
        f = ImageFont.truetype(FONT, 300)
        l, t, r, b = f.getbbox(words)
        mask = Image.new('L', (r - l, b - t))
        ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
        mask = mask.resize((max(1, int(width * self.k)), max(1, int(height * self.k))), Image.LANCZOS)
        if turn: mask = mask.rotate(turn, Image.BICUBIC, expand=True)
        w, h = mask.size
        self.image.paste(colour(c), (int(x * self.k - w / 2), int(y * self.k - h / 2), int(x * self.k - w / 2) + w, int(y * self.k - h / 2) + h), mask)

    def box(self, x0, y0, x1, y1, c, r=0):
        self.draw.rounded_rectangle([q * self.k for q in (x0, y0, x1, y1)], r * self.k, fill=colour(c))

    def oval(self, x, y, r, c, ry=None):
        ry = ry or r
        self.draw.ellipse([q * self.k for q in (x - r, y - ry, x + r, y + ry)], colour(c))

    def shape(self, points, c):
        self.draw.polygon([(x * self.k, y * self.k) for x, y in points], colour(c))

    def line(self, points, c, w):
        self.draw.line([(x * self.k, y * self.k) for x, y in points], colour(c), max(1, int(w * self.k)), joint='curve')

    def frame(self, *rings):
        tall = 1000 * self.h / self.w
        for inset, r, c in rings: self.box(inset, inset, 1000 - inset, tall - inset, c, r)

    def grain(self, tones, lying=False, n=60):
        tall = 1000 * self.h / self.w
        for _ in range(n):
            p, w = self.random.uniform(0, 8), self.random.randint(2, 8)
            if lying:
                y = self.random.uniform(0, tall)
                self.line([(x, y + 5 * sin(x / 120 + p)) for x in range(0, 1010, 20)], self.random.choice(tones), w * .5)
            else:
                x = self.random.uniform(0, 1000)
                self.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, int(tall) + 10, 10)], self.random.choice(tones), w)

    def splat(self, x, y, r, c, squash=1.):
        """A round spot with a wobbly edge."""
        a, b = self.random.uniform(0, 7), self.random.uniform(0, 7)
        self.shape([(x + r * (1 + .13 * sin(3 * t + a) + .08 * sin(5 * t + b)) * cos(t), y + r * squash * (1 + .13 * sin(3 * t + a) + .08 * sin(5 * t + b)) * sin(t)) for t in [tau * i / 26 for i in range(26)]], c)


def fish(b, x, y, r, c, eye=True):
    b.shape([(x - r * .8, y), (x - r * 1.7, y - r * .7), (x - r * 1.7, y + r * .7)], c)
    b.oval(x, y, r, c, r * .68)
    if eye: b.oval(x + r * .5, y - r * .14, r * .20, 'white'); b.oval(x + r * .55, y - r * .14, r * .10, 'dark')


# ---------------------------------------------------------------- the small tiles

def tile_art(b, name):
    q = b.random.uniform
    if name in ('wood', 'bark'): b.grain(['8f4b23', 'a95c30', 'c07b48', 'b87040'] if name == 'wood' else ['634022', '8a6140', '5a3a20'], n=70)
    if name == 'cream' or name == 'navy' or name == 'orange': b.grain({'cream': ['e9d6ad', 'fbf0d4', 'e2cc9f'], 'navy': ['1a2b47', '293f63', '182742'], 'orange': ['dd6f18', 'f68d38', 'd3680f']}[name], n=34)
    if name == 'soil':
        for _ in range(260): b.oval(q(0, 1000), q(0, 1000), q(6, 22), b.random.choice(['58371f', '7d5535', '8b6240', '4c2f1b']))
    if name in ('grass', 'leaf'):
        for _ in range(260):
            x, y = q(0, 1000), q(0, 1000)
            b.line([(x, y), (x + q(-25, 25), y - q(30, 80))], b.random.choice(['5f9433', '7fb24a', '8abf52', '568a2e'] if name == 'grass' else ['3f7d2b', '5aa03f', '47882f']), q(6, 14))
    if name in ('concrete', 'stone', 'road'):
        tones = dict(concrete=['a8a293', 'c8c2b3', '9b9586'], stone=['c0b59d', 'dbd2be', 'b3a88f'], road=['3a414b', '4d5560', '353b44'])[name]
        for _ in range(420): b.oval(q(0, 1000), q(0, 1000), q(2, 9), b.random.choice(tones))
    if name == 'dirt':
        for _ in range(200): b.oval(q(0, 1000), q(0, 1000), q(3, 10), b.random.choice(['c4a478', 'dfc49c']))
    if name == 'kerb': b.box(500, 0, 1000, 1000, 'navy')
    if name == 'canvas':
        b.box(0, 0, 500, 1000, 'cream')
    if name == 'cloth':
        for k in range(0, 1000, 22): b.line([(k, 0), (k, 1000)], '0b6341', 5)
    if name == 'seat':
        for k in range(0, 1000, 125): b.line([(0, k), (1000, k)], '127a76', 12)
    if name == 'tire':
        for k in range(0, 1000, 100): b.box(0, k, 1000, k + 44, '2b323b')
    if name == 'hazard':
        for x in range(-1000, 1400, 250): b.shape([(x, 1000), (x + 1000, 0), (x + 1125, 0), (x + 125, 1000)], 'rub')
    if name == 'check':
        for i in range(8):
            for j in range(2): (i + j) % 2 and b.box(i * 125, j * 500, i * 125 + 125, j * 500 + 500, 'navy')
    if name == 'plate':
        b.frame((8, 84, 'navy'), (24, 74, 'white'), (52, 54, 'green'))
        b.text(500, 350, '14', 480, 430, 'white'); b.text(500, 780, 'NORBERT', 800, 190, 'yellow')
        for x in (96, 904):
            for y in (96, 904): b.oval(x, y, 21, 'navy'); b.oval(x, y, 14, 'steel')
    if name == 'askme':
        b.oval(500, 500, 500, 'navy'); b.oval(500, 500, 460, 'yellow'); b.text(500, 330, 'ASK', 560, 270, 'navy'); b.text(500, 670, 'ME', 460, 270, 'red')
    if name == 'guide':
        b.text(500, 260, 'OFFICIAL', 640, 130, 'white'); b.text(500, 480, 'TOURIST', 860, 220, 'yellow'); b.text(500, 740, 'GUIDE', 700, 220, 'yellow')
    if name == 'tickets':                                                             # one ticket. The roll repeats it
        b.box(0, 0, 1000, 60, 'orange'); b.box(0, 940, 1000, 1000, 'orange')
        b.text(500, 330, 'ADMIT', 640, 260, 'navy'); b.text(500, 670, 'ONE MORE', 760, 230, 'red')
        for y in range(40, 1000, 115): b.oval(0, y, 32, 'c98f3c'); b.oval(1000, y, 32, 'c98f3c')
    if name == 'chevron':                                                             # the blue arrow of a roundabout
        b.frame((0, 0, 'white'), (46, 30, 'blue'))
        for x in (170, 460): b.shape([(x, 170), (x + 170, 170), (x + 400, 500), (x + 170, 830), (x, 830), (x + 230, 500)], 'white')
    if name == 'nine':
        b.frame((0, 0, 'green'), (50, 60, 'white')); b.oval(500, 440, 330, 'green'); b.text(500, 440, '9', 300, 420, 'yellow'); b.text(500, 870, 'BUS STOP', 760, 120, 'navy')
    if name == 'resting':                                                             # he never admits it
        b.frame((0, 0, 'navy'), (26, 40, 'cream')); b.text(500, 240, 'NOT LOST.', 840, 210, 'red'); b.text(500, 520, 'JUST', 480, 200, 'navy'); b.text(500, 780, 'RESTING.', 820, 200, 'navy')
    if name == 'stopword':
        b.oval(500, 500, 470, 'ff5a45'); b.oval(500, 500, 430, 'e0261c'); b.text(500, 500, 'STOP', 700, 290, 'white')
    if name == 'lens':
        for r, c in ((500, '4f97ad'), (400, '6fbdd2'), (270, '9fe0ee')): b.oval(500, 500, r, c)
        b.oval(360, 340, 90, 'white')
    if name in ('slate',):
        for _ in range(60): b.splat(q(0, 1000), q(0, 1000), q(10, 38), b.random.choice(['5b7285', '4c6275', '829aab']))
    if name in ('fishorange', 'fishteal', 'fishyellow'):
        for x in range(120, 1000, 260): b.box(x, 0, x + 70, 1000, 'white')
    if name == 'flounder':
        for _ in range(70): b.splat(q(0, 1000), q(0, 1000), q(14, 46), b.random.choice(['b08450', 'd8b07c', '9c7142']))


# ---------------------------------------------------------------- what you read

LINES = dict(water='WATER TANK', tank='TANK (NOT THIS WAY)', toilet='LAST TOILET 400 KM', parking='FREE PARKING', shortcut='SHORTCUT (LONG)', beach='QUIET BEACH', still='STILL THERE?', mum='YOUR MUM', here='HERE',
             wide='WIDE LOADS THIS WAY', rush='RUSH HOUR', left='9 LEFT')
PAINT = dict(water=('green', 'white'), tank=('cream', 'navy'), toilet=('navy', 'cream'), parking=('orange', 'cream'), shortcut=('cream', 'red'), beach=('navy', 'yellow'), still=('orange', 'navy'), mum=('cream', 'navy'),
             here=('navy', 'cream'), wide=('green', 'white'), rush=('navy', 'yellow'), left=('dark', 'amber'))
FILL = dict(water=(.90, .60), tank=(.93, .52), toilet=(.93, .52), parking=(.90, .58), shortcut=(.90, .56), beach=(.90, .56), still=(.88, .56), mum=(.86, .58), here=(.62, .60), wide=(.84, .56), rush=(.84, .62), left=(.80, .66))


def sign_art(b, name):
    q, tall = b.random.uniform, 1000 * b.h / b.w
    if name in LINES:
        base, ink = PAINT[name]
        if base in ('cream', 'navy', 'orange'):
            b.grain({'cream': ['e9d6ad', 'fbf0d4', 'e2cc9f'], 'navy': ['1a2b47', '293f63', '182742'], 'orange': ['dd6f18', 'f68d38', 'd3680f']}[base], True, 34)
            for y in (tall / 3, tall * 2 / 3): b.line([(0, y + q(-6, 6)), (1000, y + q(-6, 6))], {'cream': 'c4ab7c', 'navy': '13203a', 'orange': 'a95310'}[base], 1.6)     # planks
        w, h = FILL[name]
        b.text(500, tall / 2, LINES[name], 1000 * w, tall * h, ink)
        if name == 'left':
            for y in np.arange(0, tall, 6): b.line([(0, y), (1000, y)], 'dark', 1.4)
            for x in np.arange(0, 1000, 6): b.line([(x, 0), (x, tall)], 'dark', 1.4)
    if name in ('hide_body', 'hide_head'):
        # left edge: the middle of his belly. Right edge: the middle of his back
        head = name == 'hide_head'
        for _ in range(500):
            x, y = q(0, 1000), q(0, tall)
            b.splat(x, y, q(10, 50), b.random.choice(['687f91', '7a92a3', '6e8698']))
        edge = lambda y: (300 + 26 * sin(y / 62) + 14 * sin(y / 23 + 1)) if not head else ((330 + 22 * sin(y / 50)) * max(0, min(1, (y - tall * .44) / (tall * .16))) ** .5)
        b.shape([(0, 0)] + [(edge(y), y) for y in np.arange(0, tall + 5, 5)] + [(0, tall)], 'c5cbc6')
        b.shape([(0, 0)] + [(max(0, edge(y) - 20), y) for y in np.arange(0, tall + 5, 5)] + [(0, tall)], 'belly')
        for _ in range(520 if not head else 330):                                    # his spots: small near the belly, big and close together on his back
            x, y = q(0, 1000), q(0, tall)
            d = (x - edge(y)) / 1000
            if d < .03 or q(0, 1) > .35 + d: continue
            b.splat(x, y, q(5, 12) + 20 * d * q(.4, 1), b.random.choice(['3d5163', '34475a', '4a5f72']))
    if name == 'timetable':
        b.frame((0, 0, 'navy'), (18, 26, 'white')); b.box(18, 18, 982, 190, 'green', 26); b.box(18, 120, 982, 190, 'green')
        b.text(330, 105, 'NUMBER 9', 520, 100, 'white'); b.text(815, 105, 'DAILY*', 250, 70, 'yellow')
        for i, (a, c) in enumerate((('08:00', 'LEFT'), ('09:00', 'ALSO LEFT'), ('10:15', 'SOON'), ('11:30', 'SOONER'), ('12:00', 'LUNCH'), ('??:??', 'MAYBE'))):
            y = 262 + i * 104
            b.text(170, y, a, 200, 62, 'navy'); b.text(600, y, c, 60 * len(c), 62, 'navy')
            b.line([(50, y + 52), (950, y + 52)], 'cfc8b6', 4)
            b.line([(48, y + q(-18, 18)), (360, y + q(-14, 14)), (640, y + q(-14, 14)), (940, y + q(-18, 18))], 'red', 15)
        b.text(500, 915, '*NOT TODAY', 560, 66, 'red')
    if name == 'chart':                                                               # his map. It only knows one road
        b.box(0, 0, 1000, 1000, 'bfe0ea')
        b.shape([(80, 60), (420, 30), (700, 110), (950, 80), (930, 420), (970, 700), (800, 950), (420, 900), (120, 960), (40, 640), (110, 380)], 'f2dfae')
        b.shape([(560, 160), (840, 200), (850, 400), (640, 420)], '9cc46a'); b.shape([(130, 620), (330, 600), (360, 820), (170, 840)], '9cc46a')
        way = [(150, 150), (420, 210), (330, 380), (160, 430), (260, 560), (520, 500), (640, 640), (500, 760), (700, 860), (860, 700), (760, 560)]
        b.line(way, 'white', 46); b.line(way, 'red', 22)
        b.oval(500, 500, 120, 'white'); b.text(500, 500, '?', 90, 170, 'red')
        for x, y in ((150, 150), (760, 560)): b.line([(x - 40, y - 40), (x + 40, y + 40)], 'navy', 20); b.line([(x - 40, y + 40), (x + 40, y - 40)], 'navy', 20)
        b.text(700, 300, 'HERE', 170, 60, 'navy'); b.text(250, 720, 'OR HERE', 180, 46, 'navy'); b.text(300, 270, 'LEFT', 130, 50, 'blue')
        for x in (250, 500, 750): b.line([(x, 0), (x, 1000)], 'cdb98a', 5)
        b.line([(0, 500), (1000, 500)], 'cdb98a', 5)
    if name == 'postcards':                                                           # nine views, all of the same car park
        b.box(0, 0, 1000, 1000, 'white')
        for i in range(3):
            for j in range(3):
                x, y, k = 14 + i * 330, 14 + j * 330, i + 3 * j
                b.box(x, y, x + 306, y + 306, ['8fcdea', 'f8b46a', '8fcdea', 'f5c56b', '2aa79f', 'f8b46a', '8fcdea', 'd93a2b', '203454'][k])
                b.box(x, y + 190, x + 306, y + 306, ['f2dfae', 'e7c98d'][k % 2])
                if k in (0, 5): b.oval(x + 230, y + 80, 40, 'yellow'); b.line([(x + 90, y + 230), (x + 104, y + 90)], 'wood', 16); [b.line([(x + 104, y + 90), (x + 104 + 80 * cos(t), y + 100 + 50 * sin(t))], 'leaf', 16) for t in (.3, -.5, pi - .3, pi + .5)]
                if k in (1, 6): b.box(x + 60, y + 120, x + 150, y + 210, 'red'); b.box(x + 170, y + 100, x + 250, y + 210, 'blue'); b.text(x + 153, y + 60, 'P', 60, 70, 'navy')
                if k == 2: fish(b, x + 165, y + 120, 74, 'orange')
                if k == 3: b.text(x + 153, y + 95, 'WISH', 220, 70, 'navy'); b.text(x + 153, y + 175, 'YOU WERE', 240, 50, 'navy'); b.text(x + 153, y + 245, 'LEFT', 180, 70, 'red')
                if k == 4: b.shape([(x + 40, y + 200), (x + 153, y + 50), (x + 266, y + 200)], 'white'); b.shape([(x + 110, y + 108), (x + 153, y + 50), (x + 196, y + 108)], 'slate')
                if k == 7: b.text(x + 153, y + 110, 'NICE', 210, 80, 'white'); b.text(x + 153, y + 230, 'BUCKET', 220, 60, 'navy')
                if k == 8: b.oval(x + 220, y + 80, 34, 'cream'); b.box(x + 60, y + 140, x + 240, y + 210, 'orange', 20); b.oval(x + 100, y + 215, 24, 'dark'); b.oval(x + 200, y + 215, 24, 'dark')
    if name == 'clock':
        b.box(0, 0, 1000, 1000, 'navy'); b.oval(500, 500, 496, 'gold'); b.oval(500, 500, 450, 'fffaf0')
        for i, n in enumerate((12, 1, 2, 4, 3, 5, 6, 7, 9, 8, 10, 11)):                # nobody has noticed yet
            a = tau * i / 12
            b.text(500 + 345 * sin(a), 500 - 345 * cos(a), str(n), 62 if n < 10 else 104, 92, 'navy')
        for i in range(60):
            a = tau * i / 60
            b.line([(500 + 436 * sin(a), 500 - 436 * cos(a)), (500 + (410 if i % 5 else 396) * sin(a), 500 - (410 if i % 5 else 396) * cos(a))], 'navy', 6 if i % 5 else 14)


# ---------------------------------------------------------------- brush marks, chips, sun and salt

def finish(image, w, h, name, seed, kind):
    """kind: clean, cloth, hide, sign or paint. Returns the colour and the roughness/metal picture."""
    rnd = np.random.RandomState(seed)

    def noise(a, c):
        return np.asarray(Image.fromarray(rnd.normal(size=(c, a)).astype('f')).resize((w, h), Image.BICUBIC))
    a = np.asarray(image.resize((w, h), Image.LANCZOS)).astype('f')
    f = max(1, w // 512)
    y = np.linspace(0, 1, h, dtype='f')[:, None] * np.ones((1, w), 'f')
    broad, mid, small, fine = noise(8, 8), noise(60 * f, 60 * h // w * f + 1), noise(300 * f, 300 * h // w * f + 1), noise(w, h)
    rough = ROUGH.get(name, 125) + 8 * mid + 6 * broad
    if kind == 'clean': a = a * (1 + .014 * broad + .008 * mid + .006 * fine)[:, :, None]
    elif kind == 'cloth': a = a * (1 + .04 * broad + .03 * mid + .03 * small + .02 * fine)[:, :, None]
    elif kind == 'hide': a = a * (1 + .035 * broad + .025 * mid + .018 * small + .008 * fine)[:, :, None]
    else:
        streak = noise(225, 8)
        soft = .55 if kind == 'sign' else 1
        edge = np.exp(-np.minimum(y, 1 - y) * 24)
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * soft - (.16 * edge + .13 * drip) * soft * soft)[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * .9 - 1.5) * 4, 0, 1) * (.45 if kind == 'sign' else .6)
        if name not in ('rub', 'road', 'soil', 'tire', 'leaf', 'grass', 'tusk', 'concrete', 'stone', 'dirt'):
            under = (112, 78, 48) if name in ('cream', 'white', 'tank', 'shortcut', 'mum', 'nine', 'resting', 'timetable') else (208, 178, 128)
            if name in ('steel', 'iron', 'rail', 'green'): under = (150, 86, 48)
            a += (np.array(under, 'f') - a) * chips[:, :, None]
            rough = rough + 40 * chips
        if name == 'tusk': a = a * (1 - .10 * np.clip(noise(5, 60), 0, 1.5))[:, :, None]
        if name == 'iron': a += (np.array((150, 78, 40), 'f') - a) * np.clip(mid * .6 + small * .35 + broad * .3 - .45, 0, .8)[:, :, None]
    u8 = lambda q: Image.fromarray(np.clip(q, 0, 255).astype('uint8'))
    return u8(a), u8(np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2))


def one(job):
    where, name, i = job
    if where == 'tile':
        b = Board(S, S, name, 40 + i)
        tile_art(b, name)
        kind = 'clean' if name in CLEAN else 'cloth' if name in CLOTH else 'hide' if name in ('slate', 'slatedark', 'flounder', 'fishorange', 'fishteal', 'fishyellow') else 'sign' if name in SMALL_SIGNS else 'paint'
        return job, finish(b.image, S, S, name, 700 + i, kind)
    x0, y0, x1, y1 = SIGNS[name]
    b = Board(x1 - x0, y1 - y0, PAINT[name][0] if name in PAINT else 'slate' if name.startswith('hide') else 'white', 60 + i)
    sign_art(b, name)
    return job, finish(b.image, x1 - x0, y1 - y0, name, 900 + i, 'hide' if name.startswith('hide') else 'clean' if name == 'left' else 'cloth' if name in ('chart', 'postcards') else 'sign')


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    paint, orm, signs = Image.new('RGB', (4096, 4096)), Image.new('RGB', (4096, 4096)), Image.new('RGB', (4096, 4096))
    jobs = [('sign', n, i) for i, n in enumerate(SIGNS)] + [('tile', n, i) for i, n in enumerate(NAMES)]
    with Pool(4) as pool:
        for (where, name, i), (c, o) in pool.imap_unordered(one, jobs):
            if where == 'tile': paint.paste(c, (i % GRID * S, i // GRID * S)); orm.paste(o, (i % GRID * S, i // GRID * S))
            else: signs.paste(c, SIGNS[name][:2])
    paint.save(HERE + '/maps/Norbert_Paint.png')
    signs.save(HERE + '/maps/Norbert_Signs.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Norbert_ORM.png')
    paint.resize((1200, 1200)).save(HOME + '/work/paint.png'); signs.resize((1400, 1400)).save(HOME + '/work/signs.png')
