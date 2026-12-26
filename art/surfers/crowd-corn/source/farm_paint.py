"""Draws the farm's picture: the same people as on the coast, wearing and riding what the farmer left outside. Colours stand out in gold corn under a violet evening sky.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python farm_paint.py"""
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
from PIL import ImageFont
OUT = os.path.join(layout.HERE, 'maps'); FONT = os.path.join(layout.HERE, '../../../screens/fonts/BowlbyOne-Regular.ttf')
WHITE, IVORY, NAVY, RED, YELLOW, PINK, BLUE, GREEN, DARK = '#ffffff', '#fff6e2', '#16264a', '#e5262f', '#ffd21f', '#ff6f92', '#2f86ea', '#3f9d3c', '#23202a'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap='#b9703a', rail=RED, fin=NAVY, trim=WHITE, trim2='#1f8fff', band='#ff5a6e', flower=RED, blush=WHITE, brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole='#7a2a1a', strap='#e9d3b0', rail='#1f8fe0', fin='#c98a2c', trim='#46aef4', trim2='#fffaf0', band='#ff9a1f', flower=RED)
over('finn', sole='#c9d2dc', rail='#8b97a6', fin=DARK, trim='#2f8f4a', trim2=IVORY, band='#2f8f4a', flower=RED)
over('luna', rail='#b3202a', fin=NAVY, trim='#4fae3f', trim2=WHITE, band='#2f7d33', flower='#ffb400')
over('bo', sole='#6b3417', rail='#4c2410', fin='#1d1b26', trim='#7a1f3a', trim2='#ffd95e', flower='#ff8a2c')
over('june', sole=DARK, strap='#b9703a', rail='#12a59a', fin=DARK, trim=PINK, trim2=WHITE, band=PINK, flower=PINK)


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
def blob(a, x, y, r, c, k=1, seed=0):      # a cow's spot
    q = random.Random(seed); t0 = q.uniform(0, tau); a.poly([(x + r * (1 + .28 * sin(2 * t + t0) + .14 * sin(3 * t + 2 * t0)) * cos(t), y + r * k * (1 + .28 * sin(2 * t + t0) + .14 * sin(3 * t + 2 * t0)) * sin(t)) for t in np.linspace(0, tau, 40)], c)
def cow(a, n, r, k, seed): q = random.Random(seed); [blob(a, (i + q.uniform(.2, .8)) / n + e, (j + q.uniform(.25, .75)) / m, r * q.uniform(.7, 1.25), DARK, k, i * 7 + j) for m in [3] for j in range(m) for i in range(n) for e in (-1, 0, 1)]
def kernels(a, nx, ny, y0=0, y1=1):
    for j in range(ny):
        for i in range(-1, nx + 1): x, y = (i + .5 + .5 * (j % 2)) / nx, y0 + (j + .5) / ny * (y1 - y0); h = (y1 - y0) / ny; a.oval(x, y, .53 / nx, h * .56, '#d98a00'); a.oval(x, y - h * .04, .45 / nx, h * .47, ('#ffc81f', '#ffd640', '#ffbe10')[(i * 5 + j * 3) % 3]); a.oval(x - .12 / nx, y - h * .20, .15 / nx, h * .11, '#fff0a0')
def gingham(a, nx, ny, c, m):
    for i in range(nx): a.rect((i + .0) / nx, 0, (i + .5) / nx, 1, m)
    for j in range(ny): a.rect(0, j / ny, 1, (j + .5) / ny, m)
    for i in range(nx):
        for j in range(ny): a.rect(i / nx, j / ny, (i + .5) / nx, (j + .5) / ny, c)
