"""Draws the ski picture: the same people as on the coast, wearing and riding what the hotel had. Strong colours, because everything around them is white.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python ski_paint.py"""
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
from PIL import ImageFont
OUT = os.path.join(layout.HERE, 'maps'); FONT = os.path.join(layout.HERE, '../../../screens/fonts/BowlbyOne-Regular.ttf')
WHITE, CREAM, NAVY, RED, YELLOW, PINK, TEAL, ICE, ICE2, WOOD, DARKWOOD = '#ffffff', '#fff3dc', '#16264a', '#e23a3a', '#ffc22e', '#ff4f8b', '#1fa7a0', '#a9dcf5', '#5fb0ea', '#c07a3e', '#7a4424'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap=NAVY, rail='#ffae1a', fin='#f09a12', trim=RED, trim2=WHITE, band=NAVY, flower='#f7a81c', blush=WHITE, brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole=WOOD, strap=RED, rail=WOOD, fin=DARKWOOD, trim=RED, trim2=CREAM, band=TEAL, flower=YELLOW)
over('finn', sole='#6b4426', strap=RED, rail='#6b4426', fin=NAVY, trim=RED, trim2=CREAM, band=RED)
over('luna', rail=WOOD, fin='#1f5a3a', strap=DARKWOOD, trim=RED, trim2=TEAL, band='#e6b066', flower='#ffcf3a')
over('bo', rail=ICE2, fin=ICE2, trim=ICE, trim2=ICE, flower=ICE2)
over('june', sole=DARKWOOD, strap='#3d8f4a', rail='#5e3319', fin=WOOD, trim=RED, trim2=WHITE, band=RED, flower=YELLOW)
_t = open(os.path.join(layout.HERE, '../../crowd-dam/source/dam_paint.py'), encoding='utf8').read(); exec(compile(_t[_t.index('def place('):_t.index('def man(')], 'dam paint', 'exec'))


def knitted(a, base, dark, flakes):
    """A mountain pullover: rows of stars and teeth."""
    for y, h, c in ((.10, .05, dark), (.52, .04, dark), (.88, .06, dark)): a.rect(0, y, 1, y + h, c)
    for i in range(24): x = i / 24; a.poly([(x, .24), (x + 1 / 48, .15), (x + 1 / 24, .24)], dark); a.poly([(x, .50), (x + 1 / 48, .56 - .16), (x + 1 / 24, .50)], dark) if i % 2 else None
    for i in range(flakes):
        x = (i + .5) / flakes
        for t in range(3): u, v = .030 * cos(t * pi / 3), .100 * sin(t * pi / 3); a.line([(x - u, .70 - v), (x + u, .70 + v)], WHITE, 6)
def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':     # one more towel, and it's hers now
        torso = suit(n, WHITE); low = Art('bottom', WHITE, '#e9eef5')
        m = ImageChops.difference(torso.im, suit(n, '#000000').im).convert('L').point(lambda q: 255 if q > 40 else 0); t = Art('torso', WHITE)
        for a in (t, low): [a.rect(0, y, 1, y + h, c) for y, h, c in ((.14, .08, TEAL), (.26, .03, TEAL), (.62, .08, TEAL), (.74, .03, TEAL))]
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im)
    if n == 'finn':     # a bathrobe would have been warmer
        torso = Art('torso', RED, '#c62c30')
        for a in (torso, arm):
            for x in np.arange(0, 1, .125): a.rect(x, 0, x + .05, 1 if a is torso else .5, '#a81f2a')
            for y in np.arange(.02, 1 if a is torso else .5, .2): a.rect(0, y, 1, y + .07, '#8f1a26'); a.rect(0, y + .12, 1, y + .135, YELLOW)
        torso.rect(.485, 0, .515, 1, CREAM); [torso.oval(.5, y, .012, .025, NAVY) for y in (.2, .45, .7)]; low = Art('bottom', '#27406f', '#1b2f57'); [low.oval((i + .5 * (j % 2)) / 10, .2 + .25 * j, .014, .03, YELLOW) for i in range(11) for j in range(3)]
    if n == 'luna':     # ready for the terrace
        torso = Art('torso', TEAL, '#17857f'); knitted(torso, TEAL, '#0d5f63', 9); arm.rect(0, 0, 1, .50, TEAL); arm.rect(0, .20, 1, .25, WHITE); arm.rect(0, .44, 1, .50, '#0d5f63'); low = Art('bottom', RED, '#c62c30'); [low.rect(0, y, 1, y + .05, CREAM) for y in (.2, .55, .85)]
    if n == 'bo':       # blue all over by now
        torso = Art('torso', '#2f86ea', '#8fd0f5'); arm.soft(.5, .2, 2, .5, ICE, .75); low = Art('bottom', YELLOW, '#f0a21c'); [low.oval((i + .5 * (j % 2)) / 8, .25 + .3 * j, .03, .06, PINK) for i in range(9) for j in range(3)]
    if n == 'june':
        torso = Art('torso', RED, '#c62c30'); knitted(torso, RED, '#8f1a2c', 9); arm.rect(0, 0, 1, .50, RED); arm.rect(0, .20, 1, .25, WHITE); arm.rect(0, .44, 1, .50, '#8f1a2c'); low = Art('bottom', NAVY, '#101c38'); [low.rect(x - .03, 0, x + .03, 1, RED) for x in (.25, .75)]
    return torso, arm, low


