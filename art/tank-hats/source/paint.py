"""Paints the one colour picture of all nine hats: python paint.py -> maps/Tank_Hats.png. Needs Pillow and NumPy."""
import os
import random
from math import cos, pi, radians, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/regions.py', encoding='utf8').read())
FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
Q = 2                                   # everything is drawn twice as large
atlas = Image.new('RGB', (2048, 2048), '#7a8a90')
rng = np.random.default_rng(7)


def hx(c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return '%02x%02x%02x' % tuple(int(round(p + (q - p) * t)) for p, q in zip(hx(a), hx(b)))


class Canvas:
    """One region. Units are pixels of the finished picture, y down."""
    def __init__(s, name, top, bottom=None):
        s.name = name; s.w, s.h = R[name][2:]; t = np.linspace(0, 1, s.h * Q)[:, None, None]
        a = np.array(hx(top)) * (1 - t) + np.array(hx(bottom or top)) * t
        s.im = Image.fromarray(np.uint8(np.broadcast_to(a, (s.h * Q, s.w * Q, 3)))); s.d = ImageDraw.Draw(s.im); s.r = random.Random(name)
    def line(s, p, c, w): s.d.line([(x * Q, y * Q) for x, y in p], '#' + c, max(1, round(w * Q)), joint='curve')
    def poly(s, p, c): s.d.polygon([(x * Q, y * Q) for x, y in p], '#' + c)
    def oval(s, x, y, a, c, b=None): b = b or a; s.d.ellipse([v * Q for v in (x - a, y - b, x + a, y + b)], '#' + c)
    def rect(s, x0, y0, x1, y1, c, r=0): s.d.rounded_rectangle([v * Q for v in (x0, y0, x1, y1)], r * Q, '#' + c)
    def text(s, x, y, t, w, h, c, rot=0, edge=None):
        f = ImageFont.truetype(FONT, 300); l, a, r, b = f.getbbox(t); m = Image.new('L', (r - l + 20, b - a + 20)); ImageDraw.Draw(m).text((10 - l, 10 - a), t, font=f, fill=255)
        m = m.resize((int(w * Q), int(h * Q)), Image.Resampling.LANCZOS).rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
        at = (int(x * Q - m.width / 2), int(y * Q - m.height / 2))
        if edge:
            e = m.filter(ImageFilter.MaxFilter(9)); s.im.paste(hx(edge), at, e)
        s.im.paste(hx(c), at, m)
    def soft(s, x, y, a, c, k=.5, b=None):
        """A blurred spot."""
        b = b or a; m = Image.new('L', (s.w, s.h)); ImageDraw.Draw(m).ellipse((x - a, y - b, x + a, y + b), fill=int(255 * k)); m = m.filter(ImageFilter.GaussianBlur(min(a, b) * .45)).resize(s.im.size)
        s.im.paste(hx(c), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def scuffs(s, n, k=.35, seed=1, length=(4, 22)):
        for _ in range(n):
            x, y, l = s.r.uniform(0, s.w), s.r.uniform(0, s.h), s.r.uniform(*length); p = s.im.getpixel((min(s.w * Q - 1, int(x * Q)), min(s.h * Q - 1, int(y * Q))))
            up = s.r.random() < .65; s.line([(x, y), (x + l, y + s.r.uniform(-3, 3))], mix('%02x%02x%02x' % p, 'ffffff' if up else '15263a', k * (1 if up else .6)), s.r.uniform(.4, 1.6))
    def done(s, grain=.05, streak=0):
        """The same sunburnt, slightly brushed finish as on the tank."""
        a = np.asarray(s.im.resize((s.w, s.h), Image.Resampling.LANCZOS)).astype(np.float32)
        def noise(w, h): return np.asarray(Image.fromarray(rng.normal(size=(max(2, h), max(2, w))).astype('f')).resize((s.w, s.h), Image.Resampling.BICUBIC))
        n = noise(s.w // 40, s.h // 40) * .5 + noise(s.w // 9, s.h // 9) * .25
        if streak: n = n + noise(s.w // 3, s.h // 60) * streak
        a = a * (1 + grain * n)[..., None]; x, y = R[s.name][:2]
        atlas.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (x, y))


# ---- single colours
for n, c in SWATCH.items():
    k = Canvas(n, mix(c, 'ffffff', .08), mix(c, '10243a', .04 if n in ('gold2', 'yellow') else .26)); k.done(.03)

# ---- 1 sun hat. The weave runs round the hat, v goes from the edge (bottom) to the middle of the crown (top)
def weave(name, base, dark, light, cw, ch):
    k = Canvas(name, base); rows = k.h // ch; cols = k.w // cw
    for j in range(rows):
        for i in range(cols):
            x, y = i * cw, j * ch; c = mix(base, light, k.r.uniform(0, .75)) if (i + j) % 2 else mix(base, dark, k.r.uniform(.1, .55))
            k.rect(x + .5, y + .8, x + cw - .5, y + ch - .8, c, 2.5)
            if (i + j) % 2: k.line([(x + 2, y + ch * .33), (x + cw - 2, y + ch * .33)], mix(c, 'ffffff', .4), 1.1)
        k.line([(0, j * ch), (k.w, j * ch)], mix(base, '7a4310', .75), 1.5)
    return k
k = weave('straw', 'f3c355', 'c98426', 'ffe79a', 16, 12); k.rect(0, 366, 512, 384, 'c8801f'); [k.line([(x, 366), (x + 9, 384)], 'ffe08a', 2.5) for x in range(0, 512, 12)]; k.done(.07)
k = weave('straw_under', 'cf9440', '9a5f1f', 'e8b765', 16, 11); k.done(.06)
k = Canvas('ribbon', 'f4502c', 'cf3216')
for y in (24, 104): k.rect(0, y - 6, 256, y + 6, 'fff1cc')
for x in range(16, 256, 32): k.oval(x, 64, 9, 'fff1cc')
k.done(.05)
k = Canvas('petal', 'ff9cc8', 'e02c78'); [k.line([(64, 128), (64 + (i - 3) * 20, 4)], 'ffc4de' if i % 2 else 'c71f66', 2) for i in range(7)]; k.done(.04)
k = Canvas('leaf', '5cc04a', '257a35'); k.line([(64, 128), (64, 0)], 'a6e07a', 4); [k.line([(64, y), (64 + s * 56, y - 28)], '8ad468', 2.4) for y in range(24, 128, 20) for s in (-1, 1)]; k.done(.04)
k = Canvas('tag', 'fff6dc', 'f6e4b8'); k.rect(5, 5, 379, 251, 'd8361f', 16); k.rect(13, 13, 371, 243, 'fff6dc', 11); k.rect(13, 13, 371, 84, 'd8361f', 11); k.rect(13, 60, 371, 84, 'd8361f')
k.text(218, 50, 'FINAL SALE', 270, 44, 'fff6dc'); k.text(192, 148, '3.99', 300, 100, '1b2f42'); k.text(192, 221, 'NO RETURNS', 220, 25, 'd8361f'); k.oval(45, 48, 21, 'd89340'); k.oval(45, 48, 13, '1b2f42'); k.done(.03)

# ---- 2 ice cream cone
k = Canvas('waffle', 'ee9c38', 'd0701c')
for i in range(-9, 18):
    for s in (-1, 1):
        a, b = i * 64, i * 64 + s * 256; k.line([(a + 3, 0), (b + 3, 256)], 'a8541a', 9); k.line([(a - 3, 0), (b - 3, 256)], 'ffcf7c', 6)
k.soft(90, 60, 60, 'ffdc92', .3); k.soft(380, 170, 80, 'b9621c', .3); k.done(.07)
k = Canvas('wafer', 'f7b75a', 'c06f22'); [k.rect(x + 3, 10, x + 26, 118, 'ffd48a', 6) for x in range(0, 512, 32)]; [k.rect(x + 7, 18, x + 26, 118, 'dd9038', 5) for x in range(0, 512, 32)]; k.done(.06)
k = Canvas('berry', 'ff7aa4', 'ec4a7e')
for _ in range(70): x, y, r = k.r.uniform(0, 384), k.r.uniform(0, 256), k.r.uniform(2, 7); k.oval(x, y, r * 1.5, 'd8315f' if k.r.random() < .55 else 'ffc0d2', r)
for y in range(18, 256, 34): k.line([(x, y + 5 * sin(x * .05 + y)) for x in range(0, 392, 8)], 'ffb6cb', 3)
k.done(.05)
k = Canvas('vanilla', 'fff3cf', 'f3d58f')
for y in range(12, 256, 30): k.line([(x, y + 4 * sin(x * .07 + y)) for x in range(0, 264, 8)], 'fffbea', 3.5)
for _ in range(45): k.oval(k.r.uniform(0, 256), k.r.uniform(0, 256), 1.5, '8a5a2a')
k.done(.04)
k = Canvas('under', '9c4a63', '6a2c47'); k.done(.08)

# ---- 3 moon cheese, the colours of the Big Cheese
k = Canvas('cheese', 'ffd030', 'e89a10')
for _ in range(60): k.soft(k.r.uniform(0, 512), k.r.uniform(0, 512), k.r.uniform(18, 60), 'ffe26a' if k.r.random() < .5 else 'd08a08', .3)
for _ in range(120): x, y, r = k.r.uniform(8, 504), k.r.uniform(8, 504), k.r.uniform(1.5, 5.5); k.oval(x, y, r, 'c98a12'); k.oval(x + r * .25, y + r * .3, r * .72, 'f2bd2c')
k.done(.06)
k = Canvas('hole', 'd9800e', 'a04c06'); k.done(.09)
k = Canvas('bite', 'fff3b0', 'ffd95e')
for _ in range(90): x, y = k.r.uniform(0, 256), k.r.uniform(0, 256); k.line([(x, y), (x + k.r.uniform(-4, 4), y + k.r.uniform(10, 40))], 'ffeea0' if k.r.random() < .5 else 'f6cc58', k.r.uniform(1, 2.5))
k.done(.05)
k = Canvas('cheese_under', 'c47c12', '9a5608'); k.done(.08)
k = Canvas('flag', 'fff6dc'); k.rect(0, 0, 256, 176, 'fff6dc'); k.rect(0, 0, 256, 26, 'd8361f'); k.rect(0, 150, 256, 176, 'd8361f'); k.text(130, 88, 'YUM', 196, 88, '1b2f42'); k.done(.04)
k = Canvas('pick', 'e6bd7c', 'b98343'); [k.line([(0, y), (256, y + k.r.uniform(-4, 4))], 'a06c30', 1.3) for y in range(6, 80, 9)]; k.done(.05)

# ---- 4 cowboy hat
k = Canvas('leather', 'c47a3c', '9a5222')
for _ in range(80): k.soft(k.r.uniform(0, 512), k.r.uniform(0, 384), k.r.uniform(12, 44), 'e2a05c' if k.r.random() < .55 else '7a3a14', .25)
for y in (352, 366): [k.rect(x, y - 2, x + 9, y + 2, 'ffe2ac', 2) for x in range(2, 512, 16)]
k.rect(0, 374, 512, 384, '6a3010'); k.scuffs(160, .22); k.done(.08)
k = Canvas('leather_under', '8a4a20', '6a3412'); k.scuffs(70, .15); k.done(.08)
k = Canvas('band', '1b2f42', '132232'); k.rect(0, 14, 512, 24, 'd89340'); k.rect(0, 104, 512, 114, 'd89340')
for x in range(32, 512, 64): k.poly([(x - 26, 64), (x, 36), (x + 26, 64), (x, 92)], '12a99b'); k.poly([(x - 14, 64), (x, 49), (x + 14, 64), (x, 79)], 'ffd02e'); k.oval(x + 32, 64, 6, 'f4502c')
k.done(.04)

# ---- 5 cactus. One tile is one rib: valley, crest, valley
for n, a, b, c in (('cactus', '4db85e', '1f7a4a', 'b4ea7e'), ('cactus_small', '9ad63c', '4f9a2c', 'e6ff9a')):
    k = Canvas(n, a, b); a_ = np.asarray(k.im).astype(np.float32); u = np.linspace(-1, 1, a_.shape[1])[None, :, None]; crest = np.exp(-(u / .30) ** 2); valley = np.abs(u) ** 2.2
    a_ = a_ * (1 - .55 * valley) + np.array(hx('0d3a34')) * .55 * valley; a_ = a_ + (np.array(hx(c)) - a_) * .5 * crest; k.im = Image.fromarray(np.uint8(a_)); k.d = ImageDraw.Draw(k.im)
    for y in range(28, 512, 58):
        for q in range(7): t = tau * q / 7; k.line([(128, y), (128 + 21 * cos(t), y + 15 * sin(t))], 'fff6d8', 3)
        k.oval(128, y, 6.5, 'd8a24a')
    k.done(.05)

# ---- 6 shark fin, seen from the side. v runs up the fin
k = Canvas('fin', '3f6484', '6f98b4')
for _ in range(50): k.soft(k.r.uniform(0, 512), k.r.uniform(0, 512), k.r.uniform(15, 50), '9ab6c8' if k.r.random() < .5 else '3f5a73', .28)
k.scuffs(150, .35)
for x, y, l in ((330, 210, 60), (346, 226, 52), (318, 244, 56)): k.line([(x, y), (x + l, y - 40)], 'd7e4ea', 4)
k.done(.06)
k = Canvas('elastic', 'fff1cc', 'ecd9ab')
for y in (26, 102): k.rect(0, y - 11, 512, y + 11, 'f4502c')
for y in (64,): k.rect(0, y - 9, 512, y + 9, '12a99b')
[k.line([(x, 0), (x, 128)], 'c9a874', 1.3) for x in range(3, 512, 7)]; k.done(.05)
k = Canvas('plaster', 'f2b98a', 'dd9a68'); k.rect(88, 8, 168, 120, 'ffe0bd', 6); [k.oval(x, y, 4, 'b87848') for x in (22, 44, 66, 190, 212, 234) for y in (28, 64, 100)]; [k.oval(x, y, 3.4, 'dcae84') for x in (108, 128, 148) for y in (34, 64, 94)]; k.done(.04)

# ---- 7 hard hat
k = Canvas('hard', 'ffb600', 'ec8a00')
for _ in range(26): k.soft(k.r.uniform(0, 512), k.r.uniform(0, 384), k.r.uniform(20, 60), 'ffdc48' if k.r.random() < .6 else 'd98a08', .3)
k.scuffs(260, .45, length=(6, 34))
for _ in range(22): x, y = k.r.uniform(10, 500), k.r.uniform(150, 370); k.poly([(x + k.r.uniform(3, 10) * cos(t), y + k.r.uniform(2, 7) * sin(t)) for t in np.linspace(0, tau, 9)[:-1]], '8d6a1c' if k.r.random() < .5 else 'c98a10')
k.done(.05)
k = Canvas('hard_in', 'b57808', '8a5806'); [k.rect(x, 0, x + 26, 256, '1b2f42') for x in range(40, 512, 128)]; [k.line([(x + 4, 0), (x + 4, 256)], '6d8492', 2) for x in range(40, 512, 128)]; k.done(.05)
k = Canvas('failed', 'fffaf0'); k.rect(4, 4, 508, 316, 'c41420', 34); k.rect(20, 20, 492, 300, 'fffaf0', 24); k.rect(20, 20, 492, 84, 'c41420', 24); k.rect(20, 56, 492, 84, 'c41420')
k.text(256, 53, 'SAFETY INSPECTION', 420, 35, 'fffaf0'); k.text(256, 174, 'FAILED', 436, 138, 'd3142c'); k.text(256, 274, 'REASON: ALL OF IT', 330, 28, '1b2f42'); k.done(.03)
k = Canvas('tape', '9fb1b8', '7d9099'); [k.line([(0, y), (256, y)], 'b9c8ce', 1.2) for y in range(4, 128, 7)]; k.done(.05)

# ---- 8 shower cap. Two ducks per tile
def duck(k, x, y, s, f=1, w=1.):
    P = lambda a, b: (x + f * a * s * w, y + b * s); E = lambda a, b, r, c, q=None: k.oval(*P(a, b), r * s * w, c, (q or r) * s)
    for g, c in ((1.6, '2a5a78'), (0, 'ffd02e')):
        E(2, 9, 25 + g, c, 16 + g); E(-13, -13, 14 + g, c); k.poly([P(18, -2 - g), P(33 + g, -11 - g), P(28 + g, 11)], c); k.poly([P(-24, -15 - g), P(-39 - g, -11), P(-24, -7 + g)], 'ff8a1f' if not g else c)
    E(8, 7, 13, 'f3a80c', 8); E(8, 5, 12, 'ffdf62', 7); E(-17, -17, 3.4, '1b2f42'); E(-18, -18, 1.1, 'ffffff')
k = Canvas('cap', '6fd4ea', '2fa8d0')
for x in range(0, 513, 32): k.line([(x, 512), (x, 90)], 'a8eaf4' if x % 64 else '3faccc', 3)
for x, y, r in ((40, 110, 9), (120, 70, 12), (210, 120, 8), (300, 60, 11), (390, 110, 9), (470, 70, 12), (30, 30, 7), (160, 26, 8), (260, 22, 6), (350, 24, 8), (450, 22, 7), (256, 300, 13), (500, 300, 12), (20, 215, 9), (250, 205, 8), (130, 480, 12), (386, 480, 12)): k.oval(x, y, r, 'e8fbff'); k.oval(x, y, r * .68, '8fe0ee')
duck(k, 130, 205, 1.7, 1, 1.45); duck(k, 386, 205, 1.7, 1, 1.45); duck(k, 130, 385, 2.35, -1); duck(k, 386, 385, 2.35, -1); k.done(.03)
k = Canvas('ruffle', 'ff8ab8', 'f0569a'); k.rect(0, 146, 512, 160, 'fff1f6'); k.rect(0, 0, 512, 12, 'c93576'); [k.line([(x, 10), (x + 6, 146)], 'ffb4d2' if (x // 16) % 2 else 'cf3d7e', 4) for x in range(0, 512, 16)]; k.done(.03)
k = Canvas('cap_in', '3a9cbc', '2f84a4'); k.done(.05)

# ---- 9 King Kelvin's crown
k = Canvas('gold', 'f6a816', 'd98208'); [k.soft(k.r.uniform(0, 256), k.r.uniform(0, 320), k.r.uniform(12, 40), 'ffc848' if k.r.random() < .5 else 'cc7a08', .25) for _ in range(26)]; k.done(.05, .15)
k = Canvas('gold_band', 'f4a516', 'd98208'); k.rect(0, 0, 512, 20, 'ffc845'); k.rect(0, 26, 512, 32, 'c06c06'); k.rect(0, 98, 512, 104, 'c06c06'); k.scuffs(60, .3); k.done(.05)
k = Canvas('velvet', '9c1028', '78091e'); k.done(.10)
k = Canvas('net', '1b2f42'); k.done(.03)

os.makedirs(HERE + '/maps', exist_ok=True)
atlas.save(HERE + '/maps/Tank_Hats.png')
