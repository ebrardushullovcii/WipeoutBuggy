"""Paints the colour map and the roughness/metal map of the frying pan: python paint.py. Needs Pillow and NumPy, and the game's own font."""
import os
import random
from math import cos, hypot, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from regions import R, SW

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
rnd = np.random.default_rng(11); random.seed(11); K = 2
atlas = Image.new('RGB', (2048, 2048), '#141a22'); orm = Image.new('RGB', (2048, 2048), (255, 110, 0))


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(h, str) else tuple(h)
def mix(a, b, t): return tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def field(w, h, k):
    a = rnd.normal(0, 1, (max(2, h // k), max(2, w // k))).astype('f')
    return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))


def stamp(name, im, rough, metal=0, grain=3.):
    x, y, w, h = R[name]
    a = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS)).astype('f')
    a = a * (1 + .0075 * grain * (field(w, h, 2) * .45 + field(w, h, 14) * .7 + field(w, h, 46) * .8))[..., None]
    atlas.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y))
    r = rough if isinstance(rough, np.ndarray) else np.full((h, w), rough, 'f')
    o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8((r + .02 * field(w, h, 9) + .03 * field(w, h, 40)).clip(.04, 1) * 255); o[..., 2] = round(metal * 255)
    orm.paste(Image.fromarray(o), (x, y))


for n, (a, b, r, m) in SW.items():
    w, h = R[n][2:]; t = np.linspace(1, 0, h)[:, None, None]
    im = np.repeat(np.array(rgb(a)) * (1 - t) + np.array(rgb(b)) * t, w, 1)
    stamp(n, Image.fromarray(np.uint8(im)), r, m, 4.5 if 'iron' in n or n == 'seasoned' else 2.)

# ---- the butter, seen from above. The middle of the picture is the middle of the pan
N = 1024; y, x = np.mgrid[0:N, 0:N].astype('f') / N * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x)
warp = .05 * field(N, N, 120) + .025 * field(N, N, 50)
v = r + warp
stops = [(0, 'ffc814'), (.35, 'ffba08'), (.62, 'f8a200'), (.80, 'e88200'), (.93, 'c45c00'), (1.1, '9a4000')]
col = np.stack([np.interp(v, [s[0] for s in stops], [rgb(s[1])[k] for s in stops]) for k in range(3)], -1)
# lighter swirls, as if somebody had just tilted the pan
sw = np.sin(a * 2 + v * 11 + 1.4 * field(N, N, 170)); m = np.clip((sw - .72) / .10, 0, 1) * np.clip((.9 - v) / .1, 0, 1)
col = col * (1 - .55 * m[..., None]) + np.array(rgb('ffe884')) * .55 * m[..., None]
pool = Image.fromarray(np.uint8(col.clip(0, 255))); big = pool.resize((N * K, N * K), Image.Resampling.BICUBIC); d = ImageDraw.Draw(big)


def spot(cx, cy, q, c): d.ellipse(((cx - q) * K, (cy - q) * K, (cx + q) * K, (cy + q) * K), rgb(c))


# foam in drifts, browned bits, and small bubbles with a light on each
for i in range(34):
    t, q0 = random.uniform(0, tau), random.uniform(.18, .90) * N / 2; cx, cy = N / 2 + q0 * cos(t), N / 2 + q0 * sin(t); turn = t + pi / 2
    for j in range(random.randint(9, 24)):
        u = random.gauss(0, 34); w_ = random.gauss(0, 9); q = random.uniform(3, 10.5); px, py = cx + u * cos(turn) - w_ * sin(turn), cy + u * sin(turn) + w_ * cos(turn)
        if hypot(px - N / 2, py - N / 2) > N * .475: continue
        spot(px, py + 1.2, q + 1.6, 'd88a14'); spot(px, py, q, random.choice(['fff6cf', 'ffeeb0', 'fffbe6'])); spot(px - q * .3, py - q * .35, q * .28, 'ffffff')
for i in range(150):
    t, q0 = random.uniform(0, tau), random.uniform(.25, .95) ** .7 * N * .48; spot(N / 2 + q0 * cos(t), N / 2 + q0 * sin(t), random.uniform(1.2, 4.6), random.choice(['8a4308', 'a5560c', '6b3206']))
rough = np.clip(.16 + .10 * np.clip((r - .8) / .2, 0, 1), 0, 1).astype('f')
stamp('pool', big, rough, 0, 1.5)

# ---- his towel: the wrapper he came in, gold foil with the spoon marks
W, H = 1024 * K, 512 * K; im = Image.new('RGB', (W, H), rgb('fff4d8')); d = ImageDraw.Draw(im)
font = lambda s: ImageFont.truetype(FONT, int(s * K))
text = lambda px, py, t, s, c, o=0, oc='0b1b30': d.text((px * K, py * K), t, rgb(c), font=font(s), anchor='mm', stroke_width=int(o * K), stroke_fill=rgb(oc))
for i in range(0, 1024, 128): d.rectangle((i * K, 0, (i + 64) * K, 92 * K), rgb('17b8a6')); d.rectangle((i * K, 420 * K, (i + 64) * K, H), rgb('17b8a6'))
d.rectangle((0, 92 * K, W, 104 * K), rgb('0b1b30')); d.rectangle((0, 408 * K, W, 420 * K), rgb('0b1b30'))
text(512, 222, 'BEACH BUTTER', 96, 'f8413a', 7); text(512, 334, 'BROWNS IN SECONDS', 50, '0b1b30')
stamp('towel', im, .32, .1, 3)
f = np.abs(field(512, 512, 40)) * .5 + np.abs(field(512, 512, 90)) * .6; f = (f - f.min()) / (f.max() - f.min())
stamp('foil', Image.fromarray(np.uint8(np.array(rgb('b8740e')) * (1 - f[..., None]) + np.array(rgb('ffe27a')) * f[..., None])), .24, .8, 2)

# ---- butter that has begun to brown from below
t = np.linspace(1, 0, 512)[:, None] + .035 * field(512, 512, 90) + .012 * field(512, 512, 30)
stops = [(0, '8e4200'), (.12, 'c06400'), (.26, 'ee9400'), (.42, 'ffb808'), (1, 'ffd02a')]
stamp('body', Image.fromarray(np.uint8(np.stack([np.interp(t, [s[0] for s in stops], [rgb(s[1])[k] for s in stops]) for k in range(3)], -1))), .22, 0, 1.2)

os.makedirs(os.path.join(HERE, 'maps'), exist_ok=True)
atlas.save(os.path.join(HERE, 'maps', 'Pan_Paint.png')); orm.save(os.path.join(HERE, 'maps', 'Pan_ORM.png'))
