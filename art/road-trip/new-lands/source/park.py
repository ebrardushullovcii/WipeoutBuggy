"""Must Be This Tall: everything that stands in the amusement park. python3 park.py [names] builds all or only some, and sheet.py takes pictures of them."""
import sys
from kit import *

CREAM, CORAL, TEAL, GOLD, VIOLET, PINK, NAVY, MINT, WOOD, DARK, RED, SKY = 'fbeccb', 'ef4f5f', '18a8a0', 'ffb524', '7450d2', 'ff82b6', '2b2c66', '9be8cb', 'b5713c', '3a3350', 'd8293c', '46a8ec'
BULB, BULBS = 'ffdf8a', ('ffdf8a', 'ff8fc4', '8fe9ff')
MODELS = {}
def model(f): MODELS[f.__name__] = f; return f
def around(r, n, z, start=0.): return [(r * cos(tau * i / n + start), r * sin(tau * i / n + start), z) for i in range(n)]


def face(m, r, at=(0, 0, 0), rot=(0, 0, 0), look=(0, 0), lid=None, lidded=.2, mouth='grin', gap=.42, lip='5a1f3c', brows=None, size=1.):
    """Two eyes and a mouth on the front of a ball with this radius. The mouth is a dark hole with a tongue and a few teeth inside."""
    m.push(at, rot)
    for x in (-1, 1):
        a = gap * x; m.push((r * sin(a) * .96, -r * cos(a) * .9, r * .3), (0, 0, degrees(a) * .55)); m.eye(r * .25 * size, (0, 0, 0), look=look, lid=lid, lidded=lidded)
        if brows: m.box((r * .5 * size, r * .14, r * .11), (0, -r * .16, r * .4 * size), (0, x * brows[1], 0), brows[0])
        m.pop()
    y = -r * .93
    if mouth == 'grin':
        o = [(r * .5 * cos(radians(a)), r * .42 * sin(radians(a)) - r * .16) for a in range(180, 361, 18)]
        m.flat(o, r * .2, (0, y, -r * .1), (14, 0, 0), lip); m.ball(r * .22, (0, y - r * .06, -r * .47), 'ff6f86', scale=(1.1, .45, .6), rot=(14, 0, 0)); m.box((r * .3, r * .1, r * .13), (0, y - r * .09, -r * .33), (14, 0, 0), 'fff6e2')
    elif mouth == 'oh': m.disc(r * .2, r * .2, (0, y - r * .02, -r * .3), (16, 0, 0), lip, squash=1.25)
    elif mouth == 'flat': m.box((r * .55, r * .12, r * .09), (0, y - r * .03, -r * .3), (14, 4, 0), lip)
    elif mouth == 'sad': m.tube([(r * .32 * cos(radians(a)), 0, r * .2 * sin(radians(a))) for a in range(20, 161, 20)], r * .05, lip) if False else m.push((0, y, -r * .42), (14, 0, 0)).tube([(r * .32 * cos(radians(a)), 0, r * .2 * sin(radians(a))) for a in range(20, 161, 20)], r * .05, lip).pop()
    return m.pop()




def awning(m, w, d, z, h=.9, cols=(CORAL, CREAM), n=8, y=0.):
    """A striped cloth roof that hangs over the front, with round scallops."""
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n; c = cols[i % 2]; k = w / n
        m.add([(x - k / 2, y + d / 2, z + h), (x + k / 2, y + d / 2, z + h), (x + k / 2, y - d / 2, z), (x - k / 2, y - d / 2, z), (x - k / 2, y + d / 2, z + h - .14), (x + k / 2, y + d / 2, z + h - .14), (x + k / 2, y - d / 2, z - .14), (x - k / 2, y - d / 2, z - .14)], [(3, 2, 1, 0), (4, 5, 6, 7), (7, 6, 2, 3), (5, 4, 0, 1), (4, 7, 3, 0), (6, 5, 1, 2)], c)
        m.disc(k / 2, .12, (x, y - d / 2, z - .08), col=c, seg=12)


def sign(m, words, w, h, at, col=NAVY, ink='fff2c9', edge=GOLD, size=None, bulbs=True, mat='neon', rot=(0, 0, 0), step=.55):
    """A board with a frame of little lamps."""
    m.push(at, rot); m.box((w, .3, h), col=edge, bevel=.1); m.box((w - .36, .34, h - .36), col=col, bevel=.06); m.text(words, size or h * .55, (0, -.2, 0), col=ink, mat=mat, wide=w * .84, depth=.1)
    if bulbs:
        nx, nz = max(2, round(w / step)), max(1, round(h / step)); P = [(-w / 2 + .1 + (w - .2) * i / nx, -.17, s * (h / 2 - .1)) for s in (1, -1) for i in range(nx + 1)] + [(s * (w / 2 - .1), -.17, -h / 2 + .1 + (h - .2) * i / nz) for s in (1, -1) for i in range(1, nz)]
        m.bulbs(P, .085, BULBS)
    return m.pop()


# ---------------------------------------------------------------- sights
@model
def Carousel_base():
    """Merry-Go-Again: the floor and the roof stand still. What rides it is Carousel_ride."""
    m = Model('Carousel_base'); N = 24
    m.lathe([(8.6, 0), (8.6, .35), (8.2, .55), (0, .55)], lambda j, i: (CORAL, GOLD, CREAM)[j], seg=48); m.bulbs(around(8.62, 40, .22), .11, BULBS)
    m.lathe([(1.7, .5), (1.7, 7.2)], wedges((CREAM, TEAL), 2), seg=16); m.lathe([(2.1, .55), (2.1, 1.1), (1.8, 1.3)], GOLD, seg=16); m.lathe([(1.8, 5.9), (2.4, 6.8), (2.4, 7.2)], GOLD, seg=16)
    for i in range(8): a = tau * i / 8 + tau / 16; m.push((1.72 * cos(a), 1.72 * sin(a), 3.6), (0, 0, degrees(a) + 90)); m.disc(.5, .1, col=SKY, mat='shine', squash=1.9); m.bulbs([(.62 * cos(t), -.08, 1.12 * sin(t)) for t in np.arange(0, tau, tau / 10)], .07, BULBS); m.pop()
    # roof: cloth in stripes that bulges a little, with a crown of round shields and a duck on top
    m.lathe([(8.9, 7.1), (8.95, 7.3), (7.2, 8.35), (4.9, 9.3), (2.6, 10.4), (.7, 12.1), (0, 12.2)], wedges((CORAL, CREAM), 2), seg=48); m.lathe([(8.9, 7.1), (8.5, 7.05), (0, 7.6)], VIOLET, seg=48)
    m.ring(8.9, .2, (0, 0, 7.15), col=GOLD, seg=48); m.bulbs(around(6.9, 24, 7.25), .12, BULBS)
    for i in range(12):
        a = tau * i / 12; m.push((8.98 * cos(a), 8.98 * sin(a), 7.35), (0, 0, degrees(a) + 90)); m.disc(.98, .26, (0, 0, .05), col=(TEAL, VIOLET)[i % 2], side=GOLD, squash=.95); m.star(.5, .3, (0, -.16, .08), col=GOLD); m.bulbs([(.84 * cos(t), -.16, .05 + .8 * sin(t)) for t in np.arange(0, tau, tau / 9)], .07, (BULB,)); m.pop()
    m.cyl(.5, .5, (0, 0, 12), col=GOLD); m.push((0, 0, 12.4), scale=.95); duck(m); m.pop(); return m


def duck(m, col='ffd23a', bill='ff8420'):
    m.ball(1., (0, .1, .8), col, 'shine', 18, 12, scale=(1, 1.25, .8)); m.ball(.3, (0, 1.25, 1.2), col, 'shine', 10, 6, scale=(.9, 1, .7), rot=(35, 0, 0)); m.ball(.66, (0, -.62, 1.95), col, 'shine', 18, 12)
    for x in (-1, 1): m.ball(.52, (x * .92, .15, .9), col, 'shine', 12, 8, scale=(.35, 1.1, .7), rot=(10, 0, 0)); m.eye(.17, (x * .27, -1.14, 2.14), (0, 0, x * 14))
    m.ball(.34, (0, -1.3, 1.86), bill, 'shine', 12, 8, scale=(1.15, 1.05, .34)); m.ball(.3, (0, -1.24, 1.72), 'e26a10', 'shine', 12, 6, scale=(1, .9, .28))


