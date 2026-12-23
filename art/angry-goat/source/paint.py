"""Paints the colour map and the roughness map of the goat. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches Grandpa and the weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
helpers = open(os.path.join(HERE, '..', '..', 'super-weapons', 'source', 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("eye('eye')")]
exec(helpers)
from PIL import ImageFilter, ImageOps


def rect(x0, y0, x1, y1, colour):
    d.rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), hx(colour))


def soft(x, y, a, b, colour, strength=235, blur=9):
    """A soft-edged blot, for blushes and shadows."""
    global d
    spot = Image.new('L', (W // 8, H // 8), 0)
    ImageDraw.Draw(spot).ellipse([v * Z / 8 for v in (x - a, y - b, x + a, y + b)], fill=strength)
    im.paste(Image.new('RGB', (W, H), hx(colour)), (0, 0), spot.filter(ImageFilter.GaussianBlur(blur)).resize((W, H), Image.Resampling.BICUBIC))
    d = ImageDraw.Draw(im)


def times(k):
    """Multiplies the picture with a field, for folds and weave."""
    global im, d
    im = Image.fromarray(np.uint8((np.asarray(im).astype('f') * k[..., None]).clip(0, 255)))
    d = ImageDraw.Draw(im)


def strands(n, colours, length, width, seed, y0=0, y1=1, wave=3., size=512):
    """Combed hair. The strands run up the picture and wrap round its sides."""
    q = random.Random(seed)
    for i in range(n):
        x, y = q.uniform(0, size), q.uniform(y0, y1) * size
        l, w, c, a = q.uniform(*length), q.uniform(*width), q.choice(colours), q.uniform(0, tau)
        p = [(x + wave * sin(a + k * .9), y + l * k / 5) for k in range(6)]
        for s in (-size, 0, size):
            if -20 < x + s < size + 20: line([(u + s, v) for u, v in p], c, w)


# ---- the eye of a goat: amber, with a pupil like a letter box
canvas('eye', 'fffdf4', k=1.6)
r = 98
for k in range(40): t = 1 - k / 40; ell(160, 160, r * t, r * t, mix('d8560a', 'ffc92e', (k / 40) ** .8))
rs = random.Random(4)
for k in range(80):
    t = rs.uniform(0, tau); a, b = r * .45, r * rs.uniform(.75, .97)
    line([(160 + a * cos(t), 160 + a * sin(t)), (160 + b * cos(t), 160 + b * sin(t))], rs.choice(['e88414', 'ffe27a']), 1.8)
d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx('5a1c08'), width=int(9 * Z))
d.rounded_rectangle(((160 - 70) * Z, (160 - 23) * Z, (160 + 70) * Z, (160 + 23) * Z), 18 * Z, hx('0a0a18'))
ell(160 - 34, 160 - 38, 24, 24, 'ffffff'); ell(160 + 40, 160 + 34, 11, 11, 'ffeec0')
stamp('eye', .1, 0, .6)

# ---- fleece: white, combed down, darker towards the tips so that the layers show
canvas('fleece', 'c9bfc6', 'fffaf0', k=1)
strands(620, ['ffffff', 'fffdf6', 'e8dfe0', 'd9cfd6', 'fff6e4'], (110, 300), (2, 6), 3, -.2, 1, 2.2, 1024)
strands(150, ['b9adba', 'c8bcc6'], (90, 240), (1.5, 3.5), 5, -.1, 1, 2.2, 1024)
stamp('fleece', .62, 0, 1.6)

# ---- the face: up is the nose. The middle of the picture is the top of his head, the sides are the chin
canvas('face', 'fffaf0', 'fffaf0', k=1)
strands(520, ['ffffff', 'f3ebe6', 'e6dcdc', 'fff4e2'], (30, 90), (2, 5), 8, -.05, 1, 4, 1024)
rs = random.Random(6)
for i in range(130):                  # bare skin on the muzzle, with fur growing into it
    x = i * 1024 / 128 - 4; e = 238 + rs.uniform(-34, 34)
    poly([(x - 9, -5), (x + 9, -5), (x + 7, e - 40), (x, e), (x - 7, e - 40)], mix('f3b79c', 'efab92', rs.random()))
rect(0, 0, 1024, 150, 'f1ae94')
soft(512, 90, 380, 60, 'f8c4ac', 190, 10)
for s in (-1, 1): soft(512 + s * 262, 330, 74, 62, 'f79a8c', 150, 9)
for i in range(3):                    # frown lines between the eyes
    x = 512 + (i - 1) * 26; line(bez((x, 470), (x + (i - 1) * 8, 500), (x - (i - 1) * 4, 545)), 'c9a9a2', 5)
for s in (-1, 1):                     # freckles where his whiskers would be
    for a, c in ((150, 170), (176, 146), (190, 180), (164, 200)): ell(512 + s * a, c, 6, 6, 'c7705c')
stamp('face', .55, 0, 1.6)

# ---- eyebrows and other dark tufts
canvas('brow', '2a1a22', '6a4338', k=1)
strands(300, ['6e463a', '3c262c', '2a1a22', '7c5244'], (40, 140), (2, 5), 9, -.1, 1, 4)
stamp('brow', .6, 0, 2)

# ---- legs: white at the top, sandy and dusty at the bottom
canvas('leg', 'b98d72', 'fffaf0', k=1)
strands(280, ['ffffff', 'f0e6de', 'e3d2c4'], (30, 90), (2, 5), 12, -.1, .75, 3)
strands(110, ['a47a62', 'd0a88a'], (20, 60), (2, 4), 13, .6, 1, 3)
stamp('leg', .6, 0, 2)

# ---- horns: growth rings, dark at the root and at the tip. Up is the tip
canvas('horn', 'b98850', 'e8c890', k=1)
strands(260, ['d9b070', 'f3dcae', 'a97a44', 'c99a5c'], (120, 500), (2, 5), 14, -.3, 1, 3, 1024)
for i in range(17):
    y = 1010 - i * 54 - i * i * .4
    line([(x, y + 7 * sin(x / 512 * tau * 2 + i)) for x in range(-10, 530, 18)], '8a5c30', 9); line([(x, y - 11 + 7 * sin(x / 512 * tau * 2 + i)) for x in range(-10, 530, 18)], 'f8e6bc', 5)
yy = np.linspace(1, 0, H)[:, None]
a = np.asarray(im).astype('f'); k = (np.clip((yy - .80) / .2, 0, 1) * .75 + np.clip((.10 - yy) / .1, 0, 1) * .45)[..., None]
im = Image.fromarray(np.uint8(a * (1 - k) + np.array(hx('4a3026')) * k)); d = ImageDraw.Draw(im)
stamp('horn', .36, 0, 2)

# ---- the beach towel, from the same shop as the deckchair. Left is the end in his mouth
def towel(name, mirrored):
    global im, d
    canvas(name, 'fff0d2', k=1)
    for i in range(9):
        x = i * 372 - 60
        rect(x, 0, x + 205, 768, 'ec3429'); rect(x + 275, 0, x + 303, 768, 'ffb81c')
    for y in (0, 728): rect(0, y, 3072, y + 40, '0f9a90')
    if mirrored: im = ImageOps.mirror(im); d = ImageDraw.Draw(im)
    x = 3072 - 2175 if mirrored else 2175
    d.rounded_rectangle(((x - 615) * Z, 178 * Z, (x + 615) * Z, 590 * Z), 60 * Z, hx('0b1b30'), outline=hx('ffb81c'), width=int(16 * Z))
    txt(x + 7, 374, 166, "GRANDPA'S", 'fff4d8')
    if mirrored: im = ImageOps.mirror(im); d = ImageDraw.Draw(im)      # you see this side from the other end
    yy, xx = np.mgrid[0:H, 0:W]
    times(1 - .055 * (((xx // 9) + (yy // 9)) % 2) - .03 * field(W, H, 7).clip(-1, 1))
    stamp(name, .88, 0, 3)


towel('towel', False)
towel('inside', True)

for picture, name, size in ((atlas, 'Goat_Paint', 2048), (orm, 'Goat_ORM', 1024)):
    picture.resize((size, size), Image.Resampling.LANCZOS).save(HERE + '/maps/%s.png' % name)
