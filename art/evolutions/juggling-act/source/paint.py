"""Paints the colour map and the roughness/metal map shared by Juggling Act, Gift Wrap and Synchronised Sharks. Needs Pillow and NumPy: python paint.py"""
import os
import random
from math import cos, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from regions import R, SIZE, SW

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
Z = 2                                   # drawn twice as large, then scaled down
NAVY, CREAM = '0b1b30', 'fff4d8'
noise = np.random.default_rng(11)
atlas = Image.new('RGB', (SIZE, SIZE), '#1c3a58')
orm = Image.new('RGB', (SIZE, SIZE), (255, 110, 0))


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c)


def mix(a, b, t):
    return tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


class Canvas:
    """One region of the map. Coordinates are in finished pixels, from the top left."""

    def __init__(self, name, bottom, top=None):
        self.name = name
        self.w, self.h = R[name][2:]
        self.im = Image.new('RGB', (self.w * Z, self.h * Z), rgb(bottom))
        self.d = ImageDraw.Draw(self.im)
        for y in range(self.h * Z if top else 0):
            self.d.line((0, y, self.w * Z, y), mix(top, bottom, y / (self.h * Z)))

    def rect(self, x0, y0, x1, y1, c, r=0):
        self.d.rounded_rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), r * Z, rgb(c))

    def oval(self, x, y, a, b, c):
        self.d.ellipse(((x - a) * Z, (y - b) * Z, (x + a) * Z, (y + b) * Z), rgb(c))

    def poly(self, pts, c):
        self.d.polygon([(x * Z, y * Z) for x, y in pts], rgb(c))

    def line(self, pts, c, w):
        self.d.line([(x * Z, y * Z) for x, y in pts], rgb(c), max(1, int(w * Z)), joint='curve')
        for x, y in (pts[0], pts[-1]):
            self.oval(x, y, w / 2, w / 2, c)

    def text(self, x, y, size, t, c, edge=0, edge_colour=NAVY):
        self.d.text((x * Z, y * Z), t, rgb(c), ImageFont.truetype(FONT, int(size * Z)), 'mm', stroke_width=int(edge * Z), stroke_fill=rgb(edge_colour))

    def fit(self, x, y, width, t, c, edge=0, edge_colour=NAVY):
        """The largest size that is not wider than width."""
        self.text(x, y, width / (ImageFont.truetype(FONT, 100).getlength(t) / 100), t, c, edge, edge_colour)

    def scuffs(self, n, light=.3, dark=.15, seed=1):
        r = random.Random(seed)
        for _ in range(n):
            x, y, l = r.uniform(0, self.w), r.uniform(0, self.h), r.uniform(3, 16)
            under = self.im.getpixel((min(self.w * Z - 1, int(x * Z)), min(self.h * Z - 1, int(y * Z))))
            up = r.random() < .7
            self.line([(x, y), (x + l, y + r.uniform(-2, 2))], mix(under, 'ffffff' if up else NAVY, light if up else dark), r.uniform(.5, 1.3))

    def stamp(self, rough=.4, metal=0, grain=3.):
        """Scales the canvas down, adds the soft blotches every part of this game has, and puts it on the map."""
        x, y, w, h = R[self.name]

        def field(cell):
            a = noise.normal(0, 1, (max(2, h // cell), max(2, w // cell))).astype('f')
            return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))
        a = np.asarray(self.im.resize((w, h), Image.Resampling.LANCZOS)).astype(float)
        a *= 1 + .0075 * grain * (field(2) * .45 + field(14) * .7 + field(46) * .8)[..., None]
        atlas.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y))
        o = np.zeros((h, w, 3), np.uint8)
        o[..., 0] = 255
        o[..., 1] = np.uint8((rough + .022 * field(9) + .03 * field(40)).clip(.04, 1) * 255)
        o[..., 2] = round(metal * 255)
        orm.paste(Image.fromarray(o), (x, y))


def bone(c, x, y, l, turn, colour):
    u = (cos(turn), sin(turn)); n = (-u[1], u[0]); r = l * .19
    c.line([(x - u[0] * l * .36, y - u[1] * l * .36), (x + u[0] * l * .36, y + u[1] * l * .36)], colour, l * .24)
    for s in (-1, 1):
        for q in (-1, 1):
            c.oval(x + u[0] * s * l * .42 + n[0] * q * r * .78, y + u[1] * s * l * .42 + n[1] * q * r * .78, r, r, colour)


def paw(c, x, y, r, colour, turn=0.):
    c.oval(x, y + r * .28, r * .62, r * .50, colour)
    for a in (-.95, -.33, .33, .95):
        c.oval(x + r * .86 * sin(a + turn), y - r * .74 * cos(a + turn) + r * .1, r * .24, r * .30, colour)


def flower(c, x, y, r, petals, heart, n=5, turn=0.):
    for i in range(n):
        t = tau * i / n + turn
        c.oval(x + r * .56 * cos(t), y + r * .56 * sin(t), r * .42, r * .42, petals)
    c.oval(x, y, r * .32, r * .32, heart)


