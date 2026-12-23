"""Draws the flat art for the desert gear with the coast's drawing kit, in colours that stand out on Redwater's red ground. Needs Pillow and NumPy. python desert_paint.py"""
import os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE))
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'desert_paint.py'); exec(compile(t, 'coast paint', 'exec'))
TURQ, NAVY, LEMON, WHITE, PINK, SNOW = '#12a7b5', '#16324f', '#ffd21f', '#ffffff', '#ff5c93', '#f4fbff'


def fade(a, y0, y1, c0, c1):
    p = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (c0, c1)]; n = 40
    for i in range(n): k = i / (n - 1); a.rect(0, y0 + (y1 - y0) * i / n, 1, y0 + (y1 - y0) * (i + 1) / n + .004, '#%02x%02x%02x' % tuple(int(v) for v in p[0] * (1 - k) + p[1] * k))


# ---------------------------------------------------------------- small surfer
def lolly(name, c, light):      # x: left half the top, right half the bottom. y: 1 is the tip, 0 the stick
    a = Art(name, 512, 512, c[2]); w = lambda y, amp, ph: [(x, y + amp * sin(x * tau * 4 + ph)) for x in np.linspace(0, 1, 90)]
    a.poly(w(.36, .012, 0) + [(1, 1), (0, 1)], c[1]); a.poly(w(.66, .014, 1) + [(1, 1), (0, 1)], c[0])
    for h in (.25, .75):
        for x in (-.085, .085): a.line([(h + x, .10), (h + x, .84)], light, 15); a.line([(h + x + .012, .10), (h + x + .012, .84)], '#ffffff', 4)
    random.seed(4); [a.oval(random.random(), random.random(), .006, .006, '#ffffff') for _ in range(60)]; a.save()
lolly('lolly-a', (PINK, WHITE, '#18b9c9'), '#d8f1f6'); lolly('lolly-b', (LEMON, WHITE, '#3fae4e'), '#e8f4d0'); lolly('lolly-c', ('#2f9bf0', WHITE, '#8a3fe0'), '#dfe4fb')
a = Art('stick', 64, 64, '#f3d9a4'); [a.line([(x, 0), (x, 1)], '#dcb878', 2) for x in (.2, .45, .8)]; a.save()
a = Art('floaty-desert', 128, 64, TURQ); [a.rect(i / 4, 0, i / 4 + .125, 1, WHITE) for i in range(4)]; a.save()
def lens(name, top, low):
    a = Art(name, 256, 128); fade(a, 0, 1, top, low); a.poly([(.36, 0), (.46, 0), (.38, 1), (.28, 1)], WHITE); a.poly([(.50, 0), (.53, 0), (.45, 1), (.42, 1)], WHITE); a.save()
lens('lens-desert', '#0b6f9c', '#5ff0e6')


# ---------------------------------------------------------------- vulture kite, x across the wings from -2.8 to 2.8, y from the nose (-1.2, at the top) to the tail (1.2). Upper half the back, lower half the belly
a = Art('vulture', 2048, 1024, NAVY); q = lambda x, y, h: (.5 + x / 5.6, h + .5 * (y + 1.2) / 2.4); random.seed(3)
for h in (0, .5):
    for s in (-1, 1):
        for i, (y0, l, c, w, n) in enumerate(((.02, 1.2, SNOW, .20, 13), (-.12, .30, TURQ, .16, 16), (-.34, .30, '#234a70', .16, 16))):       # flight feathers, then two rows of short ones
            if i == 1 and h == .5: c = '#234a70'
            for k in range(n):
                x = .12 + k * (2.75 / n); y1 = y0 + .10 * (x / 2.2) ** 2
                a.poly([q(s * (x - w / 2), y1 - .05, h), q(s * (x + w / 2), y1 - .05, h)] + [q(s * (x + w / 2 * cos(t)), y1 + l * .62 + w * .55 * sin(t), h) for t in np.linspace(0, pi, 9)], c)
                a.line([q(s * (x + w / 2), y1, h), q(s * (x + w / 2), y1 + l * .62, h)], '#9db7cc' if c == SNOW else NAVY, 3.5)
                if i == 0: a.line([q(s * x, y1 + .1, h), q(s * x, y1 + l * .6, h)], '#cfdfeb', 3)
