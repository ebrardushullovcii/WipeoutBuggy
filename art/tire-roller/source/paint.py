"""Paints one colour picture and one roughness/metal picture for each map: python paint.py [Coast Desert Dam]
Needs Pillow and NumPy. The only lettering is the game's own font."""
import os, random, sys
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from regions import R, SW
Z = 2; FONT = '../../screens/fonts/BowlbyOne-Regular.ttf'
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c)
def mix(a, b, t): return tuple(round(x * (1 - t) + y * t) for x, y in zip(hx(a), hx(b)))
def canvas(n, a, b=None):
    global im, d, W, H, NOW
    NOW = n; random.seed(n); W, H = R[n][2] * Z, R[n][3] * Z; im = Image.new('RGB', (W, H), hx(a)); d = ImageDraw.Draw(im)
    if b:
        for y in range(H): d.line((0, y, W, y), mix(a, b, 1 - y / H))
def field(w, h, k): return np.asarray(Image.fromarray(rnd.normal(0, 1, (max(2, h // k), max(2, w // k))).astype('f')).resize((w, h), Image.Resampling.BICUBIC))
def stamp(rough=.35, metal=0, noise=3., mask=None):
    """Shrinks the canvas into the atlas with a little grain. mask: (picture, roughness, metal) for a second material in the same rectangle"""
    x, y, w, h = R[NOW]; a = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS)).astype(float); f = field(w, h, 2) * .45 + field(w, h, 14) * .7 + field(w, h, 46) * .8
    atlas.paste(Image.fromarray(np.uint8((a * (1 + .0075 * noise * f[:, :, None])).clip(0, 255))), (x, y))
    r = rough + .022 * field(w, h, 9) + .03 * field(w, h, 40); m = np.full((h, w), float(metal))
    if mask: q = np.asarray(mask[0].resize((w, h))).astype(float) / 255; r = r * (1 - q) + mask[1] * q; m = m * (1 - q) + mask[2] * q
    o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8(r.clip(.04, 1) * 255); o[..., 2] = np.uint8(m * 255); orm.paste(Image.fromarray(o), (x, y))
def txt(x, y, s, t, c, o=0, oc='0b1b30', rot=0):
    f = ImageFont.truetype(FONT, int(s * Z))
    if not rot: d.text((x * Z, y * Z), t, hx(c), font=f, anchor='mm', stroke_width=int(o * Z), stroke_fill=hx(oc)); return
    q = Image.new('L', (W, H)); ImageDraw.Draw(q).text((x * Z, y * Z), t, 255, font=f, anchor='mm'); q = q.rotate(rot, center=(x * Z, y * Z), resample=Image.Resampling.BICUBIC); im.paste(hx(c), (0, 0), q)
def ell(x, y, a, b, c): d.ellipse(((x - a) * Z, (y - b) * Z, (x + a) * Z, (y + b) * Z), hx(c))
def rect(x, y, u, v, c): d.rectangle((x * Z, y * Z, u * Z, v * Z), hx(c))
def poly(p, c): d.polygon([(x * Z, y * Z) for x, y in p], hx(c))
def line(p, c, w):
    d.line([(x * Z, y * Z) for x, y in p], hx(c), int(w * Z), joint='curve')
    for x, y in (p[0], p[-1]): ell(x, y, w / 2, w / 2, c)
def soft(x, y, a, b, c, k=1.):
    """a blurred spot"""
    global im, d
    q = Image.new('L', (W // 4, H // 4)); s = Z / 4; ImageDraw.Draw(q).ellipse(((x - a) * s, (y - b) * s, (x + a) * s, (y + b) * s), int(255 * k)); q = q.filter(ImageFilter.GaussianBlur(min(a, b) * s * .45)).resize((W, H)); im.paste(hx(c), (0, 0), q); d = ImageDraw.Draw(im)
def splat(x, y, r, c, seed, wrap=True, dr=None):
    """thrown paint: a blob with fingers and drops. Goes on at the other end of a strip"""
    q = random.Random(seed); n = 26; pts = []
    for i in range(n):
        a = tau * i / n; k = (.70 + .25 * q.random()) if i % 2 else (1.0 + .55 * q.random() ** 2); pts.append((a, k * r))
    drops = [(a := q.uniform(0, tau), r * q.uniform(1.4, 2.1), r * q.uniform(.05, .16)) for _ in range(9)]
    for dx in ((-W / Z, 0, W / Z) if wrap else (0,)):
        P = []
        for i in range(n):      # rounded fingers
            a, k = pts[i]; b, l = pts[(i + 1) % n]; b = b if b > a else b + tau
            for t in (0, .25, .5, .75): u = t * t * (3 - 2 * t); e = a + (b - a) * t; P.append((x + dx + cos(e) * (k + (l - k) * u), y + sin(e) * (k + (l - k) * u)))
        for g, col in ((d, c),) + (((dr, 'ffffff'),) if dr else ()):
            g.polygon([(p * Z, s * Z) for p, s in P], hx(col) if g is d else 255)
            for a, l, s in drops: X_, Y_ = x + dx + cos(a) * l, y + sin(a) * l; g.ellipse(((X_ - s) * Z, (Y_ - s) * Z, (X_ + s) * Z, (Y_ + s) * Z), hx(col) if g is d else 255)
def grain(a, b, n, w=(1, 3), step=8, amp=3):
    for i in range(n):
        y = random.uniform(0, H / Z); f, g = random.uniform(.01, .05), random.uniform(0, 9); d.line([(x * Z, (y + amp * sin(x * f + g)) * Z) for x in range(-4, W // Z + step, step)], mix(a, b, random.random()), int(random.uniform(*w) * Z))
PAL = {  # what changes with the clothes
 'Coast': {},
 'Desert': {'cap': ('dfe4e2', 'ffffff'), 'capdk': ('23303e', '3a4a5a'), 'capwhite': ('f0b8b0', 'ffd8d0'), 'pad': ('0f8f8c', '30d0c0'), 'paddk': ('065a5c', '0f8f8c'), 'elastic': ('23303e', '3a4a5a'), 'trim': ('0f8f8c', '23c0b0'), 'strap': ('0f8f8c', '23c0b0'), 'flagred': ('0a5a9a', '1f86d8')},
 'Dam': {'cap': ('e4ecf0', 'ffffff'), 'capdk': ('e0407a', 'ff86ac'), 'capwhite': ('e0407a', 'ff86ac'), 'pad': ('f0c21a', 'ffe868'), 'paddk': ('1e7a3c', '3cb060'), 'elastic': ('e4ecf0', 'ffffff'), 'trim': ('e0407a', 'ff86ac'), 'strap': ('e0407a', 'ff86ac')},
}
for MAP in sys.argv[1:] or ('Coast', 'Desert', 'Dam'):
    rnd = np.random.default_rng(5); atlas = Image.new('RGB', (2048, 2048), '#20262e'); orm = Image.new('RGB', (2048, 2048), (255, 150, 0))
    for n, (a, b, r, m) in SW.items():
        a, b = PAL[MAP].get(n, (a, b)); canvas(n, a, b)
        if n in ('wood', 'woodlt', 'wooddk', 'rope'): grain(a, b, 40, (1, 3), 6)
        if n in ('pad', 'paddk') and MAP == 'Dam':       # kitchen sponges
            for _ in range(130): q = random.uniform(1, 3.4); ell(random.uniform(0, 128), random.uniform(0, 128), q, q, mix(a, '000000', random.uniform(.08, .25)))
        if n in ('sockA', 'sockB'):
            for x in range(0, 128, 8): d.line((x * Z, 0, x * Z, H), mix(a, b, .2), Z)
        stamp(r, m, 1.5 if n in ('white', 'cap', 'capwhite') else 4)
    # ---------------------------------------------------------------- the person. Normal skin below the neck, green above it
    canvas('face', '9cc46a', 'b4d484'); soft(512, 470, 420, 110, '86b052', .8); soft(512, 60, 330, 90, 'd8d49a', .75)
    for s in (-1, 1): soft(512 + s * 132, 330, 92, 84, '6fa03e', .85); soft(512 + s * 150, 300, 40, 30, 'd4ec9c', .75)
    for x, y in ((432, 215), (590, 215)): soft(x, y, 62, 40, '7a9a4e', .7)
    # a mouth that has to stay shut: a wavy line between two full cheeks, with skin all around
    P = [(512 + x, 404 + 7.5 * sin(x / 60 * tau) * (1 - (x / 86) ** 2)) for x in range(-62, 63, 3)]; soft(512, 430, 44, 14, '6f9a44', .8); line(P, '3a1a1c', 9)
    for s in (-1, 1): line([(512 + s * 66, 390), (512 + s * 73, 403), (512 + s * 67, 417)], '5c8038', 6)
    stamp(.45, 0, 2.5)
    canvas('torso', 'f0bc94', 'f8cca4'); soft(256, 40, 190, 34, 'f09a78', .5)
    # ribs, because he is thin, and a race number that he gave himself
    for s in (-1, 1):
        for k in range(3): line([(256 + s * (52 + 4 * i), 128 + 22 * k - 2.2 * sin(i / 9 * pi)) for i in range(10)], 'dc9c74', 3.4)
    ell(256, 214, 4, 6, 'c07850'); stamp(.45, 0, 2.5)
    for n in ('arm', 'leg'): canvas(n, 'eeb48c', 'fbcfa8'); n == 'arm' and soft(128, 30, 150, 40, 'f09a78', .5); stamp(.45, 0, 2.5)
    A, B_, C = {'Coast': ('fff4dc', 'f2541e', '0f8f8c'), 'Desert': ('2f86d8', 'fff4dc', '1a5aa0'), 'Dam': ('ffffff', '4a9ae0', 'ff86ac')}[MAP]; canvas('shorts', A)
    if MAP == 'Coast': [rect(x, 0, x + 32, 256, B_) for x in range(0, 512, 64)]
    if MAP == 'Desert':
        for i in range(34): x, y = (i * 83) % 512, (i * 47) % 230; line([(x, y - 9), (x, y + 9)], B_, 7); line([(x - 8, y + 1), (x - 8, y - 5)], B_, 5); line([(x + 8, y - 1), (x + 8, y - 7)], B_, 5); line([(x - 8, y + 1), (x + 8, y - 1)], B_, 4)
    if MAP == 'Dam': [ell(x + (y // 44 % 2) * 26, y, 11, 11, B_ if (x // 52 + y // 44) % 3 else C) for x in range(0, 540, 52) for y in range(14, 230, 44)]
    rect(0, 226, 512, 256, C); stamp(.6, 0, 3)
    ir = {'Coast': ('0a3a5c', '3fb0f0'), 'Desert': ('0a3a5c', '3fb0f0'), 'Dam': ('0a3a5c', '3fb0f0')}[MAP]; canvas('eye', ir[1], ir[0]); random.seed(3)
    for i in range(70): a = random.uniform(0, tau); line([(128 + 50 * cos(a), 128 + 50 * sin(a)), (128 + random.uniform(70, 100) * cos(a), 128 + random.uniform(70, 100) * sin(a))], mix(ir[0], ir[1], random.random()), 1.4)
    ell(128, 128, 50, 54, '0c0814'); ell(86, 74, 28, 28, 'ffffff'); ell(162, 170, 11, 11, 'cfeeff'); stamp(.12, 0, 1)
    canvas('dizzy', 'fffdf4'); line([(128 + 118 * (i / 140) * cos(2.7 * tau * i / 140), 128 + 118 * (i / 140) * sin(2.7 * tau * i / 140)) for i in range(141)], '0b1b30', 17); stamp(.2, 0, 1)
    canvas('bib', 'fffaf0'); d.rectangle((0, 0, W - 1, H - 1), outline=hx('d8d0c0'), width=6 * Z); txt(128, 128, 128, '13', '14202e'); [ell(x, y, 8, 8, 'b8c4cc') for x in (24, 232) for y in (24, 232)]; stamp(.7, 0, 2)
    # ---------------------------------------------------------------- his flag: one side says what he screams, the other what he means
    red = {'Coast': 'e01e22', 'Desert': '1566b4', 'Dam': 'e0407a'}[MAP]
    for n, t, s in (('flagA', 'HELP!', 148), ('flagB', 'WHEE!', 138)):
        canvas(n, 'fffdf6'); rect(0, 0, 512, 40, red); rect(0, 344, 512, 384, red); txt(256, 188, s, t, red); stamp(.75, 0, 3)
    if MAP == 'Dam':        # not a flag, a sock
        canvas('flagA', 'fffaf4'); [rect(0, y, 512, y + 24, 'f04a86') for y in range(6, 384, 48)]; ell(20, 340, 92, 84, '2f86d8'); rect(372, 200, 512, 384, '2f86d8'); [line([(x, 0), (x, 26)], 'e8dcd4', 3) for x in range(6, 260, 14)]; stamp(.85, 0, 4)
    # ---------------------------------------------------------------- the wheel. Every strip goes around once
    paint = Image.new('L', (R['side'][2] * Z, R['side'][3] * Z)); pd = ImageDraw.Draw(paint)
    if MAP == 'Coast':
        canvas('side', '20252c', '2a3038'); [rect(0, y, 2048, y + 5, '3a424c') for y in (10, 176)]
        for k in range(2):
            x = 1024 * k; txt(x + 352, 97, 88, 'THIS SIDE UP', 'f4f2ea')
            for q in (x + 770, x + 930): poly([(q, 34), (q + 50, 92), (q + 22, 92), (q + 22, 158), (q - 22, 158), (q - 22, 92), (q - 50, 92)], 'f4f2ea')
        splat(840 + 14, 30, 34, 'fdfdf8', 4, dr=pd); splat(1500, 176, 40, 'fdfdf8', 9, dr=pd); stamp(.7, 0, 4)
        paint = Image.new('L', (R['tread'][2] * Z, R['tread'][3] * Z)); pd = ImageDraw.Draw(paint); canvas('tread', '1b2027', '262c34')
        for s in (0, 1):        # the lugs again as paint, for the versions that have none
            for k in range(20):
                u = 2048 / 20 * (k + .5 * s); p = [(u + a, y if s else 256 - y) for a, y in ((-24, 0), (22, 0), (-22 - 40 + 18, 136), (-22 - 62, 136))]
                for dx in (-2048, 0, 2048): poly([(a + dx, y) for a, y in p], '39424c')
        for x, y, r, s in ((250, 128, 92, 1), (770, 70, 58, 2), (960, 190, 70, 3), (1500, 120, 100, 5), (1840, 200, 46, 7)): splat(x, y, r, 'fdfdf8', s, dr=pd)
        stamp(.78, 0, 4, (paint, .4, 0)); canvas('inner', '12161b', '1c2229'); [rect(x, 0, x + 6, 128, '262e37') for x in range(0, 2048, 64)]; stamp(.85, 0, 4)
    if MAP == 'Desert':
        canvas('side', 'f2ece0', 'fffdf6')
        for k in range(8):
            x = 256 * k; rect(x - 3, 0, x + 3, 192, '5a3418')
            for y in (36, 156): ell(x + 26, y, 9, 9, '3a4450'); ell(x + 230, y, 9, 9, '3a4450')
        for i in range(70): x, y = random.uniform(0, 2048), random.choice((random.uniform(0, 26), random.uniform(166, 192))); l = random.uniform(10, 46); line([(x, y), (x + l, y + random.uniform(-3, 3))], random.choice(('b07c46', '8a4e22', 'd8c8a8')), random.uniform(3, 9))
        txt(512, 98, 96, 'NO BRAKES', '7a3e18'); txt(1536, 98, 96, 'NO REGRETS', '7a3e18'); line([(1536 - 330, 104), (1536 - 205, 90)], 'c4141c', 13); stamp(.7, 0, 4)
        canvas('tread', 'efe8da', 'fffaf0'); iron = Image.new('L', (W, H)); pi_ = ImageDraw.Draw(iron)
        for k in range(8):
            x = 256 * k
            if k % 2: rect(x, 0, x + 256, 256, '9a5c2c'); [line([(x + 4, y), (x + 252, y + random.uniform(-3, 3))], mix('7a4420', 'b87840', random.random()), 2.4) for y in range(6, 256, 9)]
        rect(0, 94, 2048, 162, '39434f'); pi_.rectangle((0, 94 * Z, W, 162 * Z), fill=255)
        for k in range(16): ell(128 * k + 64, 128, 15, 15, '8c9aa8'); ell(128 * k + 60, 124, 6, 6, 'd4dee6')
        for k in range(8): rect(256 * k - 4, 0, 256 * k + 4, 94, '4a2a14'); rect(256 * k - 4, 162, 256 * k + 4, 256, '4a2a14')
        stamp(.7, 0, 4, (iron, .4, .6)); canvas('inner', '8a4e22', 'b87840'); grain('7a4420', 'c8844a', 40, (1, 3), 16); stamp(.75, 0, 4)
    if MAP == 'Dam':
        canvas('side', 'c4d2dc', 'e6f0f6'); [rect(0, y, 2048, y + 6, '93a5b4') for y in (8, 178)]
        for k, t in enumerate(('WASH', 'SPIN', 'BLEH')):
            x = 2048 / 3 * (k + .5); txt(x, 98, 100, t, '1d4f86'); q = 2048 / 3 * k; ell(q if k else 2, 98, 40, 40, '1d4f86'); ell(q if k else 2, 98, 26, 26, 'e6f0f6'); k or (ell(2046, 98, 40, 40, '1d4f86'), ell(2046, 98, 26, 26, 'e6f0f6'))
        stamp(.3, .35, 2)
        canvas('tread', 'b4c4d0', 'e2ecf4'); holes = Image.new('L', (W, H))
        for x in range(0, 2048, 32):
            for j, y in enumerate(range(18, 256, 28)): ell(x + 16 * (j % 2) + 8, y, 7.5, 7.5, '46586a'); ell(x + 16 * (j % 2) + 7, y - 1.5, 5.5, 5.5, '2a3948')
        for k in range(3): x = 2048 / 3 * k + 200; rect(x, 0, x + 84, 256, '2f86d8')      # three blue bars, where the paddles are screwed on
        stamp(.28, .5, 2); canvas('inner', 'a4b4c2', 'd4e0ea')
        for x in range(0, 2048, 32):
            for j, y in enumerate(range(12, 128, 21)): ell(x + 16 * (j % 2) + 8, y, 6.5, 6, '3a4c5e')
        stamp(.28, .5, 2)
    # back of the drum
    canvas('plate', 'b8c8d4', 'e2ecf4'); c = 224
    for k in range(12): a = tau * k / 12; poly([(c + 60 * cos(a - .16), c + 60 * sin(a - .16)), (c + 190 * cos(a - .075), c + 190 * sin(a - .075)), (c + 190 * cos(a + .075), c + 190 * sin(a + .075)), (c + 60 * cos(a + .16), c + 60 * sin(a + .16))], '93a5b4')
    rect(40, 160, 408, 288, 'e8f0f6'); txt(c, 194, 50, 'HAND WASH', 'd8326e'); txt(c, 254, 50, 'ONLY', 'd8326e'); stamp(.3, .5, 2)
    canvas('back', 'f0bc94'); stamp()
    canvas('cappic', *{'Coast': ('0f8f8c', '1cc0b4'), 'Desert': ('f2efe6', 'ffffff'), 'Dam': ('eef4f8', 'ffffff')}[MAP])
    if MAP == 'Desert':
        for x, y, r, s in ((60, 90, 46, 1), (200, 40, 40, 2), (260, 170, 52, 3), (390, 80, 50, 4), (470, 200, 40, 5), (120, 215, 40, 6)): [ell(x + r * .5 * cos(s + a), y + r * .4 * sin(s + a), r * .62, r * .5, '2a3644') for a in (0, 2.2, 4.1)]
    if MAP == 'Dam': [ell(x + (j % 2) * 32, y, 9, 9, 'ff86ac') for x in range(0, 540, 64) for j, y in enumerate(range(24, 256, 52))]
    if MAP == 'Coast': rect(0, 0, 512, 0, 'ffffff')
    stamp(.25 if MAP != 'Dam' else .8, 0, 2)
    atlas.save('maps/TireRoller_%s.png' % MAP); orm.save('maps/TireRoller_%s_ORM.png' % MAP); print(MAP)
