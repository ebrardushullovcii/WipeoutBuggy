"""Draws the dam picture: the same people as on the coast, wearing and riding what the drowned town had left. Colours stand out on the jade lake floor and on gold meadows.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python dam_paint.py"""
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
from PIL import ImageFont
OUT = os.path.join(layout.HERE, 'maps'); FONT = os.path.join(layout.HERE, '../../../screens/fonts/BowlbyOne-Regular.ttf')
WHITE, IVORY, NAVY, SIGNAL, YELLOW, PINK, BLUE, CRIMSON = '#ffffff', '#fff6e2', '#16264a', '#f2541b', '#ffd21f', '#ff6f92', '#2f86ea', '#c81e4a'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap='#d9a066', rail=SIGNAL, fin=NAVY, trim=WHITE, trim2='#1f8fff', band=NAVY, flower='#e5262f', blush=WHITE, brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole='#ff5d6c', strap=IVORY, rail='#3b1430', fin='#1b1420', trim='#ff5d6c', trim2=IVORY, band='#ff5d6c', flower='#ffd23c')
over('finn', sole='#8a5a34', rail='#1f6e3c', fin=NAVY, trim='#2f8f4a', trim2='#f4fbff', band='#2f8f4a')
over('luna', rail='#c98545', fin=NAVY, trim=PINK, trim2='#18294d', band='#ffe08a', flower='#ffb400')
over('bo', rail='#e0a800', fin='#23242c', trim=BLUE, trim2=WHITE, flower='#e5262f')
over('june', sole='#4a2014', strap=WHITE, rail='#7a3a20', fin='#1d1b26', trim=CRIMSON, trim2=WHITE, band=CRIMSON, flower='#e5262f')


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
def rose(a, x, y, r, k=1): [a.oval(x + r * .5 * cos(t), y + r * .5 * k * sin(t), r * .56, r * .56 * k, '#ff7d8b') for t in np.arange(5) * tau / 5]; a.oval(x + r * .05, y - r * .05 * k, r * .62, r * .62 * k, '#ffa9b0'); a.oval(x, y, r * .34, r * .34 * k, '#e23b57')
def leaf(a, x, y, r, t, k=1): p, q = cos(t), sin(t); a.poly([(x + r * (u * p - v * q), y + r * k * (u * q + v * p)) for u, v in [(i / 12 * 1.1, .30 * sin(pi * i / 12) ** .8 * g) for g in (1, -1) for i in (range(13) if g > 0 else range(12, -1, -1))]], '#3d8f63')
def wallpaper(a, n, rows, r, k=1, y0=0):
    for j in range(rows):
        for i in range(n + 1): x, y = (i + .5 * (j % 2)) / n, y0 + (j + .5) / rows * (1 - y0); [leaf(a, x, y, r * 1.75, t, k) for t in (.35, 1.35, 3.85)]; rose(a, x, y, r, k)


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':      # wallpaper to match the lamp
        bare, torso = torso, suit(n, IVORY); m = ImageChops.difference(torso.im, suit(n, '#000000').im).convert('L').point(lambda q: 255 if q > 40 else 0); roses = Art('torso', IVORY); wallpaper(roses, 7, 4, .027, 2.3); torso.im.paste(roses.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im)
        low = Art('bottom', IVORY, '#f6e6c6'); wallpaper(low, 7, 3, .026, 2.4)
    if n == 'finn':      # yesterday's tank top is still there, and his shorts are full of bubbles
        torso.soft(.5, .1, 2, .55, '#ff8a68', .6); torso.poly([(0, 1), (0, .36), (.22, .5), (.28, .5), (.36, .05), (.41, .05), (.5, .42), (.59, .05), (.64, .05), (.72, .5), (.78, .5), (1, .36), (1, 1)], '#ffd3b2'); torso.line([(.5, .66), (.5, .7)], '#e79a72', 5); arm.soft(.5, .3, 2, .5, '#ff8a68', .55)
        low = Art('bottom', '#38a457', '#207a3c'); random.seed(3)
        for i in range(26): x, y, r = random.random(), random.uniform(.1, .85), random.uniform(.010, .026); low.oval(x, y, r, r * 2, WHITE); low.oval(x, y, r * .66, r * 1.32, '#38a457'); low.oval(x - r * .3, y - r * .6, r * .22, r * .44, WHITE)
        low.rect(0, .90, 1, .96, WHITE)
    if n == 'luna':      # an apron over the wetsuit
        torso = Art('torso', '#1f3564', '#18294d'); bib = [(.36, 1), (.355, .56), (.41, .30), (.59, .30), (.645, .56), (.64, 1)]; torso.poly(bib, WHITE); random.seed(1)
        for i in range(8):
            for j in range(7):
                if (i + j) % 2: x, y = .36 + i * .035, .34 + j * .1; .372 < x + .0175 < .632 and torso.rect(max(x, .362), y, min(x + .035, .638), min(y + .1, 1), PINK)
        torso.line(bib, PINK, 5); [torso.line([(.5 + g * .09, .31), (.5 + g * .11, 0)], PINK, 9) for g in (-1, 1)]; torso.rect(0, .70, .36, .78, PINK); torso.rect(.64, .70, 1, .78, PINK); [torso.oval(g, .74, .035, .07, PINK) for g in (0, 1)]
        arm.rect(0, 0, 1, .47, '#1f3564'); arm.rect(0, .43, 1, .48, PINK); low = Art('bottom', '#1f3564', '#18294d'); [low.poly([(x - .05, 0), (x + .05, 0), (x + .06, 1), (x - .06, 1)], PINK) for x in (.25, .75)]
    if n == 'bo':      # overalls would have been too sensible
        torso = Art('torso', WHITE, '#eef3fa'); torso.rect(0, 0, 1, .13, BLUE); torso.rect(0, .56, 1, .72, BLUE); torso.rect(0, .77, 1, .82, YELLOW); arm.rect(0, 0, 1, .52, BLUE); arm.rect(0, .46, 1, .53, WHITE)
        low = Art('bottom', BLUE, '#1b61c2')
        for i in range(9): x, y = i / 9 + .05, (.34, .66)[i % 2]; low.poly([(x, y - .17), (x + .024, y), (x - .024, y)], WHITE); low.oval(x, y + .02, .026, .056, WHITE)      # drops
        low.rect(0, .9, 1, 1, YELLOW)
    if n == 'june':      # a tartan, straight from the armchair
        torso = suit(n, CRIMSON); low = Art('bottom', CRIMSON, '#a8143a'); m = ImageChops.difference(torso.im, suit(n, '#00ffff').im).convert('L').point(lambda q: 255 if q > 40 else 0); t = Art('torso', CRIMSON)
        for a in (t, low):
            for x in np.arange(0, 1, .125): a.rect(x, 0, x + .030, 1, '#8c1034'); a.rect(x + .058, 0, x + .066, 1, IVORY)
            for y in np.arange(.02, 1, .25): a.rect(0, y, 1, y + .055, '#8c1034'); a.rect(0, y + .115, 1, y + .132, IVORY)
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im)
    return torso, arm, low