a.poly([q(x, y, .5) for x, y in bez([(0, -1.2), (-.95, -1.0), (-.8, 1.0), (0, 1.15)]) + bez([(0, 1.15), (.8, 1.0), (.95, -1.0), (0, -1.2)])], '#e9f1f7')
for i in range(26): x, y = random.uniform(-.38, .38), random.uniform(-.75, .8); a.line(bez([q(x - .06, y, .5), q(x, y + .11, .5), q(x + .06, y, .5)], 9), '#b5c9d9', 4)
a.save()
a = Art('feather', 64, 256, SNOW); a.rect(0, 0, 1, .34, NAVY); a.line([(.5, .3), (.5, 1)], '#9db7cc', 4); a.save()
a = Art('gingham', 256, 256, WHITE); [a.rect(i / 4, 0, i / 4 + .125, 1, '#ff8f86') for i in range(4)]; [a.rect(0, i / 4, 1, i / 4 + .125, '#ff8f86') for i in range(4)]; [a.rect(i / 4, j / 4, i / 4 + .125, j / 4 + .125, '#f03a34') for i in range(4) for j in range(4)]; a.save()
a = Art('lemon', 128, 128, '#ffe03a'); a.oval(.5, .5, .43, .43, '#fffbe0'); [a.poly([(.5 + .06 * cos(t), .5 + .06 * sin(t))] + [(.5 + .38 * cos(u), .5 + .38 * sin(u)) for u in np.linspace(t - .33, t + .33, 6)], '#ffe85a') for t in np.arange(8) * tau / 8 + .2]; a.save()
def eye2(name, gx, gy, lid):      # a yellow bird eye, half closed and very interested
    a = Art(name, 256, 256, '#fff8e9'); a.oval(.5 + gx, .5 + gy, .31, .31, INK); a.oval(.5 + gx, .5 + gy, .275, .275, '#ffc21c'); a.oval(.5 + gx, .5 + gy, .15, .15, '#10081a'); a.oval(.42 + gx, .40 + gy, .06, .06, '#ffffff'); a.poly([(0, 0), (1, 0)] + bez([(1, .40), (.75, lid), (.25, lid), (0, .40)]), '#c9527a'); a.line(bez([(1, .40), (.75, lid), (.25, lid), (0, .40)]), INK, 8); a.save()
eye2('eye-vulture', 0, .10, .22)
a = Art('shorts-desert', 512, 256, '#b8e000')       # lettuce green with little cherries on it
for i in range(8):
    x, y = i / 8 + .06, (.38, .62)[i % 2]; a.line(bez([(x - .018, y), (x, y - .14), (x + .02, y - .16)], 8), '#3c7a1e', 4); a.line(bez([(x + .018, y + .02), (x + .01, y - .08), (x + .02, y - .16)], 8), '#3c7a1e', 4); a.oval(x - .018, y + .02, .016, .032, '#f0148c'); a.oval(x + .018, y + .05, .016, .032, '#f0148c')
a.rect(0, .9, 1, 1, '#f0148c'); a.save()


# ---------------------------------------------------------------- crowd carrier: a coat made of cactus. x once around with the zip at .5, 15 ribs. y from the collar to the hem
def spines(name, w, h, ribs, rows, phase=0):
    a = Art(name, w, h, '#2fa04a'); n = 14
    for i in range(ribs):
        c = (i + phase) / ribs; k = 1 / ribs
        for j in range(n): f = j / n; [a.rect(c + s * k * (.5 - .5 * f) - .5 * k / n, 0, c + s * k * (.5 - .5 * f) + .5 * k / n, 1, '#%02x%02x%02x' % tuple(int(u + (v - u) * f ** .8) for u, v in zip((22, 110, 62), (76, 190, 84)))) for s in (-1, 1)]
    for i in range(ribs + 1):
        for j in range(rows):
            x, y = (i + phase) / ribs, (j + .3 + .4 * (i % 2)) / rows; r = .021 * 15 / ribs
            for t in (-.2, .75, 1.75, 2.6, 3.4, 4.7): a.line([(x, y), (x + r * cos(t), y + r * w / h * sin(t))], '#fff6d0', 5.5)
            a.oval(x, y, r * .24, r * .24 * w / h, '#ffe08a')
    a.save()
spines('cactus-coat', 2048, 1024, 15, 9); spines('cactus-sleeve', 1024, 512, 7, 5)
a = Art('straw', 512, 256, '#fff0b8'); random.seed(2)
for i in range(16): a.line([(0, i / 16 + .03), (1, i / 16 + .03)], '#e2bb62', 2.5)
for i in range(120): x, y = random.random(), random.random(); a.line([(x, y), (x + .012, y + .05)], random.choice(['#fffbe2', '#e8c472']), 3)
a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
from PIL import ImageFont
FONT = os.path.join(ART, 'screens/fonts/BowlbyOne-Regular.ttf'); SRC = os.path.join(ART, 'surfers/source/maps')
def words(a, x, y, h, text, c, squeeze=1, tilt=0):
    f = ImageFont.truetype(FONT, 300); b = f.getbbox(text); g = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(g).text((4 - b[0], 4 - b[1]), text, 255, f); k = h * a.h * SS / g.height; g = g.resize((round(g.width * k * squeeze), round(g.height * k)), Image.LANCZOS).rotate(tilt, Image.BICUBIC, True); a.im.paste(Image.new('RGB', g.size, c), (round(x * a.w * SS - g.width / 2), round(y * a.h * SS - g.height / 2)), g); a.d = ImageDraw.Draw(a.im)
def egg(a, x, y, r, k):
    a.poly([(x + r * (1 + .16 * sin(3 * t + x * 40) + .1 * sin(5 * t)) * cos(t), y + r * k * (1 + .16 * sin(3 * t + x * 40) + .1 * sin(5 * t)) * sin(t)) for t in np.linspace(0, tau, 40)], WHITE); a.oval(x + r * .1, y, r * .42, r * .42 * k, '#ffb81c'); a.oval(x - r * .03, y - r * .16 * k, r * .11, r * .11 * k, '#fff3b0')
