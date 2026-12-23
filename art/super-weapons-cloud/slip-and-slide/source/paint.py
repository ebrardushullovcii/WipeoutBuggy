# Paints the colour and roughness/metal maps of Slip and slide. Needs Pillow and NumPy: python paint.py
# Brushes and swatches come from the super weapons' paint.py.
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index('def eye(n,iris=')]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'"))
random.seed(13)
def star4(x, y, r, c): poly(starpts(x, y, r, .28, 4), c)
def bat(x, y, s, c, flap=0):
    # one bat, wings spread, s = half its width
    p = [(0, -.20), (.07, -.34), (.12, -.20), (.30, -.30 - flap), (.62, -.42 - flap), (1.0, -.22 - flap), (.86, -.06), (.80, .14), (.62, .04), (.46, .26), (.30, .10), (.14, .30), (0, .46)]
    poly([(x + a * s, y + b_ * s) for a, b_ in p] + [(x - a * s, y + b_ * s) for a, b_ in p[::-1]], c)

# ---- polished coffin wood: planks along u, brass nails at both ends
canvas('lid', '8a1f3a', 'a82e48', k=2)
for j in range(4):
    c = ('9c2742', '8c2039', 'a42c48', '92233d')[j]; d.rectangle((0, j * 64 * Z, W, (j + 1) * 64 * Z), hx(c))
    for i in range(46):
        y, x = j * 64 + random.uniform(4, 60), random.uniform(-60, 500); l = random.uniform(50, 190); w = random.uniform(-2.5, 2.5); line(bez((x, y), (x + l * .3, y + w), (x + l * .7, y - w), (x + l, y)), random.choice(('b8405a', '741630', 'c25068', '7e1a33')), random.uniform(.6, 1.8))
    for x in (90 + 130 * (j % 2), 350 + 70 * (j % 2)):
        for q in range(4, 0, -1): d.ellipse(((x - q * 7) * Z, (j * 64 + 32 - q * 3.4) * Z, (x + q * 7) * Z, (j * 64 + 32 + q * 3.4) * Z), outline=hx('6e152c'), width=int(1.4 * Z))
    line([(0, j * 64), (512, j * 64)], '3e0a1c', 4); line([(0, j * 64 + 3.5), (512, j * 64 + 3.5)], 'cc6078', 1.4)
    for x in (12, 500): ell(x, j * 64 + 32, 5, 5, '8a5a10'); ell(x - .6, j * 64 + 31, 4, 4, 'ffd45a')
stamp('lid', .20, 0, 2)

# ---- start number, eyes, signs
canvas('n13', 'f8413a', k=1.6); ell(160, 160, 158, 158, '0b1b30'); ell(160, 160, 146, 146, 'fff8e6'); ell(160, 160, 126, 126, 'c21a34'); txt(160, 154, 142, '13', 'fff8e6', 9); stamp('n13', .28)
canvas('eye', 'fffdf4', k=1.6); r = 100
for k in range(40): q = 1 - k / 40; ell(160, 160, r * q, r * q, mix('8a0a18', 'ff5a3c', (k / 40) ** .8))
for k in range(100):
    a = random.uniform(0, tau); p, q = r * .62, r * random.uniform(.78, .97); line([(160 + p * cos(a), 160 + p * sin(a)), (160 + q * cos(a), 160 + q * sin(a))], random.choice(['7a0814', 'ffa07a']), 1.6)
