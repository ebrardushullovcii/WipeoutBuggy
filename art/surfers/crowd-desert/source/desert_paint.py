"""Draws the desert picture: the same people as on the coast, new clothes, hats and boards in colours that stand out on red and on cream sand.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python desert_paint.py"""
import math
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
OUT = os.path.join(layout.HERE, 'maps'); TURQ, NAVY, LEMON, COAL = '#12a7b5', '#16324f', '#ffd21f', '#23242c'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap='#ffffff', rail='#ffffff', fin=NAVY, trim=NAVY, trim2=LEMON, band=NAVY, flower='#1fb5c9', blush='#ffffff', brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole=TURQ, strap='#ffffff', rail='#ffffff', fin=NAVY, trim=TURQ, trim2='#ffffff', band=NAVY, flower=LEMON)
over('finn', sole='#5a3b26', rail='#ffffff', fin=COAL, trim='#1f7a3a', trim2='#fff1d8', band='#2f8f4a')
over('luna', rail='#ffffff', fin='#18294d', trim='#ff7a93', trim2='#18294d', band='#ffffff')
over('bo', rail='#ffffff', fin='#143a74', trim='#2f9bf0', trim2='#ffffff', flower='#143a74')
over('june', sole=COAL, strap='#ffffff', rail=COAL, fin=COAL, trim='#ffffff', trim2='#ffffff', band=LEMON, flower=LEMON)


def flake(a, x, y, r, c, w, k=.5):
    for i in range(6):
        t = i * pi / 3; e = (x + r * sin(t), y + r * k * cos(t)); a.line([(x, y), e], c, w)
        for g in (-1, 1): m = (x + r * .6 * sin(t), y + r * .6 * k * cos(t)); a.line([m, (m[0] + r * .3 * sin(t + g * .8), m[1] + r * .3 * k * cos(t + g * .8))], c, w * .8)
def dunes(a, rows, amp=.02, n=1.5):
    for y, h, c, ph in rows: a.poly([(x, y + amp * sin(x * tau * n + ph)) for x in np.linspace(0, 1, 50)] + [(x, y + h + amp * sin(x * tau * n + ph)) for x in np.linspace(1, 0, 50)], c)
