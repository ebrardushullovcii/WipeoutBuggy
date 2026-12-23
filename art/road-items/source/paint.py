"""Paints the colour map and the roughness/metal map of the road items. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("canvas('five'")]
helpers = helpers.replace("os.path.join(D_,'..','..','screens'", "os.path.join(D_,'..','..','screens'")
exec(helpers)
from PIL import ImageFilter

eye('eye', ('123a78', '58b4f4'))      # Grandpa's are blue


def rect(x0, y0, x1, y1, colour):
    d.rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), hx(colour))


def soft(x, y, a, b, colour, strength=235, blur=9):
    """A soft-edged blot, for blushes and stains."""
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


def shade(bottom=.22, colour='0b1b30'):
    global im, d
    a = np.asarray(im).astype('f')
    v = (np.linspace(0, 1, a.shape[0]) ** 2.2 * bottom)[:, None, None]
    im = Image.fromarray(np.uint8((a * (1 - v) + np.array(hx(colour)) * v).clip(0, 255)))
    d = ImageDraw.Draw(im)


def daisy(x, y, r, petals='fff4d8', heart='ffc21c', n=8, rot=0):
    for i in range(n):
        t = tau * i / n + rot
        ell(x + r * .62 * cos(t), y + r * .62 * sin(t), r * .36, r * .36, petals)
    ell(x, y, r * .34, r * .34, heart)


def bolt(x, y, s, colour):
    poly([(x + a * s, y - b * s) for a, b in ((-.04, .93), (-.8, -.14), (-.09, -.11), (-.42, -.98), (.79, .21), (.12, .14), (.64, .93))], colour)


# ---- the race number, as on every part of the car
canvas('five', '0b1b30', k=1.2)
ell(160, 160, 156, 156, 'fff4d8'); ell(160, 160, 140, 140, '0b1b30'); ell(160, 160, 130, 130, 'ff9a1f'); txt(160, 154, 134, '05', 'fff4d8', 10)
stamp('five', .36)

# ================================================================== Grandpa
# ---- skin. u runs round the head with the face in the middle, v from chin to crown. 1024 x 768 units, up is up
canvas('skin', 'e99468', 'f8bb92')
rs = random.Random(12)
for s in (-1, 1):                     # rosy cheeks, like Nana's
    soft(512 + s * 128, 470, 74, 52, 'ee6a58', 215)
soft(512, 330, 120, 40, 'f3a47c', 120, 12)
for i in range(3):                    # forehead
    y = 176 + i * 25; w = 96 - i * 13
    pts = [(512 + x, y + 7 * sin(x / w * 2.6 + i)) for x in np.linspace(-w, w, 26)]
    line([(a, b + 3) for a, b in pts], 'fccaa6', 3); line(pts, 'c46a4a', 3.4)
for s in (-1, 1):
    for i in range(3):                # crow's feet
        a = radians(-24 + 24 * i); x, y = 512 + s * 172, 372
        line([(x + s * 6 * cos(a), y + 6 * sin(a)), (x + s * 40 * cos(a), y + 40 * sin(a))], 'c97354', 3)
    for i in range(2):                # laugh lines on the outside of the cheeks, well away from the mouth
        c = bez((512 + s * (212 + i * 17), 470), (512 + s * (232 + i * 17), 530), (512 + s * (206 + i * 15), 590))
        line([(a + s * 3, b) for a, b in c], 'fbc6a2', 3); line(c, 'cc7655', 3)
for _ in range(26):                   # age spots, on the crown and at the sides
    x, y = rs.uniform(0, 1024), rs.uniform(20, 330)
    if abs(x - 512) < 215 and y > 120:
        continue
    r = rs.uniform(5, 13); ell(x, y, r * 1.2, r, mix(im.getpixel((int(x * Z) % W, int(y * Z))), 'a85a34', .36))
stamp('skin', .42, 0, 2.0)

# ---- silver hair, runs both ways
canvas('hair', '9ba0c0', 'eceefa', k=2)
rs = random.Random(3)
for i in range(420):
    x = rs.uniform(-6, 262); w = rs.uniform(.6, 2.6)
    line([(x + 3 * sin(k * .8 + i), k * 32) for k in range(9)], rs.choice(['8d93b4', 'c6cae0', 'ffffff', 'a8adca']), w)
stamp('hair', .5, 0, 2)

# ---- the shout: top teeth, bottom teeth, tongue. The lip line is modelled
canvas('shout', '26050f', '4a0a20', k=2)
ell(192, 246, 122, 82, 'c22c48'); ell(192, 236, 106, 64, 'f0657a'); line([(192, 188), (192, 256)], 'c22c48', 7)
ell(192, 128, 15, 27, 'c22c48'); ell(189, 124, 9, 19, 'f0657a')                   # that thing at the back of the throat
for i in range(6):
    x = 42 + i * 51; h = 52 - 5 * abs(i - 2.5)
    d.rounded_rectangle((x * Z, -30 * Z, (x + 47) * Z, h * Z), 13 * Z, hx('fffdf0')); d.rounded_rectangle(((x + 37) * Z, -30 * Z, (x + 47) * Z, (h - 4) * Z), 6 * Z, hx('e8dfc4'))
d.rounded_rectangle((195 * Z, -30 * Z, 242 * Z, 49 * Z), 13 * Z, hx('ffc21c')); d.rounded_rectangle((201 * Z, -30 * Z, 212 * Z, 40 * Z), 5 * Z, hx('ffe98a'))
stamp('shout', .22, 0, 1.4)

# ---- vest, ribbed. shorts, with Nana's lightning bolts: she bought them
canvas('vest', 'e2dccb', 'fffaf0', k=2)
for i in range(32):
    line([(i * 8 + 1, 0), (i * 8 + 1, 256)], 'cfc6b2', 1.7); line([(i * 8 + 4.5, 0), (i * 8 + 4.5, 256)], 'ffffff', 1.5)
stamp('vest', .75, 0, 2)
canvas('shorts', '0a7f7c', '17b8a6', k=2)
for j in range(4):
    for i in range(4):
        x, y = (i * 64 + (32 if j % 2 else 0) + 16) % 256, j * 64 + 32
        if (i + j) % 2: bolt(x + 1.6, y + 2, 19, '04504f'); bolt(x, y, 19, 'ffd63c')
        else: ell(x, y, 11, 11, 'fff4d8'); ell(x, y, 6.5, 6.5, 'f8413a')
stamp('shorts', .62, 0, 3)

# ---- argyle socks
canvas('sock', '0b1b30', '1c3a58', k=2)
for j in range(5):
    for i in range(3):
        x, y = i * 64, j * 56
        poly([(x, y - 26), (x + 25, y), (x, y + 26), (x - 25, y)], 'f8413a' if (i + j) % 2 else '12a99b')
for j in range(-3, 9):
    for s in (-1, 1): line([(0, j * 56 + 28), (128, j * 56 + 28 + s * 112)], 'fff4d8', 1.4)
rect(0, 0, 128, 26, 'fff4d8'); rect(0, 8, 128, 15, 'f8413a')
stamp('sock', .8, 0, 3)

# ---- handkerchief: red with white dots, from the same shop as her ribbon
canvas('hanky', 'c3202c', 'f0463e', k=2)
rect(0, 0, 256, 12, 'fff4d8'); rect(0, 244, 256, 256, 'fff4d8')
for j in range(8):
    for i in range(8): ell(i * 32 + (16 if j % 2 else 0) + 8, j * 30 + 23, 6.6, 6.6, 'fffaf0')
stamp('hanky', .7, 0, 3)

# ---- deckchair canvas: wide stripes that you can see from the other end of the road
canvas('canvas', 'fff0cf', k=2)
for i in range(4):
    x = i * 64
    rect(x, 0, x + 36, 512, 'e8362c'); rect(x + 47, 0, x + 52, 512, 'ffb81c')
yy, xx = np.mgrid[0:H, 0:W]
times(1 - .05 * ((xx // 3 + yy // 3) % 2) - .025 * field(W, H, 5).clip(-1, 1))
for y in (9, 503):
    for i in range(26): line([(i * 10 + 2, y), (i * 10 + 7, y)], 'fff4d8' if (i * 10) % 64 < 36 else 'c92a1c', 1.8)
stamp('canvas', .85, 0, 3)

# ---- newspaper
canvas('paper', 'efe4c8', 'fbf4e0', k=2)
txt(192, 44, 41, 'THE DAILY NAP', '0b1b30')
line([(14, 74), (370, 74)], '0b1b30', 4); line([(14, 82), (370, 82)], '0b1b30', 1.6)
txt(192, 116, 45, 'NOTHING', 'b5161d'); txt(192, 160, 45, 'HAPPENED', 'b5161d')
rect(20, 196, 236, 356, '0b1b30'); rect(24, 200, 232, 352, '8fd6e4'); rect(24, 290, 232, 352, 'ecd09a'); ell(196, 232, 17, 17, 'ffd63c')
poly([(66, 326), (150, 244), (157, 250), (78, 332)], '9a4e22'); poly([(60, 268), (160, 332), (153, 338), (56, 276)], '9a4e22')     # an empty deckchair
poly(bez((60, 270), (96, 344), (150, 250)) + bez((150, 256), (100, 356), (58, 280)), 'e8362c')
rs = random.Random(5)
for x0, x1, y0, y1 in ((250, 366, 200, 352), (20, 126, 372, 498), (138, 246, 372, 498), (258, 366, 372, 498)):
    for k in range(int((y1 - y0) / 11)):
        line([(x0, y0 + k * 11), (x1 - (rs.uniform(10, 60) if k % 5 == 4 else 0), y0 + k * 11)], '7b7a72', 3.4)
stamp('paper', .85, 0, 2)

# ---- the parasol, seen from above. The sun is out, so he brought his own night
canvas('night', '16357e', '1f4aa6', k=2)
for i in range(4):                    # every other panel is a little darker
    poly([(256, 256)] + [(256 + 380 * sin(t), 256 - 380 * cos(t)) for t in np.linspace(tau * i / 4, tau * i / 4 + tau / 8, 9)], '122a68')
for i in range(8): t = tau * i / 8; line([(256, 256), (256 + 256 * sin(t), 256 - 256 * cos(t))], '0b1b44', 3)
for i in range(8):
    t = tau * (i + .5) / 8; x, y = 256 + 158 * sin(t), 256 - 158 * cos(t)
    if i % 4 == 1:
        ell(x, y, 46, 46, 'ffd63c'); ell(x + 21, y - 12, 39, 39, '1b4196' if i % 2 == 0 else '19398a')
    else: poly(starpts(x, y, 46, .46, 5, t), 'e08a08'); poly(starpts(x, y, 41, .46, 5, t), 'ffd63c')
    for s, r_, q_ in ((-.24, 92, 15), (.20, 214, 17), (-.27, 206, 12)): poly(starpts(256 + r_ * sin(t + s), 256 - r_ * cos(t + s), q_, .46, 5, s * 9), 'fff4d8')
stamp('night', .6, 0, 3)

# ---- signs
canvas('sign', 'fff4d8', k=2)
d.rounded_rectangle((8 * Z, 8 * Z, 504 * Z, 216 * Z), 24 * Z, outline=hx('b5161d'), width=int(8 * Z))
txt(256, 72, 78, 'DO NOT', 'b5161d'); txt(256, 152, 78, 'DISTURB', 'b5161d')
stamp('sign', .5, 0, 3)
canvas('quiet', 'ffc21c', k=2)
soft(288, 144, 200, 88, 'ffe45c', 235, 12)
txt(288, 142, 100, 'QUIET!', 'e02a26', 10, '0b1b30')
stamp('quiet', .4)

# ================================================================== Nana's things
# ---- big handbag: quilted teal leather, gold studs, chequered hem. 512 x 512 units
canvas('leather', '056b69', '1cbcaa', k=2)
step = 512 / 8
for i in range(-9, 18):
    for s in (-1, 1):
        a, b = (i * step, 0), (i * step + s * 512, 512)
        line([a, b], '03494c', 5); line([(a[0] + 3.4, a[1]), (b[0] + 3.4, b[1])], '5fe0cd', 1.8)
for j in range(17):
    for i in range(9):
        if (i + j) % 2 == 0:
            x, y = i * step, j * step / 1
            ell(x, y, 8.5, 8.5, '7a4604'); ell(x, y, 7, 7, 'ffc21c'); ell(x - 2, y - 2.4, 2.6, 2.6, 'fff2b0')
rect(0, 404, 512, 512, '0b1b30')
for j in range(2):
    for i in range(16):
        if (i + j) % 2: rect(i * 32, 424 + j * 32, i * 32 + 32, 456 + j * 32, 'fff4d8')
rect(0, 404, 512, 416, 'ffc21c'); rect(0, 496, 512, 512, 'f8413a')
stamp('leather', .36, 0, 3)

# ---- smaller handbag: red with white dots
canvas('dots', 'b81c28', 'f4483f', k=2)
for j in range(9):
    for i in range(8): ell(i * 64 + (32 if j % 2 else 0) + 16, j * 52 + 26, 15, 15, 'fffaf0')
rect(0, 420, 512, 512, '0b1b30'); rect(0, 420, 512, 432, 'ffc21c')
for i in range(8): bolt(i * 64 + 32, 471, 29, 'ffd63c')
stamp('dots', .36, 0, 3)

# ---- purse: yellow, with flowers she stitched on herself
canvas('purse', 'f09408', 'ffd640', k=2)
rs = random.Random(8)
for x, y, r, c in ((256, 236, 104, 'fff4d8'), (84, 150, 52, 'ff7fb4'), (430, 156, 56, '17b8a6'), (96, 350, 60, '17b8a6'), (420, 356, 52, 'ff7fb4'), (256, 446, 44, 'ff7fb4'), (256, 70, 40, '17b8a6')):
    daisy(x, y + 3, r * 1.04, 'b86a04', 'b86a04', rot=r); daisy(x, y, r, c, 'f8413a' if c == 'fff4d8' else 'fff4d8', rot=r)
for y in (18, 494):
    for i in range(34): line([(i * 15 + 3, y), (i * 15 + 10, y)], 'fff4d8', 4)
stamp('purse', .5, 0, 3)

# ---- lining: pink satin in soft folds
canvas('lining', 'e2508e', 'ff94c0', k=2)
yy, xx = np.mgrid[0:H, 0:W]
times(1 + .10 * np.sin(tau * xx / W * 7 + 1.2 * np.sin(tau * yy / H * 1.5)))
for i in range(5):
    for j in range(5): daisy(i * 56 + (28 if j % 2 else 0) + 14, j * 54 + 22, 10, 'fff4d8', 'ffc21c')
stamp('lining', .26, 0, 2)

canvas('check', '0b1b30', k=1)
for j in range(4):
    for i in range(16):
        if (i + j) % 2: rect(i * 32, j * 32, i * 32 + 32, j * 32 + 32, 'fff4d8')
stamp('check', .4)

canvas('tag', 'fff4d8', k=1)
d.rounded_rectangle((10 * Z, 10 * Z, 502 * Z, 246 * Z), 30 * Z, outline=hx('f8413a'), width=int(10 * Z))
txt(270, 82, 84, 'HANDS', 'b5161d'); txt(270, 170, 98, 'OFF!', 'b5161d')
stamp('tag', .5, 0, 3)

# ---- the cookie tin. Everybody knows what is really inside
canvas('tin', '0c4c9c', '1f78d8', k=1)
rect(0, 0, 1536, 20, 'ffc21c'); rect(0, 236, 1536, 256, 'ffc21c')
for i in range(2):
    txt(384 + i * 768, 126, 116, 'COOKIES', 'fff4d8', 8)
    for s in (-1, 1): daisy(384 + i * 768 + s * 345, 128, 40, 'ffd63c', 'f8413a')
stamp('tin', .28, .25, 2)
canvas('tinlid', '1f78d8', k=1.6)
ell(160, 160, 158, 158, 'ffc21c'); ell(160, 160, 142, 142, '1560b8')
for i in range(6):
    t = tau * i / 6; x, y = 160 + 86 * cos(t), 160 + 86 * sin(t)
    ell(x, y, 36, 36, 'a8641c'); ell(x, y - 2, 33, 33, 'f0b45c')
    for k in range(5): ell(x + 18 * cos(k * 2.4 + i), y - 2 + 18 * sin(k * 2.4 + i), 5, 5, '5a2c10')
ell(160, 160, 38, 38, 'a8641c'); ell(160, 158, 35, 35, 'f0b45c'); ell(160, 158, 14, 14, 'f8413a')
stamp('tinlid', .28, .2, 2)

canvas('bingo', 'fffaf0', k=2)
rect(0, 0, 192, 52, 'f8413a'); txt(96, 25, 40, 'BINGO', 'fff4d8')
rs = random.Random(21)
for j in range(5):
    for i in range(5):
        x, y = 22 + i * 37, 74 + j * 37
        rect(x - 16, y - 16, x + 16, y + 16, 'd8ecf4'); txt(x, y - 1, 17, str(rs.randint(1, 75)), '0b1b30')
        if j == 2 or rs.random() < .25: ell(x, y, 14, 14, 'ff7fb4')
stamp('bingo', .6, 0, 2)

atlas.save(HERE + '/maps/RoadItems_Paint.png', optimize=False)
orm.save(HERE + '/maps/RoadItems_ORM.png', optimize=False)
