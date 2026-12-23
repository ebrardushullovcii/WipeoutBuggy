"""Paints the colour map and the roughness/metal map of the crown. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("def eye(n")]
_own = {'__name__': 'regions'}
exec(open(os.path.join(HERE, 'regions.py'), encoding='utf8').read(), _own)
R, SW, WORDS = _own['R'], _own['SW'], _own['WORDS']
helpers = helpers.replace('from regions import *', '').replace("os.path.join(D_,'..','..','screens'", "os.path.join(D_,'..','..','..','screens'")
exec(helpers)

# ---- the band: one word between two jewels. The first one is at the front, the others follow to the right
canvas('words', '0b2a4a', '14507c')
w, h = R['words'][2:]
for i, word in enumerate(WORDS):
    x = w * i / 5
    for q in (x, x + w):                                  # the first word runs over the seam
        txt(q, h / 2 - 14, (204, 226, 226, 168, 172)[i], word, 'ffd640', 14, '071628')
    for s in (-1, 1):                                     # small waves beside the short words
        if len(word) > 3: continue
        for q in (x + s * 238, x + s * 238 + w):
            line([(q - 34 + 68 * t, h / 2 - 26 * sin(t * tau)) for t in np.linspace(0, 1, 20)], '27c6c0', 18)
for y in (16, h - 16): line([(0, y), (w, y)], '1fb6b0', 12)
stamp('words', .22)

# ---- surfboards: gold with an enamel heart
for name, dark, light, mark in (('boardA', 'c21d28', 'ff6242', 'star'), ('boardB', '04706c', '1fd0bc', 'wave')):
    canvas(name, 'd27a04', 'ffcb2a')
    w, h = R[name][2:]
    blade = lambda k, top, low: [(w / 2 + k * w * .5 * (sin(pi * t) ** .62) * (1 - .18 * t), low + (top - low) * t) for t in np.linspace(0, 1, 40)]
    for grow, c in ((1.0, '7c3d02'), (.95, 'fff4d8')):
        poly([(w / 2 + (x - w / 2) * grow, h / 2 + (y - h / 2) * (.5 + .5 * grow)) for x, y in blade(.68, 210, h - 130)] + [(w / 2 + (x - w / 2) * grow, h / 2 + (y - h / 2) * (.5 + .5 * grow)) for x, y in blade(-.68, 210, h - 130)[::-1]], c)
    inner = blade(.56, 262, h - 178) + blade(-.56, 262, h - 178)[::-1]
    from PIL import ImageChops
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).polygon([(x * Z, y * Z) for x, y in inner], 255)
    fill = Image.new('RGB', im.size); fd = ImageDraw.Draw(fill)
    for y in range(H): fd.line((0, y, W, y), mix(light, dark, y / H))
    im.paste(fill, (0, 0), mask); d = ImageDraw.Draw(im)
    line([(w / 2, 280), (w / 2, h - 190)], 'ffd640', 20)  # the stringer
    if mark == 'star':
        poly(starpts(w / 2, h * .56, 190), 'fff4d8'); poly(starpts(w / 2, h * .56, 150), 'ffd640')
    else:
        ell(w / 2, h * .56, 172, 172, 'fff4d8'); ell(w / 2, h * .56, 142, 142, '0b2a4a')
        for k in (-1, 0, 1): line([(w / 2 - 92 + 184 * t, h * .56 + k * 58 - 22 * sin(t * tau * 1.5)) for t in np.linspace(0, 1, 40)], ('ffd640', 'fff4d8', 'ffd640')[k + 1], 24)
    stamp(name, .20, .35)

# ---- velvet: darker in the folds between the five puffs
w, h = R['velvet'][2:]
canvas('velvet', 'c0182a')
yy, xx = np.mgrid[0:H, 0:W]
u, v = xx / W, 1 - yy / H
fold = np.abs(np.sin(np.pi * 5 * u)) ** .55                # 0 in a fold
t = (.12 + .70 * fold * np.sin(np.pi * np.clip(v * .95 + .10, 0, 1)) ** .7)[..., None]
a = np.array(hx('5c0512')) * (1 - t) + np.array(hx('d8202e')) * t
im = Image.fromarray(np.uint8(a.clip(0, 255))); d = ImageDraw.Draw(im)
stamp('velvet', .72, 0, 5)

# ---- board shorts of the stuck surfer
canvas('shorts', '0f8d94', '2fd6cc')
w, h = R['shorts'][2:]
rs = random.Random(3)
for i in range(7):
    for j in range(4):
        x, y = (i + .5 * (j % 2) + .25) * w / 7, (j + .5) * h / 4 - 30
        poly(starpts(x, y, 48, .5, 5, rs.uniform(0, 1)), ('ffd640', 'fff4d8', 'ff7a58')[(i + j) % 3])
d.rectangle((0, 0, W, 64 * Z / 2), hx('fff4d8')); d.rectangle((0, 64 * Z / 2, W, 84 * Z / 2), hx('f8413a'))
stamp('shorts', .5)

# ---- jewels, seen from the front: bright in the middle, a light edge at every facet
for name, dark, mid, light in (('gemA', '7a0614', 'f02c3a', 'ffc0a8'), ('gemB', '024a52', '12b8ae', 'c4fff2')):
    canvas(name, dark)
    for k in range(60): ell(180, 180, 180 * (1 - k / 60), 180 * (1 - k / 60), mix(dark, mid, min(1, k / 38)))
    for k in range(8):
        a, b = tau * k / 8 + .2, tau * (k + 1) / 8 + .2
        poly([(180 + r * cos(q), 180 + r * sin(q)) for r, q in ((96, a), (168, (a + b) / 2), (96, b))], mix(mid, light, (.55, .1, .35, 0, .2, .45, .05, .3)[k]))
    poly([(180 + 92 * cos(tau * k / 8 + .2), 180 + 92 * sin(tau * k / 8 + .2)) for k in range(8)], mix(mid, light, .30))
    ell(146, 140, 34, 24, 'ffffff')
    stamp(name, .06, 0, 1)

os.makedirs(HERE + '/maps', exist_ok=True)
atlas.resize((2048, 2048), Image.Resampling.LANCZOS).save(HERE + '/maps/GoldCrown_Paint.png')
orm.resize((2048, 2048), Image.Resampling.BOX).save(HERE + '/maps/GoldCrown_ORM.png')
