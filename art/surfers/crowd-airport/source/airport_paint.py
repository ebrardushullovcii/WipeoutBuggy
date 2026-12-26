"""Draws the airport picture: the same people as on the coast, in what they bought, found or stole between the entrance and the gate. Colours stand out on grey tarmac, green lawns and a pink sky.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python airport_paint.py"""
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
from PIL import ImageFont
OUT = os.path.join(layout.HERE, 'maps'); FONT = os.path.join(layout.HERE, '../../../screens/fonts/BowlbyOne-Regular.ttf')
WHITE, IVORY, NAVY, SIGNAL, YELLOW, PINK, BLUE, CRIMSON = '#ffffff', '#fff6e2', '#16264a', '#f2541b', '#ffd21f', '#ff6f92', '#2f86ea', '#c81e4a'
def over(k, **q): C.P[k].update(q)
TEAL, PLUM, LIME, SKY = '#16b5b0', '#6a3fc4', '#9bd62f', '#5cc8ff'
C.P['kip'] = dict(sole=NAVY, strap='#ff8a3c', rail='#8c1c3a', fin='#23242c', trim=WHITE, trim2='#1f8fff', band=NAVY, flower='#e5262f', blush=WHITE, brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole=TEAL, strap=PLUM, rail=YELLOW, fin='#20242e', trim=TEAL, trim2='#aef0ff', band=YELLOW, flower='#ff3d5a')
over('finn', sole='#5a3b26', strap=PLUM, rail=IVORY, fin='#1c3f9e', trim='#ff7a1f', trim2=IVORY, band='#ffe46b', flower='#e5262f')
over('luna', sole='#18294d', strap=PINK, rail='#c3ccd8', fin='#3a4152', trim=PINK, trim2=YELLOW, band='#18294d', flower='#e5262f')
over('bo', sole='#23242c', strap=WHITE, rail='#c9d3df', fin='#141a33', trim=NAVY, trim2='#aeb9c8', band='#2f9bf0', flower='#e5262f')
over('june', sole=PLUM, strap=WHITE, rail='#39415a', fin='#23242c', trim=TEAL, trim2=WHITE, band=PLUM, flower=PLUM)


# ---------------------------------------------------------------- things to draw with. Boards are measured in metres from their middle
def place(x, z): return .5 + x / .57, 1 - (z + .905) / 1.84
def dot(a, x, z, r, c, rz=None): u, v = place(x, z); a.oval(u, v, r / .57, (rz or r) / 1.84, c)
def bar(a, x0, z0, x1, z1, c): (u, v), (w, t) = place(x0, z1), place(x1, z0); a.rect(u, v, w, t, c)
def shape(a, pts, c): a.poly([place(*q) for q in pts], c)
def stroke(a, pts, w, c):      # the same width in metres in every direction
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]): l = hypot(x1 - x0, z1 - z0) or 1; i, j = -(z1 - z0) / l * w / 2, (x1 - x0) / l * w / 2; shape(a, [(x0 + i, z0 + j), (x1 + i, z1 + j), (x1 - i, z1 - j), (x0 - i, z0 - j)], c)
    for x, z in pts: dot(a, x, z, w / 2, c)
def words(a, t, x, z, w, h, c):      # w wide and h high in metres, whatever the picture's proportions are
    f = ImageFont.truetype(FONT, 300); b = f.getbbox(t); m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), t, 255, f); (u, v), (p, q) = place(x - w / 2, z + h / 2), place(x + w / 2, z - h / 2)
    W, H = a.im.size; m = m.resize((round((p - u) * W), round((q - v) * H)), Image.Resampling.LANCZOS); a.im.paste(Image.new('RGB', m.size, c), (round(u * W), round(v * H)), m); a.d = ImageDraw.Draw(a.im)
def man(a, x, z, k, joints, c, w=.034): [stroke(a, [(x + k * p, z + k * q) for p, q in j], w * k / .3, c) for j in joints]
def label(a, t, x0, y0, x1, y1, c):      # words on anything, in 0-1 of its own picture
    f = ImageFont.truetype(FONT, 300); b = f.getbbox(t); m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), t, 255, f); W, H = a.im.size
    m = m.resize((max(1, round((x1 - x0) * W)), max(1, round((y1 - y0) * H))), Image.Resampling.LANCZOS); a.im.paste(Image.new('RGB', m.size, c), (round(x0 * W), round(y0 * H)), m); a.d = ImageDraw.Draw(a.im)
