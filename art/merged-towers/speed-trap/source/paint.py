"""Paints the colour map (4096) and the roughness/metal map (2048) of the new parts: python paint.py

Needs Pillow and NumPy, and the pictures that mugshots.py takes. The recipe is the one of Whistler: hand painted, a bit worn, sun-bleached.
"""
import os
import random
from math import cos, hypot, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tiles import GRID, NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
FONTS = os.path.join(HOME, '..', '..', 'screens', 'fonts')
S = 4096 // GRID                       # one tile
B = S * 2                              # drawn twice as large
K = B / 1000                           # drawings use 0 to 1000

COLOUR = dict(
    navy='22384c', cream='f6e9c8', orange='f07f1e', teal='12938f', red='d8342a', yellow='f2b90f', gold='e2a42a', steel='a3b5b8', brass='d1913e',
    rub='17222d', wood='a86238', timber='efe3c6', white='fdf8ee', dark='0f1720', hivis='dbe224', check='f6e9c8', hazard='f2b90f', leather='7a3a26',
    waffle='dc9a4a', paper='fbf4e0', pinkpaper='f5a9a4', pencil='f5b31a', graphite='2b2f36', rubber='e8736c', mirror='2c8f95',
    dish='dfe6e6', sand='dcb87e', bulb='fff6cf', redlamp='ff3a24', bluelamp='2aa8ff', amber='ffb21c', board2='17a09a',
    vacant='22384c', ticket='fbf4e0', pad='22384c', limit='fdf8ee', speed='141c24', shame='d8342a', patrol='22384c', badge='e2a42a')
ROUGH = dict(navy=150, cream=140, orange=125, teal=125, red=135, yellow=125, gold=85, steel=95, brass=85, rub=185, wood=175, timber=175, white=110, dark=170,
             hivis=190, leather=165, waffle=200, paper=205, pinkpaper=205, pencil=110, graphite=120, rubber=190, mirror=28, dish=60, sand=230,
             bulb=90, redlamp=70, bluelamp=70, amber=70, board2=90, limit=110, speed=80, badge=80)
METAL = dict(steel=190, brass=175, gold=175, dish=215, mirror=150, badge=170)
CLEAN = {'mirror', 'bulb', 'redlamp', 'bluelamp', 'amber', 'speed', 'dish'}
PAPER = {'paper', 'pinkpaper', 'ticket', 'vacant'}
CLOTH = {'hivis', 'leather'}
SIGNS = {'pad', 'limit', 'shame', 'patrol', 'badge', 'check', 'hazard'}
# where the eyes are in the pictures of mugshots.py: left x, right x, y
EYES = {'kip': (216, 296, 260), 'coco': (225, 303, 261), 'finn': (223, 303, 258), 'luna': (217, 294, 258), 'bo': (225, 303, 262), 'june': (225, 303, 260)}


def colour(c):
    return '#' + COLOUR.get(c, c)


def font(size, name='BowlbyOne-Regular'):
    return ImageFont.truetype('%s/%s.ttf' % (FONTS, name), size)


class Tile:
    """A small drawing board with 0 to 1000 on both sides."""

    def __init__(self, name, seed):
        self.name = name
        self.image = Image.new('RGB', (B, B), colour(name) if name in COLOUR else '#ffffff')
        self.draw = ImageDraw.Draw(self.image)
        self.random = random.Random(seed)

    def text(self, x, y, words, width, height, c, face='BowlbyOne-Regular'):
        f = font(300, face)
        l, t, r, b = f.getbbox(words)
        mask = Image.new('L', (r - l, b - t))
        ImageDraw.Draw(mask).text((-l, -t), words, font=f, fill=255)
        w, h = int(width * K), int(height * K)
        self.image.paste(colour(c), (int(x * K - w / 2), int(y * K - h / 2), int(x * K - w / 2) + w, int(y * K - h / 2) + h), mask.resize((w, h), Image.LANCZOS))

    def box(self, x0, y0, x1, y1, c, r=0):
        self.draw.rounded_rectangle([q * K for q in (x0, y0, x1, y1)], r * K, fill=colour(c))

    def oval(self, x, y, r, c, ry=None):
        ry = ry or r
        self.draw.ellipse([q * K for q in (x - r, y - ry, x + r, y + ry)], colour(c))

    def shape(self, points, c):
        self.draw.polygon([(x * K, y * K) for x, y in points], colour(c))

    def line(self, points, c, w):
        self.draw.line([(x * K, y * K) for x, y in points], colour(c), max(1, int(w * K)), joint='curve')

    def frame(self, *rings):
        for inset, r, c in rings:
            self.box(inset, inset, 1000 - inset, 1000 - inset, c, r)

    def cross(self, x, y, r, c, w):
        """A cross made in a hurry with a very big pencil."""
        self.line([(x - r, y - r * .9), (x + r * 1.1, y + r)], c, w)
        self.line([(x + r * 1.15, y - r), (x - r * .9, y + r * 1.1)], c, w)


