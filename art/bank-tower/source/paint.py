"""Paints Clamantha_Paint.png and Clamantha_ORM.png. Pillow, NumPy and the game's own fonts. python paint.py"""
import os
import random
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sheet import NAMES, SIZE, TILES

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.environ.get('ART', os.path.join(HERE, '..', '..')), 'screens', 'fonts')
BOWLBY, BARLOW = 'BowlbyOne-Regular.ttf', 'BarlowSemiCondensed-Black.ttf'
R = random.Random(15)
np.random.seed(15)
HEX = dict(
    shellout='f3e4d2', pearl='f6ead9', goldout='f0b532', gold='eeb038', brass='d9973a', marble='f0e8d8', black='1b1f29', navy='203648', teal='109d9e', orange='ff9324', red='b3122e',
    steel='8fa6ad', iron='34444f', ivory='fff3d2', stone='d9cdb6', glove='fbf8f2', pinstripe='262c42', shark='72879a', belly='e9edf0', rose='d58f96', cream='fbf0d0', xp='8d35dc', xplight='b463f5',
    paper='fbf6e6', carpet='c21f36', wood='8a5230', skin='f2dccb', rub='141a24', mouth='5c1226', green='6cc24a', gum='e8707c', coin='f7c64a', glow='ffe08a', neonr='ff3d6e', neont='3df2e0', dark='0d1420',
    boardA='ff9324', boardB='109d9e', denim='3f76b5', fishstripe='203648', leaf='3f9a56', satin='0f7f86', glassy='bfe4ee', windows='11151f', frieze='f0e8d8')
QUIET = dict(shellout=.45, pearl=.12, goldout=.45, iris=.1, sharkeye=.1, xp=.25, xplight=.2, glow=.1, neonr=.1, neont=.1, easy=.15, windows=.2, atm=.2, glove=.45, satin=.35, rose=.4, paper=.45, contract=.4,
             gold=.55, brass=.7, card=.3, coupon=.5, hours=.6, plate=.6, black=.35, marble=.45, frieze=.5, red=.45, skin=.3, shark=.5, belly=.5, pinstripe=.4, mouth=.3, keys=.4, dial=.4, carpet=.5, closed=.5)
ROUGH = dict(shellout=88, pearl=52, goldout=70, gold=84, brass=94, marble=78, frieze=78, black=48, steel=92, iron=135, red=205, carpet=225, glove=165, satin=88, pinstripe=200, shark=108, belly=112, rose=120, xp=70, xplight=60,
             paper=215, contract=215, wood=150, iris=40, sharkeye=40, card=70, windows=70, easy=90, denim=210, rub=170, coin=80, mouth=120, skin=110, dial=90)
METAL = dict(goldout=165, gold=150, brass=175, steel=190, iron=150, coin=150)
FLAT = {'shellout', 'pearl', 'goldout', 'iris', 'sharkeye', 'xp', 'xplight', 'glow', 'easy', 'windows', 'card', 'contract', 'glove', 'satin', 'rose', 'skin', 'belly', 'shark', 'mouth', 'neonr', 'neont', 'atm', 'keys', 'red', 'dial', 'clock'}
CHIP = dict(gold=(190, 150, 90), goldout=(200, 150, 70), brass=(170, 120, 70), steel=(90, 105, 112), iron=(120, 135, 142), black=(70, 76, 92), pinstripe=(60, 66, 84))


def rgb(n):
    h = HEX.get(n, n)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def noise(w, h, W, H):
    return np.asarray(Image.fromarray(np.random.normal(size=(max(2, h), max(2, w))).astype('f')).resize((W, H), Image.Resampling.BICUBIC))


