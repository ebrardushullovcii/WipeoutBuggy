"""Copies the finished atlas of the seagulls and the crabs and paints four small pictures into its empty strip: python paint.py

Everything else stays pixel for pixel as it is, so the finished weapons look the same with the new maps. Needs Pillow and NumPy.
"""
import os
import random
from math import cos, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from regions import NEW

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MAPS = os.path.join(ART, 'more-weapons', 'source', 'maps')
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
Z = 4                                    # drawn four times as large
INK, CREAM, YELLOW, RED = '#0b1b30', '#fff4d8', '#ffc21c', '#e8382e'

colour = Image.open(os.path.join(MAPS, 'Weapons4_Paint.png')).convert('RGB')
orm = Image.open(os.path.join(MAPS, 'Weapons4_ORM.png')).convert('RGB')


def canvas(name, fill):
    w, h = NEW[name][2:]
    im = Image.new('RGB', (w * Z, h * Z), fill)
    return im, ImageDraw.Draw(im)


def text(d, x, y, size, words, fill, width=1e9):
    f = ImageFont.truetype(FONT, int(size * Z))
    f = ImageFont.truetype(FONT, int(size * Z * min(1, width * Z / f.getlength(words))))
    d.text((x * Z, y * Z), words, fill, font=f, anchor='mm')


def stamp(name, im, rough, metal=0.):
    x, y, w, h = NEW[name]
    colour.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    orm.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + w, y + h))


# the warning sign, already scratched by all the crabs who did not read it
im, d = canvas('sign', YELLOW)
d.rounded_rectangle([7 * Z, 7 * Z, 249 * Z, 249 * Z], 20 * Z, outline=INK, width=9 * Z)
text(d, 128, 53, 54, 'MAX.', INK, 200)
text(d, 128, 127, 112, '3', RED)
text(d, 128, 207, 58, 'CRABS', INK, 206)
random.seed(3)
for _ in range(26):
    x, y, a = random.uniform(16, 240), random.uniform(16, 240), random.uniform(-.5, .5)
    l = random.uniform(5, 17)
    d.line([x * Z, y * Z, (x + l * cos(a)) * Z, (y + l * sin(a)) * Z], '#ffe08a', int(1.4 * Z))
stamp('sign', im, .42)

# the price tag on the loot
im, d = canvas('tag', CREAM)
d.rounded_rectangle([8 * Z, 8 * Z, 248 * Z, 248 * Z], 22 * Z, outline=RED, width=9 * Z)
text(d, 128, 66, 50, 'FOR SALE', INK, 206)
text(d, 128, 160, 100, '1 FRY', RED, 208)
stamp('tag', im, .6)

# ribbed wool: v runs along the ribs
im, d = canvas('knit', '#101a2c')
for i in range(16):
    for j in range(24):
        x, y = i * 16 * Z, j * 256 / 24 * Z
        d.polygon([(x + 1 * Z, y), (x + 8 * Z, y + 6 * Z), (x + 8 * Z, y + 15 * Z), (x + 1 * Z, y + 9 * Z)], '#223450')
        d.polygon([(x + 15 * Z, y), (x + 8 * Z, y + 6 * Z), (x + 8 * Z, y + 15 * Z), (x + 15 * Z, y + 9 * Z)], '#1a2942')
stamp('knit', im, .85)

im, d = canvas('plank', '#c98846')
for i in range(4):
    d.rectangle([0, i * 64 * Z, 256 * Z, (i * 64 + 3) * Z], '#7d4a22')
    for _ in range(7):
        y, x = i * 64 + random.uniform(9, 58), random.uniform(0, 200)
        d.line([x * Z, y * Z, (x + random.uniform(20, 90)) * Z, (y + random.uniform(-2, 2)) * Z], '#ab6c34', int(1.6 * Z))
stamp('plank', im, .7)

os.makedirs(os.path.join(HERE, 'maps'), exist_ok=True)
colour.save(os.path.join(HERE, 'maps', 'Evolved4_Paint.png'))
orm.save(os.path.join(HERE, 'maps', 'Evolved4_ORM.png'))
print('OUT maps')
