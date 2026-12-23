"""Paints one colour and one roughness/metal picture for each place: python paint.py [Coast Desert Dam]. Needs Pillow and NumPy.
Skin and face come from Finn's part of the crowd's picture, at half size. His mouth is replaced by a small stern one, because the mustache does the talking."""
import os, random, sys
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import *
Z = 2; CROWD = '../../surfers/crowd/source/maps/surfer-crowd-'; FONT = '../../screens/fonts/BowlbyOne-Regular.ttf'
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if type(c) == str else tuple(c)
def mix(a, b, t): return tuple(round(max(0, min(255, x * (1 - t) + y * t))) for x, y in zip(hx(a), hx(b)))
def canvas(n, a, b=None):
    global im, d, W, H
    random.seed(n); W, H = R[n][2], R[n][3]; im = Image.new('RGB', (W * Z, H * Z), hx(a)); d = ImageDraw.Draw(im)
    if b:
        for y in range(H * Z): d.line((0, y, W * Z, y), mix(a, b, 1 - y / H / Z))
def field(w, h, k):
    a = rnd.normal(0, 1, (max(2, h // k), max(2, w // k))).astype('f'); return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))
def stamp(n, rough=.35, metal=0, noise=3.0, grain=0, shiny=None):
    """Into the big picture, with a bit of paper texture. grain adds sand. shiny: mask of places with their own roughness."""
    x, y, w, h = R[n]; a = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS)).astype(float); f = field(w, h, 2) * .45 + field(w, h, 14) * .7 + field(w, h, 46) * .8
    a = a * (1 + .0075 * noise * f[:, :, None]); dry = np.ones((h, w)) if shiny is None else 1 - np.asarray(shiny[0].resize((w, h), Image.Resampling.LANCZOS)) / 255
    if grain:
        s = rnd.random((h, w)); k = (s > .955) * 1. - (s < .05) * 1.; a = a * (1 + grain * dry * (.075 * k + .022 * rnd.normal(0, 1, (h, w)) + .035 * field(w, h, 5)))[:, :, None]
    atlas.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y)); r = rough + .022 * field(w, h, 9) + .03 * field(w, h, 40)
    if shiny is not None: r = r * dry + shiny[1] * (1 - dry)
    o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8(r.clip(.04, 1) * 255); o[..., 2] = round(metal * 255); orm.paste(Image.fromarray(o), (x, y))
def txt(x, y, s, t, c, o=0, oc='0b1b30', turn=0):
    """Text centred on x, y, at most s wide."""
    global im, d
    f = ImageFont.truetype(FONT, 100); b = f.getbbox(t); f = ImageFont.truetype(FONT, int(100 * s * Z / (b[2] - b[0])))
    if not turn: d.text((x * Z, y * Z), t, hx(c), font=f, anchor='mm', stroke_width=int(o * Z), stroke_fill=hx(oc)); return
    l = Image.new('RGBA', im.size); ImageDraw.Draw(l).text((x * Z, y * Z), t, hx(c) + (255,), font=f, anchor='mm', stroke_width=int(o * Z), stroke_fill=hx(oc) + (255,)); l = l.rotate(turn, Image.Resampling.BICUBIC, center=(x * Z, y * Z)); im.paste(l, (0, 0), l); d = ImageDraw.Draw(im)
def ell(x, y, a, b, c, m=None): (m or d).ellipse(((x - a) * Z, (y - b) * Z, (x + a) * Z, (y + b) * Z), 255 if m else hx(c))
def rect(x, y, u, v, c, r=0, m=None): (m or d).rounded_rectangle((x * Z, y * Z, u * Z, v * Z), r * Z, 255 if m else hx(c))
def poly(p, c, m=None): (m or d).polygon([(x * Z, y * Z) for x, y in p], 255 if m else hx(c))
def line(p, c, w):
    d.line([(x * Z, y * Z) for x, y in p], hx(c), max(1, int(w * Z)), joint='curve')
    for x, y in (p[0], p[-1]): ell(x, y, w / 2, w / 2, c)
