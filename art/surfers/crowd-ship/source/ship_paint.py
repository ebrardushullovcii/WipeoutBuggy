"""Draws the ship picture: the same people as on the coast, in what they took from the cruise ship. Colours stand out on teak and on white steel.
The original surfer's corner stays pixel for pixel, his new gear sits in the space that was still free. Needs Pillow and NumPy. python ship_paint.py"""
import layout
from layout import *
import paint as C      # ../../crowd/source/paint.py: skin, faces, hair and the drawing kit
from paint import *
from PIL import ImageFont
OUT = os.path.join(layout.HERE, 'maps'); FONT = os.path.join(layout.HERE, '../../../screens/fonts/BowlbyOne-Regular.ttf')
WHITE, CREAM, NAVY, ORANGE, RED, AQUA, GOLD, PINK, LIME, PLUM, SILVER = '#ffffff', '#fff6e2', '#16264a', '#ff6a1a', '#e2303c', '#19b7c4', '#ffbf2e', '#ff5f93', '#a6dc3c', '#6d2a86', '#c4d0de'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap=NAVY, rail='#a81f33', fin='#23242c', trim=WHITE, trim2=WHITE, band=RED, flower='#ffd21f', blush=WHITE, brow=NAVY, root=NAVY, gloss=NAVY)
over('coco', sole='#ff7f9f', strap='#e0a262', rail='#1f8f8a', fin=NAVY, trim='#4fd0c0', trim2='#ff8fb0', band='#e6f7bd', flower='#58ad3d')
over('finn', sole='#b9793f', strap='#e0a254', rail='#c9d3e4', fin='#46b84a', trim=RED, trim2=WHITE, band='#ff9d6b', flower='#ffd21f')
over('luna', sole=PINK, rail='#93a2b6', fin=NAVY, trim=PLUM, trim2='#ffd3e2', band=LIME, flower='#ffb52e')
over('bo', sole='#23242c', strap='#d98a35', rail='#2c333f', fin='#23242c', trim=RED, trim2=WHITE, flower=RED)
over('june', sole='#4a1d5e', strap='#c98545', rail='#8a4a26', fin='#1d1b26', trim=GOLD, trim2='#fff4e4', band=GOLD, flower=RED)


# ---------------------------------------------------------------- things to draw with. Boards are measured in metres from their middle
def place(x, z): return .5 + x / .57, 1 - (z + .905) / 1.84
def dot(a, x, z, r, c, rz=None): u, v = place(x, z); a.oval(u, v, r / .57, (rz or r) / 1.84, c)
def bar(a, x0, z0, x1, z1, c): (u, v), (w, t) = place(x0, z1), place(x1, z0); a.rect(u, v, w, t, c)
def shape(a, pts, c): a.poly([place(*q) for q in pts], c)
def stroke(a, pts, w, c):      # the same width in metres in every direction
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]): l = hypot(x1 - x0, z1 - z0) or 1; i, j = -(z1 - z0) / l * w / 2, (x1 - x0) / l * w / 2; shape(a, [(x0 + i, z0 + j), (x1 + i, z1 + j), (x1 - i, z1 - j), (x0 - i, z0 - j)], c)
    for x, z in pts: dot(a, x, z, w / 2, c)
def paste(a, t, u, v, p, q, c):      # words between two corners of the picture, 0-1
    f = ImageFont.truetype(FONT, 300); b = f.getbbox(t); m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), t, 255, f)
    W, H = a.im.size; m = m.resize((round((p - u) * W), round((q - v) * H)), Image.Resampling.LANCZOS); a.im.paste(Image.new('RGB', m.size, c), (round(u * W), round(v * H)), m); a.d = ImageDraw.Draw(a.im)
