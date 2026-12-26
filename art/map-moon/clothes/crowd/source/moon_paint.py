"""Draws the moon picture: the same people as on the coast, in what they took for space equipment. Cool colours and silver, because the moon is yellow.
The original surfer's corner stays pixel for pixel. Needs Pillow and NumPy. python moon_paint.py"""
import layout
from layout import *
import paint as C      # ../../../../surfers/crowd/source/paint.py
from paint import *
import dam_paint as D
from dam_paint import place, dot, bar, shape, stroke
D.FONT = os.path.join(layout.ART, 'screens/fonts/BowlbyOne-Regular.ttf'); words = D.words
OUT = os.path.join(layout.HERE, 'maps')
WHITE, IVORY, NAVY, RED, TEAL, PINK, SILVER, STEEL, ORANGE, ICE = '#ffffff', '#fff6e2', '#16264a', '#e5262f', '#16a6a0', '#ff6f92', '#dfe7f0', '#8d9ab0', '#ff8a1e', '#bfeaff'
def over(k, **q): C.P[k].update(q)
C.P['kip'] = dict(sole=NAVY, strap='#eaf9ff', rail='#e8eef5', fin='#2b3c66', trim='#d5f4ff', trim2='#ffffff', band='#4fc3e8', flower=ORANGE, blush='#ffc04a', brow=NAVY, root=NAVY, gloss='#7fd9f2')
over('coco', sole=RED, strap=IVORY, rail='#4a5265', fin='#1c2030', trim=RED, trim2=IVORY, band=IVORY, flower='#ffd23c')
over('finn', sole='#5a3b26', rail='#e9f0f6', fin=NAVY, trim=TEAL, trim2=WHITE, band=PINK, flower='#ffd23c')
over('luna', sole='#8d9ab0', strap=SILVER, rail='#ffb03a', fin='#e07a10', trim=SILVER, trim2=SILVER, band='#e9f7ff', flower='#a9d8f0')
over('bo', rail='#c9d3df', fin='#2a3350', trim='#2f86ea', trim2=WHITE, band=STEEL, flower=RED)
over('june', sole='#3a4aa8', rail='#eafaff', fin='#5b46c8', trim='#5b46c8', trim2=WHITE, band=PINK, flower=PINK)


def star(a, x, y, r, c, k=1, n=5, t0=0): a.poly([(x + r * (1 if i % 2 == 0 else .42) * sin(t0 + pi * i / n), y - r * k * (1 if i % 2 == 0 else .42) * cos(t0 + pi * i / n)) for i in range(2 * n)], c)
def foil(a, n, seed, tones=('#f4f8fc', '#c5d0de', '#9aa8bd', '#e3eaf2', '#b3bfd0')):
    """Crumpled kitchen foil: many small bent mirrors."""
    random.seed(seed)
    for _ in range(n): x, y, r = random.random(), random.random(), random.uniform(.03, .11); t = random.random() * tau; a.poly([(x + r * cos(t + q) * random.uniform(.5, 1), y + r * 1.7 * sin(t + q) * random.uniform(.5, 1)) for q in (0, 2.0, 4.1)], random.choice(tones))


