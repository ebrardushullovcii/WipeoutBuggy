"""Draws the flat art for the dam gear with the coast's drawing kit. Blue, white, hot pink, plum and neon yellow stand out on gold meadows and on the jade lake floor. Needs Pillow and NumPy. python dam_paint.py"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); DESERT = os.path.join(ART, 'more-enemies-desert/source/desert_paint.py')
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'dam_paint.py'); exec(compile(t, 'coast paint', 'exec'))
t = open(DESERT, encoding='utf8').read(); exec(compile(t[t.index('from PIL import ImageFont'):t.index('def egg(')], 'desert paint', 'exec'))      # words(): lettering in the game's own font
WHITE, SNOW, NAVY, BLUE, PINK, PLUM, NEON, ORANGE, SILVER, CREAM_, SUN = '#ffffff', '#f4f7ff', '#16264f', '#2f62e0', '#ff3f93', '#5a2487', '#dcff1f', '#ff6a1f', '#e6eef4', '#fff1d2', '#ffcf1f'


# ---------------------------------------------------------------- small surfer: an ironing board. x: left half the top, right half the underside. y: 0 the nose, 1 the tail
def iron_mark(a, x, y, r, c):
    k = .73; a.poly([(x + r * u, y + r * v * k) for u, v in bez([(0, -1.7), (.75, -1.0), (1.0, .1), (.8, 1.0)]) + bez([(-.8, 1.0), (-1.0, .1), (-.75, -1.0), (0, -1.7)])], c)
def cover(name, base, draw):
    a = Art(name, 1024, 1024, base); random.seed(name); draw(a); a.rect(.5, 0, 1, 1, base)      # as bright from below, because from far away you mostly see the edge and the underside. With its strings
    for i in range(1, 9): a.line([(.5, i / 9), (1, i / 9 - .05)], WHITE, 9); a.line([(.5, i / 9 - .05), (1, i / 9)], WHITE, 9)
    iron_mark(a, .25, .40, .100, '#5a2a18'); iron_mark(a, .25, .40, .083, '#8a4a24'); [a.oval(.25 + x, .40 + y, .010, .007, '#4a2012') for x, y in ((-.035, .0), (.035, .0), (-.038, .045), (.038, .045), (0, -.055))]; a.save()
cover('cover-a', PINK, lambda a: [a.oval((i + .5 * (j % 2)) / 8, j / 13, .028, .020, WHITE) for i in range(5) for j in range(14)])
def daisies(a):
    for i in range(4):
        for j in range(8):
            x, y = (i + .5 * (j % 2)) / 6 + .01, (j + .5) / 8; [a.oval(x + .036 * cos(t), y + .026 * sin(t), .020, .0146, WHITE) for t in np.arange(7) * tau / 7]; a.oval(x, y, .020, .0146, SUN)
cover('cover-b', '#e8263c', daisies)
cover('cover-c', '#7a35e0', lambda a: [a.line([(-.1, y), (.6, y + .16)], SUN, 22) for y in np.arange(-.2, 1.1, .115)])
a = Art('floaty-dam', 128, 64, '#ff3f93'); [a.rect(i / 4, 0, i / 4 + .125, 1, WHITE) for i in range(4)]; a.save()
def heart(a, x, y, r, c, k=.5): a.poly([(x + r * sin(t) ** 3, y - r * k * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 40)], c)
a = Art('briefs', 512, 256, SNOW)      # x once around, .5 in front. y 0 the crown, 1 the elastic
[heart(a, (i + .5 * (j % 2)) / 9, .22 + j * .21, .030, '#f0263c', 2) for i in range(10) for j in range(3)]
a.rect(0, .80, 1, 1, BLUE); [a.rect(0, y, 1, y + .035, WHITE) for y in (.855, .925)]; a.line(bez([(.47, .80), (.47, .45), (.52, .22), (.54, 0)]), BLUE, 5); a.line(bez([(.53, .80), (.53, .62), (.505, .52), (.485, .45)]), BLUE, 5); a.save()


# ---------------------------------------------------------------- moth kite, x across the wings from -2.8 to 2.8, y from the nose (-1.4, at the top) to the end of the hind wings (1.4). Upper half the back, lower half the belly
a = Art('moth', 2048, 1536, PLUM); q = lambda x, y, h: (.5 + x / 5.6, h + .5 * (y + 1.4) / 2.8); random.seed(3)
def spot(x, y, r, h, s):
    for k, c in ((1.0, '#1d0b33'), (.90, SUN), (.70, '#ff7a1f'), (.54, '#1d0b33')): a.oval(*q(s * x, y, h), r * k / 5.6, r * k * .5 / 2.8, c)
    a.oval(*q(s * x - r * .18, y - r * .20, h), r * .17 / 5.6, r * .17 * .5 / 2.8, WHITE)
def smooth(p, n=10):      # through all points
    p = [p[0]] + list(p) + [p[-1]]; out = []
    for i in range(1, len(p) - 2):
        for t in np.arange(n) / n: out.append(tuple(.5 * (2 * p[i][k] + (p[i + 1][k] - p[i - 1][k]) * t + (2 * p[i - 1][k] - 5 * p[i][k] + 4 * p[i + 1][k] - p[i + 2][k]) * t * t + (3 * p[i][k] - p[i - 1][k] - 3 * p[i + 1][k] + p[i + 2][k]) * t ** 3) for k in (0, 1)))
    return out + [p[-1]]
for h in (0, .5):
    for s in (-1, 1):
        band = lambda pts, c, w: a.line([q(s * x, y, h) for x, y in smooth(pts)], c, w)
        a.poly([q(s * x, y, h) for x, y in ((0, .10), (1.70, .12), (1.9, 1.5), (0, 1.5))], '#8a2f9f')                                                    # hind wings are lighter
        band([(.0, -.75), (.9, -1.0), (1.7, -1.32), (2.4, -1.30), (2.8, -.75)], CREAM_, 26)                                                              # along the front edge
        band([(2.62, -1.2), (2.50, -.75), (2.42, -.35), (2.0, -.02), (1.72, .10)], CREAM_, 60); band([(2.36, -1.25), (2.24, -.80), (2.10, -.42), (1.86, -.16)], PINK, 26)
        band([(1.62, .30), (1.42, .86), (1.0, 1.14), (.45, 1.16), (.1, 1.0)], CREAM_, 44); band([(1.42, .28), (1.22, .72), (.86, .95), (.42, .96)], PINK, 20)
        [band([(.25, -.30 + .05 * i), (1.0, -.62 + .20 * i), (2.1, -1.0 + .30 * i)], '#43186a', 6) for i in range(4)]
        band([(0, .10), (.8, .20), (1.70, .16)], '#2c0f49', 14); spot(1.42, -.52, .42, h, s); spot(.78, .60, .27, h, s)
a.save()
a = Art('moth-body', 256, 512, CREAM_)      # y 0 the tail end
for i in range(6): a.poly([(0, i / 6 + .02), (1, i / 6 + .02)] + [(x, i / 6 + .095 + .018 * (k % 2)) for k, x in list(enumerate(np.linspace(0, 1, 25)))[::-1]], '#8a2f9f')
a.save()
a = Art('antenna', 64, 256, SUN); [a.poly([(0, y), (.5, y - .05), (1, y), (1, y + .022), (.5, y - .028), (0, y + .022)], '#c97a00') for y in np.arange(0, 1.1, .062)]; a.rect(.42, 0, .58, 1, '#a35c00'); a.save()
a = Art('eye-moth', 256, 256, '#140a24'); a.oval(.36, .30, .17, .17, WHITE); a.oval(.68, .66, .08, .08, '#c9b8ff'); a.line(bez([(.16, .62), (.3, .92), (.7, .95), (.88, .6)]), '#6a35b8', 9); a.save()
a = Art('scarf', 256, 1024, '#ff3f93'); K = [PINK, WHITE, SUN, WHITE]      # knitted, and nibbled
for i in range(16): a.rect(0, i / 16, 1, (i + 1) / 16, K[i % 4])
for i in range(8):
    for j in range(64): a.line([(i / 8 + .012, j / 64), (i / 8 + .0625, j / 64 + .010), (i / 8 + .113, j / 64)], '#00000022' if 0 else ('#d92d78', '#dfe3ee', '#dba400', '#dfe3ee')[(j // 4) % 4], 2.2)
for x, y, r in ((.95, .33, .16), (.30, .56, .10), (.04, .72, .15), (.62, .86, .11)): a.oval(x, y, r * 1.12, r * .28, '#a3205c'); a.oval(x, y, r, r * .25, '#2c0f49')
a.save()
a = Art('undies', 512, 1024, CREAM); random.seed(2)      # the coast's hearts, with bites in between. The same name as the coast's picture, because only that one repeats
for i in range(7):
    for j in range(4): heart(a, (j + .5 * (i % 2)) / 4 + .12, (i + .5) / 7, .075, '#f0148c')
for x, y, r in ((.62, .25, .13), (.28, .40, .10), (.70, .56, .09), (.36, .72, .12), (.62, .90, .08)):
    a.poly([(x + r * 1.18 * (1 + .10 * (k % 2)) * cos(t), y + r * .59 * (1 + .10 * (k % 2)) * sin(t)) for k, t in enumerate(np.linspace(0, tau, 29))], '#c9b596'); a.poly([(x + r * (.94 + .10 * abs(sin(2.5 * t))) * cos(t), y + r * .5 * (.94 + .10 * abs(sin(2.5 * t))) * sin(t)) for t in np.linspace(0, tau, 60)], '#4a2a63')
a.save()
a = Art('shorts-dam', 512, 256, SUN); random.seed(1)      # little coat hangers
for i in range(8):
    x, y = i / 8 + .06, (.36, .64)[i % 2]; a.line([(x - .035, y + .05), (x, y - .04), (x + .035, y + .05), (x - .035, y + .05)], '#8a2f9f', 5); a.line(bez([(x, y - .04), (x, y - .10), (x + .018, y - .13), (x - .004, y - .17)], 9), '#8a2f9f', 4)
a.rect(0, .9, 1, 1, '#8a2f9f'); a.save()
a = Art('sock-dam', 64, 256, WHITE); [a.rect(0, i / 5, 1, i / 5 + .1, BLUE) for i in range(5)]; a.save()
a = Art('drawer', 512, 256, '#38b6f2'); a.rect(0, 0, 1, .07, WHITE); a.rect(0, .93, 1, 1, WHITE); a.rect(0, 0, .035, 1, WHITE); a.rect(.965, 0, 1, 1, WHITE); [a.line([(.06, y), (.94, y + .01)], '#239ad6', 3) for y in (.24, .45, .72)]
words(a, .43, .73, .22, 'SOCKS', WHITE, .92); a.save()


# ---------------------------------------------------------------- crowd carrier: a hi-vis coat. x once around with the front at .5 and his back at 0 and 1. y from the collar (z 3.05) to the hem (z .3)
Y_ = lambda z: 1 - (z - .3) / 2.75
a = Art('hivis-coat', 2048, 1024, NEON); a.rect(0, Y_(.62), 1, 1, NAVY)
def shiny(a, x0, y0, x1, y1, up=False):
    a.rect(x0, y0, x1, y1, ORANGE); e = .22; a.rect(*((x0 + (x1 - x0) * e, y0, x1 - (x1 - x0) * e, y1) if up else (x0, y0 + (y1 - y0) * e, x1, y1 - (y1 - y0) * e)), SILVER)
for x in (.36, .64, .115, .885): shiny(a, x - .026, 0, x + .026, Y_(1.42), True)      # braces
shiny(a, 0, Y_(1.42), 1, Y_(1.16)); shiny(a, 0, Y_(.80), 1, Y_(.58))
a.rect(.494, 0, .506, 1, NAVY)
for x in (0, 1): words(a, x, Y_(2.03), .098, 'DAM', NAVY, .98); words(a, x, Y_(1.66), .078, 'INSPECTOR', NAVY, .60)
a.save()
a = Art('hivis-sleeve', 1024, 512, NEON); shiny(a, 0, .34, 1, .46); shiny(a, 0, .68, 1, .80); a.save()
a = Art('hard-hat', 512, 256, WHITE); a.rect(0, .62, 1, .80, ORANGE); a.save()
a = Art('badge', 512, 640, WHITE); a.rect(0, 0, 1, .17, NAVY); words(a, .5, .085, .10, 'VERY REAL', WHITE, .92)      # proof
a.rect(.17, .22, .83, .70, '#9be0f5'); a.oval(.5, .49, .205, .185, '#8a4a2a'); a.poly(bez([(.28, .47), (.30, .22), (.70, .22), (.72, .47)]) + bez([(.70, .40), (.58, .33), (.42, .33), (.30, .40)]), '#e8501f'); [a.oval(.5 + s * .085, .465, .055, .05, WHITE) for s in (-1, 1)]; [a.oval(.5 + s * .078, .47, .026, .026, INK) for s in (-1, 1)]
for s in (-1, 1): a.poly([(.5, .555), (.5 + s * .10, .535), (.5 + s * .22, .60), (.5 + s * .13, .615), (.5, .595)], INK)
words(a, .5, .845, .19, 'ADULT', '#f0263c', .78); a.save()
a = Art('list', 512, 640, '#fffdf2'); a.rect(0, 0, 1, .15, SILVER); words(a, .5, .21, .10, 'DAM', NAVY, 1)
for i in range(4): y = .36 + i * .155; a.rect(.09, y - .05, .23, y + .062, NAVY); a.rect(.115, y - .03, .205, y + .042, WHITE); a.line([(.32, y), ((.88, .74, .84, .66)[i], y)], '#7f8fb0', 13); a.line([(.105, y), (.15, y + .045), (.27, y - .085)], '#1fae4b', 15)
a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
def stripes(a, n, c0=WHITE, c1=BLUE, y1=1):
    a.rect(0, 0, 1, y1, c0); [a.rect((i + .25) / n, 0, (i + .75) / n, y1, c1) for i in range(n)]; [a.rect((i + .06) / n, 0, (i + .10) / n, y1, '#9db7f2') for i in range(n)]
def breaker():
    rects = {}
    a = Art('b-jersey', 1008, 496); stripes(a, 14)      # once around, .5 in front, 0 and 1 in the middle of his back
    for x in (0, 1): a.rect(x - .165, .20, x + .165, .69, NAVY); a.rect(x - .157, .215, x + .157, .675, WHITE); words(a, x, .33, .17, 'TOO', '#f0263c', .95); words(a, x, .55, .19, 'LATE', NAVY, .80)
    a.rect(0, .90, 1, 1, NAVY); rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496); stripes(a, 14); a.rect(0, .88, 1, 1, NAVY); a.rect(0, .91, 1, .95, WHITE); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, '#5a2487'); a.rect(0, 0, 1, .10, '#c58af5'); a.rect(0, .90, 1, 1, '#c58af5')      # a sleep mask's strap
    a.rect(0, .42, 1, .58, '#c58af5')
    rects['band'] = (1536, 0, 512, 128, a)
    a = Art('b-pillow', 496, 368, SNOW)      # left half the upper side, right half the lower. y 0 at the wrist, 1 at the end that hits
    for i in range(18): a.rect(i / 18 + .02, 0, i / 18 + .029, 1, '#b9cdf5')
    words(a, .25, .64, .20, 'NIGHT', NAVY, .40); [a.line([(.5 + .30, y), (.5 + .42, y)], '#7f97cc', 3) for y in (.4, .5, .6)]
    rects['pillow'] = (1536, 128, 512, 384, a)
    a = Art('b-sign', 384, 240, '#f0263c'); a.rect(.0, 0, 1, .035, WHITE); a.rect(0, .965, 1, 1, WHITE); a.rect(0, 0, .035, 1, WHITE); a.rect(.965, 0, 1, 1, WHITE)
    words(a, .5, .30, .30, 'DO NOT', WHITE, .88); words(a, .5, .70, .30, 'DISTURB', WHITE, .74)
    rects['sign'] = (1792, 1280, 256, 400, a, 1)
    a = Art('b-cap', 352, 240, BLUE); [a.rect(0, i / 5, 1, i / 5 + .085, WHITE) for i in range(5)]; rects['cap'] = (1792, 1680, 256, 368, a, 1)
    for i, (k, c) in enumerate((('fluff', '#ffffff'), ('bunny', '#ff8fc0'), ('inner', '#ffd9ea'), ('ink', '#1a1030'), ('cord', '#f0263c'), ('sole', '#16264f'))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    M = Image.open(SRC + '/tower-breaker-base.png').convert('RGB'); O = Image.open(SRC + '/tower-breaker-orm.png').convert('RGB'); rng = np.random.default_rng(5); k = O.width / 2048
    M.paste('#f0263c', (128, 1856, 256, 1920)); uv = {}      # his leg bands, orange on the coast
    for n, (x, y, w, h, a, *turn) in rects.items():
        im = a.im.convert('RGB').resize((a.w, a.h), Image.LANCZOS); im = im.transpose(Image.Transpose.ROTATE_90) if turn else im; assert im.size == (w - 16, h - 16), (n, im.size, w, h); g = np.asarray(im).astype(np.float32); s = 1.5 if n in ('ink', 'fluff') else 5
        cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)).resize((w - 16, h - 16), Image.BICUBIC)); g = np.clip(g + (cloud * s + rng.normal(0, s * .5, cloud.shape))[..., None], 0, 255).astype(np.uint8); M.paste(Image.fromarray(np.pad(g, ((8, 8), (8, 8), (0, 0)), 'edge')), (x, y))
        O.paste((255, round(255 * dict(ink=.12, sign=.4).get(n, .78)), 0), tuple(round(v * k) for v in (x, y, x + w, y + h))); uv[n] = [x + 8, y + 8, w - 16, h - 16, len(turn)]
    M.save(OUT + '/tower-breaker-dam-color.png'); O.save(OUT + '/tower-breaker-dam-orm.png'); import json; json.dump(uv, open(OUT + '/tower-breaker-dam-uv.json', 'w'))
breaker()
