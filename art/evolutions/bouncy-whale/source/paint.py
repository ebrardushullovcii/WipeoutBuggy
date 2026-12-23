"""Paints maps/Nap_Paint.png: the satin of the sleep mask with its embroidered lashes, and the soap colours of the bubble. python paint.py"""
import os
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from regions import R, SW

HERE = os.path.dirname(os.path.abspath(__file__)); K = 2
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
rnd = np.random.default_rng(4); atlas = Image.new('RGB', (2048, 2048), '#0f1e44')


def ramp(w, h, a, b): t = np.linspace(1, 0, h)[:, None, None]; return np.repeat(rgb(a) * (1 - t) + rgb(b) * t, w, 1)


def soft(w, h, n):
    a = rnd.normal(0, 1, (max(2, h // n), max(2, w // n))).astype('f'); return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))


for k, (a, b) in SW.items():
    x, y, w, h = R[k]; atlas.paste(Image.fromarray(np.uint8(np.clip(ramp(w, h, a, b) * (1 + .012 * soft(w, h, 9)[..., None]), 0, 255))), (x, y))

# satin with soft folds, quilted in diamonds
x, y, w, h = R['mask']; Yy, Xx = np.mgrid[0:h, 0:w].astype(float); art = ramp(w, h, 'e23c86', 'ff7cb8')
fold = .055 * np.sin(Xx / 95 + 1.3 * np.sin(Yy / 160)) + .03 * np.sin(Xx / 41 - Yy / 90); art *= (1 + fold)[..., None]
d = 150
for s in (1, -1):
    q = np.abs(((Xx + s * Yy) % d) - d / 2); art *= (1 - .17 * np.exp(-((d / 2 - q) / 4.5) ** 2) + .07 * np.exp(-((d / 2 - q - 12) / 7) ** 2))[..., None]
im = Image.fromarray(np.uint8(np.clip(art, 0, 255))).resize((w * K, h * K), Image.BICUBIC)


def embroider(shapes, colour, thread):
    """Thick stitched lines with a shadow, so they read as sewn on."""
    global im
    m = Image.new('L', im.size); q = ImageDraw.Draw(m)
    for pts, wide in shapes:
        pts = [(a * K, b * K) for a, b in pts]; q.line(pts, 255, int(wide * K), joint='curve')
        for a, b in (pts[0], pts[-1]): q.ellipse((a - wide * K / 2, b - wide * K / 2, a + wide * K / 2, b + wide * K / 2), 255)
    sh = m.filter(ImageFilter.GaussianBlur(9 * K)); im = Image.composite(Image.new('RGB', im.size, '#8a1450'), im, sh.point(lambda v: int(v * .75)))
    f = np.zeros((im.size[1], im.size[0], 3)); g = np.mgrid[0:im.size[1], 0:im.size[0]]; f[:] = rgb(colour); f *= (1 + thread * np.sin((g[1] + g[0] * .55) / (3.1 * K)))[..., None]
    im = Image.composite(Image.fromarray(np.uint8(np.clip(f, 0, 255))), im, m)


for s in (-1, 1):       # two sleeping eyes: one big arc and five lashes, outer ones longer
    cx, cy = 1024 + s * 575, 430; arc = [(cx + 235 * sin(t), cy + 150 * cos(t) - 20) for t in np.linspace(-1.25, 1.25, 40)]; L = [(arc, 60)]
    for i, t in enumerate(np.linspace(-1.0, 1.0, 5)):
        p = (cx + 235 * sin(t), cy + 150 * cos(t) - 20); n = (sin(t) * .95 + s * .16, cos(t)); l = 118 + 26 * (i if s > 0 else 4 - i) / 2
        L.append(([(p[0] + n[0] * l * u + s * 24 * u * u, p[1] + n[1] * l * u - 22 * u * u) for u in np.linspace(0, 1, 8)], 46))
    embroider(L, '1a2a5c', .10)
atlas.paste(im.resize((w, h), Image.LANCZOS), (x, y))

# soap: pale blue with slow bands of pink, mint and yellow
x, y, w, h = R['bubble']; Yy, Xx = np.mgrid[0:h, 0:w].astype(float); u = Xx / w * 2 * pi; v = Yy / h
t = v * 7 + .55 * np.sin(2 * u + 3 * v) + .4 * np.sin(3 * u - 5 * v) + .25 * np.sin(5 * u + 9 * v); C = [rgb(c) for c in ('a8ecff', 'ffb3e2', 'b9ffe6', 'fff2b0', '9fd8ff', 'd9b8ff')]; i = np.floor(t).astype(int); f = (t - i)[..., None]; f = f * f * (3 - 2 * f); C = np.array(C)
atlas.paste(Image.fromarray(np.uint8(C[i % 6] * (1 - f) + C[(i + 1) % 6] * f)), (x, y))
os.makedirs(HERE + '/maps', exist_ok=True); atlas.resize((1024, 1024), Image.LANCZOS).save(HERE + '/maps/Nap_Paint.png', optimize=True)
