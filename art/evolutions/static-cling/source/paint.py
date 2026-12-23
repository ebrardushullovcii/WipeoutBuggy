"""Paints the colour map and the roughness/metal map that both evolutions share: python paint.py. Needs Pillow and NumPy."""
import importlib.util
import os
import random
from math import cos, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from regions import ART5, ART6, NEW, OLD5, OLD6, R

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FONT = ART + '/screens/fonts/BowlbyOne-Regular.ttf'
K = 2                                       # drawn at twice the size
noise = np.random.default_rng(5)
colour, orm = Image.new('RGB', (2048, 2048), '#1c3a58'), Image.new('RGB', (2048, 2048), (255, 110, 0))


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def copy_old(folder, sheet, regions, names):
    """Takes finished regions over from the map of an older weapon."""
    spec = importlib.util.spec_from_file_location(regions, f'{ART}/{folder}/source/{regions}.py')
    old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    for kind, target in (('Paint', colour), ('ORM', orm)):
        im = Image.open(f'{ART}/{folder}/source/maps/{sheet}_{kind}.png').convert('RGB')
        for n in names:
            x, y, w, h = old.R[n]
            target.paste(im.crop((x, y, x + w, y + h)).resize(R[n][2:], Image.LANCZOS), R[n][:2])


class Sheet:
    """One region, drawn in its own pixels with the origin at the upper left."""

    def __init__(s, name, low, high):
        s.name = name; s.w, s.h = R[name][2:]
        t = np.linspace(1, 0, s.h * K)[:, None, None]
        a = np.array(rgb(low)) * (1 - t) + np.array(rgb(high)) * t
        s.im = Image.fromarray(np.uint8(np.broadcast_to(a, (s.h * K, s.w * K, 3)))); s.d = ImageDraw.Draw(s.im)

    def poly(s, pts, c): s.d.polygon([(x * K, y * K) for x, y in pts], rgb(c))
    def oval(s, x, y, a, b, c): s.d.ellipse(((x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K), rgb(c))
    def rect(s, x, y, u, v, c, r=0): s.d.rounded_rectangle((x * K, y * K, u * K, v * K), r * K, rgb(c))

    def line(s, pts, c, w):
        s.d.line([(x * K, y * K) for x, y in pts], rgb(c), round(w * K), joint='curve')
        for x, y in (pts[0], pts[-1]): s.oval(x, y, w / 2, w / 2, c)

    def text(s, x, y, size, t, c, edge=0, edge_c='0b1b30'):
        s.d.text((x * K, y * K), t, rgb(c), font=ImageFont.truetype(FONT, round(size * K)), anchor='mm', stroke_width=round(edge * K), stroke_fill=rgb(edge_c))

    def done(s, rough=.35, metal=0, grain=2.5):
        x, y, w, h = R[s.name]

        def field(cell):
            a = noise.normal(0, 1, (max(2, h // cell), max(2, w // cell))).astype('f')
            return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))
        a = np.asarray(s.im.resize((w, h), Image.LANCZOS)).astype('f')
        a = a * (1 + .0075 * grain * (field(2) * .45 + field(14) * .7 + field(46) * .8)[..., None])
        colour.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y))
        o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8((rough + .022 * field(9) + .03 * field(40)).clip(.04, 1) * 255); o[..., 2] = round(metal * 255)
        orm.paste(Image.fromarray(o), (x, y))


copy_old('last-weapons', 'Weapons6', 'regions', OLD6 + tuple(ART6))
copy_old('more-weapons', 'Weapons5', 'regions5', OLD5 + tuple(ART5))

for name, (a, b, rough, metal) in NEW.items():
    s = Sheet(name, a, b); random.seed(name)
    if name.startswith('peg'):
        for i in range(26):
            y = random.uniform(0, s.h)
            s.line([(x, y + 3 * sin(x * .06 + i)) for x in range(-4, s.w + 8, 6)], '%02x%02x%02x' % mix(a, b, random.random()), random.uniform(.8, 2.4))
    s.done(rough, metal, 1.5 if name.startswith('ray') else 3.5)

# a striped sock, along v from the toe to the cuff
s = Sheet('sock', 'f2ead8', 'fffaf0')
for i, c in enumerate(('e2413a', '17a596', 'e2413a', '17a596')): s.rect(0, 96 + 56 * i, s.w, 122 + 56 * i, c)
s.rect(0, 0, s.w, 44, 'e2413a'); s.rect(0, 284, s.w, 320, 'e2413a')
for x in range(4, s.w, 9): s.line([(x, 2), (x, 42)], 'b52a2a', 2)
s.done(.8, 0, 5)

