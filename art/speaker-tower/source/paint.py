"""Paints Max's color map and his roughness/metal map, in the same worn enamel as the other towers: python paint.py
Needs Pillow and NumPy. The lettering is the game's own font."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, random, os, sys
from math import *
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from tiles import *
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); K = 2
pal = dict(suit='78a4f2', suitdark='2c4f9e', suitgold='f0ac1c', suitstripe='6d9aee', lining='f07a24', walnut='7a4122', walnutdark='4a2413', handwood='c98a4e', cream='fff0cf', navy='1d3049', rub='141f2b', steel='9fb7b9', gold='f2a600', orange='ff8420', coral='f0502e', teal='109d9e',
           cone='26303c', goldcone='f5b21e', haircloth='1a1d29', face='eeb57c', white='fffaf0', paper='fffbee', yellow='ffc81e', deck='b9713a', glow='ffe9a0', bulb='fff2c4', lipgloss='e2432f', mouth='4a1420', foamblue='2f6fe0', foamorange='ff7a1c', reelwood='d69a5c', cable='ff7d14')
rough = dict(towel=235, suit=205, suitdark=150, suitgold=78, suitstripe=205, lining=95, walnut=70, walnutdark=95, handwood=110, cream=190, navy=109, rub=185, steel=83, gold=72, orange=130, coral=120, teal=150, cone=190, goldcone=66, haircloth=200, face=205, white=55, paper=230, yellow=110, deck=120, lipgloss=60, mouth=120, foamblue=235, foamorange=235, reelwood=190, cable=140)
metal = dict(steel=205, gold=190, goldcone=195, navy=70, suitgold=150)
soft_ = {'suit', 'suitdark', 'suitgold', 'suitstripe', 'lining', 'cream', 'haircloth', 'face', 'white', 'paper', 'glow', 'bulb', 'lipgloss', 'mouth', 'foamblue', 'foamorange', 'plate', 'panel', 'deckfront', 'dicefur', 'label', 'badge', 'onair', 'towel', 'cone', 'rub'}
LINES = dict(Nobody=("YOU'RE", 'DOING', 'GREAT,', 'MAX.'), Riptide=("YOU'RE NOT", 'LEAKING.', "YOU'RE", 'GENEROUS.'), BrainFreeze=('YOU ARE NOT', 'A FREEZER.', 'YOU ARE', 'A WINNER.'), Gusto=('BE YOUR', 'OWN', 'BIGGEST', 'FAN.'), Livewire=("YOU'RE", 'ELECTRIFYING.', 'PLEASE', 'STAND BACK.'),
             BigPhony=('BE', 'YOURSELF.'), Gurgle=('LET IT', 'ALL GO.'), Kicker=('THAT', 'WAS', 'A TEN.'), Glare=('I SEE', 'YOU TOO.'), Whistler=('YOU', 'MAY', 'RUN.'))
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, t): return '%02x%02x%02x' % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def paint(name):
    i = ALL.index(name); _, _, W, H = REG[name]; R = random.Random(23 + i); rs = np.random.RandomState(207 + i); C = lambda c: '#' + pal.get(c, c)
    noise = lambda w, h: np.array(Image.fromarray(rs.normal(size=(h, w)).astype('f')).resize((W, H), Image.Resampling.BICUBIC))
    Yy, Xx = np.indices((H, W)); Yy = Yy / H; Xx = Xx / W; im = Image.new('RGB', (W * K, H * K), C(name if name in pal else 'navy')); d = ImageDraw.Draw(im); k_ = W * K / 1000; top = 1000 * H / W      # drawing counts in thousandths of the width

    def text(x, y, t, w, h, c, turn=0, im_=None):
        f = ImageFont.truetype(FONT, 300); l, tt, r, b = f.getbbox(t); g = Image.new('L', (r - l, b - tt)); ImageDraw.Draw(g).text((-l, -tt), t, font=f, fill=255)
        s = min(w / (r - l), h / (b - tt)); g = g.resize((max(1, int((r - l) * s * k_)), max(1, int((b - tt) * s * k_))), Image.Resampling.LANCZOS).rotate(turn, Image.Resampling.BICUBIC, expand=True); im.paste(C(c), (int(x * k_ - g.width / 2), int(y * k_ - g.height / 2)), g)
    def oval(x, y, r, c, ry=None): ry = ry or r; d.ellipse([q * k_ for q in (x - r, y - ry, x + r, y + ry)], C(c))
    def poly(p, c): d.polygon([(a * k_, b * k_) for a, b in p], C(c))
    def rr(a, b, c, e, r, col): d.rounded_rectangle([q * k_ for q in (a, b, c, e)], r * k_, fill=C(col))
    def line(p, c, w): d.line([(a * k_, b * k_) for a, b in p], C(c), max(1, int(w * k_)), joint='curve')
    def star(x, y, r, c, k=5, q=.45, t=0): poly([(x + (r if j % 2 == 0 else r * q) * sin(pi * j / k + t), y - (r if j % 2 == 0 else r * q) * cos(pi * j / k + t)) for j in range(2 * k)], c)
    def framed(c0, c1, c2):
        for a, b, c in [(8, 84, c0), (24, 74, c1), (46, 58, c2)]: rr(a, a, 1000 - a, 1000 - a, b, c)
    def dashes(p, c, w, on=16, off=12):
        for a, b in zip(p, p[1:]):
            L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / (on + off)))
            for q in range(n): s = q / n; e = s + on / (on + off) / n; line([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s), (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e)], c, w)
    quilt = name in ('suit', 'suitgold', 'suitstripe')
    if name in ('walnut', 'walnutdark', 'handwood', 'deck', 'reelwood'):
        base = pal[name]; tones = [mixc(base, '2a0f04', .35), mixc(base, '2a0f04', .18), mixc(base, 'ffc27a', .22), mixc(base, 'ffc27a', .12)]
        if name == 'handwood': tones = [mixc(base, '7a4a22', .16), mixc(base, 'ffd9a8', .20), mixc(base, 'ffd9a8', .10)]
        for _ in range(45 if name == 'handwood' else 110):
            x = R.uniform(0, 1000); ph = R.random() * 8; amp = R.uniform(4, 16); line([(x + amp * sin(y / 150 + ph) + 5 * sin(y / 47 + ph), y) for y in range(-10, 1020, 12)], R.choice(tones), R.uniform(2, 10))
        if name == 'walnut':                        # a few cathedral arches, like good veneer
            for x in (R.uniform(180, 330), R.uniform(640, 820)):
                y0 = R.uniform(120, 420)
                for j in range(9): a = 20 + j * 17; line([(x + a * sin(t), y0 + 900 - (780 - j * 38) * cos(t) ** .8 if cos(t) > 0 else y0 + 900) for t in np.linspace(-1.5, 1.5, 25)], tones[j % 2], 6)
        if name in ('deck', 'reelwood'):
            for x in range(0, 1001, 125 if name == 'deck' else 200): line([(x, 0), (x, 1000)], mixc(base, '1a0a02', .6), 9); line([(x + 9, 0), (x + 9, 1000)], mixc(base, 'ffd9a0', .35), 4)
    if name == 'suitdark':
        for _ in range(500): x, y = R.uniform(0, 1000), R.uniform(0, 1000); line([(x, y), (x + R.uniform(-5, 5), y + R.uniform(14, 40))], R.choice(['294a96', '3156a8', '26458c']), 5)
    if name == 'suitstripe':
        for x in range(50, 1000, 100): line([(x, 0), (x, 1000)], '3e66b8', 24); line([(x, 0), (x, 1000)], 'ffe07a', 11)
    if name == 'lining':                             # orange satin with big paisley drops
        for a in range(5):
            for b in range(5):
                x, y = a * 220 + (b % 2) * 110 + 10, b * 220 + 50; t = R.uniform(0, 6.3); q = lambda r, z: [(x + r * (cos(s) * (1 + .0 * z)) + (z if s < 1.2 else 0) * 0, y + r * sin(s)) for s in np.linspace(0, tau, 20)]
                for r, c in ((62, 'ffb14a'), (44, 'c94a12'), (24, 'ffd98a')): poly([(x + r * (1 - .55 * (1 - cos(s)) / 2) * cos(s + t) + r * .7 * cos(t) * max(0, cos(s)) ** 3, y + r * (1 - .55 * (1 - cos(s)) / 2) * sin(s + t) + r * .7 * sin(t) * max(0, cos(s)) ** 3) for s in np.linspace(0, tau, 26)], c)
        for a in range(6):
            for b in range(5): oval(a * 220 + (b % 2) * 110 - 100, b * 220 + 50, 13, 'ffd98a')
    if name in ('cone', 'goldcone'):                 # v runs from the rim to the middle
        for j in range(0, 1000, 62): line([(0, j), (1000, j)], mixc(pal[name], '000000' if name == 'cone' else '8a4a00', .35), 22); line([(0, j + 24), (1000, j + 24)], mixc(pal[name], 'ffffff', .16), 9)
    if name in ('haircloth', 'face'):                # speaker cloth: a coarse weave
        a, b = (('151826', '242a3d') if name == 'haircloth' else ('dca068', 'f8c994'))
        st = 25 if name == 'haircloth' else 20
        for j in range(0, 1000, st):
            for q in range(0, 1000, st): (rr(q + 2, j + 5, q + st - 1, j + st - 5, 5, b) if (q // st + j // st) % 2 else rr(q + 5, j + 2, q + st - 5, j + st - 1, 5, a if (q // st) % 3 else mixc(a, b, .5)))
    if name == 'cable':
        for j in range(-20, 60): line([(0, j * 40), (1000, j * 40 - 400)], 'c95606', 9)
    if name == 'paper':
        for j in range(120, 1000, 96): line([(0, j), (1000, j)], 'dfe3ea', 4)
    if name in ('foamblue', 'foamorange'):
        for _ in range(900): oval(R.uniform(0, 1000), R.uniform(0, 1000), R.uniform(2, 7), mixc(pal[name], '000000', .16) if R.random() < .6 else mixc(pal[name], 'ffffff', .2))
    if name == 'dicefur':
        rr(0, 0, 1000, 1000, 0, 'e8318a')
        for _ in range(3800): x, y = R.uniform(0, 1000), R.uniform(0, 1000); a = R.uniform(0, tau); l = R.uniform(16, 42); line([(x, y), (x + l * cos(a), y + l * sin(a))], R.choice(['ff5aa8', 'd62478', 'ff7dbd', 'f03e95', 'c01c68']), 6)
    if name == 'plate':
        framed('navy', 'cream', '4f7fdc'); text(500, 350, '10', 600, 430, 'cream'); rr(80, 640, 920, 900, 30, 'navy'); text(500, 770, 'MAX VOLUME', 770, 150, 'yellow')
        for x in (92, 908):
            for y in (92, 908): oval(x, y, 21, 'navy'); oval(x, y, 14, 'steel')
    if name == 'panel':                              # three knobs sit on it: x 200, 500, 800
        rr(0, 0, 1000, 1000, 0, 'navy'); rr(22, 22, 978, 978, 40, 'c9a04a'); rr(40, 40, 960, 960, 34, '16283f')
        for x, t in ((200, 'BASS'), (500, 'TREBLE'), (800, 'EGO')):
            for j in range(11): a = radians(-130 + 26 * j); line([(x + r * sin(a), 430 - r * 1.0 * cos(a) * 1.9) for r in (118, 140)], 'coral' if j > 8 else 'cream', 12)
            text(x, 850, t, 240, 130, 'yellow' if t == 'EGO' else 'cream')
    if name == 'deckfront':                          # the tape deck: a window with a cassette, keys below
        rr(0, 0, 1000, 1000, 0, 'c9a04a'); rr(26, 26, 974, 974, 40, '16283f'); rr(70, 80, 930, 700, 40, 'steel'); rr(88, 98, 912, 682, 30, '0c1624'); text(500, 172, 'SIDE B', 420, 76, 'yellow'); rr(110, 590, 890, 662, 16, 'coral'); text(500, 626, 'NOW: MORE ME', 560, 50, 'cream')
    if name == 'label':                              # front of the cassette, 1000 x 640 of it
        rr(0, 0, 1000, 1000, 0, '26364c'); rr(60, 60, 940, 760, 50, 'cream'); rr(60, 60, 940, 330, 50, '4f7fdc'); rr(60, 250, 940, 330, 0, '4f7fdc'); text(500, 195, 'MOTIVATION', 800, 170, 'cream'); rr(60, 345, 940, 372, 0, 'orange'); rr(60, 390, 940, 408, 0, 'coral')
        rr(200, 440, 800, 640, 100, '16283f'); text(500, 705, 'VOL. 1', 330, 76, 'coral'); poly([(210, 1000), (260, 830), (740, 830), (790, 1000)], '182536')
        for x in (90, 910): oval(x, 900, 26, 'steel')
    if name == 'badge':
        rr(0, 0, 1000, 1000, 90, 'coral'); rr(50, 380, 950, 860, 20, 'white'); text(500, 200, 'HELLO', 700, 210, 'cream'); text(500, 540, 'YOU ARE', 760, 170, 'navy'); text(500, 745, 'GREAT', 760, 170, 'navy')
    if name == 'onair':
        rr(0, 0, 1000, 1000, 0, 'e01812'); text(500, 500, 'ON AIR', 900, 640, 'fff8dc')
    if name == 'towel':                              # the sweatband: thick white towelling with one stripe in his powder blue
        rr(0, 0, 1000, 1000, 0, 'fffaf0'); d.rectangle([0, 350 * k_, 1000 * k_, 650 * k_], C('4f86ee'))
        for _ in range(6500): x, y = R.uniform(0, 1000), R.uniform(0, 1000); blue = 350 < y < 650; line([(x - 6, y), (x, y + 9), (x + 6, y)], R.choice(['3a70da', '6d9df6', '4a80e8'] if blue else ['e6ddca', 'ffffff', 'f3ebda']), 5)
    if name.startswith('sheet'):
        rr(0, 0, 1000, top, 0, 'paper'); t = name[5:]; L = LINES[t]; ink = '1d3049'; red = 'e2432f'; area = (70, 610) if len(L) > 2 else (120, 560); h = (area[1] - area[0]) / len(L)
        for j, s in enumerate(L): text(500, area[0] + h * (j + .5), s, 860, h * .74, red if j == len(L) - 1 else ink, R.uniform(-1.6, 1.6))
        y = 850; line([(140, 655 + 4), (860, 655 - 8)], red, 14)
        def arrow(p, c, w): line(p, c, w); a = atan2(p[-1][1] - p[-2][1], p[-1][0] - p[-2][0]); x_, y_ = p[-1]; line([(x_ - 44 * cos(a - .6), y_ - 44 * sin(a - .6)), (x_, y_), (x_ - 44 * cos(a + .6), y_ - 44 * sin(a + .6))], c, w)
        w = 15
        if t == 'Nobody':
            star(500, y + 20, 190, ink); star(500, y + 20, 160, 'yellow'); [line([(500 + r * sin(a), y + 10 + r * cos(a)) for r in (215, 262)], red, w) for a in np.linspace(.4, 5.9, 9)]; line([(500 + 60 * sin(a), y + 20 + 50 * cos(a)) for a in np.linspace(-1.1, 1.1, 9)], ink, w); [oval(x, y, 13, ink) for x in (465, 535)]
        if t == 'Riptide':
            for x, s in ((330, .7), (500, 1), (670, .7)): poly([(x + 88 * s * sin(a) * (1 if cos(a) < 0 else (1 - cos(a)) ** .7), y + 30 - 120 * s * cos(a) - (60 * s if cos(a) > .9 else 0)) for a in np.linspace(0, tau, 40)], '2f80d8')
            line([(500 + 40 * sin(a), y + 50 + 34 * cos(a)) for a in np.linspace(-1.1, 1.1, 9)], 'white', 12)
        if t == 'BrainFreeze':
            rr(380, 890, 620, 940, 10, ink); rr(470, 830, 530, 900, 0, ink); poly([(360, 700), (640, 700), (600, 830), (540, 862), (460, 862), (400, 830)], 'yellow'); line([(360, 730), (290, 740), (320, 810), (400, 820)], ink, w); line([(640, 730), (710, 740), (680, 810), (600, 820)], ink, w); text(500, 768, '1', 90, 90, ink)
        if t == 'Gusto':
            for a in np.linspace(0, tau, 6)[:-1]: poly([(500, y), (500 + 180 * cos(a), y + 180 * sin(a)), (500 + 190 * cos(a + .5), y + 190 * sin(a + .5)), (500 + 120 * cos(a + .8), y + 120 * sin(a + .8))], 'teal')
            oval(500, y, 44, red); line([(500 + 222 * cos(a), y + 222 * sin(a)) for a in np.linspace(0, tau, 40)], ink, w)
        if t == 'Livewire': poly([(560, 680), (380, 880), (480, 880), (430, 1050), (640, 830), (530, 830), (610, 680)], ink); poly([(558, 700), (410, 866), (505, 866), (462, 1000), (608, 844), (505, 844), (588, 700)], 'yellow')
        if t == 'BigPhony':
            oval(500, y, 165, ink); oval(500, y, 148, 'f3a6c0'); [(oval(x, y - 30, 44, ink), oval(x, y - 30, 32, 'white'), oval(x + 6, y - 26, 15, ink)) for x in (430, 570)]; line([(500 + 80 * sin(a), y + 36 + 56 * cos(a)) for a in np.linspace(-1.2, 1.2, 9)], ink, w); arrow([(800, 720), (740, 800), (690, 840)], red, w)
        if t == 'Gurgle': line([(500 + (200 - a * 9.5) * cos(a), y + (150 - a * 7) * sin(a)) for a in np.linspace(0, 20, 120)], '6d3f9c', 26); arrow([(500, 655), (500, 700), (500, 790)], red, w)
        if t == 'Kicker':
            for x, s in ((300, .72), (500, 1), (700, .72)): rr(x - 95 * s, y - 120 * s, x + 95 * s, y + 120 * s, 20, ink); rr(x - 82 * s, y - 107 * s, x + 82 * s, y + 107 * s, 14, 'cream'); text(x, y, '10', 130 * s, 120 * s, red)
        if t == 'Glare': poly([(500 + 240 * cos(a), y + 130 * sin(a) * abs(sin(a)) ** .2) for a in np.linspace(0, tau, 50)], ink); poly([(500 + 215 * cos(a), y + 112 * sin(a) * abs(sin(a)) ** .2) for a in np.linspace(0, tau, 50)], 'white'); oval(500, y, 92, 'f2a600'); oval(500, y, 44, ink); oval(480, y - 26, 16, 'white'); [line([(500 + 240 * sin(a), y - 100 - 50 * cos(a)), (500 + 320 * sin(a), y - 120 - 90 * cos(a))], ink, w) for a in (-.6, -.2, .2, .6)]
        if t == 'Whistler':
            oval(520, 730, 46, ink); line([(505, 770), (470, 880)], ink, 34); line([(470, 880), (560, 930), (530, 1040)], ink, 28); line([(470, 880), (420, 960), (320, 950)], ink, 28); line([(500, 790), (590, 840), (650, 790)], ink, 22); line([(495, 790), (410, 800), (370, 870)], ink, 22); [line([(x0, y0), (x0 + 110, y0 - 4)], red, w) for x0, y0 in ((190, 760), (160, 830), (150, 900))]
        for x in (330, 670): oval(x, 24, 13, 'c9c2ae')
    if name == 'dial':                               # the round dial sits in the upper 1000 x 1000
        rr(0, 0, 1000, top, 0, '16283f'); oval(500, 500, 490, 'c9a04a'); oval(500, 500, 462, '16283f'); oval(500, 500, 440, 'fff0cf')
        for j in range(11):
            a = radians(-100 + 20 * j); line([(500 + r * sin(a), 500 - r * cos(a)) for r in (398, 436)], 'coral' if j > 8 else ink_, 24)
            if j < 10: text(500 + 340 * sin(a), 500 - 340 * cos(a), str(j), 90, 84, 'coral' if j > 8 else ink_)
        rr(690, 505, 925, 625, 26, 'coral'); text(808, 565, 'MAX', 190, 84, 'cream'); text(500, 720, 'VOLUME', 330, 80, ink_)
    if name == 'book':
        rr(0, 0, 1000, top, 0, 'coral'); rr(40, 40, 960, top - 40, 40, 'cream'); rr(60, 60, 940, top - 60, 30, 'coral')
        for t, y, h, c in (('SHOUT', 200, 190, 'cream'), ('YOUR WAY', 400, 150, 'yellow'), ('UP', 610, 230, 'cream')): text(500, y, t, 780, h, c)
        rr(60, 780, 940, 960, 0, '1d3049'); text(500, 870, 'BY MAX VOLUME', 760, 80, 'cream'); text(500, 1015, 'NOW 40% LOUDER', 500, 46, 'yellow')
    im = im.resize((W, H), Image.Resampling.LANCZOS); a = np.array(im).astype('f')
    n = noise(9, 9); f = noise(60, 60); g = noise(300, 300); fine = noise(W, H); s = noise(180, 8); ed = np.minimum(Yy, 1 - Yy); edge = np.exp(-ed * 24); drip = np.clip((s * .51 + noise(60, 3) * .48 + f * .1 + .2) * np.exp(-Yy * 3), 0, 1)
    sheet = name.startswith('sheet'); calm = name in soft_ or sheet or name in PICTURES; mass = n * .036 + f * .029 + g * .03 + fine * .02 + .026 * s
    if calm: mass *= .45
    if sheet or name in ('white', 'paper', 'mouth'): mass *= .4
    if name == 'steel': mass += .06 * noise(9, 500)
    wear = g * .46 + fine * .18 + f * .36 + n * .15; rust = np.clip((wear + edge * 1.3 + drip * .6 - 1.95) * 2, 0, 1); chips = np.clip((wear + edge * 1.05 - 1.9) * 4, 0, 1)
    if calm or 'wood' in name or name in ('walnut', 'walnutdark', 'deck'): rust *= 0; chips *= .04 if not sheet else 0
    if name in GLOW: a *= (1 + .03 * n)[:, :, None]
    else:
        e = .10 if calm else .22; a *= (1 + mass - e * edge - (.04 if calm else .18) * drip)[:, :, None]; a += (np.array([154, 65, 30]) - a) * rust[:, :, None]; a += (np.array([226, 216, 184]) - a) * chips[:, :, None]
        if not calm: a += np.maximum(0, 1 - abs(ed - .04) * 65)[:, :, None] * 13
    if quilt:                                        # padded diamonds: bright in the middle, stitched along the seams
        q = 5; u, v = (Xx + Yy) * q, (Xx - Yy) * q; du, dv = abs((u % 1) - .5) * 2, abs((v % 1) - .5) * 2; seam = np.maximum(du, dv); a *= (1.07 - .30 * seam ** 7 + .05 * (1 - seam))[:, :, None]
        st = ((np.where(du > dv, v, u) * 9) % 1 < .55) & (seam > .955); a += (np.array(rgb('f4f8ff' if name != 'suitgold' else 'fff3c0')) - a) * (st * .75)[:, :, None]; a *= (1 + .025 * np.sin(Xx * W * .95) * np.sin(Yy * H * .95))[:, :, None]
    if name in ('cream', 'suitdark'): a *= (1 + .02 * np.sin(Xx * W * .95) * np.sin(Yy * H * .95))[:, :, None]
    o = np.stack([255 + 0 * n, rough.get(name, 120) + (14 * f + 8 * n + fine * 6) * (.5 if calm else 1) + 60 * rust, metal.get(name, 0) + chips * 44 + 0 * n], 2)
    if sheet: o[:, :, 1] = 225
    u8 = lambda q: Image.fromarray(np.clip(q, 0, 255).astype('uint8')); return name, u8(a), u8(o)


ink_ = '1d3049'
if __name__ == '__main__':
    A = Image.new('RGB', (SIZE, SIZE), (29, 48, 73)); B = Image.new('RGB', (SIZE, SIZE), (255, 128, 0)); os.makedirs(HERE + '/maps', exist_ok=True)
    with Pool(4) as p:
        for name, a, o in p.imap_unordered(paint, ALL): A.paste(a, REG[name][:2]); B.paste(o, REG[name][:2])
    A.save(HERE + '/maps/Max_Paint.png'); B.resize((2048, 2048), Image.Resampling.BILINEAR).save(HERE + '/maps/Max_ORM.png'); os.makedirs(HERE + '/work', exist_ok=True); A.resize((1600, 1600)).save(HERE + '/work/atlas.jpg')