def star(x, y, r, c, q=.48, turn=0): poly([(x + (r if i % 2 == 0 else r * q) * sin(i * pi / 5 + turn), y - (r if i % 2 == 0 else r * q) * cos(i * pi / 5 + turn)) for i in range(10)], c)
def soft(p, c, blur, k):
    """A soft shade: polygon, colour, blur, strength."""
    global im, d
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([tuple(q) for q in p], round(255 * k)); im.paste(Image.new('RGB', im.size, hx(c)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).resize(im.size)); d = ImageDraw.Draw(im)
def wob(x0, y0, x1, y1, a=2, n=14):
    """A line drawn by hand."""
    p = random.random() * 9; return [(x0 + (x1 - x0) * i / n + a * .4 * sin(i * 1.7 + p), y0 + (y1 - y0) * i / n + a * sin(i * .9 + p)) for i in range(n + 1)]


# ---------------------------------------------------------------- sand
def sandy(n, wet=.22):
    """Dry and light on top, wet and dark at the bottom, with a wavy edge."""
    lo, hi = C('sand'); canvas(n, mix(lo, hi, .15), hi); w = C('wet')[1]
    p = [(x, H * (1 - wet) + 7 * sin(x * tau / W * 3) + 4 * sin(x * tau / W * 7 + 1)) for x in range(0, W + 8, 8)]; soft(p + [(W, H + 40), (0, H + 40)], w, 10, .62)
def C(n): t = SW[n]; return t[4].get(MAP, t[:2])
def groove(p, w=2.2):
    """A line pressed into the sand: dark, with a light lower edge."""
    line([(x, y + w * .75) for x, y in p], mix(C('sand')[1], 'ffffff', .35), w * .7); line(p, C('wet')[0], w)
def bits(k):
    for _ in range(k):
        x, y, q = random.uniform(6, W - 6), random.uniform(H * .3, H - 5), random.uniform(1.2, 3.2); c = random.choice(('fff4e0', 'f8b8a0', 'c88a60', '8a6a50') if MAP != 'Dam' else ('cfd8d4', '8fc8b8', '5a6a60', 'b8a890')); ell(x, y + 1, q * 1.3, q, C('wet')[0]); ell(x, y, q * 1.3, q, c)
def window(x, y, w, h, light='ffd878'):
    """An arched window with somebody's light on, or not."""
    dk = C('inside')[0]; rect(x - w / 2 - 5, y - h / 2 - 5, x + w / 2 + 5, y + h / 2 + 5, C('sanddk')[0], w * .5); rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, light or dk, w * .45)
    if light: rect(x - w / 2, y, x + w / 2, y + h / 2, mix(light, 'ffb040', .4), 3)
    for q in (-1, 1): poly([(x + q * w / 2, y - h * .42), (x + q * w * .10, y - h * .42), (x + q * w * .34, y), (x + q * w / 2, y + h * .46)], ('d8483c', 'fff0d8')[q > 0] if MAP == 'Coast' else ('3a86a8', 'eef4f0')[q > 0])
    line([(x, y - h / 2 + 3), (x, y + h / 2)], C('wet')[0], 3); line([(x - w / 2, y), (x + w / 2, y)], C('wet')[0], 3); rect(x - w / 2 - 9, y + h / 2 + 2, x + w / 2 + 9, y + h / 2 + 11, mix(C('sand')[1], 'ffffff', .3), 4); line([(x - w / 2 - 6, y + h / 2 + 12), (x + w / 2 + 6, y + h / 2 + 12)], C('wet')[0], 2)
def tiles(x0, y0, nx, ny, s, m, miss=.12, seed=3):
    """Bathroom tiles pressed into the mud. Some have already come off."""
    r = random.Random(seed)
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * s + r.uniform(-1, 1), y0 + j * s + r.uniform(-1, 1)
            if r.random() < miss: rect(x + 2, y + 2, x + s - 2, y + s - 2, C('inside')[1], 3); continue
            c = ('f4faf6', '8edcc6')[(i + j) % 2]; rect(x + 1, y + 2.5, x + s - 1, y + s, C('wet')[0], 3); rect(x + 1.5, y + 1.5, x + s - 1.5, y + s - 1.5, c, 3); line([(x + s * .22, y + s * .24), (x + s * .5, y + s * .24)], 'ffffff', 2.4); rect(x + 1.5, y + 1.5, x + s - 1.5, y + s - 1.5, 0, 3, m)
            if r.random() < .16: line([(x + s * .2, y + s * .8), (x + s * .5, y + s * .45), (x + s * .8, y + s * .5)], '8a9a94', 1.4)
