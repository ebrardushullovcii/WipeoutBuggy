"""Rush Hour: a city where nobody has moved since 1987. python3 city.py [names] builds all or only some, and sheet.py takes pictures of them."""
import sys
from kit import *
NIGHT = False
CREAM, CORAL, TEAL, GOLD, VIOLET, PINK, NAVY, MINT, WOOD, DARK, RED, SKY = 'fff0d2', 'ff6b5e', '23b3a8', 'ffbf2f', '8a63e0', 'ff9ec2', '28335f', 'a5ead0', 'b5713c', '3a3f52', 'e23b3f', '6cc4f5'
STONE, ROAD, GLASS, LIT, LEAF, LEAF2, CHROME = 'd9d2c8', '5a5f70', '4f7fa8', 'ffe2a0', '4fae52', '7fcf58', 'dde4ee'
WALLS = ('ff9d7e', 'ffd070', '8fd9c8', 'f7a8c8', '9fc4f2', 'c9b0f0', 'f6e3bd')
MODELS = {}
def model(f): MODELS[f.__name__] = f; return f
def around(r, n, z, start=0.): return [(r * cos(tau * i / n + start), r * sin(tau * i / n + start), z) for i in range(n)]


def board(m, words, w, h, at, col=NAVY, ink=CREAM, edge=CREAM, rot=(0, 0, 0), size=None, mat='matt'):
    m.push(at, rot); m.box((w, .3, h), col=edge, bevel=.1); m.box((w - .34, .36, h - .34), col=col, bevel=.07); m.text(words, size or h * .56, (0, -.21, 0), col=ink, mat=mat, wide=w * .84, depth=.1); return m.pop()


def window(m, w, h, at, rot=(0, 0, 0), col=GLASS, frame=CREAM, sill=True, lit=False, shut=0.):
    """shut pulls a blind down. A house with two of them half shut looks tired."""
    m.push(at, rot); m.box((w + .34, .22, h + .34), col=frame, bevel=.07); m.box((w, .2, h), (0, -.06, 0), col=LIT if lit else col, mat='glow' if lit else 'shine', bevel=.03)
    if not lit: m.add([(-w * .3, -.17, -h * .36), (-w * .12, -.17, -h * .36), (w * .2, -.17, h * .36), (w * .02, -.17, h * .36)], [(0, 1, 2, 3)], 'b9dcf2')
    if shut: m.box((w, .1, h * shut), (0, -.17, h * (1 - shut) / 2), col='f4dfae', bevel=.03); m.box((w, .16, .1), (0, -.18, h * (.5 - shut)), col=GOLD, bevel=.03)
    if sill: m.box((w + .6, .5, .2), (0, -.16, -h / 2 - .2), col=frame, bevel=.07)
    return m.pop()


def awning(m, w, d, at, cols, n=6, h=.8, rot=(0, 0, 0)):
    m.push(at, rot); k = w / n
    for i in range(n): x = -w / 2 + k * (i + .5); m.add([(x - k / 2, 0, h), (x + k / 2, 0, h), (x + k / 2, -d, 0), (x - k / 2, -d, 0), (x - k / 2, 0, h - .14), (x + k / 2, 0, h - .14), (x + k / 2, -d, -.14), (x - k / 2, -d, -.14)], [(3, 2, 1, 0), (4, 5, 6, 7), (7, 6, 2, 3), (5, 4, 0, 1), (4, 7, 3, 0), (6, 5, 1, 2)], cols[i % 2]); m.disc(k / 2, .12, (x, -d, -.08), col=cols[i % 2], seg=10)
    return m.pop()


def house(name, w, d, floors, wall, trim, shop, cols, roof='flat', each=3.4, lid=None, windows=3, extra=None):
    """Every house is a bit wider on top and has a face if you look at it long enough."""
    m = Model(name); base = 4.4; H = base + floors * each
    m.box((w * .97, d * .97, base), (0, 0, base / 2), col=mixed(wall, '5a3a5a', .28), bevel=.25); m.box((w, d, H - base), (0, 0, (H + base) / 2), col=wall, bevel=.3, taper=1.05); m.box((w + .7, d + .7, .5), (0, 0, base + .1), col=trim, bevel=.15); m.box((w * 1.05 + .9, d * 1.05 + .9, .8), (0, 0, H + .1), col=trim, bevel=.2)
    for f in range(floors):
        z = base + each * (f + .52); grow = 1 + .05 * (z - base) / max(H - base, 1)
        for side, (n, span, off) in enumerate(((windows, w, d), (max(2, int(d / 4)), d, w), (windows, w, d), (max(2, int(d / 4)), d, w))):
            for i in range(n):
                x = (i - (n - 1) / 2) * span / n; m.push(rot=(0, 0, side * 90)); window(m, span / n * .52, each * .52, (x * grow, -off / 2 * grow - .02, z), lit=(i * 7 + f * 5 + side * 3) % 6 == 0, shut=(0, .5, 0, .3)[(i + f * 2 + side) % 4] if lid is None else lid, frame=CREAM); m.pop()
    m.box((w * .6, .3, 2.5), (-w * .12, -d * .485, 1.75), col=CREAM, bevel=.1); m.box((w * .6 - .4, .34, 2.1), (-w * .12, -d * .485 - .02, 1.75), col=GLASS, mat='shine', bevel=.05); m.box((1.7, .34, 3.), (w * .34, -d * .485, 1.5), col=cols[0], bevel=.1); m.ball(.13, (w * .34 - .55, -d * .485 - .25, 1.5), GOLD, 'shine', 8, 6)
    awning(m, w * .9, 1.5, (0, -d * .485, 3.2), (cols[0], CREAM), 8); board(m, shop, w * .84, 1.25, (0, -d / 2 - .45, 4.95), col=cols[1])
    if roof == 'tank': m.cyl(1.5, 2.4, (w * .2, d * .1, H + 2), col=WOOD, seg=14); m.lathe([(1.75, 0), (0, 1.3)], cols[0], seg=14, at=(w * .2, d * .1, H + 4.4)); [m.cyl(.14, 1.8, (w * .2 + x, d * .1 + y, H + .4), col=DARK, seg=6) for x in (-1, 1) for y in (-1, 1)]
    if roof == 'gable': m.add([(-w * .53, -d * .53, 0), (w * .53, -d * .53, 0), (w * .53, d * .53, 0), (-w * .53, d * .53, 0), (-w * .53, 0, 3.4), (w * .53, 0, 3.4)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], cols[1], at=(0, 0, H + .45)); m.box((1.1, 1.1, 2.4), (w * .25, d * .2, H + 2.6), col='c96a50', bevel=.1)
    if roof == 'garden': [m.ball(1.1, (x * w * .28, y * d * .2, H + 1.1), (LEAF, LEAF2)[(x + y) % 2], seg=12, rings=8, scale=(1.1, 1, .8)) for x in (-1, 0, 1) for y in (-1, 1)]; m.box((1.9, .3, 1.4), (0, -d * .3, H + 1.2), (18, 0, 0), CORAL, bevel=.1)
    if roof == 'dish': m.cyl(.16, 2., (-w * .2, 0, H + .4), col=DARK, seg=8); m.push((-w * .2, -.2, H + 2.6), (48, 0, 20)); m.lathe([(0, 0), (.9, .16), (1.5, .55), (1.45, .62), (0, .1)], CREAM, seg=18); m.cyl(.05, 1.1, (0, 0, .1), col=DARK, seg=6); m.ball(.14, (0, 0, 1.2), RED, 'shine', 8, 6); m.pop()
    if extra: extra(m, H)
    return m

