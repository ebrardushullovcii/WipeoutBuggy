"""Paints the picture for each map (maps/MelonDad_Coast, _Desert, _Dam.png) and one roughness/metal picture for all of them. Needs Pillow and NumPy: python paint.py
The skin starts from the crowd's own picture. The lettering is the game's own font."""
import os, random, sys
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from regions import SW, R
Z = 2; CROWD = '../../surfers/crowd/source/maps/surfer-crowd-color.png'; FONT = '../../screens/fonts/BowlbyOne-Regular.ttf'
LOOK = {
    'Coast': dict(skin=(1.0, .93, .90), shirt='e8432f', leaf='1f8f86', flower='fff0cf', heart='ffc93c', tank='f4f1e6', print='1d3350', shorts='c9a86a', shorts2='b08d50', hat='efe0b8', hat2='d9c492', A=('2f8a34', '0d4a22', '7ac04e'), B=('8fcf5a', '1e6a2c', 'b8e07c'), flesh='f2434a', flesh2='ff7a74', rind='eef6d0', seed='1c0e0a', juice='f2434a', juice2='ff8c84', lens=('ff9a3c', '2a6fb0', 'bfe8ff')),
    'Desert': dict(skin=(1.0, .86, .78), shirt='18a39a', leaf='fff4d8', flower='ff7fa8', heart='1c3a58', tank='f4f1e6', print='1d3350', shorts='4a6f9c', shorts2='34557e', hat='f0d088', hat2='c89a4a', A=('f4e07a', 'd8b23c', 'fff4b4'), B=('fbf0b0', 'e4c65a', 'fffbe0'), flesh='f4f0c0', flesh2='fffbe4', rind='f4e07a', seed='c89a4a', juice='f0ec9c', juice2='fffde0', lens=('ffd06a', '3a8a9c', 'e8fff4')),
    'Dam': dict(skin=(1.0, .92, .88), shirt='24506a', leaf='e4b13a', flower='f4ead0', heart='b03a34', tank='efe6d0', print='4a2a1c', shorts='6a5236', shorts2='523d26', hat='dfe8d2', hat2='b4c8a4', A=('a9c9a4', '6f9c7c', 'cfe4c4'), B=('f1efe0', 'cfcfb4', 'ffffff'), flesh='f0c050', flesh2='ffe08a', rind='d4e4c4', seed='fff4d0', juice='f0bc48', juice2='ffe490', lens=('ffb45a', '3a5a8a', 'd0e4f4')),
}
CHANGE = {'Desert': {'band': ('0f7f86', '2fb8b4'), 'sockband': ('0f7f86', '2fb8b4'), 'rind': ('e8cc58', 'fff0a0'), 'seed': ('b0823a', 'd8aa5a'), 'juice': ('e4dc80', 'fffbd0'), 'stem': ('8a7a30', 'c8b860'), 'hair': ('3a2418', '7a5236'), 'brow': ('2e1a10', '5a3826')},
          'Dam': {'band': ('7a2c28', 'a8443a'), 'sockband': ('8a3a2a', 'c0603c'), 'rind': ('b4ceac', 'dcead0'), 'seed': ('e8d8a0', 'fff4d0'), 'juice': ('e0a430', 'ffd870'), 'stem': ('5a4a20', '9a8444'), 'sandal': ('3a2a20', '6a4c38')}}
ROUGH = {'face': .52, 'shirt': .72, 'melonA': .24, 'melonB': .26, 'sign': .85, 'wicker': .78, 'shorts': .75, 'hat': .82, 'splash': .12, 'flesh': .22, 'eye': .22, 'arm': .52, 'skin': .49, 'lens': .08, 'back': .72, 'patch': .7, 'cut': .4, 'belly': .72, 'extra': .8}
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c)
def mix(a, b, t): return tuple(round(x * (1 - t) + y * t) for x, y in zip(hx(a), hx(b)))
def canvas(n, a, b=None):
    global im, d, W, H
    random.seed(n); W, H = R[n][2] * Z, R[n][3] * Z; im = Image.new('RGB', (W, H), hx(a)); d = ImageDraw.Draw(im)
    if b:
        for y in range(H): d.line((0, y, W, y), mix(a, b, 1 - y / H))
