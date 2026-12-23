"""Flat art for the two geese and their knights, laid over the painted colours before baking. python flat_paint.py      needs Pillow
The letters are the game's own font. Pictures have their bottom at v = 0."""
import os, random
from math import *
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); MAPS = os.path.join(HERE, 'maps'); FONT = os.path.join(HERE, '../../screens/fonts/BowlbyOne-Regular.ttf'); os.makedirs(MAPS, exist_ok=True); random.seed(4)
def new(w, h, c): i = Image.new('RGB', (w * 2, h * 2), c); return i, ImageDraw.Draw(i)
def save(i, n): i.resize((i.width // 2, i.height // 2), Image.Resampling.LANCZOS).save(os.path.join(MAPS, n + '.png'))
def text(d, x, y, t, size, c, wide=None, o=0, oc=None):
    f = ImageFont.truetype(FONT, size * 2)
    if wide:
        while f.getlength(t) > wide * 2: size -= 1; f = ImageFont.truetype(FONT, size * 2)
    d.text((x * 2, y * 2), t, c, font=f, anchor='mm', stroke_width=o * 2, stroke_fill=oc)
def rect(d, x, y, u, v, c): d.rectangle((x * 2, y * 2, u * 2, v * 2), c)
def ell(d, x, y, a, b, c): d.ellipse(((x - a) * 2, (y - b) * 2, (x + a) * 2, (y + b) * 2), c)
def poly(d, p, c): d.polygon([(x * 2, y * 2) for x, y in p], c)

# ---- desert. Saddle blanket: u from the chest to the tail, v from the hem up to the spine, the same for both flanks
i, d = new(768, 384, '#6a2bc4'); rect(d, 0, 352, 768, 384, '#ffc928')
for x in range(0, 768, 48): poly(d, [(x, 352), (x + 24, 318), (x + 48, 352)], '#ffc928'); poly(d, [(x + 10, 352), (x + 24, 332), (x + 38, 352)], '#ff3f8e')
rect(d, 0, 0, 768, 88, '#ff3f8e'); rect(d, 0, 88, 768, 100, '#ffc928'); rect(d, 0, 0, 14, 384, '#ffc928'); rect(d, 754, 0, 768, 384, '#ffc928')
text(d, 500, 244, 'CAMEL', 190, '#fffaf0', 440, 6, '#33106a'); save(i, 'blanket-camel')
i, d = new(256, 256, '#12b5ad')      # flower pot, painted
for x in range(0, 256, 32): poly(d, [(x, 178), (x + 16, 130), (x + 32, 178), (x + 32, 158), (x + 16, 110), (x, 158)], '#fff6e0'); ell(d, x + 16, 206, 6, 6, '#ffc928'); ell(d, x + 16, 84, 6, 6, '#ff3f8e')
save(i, 'pot')
i, d = new(256, 256, '#3aa845')      # cactus: ribs and white spines
for x in range(0, 256, 32):
    rect(d, x, 0, x + 9, 256, '#237a35')
    for y in range(12, 256, 36): d.line(((x + 14) * 2, y * 2, (x + 26) * 2, (y + 12) * 2), '#f4ffd8', 7); d.line(((x + 26) * 2, y * 2, (x + 14) * 2, (y + 12) * 2), '#f4ffd8', 7)
save(i, 'cactus')
i, d = new(256, 1024, '#ffd21f')      # rattlesnake, seen from above in the middle. The rattle is at the bottom
for k in range(12): y = 40 + k * 82; poly(d, [(128, y - 34), (206, y), (128, y + 34), (50, y)], '#1d2440'); poly(d, [(128, y - 15), (164, y), (128, y + 15), (92, y)], '#ff5a2a'); [poly(d, [(x, y + 24), (x + 26, y + 41), (x, y + 58), (x - 26, y + 41)], '#e29a08') for x in (0, 256)]
save(i, 'snake')
i, d = new(256, 256, '#fff6e0')      # an old bathing suit
for y in range(0, 256, 52): rect(d, 0, y, 256, y + 26, '#12a59e')
save(i, 'bathing')

# ---- dam. The doormat: same places as the blanket
i, d = new(768, 384, '#b27a3c')
for _ in range(5200): x, y = random.uniform(0, 768), random.uniform(0, 384); l = random.uniform(3, 9); d.line((x * 2, y * 2, (x + random.uniform(-3, 3)) * 2, (y + l) * 2), random.choice(('#c98f4c', '#9a6530', '#bd8543', '#a87238')), 3)
rect(d, 0, 344, 768, 358, '#4a2412'); rect(d, 22, 0, 36, 358, '#4a2412'); rect(d, 732, 0, 746, 358, '#4a2412'); text(d, 494, 250, 'GO AWAY', 170, '#3a170c', 440); save(i, 'doormat')
i, d = new(384, 540, '#1f6fe0')      # mailbox side: u along it, v from the bottom edge up to the middle of its round top
for y, w, c in ((226, 'NO', '#ffffff'), (324, 'JUNK', '#ffffff'), (424, 'MAIL', '#ffd23c')): text(d, 192, y, w, 104, c, 300)
rect(d, 0, 510, 384, 540, '#1650ac'); save(i, 'mailbox')
i, d = new(256, 256, '#2a7cf0'); text(d, 128, 78, "YOU'VE", 60, '#ffffff', 190); text(d, 128, 126, 'GOT', 56, '#ffffff', 190); text(d, 128, 180, 'GEESE', 66, '#ffd23c', 206); save(i, 'mailbox-door')
i, d = new(256, 160, '#fffdf4'); d.line((0, 0, 256, 176), '#b9b2a0', 8); d.line((512, 0, 256, 176), '#b9b2a0', 8); ell(d, 128, 88, 22, 20, '#e8261c'); save(i, 'letter')
i, d = new(256, 1024, '#c4152c')      # hall carpet, rolled up. Gold borders at both ends
for k in range(11): y = 60 + k * 90; [(poly(d, [(x, y - 38), (x + 46, y), (x, y + 38), (x - 46, y)], '#ffc62e'), poly(d, [(x, y - 24), (x + 29, y), (x, y + 24), (x - 29, y)], '#17306e'), ell(d, x, y, 9, 9, '#ffe9b8')) for x in (0, 128, 256)]; [ell(d, x, y + 45, 9, 9, '#ffc62e') for x in (64, 192)]
for y in (0, 990): rect(d, 0, y, 256, y + 34, '#ffc62e'); rect(d, 0, y + 12, 256, y + 21, '#17306e')
save(i, 'carpet')
i, d = new(256, 256, '#22306e')      # postman's jacket: red tie, gold buttons, u = 0.5 is the front
poly(d, [(100, 0), (156, 0), (128, 84)], '#ffffff'); poly(d, [(119, 0), (137, 0), (141, 66), (128, 84), (115, 66)], '#e8261c'); rect(d, 125, 84, 131, 256, '#141c48'); [ell(d, x, y, 9, 9, '#ffc62e') for y in (112, 164, 216) for x in (106, 150)]; rect(d, 0, 236, 256, 256, '#e8261c'); save(i, 'postman')
i, d = new(256, 256, '#ffe9c4'); text(d, 128, 110, 'FRAGILE', 54, '#d3202a', 150); text(d, 128, 160, 'THIS WAY UP', 30, '#d3202a', 130); save(i, 'egg-stamp')
print('painted', sorted(os.listdir(MAPS)))