def ride(m, kind):
    """What sits on the poles: nobody was there when they ordered the horses."""
    if kind == 0: m.push(scale=.82); duck(m); m.pop()
    elif kind == 1:   # a pig in a hurry
        m.ball(1., (0, 0, .95), PINK, 'shine', 16, 10, scale=(.82, 1.25, .8)); m.ball(.58, (0, -1.15, 1.4), PINK, 'shine', 16, 10); m.cyl(.27, .22, (0, -1.6, 1.34), (90, 0, 0), 'ff6aa4', 'shine', 12); [m.disc(.06, .06, (x * .1, -1.84, 1.34), col='8c2b56') for x in (-1, 1)]
        for x in (-1, 1): m.eye(.15, (x * .24, -1.6, 1.68), (0, 0, x * 10)); m.ball(.22, (x * .4, -1.05, 1.92), 'ff6aa4', scale=(.8, .3, 1), rot=(0, x * 25, 0)); [m.cyl(.17, .6, (x * .45, y, .1), (y * 22, 0, 0), 'ff6aa4', seg=8) for y in (-.7, .7)]
        m.ring(.16, .05, (0, 1.3, 1.25), (0, 90, 0), 'ff6aa4', seg=10, sides=6)
    elif kind == 2:   # a banana with a saddle
        P = [(0, 1.9 * sin(radians(a)), 2.05 - 1.5 * cos(radians(a))) for a in range(-62, 63, 12)]; m.tube(P, [.2, .38, .48, .55, .58, .6, .58, .55, .48, .36, .16], 'ffd83d', 'shine', 8); m.cyl(.14, .32, P[0], (35, 0, 0), '6b4a1f', seg=8); m.cyl(.1, .2, P[-1], (-40, 0, 0), '4a351c', seg=8)
        for x in (-1, 1): m.eye(.2, (x * .26, -1.25, 1.42), (-20, 0, x * 16), lid='e9b620', lidded=.35)
    elif kind == 3:   # a snail. It always comes last
        m.tube([(0, 1.5, .25), (0, .4, .35), (0, -.7, .4), (0, -1.25, .8), (0, -1.4, 1.35)], [.18, .42, .46, .36, .28], MINT, 'shine', 10); m.ball(.98, (0, .25, 1.25), VIOLET, 'shine', 16, 10, scale=(.62, 1, 1)); [m.ring(r, .09, (x * .58 * (1 - r * .28), .25, 1.25), (0, 90, 0), GOLD, seg=18, sides=6) for r in (.3, .62) for x in (-1, 1)]
        for x in (-1, 1): m.tube([(x * .1, -1.4, 1.5), (x * .26, -1.5, 2.05)], .06, MINT, seg=6); m.eye(.19, (x * .28, -1.55, 2.15), lid='6fc7a6', lidded=.5)


@model
def Carousel_ride():
    m = Model('Carousel_ride')
    for i in range(8):
        a = tau * i / 8; up = (.0, .7)[i % 2]; m.push((5.9 * cos(a), 5.9 * sin(a), .55 + up), (0, 0, degrees(a) + 180)); m.push((0, 0, .5)); ride(m, i % 4); m.pop(); m.pop(); m.cyl(.1, 6.7, (5.9 * cos(a), 5.9 * sin(a), .55), col=GOLD, mat='metal', seg=8)
        m.ball(.2, (5.9 * cos(a), 5.9 * sin(a), 6.9), CORAL, 'shine', 8, 6)
    return m