@model
def HouseLaundry(): return house('HouseLaundry', 11, 10, 3, WALLS[4], CREAM, 'LOST SOCKS', (TEAL, NAVY), 'tank')
@model
def HousePizza(): return house('HousePizza', 12, 10, 2, WALLS[1], CREAM, 'COLD PIZZA', (RED, RED), 'gable')
@model
def HouseBooks(): return house('HouseBooks', 9.5, 9, 4, WALLS[3], CREAM, 'WAITING ROOM', (VIOLET, VIOLET), 'garden', windows=2)
@model
def HouseBarber(): return house('HouseBarber', 9, 9, 2, WALLS[2], CREAM, 'BAD HAIR', (CORAL, TEAL), 'dish', windows=2)
@model
def HouseBank(): return house('HouseBank', 13, 11, 3, WALLS[6], WALLS[0], 'BACK SOON', (NAVY, NAVY), 'dish', windows=4)
@model
def HousePink(): return house('HousePink', 10, 10, 5, WALLS[0], CREAM, 'NO PARKING', (GOLD, RED), 'tank', windows=2)


def wheel(m, r, w, at): m.push(at, (0, 90, 0)); m.cyl(r, w, (0, 0, -w / 2), col='2b2d38', seg=16, bevel=r * .18); m.cyl(r * .52, w + .08, (0, 0, -w / 2 - .04), col=CHROME, mat='shine', seg=12); m.pop()


def car(m, col, roof=None, long=4.6, tall=1.45, taxi=False, asleep=True, age=0):
    """Round and a bit too small for its wheels. It has been standing here for so long that it has grown a face."""
    y = long / 2; roof = roof or col; m.box((2.2, long, .95), (0, 0, .92), col=col, mat='shine', bevel=.34); m.box((1.9, long * .52, tall * .8), (0, .18, 1.35 + tall * .3), col=roof, mat='shine', bevel=.36, taper=.84); m.box((2.34, long * .98, .24), (0, 0, .62), col=CHROME, mat='shine', bevel=.1)
    m.box((1.5, .12, .62), (0, .18 - long * .245, 1.86), (-14, 0, 0), GLASS, 'shine', bevel=.05); m.box((1.5, .12, .6), (0, .18 + long * .245, 1.86), (14, 0, 0), GLASS, 'shine', bevel=.05); [m.box((.1, long * .36, .56), (x * .86, .18, 1.86), (0, x * 8, 0), GLASS, 'shine', bevel=.04) for x in (-1, 1)]
    for x in (-1, 1):
        for s in (-1, 1): wheel(m, .5, .46, (x * 1.0, s * y * .6, .5))
        m.push((x * .68, -y - .02, 1.08)); m.eye(.3, (0, 0, 0), lid=mixed(col, '40304a', .25), lidded=1.2 if asleep else .9, look=(0, -.2)); m.pop(); m.ball(.14, (x * .8, y + .02, 1.05), RED, 'glow', 8, 5)
    m.box((1.1, .16, .2), (0, -y - .04, .78), col=DARK, bevel=.06); m.box((.7, .1, .24), (0, y + .05, .8), col=CREAM, bevel=.04)
    if taxi: m.box((1.1, .44, .36), (0, .1, 1.45 + tall * .74), col=CREAM, bevel=.1); m.text('TAXI', .3, (0, -.14, 1.45 + tall * .74), col=DARK); [m.box((.05, .24, .2), (x * 1.11, -y * .8 + i * .48, 1.02 + .1 * (i % 2)), col=DARK, bevel=.0) for x in (-1, 1) for i in range(8)]
    if age == 1: m.lathe([(.5, 0), (.72, .22), (.62, .34), (.3, .16), (0, .14)], '9a6b3c', seg=12, at=(.2, .2, 1.4 + tall * .7)); m.ball(.24, (.2, .2, 1.86 + tall * .7), 'c9d2dc', seg=10, rings=7, scale=(1, 1.3, .9)); m.ball(.15, (.2, -.1, 2.12 + tall * .7), 'aab6c6', seg=8, rings=6); m.ball(.06, (.2, -.26, 2.1 + tall * .7), GOLD, seg=6, rings=4)
    if age == 2: [m.ball(.5 + .1 * (i % 2), (-.55 + .5 * i, .7 - .5 * (i % 2), 1.5 + tall * .66), (LEAF, LEAF2)[i % 2], seg=10, rings=6, scale=(1, 1, .62)) for i in range(3)]; [m.ball(.13, (-.6 + .32 * i, .25, 1.95 + tall * .66), (PINK, GOLD, CREAM)[i % 3], seg=6, rings=5) for i in range(4)]
    if age == 3: m.box((1.5, 1.2, .5), (0, .2, 1.6 + tall * .7), col=WOOD, bevel=.1); m.box((1., .8, .4), (.1, .15, 2.05 + tall * .7), (0, 0, 14), CORAL, bevel=.1); m.tube([(-.75, .2, 1.3 + tall * .7), (0, .2, 2.32 + tall * .7), (.75, .2, 1.3 + tall * .7)], .05, CREAM, seg=5)
    return m
@model
def CarRed(): return car(Model('CarRed'), RED, CREAM, age=1)
@model
def CarBlue(): return car(Model('CarBlue'), SKY, CREAM, age=2)
@model
def CarMint(): return car(Model('CarMint'), TEAL, MINT, 4.2, age=3)
@model
def CarPink(): return car(Model('CarPink'), PINK, 'ffd3e4', 5., asleep=True)
@model
def Taxi(): return car(Model('Taxi'), GOLD, GOLD, 4.9, taxi=True)
@model
def TaxiAwake(): return car(Model('TaxiAwake'), GOLD, GOLD, 4.9, taxi=True, asleep=False)