def film(key, seed=2):      # shiny plastic: cold blue with long white creases
    a = Art(key, '#cfeaf6', '#b9dcee'); random.seed(seed)
    for _ in range(46): x, y = random.uniform(-.2, 1.1), random.random(); l = random.uniform(.12, .5); a.line([(x, y), (x + l, y + random.uniform(-.10, .10))], random.choice([WHITE, WHITE, '#8fbfd8', '#e9f7fc']), random.choice([1, 2, 3, 5]))
    return a


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':      # a swimsuit with little planes
        torso = suit(n, TEAL); low = Art('bottom', TEAL, '#0f8f92'); m = ImageChops.difference(torso.im, suit(n, '#000000').im).convert('L').point(lambda q: 255 if q > 40 else 0); t = Art('torso', TEAL)
        for a, k in ((t, 4), (low, 3)):
            for i in range(7):
                for j in range(k): x, y = (i + .5 * (j % 2) + .3) / 7, (j + .5) / k; a.poly([(x - .034, y + .02), (x + .040, y - .012), (x + .034, y + .03), (x - .03, y + .05)], WHITE); a.poly([(x - .012, y + .02), (x - .028, y - .10), (x + .014, y + .01)], WHITE); a.poly([(x - .006, y + .035), (x - .022, y + .13), (x + .018, y + .02)], '#c9f3f0')
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im); low.rect(0, .9, 1, 1, YELLOW)
    if n == 'finn':
        torso = Art('torso', '#ff7a1f'); arm.rect(0, 0, 1, .62, PLUM); low = Art('bottom', '#38a457', '#207a3c'); random.seed(3); [low.poly([(x, .62), (x + .02, .2), (x + .04, .62)], IVORY) for x in np.arange(0, 1, .125)]; low.rect(0, .88, 1, .94, IVORY)
    if n == 'luna':
        torso = Art('torso', '#1f3564', '#18294d'); torso.rect(0, 0, 1, .1, PINK); arm.rect(0, 0, 1, .47, '#1f3564'); arm.rect(0, .43, 1, .48, PINK); low = Art('bottom', '#1f3564', '#18294d'); [low.poly([(x - .05, 0), (x + .05, 0), (x + .06, 1), (x - .06, 1)], PINK) for x in (.25, .75)]
    if n == 'bo':      # shirt, tie, and a name tag he wrote himself
        torso = Art('torso', WHITE, '#eef3fa'); torso.line([(.5, .08), (.5, 1)], '#c9d6e6', 3); torso.poly([(.40, 0), (.5, .19), (.455, .25), (.375, .05)], '#dfe8f3'); torso.poly([(.60, 0), (.5, .19), (.545, .25), (.625, .05)], '#dfe8f3')
        torso.poly([(.475, .12), (.525, .12), (.515, .24), (.485, .24)], NAVY); torso.poly([(.487, .24), (.513, .24), (.542, .78), (.5, .90), (.458, .78)], NAVY); [torso.poly([(.466 + .006 * i, y), (.534 - .006 * i, y - .06), (.534 - .006 * i, y - .02), (.466 + .006 * i, y + .04)], YELLOW) for i, y in enumerate((.72, .56, .40))]
        torso.rect(.548, .34, .668, .60, YELLOW); torso.rect(.590, .30, .625, .37, '#cfd8e2'); label(torso, 'PILOT', .558, .40, .658, .54, NAVY); torso.rect(0, .93, 1, 1, '#23242c')
        arm.rect(0, 0, 1, .50, WHITE); [arm.rect(0, y, 1, y + .035, YELLOW) for y in (.10, .17, .24)]; arm.rect(0, .05, 1, .085, NAVY); arm.rect(0, .275, 1, .31, NAVY); arm.rect(0, .45, 1, .50, '#dfe8f3'); low = Art('bottom', NAVY, '#101b3a'); [low.rect(x - .012, 0, x + .012, 1, YELLOW) for x in (.25, .75)]
    if n == 'june':      # pyjamas. The flight is at six
        torso = suit(n, SKY); low = Art('bottom', SKY, '#46b0ea'); m = ImageChops.difference(torso.im, suit(n, '#ff0000').im).convert('L').point(lambda q: 255 if q > 40 else 0); t = Art('torso', SKY)
        for a in (t, low):
            for x in np.arange(0, 1, .0625): a.rect(x, 0, x + .020, 1, WHITE)
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im); low.rect(0, .9, 1, 1, PLUM)
        for x, y in ((.40, .62), (.60, .80), (.12, .7), (.86, .6)): torso.oval(x, y, .030, .06, YELLOW); torso.oval(x + .014, y - .016, .026, .052, SKY)      # moons
    return torso, arm, low