def clothes(n):
    torso, arm, low = skin(n, 'torso'), skin(n, 'arm'), None
    def printed(c, draw):      # a swimsuit cut with a pattern on it
        s = suit(n, c); m = ImageChops.difference(s.im, suit(n, '#000000' if c != '#000000' else WHITE).im).convert('L').point(lambda q: 255 if q > 40 else 0); t = Art('torso', c); draw(t); s.im.paste(t.im, (0, 0), m); s.d = ImageDraw.Draw(s.im); return s
    if n == 'coco':      # a tea towel, to go with the pot
        def check(a): [a.rect(x, 0, x + .0625, 1, '#ff9a9a') for x in np.arange(0, 1, .125)]; [a.rect(0, y, 1, y + .06, '#ff9a9a') for y in np.arange(0, 1, .24)]; [a.rect(x, y, x + .0625, y + .06, RED) for x in np.arange(0, 1, .125) for y in np.arange(0, 1, .24)]
        torso = printed(IVORY, check); low = Art('bottom', IVORY); check(low)
    if n == 'finn':      # his tank top tan, and shorts for the night sky
        torso.soft(.5, .1, 2, .55, '#ff8a68', .6); torso.poly([(0, 1), (0, .36), (.22, .5), (.28, .5), (.36, .05), (.41, .05), (.5, .42), (.59, .05), (.64, .05), (.72, .5), (.78, .5), (1, .36), (1, 1)], '#ffd3b2'); torso.line([(.5, .66), (.5, .7)], '#e79a72', 5); arm.soft(.5, .3, 2, .5, '#ff8a68', .55)
        low = Art('bottom', '#2b3f8f', '#1b2a66'); random.seed(3); [star(low, random.random(), random.uniform(.08, .8), random.uniform(.012, .028), random.choice(('#ffd23c', WHITE)), 2, t0=random.random()) for _ in range(22)]; low.rect(0, .88, 1, .95, TEAL)
    if n == 'luna':      # foil from the neck to the knees. It keeps her fresh
        torso, arm, low = Art('torso', '#d3dce8'), Art('arm', '#d3dce8'), Art('bottom', '#c8d3e0'); foil(torso, 260, 1); foil(arm, 90, 2); foil(low, 240, 3); [a.rect(0, y, 1, y + .035, '#7f8da5') for a, y in ((torso, .30), (torso, .62), (low, .12), (low, .55))]
        p = C.P[n]; arm.rect(0, .47, 1, 1, p['skin']); arm.rect(0, .43, 1, .49, '#8d9ab0')
    if n == 'bo':      # straight out of the machine, with the label still showing
        torso = Art('torso', WHITE, '#eef3fa'); torso.rect(0, 0, 1, .13, '#2f86ea'); torso.rect(0, .60, 1, .70, '#2f86ea'); torso.rect(0, .76, 1, .80, RED); arm.rect(0, 0, 1, .52, '#2f86ea'); arm.rect(0, .46, 1, .53, WHITE)
        torso.poly([(.455, .30), (.47, .50), (.53, .50), (.545, .30)], '#2f86ea'); [torso.oval(.475 + .0125 * i * 2, .36, .009, .02, WHITE) for i in range(3)]; torso.line([(.45, .29), (.46, .32), (.54, .32), (.55, .29)], '#2f86ea', 6)
        low = Art('bottom', '#2f86ea', '#1b61c2'); random.seed(6)
        for _ in range(26): x, y, r = random.random(), random.uniform(.1, .82), random.uniform(.009, .024); low.oval(x, y, r, r * 2, WHITE); low.oval(x, y, r * .7, r * 1.4, '#8fc4ff'); low.oval(x - r * .3, y - r * .6, r * .2, r * .4, WHITE)
        low.rect(0, .9, 1, 1, RED)
    if n == 'june':      # crescent moons all over
        def moons(a, c='#5b46c8'):
            for i in range(9):
                for j in range(4): x, y = (i + .5 * (j % 2)) / 9 + .03, j * .25 + .12; a.oval(x, y, .024, .05, WHITE); a.oval(x + .012, y - .012, .020, .042, c)
        torso = printed('#5b46c8', moons); low = Art('bottom', '#5b46c8', '#4a36b0'); moons(low)
    return torso, arm, low


def headgear(n):      # x runs around, y from the end (0) to the rim (1)
    if n == 'kip':      # the bowl from outside: water, bubbles and somebody who lives there
        a = Art('hat', '#9fe6f7', '#5fcbe8'); a.rect(0, .84, 1, .90, '#e9fcff'); random.seed(2)
        for _ in range(34): x, y, r = random.random(), random.uniform(.08, .8), random.uniform(.006, .016); a.oval(x, y, r, r * 2, '#e9fcff'); a.oval(x, y, r * .62, r * 1.24, '#7ad6ee')
        for x in (.17, .67): a.poly([(x - .035, .30), (x + .012, .34), (x + .012, .62), (x - .022, .66)], '#f3feff'); a.oval(x - .012, .75, .013, .03, '#f3feff')
        return a
    if n == 'coco':      # enamel pot
        a = Art('hat', '#f0323a', '#c81e2a'); a.rect(0, .90, 1, 1, IVORY); a.rect(0, 0, 1, .03, IVORY); [a.poly([(x, .34), (x + .012, .34), (x + .016, .78), (x + .004, .78)], '#ff8f8f') for x in (.36, .86)]
        [a.oval((i + .5) / 7, .56, .030, .125, IVORY) for i in range(7)]; [a.oval((i + .5) / 7, .56, .018, .075, '#f0323a') for i in range(7)]; return a
    if n == 'finn':      # the hood from the hairdresser's
        a = Art('hat', '#2cc4bc', '#119089'); a.rect(0, .87, 1, 1, WHITE); a.rect(0, .83, 1, .87, PINK); a.rect(0, .30, 1, .335, WHITE)
        for i in range(12):
            for j in range(3): a.oval((i + .5) / 12, .47 + j * .11, .024, .026, '#0a5f5a')
        return a
    if n == 'luna': a = Art('hat', '#d3dce8'); foil(a, 420, 5); a.rect(0, .86, 1, .89, '#7f8da5'); return a
    if n == 'bo':      # the drum of the washing machine
        a = Art('hat', WHITE, '#dfe6ee'); a.rect(0, .87, 1, 1, '#aab6c6'); a.rect(0, .10, 1, .13, '#2f86ea'); [a.oval((i + .5 * (j % 2)) / 22, .24 + .10 * j, .0075, .017, '#9aa8bb') for j in range(6) for i in range(23)]; return a
    if n == 'june':      # straw, as wide as the sky
        a = Art('hat', '#fff0c8', '#ffe2a0'); [a.rect(0, y, 1, y + .012, '#efc574') for y in np.arange(.03, 1, .055)]; [a.line([(x, .02), (x + .01, .98)], '#f6d48c', 1) for x in np.arange(0, 1, .02)]; a.rect(0, .93, 1, 1, PINK); return a
