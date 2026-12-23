"""Paints the twins' pictures for coast, desert and dam, and one roughness/metal picture.  python paint.py      needs Pillow and NumPy
Skin and board shape come from the crowd's own picture at half size. The letters are the game's font."""
import os, random
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import *
CROWD = '../../surfers/crowd/source/maps/surfer-crowd-'; FONT = '../../screens/fonts/BowlbyOne-Regular.ttf'
NAVY = '10264a'
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(c, str) else tuple(c)
mix = lambda a, b, t: tuple(round(x * (1 - t) + y * t) for x, y in zip(hx(a), hx(b)))


def noise(w, h, k):
    a = rnd.normal(0, 1, (max(2, h // k), max(2, w // k))).astype('f')
    return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))


def grain(im, amount):
    a = np.asarray(im).astype('f'); h, w = a.shape[:2]
    f = noise(w, h, 2) * .45 + noise(w, h, 14) * .7 + noise(w, h, 46) * .8
    return Image.fromarray(np.uint8((a * (1 + .0075 * amount * f[..., None])).clip(0, 255)))


def stamp(name, im, rough, metal=0, amount=3):
    x, y, w, h = R[name]
    atlas.paste(grain(im.resize((w, h), Image.Resampling.LANCZOS), amount), (x, y))
    r = (rough + .022 * noise(w, h, 9) + .03 * noise(w, h, 40)).clip(.04, 1)
    o = np.zeros((h, w, 3), np.uint8); o[..., 0] = 255; o[..., 1] = np.uint8(r * 255); o[..., 2] = round(metal * 255)
    orm.paste(Image.fromarray(o), (x, y))


def grad(w, h, a, b):
    t = np.linspace(1, 0, h)[:, None, None]
    return Image.fromarray(np.uint8(np.broadcast_to(np.array(hx(a)) * (1 - t) + np.array(hx(b)) * t, (h, w, 3))))


def letters(d, x, y, size, text, fill, wide=None):
    f = ImageFont.truetype(FONT, size)
    while wide and f.getlength(text) > wide: size -= 2; f = ImageFont.truetype(FONT, size)
    d.text((x, y), text, hx(fill), font=f, anchor='mm')


def colours(name):
    a, b, r, m, desert, dam = SW[name]
    return (*((desert if MAP == 'Desert' else dam if MAP == 'Dam' else None) or (a, b)), r, m)


def body():
    """Finn's skin from the crowd, with a grumpy mouth that both twins share, spotted shorts, and a board they argue about."""
    big = Image.open(CROWD + 'color.png').convert('RGB').crop((2048, 1024, 4096, 2048))
    rough = Image.open(CROWD + 'orm.png').convert('RGB'); k = rough.width / 4096
    rough = rough.crop((int(2048 * k), int(1024 * k), int(4096 * k), int(2048 * k))).resize((1024, 512), Image.Resampling.LANCZOS)
    # the smile disappears under a patch of his own skin, taken from beside it
    patch = big.crop((60, 320, 330, 470)); m = Image.new('L', patch.size, 0); ImageDraw.Draw(m).rounded_rectangle((26, 22, 243, 127), 30, fill=255)
    a = np.asarray(patch).astype('f'); ref = np.asarray(big.crop((470, 455, 560, 495))).reshape(-1, 3).mean(0); a = a + (ref - a.reshape(-1, 3).mean(0)) * .8
    big.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (512 - 135, 394 - 75), m.filter(ImageFilter.GaussianBlur(9)))
    # mouth: a big sulk, drawn four times too large. Clear skin stays under the nose
    Q = 4; w, h = 260, 130; im = Image.new('RGBA', (w * Q, h * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    X = lambda t: (130 + 92 * t) * Q
    top = [(X(t), (50 + 34 * abs(t) ** 2.1 - 3 * cos(3 * t)) * Q) for t in np.linspace(-1, 1, 41)]
    low = [(X(t), (50 + 34 * abs(t) ** 2.1 - 3 * cos(3 * t) + 30 * max(0, 1 - t * t) ** .55) * Q) for t in np.linspace(1, -1, 41)]
    ring = top + low
    d.line(ring + ring[:2], fill=hx('a8442e') + (255,), width=13 * Q, joint='curve'); d.polygon(ring, fill=hx('3a0c1c') + (255,))
    teeth = [(x, y + 1 * Q) for x, y in top[5:36]] + [(x, y + 13 * Q) for x, y in top[5:36]][::-1]
    d.polygon(teeth, fill=hx('fffaf0') + (255,)); d.rectangle((127 * Q, 47 * Q, 133 * Q, 63 * Q), fill=hx('3a0c1c') + (255,))      # the same gap in both
    d.line(top, fill=hx('5a1420') + (255,), width=5 * Q, joint='curve')
    for s in (-1, 1): d.arc(((130 + s * 100 - 11) * Q, 74 * Q, (130 + s * 100 + 11) * Q, 100 * Q), 180 if s < 0 else 270, 270 if s < 0 else 360, fill=hx('c4694a') + (255,), width=4 * Q)
    d.arc((108 * Q, 86 * Q, 152 * Q, 106 * Q), 20, 160, fill=hx('d88462') + (255,), width=4 * Q)
    im = im.resize((w, h), Image.Resampling.LANCZOS); big.paste(im, (512 - 130, 398 - 62), im)
    d = ImageDraw.Draw(big)
    # twins have twice the freckles
    random.seed(4)
    for s in (-1, 1):
        for _ in range(9): x, y, r = 512 + s * random.uniform(120, 185), random.uniform(272, 335), random.uniform(2, 4.4); d.ellipse((x - r, y - r, x + r, y + r), hx('b8603a'))
    # his orange scalp shows between the strands, so it gets their brown
    big.paste(grad(128, 128, '3a1608', '6e3214'), (1536, 640))
    # shorts, 512 x 256
    a, b = {'Coast': ('1446b0', '2f7cf0'), 'Desert': ('5a2a8c', '7c44b8'), 'Dam': ('e4e8ec', 'ffffff')}[MAP]
    big.paste(grad(512, 256, a, b), (512, 512))
    for i in range(9):
        for j in range(4):
            x, y = 512 + 30 + i * 57 + 28 * (j % 2), 512 + 30 + j * 64
            if x < 1010: d.ellipse((x - 13, y - 13, x + 13, y + 13), hx('ffffff' if MAP != 'Dam' else 'f04030'))
    # straps and soles of the sandals, and the board's edge
    tone = {'Coast': ('0a7f94', '20c4d0'), 'Desert': ('1446b0', '3c7cf0'), 'Dam': ('1c4e9c', '3c84e0')}[MAP]
    for i, j, col in ((1, 0, '4a1e0c'), (0, 2, 'f4ead0'), (1, 2, tone[0]), (2, 1, tone[0]), (3, 1, tone[1]), (2, 2, tone[0]), (3, 2, NAVY)): big.paste(grad(128, 128, mix(col, '000000', .12), col), (1536 + 128 * i, 512 + 128 * j))
    deck(big, d, tone)
    atlas.paste(big.resize((1024, 512), Image.Resampling.LANCZOS), (0, 0)); orm.paste(rough, (0, 0))


def deck(big, d, tone):
    """MINE, says the board. NO, MINE, says somebody else's pen."""
    w, h = 512, 1024; im = grad(w, h, 'fff4dc', 'ffffff'); e = ImageDraw.Draw(im)
    e.rectangle((0, 0, w, 150), hx(tone[1])); e.rectangle((0, h - 190, w, h), hx(tone[1])); e.rectangle((0, 150, w, 172), hx(NAVY)); e.rectangle((0, h - 212, w, h - 190), hx(NAVY))
    e.rectangle((w // 2 - 7, 0, w // 2 + 7, h), hx(tone[0]))
    word = Image.new('RGBA', (620, 230), (0, 0, 0, 0)); g = ImageDraw.Draw(word); letters(g, 310, 115, 190, 'MINE', NAVY, 600)
    word = word.rotate(90, expand=True); im.paste(word, (30, 215), word)
    scrawl = Image.new('RGBA', (620, 230), (0, 0, 0, 0)); g = ImageDraw.Draw(scrawl); letters(g, 310, 115, 150, 'NO, MINE', 'e0245c', 600)
    scrawl = scrawl.rotate(97, expand=True, resample=Image.Resampling.BICUBIC); im.paste(scrawl, (235, 190), scrawl)
    big.paste(im, (1024, 0))


def heart(t):
    """A round, fat heart. t from 0 at the notch, once around."""
    x = 16 * sin(t) ** 3; y = 13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)
    return x / 16, (y + 2.6) / 14.5


def shirt():
    """Front and back. The sentence breaks with the heart: one half says WE EACH, the other LOVE OTHER."""
    W, H = R['print'][2:]; a, b, r, m = colours('cloth'); im = grad(W, H, a, b); d = ImageDraw.Draw(im); px = lambda x, z: ((x - PRINT[0]) / 2 * W, (PRINT[3] - z) * H)
    light = 'ffffff'; dark = mix(a, '7a3c00' if MAP == 'Coast' else '0c5a48' if MAP == 'Desert' else 'a83c66', .35)
    if MAP == 'Dam':      # knitted: rows of little V stitches
        t = np.zeros((32, 32, 3), 'f'); yy, xx = np.mgrid[0:32, 0:32]; s = np.abs(xx - 15.5) / 16
        v = ((yy + 14 * (1 - s)) % 16) / 16; shade = (.5 - .5 * np.cos(2 * pi * v)) * .20 + .82 + .03 * (s < .9)
        shade = np.where(s > .90, .78, np.where(s < .07, .84, shade)); tile = np.tile(shade, (H // 32 + 1, W // 32 + 1))[:H, :W, None]
    crack = [(0, 1.30), (.055, .985), (-.065, .905), (.060, .800), (-.055, .700), (.045, .615), (-.02, .535), (.0, .36)]
    def half(s):
        """One half with its own tilt. s = -1 is the left one in the picture."""
        c, q = cos(s * radians(5)), sin(s * radians(5)); out = Image.new('L', (W, H), 0); g = ImageDraw.Draw(out)
        P = [heart(2 * pi * i / 120) for i in range(121)]; P = [(x * .70, .775 + y * .40) for x, y in P]
        g.polygon([px(x, z) for x, z in P], fill=255)
        side = Image.new('L', (W, H), 0); ImageDraw.Draw(side).polygon([px(x + s * .026, z) for x, z in crack] + [px(s, .36), px(s, 1.36)], fill=255)
        both = Image.fromarray(np.minimum(np.asarray(out), np.asarray(side)))
        x0, y0 = px(0, .45); dy = 8 if s > 0 else -8
        return both.transform((W, H), Image.Transform.AFFINE, (c, q, x0 - c * x0 - q * (y0 + dy), -q, c, y0 + q * x0 - c * (y0 + dy)), Image.Resampling.BICUBIC)
    for s in (-1, 1):
        k = half(s); shadow = k.filter(ImageFilter.MaxFilter(15)); im.paste(Image.new('RGB', (W, H), dark), (0, 0), shadow); im.paste(Image.new('RGB', (W, H), hx(light)), (0, 0), k)
    d = ImageDraw.Draw(im); ink = 'd81e50' if MAP != 'Dam' else 'c4305c'; ink = NAVY if MAP == 'Desert' else ink
    for t, x, z, size, wide in (('WE', -.345, .975, 210, 400), ('EACH', -.310, .790, 200, 440), ('LOVE', .345, .965, 210, 460), ('OTHER', .315, .780, 200, 450)): letters(d, *px(x, z), size, t, ink, wide)
    if MAP == 'Dam': im = Image.fromarray(np.uint8((np.asarray(im) * tile).clip(0, 255)))
    # folds: the cloth hangs in soft bows between the two, and falls in straight ones at the hem
    zz, xx = np.mgrid[0:H, 0:W]; x = xx / W * 2 - 1; z = PRINT[3] - zz / H; f = np.zeros((H, W), 'f')
    mid = np.exp(-(x / .30) ** 2); f += .05 * mid * np.sin((z + .9 * x * x) * 60) * np.clip((z - .72) * 3, 0, 1)
    f += .035 * np.sin(x * 34 + 2 * np.sin(x * 9)) * np.clip((.66 - z) * 5, 0, 1); f -= .16 * np.exp(-((z - .425) / .012) ** 2)
    im = Image.fromarray(np.uint8((np.asarray(im) * (1 + f[..., None])).clip(0, 255))); stamp('print', im, r, 0, 4)
    im = grad(1024, 512, a, b); d = ImageDraw.Draw(im); [d.line((x, 0, x + random.uniform(-30, 30), 512), mix(a, b, random.uniform(-.0, 1)), random.randint(3, 16)) for x in range(0, 1024, 26)]
    im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im); d.line((0, 470, 1024, 470), hx(dark), 5)
    if MAP == 'Dam': im = Image.fromarray(np.uint8((np.asarray(im) * np.tile(tile[:512, :1024], (1, 1, 1))).clip(0, 255)))
    stamp('sleeve', im, r, 0, 4)
    im = grad(512, 512, mix(a, dark, .1), b); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 11, 512), dark) for x in range(0, 512, 32)]; stamp('rib', im.filter(ImageFilter.GaussianBlur(3)), r, 0, 3)


def waffle():
    a, b, r, m = colours('cone'); im = grad(512, 512, a, b); d = ImageDraw.Draw(im)
    if MAP == 'Dam':     # a china bowl with a blue rim
        d.rectangle((0, 0, 512, 90), hx('2f6fd0')); d.rectangle((0, 112, 512, 126), hx('2f6fd0')); stamp('waffle', im, .15, 0, 1); return
    for x in range(-512, 1024, 64):
        for s in (1, -1): d.line((x, 0, x + s * 512, 512), hx('9a5418'), 11); d.line((x + 9, 0, x + 9 + s * 512, 512), hx('ffd08a'), 4)
    stamp('waffle', im, r, 0, 4)


os.makedirs('maps', exist_ok=True)
for MAP in ('Coast', 'Desert', 'Dam'):
    rnd = np.random.default_rng(5); random.seed(5); atlas = Image.new('RGB', (2048, 2048), '#1c3a58'); orm = Image.new('RGB', (2048, 2048), (255, 110, 0))
    for n in SW:
        a, b, r, m = colours(n); im = grad(256, 256, a, b)
        if n.startswith('hair'):
            d = ImageDraw.Draw(im)
            for i in range(60): x = random.uniform(0, 256); d.line([(x + 6 * sin(y * .02 + i), y) for y in range(0, 257, 16)], mix(a, b, random.random()), random.randint(2, 6))
        stamp(n, im, r, m, 1.2 if r < .2 else 4)
    body(); shirt(); waffle()
    atlas.save('maps/Twins_%s.png' % MAP)
    if MAP == 'Coast': orm.save('maps/Twins_ORM.png')
    print('painted', MAP)