@model
def Bus():
    """Line 87. The next one comes in forty years."""
    m = Model('Bus'); m.box((3., 10.5, 3.), (0, 0, 2.2), col=CORAL, mat='shine', bevel=.45); m.box((3.06, 10.3, .5), (0, 0, 1.6), col=CREAM, mat='shine', bevel=.12); m.box((2.8, 9.8, .3), (0, 0, 3.72), col=CREAM, mat='shine', bevel=.12)
    for x in (-1, 1):
        for i in range(5): m.box((.12, 1.45, 1.15), (x * 1.49, -3.7 + i * 1.85, 2.75), col=GLASS, mat='shine', bevel=.05)
        for y in (-3.2, 3.2): wheel(m, .66, .5, (x * 1.35, y, .66))
        m.push((x * .85, -5.22, 1.55)); m.eye(.38, (0, 0, 0), lid='c94a42', lidded=1.2, look=(0, -.2)); m.pop()
    m.box((2.5, .12, 1.15), (0, -5.24, 2.72), col=GLASS, mat='shine', bevel=.05); board(m, '87 LATER', 2.3, .6, (0, -5.3, 3.62), col=DARK, ink='ffd257', edge=DARK, mat='neon'); m.box((1.4, .2, .22), (0, -5.28, .95), col=DARK, bevel=.07); [m.ball(.34, (x * .9, .6 * y, 4.), LEAF, seg=10, rings=6, scale=(1, 1, .7)) for x in (-1, 1) for y in (-4, 1)]; return m


# ---------------------------------------------------------------- sights
@model
def Hall_tower():
    """The town hall. Its clock has been five minutes late since 1987 and tries to catch up. The hands are Hall_hands, about the clock's middle 23 m up."""
    m = Model('Hall_tower'); m.box((18, 13, .8), (0, 0, .4), col=STONE, bevel=.2); m.box((16, 11.4, .8), (0, 0, 1.1), col=STONE, bevel=.2); m.box((14, 9.6, 9), (0, .3, 6), col=WALLS[6], bevel=.4)
    for i in range(6): x = -5.5 + i * 2.2; m.cyl(.62, 7.4, (x, -5.2, 1.5), col='fffaf0', seg=14, r2=.52); m.box((1.6, 1.6, .5), (x, -5.2, 9), col=CREAM, bevel=.12)
    m.box((15.2, 11.8, 1.1), (0, -.2, 9.8), col=CREAM, bevel=.25); m.add([(-7.7, -6.2, 0), (7.7, -6.2, 0), (0, -6.2, 3.6), (-7.7, 5.6, 0), (7.7, 5.6, 0), (0, 5.6, 3.6)], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5)], TEAL, at=(0, 0, 10.3)); m.text('CITY HALL', 1.15, (0, -6.28, 11.5), col=CREAM, wide=7.5); m.text('PLEASE WAIT', .8, (0, -6.15, 9.8), col=NAVY, wide=11)
    m.box((3, .4, 5.2), (0, -4.6, 4), col=WOOD, bevel=.15); m.box((.14, .5, 5), (0, -4.62, 4), col=DARK, bevel=.04)
    m.box((6.6, 6.6, 14), (0, .6, 19), col=WALLS[6], bevel=.4, taper=1.06); m.box((8, 8, .9), (0, .6, 26.2), col=CREAM, bevel=.25); m.push((0, .6, 26.6)); m.lathe([(4.1, 0), (4.3, .5), (3.6, 2.4), (2, 4.4), (.6, 6.4), (0, 6.6)], lambda j, i: (TEAL, '1c958c')[i % 2], seg=16); m.cyl(.14, 2.6, (0, 0, 6.4), col=GOLD, mat='metal', seg=8); m.ball(.4, (0, 0, 9.1), GOLD, 'shine', 12, 8); m.pop()
    for side in range(4):
        m.push((0, .6, 0), (0, 0, side * 90)); m.disc(2.9, .5, (0, -3.5, 22.4), col='fff6df', side=GOLD, seg=32); m.ring(2.9, .24, (0, -3.74, 22.4), (90, 0, 0), GOLD, seg=32); [m.box((.16, .12, .5 if k % 3 else .8), (2.35 * sin(tau * k / 12), -3.78, 22.4 + 2.35 * cos(tau * k / 12)), (0, degrees(tau * k / 12), 0), NAVY, bevel=.03) for k in range(12)]; m.pop()
        m.push((0, .6, 0), (0, 0, side * 90)); [window(m, 1.2, 2, (x, -3.36, 15.6), shut=.5) for x in (-1.5, 1.5)]; m.pop()
    for x in (-1, 1): m.eye(.52, (x * .95, -3.15, 23.1), lid='f3cf9a', lidded=1.14); window(m, 1.9, 2.6, (x * 4.6, -4.56, 5.2), shut=.4)
    m.push((0, -3.2, 21.35), (0, 0, 0)); m.tube([(.75 * cos(radians(a)), 0, .34 * sin(radians(a))) for a in range(200, 341, 20)], .1, NAVY, seg=6); m.pop(); return m
@model
def Hall_hands():
    m = Model('Hall_hands'); m.push((0, -3.36, 0)); m.box((.3, .14, 2.2), (0, -.02, .9), col=RED, mat='shine', bevel=.06); m.box((.42, .14, 1.5), (.55, .06, -.1), (0, 100, 0), NAVY, 'shine', bevel=.06); m.ball(.3, (0, -.05, 0), GOLD, 'shine', 12, 8); m.pop(); return m


@model
def Donut_diner():
    """Hole Foods was taken. The donut on the roof is Donut_big."""
    m = Model('Donut_diner'); m.box((15, 11, .5), (0, 0, .25), col=STONE, bevel=.15); m.box((13, 8.6, 4.4), (0, .4, 2.6), col=CREAM, mat='shine', bevel=.9); m.box((13.3, 8.9, .7), (0, .4, 1.3), col=CORAL, mat='shine', bevel=.25); m.box((13.3, 8.9, .36), (0, .4, 4.2), col=TEAL, mat='shine', bevel=.15); m.box((11, .3, 1.9), (0, -3.94, 2.75), col=GLASS, mat='shine', bevel=.1); [m.box((.24, .4, 2), (x, -3.95, 2.75), col=CREAM, bevel=.06) for x in (-3.6, 0, 3.6)]
    m.box((2., .4, 3.3), (5., -3.96, 2.2), col=CORAL, mat='shine', bevel=.1); m.disc(.42, .2, (5., -4.2, 2.9), col=GLASS, mat='shine'); board(m, 'HOLE SALE', 9.6, 1.7, (-.6, -4.3, 5.6), col=NAVY, ink='ffb4d2', edge=GOLD, mat='neon'); m.cyl(1.1, 1.6, (0, .6, 4.7), col=GOLD, mat='shine', seg=16); m.cyl(.5, 2.4, (0, .6, 5.8), col=CHROME, mat='metal', seg=12)
    for x in (-5.4, -2.4, .6): m.cyl(.1, .9, (x, -5., .5), col=CHROME, mat='metal', seg=8); m.cyl(.48, .26, (x, -5., 1.35), col=CORAL, mat='shine', seg=14)
    return m