def star(x, y, r, q, n=5, turn=0):
    return [(x + (r if i % 2 == 0 else q) * sin(pi * i / n + turn), y - (r if i % 2 == 0 else q) * cos(pi * i / n + turn)) for i in range(2 * n)]


def mugshot(t, look, tilt, half=False):
    """An instant photo: height chart, a surfer who blinked, and the stamp."""
    person = Image.open('%s/work/mug-%s.png' % (HOME, look)).convert('RGBA')
    big = person.resize((1024, 1024), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    left, right, y = EYES[look]
    cheek = np.asarray(big)[2 * (y + 56):2 * (y + 66), 2 * (left - 36):2 * (left - 26), :3]
    skin = tuple(int(q) for q in np.median(cheek.reshape(-1, 3), axis=0))
    for k, x in enumerate((left, right)):
        dark = tuple(int(q * .74) for q in skin)
        cx, cy = 2 * x, 2 * y
        rx, ry = 72, 84
        lid = -8 if half and k else 62                                     # how far the lid comes down
        if half and k:
            clip = Image.new('L', big.size)
            ImageDraw.Draw(clip).rectangle([cx - rx - 8, cy - ry - 8, cx + rx + 8, cy + lid], fill=255)
            ring = Image.new('L', big.size)
            ImageDraw.Draw(ring).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
            both = Image.fromarray(np.minimum(np.asarray(clip), np.asarray(ring)))
            big.paste(Image.new('RGBA', big.size, skin + (255,)), (0, 0), both)
            d = ImageDraw.Draw(big)
            d.line([(cx - rx * .98, cy + lid), (cx + rx * .98, cy + lid)], (38, 24, 22), 11)
            continue
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=dark)
        d.ellipse([cx - rx + 3, cy - ry + 9, cx + rx - 3, cy + ry - 2], fill=skin)
        sag = [(cx + rx * .97 * cos(a), cy + 16 + 46 * sin(a)) for a in [pi * i / 24 for i in range(25)]]
        d.line(sag, (38, 24, 22), 13, joint='curve')
        for a in (.12, .3, .5, .7, .88):                                   # lashes point down
            px, py = cx + rx * .97 * cos(pi * a), cy + 16 + 46 * sin(pi * a)
            d.line([(px, py), (px + 22 * cos(pi * a), py + 24)], (38, 24, 22), 8)
    big = big.rotate(tilt, Image.BICUBIC, center=(512, 760))
    t.frame((0, 0, 'ddd2b4'), (6, 14, 'fffaf0'))
    x0, y0, x1, y1 = 60, 60, 940, 780
    chart = Image.new('RGB', (int((x1 - x0) * K), int((y1 - y0) * K)), '#8fc9cf')
    c = ImageDraw.Draw(chart)
    w, h = chart.size
    for i in range(9):
        c.line([(0, h * i / 8), (w, h * i / 8)], '#5fa3ad', int((9 if i % 2 == 0 else 4) * K))
    zoom = 1.12
    p = big.resize((int(w * zoom), int(w * zoom)), Image.LANCZOS)
    at = (int(w / 2 - p.size[0] / 2), int(h * (1.0 if look not in ('june', 'finn', 'coco') else 1.02) - p.size[1] * .80))
    shadow = Image.new('RGBA', p.size, (24, 60, 74, 255))
    chart.paste(shadow, (at[0] + int(22 * K), at[1] + int(8 * K)), p.getchannel('A').point(lambda q: q * .55))
    chart.paste(p, at, p)
    a = np.asarray(chart).astype('f')                                      # caught in the flash: hot in the middle, dark in the corners
    yy, xx = np.indices(a.shape[:2])
    r = np.hypot(xx / w - .46, yy / h - .42)[:, :, None]
    a = a * (1.16 - .55 * np.clip(r - .15, 0, 1)) + 10
    t.image.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (int(x0 * K), int(y0 * K)))
    stamp = Image.new('RGBA', (int(760 * K), int(170 * K)))
    s = ImageDraw.Draw(stamp)
    f = font(int(122 * K))
    l, tt, rr, bb = f.getbbox('BLINKED!')
    s.text(((stamp.size[0] - rr + l) / 2 - l, (stamp.size[1] - bb + tt) / 2 - tt), 'BLINKED!', font=f, fill=(214, 40, 30, 255))
    stamp = stamp.rotate(3.5, Image.BICUBIC, expand=True)
    t.image.paste(stamp, (int(500 * K - stamp.size[0] / 2), int(880 * K - stamp.size[1] / 2)), stamp)


