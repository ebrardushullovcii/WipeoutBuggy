"""Flat artwork projected onto the bosses. Run with Python + Pillow + NumPy."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np, random, os, sys
from math import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps'); os.makedirs(OUT, exist_ok=True)
NAVY, CREAM, RED, GOLD, SEA, PINK, DARK = '#0f2036', '#fff0cf', '#ee3a22', '#ffb41c', '#0fb8b4', '#ff3f8e', '#28111a'
FACES = dict(black='Archivo Black', impact='Anton', hand='Comic Neue', brush='Caveat Brush')
S = 2
ONLY = sys.argv[1:]  # optional image names, to repaint just those


class Art:
    def __init__(s, w, h, bg=(0, 0, 0, 0)):
        s.w, s.h = w, h; s.im = Image.new('RGBA', (w * S, h * S), bg); s.d = ImageDraw.Draw(s.im)

    def poly(s, p, c): s.d.polygon([(x * S, y * S) for x, y in p], c)
    def rect(s, a, b, c, d, col, r=0): s.d.rounded_rectangle((a * S, b * S, c * S, d * S), r * S, col)
    def oval(s, x, y, a, b, c): s.d.ellipse(((x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S), c)
    def line(s, p, c, w): s.d.line([(x * S, y * S) for x, y in p], c, max(1, round(w * S)), 'curve')

    def text(s, x, y, size, t, c, style='black', rot=0, stroke=0, sc=None, sx=1, layers=None):
        f = face(FACES[style], round(size * S))
        if style == 'impact': sx *= 1.19         # Anton is narrower than the room these signs have
        fat = round(size * S * .022) if style == 'hand' else 0      # a thick felt pen
        W = round((f.getlength(t) + 8 * size)); H = round(size * S * 3)
        lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
        for dx, dy, st, col in (layers or [(0, 0, stroke, sc)] if (layers or stroke) else []):
            d.text((W / 2 + dx * S, H / 2 + dy * S), t, col, f, 'mm', stroke_width=round(st * S), stroke_fill=col)
        d.text((W / 2, H / 2), t, c, f, 'mm', stroke_width=fat, stroke_fill=c)
        if sx != 1: lay = lay.resize((round(W * sx), H), Image.LANCZOS)
        if rot: lay = lay.rotate(rot, Image.BICUBIC, expand=True)
        s.im.alpha_composite(lay, (max(0, round(x * S - lay.width / 2)), max(0, round(y * S - lay.height / 2)))) if x * S - lay.width / 2 >= 0 and y * S - lay.height / 2 >= 0 else s.im.paste(lay, (round(x * S - lay.width / 2), round(y * S - lay.height / 2)), lay)
        s.d = ImageDraw.Draw(s.im)

    def flip(s): s.im = s.im.transpose(Image.FLIP_LEFT_RIGHT); s.d = ImageDraw.Draw(s.im)

    def save(s, name, wear=0, seed=1):
        if ONLY and name not in ONLY: return
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        if wear:
            rnd = np.random.default_rng(seed); a = np.asarray(im).astype(float).copy()
            def n(k): return np.asarray(Image.fromarray(rnd.normal(0, 1, (max(2, s.h // k), max(2, s.w // k))).astype('f')).resize((s.w, s.h), Image.BICUBIC))
            chips = (n(5) + n(23) * .9 + n(90) * .8) > 3.0
            a[..., 3] = np.where(chips, a[..., 3] * (1 - wear), a[..., 3])
            im = Image.fromarray(np.uint8(a.clip(0, 255)))
        # bleed colour under transparent pixels so filtering stays clean
        r, g, b, al = im.split(); rgb = Image.merge('RGB', (r, g, b)); solid = Image.composite(rgb, Image.new('RGB', im.size), al.point(lambda v: 255 if v > 8 else 0))
        for _ in range(3): solid = Image.composite(rgb, solid.filter(ImageFilter.MaxFilter(5)), al.point(lambda v: 255 if v > 8 else 0))
        im = Image.merge('RGBA', (*solid.split(), al)); im.save(os.path.join(OUT, name + '.png'))


def bez(p, n=48):
    return [tuple(sum(comb(len(p) - 1, j) * t ** j * (1 - t) ** (len(p) - 1 - j) * v for j, v in enumerate(q)) for q in zip(*p)) for t in np.linspace(0, 1, n)]


def path(*segs):
    out = []
    for q in segs: out += bez(q) if len(q) > 2 else list(q)
    return out


def flower(a, x, y, r, c, f, rot=0):
    for i in range(5):
        t = i * tau / 5 + rot
        p = bez([(0, 0), (-.75, .6), (-.42, 1.12), (.1, .9), (.5, 1.15), (.78, .55), (0, 0)])
        a.poly([(x + r * (u * cos(t) - v * sin(t)), y + r * (u * sin(t) + v * cos(t))) for u, v in p], c)
    a.oval(x, y, .17 * r, .17 * r, f)


# ------------------------------------------------------------------ van livery
def side(name, front_left):
    """12 m x 6.6 m, 200 px per metre. Drawn with the front on the left, flipped for the other side."""
    a = Art(2400, 1320)
    # cream top follows one long breaking wave that rises to the tail
    def wave(o):
        return path([(-50, 742 + o), (420, 800 + o), (900, 900 + o), (1290, 742 + o)], [(1290, 742 + o), (1600, 600 + o), (1800, 330 + o), (2095 , 335 + o)],
                    [(2095, 335 + o), (2230, 340 + o), (2270 - o * .3, 480 + o), (2160 - o * .3, 540 + o)], [(2160 - o * .3, 540 + o), (2110, 470 + o), (2000, 500 + o), (1990, 600 + o)],
                    [(1990, 600 + o), (1980, 760 + o), (2200, 775 + o), (2450, 742 + o)])
    top = [(2450, -50), (-50, -50)]
    for o, c in [(150, NAVY), (134, GOLD), (92, CREAM), (76, SEA), (18, NAVY), (0, CREAM)]: a.poly(wave(o) + top, c)
    # speed marks
    for i, (x, y, w) in enumerate([(120, 1040, 330), (190, 1100, 250), (90, 1160, 210), (1880, 1040, 330), (1960, 1100, 340), (1920, 1160, 200)]):
        a.poly([(x, y), (x + w, y), (x + w - 26, y + 26), (x - 26, y + 26)], GOLD if i % 3 == 0 else '#c4240f')
    if not front_left: a.flip()
    a.save(name, .85, 3)


side('van_side_l', True); side('van_side_r', False)

a = Art(1200, 860)  # door lettering 4 m x 2.87 m
L = [(12, 14, 40, NAVY), (0, 0, 40, NAVY)]
a.text(590, 215, 300, 'PARTY', GOLD, 'black', 5, layers=L, sx=1.0)
a.text(600, 540, 330, 'WAVE', CREAM, 'black', 5, layers=L, sx=1.06)
a.poly(path([(110, 740), (420, 690), (780, 800), (1090, 690)], [(1090, 690), (1090, 735)], [(1090, 735), (780, 850), (420, 745), (110, 790)]), GOLD)
a.save('van_party', .7, 4)

a = Art(1280, 1320)  # front and rear bands, 6.4 x 6.6 m
for y, c in [(892, NAVY), (876, GOLD), (834, CREAM), (818, SEA), (760, NAVY), (742, CREAM)]: a.rect(-20, -20, 1300, y, c)
a.save('van_ends', .85, 5)

a = Art(1200, 2000)  # roof 6 x 10 m, front at the top
a.rect(0, 0, 1200, 2000, CREAM)
for x, w, c in [(600, 330, NAVY), (600, 312, GOLD), (600, 280, RED)]: a.rect(x - w, -10, x + w, 2010, c)
for i in range(6):
    y = 1950 - i * 330
    a.poly([(320, y), (600, y - 210), (880, y), (880, y - 120), (600, y - 330), (320, y - 120)], CREAM if i % 2 else GOLD)
a.save('van_roof', .85, 6)

a = Art(1500, 270)  # destination sign
a.rect(0, 0, 1500, 270, '#141a26')
a.text(750, 126, 128, 'NEXT STOP: YOUR TANK', '#ffb52e', 'impact', sx=1.02)
for x in range(0, 1500, 9): a.line([(x, 0), (x, 270)], (15, 20, 30, 95), 1.6)
for y in range(0, 270, 9): a.line([(0, y), (1500, y)], (15, 20, 30, 95), 1.6)
a.save('van_sign')

a = Art(700, 260); a.rect(0, 0, 700, 260, NAVY, 34); a.rect(12, 12, 688, 248, CREAM, 28); a.text(350, 122, 170, 'W1P3 0UT', NAVY, 'impact'); a.save('van_plate', .5)
a = Art(900, 330); a.rect(0, 0, 900, 330, GOLD, 18); a.rect(14, 14, 886, 316, NAVY, 12); a.rect(24, 24, 876, 306, GOLD, 8)
a.text(450, 100, 118, "PLEASE DON'T", NAVY, 'impact'); a.text(450, 224, 118, 'HIT THE ENGINE', RED, 'impact'); a.save('van_sticker', .4)
a = Art(1024, 256)
for i in range(-2, 9): a.poly([(i * 160, 256), (i * 160 + 80, 256), (i * 160 + 280, 0), (i * 160 + 200, 0)], NAVY)
a.save('hazard', .6, 8)


def eyes(name, mood):
    """Printed sunshade, 5 x 2.1 m. The cartoon eyes are the van's expression."""
    a = Art(1500, 630); a.rect(0, 0, 1500, 630, '#ffcf55')
    for i in range(0, 15):
        a.rect(i * 100, 0, i * 100 + 50, 630, '#f7bd38')
    for s in (-1, 1):
        x = 750 + s * 365; y = 335
        rx, ry = 262, 250
        a.oval(x, y, rx + 20, ry + 20, DARK); a.oval(x, y, rx, ry, '#fffaf0')
        if mood == 3:
            for q in (-1, 1): a.line([(x - 130, y - 130 * q), (x + 130, y + 130 * q)], DARK, 62)
            continue
        k = {0: 1, 1: .92, 2: .55}[mood]; ox, oy = {0: (-s * 62, 42), 1: (-s * 40, 10), 2: (s * 26 * s, -14)}[mood]; r = 142 * k
        a.oval(x + ox, y + oy, r + 12, r * 1.06 + 12, DARK); a.oval(x + ox, y + oy, r, r * 1.06, '#129c98')
        for i in range(36):
            t = i * tau / 36; a.line([(x + ox + cos(t) * r * .62, y + oy + sin(t) * r * .66), (x + ox + cos(t) * r * .93, y + oy + sin(t) * r * .98)], '#3fd3c4' if i % 2 else '#0b7377', 7 * k)
        a.oval(x + ox, y + oy, r * .6, r * .64, '#0b0f18'); a.oval(x + ox - r * .28, y + oy - r * .36, r * .24, r * .24, 'white'); a.oval(x + ox + r * .3, y + oy + r * .3, r * .1, r * .1, 'white')
        lid = {0: [(-300, -300), (300, -300), (300, -150 + 95 * -s), (-300, -150 + 95 * s)], 1: [(-300, -300), (300, -300), (300, -70), (-300, -70)], 2: None}[mood]
        if lid:
            a.poly([(x + u, y + v) for u, v in lid], '#ffcf55'); a.line([(x + lid[2][0], y + lid[2][1]), (x + lid[3][0], y + lid[3][1])], DARK, 40)
        else:  # worried brows and a sweat drop
            a.line(bez([(x - 220 * s, y - 330), (x, y - 300), (x + 210 * s, y - 215)]), DARK, 42)
    if mood in (1, 2):
        rnd = random.Random(mood)
        for cx, cy in [(330, 180)] + ([(1190, 420)] if mood == 2 else []):
            for i in range(11):
                t = i * tau / 11 + rnd.random() * .4; p = [(cx, cy)]
                for k in range(1, 5): p.append((cx + cos(t) * 56 * k + rnd.uniform(-20, 20), cy + sin(t) * 56 * k + rnd.uniform(-20, 20)))
                a.line(p, 'white', 9 - (i % 3) * 2)
            a.oval(cx, cy, 17, 17, DARK)
    a.save(name)