@model
def Donut_big():
    """Its middle is where it turns."""
    m = Model('Donut_big'); m.ring(4., 2.05, col='e0a055', rot=(90, 0, 0), seg=36, sides=14)
    m.push(rot=(90, 0, 0)); m.lathe([(2.0, .72), (2.5, 1.55), (3.3, 2.05), (4., 2.2), (4.8, 2.05), (5.5, 1.5), (5.95, .7)], PINK, 'shine', seg=36); m.pop(); m.push(rot=(-90, 0, 0)); m.lathe([(2.0, .72), (2.5, 1.55), (3.3, 2.05), (4., 2.2), (4.8, 2.05), (5.5, 1.5), (5.95, .7)], PINK, 'shine', seg=36); m.pop(); rnd = random.Random(4)
    for s in (-1, 1):
        for i in range(46): a, r = rnd.uniform(0, tau), rnd.uniform(2.7, 5.3); y = 2.05 * sqrt_(1 - ((r - 4) / 2.15) ** 2) + .12; m.box((.62, .2, .2), (r * cos(a), -s * y, r * sin(a)), (0, rnd.uniform(0, 180), 0), (GOLD, SKY, MINT, 'ffffff', VIOLET, CORAL)[i % 6], 'shine', bevel=.08)
    return m
def sqrt_(x): return math.sqrt(max(x, 0.))


def parked(m, col):
    """A car that is only ever seen from far away."""
    m.box((2.2, 4.2, .9), (0, 0, .9), col=col, mat='shine', bevel=.3); m.box((1.8, 2.2, 1.), (0, .2, 1.75), col=GLASS, mat='shine', bevel=.3, taper=.84); m.box((1.6, 1.9, .2), (0, .2, 2.25), col=col, mat='shine', bevel=.08); [m.cyl(.48, 2.3, (-1.15, y, .48), (0, 90, 0), '2b2d38', seg=10) for y in (-1.3, 1.3)]; [m.ball(.26, (x * .65, -2.08, 1.05), 'fff6df', 'shine', 8, 6) for x in (-1, 1)]


@model
def Parking_tower():
    """Park yourself: nine floors of cars that nobody has found again. The lift is Parking_lift."""
    m = Model('Parking_tower'); cols = (RED, SKY, GOLD, TEAL, PINK, VIOLET)
    m.box((17, 11, .5), (0, 0, .25), col=STONE, bevel=.15)
    for f in range(8):
        z = 4.2 + f * 3.4; m.box((16, 10, .6), (0, 0, z), col=CREAM if f % 2 else MINT, bevel=.18); m.box((16.2, .3, .9), (0, -5., z + .6), col=(CORAL, TEAL)[f % 2], bevel=.1); m.box((16.2, .3, .9), (0, 5., z + .6), col=(CORAL, TEAL)[f % 2], bevel=.1)
        for i, x in enumerate((-6.2, -3.5, 3.5, 6.2)):
            if (i + f * 3) % 5: m.push((x, .4 - (i + f) % 2 * .8, z + .3), (0, 0, (0, 180)[(i + f) % 2])); parked(m, cols[(i * 5 + f) % 6]); m.pop()
    for x in (-7.5, -2., 2., 7.5):
        for y in (-4.3, 4.3): m.box((.7, .7, 28.2), (x, y, 14.3), col='b9b4c4', bevel=.12)
    m.box((4.6, .5, 4.6), (0, -5.2, 31.2), col=NAVY, bevel=.25); m.text('P', 3.8, (0, -5.5, 31.2), col='fff2c9', mat='neon'); m.box((5.2, .4, 5.2), (0, -5.1, 31.2), col=SKY, bevel=.25); board(m, 'FULL SINCE 1987', 9.5, 1.5, (0, -5.6, 3.1), col=RED, ink='fff2c9', mat='neon'); m.box((4.4, 9.6, .6), (0, 0, 29.2), col=DARK, bevel=.15); return m
@model
def Parking_lift():
    m = Model('Parking_lift'); m.box((3.2, 6, .4), (0, 0, .2), col=GOLD, bevel=.1); m.push((0, 0, .4)); car(m, GOLD, GOLD, 4.9, taxi=True, asleep=False); m.pop(); [m.cyl(.07, 3.6, (x * 1.5, y * 2.8, .3), col=DARK, seg=6) for x in (-1, 1) for y in (-1, 1)]; m.box((3.3, 6.1, .3), (0, 0, 4), col=GOLD, bevel=.1); return m


@model
def Statue():
    """To the first man who found a parking space. He never left it again."""
    m = Model('Statue'); g = '6fc2a4'; m.lathe([(7.4, 0), (7.6, .9), (7., 1.1), (6.8, .5), (0, .5)], STONE, seg=32); m.lathe([(6.8, .74), (0, .74)], '58c8f0', 'shine', seg=32); m.box((5., 7.4, 3.4), (0, 0, 2.2), col=STONE, bevel=.3); m.box((5.6, 8., .5), (0, 0, 4.), col=CREAM, bevel=.15); board(m, 'HE FOUND ONE', 4.4, 1., (0, -3.8, 2.6), col=NAVY, ink=GOLD)
    m.push((0, 0, 4.2), scale=1.25); car(m, g, '84d2b6', 4.8, 1.2, asleep=True); m.push((.0, .2, 3.)); m.lathe([(.62, -.9), (.75, -.3), (.55, .5), (.25, .8)], g, 'shine', seg=14); m.ball(.52, (0, -.05, 1.25), '84d2b6', 'shine', 16, 10); m.cyl(.62, .12, (0, -.05, 1.52), col=g, mat='shine', seg=14); m.cyl(.4, .5, (0, -.05, 1.6), col=g, mat='shine', seg=14); m.tube([(.55, 0, .3), (1.15, -.3, .9), (1.2, -.5, 1.9)], .17, g, 'shine', 8); m.box((.3, .1, .6), (1.2, -.5, 2.4), (0, 0, 20), GOLD, 'shine', bevel=.04); m.tube([(-.55, 0, .3), (-.95, -.3, -.2), (-.5, -.6, -.3)], .17, g, 'shine', 8); m.pop(); m.pop()
    for i in range(3): a = i * 2.1 + .4; m.ball(.3, (7.2 * cos(a), 7.2 * sin(a), 1.35), 'aab6c6', seg=10, rings=7, scale=(1, 1.35, .9), rot=(0, 0, degrees(a))); m.ball(.18, (6.9 * cos(a), 6.9 * sin(a), 1.68), '8a97ac', seg=8, rings=6)
    return m