def words(a, t, x, z, w, h, c): paste(a, t, *place(x - w / 2, z + h / 2), *place(x + w / 2, z - h / 2), c)
def terry(a, c, n=900, seed=1):      # towelling
    random.seed(seed); [a.oval(random.random(), random.random(), .006, .010, c) for _ in range(n)]


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    if n == 'coco':      # palm leaves from the spa
        torso = suit(n, '#0f8f8c'); m = ImageChops.difference(torso.im, suit(n, '#ff00ff').im).convert('L').point(lambda q: 255 if q > 40 else 0); t, low = Art('torso', '#0f8f8c'), Art('bottom', '#0f8f8c', '#0b7672'); random.seed(6)
        for a in (t, low):
            for i in range(22):
                x, y, g = random.random(), random.random(), random.uniform(0, tau); [a.line([(x, y), (x + .05 * cos(g + e), y + .10 * sin(g + e))], random.choice(['#5fd3a6', '#ffd23c', '#2fb8a0']), 9) for e in (-.7, -.35, 0, .35, .7)]
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im)
    if n == 'finn':      # sunburn in the shape of last week's top, and trunks with lobsters
        torso.soft(.5, .3, 2, .5, '#ff7a58', .65); torso.poly([(.36, .05), (.41, .05), (.5, .34), (.59, .05), (.64, .05), (.66, 1), (.34, 1)], '#ffd3b2'); torso.line([(.5, .66), (.5, .7)], '#e79a72', 5); arm.soft(.5, .3, 2, .5, '#ff7a58', .6)
        low = Art('bottom', '#2456b8', '#1c4596')
        for j in range(3):
            for i in range(8): x, y = (i + .5 * (j % 2)) / 8 + .03, .17 + .28 * j; low.oval(x, y, .014, .050, '#ff5a3c'); low.oval(x, y + .062, .010, .022, '#ff5a3c'); [(low.line([(x, y - .03), (x + g * .026, y - .06)], '#ff5a3c', 4), low.oval(x + g * .028, y - .078, .011, .030, '#ff5a3c')) for g in (1, -1)]
        low.rect(0, .92, 1, .97, WHITE)
    if n == 'luna':      # pyjamas under the robe: the robe covers the arms and the back, the neck stays free
        torso = Art('torso', '#fff7fa', '#ffeaf1'); terry(torso, '#ffdce8'); torso.poly([(.41, 0), (.59, 0), (.51, .62), (.49, .62)], C.P[n]['skin']); arm.rect(0, 0, 1, .5, '#ffeaf1'); low = Art('bottom', '#8f3fae', '#7a3399'); random.seed(2); [low.oval(random.random(), random.random(), .010, .020, '#ffd3e2') for _ in range(60)]
    if n == 'bo':      # double-breasted, as far as it goes over a swimmer
        torso = Art('torso', WHITE, '#eef2f8'); torso.line([(.5, 0), (.5, 1)], '#c8d2e2', 6); [torso.oval(.5 + g * .055, y, .013, .026, RED) for g in (1, -1) for y in (.30, .48, .66, .84)]; arm.rect(0, 0, 1, .52, '#f4f7fb'); arm.rect(0, .45, 1, .52, RED)
        low = Art('bottom', WHITE); K = '#2a3444'
        for y in range(8):
            for x in range(32): (x + y) % 2 and low.rect(x / 32, y / 8, (x + 1) / 32, (y + 1) / 8, K)
    if n == 'june':      # sequins for the last waltz
        torso = suit(n, PLUM); m = ImageChops.difference(torso.im, suit(n, '#00ff00').im).convert('L').point(lambda q: 255 if q > 40 else 0); t, low = Art('torso', PLUM), Art('bottom', PLUM, '#54206a'); random.seed(8)
        for a in (t, low):
            for j in range(18):
                for i in range(40): a.oval((i + .5 * (j % 2)) / 40, (j + .5) / 18, .0105, .024, random.choice(['#8a3aa8', '#a24cc2', '#7a3096', '#d58af0', '#5c2274']))
        torso.im.paste(t.im, (0, 0), m); torso.d = ImageDraw.Draw(torso.im)
    return torso, arm, low