def cloth(n):
    if n == 'kip': return Art('cloth', '#c9f3fc', '#a5e6f6')      # inside the bowl
    if n == 'finn': a = Art('cloth', '#0d6e69'); [a.rect(0, y, 1, y + .05, '#0a5a55') for y in np.arange(0, 1, .12)]; return a
    if n == 'bo': return Art('cloth', '#7d8aa0', '#5c6880')
    return Art('cloth', SILVER)


def board(n):
    a = Art('deck', NAVY); random.seed(11)
    if n == 'kip':      # a solar panel. It powers nothing
        a = Art('deck', '#e8eef5')
        for i in range(4):
            for j in range(13):
                x, z = -.226 + .1135 * i, -.868 + .1365 * j; bar(a, x, z, x + .1035, z + .1265, '#1d46a8'); shape(a, [(x, z + .1265), (x, z + .05), (x + .07, z + .1265)], '#3468d8'); [bar(a, x + q, z, x + q + .004, z + .1265, '#9fc0ff') for q in (.033, .067)]
        return a
    if n == 'coco':      # an oven door. Dinner is still in it
        a = Art('deck', '#5a6378', '#454d60'); bar(a, -.285, .62, .285, .935, '#cfd8e4')
        for x, t in ((-.165, .4), (-.055, -.6), (.055, 1.2), (.165, 0)): dot(a, x, .80, .040, '#1c2030'); stroke(a, [(x, .80), (x + .028 * sin(t), .80 + .028 * cos(t))], .011, WHITE)
        shape(a, [(-.205, -.62), (.205, -.62), (.205, .40), (-.205, .40)], '#1c2030'); shape(a, [(-.180, -.595), (.180, -.595), (.180, .375), (-.180, .375)], '#ff9a2a'); a.soft(*place(0, -.1), .30, .18, '#ffe07a', .95)
        [bar(a, -.180, z, .180, z + .010, '#7a4320') for z in (-.36, -.02, .20)]
        dot(a, 0, -.20, .125, '#a5561c', .150); dot(a, 0, -.17, .110, '#c9742a', .120); [stroke(a, [(g * .085, -.27), (g * .150, -.10)], .055, '#b5651f') for g in (-1, 1)]; [dot(a, g * .155, -.075, .024, IVORY) for g in (-1, 1)]; dot(a, -.035, -.125, .035, '#eaa55a', .045)
        stroke(a, [(-.15, .10), (-.02, .34)], .026, '#ffe9bd'); stroke(a, [(-.10, .08), (-.045, .18)], .012, '#ffe9bd'); return a
    if n == 'finn':      # the flag that was here first. A wire keeps it stiff
        a = Art('deck', '#f4f8ff', '#dfe8f5'); [bar(a, -.285, z, .285, z + .105, PINK) for z in (-.80, -.59, -.38)]; bar(a, -.285, -.905, .285, -.86, NAVY); bar(a, -.285, -.17, .285, .935, '#2b3f8f')
        dot(a, 0, .42, .185, '#ffe07a'); dot(a, -.07, .50, .030, '#eab93e'); dot(a, .09, .34, .040, '#eab93e'); dot(a, .06, .53, .020, '#eab93e'); [dot(a, g * .055, .445, .019, NAVY, .028) for g in (-1, 1)]; stroke(a, [(-.07, .375), (-.03, .345), (.03, .345), (.07, .375)], .016, NAVY)
        words(a, 'FIRST', 0, .10, .40, .15, WHITE); words(a, '(ISH)', 0, -.06, .26, .085, '#ffd23c'); [star(a, *place(x, z), .045, WHITE, .31) for x, z in ((-.18, .76), (.18, .74), (-.19, .22), (.20, .24), (0, .78))]; return a
    if n == 'luna':      # one slice, freshly unwrapped
        a = Art('deck', '#ffa62b', '#ff9114')
        for x, z, r in ((-.10, .60, .070), (.12, .36, .095), (-.13, .12, .060), (.06, -.10, .050), (-.08, -.34, .105), (.15, -.52, .062), (-.12, -.70, .055), (.05, .80, .040)): dot(a, x, z, r, '#c95f06'); dot(a, x + .008, z - .010, r * .84, '#e57a10'); dot(a, x - r * .3, z + r * .62, r * .2, '#ffd08a')
        return a
    if n == 'bo':      # one wing of somebody's satellite
        a = Art('deck', '#c9d3df')
        for i in range(4):
            z = -.885 + .452 * i; bar(a, -.235, z, .235, z + .415, '#d98a12'); random.seed(i)
            for _ in range(26): x, y, r = random.uniform(-.21, .21), z + random.uniform(.03, .385), random.uniform(.02, .06); t = random.random() * tau; shape(a, [(max(-.235, min(.235, x + r * cos(t + q))), max(z, min(z + .415, y + r * sin(t + q)))) for q in (0, 2, 4.1)], random.choice(('#ffd45a', '#f2a81e', '#c97408', '#ffe79a')))
        bar(a, -.150, -.135, .150, .135, WHITE); words(a, 'NOT', 0, .080, .22, .075, RED); words(a, 'SPACE', 0, 0, .26, .070, NAVY); words(a, 'JUNK', 0, -.082, .24, .075, RED); return a
    if n == 'june':      # a beach towel, as hard as a door
        a = Art('deck', '#f2fbff', '#d6f1fd')
        for z, h, c in ((-.905, .06, ICE), (-.78, .20, '#5b46c8'), (-.50, .06, PINK), (-.36, .20, '#5b46c8'), (-.08, .06, PINK), (.62, .06, PINK), (.76, .13, '#5b46c8')): bar(a, -.285, z, .285, z + h, c)
        dot(a, 0, .31, .150, '#ffd23c'); [stroke(a, [(.18 * sin(t), .31 + .18 * cos(t)), (.225 * sin(t), .31 + .225 * cos(t))], .022, '#ffd23c') for t in np.arange(12) * tau / 12]; [dot(a, g * .055, .325, .032, NAVY) for g in (-1, 1)]; stroke(a, [(-.055, .345), (.055, .345)], .016, NAVY); stroke(a, [(-.05, .245), (0, .225), (.05, .245)], .014, NAVY)
        for _ in range(60): x, z, r = random.uniform(-.27, .27), random.uniform(-.88, .9), random.uniform(.006, .018); stroke(a, [(x - r, z), (x + r, z)], .003, WHITE); stroke(a, [(x, z - r), (x, z + r)], .003, WHITE); stroke(a, [(x - r * .7, z - r * .7), (x + r * .7, z + r * .7)], .003, WHITE)
        return a