d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx('3a0610'), width=int(9 * Z)); ell(160, 160, r * .58, r * .58, '0a0a18'); ell(160 - r * .32, 160 - r * .36, r * .28, r * .28, 'ffffff'); ell(160 + r * .3, 160 + r * .34, r * .12, r * .12, 'ffd9c8'); stamp('eye', .08, 0, .6)
canvas('buried', 'fffaf0', 'fff2d8', k=2); d.rounded_rectangle((6 * Z, 6 * Z, W - 6 * Z, H - 6 * Z), 14 * Z, outline=hx('0b1b30'), width=int(5 * Z)); txt(256, 60, 61, 'JUST BURIED', '0b1b30', 0); stamp('buried', .35)
canvas('games', '0f3f78', '1f6cc0', k=2); d.rounded_rectangle((7 * Z, 7 * Z, W - 7 * Z, H - 7 * Z), 14 * Z, outline=hx('ffd63c'), width=int(5 * Z)); txt(256, 61, 50, 'WINTER GAMES', 'ffffff', 5); stamp('games', .3)
for n, s_, c, z_ in (('c13', '13', 'c8141e', 84), ('c10', '10', '0e7a5a', 80), ('c99', '9.9', '1f58c0', 62), ('c1', '1', 'f06a10', 92)):
    canvas(n, 'fffaf0', k=1); im_ = d.rounded_rectangle((9 * Z, 9 * Z, W - 9 * Z, H - 9 * Z), 20 * Z, outline=hx(c), width=int(11 * Z)); txt(128, 122, z_ * 1.55, s_, c, 0); stamp(n, .4)
canvas('trim', 'ffc21c', k=2); d.rectangle((0, 0, W, H), hx('16204a'))
for i in range(8): bat(32 + 64 * i, 62, 27, 'ffd24a' if i % 2 else 'ff6a5a')
for y in (6, 122): line([(0, y), (512, y)], 'ffd24a', 7)
stamp('trim', .28)
canvas('bib', 'fffdf6', k=2); d.rectangle((0, 0, W, 42 * Z), hx('1f6cc0')); d.rectangle((0, 214 * Z, W, H), hx('f8413a')); txt(128, 21, 23, 'WINTER GAMES', 'ffffff'); txt(128, 126, 128, '13', '0b1b30'); [star4(x, 235, 13, 'fff4d8') for x in (28, 78, 128, 178, 228)]; stamp('bib', .7)
canvas('batlogo', '16204a', k=1.6); ell(160, 160, 158, 158, 'ffd24a'); ell(160, 160, 144, 144, '1f6cc0')
for i in range(6): a = tau * i / 6; line([(160, 160), (160 + 122 * sin(a), 160 + 122 * cos(a))], 'bfeaff', 9); [line([(160 + 82 * sin(a), 160 + 82 * cos(a)), (160 + 82 * sin(a) + 34 * sin(a + s * .8), 160 + 82 * cos(a) + 34 * cos(a + s * .8))], 'bfeaff', 8) for s in (-1, 1)]
bat(160, 160, 118, '0b1b30', .1); stamp('batlogo', .3)
canvas('quilt', 'd42a4c', k=2)
for y in range(0, H, 2): d.line((0, y, W, y), mix('e8405e', 'a81636', y / H), 2)
for i in range(-6, 12):
    line([(i * 42.67, 0), (i * 42.67 + 256, 256)], '8a0f2c', 3.5); line([(i * 42.67 + 3, 0), (i * 42.67 + 259, 256)], 'ff8a9c', 1.2); line([(i * 42.67 + 256, 0), (i * 42.67, 256)], '8a0f2c', 3.5)
for i in range(7):
    for j in range(7): ell(i * 42.67, j * 42.67, 4.2, 4.2, 'ffd24a'); ell(21.33 + i * 42.67, 21.33 + j * 42.67, 4.2, 4.2, 'ffd24a')
stamp('quilt', .22, 0, 1.5)
canvas('wing', 'c42a48', k=2)
for y in range(0, H, 2): d.line((0, y, W, y), mix('ff6a78', '8a1230', (y / H) ** .8), 2)
for i in range(26): x = random.uniform(0, 256); line(bez((x, 256), (x + random.uniform(-20, 20), 180), (x + random.uniform(-30, 30), 90), (x + random.uniform(-10, 10), 10)), random.choice(('e04a60', 'a01c3a')), random.uniform(1, 2.6))
stamp('wing', .4, 0, 2)

