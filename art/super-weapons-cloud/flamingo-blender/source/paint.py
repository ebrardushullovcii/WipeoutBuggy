# Paints the colour and roughness/metal maps of the Flamingo blender. Needs Pillow and NumPy: python paint.py
# Brushes and swatches come from the super weapons' paint.py.
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index('def eye(n,iris=')]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'"))
random.seed(12)
def shade(n, f, k=2):
    # a region painted from a function of u, v (v = 0 at the bottom) that returns colours as an (h, w, 3) array
    global im, d
    canvas(n, 'ffffff', k=k); v, u = np.mgrid[0:H, 0:W]; im = Image.fromarray(np.uint8(np.clip(f((u + .5) / W, 1 - (v + .5) / H), 0, 255))); d = ImageDraw.Draw(im)
C = lambda c: np.array(hx(c), float)
def ramp(x, stops):
    x = np.asarray(x); return np.stack([np.interp(x, [s[0] for s in stops], [hx(s[1])[k] for s in stops]) for k in range(3)], -1)
def over(a, c, m): return a * (1 - m[..., None]) + C(c) * m[..., None]
soft = lambda x, w: np.clip(x / w + .5, 0, 1)

# ---- eyes: a bright iris, and the spiral of the saw fish, sharper than before
canvas('eye', 'fffdf4', k=1.6); r = 104
for k in range(40): q = 1 - k / 40; ell(160, 160, r * q, r * q, mix('075a62', '2fe6cc', (k / 40) ** .7))
for k in range(110):
    a = random.uniform(0, tau); p, q = r * .62, r * random.uniform(.75, .97); line([(160 + p * cos(a), 160 + p * sin(a)), (160 + q * cos(a), 160 + q * sin(a))], random.choice(['0a7f80', '7df5e2']), 1.6)
d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx('052b38'), width=int(9 * Z)); ell(160, 160, r * .60, r * .60, '0a0a18'); ell(160 - r * .32, 160 - r * .36, r * .28, r * .28, 'ffffff'); ell(160 + r * .3, 160 + r * .34, r * .12, r * .12, 'c8f6ff'); stamp('eye', .1, 0, .6)
canvas('dizzy', 'fffdf4', k=1.6); line([(160 + (5 + 8.8 * a) * cos(a), 160 + (5 + 8.8 * a) * sin(a)) for a in np.linspace(0, 2.55 * tau, 300)], '0b1b30', 16); ell(160, 160, 11, 11, '0b1b30'); stamp('dizzy', .12, 0, .6)

# ---- body: scalloped plumage printed on vinyl, darker towards the bottom, welded seams front, back and sides. Equirectangular
def plumage(u, v):
    a = ramp(v, [(0, 'c2125c'), (.25, 'e8307a'), (.55, 'ff5f9b'), (.85, 'ff8fb8'), (1, 'ffb0cc')]); rows = 13; s = v * rows
    best = np.zeros(u.shape); rim = np.zeros(u.shape)
    for k in range(rows + 2, -2, -1):   # each row of feathers lies over the one below it
        n = max(6, round(26 * sin(pi * min(.95, max(.05, (k + .2) / rows))))); w = (u * n + (k % 2) * .5) % 1 - .5; y = s - k; e = 1.15 * np.sqrt(np.clip(1 - (w / .56) ** 2, 0, 1)); hit = (y < .62) & (y > .62 - e) & (best < .5); q = (y - .62 + e) / 1.15
        a = np.where(hit[..., None], a * (1 - .20 * np.clip(1 - q * 2.2, 0, 1) ** 1.5)[..., None], a); rim = np.where(hit, np.clip(1 - np.abs(q - .055) / .045, 0, 1), rim); best = np.where(hit, 1, best)
    a = over(a, 'ffd0e2', rim * .85)
    for x in (.25, .75): m = np.clip(1 - np.abs(u - x) / .004, 0, 1); a = over(a, 'c2125c', m * .8)
    return a
shade('body', plumage); stamp('body', .17, 0, 1.2)

# ---- neck: inflated rolls, one roll per repeat
shade('roll', lambda u, v: ramp(np.abs(v - .5) * 2, [(0, 'ff86b4'), (.45, 'fb4f8f'), (.85, 'dd2a72'), (1, 'b91459')]) * (1 + .05 * np.sin(u * tau * 2))[..., None]); stamp('roll', .16, 0, 1.2)

# ---- the sash she made herself
canvas('sash', 'f6e6c0', 'fffaf0', k=2)
for y in (7, 89): line([(0, y), (1024, y)], 'ffc21c', 6)
for y in (15, 81): line([(0, y), (1024, y)], '12a99b', 3)
for x in (256, 768): txt(x, 46, 57, '100% SWAN', '0b1b30')
for x in (0, 512, 1024): poly(starpts(x, 50, 27), 'f8413a')
stamp('sash', .42, 0, 2.5)

# ---- tulle: v runs from the waist (1) to the hem (0). Fine net, folds and a few sequins
def net(u, v):
    a = ramp(v, [(0, 'fff0f4'), (.07, 'ffc6da'), (.40, 'ff86b2'), (.75, 'ee4482'), (1, 'b81c58')]); f = .5 + .5 * np.sin(u * tau * 12); a = a * (.90 + .13 * f)[..., None]
    g = np.maximum(np.clip(1 - np.abs(((u * 64 + v * 32) % 1) - .5) / .09, 0, 1), np.clip(1 - np.abs(((u * 64 - v * 32) % 1) - .5) / .09, 0, 1)); return over(a, 'ffffff', g * .20)