def glaze(): m = Image.new('L', im.size); return m, ImageDraw.Draw(m)


def paint_sand():
    # the wall of the ground floor, 3.5 x 2.4 m. The door is cut out of it in the model
    sandy('wall', .20); m, md = glaze()
    if MAP == 'Desert':       # planks, scratched in with a popsicle stick
        for i in range(1, 9): groove(wob(0, i * 57, W, i * 57, 2.2), 2.6)
        for i in range(1, 9):
            for _ in range(3): x = random.uniform(20, W - 20); groove([(x, (i - 1) * 57 + 6), (x + random.uniform(-2, 2), i * 57 - 6)], 2); ell(x + 7, i * 57 - 14, 2, 2, C('wet')[0]); ell(x - 7, i * 57 - 14, 2, 2, C('wet')[0])
    else:
        for i in range(1, 9):
            groove(wob(0, i * 57, W, i * 57, 2.6), 2.6)
            for k in range(7): x = (k + .5 * (i % 2)) * 106 + random.uniform(-8, 8); groove([(x, (i - 1) * 57 + 5), (x + random.uniform(-3, 3), i * 57 - 5)], 2.4)
    if MAP == 'Dam': [tiles(x, y, a, b, 34, md, .14, s) for x, y, a, b, s in ((8, 204, 5, 8, 3), (462, 204, 5, 8, 4), (8, 72, 18, 1, 6))]
    for x in (160, 480): window(x, 152, 54, 78, 'ffd878' if x < 300 else None)
    bits(26); stamp('wall', .95, 0, 3, 1, (m, .13))
    sandy('tower', .20); m, md = glaze()
    for k in range(4): y = 86 + k * 118; soft([(0, y - 9), (W, y - 9), (W, y + 9), (0, y + 9)], C('sanddk')[0], 5, .5); groove(wob(0, y, W, y, 1.6), 3)
    if MAP == 'Dam': tiles(0, 330, 11, 4, 35, md, .2, 8)
    for x, y, l in ((96, 150, 'ffd878'), (288, 262, None), (288, 150, 'ffd878' if MAP != 'Desert' else None)): window(x, y, 44, 64, l)
    bits(16); stamp('tower', .95, 0, 3, 1, (m, .13))
    sandy('keep', .10); m, md = glaze()
    for i in range(1, 6):
        groove(wob(0, i * 66, W, i * 66, 2, 40), 2.6)
        for k in range(14): x = (k + .5 * (i % 2)) * 73 + random.uniform(-5, 5); groove([(x, (i - 1) * 66 + 5), (x, i * 66 - 5)], 2.2)
    for k in range(8): window(64 + k * 128, 130, 42, 66, 'ffd878' if k % 3 else None)
    if MAP == 'Dam': tiles(0, 236, 31, 2, 33, md, .15, 5)
    bits(18); stamp('keep', .95, 0, 3, 1, (m, .13))
    # the heap: handprints, finger marks and what the sea left in it
    sandy('heap', .3)
    for _ in range(26): x, y = random.uniform(30, W - 30), random.uniform(90, H - 60); groove(wob(x, y, x + random.uniform(30, 80), y + random.uniform(-10, 22), 5, 8), 3)
    for x, y in ((180, 240), (640, 190), (880, 300), (420, 330)):
        a = random.uniform(-.4, .4); dk = C('sanddk')[0]; ell(x, y + 14, 24, 20, dk); [line([(x + 26 * sin(a + t) * .6, y + 6 - 20 * cos(a + t) * .5), (x + 52 * sin(a + t), y + 6 - 46 * cos(a + t))], dk, 11) for t in (-.7, -.32, .05, .42)]; line([(x - 20, y + 18), (x - 44, y + 4)], dk, 11)
    bits(60); stamp('heap', .95, 0, 4, 1)
    canvas('top', *C('sand')); [groove(wob(random.uniform(0, 420), y, random.uniform(430, 512), y + random.uniform(-20, 20), 4), 2.2) for y in range(30, 512, 58)]; bits(24); stamp('top', .95, 0, 4, 1)


