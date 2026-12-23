"""Paints the colour map and the roughness/metal map of Alien abduction. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the other super weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("canvas('five'")]
exec(helpers.replace("os.path.join(D_,'..','..','screens'", "os.path.join(D_,'..','..','..','screens'"))


def rect(x0, y0, x1, y1, colour):
    d.rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), hx(colour))


def shade(top=.10, bottom=.22, colour='0b1b30'):
    """Darkens the lower edge a little and lightens the top, so big flat areas do not look like plastic."""
    global im, d
    a = np.asarray(im).astype(float)
    v = np.linspace(0, 1, a.shape[0])[:, None, None]
    a = a * (1 - bottom * v ** 2.2) + np.array(hx(colour)) * (bottom * v ** 2.2)
    a = a + (255 - a) * top * (1 - v) ** 2.5
    im = Image.fromarray(np.uint8(a.clip(0, 255)))
    d = ImageDraw.Draw(im)


def scuffs(n, w, h, light=.30, dark=.18, length=(3, 16), seed=1):
    r = random.Random(seed)
    for _ in range(n):
        x, y, l = r.uniform(0, w), r.uniform(0, h), r.uniform(*length)
        px = im.getpixel((min(W - 1, int(x * Z)), min(H - 1, int(y * Z))))
        up = r.random() < .7
        line([(x, y), (x + l, y + r.uniform(-2, 2))], mix(px, 'ffffff' if up else '0b1b30', light if up else dark), r.uniform(.5, 1.5))


def daisy(x, y, r, petals='fff4d8', heart='ffc21c', n=8, rot=0, sy=1.):
    for i in range(n):
        t = tau * i / n + rot
        ell(x + r * .62 * cos(t), y + r * .62 * sin(t) * sy, r * .36, r * .36 * sy, petals)
    ell(x, y, r * .34, r * .34 * sy, heart)


# ---- the race number, as on every part of the car
canvas('five', '0b1b30', k=1.6)
ell(160, 160, 156, 156, 'fff4d8'); ell(160, 160, 140, 140, '0b1b30'); ell(160, 160, 130, 130, 'ff9a1f'); txt(160, 154, 134, '05', 'fff4d8', 10)
stamp('five', .36)

# ---- Mum's skin. u runs round the head with the face in the middle, v from chin to crown. 1024 x 768 units
canvas('skin', '4fb83e', 'b4f268')
rs = random.Random(12)
for _ in range(150):      # freckles, like on a lizard: thick on the crown and the sides, none round the eyes
    x, y = rs.uniform(0, 1024), rs.uniform(10, 700)
    if abs(x - 512) < 235 and y > 210 and not (abs(x - 512) > 120 and 480 < y < 600):
        continue
    r = rs.uniform(4, 15) * (1.25 if y < 260 else .8)
    px = im.getpixel((int(x * Z) % W, min(H - 1, int(y * Z))))
    ell(x, y, r * 1.25, r, mix(px, '1f7a34', .42)); ell(x - r * .25, y - r * .25, r * .7, r * .5, mix(px, '2f9a3c', .22))
glow = Image.new('L', (W // 8, H // 8), 0)
g = ImageDraw.Draw(glow)
for s in (-1, 1):         # rouge on both cheeks
    cx, cy = (512 + s * 118) * Z / 8, 470 * Z / 8
    g.ellipse((cx - 64 * Z / 8, cy - 48 * Z / 8, cx + 64 * Z / 8, cy + 48 * Z / 8), fill=235)
from PIL import ImageFilter
glow = glow.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.Resampling.BICUBIC)
im.paste(Image.new('RGB', (W, H), hx('ff6f8e')), (0, 0), glow); d = ImageDraw.Draw(im)
stamp('skin', .34, 0, 2.0)

# ---- hair: violet strands, runs both ways
canvas('hair', '4b1f92', '9a5ae0', k=2)
rs = random.Random(3)
for i in range(420):
    x = rs.uniform(-6, 262); w = rs.uniform(.6, 2.6)
    line([(x + 3 * sin(k * .8 + i), k * 32) for k in range(9)], mix(rs.choice(['3a1470', '7a3cc8', 'b07af2', '5a2aa4']), 'ffffff', rs.uniform(0, .12)), w)
stamp('hair', .42, 0, 2)

# ---- dressing gown: quilted, with little rockets and stars
canvas('gown', 'e8468c', 'ff86b8', k=2)
for i in range(-8, 9):
    for s in (-1, 1):
        line([(i * 32, 0), (i * 32 + s * 256, 256)], 'c92e74', 2.2); line([(i * 32 + 1.6, 0), (i * 32 + 1.6 + s * 256, 256)], 'ffa8cc', 1.0)
for j in range(4):
    for i in range(4):
        x, y = i * 64 + (32 if j % 2 else 0) + 16, j * 64 + 32
        if (i + j) % 2:
            poly(starpts(x % 256, y, 15), 'fff4d8'); poly(starpts(x % 256, y, 9), 'ffd63c')
        else:
            x %= 256
            poly([(x - 9, y + 10), (x - 14, y + 19), (x - 5, y + 14)], 'f8413a'); poly([(x + 9, y + 10), (x + 14, y + 19), (x + 5, y + 14)], 'f8413a')
            poly(bez((x - 9, y + 13), (x - 14, y - 6), (x, y - 21)) + bez((x, y - 21), (x + 14, y - 6), (x + 9, y + 13)), 'fff4d8'); ell(x, y - 2, 4.4, 4.4, '12a99b')
stamp('gown', .7, 0, 3)

# ---- plastic curler: rows of holes
canvas('curler', 'f0468e', 'ff9cc6')
for j in range(5):
    for i in range(9):
        ell(i * 32 + (16 if j % 2 else 0), 26 + j * 51, 8.5, 13, 'a8175c'); ell(i * 32 + (16 if j % 2 else 0) + 1.5, 29 + j * 51, 6, 9, '6d1040')
stamp('curler', .3, 0, 2)

# ---- dust bag: old mattress ticking with a zip and stains. u runs round the bag with the front in the middle
canvas('bag', 'fff0cf', k=2)
for i in range(16):
    x = i * 32
    rect(x + 3, 0, x + 13, 512, 'f0503a'); rect(x + 17, 0, x + 19, 512, '12a99b'); rect(x + 22, 0, x + 24, 512, '12a99b')
a = np.asarray(im).astype(float)
yy, xx = np.mgrid[0:H, 0:W]
weave = 1 - .045 * ((xx // 3 + yy // 3) % 2) - .03 * field(W, H, 5).clip(-1, 1)
folds = 1 + .055 * np.sin(tau * xx / W * 9 + 1.4 * np.sin(tau * yy / H * 2))
a = a * (weave * folds)[..., None]
im = Image.fromarray(np.uint8(a.clip(0, 255))); d = ImageDraw.Draw(im)
shade(.05, .22, '7a4a22')
rs = random.Random(9)
for _ in range(16):       # sand and dust marks
    x, y, r = rs.uniform(0, 512), rs.uniform(270, 505), rs.uniform(5, 22)
    lay_ = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(lay_).ellipse([v * Z / 4 for v in (x - r * 1.5, y - r, x + r * 1.5, y + r)], fill=60)
    im.paste(Image.new('RGB', (W, H), hx('b98a4a')), (0, 0), lay_.filter(ImageFilter.GaussianBlur(r / 3)).resize((W, H))); d = ImageDraw.Draw(im)
stamp('bag', .82, 0, 3)

# ---- a patch sewn onto the bag
canvas('patch', '0b1b30', k=1.6)
rect(0, 0, 320, 320, 'fff4d8'); rect(10, 10, 310, 310, '12a99b')
for i in range(15):
    for q in ((14 + i * 20.5, 20), (14 + i * 20.5, 300)): line([(q[0], q[1]), (q[0] + 10, q[1])], 'fff4d8', 3.5)
    for q in ((20, 14 + i * 20.5), (300, 14 + i * 20.5)): line([(q[0], q[1]), (q[0], q[1] + 10)], 'fff4d8', 3.5)
txt(160, 82, 74, 'LOST', 'fff4d8', 7); txt(160, 152, 62, '&', 'ff8fc0', 7); txt(160, 228, 62, 'FOUND', 'ffd63c', 7)
stamp('patch', .7, 0, 3)

# ---- how full is it? The needle has long given up
canvas('gauge', '0b1b30', k=.8)
ell(160, 160, 158, 158, 'ffc21c'); ell(160, 160, 138, 138, 'fff4d8')
for k in range(36):
    t = radians(210 - 240 * k / 35); c = '58b51c' if k < 14 else 'ffb020' if k < 25 else 'e8242a'
    line([(160 + 100 * cos(t), 160 - 100 * sin(t)), (160 + 124 * cos(t), 160 - 124 * sin(t))], c, 12)
t = radians(-38); line([(160 - 20 * cos(t), 160 + 20 * sin(t)), (160 + 112 * cos(t), 160 - 112 * sin(t))], 'b5161d', 13); ell(160, 160, 19, 19, '0b1b30'); txt(160, 252, 52, 'FULL', 'b5161d')
stamp('gauge', .2)

# ---- telephone dial
canvas('dial', 'fff4d8', k=.8)
ell(160, 160, 156, 156, '0b1b30'); ell(160, 160, 148, 148, 'fff4d8')
for i in range(10):
    t = radians(60 + i * 30); x, y = 160 + 110 * cos(t), 160 - 110 * sin(t); ell(x, y, 25, 25, '0b1b30'); ell(x, y, 21, 21, 'ff7a58'); txt(x, y - 2, 28, str((i + 1) % 10), 'fff4d8')
ell(160, 160, 62, 62, 'f8413a'); poly([(160 + 3.1 * (16 * sin(q) ** 3), 164 - 3.1 * (13 * cos(q) - 5 * cos(2 * q) - 2 * cos(3 * q) - cos(4 * q))) for q in np.linspace(0, tau, 60)], 'fff4d8')
stamp('dial', .3)

# ---- porthole with gingham curtains
canvas('window', '0b1b30', k=.8)
ell(160, 160, 158, 158, 'ffd640'); ell(160, 160, 134, 134, 'ffe9a0')
for s in (-1, 1):
    c = [(160 + s * 134 * cos(q), 160 - 134 * sin(q)) for q in np.linspace(-1.25, 1.35, 30)] + bez((160 + s * 30, 30), (160 + s * 34, 190), (160 + s * 92, 210)) + [(160 + s * 60, 280)]
    poly(c, 'f8413a')
    for i in range(6): line([(160 + s * (52 + i * 17), 60 + i * 12), (160 + s * (66 + i * 15), 250 - i * 9)], 'fff4d8', 6)
rect(26, 148, 294, 160, 'e08a08')
stamp('window', .3)

# ---- boards that did not fit into the bag
for name, base, stripe in (('board1', '12a99b', 'ffd63c'), ('board2', 'ff7a18', 'fff4d8')):
    canvas(name, base, mix(base, 'ffffff', .25)); rect(116, 0, 140, 576, stripe); rect(60, 0, 74, 576, stripe); rect(182, 0, 196, 576, stripe)
    for y in (150, 330): poly(starpts(128, y, 64), 'fff4d8'); poly(starpts(128, y, 48), 'f8413a')
    scuffs(120, 256, 576, seed=4); stamp(name, .25, 0, 2)

# ---- the mouth in the middle of a telling-off: top teeth, tongue. The lip line is modelled in dark green
canvas('nag', '26050f', '5a0e28', k=2)
ell(192, 236, 128, 74, 'c22c48'); ell(192, 226, 112, 58, 'f0657a'); line([(192, 186), (192, 256)], 'c22c48', 7)
for i in range(6):
    x = 42 + i * 51; h = 58 - 5 * abs(i - 2.5)
    d.rounded_rectangle(((x) * Z, -30 * Z, (x + 47) * Z, h * Z), 13 * Z, hx('fffdf0')); d.rounded_rectangle(((x + 36) * Z, -30 * Z, (x + 47) * Z, (h - 4) * Z), 6 * Z, hx('e8dfc4'))
stamp('nag', .24, 0, 1.6)

# ---- signs
canvas('sign', '0e2c4c', '1c4a74', k=2)
d.rounded_rectangle((7 * Z, 7 * Z, 761 * Z, 153 * Z), 30 * Z, outline=hx('ffd63c'), width=int(5 * Z))
txt(384, 76, 80, 'MOTHERSHIP', 'fff4d8', 8, 'd81f78')
for x in (45, 723): daisy(x, 80, 25)
scuffs(90, 768, 160, seed=8); stamp('sign', .32, 0, 3)
canvas('callmum', 'f8413a', k=2)
d.rounded_rectangle((5 * Z, 5 * Z, 379 * Z, 91 * Z), 14 * Z, outline=hx('fff4d8'), width=int(4 * Z)); txt(192, 45, 58, 'CALL MUM', 'ffd63c', 7)
stamp('callmum', .35)

# ---- hull top: cream enamel, eight panels, daisies, a coral ring at the bottom. v runs outwards from the cockpit (1) to the rim (0)
canvas('hull', 'efd59c', 'fff1cc', k=1)
rect(0, 690, 4096, 768, 'd8361f'); rect(0, 676, 4096, 690, '0b1b30'); rect(0, 0, 4096, 60, '12a99b'); rect(0, 60, 4096, 72, '0b1b30')
for i in range(12):
    x = i * 4096 / 12
    line([(x + 2, 72), (x + 2, 676)], 'c9ae78', 7); line([(x + 9, 72), (x + 9, 676)], 'fffdf2', 4)
    for y in (104, 640):
        for q in (26, 316): ell(x + q, y, 9, 9, 'b89a62'); ell(x + q - 2, y - 2, 6, 6, 'fff6dc')
    c = ('f8418c', '12a99b', 'ffb020', '2f8cf0')[i % 4]
    daisy(x + 170, 372, 150, petals=c, heart='fff4d8', rot=i * .3)
    for q, w, r in ((66, 190, 44), (276, 540, 52), (278, 176, 32), (70, 566, 34)): daisy(x + q, w, r, petals=('12a99b', 'ffb020', '2f8cf0', 'f8418c')[i % 4], heart='fff4d8', rot=q)
scuffs(900, 4096, 768, .35, .14, (6, 40), 2); stamp('hull', .44, 0, 3)

# ---- bumper: coral with a cream line, bumped into a few asteroids
canvas('rim', 'c92a1c', 'f8583c')
rect(0, 100, 4096, 156, 'fff4d8'); rect(0, 90, 4096, 100, '0b1b30'); rect(0, 156, 4096, 166, '0b1b30')
scuffs(700, 4096, 256, .45, .25, (8, 60), 5)
rs = random.Random(6)
for _ in range(26):
    x, y, r = rs.uniform(0, 4096), rs.uniform(20, 236), rs.uniform(8, 22); poly([(x + r * rs.uniform(.6, 1.6) * cos(q) * 1.6, y + r * rs.uniform(.6, 1.1) * sin(q)) for q in np.linspace(0, tau, 11)[:-1]], '8c9caa'); poly([(x + 2 + r * .6 * cos(q) * 1.6, y + 2 + r * .6 * sin(q)) for q in np.linspace(0, tau, 9)[:-1]], '5c6c7a')
stamp('rim', .34, 0, 3)

# ---- underside, the part the player sees most: teal with big petals round the nozzle, panel lines, rivets. v from the nozzle (0) to the rim (1)
canvas('under', '0a5f66', '16a89a')
rect(0, 0, 4096, 46, '0b1b30'); rect(0, 46, 4096, 60, 'ffd640')
for i in range(16):
    x = i * 256
    petal = bez((x + 16, 640), (x + 6, 220), (x + 128, 150)) + bez((x + 128, 150), (x + 250, 220), (x + 240, 640))
    poly(petal, '0b1b30'); poly([(128 + x + (a - 128 - x) * .93, 640 - (640 - b) * .965) for a, b in petal], 'fff0cf' if i % 2 else 'f8564a')
    line([(x, 60), (x, 640)], '084a52', 6)
    for y in (90, 150): ell(x + 24, y, 9, 9, '063c44'); ell(x + 22, y - 2, 6, 6, '5fd8c6')
shade(.0, .30); scuffs(500, 4096, 640, .28, .2, (6, 36), 7); stamp('under', .36, 0, 3)

# ---- nozzle: hazard stripes gone domestic
canvas('nozzle', 'fff4d8')
for i in range(-2, 34): poly([(i * 64, 256), (i * 64 + 32, 256), (i * 64 + 96, 0), (i * 64 + 64, 0)], 'd81f78')
rect(0, 0, 2048, 18, '0b1b30'); rect(0, 238, 2048, 256, '0b1b30'); scuffs(260, 2048, 256, .4, .25, (5, 40), 3); stamp('nozzle', .35, 0, 3)

atlas.save(HERE + '/maps/Abduction_Paint.png', optimize=False)
orm.save(HERE + '/maps/Abduction_ORM.png', optimize=False)
