"""Paints the colour map (4096) and the roughness/metal map (2048) of the new parts: python paint.py

Needs Pillow and NumPy. The recipe is the one of the other towers: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, pi, radians, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
FONT = os.path.join(HOME, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
S = 4096 // GRID                       # one tile
SPAN = {'wheel': (4, 4), 'sash': (4, 1)}

COLOUR = dict(
    violet='5a2aa0', pink='ee3f8e', gold='e9a92c', ivory='f8ecd0', navy='1f2a4a', teal='12938f', orange='f07f1e', red='d8322c', yellow='f7c31a', steel='a3b5b8', brass='d1913e', wood='a86238',
    dark='121424', glove='fdf8ee', black='1b1720', mouth='5a1030', eel='1fa85c', eelhead='23ad60', lip='f0607a', fin='ff8a24', eyewhite='fffaf0', iris='7a3bd0', tooth='fff6e0', goldtooth='f5b82a',
    blond='f2a71c', sequin='e5307f', satin='4a1f88', copper='c4683a', plumepink='ff6aa8', plumewhite='fff3f2', plumeviolet='8f5be0', stripe='f8ecd0', bulb='ffd668', spiral='fffaf0', hub='e9a92c', toast='d9964a',
    applause='1f2a4a', scream='d8322c', prize='f8ecd0', wetfloor='f7c31a', mat='1796c8', real='fff6e0', backsign='a86238', socket='c98f30', sash='ee3f8e', wheel='1f2a4a')
ROUGH = dict(gold=80, goldtooth=60, steel=90, brass=85, copper=95, socket=95, eel=70, eelhead=70, lip=60, fin=95, eyewhite=45, iris=45, tooth=60, mouth=80, blond=105, sequin=70, satin=85, sash=90, glove=165, black=150,
             plumepink=215, plumewhite=215, plumeviolet=215, bulb=70, wood=175, backsign=175, wheel=90, hub=75, toast=200, dark=150, spiral=60, mat=120)
METAL = dict(gold=175, goldtooth=180, steel=190, brass=175, copper=170, socket=170, hub=120, sequin=95)
CLEAN = {'eyewhite', 'iris', 'tooth', 'goldtooth', 'bulb', 'spiral', 'mouth', 'lip'}
SKIN = {'eel', 'eelhead', 'fin'}
SOFT = {'blond', 'satin', 'sash', 'glove', 'black', 'plumepink', 'plumewhite', 'plumeviolet', 'toast', 'sequin', 'real'}
SIGNS = {'wheel', 'applause', 'scream', 'prize', 'wetfloor', 'mat', 'backsign', 'hub', 'stripe'}

# clockwise from the top as you look at it: words, second line, field, letters. The narrow one is the toaster.
# The arrow points at the bottom, where the wheel stops on SHOCK, one peg after the toaster.
THIN = 11.
FIELDS = [('JACKPOT', '(BIG SHOCK)', 'gold', 'navy'), ('SHOCK', '', 'violet', 'ivory'), ('FREE SHOCK', '', 'red', 'ivory'), ('SHOCK', '', 'teal', 'ivory'), ('SURPRISE!', '(SHOCK)', 'yellow', 'navy'), ('SHOCK + TAX', '', 'pink', 'ivory'),
          ('SHOCK', '', 'violet', 'yellow'), ('TOASTER', '', 'ivory', 'red'), ('SHOCK X 2', '', 'orange', 'navy'), ('SHOCK', '', 'teal', 'ivory'), ('TRY AGAIN', '(SHOCK)', 'red', 'ivory'), ('SHOCK', '', 'yellow', 'navy'), ('MYSTERY', '(SHOCK)', 'pink', 'ivory')]


def edges():
    """Where the fields begin, in degrees clockwise from the top. SHOCK in violet with yellow letters has the bottom, 180, in its middle."""
    wide = (360 - THIN) / (len(FIELDS) - 1)
    widths = [THIN if f[0] == 'TOASTER' else wide for f in FIELDS]
    first = 180 - wide / 2 - sum(widths[:6])
    return [first + sum(widths[:k]) for k in range(len(FIELDS) + 1)]


def colour(c):
    return '#' + COLOUR.get(c, c)


def words_mask(words, w, h):
    f = ImageFont.truetype(FONT, 300)
    l, t, r, b = f.getbbox(words)
    mask = Image.new('L', (r - l, b - t))
    ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
    return mask.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)


class Tile:
    """A small drawing board, 1000 high and 1000 wide for every space it takes. Drawn twice as large."""

    def __init__(self, name, seed):
        self.name = name
        self.span = SPAN.get(name, (1, 1))
        self.size = S * self.span[0], S * self.span[1]
        self.k = 2 * S / 1000
        self.image = Image.new('RGB', (self.size[0] * 2, self.size[1] * 2), colour(name))
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c, turn=0):
        k = self.k
        mask = words_mask(words, width * k, height * k)
        if turn: mask = mask.rotate(turn, Image.BICUBIC, expand=True)
        w, h = mask.size
        self.image.paste(Image.new('RGB', mask.size, colour(c)), (int(x * k - w / 2), int(y * k - h / 2)), mask)

    def box(self, x0, y0, x1, y1, c, r=0):
        self.draw.rounded_rectangle([q * self.k for q in (x0, y0, x1, y1)], r * self.k, fill=colour(c))

    def oval(self, x, y, r, c, ry=None):
        ry = ry or r
        self.draw.ellipse([q * self.k for q in (x - r, y - ry, x + r, y + ry)], colour(c))

    def shape(self, points, c):
        self.draw.polygon([(x * self.k, y * self.k) for x, y in points], colour(c))

    def line(self, points, c, w):
        self.draw.line([(x * self.k, y * self.k) for x, y in points], colour(c), max(1, int(w * self.k)), joint='curve')


BOLT = [(.18, -.98), (-.56, .13), (-.08, .13), (-.3, .98), (.6, -.22), (.1, -.22), (.52, -.98)]


def star(x, y, r, q, n=5, turn=0):
    return [(x + (r if i % 2 == 0 else q) * sin(pi * i / n + turn), y - (r if i % 2 == 0 else q) * cos(pi * i / n + turn)) for i in range(2 * n)]


def wheel(t):
    """The front of the wheel, 4000 wide. Every field is a shock."""
    c, r, at = 2000, 1990, edges()
    ray = lambda a, d: (c + d * sin(radians(a)), c - d * cos(radians(a)))
    for k, (words, second, field, ink) in enumerate(FIELDS):
        a, b = at[k], at[k + 1]
        n = 24
        t.shape([(c, c)] + [ray(a + (b - a) * i / n, r + 20) for i in range(n + 1)], field)
    for k, (words, second, field, ink) in enumerate(FIELDS):
        a, b = at[k], at[k + 1]
        for w, q in ((34, 'navy'), (16, 'gold')): t.line([(c, c), ray(a, r + 20)], q, w)
    def along(words, m, near, far, share, ink, most):
        """Words from the rim to the middle. The letters get smaller with the field, and stand upright in both halves of the wheel."""
        outward = m % 360 < 180
        f = ImageFont.truetype(FONT, 300)
        wide = [f.getlength(w) for w in words]
        size = lambda d: min(most, share * d)
        # letters share the way so that each one is as wide as it is high there
        steps, total = [], 0
        for w in (wide if outward else wide[::-1]):
            steps.append(total)
            total += w
        place = lambda u: near * (far / near) ** (u / total)
        for w, u, step in zip(words if outward else words[::-1], wide if outward else wide[::-1], steps):
            if w == ' ': continue
            d0, d1 = place(step), place(step + u)
            x, y = ray(m, (d0 + d1) / 2)
            l, top, r_, b_ = f.getbbox(w)
            full = f.getbbox('H')
            high = size((d0 + d1) / 2) * (b_ - top) / (full[3] - full[1])
            t.text(x, y, w, (d1 - d0) * .93, high, ink, 90 - m if outward else 270 - m)

    for k, (words, second, field, ink) in enumerate(FIELDS):
        a, b = at[k], at[k + 1]
        m, side = (a + b) / 2, 1 if (a + b) / 2 % 360 < 180 else -1
        wide = 2 * sin(radians((b - a) / 2))
        if words == 'TOASTER': along(words, m, 1000, 1790, wide * .62, ink, 200)
        elif second:
            along(words, m - 4.6 * side, 760, 1800, wide * .47, ink, 330)
            along(second, m + 8.2 * side, 1000, 1760, wide * .19, ink, 150)
        else: along(words, m, 800 if words == 'SHOCK' else 640, 1800, wide * (.70 if words == 'SHOCK' else .58), ink, 520)
        if words == 'SHOCK':                                              # a bolt towards the hub
            x, y = ray(m, 600)
            g = radians(m)
            t.shape([(x + 105 * (p * cos(g) - q * sin(g)), y + 105 * (p * sin(g) + q * cos(g))) for p, q in BOLT], 'yellow' if ink != 'yellow' else 'ivory')
    d = t.draw
    for q, w, ink in ((r + 8, 70, 'navy'), (1905, 16, 'gold')):
        d.ellipse([(c - q) * t.k, (c - q) * t.k, (c + q) * t.k, (c + q) * t.k], outline=colour(ink), width=int(w * t.k))


def art(t):
    name, q = t.name, t.random.uniform
    if name == 'wheel': wheel(t)
    if name == 'sash':
        t.box(0, 0, 4000, 1000, 'pink')
        t.box(0, 60, 4000, 110, 'gold'); t.box(0, 890, 4000, 940, 'gold')
        t.text(2000, 500, 'MISS FORTUNE', 2900, 520, 'ivory')
        for x in (330, 3670): t.shape(star(x, 500, 190, 80), 'yellow')
    if name in ('wood', 'backsign'):
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name == 'backsign':
        t.box(60, 250, 940, 750, 'navy', 40); t.box(85, 275, 915, 725, 'ivory', 30)
        t.text(500, 400, 'BETTER LUCK', 720, 130, 'navy'); t.text(500, 595, 'NEXT WAVE', 720, 170, 'red')
    if name == 'eel':                                                     # the belly is at the bottom of the picture, the back at the top
        t.box(0, 0, 1000, 330, '15874c')
        t.shape([(0, 300)] + [(x, 330 + 34 * sin(tau * x / 250)) for x in range(0, 1001, 20)] + [(1000, 300)], '15874c')
        t.shape([(x, 690 + 30 * sin(tau * x / 500)) for x in range(0, 1001, 20)] + [(1000, 1000), (0, 1000)], 'c6d23a')
        t.shape([(x, 745 + 30 * sin(tau * x / 500)) for x in range(0, 1001, 20)] + [(1000, 1000), (0, 1000)], 'ffe06a')
        for x in range(0, 1000, 125): t.line([(x + 40, 800), (x + 40, 1000)], 'f0bf45', 10)
        for _ in range(26):
            x, y, r = q(40, 960), q(60, 600), q(16, 52)
            t.oval(x, y, r, '0f6f46', r * q(.7, 1.1))
            t.oval(x + r * .12, y - r * .1, r * .55, '2cc06e', r * .5)
    if name == 'eelhead':
        t.box(0, 0, 1000, 260, '15874c')
        for _ in range(46):
            x, y, r = q(0, 1000), q(0, 420), q(9, 30)
            t.oval(x, y, r, '0f6f46', r * .85)
            t.oval(x + r * .1, y - r * .1, r * .5, '2cc06e')
        for y, c in ((740, '7fc648'), (800, 'c6d23a'), (860, 'ffe06a')): t.box(0, y, 1000, 1000, c)
    if name == 'fin':
        t.box(0, 0, 1000, 240, 'ffc23a')
        t.box(0, 0, 1000, 80, 'fff0a8')
        for x in range(0, 1001, 100): t.line([(x, 1000), (x, 60)], 'd9541a', 22)
    if name == 'mouth': t.box(0, 0, 1000, 300, '3a0a24')
    if name == 'iris':
        for k in range(40):
            a = tau * k / 40
            t.line([(500, 500), (500 + 700 * cos(a), 500 + 700 * sin(a))], 'a56cf0' if k % 2 else '5a22ac', 14)
    if name == 'blond':
        for _ in range(60):
            x = q(0, 1000)
            t.line([(x + 18 * sin(y / 150 + x), y) for y in range(0, 1010, 20)], t.random.choice(['ffcf4a', 'cf7d10', 'ffdf7a', 'e08f14']), q(6, 22))
    if name == 'sequin':
        for j in range(26):
            for i in range(26):
                x, y = i * 40 + (20 if j % 2 else 0), j * 40
                t.oval(x, y, 23, t.random.choice(['b81a62', 'ff5aa2', 'e5307f', 'd0246f', 'ff8cc0', 'f0418e']))
                t.oval(x - 6, y - 7, 6, 'ffd0e4')
    if name == 'satin':
        for y in range(0, 1000, 250): t.box(0, y, 1000, y + 40, '6a35b8')
    if name.startswith('plume'):
        light, dark = {'plumepink': ('ffb0d2', 'e0407f'), 'plumewhite': ('ffffff', 'f3c6d4'), 'plumeviolet': ('bd94ff', '6a35b8')}[name]
        for _ in range(130):
            x, y = q(-60, 1000), q(-60, 1000)
            t.line([(x + 60 * u, y - 170 * u + 40 * u * u) for u in (0, .3, .6, 1)], light if t.random.random() < .55 else dark, q(5, 16))
    if name == 'stripe':
        for x in range(-1000, 1400, 500): t.shape([(x, 1000), (x + 1000, 0), (x + 1250, 0), (x + 250, 1000)], 'pink')
    if name == 'spiral':
        pts = []
        for i in range(400):
            a = tau * 3.2 * i / 400
            d = 480 * i / 400
            pts.append((500 + d * cos(a), 500 + d * sin(a)))
        for i in range(len(pts) - 1): t.line(pts[i:i + 2], 'violet', 34 + 34 * i / 400)
        for x, y in pts[::3]: t.oval(x, y, 24, 'violet')
        t.oval(500, 500, 60, 'violet')
    if name == 'hub':
        t.oval(500, 500, 500, 'b77a16'); t.shape(star(500, 500, 480, 300, 12), 'ffd257'); t.oval(500, 500, 300, 'violet')
        t.shape([(500 + 215 * a, 500 + 215 * b) for a, b in BOLT], 'yellow')
    if name == 'toast':
        t.box(0, 0, 1000, 1000, 'a8642c'); t.box(70, 70, 930, 930, 'e8b06a', 140)
        for _ in range(60): t.oval(q(120, 880), q(120, 880), q(5, 16), 'c98a48')
    if name == 'applause':
        t.box(35, 35, 965, 965, 'gold', 70); t.box(60, 60, 940, 940, 'navy', 55)
        t.text(500, 330, 'APPLAUSE', 800, 230, 'yellow'); t.text(500, 610, 'PLEASE', 520, 150, 'ivory')
        t.text(500, 815, '(WE MEAN IT)', 560, 80, 'ivory')
    if name == 'scream':
        t.box(35, 35, 965, 965, 'gold', 70); t.box(60, 60, 940, 940, 'red', 55)
        t.text(500, 440, 'SCREAM', 800, 380, 'ivory'); t.text(500, 780, 'NOW', 400, 170, 'yellow')
    if name == 'prize':
        t.box(35, 35, 965, 965, 'red', 60); t.box(62, 62, 938, 938, 'ivory', 45)
        t.text(500, 250, "TODAY'S PRIZE", 780, 140, 'navy'); t.text(500, 510, 'TOASTER', 780, 230, 'red')
        t.text(500, 780, 'NEVER BEEN WON', 740, 100, 'navy')
    if name == 'wetfloor':
        t.shape([(500, 90), (760, 520), (240, 520)], 'black'); t.shape([(500, 165), (700, 490), (300, 490)], 'yellow')
        t.shape([(500 + 130 * a, 372 + 118 * b) for a, b in BOLT], 'black')
        t.text(500, 650, 'WET FLOOR', 800, 150, 'black'); t.text(500, 845, 'GOOD.', 420, 130, 'red')
    if name == 'mat':                                                     # a round mat: contestants, please stand here
        t.oval(500, 500, 500, 'ivory'); t.oval(500, 500, 462, 'mat')
        for r in (415,): t.draw.arc([(500 - r) * t.k, (500 - r) * t.k, (500 + r) * t.k, (500 + r) * t.k], 200, 340, colour('6fd6ee'), int(14 * t.k))
        for s in (-1, 1): t.line([(500 - 170 * s, 330), (500 + 170 * s, 590)], 'red', 74)
        t.text(500, 710, 'STAND HERE', 640, 120, 'ivory'); t.text(500, 838, 'WHEN WET', 360, 78, 'navy')
    if name == 'real':
        t.box(30, 30, 970, 970, 'red', 60); t.box(60, 60, 940, 940, 'real', 45)
        t.text(500, 340, '100%', 700, 300, 'red'); t.text(500, 700, 'REAL HAIR', 780, 190, 'navy')


def finish(t, seed):
    """Brush marks, chips and sun. Returns colour and roughness/metal."""
    name, (w, h) = t.name, t.size
    rnd = np.random.RandomState(seed)
    kx, ky = t.span

    def noise(a, b):
        return np.asarray(Image.fromarray(rnd.normal(size=(max(1, int(b * ky)), max(1, int(a * kx)))).astype('f')).resize((w, h), Image.BICUBIC))
    a = np.asarray(t.image.resize((w, h), Image.LANCZOS)).astype('f')
    y = (np.linspace(0, 1, h)[:, None] * np.ones((1, w))).astype('f')
    broad, mid, small, fine, streak = noise(6, 6), noise(40, 40), noise(200, 200), noise(S, S), noise(120, 6)
    edge = np.exp(-np.minimum(y, 1 - y) * 24)
    rough = ROUGH.get(name, 130) + 8 * mid + 6 * broad
    if name in CLEAN:
        a = a * (1 + .012 * broad)[:, :, None]
    elif name in SKIN:                                                     # wet and smooth
        a = a * (1 + .045 * broad + .025 * mid + .012 * fine)[:, :, None]
    elif name in SOFT:
        a = a * (1 + .05 * broad + .03 * mid + .02 * fine)[:, :, None]
        if name in ('glove', 'black'): a = a * (1 + .02 * small)[:, :, None]
    else:
        sign = name in SIGNS
        drip = np.clip((streak * .51 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        shade = (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (0 if sign else 1)
        a = a * (1 + shade)[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + (0 if sign else edge * 1.05) - 1.45) * 4, 0, 1) * (.28 if sign else .7)
        if name not in ('dark', 'bulb'):
            under = np.array((168, 108, 64) if name in ('ivory', 'stripe') else (150, 86, 48))
            a = a + (under - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


if __name__ == '__main__':
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        if name == '-': continue
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)): sheet.paste(tile, (i % GRID * S, i // GRID * S))
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    paint.save(HERE + '/maps/Eel_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/Eel_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
