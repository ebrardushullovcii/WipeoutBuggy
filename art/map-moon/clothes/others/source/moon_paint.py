"""Draws the flat art for the moon gear with the coast's drawing kit. Everything is bright and warm or deep blue, because the ground up there is grey. Needs Pillow and NumPy. python moon_paint.py"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.abspath(os.path.join(HERE, '../../../..')); DAM = os.path.join(ART, 'more-enemies-dam/source/dam_paint.py')
t = open(os.path.join(ART, 'more-enemies/source/paint.py'), encoding='utf8').read(); t = t[:t.index('# ---------------------------------------------------------------- faces')]; __file__ = os.path.join(HERE, 'moon_paint.py'); exec(compile(t, 'coast paint', 'exec'))
t = open(os.path.join(ART, 'more-enemies-desert/source/desert_paint.py'), encoding='utf8').read(); exec(compile(t[t.index('from PIL import ImageFont'):t.index('def egg(')], 'desert paint', 'exec'))      # words(): lettering in the game's own font
WHITE, SNOW, NAVY, BLUE, ORANGE, SUN, CHEESE, HOLE, SILVER, RED = '#ffffff', '#f3f6fc', '#22357e', '#2f62e0', '#ff7a1f', '#ffcf1f', '#ffc22e', '#c07a10', '#dfe6f2', '#f0263c'


# ---------------------------------------------------------------- small surfer: a stick of gum. x: left half the top, right half the underside. y: 0 the nose, 1 the tail. The wrapper starts at .62
def gum(name, base, dark, paper, ink, word):
    a = Art(name, 1024, 1024, base); random.seed(name)
    for h in (0, .5):
        for i in range(16): a.line([(h + .02, i * .042), (h + .48, i * .042)], dark, 9)
        a.rect(h, .61, h + .5, 1, paper); a.rect(h, .625, h + .5, .645, SILVER); a.rect(h, .95, h + .5, .97, SILVER); words(a, h + .25, .795, .20, word, ink, .78, 0 if h else 180)
    a.save()
gum('gum-a', '#ff78b4', '#f05a9e', '#fff6e0', '#e0257c', 'GUM'); gum('gum-b', '#56dcae', '#35bd90', '#fff6e0', '#0b8f68', 'GUM'); gum('gum-c', '#a184ff', '#8263ea', '#fff6e0', '#5a34c8', 'GUM')
a = Art('floaty-moon', 128, 64, SILVER); [a.rect(i / 4, 0, i / 4 + .125, 1, '#8fa3c4') for i in range(4)]; a.save()


# ---------------------------------------------------------------- satellite. The panels: x across from -2.8 to 2.8, y from front to back. Upper half the top, lower half what you see from the ground
a = Art('sat-panel', 2048, 1024, '#1f56c8')
for h in (0, .5):
    for x0, x1 in ((.66, 1.68), (1.78, 2.75)):
        for s in (-1, 1):
            u = sorted((.5 + s * x0 / 5.6, .5 + s * x1 / 5.6)); a.rect(u[0], h, u[1], h + .5, SUN)
            for i in range(4):
                for j in range(5):
                    w, k = (u[1] - u[0]), .5; x = u[0] + w * (.035 + .235 * i); y = h + k * (.045 + .185 * j); a.rect(x, y, x + w * .215, y + k * .165, '#2867e6' if (i + j) % 2 else '#1b4bb8'); a.line([(x + w * .03, y + k * .12), (x + w * .12, y + k * .03)], '#7fb0ff', 5)
for s, w in ((-1, 'I AM'), (1, 'LOST')):      # words go over both halves of a wing
    words(a, .5 + s * 1.705 / 5.6, .75, .27, w, WHITE, .84)
a.save()
a = Art('sat-note', 256, 180, '#fffdf4'); words(a, .5, .34, .30, 'WHICH WAY', RED, .55); words(a, .5, .70, .32, 'IS DOWN?', NAVY, .62); a.save()
a = Art('shorts-moon', 512, 256, '#2b3f9e'); random.seed(1)
for i in range(14):
    x, y, r = i / 14 + .03, (.22, .48, .72)[i % 3], .028; a.poly([(x + r * (1 if k % 2 == 0 else .45) * sin(k * pi / 5), y - 2 * r * (1 if k % 2 == 0 else .45) * cos(k * pi / 5)) for k in range(10)], SUN)
a.rect(0, .9, 1, 1, ORANGE); a.save()


# ---------------------------------------------------------------- crowd carrier: the suit. x once around with the front at .5 and its back at 0 and 1. y from the collar (z 3.05) to the hem (z .3)
Y_ = lambda z: 1 - (z - .3) / 2.75
a = Art('suit', 2048, 1024, SNOW)
for i in range(9): y = Y_(.55 + i * .28); a.line([(0, y), (1, y)], '#c6d0e2', 5)      # quilted
a.rect(0, Y_(.62), 1, 1, NAVY); a.rect(0, Y_(.70), 1, Y_(.62), ORANGE)
for x in (.115, .885, .36, .64): a.rect(x - .012, 0, x + .012, Y_(.70), ORANGE)
for x in (0, 1): a.rect(x - .108, Y_(2.21), x + .108, Y_(1.47), WHITE); words(a, x, Y_(2.02), .115, 'ONE', RED, 1.0); words(a, x, Y_(1.66), .088, 'ASTRONAUT', NAVY, .60)
a.save()
a = Art('suit-sleeve', 1024, 512, SNOW); [a.rect(0, y, 1, y + .07, c) for y, c in ((.30, ORANGE), (.40, NAVY), (.72, ORANGE))]; [a.line([(0, y), (1, y)], '#c6d0e2', 5) for y in (.15, .58, .88)]; a.save()
a = Art('suit-box', 512, 440, SILVER); a.rect(.06, .08, .58, .46, '#0e1c3a'); a.line([(.10, .30), (.20, .30), (.25, .14), (.31, .40), (.36, .26), (.54, .26)], '#3dff9a', 10)      # still alive, all nine
for i in range(3):
    for j in range(2): a.oval(.70 + .15 * j, .16 + .15 * i, .050, .058, (RED, SUN, '#1fae4b', BLUE, ORANGE, WHITE)[i * 2 + j])
a.rect(.06, .60, .94, .92, NAVY); words(a, .5, .76, .20, 'DO NOT', SUN, .85); a.save()
a = Art('suit-sign', 512, 320, '#fffdf4'); [a.rect(*q, RED) for q in ((0, 0, 1, .05), (0, .95, 1, 1), (0, 0, .035, 1), (.965, 0, 1, 1))]; words(a, .5, .30, .32, 'ONLY', NAVY, .95); words(a, .5, .70, .34, '1 GUY', RED, .95); a.save()


# ---------------------------------------------------------------- goose knight. The blanket: u from the chest to the tail, v from the hem up to the spine, the same for both flanks. y counts down
a = Art('blanket-moon', 768, 384, SNOW); a.rect(0, .90, 1, 1, ORANGE); a.rect(0, 0, 1, .10, NAVY); a.rect(0, .10, 1, .14, ORANGE); a.rect(0, 0, .02, 1, ORANGE); a.rect(.98, 0, 1, 1, ORANGE); words(a, .60, .60, .42, 'HONK 1', RED, .82); a.save()
a = Art('extinguisher', 256, 256, '#e8202a'); a.rect(0, .30, 1, .72, '#fffaf0'); [words(a, x, .51, .17, 'WHOOSH', '#e8202a', .62) for x in (0, .5, 1)]; a.save()
a = Art('toaster', 512, 256, '#d8e1ec'); a.rect(0, .80, 1, .88, RED); a.rect(0, .92, 1, 1, '#3a4358'); [a.rect(i / 16, .10, i / 16 + .012, .72, '#aebbd0') for i in range(16)]; words(a, .5, .46, .34, 'CRUNCH', RED, .30); a.save()
a = Art('spacesuit', 256, 256, SNOW); a.rect(.46, 0, .54, 1, ORANGE); a.rect(0, .84, 1, 1, NAVY); a.rect(.56, .20, .80, .46, NAVY); a.oval(.68, .33, .07, .07, SUN); a.rect(.20, .22, .42, .30, RED); a.rect(.20, .34, .42, .42, BLUE); a.save()
a = Art('egg-moon', 256, 256, '#ffe9c4'); words(a, .5, .42, .24, 'HELLO', NAVY, .75); words(a, .5, .66, .24, 'EARTH', RED, .75); a.save()


# ---------------------------------------------------------------- tower breaker: the coast's own picture, where only his clothes change. Everything else keeps its place, pixel for pixel
def breaker():
    rects = {}; random.seed(8)
    a = Art('b-jersey', 1008, 496, SNOW); [a.line([(0, y), (1, y)], '#c6d0e2', 5) for y in (.25, .45, .65)]      # once around, .5 in front, 0 and 1 in the middle of his back
    for x in (.30, .70): a.rect(x - .02, 0, x + .02, 1, ORANGE)
    for x in (0, 1): a.rect(x - .165, .20, x + .165, .69, NAVY); a.rect(x - .157, .215, x + .157, .675, WHITE); words(a, x, .33, .17, 'SAY', NAVY, .95); words(a, x, .55, .19, 'CHEESE', RED, .62)
    a.rect(0, .90, 1, 1, NAVY); rects['jersey'] = (0, 1280, 1024, 512, a)
    a = Art('b-short', 1008, 496, SNOW); [a.rect(x - .03, 0, x + .03, 1, ORANGE) for x in (.25, .75)]; [a.line([(0, y), (1, y)], '#c6d0e2', 5) for y in (.3, .6)]; a.rect(0, .84, 1, 1, NAVY); rects['short'] = (0, 768, 1024, 512, a)
    a = Art('b-band', 496, 112, NAVY); a.rect(0, .38, 1, .62, SUN); rects['band'] = (1536, 0, 512, 128, a)
    a = Art('b-rock', 496, 368, CHEESE)
    for _ in range(26): x, y, r = random.random(), random.random(), random.uniform(.014, .042); [(a.oval(x + k, y, r, r * 1.35, HOLE), a.oval(x + k, y + r * .25, r * .8, r * 1.0, '#dd9216')) for k in (-1, 0, 1)]
    rects['rock'] = (1536, 128, 512, 384, a)
    a = Art('b-sign', 384, 240, '#fffdf4')      # his napkin, used
    for i in range(12):
        for j in range(7):
            if (i + j) % 2: a.rect(i / 12, j / 7, (i + 1) / 12, (j + 1) / 7, '#ff9aa8')
    a.rect(.10, .20, .90, .80, '#fffdf4'); words(a, .5, .50, .42, 'YUM', RED, 1.0); [a.oval(x, y, r, r * 1.5, SUN) for x, y, r in ((.16, .84, .035), (.82, .16, .030), (.90, .72, .025))]
    rects['sign'] = (1792, 1280, 256, 400, a, 1)
    a = Art('b-grater', 352, 240, '#c9d4e2')
    for i in range(12):
        for j in range(6): x, y = (i + .5 * (j % 2) + .25) / 12, .16 + j * .135; a.oval(x, y, .022, .030, '#59657c'); a.oval(x, y + .018, .020, .018, '#eef3f9')
    a.rect(0, 0, 1, .05, '#8b99b0'); a.rect(0, .94, 1, 1, '#8b99b0'); rects['grater'] = (1792, 1680, 256, 368, a, 1)
    for i, (k, c) in enumerate((('fluff', '#f8faff'), ('hole', '#c97a10'), ('inner', '#ffd968'), ('ink', '#22357e'), ('cord', ORANGE), ('sole', '#3a4358'))): rects[k] = (i * 128, 1920, 128, 128, Art('b-' + k, 112, 112, c))
    t = open(DAM, encoding='utf8').read(); i = t.index("    M = Image.open(SRC + '/tower-breaker-base.png')"); t = t[i:t.index('\nbreaker()', i)].replace('tower-breaker-dam', 'tower-breaker-moon').replace("M.paste('#f0263c', (128", "M.paste('#ff7a1f', (128"); exec('\n'.join(q[4:] for q in t.splitlines()), {**globals(), 'rects': rects})
breaker()
