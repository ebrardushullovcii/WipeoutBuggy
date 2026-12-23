"""Paints the colour map (4096), the roughness/metal map (2048) and the water (1024, repeats sideways): python paint.py

Needs Pillow and NumPy. The brushwork is the one of the Slushie Machine, so both towers look like they come from the same workshop.
"""
import importlib.util
import os
import sys
from math import cos, hypot, pi, sin, tau

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from tiles import GRID, NAMES                                            # noqa: E402

spec = importlib.util.spec_from_file_location('slushie_paint', os.path.dirname(HOME) + '/slushie-machine/source/paint.py')
brush = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brush)
S = brush.S
brush.COLOUR.update(yellow='ffc414', trunks='0a74bd', target='fffaf0', coin='ffc63a', baseball='fffaf0', straw='f0cd84', beak_='ff8a1c', prices='1e3359', towels='1e3359', him0='14202e', him1='ee3a30', you='14202e',
                    pool='1cb8c4', lamp='ff5a3c', plaid='ee3a30', shoe='1f6fb4')
brush.ROUGH.update(yellow=70, trunks=170, target=95, coin=70, baseball=150, straw=205, beak_=75, prices=120, towels=120, him0=110, him1=110, you=110, pool=70, lamp=60, plaid=165, shoe=120)
brush.METAL.update(coin=170)
brush.CLEAN |= {'yellow', 'beak_', 'coin', 'pool', 'lamp', 'baseball', 'him0', 'him1', 'you'}
brush.SIGNS |= {'prices', 'towels', 'target'}


def flower(t, x, y, r, c, middle):
    for k in range(5): t.oval(x + r * .62 * cos(tau * k / 5 - pi / 2), y + r * .62 * sin(tau * k / 5 - pi / 2), r * .46, c)
    t.oval(x, y, r * .30, middle)


def art(t):
    name, q = t.name, t.random.uniform
    if name == 'wood': return brush.art(t)
    if name == 'trunks':
        for k, (x, y) in enumerate([(a * 250 + (125 if b % 2 else 0), b * 250 + 125) for b in range(4) for a in range(5)]): flower(t, x, y, 96, ('yellow', 'white', 'orange')[k % 3], 'red' if k % 3 else 'white')
    if name == 'plaid':
        for x in range(0, 1000, 250): t.box(x, 0, x + 125, 1000, 'white')
    if name == 'target':
        for r, c in ((500, 'red'), (405, 'white'), (305, 'red'), (205, 'white'), (110, 'red')): t.oval(500, 500, r, c)
        for x, y, r in ((300, 330, 34), (640, 700, 40), (740, 400, 28), (420, 780, 30)): t.oval(x, y, r, 'c9b9a4')          # so many near misses
    if name == 'coin':
        t.oval(500, 500, 500, 'd9931c'); t.oval(500, 500, 420, 'coin'); t.text(500, 500, '$', 300, 560, 'c27a10')
    if name == 'baseball':
        for s in (-1, 1):
            pts = [(500 + s * (420 - 210 * cos((y - 500) / 500 * 1.2)), y) for y in range(0, 1001, 40)]
            t.line(pts, 'red', 16)
            for x, y in pts[1:]: t.line([(x - 40, y - 16), (x + 40, y + 16)], 'red', 13)
    if name == 'straw':
        for k in range(0, 1000, 50):
            for j in range(0, 1000, 100): t.box(j + (50 if k % 100 else 0), k + 4, j + 46 + (50 if k % 100 else 0), k + 46, ('e2b768', 'f7dca0', 'eac67a')[(k // 50 + j // 100) % 3], 10)
    if name == 'prices':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 120, 'DUNK THE TANK!', 850, 112, 'yellow')
        for x in (180, 330, 480): t.oval(x, 330, 66, 'white'); t.line([(x - 40, 300), (x - 14, 330), (x - 40, 360)], 'red', 9); t.line([(x + 40, 300), (x + 14, 330), (x + 40, 360)], 'red', 9)
        t.text(760, 330, '$1', 260, 200, 'amber')
        t.line([(70, 470), (930, 470)], 'gold', 8)
        t.text(500, 560, 'EVERYBODY WINS', 830, 92, 'cream'); t.text(500, 690, 'A BATH', 620, 150, 'mint')
        t.text(500, 868, 'HIS HAIR WILL NOT GET WET.', 840, 50, 'cream'); t.text(500, 930, 'HE HAS NO HAIR.', 520, 44, 'cream')
    if name == 'towels':
        t.frame((0, 0, 'gold'), (18, 40, 'navy'))
        t.text(500, 290, 'TOWELS', 800, 230, 'cream'); t.text(500, 570, 'SOLD OUT', 840, 230, 'red'); t.text(500, 830, 'SINCE FOREVER', 720, 100, 'cream')
    if name in ('him0', 'him1', 'you'):
        c = {'him0': 'white', 'him1': 'white', 'you': 'amber'}[name]
        t.text(500, 500, {'him0': '0', 'him1': '1', 'you': '4812'}[name], {'him0': 640, 'him1': 420, 'you': 880}[name], 780, c)
        t.line([(0, 500), (1000, 500)], 'rub', 16)
    if name == 'pool':
        for k in range(0, 1000, 125): t.line([(k, 0), (k, 1000)], '8fe6e6', 10); t.line([(0, k), (1000, k)], '8fe6e6', 10)
    if name == 'yellow':
        for _ in range(12): t.oval(q(0, 1000), q(0, 1000), q(30, 90), 'ffd640')


def water(n=1024):
    """Deep below, clear in the middle and white on top. Sideways it has no seam. v 0 to .45 is quiet enough for the tank."""
    y, x = np.indices((n, n)) / n
    v = 1 - y
    r = np.random.RandomState(5)
    h = np.zeros((n, n)); g = h.copy()
    for field, top, many in ((h, 5, 40), (g, 14, 90)):
        for _ in range(many):
            fx, fy = r.randint(-top, top + 1), r.uniform(-top * .45, top * .45)
            field += np.sin(tau * (fx * x + fy * y + r.rand())) / (1 + hypot(fx, fy)) ** .7
        field /= field.std()
    stops = np.array(((0, 96, 170), (4, 132, 204), (20, 170, 226), (78, 208, 240), (170, 236, 250)), 'f')
    t = np.clip(v * 3.1 + .30 * h + .10 * g, 0, 3.999)
    i = t.astype(int)
    a = stops[i] + (stops[i + 1] - stops[i]) * (t - i)[:, :, None]
    run = np.sin(tau * (9 * x) + h * 1.1 + 2.2 * np.sin(tau * v * .8))        # it runs in ribbons
    a += (np.array((190, 242, 255), 'f') - a) * (np.clip((run - .80) * 4.5, 0, 1) * (.25 + .35 * v))[:, :, None]
    a -= (np.clip((-run - .82) * 4, 0, 1) * 34)[:, :, None]
    foam = np.clip((v * 1.65 - 1.02 + .15 * h + .20 * g) * 3.4, 0, 1)
    a += (np.array((250, 254, 255), 'f') - a) * foam[:, :, None]
    shade = np.clip((g - .8) * .9, 0, 1) * foam
    a -= (shade * np.array((34, 14, 6))[:, None, None]).transpose(1, 2, 0)
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(HERE + '/maps/Dunk_Water.png')


if __name__ == '__main__':
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = brush.Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), brush.finish(t, 900 + i)): sheet.paste(tile, (i % GRID * S, i // GRID * S))
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/Dunk_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Dunk_ORM.png')
    paint.resize((1500, 1500), Image.LANCZOS).save(HOME + '/work/atlas.png')
    water()
