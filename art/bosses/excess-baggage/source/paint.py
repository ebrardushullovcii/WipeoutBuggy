"""Draws the flat art for Excess Baggage: stickers, tags, patterns, the family photo. python paint.py [names]
Lettering is the game's own font. Everything here is drawn by this script."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, sys, random
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
NAVY, CREAM, RED, GOLD, SEA, SKY, DARK, ORANGE, GREEN, WHITE = '#13294a', '#fff0cf', '#ee3a22', '#ffb41c', '#0fa8a8', '#7fd6f5', '#28111a', '#ff7a22', '#4f9a3c', '#fffaf0'
S = 2; ONLY = sys.argv[1:]


class Art:
    def __init__(s, w, h, bg=(0, 0, 0, 0)): s.w, s.h = w, h; s.im = Image.new('RGBA', (w * S, h * S), bg); s.d = ImageDraw.Draw(s.im)
    def poly(s, p, c): s.d.polygon([(x * S, y * S) for x, y in p], c)
    def rect(s, a, b, c, d, col, r=0): s.d.rounded_rectangle((a * S, b * S, c * S, d * S), r * S, col)
    def oval(s, x, y, a, b, c): s.d.ellipse(((x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S), c)
    def line(s, p, c, w): s.d.line([(x * S, y * S) for x, y in p], c, max(1, round(w * S)), 'curve')

    def text(s, x, y, size, t, c, rot=0, stroke=0, sc=None, sx=1):
        f = ImageFont.truetype(FONT, round(size * S)); W, H = round(f.getlength(t) + 6 * size * S), round(size * S * 3); lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
        d.text((W / 2, H / 2), t, c, f, 'mm', stroke_width=round(stroke * S), stroke_fill=sc or c)
        if sx != 1: lay = lay.resize((round(W * sx), H), Image.LANCZOS)
        if rot: lay = lay.rotate(rot, Image.BICUBIC, expand=True)
        full = Image.new('RGBA', s.im.size); full.paste(lay, (round(x * S - lay.width / 2), round(y * S - lay.height / 2))); s.im = Image.alpha_composite(s.im, full); s.d = ImageDraw.Draw(s.im)

    def arc(s, x, y, r, size, t, c, mid=90, spread=1.0, inside=False):
        """Letters around a circle, mid in degrees (90 is the top)."""
        f = ImageFont.truetype(FONT, round(size * S)); w = [f.getlength(q) / S * spread for q in t]; a = radians(mid) + (sum(w) / r / 2) * (-1 if inside else 1)
        for q, k in zip(t, w):
            a += (k / r / 2) * (1 if inside else -1); s.text(x + r * cos(a), y - r * sin(a), size, q, c, degrees(a) - 90 + (180 if inside else 0)); a += (k / r / 2) * (1 if inside else -1)

    def clip(s, mask):
        """Keep only what is inside mask, a function that draws a white shape on an L image."""
        m = Image.new('L', s.im.size, 0); mask(ImageDraw.Draw(m)); a = s.im.split()[3]; s.im.putalpha(Image.fromarray(np.minimum(np.asarray(a), np.asarray(m)))); s.d = ImageDraw.Draw(s.im)

    def save(s, name, wear=0, seed=1, flip=False):
        if ONLY and name not in ONLY: return
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        if flip: im = im.rotate(180)
        if wear:      # nine years on the belt: little chips and a grubby film
            r = np.random.default_rng(seed); a = np.asarray(im).astype('f').copy(); n = lambda k: np.asarray(Image.fromarray(r.normal(0, 1, (max(2, s.h // k), max(2, s.w // k))).astype('f')).resize((s.w, s.h), Image.BICUBIC))
            chip = (n(4) + n(15) * .9 + n(60) * .9) > 3.1; film = np.clip(n(40) * .5 + n(9) * .2, 0, 1)[..., None] * wear * .5
            a[..., :3] = a[..., :3] * (1 - film) + np.array((196, 160, 112)) * film; a[..., :3] = np.where(chip[..., None], a[..., :3] * .35 + np.array((225, 205, 170)) * .65, a[..., :3]); im = Image.fromarray(np.uint8(a.clip(0, 255)), 'RGBA')
        im.save(os.path.join(OUT, name + '.png')); print(name)


def disc(d, x, y, r): d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), 255)
def round_sticker(rim, inner): a = Art(512, 512); a.oval(256, 256, 250, 250, WHITE); a.oval(256, 256, 236, 236, rim); a.oval(256, 256, 168, 168, inner); return a
def ring_over(a, rim, edge=CREAM):      # paints the ring again over a scene that spilled out
    m = Image.new('L', a.im.size, 0); d = ImageDraw.Draw(m); disc(d, 256, 256, 236); d.ellipse(((256 - 168) * S, (256 - 168) * S, (256 + 168) * S, (256 + 168) * S), 0); a.im.paste(Image.new('RGBA', a.im.size, rim), (0, 0), m); a.d = ImageDraw.Draw(a.im)
    a.d.ellipse(((256 - 171) * S, (256 - 171) * S, (256 + 171) * S, (256 + 171) * S), None, edge, 7 * S)
    o = Image.new('L', a.im.size, 0); disc(ImageDraw.Draw(o), 256, 256, 250); a.im.putalpha(o); a.d = ImageDraw.Draw(a.im)
def palm(a, x, y, h, c=GREEN, lean=20):
    pts = [(x + lean * (t ** 2), y - h * t) for t in np.linspace(0, 1, 9)]; a.line(pts, '#8a4f24', 13); tx, ty = pts[-1]
    for ang in (-165, -140, -100, -60, -25, 10): q = [(tx + cos(radians(ang)) * 74 * t, ty + sin(radians(ang)) * 50 * t + 46 * t * t) for t in np.linspace(0, 1, 8)]; a.line(q, c, 15)


# ------------------------------------------------ travel stickers of our maps
a = round_sticker(NAVY, SKY); a.oval(256, 236, 74, 74, GOLD)
for i in range(16): t = tau * i / 16; a.poly([(256 + cos(t + .09) * 84, 236 + sin(t + .09) * 84), (256 + cos(t - .09) * 84, 236 + sin(t - .09) * 84), (256 + cos(t) * 118, 236 + sin(t) * 118)], GOLD)
a.rect(60, 292, 452, 460, SEA); a.poly([(70, 330)] + [(70 + i * 12, 322 - 14 * abs(sin(i * .5))) for i in range(33)] + [(460, 470), (60, 470)], '#12868f'); a.poly([(230, 460), (300, 352), (460, 330), (460, 470)], '#f3cf8c'); palm(a, 352, 372, 150); ring_over(a, NAVY); a.arc(256, 256, 203, 50, 'SUNNY COAST', CREAM, 90); a.arc(256, 256, 203, 38, 'SALTY SOCKS', GOLD, 270, 1.05, True); a.save('sticker_coast', .8, 1)

a = Art(560, 420); a.rect(4, 4, 556, 416, WHITE, 26); a.rect(20, 20, 540, 400, '#ffc46b', 16); a.oval(390, 150, 58, 58, '#fff0b8')
for x, w, h, c in ((20, 200, 190, '#c2502c'), (150, 120, 130, '#a83f28'), (330, 90, 150, '#c2502c'), (440, 100, 210, '#a83f28')): a.poly([(x, 330), (x + w * .12, 330 - h * .8), (x + w * .2, 330 - h), (x + w * .82, 330 - h), (x + w * .9, 330 - h * .75), (x + w, 330)], c); [a.line([(x + w * .1, 330 - h * k), (x + w * .9, 330 - h * k)], '#e27a45', 7) for k in (.35, .62)]
a.rect(20, 306, 540, 400, NAVY, 14); a.rect(20, 306, 540, 340, NAVY); a.text(280, 351, 56, 'REDWATER', CREAM, sx=1.12); a.text(258, 62, 26, 'HOT. DRY. HOT.', NAVY); a.save('sticker_redwater', .8, 2)

a = Art(520, 520); hexa = lambda r: [(260 + r * cos(tau * (i + .5) / 8), 260 + r * sin(tau * (i + .5) / 8)) for i in range(8)]; a.poly(hexa(256), WHITE); a.poly(hexa(240), RED); a.poly(hexa(206), SKY)
a.poly([(78, 206), (442, 206), (400, 396), (120, 396)], '#d9cbb2'); [a.line([(78 + 11 * i, 206 + 47 * i), (442 - 11 * i, 206 + 47 * i)], '#a8967a', 6) for i in range(5)]
for x in (170, 260, 350): a.rect(x - 24, 236, x + 24, 266, NAVY, 5); a.poly([(x - 20, 262), (x + 20, 262), (x + 30, 398), (x - 30, 398)], '#e9fbff'); a.line([(x - 6, 270), (x - 10, 392)], '#7fd6f5', 8)
a.text(260, 164, 58, 'THE DAM', NAVY, stroke=7, sc=CREAM); a.rect(92, 392, 428, 436, SEA); a.text(260, 414, 26, 'IT HOLDS. MOSTLY.', WHITE); a.save('sticker_dam', .8, 3)

a = round_sticker(SEA, '#ffe3a8'); a.poly([(96, 300), (416, 300), (380, 372), (136, 372)], WHITE); a.poly([(96, 300), (416, 300), (408, 318), (104, 318)], RED); a.rect(150, 258, 352, 300, WHITE, 4); a.rect(180, 222, 322, 258, WHITE, 4)
for x in (208, 262): a.poly([(x, 222), (x + 8, 166), (x + 42, 166), (x + 38, 222)], ORANGE); a.rect(x + 5, 176, x + 43, 188, NAVY); [a.oval(x + 30 + 20 * i, 150 - 15 * i, 15 + 4 * i, 12 + 3 * i, '#ffffff') for i in range(3)]
[a.oval(168 + 34 * i, 278, 9, 9, NAVY) for i in range(6)]; a.poly([(60, 372)] + [(60 + 14 * i, 356 + 13 * sin(i * 1.1)) for i in range(30)] + [(460, 470), (60, 470)], '#1e7fc4'); ring_over(a, SEA); a.arc(256, 256, 203, 48, 'CRUISE SHIP', CREAM, 90); a.arc(256, 256, 203, 36, 'EVERYBODY SLIDES', NAVY, 270, 1.05, True); a.save('sticker_ship', .8, 4)

a = Art(420, 540); a.rect(4, 4, 416, 536, WHITE, 60); a.rect(20, 20, 400, 520, GREEN, 48); a.oval(210, 238, 82, 160, GOLD)
for j in range(11):
    for i in range(5):
        x = 210 + (i - 2) * 31 + (j % 2) * 4; y = 100 + j * 27
        if ((x - 210) / 78) ** 2 + ((y - 238) / 150) ** 2 < 1: a.oval(x, y, 13, 11, '#ffdc5e')
a.poly([(210, 420), (96, 330), (74, 190), (150, 280), (196, 400)], '#9fd45a'); a.poly([(210, 420), (324, 330), (346, 190), (270, 280), (224, 400)], '#7cbf45'); a.rect(20, 418, 400, 486, NAVY); a.text(210, 452, 44, 'CORN!', CREAM, sx=1.3); a.save('sticker_corn', .8, 5)

# ------------------------------------------------ tags and signs
def tag(w, h, t, size, c, bg=CREAM, sub=None, sx=1, y=None):
    a = Art(w, h, bg); a.rect(16, 16, w - 16, h - 16, c, 26); a.rect(28, 28, w - 28, h - 28, bg, 18); a.text(w / 2, y or h * .5, size, t, c, sx=sx)
    if sub: a.text(w / 2, h * .82, size * .3, sub, NAVY)
    return a
tag(640, 360, 'HEAVY', 150, RED, sub='REALLY. 9,999 KG.', y=150).save('tag_heavy', .35, 6)
a = Art(640, 360, CREAM); a.rect(16, 16, 624, 344, NAVY, 26); a.rect(28, 28, 612, 332, WHITE, 18); a.text(396, 122, 92, 'NO', RED, sx=1.35); a.text(396, 224, 58, 'LIQUIDS', NAVY); a.oval(126, 180, 88, 88, RED); a.oval(126, 180, 66, 66, WHITE); a.rect(102, 146, 150, 236, SEA, 12); a.rect(114, 124, 138, 150, NAVY, 5); a.line([(68, 122), (184, 238)], RED, 22); a.save('tag_liquids')
tag(512, 400, 'BITES', 118, RED, sub='DO NOT PET', y=172).save('tag_bites')
a = Art(930, 240, RED); a.rect(0, 0, 930, 20, CREAM); a.rect(0, 220, 930, 240, CREAM); a.text(465, 122, 150, 'FRAGILE', CREAM)
a.save('tape_fragile', .25, 7, flip=True)
a = Art(520, 520); a.text(250, 262, 54, 'UNCLAIMED', RED, 13.5); a.text(270, 334, 48, '9 YEARS', RED, 13.5); [a.line([(24 + o, 262), (452 + o, 156), (496 + o, 332), (68 + o, 438), (24 + o, 262), (60, 253)], RED, 10) for o in (0,)]; a.save('stamp_unclaimed')
a = Art(420, 640, '#fff6df'); a.rect(26, 26, 394, 614, NAVY, 22); a.rect(38, 38, 382, 602, '#fff6df', 14); [(a.poly([(x, 470), (x, 280), (x - 48, 280), (x + 32, 130), (x + 112, 280), (x + 64, 280), (x + 64, 470)], NAVY)) for x in (92, 264)]; a.text(210, 538, 40, 'THIS WAY UP', NAVY, sx=.92); a.save('way_up', .5, 8, flip=True)
a = Art(200, 700, '#fffdf5'); r = random.Random(4); y = 200
while y < 560: h = r.choice((5, 8, 12, 16)); a.rect(26, y, 174, y + h, DARK); y += h + r.choice((5, 8, 11))
a.text(100, 90, 72, 'LLI', DARK); a.rect(0, 610, 200, 700, ORANGE); a.text(100, 655, 38, '9 YRS', CREAM); a.save('barcode')

a = Art(480, 200, '#c3ccd2')
for i in range(3): a.rect(16 + 154 * i, 14, 156 + 154 * i, 186, NAVY, 18); a.text(86 + 154 * i, 100, 118, '9', CREAM)
a.save('dials')

# ------------------------------------------------ patterns
def stripes(name, w, h, cols, ang=0, step=40, wear=0):
    a = Art(w, h, cols[0]); n = len(cols); L = w + h
    for i in range(-L // step, 2 * L // step): x = i * step; a.poly([(x, 0), (x + step, 0), (x + step - ang, h), (x - ang, h)], cols[i % n])
    a.save(name, wear)
stripes('tie', 240, 240, (RED, RED, GOLD, RED, RED, CREAM), 240, 40)
stripes('sock_red', 256, 256, (CREAM, RED), 0, 32); stripes('sock_navy', 256, 256, (GOLD, GOLD, NAVY), 0, 256 // 6 + 1)
a = Art(512, 512, '#ff3d8b'); [a.oval(x + dx, y + dy, 64, 64, WHITE) for x, y in ((128, 128), (384, 384)) for dx in (0,) for dy in (0,)]; a.save('dots')
a = Art(512, 512, WHITE)
for x, y in ((110, 120), (366, 120), (238, 330), (494, 330), (-18, 330)): a.oval(x - 21, y - 14, 25, 25, RED); a.oval(x + 21, y - 14, 25, 25, RED); a.poly([(x - 43, y - 1), (x + 43, y - 1), (x, y + 50)], RED)
a.save('hearts')

# ------------------------------------------------ the family on the beach
a = Art(720, 520, WHITE); a.rect(28, 28, 692, 440, '#8fdcf5'); a.oval(590, 96, 42, 42, '#ffe07a'); a.rect(28, 210, 692, 300, SEA); [a.line([(40 + 90 * i, 246 + 12 * (i % 3)), (96 + 90 * i, 246 + 12 * (i % 3))], '#c8f4f2', 6) for i in range(7)]; a.rect(28, 290, 692, 440, '#f4d08e'); palm(a, 92, 380, 210)
def person(x, y, h, skin, top, hair, kind=0):
    w = h * .22; a.rect(x - w * .75, y - h * .32, x - w * .15, y, skin, 6); a.rect(x + w * .15, y - h * .32, x + w * .75, y, skin, 6); a.rect(x - w, y - h * .72, x + w, y - h * .26, top, 14)
    a.line([(x - w * .9, y - h * .64), (x - w * 1.9, y - h * .84)], skin, w * .5); a.line([(x + w * .9, y - h * .64), (x + w * 1.8, y - h * .5)], skin, w * .5); q = h * .17; a.oval(x, y - h * .85, q * 1.1, q * 1.15, hair); a.oval(x, y - h * .8, q, q, skin)
    if kind == 1: a.oval(x, y - h * 1.04, q * .55, q * .5, hair); a.oval(x - q * .4, y - h * .82, q * .34, q * .34, '#ffffff'); a.oval(x + q * .4, y - h * .82, q * .34, q * .34, '#ffffff')
    a.oval(x - q * .4, y - h * .82, q * .14, q * .18, DARK); a.oval(x + q * .4, y - h * .82, q * .14, q * .18, DARK); a.line([(x - q * .45, y - h * .745), (x, y - h * .715), (x + q * .45, y - h * .745)], DARK, q * .14)
person(236, 412, 250, '#eab083', ORANGE, '#5a3018'); person(348, 414, 236, '#c98a5b', '#f7e04a', '#2c1a14'); person(452, 418, 150, '#eab083', GREEN, '#5a3018'); person(152, 420, 200, '#f0c09a', '#b79be0', '#f4f1ee', 1)
a.rect(528, 336, 628, 410, '#ff3d8b', 14); a.rect(560, 316, 596, 342, NAVY, 8); a.rect(565, 325, 591, 344, '#f4d08e', 5); [a.oval(x, y, 8, 8, WHITE) for x, y in ((548, 390), (578, 394), (608, 388), (612, 360))]; a.oval(562, 362, 13, 15, WHITE); a.oval(592, 362, 13, 15, WHITE); a.oval(564, 364, 6, 7, DARK); a.oval(594, 364, 6, 7, DARK); [a.rect(x, 408, x + 9, 424, '#c22a68') for x in (540, 562, 588, 610)]
a.text(360, 480, 40, 'ALL OF US, SUMMER', NAVY); a.save('photo')