for i in range(4): eyes('van_eyes%d' % i, i)

# ------------------------------------------------------------------ giant
def nope():
    a = Art(1400, 3440); w, h = 1400, 3440
    g = np.linspace(0, 1, h * S)[:, None, None]; c0, c1, c2 = [np.array(tuple(bytes.fromhex(c))) for c in ('ffc22e', 'ff7a22', 'e8321f')]
    col = np.where(g < .5, c0 + (c1 - c0) * g * 2, c1 + (c2 - c1) * (g * 2 - 1)); arr = np.repeat(col, w * S, 1); al = np.full((h * S, w * S, 1), 255.)
    a.im = Image.fromarray(np.uint8(np.concatenate([arr, al], 2))); a.d = ImageDraw.Draw(a.im)
    for i in range(18):  # sun rays from the lower middle
        t = pi * (i + .5) / 18 + pi
        a.poly([(700, 2760), (700 + 5000 * cos(t - .043), 2760 + 5000 * sin(t - .043)), (700 + 5000 * cos(t + .043), 2760 + 5000 * sin(t + .043))], '#ffd45a')
    for x, ww, c in [(700, 470, NAVY), (700, 448, CREAM), (700, 420, SEA)]:
        a.rect(x - ww, -30, x + ww, 3480, c)
    for x in (-1, 1): a.rect(700 + x * 385 - 9, -30, 700 + x * 385 + 9, 3480, '#0a8d92')
    # breaking wave across the tail
    for o, c in [(0, NAVY), (26, CREAM), (62, NAVY), (84, '#ee3a22')]:
        a.poly(path([(-20, 2790 + o), (400, 2920 + o), (760, 2850 + o), (1420, 2560 + o)], [(1420, 2560 + o), (1420, 3490)], [(1420, 3490), (-20, 3490)]), c)
    rnd = random.Random(5)
    for i in range(11): flower(a, rnd.uniform(60, 1340), rnd.uniform(3000, 3410), rnd.uniform(70, 150), '#ff7d45' if i % 2 else '#c51f16', GOLD, rnd.random() * 6)
    for t, y in zip('NOPE', (440, 1230, 1755, 2280)):
        a.text(700, y, 500, t, CREAM, 'black', {'N': 4, 'O': -3, 'P': 3, 'E': -4}[t], layers=[(16, 24, 44, NAVY), (0, 0, 40, NAVY)], sx=1.12)
    a.save('board_front', .8, 11)


