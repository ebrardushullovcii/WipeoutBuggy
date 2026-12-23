"""Paints the colour map and the roughness/metal map of Joyride. Needs Pillow and NumPy: python paint.py

The drawing helpers and the swatch recipe come from super-weapons/source/paint.py, so the paint matches the other weapons.
walkabout/source/paint.py starts with this file too, up to the line that says so.
"""
import os

HERE = globals().get('PAINT_HERE') or os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
helpers = helpers[:helpers.index("eye('eye')")]
helpers = helpers.replace("os.path.join(D_,'..','..','screens'", "os.path.join(D_,'..','..','..','screens'").replace('N=4096', 'N=2048').replace('__file__', '%r' % os.path.join(HERE, 'paint.py'))
exec(helpers)
from PIL import ImageFilter


def rect(x0, y0, x1, y1, colour):
    d.rectangle((x0 * Z, y0 * Z, x1 * Z, y1 * Z), hx(colour))


def scuffs(n, w, h, light=.30, dark=.18, length=(3, 16), seed=1):
    """Short scratches, lighter or darker than the paint below."""
    r = random.Random(seed)
    for _ in range(n):
        x, y, l = r.uniform(0, w), r.uniform(0, h), r.uniform(*length)
        px = im.getpixel((min(W - 1, int(x * Z)), min(H - 1, int(y * Z))))
        up = r.random() < .7
        line([(x, y), (x + l, y + r.uniform(-1.5, 1.5))], mix(px, 'ffffff' if up else '0b1b30', light if up else dark), r.uniform(.4, 1.2))