def breaker():
    rects = {}
    a = Art('b-jersey', 1008, 496, LEMON); a.rect(0, .90, 1, 1, '#f2b400')      # once around, .5 in front, 0 and 1 in the middle of his back
    for x in (0, 1): words(a, x, .345, .15, 'STILL', NAVY, .82); words(a, x, .52, .15, 'HOT', NAVY, .85)
    for x in (.22, .78): [a.rect(x - .012 + d, 0, x + .012 + d, 1, WHITE) for d in (-.02, .02)]
    rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496, NAVY); random.seed(8); [egg(a, i / 9 + (.055 if j % 2 else 0) + .03, j * .24 + .10, .034, 2) for i in range(10) for j in range(4)]; a.rect(0, .86, 1, .90, WHITE); a.rect(0, .90, 1, .96, LEMON); a.rect(0, .96, 1, 1, NAVY); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, WHITE); [a.rect(i / 14, 0, i / 14 + 1 / 28, 1, '#7fd0d8') for i in range(14)]; [a.rect(0, y, 1, y + .25, '#7fd0d8') for y in (0, .5)]; [a.rect(i / 14, y, i / 14 + 1 / 28, y + .25, TURQ) for i in range(14) for y in (0, .5)]; rects['band'] = (1536, 0, 512, 128, a)
    a = Art('b-mitt', 496, 368, '#14aebc')      # quilted. x around the hand, .5 on the back of it, y 0 at the fingertips
    for i in range(-40, 60): [a.line([(i / 12, -.02), (i / 12 + s * .31, 1.02)], '#0d8b9b', 2.6) for s in (-1, 1)]
    for i in range(13):
        for j in range(1, 8): a.oval((i + .5 * (j % 2)) / 12, (j + .5) / 7.4, .011, .036, WHITE)
    a.rect(0, 0, 1, .125, '#0d8b9b'); a.rect(0, 0, 1, .115, '#14aebc')      # the pattern would crowd together at the fingertips
    H_ = lambda r, c: a.poly([(.5 + r * sin(t) ** 3, .38 - r * 3.3 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 60)], c); H_(.092, NAVY); H_(.081, WHITE); H_(.058, '#ff5c93'); rects['mitt'] = (1536, 128, 512, 384, a)
    a = Art('b-bib', 384, 240, WHITE); a.rect(0, 0, 1, .045, TURQ); words(a, .5, .45, .33, 'HOT', '#f03a34', 1.15); words(a, .5, .81, .25, 'STUFF', NAVY, 1.08); rects['bib'] = (1792, 1280, 256, 400, a, 1)
    a = Art('b-skirt', 352, 240, WHITE); [a.rect(i / 8 + .02, .0, i / 8 + .045, 1, '#bfe6ea') for i in range(8)]; a.poly([(.29, .20), (.71, .20), (.69, .74), (.5, .82), (.31, .74)], TURQ); a.poly([(.305, .23), (.695, .23), (.677, .72), (.5, .795), (.323, .72)], '#e3f6f8'); a.rect(.29, .20, .71, .30, TURQ); egg(a, .5, .53, .085, 1.35); rects['skirt'] = (1792, 1680, 256, 368, a, 1)
    for i, (k, c) in enumerate((('white', '#fffdf6'), ('yolk', '#ffb400'), ('cuff', LEMON), ('frill', '#19b3c0'), ('tie', '#ffffff'), ('piping', LEMON))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    M = Image.open(SRC + '/tower-breaker-base.png').convert('RGB'); O = Image.open(SRC + '/tower-breaker-orm.png').convert('RGB'); rng = np.random.default_rng(5); k = O.width / 2048
    M.paste(TURQ, (128, 1856, 256, 1920)); uv = {}      # his sandal straps and leg bands, orange on the coast
    for n, (x, y, w, h, a, *turn) in rects.items():
        im = a.im.convert('RGB').resize((a.w, a.h), Image.LANCZOS); im = im.transpose(Image.Transpose.ROTATE_90) if turn else im; assert im.size == (w - 16, h - 16), (n, im.size, w, h); g = np.asarray(im).astype(np.float32); s = 1.5 if n in ('white', 'yolk') else 5
        cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)).resize((w - 16, h - 16), Image.BICUBIC)); g = np.clip(g + (cloud * s + rng.normal(0, s * .5, cloud.shape))[..., None], 0, 255).astype(np.uint8); M.paste(Image.fromarray(np.pad(g, ((8, 8), (8, 8), (0, 0)), 'edge')), (x, y))
        O.paste((255, round(255 * dict(white=.35, yolk=.12).get(n, .72)), 0), tuple(round(v * k) for v in (x, y, x + w, y + h))); uv[n] = [x + 8, y + 8, w - 16, h - 16, len(turn)]
    M.save(OUT + '/tower-breaker-desert-color.png'); O.save(OUT + '/tower-breaker-desert-orm.png'); import json; json.dump(uv, open(OUT + '/tower-breaker-desert-uv.json', 'w'))
breaker()