for name, (low, high, rough) in SW.items():
    c = Canvas(name, low, high)
    c.scuffs(6, seed=len(name))
    c.stamp(rough, 0, 3)

# ---- the pool from above: tiles, light dancing on the bottom, a ring of darker tiles and a daisy in the middle
c = Canvas('a_pool', '1fb6dc')
yy, xx = np.mgrid[0:c.h * Z, 0:c.w * Z] / Z
r = np.hypot(xx - 512, yy - 512) / 512
turn = np.arctan2(yy - 512, xx - 512)
deep, shallow = np.array(rgb('1394c8')), np.array(rgb('7cecf0'))
a = deep + (shallow - deep) * np.clip((r - .25) / .75, 0, 1)[..., None] ** 1.6
petals = .30 + .11 * np.cos(turn * 6)
a[(r < petals)] = a[(r < petals)] * .12 + np.array(rgb('ff86b4')) * .88
a[(r < .115)] = np.array(rgb('ffd63c'))
band = (abs(r - .60) < .045)
a[band] = a[band] * .3 + np.array(rgb('0c5f9e')) * .7
grid = (np.minimum(xx % 32, yy % 32) < 1.6)
a[grid] = a[grid] * .72 + 255 * .28
# light on the bottom: the edges of slowly bent cells
wx = xx + 13 * np.sin(yy / 31.) + 9 * np.sin(yy / 13. + xx / 60.); wy = yy + 13 * np.sin(xx / 27. + 1) + 8 * np.sin(xx / 15. - yy / 50.)
light = np.maximum(1 - abs(np.sin(wx / 29. + .7 * np.sin(wy / 41.))) * 7, 1 - abs(np.sin(wy / 33. + .8 * np.sin(wx / 37.))) * 7).clip(0, 1)
a += (255 - a) * (light * .62)[..., None]
c.im = Image.fromarray(np.uint8(a.clip(0, 255)))
c.stamp(.08, 0, 1.2)

# ---- the edge: one tile blue, one tile cream, seen from above, and a row of waves on the side
c = Canvas('a_coping', CREAM)
for i in range(16):
    x = i * 64
    c.rect(x + 3, 3, x + 61, 125, mix('fff4d8', 'ffffff', .3) if i % 2 else '1f86d8', 7)
    c.rect(x + 8, 7, x + 56, 22, mix('fff4d8' if i % 2 else '1f86d8', 'ffffff', .55), 6)
c.scuffs(60, seed=3); c.stamp(.16, 0, 2)
c = Canvas('a_side', '12a99b')
for i in range(33):
    c.line([(i * 32, 0), (i * 32, 128)], '0b8a80', 1.6)
for j in range(4):
    c.line([(0, j * 32), (1024, j * 32)], '0b8a80', 1.6)
for i in range(8):
    x = i * 128
    c.poly([(x + 128 * t / 20, 74 - 30 * sin(pi * t / 20) ** 2) for t in range(21)] + [(x + 128, 100), (x, 100)], CREAM)
    c.oval(x + 84, 62, 15, 13, '12a99b'); c.rect(x, 96, x + 128, 128, 'f8503c')
c.stamp(.2, 0, 2)

# ---- the notice on the edge
c = Canvas('a_rules', CREAM)
c.rect(8, 8, 376, 472, 'e8242a', 26); c.rect(20, 20, 364, 460, CREAM, 18)
c.text(192, 72, 92, 'NO', 'e8242a')
c.fit(192, 158, 318, 'RUNNING', NAVY); c.line([(48, 206), (336, 206)], NAVY, 5)
# a fin, a bite and a tick
c.poly([(88, 356), (112, 290), (170, 232), (176, 300), (196, 356)], '2f86c8')
c.line([(70, 360), (110, 348), (150, 362), (190, 348), (218, 360)], '5fe0f4', 13)
c.line([(240, 306), (266, 336), (322, 252)], '3aa82c', 23)
c.fit(192, 412, 300, 'BITING OK', '12a99b')
c.stamp(.3)

# ---- gift paper: bones, paws and stars. Runs on to the right without a break
c = Canvas('a_wrap', '0a918e', '1fbfae')
for i in range(-9, 18):
    c.line([(i * 64, 512), (i * 64 + 512, 0)], '17ada0', 13)
for j in range(4):
    for i in range(8):
        x, y, k = i * 128 + (64 if j % 2 else 0) + 32, j * 128 + 64, (i + 2 * j) % 4
        for q in (x, x - 1024):
            if k in (0, 2):
                bone(c, q, y, 78, .55 if k else -.6, CREAM)
            elif k == 1:
                paw(c, q, y, 33, 'ffd63c')
            else:
                c.poly([(q + (34 if n % 2 == 0 else 15) * sin(pi * n / 5), y - (34 if n % 2 == 0 else 15) * cos(pi * n / 5)) for n in range(10)], 'ff6a58')
