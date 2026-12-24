"""Paints the coaches' color map and its roughness/metal map: python paint.py    Needs Pillow and NumPy, and Kicker's own map from maps.py. The lettering is the game's own font."""
import os
import random
import sys
from math import *

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from tiles import *

FONT = HERE + '/../../../screens/fonts/BowlbyOne-Regular.ttf'; K = 3; HERS = {'bluecloth': 35, 'blueleg': 31, 'bluedark': 4, 'limecloth': 35}     # which of her 6 x 6 paints
PAL = dict(fur='c67a40', handwood='c98a4e', cream='fff0c6', navy='1d3049', white='fffaf0', orange='ff8420', gold='f2a600', coral='f0502e', teal='109d9e', rub='141f2b', steel='9fb7b9', towel='fff8ea', lime='8ccb12', blue='7ea9f2', chalkboard='23453b', wood='ab6a36', red='f04b26',
           yellow='ffd02e', bone='efe6d2', cooler='ff8420', water='5cc4f2', flash='fff2c0', strap='2b7fd0', green='86b929')
ROUGH = dict(fur=150, handwood=110, white=70, gold=72, steel=83, towel=240, rub=170, chalkboard=215, wood=150, water=40, coral=90, cooler=95, red=100, yellow=100, blue=130, lime=130)
METAL = dict(gold=190, steel=205)
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)); hx = lambda c: '#' + PAL.get(c, c)
mix = lambda a, b, t: '%02x%02x%02x' % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(PAL.get(a, a)), rgb(PAL.get(b, b))))


def dyed(name):
    """her tracksuit with every fold and stitch, only the green has become powder blue"""
    out = []
    for kind in ('Enamel', 'ORM'):
        im = Image.open(HERE + '/maps/Kicker_%s.png' % kind).convert('RGB'); s = im.width / 6; c, r = HERS[name] % 6, HERS[name] // 6; out.append(np.asarray(im.crop([round(q * s) for q in (c, r, c + 1, r + 1)]).resize((512, 512), Image.Resampling.LANCZOS)).astype('f'))
    a, orm = out
    if name != 'limecloth':
        want = np.array(rgb('5f8fe6' if name == 'bluedark' else '8db6fb'), 'f'); light = a @ np.array([.3, .59, .11], 'f'); mean = np.median(light); green = np.clip((a[..., 1] - a[..., 2] - 25) / 45, 0, 1)[..., None]; a = a * (1 - green) + want * (light / mean)[..., None] ** (.55 if name == 'bluedark' else .85) * green
    return name, a.clip(0, 255).astype('uint8'), orm.clip(0, 255).astype('uint8')