def art(t):
    name, q = t.name, t.random.uniform
    if name in ('timber', 'wood'):
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['e7d9b8', 'f5ead0', 'dccca6'] if name == 'timber' else ['9c4823', 'b76233', 'c8773e']), t.random.randint(2, 8))
    if name == 'check':
        for a in range(8):
            for b in range(2):
                if (a + b) % 2: t.box(a * 125, b * 500, a * 125 + 125, b * 500 + 500, 'navy')
    if name == 'hazard':
        for x in range(-1000, 1400, 250): t.shape([(x, 1000), (x + 1000, 0), (x + 1125, 0), (x + 125, 1000)], 'rub')
    if name == 'hivis':                                                      # reflecting bands around the vest
        for y in (330, 640):
            t.box(0, y - 74, 1000, y + 74, 'orange')
            t.box(0, y - 46, 1000, y + 46, 'eef1ee')
            for x in range(0, 1000, 26): t.line([(x, y - 46), (x + 26, y + 46)], 'cfd6d6', 3)
        t.box(0, 0, 1000, 26, 'orange')
        t.box(0, 962, 1000, 1000, 'orange')
    if name == 'waffle':
        for x in range(-1000, 2000, 125):
            t.line([(x, 0), (x + 1000, 1000)], 'a9682a', 20)
            t.line([(x + 1000, 0), (x, 1000)], 'a9682a', 20)
            t.line([(x + 14, 0), (x + 1014, 1000)], 'f0ba6c', 8)
    if name in ('paper', 'pinkpaper'):
        for y in range(130, 900, 95): t.line([(120, y), (q(560, 880), y)], 'b9ae97' if name == 'paper' else 'cf7770', 15)
    if name == 'board2':
        t.box(420, 0, 580, 1000, 'cream')
        t.box(470, 0, 530, 1000, 'orange')
    if name == 'mirror':                                                     # the beach in his glasses: sky, sea, sand, and somebody who is running
        t.box(0, 0, 1000, 470, '9fe0e6'); t.box(0, 470, 1000, 640, '1d8f98'); t.box(0, 640, 1000, 1000, 'efc98a')
        t.shape([(0, 260), (300, 0), (520, 0), (0, 470)], 'e9fbfb'); t.shape([(640, 0), (720, 0), (0, 640), (0, 560)], 'd4f4f4')
    if name == 'dish':
        for k in range(48):
            a = tau * k / 48
            t.shape([(500, 500), (500 + 720 * cos(a), 500 + 720 * sin(a)), (500 + 720 * cos(a + .065), 500 + 720 * sin(a + .065))], 'a3b0b3')
    if name.startswith('mug_'):
        look = name[4:]
        mugshot(t, look, dict(kip=5, coco=-6, finn=3, luna=-8, bo=7, june=-3)[look], half=look in ('bo', 'finn'))
    if name == 'vacant':                                                       # the last space on the wall
        t.frame((0, 0, 'navy'), (40, 40, 'cream'), (62, 30, 'navy'))
        t.oval(500, 400, 170, '35536d'); t.box(250, 560, 750, 790, '35536d', 110)
        t.text(500, 440, '?', 190, 300, 'yellow'); t.text(500, 855, 'YOU?', 420, 105, 'cream')
    if name == 'ticket':
        t.box(0, 0, 1000, 215, 'red'); t.text(500, 108, 'TICKET', 800, 140, 'cream')
        for y, words, w in ((330, 'RUNNING', 560), (490, 'BLINKING', 580)):
            t.box(80, y - 58, 196, y + 58, 'navy', 14); t.box(96, y - 42, 180, y + 42, 'paper', 6)
            t.text(260 + w / 2, y, words, w, 92, 'navy')
        t.cross(140, 330, 62, 'red', 30); t.cross(142, 488, 66, 'red', 30)
        t.line([(70, 590), (930, 590)], 'navy', 10)
        t.text(265, 680, 'FINE:', 350, 88, 'navy'); t.text(500, 805, '1 ICE CREAM', 820, 105, 'red')
        # signed with a flipper
        t.line([(520 + 40 * k, 690 + (-34 if k % 2 else 30) * (1 - k / 14)) for k in range(10)], '2a5fa8', 15)
        t.text(500, 930, 'NO EXCUSES', 520, 62, 'navy')
    if name == 'pad':                                                        # the back of his clipboard
        t.frame((0, 0, 'rub'), (24, 40, 'navy'))
        for k in range(8):
            for j in range(2):
                for y in (60, 840):
                    if (k + j) % 2: t.box(60 + k * 110, y + j * 50, 170 + k * 110, y + j * 50 + 50, 'cream')
        t.text(500, 310, 'BEACH', 760, 190, 'cream'); t.text(500, 520, 'POLICE', 820, 190, 'yellow')
        t.text(500, 715, 'VERY OFFICIAL', 760, 90, 'cream')
    if name == 'limit':
        t.oval(500, 500, 500, 'rub'); t.oval(500, 500, 484, 'white'); t.oval(500, 500, 462, 'red'); t.oval(500, 500, 338, 'white')
        t.text(500, 500, '3', 300, 430, 'navy')
    if name == 'speed':
        t.text(500, 130, 'YOUR SPEED', 860, 130, 'cream')
        t.box(60, 235, 940, 940, '07090c', 30)
        for x in range(95, 930, 46):                                          # unlit lamps
            for y in range(268, 930, 46): t.oval(x, y, 15, '1c2126')
        digit = ['...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.']
        face = ['.#####.', '#.....#', '#.#.#.#', '#.....#', '#.###.#', '##...##', '.#####.']
        for rows, x0, y0, c in ((digit, 141, 452 - 46 * 2, 'ffb21c'), (face, 141 + 46 * 8, 452 - 46 * 2, 'ff3a24')):
            for j, row in enumerate(rows):
                for i, on in enumerate(row):
                    if on == '#': t.oval(x0 + i * 46 * (1.35 if rows is digit else 1) - (0 if rows is digit else -30), y0 + j * 62, 25, c)
    if name == 'shame':                                                      # two lines: the title above the photos and the plate on the back
        t.box(0, 0, 1000, 500, 'red'); t.text(500, 255, 'WALL OF SHAME', 940, 330, 'cream')
        t.box(0, 500, 1000, 1000, 'navy'); t.text(500, 750, 'I NEVER BLINK', 930, 300, 'yellow')
    if name == 'patrol':
        t.box(0, 0, 1000, 1000, 'navy'); t.text(500, 285, 'BEACH', 840, 330, 'cream'); t.text(500, 715, 'PATROL', 900, 330, 'yellow')
    if name == 'badge':
        t.oval(500, 500, 500, 'b77a16'); t.shape(star(500, 500, 490, 300, 7), 'ffd257'); t.oval(500, 500, 285, 'navy')
        for k in range(8):                                                   # their emblem, the life ring
            t.draw.pieslice([p * K for p in (270, 270, 730, 730)], k * 45 - 22.5, k * 45 + 22.5, fill=colour('red' if k % 2 else 'white'))
        t.oval(500, 500, 118, 'navy'); t.shape(star(500, 505, 100, 42), 'ffd257')


