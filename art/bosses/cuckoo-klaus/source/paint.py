"""Flat artwork for Cuckoo Klaus: wood, the print on his face and his signs. Needs Pillow and NumPy: python paint.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
NAVY, CREAM, RED, GOLD, GREEN, WOOD = '#0f2036', '#fff0cf', '#d8362c', '#ffb41c', '#2f7f45', '#6b3d22'


def noise(rnd, w, h, a, b):
    """Soft noise that repeats, stretched to a by b cells."""
    q = rnd.random((b, a)); q = np.pad(q, 2, 'wrap'); im = Image.fromarray(q.astype('f')).resize((w * (a + 4) // a, h * (b + 4) // b), Image.BICUBIC); q = np.asarray(im)
    ox, oy = 2 * w // a, 2 * h // b; return q[oy:oy + h, ox:ox + w]


def wood(name, dark, light, seed, n=1024):
    """Painted boards: long streaks with a few knots. The grain runs up, name_h is the same lying down."""
    rnd = np.random.default_rng(seed); x = np.arange(n) / n; X, Y = np.meshgrid(x, x)
    warp = noise(rnd, n, n, 5, 2) * .10 + noise(rnd, n, n, 9, 3) * .03; k = np.zeros((n, n))
    for _ in range(5):
        cx, cy = rnd.random(2); dx = (X - cx + .5) % 1 - .5; dy = (Y - cy + .5) % 1 - .5; r = np.hypot(dx * 3.2, dy); warp += .03 * np.exp(-(r / .09) ** 2) * np.sign(dx); k += np.exp(-(r / .022) ** 2)
    u = X + warp - warp.mean(); s = .5 + .5 * np.sin(tau * 13 * u); s = s ** 3 * .55 + .45 * noise(rnd, n, n, 60, 2) + .25 * noise(rnd, n, n, 150, 5) - .12; s = np.clip(s, 0, 1)
    a, b = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in (dark, light)]; im = b + (a - b) * s[..., None]; im = im * (1 - .45 * np.clip(k, 0, 1))[..., None]
    im = Image.fromarray(np.uint8(im.clip(0, 255))).filter(ImageFilter.GaussianBlur(1.1)); im.save(OUT + '/%s_v.png' % name); im.rotate(90).save(OUT + '/%s_h.png' % name)


def sign(name, w, h, lines, bg, fg, edge=None, r=0, clear=False):
    S = 2; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if not clear: d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, bg)
    if edge: d.rounded_rectangle((10 * S, 10 * S, w * S - 10 * S, h * S - 10 * S), max(0, r - 8) * S, None, edge, 7 * S)
    for t, y, size, c in lines: d.text((w * S / 2, y * S), t, c or fg, ImageFont.truetype(FONT, size * S), 'mm')
    im.resize((w, h), Image.LANCZOS).save(OUT + '/%s.png' % name)


def dial():
    """4.2 m of clock face, 1024 pixels: minutes, two thin rings and rosy wooden cheeks."""
    n, S = 1024, 3; m = n * S; k = m / 4.2; im = Image.new('RGBA', (m, m), (255, 250, 240, 0)); d = ImageDraw.Draw(im); c = m / 2
    ch = Image.new('RGBA', (n, n), (240, 92, 60, 0)); a = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n] / n * 4.2 - 2.1
    for s in (-1, 1): r = np.hypot(xx - s * 1.13, (yy - .36) * 1.12); a = np.maximum(a, 1 / (1 + np.exp((r - .235) / .022)))
    ch.putalpha(Image.fromarray(np.uint8(a * 205)))
    def ring(r, w, col): d.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], None, col, max(1, int(w * k)))
    ring(1.975, .02, '#0f2036ff'); ring(1.885, .02, '#0f2036ff'); ring(1.37, .03, '#e9a11eff')
    for i in range(60):
        t = tau * i / 60; w = .055 if i % 5 == 0 else .022; r0, r1 = 1.88, 1.97; u, v = (sin(t), -cos(t)), (cos(t), sin(t))
        d.polygon([(c + (u[0] * r + v[0] * s * w / 2) * k, c + (u[1] * r + v[1] * s * w / 2) * k) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))], '#0f2036ff')
    im = im.resize((n, n), Image.LANCZOS); im = Image.alpha_composite(im, ch); im.save(OUT + '/dial.png')


if __name__ == '__main__':
    wood('wood', '#4a2814', '#8a5230', 3); wood('pine', '#b9702f', '#e6a65a', 5)
    sign('hotel', 1400, 130, [('HOTEL  IGLOO', 62, 104, RED)], CREAM, RED, None, 0, True)
    sign('tick', 512, 236, [('TICK', 116, 150, NAVY)], CREAM, NAVY, RED, 40); sign('tock', 512, 236, [('TOCK', 116, 150, NAVY)], CREAM, NAVY, RED, 40)
    sign('lobby', 900, 470, [('PROPERTY OF', 96, 74, NAVY), ('HOTEL IGLOO', 208, 98, RED), ('PLEASE RETURN', 310, 58, NAVY), ('TO THE LOBBY', 384, 58, NAVY)], '#ffcf5a', NAVY, NAVY, 30)
    sign('exit', 512, 200, [('EXIT', 96, 140, CREAM)], GREEN, CREAM, CREAM, 22)
    sign('early', 700, 300, [('5 MINUTES EARLY', 90, 58, NAVY), ('SINCE 1983', 200, 82, RED)], CREAM, NAVY, None, 6)
    sign('ding', 640, 277, [('DING', 138, 210, CREAM)], CREAM, CREAM, None, 0, True)
    dial()
