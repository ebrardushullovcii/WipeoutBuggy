"""Paints the colour map and the roughness/metal map: python paint.py -> maps/Frankenfridge_*.png
The enamel recipe is the one of the freezer and the lightning tower: brushed colour, darker edges, a little rust and chipped paint. Needs Pillow and NumPy."""
import os
import random
from math import *
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES, SIGNS, cell

HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../../screens/fonts/BowlbyOne-Regular.ttf'
CELL = 512
# the colours of Brain Freeze and Livewire
PAL = dict(aqua='18adaa', mint='53e2cc', navy='1e3359', rub='141f2b', ivory='fff4da', red='f33530', berry='ca2952', orange='ff9324', tang='fd7422', gold='d89340', steel='acc9d6', copper='cf6b35',
           violet='6236b8', plum='3b2668', yellow='e6b000', deep='17608f', wood='bd6333', rope='dbb974', snow='ddefff', white='f4fdff', ice='4fdefa', frost='9af9ff', sky='51bbe7', stitch='0d1420',
           inside='cfeaf2', arc='8f08ff', spark='fbf4ff', warm='ffd978', leather='7a3f24', water='06a6ea', cobalt='267de1', cheek='ff8f8a',
           plate='1e3359', drawing='fffaf0', todo='ffe36b', caution='ffc81f', bump='fff4da', volts='132d43', beanie='ffc348', dial='fff4da')
ROUGH = dict(aqua=80, mint=80, navy=109, rub=185, ivory=95, red=85, berry=104, orange=78, tang=80, gold=90, steel=83, copper=78, violet=80, plum=95, yellow=78, deep=90, wood=180, rope=186, snow=165, white=150, ice=50, frost=50,
             sky=63, stitch=210, inside=70, arc=120, spark=120, warm=120, leather=190, water=30, cobalt=59, cheek=95, plate=88, drawing=215, todo=215, caution=90, bump=95, volts=110, beanie=90, dial=85)
METAL = dict(aqua=51, mint=40, navy=90, red=42, orange=37, tang=30, gold=176, steel=205, copper=190, violet=48, plum=50, yellow=90, deep=70, cobalt=40, plate=40)
WORN = {'aqua', 'mint', 'navy', 'ivory', 'red', 'orange', 'tang', 'gold', 'steel', 'copper', 'violet', 'plum', 'yellow', 'deep'}      # only these rust and chip
BOLT = [(.18, -.98), (-.56, .13), (-.08, .13), (-.3, .98), (.6, -.22), (.1, -.22), (.52, -.98)]