def tile(name):
    if name in HERS: return dyed(name)
    _, _, W, H = REG[name]; i = ALL.index(name); R = random.Random(40 + i); rs = np.random.RandomState(70 + i); k = W * K / 1000; top = 1000 * H / W
    im = Image.new('RGB', (W * K, H * K), hx(name if name in PAL else 'cream')); d = ImageDraw.Draw(im)

    def line(p, c, w): d.line([(x * k, y * k) for x, y in p], hx(c), max(1, int(w * k)), joint='curve')
    def oval(x, y, r, c, ry=None): ry = ry or r; d.ellipse([q * k for q in (x - r, y - ry, x + r, y + ry)], hx(c))
    def poly(p, c): d.polygon([(x * k, y * k) for x, y in p], hx(c))
    def rr(a, b, c, e, r, col): d.rounded_rectangle([q * k for q in (a, b, c, e)], r * k, fill=hx(col))
    def star(x, y, r, c, n=5, q=.45): poly([(x + (r if j % 2 == 0 else r * q) * sin(pi * j / n), y - (r if j % 2 == 0 else r * q) * cos(pi * j / n)) for j in range(2 * n)], c)

    def text(x, y, t, w, h, c, turn=0):
        f = ImageFont.truetype(FONT, 300); l, tt, r, b = f.getbbox(t); g = Image.new('L', (r - l, b - tt)); ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255); s = min(w / (r - l), h / (b - tt))
        g = g.resize((max(1, int((r - l) * s * k)), max(1, int((b - tt) * s * k))), Image.Resampling.LANCZOS); g = g.rotate(turn, expand=True, resample=Image.Resampling.BICUBIC); im.paste(hx(c), (int(x * k - g.width / 2), int(y * k - g.height / 2)), g)

    if name == 'fur':
        for _ in range(500): x, y = R.uniform(0, 1000), R.uniform(-20, 1000); line([(x, y), (x + R.uniform(-9, 9), y + R.uniform(30, 90))], R.choice(['bd7038', 'cf854a', 'c98044']), R.uniform(5, 13))
    if name in ('wood', 'handwood'):
        for _ in range(100): x = R.uniform(0, 1000); p = R.random() * 8; line([(x + 9 * sin(y / 150 + p), y) for y in range(-10, 1020, 20)], mix(name, R.choice(['2a0f04', 'ffc98a']), R.uniform(.12, .3)), R.uniform(3, 10))
    if name == 'towel':
        for _ in range(5200): x, y = R.uniform(0, 1000), R.uniform(0, 1000); line([(x, y), (x + R.uniform(-9, 9), y + R.uniform(6, 14))], mix(name, R.choice(['ffffff', 'c4b89c']), R.uniform(.15, .5)), 5)
    if name == 'chalkboard':
        for _ in range(40): x, y = R.uniform(0, 1000), R.uniform(0, 1000); line([(x, y), (x + R.uniform(80, 300), y + R.uniform(-60, 60))], mix(name, 'ffffff', R.uniform(.03, .08)), R.uniform(20, 60))
    if name == 'plan':                                       # the whole idea on one blackboard
        rr(0, 0, 1000, top, 0, 'chalkboard')
        for _ in range(30): x, y = R.uniform(0, 1000), R.uniform(0, top); line([(x, y), (x + R.uniform(80, 300), y + R.uniform(-50, 50))], mix('chalkboard', 'ffffff', R.uniform(.03, .08)), R.uniform(20, 60))
        text(500, 62, "TODAY'S PLAN", 760, 74, 'cream'); line([(120, 118), (880, 110)], 'cream', 7)
        for s, c in ((-1, 'blue'), (1, 'lime')):
            line([(500 + s * 330, 330), (500 + s * 250, 338), (500 + s * 165, 330)], c, 26); poly([(500 + s * 105, 330), (500 + s * 185, 280), (500 + s * 185, 380)], c)
            for x, y in ((370, 215), (430, 300), (380, 400), (290, 230), (300, 430), (440, 440), (440, 190)):
                x = 500 + s * x
                if s > 0: line([(x - 24, y - 24), (x + 24, y + 24)], c, 14); line([(x + 24, y - 24), (x - 24, y + 24)], c, 14)
                else: oval(x, y, 29, c); oval(x, y, 16, 'chalkboard')
        poly([(500 + (118 if j % 2 == 0 else 66) * sin(pi * j / 9), 330 - (118 if j % 2 == 0 else 66) * cos(pi * j / 9)) for j in range(18)], 'yellow'); text(500, 330, 'BONK', 128, 60, 'coral'); text(500, 510, 'THEN AGAIN', 420, 52, 'cream')
    if name == 'again': rr(0, 0, 1000, top, 0, 'navy'); rr(16, 16, 984, top - 16, 50, 'yellow'); rr(34, 34, 966, top - 34, 38, 'navy'); text(500, top / 2, 'AGAIN!', 830, 300, 'yellow')
    if name == 'sixteen': rr(0, 0, 1000, top, 0, 'navy'); rr(16, 16, 984, top - 16, 50, 'white'); text(230, top / 2, '=', 200, 190, 'navy'); text(620, top / 2, '16', 560, 380, 'coral')
    if name in ('tears', 'happy'):
        rr(0, 0, 1000, top, 0, 'cream'); a = 'lime' if name == 'tears' else 'blue'; rr(16, 16, 984, top - 16, 50, a); rr(36, 36, 964, top - 36, 36, 'cream')
        if name == 'tears': text(500, 250, 'TEARS', 800, 250, 'navy'); text(500, 455, 'OF THE TEAM', 620, 74, 'coral')
        else: text(500, 170, 'HAPPY', 720, 180, 'coral'); text(500, 385, 'TEARS', 720, 180, 'navy')
    if name == 'badge': rr(0, 0, 500, top, 0, 'lime'); rr(500, 0, 1000, top, 0, 'blue'); text(250, top / 2, '07', 380, 300, 'cream'); text(750, top / 2, '10', 380, 300, 'cream'); line([(500, 0), (500, top)], 'navy', 16); [line(p, 'navy', 26) for p in ([(0, 0), (1000, 0)], [(0, top), (1000, top)], [(0, 0), (0, top)], [(1000, 0), (1000, top)])]
    if name == 'cooler': rr(0, 0, 1000, 1000, 0, 'cooler')
    a = np.asarray(im.resize((W, H), Image.Resampling.LANCZOS)).astype('f'); n = np.array(Image.fromarray(rs.normal(size=(9, 9)).astype('f')).resize((W, H), Image.Resampling.BICUBIC)); n2 = np.array(Image.fromarray(rs.normal(size=(60, 60)).astype('f')).resize((W, H), Image.Resampling.BICUBIC))
    if name not in GLOW: a = a * (1 + .045 * n + .025 * n2)[..., None]
    r = ROUGH.get(name, 135) + 14 * n + 8 * n2; orm = np.stack([np.full((H, W), 255.), r, np.full((H, W), float(METAL.get(name, 0)))], -1); return name, a.clip(0, 255).astype('uint8'), orm.clip(0, 255).astype('uint8')


if __name__ == '__main__':
    A, B = np.zeros((SIZE, SIZE, 3), 'uint8'), np.zeros((SIZE, SIZE, 3), 'uint8')
    for n in ALL: x, y, w, h = REG[n]; _, a, b = tile(n); A[y:y + h, x:x + w] = a; B[y:y + h, x:x + w] = b
    os.makedirs(HERE + '/maps', exist_ok=True); Image.fromarray(A).save(HERE + '/maps/Coach_Paint.png'); Image.fromarray(B).save(HERE + '/maps/Coach_ORM.png'); print('OUT painted')