def soft(shape, colour, blur, alpha=255):
    """Lays a blurred shape over the canvas. shape(draw, k) draws it in white at a quarter of the size."""
    global im, d
    m = Image.new('L', (W // 4, H // 4), 0)
    shape(ImageDraw.Draw(m), Z / 4)
    m = m.filter(ImageFilter.GaussianBlur(blur * Z / 4)).resize((W, H), Image.Resampling.BICUBIC).point(lambda v: v * alpha // 255)
    im.paste(Image.new('RGB', (W, H), hx(colour)), (0, 0), m)
    d = ImageDraw.Draw(im)


def save(name):
    os.makedirs(os.path.join(HERE, 'maps'), exist_ok=True)
    atlas.save(os.path.join(HERE, 'maps', name + '_Paint.png'))
    orm.save(os.path.join(HERE, 'maps', name + '_ORM.png'))
    print('OUT painted', name)


# ---- everything below is Joyride's own
canvas('five', '0b1b30', k=.8)
ell(160, 160, 156, 156, 'fff4d8'); ell(160, 160, 140, 140, '0b1b30'); ell(160, 160, 130, 130, 'ff9a1f'); txt(160, 154, 134, '05', 'fff4d8', 10)
stamp('five', .36)

# ---- top of the hull: cream enamel in twelve panels, a coral band outside, and racing stripes from the nose to the tail.
# u runs round the saucer with the nose in the middle, v from the rim (0) up to the cockpit (1)
canvas('hull', 'efd59c', 'fff3d2')
for i in range(12):
    x = (i + .5) * 2048 / 12
    line([(x, 0), (x, 384)], 'cdb27c', 4); line([(x + 4, 0), (x + 4, 384)], 'fffdf2', 2)
    for y in (24, 250):
        for q in (-12, 14): ell(x + q, y, 4.5, 4.5, 'b89a62'); ell(x + q - 1, y - 1, 3, 3, 'fff6dc')
rect(0, 282, 2048, 384, 'e8402c'); rect(0, 276, 2048, 283, '0b1b30'); rect(0, 330, 2048, 342, 'fff4d8')
for c in (0, 1024, 2048):                       # stripes get wider towards the rim, because the ring is longer there
    for s in (-1, 1):
        for a, b_, col in ((16, 60, '12a99b'), (68, 80, 'ff9a1f')):
            poly([(c + s * a, 0), (c + s * b_, 0), (c + s * b_, 276), (c + s * a, 276)], col)
# hot rod flames that start at the stripes on the nose and lick backwards on both sides
flame = Image.new('L', (W // 2, H // 2), 0); q = ImageDraw.Draw(flame)
for s in (-1, 1):
    at = lambda x, y: ((1024 + s * x) * Z / 2, y * Z / 2)
    q.polygon([at(*p) for p in ((70, 14), (200, 14), (200, 262), (70, 262))], fill=255)
    for y, w, l, up in ((42, 30, 300, -14), (98, 34, 470, 10), (152, 32, 360, -16), (204, 34, 520, 8), (244, 22, 270, 6)):
        q.polygon([at(*p) for p in bez((150, y - w), (150 + l * .45, y - w * 1.1), (150 + l * .55, y + up * 2.6), (150 + l, y + up)) + bez((150 + l, y + up), (150 + l * .62, y + up * 3 + w * .8), (150 + l * .4, y + w * 1.1), (150, y + w))], fill=255)
for grow_, col in ((9, '0b1b30'), (1, 'f8413a'), (-13, 'ff9a1f'), (-27, 'ffd63c')):
    m = flame.filter(ImageFilter.MaxFilter(grow_ * 2 + 1) if grow_ > 0 else ImageFilter.MinFilter(-grow_ // 2 * 2 + 1)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: max(0, min(255, (v - 118) * 18)))
    im.paste(Image.new('RGB', (W, H), hx(col)), (0, 0), m.resize((W, H), Image.Resampling.BICUBIC))
d = ImageDraw.Draw(im)
for s in (-1, 1): rect(1024 + min(s * 16, s * 60), 0, 1024 + max(s * 16, s * 60), 276, '12a99b'); rect(1024 + min(s * 66, s * 80), 0, 1024 + max(s * 66, s * 80), 276, '0b1b30')
rect(0, 276, 2048, 283, '0b1b30'); rect(0, 283, 2048, 330, 'e8402c')
scuffs(420, 2048, 384, .35, .16, (4, 22), 2)
stamp('hull', .34, 0, 3)

# ---- belly: navy and grey segments with a cream ring
canvas('under', '1c3a58', '0e2440')
for i in range(24): rect(i * 2048 / 24, 0, (i + .5) * 2048 / 24, 118, 'd8c494' if i % 2 else 'c9b27c')
rect(0, 118, 2048, 126, 'ffc21c')
for i in range(48): ell((i + .5) * 2048 / 48, 150, 4, 4, '8fa6b8')
scuffs(260, 2048, 192, .3, .2, (5, 30), 3); stamp('under', .45, 0, 3)

# ---- rim
canvas('rim', 'c92a1c', 'ff6a48'); rect(0, 34, 2048, 60, 'fff4d8'); rect(0, 30, 2048, 34, '0b1b30'); rect(0, 60, 2048, 64, '0b1b30'); scuffs(260, 2048, 96, .5, .3, (5, 40), 5); stamp('rim', .28, 0, 3)

# ---- the folded roof: striped canvas. u along the bow
canvas('roof', 'fff4d8', k=1)
for i in range(16): rect(i * 64, 0, i * 64 + 32, 96, '12a99b')
soft(lambda q, k: [q.rectangle((0, y * k, 1024 * k, (y + 9) * k), fill=120) for y in (0, 44, 88)], '0b1b30', 5, 130)
scuffs(200, 1024, 96, .1, .2, (2, 9), 7); stamp('roof', .85, 0, 4)

# ---- the scarf: broad stripes, knitted. u along the scarf, the end with the badge is u = 1
canvas('scarf', 'e8242a')
for i in range(12):
    if i % 2: rect(i * 1024 / 12, 0, (i + 1) * 1024 / 12, 96, 'fff4d8')
for x in range(0, 1024, 6): line([(x, 0), (x + 3, 96)], mix(im.getpixel((min(W - 1, int((x + 3) * Z)), 60)), '0b1b30', .13), 1.1)
for y in range(0, 96, 7): line([(0, y), (1024, y)], 'c8a89c' if 0 else mix('e8242a', 'fff4d8', .35), .5)
stamp('scarf', .9, 0, 4)

# ---- the grin of a dog with his head out of a car window. 512 x 384 units, lips are modelled
canvas('grin', '26050f', '5a0e28')
ell(256, 330, 190, 130, 'b8243f'); ell(256, 342, 172, 122, 'ee5a72'); line([(256, 250), (256, 384)], 'c22c48', 8)
for i in range(8):
    x = 6 + i * 63; h = 88 - 3.2 * (i - 3.5) ** 2
    d.rounded_rectangle((x * Z, -40 * Z, (x + 59) * Z, h * Z), 17 * Z, hx('fffdf0')); d.rounded_rectangle(((x + 46) * Z, -40 * Z, (x + 59) * Z, (h - 5) * Z), 7 * Z, hx('e6dcc0'))
stamp('grin', .22, 0, 1.6)

# ---- an eye behind a goggle lens: the teal iris of all our characters, wide open, with the sky on the glass
canvas('goggle', 'f4fbf2', k=1.2)
for k in range(30): ell(160, 160, 160 - k * 1.6, 160 - k * 1.6, mix('a8dce8', 'f8fdf6', k / 30))
r = 78
for k in range(40): t = 1 - k / 40; ell(160, 160, r * t, r * t, mix('075a62', '2fe6cc', (k / 40) ** .7))
for k in range(90): t = random.uniform(0, tau); a, b_ = r * .60, r * random.uniform(.75, .97); line([(160 + a * cos(t), 160 + a * sin(t)), (160 + b_ * cos(t), 160 + b_ * sin(t))], random.choice(['0a7f80', '7df5e2']), 1.6)
d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx('052b38'), width=int(8 * Z)); ell(160, 160, r * .52, r * .52, '0a0a18')
ell(136, 132, 21, 21, 'ffffff'); ell(184, 187, 10, 10, 'c8f6ff')
soft(lambda q, k: (q.polygon([(v * k, w * k) for v, w in ((52, 120), (120, 46), (150, 38), (48, 158))], fill=255), q.polygon([(v * k, w * k) for v, w in ((46, 178), (172, 36), (186, 36), (48, 196))], fill=255)), 'ffffff', 1.5, 185)
stamp('goggle', .06, 0, .5)

# ---- number plate
canvas('plate', 'ffd63c', 'ffe678')
d.rounded_rectangle((8 * Z, 8 * Z, 632 * Z, 192 * Z), 26 * Z, outline=hx('0b1b30'), width=int(8 * Z)); txt(320, 94, 118, 'JOYRIDE', 'e8242a', 9, '0b1b30')
for x in (34, 606): ell(x, 30, 7, 7, '7a8c9a'); ell(x, 170, 7, 7, '7a8c9a')
scuffs(60, 640, 200, .3, .25, (4, 20), 8); stamp('plate', .34, 0, 3)

# ---- the seat: tufted leather
canvas('seat', 'd8321f', 'ff6a48')
for i in range(9):
    line([(i * 32, 0), (i * 32, 256)], 'a81c12', 3); line([(i * 32 + 4, 0), (i * 32 + 4, 256)], 'ff9a78', 2)
stamp('seat', .38, 0, 3)

# ---- his head. u runs round with the face in the middle, v from chin to crown. Freckles, rosy cheeks, a sunburnt crown
canvas('face', '43b03a', 'b2f062')
rs = random.Random(12)
for _ in range(90):
    x, y = rs.uniform(0, 1024), rs.uniform(10, 560)
    if abs(x - 512) < 250 and y > 130: continue
    q = rs.uniform(4, 13); px = im.getpixel((int(x * Z) % W, min(H - 1, int(y * Z)))); ell(x, y, q * 1.25, q, mix(px, '1f7a34', .40)); ell(x - q * .25, y - q * .25, q * .7, q * .5, mix(px, '2f9a3c', .2))
soft(lambda q, k: [q.ellipse(((512 + s * 196 - 60) * k, 372 * k, (512 + s * 196 + 60) * k, 458 * k), fill=230) for s in (-1, 1)], 'ff6f7e', 22, 190)
stamp('face', .32, 0, 2)

# ---- the fish in the net, wide awake
canvas('fisheye', 'fffdf4', k=.8); ell(160, 160, 70, 70, '0a0a18'); ell(138, 136, 24, 24, 'ffffff'); d.ellipse((4 * Z, 4 * Z, 316 * Z, 316 * Z), outline=hx('0b3a58'), width=int(12 * Z)); stamp('fisheye', .1, 0, .6)

# ---- his holiday shirt
canvas('shirt', 'ff6a4a', 'ff8a60')
for x, y, q, c in ((70, 80, 50, 'fff4d8'), (210, 50, 42, 'ffd63c'), (330, 110, 52, 'fff4d8'), (130, 200, 46, 'ffd63c'), (262, 220, 54, 'fff4d8'), (50, 310, 48, 'fff4d8'), (190, 340, 48, 'ffd63c'), (330, 330, 46, 'ffd63c')):
    for k in range(5): t = tau * k / 5 + x; ell(x + q * .5 * cos(t), y + q * .5 * sin(t), q * .42, q * .42, c)
    ell(x, y, q * .24, q * .24, 'e23a2c')
stamp('shirt', .7, 0, 3)
save('Joyride')
