"""Paints the colour map and the roughness map of the ice pop. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("def eye(n")]
_own = {'__name__': 'regions'}
exec(open(os.path.join(HERE, 'regions.py'), encoding='utf8').read(), _own)
R, SW = _own['R'], _own['SW']
helpers = helpers.replace('from regions import *', '').replace("os.path.join(D_,'..','..','screens'", "os.path.join(D_,'..','..','..','screens'")
exec(helpers)
from PIL import ImageFilter

exec(open(os.path.join(HERE, 'unroll.py'), encoding='utf8').read())
# Places on the pop are given in metres, x and z as in pop.py
UX, UZ = 1300 / SHEET_X, 2176 / SHEET_Z
X_ = lambda x: (unroll_x(x) + SHEET_X / 2) * UX
Y_ = lambda z: (LOW_Z + SHEET_Z - unroll_z(z)) * UZ


def layer(draw, strength, blur):
    """Paints something on its own sheet and lays it softly over the picture: things that are inside the ice."""
    global im, d
    keep, kd = im, d
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    draw()
    top, im = im, keep
    a = top.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength))
    im.paste(top.convert('RGB').filter(ImageFilter.GaussianBlur(blur * .5)), (0, 0), a)
    d = ImageDraw.Draw(im)


def turned(x, z, deg, size, pts):
    """Outline points in units of one, turned and moved to a place on the pop."""
    a = radians(deg)
    return [(X_(x) + size * UX * (p * cos(a) - q * sin(a)), Y_(z) - size * UZ * (p * sin(a) + q * cos(a))) for p, q in pts]


def lemon(x, z, r, rind, flesh):
    X, Y, q, h = X_(x), Y_(z), r * UX, r * UZ
    ell(X, Y, q, h, rind); ell(X, Y, q * .86, h * .86, 'fffbe0'); ell(X, Y, q * .78, h * .78, flesh)
    for i in range(8):
        t = tau * i / 8 + .2; line([(X, Y), (X + q * .8 * cos(t), Y + h * .8 * sin(t))], 'fffbe0', 8)


def starfish(x, z, r, deg, c, dots):
    pts = [(cos(tau * i / 60) * (.62 + .38 * cos(5 * tau * i / 60)), sin(tau * i / 60) * (.62 + .38 * cos(5 * tau * i / 60))) for i in range(60)]
    poly(turned(x, z, deg, r, pts), c)
    for i in range(5):
        for k in (.25, .48, .70):
            t = tau * i / 5; p = turned(x, z, deg, r, [(k * cos(t), k * sin(t))])[0]; ell(*p, 7, 7.5, dots)


def fish(x, z, r, deg, c, fin):
    body = [(cos(t), .55 * sin(t)) for t in np.linspace(0, tau, 40)]
    poly(turned(x, z, deg, r, [(-.8, 0), (-1.55, .55), (-1.35, 0), (-1.55, -.55)]), fin); poly(turned(x, z, deg, r, [(-.3, .45), (.1, .95), (.4, .4)]), fin)
    poly(turned(x, z, deg, r, body), c)
    for k in (-.35, 0.05): line(turned(x, z, deg, r, [(k + .12 * cos(t), .46 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 9)]), 'fff4d8', 10)
    e = turned(x, z, deg, r, [(.58, .12)])[0]; ell(*e, 18, 20, 'ffffff'); ell(e[0] + 3, e[1], 10, 11, '0b1b30')


def flipflop(x, z, r, deg, c, strap):
    sole = [((.42 + .07 * sin(t)) * cos(t), sin(t)) for t in np.linspace(0, tau, 40)]
    poly(turned(x, z, deg, r, sole), c); line(turned(x, z, deg, r, [(-.36, -.1), (0, .55), (.36, -.1)]), strap, 18)


BANDS = [                             # three colours from top to bottom, each (dark, light)
    (('d40f5c', 'ff4f8c'), ('f79a00', 'ffd22e'), ('00899f', '22cfd0')),
    (('4f9c0c', '9fdc2c'), ('bfe3ef', 'f4fdff'), ('cf1436', 'ff4d5e')),
    (('0b4fc4', '2f95ff'), ('9fe0ee', 'e6fbff'), ('ea4a10', 'ff8f2e')),
]
for n, bands in enumerate(BANDS):
    canvas('pop%d' % n, 'ffffff')
    h, w = H, W
    gz, gx = np.linspace(.92, 3.18, 400), np.linspace(-.66, .66, 400)          # back from the picture to the pop
    zz = np.interp(LOW_Z + SHEET_Z - np.arange(h) / Z / UZ, [unroll_z(v) for v in gz], gz)[:, None]
    mx = np.interp(np.arange(w) / Z / UX - SHEET_X / 2, [unroll_x(v) for v in gx], gx)[None, :]
    out = np.zeros((h, w, 3), 'f')
    edges = [9., 2.36, 1.62, -9.]     # where one colour runs into the next
    for k, (lo, hi) in enumerate(bands):
        a, b = min(edges[k], 3.22), max(edges[k + 1], .88)
        t = ((zz - b) / (a - b)).clip(0, 1)[..., None]
        c = np.array(hx(lo)) * (1 - t) + np.array(hx(hi)) * t
        wave = .035 * np.sin(mx * 9 + k * 2.1 + n) + .018 * np.sin(mx * 21 + k)
        m = ((edges[k] + wave - zz) / .035 + .5).clip(0, 1)[..., None]     # a short soft run, like syrup in ice
        out = out * (1 - m) + c * m
    glow = (np.abs(mx) / .66).clip(0, 1) ** 5 * .30                        # light comes through where it is thin
    out = out * (1 - glow[..., None]) + 255 * glow[..., None]
    im = Image.fromarray(np.uint8(out.clip(0, 255))); d = ImageDraw.Draw(im)

    def inside():                     # what was in the sea when it froze
        c = (('ffb000', 'fff4d8'), ('f8413a', 'fff4d8'), ('ff7a1f', 'fff4d8'))[n]
        lemon(-.43, 2.86, .135, 'ffc21c', 'ffe45c')
        starfish(.02, 2.80, .125, 20, *c)
        fish(.36, 1.50, .125, 24, ('ff8a1c', 'ffc21c', '18b9c9')[n], ('e2560f', 'f08a06', '0a7f90')[n])
        flipflop(-.42, 1.28, .19, 24, ('f8413a', '0b4a8c', '0f7fd0')[n], 'fff4d8')
        starfish(.44, 1.10, .10, -10, ('ff5c9c', 'ffc21c', 'ffe45c')[n], 'fff4d8')
    layer(inside, .88, 5)
    rs = random.Random(n + 3)

    def bubbles():
        for _ in range(70):
            x, z, r = rs.uniform(-.62, .62), rs.uniform(.98, 3.1), rs.choice((5, 6, 8, 12))
            ell(X_(x), Y_(z), r, r, 'ffffff')
    layer(bubbles, .50, 2)
    a = np.asarray(im).astype('f')    # frost: thick on top and along the rim, a dusting everywhere
    grain = field(w, h, 7) * .6 + field(w, h, 26) * .8 + field(w, h, 90) * .5
    cap = ((zz - 2.93) / .22).clip(0, 1) + .55 * ((1.06 - zz) / .15).clip(0, 1) + .40 * ((np.abs(mx) - .52) / .12).clip(0, 1)
    f = ((cap * 1.7 + grain * .42 - .95) * 2.2).clip(0, .86)
    a = a * (1 - f[..., None]) + np.array((244, 252, 255)) * f[..., None]
    im = Image.fromarray(np.uint8(a.clip(0, 255)))
    rough = np.asarray(Image.fromarray((f * 255).astype(np.uint8)).resize(R['pop%d' % n][2:], Image.Resampling.BILINEAR)) / 255 * .45
    stamp('pop%d' % n, .13, 0, 1.2, 0, rough)

    # ---- the inside: the same three colours, paler, full of ice crystals
    canvas('cut%d' % n, 'ffffff')
    h, w = H, W
    zz = 3.22 - 2.34 * np.arange(h)[:, None] / h
    out = np.zeros((h, w, 3), 'f')
    for k, (lo, hi) in enumerate(bands):
        m = ((edges[k] + .03 * np.sin(np.arange(w)[None, :] / w * 9) - zz) / .05 + .5).clip(0, 1)[..., None]
        out = out * (1 - m) + np.array(mix(hi, 'ffffff', .42)) * m
    cry = np.abs(field(w, h, 14) + .6 * field(w, h, 40))
    out = out * (1 + .10 * (cry[..., None] - .8)) + 40 * (cry[..., None] < .08)
    im = Image.fromarray(np.uint8(out.clip(0, 255))); d = ImageDraw.Draw(im)
    stamp('cut%d' % n, .42, 0, 2)

# ---- the stick. In the road you only read WINNER!
for name in ('stick', 'stickb'):
    canvas(name, 'd99c55', 'f3cb8a')
    rs = random.Random(name)
    for _ in range(46):
        y = rs.uniform(0, 320); q = rs.uniform(-9, 9); f0 = rs.uniform(0, 6)
        line([(x, y + q * sin(x / 420 + f0)) for x in range(0, 2100, 60)], rs.choice(('c98a48', 'ffe0a6', 'e3b069')), rs.uniform(1.5, 5))
    if name == 'stick':
        txt(470, 156, 142, 'WINNER!', 'b5161d'); txt(1390, 88, 104, '1 FREE', '0b1b30'); txt(1390, 218, 116, 'SURFER', '0b1b30')
    else:
        txt(1000, 84, 82, 'WHY DID THE SURFER CROSS THE ROAD?', '0b1b30'); txt(1000, 220, 96, 'TO GET TO THE OTHER TIDE', 'b5161d')
    stamp(name, .62, 0, 3)

atlas.resize((2048, 2048), Image.Resampling.LANCZOS).save(HERE + '/maps/IcePop_Paint.png')
orm.resize((2048, 2048), Image.Resampling.BOX).save(HERE + '/maps/IcePop_ORM.png')