# ---------------------------------------------------------------- giants, far behind the road
def tower(name, w, h, wall, trim, crown, seed, sleepy=True):
    m = Model(name); rnd = random.Random(seed); z = 0.
    for i, (s, t) in enumerate(((1., .5), (.8, .32), (.58, .18))):
        W, T = w * s, h * t; m.box((W, W * .9, T), (0, 0, z + T / 2), col=mixed(wall, CREAM, i * .16), bevel=.8, taper=.96); m.box((W + 1.4, W * .9 + 1.4, 1.2), (0, 0, z + T), col=trim, bevel=.3); n = int(W / 4.4)
        for f in range(int(T / 4.4)):
            for side in range(4):
                m.push(rot=(0, 0, side * 90)); off = (W * .9 if side % 2 == 0 else W) / 2 * (1 - .04 * (f * 4.4 + 3) / T)
                for k in range(n):
                    x = (k - (n - 1) / 2) * W * .88 / n * (.9 if side % 2 else 1)
                    if sleepy and i == 0 and side == 0 and h * .28 < f * 4.4 < h * .42: continue
                    lit = rnd.random() < .22; m.box((W / n * .5, .3, 2.5), (x, -off - .02, z + 3 + f * 4.4), col=LIT if lit else GLASS, mat='glow' if lit else 'shine', bevel=.1)
                m.pop()
        z += T
    if sleepy:
        y = -w * .9 / 2 * .97
        for x in (-1, 1): m.eye(w * .13, (x * w * .2, y + w * .04, h * .37), lid=mixed(wall, '5a3a5a', .25), lidded=1.2)
        m.push((0, y - .2, h * .285)); m.tube([(w * .11 * cos(radians(a)), 0, w * .05 * sin(radians(a))) for a in range(200, 341, 20)], .45, DARK, seg=6); m.pop()
    crown(m, z); return m
@model
def Sky_coral(): return tower('Sky_coral', 30, 120, WALLS[0], CREAM, lambda m, z: (m.cyl(.7, 20, (0, 0, z), col=CHROME, mat='metal', seg=8, r2=.2), m.ball(1.4, (0, 0, z + 20.5), RED, 'glow', 12, 8)), 1)
@model
def Sky_mint(): return tower('Sky_mint', 26, 96, WALLS[2], CREAM, lambda m, z: (m.lathe([(9, 0), (8, 5), (4, 9), (0, 11)], TEAL, seg=16, at=(0, 0, z)), m.cyl(.4, 7, (0, 0, z + 10), col=GOLD, mat='metal', seg=8)), 2)
@model
def Sky_violet(): return tower('Sky_violet', 34, 84, WALLS[5], CREAM, lambda m, z: (board(m, 'LATER', 20, 7, (0, -6, z + 4.6), col=NAVY, ink='ffb4d2', edge=GOLD, mat='neon'), [m.cyl(.3, 4, (x, -5.5, z - .4), col=DARK, seg=6) for x in (-6, 6)]), 3)
@model
def Blimp():
    """A hot dog with an engine. It has been circling for a place to land."""
    m = Model('Blimp'); P = [(0, y, 3.5 * (y / 22) ** 2) for y in np.linspace(-22, 22, 13)]; R = [2.6, 5., 6.2, 6.7, 6.9, 7., 7., 7., 6.9, 6.7, 6.2, 5., 2.6]; m.push(scale=(1.25, 1, .8)); m.tube(P, R, 'e5a65c', 'matt', 18); m.pop()
    m.tube([(0, y, 3.4 + 3.5 * (y / 22) ** 2) for y in np.linspace(-25, 25, 15)], [1.6, 3.1, 3.9] + [4.1] * 9 + [3.9, 3.1, 1.6], 'd9503f', 'shine', 16); m.tube([(1.9 * sin(y * .62), y, 7.5 + 3.5 * (y / 22) ** 2) for y in np.linspace(-22, 22, 44)], .7, GOLD, 'shine', 8)
    m.box((4, 9, 2.6), (0, -1, -6.6), col=CREAM, mat='shine', bevel=.8); [m.box((.2, 1.5, 1.1), (x * 2.02, -3.6 + i * 2.4, -6.3), col=GLASS, mat='shine', bevel=.06) for x in (-1, 1) for i in range(3)]
    for x in (-1, 1): m.eye(1.35, (x * 1.9, -24.6, 8.6), lid='a93a30', lidded=1.08); m.box((.5, 5, 5), (x * 6.2, 20, 5), (0, x * -24, 0), TEAL, bevel=.2); board(m, 'STILL HOT', 20, 4, (x * 8.9, 0, 0), col=RED, rot=(0, 0, x * 90), ink='fff2c9')
    return m


# ---------------------------------------------------------------- along the street
@model
def TrafficLight():
    m = Model('TrafficLight'); m.cyl(.3, .4, (0, 0, 0), col=DARK, seg=12); m.cyl(.13, 5.4, (0, 0, .2), col=DARK, seg=10); m.box((1.1, .9, 2.9), (0, 0, 6.2), col=GOLD, mat='shine', bevel=.2)
    for i, c in enumerate(('ff3b30', '5a4a1e', '1f4a30')): z = 7.1 - i * .9; m.disc(.34, .1, (0, -.47, z), col=c, mat='glow' if i == 0 else 'shine', seg=16); m.box((.9, .5, .1), (0, -.62, z + .4), (8, 0, 0), DARK, bevel=.04)
    return m
def signal(name, lit):
    m = Model(name); m.box((1.9, 1.4, 4.6), (0, 0, 0), col=GOLD, mat='shine', bevel=.35); m.box((2.5, .3, 5.2), (0, .5, 0), col=DARK, bevel=.3); m.cyl(.1, 30, (0, 0, 2.2), col=DARK, seg=6)
    for i, (on, off) in enumerate((('ff2a20', '4a1a1c'), ('ffb020', '4a3a1a'), ('2fff7a', '17402a'))):
        z = 1.45 - i * 1.45; m.disc(.6, .14, (0, -.74, z), col=on if i == lit else off, mat='glow' if i == lit else 'shine', seg=20); m.box((1.5, .8, .14), (0, -.95, z + .66), (8, 0, 0), DARK, bevel=.05)
    return m
@model
def Signal_red(): return signal('Signal_red', 0)
@model
def Signal_green(): return signal('Signal_green', 2)
@model
def Hydrant():
    m = Model('Hydrant'); m.cyl(.62, .24, col='b92a35', mat='shine', seg=14); m.lathe([(.42, .2), (.42, 1.25), (.52, 1.3), (.52, 1.45), (.4, 1.75), (.12, 1.95), (.12, 2.1), (0, 2.12)], RED, 'shine', seg=14); [m.cyl(.22, .36, (x * .36, 0, 1.0), (0, x * 90, 0), GOLD, 'shine', 10) for x in (-1, 1)]; m.cyl(.26, .3, (0, -.34, .95), (90, 0, 0), GOLD, 'shine', 10); [m.eye(.13, (x * .17, -.4, 1.5)) for x in (-1, 1)]; return m