def straps(a, z=(.33, .69)):      # painted bindings, so the far versions have them too
    for y in z: a.poly([(.20, y - .012), (.80, y + .012), (.80, y + .052), (.20, y + .028)], '#101c2c')


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':
        torso = suit(n, '#ffffff'); [torso.rect(x0, y, x1, y + .055, TURQ) for y in (.56, .68, .80, .92) for x0, x1 in ((0, 1),)]; low = Art('bottom', TURQ, '#0c8793'); [low.rect(x - .035, 0, x + .035, 1, '#ffffff') for x in (.25, .75)]
    if n == 'finn':      # the whole bottle, rubbed in with both hands
        W, S, B = '#ffffff', '#e3edf4', '#ff9f7b'; random.seed(11)
        def smear(a, x, y, dx, dy, c, w, k=4, gap=1.25):      # one swipe with a hand: k fingers side by side, each stops somewhere else
            l = math.hypot(dx * a.w, dy * a.h); nx, ny = -dy * a.h / l, dx * a.w / l
            for i in range(k): o = (i - (k - 1) / 2) * w * gap; e = random.uniform(.78, 1.08); X_, Y_ = x + nx * o / a.w, y + ny * o / a.h; a.line(bez([(X_, Y_), (X_ + dx * e * .5 + nx * w * .5 / a.w, Y_ + dy * e * .5 + ny * w * .5 / a.h), (X_ + dx * e, Y_ + dy * e)]), c, w)
        for x in np.arange(-.04, 1.1, .125): smear(torso, x, .20 + random.uniform(-.05, .05), .05, .50, W, 15, 4, 1.02)
        for x, y, dx, dy in ((.27, .20, .15, .22), (.73, .24, -.13, .26), (.36, .84, .22, -.10), (.08, .3, .1, .3), (.92, .3, -.1, .3)): smear(torso, x, y, dx, dy, B, 4.5, 4, 2.4); smear(torso, x + .02, y + .03, dx, dy, S, 4, 4, 2.4)
        x, y = .5 + .17, .60; torso.oval(x, y, .034, .085, B); [torso.line([(x + .013 * k, y - .05), (x + .020 * k, y - .23 + .02 * abs(k))], B, 10) for k in (-2, -.7, .7, 2)]; torso.line([(x - .028, y + .01), (x - .06, y - .08)], B, 10)      # one hand print
        for x in np.arange(0, 1.2, .24): smear(arm, x, .10 + random.uniform(-.04, .04), .07, .66, W, 14, 4, 1.05)
        for x, y in ((.2, .2), (.55, .35), (.85, .15), (.4, .6)): smear(arm, x, y, .14, .22, B, 4.5, 3, 2.3)
        low = Art('bottom', '#38a457', '#207a3c'); random.seed(3); [low.poly([(q, .62), (q + .02, .2), (q + .04, .62)], '#ffffff') for q in np.arange(0, 1, .125)]; [low.oval(q + .02, .7, .02, .04, '#ffffff') for q in np.arange(0, 1, .125)]; low.rect(0, .88, 1, .94, '#ffffff')
    if n == 'luna':
        torso = Art('torso', '#1f3564', '#18294d'); [torso.poly([(.5 + s * .13, 1.0), (.5 + s * .3, 1.0), (.5 + s * .26, .3), (.5 + s * .2, .3)], '#8fd3f4') for s in (-1, 1)]; torso.line([(.5, .1), (.5, .62)], '#ffffff', 4); arm.rect(0, 0, 1, .47, '#1f3564'); arm.rect(0, .43, 1, .48, '#8fd3f4'); low = Art('bottom', '#1f3564', '#18294d'); [low.poly([(x - .05, 0), (x + .05, 0), (x + .06, 1), (x - .06, 1)], '#8fd3f4') for x in (.25, .75)]
    if n == 'bo':
        torso = Art('torso', '#ffffff', '#eef3fa'); torso.rect(0, 0, 1, .13, '#2f9bf0'); torso.rect(0, .56, 1, .72, '#2f9bf0'); torso.rect(0, .77, 1, .82, '#143a74'); arm.rect(0, 0, 1, .52, '#2f9bf0'); arm.rect(0, .46, 1, .53, '#ffffff')
        low = Art('bottom', '#2f9bf0', '#1f6fd0'); random.seed(6)
        for i in range(7):      # little cacti
            x, y = i / 7 + .06, (.42, .70)[i % 2]; low.line([(x, y), (x, y - .26)], '#ffffff', 9); low.line([(x, y - .08), (x - .028, y - .1), (x - .028, y - .18)], '#ffffff', 6); low.line([(x, y - .12), (x + .028, y - .14), (x + .028, y - .22)], '#ffffff', 6)
        low.rect(0, .9, 1, 1, '#143a74')
    if n == 'june':
        torso = suit(n, COAL); low = Art('bottom', '#2b2d38', '#1a1b22')
        for a, y0 in ((torso, .5), (low, 0)):
            for i in range(9):
                for j in range(4): y = y0 + j * .24 + .1; a.oval((i + .5 * (j % 2)) / 9 + .03, y, .021, .042, '#ffffff') if y < 1 else None
    return torso, arm, low


