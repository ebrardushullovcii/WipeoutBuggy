"""Draws the flat art for the airport gear with the coast's drawing kit. Red, yellow, white and orange stand out on tarmac and on grass. Needs Pillow and NumPy. python airport_paint.py"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); DESERT = os.path.join(ART, 'more-enemies-desert/source/desert_paint.py')
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'airport_paint.py'); exec(compile(t, 'coast paint', 'exec'))
t = open(DESERT, encoding='utf8').read(); exec(compile(t[t.index('from PIL import ImageFont'):t.index('def egg(')], 'desert paint', 'exec'))      # words(): lettering in the game's own font
WHITE, NAVY, RED, YELLOW, ORANGE, SILVER, TEAL, BLUE, CREAM_ = '#ffffff', '#16264f', '#e0243f', '#ffcf1f', '#ff6a1f', '#e6eef4', '#12a79c', '#2f62e0', '#fff1d2'


def plane(a, x, y, r, c, k=.5, turn=0):
    """A little plane seen from above, its nose up. k: how much wider than high the piece is."""
    P = [(0, -1), (.12, -.75), (.14, -.3), (.95, .2), (.95, .38), (.14, .15), (.10, .62), (.38, .85), (.38, .98), (0, .88)]; P = P + [(-u, v) for u, v in P[::-1]]
    a.poly([(x + r * k * (u * cos(turn) - v * sin(turn)), y + r * (u * sin(turn) + v * cos(turn))) for u, v in P], c)


# ---------------------------------------------------------------- small surfer
a = Art('minor', 256, 160, WHITE); a.rect(0, 0, 1, .26, RED); a.rect(0, .9, 1, 1, RED); words(a, .5, .58, .44, 'MINOR', NAVY, .72); a.save()
a = Art('floaty-airport', 128, 64, RED); [a.rect(i / 4, 0, i / 4 + .125, 1, WHITE) for i in range(4)]; a.save()


# ---------------------------------------------------------------- life vest kite, x across from -2.8 to 2.8, y from the front (-1.4, at the top) to the back (1.4). Upper half the back, lower half the belly, which is what everybody sees
a = Art('vest', 2048, 1536, YELLOW); q = lambda x, y, h: (.5 + x / 5.6, h + .5 * (y + 1.4) / 2.8)
for h in (0, .5):
    for s in (-1, 1):
        for x0, x1 in ((1.98, 2.12), (2.24, 2.32)): a.poly([q(s * x, y, h) for x, y in ((x0, -1.4), (x1, -1.4), (x1 + .1, 1.4), (x0 + .1, 1.4))], SILVER if x0 < 2.2 else ORANGE)      # shines at night
    a.poly([q(x, y, h) for x, y in ((-1.62, -.62), (1.62, -.62), (1.62, .62), (-1.62, .62))], WHITE); a.poly([q(x, y, h) for x, y in ((-1.54, -.56), (1.54, -.56), (1.54, .56), (-1.54, .56))], RED)
    m_ = Art('vest-words', 1120, 420, RED); words(m_, .5, .30, .36, 'BLOW HERE', WHITE, .92); words(m_, .5, .72, .30, 'IF YOU MUST', YELLOW, .80); g = m_.im.convert('RGB').resize((round(3.0 / 5.6 * a.im.width), round(.5 * 1.06 / 2.8 * a.im.height)), Image.LANCZOS)
    g = g.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if not h else g; x, y = q(-1.5, -.53, h); a.im.paste(g, (round(x * a.im.width), round(y * a.im.height)))
a.save()
a = Art('strap', 64, 512, NAVY); [a.rect(0, i / 12, 1, i / 12 + .02, '#3a4d80') for i in range(12)]; a.rect(.44, 0, .56, 1, YELLOW); a.save()
a = Art('safety-card', 1024, 1536, WHITE)      # y 0 the front
def man(a, x, y, r, c=NAVY): a.oval(x, y, r, r * .667, c)
a.rect(0, 0, 1, .16, BLUE); words(a, .5, .08, .085, 'SAFETY', WHITE, 1.1); a.rect(0, .97, 1, 1, BLUE)
for i, y in enumerate((.18, .44, .70)):
    for j, x in enumerate((.04, .52)):
        ok = (i + j) % 2 == 0; a.rect(x, y, x + .44, y + .245, '#1fae4b' if ok else RED); a.rect(x + .018, y + .012, x + .422, y + .233, '#eaf6ff'); cx, cy = x + .22, y + .12
        if i == 0 and j == 0: man(a, cx - .05, cy - .055, .04); a.line([(cx - .05, cy - .03), (cx - .06, cy + .05), (cx + .06, cy + .05), (cx + .06, cy + .09)], NAVY, 30); a.line([(cx - .11, cy - .03), (cx - .11, cy + .09)], ORANGE, 26)      # sit
        elif i == 0: a.line([(cx - .15, cy + .08), (cx - .05, cy + .055), (cx + .05, cy + .085), (cx + .15, cy + .055)], BLUE, 22); a.line([(cx - .12, cy + .045), (cx + .12, cy + .005)], ORANGE, 26); man(a, cx + .01, cy - .085, .035); a.line([(cx, cy - .06), (cx, cy + .01)], NAVY, 26); a.line([(cx - .09, cy - .05), (cx + .09, cy - .035)], NAVY, 18)      # don't surf
        elif i == 1 and j == 0: man(a, cx, cy, .085, '#d98a50'); a.line([(cx - .10, cy - .07), (cx, cy - .125), (cx + .10, cy - .07)], '#9db0c8', 9); a.oval(cx, cy + .018, .05, .035, YELLOW)      # the upper mask? the lower one? this one
        elif i == 1: plane(a, cx, cy, .095, NAVY, 1.3, .9)
        elif j == 0: a.rect(cx - .10, cy - .05, cx + .10, cy + .07, ORANGE); a.line([(cx - .04, cy - .05), (cx - .04, cy - .08), (cx + .04, cy - .08), (cx + .04, cy - .05)], NAVY, 14)
        else: a.poly([(cx - .13, cy - .02), (cx, cy - .02), (cx, cy - .07), (cx + .14, cy + .012), (cx, cy + .09), (cx, cy + .045), (cx - .13, cy + .045)], '#1fae4b')
        if not ok: a.line([(x + .03, y + .22), (x + .41, y + .025)], RED, 20)
a.save()
a = Art('shorts-airport', 512, 256, TEAL)
for i in range(8): plane(a, i / 8 + .06, (.34, .60)[i % 2], .13, WHITE, .5, .6)
a.rect(0, .9, 1, 1, ORANGE); a.save()


# ---------------------------------------------------------------- crowd carrier: a uniform. x once around with the front at .5 and the back at 0 and 1. y from the collar (z 3.05) to the hem (z .3)
Y_ = lambda z: 1 - (z - .3) / 2.75
a = Art('uniform', 2048, 1024, RED); a.rect(0, Y_(.62), 1, 1, NAVY); a.rect(0, Y_(.70), 1, Y_(.62), WHITE)
a.rect(.492, 0, .508, Y_(.70), '#b3142f')
for z in (2.05, 1.55, 1.15): [a.oval(x, Y_(z), .011, .022, YELLOW) for x in (.462, .538)]
for x in (.30, .70): a.rect(x - .004, Y_(2.3), x + .004, Y_(.70), '#b3142f')
for x in (0, 1): words(a, x, Y_(2.03), .098, 'CABIN', WHITE, .9); words(a, x, Y_(1.66), .098, 'CREW', WHITE, .95); words(a, x, Y_(2.62), .070, 'HONESTLY', YELLOW, .72)
a.save()
a = Art('uniform-sleeve', 1024, 512, RED); a.rect(0, .74, 1, .79, YELLOW); a.rect(0, .84, 1, .89, YELLOW); a.save()
a = Art('pillbox', 512, 256, RED); a.rect(0, .0, 1, .26, NAVY); a.save()
a = Art('crew-badge', 512, 288, WHITE); a.rect(0, 0, 1, .30, NAVY); words(a, .5, .15, .17, 'HELLO, I AM', WHITE, .95); words(a, .5, .66, .42, 'ONE', RED, 1.1); a.save()
a = Art('drinks', 512, 512, '#c3d0de'); a.rect(.04, .04, .96, .96, '#e6eef4'); a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
def breaker():
    rects = {}
    a = Art('b-jersey', 1008, 496, ORANGE)      # once around, .5 in front, 0 and 1 in the middle of his back
    for x in (.34, .66, .17, .83): a.rect(x - .028, 0, x + .028, 1, YELLOW); a.rect(x - .017, 0, x + .017, 1, SILVER)
    a.rect(0, .72, 1, .86, YELLOW); a.rect(0, .75, 1, .83, SILVER); a.rect(.494, 0, .506, 1, NAVY)
    for x in (0, 1): a.rect(x - .15, .20, x + .15, .69, NAVY); words(a, x, .33, .17, 'WE CARE', WHITE, .47); words(a, x, .55, .15, '(WE DON\'T)', YELLOW, .43)
    a.rect(0, .90, 1, 1, NAVY); rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496, NAVY); a.rect(0, .62, 1, .80, YELLOW); a.rect(0, .66, 1, .76, SILVER); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, YELLOW); [a.poly([(i / 10, 0), (i / 10 + .05, 0), (i / 10 + .09, 1), (i / 10 + .04, 1)], NAVY) for i in range(-1, 11)]; rects['band'] = (1536, 0, 512, 128, a)
    a = Art('b-case', 496, 240, '#b5552a')      # the sides of the suitcases. y 0 at the wrist, 1 at the end that hits
    [a.rect(x - .012, 0, x + .012, 1, '#8f3f1c') for x in (.02, .27, .52, .77)]; a.rect(0, .80, 1, .86, CREAM_); a.rect(0, .20, 1, .26, CREAM_)
    for x, c in ((.14, TEAL), (.64, YELLOW)): a.oval(x, .52, .07, .15, WHITE); a.oval(x, .52, .058, .125, c); plane(a, x, .52, .10, WHITE, .5, .6)
    rects['case'] = (1536, 128, 512, 256, a)
    a = Art('b-end', 496, 112, WHITE); a.rect(0, 0, 1, .10, RED); a.rect(0, .90, 1, 1, RED); words(a, .5, .5, .62, 'FRAGILE', RED, 1.0); rects['end'] = (1536, 384, 512, 128, a)
    a = Art('b-sign', 384, 240, YELLOW); a.rect(.0, 0, 1, .20, NAVY); words(a, .5, .10, .13, 'GATE 9', WHITE, 1); words(a, .5, .42, .24, 'THIS SIDE', NAVY, .66); words(a, .37, .75, .28, 'UP', RED, 1.1)
    a.poly([(.72, .96), (.72, .74), (.63, .74), (.78, .56), (.93, .74), (.84, .74), (.84, .96)], RED); rects['sign'] = (1792, 1280, 256, 400, a, 1)
    a = Art('b-cup', 352, 240, '#e0243f'); a.oval(.5, .5, .33, .36, NAVY); a.oval(.5, .5, .22, .24, '#e0243f'); rects['cup'] = (1792, 1680, 256, 368, a, 1)
    for i, (k, c) in enumerate((('fluff', '#ffffff'), ('metal', '#ffcf4a'), ('leather', '#7a3517'), ('ink', '#1a1030'), ('cord', '#16264f'), ('pad', '#16264f'))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    M = Image.open(SRC + '/tower-breaker-base.png').convert('RGB'); O = Image.open(SRC + '/tower-breaker-orm.png').convert('RGB'); rng = np.random.default_rng(5); k = O.width / 2048
    M.paste('#ffcf1f', (128, 1856, 256, 1920)); uv = {}      # his leg bands, orange on the coast
    for n, (x, y, w, h, a, *turn) in rects.items():
        im = a.im.convert('RGB').resize((a.w, a.h), Image.LANCZOS); im = im.transpose(Image.Transpose.ROTATE_90) if turn else im; assert im.size == (w - 16, h - 16), (n, im.size, w, h); g = np.asarray(im).astype(np.float32); s = 1.5 if n in ('ink', 'fluff') else 5
        cloud = np.asarray(Image.fromarray(rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)).resize((w - 16, h - 16), Image.BICUBIC)); g = np.clip(g + (cloud * s + rng.normal(0, s * .5, cloud.shape))[..., None], 0, 255).astype(np.uint8); M.paste(Image.fromarray(np.pad(g, ((8, 8), (8, 8), (0, 0)), 'edge')), (x, y))
        O.paste((255, round(255 * dict(metal=.35, case=.5, end=.45, sign=.45).get(n, .7)), 0), tuple(round(v * k) for v in (x, y, x + w, y + h))); uv[n] = [x + 8, y + 8, w - 16, h - 16, len(turn)]
    M.save(OUT + '/tower-breaker-airport-color.png'); O.save(OUT + '/tower-breaker-airport-orm.png'); import json; json.dump(uv, open(OUT + '/tower-breaker-airport-uv.json', 'w'))
breaker()