nope()
a = Art(1400, 3440); a.rect(0, 0, 1400, 3440, '#ffe2ae')
for i in range(26):
    a.line(bez([(i * 56, -10), (i * 56 + 30, 1300), (i * 56 - 34, 2700), (i * 56 + 10, 3450)]), '#f3cc8c', 9)
for x, w, c in [(700, 74, NAVY), (700, 58, RED), (700, 12, CREAM)]: a.rect(x - w, 0, x + w, 3440, c)
a.text(700, 760, 200, "TINY'S", NAVY, 'hand', 5); a.text(700, 1010, 150, 'HANDS OFF!', NAVY, 'hand', 5)
for x, y in [(397, 2217), (1003, 2217), (397, 1484), (1003, 1484)]: a.oval(x, y, 175, 175, NAVY); a.oval(x, y, 150, 150, SEA); a.oval(x, y, 60, 60, CREAM)
a.save('board_back', .7, 12)

a = Art(900, 700); a.rect(30, 30, 870, 670, '#fff8e4', 16)
for y in range(110, 660, 62): a.line([(36, y), (864, y)], '#a9d5e6', 4)
a.text(455, 235, 250, 'KICK', RED, 'hand', 4); a.text(450, 470, 250, 'ME', RED, 'hand', 3)
a.save('kick_me')