def headgear(n):      # x runs around, y from the middle of the crown (0) to the brim (1)
    if n == 'bo': return hat(n)
    if n == 'luna':      # knitted, with snowflakes and a folded edge
        a = Art('hat', '#18294d', '#1f3564'); a.rect(0, .78, 1, 1, '#ffffff'); [a.line([(x, .79), (x, .99)], '#c9dcec', 3) for x in np.arange(0, 1, .02)]; a.rect(0, .30, 1, .36, '#ff7a93'); [flake(a, i / 8 + .06, .56, .034, '#ffffff', 4, 2) for i in range(8)]; [a.poly([(i / 16, .72), (i / 16 + 1 / 32, .66), ((i + 1) / 16, .72), ((i + 1) / 16, .76), (i / 16 + 1 / 32, .70), (i / 16, .76)], '#ff7a93') for i in range(16)]; return a
    a = Art('hat', '#fff0b8', '#f6d67c'); random.seed(2)      # straw
    for i in range(16): a.line([(0, i / 16 + .03), (1, i / 16 + .03)], '#d9ab4c', 2.5)
    for i in range(90): x, y = random.random(), random.random(); a.line([(x, y), (x + .012, y + .05)], random.choice(['#fff8d8', '#e2b85c']), 3)
    a.rect(0, .44, 1, .54, TURQ); return a
def lens(n):
    top, low = {'luna': ('#ff7a93', '#ffd9e0'), 'finn': ('#3fae4e', '#e4ff8a'), 'june': ('#f59a00', '#ffe45c'), 'coco': ('#ff4d5e', '#ffd21f')}.get(n, ('#0b2c4d', '#49d8e6')); a = Art('lens', top, low); a.poly([(.40, 0), (.47, 0), (.42, 1), (.35, 1)], '#ffffff'); a.poly([(.50, 0), (.525, 0), (.475, 1), (.45, 1)], '#ffffff'); return a
def cloth(n):
    if n == 'coco':
        a = Art('cloth', '#ff5d4d', '#ee4537'); [a.oval((i + .5 * (j % 2)) / 5 + .1, j / 6 + .08, .035, .035, '#ffffff') for i in range(5) for j in range(6)]; return a
    if n == 'luna':
        a = Art('cloth', '#ff7a93'); [a.rect(0, j / 6, 1, j / 6 + 1 / 12, '#ffffff') for j in range(6)]; return a
    if n == 'bo':
        a = Art('cloth', '#2f9bf0'); [a.rect(i / 8, 0, i / 8 + 1 / 16, 1, '#ffffff') for i in range(8)]; a.rect(0, .86, 1, 1, '#143a74'); return a
    if n == 'june':      # parasol panels
        a = Art('cloth', LEMON); [a.rect(i / 8, 0, i / 8 + 1 / 16, 1, '#ffffff') for i in range(8)]; a.rect(0, 0, 1, .06, COAL); return a
    return Art('cloth', NAVY)


