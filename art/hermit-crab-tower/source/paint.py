"""Paints Sublet's color map and roughness/metal map, with the worn enamel recipe of the other towers.
python paint.py   Needs Pillow and NumPy. The lettering is the game's own font."""
import os
import random
import sys
from math import cos, pi, sin, tau
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from tiles import GRID, NAMES  # noqa: E402

S = 512
FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
pal = dict(shell='f58220', shelldark='cf5a17', belly='ffd6a0', mint='86dcb8', mintdark='2f9c80', cream='fff0c6', white='fffaf0', navy='203648', orange='ff8420', teal='109d9e', brass='e9a820', steel='9fb7b9',
           iron='56646c', rub='1b2630', wood='ab5830', woodmint='7fd8b4', woodcream='fbe9bd', woodgrey='b9a58a', rope='e4b977', brick='c9573a', stucco='fbf6ea', roof='e07a4c', hedge='4f9a3a', water='35c3d6',
           cardboard='c99459', cardedge='a87642', tape='e9cf94', blanket='2c6a8c', cloth='fffaf0', awning='fff0c6', carpet='e23f3a', earth='8a5a34', coal='ff7a1a', glow='ffd98a', window='7cc4d8', curtain='f3b4a6', bulb='fff0b0',
           mouth='5a1420', tongue='f0716a', iris='18a088', black='141a20', red='f04b26', yellow='f2c400', pink='f4a39a', sand='e8cf9c', chrome='cfdcdf', pooltile='2ba9c4', concrete='b8b6aa', shoe='fffaf0', sole='e9e4d6',
           plate='203648', back5='fff0c6', mat='b98a55', novac='203648', sheet='fffaf0', hotel='b3202c', moved='fff0c6', thisup='fffaf0', stamp1='fffaf0', stamp2='fffaf0', fragile='f04b26', sold='f04b26', chart='efcf86', address='fffaf0')
rough = dict(shell=112, shelldark=125, belly=135, mint=110, mintdark=115, cream=140, white=70, navy=110, brass=70, steel=85, iron=120, rub=190, wood=180, woodmint=165, woodcream=165, woodgrey=200, rope=190, brick=215, stucco=190,
             roof=175, hedge=215, water=28, cardboard=215, cardedge=220, tape=80, blanket=215, cloth=205, awning=200, carpet=225, earth=225, window=35, curtain=200, mouth=120, tongue=85, iris=40, black=40, sand=215, chrome=45,
             pooltile=60, concrete=215, shoe=95, sole=150, mat=230, sheet=170, chart=190, address=170, fragile=170, stamp1=170, stamp2=170, thisup=170)
metal = dict(brass=195, steel=205, iron=150, chrome=235)
CLEAN = {'white', 'belly', 'mouth', 'tongue', 'iris', 'black', 'pink', 'glow', 'bulb', 'coal', 'window', 'curtain', 'water', 'cloth', 'awning', 'carpet', 'cardboard', 'cardedge', 'tape', 'blanket', 'earth', 'sand', 'hedge', 'rope', 'shoe', 'sole', 'sheet',
         'mat', 'chart', 'address', 'fragile', 'stamp1', 'stamp2', 'thisup', 'shell', 'shelldark', 'chrome', 'pooltile', 'brick', 'stucco', 'roof', 'wood', 'woodgrey', 'rub', 'plate', 'novac', 'hotel', 'moved', 'back5', 'sold'}
FLAT = {'white', 'mouth', 'tongue', 'iris', 'black', 'pink', 'glow', 'bulb', 'coal', 'window', 'water', 'chrome', 'shoe', 'sole', 'sheet', 'address'}


