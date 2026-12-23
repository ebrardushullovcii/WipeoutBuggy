"""Paints this evolution's own colour and roughness/metal map: python paint.py. Needs Pillow and NumPy."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from regions import NAME, R

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
K = 2
paint, orm = Image.new('RGB', (4096, 4096), '#ff7fb0'), Image.new('RGB', (4096, 4096), (255, 50, 0))
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def put(n, im, rough):
    x, y, w, h = [a * K for a in R[n]]
    paint.paste(im.resize((w, h), Image.LANCZOS), (x, y)); orm.paste((255, round(rough * 255), 0), (x, y, x + w, y + h))


def swatch(n, low, high, rough):
    v = np.linspace(1, 0, 384)[:, None, None]; put(n, Image.fromarray(np.uint8(np.broadcast_to(C(low) * (1 - v) + C(high) * v, (384, 256, 3)))), rough)


swatch('stretch', 'ff8db9', 'ffc4da', .10); swatch('over', 'f7629c', 'ffa3c6', .12); swatch('shade', 'd01a63', 'ee4a8c', .22); swatch('skin', 'f0337c', 'ff7fb0', .14)
swatch('gas', '9ed62c', 'e6f77a', .55); swatch('gasdk', '5fa81c', '9ed62c', .55); swatch('china', 'dfe9ee', 'ffffff', .12); swatch('back', 'b5161d', 'e23a2c', .45)

# the belly: printed feathers, pulled apart where he is fullest, and four welded seams
W, H = 2048, 1536
v, u = np.mgrid[0:H, 0:W]; u = (u + .5) / W; v = 1 - (v + .5) / H
fat = np.exp(-((v - .56) / .24) ** 2)
a = np.stack([np.interp(v, [0, .22, .5, .8, 1], [C(c)[k] for c in ('c2125c', 'ee3a82', 'ff6aa3', 'ff8ab5', 'ff9cc2')]) for k in range(3)], -1)
m = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(m); cols = 20; cw = W * 2 / cols
for j in range(9):                      # hems of the printed feathers
    for i in range(-1, cols + 1): x = (i + .5 * (j % 2)) * cw; y = H * 2 * (j + .2) / 9; d.arc((x, y - cw * .72, x + cw, y + cw * .72), 0, 180, fill=255, width=16)
rim = np.asarray(m.resize((W, H), Image.LANCZOS), float) / 255 * (.85 - .55 * fat)
a = a * (1 - rim[..., None]) + C('ffd9e7') * rim[..., None]
a = a * (1 - .34 * fat[..., None]) + C('ffa6c9') * .34 * fat[..., None]
for s in (0, .25, .5, .75, 1):
    d_ = np.abs(u - s) * W; q = np.clip(1 - d_ / 11, 0, 1); a = a * (1 - .8 * q[..., None]) + C('d42468') * .8 * q[..., None]
    q = np.clip(1 - np.abs(d_ - 20) / 6, 0, 1) * (np.sin(v * 420) > -.2); a = a * (1 - .5 * q[..., None]) + C('ffd3e4') * .5 * q[..., None]
put('belly', Image.fromarray(np.uint8(a.clip(0, 255))), .13)

# the bib of a lobster restaurant, but it is not lobster
Z = 1280; im = Image.new('RGB', (Z, Z), '#fffaf0'); d = ImageDraw.Draw(im)
for i in range(16):
    for j in range(16):
        if (i + j) % 2 and (i < 2 or j < 2 or i > 13 or j > 13): d.rectangle((i * 80, j * 80, i * 80 + 80, j * 80 + 80), fill='#e23a2c')
d.rectangle((160, 160, Z - 160, Z - 160), outline='#b5161d', width=14)
red = '#e23a2c'
def limb(p, w): d.line(p, fill=red, width=w, joint='curve'); [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=red) for x, y in p]
d.ellipse((520, 250, 760, 490), fill=red); d.polygon([(500, 330), (560, 215), (620, 262), (660, 200), (700, 262), (775, 230), (780, 340)], fill=red)        # a surfer with his hands up
limb([(640, 480), (640, 760)], 170); limb([(590, 560), (430, 500), (370, 330)], 70); limb([(690, 560), (850, 500), (910, 330)], 70); limb([(600, 780), (520, 930), (560, 1060)], 84); limb([(680, 780), (770, 920), (730, 1060)], 84)
for x, y in ((370, 300), (910, 300)): [d.ellipse((x + q - 26, y - 62 - 14 * (q == 0), x + q + 26, y + 30), fill=red) for q in (-44, 0, 44)]
d.ellipse((575, 335, 625, 395), fill='#fffaf0'); d.ellipse((655, 335, 705, 395), fill='#fffaf0'); d.chord((580, 380, 700, 465), 10, 170, fill='#fffaf0')
put('bib', im, .55)

im = Image.new('RGB', (1536, 800), '#b5161d'); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 36, 1500, 764), 70, fill='#fff4d8', outline='#ffc21c', width=22)
for s, y, z, c in (('ALL YOU', 235, 262, '#0b1b30'), ('CAN EAT', 545, 262, '#e23a2c')): d.text((768, y), s, font=ImageFont.truetype(FONT, z), fill=c, anchor='mm')
put('eat', im, .4)
for i, n in ((paint, 'Paint'), (orm, 'ORM')): i.resize((2048, 2048), Image.LANCZOS).save(os.path.join(HERE, 'maps', '%s_%s.png' % (NAME, n)))