def masked(n, top, c, draw):      # draws only where the swimsuit is
    s = suit(n, c); m = ImageChops.difference(s.im, suit(n, '#00ff00').im).convert('L').point(lambda q: 255 if q > 24 else 0); t = Art('torso', c); draw(t); s.im.paste(t.im, (0, 0), m); s.d = ImageDraw.Draw(s.im); return s


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':      # the farmer's picnic blanket
        torso = masked(n, 0, WHITE, lambda t: gingham(t, 12, 6, '#1f8fe0', '#8cc8f6')); low = Art('bottom', WHITE); gingham(low, 12, 5, '#1f8fe0', '#8cc8f6')
    if n == 'finn':      # a shirt that explains it, and jeans that used to be longer
        torso = Art('torso', '#5b3fa8', '#452d86'); arm.rect(0, 0, 1, .42, '#5b3fa8'); arm.rect(0, .38, 1, .43, '#8a6be0'); torso.rect(0, 0, 1, .07, '#8a6be0')
        x, y = .5, .52; torso.oval(x, y - .04, .036, .13, '#a8f06a'); [torso.poly([(x + g * .006, y), (x + g * .026, y - .085), (x + g * .030, y - .01)], DARK) for g in (1, -1)]; torso.oval(x, y - .04 + .19, .020, .05, '#a8f06a'); torso.line([(x - .058, y - .20), (x + .058, y + .21)], RED, 9); torso.line([(x - .058, y + .21), (x + .058, y - .20)], RED, 9)
        low = Art('bottom', '#4d86c8', '#3a6caa'); random.seed(3); [low.line([(q, 0), (q, .9)], '#3a6caa', 2) for q in np.arange(0, 1, .05)]; [low.poly([(q, .88), (q + .02, .88), (q + .01 + random.uniform(-.01, .01), random.uniform(.94, 1))], WHITE) for q in np.arange(0, 1, .02)]; low.rect(.30, .30, .37, .56, '#7eb0e6'); low.rect(.63, .20, .69, .42, '#ff8a68')
    if n == 'luna':      # the rest of the cob
        torso = Art('torso', '#e09a00'); kernels(torso, 20, 7, .02); arm = Art('arm', '#4fae3f', '#3a9130'); [arm.line([(q, 0), (q, .9)], '#83d060', 3) for q in np.arange(.05, 1, .12)]; arm.soft(.5, 1.2, 2, .30, C.P[n]['skin'], .0); arm.im.paste(skin(n, 'arm').im.crop((0, arm.im.height // 2, arm.im.width, arm.im.height)), (0, arm.im.height // 2)); arm.d = ImageDraw.Draw(arm.im)
        low = Art('bottom', '#4fae3f', '#3a9130'); [low.line([(q, 0), (q, 1)], '#83d060', 4) for q in np.arange(.02, 1, .06)]
    if n == 'bo':      # the uniform: flannel with patches, and rope for a belt
        torso, low = Art('torso', '#d23a34'), Art('bottom', '#5a6f96', '#465879'); arm.rect(0, 0, 1, .52, '#d23a34')
        for a, e in ((torso, 1), (arm, .52)):
            for x in np.arange(0, 1, .11 if a is torso else .24): a.rect(x, 0, x + (.045 if a is torso else .09), e, '#8e1c24'); a.rect(x + (.072 if a is torso else .15), 0, x + (.078 if a is torso else .165), e, '#ffd95e')
            for y in np.arange(.04, e - .05, .22): a.rect(0, y, 1, y + .075, '#8e1c24'); a.rect(0, y + .13, 1, y + .15, '#ffd95e')
        def patch(a, x, y, w, h, c, k): a.rect(x - w, y - h, x + w, y + h, c); [a.line([(x + u * w * 1.25, y + v * h * .9), (x + u * w * .8, y + v * h * .9)], INK, k) for u in (1, -1) for v in (-1, -.35, .35, 1)]; [a.line([(x + v * w * .85, y + u * h * 1.22), (x + v * w * .85, y + u * h * .8)], INK, k) for u in (1, -1) for v in (-1, 0, 1)]
        patch(torso, .60, .60, .045, .12, '#ffb52e', 4); patch(low, .28, .45, .05, .17, '#3f9d3c', 4); patch(low, .72, .62, .045, .14, '#ffb52e', 4); torso.oval(.44, .72, .05, .10, '#d23a34'); patch(torso, .43, .74, .038, .09, '#2f86ea', 4)
        low.rect(0, .02, 1, .10, '#ffd95e'); arm.rect(0, .47, 1, .53, '#ffd95e')
    if n == 'june':      # matches the donor
        torso = masked(n, 0, WHITE, lambda t: cow(t, 7, .048, 2.1, 4)); low = Art('bottom', WHITE, '#f2f2f6'); cow(low, 7, .046, 2.1, 9)
    return torso, arm, low


def headgear(n):      # x runs around, y from the middle of the crown (0) to the brim (1)
    random.seed(2)
    if n in ('coco', 'bo'):      # straw. The scarecrow's hat has a band and a patch
        a = Art('hat', '#f0b13c' if n == 'coco' else '#ffcf55', '#d88f22' if n == 'coco' else '#f0b234')
        for _ in range(520): x, y = random.random(), random.random(); a.line([(x, y), (x + random.uniform(-.03, .03), y + random.uniform(-.05, .05))] if n == 'coco' else [(x, y), (x + .001, y + random.uniform(.03, .08))], random.choice(['#ffd873', '#b9741a', '#ffe9a0', '#cf8a20']), random.choice((2, 3)))
        if n == 'bo': a.rect(0, .735, 1, .885, '#7b3fb0'); a.rect(0, .735, 1, .75, '#4f2578'); a.rect(0, .87, 1, .885, '#4f2578'); a.rect(.555, .40, .66, .64, '#2f86ea'); [a.line([(x, y), (x + .02, y)], WHITE, 4) for x in (.545, .65) for y in (.43, .50, .57, .62)]
        return a
    if n == 'finn':      # crumpled foil: small flat pieces, light and dark
        a = Art('hat', '#cfd8e2'); w = 22; h = 7; q = random.Random(1); P = {(i, j): ((i + q.uniform(-.38, .38)) / w, (j + q.uniform(-.38, .38)) / h) for i in range(-1, w + 2) for j in range(-1, h + 2)}
        for i in range(-1, w + 1):
            for j in range(-1, h + 1):
                for t in ((P[i, j], P[i + 1, j], P[i, j + 1]), (P[i + 1, j], P[i + 1, j + 1], P[i, j + 1])): a.poly(t, q.choice(['#ffffff', '#e8eef5', '#dbe3ec', '#c3cedb', '#a9b7c8', '#91a2b8', '#f6f9fc']))
        return a
    if n == 'luna': a = Art('hat', '#e09a00'); kernels(a, 28, 11, 0, .93); a.rect(0, .93, 1, 1, '#4fae3f'); return a
    if n == 'june': a = Art('hat', WHITE, '#f1f3f8'); [blob(a, x, y, r, DARK, 2.3, i) for i, (x, y, r) in enumerate(((.10, .45, .050), (.27, .70, .036), (.42, .33, .040), (.56, .62, .052), (.72, .36, .036), (.87, .66, .046)))]; a.rect(0, .90, 1, 1, PINK); a.rect(0, 0, 1, .10, PINK); return a
    return Art('hat', NAVY)
def cloth(n): return Art('cloth', NAVY)


def grain(a, seed, dark, light, m=34):
    random.seed(seed)
    for i in range(m): x, z = random.uniform(-.28, .28), random.uniform(-.9, .9); stroke(a, [(x + .006 * sin(q * 2), z + q * .09) for q in range(4)], .005, random.choice([dark, light]))
def board(n):
    if n == 'kip':      # he's thinking about it
        a = Art('deck', WHITE, '#f1f2f5'); [bar(a, -.285, z, .285, z + .045, RED) for z in (-.905, .89)]; [bar(a, x, -.905, x + .062, .935, RED) for x in (-.285, .223)]; words(a, 'FOR', 0, .62, .36, .26, RED); words(a, 'SALE', 0, .315, .39, .26, RED); bar(a, -.18, .135, .18, .150, NAVY)
        words(a, '1 FIELD', 0, .045, .34, .115, NAVY); words(a, 'ROUND HOLES', 0, -.115, .37, .080, NAVY); words(a, 'INCLUDED', 0, -.225, .34, .080, NAVY); u = (0, -.50); shape(a, [(.02 + u[0], -.055 + u[1]), (.13, -.21 + u[1]), (-.13, -.21 + u[1]), (-.02, -.055 + u[1])], '#d8f5b0'); dot(a, 0, .045 + u[1], .070, '#8fd8f0', .070); dot(a, 0, 0 + u[1], .165, '#5b3fa8', .048); [dot(a, x, -.006 + u[1], .016, YELLOW) for x in (-.105, -.035, .035, .105)]
        words(a, 'ASK COW', 0, -.79, .34, .085, RED); return a
    if n == 'finn':      # gets 400 channels, all of them about him
        a = Art('deck', '#e9eef4', '#d3dbe5')
        for r, c in ((.92, '#c4cedb'), (.86, '#eef2f7'), (.62, '#d3dce6'), (.585, '#eef2f7'), (.34, '#d3dce6'), (.305, '#f7fafd')): dot(a, 0, 0, .255 * r, c, .915 * r)
        for t in np.arange(0, pi, pi / 5): stroke(a, [(.235 * cos(t), .84 * sin(t)), (-.235 * cos(t), -.84 * sin(t))], .005, '#c4cedb')
        words(a, 'THEY', 0, .42, .20, .10, RED); words(a, 'KNOW', 0, .295, .24, .10, RED); return a
    if n == 'luna':      # the barn wasn't using it
        a = Art('deck', '#d8323a', '#b3202a'); random.seed(9)
        for i in range(5):
            x = -.285 + .114 * i; bar(a, x, -.905, x + .114, .935, mixc('#d22d36', random.choice(['#e8545a', '#a81a26']), .4))
            for _ in range(7): q, z = x + random.uniform(.02, .095), random.uniform(-.85, .7); stroke(a, [(q, z), (q + .003, z + random.uniform(.08, .26))], .005, '#8f1420')
        [bar(a, -.285 + .114 * i - .005, -.905, -.285 + .114 * i + .005, .935, '#6b0d18') for i in range(1, 5)]
        for z in (-.815, 0, .845): bar(a, -.236, z - .045, .236, z + .045, WHITE)
        for p in (((-.200, -.77), (.200, -.045)), ((.200, -.77), (-.200, -.045)), ((-.200, .045), (.200, .80)), ((.200, .045), (-.200, .80))): stroke(a, p, .066, WHITE)
        return a
    if n == 'bo':      # the front row. Nobody was sitting there anyway
        a = Art('deck', '#8a4a22', '#6b3417'); grain(a, 5, '#5c2b12', '#a5622f'); A_, B_ = '#4c2410', '#c98a4a'
        for z0, z1 in ((-.33, .10), (.17, .60)):
            arch = [(-.175, z0), (.175, z0), (.175, z1 - .16), (.13, z1 - .06), (0, z1), (-.13, z1 - .06), (-.175, z1 - .16)]; shape(a, [(x * 1.12, z + (z - (z0 + z1) / 2) * .05) for x, z in arch], B_); shape(a, arch, A_); shape(a, [(x * .82, (z - (z0 + z1) / 2) * .90 + (z0 + z1) / 2) for x, z in arch], '#7a3f1c')
            m = (z0 + z1) / 2; [dot(a, .058 * cos(t), m + .058 * sin(t), .046, B_) for t in np.arange(4) * pi / 2]; dot(a, 0, m, .030, A_)
        bar(a, -.285, -.80, .285, -.77, A_); bar(a, -.285, -.385, .285, -.365, A_); dot(a, 0, .755, .070, B_); dot(a, 0, .755, .054, A_); words(a, '7', 0, .755, .045, .065, '#ffd95e'); return a
    return Art('deck', C.P[n]['rail'])      # the ladder and the gate have no surface to draw on


def art(n):
    A = {} if n == 'kip' else C.art(n)
    if n != 'kip': t, a, l = clothes(n); A['torso'], A['arm'], A['bottom'] = t.done(1.6), a.done(.9), l.done(1.6)
    A['hat'], A['lens'], A['cloth'], A['deck'] = headgear(n).done(1.0), Art('lens', '#0b2c4d', '#49d8e6').done(.3), cloth(n).done(1.4), board(n).done(1.1)
    if n == 'kip': [A.__setitem__(k, Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or C.P[n][k]).done(.8)) for k in SWATCH]
    return A


if __name__ == '__main__':
    kip, orm = Image.open(os.path.join(layout.CROWD, 'maps', 'surfer-base.png')).convert('RGB'), Image.open(C.KIP + '/surfer-orm.png').convert('RGB'); M = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); M.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in LOOKS:
        X, Y = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .62 if n == 'coco' and k in ('hair', 'root') else .22 if k == 'hat' and n == 'finn' else .34 if k == 'hat' and n == 'june' else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * r), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))      # foil and the milk bucket shine
    M.save(OUT + '/surfer-corn-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-corn-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