def paint(i):
    name = NAMES[i]
    R = random.Random(31 + i)
    rs = np.random.RandomState(311 + i)
    K = S * 2 / 1000
    C = lambda c: '#' + pal.get(c, c)
    noise = lambda w, h: np.array(Image.fromarray(rs.normal(size=(h, w)).astype('f')).resize((S, S), Image.Resampling.BICUBIC))
    Y, X = np.indices((S, S)) / S
    im = Image.new('RGB', (S * 2, S * 2), C(name))
    d = ImageDraw.Draw(im)

    def text(x, y, t, w, h, c, turn=0):
        f = ImageFont.truetype(FONT, 260)
        l, tt, r, b = f.getbbox(t)
        g = Image.new('L', (r - l, b - tt))
        ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255)
        g = g.resize((int(w * K), int(h * K)), Image.Resampling.LANCZOS).rotate(turn, expand=True, resample=Image.Resampling.BICUBIC)
        im.paste(C(c), (int(x * K - g.width / 2), int(y * K - g.height / 2)), g)

    def oval(x, y, r, c, r2=None):
        d.ellipse([k * K for k in (x - r, y - (r2 or r), x + r, y + (r2 or r))], C(c))

    def poly(p, c):
        d.polygon([(a * K, b * K) for a, b in p], C(c))

    def rr(a, b, c, e, r, col):
        d.rounded_rectangle([k * K for k in (a, b, c, e)], r * K, fill=C(col))

    def line(p, c, w):
        d.line([(a * K, b * K) for a, b in p], C(c), max(1, int(w * K)), joint='curve')

    def frame(c0, c1, c2):
        for a, b, c in ((8, 84, c0), (26, 72, c1), (48, 56, c2)): rr(a, a, 1000 - a, 1000 - a, b, c)

    def bolts(c='steel'):
        for x in (90, 910):
            for y in (90, 910):
                oval(x, y, 21, 'navy')
                oval(x, y, 14, c)

    if name in ('shell', 'shelldark'):                             # soft mottling and a few fine freckles, the big spots are models
        for _ in range(260):
            r = R.uniform(4, 13)
            oval(R.uniform(0, 1000), R.uniform(0, 1000), r, R.choice(('f99a3c', 'ec7415', 'fa9440') if name == 'shell' else ('db6a20', 'be4f13')))
    if name in ('wood', 'woodmint', 'woodcream', 'woodgrey'):      # one board, the grain runs up
        cs = dict(wood=('9c4823', 'b76233', 'c8773e'), woodmint=('74cba8', '8ce2c0', '6cc29f'), woodcream=('f2dca6', 'fff2cf', 'ead197'), woodgrey=('a8937a', 'c7b499', '97836b'))[name]
        for _ in range(46):
            x, ph = R.uniform(0, 1000), R.random() * 8
            line([(x + 7 * sin(y / 118 + ph), y) for y in range(-10, 1020, 10)], R.choice(cs), R.randint(3, 9))
        for _ in range(3):
            x, y = R.uniform(150, 850), R.uniform(100, 900)
            for r, c in ((34, cs[0]), (22, cs[1]), (10, cs[0])): oval(x, y, r * .7, c, r)
    if name == 'rope':
        for j in range(-40, 80): line([(j * 34, 0), (j * 34 - 740, 1000)], 'ae7842', 7)
    if name == 'brick':                                            # four bricks wide, eight courses
        rr(0, 0, 1000, 1000, 0, 'd9c3a4')
        for y in range(8):
            for x in range(-1, 5):
                x0 = x * 250 + (125 if y % 2 else 0)
                d.rounded_rectangle([k * K for k in (x0 + 9, y * 125 + 9, x0 + 241, y * 125 + 116)], 14 * K, fill=C(R.choice(('c9573a', 'b84a30', 'd6694a', 'a8422c', 'cf6040'))))
    if name == 'roof':
        for y in range(6):
            for x in range(-1, 7):
                cx = x * 166 + (83 if y % 2 else 0) + 83
                cy = y * 166 + 60
                c = R.choice(('e07a4c', 'd66d40', 'e98a5a', 'cf6338'))
                oval(cx, cy + 40, 86, '9c4426', 78)
                oval(cx, cy + 30, 80, c, 74)
                rr(cx - 80, cy - 70, cx + 80, cy + 30, 0, c)
    if name == 'hedge':
        for _ in range(900):
            x, y = R.uniform(0, 1000), R.uniform(0, 1000)
            oval(x, y, R.uniform(8, 22), R.choice(('4f9a3a', '3f8330', '66b048', '2f6e2a')), R.uniform(8, 18))
        for _ in range(10): oval(R.uniform(40, 960), R.uniform(40, 960), 17, R.choice(('f4a39a', 'fff0c6')))
    if name in ('water', 'pooltile'):
        if name == 'pooltile':
            for k in range(0, 1001, 125):
                line([(k, 0), (k, 1000)], '7fd9e4', 9)
                line([(0, k), (1000, k)], '7fd9e4', 9)
        else:
            for _ in range(34):
                x, y, w = R.uniform(0, 1000), R.uniform(0, 1000), R.uniform(60, 190)
                line([(x + w * k / 8, y + 12 * sin(k * 1.3)) for k in range(9)], R.choice(('86e4ea', 'b9f2f2', '5bd3e0')), R.uniform(6, 13))
    if name in ('cardboard', 'cardedge'):
        for k in range(0, 1000, 10): line([(k, 0), (k, 1000)], 'c48e53' if name == 'cardboard' else ('9a6a39' if k % 20 else 'c99459'), 4)
        for _ in range(70):
            x, y = R.uniform(0, 1000), R.uniform(0, 1000)
            line([(x, y), (x + R.uniform(-9, 9), y + R.uniform(30, 110))], R.choice(('d3a06a', 'bb8549')), R.uniform(2, 5))
    if name == 'tape':
        for k in range(0, 1000, 25): line([(k, 0), (k + 6, 1000)], R.choice(('f2dcaa', 'e0c384')), 6)
    if name == 'blanket':                                          # a quilted removal blanket
        for k in range(-1000, 2001, 200):
            line([(k, 0), (k + 1000, 1000)], '1d4c68', 14)
            line([(k + 14, 0), (k + 1014, 1000)], '4f93b5', 7)
            line([(k + 1000, 0), (k, 1000)], '1d4c68', 14)
            line([(k + 1014, 0), (k + 14, 1000)], '4f93b5', 7)
        for y in (30, 970): line([(0, y), (1000, y)], 'ff8420', 62)
    if name == 'awning':
        for k in range(0, 1000, 250): rr(k, 0, k + 125, 1000, 0, 'mint')
    if name == 'carpet':
        for x in (70, 930): line([(x, 0), (x, 1000)], 'f2c400', 40)
    if name == 'earth':
        for _ in range(420): oval(R.uniform(0, 1000), R.uniform(0, 1000), R.uniform(4, 17), R.choice(('9b6a40', '74482a', 'a97b50', 'c9a270')))
    if name == 'window':
        poly([(0, 620), (620, 0), (820, 0), (0, 820)], 'a9dde8')
        poly([(120, 1000), (1000, 120), (1000, 210), (210, 1000)], 'a9dde8')
    if name == 'glow':
        for r in range(500, 0, -20): oval(500, 560, r * 1.3, '#%02x%02x%02x'[1:] % (255, int(196 + 48 * (1 - r / 500)), int(92 + 118 * (1 - r / 500))))
    if name == 'curtain':
        for k in range(0, 1000, 62): line([(k, 0), (k + 8, 1000)], 'dc8f82' if k % 124 else 'fbcabd', 18)
    if name == 'iris':                                             # seen as a disc: dark rim, bright rays
        for r, c in ((500, '0c5a50'), (440, '149079'), (330, '2cc09c')): oval(500, 500, r, c)
        for k in range(44): line([(500 + r * cos(tau * k / 44), 500 + r * sin(tau * k / 44)) for r in (230, R.uniform(330, 440))], R.choice(('6fe6c2', '1fae8d')), 11)
    if name == 'shoe':
        for x in (255, 440, 625): poly([(x, 240), (x + 110, 240), (x + 60, 900), (x - 50, 900)], 'mintdark')
        for x in (268, 453, 638): poly([(x, 250), (x + 84, 250), (x + 34, 890), (x - 50, 890)], 'mint')
    if name == 'sole':
        for y in (250, 700): line([(0, y), (1000, y)], 'mintdark', 70)
    if name == 'plate':
        frame('navy', 'cream', 'mintdark')
        text(500, 340, '12', 560, 420, 'cream')
        text(500, 765, 'SUBLET', 800, 225, 'yellow')
        bolts()
    if name == 'back5':
        for x in range(0, 1000, 250): line([(x, 0), (x, 1000)], 'e6cf98', 8)
        text(500, 170, 'BACK IN', 800, 190, 'navy')
        text(500, 510, '5', 270, 380, 'orange')
        text(500, 850, 'MINUTES', 860, 190, 'navy')
    if name == 'mat':
        for _ in range(2600):
            x, y = R.uniform(0, 1000), R.uniform(0, 1000)
            line([(x, y), (x + R.uniform(-9, 9), y + R.uniform(8, 26))], R.choice(('a97a47', 'c99c66', '96693a', 'd6ab75')), 6)
        for a, b in ((45, 14), ): d.rounded_rectangle([k * K for k in (a, a, 1000 - a, 1000 - a)], 30 * K, outline=C('navy'), width=int(26 * K))
        text(500, 330, 'WIPE ALL', 740, 220, 'navy')
        text(500, 660, 'SIX FEET', 780, 260, 'navy')
    if name == 'novac':
        for y in range(0, 1000, 100): line([(0, y), (1000, y)], '142534', 14)
        text(500, 290, 'NO', 480, 300, 'red')
        text(500, 690, 'VACANCY', 900, 300, 'cream')
    if name == 'sheet':
        text(500, 100, 'FOR ME', 700, 120, 'red')
        for k, t in enumerate(('SEA VIEW', 'QUIET', 'NO SURFERS', 'ROOF')):
            y = 260 + k * 145
            rr(70, y - 45, 160, y + 45, 12, 'navy')
            rr(84, y - 31, 146, y + 31, 6, 'white')
            text(590, y, t, min(740, 88 * len(t)), 74, 'navy')
            if k in (0, 3): line([(80, y - 4), (110, y + 34), (185, y - 66)], 'mintdark', 26)
            if k in (1, 2): line([(84, y - 36), (150, y + 36)], 'red', 20), line([(150, y - 36), (84, y + 36)], 'red', 20)
    if name == 'hotel':
        frame('brass', 'b3202c', '8f1722')
        text(500, 290, 'GRAND', 760, 270, 'cream')
        text(500, 690, 'HOTEL', 800, 330, 'yellow')
    if name == 'moved':
        frame('navy', 'cream', 'cream')
        text(500, 300, 'JUST', 660, 270, 'red')
        text(500, 680, 'MOVED', 820, 290, 'navy')
        text(500, 890, 'AGAIN', 300, 80, 'mintdark')
    if name == 'thisup':                                           # the arrow points down, that's the joke
        frame('red', 'white', 'white')
        text(500, 160, 'THIS WAY', 780, 150, 'red')
        text(500, 340, 'UP', 330, 150, 'red')
        for x in (300, 700): poly([(x, 940), (x - 170, 700), (x - 62, 700), (x - 62, 470), (x + 62, 470), (x + 62, 700), (x + 170, 700)], 'red')
    if name in ('stamp1', 'stamp2'):
        rr(0, 0, 1000, 1000, 0, 'cream')
        for k in range(12):
            for q in ((k * 91, 0), (k * 91, 1000), (0, k * 91), (1000, k * 91)): oval(q[0], q[1], 27, 'cardboard')
        rr(70, 70, 930, 930, 0, 'teal' if name == 'stamp1' else 'orange')
        if name == 'stamp1':
            oval(700, 300, 120, 'yellow')
            poly([(70, 930), (70, 640), (300, 420), (560, 700), (720, 560), (930, 760), (930, 930)], 'mintdark')
            text(300, 800, '5', 120, 170, 'cream')
        else:
            poly([(500, 200), (740, 480), (260, 480)], 'red')
            rr(320, 480, 680, 760, 0, 'cream')
            rr(440, 580, 560, 760, 0, 'navy')
            text(780, 830, '99', 170, 140, 'cream')
        for r in (250, 214): d.arc([k * K for k in (760 - r, 740 - r, 760 + r, 740 + r)], 0, 360, C('navy'), int(16 * K))
        for y in (640, 700, 760, 820): line([(40 + 60 * k, y + 16 * sin(k * 1.4)) for k in range(9)], 'navy', 13)
    if name == 'fragile':
        frame('red', 'cream', 'red')
        text(500, 330, 'FRAGILE', 830, 260, 'cream')
        text(500, 680, '(NOT REALLY)', 800, 170, 'yellow')
    if name == 'sold':
        frame('navy', 'cream', 'red')
        text(500, 370, 'SOLD', 800, 370, 'cream')
        text(500, 760, 'TO MYSELF', 800, 170, 'yellow')
    if name == 'chart':                                              # every place he has looked at, and the next one
        coast = [(1000 - 20 * k, 215 + 62 * sin(k * .21) + 34 * sin(k * .53 + 1)) for k in range(51)]
        poly([(0, 0), (1000, 0)] + [(x, y + 26) for x, y in coast], 'fbf0d2')
        poly([(0, 0), (1000, 0)] + coast, '3aa9bd')
        for x, y, r in ((190, 880, 120), (800, 800, 150), (560, 420, 80)): oval(x, y, r, '9cc66a', r * .62)
        pts = [(90 + 6.6 * k, 640 + 190 * sin(k * .068) - .9 * k) for k in range(111)]
        for k in range(0, 104, 9): line(pts[k:k + 5], 'red', 34)
        for k, (x, y) in enumerate(((150, 520), (400, 660), (590, 660))):          # no, no and no
            poly([(x - 48, y + 48), (x - 48, y - 12), (x, y - 62), (x + 48, y - 12), (x + 48, y + 48)], ('mint', 'white', 'orange')[k])
            line([(x - 70, y - 60), (x + 70, y + 60)], 'navy', 20)
            line([(x + 70, y - 60), (x - 70, y + 60)], 'navy', 20)
        poly([(760, 480), (760, 380), (850, 290), (940, 380), (940, 480)], 'red')
        poly([(825, 480), (825, 400), (875, 400), (875, 480)], 'navy')
    if name == 'address':
        frame('navy', 'white', 'white')
        text(120, 150, 'TO', 110, 110, 'navy')
        text(500, 350, 'THE THICKEST', 830, 150, 'navy')
        text(500, 550, 'CROWD', 560, 170, 'red')
        text(500, 780, 'NO SIGNATURE NEEDED', 830, 90, 'mintdark')
        for k in range(24): line([(260 + 26 * k, 90), (260 + 26 * k, 210)], 'navy', R.choice((5, 9, 15)))
    im = im.resize((S, S), Image.Resampling.LANCZOS)

    n, f, g, fine, s = noise(9, 9), noise(70, 70), noise(300, 300), noise(S, S), noise(170, 8)
    ed = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)) if name.startswith('wood') else np.minimum(Y, 1 - Y)
    edge = np.exp(-ed * 24)
    drip = np.clip((s * .51 + noise(60, 3) * .48 + f * .1 + .2) * np.exp(-Y * 3), 0, 1)
    mass = n * .036 + f * .029 + g * .03 + fine * .02 + .026 * s
    if name in FLAT: mass *= .28
    if name in ('shell', 'shelldark', 'belly'): mass = n * .022 + f * .022 + g * .012
    if name == 'rope': mass += .15 * np.sin((X * 1000 + Y * 740) * tau / 34)
    if name == 'steel': mass += .05 * noise(9, 480)
    if name in ('cloth', 'awning', 'blanket', 'carpet'): mass += .03 * np.sin(X * S * 1.6) * np.sin(Y * S * 1.6)
    wear = g * .46 + fine * .18 + f * .36 + n * .15
    rust = np.clip((wear + edge * 1.3 + drip * .6 - 1.95) * 2, 0, 1)
    chips = np.clip((wear + edge * 1.05 - 1.9) * 4, 0, 1)
    if name in CLEAN: rust, chips = rust * .04, chips * .08
    if name in FLAT or name in ('shell', 'belly', 'shelldark'): rust, chips = rust * 0, chips * 0
    if name in ('woodmint', 'woodcream'):                          # paint that peels and shows the board
        bare = np.clip((g * .3 + f * .5 + noise(130, 14) * .55 + edge * 1.3 - 1.35) * 4, 0, 1)
    a = np.array(im).astype('f')
    if name in ('glow', 'bulb'): a *= (1 + .02 * n)[:, :, None]
    elif name == 'coal':
        t = np.clip(.5 + .33 * f + .25 * g, 0, 1)
        a = np.stack([np.interp(t, (0, .4, .7, 1), c) for c in ((60, 220, 255, 255), (20, 60, 130, 236), (16, 16, 24, 150))], 2).astype('f')
    else:
        e = .06 if name in FLAT or name in ('shell', 'belly', 'shelldark', 'awning', 'cloth', 'cardboard', 'brick', 'stucco', 'pooltile', 'hedge', 'roof', 'earth', 'blanket') else .22
        a *= (1 + mass - e * edge - (.03 if name in FLAT or e < .1 else .16) * drip)[:, :, None]
        a += (np.array([154, 65, 30]) - a) * rust[:, :, None]
        a += (np.array([226, 216, 184]) - a) * chips[:, :, None]
        if name in ('woodmint', 'woodcream'): a += (np.array([168, 120, 76]) * (1 + .12 * g[:, :, None]) - a) * bare[:, :, None] * .85
        if name == 'stucco': a *= (1 - .05 * np.clip(noise(110, 110), 0, 2))[:, :, None]
    o = np.stack([255 + 0 * n, rough.get(name, 120) + (14 * f + 8 * n + fine * 6) * (.3 if name in FLAT else 1) + 60 * rust, metal.get(name, 0) + chips * 30], 2)
    u8 = lambda q: Image.fromarray(np.clip(q, 0, 255).astype('uint8'))
    return i, u8(a), u8(o)


if __name__ == '__main__':
    A = Image.new('RGB', (GRID * S, GRID * S))
    O = Image.new('RGB', A.size)
    with Pool(4) as p:
        for i, a, o in p.imap_unordered(paint, range(len(NAMES))):
            for big, t in ((A, a), (O, o)): big.paste(t, (i % GRID * S, i // GRID * S))
    A.save(HERE + '/Sublet_Paint.png')
    O.resize((2048, 2048), Image.Resampling.BILINEAR).save(HERE + '/Sublet_ORM.png')
    os.makedirs(HERE + '/work', exist_ok=True)
    A.resize((1600, 1600), Image.Resampling.LANCZOS).save(HERE + '/work/atlas.png')