def headgear(n):      # x runs around, y from the middle of the crown (0) to the brim (1)
    if n == 'coco':      # a grey tray that has seen a lot
        a = Art('hat', '#8d99ab', '#a9b4c4'); a.rect(0, .84, 1, 1, '#7c8899'); random.seed(2); [a.line([(x := random.random(), y := random.uniform(.2, .8)), (x + random.uniform(-.05, .05), y + random.uniform(-.1, .1))], '#c3ccd8', 1.5) for _ in range(30)]
        a.rect(.437, .34, .563, .74, YELLOW); label(a, 'NO DUCKS', .446, .42, .554, .64, '#23242c'); return a
    if n == 'finn':      # the bobble hat below the straw hat below the bowler
        a = Art('hat', LIME); a.rect(0, .74, 1, 1, '#e5262f'); [a.rect(x, .74, x + .014, 1, '#b71724') for x in np.arange(0, 1, .035)]
        for i in range(12): x = i / 12; a.poly([(x, .66), (x + .042, .48), (x + .083, .66)], WHITE); a.oval(x + .042, .36, .012, .035, '#e5262f')
        return a
    if n == 'bo':      # white top, dark band
        a = Art('hat', WHITE, '#f6f3ea'); a.rect(0, .30, 1, .335, NAVY); a.rect(0, .60, 1, 1, NAVY); return a
    return Art('hat', NAVY)
def cloth(n):
    if n == 'kip':      # the neck pillow: stars and an airline nobody knows
        a = Art('cloth', '#7a45d6', '#6335b8'); random.seed(8)
        for i in range(5):
            for j in range(9): x, y = (i + .5 * (j % 2) + .25) / 5, (j + .5) / 9; r = .040; a.poly([(x + r * (1 if k % 2 == 0 else .42) * sin(k * pi / 5), y - r * (1 if k % 2 == 0 else .42) * cos(k * pi / 5)) for k in range(10)], YELLOW if (i + j) % 3 else WHITE)
        a.rect(.985, 0, 1, 1, '#c9a8ff'); a.rect(0, 0, .015, 1, '#c9a8ff'); return a
    if n == 'finn':      # one of the eleven is a Hawaiian one
        a = Art('cloth', TEAL, '#0f9a96'); [bloom(a, (i + .5 * (j % 2)) / 5 + .06, (j + .5) / 3, .085, '#ff7a93', YELLOW, 1.0, i) for i in range(5) for j in range(3)]; return a
    if n == 'luna':      # x runs around, 0.5 is the front
        a = film('cloth'); a.rect(.35, .30, .65, .62, '#e5262f'); a.rect(.362, .32, .638, .60, WHITE); a.rect(.362, .32, .638, .47, '#e5262f'); label(a, 'FRAGILE', .372, .345, .628, .445, WHITE); label(a, 'THIS SIDE UP', .372, .505, .628, .565, '#e5262f'); return a
    if n == 'june': return Art('cloth', '#3b4256', '#2c3244')
    return Art('cloth', NAVY)