def headgear(n):      # x runs around, y from the middle of the crown (0) to the brim (1)
    if n == 'kip':      # the hanger from his door, seen flat
        a = Art('hat', '#ffd21f'); a.rect(0, 0, 1, .06, NAVY); a.rect(0, .94, 1, 1, NAVY); [paste(a, t, .10, y, .90, y + h, NAVY) for t, y, h in (('DO NOT', .16, .17), ('DISTURB', .37, .15))]; paste(a, 'SURFING', .10, .66, .90, .84, RED); return a
    if n == 'coco':
        a = Art('hat', '#ff8fb0', '#ff78a0'); terry(a, '#ffb3ca'); [a.line([(x + .22 * t / 12, t / 12) for t in range(13)], '#f0628c', 7) for x in np.arange(-.25, 1, .125)]; return a
    if n == 'luna':      # sleep mask: closed eyes, still
        a = Art('hat', PLUM); [(a.line([(.5 + g * .235 + .115 * cos(t), .46 + .20 * sin(t)) for t in np.linspace(.15, pi - .15, 16)], '#ffd3e2', 13), [a.line([(.5 + g * .235 + .115 * cos(t), .46 + .20 * sin(t)), (.5 + g * .235 + .150 * cos(t), .46 + .32 * sin(t))], '#ffd3e2', 11) for t in (.5, 1.1, pi / 2, 2.05, 2.65)]) for g in (1, -1)]; return a
    if n == 'bo':
        a = Art('hat', WHITE, '#f3f6fb'); [a.line([(i / 22, .06), (i / 22, .62)], '#d9e1ee', 7) for i in range(23)]; a.rect(0, .72, 1, .735, '#d2dbe9'); a.rect(0, .955, 1, 1, RED); return a
    if n == 'june':      # crimson silk with gold
        a = Art('hat', '#e8364e', '#ff8a4a'); [a.line([(i / 24, 0), (i / 24, 1)], '#b81e3c', 7) for i in range(25)]; [a.rect(0, y, 1, y + h, GOLD) for y, h in ((0, .10), (.36, .10), (.92, .08))]; [a.oval((i + .5) / 24, .68, .011, .05, GOLD) for i in range(24)]; return a
    return Art('hat', NAVY)
def cloth(n):
    if n == 'kip': a = Art('cloth', ORANGE, '#ff7f26'); a.rect(0, .44, 1, .56, '#e4510b'); [a.line([(x, 0), (x, 1)], '#e4510b', 6) for x in (.0, .125, .25, .375, .5, .625, .75, .875, 1)]; return a
    if n == 'finn':      # what the napkin remembers
        a = Art('cloth', WHITE); [a.oval(x, y, r, r, c) for x, y, r, c in ((.40, .42, .055, '#ff8a3c'), (.47, .47, .025, '#ff8a3c'), (.60, .60, .040, '#d9403a'), (.55, .30, .022, '#7cba3c'))]; [a.line([(.03, .03), (.97, .03)], RED, 7), a.line([(.05, .96), (.34, .46), (.5, .03)], RED, 6), a.line([(.95, .96), (.66, .46), (.5, .03)], RED, 6)]; return a
    if n == 'luna': a = Art('cloth', '#fff7fa', '#ffeaf1'); terry(a, '#ffdce8', 500); return a
    if n == 'bo':
        a = Art('cloth', RED); [a.oval((i + .5 * (j % 2)) / 10, (j + .5) / 4, .018, .040, WHITE) for i in range(11) for j in range(4)]; return a
    if n == 'june': return Art('cloth', '#dff6ff', '#9fdcff')
    return Art('cloth', NAVY)


