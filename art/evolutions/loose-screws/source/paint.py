"""Paints this evolution's own colour and roughness/metal map: python paint.py. Needs Pillow."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

from regions import NAME, R

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
K = 2                                   # painted at twice the size of the 2048 layout, saved at half of it
S = 2048 * K
paint, orm = Image.new('RGB', (S, S), '#fff4d8'), Image.new('RGB', (S, S), (255, 115, 0))
d, o = ImageDraw.Draw(paint), ImageDraw.Draw(orm)


def box(n): x, y, w, h = R[n]; return x * K, y * K, w * K, h * K
def text(x, y, size, s, colour, tilt=0): d.text((x, y), s, font=ImageFont.truetype(FONT, size), fill=colour, anchor='mm')


x, y, w, h = box('backsoon')
d.rectangle((x, y, x + w, y + h), fill='#ffc21c')
d.rounded_rectangle((x + 40, y + 40, x + w - 40, y + h - 40), 70, fill='#fff4d8', outline='#0b1b30', width=26)
text(x + w / 2, y + h * .33, 330, 'BACK', '#0b1b30'); text(x + w / 2, y + h * .69, 330, 'SOON', '#e23a2c')
o.rectangle((x, y, x + w, y + h), fill=(255, 105, 0))
x, y, w, h = box('signback'); d.rectangle((x, y, x + w, y + h), fill='#0f56b8')
# seasick cheeks: green in the middle, the colour of the fish at the edge
x, y, w, h = box('queasy')
for j in range(64):
    t = 1 - j / 64; q = j / 63; c = [round(a + (b - a) * q) for a, b in zip((74, 160, 173), (168, 226, 74))]
    d.rectangle((x, y, x + w, y + h), fill=tuple(c)) if j == 0 else d.ellipse((x + w / 2 * (1 - t), y + h / 2 * (1 - t), x + w / 2 * (1 + t), y + h / 2 * (1 + t)), fill=tuple(c))
o.rectangle((x, y, x + w, y + h), fill=(255, 80, 0))
os.makedirs(os.path.join(HERE, 'maps'), exist_ok=True)
for im, n in ((paint, 'Paint'), (orm, 'ORM')): im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, 'maps', '%s_%s.png' % (NAME, n)))