def paint(i):
    name = NAMES[i]; S = CELL * cell(name)[2]; rng = random.Random(70 + i); rs = np.random.RandomState(300 + i); C = lambda c: '#' + PAL.get(c, c)
    noise = lambda w, h: np.array(Image.fromarray(rs.normal(size=(h, w)).astype('f')).resize((S, S), Image.Resampling.BICUBIC))
    Y, X = np.indices((S, S)) / S; im = Image.new('RGB', (S * 2, S * 2), C(name)); d = ImageDraw.Draw(im); K = S * 2 / 1000

    def text(x, y, t, w, h, c, turn=0):
        f = ImageFont.truetype(FONT, 300); l, tt, r, b = f.getbbox(t); g = Image.new('L', (r - l, b - tt)); ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255)
        g = g.resize((int(w * K), int(h * K)), Image.Resampling.LANCZOS).rotate(turn, Image.Resampling.BICUBIC, expand=True); x, y = int(x * K - g.width / 2), int(y * K - g.height / 2); im.paste(C(c), (x, y, x + g.width, y + g.height), g)
    rr = lambda a, b, c, e, r, col: d.rounded_rectangle([k * K for k in (a, b, c, e)], r * K, fill=C(col))
    line = lambda p, c, w: d.line([(a * K, b * K) for a, b in p], C(c), max(1, int(w * K)), joint='curve')
    oval = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], C(c))
    poly = lambda p, c: d.polygon([(a * K, b * K) for a, b in p], C(c))
    bolt = lambda x, y, r, c: poly([(x + a * r, y + b * r) for a, b in BOLT], c)

    def frame(*colours):
        for a, c in zip((0, 16, 42), colours): rr(a, a, 1000 - a, 1000 - a, 90 - a, c)

    def crayon(p, c, w):                                # a shaky line, drawn twice, like a child does
        for _ in range(3): line([(x + rng.uniform(-5, 5), y + rng.uniform(-5, 5)) for x, y in p], c, w * rng.uniform(.5, .9))

    def scribble(x0, y0, x1, y1, c, w=13):
        n = int((y1 - y0) / 13); crayon([((x0 if k % 2 else x1) + rng.uniform(-12, 12), y0 + k * 13) for k in range(n)], c, w)

    if name == 'plate':                                 # half of each tower's own sign, sewn together
        frame('navy', 'ivory', 'aqua'); seam = [(560, 0), (500, 130), (556, 260), (478, 400), (545, 540), (470, 680), (530, 800), (470, 1000)]
        half = Image.new('L', im.size, 0); ImageDraw.Draw(half).polygon([(a * K, b * K) for a, b in seam] + [(2000, 2000), (2000, 0)], fill=255); left = im.copy()
        d = ImageDraw.Draw(left); im_ = im; im = left; text(270, 370, '02', 400, 460, 'ivory'); text(285, 755, 'FRANKEN', 385, 135, 'ivory'); left = im
        im = Image.new('RGB', im.size); d = ImageDraw.Draw(im); frame('navy', 'ivory', 'violet'); text(740, 370, '04', 400, 460, 'ivory'); text(715, 755, 'FRIDGE', 370, 135, 'yellow'); im = Image.composite(im, left, half); d = ImageDraw.Draw(im)
        line(seam, 'stitch', 15)
        for (a, b), (c, e) in zip(seam, seam[1:]):
            for t in (.25, .7): x, y = a + (c - a) * t, b + (e - b) * t; line([(x - 40, y - 14), (x + 40, y + 14)], 'stitch', 15)
    if name == 'drawing':                               # what he thinks he looks like
        rr(0, 0, 1000, 1000, 0, 'fffaf0'); scribble(60, 850, 940, 950, '58b548', 16)
        scribble(330, 420, 500, 690, '18adaa'); scribble(505, 420, 670, 690, '6236b8'); crayon([(320, 410), (680, 410), (680, 700), (320, 700), (320, 410)], 'stitch', 13)
        scribble(360, 235, 500, 380, '1e3359'); scribble(505, 235, 640, 380, 'e6b000'); crayon([(350, 225), (650, 225), (650, 390), (350, 390), (350, 225)], 'stitch', 13)
        for x in (430, 580): oval(x, 295, 34, 34, 'fffaf0'); crayon([(x + 34 * cos(a / 3), 295 + 34 * sin(a / 3)) for a in range(20)], 'stitch', 9); oval(x, 298, 13, 13, 'stitch')
        crayon([(410, 345), (450, 366), (540, 368), (610, 335)], 'red', 14)
        for s in (-1, 1): crayon([(500 + s * 180, 470), (500 + s * 290, 400), (500 + s * 330, 440)], 'navy' if s < 0 else 'e6b000', 24); crayon([(500 + s * 90, 700), (500 + s * 130, 850)], 'tang' if s < 0 else 'cf6b35', 26)
        for x in (130, 870): crayon([(x + 62 * cos(a / 3), 800 + 62 * sin(a / 3)) for a in range(20)], 'cobalt', 13); crayon([(x + 42 * cos(a / 3), 695 + 42 * sin(a / 3)) for a in range(20)], 'cobalt', 13); crayon([(x - 24, 700), (x, 716), (x + 24, 700)], 'red', 10)
        poly([(850, 190), (790, 130), (800, 80), (850, 100), (900, 80), (910, 130)], 'red'); oval(140, 140, 62, 62, 'ffc81f'); [crayon([(140 + 80 * cos(a), 140 + 80 * sin(a)), (140 + 125 * cos(a), 140 + 125 * sin(a))], 'ffc81f', 14) for a in [k * tau / 9 for k in range(9)]]
        text(480, 105, 'ME', 170, 100, 'red', 5)
    if name == 'todo':
        rr(0, 0, 1000, 1000, 0, 'todo'); text(500, 130, 'TO DO', 520, 140, 'navy', 1)
        for k, (t, w, done) in enumerate((('WAKE UP', 520, 1), ('COFFEE', 440, 1), ('DEFROST', 510, 0), ('HUGS!', 390, 0))):
            y = 330 + k * 180; line([(90, y - 45), (180, y - 45), (180, y + 45), (90, y + 45), (90, y - 45)], 'navy', 13); text(250 + w / 2, y, t, w, 105, 'red' if k == 3 else 'navy')
            if done: line([(95, y - 10), (135, y + 35), (215, y - 85)], 'red', 22)
    if name == 'caution':
        frame('navy', 'navy', 'caution'); text(500, 165, 'CAUTION', 780, 170, 'navy'); text(500, 850, 'DEFROSTING', 830, 140, 'red')
        poly([(330, 690), (400, 420), (600, 420), (670, 690)], 'navy'); rr(385, 330, 615, 540, 50, 'navy')      # a fridge on the way down
        for x in (445, 555): oval(x, 420, 30, 30, 'caution')
        line([(440, 505), (500, 480), (560, 505)], 'caution', 16)
        for x, y in ((250, 420), (300, 540), (750, 420), (700, 540)): poly([(x, y - 60), (x + 30, y + 5), (x - 30, y + 5)], 'cobalt'); oval(x, y + 12, 30, 30, 'cobalt')
        oval(500, 710, 330, 45, 'cobalt')
    if name == 'bump':
        frame('navy', 'red', 'ivory'); text(500, 215, 'PLEASE', 520, 135, 'navy'); text(500, 440, 'DO NOT', 640, 190, 'red'); text(500, 690, 'BUMP', 760, 230, 'red'); text(500, 880, 'THEY JUST FELL ASLEEP', 800, 66, 'navy')
    if name == 'volts':
        rr(0, 0, 1000, 1000, 80, 'volts')
        for y in (20, 890):
            for x in range(-250, 1200, 156): poly([(x, y), (x + 90, y + 90), (x + 176, y + 90), (x + 86, y)], 'yellow')
        text(500, 250, 'HIGH', 520, 160, 'ivory'); text(500, 750, 'VOLTAGE', 760, 160, 'yellow'); bolt(500, 495, 165, 'yellow'); text(210, 500, 'VERY', 230, 90, 'ivory', 8); text(790, 500, 'AWAKE', 260, 90, 'ivory', -8)
    if name == 'beanie': oval(500, 500, 495, 495, 'navy'); oval(500, 500, 440, 440, 'beanie'); text(500, 500, '02', 740, 520, 'navy')
    if name == 'dial':
        oval(500, 500, 498, 498, 'navy'); oval(500, 500, 460, 460, 'dial')
        box = [q * K for q in (165, 165, 835, 835)]
        for a, b, c in ((150, 205, 'cobalt'), (208, 262, 'aqua'), (265, 318, 'yellow'), (321, 392, 'red')): d.arc(box, a, b, C(c), int(62 * K))
        for k, (t, w, a) in enumerate((('OFF', 120, 177), ('COLD', 150, 235), ('BRRR', 150, 292))): text(500 + 395 * cos(radians(a)), 500 + 395 * sin(radians(a)), t, w, 62, 'navy', -a - 90 if a > 180 else 90)
        text(500, 730, "IT'S ALIVE!", 520, 110, 'red')
    if name == 'wood':
        for _ in range(60):
            x, ph = rng.uniform(0, 1000), rng.random() * 8; line([(x + 6 * sin(y / 108 + ph), y) for y in range(0, 1010, 10)], rng.choice(['9c4823', 'b76233', 'c8773e']), rng.randint(2, 7))
    if name == 'rope':
        for j in range(-40, 80): line([(j * 34, 0), (j * 34 - 740, 1000)], 'ae7842', 7)
    if name == 'water':
        for _ in range(60): x, y, r = rng.uniform(0, 1000), rng.uniform(0, 1000), rng.uniform(10, 60); d.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], 90, 278, '#82dcff', int(5 * K))
    if name in ('ice', 'frost', 'sky'):
        for _ in range(60): x, y = rng.uniform(0, 1000), rng.uniform(0, 1000); poly([(x, y), (x + rng.uniform(5, 40), y + rng.uniform(-70, 100)), (x + rng.uniform(20, 55), y + rng.uniform(20, 90))], rng.choice(['ice', 'frost', 'sky']))
    im = im.resize((S, S), Image.Resampling.LANCZOS)
    n, f, g, fine, s = noise(9, 9), noise(70, 70), noise(420, 420), noise(S, S), noise(225, 8)
    ed = np.minimum(Y, 1 - Y); edge = np.exp(-ed * 24); drip = np.clip((s * .51 + f * .1 + .2) * np.exp(-Y * 3), 0, 1); mass = n * .036 + f * .029 + g * .02 + fine * .014 + .02 * s; soft = name not in WORN
    if soft: mass = mass * .55
    if name == 'wood': mass = mass + noise(292, 4) * .07 + noise(48, 3) * .1
    if name == 'leather': mass = mass + .07 * n + .05 * g
    if name in ('ice', 'frost', 'sky'): mass = mass + .30 * (.5 - Y) + .05 * f
    if name in ('snow', 'white'): mass = mass + .10 * (.5 - Y) + .02 * f
    wear = g * .46 + fine * .18 + f * .36 + n * .15; rust = np.clip((wear + edge * 1.3 + drip * .6 - 1.95) * 2, 0, 1) * (not soft); chips = np.clip((wear + edge * 1.05 - 1.9) * 4, 0, 1) * (not soft)
    if name in SIGNS: edge, drip = edge * 0, drip * 0
    a = np.array(im).astype('f')
    if name in ('arc', 'spark', 'warm'): a *= (1 + .03 * n)[:, :, None]
    else:
        a *= (1 + mass - edge * (.07 if soft else .20) - (.03 if soft else .16) * drip)[:, :, None]; a += (np.array([154, 65, 30]) - a) * rust[:, :, None]; a += (np.array([212, 203, 170]) - a) * chips[:, :, None]
    o = np.stack([255 + 0 * n, ROUGH[name] + 10 * f + 7 * n + 60 * rust + fine * 5, METAL.get(name, 0) + chips * 30], 2)
    u8 = lambda q: Image.fromarray(np.clip(q, 0, 255).astype('uint8')); return i, u8(a), u8(o)


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True); os.makedirs(HERE + '/work', exist_ok=True); A = Image.new('RGB', (GRID * CELL, GRID * CELL)); O = Image.new('RGB', A.size)
    with Pool(4) as p:
        for i, a, o in p.imap_unordered(paint, range(len(NAMES))): c, r, _ = cell(NAMES[i]); A.paste(a, (c * CELL, r * CELL)); O.paste(o, (c * CELL, r * CELL))
    A.save(HERE + '/maps/Frankenfridge_Paint.png'); O.resize((GRID * CELL // 2,) * 2, Image.Resampling.BILINEAR).save(HERE + '/maps/Frankenfridge_ORM.png'); A.resize((1400, 1400)).save(HERE + '/work/map.png')