def sequins(n):
    for i in range(n): x, y, q = random.uniform(0, W / Z), random.uniform(.25, .97) * H / Z, random.uniform(2.2, 4.6); poly(starpts(x, y, q * 1.7, .4, 4, random.random()), random.choice(['ffffff', 'ffe07a', 'fff4d8']))
shade('tulle', net); sequins(95); stamp('tulle', .46, 0, 2)
shade('tuluf', lambda u, v: ramp(v, [(0, 'ffd9e6'), (.5, 'f47aa6'), (1, 'a81850')]) * (.88 + .15 * np.sin(u * tau * 6))[..., None]); stamp('tuluf', .5, 0, 2)

# ---- saw fish: u once round (belly at 0 and 1, back in the middle), v from tail to nose
def skin(u, v):
    b = np.abs(u - .5) * 2; a = ramp(b + .035 * np.sin(v * 40) * (b > .4), [(0, '0f4152'), (.22, '1f6b80'), (.5, '49aebb'), (.64, '6fcfd2'), (.70, 'e4f7ea'), (1, 'fbfff8')]); return a
shade('fishart', skin)
for i in range(70):
    x, y, q = random.gauss(256, 62), random.uniform(16, 500), random.uniform(5, 15)
    if abs(x - 256) > 138: continue
    ell(x, y, q * .62 + 2, q + 2, '1a5b6e'); ell(x, y, q * .62, q, '8fe0dc'); ell(x - q * .12, y - q * .25, q * .3, q * .45, 'c8f7ee')
for s in (-1, 1): line([(256 + s * 172 + 4 * sin(y * .05), y) for y in range(0, 513, 8)], '0f4152', 3)
stamp('fishart', .24, 0, 2)

# ---- blade: brushed steel with a bright ground edge along both sides
def steel(u, v):
    e = np.abs(v - .5) * 2; a = ramp(e, [(0, '8fa2b0'), (.55, 'b4c4cf'), (.78, 'd3dfe6'), (.80, 'ffffff'), (1, 'eef6fa')]); g = np.clip(1 - np.abs((u * 3 + v * .6) % 1 - .5) / .10, 0, 1); return over(a, 'ffffff', g * .45)
shade('bladeart', steel)
for i in range(240): x, y = random.uniform(0, 512), random.uniform(0, 128); line([(x, y), (x + random.uniform(6, 40), y + random.uniform(-.6, .6))], random.choice(['ffffff', '7d909e', 'c9d6de']), random.uniform(.3, .8))
stamp('bladeart', .20, .75, 1.5, .4)

# ---- the blender: dial, brand plate, measuring marks, race number, swirling smoothie
canvas('dial', 'fff4d8', k=2); ell(128, 128, 127, 127, '0b1b30'); ell(128, 128, 118, 118, 'fff4d8')
for i, c in enumerate(('12a99b', 'ffc21c', 'ff7a1f', 'f8413a')):
    a = [radians(-200 + 55 * i + 55 * j / 12) for j in range(13)]; poly([(128 + 112 * cos(q), 128 + 112 * sin(q)) for q in a] + [(128 + 86 * cos(q), 128 + 86 * sin(q)) for q in a[::-1]], c)
for i in range(5): q = radians(-200 + 55 * i); line([(128 + 80 * cos(q), 128 + 80 * sin(q)), (128 + 112 * cos(q), 128 + 112 * sin(q))], '0b1b30', 6)
for x, y, s, w in ((66, 104, 18, 'STIR'), (128, 66, 18, 'CHOP'), (192, 104, 18, 'ICE'), (128, 196, 24, 'SWAN'), (128, 220, 24, 'LAKE')): txt(x, y, s, w, 'c21f1a' if s == 24 else '0b1b30')
stamp('dial', .3, 0, 2)
canvas('brand', 'c21a34', 'f8413a', k=2); d.rounded_rectangle((8 * Z, 8 * Z, W - 8 * Z, H - 8 * Z), 18 * Z, outline=hx('fff4d8'), width=int(5 * Z)); txt(256, 62, 66, 'SWAN LAKE', 'fff4d8', 6); stamp('brand', .3, 0, 2)
canvas('marks', 'fffaf0', k=2); [line([(20, 30 + 28 * i), (120 if i % 2 else 170, 30 + 28 * i)], '0b1b30', 7) for i in range(8)]; stamp('marks', .4)
canvas('crest', '0b1b30', k=1.6); ell(160, 160, 156, 156, 'fff4d8'); ell(160, 160, 140, 140, '0b1b30'); ell(160, 160, 130, 130, 'ff5f9b'); txt(160, 154, 134, '05', 'fff4d8', 10); stamp('crest', .36)
def swirl(u, v):
    x, y = u - .5, v - .5; r_ = np.hypot(x, y) * 2; w = .5 + .5 * np.sin(3 * np.arctan2(y, x) + r_ * 9); return over(over(ramp(1 - r_, [(0, 'f0709c'), (1, 'ff9dbd')]), 'ffe1ea', soft(w - .66, .1)), 'd9447a', soft(.16 - w, .1) * .8)
shade('swirl', swirl); stamp('swirl', .2, 0, 1)

atlas.paste(Image.open(ART + '/more-weapons/source/maps/Weapons5_Paint.png').convert('RGB'), (2048, 0)); orm.paste(Image.open(ART + '/more-weapons/source/maps/Weapons5_ORM.png').convert('RGB'), (2048, 0))
atlas.save(D_ + '/maps/Flamingo_Paint.png'); orm.save(D_ + '/maps/Flamingo_ORM.png')