def headgear(n):      # x runs around, y from the middle of the crown (0) to the brim (1)
    if n == 'coco':      # lampshade
        a = Art('hat', '#fff3d4', '#ffe3a6'); wallpaper(a, 9, 2, .030, 4.2, .02); a.rect(0, .86, 1, 1, '#ff5d6c'); a.rect(0, 0, 1, .075, '#ff5d6c'); a.rect(0, .80, 1, .825, '#ff5d6c'); return a
    if n == 'finn':      # shower cap
        a = Art('hat', '#6cc4ff', '#46a8f4'); a.rect(0, .90, 1, 1, WHITE); a.rect(0, .855, 1, .90, '#2b7fd0')
        for j, (y, m) in enumerate(((.14, 5), (.38, 8), (.64, 10))): [a.oval((i + .5 * (j % 2)) / m + .04, y, .020, .078, WHITE) for i in range(m)]
        return a
    if n == 'luna':      # enamel colander: rings of holes and a blue edge
        a = Art('hat', WHITE, '#f3f6fa'); a.rect(0, .89, 1, 1, NAVY); a.rect(0, 0, 1, .025, NAVY)
        for y, m in ((.17, 10), (.31, 14), (.46, 18), (.61, 22), (.76, 24)): [a.oval((i + .5 * (m % 4 == 0)) / m + .01, y, .0088, .046, NAVY) for i in range(m)]
        return a
    if n == 'bo':      # bucket, in the colours of the hat everybody meant
        a = Art('hat', BLUE); [a.rect(i / 8, 0, i / 8 + 1 / 16, .78, WHITE) for i in range(8)]; a.rect(0, .40, 1, .475, YELLOW); a.rect(0, .80, 1, 1, '#1b61c2'); a.rect(0, 0, 1, .05, '#1b61c2'); return a
    return Art('hat', NAVY)