def lens(n):
    if n == 'coco':      # a quarter past the time she should have been here
        a = Art('lens', IVORY)
        for i in range(12): t = i * tau / 12; a.oval(.5 + .36 * sin(t), .5 - .36 * cos(t), .03, .03, '#23242c')
        return a
    if n == 'june':      # somebody has drawn sleeping eyes on it. x 0.5 is the front
        a = Art('lens', PLUM, '#5a33ab'); q = bez([(.385, .53), (.44, .70), (.56, .70), (.615, .53)]); a.line(q, IVORY, 6)
        for i in (4, 12, 20, 27, 35): x, y = q[i]; a.line([(x, y), (x + (x - .5) * .42, y + .11)], IVORY, 5)
        return a
    return Art('lens', '#0b2c4d', '#49d8e6')


def sticker(a, x, z, w, h, c, t, k): bar(a, x - w / 2 - .010, z - h / 2 - .010, x + w / 2 + .010, z + h / 2 + .010, WHITE); bar(a, x - w / 2, z - h / 2, x + w / 2, z + h / 2, c); words(a, t, x, z, w * .84, h * .56, k)
def board(n):
    if n == 'kip':      # it has been everywhere, he hasn't
        a = Art('deck', '#ff9a4a', '#f27a24'); [bar(a, x - .016, -.905, x + .016, .935, '#ff8a3c') for x in (-.165, -.055, .055, .165)]
        dot(a, .06, .58, .125, WHITE); dot(a, .06, .58, .112, '#33a9e8'); dot(a, .06, .515, .070, '#ffe08a'); bar(a, -.06, .44, .18, .50, '#1f7fc0'); stroke(a, [(.05, .53), (.065, .60), (.095, .655)], .014, '#7a4a2b'); [stroke(a, [(.095, .655), (.095 + x, .655 + z)], .020, '#2f9c4a') for x, z in ((-.06, .0), (-.045, .035), (.05, .005), (.03, .035))]      # an island
        sticker(a, -.07, .16, .27, .115, '#e5262f', 'ALOHA', WHITE); sticker(a, .085, -.055, .24, .105, NAVY, 'LOST', YELLOW); dot(a, -.10, -.22, .092, WHITE); dot(a, -.10, -.22, .080, '#2f9c4a'); words(a, '9', -.10, -.22, .06, .10, WHITE); sticker(a, .075, -.60, .27, .13, YELLOW, 'HEAVY', '#23242c'); return a
    if n == 'coco':      # what the machine saw. Everything in it is hers
        a = Art('deck', '#0d2140', '#122c55'); [bar(a, -.285, z, .285, z + .004, '#1c3f70') for z in np.arange(-.9, .93, .09)]; G, O, B = '#4fe0a0', '#ffa63c', '#58c8ff'
        shape(a, [(.17 * cos(t) - .02, .60 + .105 * sin(t)) for t in np.linspace(0, tau, 40)], '#1d6f96'); shape(a, [(.13, .60), (.215, .69), (.215, .51)], '#1d6f96'); stroke(a, [(-.12, .60), (.19, .60)], .014, WHITE); [stroke(a, [(x, .60 - l), (x + .012, .60), (x, .60 + l)], .010, WHITE) for x, l in ((-.06, .070), (-.015, .080), (.03, .072), (.075, .055), (.115, .035))]; dot(a, -.125, .615, .034, WHITE); dot(a, -.135, .62, .013, '#0d2140')      # a fish that is only bones
        shape(a, [(-.11, .32), (.11, .32), (.095, .12), (-.095, .12)], O); stroke(a, [(-.055, .32), (-.055, .385), (.055, .385), (.055, .32)], .018, O); dot(a, 0, .225, .042, '#0d2140')
        [stroke(a, [(-.17, -.04 - .055 * i), (.17, -.02 - .055 * i)], .030, c) for i, c in enumerate((G, B))]; dot(a, -.17, -.07, .034, G)
        shape(a, [(.085 * sin(t) * (1 if cos(t) < 0 else .78), -.36 + .15 * cos(t)) for t in np.linspace(0, tau, 40)], B); stroke(a, [(0, -.24), (0, -.10)], .030, B); dot(a, 0, -.34, .034, '#0d2140'); [stroke(a, [(x, -.42), (x, -.14)], .004, WHITE) for x in (-.010, .010)]      # a ukulele
        dot(a, .02, -.70, .080, O); dot(a, -.075, -.625, .055, O); shape(a, [(-.12, -.63), (-.185, -.645), (-.12, -.665)], G); dot(a, -.085, -.615, .011, '#0d2140'); words(a, '?', .155, -.70, .05, .11, WHITE); return a      # the duck
    if n == 'finn':      # freshly ironed, almost
        a = Art('deck', '#fff6e2', '#ffeccb'); [bar(a, x, -.905, x + .035, .935, '#3f86e0') for x in np.arange(-.2675, .28, .1)]; [bar(a, -.285, z, .285, z + .018, '#ff7a93') for z in np.arange(-.86, .93, .16)]
        I_ = [(.105 * sin(t) * (1 - .55 * max(0, cos(t))), -.05 + .20 * cos(t)) for t in np.linspace(0, tau, 50)]; shape(a, [(x * 1.12, -.05 + (z + .05) * 1.08) for x, z in I_], '#c98a4a'); shape(a, I_, '#5a2f18'); [dot(a, x, z, .010, '#c98a4a') for x, z in ((-.05, -.13), (.05, -.13), (-.045, -.04), (.045, -.04), (0, .06))]; bar(a, -.285, -.905, .285, -.85, '#e5262f'); return a
    if n == 'luna':      # grating, and the rule she is breaking
        a = Art('deck', '#7e8a9b', '#6d7888'); [stroke(a, [(x, -.92), (x + 1.2, .28)], .010, '#a9b4c4') for x in np.arange(-1.6, .4, .075)]; [stroke(a, [(x, -.92), (x - 1.2, .28)], .010, '#a9b4c4') for x in np.arange(-.3, 1.6, .075)]; [bar(a, -.285, z, .285, z + .05, YELLOW) for z in (-.905, .545)]; [bar(a, x, -.905, x + .052, .60, '#c3ccd8') for x in (-.285, .233)]
        bar(a, -.285, .60, .285, .935, '#c3ccd8'); bar(a, -.165, -.19, .165, .19, WHITE); bar(a, -.150, -.175, .150, .175, SIGNAL); words(a, 'NO', 0, .085, .17, .12, WHITE); words(a, 'RIDING', 0, -.075, .255, .105, WHITE); return a
    if n == 'bo':      # he only borrowed it
        a = Art('deck', '#fbfcfe', '#e3e9f0'); [bar(a, -.285, z, .285, z + .005, '#b4c0ce') for z in (-.70, -.45, -.18, .10, .36, .60)]; bar(a, .165, -.905, .285, .935, '#c9d3df'); bar(a, -.125, -.905, -.119, .74, '#8d99ab'); [bar(a, -.285, z, -.122, z + .010, '#8d99ab') for z in (-.42, .06, .50)]
        random.seed(6); [dot(a, x, z, .0045, '#9aa7b8') for z in (-.685, -.435, -.165, .115, .375, .615) for x in np.arange(-.1, .16, .03)]; bar(a, -.285, .74, .285, .935, '#e5262f'); bar(a, -.285, .715, .285, .74, NAVY); words(a, 'NO', .02, .245, .15, .125, '#e5262f'); words(a, 'STEP', .02, .02, .235, .125, '#e5262f'); words(a, '9', .02, -.32, .11, .20, NAVY); stroke(a, [(.02 - .10, -.56), (.02 + .10, -.50)], .030, YELLOW); return a
    if n == 'june':      # 12 A, B and C
        a = Art('deck', '#39415a', '#2c3244')
        for i, t in enumerate('ABC'):
            z = .60 * i; [bar(a, -.285, p_ + z, .285, q_ + z, TEAL) for p_, q_ in ((-.880, -.705), (-.690, -.330))]
            for j in range(5):
                for k in range(3): dot(a, -.16 + .08 * j, -.660 + .085 * k + z, .013, '#0f8f92' if (j + k) % 2 else YELLOW)
            bar(a, -.150, -.425 + z, .150, -.338 + z, WHITE); words(a, '12' + t, 0, -.381 + z, .12, .055, NAVY)
        return a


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
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .62 if n == 'coco' and k in ('hair', 'root') else .22 if k == 'cloth' and n == 'luna' else .35 if k == 'hat' and n == 'coco' else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * r), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))      # plastic shines
    M.save(OUT + '/surfer-airport-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-airport-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
