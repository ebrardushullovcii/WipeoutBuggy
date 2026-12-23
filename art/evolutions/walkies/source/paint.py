"""Paints the maps of Walkies on top of the ones of the tornado drift: python paint.py. Needs Pillow and NumPy, no fonts."""
import os
import random
from math import comb, tau

import numpy as np
from PIL import Image, ImageDraw

from regions import R, SW

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(HERE, '..', '..', '..', 'more-weapons', 'source', 'maps', 'Weapons2_')
rnd = np.random.default_rng(5); random.seed(5); K = 2
atlas = Image.open(OLD + 'Paint.png').convert('RGB'); orm = Image.open(OLD + 'ORM.png').convert('RGB')


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def field(w, h, k): return np.asarray(Image.fromarray(rnd.normal(0, 1, (max(2, h // k), max(2, w // k))).astype('f')).resize((w, h), Image.Resampling.BICUBIC))


def stamp(name, im, rough, metal=0, grain=3.):
    x, y, w, h = R[name]; a = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS)).astype('f')
    a = a * (1 + .0075 * grain * (field(w, h, 2) * .45 + field(w, h, 14) * .7 + field(w, h, 46) * .8))[..., None]; atlas.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y))
    o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8((rough + .02 * field(w, h, 9) + .03 * field(w, h, 40)).clip(.04, 1) * 255); o[..., 2] = round(metal * 255); orm.paste(Image.fromarray(o), (x, y))


for n, (a, b, r, m) in SW.items():
    w, h = R[n][2:]; t = np.linspace(1, 0, h)[:, None, None]; stamp(n, Image.fromarray(np.uint8(np.repeat(np.array(rgb(a)) * (1 - t) + np.array(rgb(b)) * t, w, 1))), r, m)

# ---- the lead: red webbing with a cream stripe and stitches. u runs along it and repeats every metre, v across
W, H = R['webbing'][2] * K, R['webbing'][3] * K; im = Image.new('RGB', (W, H), rgb('d11c2c')); d = ImageDraw.Draw(im)
for i in range(0, W, 16): d.line((i, 0, i + 22, H), rgb('b01222'), 4)
d.rectangle((0, H * .36, W, H * .64), rgb('fff4d8')); d.rectangle((0, 0, W, H * .07), rgb('7d0c18')); d.rectangle((0, H * .93, W, H), rgb('7d0c18'))
for i in range(8):
    for y in (.17, .83): x = (i + .2) * W / 8; d.rounded_rectangle((x, H * y - 9, x + W / 13, H * y + 9), 9, rgb('ffc21c'))
stamp('webbing', im, .62, 0, 4)

# ---- the grin: the same unhinged one, but he shows his lower teeth, like the dog his shorts are named after
W, H = 512 * K, 320 * K; im = Image.new('RGB', (W, H), rgb('4a0c22')); d = ImageDraw.Draw(im)
bez = lambda *p: [tuple(sum(comb(len(p) - 1, j) * t ** j * (1 - t) ** (len(p) - 1 - j) * q[k] * K for j, q in enumerate(p)) for k in (0, 1)) for t in np.linspace(0, 1, 50)]
for k in range(22): a, b = 210 * (1 - k / 40) * K, 120 * (1 - k / 30) * K; d.ellipse((256 * K - a, 235 * K - b, 256 * K + a, 235 * K + b), tuple(round(x + (y - x) * k / 22) for x, y in zip(rgb('4a0c22'), rgb('a02048'))))
top = bez((0, 0), (256, 90), (512, 0)); d.polygon([(0, 0), (W, 0)] + [(x, y + 40 * K) for x, y in top[::-1]], rgb('fffdf0'))
for x in range(58, 500, 66): d.line((x * K, 0, x * K, (36 + 180 * (x / 512) * (1 - x / 512)) * K), rgb('d8c9a4'), 6)
low = bez((0, 236), (256, 300), (512, 236)); d.polygon([(0, H), (W, H)] + low[::-1], rgb('fffdf0')); d.line(low, rgb('3a0a1c'), 10)
for x in range(40, 500, 54): d.line((x * K, (246 + 100 * (x / 512) * (1 - x / 512)) * K, x * K, H), rgb('d8c9a4'), 6)
d.polygon([(326 * K, 28 * K), (384 * K, 24 * K), (382 * K, 74 * K), (328 * K, 80 * K)], rgb('ffc21c'))
stamp('grin', im, .25, 0, 1)

os.makedirs(os.path.join(HERE, 'maps'), exist_ok=True); atlas.save(os.path.join(HERE, 'maps', 'Walkies_Paint.png')); orm.save(os.path.join(HERE, 'maps', 'Walkies_ORM.png'))

# ---- storm wind, tiles both ways, in the same layout as the pink one: v is one ridge from its groove (0) to its lip (1)
S = 1024; y, x = np.mgrid[0:S, 0:S] / S; v = 1 - y
stops = [(0, '150a34'), (.10, '26124f'), (.35, '432287'), (.62, '6237b4'), (.80, '8a5fd8'), (.90, 'cbb8ff'), (.97, '7a50cc'), (1, '150a34')]
col = np.stack([np.interp(v, [s[0] for s in stops], [rgb(s[1])[k] for s in stops]) for k in range(3)], -1); w = v + .02 * np.sin(tau * 2 * x + .4) + .012 * np.sin(tau * 5 * x + 1.1)
m = np.zeros((S, S))
for c, t in ((.17, .012), (.28, .017), (.41, .014), (.53, .022), (.66, .017)): m = np.maximum(m, np.clip((t * (.35 + .75 * np.sin(tau * 2 * x + c * 40) + .5 * np.sin(tau * 3 * x + c * 90)) - abs(w - c - .02 * np.sin(tau * 2 * x + c * 25))) / .004, 0, 1))
col = col * (1 - m[..., None]) + np.array(rgb('a78cf0')) * m[..., None]
f = np.clip((w - .865 - .024 * np.sin(tau * 4 * x) - .016 * np.sin(tau * 9 * x + 1)) / .006, 0, 1) * np.clip((.965 - v) / .01, 0, 1); col = col * (1 - f[..., None]) + np.array(rgb('d9ccff')) * f[..., None]
Image.fromarray(np.uint8(col.clip(0, 255))).resize((512, 512), Image.Resampling.LANCZOS).save(os.path.join(HERE, 'maps', 'Walkies_Wind.png'))