@model
def Meter():
    m = Model('Meter'); m.cyl(.09, 1.9, col=DARK, seg=8); m.cyl(.26, .14, col=DARK, seg=10); m.box((.72, .5, .9), (0, 0, 2.25), col='8fa0b8', mat='shine', bevel=.2); m.ball(.36, (0, 0, 2.7), '8fa0b8', 'shine', 12, 7, scale=(1, .7, .8)); m.disc(.26, .08, (0, -.27, 2.5), col='fff6df', seg=14); m.box((.05, .05, .22), (0, -.33, 2.56), (0, 40, 0), RED, bevel=0); m.box((.34, .06, .1), (0, -.27, 2.05), col=DARK, bevel=.02); return m
@model
def Mailbox():
    m = Model('Mailbox'); [m.cyl(.1, .5, (x * .5, y * .36, 0), col=DARK, seg=6) for x in (-1, 1) for y in (-1, 1)]; m.box((1.5, 1.2, 1.5), (0, 0, 1.15), col='3f6fd8', mat='shine', bevel=.12); m.push((0, 0, 1.85), (0, 90, 0)); m.cyl(.6, 1.5, (0, 0, -.75), col='3f6fd8', mat='shine', seg=18, bevel=.08); m.pop(); m.box((1.1, .16, .3), (0, -.58, 1.95), (-20, 0, 0), DARK, bevel=.05); m.text('FULL', .36, (0, -.63, 1.3), col=CREAM); [m.box((.5, .04, .34), (x, -.72, 2.02 + .05 * i), (-50, 0, r), 'fffaf0', bevel=0) for i, (x, r) in enumerate(((-.28, 12), (.1, -18), (.36, 30)))]; return m
@model
def NewsBox():
    m = Model('NewsBox'); [m.box((.12, .12, .6), (x * .4, y * .3, .3), col=DARK, bevel=.02) for x in (-1, 1) for y in (-1, 1)]; m.box((1.1, .9, 1.25), (0, 0, 1.2), col=CORAL, mat='shine', bevel=.12); m.box((.86, .1, .6), (0, -.43, 1.4), col='fffaf0', bevel=.03); m.text('STILL', .2, (0, -.5, 1.53), col=DARK); m.text('NOTHING', .16, (0, -.5, 1.3), col=DARK); m.text('NEWS', .26, (0, -.47, .87), col=CREAM); return m
@model
def HotDogCart():
    m = Model('HotDogCart'); m.box((3, 1.5, 1.3), (0, 0, 1.25), col=CHROME, mat='shine', bevel=.15); m.box((3.06, 1.56, .4), (0, 0, 1.0), col=RED, mat='shine', bevel=.1); [wheel(m, .5, .2, (x * 1.1, .0, .5)) for x in (-1, 1)]; m.text('HOT-ISH DOGS', .34, (0, -.82, 1.5), col=RED, wide=2.6); m.cyl(.07, 2.6, (0, .1, 1.8), col=DARK, seg=6)
    m.lathe([(2.1, 0), (1.9, .25), (1.1, .75), (0, 1)], wedges((RED, GOLD), 2), seg=16, at=(0, .1, 3.9)); m.push((0, -.1, 5.3), (0, 0, 90), .09); m.tube([(0, y, 3.5 * (y / 22) ** 2) for y in np.linspace(-20, 20, 9)], [3, 5, 6, 6.4, 6.5, 6.4, 6, 5, 3], 'e5a65c', seg=12); m.tube([(0, y, 4.5 + 3.5 * (y / 22) ** 2) for y in np.linspace(-24, 24, 9)], [1.6, 3.4, 4, 4, 4, 4, 4, 3.4, 1.6], 'd9503f', 'shine', 12); m.tube([(1.8 * sin(y * .6), y, 8.6 + 3.5 * (y / 22) ** 2) for y in np.linspace(-20, 20, 20)], .9, GOLD, 'shine', 6); m.pop(); m.cyl(.16, .7, (1.1, -.3, 1.9), col=GOLD, mat='shine', seg=8, r2=.1); m.cyl(.16, .7, (.7, -.3, 1.9), col=RED, mat='shine', seg=8, r2=.1); return m
@model
def BusStop():
    m = Model('BusStop'); [m.cyl(.09, 2.9, (x * 2.4, y * .8, 0), col=DARK, seg=8) for x in (-1, 1) for y in (-1, 1)]; m.box((5.4, 2.3, .26), (0, 0, 3.), col=TEAL, bevel=.1); m.box((4.6, .08, 2.1), (0, .8, 1.7), col='9fd4ee', mat='shine', bevel=.02); m.box((3.6, .7, .2), (-.3, .3, .8), col=WOOD, bevel=.07); [m.box((.2, .6, .7), (x, .3, .35), col=DARK, bevel=.04) for x in (-1.7, 1.1)]
    m.push((-.9, .2, .9)); m.ball(.34, (0, 0, .95), 'f0ead8', seg=12, rings=8); m.lathe([(.36, 0), (.42, .3), (.2, .68)], 'f0ead8', seg=12); [m.ball(.08, (x * .13, -.3, 1.), DARK, seg=6, rings=5) for x in (-1, 1)]; m.tube([(.15, -.3, .1), (.16, -.62, .05), (.16, -.64, -.6)], .09, 'f0ead8', seg=6); m.tube([(-.15, -.3, .1), (-.16, -.62, .05), (-.16, -.64, -.6)], .09, 'f0ead8', seg=6); m.cyl(.36, .1, (0, 0, 1.2), col=RED, seg=12); m.pop()
    m.cyl(.08, 3.6, (3.2, -.6, 0), col=DARK, seg=8); m.disc(.62, .12, (3.2, -.62, 3.5), col=GOLD, seg=18); m.text('87', .6, (3.2, -.72, 3.5), col=DARK); return m
@model
def StreetLamp():
    m = Model('StreetLamp'); m.cyl(.34, .5, col='2f6b66', seg=12); m.cyl(.13, 5.2, (0, 0, .4), col='2f6b66', seg=8); m.tube([(0, 0, 5.5), (0, -.3, 6.1), (0, -1.1, 6.3), (0, -1.6, 6.)], .1, '2f6b66', seg=6); m.lathe([(.56, 0), (.3, .4), (.1, .5)], '2f6b66', seg=12, at=(0, -1.6, 5.6)); m.ball(.38, (0, -1.6, 5.6), 'ffe9b8', 'glow', 12, 7); m.tube([(-.9, 0, 4.2), (.9, 0, 4.2)], .07, '2f6b66', seg=6); [m.ball(.44, (x * .85, 0, 3.75), (PINK, CORAL)[x > 0], seg=10, rings=7, scale=(1, 1, .8)) for x in (-1, 1)]; return m
