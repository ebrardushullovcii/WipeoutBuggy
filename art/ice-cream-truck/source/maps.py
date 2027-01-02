"""Draws the truck's decals and the waffle. Plain Python with Pillow, NumPy and the open fonts in ../../screens/fonts. The PNGs are committed, so only needed for new art."""
import os, math, random
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True)
CREAM, STRAW, CHERRY, CHOC, MINT, YEL, NAVY = '#fff1d6', '#f0386b', '#d3183a', '#4a2418', '#8fe6cb', '#ffc62e', '#14233b'; SS = 2


def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, f, c, stroke=0, sc=None, slant=0):
    """Text stretched to fill a box."""
    ft = face(f, 400); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 4)
    q = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 4, stroke_fill=sc)
    if slant: k = abs(slant) * q.height; q = q.transform((int(q.width + k), q.height), Image.AFFINE, (1, slant, -k if slant > 0 else 0, 0, 1, 0), Image.BICUBIC)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; im.alpha_composite(q.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def waffle():
    # one tile, repeats in both directions. Colour, and height in the second file
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; k = 2; a, b = (x + y) * k, (x - y) * k; g = np.minimum(np.abs(a % 1 - .5), np.abs(b % 1 - .5)) * 2     # 0 on a ridge, 1 in a dimple
    h = np.clip(1 - (g / .42) ** 1.7, 0, 1); rng = np.random.default_rng(3); z = np.zeros((n, n))
    for s, w in ((8, 1), (32, .6), (128, .4)): q = rng.random((s, s)); q = np.pad(q, 1, mode='wrap'); z += w * np.asarray(Image.fromarray(q.astype('f')).resize((n + 2 * n // s,) * 2, Image.BICUBIC))[n // s:n // s + n, n // s:n // s + n]
    z = (z - z.min()) / (z.max() - z.min()); lo, hi, toast = np.array((190, 104, 30.)), np.array((242, 172, 78.)), np.array((150, 72, 18.))
    c = lo + (hi - lo) * h[..., None]; c = c * (1 - .38 * (z[..., None] ** 2) * (1 - .5 * h[..., None])) + toast * .38 * (z[..., None] ** 2) * (1 - .5 * h[..., None])
    Image.fromarray(c.clip(0, 255).astype('uint8')).save(O + 'waffle.png'); Image.fromarray((h * 255).astype('uint8')).save(O + 'waffle_height.png')


def sign():
    im, d = new(1200, 440); d.rounded_rectangle(S([(6, 6), (1194, 434)]), 44 * SS, CHOC); d.rounded_rectangle(S([(20, 20), (1180, 420)]), 34 * SS, CREAM); d.rounded_rectangle(S([(36, 36), (1164, 404)]), 24 * SS, STRAW)
    fit(im, (70, 66, 560, 250), 'FREE', 'Anton', CREAM, 6, CHOC); fit(im, (70, 268, 1130, 380), 'ICE CREAM', 'Anton', CREAM, 6, CHOC)
    # a cone in the free corner
    for i, (dx, r, c) in enumerate(((0, 62, MINT),)): d.polygon(S([(790, 170), (910, 170), (850, 258)]), YEL); d.ellipse(S([(850 - r, 60), (850 + r, 184)]), c); d.ellipse(S([(836, 44), (866, 74)]), CHERRY)
    fit(im, (950, 84, 1130, 236), '0.00', 'Anton', YEL, 5, CHOC); save(im, 'sign')
    im, d = new(700, 150); d.rounded_rectangle(S([(4, 4), (696, 146)]), 30 * SS, CHOC); d.rounded_rectangle(S([(14, 14), (686, 136)]), 22 * SS, YEL); fit(im, (50, 36, 650, 114), 'TOMORROW', 'Anton', CHOC); save(im, 'tomorrow')


def serving():
    im, d = new(560, 320); d.rounded_rectangle(S([(0, 0), (560, 320)]), 30 * SS, CHOC); d.rounded_rectangle(S([(12, 12), (548, 308)]), 22 * SS, MINT)
    fit(im, (44, 30, 516, 86), 'NOW SERVING', 'Anton', CHOC); d.rounded_rectangle(S([(60, 106), (500, 290)]), 14 * SS, CHOC); save(im, 'serving')
    # number strip once round a reel, 0 to 9
    im, d = new(160, 1600, CREAM)
    for i in range(10): fit(im, (30, i * 160 + 18, 130, i * 160 + 142), str(i), 'Anton', CHOC); d.rectangle(S([(0, i * 160 - 2), (160, i * 160 + 2)]), '#c9b48c')
    save(im, 'digits')


def roundel():
    im, d = new(512, 512); c = 256
    for r, col in ((250, CHOC), (236, CREAM), (212, STRAW), (202, CREAM)): d.ellipse(S([(c - r, c - r), (c + r, c + r)]), col)
    fit(im, (116, 62, 396, 330), '99', 'Anton', CHOC); fit(im, (146, 378, 366, 420), 'FLAVORS', 'Archivo Black', STRAW)
    b, bd = new(512, 512); bd.rounded_rectangle(S([(56, 236), (456, 322)]), 10 * SS, CHERRY); bd.rounded_rectangle(S([(64, 244), (448, 314)]), 6 * SS, None, CREAM, 4 * SS); fit(b, (92, 256, 420, 303), 'SOLD OUT', 'Anton', CREAM)
    im.alpha_composite(b.rotate(9, Image.BICUBIC)); save(im, 'roundel')


def sticker():
    im, d = new(300, 220); d.ellipse(S([(4, 4), (296, 216)]), NAVY); d.ellipse(S([(14, 14), (286, 206)]), CREAM); d.ellipse(S([(22, 22), (278, 198)]), '#18a7a0'); fit(im, (56, 50, 244, 116), 'GENUINE', 'Anton', CREAM); fit(im, (66, 128, 234, 168), 'BUMPER', 'Archivo Black', YEL); save(im, 'sticker')


def plate():
    im, d = new(600, 260); d.rounded_rectangle(S([(2, 2), (598, 258)]), 26 * SS, CHOC); d.rounded_rectangle(S([(12, 12), (588, 248)]), 20 * SS, CREAM); d.rectangle(S([(12, 34), (588, 78)]), STRAW)
    fit(im, (150, 42, 450, 70), 'CONE COUNTY', 'Archivo Black', CREAM); fit(im, (50, 98, 550, 226), 'SUNDAE', 'Anton', CHOC); save(im, 'plate')


def badge():
    im, d = new(512, 512); c = 256; disc = lambda x, y, r, col: d.ellipse(S([(x - r, y - r), (x + r, y + r)]), col); disc(c, c, 252, CHOC); disc(c, c, 236, CREAM); disc(c, c, 214, MINT)
    d.polygon(S([(170, 262), (342, 262), (256, 440)]), '#e29a3c'); [d.line(S([(180 + i * 38, 262), (256 + (i - 2) * 2, 436)]), '#a8621c', 6 * SS) for i in range(5)]; disc(c, 208, 92, STRAW); [disc(172 + i * 42, 266, 26, STRAW) for i in range(5)]; disc(286, 104, 30, CHERRY); save(im, 'badge')


def gauges():
    for i, (lab, a) in enumerate((('MELT', 120), ('KM/H', -60), ('QUEUE', 100), ('CONES', -118))):
        im, d = new(256, 256); c = 128; d.ellipse(S([(8, 8), (248, 248)]), CREAM); d.ellipse(S([(20, 20), (236, 236)]), CHOC)
        for k in range(11): t = math.radians(-130 + 26 * k); r0 = 78 if k % 2 else 68; d.line(S([(c + math.sin(t) * r0, c - math.cos(t) * r0), (c + math.sin(t) * 98, c - math.cos(t) * 98)]), STRAW if k > 7 else CREAM, 7 * SS)
        t = math.radians(a); d.line(S([(c, c), (c + math.sin(t) * 82, c - math.cos(t) * 82)]), YEL, 11 * SS); d.ellipse(S([(113, 113), (143, 143)]), YEL); fit(im, (92, 178, 164, 200), lab, 'Archivo Black', CREAM); save(im, 'gauge%d' % i)


waffle(); sign(); serving(); roundel(); sticker(); plate(); badge(); gauges()