# ---- the ice. u goes across the run (10 m), v along it (2 m) and repeats, so everything near the top and bottom edge is drawn twice
def across(fn):
    for dy in (-128, 0, 128): fn(dy)
def floor(n, seed, things):
    global im, d
    random.seed(seed); canvas(n, '9fe0f6', k=4 / 1.0)     # 512 x 128 units: 10 m is 512, 2 m is 128, so a unit is 2 cm across and 1.6 cm along
    x = np.abs((np.arange(W) + .5) / W - .5) * 2; col = np.stack([np.interp(x, (0, .45, .80, 1), [hx(c)[k] for c in ('7fd2f2', '9ce0f7', 'c8f0fb', 'eefaff')]) for k in range(3)], -1)
    im = Image.fromarray(np.uint8(np.repeat(col[None], H, 0))); d = ImageDraw.Draw(im)
    for i in range(46):     # cloudy ice
        x, y, r = random.uniform(20, 492), random.uniform(0, 128), random.uniform(5, 24); c = random.choice(('8ad8f4', 'b4eafa', '74caee', 'a6e4f8')); across(lambda dy: ell(x, y + dy, r, r * .55, c))
    for s, c in ((-1, 'ff5a4e'), (1, '1f8fe0')):      # painted lines under the ice, like on a real bob run
        for a, w in ((150, 13), (170, 4)): line([(256 + s * a, -4), (256 + s * a, 132)], c, w); line([(256 + s * a - w * .28, -4), (256 + s * a - w * .28, 132)], mix(c, 'ffffff', .35), w * .22)
    things()
    for i in range(20):     # tracks of runners and skates, which leave where they come in
        x, w = random.uniform(80, 432), random.uniform(3, 13); k = random.choice((0, 0, 1)); p = [(x + w * sin(tau * q / 32 + i), 128 * q / 32) for q in range(-1, 34)]
        for o in ((0, 9) if k else (0,)): line([(a + o, b_) for a, b_ in p], 'f4fdff', .9)
    for i in range(13):     # cracks and sparkle
        x, y = random.uniform(60, 452), random.uniform(0, 128); a = random.uniform(0, tau); p = [(x, y)]
        for q in range(4): a += random.uniform(-.8, .8); p.append((p[-1][0] + 7 * cos(a), p[-1][1] + 5 * sin(a)))
        across(lambda dy: line([(u, v + dy) for u, v in p], 'd8f6ff', .7))
    for i in range(16): x, y, r = random.uniform(40, 472), random.uniform(0, 128), random.uniform(1.5, 4); across(lambda dy: star4(x, y + dy, r, 'ffffff'))
    stamp(n, .10, 0, .8)
def frozen_in():
    # what lay on the road when it froze
    def flop(x, y, a, c, c2):
        q = lambda u, v: (x + u * cos(a) - v * sin(a), y + (u * sin(a) + v * cos(a)) * 1.25); poly([q(13 * sin(t_) * (1 + .22 * cos(t_)) * .62, -15 * cos(t_)) for t_ in np.linspace(0, tau, 40)], c); line([q(-5, -1), q(0, -9), q(5, -1)], c2, 2.4)
    flop(200, 48, .5, 'f8705a', 'fff4d8'); flop(222, 66, .9, 'f8705a', 'fff4d8')
    ell(318, 80, 15, 14, 'e8b83a'); ell(318, 80, 15, 14, 'f0bc38'); [poly([(318 + 13 * sin(q), 66 - 2), (318 + 22 * sin(q * 1.6), 46 - 6 * cos(q)), (318 + 13 * sin(q) + 4, 66)], '3fa46a') for q in (-.8, -.35, 0, .35, .8)]; [line([(318 - 12 + 6 * i, 70), (318 - 6 + 6 * i, 91)], 'c88a20', 1.2) for i in range(4)]
    poly([(238, 94), (250, 103), (250, 108), (238, 118), (242, 106)], 'f07a1e'); ell(260, 105.5, 14, 10, 'ff9a3a'); ell(257, 109, 7, 3, 'ffc87a'); ell(267, 103, 3.2, 3.8, 'ffffff'); ell(268, 103, 1.6, 2, '0b1b30')