def headgear(n):        # x runs around, y from the top (0) to the lower edge (1), with x .5 in front
    if n == 'coco': a = Art('hat', PINK, '#ff7fab'); [a.rect(0, y, 1, y + .10, WHITE) for y in (.18, .66)]; return a
    if n == 'finn':     # ribbed rubber
        a = Art('hat', '#18b3c4', '#1398b0'); [a.rect(i / 26, .22, i / 26 + 1 / 60, .80, '#0d7389') for i in range(26)]; a.rect(0, 0, 1, .12, '#0d7389'); a.rect(0, .88, 1, 1, YELLOW); return a
    if n == 'luna':     # fired red, with white hearts
        a = Art('hat', RED, '#b81f2b'); a.rect(0, .84, 1, .90, CREAM); a.rect(0, .20, 1, .24, CREAM)
        for i in range(8):
            x = (i + .5) / 8; a.poly([(x + .036 * sin(t) ** 3, .53 - .17 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 26)], CREAM)
        return a
    if n == 'bo':       # ice: bright edges, cracks and bubbles. y is the depth of the block here
        a = Art('hat', '#8fcdf3', '#6fb8ec'); random.seed(8); a.rect(0, 0, 1, .12, '#d7f0fc'); a.rect(0, .86, 1, 1, '#d7f0fc'); [a.rect(x - .012, .1, x + .012, .9, '#c9e9fa') for x in (.125, .375, .625, .875)]
        for _ in range(9): x, y = random.random(), random.uniform(.2, .8); q = [(x, y)]; [q.append((q[-1][0] + random.uniform(-.04, .04), q[-1][1] + random.uniform(-.13, .13))) for _ in range(3)]; a.line(q, '#eefaff', 5)
        for _ in range(30): a.oval(random.random(), random.uniform(.15, .85), .006, .014, '#e3f6ff')
        return a
    if n == 'june':     # the clock's front: x across, y up the wall
        a = Art('hat', '#b56a35', '#8f4e26'); [a.rect(0, y, 1, y + .012, '#7a4424') for y in np.arange(.08, 1, .09)]; r = .15; a.oval(.5, .60, .19, .19, DARKWOOD); a.oval(.5, .60, .16, .16, CREAM)
        [a.oval(.5 + .125 * sin(i * tau / 12), .60 - .125 * cos(i * tau / 12), .012, .012, NAVY) for i in range(12)]; a.line([(.5, .60), (.43, .53)], NAVY, 9); a.line([(.5, .60), (.56, .50)], NAVY, 7); a.rect(.41, .16, .59, .36, '#3a1d10'); return a
    return Art('hat', NAVY)
def cloth(n):
    if n == 'coco': a = Art('cloth', WHITE, '#eef2f8'); [a.rect(0, y, 1, y + h, TEAL) for y, h in ((.16, .10), (.32, .04), (.68, .10), (.60, .03))]; return a
    return Art('cloth', NAVY)
def lens(n):            # a mountain and the sun in his goggles
    a = Art('lens', '#ff5fa0', '#ffb03a'); a.poly([(0, .78), (.24, .46), (.40, .64), (.62, .36), (1, .80), (1, 1), (0, 1)], '#7a3fa8'); a.poly([(.62, .36), (.70, .47), (.62, .52), (.54, .46)], WHITE); a.poly([(.24, .46), (.31, .55), (.24, .58), (.18, .54)], WHITE); a.poly([(.10, 0), (.24, 0), (.02, .34), (0, .30), (0, .16)], '#ffd0e2'); return a