def paint_hotel():
    # HOTEL. Five stars, and somebody from the ministry of tourism has been here with white paint
    board, dark = dict(Coast=('fff2d4', '173a5e'), Desert=('f4e2bc', '5a3018'), Dam=('eef6f2', '12485a'))[MAP]
    canvas('sign', board)
    for i in range(1, 4): line(wob(0, i * 112, W, i * 112, 1.6, 30), mix(board, '8a5a30', .45), 4)
    for _ in range(46): x, y = random.uniform(0, W), random.uniform(0, H); line([(x, y), (x + random.uniform(20, 90), y + random.uniform(-3, 3))], mix(board, 'b08050', .3), 2)
    d.rounded_rectangle((14 * Z, 14 * Z, (W - 14) * Z, (H - 14) * Z), 26 * Z, outline=hx(dark), width=13 * Z); txt(512, 152, 800, 'HOTEL', 'f0503c' if MAP == 'Coast' else dark, 9, dark if MAP == 'Coast' else board)
    for i in range(5):
        x = 512 + (i - 2) * 158; y = 350; g = i != 0; star(x, y, 64, dark if not g else mix(board, dark, .55), turn=.05 * (i - 2)); star(x, y, 52, 'ffc21e' if not g else mix(board, dark, .16), turn=.05 * (i - 2))
        if g:       # one wide, wet stroke over each: you still see what they used to be
            q = wob(x - 70, y + 24 + random.uniform(-8, 8), x + 70, y - 24 + random.uniform(-8, 8), 5, 8); line([(a, b + 5) for a, b in q], '8c9aa0', 36); line(q, 'ffffff', 35)
            for k in (-36, 14): b = random.uniform(56, 74); line([(x + k + 2, y + 20), (x + k + 2, y + b + 3)], '8c9aa0', 10); line([(x + k, y + 14), (x + k, y + b)], 'ffffff', 10)
    for x in (36, W - 36):
        for y in (36, H - 36): ell(x, y, 9, 9, '6a7680'); ell(x - 2, y - 2, 4, 4, 'dce6ec')
    stamp('sign', .6, 0, 3)
    # what you see through the door: a front desk, keys, and nobody there
    canvas('door', '3a1e10', '6a3a1c'); poly([(0, 512), (448, 512), (330, 380), (118, 380)], 'a86a3a'); [line([(224 + (x - 224) * .5, 380), (x * 1.6 - 134, 512)], '7a4824', 3) for x in range(0, 449, 56)]
    rect(66, 60, 382, 330, 'c89058' if MAP != 'Dam' else '8a9a8c'); [rect(90 + i * 54, 92 + j * 62, 132 + i * 54, 142 + j * 62, '4a2814', 6) for i in range(5) for j in range(3)]
    for i, j, c in ((0, 0, 'ffd23c'), (2, 0, 'ffd23c'), (4, 1, 'ffd23c'), (1, 2, 'ffd23c'), (3, 1, 'ffd23c')): x, y = 111 + i * 54, 108 + j * 62; ell(x, y, 8, 8, c); ell(x, y, 3.5, 3.5, '4a2814'); line([(x, y + 8), (x, y + 25)], c, 5); line([(x, y + 22), (x + 7, y + 22)], c, 5)
    rect(50, 296, 398, 440, '8a4a22', 8); rect(38, 280, 410, 312, 'e8b878', 8); rect(78, 330, 370, 420, '6e3818', 6); txt(224, 374, 250, 'BACK IN 5', 'ffe0a0'); ell(318, 270, 24, 20, 'ffcf38'); rect(290, 270, 346, 282, 'd08a10', 3); ell(318, 248, 5, 5, 'fff0b0')
    soft([(0, 0), (448, 0), (448, 60), (0, 60)], '140804', 30, .8); soft([(0, 0), (40, 0), (40, 512), (0, 512)], '140804', 26, .7); soft([(408, 0), (448, 0), (448, 512), (408, 512)], '140804', 26, .7); stamp('door', .8, 0, 2)
    canvas('permit', 'f6f0dc'); rect(12, 12, 244, 308, '2a5a8c'); rect(18, 18, 238, 302, 'fbf6e6'); txt(128, 46, 196, 'BUILDING', '20303c'); txt(128, 82, 150, 'PERMIT', '20303c'); [line([(34, y), (random.uniform(150, 222), y)], 'a8aeb0', 5) for y in (116, 134, 152)]; rect(70, 262, 100, 290, 'c8ccc8'); d.rounded_rectangle((34 * Z, 176 * Z, 222 * Z, 256 * Z), 12 * Z, outline=hx('d8201c'), width=9 * Z); txt(128, 217, 104, 'NO', 'd8201c'); stamp('permit', .8, 0, 2)
    canvas('permitback', 'f0e8d0'); [line([(14, y), (114, y)], 'd8d0b8', 3) for y in range(16, 120, 14)]; stamp('permitback', .85, 0, 2)
    c = dict(Coast=('c8502e', 'fff0cc'), Desert=('4a7a8c', 'f8ecd0'), Dam=('3a9a88', 'f4fff8'))[MAP]
    canvas('mat', c[0]); [line([(x, 4), (x + random.uniform(-2, 2), 188)], mix(c[0], '000000', random.uniform(0, .22)), 3) for x in range(4, 320, 7)]; d.rounded_rectangle((12 * Z, 12 * Z, 308 * Z, 180 * Z), 8 * Z, outline=hx(c[1]), width=6 * Z); txt(160, 62, 196, 'PLEASE', c[1]); txt(160, 124, 256, 'WIPE OUT', c[1]); stamp('mat', .95, 0, 5)
    canvas('soon', 'd8a868', 'e8bc80'); [line(wob(0, y, 320, y, 1.5), 'b8844a', 2.4) for y in range(10, 256, 21)]; txt(160, 78, 250, 'HOTEL', '4a2410'); txt(160, 160, 220, 'SOON', 'c42a1c'); [star(50 + i * 55, 220, 21, '4a2410') for i in range(5)]; stamp('soon', .85, 0, 4)
    canvas('awning', 'fffaf0'); [rect(x, 0, x + 32, 128, dict(Coast='f0503c', Desert='3a86a8', Dam='2fa890')[MAP]) for x in range(0, 256, 64)]; soft([(0, 96), (256, 96), (256, 140), (0, 140)], '40302a', 12, .35); stamp('awning', .75, 0, 3)
    # popsicle sticks
    canvas('balcony', C('inside')[0]); [(rect(x + 3, 14, x + 25, 128, 'e8c08a', 10), line([(x + 9, 30), (x + 9, 116)], 'd0a468', 2), line([(x + 18, 24), (x + 18, 100)], 'f8dcb0', 2), ell(x + 14, 48, 3, 3, '8a5a30')) for x in range(1, 256, 32)]; rect(-6, 32, 262, 58, 'f4d4a0', 6); rect(-6, 92, 262, 114, 'f0cc94', 6); line([(0, 60), (256, 60)], '9a6a3a', 2.4); line([(0, 116), (256, 116)], '9a6a3a', 2.4); stamp('balcony', .75, 0, 3)
    canvas('flag', dict(Coast='f0503c', Desert='2f88a8', Dam='ffd23c')[MAP]); star(78, 80, 60, 'fffaf0'); star(78, 80, 44, 'ffc21e' if MAP != 'Dam' else '1f8a7c'); rect(160, 28, 256, 60, 'fffaf0'); rect(160, 100, 256, 132, 'fffaf0'); stamp('flag', .75, 0, 3)
    canvas('shell', 'ffc8b0', 'fff0e0'); [line([(64, 124), (64 + 74 * sin(t), 124 - 118 * cos(t))], 'e88a78', 5) for t in (-1, -.66, -.33, 0, .33, .66, 1)]; stamp('shell', .45, 0, 2)
    canvas('star', 'f07838' if MAP == 'Coast' else 'e8c890', 'ffa860' if MAP == 'Coast' else 'fff0c8'); [ell(64 + r * 9 * sin(a * tau / 5), 64 - r * 9 * cos(a * tau / 5), 4.6 - r * .4, 4.6 - r * .4, 'ffe0b8') for a in range(5) for r in range(1, 7)]; stamp('star', .7, 0, 2)
    # batwing doors
    canvas('swing', '9a5c30', 'b87440'); [(rect(28, y, 228, y + 13, 'd89a5c', 3), line([(30, y + 15), (226, y + 15)], '5a3014', 4)) for y in range(40, 220, 22)]; [rect(x, 0, x + 28, 256, 'c4824a', 4) for x in (0, 228)]; [rect(0, y, 256, y + 26, 'c4824a', 4) for y in (0, 230)]; stamp('swing', .7, 0, 4)
    canvas('dots', 'c42a2a' if MAP != 'Desert' else '2f88a8'); [ell(x + 16 * (y // 32 % 2), y, 7, 7, 'fff6e4') for x in range(0, 145, 32) for y in range(0, 145, 32)]; stamp('dots', .6, 0, 2)


def paint_builder():
    big = Image.open(CROWD + 'color.png').convert('RGB').crop((2048, 1024, 4096, 2048)); bo = Image.open(CROWD + 'orm.png').convert('RGB'); k = bo.width / 4096
    p = ImageDraw.Draw(big); a = np.asarray(big).copy()
    # the mouth goes: clean cheek from the side of it, blended in softly
    m = Image.new('L', big.size); ImageDraw.Draw(m).rounded_rectangle((400, 340, 624, 450), 40, 255); m = m.filter(ImageFilter.GaussianBlur(9)); q = big.crop((90, 340, 914, 450)).resize((1, 110), Image.Resampling.BOX); skin = Image.new('RGB', big.size); left = np.asarray(big.crop((240, 0, 380, 512)).resize((1, 512), Image.Resampling.BOX)); right = np.asarray(big.crop((650, 0, 790, 512)).resize((1, 512), Image.Resampling.BOX)); t = np.linspace(0, 1, 1024)[None, :, None]; face = left * (1 - t) + right * t
    noise = np.asarray(big.crop((60, 330, 340, 470))).astype(float); noise -= noise.mean((0, 1)); n = np.zeros((512, 1024, 3)); n[330:470, 372:652] = noise; skin.paste(Image.fromarray(np.uint8((face + n * .6).clip(0, 255))), (0, 0)); big.paste(skin, (0, 0), m)
    L = Image.new('RGB', (1024 * 2, 512 * 2)); L.paste(big.crop((0, 0, 1024, 512)).resize((2048, 1024), Image.Resampling.LANCZOS)); e = ImageDraw.Draw(L)
    # a small mouth that has seen the plans and doesn't like them. The left corner is lower
    c = [(1024 + x, 866 + 13 * (x / 74) ** 2 + (5 if x < 0 else 0) * abs(x) / 74) for x in range(-74, 75, 6)]; e.line([(x, y + 13) for x, y in c[4:-4]], (232, 140, 120), 11, joint='curve'); e.line(c, (92, 28, 26), 11, joint='curve')
    for x, y in (c[0], c[-1]): e.ellipse((x - 7, y - 7, x + 7, y + 7), (92, 28, 26))
    big.paste(L.crop((0, 0, 2048, 1024)).resize((1024, 512), Image.Resampling.LANCZOS), (0, 0)); p = ImageDraw.Draw(big)
    # swimming trunks from the bank, pulled up to the ribs. The dam gets the same cloth as a coat
    lo, hi = C('cloth')
    def stripes(box, step, w):
        x0, y0, x1, y1 = box
        for y in range(y0, y1): p.line((x0, y, x1, y), mix(hi, lo, (y - y0) / (y1 - y0)))
        for x in range(x0 + step // 2, x1, step): p.line((x, y0, x, y1), hx('dfe8f0'), w)
    stripes((0, 628, 511, 767), 24, 4); stripes((512, 512, 1023, 767), 24, 4); p.rectangle((512, 738, 1023, 767), hx('f4ead0'))
    for i, c in {'brow': '2c1711', 'trim': '1a2b40', 'strap': '7a4a2a', 'sole': 'c8925c', 'root': '3a2018', 'flower': '2c1711', 'trim2': 'f4ead0'}.items():
        j = ['blush', 'brow', 'lash', 'white', 'root', 'gloss', 'trim', 'trim2', 'sole', 'strap', 'rail', 'fin', 'metal', 'band', 'flower', 'dark'].index(i); x, y = 1536 + 128 * (j % 4), 512 + 128 * (j // 4)
        for q in range(128): p.line((x, y + q, x + 127, y + q), mix(c, 'ffffff', .10 * (1 - q / 128)))
    x, y, w, h = R['look']; atlas.paste(big.resize((w, h), Image.Resampling.LANCZOS), (x, y)); orm.paste(bo.crop((int(2048 * k), int(1024 * k), int(4096 * k), int(2048 * k))).resize((w, h), Image.Resampling.LANCZOS), (x, y))
    canvas('trunks', *C('cloth')); [line([(x, 0), (x, 160)], 'dfe8f0', 2.2) for x in range(8, 256, 16)]; stamp('trunks', .75, 0, 3)
    lo, hi = C('plastic'); canvas('bucket', lo, hi); [soft([(0, y), (512, y), (512, y + 7), (0, y + 7)], '056a68', 2, .55) for y in (26, 192)]; rect(182, 64, 330, 138, '0b2a40', 12); rect(187, 69, 325, 133, 'fff6dc', 8); txt(256, 101, 126, 'ARCHITECT', '0b2a40'); [ell(x, y, 2.4, 2.4, '8a949a') for x in (195, 317) for y in (77, 125)]; m, md = glaze(); rect(182, 64, 330, 138, 0, 12, md); stamp('bucket', .28, 0, 1.6, 0, (m, .75))
    canvas('spade', lo, hi)
    for x in (112, 192, 272): soft([(x - 9, 40), (x + 9, 40), (x + 9, 216), (x - 9, 216)], '056a68', 4, .6); soft([(x + 10, 40), (x + 15, 40), (x + 15, 216), (x + 10, 216)], 'c8fff4', 2, .6)
    a = [(x, 40 + 12 * sin(x * .05) + 7 * sin(x * .13)) for x in range(0, 385, 8)]; poly([(0, 0)] + a + [(384, 0)], C('sand')[1]); [ell(random.uniform(0, 384), random.uniform(0, 74), 2.6, 2.6, C('sand')[0]) for _ in range(90)]; stamp('spade', .3, 0, 2)
    canvas('bow', *C('red')); stamp('bow', .6, 0, 3); canvas('badge', 'd89a1c', 'ffd64a'); star(64, 64, 52, 'b87808'); star(64, 64, 42, 'ffe27a'); stamp('badge', .3, .4, 2)


for MAP in sys.argv[1:] or ('Coast', 'Desert', 'Dam'):
    rnd = np.random.default_rng(5); atlas = Image.new('RGB', (2048, 2048), C('sand')[0] if type(C('sand')[0]) != str else '#' + C('sand')[0]); orm = Image.new('RGB', (2048, 2048), (255, 200, 0))
    for n, (a, b, r, m, other) in SW.items():
        canvas(n, *C(n)); sand = n in ('sand', 'sanddk', 'wet', 'inside')
        if n in ('wood', 'rope'): [line([(x, y + 3 * sin(x * .06 + i)) for x in range(-2, 132, 6)], mix(a, b, random.random()), random.uniform(1, 3)) for i, y in enumerate([random.uniform(0, 128) for _ in range(34)])]
        if n == 'hair': [line([(x, 0), (x + random.uniform(-6, 6), 128)], mix(a, b, random.uniform(-.2, 1.3)), 2) for x in range(0, 130, 4)]
        stamp(n, r, m, 4 if not n.startswith('p') else 1.5, 1 if sand else 0)
    paint_sand(); paint_hotel(); paint_builder(); atlas.save('maps/SandcastleBuilder_%s.png' % MAP); orm.save('maps/SandcastleBuilder_%s_ORM.png' % MAP); print('painted', MAP)