c.scuffs(90, .25, .1, 4); c.stamp(.36, 0, 2.5)

# ---- satin ribbon: a stitched, lighter edge on both sides
for name, low, high, edge in (('a_ribbon', 'c8142c', 'ff4a4c', 'ffd9a0'), ('a_ribbonin', '7d0a1e', 'c42236', 'e8a870')):
    c = Canvas(name, low, high)
    a = np.asarray(c.im).astype(float)
    shine = (.5 + .5 * np.sin(np.arange(c.w * Z) / (c.w * Z) * tau * 3))[None, :, None] ** 3
    c.im = Image.fromarray(np.uint8((a + (255 - a) * shine * .20).clip(0, 255))); c.d = ImageDraw.Draw(c.im)
    for y in (22, 234):
        c.line([(0, y), (512, y)], edge, 13)
    c.stamp(.24 if name == 'a_ribbon' else .4, 0, 1.6)

# ---- the tag on the parcel. The dog signed it himself
c = Canvas('a_tag', 'f6e2ae', CREAM)
c.rect(9, 9, 503, 311, 'e8242a', 20); c.rect(18, 18, 494, 302, 'fff0c8', 14)
c.fit(270, 78, 390, 'RETURN TO', NAVY); c.text(196, 194, 124, 'SEA', 'e8242a', 5, 'fff9e4')
paw(c, 422, 206, 58, '7a4a22', .2)
c.scuffs(40, .3, .15, 6); c.stamp(.6)

# ---- the sign on the evolved kennel
c = Canvas('a_sign', 'e8242a')
c.rect(9, 9, 631, 183, CREAM, 14); c.rect(16, 16, 624, 176, 'e8242a', 10)
c.fit(320, 92, 560, 'GIFT WRAP', CREAM, 6)
c.scuffs(40, seed=8); c.stamp(.36)

# ---- newsprint, folded into a hat. Front of the band, and the triangle above it
c = Canvas('a_band', 'e6dabb', 'fbf3dc')
c.rect(0, 8, 1024, 14, NAVY); c.rect(0, 178, 1024, 184, NAVY)
c.fit(512, 94, 730, 'OCTOPUS LOOKS UP', NAVY)
c.stamp(.7)
c = Canvas('a_tri', 'e6dabb', 'fbf3dc')
rd = random.Random(2)
for j in range(17):                     # columns of text no one has ever read
    for i in range(5):
        x, y = 12 + i * 101, 24 + j * 18
        if not (150 < x + 40 < 370 and 120 < y < 300):
            c.line([(x, y), (x + rd.uniform(58, 86), y)], '8d8674', 6)
c.rect(166, 130, 346, 290, NAVY); c.rect(172, 136, 340, 284, '8adcf0')
c.oval(256, 206, 44, 50, 'e8485a'); c.oval(240, 200, 13, 16, 'ffffff'); c.oval(272, 200, 13, 16, 'ffffff'); c.oval(241, 194, 6, 7, NAVY); c.oval(271, 194, 6, 7, NAVY)
for k in range(5):
    c.line([(220 + k * 18, 244), (206 + k * 25, 278)], 'e8485a', 12)
c.stamp(.7)

# ---- circus cloth: striped cuffs, and a white ruff with a coral edge
c = Canvas('a_cuff', CREAM)
for i in range(8):
    c.rect(i * 64, 0, i * 64 + 32, 192, 'f0382e')
c.rect(0, 0, 512, 20, 'ffc21c'); c.rect(0, 172, 512, 192, 'ffc21c')
c.scuffs(50, seed=9); c.stamp(.5)
c = Canvas('a_ruff', 'e9ddc4', 'fffdf4')
c.rect(0, 0, 512, 34, 'f0382e'); c.rect(0, 34, 512, 42, 'ffc21c')
c.stamp(.6, 0, 2)

# ---- the bathing cap: pink rubber with a pattern of pressed scales and a white trim
c = Canvas('a_cap', 'e62a7c', 'ff84b4')
for j in range(7):
    for i in range(17):
        x, y = i * 40 + (20 if j % 2 else 0), j * 38 + 8
        c.d.arc(((x - 20) * Z, (y - 20) * Z, (x + 20) * Z, (y + 20) * Z), 0, 180, rgb('c81a66'), 3 * Z)
        c.d.arc(((x - 20) * Z, (y - 17) * Z, (x + 20) * Z, (y + 23) * Z), 20, 160, rgb('ffa6cb'), 2 * Z)
c.rect(0, 262, 640, 288, 'fff9ee')
c.stamp(.3, 0, 2)

os.makedirs(HERE + '/maps', exist_ok=True)
atlas.save(HERE + '/maps/Acts_Paint.png', optimize=True)
orm.save(HERE + '/maps/Acts_ORM.png', optimize=True)
print('OUT painted')