class Pen:
    def __init__(s, w, h, c):
        s.W, s.H = w, h
        s.im = Image.new('RGB', (w, h), rgb(c))
        s.d = ImageDraw.Draw(s.im)

    def text(s, x, y, t, w, h, c, font=BOWLBY, rot=0):
        'text stretched into a box of w x h around x, y'
        f = ImageFont.truetype(os.path.join(FONTS, font), 200)
        l, a, r, b = f.getbbox(t)
        m = Image.new('L', (r - l + 8, b - a + 8))
        ImageDraw.Draw(m).text((4 - l, 4 - a), t, font=f, fill=255)
        m = m.resize((max(1, int(w)), max(1, int(h))), Image.Resampling.LANCZOS)
        if rot:
            m = m.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
        s.im.paste(rgb(c), (int(x - m.width / 2), int(y - m.height / 2)), m)

    def oval(s, x, y, r, c, ry=None):
        ry = ry or r
        s.d.ellipse((x - r, y - ry, x + r, y + ry), rgb(c))

    def poly(s, p, c):
        s.d.polygon([tuple(q) for q in p], rgb(c))

    def rr(s, a, b, c, e, r, col):
        s.d.rounded_rectangle((a, b, c, e), r, fill=rgb(col))

    def line(s, p, c, w):
        s.d.line([tuple(q) for q in p], rgb(c), int(w), joint='curve')

    def star(s, x, y, r, c, q=.52, turn=0):
        s.poly([(x + (r if i % 2 == 0 else r * q) * sin(pi * i / 5 + turn), y - (r if i % 2 == 0 else r * q) * cos(pi * i / 5 + turn)) for i in range(10)], c)

    def shell(s, x, y, r, c, line='navy'):
        'her logo: a small open fan'
        s.poly([(x, y + r * .75)] + [(x + r * sin(a) * (1 + .05 * cos(a * 12)), y + r * .75 - r * 1.5 * cos(a * .62) * (1 + .05 * cos(a * 12))) for a in [radians(-88 + 4 * k) for k in range(45)]], c)
        for k in range(-3, 4):
            a = k * .42
            s.line([(x + r * .10 * sin(a), y + r * .6), (x + r * .88 * sin(a), y + r * .75 - r * 1.38 * cos(a * .62))], line, max(2, r * .055))
        s.rr(x - r * .3, y + r * .55, x + r * .3, y + r * .85, r * .1, c)


def weather(a, name, W, H, amount):
    'worn paint: soft blotches, fine grain and chips along the edges, like on all our towers'
    u, v = W / 512, H / 512
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    n = noise(int(9 * u), int(9 * v), W, H); f = noise(int(40 * u), int(40 * v), W, H); g = noise(int(190 * u), int(190 * v), W, H)
    fine = np.random.normal(size=(H, W)); s = noise(int(110 * u), int(5 * v), W, H)
    edge = np.exp(-np.minimum(yy, 1 - yy) * H / 512 * 24) * (name not in FLAT)
    m = .034 * n + .026 * f + .026 * g + .016 * fine + .024 * s
    a = a * (1 + amount * (m - .2 * edge))[:, :, None]
    chip = np.clip((g * .46 + f * .4 + n * .15 + edge * .9 - 1.75) * 4, 0, 1) * min(1, amount) * (name not in FLAT)
    a = a + (np.array(CHIP.get(name, (232, 226, 206))) - a) * chip[:, :, None] * .8
    rough, metal = ROUGH.get(name, 110), METAL.get(name, 0)
    orm = np.dstack([np.full((H, W), 255.), np.clip(rough + 12 * f * amount + 8 * n * amount + fine * 4 + 50 * chip, 20, 250), np.clip(metal * (1 - chip), 0, 255)])
    return a, orm


def shell_outside(w, h, base, ribs=13):
    'u goes along the edge, v from the hinge to the edge. Growth bands that get wider, and darker grooves between the ribs'
    v, u = np.mgrid[0:h, 0:w]
    u = (u + .5) / w; v = 1 - (v + .5) / h
    wob = noise(8, 6, w, h) * .012 + noise(30, 4, w, h) * .004
    t = v + wob
    if base == 'gold':
        stops = [(0, (188, 116, 24)), (.3, (232, 168, 44)), (.62, (246, 192, 66)), (.8, (238, 172, 48)), (1, (255, 218, 116))]
    else:
        stops = [(0, (222, 170, 148)), (.22, (238, 206, 182)), (.42, (250, 238, 216)), (.60, (205, 228, 203)), (.72, (246, 236, 216)), (.87, (240, 194, 184)), (.95, (232, 160, 160)), (1, (250, 226, 208))]
    c = np.stack([np.interp(t, [q[0] for q in stops], [q[1][i] for q in stops]) for i in range(3)], -1)
    band = np.zeros((h, w))
    for k in range(16):
        at = 1 - (k / 16) ** 1.25
        band += np.exp(-((t - at) / (.0035 + .003 * v)) ** 2) * R.uniform(.35, 1)
    c *= (1 - .15 * np.clip(band, 0, 1))[..., None]
    groove = np.clip(-np.cos(u * tau * ribs), 0, 1) ** 2
    c *= (1 - (.26 if base != 'gold' else .30) * groove * (.35 + .65 * v))[..., None]
    c *= (1 + .05 * noise(130, 8, w, h) * v)[..., None]
    return c


