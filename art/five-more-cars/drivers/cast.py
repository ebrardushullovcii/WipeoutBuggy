"""Who the five drivers are: their paint, and what sits on top of the skeleton they share. people.py builds them."""
import os
import numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector as V, Matrix as M
from people import X, Y, Z, I, R, mix, pw
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
PROFILE = [(-177, 10, 11, -75), (-171, 54, 56, -70), (-160, 85, 81, -69), (-147, 106, 102, -58), (-129, 124, 123, -43), (-109, 143, 136, -33), (-86, 159, 154, -21), (-61, 175, 164, -13), (-40, 177, 169, -6), (-15, 178, 166, -5), (13, 175, 165, -4), (48, 186, 166, 0), (91, 182, 156, 1), (126, 170, 135, 3), (157, 139, 103, 1), (179, 77, 62, 0), (185, 11, 10, 0)]
rgb = lambda s: np.array(list(bytes.fromhex(s)), dtype=float)
# colour, roughness, metal. Everybody has the first row, the rest is their own
COMMON = dict(white='fffaf3 28', brow='4a271c 50', gold='ffb22b 26 55', steel='c9d6e2 24 65', ink='191d33 44', black='24122b 41', red='d61433 40', ice='dff6ff 12', ivory='fff3d6 34', leather='7d3f22 34', yellow='ffcf2e 44', pearl='fbf0e6 18')
LOOKS = {
    'brrnard': dict(skin='8fcbe8 50', blush='6aa9d8 48', fur='f4faff 86', fur2='cfe3f4 86', suit='ff7a2e 62', cuff='fff3d6 80', pants='2c5f9e 60', sock='d61433 70', stripe='fff3d6 70', shoe='7d3f22 40', sole='3a2119 55', lace='fff3d6 60', belt='5b2c1b 34', buckle='ffb22b 26 55', glove='d61433 80', gblush='b00f2a 80', knit='12a596 85', knit2='fff3d6 85', lash='5d93c0 60', nose='e8637c 40'),
    'scaredy-crow': dict(skin='dcae6b 90', blush='c48f4c 90', suit='3f6fb8 75', cuff='e9c14e 88', pants='7a5230 80', sock='e9c14e 88', stripe='b98a2c 88', shoe='4d3322 60', sole='2b1a12 60', lace='e9c14e 70', belt='c49a52 85', buckle='e9c14e 80', glove='dcae6b 90', gblush='b98548 90', straw='f0cc58 88', straw2='c9992e 88', hat='d9a93e 86', band='c22a35 70', crow='262338 42', beak='ffa51f 40', lash='a9793b 80', nose='ff7a26 55', patch='4f9a4a 85', thread='5b2c1b 70'),
    'bella-forte': dict(skin='f7b48a 45', blush='f0806a 45', suit='7a2f9e 78', cuff='ffd15c 40', pants='5a2178 78', sock='fff3d6 60', stripe='ff6aa8 60', shoe='c21237 30', sole='3a2119 55', lace='ffd15c 40', belt='f2b233 28 60', buckle='fff3d6 30', glove='fff3d6 60', gblush='f3d9b4 60', hair='ffc94a 55', hair2='e39a1f 55', helmet='f2b233 24 75', rim='d4dbe4 24 75', horn='fff0cf 38', horn2='b98552 45', shade='35a7d8 40', lash='3a1d2e 45', nose='f49a74 45', bow='e0193d 45', lip='d0163a 28'),
    'captain-jetlag': dict(skin='e9a878 48', blush='dd7f5f 48', suit='1c2c5e 52', cuff='ffc93a 35 45', pants='16224a 55', sock='11b5a9 62', stripe='fff2ce 60', shoe='1a1720 22', sole='3a3a44 55', lace='1a1720 40', belt='1a1720 34', buckle='ffc93a 26 55', glove='e9a878 48', gblush='d98f66 48', cap='fdfcf8 50', capband='1c2c5e 45', visor='14131c 14', hair='7b6a5e 60', hair2='97877a 60', pillow='16b3a6 82', pillow2='0c8f86 82', mask='ff5fa2 60', lash='4a271c 50', nose='f0906a 46', shirt='ffffff 50', tie='c21237 45'),
    'auntie-gravity': dict(skin='86d45a 44', blush='5cb63c 44', suit='e6e9f2 30 35', cuff='ff5fb0 45', pants='c3c9da 32 35', sock='7b4fd8 60', stripe='ffd53a 60', shoe='ff5fb0 30', sole='4b2a86 55', lace='ffffff 60', belt='7b4fd8 40', buckle='ffd53a 26 55', glove='ff5fb0 45', gblush='d93f92 45', hair='b48cff 58', hair2='8d5fe6 58', frame='ff3d9a 20', orb='38f0d6 14', lash='2d5a1f 45', nose='6cc444 44', lip='a81f7c 26', shade='c79bff 40')}


def edge(f): return np.clip(f * 2 + .45, 0, 1)


