"""Paints the spa's color map and its roughness/metal map: python paint.py    Needs Pillow and NumPy. The lettering is the game's own font."""
import os
import random
import sys
from math import *

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from tiles import *

FONT = HERE + '/../../../screens/fonts/BowlbyOne-Regular.ttf'; K = 3
PAL = dict(bamboo='a9b84a', bambooend='e6d79a', bamboodark='6f8430', stone='8d8f94', stonedark='55585f', cedar='c07a45', cedardark='7d4726', towel='fff8ea', towelblue='78a4f2', cucumber='cfe89a', cucumberskin='2f7a35', water='3cc7c4', petal='ff9dbb', lotus='ffd3e2', leaf='3f9a4e',
           gold='f2a600', steel='9fb7b9', wax='fff1d2', flame='ffb52e', purple='6a35c4', cream='fff0cf', navy='1d3049', rope='d8b27a', moss='6fa03e', cushion='7fa8ee', walnut='7a4122', coral='f0502e', rub='141f2b', white='fffaf0', duck='ffcf24', orange='ff8420', dialglow='ffe9a0', steam='ffffff',
           boardred='f0502e', boardteal='109d9e', boardstripe='ffc81e', pebble='b9b2a6', foam='f2fffb', ringpink='ff7fa6', handwood='c98a4e')
ROUGH = dict(towel=235, towelblue=235, stone=165, stonedark=120, water=25, gold=72, steel=83, wax=90, cucumber=70, cucumberskin=90, cushion=110, walnut=70, duck=70, foam=140, ringpink=80, white=70, steam=255, rope=220, moss=235, handwood=110, boardred=70, boardteal=70, boardstripe=70)
METAL = dict(gold=190, steel=205)
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)); hx = lambda c: '#' + PAL.get(c, c)
mix = lambda a, b, t: '%02x%02x%02x' % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(PAL.get(a, a)), rgb(PAL.get(b, b))))