floor('run', 4, lambda: None); floor('run2', 9, frozen_in)
# the frozen wave of sunscreen: v from the ice (0) up to the crest and over (1), u along the run
canvas('wall', 'fffaf0', k=2)
for y in range(0, H, 2): v = 1 - y / H; d.line((0, y, W, y), tuple(int(np.interp(v, (0, .16, .40, .75, 1), [hx(c)[k] for c in ('bdeafa', 'def4fb', 'fffaf0', 'fffdf8', 'e2eef6')])) for k in range(3)), 2)
for i in range(8):       # swirls, as if piped from a bag. They lean with the ride
    for dx in (-512, 0, 512): p = bez((i * 64 + dx, 256), (i * 64 + 26 + dx, 170), (i * 64 + 34 + dx, 90), (i * 64 + 92 + dx, 0)); line(p, 'd6e6f0', 7); line([(a + 5, b_) for a, b_ in p], 'ffffff', 5)
stamp('wall', .20, 0, 1)

# its outside: the cream ran down over blue ice. Everything repeats along u
canvas('outer', '58c0ee', k=2)
for y in range(0, H, 2): d.line((0, y, W, y), mix('9fe0f8', '1f86cc', min(1, max(0, (y / H - .25) / .5))), 2)
for i in range(44):
    x, y, l = random.uniform(0, 512), random.uniform(60, 190), random.uniform(20, 70)
    for dx in (-512, 0, 512): line([(x + dx, y), (x + dx + random.uniform(-2, 2), y + l)], random.choice(('c4eefb', '7fd0f4', '3fa2e0')), random.uniform(1.5, 5))
drips = [(16 + 36.6 * i + random.uniform(-5, 5), random.uniform(86, 140) if i % 2 else random.uniform(64, 88), random.uniform(13, 18)) for i in range(14)]
for c, o in (('2a86c4', 7), ('fffaf0', 0)):
    d.rectangle((0, 0, W, (54 + o) * Z), hx(c))
    for x, y, r in drips:
        for dx in (-512, 0, 512): poly([(x + dx - r * 1.5, 48 + o), (x + dx + r * 1.5, 48 + o), (x + dx + r, 66 + o), (x + dx + r, y + o), (x + dx - r, y + o), (x + dx - r, 66 + o)], c); ell(x + dx, y + o, r, r * 1.1, c)
for x, y, r in drips:
    for dx in (-512, 0, 512): line([(x + dx - r * .45, 40), (x + dx - r * .45, y - 4)], 'ffffff', r * .30); line([(x + dx + r * .62, 60), (x + dx + r * .62, y)], 'dfe9f2', r * .26)
stamp('outer', .18, 0, 1)

for p, n, at_ in (('last-weapons', 'Weapons6', (2048, 0)), ('more-weapons', 'Weapons5', (0, 2048))):
    for kind, sheet in (('Paint', atlas), ('ORM', orm)): sheet.paste(Image.open(ART + '/%s/source/maps/%s_%s.png' % (p, n, kind)).convert('RGB'), at_)
atlas.save(D_ + '/maps/Slide_Paint.png'); orm.save(D_ + '/maps/Slide_ORM.png')
if os.getenv('LOOK'): atlas.crop((0, 0, 2048, 2048)).resize((1000, 1000)).save(os.environ['LOOK'] + '/a.png'); atlas.crop((2048, 2048, 4096, 4096)).resize((1000, 1000)).save(os.environ['LOOK'] + '/b.png')