def board(n):
    if n == 'kip':      # an anchor, in case the sea of dunes gets rough
        a = Art('deck', '#1fb5c9', '#0c7f96'); dunes(a, [(.03, .05, '#ffffff', 0), (.13, .02, '#ffffff', .6), (.80, .025, '#ffffff', 0), (.86, .05, NAVY, .5), (.94, .08, '#ffffff', 1)]); a.oval(.5, .505, .40, .125, '#ffffff'); a.oval(.5, .505, .36, .112, NAVY); W = '#ffffff'
        a.line([(.5, .435), (.5, .575)], W, 13); a.line([(.38, .468), (.62, .468)], W, 12); a.line(bez([(.27, .53), (.32, .60), (.5, .60), (.68, .60), (.73, .53)]), W, 13); a.oval(.5, .425, .06, .019, W); a.oval(.5, .425, .028, .009, NAVY); [a.poly([(.5 + g * .27, .515), (.5 + g * .15, .54), (.5 + g * .255, .556)], W) for g in (-1, 1)]
    if n == 'coco':
        a = Art('deck', '#ffffff'); dunes(a, [(.0, .13, TURQ, 0), (.155, .03, LEMON, 0), (.64, .03, LEMON, 0), (.80, .03, LEMON, 0), (.86, .16, TURQ, 0)]); bloom(a, .5, .50, .38, '#ff5d4d', LEMON, .5)
    if n == 'finn':
        a = Art('deck', '#2f8f4a', '#1c6a34'); [a.poly([(0, y + .1), (.5, y), (1, y + .1), (1, y + .17), (.5, y + .07), (0, y + .17)], '#ffffff') for y in (.12, .82)]; G = '#c8f07a'      # a cactus with his haircut
        a.line([(.5, .64), (.5, .45)], G, 74); a.line([(.5, .59), (.26, .575), (.26, .51)], G, 34); a.line([(.5, .56), (.74, .545), (.74, .475)], G, 34); [a.line([(x, .46), (x, .635)], '#8ec94a', 4) for x in (.42, .5, .58)]; a.oval(.5, .432, .13, .026, '#e8641c'); a.oval(.5, .405, .07, .022, '#e8641c')
    if n == 'luna':
        a = Art('deck', '#d9f2ff', '#7cc8f0'); [flake(a, x, y, r, '#ffffff' if i % 2 else '#1f3564', 10 if r > .2 else 6) for i, (x, y, r) in enumerate(((.5, .50, .34), (.24, .20, .15), (.74, .14, .16), (.78, .30, .1), (.26, .80, .16), (.72, .84, .2), (.5, .93, .1), (.5, .06, .1)))]; a.rect(0, .0, 1, .03, '#18294d'); a.rect(0, .97, 1, 1, '#18294d')
    if n == 'bo':
        a = Art('deck', '#49b4ff', '#1f6fd0'); a.rect(0, 0, 1, .10, '#ffffff'); a.rect(0, .90, 1, 1, '#ffffff'); [a.poly([(0, y), (1, y - .10), (1, y - .10 + h), (0, y + h)], c) for y, h, c in ((.26, .05, '#ffffff'), (.33, .02, '#143a74'), (.80, .05, '#ffffff'), (.87, .02, '#143a74'))]
        a.oval(.5, .505, .22, .068, LEMON); [a.poly([(.5 + .25 * sin(t - .13), .505 + .078 * cos(t - .13)), (.5 + .36 * sin(t), .505 + .112 * cos(t)), (.5 + .25 * sin(t + .13), .505 + .078 * cos(t + .13))], LEMON) for t in np.arange(12) * tau / 12]
    if n == 'june':      # the cover of her ironing board, with the mark of the day she forgot the iron
        a = Art('deck', '#ffffff'); [a.rect(i / 6, j / 17, (i + 1) / 6, (j + 1) / 17, COAL) for i in range(6) for j in range(17) if (i + j) % 2]; I = [(.5, .40), (.62, .45), (.68, .53), (.68, .60), (.32, .60), (.32, .53), (.38, .45)]; a.poly([(.5 + (x - .5) * 1.22, .515 + (y - .515) * 1.2) for x, y in I], LEMON); a.poly(I, '#6b3a1c'); [a.oval(x, y, .022, .007, LEMON) for x, y in ((.5, .45), (.42, .50), (.58, .50), (.40, .565), (.5, .565), (.60, .565))]; return a
    straps(a); return a


def art(n):
    A = {} if n == 'kip' else C.art(n)
    if n != 'kip': t, a, l = clothes(n); A['torso'], A['arm'], A['bottom'] = t.done(1.6), a.done(.9), l.done(1.6)
    A['hat'], A['lens'], A['cloth'], A['deck'] = headgear(n).done(1.4), lens(n).done(.3), cloth(n).done(1.4), board(n).done(1.1)
    if n == 'kip': [A.__setitem__(k, Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or C.P[n][k]).done(.8)) for k in SWATCH]
    return A


if __name__ == '__main__':
    kip, orm = Image.open(os.path.join(layout.CROWD, 'maps', 'surfer-base.png')).convert('RGB'), Image.open(C.KIP + '/surfer-orm.png').convert('RGB'); M = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); M.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in LOOKS:
        X, Y = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * (.62 if n == 'coco' and k in ('hair', 'root') else ROUGH.get(k, .55))), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))
    M.save(OUT + '/surfer-desert-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-desert-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