def pearl(w, h):
    'mother-of-pearl: soft bands of cream, rose and light green that flow into each other'
    y, x = np.mgrid[0:h, 0:w]
    x = x / w; y = y / h
    p = 1.6 * np.hypot(x - .5, y - 1.02) * 2.3 + noise(5, 5, w, h) * .16 + noise(11, 11, w, h) * .055
    cols = np.array([(255, 246, 228), (252, 202, 196), (250, 238, 222), (190, 232, 204), (244, 248, 230), (250, 206, 200), (255, 244, 226)], float)
    k = (p * 2.1) % len(cols); i = k.astype(int); f = (k - i)[..., None]; f = f * f * (3 - 2 * f)
    return cols[i % len(cols)] * (1 - f) + cols[(i + 1) % len(cols)] * f


def lines(p, x0, x1, y0, y1, step, c, w=3):
    'writing that is too small to read'
    y = y0
    while y < y1:
        x = x0; end = x1 if R.random() < .85 else x0 + (x1 - x0) * R.uniform(.3, .7)
        while x < end:
            l = R.uniform(8, 38); p.d.line((x, y, min(end, x + l), y), rgb(c), w); x += l + 7
        y += step


def tile(n):
    w, h = TILES[n][2:]
    if n == 'shellout': return shell_outside(w, h, 'pearl')
    if n == 'goldout': return shell_outside(w, h, 'gold')
    if n == 'pearl': return pearl(w, h)
    p = Pen(w, h, {'plate': 'navy', 'hours': 'gold', 'easy': 'dark', 'coupon': 'orange', 'next': 'navy', 'serving': 'dark', 'closed': 'cream', 'card': 'gold', 'reception': 'navy', 'takeover': 'black', 'sale': 'red', 'repo': 'orange',
                   'please': 'cream', 'atm': 'teal', 'iris': 'navy', 'bill': 'cream', 'dial': 'steel', 'sharkeye': 'navy', 'keys': 'iron', 'clock': 'cream', 'contract': 'paper'}.get(n, n))
    if n == 'frieze':
        p.d.rectangle((0, 0, w, 14), rgb('gold')); p.d.rectangle((0, h - 14, w, h), rgb('gold'))
        p.text(w / 2, h / 2 + 2, 'BANK OF CLAMANTHA', 1500, 132, 'navy')
        for s in (-1, 1): p.shell(w / 2 + s * 880, h / 2, 62, 'gold')
    if n == 'plate':
        for a, r, c in ((4, 60, 'navy'), (14, 54, 'gold'), (30, 44, 'teal')): p.rr(a, a, w - a, h - a, r, c)
        p.text(w / 2, h * .40, '15', 330, 240, 'cream'); p.text(w / 2, h * .79, 'CLAMANTHA', 400, 68, 'glow')
        for x in (54, w - 54):
            for y in (54, h - 54): p.oval(x, y, 11, 'navy'); p.oval(x, y, 7, 'gold')
    if n == 'hours':
        p.rr(16, 16, w - 16, h - 16, 26, 'cream'); p.rr(30, 30, w - 30, 128, 16, 'navy'); p.text(w / 2, 79, 'OPENING HOURS', 410, 50, 'cream')
        for i, (d, t) in enumerate((('MON', '9 - 5'), ('TUE', '9 - 12'), ('WED', '9 - 9.05'), ('THU', 'MAYBE'), ('FRI', 'ASK AGAIN'))):
            y = 172 + i * 54; p.text(104, y, d, 92, 34, 'navy', BARLOW); p.text(330, y, t, 34 * len(t) * .62, 34, 'navy', BARLOW)
            p.line([(46 + R.uniform(0, 14), y + R.uniform(-8, 8)), (250, y + R.uniform(-7, 7)), (w - 46 - R.uniform(0, 16), y + R.uniform(-9, 9))], 'red', 9)
        p.text(w / 2, 456, 'NEVER', 250, 62, 'red', rot=4)
    if n == 'easy':
        for t, y, c, tw_ in (('EASY', 150, 'neonr', 620), ('MONEY', 356, 'neont', 760)):
            for k, col in ((26, tuple(int(v * .32) for v in rgb(c))),):
                m = Image.new('L', (w, h)); f = ImageFont.truetype(os.path.join(FONTS, BOWLBY), 200); l, a, r, b = f.getbbox(t)
                q = Image.new('L', (r - l + 60, b - a + 60)); ImageDraw.Draw(q).text((30 - l, 30 - a), t, font=f, fill=255, stroke_width=14)
                q = q.resize((tw_ + 40, 196)); p.im.paste(col, (int(w / 2 - q.width / 2), int(y - q.height / 2)), q)
            p.text(w / 2, y, t, tw_, 150, c); p.text(w / 2, y - 1, t, tw_ - 14, 138, 'ffffff')
            p.text(w / 2, y, t, tw_ - 30, 124, c)
        p.d = ImageDraw.Draw(p.im); p.d.rounded_rectangle((18, 18, w - 18, h - 18), 60, outline=rgb('glow'), width=9)
    if n == 'coupon':
        p.d.rectangle((16, 16, w - 16, h - 16), rgb('cream'))
        for x in range(24, w - 24, 34): p.d.rectangle((x, 22, x + 18, 28), rgb('navy')); p.d.rectangle((x, h - 28, x + 18, h - 22), rgb('navy'))
        p.text(w * .36, h / 2 - 18, '10%', 270, 122, 'red'); p.text(w * .36, h * .77, 'OFF', 150, 48, 'navy'); p.shell(w * .80, h * .48, 62, 'gold')
    if n == 'next': p.rr(12, 12, w - 12, h - 12, 26, 'gold'); p.rr(22, 22, w - 22, h - 22, 20, 'navy'); p.text(w / 2, 88, 'NEXT', 260, 84, 'cream'); p.text(w / 2, 184, 'PLEASE', 380, 74, 'orange')
    if n == 'serving': p.text(w / 2, 58, 'NOW SERVING', 380, 46, 'cream'); p.text(130, 166, '3', 80, 110, 'red'); p.text(340, 150, 'YOU ARE', 180, 34, 'cream', BARLOW); p.text(340, 200, '9041', 210, 56, 'orange')
    if n == 'closed': p.rr(10, 10, w - 10, h - 10, 24, 'red'); p.rr(22, 22, w - 22, h - 22, 18, 'cream'); p.text(w / 2, 82, 'CLOSED', 400, 86, 'red'); p.text(w / 2, 184, 'FOR LUNCH', 400, 62, 'navy')
    if n == 'card':
        g = np.mgrid[0:h, 0:w]; k = ((g[0] * .6 + g[1]) / 300 % 1)[..., None]
        p.im = Image.fromarray(np.uint8(np.array(rgb('gold')) * (1 - .18 * k) + np.array((255, 244, 190)) * .18 * k)); p.d = ImageDraw.Draw(p.im)
        p.d.rounded_rectangle((12, 12, w - 12, h - 12), 40, outline=rgb('wood'), width=8)
        p.shell(w / 2, 180, 118, 'cream', 'wood'); p.rr(66, 330, 186, 426, 18, 'steel'); p.line([(66, 378), (186, 378)], 'iron', 5); p.line([(126, 330), (126, 426)], 'iron', 5)
        p.text(w / 2, 498, 'GOLD', 330, 92, 'navy'); p.text(w / 2, 592, '0000 0000 0001', 400, 40, 'navy', BARLOW); p.text(w / 2, 668, 'NOT TRANSFERABLE', 370, 34, 'wood', BARLOW); p.text(w / 2, 712, 'NOT EVEN BY YOU', 300, 26, 'wood', BARLOW)
    if n == 'contract':
        p.text(w / 2, 44, 'CONTRACT', 330, 44, 'navy'); lines(p, 34, w - 34, 86, h - 150, 12, '6b7280', 3)
        p.oval(120, h - 78, 48, 'red'); p.shell(120, h - 78, 27, 'cream', 'red'); p.line([(210, h - 60), (w - 40, h - 60)], 'navy', 4); p.text(330, h - 100, 'SIGN HERE', 190, 38, 'red')
    if n == 'windows':
        for j in range(32):
            for i in range(8):
                lit = R.random(); c = 'glow' if lit < .34 else 'orange' if lit < .42 else 'c987ff' if lit < .47 else '1d2a40' if lit < .75 else '141b2b'
                p.d.rectangle((i * 64 + 9, j * 32 + 7, i * 64 + 55, j * 32 + 26), rgb(c))
    if n == 'reception': p.d.rectangle((0, 0, w, h), rgb('gold')); p.rr(12, 12, w - 12, h - 12, 26, 'navy'); p.text(w / 2, 104, 'RECEPTION', 760, 110, 'cream'); p.text(w / 2, 202, 'THE BOSS IS IN A MEETING', 700, 38, 'orange', BARLOW)
    if n == 'takeover': p.text(w / 2, h / 2, 'UNDER NEW MANAGEMENT', 960, 110, 'neonr'); p.d.rectangle((0, 0, w, 10), rgb('gold')); p.d.rectangle((0, h - 10, w, h), rgb('gold'))
    if n == 'repo': p.rr(10, 10, w - 10, h - 10, 24, 'navy'); p.text(w / 2, 86, 'REPO MEN', 420, 74, 'orange'); p.text(w / 2, 184, 'SORRY ABOUT THIS', 400, 44, 'cream', BARLOW)
    if n == 'please': p.rr(8, 8, w - 8, h - 8, 20, 'navy'); p.rr(18, 18, w - 18, h - 18, 16, 'cream'); p.text(w / 2, 80, 'MR. PLEASE', 420, 76, 'navy'); p.text(w / 2, 180, 'LOANS + LIMBS', 380, 48, 'red', BARLOW)
    if n == 'sale': p.star(90, 128, 70, 'gold'); p.text(320, 128, 'XP ONLY', 300, 90, 'cream')
    if n == 'atm':
        p.rr(16, 16, w - 16, h - 16, 40, 'navy'); p.rr(40, 40, w - 40, h - 40, 26, '0d3b3a'); p.text(w / 2, 104, 'YOU HAVE', 300, 44, 'neont', BARLOW); p.text(w / 2, 214, '-150', 330, 124, 'neonr'); p.text(w / 2, 322, 'HUNGRY?', 260, 50, 'neont')
        p.text(w / 2, 404, 'INSERT EVERYTHING', 380, 48, 'glow', BARLOW)
    if n in ('iris', 'sharkeye'):
        a_, b_ = ((14, 82, 84), (92, 206, 180)) if n == 'iris' else ((120, 74, 10), (250, 206, 70))
        for k in range(60): t = k / 59; r = 250 * (1 - t * .55); p.oval(256, 256, r, '%02x%02x%02x' % tuple(int(x + (y - x) * t) for x, y in zip(a_, b_)))
        for k in range(56): a = tau * k / 56; p.line([(256 + 128 * cos(a), 256 + 128 * sin(a)), (256 + 234 * cos(a), 256 + 234 * sin(a))], ('0f6c6a' if k % 2 else 'bdf0d8') if n == 'iris' else ('b87a14' if k % 2 else 'fff0b0'), 4)
        p.d.ellipse((4, 4, 508, 508), outline=rgb('navy'), width=30)
    if n == 'bill':
        p.d.rectangle((0, 0, w, 90), rgb('teal')); p.text(w / 2, 46, 'YOUR SAVINGS', 420, 46, 'cream'); lines(p, 40, 300, 130, 440, 30, 'navy', 7); lines(p, 350, 470, 130, 440, 30, 'red', 7); p.text(w / 2, 470, 'SIGH.', 150, 46, 'navy')
    if n == 'dial':
        p.oval(256, 256, 252, 'iron'); p.oval(256, 256, 232, 'steel'); p.oval(256, 256, 170, 'navy'); p.oval(256, 256, 150, 'b8c8cc')
        for k in range(40): a = tau * k / 40; r0 = 176 if k % 5 == 0 else 200; p.line([(256 + r0 * cos(a), 256 + r0 * sin(a)), (256 + 224 * cos(a), 256 + 224 * sin(a))], 'navy', 9 if k % 5 == 0 else 5)
        p.shell(256, 250, 84, 'gold')
    if n == 'keys':
        for j in range(4):
            for i in range(4): c = 'gold' if i == 3 else 'cream'; p.rr(30 + i * 118, 30 + j * 118, 128 + i * 118, 128 + j * 118, 20, 'dark'); p.rr(34 + i * 118, 30 + j * 118, 124 + i * 118, 118 + j * 118, 18, c); p.text(79 + i * 118, 74 + j * 118, ('789-', '456+', '123X', '0.0=')[j][i], 34, 46, 'navy')
    if n == 'clock':
        p.oval(256, 256, 250, 'navy'); p.oval(256, 256, 226, 'cream')
        for k in range(12): a = tau * k / 12; p.line([(256 + 176 * cos(a), 256 + 176 * sin(a)), (256 + 208 * cos(a), 256 + 208 * sin(a))], 'navy', 14)
        p.line([(256, 256), (256 + 90, 256 - 110)], 'navy', 20); p.line([(256, 256), (256 - 150, 256 - 40)], 'red', 12); p.oval(256, 256, 20, 'navy')
    if n == 'marble':
        for _ in range(16):
            x, y, t = R.uniform(0, w), R.uniform(0, h), R.uniform(0, tau); L = [(x, y)]
            for k in range(14): t += R.uniform(-.5, .5); x += 30 * cos(t); y += 30 * sin(t); L.append((x, y))
            p.line(L, R.choice(['dccfb8', 'd3c9bd', 'e6d9c4']), R.randint(2, 7))
    if n == 'black':
        for _ in range(13):
            x, y, t = R.uniform(0, w), R.uniform(0, h), R.uniform(0, tau); L = [(x, y)]
            for k in range(16): t += R.uniform(-.6, .6); x += 26 * cos(t); y += 26 * sin(t); L.append((x, y))
            p.line(L, R.choice(['4b4f63', 'c29a4a', '363b4d', '6d6f80']), R.randint(1, 4))
    if n == 'pinstripe':
        for x in range(16, w, 42): p.d.line((x, 0, x, h), rgb('aab2c8'), 4)
    if n == 'red':
        for i in range(5):
            for j in range(5): x, y = i * 128 - (64 if j % 2 else 0), j * 128; p.d.line((x, y, x + 64, y + 128), rgb('8d0c22'), 6); p.d.line((x + 128, y, x + 64, y + 128), rgb('8d0c22'), 6)
    if n == 'carpet': p.d.rectangle((0, 0, 40, h), rgb('gold')); p.d.rectangle((w - 40, 0, w, h), rgb('gold'))
    if n == 'wood':
        for y in range(0, h, 9): p.d.line([(x, y + 5 * sin(x / 70 + y)) for x in range(0, w + 20, 20)], R.choice([rgb('7a4526'), rgb('96603a'), rgb('80492a')]), 4)
    if n in ('steel',):
        for y in range(0, h, 3): p.d.line((0, y, w, y), tuple(max(0, min(255, v + R.randint(-7, 7))) for v in rgb(n)))
    if n == 'boardA': p.d.rectangle((108, 0, 148, h), rgb('cream')); p.d.rectangle((120, 0, 136, h), rgb('navy'))
    if n == 'boardB': [p.d.rectangle((0, y, w, y + 26), rgb('cream')) for y in (40, 104, 168)]
    if n == 'fishstripe': [p.d.rectangle((x, 0, x + 36, h), rgb('cream')) for x in (0, 73, 146, 219)]
    if n == 'xp':
        g = np.mgrid[0:h, 0:w]; r = np.hypot(g[0] - h / 2, g[1] - w / 2) / 256; k = np.clip(1.1 - r, 0, 1)[..., None]
        return np.array(rgb('7422c4')) * (1 - k) + np.array(rgb('a14df0')) * k
    if n == 'paper': lines(p, 20, w - 20, 24, h - 12, 22, 'cfc8b4', 4)
    return np.asarray(p.im).astype('f')


if __name__ == '__main__':
    A, O = Image.new('RGB', (SIZE, SIZE)), Image.new('RGB', (SIZE, SIZE))
    for n in NAMES:
        x, y, w, h = TILES[n]
        a, o = weather(np.asarray(tile(n), 'f'), n, w, h, QUIET.get(n, .75))
        A.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (x, y)); O.paste(Image.fromarray(np.uint8(np.clip(o, 0, 255))), (x, y))
    A.save(os.path.join(HERE, 'Clamantha_Paint.png'), compress_level=6)
    O.resize((2048, 2048), Image.Resampling.BILINEAR).save(os.path.join(HERE, 'Clamantha_ORM.png'))
    os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
    A.resize((1400, 1400), Image.Resampling.LANCZOS).save(os.path.join(HERE, '..', 'work', 'sheet_small.png'))