def finish(t, seed):
    """Brush marks, chips, sun and sand. Returns colour and roughness/metal."""
    name = t.name
    rnd = np.random.RandomState(seed)

    def noise(w, h):
        return np.array(Image.fromarray(rnd.normal(size=(h, w)).astype('f')).resize((S, S), Image.BICUBIC))
    a = np.asarray(t.image.resize((S, S), Image.LANCZOS)).astype('f')
    y = np.linspace(0, 1, S)[:, None] * np.ones((1, S))
    broad, mid, small, fine, streak = noise(8, 8), noise(60, 60), noise(400, 400), noise(S, S), noise(225, 8)
    border = np.minimum(y, 1 - y)
    edge = np.exp(-border * 24)
    rough = ROUGH.get(name, 130) + 8 * mid + 6 * broad
    if name in CLEAN or name.startswith('mug_'):
        a = a * (1 + .012 * broad)[:, :, None]
    elif name in PAPER:
        a = a * (1 + .02 * broad + .015 * mid + .012 * fine)[:, :, None]
    elif name in CLOTH:
        x = np.linspace(0, 1, S)[None, :] * np.ones((S, 1))
        a = a * (1 + .028 * np.sin(x * S * .95) * np.sin(y * S * .95) + .03 * fine + .05 * broad + .04 * mid)[:, :, None]
        if name == 'leather':                                                 # pebbles, like on an old camera
            a = a * (1 + .10 * np.clip(noise(190, 190), -1.4, 1.4) + .05 * small)[:, :, None]
        for _ in range(0 if name == 'leather' else 16):                                               # creases
            cx, cy, length, ang = rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(.1, .32), rnd.uniform(-.5, .5)
            u = (x - cx) * cos(ang) + (y - cy) * sin(ang)
            v = -(x - cx) * sin(ang) + (y - cy) * cos(ang)
            on = np.clip(1 - (u / length) ** 2, 0, 1)
            a = a * (1 - .2 * on * np.exp(-(v / .011) ** 2) + .1 * on * np.exp(-((v + .02) / .013) ** 2))[:, :, None]
    else:
        drip = np.clip((streak * .51 + noise(60, 3) * .48 + mid * .1 + .2) * np.exp(-y * 3), 0, 1)
        sign = name in SIGNS
        a = a * (1 + (.036 * broad + .03 * mid + .03 * small + .02 * fine + .03 * streak) * (.6 if sign else 1) - (.18 * edge + .16 * drip) * (.35 if sign else 1))[:, :, None]
        wear = small * .46 + fine * .18 + mid * .40 + broad * .18
        chips = np.clip((wear + edge * 1.05 - 1.45) * 4, 0, 1) * (.35 if sign else .7)
        under = np.array((168, 108, 64) if name in ('timber', 'cream', 'hazard') else (150, 86, 48))
        if name not in ('waffle', 'rubber', 'graphite', 'sand', 'rub', 'dark'):
            a += (under - a) * chips[:, :, None]
            rough = rough + 45 * chips
    o = np.stack([255 + 0 * y, rough + fine * 4, METAL.get(name, 0) + 0 * y], 2)
    return [Image.fromarray(np.clip(q, 0, 255).astype('uint8')) for q in (a, o)]


if __name__ == '__main__':
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), finish(t, 900 + i)):
            sheet.paste(tile, (i % GRID * S, i // GRID * S))
    os.makedirs(HERE + '/maps', exist_ok=True)
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/SpeedTrap_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/SpeedTrap_ORM.png')
    paint.resize((1600, 1600), Image.LANCZOS).save(HOME + '/work/atlas.png')
