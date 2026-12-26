"""Draws the flat art for the cruise ship's gear with the coast's drawing kit. White, royal blue, gold and lobster red stand out on teak and on the green hills. Needs Pillow and NumPy. python ship_paint.py"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); DESERT = os.path.join(ART, 'more-enemies-desert/source/desert_paint.py')
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'ship_paint.py'); exec(compile(t, 'coast paint', 'exec'))
t = open(DESERT, encoding='utf8').read(); exec(compile(t[t.index('from PIL import ImageFont'):t.index('def egg(')], 'desert paint', 'exec'))      # words(): lettering in the game's own font
WHITE, LINEN, NAVY, ROYAL, SEA, RED, GOLD, LOBSTER = '#ffffff', '#fffaf0', '#16264f', '#2346b8', '#12b5d8', '#e8263c', '#ffc12e', '#e8341c'


# ---------------------------------------------------------------- small surfer: y runs once along the ring, x round its tube. Paper umbrella: x once around, y 0 the tip
for k, a_, b_ in (('a', RED, WHITE), ('b', '#7a35e0', '#ffd21f'), ('c', '#0fa36b', '#ffffff')):
    a = Art('ring-' + k, 128, 512, b_); [a.rect(0, i / 5, 1, i / 5 + .1, a_) for i in range(5)]; a.save()
for k, C in (('a', ('#ff3f93', '#ffd21f')), ('b', ('#12b5d8', '#ffffff')), ('c', ('#ff7a1f', '#fff1d2'))):
    a = Art('paper-' + k, 512, 256, C[0]); [a.rect(i / 8, 0, i / 8 + 1 / 16, 1, C[1]) for i in range(8)]; a.rect(0, .90, 1, 1, C[0]); a.rect(0, .76, 1, .82, WHITE); [a.oval((i + .5) / 16, .62, .013, .030, RED) for i in range(16)]; a.save()
a = Art('floaty-ship', 128, 64, SEA); [a.rect(i / 4, 0, i / 4 + .125, 1, WHITE) for i in range(4)]; a.save()
a = Art('orange', 256, 256, '#ff8a1c'); a.oval(.5, .5, .44, .44, '#fff1cf')
for i in range(8): t = tau * i / 8 + .2; a.poly([(.5 + .05 * cos(t), .5 + .05 * sin(t))] + [(.5 + .39 * cos(t + d), .5 + .39 * sin(t + d)) for d in np.linspace(-.32, .32, 7)], '#ffa51f')
a.save()


# ---------------------------------------------------------------- swan, x across the wings from -2.8 to 2.8, y from the nose (-1.4, at the top) to the back (1.4). Upper half the back, lower half the belly
def anchor(a, x, y, r, c, w, k=1):
    k *= a.w / a.h; a.line([(x, y - r * .75 * k), (x, y + r * k)], c, w); a.line([(x - r * .45, y - r * .35 * k), (x + r * .45, y - r * .35 * k)], c, w); a.line([(x + r * .85 * sin(t), y + (r * .25 + r * .75 * cos(t)) * k) for t in np.linspace(-1.45, 1.45, 15)], c, w); a.oval(x, y - r * .92 * k, r * .24, r * .24 * k, c)
a = Art('swan', 2048, 1536, LINEN); q = lambda x, y, h: (.5 + x / 5.6, h + .5 * (y + 1.4) / 2.8); hs = [0, .07, .14, .22, .30, .38, .46, .54, .62, .70, .78, .86, .93, 1]
for h in (0, .5):
    for s in (-1, 1):
        for i, (u, v) in enumerate(zip(hs, hs[1:])):
            if i % 2: a.poly([q(s * u * 2.75, -1.4, h), q(s * v * 2.75, -1.4, h), q(s * v * 2.75, 1.4, h), q(s * u * 2.75, 1.4, h)], '#e9e2d6')      # the shady side of every pleat
        for x, w, c in ((2.02, .16, '#1f4fc4'), (2.26, .05, GOLD), (2.42, .05, '#1f4fc4')): a.poly([q(s * x, -1.4, h), q(s * (x + w), -1.4, h), q(s * (x + w), 1.4, h), q(s * x, 1.4, h)], c)
        c = q(s * 1.36, -.05, h); a.oval(*c, .062, .083, '#1f4fc4'); a.oval(*c, .054, .072, LINEN); anchor(a, *c, .036, '#1f4fc4', 11)      # the ship's own linen
a.save()
a = Art('ribbon', 128, 1024, '#1f4fc4'); a.rect(.12, 0, .20, 1, GOLD); a.rect(.80, 0, .88, 1, GOLD); [a.oval(.5, (i + .5) / 12, .10, .0125, WHITE) for i in range(12)]; a.save()
a = Art('menu', 1024, 1600, '#fff6e2')      # left half the top, right half the underside. y 0 at the front
for x in (0, .5):
    a.rect(x + .025, .03, x + .475, .97, GOLD); a.rect(x + .04, .04, x + .46, .96, '#fff6e2')
    words(a, x + .25, .16, .085, 'MENU', '#7a1f2e', .85); a.rect(x + .10, .225, x + .40, .232, GOLD)
    for i, (w, c, k) in enumerate((('DRESS', NAVY, .86), ('CODE:', NAVY, .86), ('FORMAL', RED, .74))): words(a, x + .25, .34 + i * .15, .11, w, c, k)
    a.rect(x + .10, .745, x + .40, .752, GOLD); [a.rect(x + .12, .79 + i * .045, x + (.38, .32, .36)[i], .803 + i * .045, '#c9b79a') for i in range(3)]
a.save()
a = Art('undies', 512, 1024, '#ffffff')      # the coast's hearts are anchors here. The same name as the coast's picture, because only that one repeats
for i in range(7):
    for j in range(4): anchor(a, (j + .5 * (i % 2)) / 4 + .12, (i + .5) / 7, .075, RED, 9)
a.save()
a = Art('shorts-ship', 512, 256, '#1b2a5c'); a.rect(.235, 0, .265, 1, GOLD); a.rect(.735, 0, .765, 1, GOLD); a.rect(.49, .0, .51, .9, '#101a3e'); a.rect(0, .9, 1, 1, RED); a.save()      # dinner trousers, too short


# ---------------------------------------------------------------- crowd carrier: a captain's coat. x once around with the front at .5 and his back at 0 and 1. y from the collar (z 3.05) to the hem (z .3)
Y_ = lambda z: 1 - (z - .3) / 2.75
a = Art('captain-coat', 2048, 1024, ROYAL); a.rect(0, Y_(.52), 1, Y_(.40), GOLD); a.rect(0, Y_(.62), 1, Y_(.58), GOLD); a.rect(.497, 0, .503, 1, '#142a78')
for z in (2.10, 1.50, 1.28, .78):
    for s in (-1, 1): x = .5 + s * .062; a.oval(x, Y_(z), .0165, .033, '#a86a00'); a.oval(x, Y_(z) - .003, .0145, .029, GOLD); a.oval(x - .004, Y_(z) - .012, .004, .008, '#fff0b8')
for s in (-1, 1): a.line([(.5 + s * .10, 0), (.5 + s * .10, Y_(.62))], GOLD, 7)
for x in (0, 1):
    a.rect(x - .165, Y_(2.24), x + .165, Y_(1.40), GOLD); a.rect(x - .157, Y_(2.20), x + .157, Y_(1.44), WHITE); words(a, x, Y_(2.01), .105, 'REAL', RED, .95); words(a, x, Y_(1.65), .115, 'CAPTAIN', NAVY, .60)
a.save()
a = Art('captain-sleeve', 1024, 512, ROYAL); [a.rect(0, y, 1, y + .045, GOLD) for y in (.62, .70, .78)]; a.save()
a = Art('anchor', 256, 256, GOLD); a.oval(.5, .5, .42, .42, NAVY); anchor(a, .5, .50, .25, GOLD, 15); a.save()
a = Art('badge-ship', 640, 432, WHITE); a.rect(0, 0, 1, .30, RED); words(a, .5, .15, .17, 'HELLO, I AM', WHITE, .80); words(a, .5, .53, .24, 'TALL', NAVY, 1); words(a, .5, .83, .13, 'AND ONE PERSON', NAVY, .66); a.save()


# ---------------------------------------------------------------- goose knight. The towel: u from the chest to the tail, v from the hem up to the spine, the same for both flanks. y counts down
a = Art('towel-ship', 768, 384, WHITE); a.rect(0, .84, 1, .94, '#1f6fe0'); a.rect(0, .78, 1, .81, '#1f6fe0'); a.rect(0, 0, .05, 1, '#1f6fe0'); a.rect(.95, 0, 1, 1, '#1f6fe0'); words(a, .50, .36, .27, 'NOT A', '#1f6fe0', .85); words(a, .50, .63, .24, 'GOOSE', RED, .95); a.save()
a = Art('bellboy', 256, 256, RED); [a.oval(.5 + s * .10, y, .034, .034, GOLD) for s in (-1, 1) for y in (.28, .48, .68)]; a.rect(.49, 0, .51, 1, '#a3142a'); a.rect(0, .0, 1, .09, GOLD); a.rect(0, .90, 1, 1, NAVY); a.save()
a = Art('pole', 128, 512, '#f0c987'); [a.rect(0, y, 1, y + .06, c) for y, c in ((.03, WHITE), (.09, RED), (.74, RED), (.80, WHITE), (.86, RED))]; a.save()
a = Art('egg-ship', 256, 256, '#ffe9c4'); words(a, .5, .40, .15, 'NOT FOR', '#d3202a', .62); words(a, .5, .58, .15, 'BREAKFAST', '#d3202a', .50); a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
def breaker():
    rects = {}
    a = Art('b-jersey', 1008, 496, WHITE)      # a waiter's jacket. Once around, .5 in front, 0 and 1 in the middle of his back
    for s in (-1, 1): [a.oval(.5 + s * .055, y, .010, .020, GOLD) for y in (.25, .45, .65)]
    a.rect(.497, .1, .503, .9, '#c9d2e4')
    for x in (0, 1): a.rect(x - .165, .20, x + .165, .71, GOLD); a.rect(x - .157, .215, x + .157, .695, RED); words(a, x, .33, .16, 'ROOM', WHITE, .78); words(a, x, .56, .16, 'SERVICE', WHITE, .54)
    a.rect(0, .90, 1, 1, NAVY); a.rect(0, .86, 1, .89, GOLD); rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496, NAVY); [a.rect(x - .018, 0, x + .018, 1, GOLD) for x in (.25, .75)]; a.rect(0, .90, 1, 1, GOLD); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, WHITE); a.rect(0, .0, 1, .16, GOLD); a.rect(0, .84, 1, 1, GOLD); words(a, .5, .5, .46, 'WAITER', NAVY, .42); rects['band'] = (1536, 0, 512, 128, a)
    a = Art('b-shell', 496, 368, LOBSTER); random.seed(6)      # y 1 at the wrist, 0 at the nose
    [a.oval(random.random(), random.random(), .010 * k, .013 * k, c) for k, c in [(random.uniform(.5, 1.3), random.choice(('#ff6a3c', '#ff7a4a', '#c41f10'))) for _ in range(150)]]
    [a.line(bez([(0, y), (.25, y + .05), (.75, y + .05), (1, y)]), '#a81608', 9) for y in (.12, .30, .48)]
    a.line([(.5, .0), (.5, .75)], '#a81608', 5); rects['shell'] = (1536, 128, 512, 384, a)
    a = Art('b-bib', 384, 240, WHITE); a.rect(0, 0, 1, .03, RED); words(a, .5, .20, .17, 'TONIGHT:', NAVY, .84); words(a, .5, .47, .28, 'TOWER', RED, .95)      # with a drawing, for guests who can't read
    a.rect(.40, .68, .60, .93, NAVY); [a.rect(.40 + i * .08, .62, .44 + i * .08, .69, NAVY) for i in range(3)]; a.rect(.47, .80, .53, .93, WHITE)
    for s in (-1, 1): a.line([(.5 + s * .22, .66), (.5 + s * .22, .94)], '#8f9bb4', 8)
    [a.line([(.28 + d, .64), (.28 + d, .73)], '#8f9bb4', 4) for d in (-.025, 0, .025)]; a.oval(.72, .70, .024, .07, '#8f9bb4'); rects['bib'] = (1792, 1280, 256, 400, a, 1)
    for i, (k, c) in enumerate((('claw', LOBSTER), ('white', WHITE), ('ink', '#1a1030'), ('pink', '#ff9d86'), ('gold', GOLD))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    M = Image.open(SRC + '/tower-breaker-base.png').convert('RGB'); O = Image.open(SRC + '/tower-breaker-orm.png').convert('RGB'); rng = np.random.default_rng(5); k = O.width / 2048
    M.paste(GOLD, (128, 1856, 256, 1920)); uv = {}      # his leg bands, orange on the coast
    for n, (x, y, w, h, a, *turn) in rects.items():
        im = a.im.convert('RGB').resize((a.w, a.h), Image.LANCZOS); im = im.transpose(Image.Transpose.ROTATE_90) if turn else im; assert im.size == (w - 16, h - 16), (n, im.size, w, h); g = np.asarray(im).astype(np.float32); s = 1.5 if n in ('ink', 'white') else 5
        cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)).resize((w - 16, h - 16), Image.BICUBIC)); g = np.clip(g + (cloud * s + rng.normal(0, s * .5, cloud.shape))[..., None], 0, 255).astype(np.uint8); M.paste(Image.fromarray(np.pad(g, ((8, 8), (8, 8), (0, 0)), 'edge')), (x, y))
        O.paste((255, round(255 * dict(ink=.12, white=.25, shell=.28, claw=.28, bib=.5, gold=.3).get(n, .78)), 0), tuple(round(v * k) for v in (x, y, x + w, y + h))); uv[n] = [x + 8, y + 8, w - 16, h - 16, len(turn)]
    M.save(OUT + '/tower-breaker-ship-color.png'); O.save(OUT + '/tower-breaker-ship-orm.png'); import json; json.dump(uv, open(OUT + '/tower-breaker-ship-uv.json', 'w'))
breaker()
