"""Paints the colour map and the roughness/metal map of Sticky Ball. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the other weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
exec(helpers[:helpers.index('# ---- flat paint swatches')])
from PIL import ImageFilter

LINE, INK = 'a3154f', '0b1b30'
for n, (a, b, r, m) in SW.items():
    canvas(n, a, b)
    stamp(n, r, m, 2)


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def soft(shapes, colour, blur, strength=1.):
    """Blurred shapes, painted small and scaled up. shapes: (x, y, rx, ry)."""
    global im, d
    k = 8
    mask = Image.new('L', (W // k, H // k), 0)
    g = ImageDraw.Draw(mask)
    for x, y, a, b in shapes:
        g.ellipse([v * Z / k for v in (x - a, y - b, x + a, y + b)], fill=int(255 * strength))
    mask = mask.filter(ImageFilter.GaussianBlur(blur * Z / k)).resize((W, H), Image.Resampling.BICUBIC)
    im.paste(Image.new('RGB', (W, H), hx(colour)), (0, 0), mask)
    d = ImageDraw.Draw(im)


def eye(x, y, r, look, dizzy=False):
    """The beach ball's own eye: turquoise, with two lights."""
    ell(x, y, r * 1.09, r * 1.17, INK); ell(x, y, r, r * 1.08, 'fffdf4')
    if dizzy:
        spiral = [(x + r * .84 * t * cos(t * 17 + x), y + r * .90 * t * sin(t * 17 + x)) for t in np.linspace(.03, 1, 130)]
        line(spiral, '0b5f66', r * .15)
        return
    ix, iy = x + look[0] * r, y + look[1] * r
    q = r * .62
    for k in range(40):
        t = 1 - k / 40
        ell(ix, iy, q * t, q * t * 1.05, mix('0b5f66', '2fe0c8', (k / 40) ** .8) if k else '063a44')
    ell(ix, iy, q * .6, q * .65, '0a0a18'); ell(ix - q * .34, iy - q * .38, q * .27, q * .27, 'ffffff'); ell(ix + q * .3, iy + q * .34, q * .12, q * .12, 'c8f6ff')


def grin(x, y, k=1.):
    """The beach ball's grin, with chewing gum in it: thick strings from the upper to the lower teeth."""
    at = lambda *p: tuple((x + a * k, y + b * k) for a, b in p)
    top, low = bez(*at((-150, -76), (-86, -22), (86, -22), (150, -76))), bez(*at((150, -76), (122, 122), (-122, 122), (-150, -76)))
    poly(top + low, '3a0a1c')
    poly(bez(*at((-136, -62), (-76, -18), (76, -18), (136, -62))) + bez(*at((136, -62), (92, 22), (-92, 22), (-136, -62))), 'fffdf0')
    for a in (-78, -27, 27, 78):
        line(at((a, -34 + abs(a) * -.05), (a * .98, -8 - abs(a) * .16)), 'd8c9a4', 2 * k)
    ell(x, y + 58 * k, 58 * k, 17 * k, 'ff6f86')
    for a, b, w in ((-74, -60, 11), (-30, -34, 15), (22, 30, 12), (66, 54, 14)):
        up, dn = at((a, -8 - abs(a) * .16))[0], at((b, 66 - abs(b) * .55))[0]
        mid = ((up[0] + dn[0]) / 2, (up[1] + dn[1]) / 2)
        for p, q in ((up, mid), (dn, mid)):
            for t in np.linspace(0, 1, 26):       # thick at the teeth, thin in the middle
                ell(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, w * k * (1 - .62 * t ** .6), w * k * (1 - .62 * t ** .6), 'ff6fb0')
        line([(up[0] - w * .3 * k, up[1]), (mid[0] - w * .12 * k, mid[1])], 'ffd3e8', 2.4 * k)
    line(top + low + [top[0]], INK, 9 * k)


def face(x, y, k=1., dizzy=False):
    soft([(x + s * 190 * k, y + 52 * k, 44 * k, 34 * k) for s in (-1, 1)], 'f0207c', 16 * k, .7)
    for s in (-1, 1):
        # he looks up, at everybody who's on board
        eye(x + s * 73 * k, y - 58 * k, (60 if s < 0 else 54) * k, (-.16 * s, -.12), dizzy)
        line(bez((x + s * 146 * k, y - (134 if s < 0 else 120) * k), (x + s * 86 * k, y - (190 if s < 0 else 160) * k), (x + s * 18 * k, y - (110 if s < 0 else 104) * k)), INK, 19 * k)
    grin(x, y + 102 * k, k)


# ---- the ball. Same six fat panels as the beach ball, dipped in bubblegum. 1024 x 512 units
canvas('ball', 'ff64a9', k=4)
edges = [0, 170, 330, 694, 854, 1024]
for i, c in enumerate(('fa2d86', 'ff82ba', 'ff64a9', 'ff82ba', 'fa2d86')):
    for y in range(0, H, 4):
        d.rectangle((edges[i] * Z, y, edges[i + 1] * Z, y + 4), mix(mix(c, 'a3154f', .30), c, min(1, 1.5 * (1 - y / H) + .1)))
for e in edges:
    d.rectangle((e * Z - 3 * Z, 0, e * Z + 3 * Z, H), hx(LINE))
    d.rectangle((e * Z + 3 * Z, 0, e * Z + 5 * Z, H), hx('ffd0e6'))
# gum runs down from the top, longest at the back and short above his face
drips = random.Random(8)
wave = [(0, 58)]
x = 0
while x < 985:
    w = drips.uniform(46, 78); w = 1024 - x if 1024 - x - w < 40 else w; near = abs(x + w / 2 - 512) < 205; low = drips.uniform(62, 84) if near else drips.uniform(105, 240)
    for t in np.linspace(0, 1, 30):               # a broad shoulder that narrows into one drop
        c = abs(2 * t - 1); wave.append((x + w * t, 58 + (low - 58) * (1 - smooth(.18, .62, c))))
    x += w
wave.append((1024, 60))
gap = Image.new('L', (W, H), 0)
ImageDraw.Draw(gap).polygon([(0, 0)] + [(a * Z, b * Z) for a, b in wave] + [(W, 0)], fill=255)
for dy, c in ((5, LINE), (0, 'f0207c')):
    im.paste(Image.new('RGB', (W, H), hx(c)), (0, dy * Z), gap)
d = ImageDraw.Draw(im)
for (a, b), (e, f), (g, h) in zip(wave, wave[1:], wave[2:]):
    if f > b and f >= h and f > 100:               # a light on the tip of each drop
        ell(e - 5, f - 20, 3.6, 9, 'ffd3e8')
d.rectangle((0, H - 34 * Z, W, H), hx('f0207c')); d.rectangle((0, H - 38 * Z, W, H - 34 * Z), hx(LINE))
face(512, 262)
stamp('ball', .15, 0, 1.6)

# ---- the same face, flat on the ground and seeing stars
canvas('rag', 'ff64a9', k=1664 / 512)
soft([(256, 256, 170, 170)], 'ff82ba', 40)
face(256, 262, 1.02, dizzy=True)
stamp('rag', .18, 0, 1.6)
os.makedirs(HERE + '/maps', exist_ok=True)
for sheet, name in ((atlas, '_Paint'), (orm, '_ORM')):
    sheet.resize((2048, 2048), Image.LANCZOS).save(HERE + '/maps/' + MAPS + name + '.png')
print('OUT painted', MAPS)