a = Art(800, 800)  # heart tattoo
heart = path([(400, 700), (60, 440), (40, 130), (250, 110)], [(250, 110), (360, 105), (395, 180), (400, 235)], [(400, 235), (405, 180), (440, 105), (550, 110)], [(550, 110), (760, 130), (740, 440), (400, 700)])
a.poly([((x - 400) * 1.09 + 400, (y - 400) * 1.09 + 396) for x, y in heart], DARK); a.poly(heart, '#e2332f'); a.poly(path([(140, 250), (150, 150), (230, 150), (270, 170)], [(270, 170), (190, 190), (170, 250), (140, 250)]), '#ff8a76')
a.poly([(20, 420), (120, 360), (690, 330), (790, 280), (750, 380), (790, 470), (690, 510), (120, 540), (20, 590), (65, 505)], DARK); a.poly([(112, 385), (690, 353), (690, 488), (112, 518)], CREAM)
a.text(400, 432, 140, 'MUM', DARK, 'black', 3); a.save('mum', .25)

a = Art(1024, 1024, '#0c6f86')  # floral cloth, tiles
rnd = random.Random(9)
for x, y, r, c in [(220, 240, 190, '#ff6a3d'), (720, 180, 130, '#ffc63a'), (560, 610, 215, '#ff6a3d'), (120, 740, 140, '#ffc63a'), (900, 820, 175, '#14b3b4'), (420, 960, 110, '#14b3b4'), (930, 470, 105, '#fff0cf')]:
    for dx in (-1024, 0, 1024):
        for dy in (-1024, 0, 1024):
            t = x * .01
            a.poly([(x + dx + r * 1.7 * u, y + dy + r * 1.7 * v) for u, v in [(cos(t + .6), sin(t + .6)), (.35 * cos(t + 1.4), .35 * sin(t + 1.4)), (-.1, 0), (.35 * cos(t - .2), .35 * sin(t - .2))]], '#0a4d63')
            flower(a, x + dx, y + dy, r, c, NAVY if c != '#14b3b4' else CREAM, x * .013)