@model
def BigTop():
    """The Big Top. Tonight: nothing."""
    m = Model('BigTop'); n = 40; cols = (CORAL, CREAM)
    w = lambda j, i: cols[i // 2 % 2]
    m.lathe([(11.2, 0), (11, 4.2)], w, seg=n, at=(0, 0, 0)); m.lathe([(11.9, 4.1), (11.8, 4.6), (8.5, 6.6), (5.2, 9.6), (2.4, 13.4), (.9, 16), (0, 16.2)], w, seg=n)
    for i in range(20): a = tau * (i + .5) / 20; m.push((11.95 * cos(a), 11.95 * sin(a), 4.25), (0, 0, degrees(a) + 90)); m.disc(.96, .16, col=(VIOLET, GOLD)[i % 2], seg=14, squash=.85); m.pop()
    m.bulbs(around(11.95, 40, 4.65), .14, BULBS)
    for i in range(8): a = tau * (i + .5) / 8; m.tube([(11.6 * cos(a), 11.6 * sin(a), 4.5), (15.4 * cos(a), 15.4 * sin(a), .1)], .08, CREAM, seg=6); m.cyl(.16, .8, (15.4 * cos(a), 15.4 * sin(a), 0), col=WOOD, seg=8)
    m.cyl(.16, 4, (0, 0, 15.9), col=GOLD, mat='metal', seg=8); m.add([(0, 0, 19.7), (0, 0, 18), (3.6, .5, 18.6), (0, .12, 19.7), (0, .12, 18), (3.6, .62, 18.6)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], TEAL); m.ball(.35, (0, 0, 19.95), GOLD, 'shine')
    # the way in, with curtains and somebody peeking out
    m.push((0, -10.6, 0)); m.flat([(-3.3, 0), (3.3, 0), (3.3, 3.6), (1.8, 5.2), (0, 5.8), (-1.8, 5.2), (-3.3, 3.6)], .7, (0, -.3, 0), col='3c1838', side=GOLD)
    for x in (-1, 1): m.lathe([(1.5, 0), (1.1, 1.6), (.5, 2.6), (1.25, 4.1), (1.5, 4.9)], lambda j, i: (RED, 'b81d31')[i % 2], seg=14, at=(x * 2.5, -.7, 0), squash=.4); m.ring(.55, .13, (x * 2.5, -.7, 2.6), col=GOLD, seg=14, sides=6)
    for x in (-1, 1): m.eye(.42, (x * .5, -.75, 2.9), lid='3c1838', lidded=.25, look=(.5, 0))
    m.pop(); sign(m, 'TONIGHT: NOTHING', 9.6, 1.9, (0, -11.9, 7.2), size=1.02, rot=(-8, 0, 0)); return m


@model
def DropTower_frame():
    """Second Thoughts. The top looks as if it has some, too."""
    m = Model('DropTower_frame'); H = 38
    m.lathe([(5.4, 0), (5.4, .5), (4.9, .8), (0, .8)], lambda j, i: (VIOLET, GOLD, NAVY)[j], seg=32); m.bulbs(around(5.42, 24, .3), .12, BULBS)
    for x in (-1, 1):
        for y in (-1, 1): m.tube([(x * 1.5, y * 1.5, .6), (x * 1.2, y * 1.2, H)], .22, TEAL, 'shine', 8)
    for k in range(13):
        z, t = .8 + k * 2.9, 1.5 - .3 * k / 13; u = 1.5 - .3 * (k + 1) / 13; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for a, b in zip(q, q[1:] + q[:1]): m.tube([(a[0] * t, a[1] * t, z), (b[0] * u, b[1] * u, z + 2.9)], .1, CREAM, seg=6); m.tube([(a[0] * t, a[1] * t, z), (b[0] * t, b[1] * t, z)], .1, CREAM, seg=6)
        m.bulbs([(a[0] * (t + .22), a[1] * (t + .22), z + 1.4) for a in q], .13, (BULBS[k % 3],))
    m.push((0, 0, H + 1.9)); m.ball(2.9, col=VIOLET, mat='shine', seg=24, rings=16, scale=(1, 1, .92)); face(m, 2.9, look=(0, -.7), mouth='flat', lid='5a3ab2', lidded=.2, brows=('402a86', 16)); m.lathe([(3.05, -.5), (3.3, -.25), (3.05, 0)], GOLD, seg=28, at=(0, 0, 1.6), rot=(0, 0, 0)) if False else None
    for i in range(7): a = tau * i / 7; m.cyl(.34, 1.3, (1.7 * cos(a), 1.7 * sin(a), 2.0), (0, 0, 0), (CORAL, GOLD)[i % 2], r2=.1, seg=8)
    m.pop(); return m


@model
def DropTower_seats():
    m = Model('DropTower_seats'); m.ring(2.9, .5, (0, 0, 1.1), col=CORAL, mat='shine', seg=32, sides=8); m.bulbs(around(3.42, 24, 1.1), .1, BULBS)
    for i in range(8):
        a = tau * i / 8; m.push((3.5 * cos(a), 3.5 * sin(a), 1.1), (0, 0, degrees(a) + 90)); m.box((1.15, .9, .4), (0, -.25, -.5), col=(GOLD, TEAL)[i % 2], bevel=.12); m.box((1.15, .35, 1.9), (0, .2, .4), col=(GOLD, TEAL)[i % 2], bevel=.14); m.ring(.36, .09, (0, -.3, .5), (62, 0, 0), DARK, seg=12, sides=6)
        if i % 2 == 0: somebody(m, i)
        m.pop()
    return m


def somebody(m, i):
    """A rider: all you see from below is a round head with wide eyes and hair that stands up."""
    skin = ('f2b48a', 'a86a48', 'e9a06c', '7a4a34')[i // 2 % 4]; m.ball(.34, (0, -.18, .2), (SKY, PINK, MINT, VIOLET)[i // 2 % 4], scale=(1, .8, 1.2)); m.ball(.36, (0, -.2, .92), skin, seg=14, rings=10)
    for x in (-1, 1): m.eye(.13, (x * .15, -.5, 1.0)); m.tube([(x * .3, -.2, .4), (x * .75, -.3, 1.2), (x * .7, -.35, 1.75)], .09, skin, seg=6)
    m.disc(.1, .1, (0, -.53, .74), col='5a1f3c', seg=10); [m.cyl(.11, .5, (.2 * cos(t), -.18 + .2 * sin(t), 1.16), (0, 0, 0), ('5b3320', 'f5c542', 'e0542a', '241a30')[i // 2 % 4], r2=.02, seg=6) for t in np.arange(0, tau, 1.25)]


@model
def SeaSick_frame():
    """The Seasick: a pirate ship that has never seen the sea."""
    m = Model('SeaSick_frame')
    for y in (-4.4, 4.4):
        for x in (-1, 1): m.tube([(x * 8.2, y * 1.1, 0), (x * .5, y, 15)], .5, CORAL if x < 0 else GOLD, 'shine', 10); m.cyl(1.1, .6, (x * 8.2, y * 1.1, 0), col=NAVY, seg=14); m.bulbs([(x * (8.2 - 7.7 * t), y * (1.1 - .1 * t) + (-.6 if y < 0 else .6), 15 * t) for t in np.arange(.08, .97, .09)], .14, BULBS)
        m.tube([(-4.6, y * 1.05, 7.2), (4.6, y * 1.05, 7.2)], .22, CREAM, seg=8); m.disc(1.7, .5, (0, y * 1.06, 15), col=VIOLET, side=GOLD); m.star(1.15, .9, (0, y * 1.06 - .2, 15), col=GOLD)
    m.tube([(0, -4.7, 15), (0, 4.7, 15)], .34, DARK, 'metal', 10); m.lathe([(10.4, 0), (10.4, .35), (0, .4)], lambda j, i: (GOLD, TEAL)[j], seg=36, squash=.62)
    return m


@model
def SeaSick_ship():
    """Hangs from its own origin, which is the axle."""
    m = Model('SeaSick_ship'); L = -13.4
    for x in (-1, 1):
        for y in (-1, 1): m.tube([(0, y * 2.6, 0), (x * 5., y * 1.9, L + 2.7)], .2, CREAM, 'metal', 8)
    # hull: rows of cross cuts from the back to the bow
    rows = []; S = [(-7.2, .9, 3.9), (-6.3, 1.9, 3.3), (-3.6, 2.5, 2.1), (0, 2.65, 1.8), (3.6, 2.4, 2.2), (6., 1.5, 3.1), (7.6, .25, 4.3)]
    for x, w, top in S: d = (x / 7.6) ** 2 * 1.4; rows.append([(x, -w, L + top), (x, -w * .96, L + top - .9), (x, -w * .6, L + d - .2), (x, 0, L + d - .6), (x, w * .6, L + d - .2), (x, w * .96, L + top - .9), (x, w, L + top)])
    P = [p for r in rows for p in r]; F = [(i * 7 + k, i * 7 + k + 1, i * 7 + 8 + k, i * 7 + 7 + k) for i in range(6) for k in range(6)]; m.add(P, [f[::-1] for f in F], lambda i, c: GOLD if i % 6 in (0, 5) else (WOOD, '93552c')[i % 6 in (1, 4)]); m.add(P, [(i * 7 + 6, i * 7, i * 7 + 7, i * 7 + 13) for i in range(6)], '8a5230'); m.add(P, [tuple(range(7)), tuple(range(42, 49))[::-1]], WOOD)
    for x in range(-4, 5, 2):
        m.box((.5, 4., .7), (x, 0, L + 2.5), col=CORAL); [somebody_at(m, (x, y, L + 2.5), (x // 2 + k) % 4) for k, y in enumerate((-1.1, 1.1)) if (x + k) % 3]
    m.push((8.3, 0, L + 4.7), (0, 0, 90), 1.); m.ball(1.25, col=MINT, mat='shine', seg=18, rings=12); face(m, 1.25, look=(.2, .3), mouth='sad', lid='6fc7a6', lidded=.45); m.pop()          # the figure at the bow isn't well
    for y in (-1, 1): m.bulbs([(x, y * (w + .08), L + top + .02) for x, w, top in [(-6.8 + k * .95, np.interp(-6.8 + k * .95, [s[0] for s in S], [s[1] for s in S]), np.interp(-6.8 + k * .95, [s[0] for s in S], [s[2] for s in S])) for k in range(15)]], .12, BULBS)
    m.cyl(.13, 4., (-6.6, 0, L + 3.3), col=WOOD, seg=8); m.add([(-6.6, 0, L + 7.2), (-6.6, 0, L + 5.2), (-9.4, .3, L + 5.4), (-9.4, .3, L + 7), (-6.6, .1, L + 7.2), (-6.6, .1, L + 5.2), (-9.4, .4, L + 5.4), (-9.4, .4, L + 7)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)], NAVY); m.text('BLEH', 1., (-8., -.02, L + 6.2), col=CREAM, wide=2.3, depth=.16)
    return m


def somebody_at(m, at, i): m.push(at, (0, 0, 90)); somebody(m, i * 2); m.pop()


# ---------------------------------------------------------------- giants
@model
def Ferris_stand():
    """Seen from everywhere, 1 unit still is 1 m: the axle is 52 m up. The hub has a face that stays upright."""
    m = Model('Ferris_stand', sharp=40); H = 52
    for y in (-7.5, 7.5):
        for x in (-1, 1): m.tube([(x * 25, y * 1.7, -2), (x * 2.2, y, H)], [2.1, 1.3], CORAL, 'shine', 12); m.cyl(4, 3, (x * 25, y * 1.7, -1), col=NAVY, seg=20); m.bulbs([(x * (25 - 22.8 * t), y * (1.7 - .7 * t) + (-2 if y < 0 else 2) * (1 - .3 * t), -2 + (H + 2) * t) for t in np.arange(.06, .95, .055)], .42, BULBS)
        m.tube([(-13.6, y * 1.36, 24.5), (13.6, y * 1.36, 24.5)], .8, GOLD, 'shine', 10)
    m.tube([(0, -9.5, H), (0, 9.5, H)], 1.6, DARK, 'metal', 14); m.push((0, -9.6, H)); m.ball(6.2, col=GOLD, mat='shine', seg=32, rings=20, scale=(1, .62, 1)); m.push(scale=(1, .66, 1)); face(m, 6.2, look=(0, -.4), lid='e0920c', lidded=.3, size=1.1); m.pop(); m.bulbs([(6.9 * cos(t), .6, 6.9 * sin(t)) for t in np.arange(0, tau, tau / 24)], .5, BULBS); m.ring(6.7, .5, (0, .9, 0), (90, 0, 0), CORAL, seg=36); m.pop()
    sign(m, 'THE LONG WAY ROUND', 30, 4.6, (0, -13.6, 15), size=2.5, step=1.5); [m.tube([(x * 12, -13.4, 13), (x * 12, -13.4, 0)], .6, GOLD, 'shine', 8) for x in (-1, 1)]; return m


@model
def Ferris_wheel():
    """Turns about its own Y axis. Every cabin is round about that axis, so it never hangs upside down."""
    m = Model('Ferris_wheel', sharp=40); R = 44; n = 16
    for y in (-3.6, 3.6):
        m.ring(R, .75, (0, y, 0), (90, 0, 0), CREAM, 'shine', 64, 8); m.ring(R * .62, .45, (0, y, 0), (90, 0, 0), TEAL, 'shine', 48, 6); m.ring(5.5, 1., (0, y, 0), (90, 0, 0), VIOLET, 'shine', 28, 8)
        for i in range(n): a = tau * i / n; b = tau * (i + .5) / n; m.tube([(4 * cos(a), y, 4 * sin(a)), (R * cos(a), y, R * sin(a))], .36, CREAM, seg=6); m.tube([(R * .62 * cos(a), y, R * .62 * sin(a)), (R * cos(b), y, R * sin(b)), (R * .62 * cos(a + tau / n), y, R * .62 * sin(a + tau / n))], .24, TEAL, seg=5)
        s = -1 if y < 0 else 1; m.bulbs([((R + .1) * cos(t), y + s * .8, (R + .1) * sin(t)) for t in np.arange(0, tau, tau / 64)], .52, BULBS, 5); m.bulbs([(r * cos(tau * i / n), y + s * .5, r * sin(tau * i / n)) for i in range(n) for r in (11, 17, 23, 32, 38)], .42, (BULB,), 5)
    for i in range(n):
        a = tau * (i + .5) / n; c = (CORAL, GOLD, TEAL, VIOLET, PINK, SKY)[i % 6]; m.push((R * cos(a), 0, R * sin(a)), (90, 0, 0)); m.lathe([(0, -3.1), (2.6, -2.9), (4., -1.7), (4.3, -.6), (4.3, .6), (4., 1.7), (2.6, 2.9), (0, 3.1)], lambda j, k, c=c: '2a2350' if j == 3 else c if k % 4 else CREAM, 'shine', 20); m.ring(4.35, .22, (0, 0, .8), col=CREAM, seg=20, sides=6); m.ring(4.35, .22, (0, 0, -.8), col=CREAM, seg=20, sides=6); m.pop()
    return m


@model
def Coaster_frame():
    """The Regret. You get in on the left, think about it at the top, and get out on the right."""
    m = Model('Coaster_frame', sharp=40); R = 27; C = 34
    def rail(P, side):                                                     # two tubes with ties between them
        P = [Vector(p) for p in P]; m.tube([p + Vector((0, -1.5, 0)) for p in P], .42, CORAL, 'shine', 8, ends=True); m.tube([p + Vector((0, 1.5, 0)) for p in P], .42, CORAL, 'shine', 8)
        for a, b in zip(P[::2], P[1::2]): m.box((.5, 3.6, .5), tuple(a), col=CREAM, bevel=.08)
    loop = [(R * sin(t), -3 + 6 * t / tau, C - R * cos(t)) for t in np.linspace(0, tau, 65)]; rail(loop, 0)
    left = [(-R * .0 - 75 + 75 * u, -3, C - R + (46 * (.5 + .5 * cos(pi * min(u / .8, 1))) if u < .8 else 0)) for u in np.linspace(0, 1, 30)]; right = [(75 * u, 3, C - R + 15 * sin(pi * u) ** 2 * (u > .15)) for u in np.linspace(0, 1, 30)]; rail(left, 0); rail(right, 0)
    for P in (left, right):
        for p in P[1::4]: [m.tube([(p[0] + s * p[2] * .12, p[1] + s2 * (2 + p[2] * .1), -2), (p[0], p[1] + s2 * 1.4, p[2] - .5)], .42, TEAL, seg=7) for s, s2 in ((-1, -1), (1, 1))]
    for a in range(-60, 61, 40): t = pi + radians(a); x, z = R * sin(t), C - R * cos(t); [m.tube([(x * 1.55, y * 14, -2), (x * 1.03, y * 2.2, z + .6)], [.9, .6], VIOLET, 'shine', 8) for y in (-1, 1)]
    for t in np.linspace(0, tau, 49)[:-1]: m.bulbs([((R + 1.) * sin(t), y - 3 + 6 * t / tau, C - (R + 1.) * cos(t)) for y in (-1.9, 1.9)], .5, BULBS)
    sign(m, 'THE REGRET', 34, 7.5, (0, -7, C + R + 7), size=4.9, step=1.7, col=VIOLET); [m.tube([(x * 12, -6, C + R + 4), (x * 10, -2, C + R - 2.5)], .6, GOLD, 'shine', 8) for x in (-1, 1)]; return m


@model
def Coaster_train():
    """Bent like the loop, about its own origin, so it runs around in it for ever."""
    m = Model('Coaster_train'); R = 25.2
    for k in range(6):
        a = k * 11.; m.push(rot=(0, a, 0)); c = (GOLD, SKY)[k % 2]; m.push((0, 0, -R)); m.box((4.3, 3.2, 1.6), (0, 0, .2), col=c, mat='shine', bevel=.5); m.box((.6, 2.9, 2.4), (-1.6, 0, 1.2), col=DARK, bevel=.2)
        if k == 0: m.push((-2.3, 0, .9), (0, 0, -90)); m.ball(1.7, col=c, mat='shine'); face(m, 1.7, mouth='oh', look=(0, .2)); m.pop()
        for y in (-.75, .75): m.push((.2, y, 1.), (0, 0, -90), 1.5); somebody(m, (k * 2 + (y > 0) * 2) % 8); m.pop()
        m.pop(); m.pop()
    return m


# ---------------------------------------------------------------- big things
@model
def TicketBooth():
    m = Model('TicketBooth'); m.cyl(3., .4, col=NAVY, seg=28)
    m.lathe([(2.5, .4), (2.5, 1.9)], wedges((CORAL, CREAM), 2), seg=24); m.lathe([(2.75, 1.85), (2.75, 2.1), (2.5, 2.2)], GOLD, seg=24); m.lathe([(2.3, 2.1), (2.3, 4.3)], '4b2f6e', seg=24)
    for i in range(8): a = tau * (i + .5) / 8; m.cyl(.16, 2.2, (2.45 * cos(a), 2.45 * sin(a), 2.1), col=CREAM, seg=8)
    m.lathe([(3.2, 4.2), (3.25, 4.5), (2.2, 5.1), (1.1, 6.1), (.35, 7.6), (0, 7.7)], wedges((TEAL, CREAM), 2), seg=24); m.bulbs(around(3.22, 24, 4.35), .1, BULBS); m.ball(.42, (0, 0, 7.9), GOLD, 'shine')
    m.push((0, -1.7, 3.1)); m.ball(.72, col='c98b5e'); face(m, .72, lid='a86d45', lidded=.55, mouth='flat', look=(.4, -.3)); m.ball(.75, (0, .1, .28), NAVY, cut=.25); m.box((1.3, .5, .1), (0, -.55, .5), (14, 0, 0), NAVY); m.pop()           # who sells them has seen it all
    sign(m, 'TICKETS', 3.9, 1., (0, -3.1, 4.95), size=.62, rot=(-10, 0, 0), step=.42); m.box((1.9, .8, .14), (0, -2.75, 2.15), col=WOOD); return m


@model
def GameStall():
    """Everybody Loses. The prizes look sorry about it."""
    m = Model('GameStall'); m.box((7.4, 4.2, .3), (0, 0, .15), col=NAVY); m.box((7., .6, 1.5), (0, -1.9, .9), col=VIOLET, bevel=.1); m.box((7.3, .95, .2), (0, -1.95, 1.72), col=GOLD)
    for i in range(7): m.star(.34, .22, (-2.9 + i * .97, -2.24, .9), col=(GOLD, PINK)[i % 2])
    m.box((7., .3, 4.1), (0, 1.9, 2.2), col='4a2f7a'); [m.box((.3, 4., 4.1), (x * 3.4, 0, 2.2), col=VIOLET) for x in (-1, 1)]; [m.box((6.4, .9, .14), (0, 1.45, z), col=WOOD) for z in (1.5, 2.8)]
    for i in range(6): x = -2.6 + i * 1.04; c = (PINK, SKY, MINT, GOLD, CORAL, 'c9a0ff')[i]; plush(m, (x, 1.1, 1.95), mixed(c, 'ffffff', .25), .42); plush(m, (x, 1.1, 3.25), (GOLD, CORAL, PINK, SKY, MINT, 'c9a0ff')[i], .42)
    awning(m, 7.8, 5.2, 4.1, 1.1, (CORAL, CREAM), 10, -.25); m.box((7.1, .3, .9), (0, 1.9, 4.6), col='4a2f7a'); m.bulbs([(-3 + i * 1.2, -.9, 3.95) for i in range(6)], .14, BULBS); sign(m, 'EVERYBODY LOSES', 7., 1.35, (0, -2.1, 5.75), size=.8, step=.5); [m.cyl(.13, 4.2, (x * 3.5, -2.3, 0), col=GOLD, seg=8) for x in (-1, 1)]; return m


def plush(m, at, col, r):
    m.push(at); m.ball(r, (0, 0, .1), col, seg=12, rings=8, scale=(1, .9, 1)); m.ball(r * .8, (0, -.04, r * 1.45), col, seg=12, rings=8)
    for x in (-1, 1): m.ball(r * .33, (x * r * .6, 0, r * 2.05), col, seg=8, rings=6); m.ball(r * .15, (x * r * .3, -r * .74, r * 1.62), DARK, 'shine', 8, 6); m.ball(r * .32, (x * r * .9, -r * .35, r * .2), col, seg=8, rings=6)
    m.ball(r * .1, (0, -r * .86, r * 1.38), DARK, seg=6, rings=4); m.pop()


@model
def PopcornCart():
    m = Model('PopcornCart'); m.box((3.6, 2.1, 1.3), (0, 0, 1.25), col=CORAL, mat='shine', bevel=.18); m.text('POP', .85, (0, -1.1, 1.25), col=CREAM); m.box((3.8, 2.3, .2), (0, 0, 2.), col=GOLD)
    [m.cyl(.1, 2.2, (x * 1.6, y * .9, 2.05), col=GOLD, mat='metal', seg=8) for x in (-1, 1) for y in (-1, 1)]; rnd = random.Random(4)
    for i in range(60): m.ball(rnd.uniform(.17, .28), (rnd.uniform(-1.35, 1.35), rnd.uniform(-.75, .75), 2.15 + rnd.random() ** 1.3 * 1.15 * (1 - .0)), ('fff3cf', 'ffe29a', 'ffd064')[i % 3], seg=7, rings=5)
    m.ball(.16, (0, 0, 3.4), 'fff2b0', 'glow'); awning(m, 4.3, 3., 4.15, .7, (CORAL, CREAM), 8); awning_back = None
    for x in (-1.35, 1.35): m.ring(.72, .12, (x, -1.15, .72), (90, 0, 0), GOLD, seg=20); m.disc(.2, .25, (x, -1.15, .72), col=GOLD, side=DARK); [m.tube([(x, -1.15, .72), (x + .7 * cos(a), -1.15, .72 + .7 * sin(a))], .05, GOLD, seg=5) for a in np.arange(0, tau, tau / 8)]
    for x in (-1, 1): m.ring(.72, .12, (x * 1.35, 1.15, .72), (90, 0, 0), GOLD, seg=16)
    m.push((0, .1, 4.35)); popbox(m, 1.); m.pop(); return m


def popbox(m, k):
    """A box of popcorn that is very happy with itself."""
    m.push(scale=k); m.lathe([(.62, 0), (.95, 1.55), (.8, 1.6), (0, 1.4)], lambda j, i: (CORAL, CREAM)[i // 2 % 2] if j < 1 else CREAM, seg=16, rot=(0, 0, 11)); rnd = random.Random(9)
    for i in range(22): a = i * 2.4; r = .82 * (i / 22) ** .5; m.ball(rnd.uniform(.24, .36), (r * cos(a), r * sin(a), 1.62 + .42 * (1 - r)), ('fff3cf', 'ffe29a', 'ffd064')[i % 3], seg=7, rings=5)
    for x in (-1, 1): m.eye(.2, (x * .3, -.76, 1.05), look=(-x * .3, 0))
    m.flat([(.3 * cos(radians(a)), .26 * sin(radians(a))) for a in range(180, 361, 20)], .1, (0, -.76, .72), (-12, 0, 0), '5a1f3c'); m.pop()


@model
def CandyStand():
    """Cotton candy with a hairdo."""
    m = Model('CandyStand'); m.cyl(2.2, .3, col=NAVY, seg=24); m.lathe([(1.9, .3), (1.7, 2.1)], wedges((PINK, CREAM), 2), seg=20); m.lathe([(2.1, 2.1), (2.1, 2.35), (0, 2.35)], GOLD, seg=20)
    for i in range(6): a = (-.5, -.1, .3, pi - .3, pi + .1, pi + .5)[i]; cottonstick(m, (1.55 * cos(a), 1.55 * sin(a), 2.3), (PINK, SKY)[i % 2], .42)
    m.cyl(.35, 1.5, (0, .2, 2.3), col=CREAM, seg=12); puffs(m, (0, .2, 5.1), 2.1, PINK, 5); m.push((0, .2, 4.6)); face(m, 2.1, lid='ff62a2', lidded=.35, look=(-.3, .1)); m.pop()
    m.lathe([(2.3, 0), (2.35, .25), (1.4, .8), (0, 1.1)], wedges((CREAM, TEAL), 2), seg=20, at=(0, .2, 6.9), rot=(8, 6, 0)); m.ball(.3, (.1, .3, 8.1), GOLD, 'shine'); return m


def puffs(m, at, r, col, seed, n=26, light=None):
    rnd = random.Random(seed); m.ball(r * .8, at, col, seg=14, rings=10)
    for i in range(n): z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = (1 - z * z) ** .5; k = rnd.uniform(.36, .5); m.ball(r * k, tuple(at[j] + r * .66 * (q * cos(a), q * sin(a), z)[j] for j in range(3)), mixed(col, light or 'ffffff', .3 * (z * .5 + .5) + rnd.uniform(0, .12)), seg=9, rings=6)


def cottonstick(m, at, col, r): m.cyl(.07, .8, at, col=CREAM, seg=6); puffs(m, (at[0], at[1], at[2] + .8 + r * .6), r, col, int(at[0] * 10), 12)


@model
def Teacup():
    """Part of a set. Nobody knows who drinks from it."""
    m = Model('Teacup', sharp=42); m.lathe([(0, 0), (1.9, 0), (3.7, .45), (3.9, .62), (3.6, .66), (1.6, .3)], lambda j, i: (CREAM, CREAM, TEAL, GOLD, CREAM)[min(j, 4)], 'shine', 32)
    m.lathe([(0, .3), (1.3, .3), (1.35, .55), (2.2, 1.), (2.8, 2.), (3., 3.3), (3.12, 3.5), (2.85, 3.45), (2.65, 2.9), (0, 2.85)], lambda j, i: (CREAM, GOLD, (TEAL, CREAM)[i // 2 % 2], (TEAL, CREAM)[i // 2 % 2], CREAM, GOLD, CREAM, CREAM, '8a4a1e')[j], 'shine', 32)
    m.tube([(2.75, 0, 2.9), (4., 0, 3.1), (4.3, 0, 2.2), (3.6, 0, 1.4), (2.5, 0, 1.3)], .26, GOLD, 'shine', 8); m.push((0, 0, 2.)); [m.eye(.5, (x * .75, -2.72, .35), (0, 0, x * 12), lid=CREAM, lidded=.4, look=(-x * .2, .2)) for x in (-1, 1)]; m.tube([(.5 * cos(radians(a)), -2.66, .28 * sin(radians(a)) - .45) for a in range(200, 341, 20)], .09, '5a1f3c', seg=6); m.pop()
    m.tube([(1.2, .6, 2.6), (1.9, 1., 4.9)], .13, GOLD, 'metal', 8); m.bulbs(around(3.75, 20, .7), .09, BULBS); return m


@model
def PhotoBoard():
    """Put your head through here. Somebody already did."""
    m = Model('PhotoBoard'); m.box((6., .3, 5.2), (0, 0, 3.), col=SKY, bevel=.12); m.flat([(-2.9, .6), (2.9, .6), (2.9, 1.5), (1.2, 2.), (-.5, 1.4), (-2.9, 2.1)], .1, (0, -.19, 0), col='2f9c6a')
    for x, c, body in ((-1.45, '2bb7b3', 0), (1.45, GOLD, 1)):
        m.disc(.62, .12, (x, -.16, 4.1), col='241a38', side=GOLD)
        if body == 0: m.flat([(x - .9, .9), (x + .9, .9), (x + .7, 2.3), (x + 1.25, 3.3), (x + .5, 3.5), (x - .5, 3.5), (x - 1.25, 3.3), (x - .7, 2.3)], .14, (0, -.2, 0), col=CORAL); m.text('1st', .6, (x, -.3, 2.6), col=CREAM)        # a very strong somebody
        else: m.disc(1.1, .14, (x, -.2, 2.5), col='ffd23a', squash=.95); m.disc(.45, .1, (x - 1.0, -.22, 2.7), col='f0b41c'); m.flat([(x - .5, .9), (x + .5, .9), (x + .25, 1.6), (x - .25, 1.6)], .12, (0, -.18, 0), col='ff8420')          # and a duck
    m.push((1.45, -.1, 4.1)); m.ball(.5, col='a86a48'); face(m, .5, mouth='oh', look=(-.5, 0)); m.pop(); sign(m, 'YOU, BUT FUN', 5.6, 1., (0, -.05, 6.1), size=.62, step=.45); [m.tube([(x * 2.4, 0, .5), (x * 2.4, 1.8, 0)], .12, WOOD, seg=6) for x in (-1, 1)]; return m


# ---------------------------------------------------------------- small things
@model
def Lamp():
    m = Model('Lamp'); m.lathe([(.5, 0), (.5, .25), (.22, .6), (.14, 1.)], NAVY, seg=12); m.cyl(.11, 4.4, (0, 0, .9), col=NAVY, seg=8, bevel=0); m.ring(.2, .07, (0, 0, 2.4), col=GOLD, seg=12, sides=6)
    for x in (-1, 1): m.tube([(0, 0, 4.4), (x * .5, 0, 4.9), (x * .9, 0, 4.8)], .07, NAVY, seg=6); m.ball(.36, (x * .95, 0, 4.45), 'ffe3a0', 'glow', 12, 8); m.cyl(.22, .14, (x * .95, 0, 4.76), col=GOLD, seg=10)
    m.ball(.46, (0, 0, 5.65), 'ffe3a0', 'glow', 14, 10); m.cyl(.26, .16, (0, 0, 5.18), col=GOLD, seg=10); m.star(.3, .16, (0, 0, 6.35), col=GOLD); return m


@model
def Balloons():
    m = Model('Balloons'); rnd = random.Random(2); m.ball(.3, (0, 0, .25), DARK, seg=10, rings=6)
    for i in range(9):
        a, r = i * 2.4, .28 + .95 * (i / 9) ** .6; p = (r * cos(a), r * sin(a), 4.6 - .5 * r + .35 * rnd.random()); c = (CORAL, GOLD, SKY, PINK, MINT, VIOLET)[i % 6]
        m.ball(.52, p, c, 'shine', 12, 9, scale=(1, 1, 1.18)); m.cyl(.1, .14, (p[0], p[1], p[2] - .72), col=c, r2=.02, seg=6); m.tube([(p[0], p[1], p[2] - .7), (p[0] * .4, p[1] * .4, 2.2), (0, 0, .5)], .018, CREAM, seg=4)
    return m


@model
def TallSign():
    """You must be this tall. Nobody is."""
    m = Model('TallSign'); m.cyl(.9, .25, col=NAVY, seg=18); m.cyl(.13, 3.9, (0, .25, .2), col=GOLD, seg=8); m.box((1.5, .16, .9), (0, 0, .95), col=CREAM); m.text('NOPE', .44, (0, -.12, .95), col=RED, wide=1.3)
    m.push((0, 0, 2.5)); m.ball(.95, col=CORAL, mat='shine', seg=18, rings=12, scale=(1, .5, 1.1)); m.push(scale=(1, .55, 1)); face(m, .95, lid='c73548', lidded=.4, mouth='flat', look=(0, -.5)); m.pop(); m.pop()
    m.tube([(.8, 0, 2.5), (1.35, 0, 2.9), (1.3, 0, 3.75)], .12, CORAL, 'shine', 8); m.box((2., .5, .2), (1.9, 0, 3.9), col=CREAM, bevel=.08); [m.box((.34, .52, .2), (1.15 + k * .42, 0, 3.72), col=CREAM, bevel=.08) for k in range(4)]; return m


@model
def Bench():
    m = Model('Bench'); [m.box((2.6, .2, .09), (0, y, .62), col=(CORAL, CREAM, CORAL)[i], bevel=.03) for i, y in enumerate((-.28, 0, .28))]; [m.box((2.6, .09, .2), (0, .42 + z * .06, .9 + z), (-8, 0, 0), (CREAM, CORAL)[i], bevel=.03) for i, z in enumerate((0, .28))]
    for x in (-1.05, 1.05): m.tube([(x, -.42, 0), (x, -.4, .56), (x, .4, .56), (x, .55, 1.35)], .07, NAVY, seg=6); m.tube([(x, .4, .56), (x, .5, 0)], .07, NAVY, seg=6)
    return m


@model
def Bin():
    """It has had enough popcorn. See what happens when you drive past."""
    m = Model('Bin'); m.lathe([(.62, 0), (.72, .15), (.82, 1.5), (.9, 1.6), (.7, 1.62)], lambda j, i: (TEAL, (TEAL, '12867f')[i % 2], GOLD, GOLD)[j], seg=18); m.ball(.86, (0, 0, 1.62), TEAL, 'shine', 18, 8, cut=.0001)
    m.disc(.46, .24, (0, -.72, 1.72), (-20, 0, 0), '33122e', squash=.72); [m.eye(.2, (x * .34, -.5, 2.22), (-12, 0, 0), lid='12867f', lidded=.35) for x in (-1, 1)]; m.ball(.2, (0, -.86, 1.5), 'ff6f86', scale=(1.1, .8, .4)); rnd = random.Random(1)
    for i in range(7): a = rnd.uniform(0, tau); m.ball(.13, (1.0 * cos(a), 1.0 * sin(a), .1), ('fff3cf', 'ffd064')[i % 2], seg=6, rings=4)
    return m


@model
def CandyTree():
    """Cotton candy, and it grows here by itself."""
    m = Model('CandyTree'); m.lathe([(.12, 0), (.2, .2), (.75, 3.2), (0, 3.2)], wedges((CREAM, CORAL), 2), seg=12); puffs(m, (0, 0, 4.7), 1.75, PINK, 3, 24); return m


@model
def CandyTreeBlue():
    m = Model('CandyTreeBlue'); m.lathe([(.12, 0), (.2, .2), (.65, 2.6), (0, 2.6)], wedges((CREAM, TEAL), 2), seg=12); puffs(m, (0, 0, 3.7), 1.35, '7cc8ff', 8, 20); puffs(m, (.2, 0, 5.3), .85, 'b79bff', 9, 12); return m


@model
def Lollipop():
    m = Model('Lollipop'); m.cyl(.11, 3.4, col=CREAM, seg=8); m.push((0, 0, 4.5)); n = 30; m.lathe([(1.35, -.16), (1.42, 0), (1.35, .16)], CORAL, 'shine', n, rot=(90, 0, 0)); R = (1.35, 1.05, .75, .45, .15)
    for s in (-1, 1):
        for j in range(4): m.add([(r * cos(tau * i / n), s * (.16 + .1 * (1.35 - r)), r * sin(tau * i / n)) for r in R[j:j + 2] for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-s] for i in range(n)], lambda i, _, j=j: (CORAL, CREAM, GOLD)[(i + j * 4) // 5 % 3], 'shine')
        m.disc(.16, .1, (0, s * .28, 0), col=GOLD, seg=10)
    m.pop(); m.tube([(0, 0, 2.9), (.5, -.1, 3.2), (.55, 0, 2.7), (0, 0, 2.95), (-.5, -.1, 3.2), (-.55, 0, 2.7), (0, 0, 2.9)], .09, PINK, 'shine', 6); return m


@model
def Topiary():
    """A hedge that wanted to be a duck."""
    m = Model('Topiary'); m.box((1.9, 1.9, .9), (0, 0, .45), col=CREAM, bevel=.1); m.box((2.05, 2.05, .2), (0, 0, .88), col=CORAL); G = '2f9c5a'; puffs(m, (0, .15, 1.85), 1.05, G, 2, 20, '9be36a'); puffs(m, (0, -.55, 3.1), .66, G, 4, 14, '9be36a'); puffs(m, (0, 1.2, 2.3), .36, G, 6, 8, '9be36a')
    m.ball(.34, (0, -1.3, 3.0), 'ff8420', 'shine', 10, 6, scale=(1, 1, .34)); [m.eye(.16, (x * .27, -1.14, 3.38), (0, 0, x * 12)) for x in (-1, 1)]; return m


@model
def CandyCane():
    m = Model('CandyCane'); P = [(0, 0, z) for z in np.arange(0, 3.4, .28)] + [(.75 - .75 * cos(radians(a)), 0, 3.4 + .75 * sin(radians(a))) for a in range(0, 200, 18)]; m.tube(P, .22, lambda i: (CREAM, RED)[i % 2], 'shine', 10); m.ball(.22, P[-1], CREAM, 'shine', 10, 6); return m


@model
def BulbArch():
    """Goes over the road from one kerb to the other."""
    m = Model('BulbArch'); W = 11.6
    for x in (-1, 1): m.lathe([(1.1, 0), (1.1, .5), (.7, .9), (.42, 1.1)], lambda j, i: (NAVY, GOLD, NAVY)[j], seg=16, at=(x * W, 0, 0)); m.cyl(.36, 6.2, (x * W, 0, .8), col=CORAL, seg=12); m.star(.95, .5, (x * W, 0, 8.), col=GOLD); m.ring(.44, .12, (x * W, 0, 4.), col=GOLD, seg=14, sides=6)
    a = arc(0, 180, 30, W, 7, 0); P = [(x, 0, 7 + (z - 7) * .36) for x, _, z in a]; m.tube(P, .26, GOLD, 'shine', 8); Q = [(x, 0, 6. + (z - 7) * .36) for x, _, z in a]; m.tube(Q, .18, CORAL, 'shine', 8); [m.tube([P[i], Q[i]], .09, CREAM, seg=5) for i in range(1, 29, 2)]
    for s in (-1, 1): m.bulbs([(x, s * .3, z) for x, _, z in P], .17, BULBS); m.bulbs([(x, s * .22, z) for x, _, z in Q[1::2]], .13, BULBS)
    sign(m, 'HAVE FUN OR ELSE', 11.5, 1.9, (0, -.1, 9.6), size=1.1, step=.6); m.text('EXIT THROUGH THE GIFT SHOP', .8, (0, .22, 9.6), (0, 0, 180), 'fff2c9', 'neon', wide=10); return m


@model
def Fence():
    m = Model('Fence'); [m.cyl(.1, 1.2, (x, 0, 0), col=GOLD, mat='metal', seg=8) for x in (-1.5, 1.5)]; [m.ball(.16, (x, 0, 1.28), GOLD, 'shine', 8, 6) for x in (-1.5, 1.5)]; [m.cyl(.36, .08, (x, 0, 0), col=NAVY, seg=12) for x in (-1.5, 1.5)]
    m.tube([(-1.5 + 3 * t, 0, 1.05 - .42 * sin(pi * t)) for t in np.linspace(0, 1, 9)], .075, RED, seg=6); return m


@model
def Bunting():
    """Two poles and a string of little flags."""
    m = Model('Bunting'); [m.cyl(.12, 5.4, (x, 0, 0), col=(CREAM), seg=8) for x in (-4, 4)]; [m.ball(.24, (x, 0, 5.5), GOLD, 'shine', 10, 6) for x in (-4, 4)]; f = lambda t: (-4 + 8 * t, 0, 5.2 - 1.2 * sin(pi * t)); m.tube([f(t) for t in np.linspace(0, 1, 13)], .035, CREAM, seg=5)
    for i in range(10): x, _, z = f((i + .5) / 10); m.flat([(x - .34, z), (x, z - .8), (x + .34, z)], .05, col=(CORAL, GOLD, TEAL, PINK, SKY)[i % 5])
    return m


# ---------------------------------------------------------------- what reacts to the car
@model
def Trampoline():
    """Flat enough to drive over."""
    m = Model('Trampoline'); m.lathe([(3.5, 0), (3.5, .28), (3.2, .4), (2.75, .36)], lambda j, i: (VIOLET, GOLD, (CORAL, CREAM)[i // 2 % 2])[j], seg=32); m.lathe([(2.75, .36), (1.9, .3), (1., .27), (0, .26)], lambda j, i: (SKY, PINK, GOLD)[j], 'shine', 32); m.bulbs(around(3.42, 20, .34), .09, BULBS)
    for a in range(3): m.push(rot=(0, 0, a * 120)); m.add([(-.5, .55, .33), (.5, .55, .33), (0, 1.5, .33), (-.2, .1, .32), (.2, .1, .32), (.2, .55, .33), (-.2, .55, .33)], [(0, 1, 2), (3, 4, 5, 6)], 'ffffff', 'glow'); m.pop()
    return m


@model
def Striker_tower():
    """Hit it with the car. It's what everybody secretly wants."""
    m = Model('Striker_tower'); m.box((2.6, 2.6, .3), (0, 0, .15), col=NAVY); m.box((1.3, .5, 8.), (0, .5, 4.2), col=CREAM, bevel=.1); m.box((.34, .2, 7.2), (0, .22, 4.2), col=DARK)
    for i, (w, c) in enumerate((('WEAK', SKY), ('MEH', MINT), ('OK', GOLD), ('OUCH', 'ff8a1e'), ('SORRY', CORAL))): m.box((.95, .14, .42), ((-1) ** i * .78, .2, 1.9 + i * 1.3), col=c, bevel=.05); m.text(w, .26, ((-1) ** i * .78, .1, 1.9 + i * 1.3), col=NAVY, wide=.85)
    m.lathe([(0, 0), (.9, 0), (.84, .22), (.62, .62), (.3, .86), (0, .9)], GOLD, 'metal', 20, (0, .35, 8.5)); m.ball(.14, (0, .35, 9.45), GOLD, 'metal', 8, 6); m.cyl(.7, .4, (0, -.75, .25), col=CORAL, cap=RED, seg=18); m.bulbs([(x * .6, .2, 1. + k * .8) for x in (-1, 1) for k in range(9)], .09, BULBS); m.star(.8, .4, (0, .5, 10.3), col=CORAL); return m


@model
def Striker_puck():
    m = Model('Striker_puck'); m.ball(.34, (0, .12, 1.), RED, 'shine', 12, 8, scale=(1.2, .8, 1)); [m.eye(.12, (x * .14, -.18, 1.08)) for x in (-1, 1)]; return m


@model
def Jack_box():
    m = Model('Jack_box'); m.box((2., 2., 1.8), (0, 0, .95), col=VIOLET, bevel=.14)
    for i in range(4): m.push(rot=(0, 0, i * 90)); m.star(.6, .3, (0, -1.02, .95), col=GOLD); m.pop()
    m.box((2.15, 2.15, .2), (0, 0, .15), col=GOLD); m.box((2., .18, 2.), (0, 1.15, 2.7), (-14, 0, 0), CORAL, bevel=.06); m.tube([(1., 0, 1.), (1.5, 0, 1.), (1.5, -.5, 1.)], .08, GOLD, 'metal', 6); m.ball(.17, (1.5, -.6, 1.), RED, 'shine', 8, 6); return m


@model
def Jack_goose():
    """Nobody expects the goose."""
    m = Model('Jack_goose'); m.tube([(.62 * cos(t * 1.3), .62 * sin(t * 1.3), t * .115) for t in np.arange(0, 17, .55)], .09, 'cfd6e6', 'metal', 6); m.push((0, 0, 2.)); m.ball(.75, (0, 0, .3), 'fffaf0', seg=14, rings=10, scale=(1, 1, .8)); m.tube([(0, 0, .6), (0, .12, 1.3), (0, -.05, 2.), (0, -.2, 2.3)], [.38, .26, .24, .28], 'fffaf0', seg=10); m.ball(.44, (0, -.3, 2.5), 'fffaf0', seg=14, rings=10)
    for x in (-1, 1): m.eye(.15, (x * .2, -.62, 2.72), lid='fffaf0', lidded=.0); m.box((.34, .1, .09), (x * .2, -.7, 2.94), (0, x * 24, 0), DARK, bevel=.02); m.ball(.6, (x * .85, .05, .55), 'fffaf0', seg=10, rings=6, scale=(.9, .3, .45), rot=(0, x * -35, 0))
    m.ball(.3, (0, -.85, 2.5), 'ff8420', 'shine', 10, 6, scale=(.8, 1.3, .3)); m.ball(.27, (0, -.8, 2.28), 'e26a10', 'shine', 10, 6, scale=(.8, 1.2, .26), rot=(20, 0, 0)); m.lathe([(.3, 0), (.06, .8), (0, .85)], wedges((TEAL, GOLD), 2), seg=12, at=(0, -.2, 2.85), rot=(8, 0, 0)); m.ring(.36, .12, (0, .02, 1.0), col=CORAL, seg=14, sides=6); m.pop(); return m


@model
def Bumper():
    """Out of a pinball machine, and still at work."""
    m = Model('Bumper'); m.lathe([(1.5, 0), (1.5, .25), (1.1, .4), (1., 1.3)], lambda j, i: (GOLD, GOLD, (CREAM, CORAL)[i // 2 % 2])[j], seg=24); m.ring(1.32, .2, (0, 0, .85), col='ffffff', mat='shine', seg=24); m.lathe([(1.05, 1.25), (1.75, 1.4), (1.7, 1.75), (1.1, 2.15), (0, 2.3)], lambda j, i: (GOLD, TEAL, TEAL, CREAM)[j], 'shine', 24); m.bulbs(around(1.72, 14, 1.58), .12, BULBS); m.push((0, 0, 2.28), (-90, 0, 0)); m.star(.75, .3, col=CORAL); m.pop(); return m


@model
def Pinwheel_pole():
    m = Model('Pinwheel_pole'); m.cyl(.09, 3.4, (0, .15, 0), col=CREAM, seg=8); m.cyl(.3, .12, (0, .15, 0), col=NAVY, seg=10); return m


@model
def Pinwheel_wheel():
    """Turns about Y, 3.3 m up."""
    m = Model('Pinwheel_wheel')
    for i in range(6): m.push(rot=(0, i * 60, 0)); m.add([(0, -.05, 0), (.1, -.05, 1.25), (.75, -.28, .95), (0, .02, 0), (.1, .02, 1.25), (.75, -.21, .95)], [(0, 1, 2)[::-1], (3, 4, 5), (0, 3, 5, 2), (2, 5, 4, 1), (1, 4, 3, 0)], (CORAL, GOLD, TEAL, PINK, SKY, VIOLET)[i], 'shine'); m.pop()
    m.ball(.17, (0, -.14, 0), GOLD, 'shine', 10, 6); return m


# ---------------------------------------------------------------- on the ground
@model
def Spilled():
    m = Model('Spilled'); rnd = random.Random(3)
    for i in range(9): a = i * 2.4; r = .14 * i ** .5 + .02; m.ball(rnd.uniform(.1, .17), (r * cos(a), r * sin(a), .09), ('fff3cf', 'ffe29a', 'ffd064')[i % 3], seg=6, rings=4)
    return m


@model
def Grass():
    m = Model('Grass', shade=False); rnd = random.Random(6)
    for i in range(7): a = i * 2.4; r = .05 + .05 * i; h = rnd.uniform(.35, .62); x, y = r * cos(a), r * sin(a); c = mixed('1f8a7a', '8ff0c0', rnd.random()); t = (cos(a + 1.3) * .05, sin(a + 1.3) * .05); m.tube([(x, y, 0), (x + cos(a) * .05, y + sin(a) * .05, h * .6), (x + cos(a) * .17, y + sin(a) * .17, h)], [.05, .04, .008], c, seg=3)
    return m


@model
def NightFlower():
    m = Model('NightFlower', shade=False); m.tube([(0, 0, 0), (.04, 0, .3), (0, 0, .55)], .022, '2f9c6a', seg=4)
    for i in range(5): a = tau * i / 5; m.ball(.11, (.12 * cos(a), .12 * sin(a), .58), PINK, seg=6, rings=4, scale=(1, 1, .5))
    m.ball(.08, (0, 0, .62), 'ffe08a', 'glow', 6, 4); return m


# ---------------------------------------------------------------- the gate between two lands
@model
def Gate():
    """Tunnel of Mild Concern: you drive into the mouth, which is a little worried about it. 22 m between its cheeks."""
    m = Model('Gate', sharp=42); IN = 11.4; n = 28
    prof = lambda a, rx, rz: (rx * cos(a), rz * sin(a))
    # the face around the hole, thick and round
    ringP = []; K = [(12., 11.2, -1.2), (13., 12.4, -2.6), (15.4, 15.6, -2.9), (17.4, 18., -1.2), (17.9, 18.7, 1.4), (17., 17.8, 4.), (12., 11.2, 4.4)]
    P = [(*prof(pi * i / n, rx, rz)[:1], y, prof(pi * i / n, rx, rz)[1]) for rx, rz, y in K for i in range(n + 1)]; w = n + 1
    F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(K) - 1) for i in range(n)] + [((len(K) - 1) * w + i, (len(K) - 1) * w + i + 1, i + 1, i) for i in range(n)]
    V, VD = '8b62e0', '6a43c0'; m.add(P, [f[::-1] for f in F], lambda i, c: 'a63a78' if i < n else V if i < 5 * n else VD if i < 6 * n else '4a1638', 'shine')
    for x in (-1, 1): m.lathe([(3.1, -1), (3.3, 0), (3.0, 1.2), (1.6, 2.1), (0, 2.3)], V, 'shine', 20, (x * 15.1, 0, 0)); m.cyl(.9, 1.6, (x * 16.2, -1., 17.2), (0, x * 24, 0), GOLD, r2=.2, seg=12)
    # eyes on top, looking down at what comes in
    for x in (-1, 1): m.eye(3.4, (x * 4.9, -1.6, 18.2), lid=VD, lidded=.34, look=(-x * .15, -.75)); m.box((6.2, 1.5, 1.2), (x * 5.2, -2.6, 22.6), (0, x * -15, 0), '4a2c96', bevel=.5)
    # two teeth and a tongue that is the road
    for x in (-1, 1): m.box((2.4, 1., 2.7), (x * 1.5, -1.2, 10.5), col='fff6e2', bevel=.35)
    m.bulbs([(18.1 * cos(pi * i / 30), 1., 18.9 * sin(pi * i / 30)) for i in range(1, 30)], .4, BULBS); m.bulbs([(12.1 * cos(pi * i / 24), -2., 11.4 * sin(pi * i / 24)) for i in range(1, 24)], .26, (BULB,)); return m


@model
def Rolling_wheel():
    """The small Ferris wheel that got away. 1 unit is 1 m, it is 22 m high and rolls about Y."""
    m = Model('Rolling_wheel', sharp=40); R = 10
    for y in (-1.3, 1.3):
        m.ring(R, .42, (0, y, 0), (90, 0, 0), CORAL, 'shine', 40, 8); m.ring(R * .55, .22, (0, y, 0), (90, 0, 0), TEAL, 'shine', 28, 6); [m.tube([(0, y, 0), (R * cos(tau * i / 8), y, R * sin(tau * i / 8))], .2, CREAM, seg=6) for i in range(8)]; s = -1 if y < 0 else 1; m.bulbs([(R * cos(t), y + s * .44, R * sin(t)) for t in np.arange(0, tau, tau / 28)], .2, BULBS)
        m.push((0, y * 1.5, 0), (0, 0, 0 if y < 0 else 180)); m.ball(2.3, col=GOLD, mat='shine', scale=(1, .6, 1)); m.push(scale=(1, .62, 1)); face(m, 2.3, mouth='grin', look=(.2, .2)); m.pop(); m.pop()
    for i in range(8): a = tau * (i + .5) / 8; c = (CORAL, GOLD, SKY, VIOLET)[i % 4]; m.push((R * .86 * cos(a), 0, R * .86 * sin(a)), (90, 0, 0)); m.lathe([(0, -1.1), (1., -1.), (1.45, -.4), (1.45, .4), (1., 1.), (0, 1.1)], lambda j, k, c=c: '2a2350' if j == 2 else c, 'shine', 14); m.pop()
    return m


@model
def Firework():
    """A rocket with second thoughts. Falls in the finale."""
    m = Model('Firework'); m.cyl(.5, 2.1, (0, 0, .6), col=CORAL, seg=14); m.lathe([(.62, 0), (0, 1.1)], GOLD, seg=14, at=(0, 0, 2.7)); m.cyl(.07, 2.6, (.45, 0, -1.6), col=WOOD, seg=6); [m.ring(.52, .09, (0, 0, z), col=CREAM, seg=14, sides=6) for z in (1., 1.6, 2.3)]; m.push((0, 0, 1.75)); [m.eye(.2, (x * .2, -.48, .1)) for x in (-1, 1)]; m.disc(.12, .1, (0, -.52, -.28), col='5a1f3c', seg=10); m.pop(); return m

def claw(shut):
    """What Rigged Rita plays with. Its middle is where it grabs, and the cable goes up into the night."""
    m = Model('Claw_shut' if shut else 'Claw_open'); m.cyl(.16, 34, (0, 0, 7.6), col='c9d2e0', mat='metal', seg=8); m.cyl(1.5, 1.5, (0, 0, 5.6), col=VIOLET, mat='shine', seg=24, bevel=.25); m.cyl(1.75, .4, (0, 0, 5.9), col=GOLD, mat='shine', seg=24, bevel=.12); m.ball(1.25, (0, 0, 5.5), CORAL, 'shine', 20, 12); m.cyl(.5, .8, (0, 0, 7.), col=GOLD, mat='shine', seg=14)
    m.bulbs([(1.56 * cos(a), 1.56 * sin(a), 6.7) for a in np.arange(0, tau, tau / 12)], .16, BULBS)
    for i in range(4):
        a = tau * i / 4 + pi / 4; path = [(1.0, 5.4), (2.5, 4.7), (2.9, 3.0), (2.2, 1.3), (.75, .25)] if shut else [(1.0, 5.4), (3.0, 5.2), (4.3, 3.9), (4.75, 2.1), (4.1, .35)]
        m.tube([(r * cos(a), r * sin(a), z) for r, z in path], .36, 'e4eaf4', 'metal', 10); m.ball(.5, (path[0][0] * cos(a), path[0][0] * sin(a), path[0][1]), GOLD, 'shine', 12, 8); m.ball(.52, (path[-1][0] * cos(a), path[-1][0] * sin(a), path[-1][1]), RED, 'shine', 12, 8)
    if shut: plush(m, (0, 0, 1.6), PINK, 1.5)
    return m
@model
def Claw_open(): return claw(False)
@model
def Claw_shut(): return claw(True)


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if not a.startswith('-')]; book = HERE.parent / 'glb' / 'park.json'; notes = json.loads(book.read_text()) if book.exists() else {}
    for name, f in MODELS.items():
        if want and name not in want: continue
        n = save(f(), 'Park'); notes[name] = {k: v for k, v in n.items() if k != 'name'}; print(n)
    book.write_text(json.dumps(notes, indent=0, sort_keys=True))