def paint(slug, out):
    """Two 2048 pictures and where everything is on them."""
    A = Image.new('RGB', (2048, 2048), '#492133'); O = Image.new('RGB', A.size); uv = {}; rng = np.random.default_rng(65)

    def put(key, im, x, y, w, h, r=.48, me=0, noise=0):
        im = Image.new('RGB', (w, h), '#' + im) if type(im) == str else im; d = np.asarray(im.convert('RGB').resize((w - 16, h - 16), Image.LANCZOS), dtype=float)
        if noise: d = d + rng.normal(0, noise, (*d.shape[:2], 1))
        A.paste(Image.fromarray(np.pad(d.clip(0, 255).astype('uint8'), ((8, 8), (8, 8), (0, 0)), mode='edge')), (x, y)); O.paste((255, int(255 * r), int(me * 255)), (x, y, x + w, y + h)); uv[key] = [(x + 8) / 2048, 1 - (y + h - 8) / 2048, (w - 16) / 2048, (h - 16) / 2048]
    look = {**COMMON, **LOOKS[slug]}
    for i, (k, v) in enumerate(look.items()): c, r, *q = v.split(); put(k, c, (i % 16) * 128, 1536 + (i // 16) * 128, 128, 128, int(r) / 100, int(q[0]) / 100 if q else 0, 2)
    # ---- the face, unrolled around the head
    z, a = np.mgrid[185:-177:768j, -np.pi:np.pi:2048j]; x = np.sin(a) * np.interp(z, *np.array(PROFILE).T[:2]); u = abs(x); skin = rgb(look['skin'].split()[0]); front = np.clip((1.62 - abs(a)) / .5, 0, 1); front = front * front * (3 - 2 * front); P = [skin + ((np.cos(a) - 1) * 13 - 12 * (z / 190) ** 2)[:, :, None]]
    def layer(col, f): f = np.clip(f * front, 0, 1)[:, :, None]; P[0] = P[0] + (rgb(col) - P[0]) * f
    g = lambda cx, cz, w, h, s=x: np.exp(-((s - cx) / w) ** 2 - ((z - cz) / h) ** 2)
    light = ''.join('%02x' % int(min(255, c * 1.0 + 26)) for c in skin); layer(light, g(0, 70, 70, 70) * .5)
    FACES[slug](layer, g, x, z, u)
    put('face', Image.fromarray(P[0].clip(0, 255).astype('uint8')), 0, 0, 2048, 768, .9 if slug == 'scaredy-crow' else .5, noise=5 if slug == 'scaredy-crow' else 2.5)
    # ---- the iris
    y_, x_ = np.mgrid[-1:1:512j, -1:1:512j]; r = np.hypot(x_, y_); q = np.arctan2(y_, x_); c0 = dict(zip(LOOKS, ('2f6fb0', '6b4a20', '2f9a6a', '584930', 'c9308a')))[slug]; big = .50 if slug == 'scaredy-crow' else .62; im = rgb(c0) + y_[:, :, None] * [70, 70, 60] + ((np.sin(73 * q + r * 6) + np.cos(104 * q)) * 10)[:, :, None]
    for c, f in [('112638', edge((r - .879) * 18)), ('10131f', edge((big - r) * 25)), ('fffeef', edge((.17 - np.hypot(x_ + .32, y_ + .42)) * 60)), ('d7f6ff', edge((.084 - np.hypot(x_ - .39, y_ - .34)) * 80))]: im = im + (rgb(c) - im) * np.clip(f, 0, 1)[:, :, None]
    put('iris', Image.fromarray(im.clip(0, 255).astype('uint8')), 0, 768, 512, 512, .22)
    TILES.get(slug, lambda put: None)(put)
    os.makedirs(out, exist_ok=True); fs = [os.path.join(out, slug + k + '.png') for k in ('_paint', '_orm')]; A.save(fs[0]); O.save(fs[1]); return uv, fs


# ---------------------------------------------------------------- faces
def f_yeti(L, g, x, z, u):
    L('f3a7c0', g(118, -50, 30, 24, u) * .7); L('5b97c9', g(77, 14, 62, 50, u) * .45); L('d8f1ff', g(0, 120, 90, 40) * .6)
    # teeth that chatter: an open mouth with two rows that don't meet in the same place
    W = 66; t = x / W; q = np.clip(1 - t * t, 0, 1); lid = edge(W - abs(x)); T = -98 + 4 * t * t; B = T - 40 * q ** .45; inside = lid * edge(T - z) * edge(z - B); L('3f79b0', edge(W + 5 - abs(x)) * edge(T + 5 - z) * edge(z - B + 5) * .8); L('3b1230', inside)
    top = edge(z - (T - 15 + 5 * np.sign(np.sin(x * .33)))) * edge((abs(((x + 300) % 19) - 9.5) - 1.2) * -1 + 8); L('fffaf0', inside * top); L('fffaf0', inside * edge((B + 15 + 4 * np.sign(np.sin(x * .33 + 1.7))) - z) * edge(8 - abs(((x + 309) % 19) - 9.5)))


def f_crow(L, g, x, z, u):
    # sackcloth: a weave, a seam down the middle, a patch, and a mouth somebody sewed in a hurry
    L('b98548', .22 * (np.sin(x * .75) > .3)); L('eac98c', .20 * (np.sin(z * .75) > .3)); L('c98a4a', g(118, -52, 32, 26, u) * .8); L('a9773a', g(77, 14, 60, 50, u) * .4)
    L('8a5a2a', edge(1.6 - abs(x - 3 * np.sin(z * .06))) * (z > 88)); L('5b2c1b', edge(2 - abs(((z + 200) % 17) - 8.5)) * edge(9 - abs(x)) * (z > 92))
    m = -110 + 7 * np.sin(x * .085 + .6) + 13 * (x / 80) ** 2 * -1; L('5b2c1b', edge(3.6 - abs(z - m)) * edge(82 - abs(x))); s = ((x + 300) % 20) - 10; L('5b2c1b', edge(2.6 - abs(s - (z - m) * .15)) * edge(13 - abs(z - m)) * edge(80 - abs(x)))
    p = np.maximum(abs(x - 118), abs(z + 98)) if False else np.maximum(abs(x + 124) / 1.0, abs(z - 88) / .9); L('4f9a4a', edge(26 - p)); L('ffe9a8', edge(1.8 - abs(p - 21)) * (((x + z + 400) % 9) < 5))


def f_bella(L, g, x, z, u):
    L('f0586a', g(120, -54, 32, 25, u) * .8); L('ef8a62', g(77, 14, 60, 48, u) * .35); L('ffd9bd', g(0, 70, 60, 50) * .4)
    # the high C. Skin above the lips, red lips, and a tongue that holds the note
    d = np.hypot(x / 46, (z + 122) / 33); L('c4123a', edge((1.20 - d) * 26)); L('3d0b22', edge((1.0 - d) * 30)); L('fff8ea', edge((1.0 - d) * 30) * edge(z + 105)); L('ef5f74', edge((1.0 - d) * 30) * edge((.72 - np.hypot(x / 40, (z + 152) / 20)) * 20)); L('ffffff', edge((.16 - np.hypot((x + 24) / 60, (z + 152) / 28)) * 40) * .6)
    L('4a1d2a', edge(5.2 - np.hypot(x - 78, z + 88)))


def f_jetlag(L, g, x, z, u):
    L('dd6f55', g(118, -58, 32, 24, u) * .5); L('b98a6d', g(0, -118, 120, 52) * .30); L('c87a55', g(0, -58, 36, 18) * .4)
    # mouth open to one side, sound asleep
    d = np.hypot((x - 20) / 30, (z + 128) / (15 + 4 * np.tanh((x - 20) / 18))); L('a34a3a', edge((1.22 - d) * 20)); L('43111f', edge((1 - d) * 24)); L('e4707a', edge((1 - d) * 24) * edge(-136 - z)); L('d8f2ff', edge(5 - abs(x - 50 - 2 * np.sin(z * .2))) * edge(-126 - z) * edge(z + 158) * .9)


def f_auntie(L, g, x, z, u):
    L('ff7fc0', g(122, -52, 30, 22, u) * .65); L('5cae3e', g(77, 14, 62, 50, u) * .5); L('5cae3e', g(0, 98, 48, 38) * .4)
    for X0, Z0, r in ((-140, 60, 9), (-152, 32, 6), (138, 74, 8), (150, -8, 6), (-128, -84, 6)): L('5cb63c', edge((r - np.hypot(x - X0, z - Z0)) * .8))
    # a small, very polite smile
    W = 42; t = x / W; q = np.clip(1 - t * t, 0, 1); lid = edge(W - abs(x)); c = -112 + 9 * t * t; L('a81f7c', lid * edge(z - (c - 13 * q ** .7)) * edge(c + 9 * q ** .6 * (1 - .45 * np.exp(-(x / 8) ** 2)) - z)); L('5c0d45', lid * edge(1.7 - abs(z - c))); L('ff9ad2', edge((.5 - np.hypot((x + 9) / 16, (z + 119) / 5)) * 9) * .7)
    for s in (-1, 1): L('4f9a34', .7 * np.exp(-((x - s * 47) / 3) ** 2 - ((z + 102) / 7) ** 2))


FACES = {'brrnard': f_yeti, 'scaredy-crow': f_crow, 'bella-forte': f_bella, 'captain-jetlag': f_jetlag, 'auntie-gravity': f_auntie}


def t_yeti(put):
    im = Image.new('RGB', (256, 1024), '#d61433'); d = ImageDraw.Draw(im); [d.rectangle((0, i * 128, 256, i * 128 + 48), '#fff3d6') for i in range(8)]; [d.line((x, 0, x, 1024), '#00000018', 2) for x in range(0, 256, 16)]; put('scarf', im.transpose(Image.ROTATE_90) if False else im, 512, 768, 512, 512, .85, noise=5)


def t_jetlag(put):
    # the sleeping mask with eyes on it, so nobody notices
    im = Image.new('RGB', (1024, 384), '#ff5fa2'); d = ImageDraw.Draw(im)
    for cx, look in ((280, -34), (744, 40)): d.ellipse((cx - 150, 42, cx + 150, 342), '#4a0f2c'); d.ellipse((cx - 138, 54, cx + 138, 330), '#fffaf3'); d.ellipse((cx + look - 72, 126, cx + look + 72, 270), '#2f86d6'); d.ellipse((cx + look - 42, 156, cx + look + 42, 240), '#14131c'); d.ellipse((cx + look - 40, 146, cx + look - 8, 178), '#ffffff')
    for cx, s in ((280, -1), (744, 1)):
        for i in (-1, 0, 1): d.line((cx + i * 80, 52, cx + i * 104, 14), '#4a0f2c', 14)
    put('maskface', im, 0, 1280, 1024, 256, .6, noise=3)
    im = Image.new('RGB', (512, 512), '#ffc93a'); d = ImageDraw.Draw(im); d.ellipse((40, 40, 472, 472), '#1c2c5e'); d.polygon([(256, 80), (300, 200), (430, 210), (326, 286), (366, 412), (256, 338), (146, 412), (186, 286), (82, 210), (212, 200)], '#ffc93a'); put('badge', im, 512, 768, 512, 512, .3, .4)


TILES = {'brrnard': t_yeti, 'captain-jetlag': t_jetlag}


# ---------------------------------------------------------------- what they wear on their heads
swing = lambda a, b, f=3, p=0: (lambda t, dr: (R('X', (a if dr else 0) + b * sin(f * t - p) * bool(dr)), Z * 0))


def brrnard(s):
    s.human(dict(cuff='fur', gblush='gblush', sock='sock')); s.skull(PROFILE, (44, 40, 35), 'nose', 'white', False); s.group = 'Fur'; s.bn = 'head'
    s.ball((0, 44, -4), (208, 164, 172), 'fur', 28, 14)
    for d in (-1, 1):
        for i in range(5): z = 88 - i * 44; s.tube([(d * 160, -78, z + 26), (d * 205, -74, z + 6), (d * 232, -58, z - 22), (d * 250, -44, z - 58)], [30, 40, 28, 0], 'fur' if i % 2 else 'fur2', 9, Y)
        for i in range(3): z = 60 - i * 62; s.tube([(d * 175, 20, z + 26), (d * 218, 24, z), (d * 238, 34, z - 50)], [36, 40, 0], 'fur', 9, Y)
    for i in range(-4, 5): a = i * .33; p = V((150 * sin(a), -28 - 132 * cos(a), -160 + 42 * (1 - cos(a)))); s.tube([p + Z * 12, p - Y * 3 - Z * 10, p + Y * 6 - Z * 36, p + Y * 16 + X * i * 5 - Z * (72 - abs(i) * 5)], [18, 35, 31, 0], 'fur' if i % 2 else 'fur2', 10, Y)
    for i in range(-2, 3): s.tube([(i * 27, 96 + abs(i) * 4, -160), (i * 40, 176, -110), (i * 44, 208, -40), (i * 46, 196, 30)], [0, 40, 44, 20], 'fur2' if i % 2 else 'fur', 9, X)
    for d, side in ((-1, '.R'), (1, '.L')):
        at = s.eye(side, (d * 79, -157, 14), d * 22, 1, 'lash', 'skin', .18, (-3, -4)); s.brow(side, at, [(-54, -12, 66 + 8 * d), (-30, -18, 78 + 6 * d), (0, -20, 80 + 4 * d), (32, -16, 70 + 2 * d), (62, -6, 46)], [8, 21, 25, 21, 2], 'fur')
        for i, x in enumerate((-18, 14)): p = at(x, -22, 60 + 6 * d); s.tube([p, p - Z * 20, p - Z * (42 + 8 * i)], [7, 5, 0], 'ice', 6)
        s.tube([(d * 34, -170, -134), (d * 36, -178, -118), (d * 38, -177, -100)], [9, 7.5, 0], 'ivory', 8)
    for x in (-62, 6, 70): s.tube([(x, -150 + abs(x) * .28, -196), (x, -152 + abs(x) * .28, -222), (x, -150 + abs(x) * .28, -246)], [8, 6, 0], 'ice', 6)
    # a bobble hat his mother made, one size too small
    s.group = 'Hat'; s.body([(84, 196, 178, 2), (92, 211, 192, 2), (128, 213, 194, 2), (138, 199, 180, 2), (140, 190, 172, 2)], 'knit2', 30, cap=False)
    for i in range(30): a = tau * i / 30; s.tube([(sin(a) * 209, 2 - cos(a) * 190, 90), (sin(a) * 215, 2 - cos(a) * 196, 112), (sin(a) * 209, 2 - cos(a) * 190, 134)], [7, 9, 7], 'knit2', 5, Z)
    s.body([(134, 192, 174, 2), (160, 184, 166, 3), (161, 185, 167, 3), (186, 160, 145, 5), (187, 161, 146, 5), (212, 114, 104, 9), (228, 50, 46, 12), (232, 6, 6, 13)], ['knit', 'knit', 'knit2', 'knit2', 'knit', 'knit', 'knit', 'knit'], 28, cap=False)
    s.pivot('bobble', (0, 14, 226), Z * 60, move=lambda t, dr: ((R('X', -9 + 12 * sin(6 * t - .8)) @ R('Y', 8 * sin(3 * t))) if dr else I, Z * 0)); s.ball((0, 16, 262), 48, 'fur', 14, 8)
    for i in range(16): a = i * 2.4; e = (i + .5) / 16 * 2 - 1; q = V((sqrt(1 - e * e) * cos(a), sqrt(1 - e * e) * sin(a), e)); s.tube([V((0, 16, 262)) + q * 32, V((0, 16, 262)) + q * 56, V((0, 16, 262)) + q * 68], [18, 15, 0], 'fur2' if i % 3 else 'fur', 6, X if abs(q.x) < .8 else Y)
    # the scarf: round the neck twice, and a tail that flies
    s.group = 'Scarf'; s.pivot('scarf', (0, 0, -178), Z * 40); s.loop([(cos(tau * i / 26) * 150, 14 + sin(tau * i / 26) * 134, -186 + 9 * sin(tau * i / 26)) for i in range(26)], (34, 44), 'scarf', 10, Z)
    s.pivot('tail1', (118, -34, -190), -Z * 90, 'scarf', swing(84, 9, 3, .3)); w = [(118, -34, -186), (126, -52, -222), (128, -56, -270), (126, -52, -322), (128, -50, -372), (124, -52, -420)]; s.pivot('tail2', (126, -52, -322), -Z * 90, 'tail1', swing(6, 20, 3, 1.4)); s.tube(w, [(38, 12), (42, 13), (42, 12), (42, 12), (44, 12), (46, 11)], 'scarf', 10, X, ['tail1', 'tail1', 'tail1', mix('tail1', 'tail2'), 'tail2', 'tail2'], .6)
    for i in range(5): s.tube([(92 + i * 16, -52, -416), (91 + i * 16.5, -52, -440), (90 + i * 17, -50, -460)], [8, 8, 5], 'knit2' if i % 2 else 'red', 6)
    s.bn = 'head'; return 'Brrnard', dict(head=(-6, 4, -7), toes=-14, R=((-30, -88, -112), (96, -92, 74), (62, 8, -8)), L=((30, -88, -112), (-96, -84, 84), (-62, -8, -8)))


def scaredy_crow(s):
    s.human(dict(cuff='cuff')); s.skull(PROFILE, None, ears=False); s.group = 'Face'; s.tube([(0, -150, -26), (0, -190, -30), (4, -236, -34), (10, -282, -30), (18, -312, -20)], [34, 31, 22, 11, 0], 'nose', 14)
    for d, side in ((-1, '.R'), (1, '.L')): at = s.eye(side, (d * 80, -156, 18), d * 22, 1.10, 'lash', None, 0, (-4, -5)); s.brow(side, at, [(-46, -12, 88), (-24, -16, 80), (8, -18, 70), (40, -12, 56), (58, -4, 46)], [4, 10, 12, 10, 1], 'thread')
    s.group = 'Straw'; import random; r = random.Random(4)
    for i in range(46):          # what he's made of comes out everywhere
        a = -2.2 + 4.4 * i / 45 + pi; a += r.uniform(-.05, .05); p = V((sin(a) * 178, -cos(a) * 160, r.uniform(60, 104))); q = V((sin(a) * (208 + r.uniform(-6, 26)), -cos(a) * (188 + r.uniform(-4, 22)), p.z - r.uniform(70, 170))); s.tube([p, (p + q) / 2 + V((sin(a), -cos(a), 0)) * 14, q], [7, 7, 3], 'straw' if i % 3 else 'straw2', 5, Z)
    s.pivot('stuffing', (0, 0, -180), Z * 40)
    for i in range(34): a = tau * i / 34; k = r.uniform(120, 176); s.tube([(sin(a) * 74, -cos(a) * 66, -178), (sin(a) * k * .8, -cos(a) * k * .74, -182 + r.uniform(-6, 14)), (sin(a) * k, -cos(a) * k * .9, -200 + r.uniform(-24, 34))], [9, 8, 3], 'straw' if i % 3 else 'straw2', 5, Z)
    # the hat has seen every winter
    s.bn = 'head'; s.group = 'Hat'; wave = lambda v, t, i: V((v.x, v.y, v.z + (16 * sin(3 * t + .6) + 8 * sin(5 * t)) * min(1, max(0, (hypot(v.x, v.y) - 190) / 90)))); s.body([(92, 178, 160, 2), (88, 214, 194, 2), (84, 262, 240, 2), (76, 300, 276, 2), (84, 303, 279, 2), (94, 264, 242, 2), (102, 212, 192, 2), (112, 178, 162, 4)], ['straw2', 'hat', 'straw2', 'straw2', 'straw', 'hat', 'straw', 'hat'], 36, cap=False, extra=wave)
    s.body([(106, 182, 166, 4), (150, 178, 162, 6), (152, 172, 157, 6)], 'band', 30, cap=False); s.body([(140, 173, 158, 6), (176, 166, 152, 10), (208, 146, 134, 20), (232, 104, 98, 32), (240, 6, 6, 36)], ['hat', 'straw', 'hat', 'straw', 'hat'], 30, cap=False)
    for i in range(14): a = r.uniform(0, tau); p = V((sin(a) * 296, 2 - cos(a) * 272, 80)); s.tube([p * .97, p + V((sin(a) * 30, -cos(a) * 28, r.uniform(-16, 12)))], [6, 2], 'straw', 5, Z)
    s.tube([(-96, -146, 172), (-70, -160, 190), (-34, -150, 214)], [(5, 22), (5, 26), (5, 20)], 'patch', 8, Z, k=.5)
    # and the reason he is scared sits on top of it
    s.group = 'Crow'; s.pivot('crow', (34, 34, 226), Z * 60, move=lambda t, dr: ((R('Z', 24 + 20 * sin(t)) @ R('X', -7 + 8 * sin(6 * t - .5))) if dr else R('Z', 20), Z * (4 * abs(sin(3 * t)) if dr else 0))); c = V((34, 34, 226))
    s.ball(c + V((0, 8, 48)), (44, 58, 42), 'crow', 14, 8, R('X', -24)); s.ball(c + V((0, -34, 92)), (34, 35, 33), 'crow', 14, 8); s.tube([c + V((0, -60, 92)), c + V((0, -86, 88)), c + V((0, -112, 78))], [(14, 13), (10, 9), (0, 0)], 'beak', 8); s.tube([c + V((0, 50, 40)), c + V((0, 92, 46)), c + V((0, 122, 40))], [(24, 12), (30, 9), (18, 3)], 'crow', 8)
    for d in (-1, 1):
        s.ball(c + V((d * 20, -58, 102)), (12, 10, 13), 'white', 10, 6); s.ball(c + V((d * 21, -67, 101)), (5, 4, 6), 'black', 7, 4); s.tube([c + V((d * 13, 0, 14)), c + V((d * 15, -6, -4))], 5, 'beak', 6)
        w = 'wing.' + 'RL'[d > 0]; s.pivot(w, c + V((d * 38, -8, 62)), Y * 50, 'crow', move=(lambda d: lambda t, dr: (R('Y', d * (-26 - 24 * sin(6 * t)) if dr else 0), Z * 0))(d)); s.tube([c + V((d * 38, -16, 60)), c + V((d * 47, 14, 50)), c + V((d * 44, 58, 40)), c + V((d * 34, 92, 36))], [(8, 16), (10, 28), (8, 20), (2, 4)], 'crow', 8, X); s.bn = 'crow'
    for i in range(3): s.tube([c + V(((i - 1) * 6, -40, 120)), c + V(((i - 1) * 13, -28, 140))], [6, 0], 'crow', 5)
    s.bn = 'head'; return 'Scaredy Crow', dict(head=(4, 5, 8), toes=-16, R=((-74, -46, -86), (30, -86, 128), (14, 4, 24)), L=((74, -46, -86), (-30, -86, 128), (-14, -4, 24)))


def bella_forte(s):
    s.human(dict(cuff='cuff')); s.skull(PROFILE, (32, 34, 28), 'nose', 'skin', True); s.group = 'Hair'; s.ball((0, 38, 30), (198, 166, 160), 'hair', 28, 14)
    for d in (-1, 1): s.tube([(d * 150, -98, 92), (d * 184, -84, 40), (d * 196, -40, -20), (d * 196, 10, -62)], [22, 32, 32, 20], 'hair', 10, Y)
    for d, side in ((-1, '.R'), (1, '.L')):
        at = s.eye(side, (d * 79, -157, 16), d * 22, 1, 'lash', 'shade', .22, (-4, 6)); s.brow(side, at, [(-44, -10, 74), (-18, -16, 92), (12, -16, 100), (40, -10, 88), (58, -2, 68)], [2, 7, 8, 6, 0], 'hair2')
        for i in range(3): p = at(26 + i * 12, -34 + i * 9, 34 - i * 12); s.tube([p, p + V((d * (12 + 5 * i), -12, 12 - 3 * i)), p + V((d * (28 + 7 * i), -14, 28 - 7 * i))], [5, 4, 0], 'lash', 5)
        # braids like ropes on a ship
        s.group = 'Braids'; b1, b2 = 'braid1' + side, 'braid2' + side; s.pivot(b1, (d * 196, -14, -64), -Z * 90, move=(lambda d: lambda t, dr: ((R('X', 62 + 11 * sin(3 * t + d)) @ R('Y', -d * 14)) if dr else I, Z * 0))(d)); s.pivot(b2, (d * 212, -34, -230), -Z * 90, b1, swing(10, 22, 3, 1.2 + .4 * d)); s.bn = b1
        for i in range(8):
            z = -86 - i * 38; q = V((d * (200 + 2.2 * i), -18 - 2.4 * i, z)); s.bn = b1 if i < 4 else b2; k = 1 - .035 * i
            for e in (-1, 1): s.ball(q + X * e * 14 * k, (29 * k, 27 * k, 30 * k), 'hair' if (i + (e > 0)) % 2 else 'hair2', 9, 6, R('Y', e * 32))
        q = V((d * 217, -38, -392)); s.ball(q, (18, 18, 13), 'bow', 9, 5); [s.ball(q + V((e * 27, -6, 5)), (24, 9, 19), 'bow', 9, 5, R('Y', -e * 20)) for e in (-1, 1)]; s.tube([q - Z * 8, q - Z * 34, q - Z * 62], [17, 26, 0], 'hair', 9); s.bn = 'head'; s.group = 'Hair'
        s.ball((d * 194, -30, -92), (9, 9, 13), 'gold', 8, 5)
    # the helmet, for the last act
    s.group = 'Helmet'; s.body([(74, 196, 180, 4), (86, 210, 194, 4), (116, 208, 192, 4), (124, 197, 181, 4)], ['rim'] * 4, 34, cap=False); s.body([(112, 196, 180, 4), (150, 186, 170, 5), (184, 156, 143, 7), (210, 108, 99, 9), (226, 50, 46, 10), (230, 6, 6, 10)], 'helmet', 32, cap=False); s.tube([(0, -190, 96), (0, -180, 146), (0, -140, 192), (0, -70, 224), (0, 20, 234), (0, 100, 212), (0, 162, 156), (0, 188, 98)], [(14, 9)] * 8, 'rim', 8, X)
    for i in range(14): a = tau * (i + .5) / 14; s.ball((sin(a) * 210, 4 - cos(a) * 194, 100), 9, 'helmet', 7, 4)
    s.ball((0, -196, 128), (22, 12, 26), 'bow', 12, 6)
    for d in (-1, 1): s.tube([(d * 166, 4, 146), (d * 206, 4, 158), (d * 250, 4, 172), (d * 288, 2, 206), (d * 304, -4, 252), (d * 296, -12, 306)], [46, 44, 38, 29, 18, 0], ['rim', 'horn2', 'horn', 'horn', 'horn', 'horn'], 14, Y)
    s.group = 'Medal'; s.pivot('medal', (0, -166, 600 - H_), Z * 40, 'chest'); s.ball((0, -166 + 4, 600 - H_), (52, 16, 52), 'helmet', 20, 8); s.ball((0, -178, 600 - H_), (26, 10, 26), 'bow', 12, 6); s.bn = 'head'
    return 'Bella Forte', dict(head=(5, -9, 6), toes=16, R=((-120, -70, -30), (-96, -104, 72), (-30, 40, -10)), L=((36, -86, -108), (-140, -62, 86), (-80, -10, -6)))


def captain_jetlag(s):
    s.human(dict(cuff='cuff', glove='skin', gblush='blush')); s.skull(PROFILE, (40, 41, 35), 'nose', 'blush', True); s.group = 'Hair'; s.ball((0, 40, 24), (190, 162, 148), 'hair', 26, 13)
    for d in (-1, 1):
        s.tube([(d * 172, -66, 84), (d * 182, -66, 30), (d * 178, -74, -20), (d * 170, -80, -48)], [20, 23, 18, 0], 'hair2', 9, Y)
        s.tube([(d * 3, -190, -74), (d * 28, -196, -80), (d * 56, -186, -88), (d * 82, -168, -96), (d * 100, -150, -92)], [(15, 11), (21, 14), (19, 13), (13, 10), (0, 0)], 'hair', 9, Y)
    # the mask. The eyes on it are wide awake
    s.group = 'Mask'; N, K = 22, 5; ring = lambda t, h: V(((190 + 8 * cos(t)) * sin(t), -4 - (178 + 10 * cos(t)) * cos(t), 20 + h * (54 - 20 * abs(sin(t)) ** 3) - 16 * exp(-(t / .16) ** 2) * (h < 0) * -h)); back = None; g = []
    for i in range(N + 1): t = -1.22 + 2.44 * i / N; g.append([s.vert(ring(t, -1 + 2 * j / K)) for j in range(K + 1)])
    for i in range(N):
        for j in range(K): s.face([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], 'maskface', [(i / N, j / K), ((i + 1) / N, j / K), ((i + 1) / N, (j + 1) / K), (i / N, (j + 1) / K)])
    s.loop([ring(-1.22 + 2.44 * i / N, 1) for i in range(N + 1)] + [ring(1.22, h) for h in (.4, -.4)] + [ring(1.22 - 2.44 * i / N, -1) for i in range(N + 1)] + [ring(-1.22, h) for h in (-.4, .4)], 9, 'mask', 7, Y)
    s.tube([(sin(a) * 199, 24 - cos(a) * 176, 20) for a in [1.25 + (tau - 2.5) * i / 22 for i in range(23)]], (5, 17), 'mask', 6, Z)
    # cap, badge and a peak that shades nothing
    s.group = 'Cap'; s.body([(84, 188, 172, 6), (92, 199, 183, 6), (132, 199, 183, 6), (138, 192, 176, 6)], 'capband', 32, cap=False); s.body([(88, 201, 185, 6), (100, 202, 186, 6), (101, 199, 183, 6)], 'gold', 32, cap=False); s.body([(130, 194, 178, 6), (150, 214, 200, 8), (178, 232, 218, 10), (194, 228, 214, 10), (206, 204, 190, 10), (212, 120, 110, 10), (213, 6, 6, 10)], 'cap', 34, cap=False)
    P = []; n = 18
    for q, (r1, r2, z) in enumerate(((1.0, 1.0, 92), (1.22, 1.34, 74), (1.34, 1.56, 54), (1.33, 1.55, 47), (1.20, 1.32, 66), (.99, .99, 84))): P.append([s.vert(V((sin(-1.15 + 2.3 * j / n) * (198 + (r1 - 1) * 60 * cos(-1.15 + 2.3 * j / n)), 6 - cos(-1.15 + 2.3 * j / n) * 182 * (1 + (r2 - 1) * max(0, cos((-1.15 + 2.3 * j / n) * 1.32)) * .72), z + 26 * (1 - cos(-1.15 + 2.3 * j / n)) * (q in (1, 2, 3, 4))))) for j in range(n + 1)])
    for q in range(5):
        for j in range(n): s.face([P[q][j], P[q + 1][j], P[q + 1][j + 1], P[q][j + 1]], 'gold' if q == 2 else 'visor')
    s.disc((0, -188, 150), X * 34, Z * 34, 9, 'badge', 20); s.loop([(cos(tau * i / 18) * 34, -190, 150 + sin(tau * i / 18) * 34) for i in range(18)], 5, 'gold', 6)
    for d in (-1, 1): s.tube([(d * 34, -190, 148), (d * 62, -184, 156), (d * 94, -170, 162)], [(8, 13), (7, 11), (0, 0)], 'gold', 7, Y)
    # the pillow that never comes off
    s.group = 'Pillow'; s.pivot('pillow', (0, 0, -176), Z * 40); pts = [(sin(a) * 146, 6 + cos(a) * 130, -186 - 10 * cos(a)) for a in [-2.45 + 4.9 * i / 22 for i in range(23)]]; rs = [54 * min(1, .55 + .45 * sin(pi * min(i, 22 - i) / 8) if min(i, 22 - i) < 4 else 1) for i in range(23)]; s.tube([V(pts[0]) * 2 - V(pts[1])] + pts + [V(pts[-1]) * 2 - V(pts[-2])], [(18, 16)] + [(r, r * .92) for r in rs] + [(18, 16)], 'pillow', 14, Z); s.tube([V(p) + V((sin(a), cos(a), 0)) * (r - 1) for p, r, a in zip(pts, rs, [-2.45 + 4.9 * i / 22 for i in range(23)])], 6, 'pillow2', 6, Z)
    s.ball((0, 192, -192), (26, 10, 20), 'gold', 10, 5)
    s.pivot('tie', (0, -150, 690 - H_), Z * 40, 'chest'); s.ball((0, -140, 700 - H_), (30, 20, 24), 'tie', 10, 5, k=.7); s.tube([(0, -140, 694 - H_), (0, -162, 650 - H_), (0, -174, 590 - H_), (0, -176, 530 - H_), (0, -174, 500 - H_)], [(16, 6), (24, 7), (32, 8), (38, 8), (0, 0)], 'tie', 8, X)
    for d in (-1, 1):
        s.ball((d * 92, -150, 640 - H_), (30, 9, 7), 'gold', 8, 4); s.ball((d * 92, -152, 622 - H_), (30, 9, 7), 'gold', 8, 4)
    s.bn = 'head'
    return 'Captain Jetlag', dict(head=(2, 13, -16), nod=15, toes=10, R=((-46, -8, -140), (4, -96, -112), (0, 10, 40)), L=((46, -8, -140), (-4, -96, -112), (0, -10, 40)))


def auntie_gravity(s):
    s.human(dict(cuff='cuff')); s.skull(PROFILE, (24, 24, 22), 'nose', 'skin', False); s.group = 'Ears'
    for d in (-1, 1): s.tube([(d * 160, -6, -36), (d * 196, -8, -26), (d * 236, 2, -4), (d * 270, 16, 30)], [(20, 34), (18, 38), (11, 26), (0, 0)], 'skin', 10, Y); s.ball((d * 198, -30, -28), (18, 8, 22), 'blush', 9, 5); s.ball((d * 196, -26, -76), (13, 13, 17), 'pearl', 9, 6)
    for d, side in ((-1, '.R'), (1, '.L')): at = s.eye(side, (d * 80, -157, 8), d * 22, .94, 'lash', 'shade', .20, (-5, 2)); s.brow(side, at, [(-34, -8, 72), (-8, -14, 84), (24, -10, 84), (52, -2, 72)], [2, 6, 7, 0], 'hair2')
    s.eye('.C', (0, -156, 100), 0, .74, 'lash', 'shade', .12, (0, -2)); s.bn = 'head'
    # glasses for three
    s.group = 'Glasses'
    for d in (-1, 1): Q = R('Z', d * 22); C = V((d * 80, -157, 8)); s.loop([C + Q @ V((d * cos(a) * (55 + 10 * max(0, cos(a)) * max(0, sin(a)) * 2), -47 + 6 * cos(a) ** 2, sin(a) * 53 + 26 * max(0, cos(a)) * max(0, sin(a)) * 2)) for a in [tau * i / 26 for i in range(26)]], (8, 9), 'frame', 7, Y); s.tube([(d * 146, -146, 40), (d * 184, -90, 34), (d * 194, -10, 18)], 7, 'frame', 7, Z); s.ball(C + Q @ V((d * 62, -44, 46)), 9, 'pearl', 8, 5)
    s.loop([V((cos(a) * 45, -196 + 2 * abs(cos(a)), 100 + sin(a) * 43)) for a in [tau * i / 22 for i in range(22)]], (7, 8), 'frame', 7, Y); s.tube([(-34, -204, 12), (0, -210, 18), (34, -204, 12)], 8, 'frame', 7, Y)
    for d in (-1, 1): s.tube([(d * 34, -200, 70), (d * 46, -198, 58)], 8, 'frame', 7)
    # hair that has never heard of gravity: it keeps rising
    s.group = 'Hair'; s.ball((0, 40, 34), (192, 160, 150), 'hair', 26, 12)
    for d in (-1, 1): s.tube([(d * 120, -108, 136), (d * 172, -88, 104), (d * 190, -46, 56), (d * 184, -6, 0)], [22, 32, 30, 0], 'hair2', 9, Y)
    s.pivot('hive', (0, 26, 140), Z * 90, move=lambda t, dr: ((R('X', -5 + 5 * sin(3 * t - .7)) @ R('Y', 5 * sin(2 * t)) @ M.Diagonal(V((1, 1, .80 if dr == 1 else 1)))) if dr else I, Z * 0)); path = []; n = 84
    for i in range(n): u = i / (n - 1); a = tau * 5.0 * u; r_ = 128 * (1 - u) ** .72 + 8; path.append((sin(a) * r_, 26 - cos(a) * r_ * .92 + 22 * u * u, 132 + 206 * u ** 1.1))
    s.tube(path, [40 - 24 * (i / (n - 1)) for i in range(n)][:-1] + [0], 'hair', 9, Z); s.body([(110, 130, 120, 26), (190, 112, 104, 28), (250, 72, 66, 34), (300, 26, 24, 42)], 'hair2', 18); s.tube([(8, 48, 330), (30, 40, 356), (18, 26, 380), (-8, 34, 376)], [15, 13, 9, 0], 'hair', 8)
    s.ball((70, -86, 176), (20, 14, 20), 'frame', 10, 6); [s.ball((70 + cos(tau * i / 5) * 24, -96, 176 + sin(tau * i / 5) * 24), (15, 8, 15), 'yellow', 8, 5) for i in range(5)]; s.bn = 'head'; s.group = 'Antennae'
    for d in (-1, 1): k = 'antenna.' + 'RL'[d > 0]; s.pivot(k, (d * 96, -92, 140), Z * 80, move=(lambda d: lambda t, dr: ((R('X', 12 + 12 * sin(6 * t + d)) @ R('Y', 8 * sin(3 * t + d))) if dr else I, Z * 0))(d)); s.tube([(d * 96, -92, 132), (d * 134, -106, 196), (d * 180, -112, 240), (d * 214, -110, 254)], [9, 8, 7, 7], 'blush', 8, Y); s.ball((d * 226, -110, 258), 28, 'orb', 14, 8); s.bn = 'head'
    s.group = 'Pearls'; s.pivot('pearls', (0, 0, -178), Z * 40); [s.ball((sin(tau * i / 20) * 112, -cos(tau * i / 20) * 104 - 6, -190 - 14 * cos(tau * i / 20)), 15, 'pearl' if i % 5 else 'frame', 9, 6) for i in range(20)]; s.bn = 'head'
    return 'Auntie Gravity', dict(head=(-7, 1, 8), toes=14, R=((-104, -40, -70), (18, -84, 128), (40, 10, 10)), L=((36, -84, -110), (-124, -76, 60), (-78, -6, -4)))


H_ = 929          # what is given in body heights, but drawn from the middle of the head
