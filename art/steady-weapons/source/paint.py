"""The picture for all three weapons: the swatches of last-weapons, with the ducks, bats and bottles painted over. python paint.py writes maps/Steady_*.png"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); OLD = ART + '/last-weapons/source/maps/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from regions import R
P = Image.open(OLD + 'Weapons6_Paint.png').convert('RGB'); O = Image.open(OLD + 'Weapons6_ORM.png').convert('RGB'); K = 3; rnd = random.Random(4)
FONT = lambda px: ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', px * K)
CREAM, NAVY, RED, CORAL, YELLOW, TEAL, GOLD = '#fff4d8', '#0f2038', '#d3252a', '#f4573f', '#ffc928', '#17b8a6', '#f0b03c'


def canvas(name, bg): x, y, w, h = R[name]; i = Image.new('RGB', (w * K, h * K), bg); return i, ImageDraw.Draw(i), w, h
def paste(name, im, rough=.4):
    x, y, w, h = R[name]; im = im.resize((w, h), Image.LANCZOS); a = np.asarray(im).astype(float); g = np.random.default_rng(3).normal(0, 1, (h // 12 + 2, w // 12 + 2)); g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC))
    P.paste(Image.fromarray(np.clip(a + g[..., None] * 4, 0, 255).astype(np.uint8)), (x, y)); O.paste((255, int(rough * 255), 0), (x, y, x + w, y + h))
def text(d, at, s, px, fill, edge=None, wide=0): d.text((at[0] * K, at[1] * K), s, font=FONT(px), fill=fill, anchor='mm', stroke_width=wide * K, stroke_fill=edge)


# the sign on the bucket, with light bulbs around it
i, d, w, h = canvas('popcorn', RED); d.rounded_rectangle((10 * K, 10 * K, (w - 10) * K, (h - 10) * K), 34 * K, outline=GOLD, width=26 * K)
for k in range(40):
    t = k / 40 * 2 * (w + h - 92); q = [(w - 46, 0), (0, h - 46), (-(w - 46), 0), (0, -(h - 46))]; x, y = 23., 23.
    for dx, dy in q:
        l = abs(dx) + abs(dy); s = min(t, l); x += dx / l * s; y += dy / l * s; t -= s
        if t <= 0: break
    d.ellipse(((x - 9) * K, (y - 9) * K, (x + 9) * K, (y + 9) * K), fill=CREAM if k % 2 else YELLOW)
text(d, (w / 2, h / 2 - 4), 'POPCORN', 74, CREAM, NAVY, 7); paste('popcorn', i)
i, d, w, h = canvas('showing', NAVY); d.rounded_rectangle((12 * K, 12 * K, (w - 12) * K, (h - 12) * K), 26 * K, outline=YELLOW, width=9 * K); text(d, (w / 2, 74), 'TONIGHT', 46, YELLOW); text(d, (w / 2, 164), 'WIPEOUT III', 64, CREAM); paste('showing', i)
# red and cream stripes from the bottom to the top
i, d, w, h = canvas('stripesv', CREAM); [d.rectangle((k * w / 4 * K, 0, (k + .5) * w / 4 * K, h * K), fill=RED) for k in range(4)]; paste('stripesv', i)
# a film strip
i, d, w, h = canvas('film', '#141a26'); [d.rounded_rectangle(((k * w / 4 + 7) * K, 54 * K, ((k + 1) * w / 4 - 7) * K, (h - 54) * K), 8 * K, fill=c) for k, c in enumerate((TEAL, YELLOW, CORAL, CREAM))]
[d.rounded_rectangle(((k * w / 8 + 8) * K, y * K, ((k + 1) * w / 8 - 8) * K, (y + 24) * K), 4 * K, fill=CREAM) for k in range(8) for y in (14, h - 38)]; paste('film', i, .25)
# what stands on the glass, and on the shoe box
i, d, w, h = canvas('squirt', YELLOW); d.rounded_rectangle((12 * K, 12 * K, (w - 12) * K, (h - 12) * K), 24 * K, outline=NAVY, width=9 * K); text(d, (w / 2, 72), 'IN CASE OF', 38, NAVY); text(d, (w / 2, 128), 'SURFERS', 58, RED); text(d, (w / 2, 192), 'SQUIRT', 52, NAVY); paste('squirt', i)
i, d, w, h = canvas('shoebox', TEAL); d.rectangle((0, 0, w * K, 58 * K), fill=CREAM); d.rectangle((0, 58 * K, w * K, 68 * K), fill=NAVY); text(d, (w / 2, 150), '50 PAIRS', 74, CREAM, NAVY, 7); text(d, (w / 2, 252), 'ALL IN SIZE 1', 42, YELLOW, NAVY, 5); paste('shoebox', i)
# the top of a flip-flop: a worn foot in rubber rings. One per colour, toes up
for n, (a, b) in dict(sole1=('#ff7a58', '#e23a2c'), sole2=('#2ce0c4', '#058a80'), sole3=('#ffe04a', '#f59a06'), sole4=('#9b80ff', '#4a2cc0')).items():
    i, d, w, h = canvas(n, a)
    for k in range(9): d.line([(x * K, (k * h / 8 + 7 * math.sin(x / w * 12.6)) * K) for x in range(0, w + 4, 4)], fill=b, width=7 * K)
    d.ellipse((w * .30 * K, h * .60 * K, w * .70 * K, h * .92 * K), fill=b); d.ellipse((w * .26 * K, h * .20 * K, w * .74 * K, h * .52 * K), fill=b); d.rectangle((w * .36 * K, h * .40 * K, w * .62 * K, h * .74 * K), fill=b)
    [d.ellipse(((x - r) * w * K, (y * h - r * w) * K, (x + r) * w * K, (y * h + r * w) * K), fill=b) for x, y, r in ((.33, .135, .075), (.47, .10, .062), (.58, .115, .055), (.67, .15, .05), (.74, .20, .045))]; paste(n, i, .55)
# goldfish scales, brighter to the top
i, d, w, h = canvas('scales', '#ff8a1c'); s = 40
for r in range(-1, h // 24 + 2):
    for c in range(-1, w // s + 2): x, y = c * s + (r % 2) * s / 2, h - r * 24; f = max(0, min(1, y / h)); col = tuple(int(p + (q - p) * f) for p, q in zip((255, 188, 64), (240, 92, 20))); d.ellipse(((x - 23) * K, (y - 23) * K, (x + 23) * K, (y + 23) * K), fill=col, outline='#d9480f', width=3 * K)
paste('scales', i, .22)
P.save(HERE + '/maps/Steady_Paint.png', optimize=True); O.save(HERE + '/maps/Steady_ORM.png', optimize=True)
# water that flows along u. It repeats on both sides
n = 256; y, x = np.mgrid[:n, :n] / n; t = 2 * np.pi; f = .5 + .5 * np.sin(t * (y * 3 + .22 * np.sin(t * x) + .1 * np.sin(t * 2 * x + 1))); g = .5 + .5 * np.sin(t * (y * 5 - .16 * np.sin(t * x + 2)) + 1); a = np.clip(f ** 6 + .55 * g ** 9, 0, 1)[..., None]
col = np.array((26, 150, 232)) * (1 - .35 * f[..., None]) + np.array((90, 215, 250)) * .35 * f[..., None]; Image.fromarray(np.clip(col * (1 - a) + 255 * a, 0, 255).astype(np.uint8)).save(HERE + '/maps/Steady_Water.png', optimize=True); print('painted')
