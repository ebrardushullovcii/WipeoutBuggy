"""Draws the flat art for the farm gear with the coast's drawing kit. White, black, pink, blue and orange stand out in gold corn. Needs Pillow and NumPy. python farm_paint.py"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); DESERT = os.path.join(ART, 'more-enemies-desert/source/desert_paint.py')
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'farm_paint.py'); exec(compile(t, 'coast paint', 'exec'))
t = open(DESERT, encoding='utf8').read(); exec(compile(t[t.index('from PIL import ImageFont'):t.index('def egg(')], 'desert paint', 'exec'))      # words(): lettering in the game's own font
WHITE, SNOW, NAVY, BLUE, PINK, BLACK, ORANGE, SUN, REDDISH, MILK = '#ffffff', '#fbfaf4', '#16264f', '#2f6fd0', '#ff7fa6', '#201c28', '#ff7a14', '#ffcf1f', '#e5262f', '#fff6e2'
def blob(a, x, y, r, c, k=1, seed=0): q = random.Random(seed); t0 = q.uniform(0, tau); a.poly([(x + r * (1 + .26 * sin(2 * t + t0) + .14 * sin(3 * t + 2 * t0)) * cos(t), y + r * k * (1 + .26 * sin(2 * t + t0) + .14 * sin(3 * t + 2 * t0)) * sin(t)) for t in np.linspace(0, tau, 48)], c)


# ---------------------------------------------------------------- small surfer: half an egg shell and an egg box
a = Art('shell', 512, 256, SNOW); random.seed(3)
for _ in range(60): x, y, r = random.random(), random.random(), random.uniform(.004, .010); a.oval(x, y, r, r * 2, '#e2c39a')
a.line([(.60, 0), (.57, .22), (.62, .38), (.585, .60)], '#a98d74', 3); a.line([(.62, .38), (.67, .46)], '#a98d74', 3); a.save()
a = Art('eggbox', 256, 512, '#2fa8c8'); random.seed(2)
for _ in range(500): x, y = random.random(), random.random(); a.oval(x, y, .010, .003, random.choice(['#54c2dc', '#2290ae', '#7fd6ea']))
words(a, .5, .28, .13, 'FRAGILE', WHITE, .62); words(a, .5, .72, .11, '10 SURFERS', WHITE, .45); a.save()


# ---------------------------------------------------------------- kite surfer: an overworked crow. x across the wings from -2.8 to 2.8, y from the front to the back. Upper half the back, lower half the belly
a = Art('crow', 2048, 1024, '#2b2446')
for h in (0, .5):
    a.rect(0, h, 1, h + .5, '#2b2446'); a.rect(0, h + .24, 1, h + .5, '#3d3466' if h == 0 else '#57498c'); random.seed(4)
    for j, (y, n, c, d) in enumerate(((.40, 26, '#4b407c', '#1c1730'), (.28, 34, '#40366c', '#1c1730'), (.17, 40, '#352c5a', '#1c1730'))):
        for i in range(n + 1): x = (i + .5 * (j % 2)) / n; k = 1.0 if h == 0 else 1.25; a.oval(x, h + y, .62 / n, .10, d); a.oval(x, h + y - .012, .56 / n, .095, c); a.line([(x, h + y - .08), (x, h + y + .06)], d, 2)
    a.rect(0, h, 1, h + .06, '#2b2446')
a.save()
a = Art('lid', 128, 64, '#6a5aa8'); a.rect(0, .80, 1, 1, '#ff9db4'); a.save()
a = Art('board-corn', 512, 1024, '#c98a4a'); random.seed(6)
for i in range(60): x, y = random.random(), random.random(); a.line([(x, y), (x + .004, y + random.uniform(.04, .15))], random.choice(['#a86c32', '#e0a868']), 3)
for x0 in (0, .5):
    for x in (.0, .5): a.rect(x0 + x * .5 - .006, 0, x0 + x * .5 + .006, 1, '#7a4a20')
    words(a, x0 + .25, .34, .085, 'FRESH', '#e5262f', .80); words(a, x0 + .25, .47, .11, 'EGGS', '#e5262f', .86); words(a, x0 + .25, .60, .055, '2 LEFT', NAVY, .95)
a.save()
a = Art('shorts-corn', 512, 256, '#ff7fa6'); random.seed(1)
for i in range(8): x, y = i / 8 + .06, (.36, .66)[i % 2]; a.poly([(x - .016, y - .10), (x + .016, y - .10), (x + .004, y + .14), (x - .004, y + .14)], ORANGE); [a.line([(x, y - .10), (x + q * .014, y - .20)], '#3f9d3c', 4) for q in (-1, 0, 1)]
a.rect(0, .9, 1, 1, WHITE); a.save()


# ---------------------------------------------------------------- crowd carrier: a cow. x once around with the front at .5. y from the collar (z 3.05) to the hem (z .3)
Y_ = lambda z: 1 - (z - .3) / 2.75
a = Art('cow-coat', 2048, 1024, SNOW)
for i, (x, z, r) in enumerate(((.10, 2.55, .050), (.235, 1.55, .062), (.36, 2.45, .036), (.40, 1.28, .034), (.655, 2.35, .046), (.76, 1.45, .066), (.645, .72, .040), (.90, 2.0, .046), (.33, .62, .046), (.13, .78, .050), (.87, .80, .044), (.545, 2.90, .030))):
    for e in (-1, 0, 1): blob(a, x + e, Y_(z), r, BLACK, 2.5, i)
a.poly([(.5 + .075 * cos(t), Y_(1.35) + .085 * sin(t)) for t in np.linspace(0, tau, 40)], '#ffd3dc')
for x in (0, 1): a.rect(x - .118, Y_(2.32), x + .118, Y_(1.62), NAVY); a.rect(x - .112, Y_(2.29), x + .112, Y_(1.65), SUN); words(a, x, Y_(2.12), .070, 'THIS IS', NAVY, .72); words(a, x, Y_(1.84), .100, 'THE FRONT', '#e5262f', .50)
a.save()
a = Art('cow-sleeve', 1024, 512, SNOW); [blob(a, x, y, r, BLACK, 1.7, i) for i, (x, y, r) in enumerate(((.1, .3, .08), (.42, .22, .07), (.7, .42, .10), (.28, .62, .08), (.95, .66, .07), (.55, .75, .05), (1.1, .3, .08)))]; a.save()
a = Art('cow-face', 512, 512, SNOW); blob(a, .80, .34, .20, BLACK, 1.35, 3); a.oval(.12, .62, .10, .09, '#ffb3c4'); a.save()      # seen from the front
a = Art('tag', 256, 192, SUN); words(a, .5, .52, .62, '9', NAVY, 1); a.save()


# ---------------------------------------------------------------- goose knight. The blanket: u from the chest to the tail, v from the hem up to the spine, the same for both flanks. y counts down
a = Art('blanket-corn', 768, 384, WHITE)
for i in range(16):
    for j in range(8): a.rect(i / 16, j / 8, (i + 1) / 16, (j + 1) / 8, {0: '#e5262f', 1: '#f39aa0', 2: WHITE}[i % 2 + j % 2])
a.rect(0, .93, 1, 1, NAVY); a.rect(.18, .34, .98, .80, NAVY); a.rect(.19, .36, .97, .78, SNOW); words(a, .58, .57, .32, 'SO CLOSE', '#e5262f', .74); a.save()
a = Art('rosette', 256, 256, SNOW); words(a, .5, .37, .44, '2ND', '#2459c9', .82); words(a, .5, .72, .20, 'PLACE', NAVY, .74); a.save()
a = Art('skep', 512, 256, '#f0b93a')
for j in range(8): a.rect(0, j / 8 + .098, 1, j / 8 + .125, '#a86a14'); [a.line([((i + .5 * (j % 2)) / 26, j / 8), ((i + .5 * (j % 2) + .5) / 26, j / 8 + .10)], '#d1922a', 4) for i in range(27)]
a.save()
a = Art('bale-corn', 256, 256, '#f2c04a'); random.seed(9)
for _ in range(260): x, y = random.random(), random.random(); a.line([(x, y), (x + random.uniform(.03, .10), y + random.uniform(-.02, .02))], random.choice(['#ffdf86', '#d49a2a', '#b87c1c']), 3)
[a.rect(x, 0, x + .05, 1, '#e5262f') for x in (.22, .73)]; a.save()
a = Art('shirt-corn', 256, 256, BLUE); a.rect(0, 0, 1, .34, '#d23a34'); [a.rect(i / 8, 0, i / 8 + .05, .34, '#8e1c24') for i in range(8)]; a.rect(0, .12, 1, .18, SUN); [a.rect(x - .03, 0, x + .03, .40, '#1c3f80') for x in (.36, .64)]; a.rect(.40, .46, .60, .66, '#4a86e0'); a.save()
a = Art('egg-corn', 256, 256, '#ffc21f'); words(a, .5, .50, .30, 'GOLD-ISH', '#8a4a08', .90); a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
def plaid(a, n, m):
    for i in range(n): a.rect(i / n, 0, (i + .42) / n, 1, '#8e1c24'); a.rect((i + .68) / n, 0, (i + .74) / n, 1, SUN)
    for j in range(m): a.rect(0, (j + .1) / m, 1, (j + .5) / m, '#a02029'); a.rect(0, (j + .76) / m, 1, (j + .82) / m, SUN)
def denim(a, x0, y0, x1, y1, seed=1):
    a.rect(x0, y0, x1, y1, BLUE); random.seed(seed)
    for _ in range(260): x, y = random.uniform(x0, x1), random.uniform(y0, y1); a.line([(x, y), (x, min(y1, y + random.uniform(.02, .06)))], random.choice(['#4a86e0', '#2558ac']), 2)
def patch(a, x, y, w, h, c): a.rect(x - w, y - h, x + w, y + h, c); [a.line([(x + u * w * 1.18, y + v * h * .85), (x + u * w * .82, y + v * h * .85)], WHITE, 4) for u in (1, -1) for v in (-1, -.35, .35, 1)]
def breaker():
    rects = {}
    a = Art('b-jersey', 1008, 496, '#d23a34'); plaid(a, 14, 4); denim(a, 0, .56, 1, 1); a.rect(0, .56, 1, .60, '#1c3f80')      # once around, .5 in front, 0 and 1 in the middle of his back
    for x in (0, 1): a.poly([(x - .20, .60), (x - .10, .28), (x + .10, .28), (x + .20, .60)], BLUE); a.line([(x + .03, .30), (x - .15, 0)], '#1c3f80', 38); a.line([(x + .03, .30), (x - .15, 0)], BLUE, 30); words(a, x, .44, .10, 'BORN IN', WHITE, .72); words(a, x, .62, .15, 'A BARN', WHITE, .80)
    a.line([(0, .635), (.28, .635)], SUN, 3); a.line([(.72, .635), (1, .635)], SUN, 3); rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496); denim(a, 0, 0, 1, 1, 2); a.rect(0, .90, 1, 1, '#7fa9e6'); a.line([(0, .885), (1, .885)], SUN, 3); patch(a, .33, .48, .045, .15, REDDISH); patch(a, .70, .55, .040, .12, SUN); patch(a, .06, .50, .040, .13, '#3f9d3c'); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, REDDISH); [a.oval((i + .5) / 16, y, .012, .055, WHITE) for i in range(16) for y in ((.3,), (.7,))[i % 2]]; rects['band'] = (1536, 0, 512, 128, a)      # a farmer's kerchief
    a = Art('b-pumpkin', 496, 368, ORANGE)      # seen from the end that hits: ribs run to the middle, and it is carved and not amused
    for i in range(10):
        t = tau * (i + .5) / 10; a.poly([(.5, .5), (.5 + .7 * cos(t - .10), .5 + .7 * sin(t - .10)), (.5 + .7 * cos(t + .10), .5 + .7 * sin(t + .10))], '#ff962e'); t = tau * i / 10; a.poly([(.5, .5), (.5 + .7 * cos(t - .05), .5 + .7 * sin(t - .05)), (.5 + .7 * cos(t + .05), .5 + .7 * sin(t + .05))], '#d85a04')
    for s in (-1, 1): a.poly([(.5 + s * .05, .46), (.5 + s * .29, .28), (.5 + s * .26, .52)], '#3a1408'); a.poly([(.5 + s * .09, .46), (.5 + s * .25, .35), (.5 + s * .23, .49)], SUN)
    m = [(.20, .56), (.30, .66), (.36, .58), (.44, .68), (.50, .60), (.57, .68), (.64, .58), (.70, .66), (.80, .56), (.72, .76), (.60, .84), (.40, .84), (.28, .76)]; a.poly(m, '#3a1408'); a.poly([(.5 + (x - .5) * .82, .72 + (y - .72) * .62) for x, y in m], SUN)
    rects['pumpkin'] = (1536, 128, 512, 384, a)
    a = Art('b-bib', 384, 240, BLUE); denim(a, 0, 0, 1, 1, 5); a.rect(0, 0, 1, .06, '#1c3f80'); [a.line(q, SUN, 3) for q in ([(.03, .10), (.97, .10)], [(.04, .1), (.04, 1)], [(.96, .1), (.96, 1)])]; a.rect(.22, .30, .78, .86, '#4a86e0'); [a.line(q, SUN, 3) for q in ([(.24, .33), (.24, .83), (.76, .83), (.76, .33)], [(.22, .42), (.78, .42)])]; words(a, .5, .64, .24, 'HANK', WHITE, .8)
    rects['bib'] = (1792, 1280, 256, 400, a, 1)
    a = Art('b-leaf', 352, 240, '#3f9d3c'); [a.line([(.5, .5), (.5 + .5 * cos(t), .5 + .5 * sin(t))], '#7fd060', 5) for t in np.arange(5) * tau / 5]; rects['leaf'] = (1792, 1680, 256, 368, a, 1)
    for i, (k, c) in enumerate((('stem', '#4f7d2a'), ('strap', '#2a62bb'), ('brass', '#ffc93c'), ('straw', '#ffd95e'), ('inside', '#7a2c08'), ('vine', '#3f9d3c'))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    M = Image.open(SRC + '/tower-breaker-base.png').convert('RGB'); O = Image.open(SRC + '/tower-breaker-orm.png').convert('RGB'); rng = np.random.default_rng(5); k = O.width / 2048; M.paste(REDDISH, (128, 1856, 256, 1920)); uv = {}      # his leg bands, orange on the coast
    for n, (x, y, w, h, a, *turn) in rects.items():
        im = a.im.convert('RGB').resize((a.w, a.h), Image.LANCZOS); im = im.transpose(Image.Transpose.ROTATE_90) if turn else im; assert im.size == (w - 16, h - 16), (n, im.size, w, h); g = np.asarray(im).astype(np.float32); s = 4
        cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)).resize((w - 16, h - 16), Image.BICUBIC)); g = np.clip(g + (cloud * s + rng.normal(0, s * .5, cloud.shape))[..., None], 0, 255).astype(np.uint8); M.paste(Image.fromarray(np.pad(g, ((8, 8), (8, 8), (0, 0)), 'edge')), (x, y))
        O.paste((255, round(255 * dict(pumpkin=.38, brass=.3).get(n, .78)), 0), tuple(round(v * k) for v in (x, y, x + w, y + h))); uv[n] = [x + 8, y + 8, w - 16, h - 16, len(turn)]
    M.save(OUT + '/tower-breaker-corn-color.png'); O.save(OUT + '/tower-breaker-corn-orm.png'); import json; json.dump(uv, open(OUT + '/tower-breaker-corn-uv.json', 'w'))
breaker()