def tile(name):
    _, _, W, H = REG[name]; i = ALL.index(name); R = random.Random(40 + i); rs = np.random.RandomState(70 + i); k = W * K / 1000; top = 1000 * H / W
    im = Image.new('RGB', (W * K, H * K), hx(name if name in PAL else 'cream')); d = ImageDraw.Draw(im)

    def line(p, c, w): d.line([(x * k, y * k) for x, y in p], hx(c), max(1, int(w * k)), joint='curve')
    def oval(x, y, r, c, ry=None): ry = ry or r; d.ellipse([q * k for q in (x - r, y - ry, x + r, y + ry)], hx(c))
    def poly(p, c): d.polygon([(x * k, y * k) for x, y in p], hx(c))
    def rr(a, b, c, e, r, col): d.rounded_rectangle([q * k for q in (a, b, c, e)], r * k, fill=hx(col))

    def text(x, y, t, w, h, c):
        f = ImageFont.truetype(FONT, 300); l, tt, r, b = f.getbbox(t); g = Image.new('L', (r - l, b - tt)); ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255); s = min(w / (r - l), h / (b - tt))
        g = g.resize((max(1, int((r - l) * s * k)), max(1, int((b - tt) * s * k))), Image.Resampling.LANCZOS); im.paste(hx(c), (int(x * k - g.width / 2), int(y * k - g.height / 2)), g)
    if name in ('bamboo', 'bamboodark'):
        for _ in range(90): x = R.uniform(0, 1000); line([(x, 0), (x + R.uniform(-8, 8), 1000)], mix(name, R.choice(['e8dc8a', '4c6a24', 'd6cc6a']), R.uniform(.1, .35)), R.uniform(3, 16))
    if name == 'bambooend':
        for r in (440, 330, 230, 140): oval(500, 500, r, mix(name, 'a88a4a', .25)); oval(500, 500, r - 22, name)
        for a in range(60): t = a * tau / 60; oval(500 + 380 * cos(t * 7), 500 + 380 * sin(t * 7) * R.uniform(.2, 1), 7, 'b59a55')
    if name in ('stone', 'stonedark', 'pebble'):
        for _ in range(700): oval(R.uniform(0, 1000), R.uniform(0, 1000), R.uniform(3, 14), mix(name, R.choice(['ffffff', '20242a']), R.uniform(.06, .22)))
    if name in ('cedar', 'cedardark', 'walnut', 'handwood'):
        for _ in range(100): x = R.uniform(0, 1000); p = R.random() * 8; line([(x + 9 * sin(y / 150 + p), y) for y in range(-10, 1020, 20)], mix(name, R.choice(['2a0f04', 'ffc98a']), R.uniform(.12, .3)), R.uniform(3, 10))
        if name == 'cedar': [line([(x, 0), (x, 1000)], mix(name, '1a0a02', .6), 12) for x in range(0, 1001, 250)]
    if name in ('towel', 'towelblue'):
        for _ in range(5200): x, y = R.uniform(0, 1000), R.uniform(0, 1000); line([(x, y), (x + R.uniform(-9, 9), y + R.uniform(6, 14))], mix(name, R.choice(['ffffff', 'c4b89c' if name == 'towel' else '4a78cc']), R.uniform(.15, .5)), 5)
    if name == 'cucumber':
        oval(500, 500, 700, 'cfe89a'); oval(500, 500, 420, 'dcf0ae'); oval(500, 500, 300, 'b9dd84')
        for a in range(3):
            t = a * tau / 3 + .5; poly([(500 + 60 * cos(t), 500 + 60 * sin(t)), (500 + 290 * cos(t - .75), 500 + 290 * sin(t - .75)), (500 + 330 * cos(t), 500 + 330 * sin(t)), (500 + 290 * cos(t + .75), 500 + 290 * sin(t + .75))], 'c9e895')
            for q in (-.5, -.2, .15, .45): u = t + q; oval(500 + 215 * cos(u), 500 + 215 * sin(u), 34, 'f3f7d2', 20); oval(500 + 215 * cos(u), 500 + 215 * sin(u), 20, 'e4ebb0', 12)
    if name == 'cucumberskin': [line([(x, 0), (x + R.uniform(-10, 10), 1000)], R.choice(['4c9a45', '236329', '7fbf5e']), R.uniform(8, 26)) for x in range(20, 1000, 55)]
    if name in ('water', 'foam'):
        for _ in range(26): y = R.uniform(0, 1000); a = R.uniform(8, 26); line([(x, y + a * sin(x / 95 + y)) for x in range(-20, 1040, 20)], mix(name, R.choice(['ffffff', '1c9fae' if name == 'water' else 'a9ece6']), R.uniform(.2, .5)), R.uniform(6, 20))
    if name in ('petal', 'lotus', 'leaf'):
        for x in range(0, 1001, 90): line([(500 + (x - 500) * .2, 1000), (x, 0)], mix(name, 'ffffff' if name != 'leaf' else '8fd07a', .35), 14)
    if name == 'rope': [line([(-100, y), (1100, y - 380)], mix(name, '8a6232', .45), 26) for y in range(-60, 1500, 90)]
    if name == 'moss': [oval(R.uniform(0, 1000), R.uniform(0, 1000), R.uniform(8, 30), mix(name, R.choice(['b6d66a', '3f6d24']), R.uniform(.2, .6))) for _ in range(800)]
    if name == 'cushion':
        for x in range(0, 1001, 250): line([(x, 0), (x, 1000)], '4d78c6', 12); line([(0, x), (1000, x)], '4d78c6', 12)
    if name == 'boardstripe': [line([(x, 0), (x, 1000)], c, 90) for x, c in ((300, 'coral'), (500, 'cream'), (700, 'boardteal'))]
    if name in ('boardred', 'boardteal'): line([(500, 0), (500, 1000)], 'cream', 110); line([(0, 260), (1000, 260)], 'cream', 60)
    if name == 'ringpink': [poly([(a, 0), (a + 160, 0), (a + 160, 1000), (a, 1000)], 'fff0cf') for a in range(0, 1000, 333)]
    if name in ('letgo', 'boards', 'menu', 'quiet'):
        rr(0, 0, 1000, top, 0, 'cedardark'); rr(14, 14, 986, top - 14, 40, 'cream' if name != 'quiet' else 'navy')
    if name == 'letgo': text(500, 95, 'LET GO.', 620, 105, 'navy'); text(500, 235, 'NO, REALLY.', 720, 95, 'coral'); text(500, 372, 'LET GO OF', 640, 82, 'navy'); text(500, 482, 'THE BOARD.', 700, 82, 'navy')
    if name == 'quiet': text(500, 170, 'QUIET', 780, 190, 'cream'); text(500, 370, 'PLEASE', 560, 120, 'duck'); [text(790 + 60 * j, 480 - 42 * j, 'z', 60 - 10 * j, 60 - 10 * j, 'cushion') for j in range(3)]
    if name == 'boards': text(500, 150, 'BOARDS', 760, 150, 'navy'); text(500, 320, 'STAY OUTSIDE', 800, 90, 'coral'); text(500, 450, 'SO DO WORRIES', 700, 66, 'navy')
    if name == 'menu':
        text(500, 80, "TODAY'S CURE", 760, 78, 'purple')
        for j, (a, b) in enumerate((('1', 'SOAK'), ('2', 'SPIN'), ('3', 'FLUSH'))): oval(230, 205 + 125 * j, 50, 'gold'); text(230, 205 + 125 * j, a, 60, 60, 'white'); text(570, 205 + 125 * j, b, 480, 84, 'navy' if j < 2 else 'coral')
    if name == 'his': rr(0, 0, 1000, top, 0, 'towel'); [rr(0, y, 1000, y + 34, 0, 'purple') for y in (20, 210, 270, top - 64)]; text(500, 128, 'HIS MAJESTY', 800, 110, 'purple')
    if name == 'volume':
        rr(0, 0, 1000, top, 0, 'navy'); [rr(90 + 84 * j, 470 - 36 * j, 150 + 84 * j, 500, 10, 'dialglow' if j < 1 else mix('navy', 'ffffff', .34)) for j in range(10)]; text(230, 330, 'MIN', 330, 150, 'duck'); text(330, 95, 'MAX VOLUME', 480, 80, 'cream')
    a = np.asarray(im.resize((W, H), Image.Resampling.LANCZOS)).astype('f'); n = np.array(Image.fromarray(rs.normal(size=(9, 9)).astype('f')).resize((W, H), Image.Resampling.BICUBIC)); n2 = np.array(Image.fromarray(rs.normal(size=(60, 60)).astype('f')).resize((W, H), Image.Resampling.BICUBIC))
    if name not in GLOW and name != 'steam': a = a * (1 + .045 * n + .025 * n2)[..., None]
    r = ROUGH.get(name, 135) + 14 * n + 8 * n2; orm = np.stack([np.full((H, W), 255.), r, np.full((H, W), float(METAL.get(name, 0)))], -1); return name, a.clip(0, 255).astype('uint8'), orm.clip(0, 255).astype('uint8')


if __name__ == '__main__':
    A, B = np.zeros((SIZE, SIZE, 3), 'uint8'), np.zeros((SIZE, SIZE, 3), 'uint8')
    for n in ALL: x, y, w, h = REG[n]; _, a, b = tile(n); A[y:y + h, x:x + w] = a; B[y:y + h, x:x + w] = b
    os.makedirs(HERE + '/maps', exist_ok=True); Image.fromarray(A).save(HERE + '/maps/Flow_Paint.png'); Image.fromarray(B).save(HERE + '/maps/Flow_ORM.png'); print('OUT painted')