def board(n):
    if n == 'kip':      # C 1313, and not his
        a = Art('deck', RED, '#c8243a'); [(stroke(a, [(-x, -z), (x, -z), (x, z2), (-x, z2), (-x, -z)], .014, '#a81f33')) for x, z, z2 in ((.18, .78, -.28),)]; dot(a, 0, .53, .165, '#8f1a2c'); dot(a, 0, .53, .145, '#bfeaff'); shape(a, [(-.135, .49), (.135, .49), (.10, .43), (0, .392), (-.10, .43)], '#2f9fd0'); stroke(a, [(-.07, .60), (.03, .64)], .022, WHITE)
        bar(a, -.150, .16, .150, .285, WHITE); words(a, '1313', 0, .2225, .245, .085, NAVY); words(a, 'CREW', 0, -.40, .30, .135, WHITE); words(a, 'ONLY', 0, -.575, .30, .135, WHITE); dot(a, .175, .02, .026, NAVY); return a
    if n == 'coco':
        a = Art('deck', '#6fe0cf', '#4cc9b8'); stroke(a, [(-.205, -.84), (.205, -.84), (.215, .82), (-.215, .82), (-.205, -.84)], .012, '#2aa596'); [stroke(a, [(-.20, z), (.20, z)], .010, '#2aa596') for z in (-.42, .02, .44)]; [dot(a, x, z, .012, '#1f8f8a') for z in (-.20, .23) for x in (-.11, .11)]
        dot(a, 0, .665, .115, '#0e5552'); dot(a, 0, .665, .080, '#08302f'); return a
    if n == 'finn':
        a = Art('deck', WHITE, '#f1f5fb'); [bar(a, x, -.905, x + .035, .935, RED) for x in (-.285, .205)]; words(a, 'ALL YOU', 0, .845, .33, .055, RED); words(a, 'CAN', .09, .765, .17, .055, RED); words(a, 'EAT', .09, .690, .17, .055, RED)
        for x, z, r in ((-.105, .60, .128), (.125, .13, .112), (-.11, -.32, .125), (.14, -.60, .098), (-.10, .20, .080), (-.11, -.70, .080)): dot(a, x, z, r, '#b9c7dc'); dot(a, x, z - .004, r * .92, WHITE); dot(a, x, z, r * .70, '#e4ebf5')
        for x, z in ((-.10, .20),): dot(a, x, z, .055, '#ffd21f'); dot(a, x, z, .022, '#ff9d2e')
        [stroke(a, [(-.15 + .02 * i, -.74), (-.13 + .02 * i, -.66)], .013, c) for i, c in enumerate(('#ff9d6b', '#fff0d8', '#ff9d6b', '#46b84a'))]; return a
    if n == 'luna':
        a = Art('deck', '#dfe7f0', '#b9c6d6'); dot(a, 0, .02, .225, '#c9d4e2', .82); dot(a, 0, .02, .195, '#e9eff6', .74); [stroke(a, [(-.12 + .02 * i, -.62 + .02 * i), (.02 + .02 * i, -.44 + .02 * i)], .016, WHITE) for i in (0, 3)]; bar(a, -.15, -.46, .05, -.26, WHITE); words(a, 'ROOM', 0, -.575, .15, .045, NAVY); words(a, '7', 0, -.66, .05, .07, NAVY); return a
    if n == 'bo':
        a = Art('deck', '#4a5464', '#363e4c'); random.seed(4)
        for i in range(5):
            for j in range(3):
                x, z = -.150 + .150 * j, -.66 + .325 * i; dot(a, x, z, .062, '#2b323d')
        [dot(a, random.uniform(-.2, .2), random.uniform(-.85, .85), random.uniform(.003, .008), '#e0a254') for _ in range(50)]; [dot(a, .0 + x, -.01 + z, r, '#ffc98a') for x, z, r in ((-.02, .01, .010), (.02, -.02, .008), (.03, .02, .006), (-.03, -.03, .007))]; return a
    if n == 'june':
        a = Art('deck', '#a85c30'); K = ['#e2303c', '#ff7a1f', '#ffc21f', '#8ccf34', '#22b573', '#1aa7d6', '#3f63e0', '#9a45d0']
        for i in range(14): z = -.775 + .1175 * i; bar(a, -.285, z - .056, .285, z + .056, K[i % 8]); bar(a, -.285, z + .026, .285, z + .040, mixc(K[i % 8], WHITE, .4)); [dot(a, g * (.150 - .004 * i), z, .011, '#3b1a10') for g in (1, -1)]
        return a


def art(n):
    A = {} if n == 'kip' else C.art(n)
    if n != 'kip': t, a, l = clothes(n); A['torso'], A['arm'], A['bottom'] = t.done(1.6), a.done(.9), l.done(1.6)
    A['hat'], A['lens'], A['cloth'], A['deck'] = headgear(n).done(1.0), Art('lens', '#0b2c4d', '#49d8e6').done(.3), cloth(n).done(1.4), board(n).done(1.1)
    if n == 'kip': [A.__setitem__(k, Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or C.P[n][k]).done(.8)) for k in SWATCH]
    if n in ('luna', 'finn'): A['metal'] = Art('metal', '#dfe8f2').done(.8)      # silver
    return A


if __name__ == '__main__':
    kip, orm = Image.open(os.path.join(layout.CROWD, 'maps', 'surfer-base.png')).convert('RGB'), Image.open(C.KIP + '/surfer-orm.png').convert('RGB'); M = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); M.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in LOOKS:
        X, Y = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .85 if (n, k) in (('coco', 'hat'), ('luna', 'cloth')) else .24 if (n, k) in (('luna', 'deck'), ('june', 'cloth')) else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X + x, Y + y)); O.paste((255, round(255 * r), 164 if k == 'metal' else 60 if (n, k) == ('luna', 'deck') else 0), (X + x, Y + y, X + x + w, Y + y + h))      # towelling is dull, silver and crystal shine
    M.save(OUT + '/surfer-ship-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-ship-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