# the sign on her cushion, with the symbol from every washing label
s = Sheet('tumble', 'f5a50c', 'ffd840'); s.rect(9, 9, 503, 343, '0b1b30', 26); s.rect(18, 18, 494, 334, 'ffcb2e', 20)
s.rect(42, 86, 214, 258, '0b1b30', 14); s.rect(55, 99, 201, 245, 'fff6dc', 8); s.oval(128, 172, 60, 60, '0b1b30'); s.oval(128, 172, 47, 47, 'fff6dc')
for d in (-1, 1): s.line([(128 - 96 * d, 76), (128 + 96 * d, 268)], 'e0202c', 20)
s.text(355, 86, 52, 'DO NOT', '0b1b30'); s.text(355, 172, 58, 'TUMBLE', 'e0202c'); s.text(355, 262, 70, 'DRY', '0b1b30'); s.done(.4, 0, 2)

s = Sheet('tiny', '0b1b30', '1c3a58'); s.rect(8, 8, 504, 248, 'ffcb2e', 24); s.rect(18, 18, 494, 238, '14243c', 18)
s.text(256, 80, 66, "WHO'S TINY", 'fff6dc'); s.text(256, 172, 88, 'NOW?', 'ffd23a'); s.done(.4, 0, 2)


def glass(name):
    """Silver mirror glass with diagonal shine."""
    s = Sheet(name, '7fc4e8', 'd8f4ff'); w, h = s.w, s.h
    for x, b in ((-.18, .20), (.20, .07), (.70, .13)): s.poly([(w * x, h), (w * (x + b), h), (w * (x + b + .5), 0), (w * (x + .5), 0)], 'effbff')
    return s


def reflection(name, kx, ky, crown):
    """What an ant sees in a fairground mirror: himself, pulled long or squashed wide."""
    s = glass(name); X, Y = (lambda x: 256 + x * kx), (lambda y: 344 + y * ky); dark, mid, light = '2c0a0c', '8c2a1e', 'c85a3a'
    o = lambda x, y, a, b, c: s.oval(X(x), Y(y), a * kx, b * ky, c)
    l = lambda p, c, w: s.line([(X(x), Y(y)) for x, y in p], c, w)
    for d in (-1, 1):
        for y in (40, 70, 100): l([(30 * d, y), (112 * d, y + 14), (124 * d, y + 74)], dark, 13)
        l([(28 * d, -150), (56 * d, -206), (88 * d, -214)], dark, 9); o(92 * d, -216, 12, 12, dark)
        # hands on the hips, very pleased
        l([(44 * d, 4), (110 * d, 6), (62 * d, 52)], dark, 15)
    o(0, 132, 80, 76, dark); o(0, 130, 72, 68, mid)
    for y in (108, 146): l([(-58, y), (0, y + 12), (58, y)], light, 9)
    o(0, 22, 50, 56, dark); o(0, 20, 43, 48, mid); o(0, -92, 88, 76, dark); o(0, -94, 80, 68, mid)
    for d in (-1, 1):
        o(36 * d, -104, 32, 36, dark); o(36 * d, -104, 27, 31, 'fffdf4'); o(32 * d, -98, 14, 17, '0a0a18'); o(26 * d, -106, 5, 6, 'ffffff')
        l([(12 * d, -142), (40 * d, -152), (68 * d, -140)], dark, 10)
    l([(-34, -56), (-16, -44), (16, -44), (34, -56)], 'fff6dc', 11)
    if crown: s.poly([(X(x), Y(y)) for x, y in ((-54, -148), (-66, -212), (-30, -180), (0, -226), (30, -180), (66, -212), (54, -148))], 'ffc21e')
    s.done(.10, .15, .5)


reflection('thin', .50, 1.28, False)
reflection('wide', 1.72, .82, True)
s = glass('pocket'); s.done(.10, .15, .5)

# the back of the mirrors: a cameo, like on a good old vanity set
s = Sheet('cameo', '5a22b8', 'a45cf5')
for i in range(28):
    t = tau * i / 28; s.oval(256 + 222 * cos(t), 320 + 284 * sin(t), 11, 11, 'ffd23a')
s.oval(256, 320, 192, 250, 'ffd23a'); s.oval(256, 320, 178, 235, '34107a')
p = 'fff0d2'
s.oval(256, 268, 92, 80, p); s.oval(256, 398, 52, 56, p); s.oval(256, 500, 92, 40, p); s.poly([(216, 330), (296, 330), (290, 400), (222, 400)], p)
for d in (-1, 1):
    s.line([(256 + 34 * d, 208), (256 + 62 * d, 150), (256 + 104 * d, 142)], p, 13); s.oval(256 + 108 * d, 142, 16, 16, p)
    s.oval(256 + 36 * d, 262, 25, 28, '34107a')
s.line([(222, 310), (240, 322), (272, 322), (290, 310)], '34107a', 9)
s.done(.28, 0, 2)

os.makedirs(HERE + '/maps', exist_ok=True)
colour.save(HERE + '/maps/Evolutions_Bounce_Paint.png'); orm.save(HERE + '/maps/Evolutions_Bounce_ORM.png')