def board(n):
    if n == 'kip':      # mild, but it has holes
        a = Art('deck', '#ffcb3d', '#ffbe28'); random.seed(3)
        for x, z, r in ((-.10, -.62, .062), (.13, -.40, .045), (.02, .34, .050), (-.06, .60, .030), (.10, -.72, .034), (-.15, .10, .030)): dot(a, x, z, r, '#d98a12'); dot(a, x + r * .16, z - r * .16, r * .76, '#eda01e')
        for x, z, r in ((.10, .10, .014), (-.02, -.25, .016), (.05, -.55, .012), (-.18, -.36, .014), (.08, .52, .010)): dot(a, x, z, r, '#eda01e')
        [bar(a, -.285, z, .285, z + .03, '#e8452f') for z in (-.905,)]; return a
    if n == 'coco':     # slats
        a = Art('deck', '#7a4424')
        for i in range(5): x = -.232 + .094 * i; bar(a, x, -.905, x + .084, .935, ('#d99550', '#cc8440')[i % 2]); [stroke(a, [(x + .02 + .012 * k, -.85 + .35 * k), (x + .024 + .012 * k, -.60 + .35 * k)], .005, '#a5622a') for k in range(4)]
        for z in (-.62, 0, .58): bar(a, -.285, z - .035, .285, z + .035, RED); [dot(a, x, z, .012, CREAM) for x in (-.165, .165)]
        return a
    if n == 'finn':     # says what it says
        a = Art('deck', '#c98a4b', '#b87a3c'); random.seed(5); [stroke(a, [(x, z), (x + random.uniform(-.01, .01), z + .02)], .004, random.choice(['#9a6230', '#dca468'])) for x, z in ((random.uniform(-.27, .27), random.uniform(-.88, .9)) for _ in range(900))]
        K = '#3b2413'; [bar(a, -.285, z, .285, z + .035, K) for z in (-.84, .82)]; [bar(a, x, -.84, x + .022, .855, K) for x in (-.232, .210)]; words(a, 'SKIS', 0, .56, .36, .17, K); words(a, 'OFF', 0, .33, .30, .17, K); words(a, 'PLEASE', 0, .13, .37, .10, K)
        for x, t in ((-.07, .12), (.08, -.12)): stroke(a, [(x, -.10), (x + t * .6, -.70)], .042, RED); stroke(a, [(x, -.10), (x - t * .10, -.045)], .034, RED); dot(a, x + t * .3, -.40, .030, NAVY)
        return a
    if n == 'luna':     # checked cloth and two places laid
        a = Art('deck', WHITE)
        for i in range(8):
            for j in range(24):
                if i % 2 and j % 2: bar(a, -.285 + .0713 * i, -.905 + .0767 * j, -.285 + .0713 * (i + 1), -.905 + .0767 * (j + 1), RED)
                elif i % 2 or j % 2: bar(a, -.285 + .0713 * i, -.905 + .0767 * j, -.285 + .0713 * (i + 1), -.905 + .0767 * (j + 1), '#f5a3a0')
        for z in (-.52, .40): dot(a, 0, z, .165, '#d8dee8'); dot(a, 0, z, .150, WHITE); dot(a, -.03, z + .02, .05, '#ffcf3a'); dot(a, .05, z - .03, .035, '#3d8f4a')
        return a
    if n == 'bo':       # the herring is in there as well
        a = Art('deck', '#9ad6f7', '#6bb9ee'); random.seed(6)
        for _ in range(12): x, z = random.uniform(-.24, .24), random.uniform(-.85, .85); q = [(x, z)]; [q.append((q[-1][0] + random.uniform(-.05, .05), q[-1][1] + random.uniform(-.09, .09))) for _ in range(3)]; stroke(a, q, .006, '#e9f8ff')
        [dot(a, random.uniform(-.24, .24), random.uniform(-.88, .88), random.uniform(.004, .013), '#dff4ff') for _ in range(60)]; return a
    if n == 'june':
        a = Art('deck', '#3f8f55', '#2f7a45'); random.seed(9); [bar(a, x - .004, -.905, x + .004, .935, '#1f5a33') for x in (-.143, -.048, .048, .143)]
        shape(a, [(.115 * .8 * sin(t) ** 3, .60 + .23 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 40)], '#2a1408')
        for z in (-.36, .16): [(dot(a, .055 * cos(k * tau / 5), z + .055 * sin(k * tau / 5), .034, WHITE)) for k in range(5)]; dot(a, 0, z, .026, YELLOW); stroke(a, [(-.17, z - .03), (-.08, z)], .02, '#8fd06a'); stroke(a, [(.17, z - .03), (.08, z)], .02, '#8fd06a')
        words(a, 'CUCKOO', 0, -.74, .37, .11, CREAM); return a


def art(n):
    A = {} if n == 'kip' else C.art(n)
    if n != 'kip': t, a, l = clothes(n); A['torso'], A['arm'], A['bottom'] = t.done(1.6), a.done(.9), l.done(1.6)
    A['hat'], A['lens'], A['cloth'], A['deck'] = headgear(n).done(1.0), lens(n).done(.3), cloth(n).done(1.4), board(n).done(1.1)
    if n == 'kip': [A.__setitem__(k, Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or C.P[n][k]).done(.8)) for k in SWATCH]
    return A


if __name__ == '__main__':
    kip, orm = Image.open(os.path.join(layout.CROWD, 'maps', 'surfer-base.png')).convert('RGB'), Image.open(C.KIP + '/surfer-orm.png').convert('RGB'); M = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); M.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in LOOKS:
        X, Y = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .62 if n == 'coco' and k in ('hair', 'root') else .25 if k == 'hat' and n in ('finn', 'luna', 'bo') else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * r), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))
    M.save(OUT + '/surfer-ski-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-ski-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