def field(w, h, k, sx=1):
    a = rnd.normal(0, 1, (max(2, h // k), max(2, w // (k * sx)))).astype('f'); return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))
def stamp(n, rough=None, metal=0, noise=3.0):
    x, y, w, h = R[n]; a = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS)).astype('f'); f = field(w, h, 2) * .45 + field(w, h, 14) * .7 + field(w, h, 46) * .8
    atlas.paste(Image.fromarray(np.uint8((a * (1 + .0075 * noise * f[:, :, None])).clip(0, 255))), (x, y)); rough = ROUGH[n] if rough is None else rough
    r = (rough + .022 * field(w, h, 9) + .03 * field(w, h, 40)).clip(.04, 1); o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8(r * 255); o[..., 2] = round(metal * 255); orm.paste(Image.fromarray(o), (x, y))
def ell(x, y, a, b, c): d.ellipse(((x - a) * Z, (y - b) * Z, (x + a) * Z, (y + b) * Z), hx(c))
def rect(x, y, u, v, c): d.rectangle((x * Z, y * Z, u * Z, v * Z), hx(c))
def poly(p, c): d.polygon([(x * Z, y * Z) for x, y in p], hx(c))
def line(p, c, w):
    d.line([(x * Z, y * Z) for x, y in p], hx(c), max(1, int(w * Z)), joint='curve')
    for x, y in (p[0], p[-1]): ell(x, y, w / 2, w / 2, c)
def txt(x, y, s, t, c, turn=0, wide=None):
    """Centred lettering. wide squeezes or stretches it to that many pixels."""
    f = ImageFont.truetype(FONT, int(s * Z)); q = d.textbbox((0, 0), t, font=f); m = Image.new('L', (q[2] - q[0] + 8, q[3] - q[1] + 8)); ImageDraw.Draw(m).text((4 - q[0], 4 - q[1]), t, 255, font=f)
    if wide: m = m.resize((int(wide * Z), m.height), Image.Resampling.LANCZOS)
    m = m.rotate(turn, Image.Resampling.BICUBIC, True); im.paste(Image.new('RGB', m.size, hx(c)), (int(x * Z - m.width / 2), int(y * Z - m.height / 2)), m)
def soft(x, y, a, b, c, k):
    """A soft patch of colour, like a blush."""
    global im, d
    m = Image.new('L', (W // 4, H // 4)); ImageDraw.Draw(m).ellipse(((x - a) * Z / 4, (y - b) * Z / 4, (x + a) * Z / 4, (y + b) * Z / 4), int(255 * k)); m = m.filter(ImageFilter.GaussianBlur(min(a, b) * Z / 4 * .45)).resize((W, H), Image.Resampling.BICUBIC); im.paste(Image.new('RGB', im.size, hx(c)), (0, 0), m); d = ImageDraw.Draw(im)
def wave(n, seed):
    """A wobbly closed line for the edge of a stripe, the same at both ends so that it closes around the melon."""
    q = np.random.default_rng(seed); t = np.linspace(0, tau, n); return sum(q.uniform(-1, 1) / k * np.sin(k * t + q.uniform(0, tau)) for k in (2, 3, 5, 8, 13, 21))


def melon(n, colours, stripes, kind):
    base, dark, light = colours; canvas(n, base); a = np.asarray(im).astype('f').copy(); v = (np.arange(H) / H)[:, None]; u = (np.arange(W) / W)[None, :]
    if kind == 'Dam':       # a pumpkin: soft ribs, no stripes
        s = .5 + .5 * np.cos(u * tau * stripes); f = field(W, H, 30) * .10 + field(W, H, 8) * .05; k = (s ** .7 + f).clip(0, 1)[..., None]; a = np.array(hx(dark)) * (1 - k) + np.array(hx(base)) * k; g = (s ** 6)[..., None] * .55; a = a * (1 - g) + np.array(hx(light)) * g
        spots = (field(W, H, 7) > 2.1)[..., None]; a = np.where(spots, a * .93, a)
    else:
        k = 1. if kind == 'Coast' else .8; a = a * (1 - .35 * (np.sin(u * tau * stripes * 2 + field(W, H, 24)) > .55)[..., None] * (np.array([1, 1, 1]) - np.array(hx(light)) / 255)); f = field(W, H, 10) * .5 + field(W, H, 26) * .7
        a += (np.array(hx(light)) - np.array(hx(base))) * (.28 * f.clip(0, 1.5))[..., None]
        for i in range(stripes):
            c = (i + .5) / stripes; width = (.21 if kind == 'Coast' else .15) / stripes; w1 = wave(H, i * 7 + 1); w2 = wave(H, i * 7 + 2); mid = c + .035 / stripes * wave(H, i * 7 + 3); jag = lambda s: .10 / stripes * np.abs(((np.arange(H) / H * 9 + s) % 1) * 2 - 1); L = (mid - width - .05 / stripes * w1 - jag(.2 * i))[:, None]; Q = (mid + width + .05 / stripes * w2 + jag(.3 * i + .4))[:, None]
            m = ((u > L) & (u < Q))[..., None]; a = np.where(m, np.array(hx(dark)) * k + np.array(hx(base)) * (1 - k), a); m = (np.abs(u - mid[:, None]) < .018 / stripes * (1 + w1[:, None]))[..., None]; a = np.where(m, a * .8 + np.array(hx(light)) * .12, a)
    pole = np.exp(-((1 - v) / .05) ** 2)[..., None] * .6; a = a * (1 - pole) + np.array(hx(light)) * pole; globals()['im'] = Image.fromarray(np.uint8(a.clip(0, 255))); stamp(n, noise=2)


def hibiscus(x, y, r, c, heart, turn=0):
    for i in range(5): a = turn + tau * i / 5; ell(x + r * .55 * cos(a), y + r * .55 * sin(a), r * .47, r * .47, c)
    for i in range(5): a = turn + tau * i / 5; line([(x + r * .2 * cos(a), y + r * .2 * sin(a)), (x + r * .72 * cos(a), y + r * .72 * sin(a))], mix(c, heart, .45), r * .06)
    ell(x, y, r * .24, r * .24, heart); a = turn + .6; line([(x, y), (x + r * .62 * cos(a), y + r * .62 * sin(a))], heart, r * .10); [ell(x + r * q * cos(a) + r * s * .09, y + r * q * sin(a), r * .07, r * .07, mix(heart, 'ffffff', .5)) for q, s in ((.6, 1), (.68, -1), (.5, -1))]
def leaf(x, y, r, c, a):
    p = []
    for i in range(13): t = i / 12; w = r * .30 * sin(pi * t) ** .8; p.append((t, w))
    q = [(x + cos(a) * r * t - sin(a) * w, y + sin(a) * r * t + cos(a) * w) for t, w in p] + [(x + cos(a) * r * t + sin(a) * w, y + sin(a) * r * t - cos(a) * w) for t, w in p[::-1]]; poly(q, c); line([(x, y), (x + cos(a) * r * .9, y + sin(a) * r * .9)], mix(c, 'ffffff', .25), r * .04)


BIG = Image.open(CROWD).convert('RGB')
for MAP, C in LOOK.items():
    rnd = np.random.default_rng(5); atlas = Image.new('RGB', (2048, 2048), '#6a4a34'); orm = Image.new('RGB', (2048, 2048), (255, 140, 0))
    for n, (a, b, r, m) in SW.items():
        a, b = CHANGE.get(MAP, {}).get(n, (a, b)); canvas(n, a, b)
        if n in ('rope', 'cane', 'card'): [line([(x, 0), (x + random.uniform(-6, 6), 128)], mix(a, b, random.random()), random.uniform(1, 3)) for x in np.linspace(0, 128, 34)]
        if n in ('hair', 'brow'): [d.line([(x * Z, y * Z), ((x + random.uniform(-2, 2)) * Z, (y + 26) * Z)], mix(mix(a, b, 1 - y / 128), 'ffffff' if i % 2 else '000000', .06), 3) for i in range(150) for x, y in [(random.uniform(0, 128), random.uniform(-10, 120))]]
        if n == 'sock': [rect(x, 0, x + 3, 128, mix(a, b, .1)) for x in range(4, 128, 12)]
        stamp(n, r, m, 1.5 if n in ('juice', 'drop', 'white', 'nose') else 4)
    SK = C['skin']; tint = lambda i: Image.fromarray(np.uint8((np.asarray(i).astype('f') * np.array(SK)).clip(0, 255)))
    # ---- the face: Finn's skin and cheeks, without his mouth. A wide grin with a gold tooth under the mustache, and two days without shaving
    face = BIG.crop((2048, 1024, 3072, 1536)); a = np.asarray(face).astype('f').copy(); y0, y1 = 346, 462
    for y in range(y0, y1): t = (y - y0) / (y1 - y0); a[y, 400:624] = a[y0 - 1, 400:624] * (1 - t) + a[y1, 400:624] * t
    im = tint(Image.fromarray(np.uint8(a))).resize((2048, 1024), Image.Resampling.LANCZOS); W, H = im.size; d = ImageDraw.Draw(im); random.seed(3)
    soft(512, 470, 250, 74, '8a6456', .42); soft(512, 330, 120, 40, 'f08a70', .35); [soft(x, 330, 62, 40, 'f4604a', .55) for x in (372, 652)]
    for i in range(420): t = random.uniform(-1, 1); x = 512 + t * 245; y = 500 - 78 * (1 - abs(t)) * random.random() - 40 * abs(t) + random.uniform(-26, 12); ell(x, y, 1.0, 1.5, mix('5a3a30', hx('c89a86'), random.random() * .6))
    P = [(512 + 84 * t, 402 - 13 * t * t + 5) for t in np.linspace(-1, 1, 25)]; Q = [(512 + 84 * t, 402 - 13 * t * t + 5 + 50 * (1 - t * t) ** .62) for t in np.linspace(1, -1, 25)]; soft(512, 440, 96, 40, 'b05a48', .35); poly([(x + (x - 512) * .05, y + (3 if i >= 25 else -3)) for i, (x, y) in enumerate(P + Q)], '6a2420'); poly(P + Q, '3a0e16')
    T = [(512 + 78 * t, 402 - 13 * t * t + 5 + 34 * (1 - t * t) ** .62) for t in np.linspace(1, -1, 25)]; poly(P + T, 'fffdf2'); [line([(512 + x, 400 - 13 * (x / 84) ** 2), (512 + x * .97, 402 - 13 * (x / 84) ** 2 + 5 + 33 * (1 - (x / 80) ** 2) ** .62)], 'cfc4b4', 1.6) for x in (-60, -36, -12, 12, 36, 60)]; poly([(526, 403), (546, 402), (545, 438), (527, 440)], 'f4b92e'); ell(531, 412, 2.4, 4, 'fff2b0'); poly([(486, 455), (538, 455), (524, 446), (500, 446)], 'e0606a'); stamp('face')
    for n, box in (('arm', (0, 768, 256, 1024)), ('skin', (256, 768, 512, 1024)), ('eye', (768, 768, 1024, 1024))):
        q = BIG.crop(tuple(v + (2048, 1024)[i % 2] for i, v in enumerate(box))) if n != 'eye' else BIG.crop((3072 - 256, 3072 + 768, 3072, 4096)); im = tint(q) if n != 'eye' else q; stamp(n, noise=1)
    # ---- shirt, wide open. The front edge is on the left, the middle of the back on the right
    canvas('shirt', C['shirt'], mix(C['shirt'], 'ffffff', .10)); pts = []
    while len(pts) < 24:
        x, y = random.uniform(20, 1004), random.uniform(16, 500)
        if all(hypot(x - a, y - b) > 104 for a, b in pts): pts.append((x, y))
        elif random.random() < .002: break
    for i, (x, y) in enumerate(pts): t = random.uniform(0, tau); [leaf(x + 26 * cos(t + q), y + 26 * sin(t + q), 58, C['leaf'], t + q) for q in (0, 1.9, 3.6)]
    for i, (x, y) in enumerate(pts): hibiscus(x, y, 48, C['flower'], C['heart'], random.uniform(0, tau))
    for i in range(60): x, y = random.uniform(0, 1024), random.uniform(0, 512); all(hypot(x - a, y - b) > 62 for a, b in pts) and ell(x, y, 5, 5, C['heart'])
    rect(0, 0, 12, 512, mix(C['shirt'], '000000', .16)); line([(16, 0), (16, 512)], mix(C['shirt'], 'ffffff', .3), 1.5); rect(0, 497, 1024, 512, mix(C['shirt'], '000000', .16)); [ell(6, y, 5, 5, 'fff6dc') for y in range(70, 500, 95)]; stamp('shirt')
    # ---- the vest, stretched over a lot of good dinners. u runs around him, the front is the middle
    S = tint(BIG.crop((2048 + 256, 1024 + 768, 2048 + 512, 2048))).resize((2048, 1024), Image.Resampling.LANCZOS); im = S; W, H = im.size; d = ImageDraw.Draw(im); random.seed(5)
    soft(512, 60, 150, 80, 'f0705a', .5); N_ = lambda x: 92 - 78 * min(1, abs(x - 512) / 125) ** 2.6; top = [(x, 128 - 100 * min(1, abs(x - 512) / 150) ** 2.2) for x in range(0, 1025, 8)]; low = [(x, 424 + 26 * cos((x - 512) / 1024 * tau * 1.0)) for x in range(1024, -1, -8)]
    for i in range(46): x = 512 + random.gauss(0, 52); y = random.uniform(40, 118); t = random.uniform(-.9, .9); line([(x, y), (x + 9 * sin(t), y + 9 * cos(t)), (x + 13 * sin(t + .8), y + 15)], '5a3420', 1.6)
    poly(top + low, C['tank']); [line([(x, 40), (x + (x - 512) * .02, 470)], mix(C['tank'], 'a8a08c', .28), 1.3) for x in range(6, 1024, 14)]
    im2 = im.copy(); mask = Image.new('L', im.size); ImageDraw.Draw(mask).polygon([(x * Z, y * Z) for x, y in top + low], 255); im = Image.composite(im2, tint(BIG.crop((2048 + 256, 1024 + 768, 2048 + 512, 2048))).resize(im.size, Image.Resampling.LANCZOS), mask); d = ImageDraw.Draw(im); soft(512, 60, 150, 60, 'f0705a', .0)
    line(top, mix(C['tank'], C['print'], .55), 7); line(low, mix(C['tank'], C['print'], .55), 7); random.seed(5)
    for i in range(40): x = 512 + random.gauss(0, 48); y = random.uniform(34, 104) ; t = random.uniform(-.9, .9); y < N_(x) + 10 and line([(x, y), (x + 8 * sin(t), y + 8 * cos(t)), (x + 11 * sin(t + .8), y + 13)], '5a3420', 1.6)
    txt(512, 186, 50, "WORLD'S", C['print'], wide=176); txt(512, 250, 70, 'OKAYEST', C['shirt'] if MAP != 'Dam' else C['heart'], wide=232); txt(512, 326, 72, 'DAD', C['print'], wide=140)
    for x in (-1, 1): ell(512 + x * 92, 326, 8, 11, C['heart'])
    [soft(x, y, 22, 12, c_, .5) for x, y, c_ in ((640, 392, 'e8a08c'), (420, 160, 'e0c890'))]; ell(512, 474, 8, 11, '9a5040'); ell(512, 476, 5, 8, '5a2a20'); [line([(512 + q, 488 + abs(q)), (512 + q * 1.4, 498)], '5a3420', 1.4) for q in (-10, -4, 3, 9)]; stamp('belly')
    # ---- shorts with too many pockets
    canvas('shorts', C['shorts2'], C['shorts']); [d.line((0, y, W, y + 6), mix(C['shorts'], C['shorts2'], random.uniform(-.2, .8)), 1) for y in range(0, H, 5)]
    for x in (64, 192, 320, 448): rect(x - 34, 92, x + 34, 178, mix(C['shorts2'], '000000', .10)); rect(x - 32, 94, x + 32, 176, mix(C['shorts'], 'ffffff', .06)); rect(x - 36, 86, x + 36, 116, mix(C['shorts'], 'ffffff', .14)); line([(x - 36, 117), (x + 36, 117)], mix(C['shorts2'], '000000', .25), 2.5); ell(x, 108, 5, 5, '5a3018')
    rect(0, 232, 512, 256, mix(C['shorts2'], '000000', .08)); line([(0, 230), (512, 230)], mix(C['shorts'], 'ffffff', .35), 1.6); stamp('shorts')
    canvas('hat', C['hat2'], C['hat'])
    if MAP == 'Desert':
        for y in range(0, 256, 9): [line([(x, y), (x + 9, y + 4)], mix(C['hat2'], C['hat'], random.random()), 3.4) for x in range(-4 - (y % 2) * 6, 516, 12)]
    elif MAP == 'Coast': [d.line((0, y * Z, W, y * Z), mix(C['hat'], C['hat2'], .8), 3) for y in range(12, 256, 17)]; [line([(x, 0), (x, 256)], mix(C['hat'], C['hat2'], .7), 1.6) for x in range(32, 512, 64)]
    else:
        a = np.asarray(im).astype('f'); s = (.5 + .5 * np.cos(np.arange(W) / W * tau * 10))[None, :, None] ** .6; im = Image.fromarray(np.uint8((a * (.80 + .22 * s)).clip(0, 255))); d = ImageDraw.Draw(im)
    stamp('hat')
    melon('melonA', C['A'], 7 if MAP != 'Dam' else 10, MAP); melon('melonB', C['B'], 9 if MAP != 'Dam' else 10, MAP)
    # ---- the sign on the back of the basket
    canvas('sign', 'c8965a', 'e2b67c'); [line([(0, y), (512, y + random.uniform(-3, 3))], mix('c8965a', 'e2b67c', random.random()), 2) for y in range(4, 256, 9)]; what = 'PUMPKINS' if MAP == 'Dam' else 'MELONS'
    txt(256, 62, 78, 'FREE', '1c2a3c', 2, 210); txt(256, 136, 78, what, 'c42a24' if MAP == 'Coast' else '14706c' if MAP == 'Desert' else '8a3228', 1, 420); txt(256, 206, 42, 'DELIVERY INCLUDED', '1c2a3c', -1, 440); stamp('sign')
    # ---- wicker: canes over and under
    canvas('wicker', '5a3216'); rows, stakes = 11, 14; y, x = np.mgrid[0:H, 0:W].astype('f'); row = np.floor(y / H * rows); yy = (y / H * rows - row) * 2 - 1; w = np.cos(pi * (x / W * stakes) + pi * row); th = .80 + .22 * w; k = np.sqrt((1 - (yy / th) ** 2).clip(0, 1))
    tone = np.random.default_rng(3).uniform(.35, 1, (rows, stakes + 1))[row.astype(int), (np.floor(x / W * stakes + .5 + .0 * row)).astype(int)]; grain = .94 + .06 * np.sin(yy * 9 + x * .01); s = (k * (.50 + .50 * (w * .5 + .5) ** .7) * (.82 + .18 * tone) * grain * (1 - .18 * yy))[..., None]
    a = np.array(hx('3c1f0c')) * (1 - s) + np.array(hx('f0bd74')) * s; st = np.sqrt((1 - ((((x / W * stakes) % 1) - .5) * 2 / .42) ** 2).clip(0, 1)); q = ((w < -.25) & (k < .55))[..., None] * 0; im = Image.fromarray(np.uint8(a.clip(0, 255)))
    stamp('wicker')
    # ---- what is inside a melon: from the rind on the left to the heart on the right
    canvas('flesh', C['flesh']); [d.line((x * Z, 0, x * Z, H), mix(C['rind'], C['flesh2'], min(1, x / 34)) if x < 34 else mix(C['flesh2'], C['flesh'], min(1, (x - 34) / 90)), Z) for x in range(256)]
    for i in range(26): x, y = random.uniform(70, 210), 10 + i * 9.6; q = random.uniform(-.4, .4); d.ellipse(((x - 8) * Z, (y - 4.4) * Z, (x + 8) * Z, (y + 4.4) * Z), hx(C['seed'])); ell(x - 3, y - 1.4, 2.2, 1.2, mix(C['seed'], 'ffffff', .6))
    stamp('flesh')
    canvas('cut', C['rind']); [ell(128, 128, 118 - i, 118 - i, mix(C['flesh2'], C['flesh'], min(1, i / 30))) for i in range(0, 118, 2)]
    for i in range(16): t = tau * i / 16; r = 66 + 16 * (i % 2); ell(128 + r * cos(t), 128 + r * sin(t), 5.5, 5.5, C['seed'])
    stamp('cut')
    # ---- the puddle: juice, foam at the edge, seeds
    canvas('splash', C['juice']); [ell(256, 256, 250 - i, 250 - i, mix(mix(C['juice'], '000000', .10), C['juice2'], .15 + .55 * (i / 250) ** 1.4)) for i in range(0, 250, 3)]
    for i in range(70): t, r = random.uniform(0, tau), 236 * sqrt(random.random()); q = random.uniform(5, 20); ell(256 + r * cos(t), 256 + r * sin(t), q, q * .8, mix(C['juice'], C['juice2'], random.uniform(.3, 1)))
    for i in range(46): t, r = random.uniform(0, tau), 215 * sqrt(random.random()); x, y = 256 + r * cos(t), 256 + r * sin(t); d.ellipse(((x - 7) * Z, (y - 4.5) * Z, (x + 7) * Z, (y + 4.5) * Z), hx(C['seed'])); ell(x - 2, y - 1.5, 2, 1, mix(C['seed'], 'ffffff', .6))
    stamp('splash')
    # ---- mirrored sunglasses with a sunset in them
    a_, b_, c_ = C['lens']; canvas('lens', a_); [d.line((0, y, W, y), mix(c_, b_, y / (H * .5)) if y < H * .5 else mix(a_, 'fff0b0', (y / H - .5) * 1.4), 1) for y in range(H)]; ell(170, 120, 24, 24, 'fffbe0'); rect(0, 128, 256, 140, mix(b_, '000000', .3)); poly([(20, 0), (74, 0), (10, 150), (-40, 150)], mix(c_, 'ffffff', .7)); stamp('lens', metal=.35, noise=1)
    # ---- a second cloth: the inside of the shirt, and a wool vest or a beach towel on the other maps
    canvas('back', mix(C['shirt'], 'ffffff', .22), mix(C['shirt'], 'ffffff', .34)); [ell(random.uniform(0, 256), random.uniform(0, 256), 16, 16, mix(C['shirt'], C['flower'], .42)) for _ in range(16)]; stamp('back')
    canvas('patch', C['tank']); hibiscus(128, 128, 110, C['heart'], C['shirt']); stamp('patch')
    if MAP == 'Desert':     # towel stripes for the poncho, front edge at the bottom
        canvas('extra', 'fff4d8'); y = 0
        for c_, w in (('14857f', 74), ('fff4d8', 20), ('ff86ac', 40), ('fff4d8', 20), ('1f4f7c', 54), ('fff4d8', 20), ('2fb8b4', 84), ('fff4d8', 20), ('ff86ac', 40), ('fff4d8', 20), ('14857f', 120)): rect(0, y, 512, y + w, c_); y += w
        for k in range(0, 512, 32): poly([(k, 200), (k + 16, 184), (k + 32, 200), (k + 16, 216)], 'fff4d8')
        for k in range(0, 512, 32): poly([(k, 296), (k + 16, 270), (k + 32, 296), (k + 16, 322)], 'fff4d8')
        for i in range(2600): x, y = random.uniform(0, 512), random.uniform(0, 512); d.line((x * Z, y * Z, x * Z + 2, y * Z + 7), mix(im.getpixel((min(W - 1, int(x * Z)), min(H - 1, int(y * Z)))), 'ffffff', .22), 2)
    else:                   # argyle and knitting
        canvas('extra', C['shirt'])
        for j in range(-1, 5):
            for i in range(-1, 5): x, y = i * 128 + 64 * (j % 2), j * 112; c_ = (C['leaf'], C['heart'])[(i + j) % 2]; poly([(x, y - 104), (x + 60, y), (x, y + 104), (x - 60, y)], c_)
        for j in range(-6, 7):
            for s in (-1, 1): p = [(256 + s * (t - 256) * .575, t + j * 112) for t in range(-300, 900, 10)]; [ell(x, y, 2, 2, 'f4ead0') for x, y in p if 0 <= y <= 512]
        a = np.asarray(im).astype('f'); y, x = np.mgrid[0:H, 0:W] / Z; k = np.abs((x % 10) / 10 - .5); s = ((y + k * 10) % 9) / 9; im = Image.fromarray(np.uint8((a * (.80 + .26 * np.sin(s * pi) * (.6 + .8 * (.5 - k)))[..., None]).clip(0, 255)))
    stamp('extra'); atlas.save('maps/MelonDad_%s.png' % MAP)
    if MAP == 'Coast': orm.save('maps/MelonDad_ORM.png')
    print('painted', MAP)