a.im = a.im.convert('RGBA'); a.save('floral')

a = Art(1024, 512)  # freckles and stubble scatter
rnd = random.Random(3)
for _ in range(46):
    s = rnd.choice((-1, 1)); a.oval(512 + s * rnd.gauss(300, 55), rnd.gauss(230, 45), *(rnd.uniform(7, 13),) * 2, (150, 62, 32, 150))
a.save('freckles')

a = Art(512, 512)  # iris in the surfers' colours
a.oval(256, 256, 250, 250, DARK); a.oval(256, 256, 226, 226, '#0b7377')
for i in range(44):
    t = i * tau / 44; a.line([(256 + cos(t) * 120, 256 + sin(t) * 120), (256 + cos(t) * 215, 256 + sin(t) * 215)], '#2cc4b8' if i % 2 else '#119a97', 17)
a.oval(256, 256, 138, 138, '#0b0f18'); a.oval(176, 160, 62, 62, 'white'); a.oval(338, 338, 27, 27, 'white')
a.save('iris')
a = Art(512, 512); 
for i in range(230):
    t = i / 230 * tau * 3.1; r = 8 + i * 1.0; a.oval(256 + r * cos(t), 256 + r * sin(t), 15, 15, DARK)
a.save('dizzy')
a = Art(700, 700)
for r, c in [(345, NAVY), (325, CREAM), (300, NAVY), (280, RED)]: a.oval(350, 350, r, r, c)
for i, c in [(0, CREAM), (26, NAVY), (48, SEA)]:
    a.poly(path([(95 + i * .5, 400 + i), (420, 440 + i), (400, 60 + i), (610 - i, 330 + i)], [(610 - i, 330 + i), (450, 230 + i), (370, 520), (615 - i, 440)], [(615 - i, 440), (520, 680 - i), (150 + i, 690 - i), (95 + i * .5, 400 + i)]), c)
a.save('emblem', .4)
print("decals done") if __name__ != "decals" else None