def art(n):
    A = {} if n == 'kip' else C.art(n)
    if n != 'kip': t, a, l = clothes(n); A['torso'], A['arm'], A['bottom'] = t.done(1.4), a.done(.9), l.done(1.4)
    A['hat'], A['lens'], A['cloth'], A['deck'] = headgear(n).done(.8), Art('lens', '#12386a', '#7fd4ff').done(.3), cloth(n).done(.8), board(n).done(1.0)
    if n == 'kip': [A.__setitem__(k, Art(k, {'white': '#fff8e9', 'lash': INK, 'metal': '#ffbf44', 'dark': '#14101c'}.get(k) or C.P[n][k]).done(.8)) for k in SWATCH]
    return A


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); shiny = dict(kip=('hat', 'cloth', 'deck'), coco=('hat',), finn=('hat',), luna=('hat', 'torso', 'arm', 'bottom'), bo=('hat', 'band'), june=('deck',))
    kip, orm = Image.open(os.path.join(layout.CROWD, 'maps', 'surfer-base.png')).convert('RGB'), Image.open(C.KIP + '/surfer-orm.png').convert('RGB'); M = Image.new('RGB', (SIZE, SIZE), '#553440'); O = Image.new('RGB', (SIZE, SIZE), (255, 140, 0)); M.paste(kip, (0, 0)); O.paste(orm, (0, 0))
    for n in LOOKS:
        X_, Y_ = TILE[n]
        for k, im in art(n).items():
            x, y, w, h = RECT[k]; e = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); r = .62 if n == 'coco' and k in ('hair', 'root') else .25 if k in shiny[n] else ROUGH.get(k, .55); M.paste(Image.fromarray(e), (X_ + x, Y_ + y)); O.paste((255, round(255 * r), 164 if k == 'metal' or n == 'luna' and k in shiny[n] else 0), (X_ + x, Y_ + y, X_ + x + w, Y_ + y + h))
    M.save(OUT + '/surfer-moon-color.png'); O.resize((SIZE // 2,) * 2, Image.Resampling.NEAREST).save(OUT + '/surfer-moon-orm.png'); assert np.array_equal(np.asarray(M)[:2048, :2048], np.asarray(kip)); print('PAINTED')
