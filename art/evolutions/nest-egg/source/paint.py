# Paints the colour and roughness/metal maps of Nest Egg. Needs Pillow and NumPy: python paint.py
# Brushes come from the super weapons' paint.py, the swatches and eyes from the finished atlas of the rubber ducks.
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index('# ---- flat paint swatches')]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'").replace('N=4096', 'N=2048'))
random.seed(21)
from regions import KEEP
P0, O0 = (Image.open(ART + '/weapons-and-items/source/maps/Arsenal_%s.png' % n).convert('RGB') for n in ('Paint', 'ORM'))
for n in (*SW, *KEEP):
    x, y, w, h = R[n]; box = (x, y, x + w, y + h); atlas.paste(P0.crop(box), (x, y)); orm.paste(O0.crop(box), (x, y))

def blot(x, y, r, c, seed):
    # a camouflage patch: a circle with a slow wobble. Drawn three times, so it runs on across the seam at the back
    q = random.Random(seed); a, b, e = q.uniform(0, tau), q.uniform(0, tau), q.uniform(.7, 1.3)
    pts = [(r * e * (1 + .24 * sin(2 * t + a) + .16 * sin(3 * t + b)) * cos(t), r / e * (1 + .24 * sin(2 * t + a) + .16 * sin(3 * t + b)) * sin(t)) for t in np.linspace(0, tau, 40)]
    for o in (-1024, 0, 1024): poly([(x + o + p, y + q_) for p, q_ in pts], c)

# ---- the shell, equirectangular with the front in the middle: cream, camouflage and what is left of its privacy
canvas('egg', 'f1dfb8', 'fff8e4')
q = random.Random(8)
for c, n, lo, hi in (('b9c48a', 17, 36, 62), ('7f9a5c', 14, 26, 46), ('c79a63', 13, 16, 32)):
    for i in range(n):
        x, y = q.uniform(0, 1024), q.uniform(20, 495)
        if abs(x - 512) < 215 and 268 < y < 440: continue
        blot(x, y, q.uniform(lo, hi), c, i * 7 + n)
for i in range(230):
    x, y, r_ = q.uniform(0, 1024), q.uniform(0, 512), q.uniform(1.2, 4.2); ell(x, y, r_ * 1.2, r_, q.choice(['a8875a', 'c7a878', '8a6a44']))
# stencil: heavy letters with bridges cut out, a little overspray
for i in range(420): x, y = 512 + q.gauss(0, 120), 352 + q.gauss(0, 30); ell(x, y, .9, .9, '3a4a34')
x = 512 - sum(w_ := [ImageFont.truetype(FONT, 640).getlength(c) * 62 / 640 + 5 for c in 'PRIVATE']) / 2
for c, w in zip('PRIVATE', w_):
    txt(x + w / 2, 352, 62, c, '22331f'); x += w
    if c in 'AT': line([(x - w * .55, 322), (x - w * .55, 382)], 'f4e4c0', 4)
line([(392, 400), (632, 400)], '22331f', 6); stamp('egg', .34, 0, 3)
canvas('inside', 'c9a878', 'fbeecb'); stamp('inside', .5, 0, 3)

# ---- straw, burlap, leaves, helmet net
canvas('straw', 'a9762b', 'e9c566')
for i in range(420):
    x, y, a, l = q.uniform(-20, 530), q.uniform(-10, 266), q.gauss(0, .38), q.uniform(40, 150); line([(x, y), (x + l * cos(a), y + l * sin(a))], q.choice(['f6df8e', 'ffe9a6', 'c8943c', '8a5a1e', 'e2b850']), q.uniform(1.4, 3.6))
stamp('straw', .7, 0, 4)
canvas('sack', '9a7a48', 'd9bd86')
for x in range(0, 512, 8): line([(x, 0), (x, 256)], 'b2945c' if x % 16 else 'ecd6a4', 1.6)
for y in range(0, 256, 8): line([(0, y), (512, y)], '8d6d3d' if y % 16 else 'e6cc98', 1.6)
line([(0, 128), (512, 128)], '5a4424', 4); [line([(x, 118), (x + 8, 138)], 'fff0c8', 4) for x in range(6, 512, 22)]; stamp('sack', .85, 0, 6)
canvas('leaf', '2e6b2c', '8ccc46'); line([(128, 0), (128, 256)], 'd8f08a', 7); [line([(128, y), (128 + s * 110, y - 60)], 'b8dc6a', 3) for y in range(40, 300, 38) for s in (-1, 1)]; stamp('leaf', .5, 0, 3)
canvas('net', '27402f', '58804f')
for i in range(-10, 60): line([(i * 24, 0), (i * 24 + 128, 128)], '1b2c20', 3); line([(i * 24, 128), (i * 24 + 128, 0)], '1b2c20', 3)
stamp('net', .7, 0, 4)

# ---- the parachute is a fried egg: white with brown, crispy lace at the edge. The yolk is a swatch
canvas('chute', 'fffaf0')
yy, xx = np.mgrid[0:H, 0:W]; rr = np.hypot(xx - W / 2, yy - H / 2) / (W / 2); an = np.arctan2(yy - H / 2, xx - W / 2); e = rr + .020 * np.sin(an * 7) + .014 * np.sin(an * 17 + 1)
C = lambda c: np.array(hx(c), float); a = np.ones((H, W, 3)) * C('fffdf6'); g = np.clip((e - .52) / .40, 0, 1)[..., None]; a = a * (1 - g) + C('fff0cf') * g
g = np.clip((e - .86) / .09, 0, 1)[..., None]; a = a * (1 - g) + C('c97a22') * g; g = np.clip((e - .95) / .05, 0, 1)[..., None]; a = a * (1 - g) + C('7a3c10') * g
s = np.abs((an / tau * 10) % 1 - .5) * rr; g = np.clip((.012 - s) / .006, 0, 1)[..., None] * .55; a = a * (1 - g) + C('d8c39a') * g       # seams between the panels
im = Image.fromarray(np.uint8(a)); d = ImageDraw.Draw(im)
for i in range(46): t_, r_ = q.uniform(0, tau), q.uniform(.55, .9) * 288; ell(288 + r_ * cos(t_), 288 + r_ * sin(t_), q.uniform(3, 8), q.uniform(3, 8), q.choice(['fffef8', 'f3dfb2', 'e8c88c']))
stamp('chute', .3, 0, 2)

# ---- the sergeant's sign and stripes
canvas('plate', '27402f', '3f6340'); d.rounded_rectangle((8 * Z, 8 * Z, W - 8 * Z, H - 8 * Z), 18 * Z, outline=hx('fff4d8'), width=int(6 * Z)); txt(384, 92, 78, 'SIT! STAY!', 'fff4d8'); stamp('plate', .5, 0, 3)
canvas('chevron', '27402f', '3f6340')
for k in range(3): poly([(28, 150 + 40 * k), (128, 70 + 40 * k), (228, 150 + 40 * k), (228, 172 + 40 * k), (128, 92 + 40 * k), (28, 172 + 40 * k)], 'ffc21c')
stamp('chevron', .5, 0, 3)
atlas.save(D_ + '/maps/NestEgg_Paint.png'); orm.quantize(256).convert('RGB').save(D_ + '/maps/NestEgg_ORM.png')