@model
def Cone():
    m = Model('Cone'); m.box((1., 1., .14), (0, 0, .07), col='f26a1f', bevel=.04); m.lathe([(.4, .12), (.29, .5), (.29, .5), (.2, .84), (.2, .84), (.1, 1.2), (0, 1.22)], lambda j, i: ('ff7a24', 'ff7a24', 'fffaf0', 'fffaf0', 'ff7a24', 'ff7a24')[j], 'shine', seg=14); return m
@model
def RoadBlock():
    m = Model('RoadBlock'); [m.box((.16, .9, 1.5), (x * 1.3, 0, .75), (0, 0, 0), DARK, bevel=.04) for x in (-1, 1)]
    for z in (.75, 1.35): m.box((3.6, .16, .44), (0, -.1, z), col='fffaf0', bevel=.05); [m.add([(x - .2, 0, -.2), (x + .1, 0, -.2), (x + .4, 0, .2), (x + .1, 0, .2)], [(0, 1, 2, 3)], RED, at=(0, -.2, z)) for x in (-1.5, -.8, -.1, .6, 1.2)]
    [m.ball(.17, (x * 1.5, -.1, 1.75), 'ffb020', 'glow', 8, 6) for x in (-1, 1)]; return m
@model
def PotTree():
    m = Model('PotTree'); m.lathe([(.9, 0), (1.15, 1.1), (1.25, 1.1), (1.25, 1.35), (1., 1.35), (0, 1.2)], 'd9785a', seg=16); m.cyl(.2, 1.8, (0, 0, 1.2), col=WOOD, seg=8); m.ball(1.3, (0, 0, 3.7), LEAF, seg=14, rings=10); m.ball(.95, (.3, -.2, 5.), LEAF2, seg=14, rings=9); m.ball(.55, (.1, 0, 6.1), LEAF, seg=12, rings=8); return m
@model
def StreetTree():
    m = Model('StreetTree'); m.ring(.9, .1, (0, 0, .06), col=DARK, seg=16, sides=6); m.tube([(0, 0, 0), (.1, 0, 1.6), (-.05, 0, 3.2)], [.34, .24, .2], WOOD, seg=8)
    for i, (x, y, z, r) in enumerate(((0, 0, 4.6, 1.7), (1.1, .3, 4.1, 1.15), (-1.1, -.2, 4.2, 1.2), (.1, -.9, 4., 1.1), (.2, .3, 5.9, 1.1))): m.ball(r, (x, y, z), (LEAF2, LEAF, '5fbf55')[i % 3], seg=14, rings=9, scale=(1, 1, .88))
    return m
@model
def Hedge():
    m = Model('Hedge'); m.box((4.6, 1.5, .7), (0, 0, .35), col=STONE, bevel=.12); [m.ball(.86, (-1.6 + i * .8, .05 * (i % 2), 1.2), (LEAF, LEAF2)[i % 2], seg=12, rings=7, scale=(.8, .8, .8)) for i in range(5)]; [m.ball(.16, (-1.7 + i * .48, -.6, 1.3 + .2 * (i % 3)), (PINK, GOLD, CREAM)[i % 3], seg=6, rings=5) for i in range(8)]; return m
@model
def Pigeon():
    """One of the few who got somewhere."""
    m = Model('Pigeon'); m.ball(.5, (0, .1, .62), 'a9b5c8', 'shine', 14, 9, scale=(.85, 1.25, .85)); m.ball(.3, (0, -.5, 1.15), '8a97b4', 'shine', 12, 8); m.ball(.3, (0, -.38, .9), '62b59a', 'shine', 12, 8, scale=(1, .9, .8)); m.cyl(.09, .26, (0, -.74, 1.1), (90, 0, 0), GOLD, seg=6, r2=.02); [m.eye(.11, (x * .17, -.68, 1.26), iris='f26a1f') for x in (-1, 1)]; [m.cyl(.05, .3, (x * .18, .05, 0), col='ff8a5c', seg=5) for x in (-1, 1)]; m.box((.5, .6, .08), (0, .85, .62), (-14, 0, 0), '7f8cab', bevel=.03); [m.ball(.36, (x * .42, .15, .7), '8a97b4', 'shine', 10, 6, scale=(.3, 1.1, .7)) for x in (-1, 1)]; return m
@model
def Manhole():
    m = Model('Manhole'); m.cyl(1.05, .1, col='6b7080', mat='metal', seg=20); m.cyl(.86, .14, col='80879a', mat='metal', seg=20); [m.box((1.3, .1, .05), (0, y, .15), col='565b6b', bevel=.01) for y in (-.4, 0, .4)]; return m
@model
def Billboard():
    m = Model('Billboard'); [m.box((.5, .5, 5), (x * 3.6, .3, 2.5), col=DARK, bevel=.1) for x in (-1, 1)]; m.box((11, .5, 5.4), (0, 0, 7), col=CREAM, bevel=.15); m.box((10.4, .56, 4.8), (0, 0, 7), col=SKY, bevel=.1); m.text('NEARLY', 1.6, (1.2, -.34, 8), col='fffaf0', wide=6.4); m.text('THERE!', 1.6, (1.2, -.34, 6.3), col=GOLD, wide=6.4); m.push((-3.6, -.3, 6.9)); m.ball(1.2, (0, 0, 0), 'f5b98e', seg=16, rings=10, scale=(1, .3, 1)); [m.eye(.28, (x * .42, -.28, .25), lid='f0a878', lidded=1.12) for x in (-1, 1)]; m.ball(1.25, (0, .02, .3), WOOD, seg=16, rings=7, scale=(1, .28, 1), cut=.45); m.tube([(.4 * cos(radians(a)), -.36, -.35 + .22 * sin(radians(a))) for a in range(200, 341, 20)], .07, '7a2e3a', seg=6); m.pop(); [m.cyl(.2, .5, (x, -.9, 4.3), (40, 0, 0), DARK, seg=8) for x in (-3, 0, 3)]; return m