def cloth(n):
    if n == 'finn':      # towel
        a = Art('cloth', '#f4fbff'); [a.rect(0, y, 1, y + h, c) for y, h, c in ((.06, .10, '#2f8f4a'), (.20, .04, '#2f8f4a'), (.60, .04, '#2f8f4a'), (.68, .10, '#2f8f4a'), (.82, .04, '#2f8f4a'))]; return a
    if n == 'june':      # doily, x runs around, y from the neck (0) to the edge (1)
        a = Art('cloth', WHITE); [a.oval((i + .5) / 16, .80, .017, .062, CRIMSON) for i in range(16)]; [a.oval(i / 16, .56, .011, .04, CRIMSON) for i in range(17)]; [a.oval((i + .5) / 16, .36, .008, .028, CRIMSON) for i in range(16)]; return a
    return Art('cloth', NAVY)


def board(n):
    if n == 'kip':      # straight off the dam. He hasn't read it
        a = Art('deck', WHITE, '#eef0f2'); [bar(a, -.285, z, .285, z + .05, SIGNAL) for z in (-.905, .885)]; [bar(a, x, -.905, x + .070, .935, SIGNAL) for x in (-.285, .215)]; words(a, 'NO', 0, .655, .36, .29, SIGNAL)
        dot(a, 0, .165, .200, SIGNAL); dot(a, 0, .165, .158, WHITE); man(a, 0, .165, .27, [[(-.02, .10), (-.05, -.08)], [(-.05, -.08), (.14, -.12), (.10, -.30)], [(-.05, -.08), (-.18, -.16), (-.22, -.30)], [(-.02, .06), (.18, .14), (.34, .06)], [(-.02, .06), (-.20, .12), (-.32, .02)]], NAVY, .040); dot(a, .004, .165 + .075, .036, NAVY); stroke(a, [(-.125, .055), (.125, .055)], .024, NAVY); stroke(a, [(-.125, .290), (.125, .040)], .040, SIGNAL)
        words(a, 'SURFING', 0, -.375, .395, .175, NAVY); words(a, 'THIS MEANS', 0, -.548, .37, .078, SIGNAL); words(a, 'YOU', 0, -.700, .30, .155, SIGNAL); random.seed(4)
        for _ in range(16): x, z = random.choice((-.21, .21)) + random.uniform(-.02, .02), random.uniform(-.88, .88); dot(a, x, z, random.uniform(.004, .012), '#8a3a1c')
        return a
    if n == 'coco':      # two octaves
        a = Art('deck', '#fff9ea'); [bar(a, -.285, z, .285, z + .13, '#ff5d6c') for z in (-.905, .785)]; bar(a, -.285, -.905, .285, -.872, '#3b1430'); bar(a, -.285, .902, .285, .935, '#3b1430'); [bar(a, -.285, -.742 + .112 * i - .0045, .285, -.742 + .112 * i + .0045, '#5b4a55') for i in range(15)]; [bar(a, -.055, -.742 + .112 * (i + 1) - .031, .285, -.742 + .112 * (i + 1) + .031, '#1b1420') for i in range(14) if i % 7 in (0, 1, 3, 4, 5)]; return a
    if n == 'finn':      # the smallest room
        a = Art('deck', '#4db56a', '#2f8f4a'); random.seed(9)
        for i in range(5):
            x = -.285 + .114 * i; bar(a, x, -.905, x + .114, .935, mixc('#3fa65e', random.choice(['#66c680', '#2f8f4a']), .45))
            for _ in range(7): q, z = x + random.uniform(.02, .095), random.uniform(-.85, .7); stroke(a, [(q, z), (q + .003, z + random.uniform(.08, .26))], .005, '#2a7f44')
        [bar(a, -.285 + .114 * i - .005, -.905, -.285 + .114 * i + .005, .935, '#17512b') for i in range(1, 5)]
        H = [(.30 * .4 * sin(t) ** 3, .66 + .30 * .5 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in np.linspace(0, tau, 40)]; shape(a, H, '#12261a')
        shape(a, [(-.135, -.115), (.105, -.115), (.105, .115), (-.135, .115)], NAVY); shape(a, [(-.123, -.103), (.093, -.103), (.093, .103), (-.123, .103)], WHITE); words(a, 'WC', -.015, 0, .175, .115, NAVY)
        for z in (-.60, .47): [dot(a, -.228 + .114 * i, z, .011, '#dff5e4') for i in range(5)]
        return a
    if n == 'luna':
        a = Art('deck', '#efbd7c', '#dd9f5a'); random.seed(12)
        for i in range(30): x, z = random.uniform(-.28, .28), random.uniform(-.9, .9); stroke(a, [(x + .008 * sin(q * 2), z + q * .10) for q in range(4)], .005, random.choice(['#d08f4c', '#f8d29c']))
        for x in (-.10, .10): bar(a, x - .003, -.905, x + .003, .62, '#b87637')
        for x0, z0, x1, z1 in ((-.16, .30, .02, .40), (-.13, .25, .06, .345), (.02, -.24, .20, -.17), (.0, -.30, .19, -.225), (-.2, -.42, -.05, -.5)): stroke(a, [(x0, z0), (x1, z1)], .0055, '#a5622a')
        for x, z in ((-.14, -.62), (.02, -.72), (.15, -.58), (-.02, -.50)): dot(a, x, z, .052, '#d9480f'); dot(a, x, z, .043, '#ff8a2c'); dot(a, x, z, .016, '#ffc27a')      # carrots
        dot(a, .055, .03, .112, WHITE); dot(a, .065, .035, .048, '#ffb400'); dot(a, 0, .775, .034, '#5b3214'); return a
    if n == 'bo':      # the giant one stands in the lake, this is its little brother
        a = Art('deck', '#ffd92e', '#ffc800'); K = '#23242c'; words(a, 'CAUTION', 0, .645, .365, .105, K); shape(a, [(0, .55), (.225, .055), (-.225, .055)], K); shape(a, [(0, .492), (.180, .083), (-.180, .083)], '#ffd92e')
        man(a, .0, .22, .30, [[(-.10, .16), (.08, -.10)], [(.08, -.10), (.26, -.02), (.34, .14)], [(.08, -.10), (.02, -.28), (-.10, -.32)], [(-.06, .11), (.10, .16), (.24, .26)], [(-.08, .13), (-.26, .02), (-.30, -.12)]], K, .034); dot(a, -.052, .322, .032, K)
        for x in (-.10, 0, .10): stroke(a, [(x - .045, -.02), (x - .015, 0), (x + .015, -.02), (x + .045, 0)], .016, K)
        words(a, 'WET', 0, -.385, .36, .19, K); words(a, 'LAKE', 0, -.635, .41, .21, K); [bar(a, -.285, z, .285, z + .035, K) for z in (-.79, .745)]; bar(a, -.085, .825, .085, .868, K); return a
    if n == 'june':
        a = Art('deck', '#a4552f', '#7a3a20'); random.seed(5)
        for i in range(34): x, z = random.uniform(-.28, .28), random.uniform(-.9, .9); stroke(a, [(x + .006 * sin(q * 2), z + q * .09) for q in range(4)], .005, random.choice(['#8d4526', '#b96a3e']))
        B = '#ffbf44'; dot(a, 0, .615, .205, B); dot(a, 0, .615, .188, IVORY)
        for i in range(12): t = i * tau / 12; r = .158; k = .034 if i % 3 == 0 else .016; stroke(a, [((r - k) * sin(t), .615 + (r - k) * cos(t)), (r * sin(t), .615 + r * cos(t))], .018 if i % 3 == 0 else .011, '#1d1b26')
        stroke(a, [(0, .615), (.105 * sin(-.93), .615 + .105 * cos(-.93))], .018, '#1d1b26'); stroke(a, [(0, .615), (.15 * sin(.98), .615 + .15 * cos(.98))], .013, '#1d1b26')
        shape(a, [(-.165, -.60), (.165, -.60), (.165, .27), (.12, .335), (-.12, .335), (-.165, .27)], B); shape(a, [(-.145, -.58), (.145, -.58), (.145, .262), (.11, .315), (-.11, .315), (-.145, .262)], '#26345c'); shape(a, [(-.145, .06), (.03, .315), (-.03, .315), (-.145, .15)], '#3f5288')
        stroke(a, [(0, .31), (.030, -.30)], .013, B); dot(a, .033, -.345, .070, B); dot(a, .033, -.345, .045, '#ffe08a'); [(stroke(a, [(x, .31), (x, z)], .006, B), bar(a, x - .022, z - .15, x + .022, z, B)) for x, z in ((-.095, .02), (.095, .12))]
        shape(a, [(-.17, -.86), (.17, -.86), (.17, -.735), (-.17, -.735)], '#5c2915'); shape(a, [(-.15, -.84), (.15, -.84), (.15, -.755), (-.15, -.755)], '#b96a3e'); return a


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
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .62 if n == 'coco' and k in ('hair', 'root') else .3 if k == 'hat' and n in ('finn', 'luna', 'bo') else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * r), 164 if k == 'metal' else 0), (X + x, Y + y, X + x + w, Y + y + h))      # shower cap, enamel and bucket shine
    M.save(OUT + '/surfer-dam-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-dam-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
