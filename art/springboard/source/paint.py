"""Paints the colour map and the roughness/metal map. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
helpers = open(os.path.join(HERE, '..', '..', 'super-weapons', 'source', 'paint.py'), encoding='utf8').read()
exec(helpers[:helpers.index("def eye(n")])
from PIL import ImageFilter

rs = random.Random(16)
CORAL, WHITE, NAVY, MAT = 'ef4f3a', 'fbf6e6', '0b1b30', '24506b'


def rect(x0, y0, x1, y1, colour, r=0):
    d.rounded_rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), r * Z, hx(colour))


def tint(mask, colour, strength):
    """Lays a colour over the picture where the soft mask (0 to 1) is."""
    global im, d
    a = np.asarray(im).astype('f')
    m = (np.clip(mask, 0, 1) * strength)[..., None]
    im = Image.fromarray(np.uint8(a * (1 - m) + np.array(hx(colour), 'f') * m))
    d = ImageDraw.Draw(im)


def worn(edge=26):
    """Years next to a pool: yellowed by the sun, scratched along the length, and paint gone along the edges."""
    yy, xx = np.mgrid[0:H, 0:W].astype('f')
    tint(field(W, H, 260) * .45 + .30, 'e9cf8d', .34)
    tint((field(W, H, 40) - 1.7) * 2.2, 'd8c8a0', .4)
    near = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / Z
    chips = ((1 - near / edge) + .42 * field(W, H, 22) + .30 * field(W, H, 7) - .55) * 9
    tint(chips, '8fc7bf', .95)                                             # the old mint coat below


def scratches(n, along):
    for _ in range(n):
        w, h = W / Z, H / Z
        x, y, l = rs.uniform(0, w), rs.uniform(0, h), rs.uniform(30, 190)
        dx, dy = (rs.uniform(-9, 9), l) if along == 'y' else (l, rs.uniform(-9, 9))
        line([(x, y), (x + dx, y + dy)], rs.choice(('d9d2bb', 'cfc7ad', 'ffffff')), rs.uniform(.8, 2.4))


def duck(x, y, s):
    """The duck of the hero buggy as a sticker with a white rim."""
    tail = bez((x + 40 * s, y + 6 * s), (x + 92 * s, y + 2 * s), (x + 122 * s, y - 46 * s)) + bez((x + 122 * s, y - 46 * s), (x + 124 * s, y + 30 * s), (x + 60 * s, y + 66 * s))
    beak = bez((x - 74 * s, y - 62 * s), (x - 128 * s, y - 42 * s), (x - 130 * s, y - 24 * s), (x - 66 * s, y - 18 * s))
    for g, body, bill in ((19, NAVY, NAVY), (13, 'ffffff', 'ffffff'), (0, 'ffcf2c', 'f8622a')):
        ell(x, y + 34 * s, (92 + g) * s, (58 + g) * s, body); ell(x - 34 * s, y - 44 * s, (54 + g) * s, (52 + g) * s, body)
        for shape, colour in ((tail, body), (beak, bill)):
            poly(shape, colour)
            if g: line(shape + shape[:1], colour, 2 * g * s)
    ell(x - 48 * s, y - 56 * s, 12 * s, 15 * s, NAVY); ell(x - 52 * s, y - 62 * s, 4.5 * s, 5 * s, 'ffffff')
    line(bez((x - 6 * s, y + 26 * s), (x + 34 * s, y + 66 * s), (x + 72 * s, y + 18 * s)), 'e08a08', 8 * s)


# ---- the top, 720 x 2560. Its upper end is bolted down, its lower end is where the item sits
canvas('top', 'f4eeda', WHITE)
worn(); scratches(60, 'y')
for y in (150, 176): rect(0, y, 720, y + 12, CORAL)
txt(360, 262, 92, 'MAX. 1', CORAL); txt(360, 352, 92, 'PERSON', CORAL)
line([(70, 356), (650, 338)], NAVY, 13); line([(76, 368), (640, 354)], NAVY, 7)      # somebody has corrected it by hand
txt(360, 452, 84, 'GRANDPA', '1b6fb8')
# the rubber mat, with studs
x0, x1, y0, y1 = 74, 646, 540, 2070
rect(x0 - 7, y0 - 7, x1 + 7, y1 + 7, '0c2233', 34); rect(x0, y0, x1, y1, MAT, 28)
for j in range(37):
    for i in range(14):
        x, y = x0 + 26 + i * 40, y0 + 28 + j * 41
        ell(x + 2, y + 4, 12, 12, '0f2c40'); ell(x, y, 11, 11, '2f6580'); ell(x - 3, y - 4, 4, 4, '5d93a8')
yy, xx = np.mgrid[0:H, 0:W].astype('f')
inside = (xx > x0 * Z) & (xx < x1 * Z) & (yy > y0 * Z) & (yy < y1 * Z)
tint(inside * (np.exp(-((xx / Z - 360) / 170) ** 2) * (.5 + .35 * field(W, H, 90))), '9fc0c4', .42)   # worn pale where everybody walks
for fx, fy, side in ((285, 1720, -1), (450, 1300, 1), (292, 900, -1)):                                 # wet feet, long dry
    for ex, ey, a, b in ((0, 62, 37, 46), (side * 8, 0, 27, 50), (side * -2, -52, 48, 40)): ell(fx + ex, fy + ey, a, b, '193b52')
    for k in range(5): ell(fx - side * 44 + side * k * 22, fy - 106 + abs(k - .6) * 9, 15 - 2 * k, 17 - 2 * k, '193b52')
for k in range(9):                                                                                       # coral stripes warn of the edge
    poly([(k * 90 - 45, 2440), (k * 90, 2440), (k * 90 - 45, 2560), (k * 90 - 90, 2560)], CORAL)
rect(0, 2424, 720, 2438, CORAL)
duck(372, 2242, 1.12)
stamp('top', .46, 0, 3)

# ---- below: a pool sign, read from the side of the car
canvas('under', 'efe8d2', WHITE)
worn(); scratches(50, 'x')
rect(0, 0, 2560, 64, CORAL); rect(0, 656, 2560, 720, CORAL)
for i in range(8):                                                                                       # a wave line along both edges
    pts = [(i * 340 + t * 340 - 60, 104 + 13 * sin(t * tau)) for t in np.linspace(0, 1, 22)]
    line(pts, '17a99b', 13); line([(a, b + 512) for a, b in pts], '17a99b', 13)
txt(850, 362, 258, 'NO DIVING', NAVY)
stamp('under', .46, 0, 3)

# ---- the landing mark: a pool ring seen from above, with a splash in the middle
for name, main, second, core in (('mark', 'ffc21c', 'fffdf0', NAVY), ('markno', 'e8202a', 'fff0e8', '4a0610')):
    canvas(name, core)
    for i in range(16):
        poly([(512, 512)] + [(512 + 520 * cos(t), 512 + 520 * sin(t)) for t in np.linspace(tau * i / 16, tau * (i + 1) / 16, 8)], main if i % 2 else second)
    ell(512, 512, 372, 372, core)
    if name == 'mark': poly(starpts(512, 512, 320, .42, 8), main); poly(starpts(512, 512, 210, .5, 8, .39), second); ell(512, 512, 62, 62, core)
    else:
        for s in (-1, 1): poly([(512 + s * a, 512 + b) for a, b in ((-250, -170), (-170, -250), (250, 170), (170, 250))], main)
    stamp(name, .35, 0, 1)

for picture, name in ((atlas, 'Springboard_Paint'), (orm, 'Springboard_ORM')):
    picture.resize((2048, 2048), Image.Resampling.LANCZOS).save(HERE + '/maps/%s.png' % name)

# ---- the column of light over the ring: bright at the ground, gone at the top
h, w = 512, 64
v = np.linspace(1, 0, h)[:, None]
a = (1 - v) ** 1.2 * .95 + np.exp(-((1 - v) * 0 + v) * 26) * .15
a = np.repeat(a, w, 1) * (.80 + .20 * np.cos(np.linspace(0, tau * 4, w, endpoint=False)))[None]
out = np.zeros((h, w, 4), np.uint8); out[..., :3] = hx('ffe45c'); out[..., 3] = np.uint8(a.clip(0, 1) * 255)
Image.fromarray(out).save(HERE + '/maps/Aim_Column.png')