@model
def Crane_mast():
    """A crane that has been waiting for its permit. What hangs on it is Crane_ball, 52 m out of the ground."""
    m = Model('Crane_mast'); c = GOLD
    for x in (-1, 1):
        for y in (-1, 1): m.box((.6, .6, 62), (x * 2, y * 2, 31), col=c, bevel=.1)
    for i in range(14):
        z = 2.2 + i * 4.4; [m.tube([(-2 * s, y, z), (2 * s, y, z + 4.2)], .2, c, seg=5) for y in (-2, 2) for s in ((-1, 1)[i % 2],)]; [m.tube([(x, -2 * s, z), (x, 2 * s, z + 4.2)], .2, c, seg=5) for x in (-2, 2) for s in ((-1, 1)[i % 2],)]
    for z in (0., 3.2): [m.box((.5, 62, .5), (x * 1.6, -14, 62 + z), col=c, bevel=.08) for x in ((-1, 1) if z == 0 else (0,))]
    for i in range(15): y = -44 + i * 4; [m.tube([(x * 1.6, y, 62), (0, y + 2, 65.2), (x * 1.6, y + 4, 62)], .16, c, seg=5) for x in (-1, 1)]
    m.box((5, 6, 4), (0, 14, 60.4), col=STONE, bevel=.4); m.box((4, 4, 4), (3, -1, 59.5), col=CORAL, mat='shine', bevel=.5); m.box((3.2, .3, 2), (3, -3.02, 60), col=GLASS, mat='shine', bevel=.08); [m.eye(.7, (3 + x * .9, -3.1, 61.9), lid='c94a42', lidded=1.14) for x in (-1, 1)]; m.tube([(0, 14, 65), (0, 0, 71), (0, -36, 65)], .14, DARK, seg=5); m.box((1, 1, 7), (0, 0, 67), col=c, bevel=.1); return m
@model
def Crane_ball():
    m = Model('Crane_ball'); m.push((0, -36, 0)); m.cyl(.16, 30, (0, 0, -30), col=DARK, seg=6); m.ball(4., (0, 0, -33.5), '6c7488', 'shine', 20, 12); [m.eye(.9, (x * 1.5, -3.5, -32.6), (0, 0, x * 20), lid='565d70', lidded=1.02) for x in (-1, 1)]; m.ring(1., .3, (0, 0, -29.6), (90, 0, 0), DARK, seg=12, sides=6); m.pop(); return m


@model
def Gate():
    """The way out of town: a toll gate."""
    m = Model('Gate')
    for x in (-1, 1): m.box((4.4, 5, 17), (x * 15, 0, 8.5), col=(WALLS[0], WALLS[2])[x > 0], bevel=.5); m.box((5.4, 6, 1.4), (x * 15, 0, 17.4), col=CREAM, bevel=.3); m.lathe([(2.6, 0), (2.2, 2), (1, 3.8), (0, 4.6)], TEAL, seg=12, at=(x * 15, 0, 18)); [window(m, 2, 2, (x * 15, -2.5, z), shut=.4) for z in (6.5, 11.5)]; m.push((x * 15, -2.6, 2.6)); board(m, ('EXIT', 'ALSO EXIT')[x > 0], 3.6, 1.2, (0, 0, 0), col=RED); m.pop()
    m.box((30, 2.6, 3.4), (0, 0, 14.6), col=NAVY, bevel=.4); m.box((30.4, 2.2, .6), (0, 0, 16.5), col=GOLD, bevel=.2); m.box((30.4, 2.2, .6), (0, 0, 12.8), col=GOLD, bevel=.2)
    for i in range(3): m.push((-9 + i * 9, -1.2, 10.6)); m.box((2., 1.6, 4.4), (0, 0, 0), col=GOLD, mat='shine', bevel=.3); [m.disc(.62, .14, (0, -.82, 1.35 - k * 1.35), col=('5a1f1f', '5a4a1e', '37f07a')[k], mat='glow' if k == 2 else 'shine') for k in range(3)]; m.pop()
    return m
@model
def Sweeper():
    """Comes once a year and takes everything with it."""
    m = Model('Sweeper'); m.box((7.4, 9, 4.6), (0, 1.2, 4.2), col='ffffff', mat='shine', bevel=.9); m.box((7.6, 9.1, 1.1), (0, 1.2, 3.2), col=CORAL, mat='shine', bevel=.3); m.box((6.6, 3.6, 3.4), (0, -3.4, 6.2), col=TEAL, mat='shine', bevel=.8); m.box((5.6, .3, 1.8), (0, -5.2, 6.9), col=GLASS, mat='shine', bevel=.12); [m.eye(.95, (x * 1.8, -4.9, 4.3), lid='178078', lidded=.9) for x in (-1, 1)]; [wheel(m, 1.5, 1.2, (x * 3.5, y, 1.5)) for x in (-1, 1) for y in (-1.5, 4)]; m.box((5, .4, .5), (0, -5.1, 3), col=DARK, bevel=.1)
    for x in (-1, 1): m.cyl(.3, 2, (x * 3.6, -6.6, 1.2), col=DARK, seg=8); m.lathe([(2.9, 0), (2.2, .9), (.5, 1.3)], lambda j, i: (GOLD, 'e09a10')[i % 2], seg=24, at=(x * 3.4, -6.8, .05)); m.ball(.5, (x * 2.4, .5, 6.9), 'ffb020', 'glow', 12, 8)
    m.push((0, -7.6, 1.5), (0, 90, 0)); m.cyl(1.4, 8, (0, 0, -4), col=lambda j, i: (GOLD, CORAL)[i % 2], seg=20); m.pop(); m.box((2.4, 2.4, 1.2), (0, 4, 7), col=DARK, bevel=.3); board(m, 'OOPS', 4, 1.4, (0, 5.75, 4.6), col=NAVY, rot=(0, 0, 180)); return m
@model
def CityGrass():
    m = Model('CityGrass', shade=False); [m.add([(-.07, 0, 0), (.07, 0, 0), (.02 + .16 * cos(a), .16 * sin(a), h), (-.07, .002, 0), (.07, .002, 0), (.02 + .16 * cos(a), .16 * sin(a) + .002, h)], [(0, 1, 2), (5, 4, 3)], LEAF2 if i % 2 else LEAF, at=(.14 * cos(a * 1.7), .14 * sin(a * 1.7), 0), rot=(0, 0, degrees(a))) for i, (a, h) in enumerate((i * 1.05, .34 + .08 * (i % 3)) for i in range(6))]; return m
@model
def Paper():
    m = Model('Paper', shade=False); m.add([(-.4, -.3, .04), (.4, -.26, .1), (.36, .3, .04), (-.38, .3, .16), (-.4, -.3, .03), (.4, -.26, .09), (.36, .3, .03), (-.38, .3, .15)], [(0, 1, 2, 3), (7, 6, 5, 4)], 'fffaf0'); [m.add([(-.28, y, .12), (.24, y, .12), (.24, y + .06, .12), (-.28, y + .06, .12)], [(0, 1, 2, 3)], '7a7f90') for y in (-.14, 0, .14)]; return m


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if not a.startswith('-')]; book = HERE.parent / 'glb' / 'city.json'; notes = json.loads(book.read_text()) if book.exists() else {}
    for name, f in MODELS.items():
        if want and name not in want: continue
        n = save(f(), 'City'); notes[name] = {k: v for k, v in n.items() if k != 'name'}; print(n)
    book.write_text(json.dumps(notes, indent=0, sort_keys=True))
