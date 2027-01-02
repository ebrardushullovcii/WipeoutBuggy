"""The Big Nap: a bed as big as a country, and somebody is asleep in it. python3 nap.py [names] builds all or only some, and sheet.py takes pictures of them."""
import sys
from kit import *
NIGHT = False
CREAM, PEACH, ROSE, BERRY, MINT, TEAL, SKY, BLUE, NAVY, LILAC, PLUM, BUTTER, GOLD, RED, LEAF, LEAF2, WOOD, WOOD2, STEEL, DARK = 'fff1d6', 'ffb48a', 'f79ab4', 'd9577f', 'a8e0c4', '3fb0a5', '9fd0f2', '5a8fd8', '33406f', 'c6b2f0', '8763c8', 'ffe08a', 'ffb92e', 'e5484d', '6fb86a', '9ad47f', 'c98b56', 'a86c3f', 'dbe4ee', '3a3550'
CLOTH = (ROSE, SKY, BUTTER, MINT, LILAC, PEACH)
MODELS = {}
def model(f): MODELS[f.__name__] = f; return f
def around(r, n, z, start=0.): return [(r * cos(tau * i / n + start), r * sin(tau * i / n + start), z) for i in range(n)]


def stitch(m, pts, col=CREAM, r=.09, step=.9, gap=.45, closed=False):
    """A seam: short thick threads along a path. It is on everything here."""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else []); at, on = 0., True; left = step * (1 - gap); start = P[0]
    for a, b in zip(P, P[1:]):
        d = (b - a).length; go = 0.; u = (b - a) / d if d else Vector((0, 0, 0))
        while go < d - 1e-6:
            n = min(left, d - go); q = a + u * (go + n)
            left -= n; go += n
            if left < 1e-6:
                if on and (q - start).length > r: m.tube([tuple(start), tuple(q)], r, col, seg=5)
                on = not on; left = step * (1 - gap) if on else step * gap; start = q
    return m


def pillow(m, w, d, h, at=(0, 0, 0), rot=(0, 0, 0), col=CREAM, edge=ROSE, n=12, dent=0., spots=None, tuft=False, stripes=None):
    """Full in the middle, thin at the rim, with corners that stick out. dent is where a head has been."""
    def p(i, j, s):
        u, v = 2 * i / n - 1, 2 * j / n - 1; f = max((1 - u ** 4) * (1 - v ** 4), 0) ** .55; z = s * h / 2 * f
        if s > 0: z -= dent * h * math.exp(-(u * u + v * v) * 5)
        if tuft and s > 0: z -= h * .16 * max(0, cos(u * pi * 1.5) * cos(v * pi * 1.5)) ** 6
        return u * w / 2 * (1 - .09 * (1 - v * v)), v * d / 2 * (1 - .09 * (1 - u * u)), z
    c = (lambda i, q: spots if spots and (int((q[0] / w + 2) * 7) + int((q[1] / d + 2) * 7)) % 2 == 0 else col) if not stripes else (lambda i, q: stripes[int((q[0] / w + 2) * 9) % len(stripes)])
    m.push(at, rot)
    for s in (1, -1):
        P = [p(i, j, s) for j in range(n + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
        m.add(P, [f if s > 0 else f[::-1] for f in F], c)
    rim = [p(i, 0, 1) for i in range(n)] + [p(n, j, 1) for j in range(n)] + [p(n - i, n, 1) for i in range(n)] + [p(0, n - j, 1) for j in range(n)]
    m.tube(rim, max(min(w, d) * .022, .12), edge, seg=7, closed=True); return m.pop()


def button(m, r, at=(0, 0, 0), rot=(0, 0, 0), col=BERRY, thread=CREAM, holes=4):
    m.push(at, rot); m.lathe([(0, 0), (r * .96, 0), (r, r * .08), (r, r * .2), (r * .92, r * .3), (r * .76, r * .3), (r * .68, r * .18), (0, r * .15)], col, 'shine', 28)
    H = [(sx * r * .2, sy * r * .2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for x, y in H: m.cyl(r * .1, .02, (x, y, r * .165), col=DARK, seg=10, bevel=0)
    for a, b in ((0, 2), (1, 3)): m.tube([(*H[a], r * .17), (H[a][0] * .5, H[a][1] * .5, r * .26), (H[b][0] * .5, H[b][1] * .5, r * .26), (*H[b], r * .17)], r * .05, thread, seg=5)
    return m.pop()


def shut_eye(m, r, at, rot=(0, 0, 0), col=DARK, lashes=3, thick=.14):
    """Everybody here is asleep."""
    m.push(at, rot); m.tube([(r * cos(radians(a)), 0, -r * .5 * sin(radians(a)) ** 1) for a in range(0, 181, 20)], r * thick, col, seg=6)
    for i in range(lashes): a = radians(40 + 100 * i / max(lashes - 1, 1)); m.tube([(r * cos(a), 0, -r * .5 * sin(a)), (r * 1.28 * cos(a), -.05, -r * .5 * sin(a) - r * .32)], r * thick * .7, col, seg=5)
    return m.pop()


def smile(m, w, at, rot=(0, 0, 0), col=DARK, r=.1): m.push(at, rot); m.tube([(w * (i / 8 - .5), 0, -w * .22 * (1 - (2 * i / 8 - 1) ** 2)) for i in range(9)], r, col, seg=6); return m.pop()


def zzz(m, at, s=1., col='fff6d0'):
    for i in range(3): m.text('Z', s * (1 + i * .5), (at[0] + i * s * .9, at[1], at[2] + i * s * 1.25), (0, 12 - i * 8, 0), col, 'neon', .2)


# ---------------------------------------------------------------- big sights
@model
def Snooze_clock():
    """An alarm clock that has given up. Its hands are a file of their own and turn, but it never rings."""
    m = Model('Snooze_clock'); m.push((0, 0, 17)); m.push(rot=(90, 0, 0)); m.lathe([(0, -4.2), (11, -4.2), (13, -3), (13.4, 0), (13, 3), (12.2, 4), (11, 4.3), (10.8, 3.4), (0, 3.4)], lambda j, i: CREAM if j >= 7 else TEAL, 'shine', 48); m.pop()
    m.ring(11.7, .75, (0, -4.1, 0), (90, 0, 0), GOLD, 'metal', 48, 10)
    for i in range(12): a = tau * i / 12; m.push((9.2 * sin(a), -3.55, 9.2 * cos(a))); m.box(((1.1, .5, 2.2) if i % 3 == 0 else (.6, .5, 1.3)), rot=(0, degrees(a), 0), col=NAVY if i % 3 == 0 else TEAL, bevel=.2); m.pop()
    for x in (-1, 1): shut_eye(m, 1.9, (x * 4.3, -3.7, 2.6), thick=.16)
    m.ball(.7, (0, -3.7, 0), ROSE, 'shine', 12, 8); smile(m, 4.4, (0, -3.7, -3.6), r=.34); [m.ball(1.3, (x * 6.5, -3.2, -1.2), 'ffa9a0', seg=14, rings=6, scale=(1, .3, .7)) for x in (-1, 1)]; m.pop()
    for x in (-1, 1):
        m.push((x * 7.4, 0, 30.5), (0, x * 27, 0)); m.cyl(.7, 2.4, (0, 0, -2), col=GOLD, mat='metal', seg=12); m.ball(5.2, (0, 0, 0), GOLD, 'metal', 24, 10, cut=.0001); m.ring(5.15, .4, (0, 0, .1), col='e09a10', mat='metal', seg=30); m.ball(.8, (0, 0, 5.3), TEAL, 'shine', 12, 8); m.pop()
        m.push((x * 8.2, 0, 4.8), (0, -x * 24, 0)); m.cyl(1.1, 6.4, (0, 0, -5.2), col=GOLD, mat='metal', seg=14, r2=1.5); m.ball(1.7, (0, 0, -4.4), RED, 'shine', 16, 10); m.pop()
    m.tube(arc(20, 160, 9, 5.2, 31), .55, GOLD, 'metal', 8); m.cyl(.45, 3.6, (0, 0, 29.6), col=GOLD, mat='metal', seg=10); m.box((3.2, 1.8, 1.6), (0, 0, 33.4), col=RED, mat='shine', bevel=.5)
    pillow(m, 20, 14, 4, (0, 1, .9), (0, 0, 8), col=LILAC, edge=PLUM, spots='d8c9f6'); m.text('IN A MINUTE', 1.5, (0, -3.72, 10.8), col=BERRY, depth=.2, wide=8); return m
@model
def Snooze_hands():
    m = Model('Snooze_hands')
    for a, l, w in ((-58, 6.4, .8), (64, 8.6, .55)): m.push(rot=(0, a, 0)); m.box((w, .35, l), (0, 0, l / 2 - .8), col=NAVY, mat='shine', bevel=.15); m.disc(w * 1.3, .36, (0, 0, l * .72), col=NAVY, mat='shine', seg=18); m.pop()
    m.ball(.8, (0, -.1, 0), GOLD, 'metal', 14, 8); return m


@model
def Slipper():
    """A rabbit that somebody wears on the left foot."""
    m = Model('Slipper'); n = 20
    m.ball(8, (0, 1, 1.1), BERRY, seg=30, rings=6, scale=(.86, 1.62, .2)); m.ball(7.6, (0, 1, 2.3), CREAM, seg=30, rings=8, scale=(.86, 1.62, .24)); stitch(m, [(7.0 * .88 * cos(tau * i / 40), 1 + 7.0 * 1.72 * sin(tau * i / 40), 1.7) for i in range(40)], CREAM, .2, 2., .4, True)
    m.ball(8, (0, -4.6, 2.2), ROSE, seg=28, rings=14, scale=(.94, 1.04, .98), cut=-.02); m.push((0, 2.6, 7.2), (62, 0, 0)); m.ring(5.6, 1.25, col='fff8ea', seg=30, sides=10); m.ball(5.4, (0, 0, -.5), PLUM, seg=24, rings=4, scale=(1, 1, .2)); m.pop()
    for x in (-1, 1):
        m.push((x * 3.2, -4.4, 9.4), (-16, x * 20, 0)); m.ball(2.3, (0, 0, 5.4), ROSE, seg=18, rings=14, scale=(1, .55, 2.9)); m.ball(1.5, (0, -.75, 5.4), 'ffd0dc', seg=16, rings=10, scale=(1, .5, 3.1)); m.pop()
        shut_eye(m, 1.25, (x * 3., -12.1, 5.7), (0, 0, x * 18), thick=.17); m.ball(1.2, (x * 4.6, -10.8, 3.9), 'ff8f9d', seg=14, rings=6, scale=(1, .5, .7), rot=(0, 0, x * 34))
    m.ball(1.1, (0, -13., 4.7), BERRY, 'shine', 14, 9, scale=(1.2, .8, .85)); smile(m, 2.6, (0, -12.85, 3.5), r=.2); m.ball(2.9, (0, 14.2, 3.4), 'fff8ea', seg=18, rings=12)
    for x in (-1, 1): m.tube([(x * 1.2, -12.9, 4.1), (x * 4.6, -13.6, 4.6)], .1, DARK, seg=5); m.tube([(x * 1.2, -12.9, 3.8), (x * 4.6, -13.5, 3.4)], .1, DARK, seg=5)
    return m


@model
def Snack_plate():
    """A sandwich as big as a house and the milk that goes with it. Somebody has been here already."""
    m = Model('Snack_plate'); m.lathe([(0, .2), (9, .2), (10, .5), (15, 1.9), (15.6, 2.3), (14.8, 2.5), (10, 1.2), (0, 1.1)], lambda j, i: SKY if j in (3, 4) and i % 4 < 2 else 'fffaf0', 'shine', 48)
    for k, (z, h, c, s) in enumerate(((1.2, 2.3, 'f6d9a0', 0), (3.5, .7, LEAF2, .9), (4.1, .8, GOLD, .5), (4.9, 1.1, RED, .1), (6.0, .7, 'ffe9a8', .6), (6.7, 2.4, 'f6d9a0', 0))):
        o = [(-8 - s, -6.4), (8 + s, -6.4), (8 + s, -1), (6.4 + s, .2), (6.9 + s, 1.8), (4.9 + s, 2.6), (4.6 + s, 4.4), (2.4 + s, 4.7), (1.6 + s, 6.6), (-8 - s, 6.6)]; m.push((-1, .6, z + h / 2), (-90, 0, 0)); m.flat([(x, -y) for x, y in o][::-1], h, col=c, side='c98a4b' if k in (0, 5) else c, bevel=.03); m.pop()
    m.tube([(-3, -1, 8.6), (-3, -1, 13)], .22, WOOD, seg=6); m.ball(1.1, (-3, -1, 11), LEAF, 'shine', 14, 10); m.ball(.42, (-3, -2., 11), RED, 'shine', 8, 6)
    for i, (x, y, r) in enumerate(((9, 7, 1.1), (11, 5, .7), (7.6, 9.4, .8), (12, -3, .6), (5, 10.6, .55))): m.ball(r, (x, y, 1.6 + r * .4), 'e8b976', seg=8, rings=6, scale=(1, .9, .7))
    m.push((15.5, 9, 0)); m.lathe([(0, .3), (4.2, .3), (4.4, .6), (5, 15), (4.7, 15), (4.2, 1.1), (0, 1.1)], 'bfe3f6', 'shine', 28); m.cyl(4.62, 9.2, (0, 0, 1.2), col='fffaf2', seg=28, r2=4.86, cap='ffffff'); m.tube([(-1, 0, 9), (1.8, .6, 19), (4.8, .9, 20.6)], .62, 'ffffff', seg=10); m.pop()
    for x in (-1, 1): m.push((-1 + x * 3, -6.15, 2.4)); shut_eye(m, .9, (0, 0, .2), thick=.18); m.pop()
    smile(m, 2., (-1, -6.1, 1.9), r=.16); return m


@model
def Story_books():
    """A pile of bedtime stories. Nobody has ever heard the end."""
    m = Model('Story_books'); z = 0
    for i, (w, d, h, c, t, a) in enumerate(((27, 19, 4.6, BERRY, 'ONCE UPON A TIME', -5), (24, 17, 3.8, TEAL, 'ZZZ: THE MUSICAL', 7), (25, 16, 4.4, NAVY, 'THE SHEEP STRIKE', -3), (21, 15, 3.4, GOLD, 'CHAPTER ONE AGAIN', 11))):
        m.push((0, 0, z), (0, 0, a)); m.box((w, d, .6), (0, 0, .3), col=c, bevel=.2); m.box((w, d, .6), (0, 0, h - .3), col=c, bevel=.2); m.box((w, .7, h), (0, -d / 2 + .1, h / 2), col=c, bevel=.25); m.box((w - 1, d - .9, h - 1.1), (0, .1, h / 2), col='fff6df', bevel=.05)
        for k in range(3): m.box((w - .9, d - .8, .08), (0, .12, h * (.3 + .2 * k)), col='e6d3ac', bevel=0)
        m.text(t, h * .42, (0, -d / 2 - .32, h / 2), col=CREAM if c != GOLD else NAVY, wide=w * .78, depth=.14); [m.box((.5, .8, h), (x * w * .44, -d / 2 + .06, h / 2), col=GOLD if c != GOLD else BERRY, bevel=.1) for x in (-1, 1)]; m.pop(); z += h
    m.push((0, 0, z), (0, 0, -4)); m.box((28, 18, .6), (0, 0, .4), col=PLUM, bevel=.2)
    for x in (-1, 1): m.add([(0, -8.4, .7), (x * 5, -8.4, 2.4), (x * 10, -8.4, 2.1), (x * 13.4, -8.4, 1.), (0, 8.4, .7), (x * 5, 8.4, 2.4), (x * 10, 8.4, 2.1), (x * 13.4, 8.4, 1.), (0, -8.4, .7), (x * 13.4, -8.4, .7), (x * 13.4, 8.4, .7), (0, 8.4, .7)], [q if x > 0 else q[::-1] for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 9, 3, 2, 1), (4, 5, 6, 7, 10), (3, 9, 10, 7))], 'fff8e4'); [m.box((7, .5, .1), (x * 7.6, 5.6 - k * 1.7, 2.36), (0, x * 5, 0), 'bfae94', bevel=0) for k in range(3)]
    m.pop(); return m
@model
def Story_popup():
    """The castle that stands up out of the page. It goes up and down by itself."""
    m = Model('Story_popup')
    def wall(x, y, w, h, c, roof=None):
        m.box((w, .5, h), (x, y, h / 2), col=c, bevel=.08); [m.box((w / 5, .52, .9), (x - w * .4 + k * w * .4, y, h + .35), col=c, bevel=.05) for k in range(3)]
        if roof: m.flat([(-w * .66, 0), (w * .66, 0), (0, w * 1.3)], .5, (x, y, h + .5), col=roof); m.tube([(x, y, h + w * 1.2), (x, y, h + w * 1.3 + 2)], .1, WOOD, seg=5); m.flat([(0, 0), (2, .6), (0, 1.2)], .15, (x, y, h + w * 1.3 + .9), col=RED)
    wall(0, 1.5, 9, 7, ROSE); wall(-5, .6, 3.4, 10, LILAC, PLUM); wall(5, .6, 3.4, 10, LILAC, PLUM); wall(0, 2.6, 3.8, 13, SKY, BLUE); wall(0, -1, 6, 3.4, PEACH)
    m.flat([(-1.3, 0), (1.3, 0), (1.3, 2), (.9, 2.8), (0, 3.2), (-.9, 2.8), (-1.3, 2)], .3, (0, -1.3, 0), col=WOOD2); [shut_eye(m, .9, (x * 2.1, 1.1, 5.2), thick=.17) for x in (-1, 1)]; smile(m, 1.7, (0, 1.1, 4.3), r=.16)
    for x, y, s in ((-9, -2, 1.), (9, -2, 1.2), (8, 3, .9)): m.flat([(-.4, 0), (.4, 0), (.4, 1.4), (1.6, 1.4), (0, 4.6), (-1.6, 1.4), (-.4, 1.4)], .4, (x, y, 0), col=LEAF)
    return m


# ---------------------------------------------------------------- giants at the horizon
@model
def Toes():
    """Somebody's foot sticks out of the blanket. It belongs to the one who is asleep, and it is 60 metres tall."""
    m = Model('Toes'); skin, skin2 = 'f3b48e', 'e79a78'
    for s in (-1, 1):
        m.push((s * 27, 0, 0), (0, 0, s * -9)); m.ball(17, (0, 3, 22), skin, seg=30, rings=18, scale=(1, .62, 1.7))
        for i, (x, z, r) in enumerate(((-11.5, 54, 6.6), (-2.4, 56.5, 4.9), (4.6, 54.4, 4.4), (10.6, 50.6, 4.), (15.4, 45.4, 3.5))): m.ball(r, (x * s, -1, z), skin, seg=20, rings=14, scale=(1, 1, 1.18)); m.ball(r * .62, (x * s, -r * .1 - 1, z + r * .78), 'ffd9c4', 'shine', 16, 8, scale=(1, 1.15, .6))
        m.ball(10, (0, -4.6, 30), skin2, seg=22, rings=12, scale=(1.05, .6, 1.2)); m.ball(8, (0, -4.4, 10), skin2, seg=20, rings=10, scale=(1.05, .6, .8)); m.pop()
    P = [(x, y) for x, y in ((-62, 20), (62, 20))]
    m.ball(46, (0, 26, -4), SKY, seg=40, rings=14, scale=(1.5, .9, .62)); m.ball(30, (0, 6, -6), CREAM, seg=36, rings=8, scale=(1.9, .7, .62)); m.push((27, -12.4, 30), (0, 0, -9)); m.box((7, .8, 15), rot=(0, 32, 0), col='ffe3b8', bevel=.3); m.box((7.1, .9, 5), rot=(0, 32, 0), col='f4c98f', bevel=.3); m.pop(); return m
@model
def Teddy():
    """Sits at the edge of the bed and keeps watch. With his eyes shut."""
    m = Model('Teddy'); c, c2, s = 'c98d55', 'f0cf9b', 'fff1d6'
    m.ball(27, (0, 2, 24), c, seg=34, rings=20, scale=(1, .88, 1.05)); m.ball(18, (0, -12, 22), c2, seg=28, rings=16, scale=(1, .66, 1.1)); m.ball(22, (0, -1, 64), c, seg=34, rings=20, scale=(1.08, .96, .94)); m.ball(10, (0, -19, 58), c2, seg=24, rings=14, scale=(1.15, .8, .82))
    for x in (-1, 1):
        m.ball(8.6, (x * 18, 0, 82), c, seg=22, rings=14, scale=(1, .6, 1)); m.ball(5.6, (x * 18.2, -3.6, 82), 'f2a79a', seg=18, rings=10, scale=(1, .5, 1)); m.ball(10, (x * 20, -26, 9), c, seg=24, rings=16, scale=(1, 1.5, 1)); m.ball(7, (x * 20.5, -38, 10), c2, seg=20, rings=10, scale=(1, .6, 1.1)); m.ball(8.4, (x * 27, -9, 32), c, seg=20, rings=14, scale=(.95, 1, 1.9), rot=(28, x * -28, 0))
        shut_eye(m, 4., (x * 9, -21.4, 68), (0, 0, x * 14), thick=.17, lashes=0)
    m.ball(3.2, (0, -27, 61), DARK, 'shine', 16, 10, scale=(1.3, .7, .85)); m.tube([(0, -27.6, 58.5), (0, -26.9, 55.5)], .5, DARK, seg=6); smile(m, 7, (0, -26.4, 55.6), r=.5); stitch(m, [(0, -24.5 + .02 * (k - 7) ** 2, 8 + k * 2.2) for k in range(14)], s, .5, 4., .4)
    m.push((11, -20.2, 30), (0, 0, 22)); m.box((11, 1.2, 11), rot=(0, 12, 0), col=TEAL, bevel=.5); m.push(rot=(0, 12, 0)); stitch(m, [(-4.7, -.8, -4.7), (4.7, -.8, -4.7), (4.7, -.8, 4.7), (-4.7, -.8, 4.7)], s, .35, 2.4, .4, True); m.pop(); m.pop()
    m.push((0, -15, 44)); [m.ball(7.5, (x * 7.6, 0, 0), BERRY, seg=18, rings=10, scale=(1.1, .5, .75), rot=(0, x * 14, 0)) for x in (-1, 1)]; m.ball(3.4, (0, -2, 0), 'b83a62', seg=14, rings=9); m.pop(); return m
@model
def Pillows():
    """The mountains of this country."""
    m = Model('Pillows'); pillow(m, 96, 62, 34, (0, 0, 13), (0, 0, 4), 'fff6e6', ROSE, 14, tuft=False); pillow(m, 78, 54, 30, (-5, 2, 38), (0, 5, -9), SKY, 'ffffff', 14, stripes=(SKY, SKY, 'e4f3fc')); pillow(m, 62, 46, 26, (6, 0, 61), (0, -7, 12), BUTTER, PEACH, 14, spots='fff1bd'); pillow(m, 44, 36, 20, (0, 0, 80), (0, 9, -6), LILAC, PLUM, 12, dent=.2); return m
@model
def BedLamp():
    """It's on, because of the monsters."""
    m = Model('BedLamp'); m.lathe([(0, 0), (20, 0), (21, 2), (18, 5), (8, 8), (4.6, 12), (4, 20), (8, 27), (9.6, 34), (7, 42), (3.6, 47), (3, 64), (0, 64)], lambda j, i: (TEAL, TEAL, '2f968c')[j % 3], 'shine', 36); m.ring(8.8, 1., (0, 0, 27.4), col=GOLD, mat='metal', seg=36)
    m.lathe([(36, 62), (20, 102), (19, 102), (34, 62.6)], lambda j, i: ('ffd98a', 'ffcb6a')[i // 3 % 2], 'neon', 48); m.ring(36, 1.2, (0, 0, 62), col=BERRY, seg=48); m.ring(19.6, 1., (0, 0, 102), col=BERRY, seg=40); m.ball(9, (0, 0, 72), 'fff2c0', 'glow', 20, 12)
    for i in range(24): a = tau * i / 24; m.ball(1.5, (35.8 * cos(a), 35.8 * sin(a), 58.8), BERRY, seg=8, rings=6)
    m.tube([(12, -12, 66), (12.6, -12.6, 46)], .35, CREAM, seg=5); m.ball(1.8, (12.6, -12.6, 44.6), GOLD, 'metal', 12, 8); [shut_eye(m, 2.2, (x * 3.9, -8.8, 35.5), (0, 0, x * 24), thick=.18) for x in (-1, 1)]; smile(m, 3.6, (0, -9.7, 32), r=.34); return m


# ---------------------------------------------------------------- things to drive into
@model
def Button():
    """Sewn on so tight that it throws you back. Lies flat on a cushion of thread."""
    m = Model('Button'); m.lathe([(3.6, 0), (3.2, .5), (1.6, .7)], 'e9dcc0', seg=20); button(m, 4.2, (0, 0, .55), col=BERRY); return m
@model
def ButtonBlue():
    m = Model('ButtonBlue'); m.lathe([(2.8, 0), (2.5, .5), (1.2, .7)], 'e9dcc0', seg=18); button(m, 3.3, (0, 0, .5), (0, 0, 30), BLUE); return m
@model
def Spring():
    """It has come out of the mattress."""
    m = Model('Spring'); m.lathe([(2.6, -.1), (2.2, .35), (1.5, .1), (0, .02)], 'e8cfa0', seg=14); m.tube([((1.7 - .35 * (i / 60)) * cos(tau * i / 12), (1.7 - .35 * (i / 60)) * sin(tau * i / 12), .2 + i * .062) for i in range(61)], .17, STEEL, 'metal', 7); pillow(m, 4.4, 4.4, 1.1, (0, 0, 4.2), (0, 0, 20), BUTTER, GOLD, 8)
    for i in range(7): a = tau * i / 7 + .3; m.tube([(2.3 * cos(a), 2.3 * sin(a), .2), (3.1 * cos(a), 3.1 * sin(a), .35)], .09, CREAM, seg=5)
    return m


def block(name, letters, cols):
    m = Model(name); m.box((3.4, 3.4, 3.4), (0, 0, 1.7), col='f3d6a4', bevel=.32)
    for i, a in enumerate((0, 90, 180, 270)): m.push((0, 0, 1.7), (0, 0, a)); m.box((2.7, .12, 2.7), (0, -1.7, 0), col=cols[i % 2], bevel=.05); m.box((2.3, .14, 2.3), (0, -1.72, 0), col='fff3d8', bevel=.05); m.text(letters[i], 2.1, (0, -1.82, 0), col=cols[i % 2], depth=.14); m.pop()
    m.push((0, 0, 3.4), (-90, 0, 0)); m.box((2.7, .12, 2.7), (0, 0, 0), col=cols[1], bevel=.05); m.star(1.1, .3, (0, -.06, 0), col=BUTTER, mat='matt'); m.pop(); return m
@model
def BlockZ(): return block('BlockZ', 'ZZZZ', (RED, BLUE))
@model
def BlockA(): return block('BlockA', 'ABAB', (TEAL, PLUM))
@model
def BlockO(): return block('BlockO', 'OHNO', (BLUE, GOLD))


@model
def Domino():
    m = Model('Domino'); m.box((2.8, .9, 5.6), (0, 0, 2.8), col='fff6e2', mat='shine', bevel=.22); m.box((2.2, .94, .14), (0, 0, 2.8), col=NAVY, bevel=0)
    for y in (-.46, .46): [m.disc(.27, .06, (x, y, z), col=NAVY, seg=12) for x, z in ((-.6, 4.8), (.6, 3.7), (0, 4.25), (-.6, 1.9), (.6, .8), (-.6, .8), (.6, 1.9))]
    return m
@model
def SockBall():
    """Two socks that still have each other. He's jealous."""
    m = Model('SockBall'); m.ball(1.9, (0, 0, 1.6), TEAL, seg=20, rings=14, scale=(1.1, 1, .88)); m.ring(1.5, .5, (.3, -.5, 2.), (58, 20, 0), CREAM, seg=20, sides=8); m.ring(1.0, .42, (.3, -1.0, 2.3), (58, 20, 0), TEAL, seg=18, sides=8); m.ball(.9, (-1.6, -.9, 1.), BERRY, seg=12, rings=8, scale=(1.2, .9, .8)); return m
@model
def YarnBall():
    m = Model('YarnBall'); m.ball(2.3, (0, 0, 2.3), ROSE, seg=22, rings=14)
    for i in range(13): a = i * 43; m.ring(2.3, .17, (0, 0, 2.3), (a, a * 1.7, a * .6), ('ff8fb0', BERRY, 'ffc2d2')[i % 3], seg=26, sides=5)
    m.tube([(2, -.6, .3), (3.1, -1.4, .15), (3.9, -.6, .15), (4.8, -1.2, .15), (5.6, -.7, .15)], .17, BERRY, seg=6); return m
@model
def YarnBlue():
    m = Model('YarnBlue'); m.ball(1.9, (0, 0, 1.9), BLUE, seg=20, rings=12)
    for i in range(12): a = i * 47; m.ring(1.9, .15, (0, 0, 1.9), (a, a * 1.9, a * .5), (SKY, '3f6fc0', '86b8ee')[i % 3], seg=24, sides=5)
    return m
@model
def Sheep():
    """Number 437. It has been waiting for its turn since midnight."""
    m = Model('Sheep'); wool = 'fff7ea'
    for i, (x, y, z, r) in enumerate(((0, 0, 2.6, 1.9), (0, -1.3, 2.9, 1.35), (0, 1.4, 2.8, 1.4), (1.1, -.2, 2.5, 1.3), (-1.1, -.2, 2.5, 1.3), (.8, 1.1, 3.1, 1.1), (-.8, 1.1, 3.1, 1.1), (.8, -.9, 3.3, 1.1), (-.8, -.9, 3.3, 1.1), (0, .2, 3.8, 1.3), (0, 2.5, 3., .65))): m.ball(r, (x, y, z), wool if i % 3 else 'f3e6d2', seg=14, rings=10)
    for x in (-1, 1): [m.cyl(.3, 1.5, (x * .8, y, 0), col=DARK, seg=8) for y in (-.9, 1.1)]; m.ball(.5, (x * 1.15, -2.9, 3.9), '5a4a66', seg=10, rings=8, scale=(1.5, .6, .6), rot=(0, x * 24, 0)); shut_eye(m, .3, (x * .42, -3.78, 3.78), (0, 0, x * 22), 'fff1d6', 2, .2)
    m.ball(1., (0, -2.9, 3.5), '5a4a66', seg=18, rings=12, scale=(.9, 1, 1.15)); m.ball(.85, (0, -2.5, 4.5), wool, seg=12, rings=8); smile(m, .7, (0, -3.86, 3.05), col='fff1d6', r=.06)
    m.push((1.9, .1, 2.7), (0, 0, 90)); m.disc(.95, .14, (0, -.45, 0), col=BUTTER, seg=18); m.text('437', .8, (0, -.55, 0), col=NAVY, depth=.06); m.pop(); m.push((-1.9, .1, 2.7), (0, 0, -90)); m.disc(.95, .14, (0, -.45, 0), col=BUTTER, seg=18); m.text('437', .8, (0, -.55, 0), col=NAVY, depth=.06); m.pop(); return m
@model
def PillowSmall():
    m = Model('PillowSmall'); pillow(m, 6.4, 4.8, 2.3, (0, 0, .95), (0, 0, 8), 'fff6e6', ROSE, 10, dent=.18, tuft=False); pillow(m, 5.2, 4.2, 2., (.3, .2, 2.75), (3, -6, -14), LILAC, PLUM, 10, spots='d8c9f6'); return m
@model
def Duck():
    """Came along from the bath and hasn't found the way back."""
    m = Model('Duck'); y = 'ffd23f'; m.ball(2.6, (0, .3, 1.9), y, 'shine', 24, 14, scale=(1, 1.2, .78)); m.ball(1.1, (0, 3., 2.9), y, 'shine', 14, 10, scale=(.8, 1, .8), rot=(40, 0, 0)); m.ball(1.75, (0, -1.3, 4.5), y, 'shine', 22, 14); m.ball(.8, (0, -3.0, 4.2), 'ff8a2b', 'shine', 16, 10, scale=(1.15, 1, .42)); m.ball(.45, (0, -.9, 6.3), y, 'shine', 10, 8, scale=(.6, 1, 1))
    for x in (-1, 1): m.ball(1.3, (x * 2.3, .6, 2.3), 'ffc21f', 'shine', 14, 10, scale=(.4, 1.25, .8), rot=(-14, 0, 0)); shut_eye(m, .42, (x * .85, -2.78, 4.95), (0, 0, x * 28), thick=.17, lashes=2)
    return m
@model
def Thimble():
    m = Model('Thimble'); m.lathe([(1.5, 0), (1.62, .1), (1.62, .5), (1.45, .6), (1.15, 2.7), (.8, 3.1), (0, 3.2)], STEEL, 'metal', 24)
    for k in range(4): [m.ball(.11, (r * cos(tau * i / 12 + k * .26), r * sin(tau * i / 12 + k * .26), 1.0 + k * .48), '8d97ab', 'metal', 6, 4) for r in (1.42 - k * .07,) for i in range(12)]
    m.ring(1.56, .1, (0, 0, .3), col=GOLD, mat='metal', seg=24, sides=6); return m
@model
def NightLight():
    """A mushroom with a plug. It glows all night so that nobody trips over the sheep."""
    m = Model('NightLight'); m.lathe([(1.3, 0), (1.5, .3), (1.0, 1.1), (.85, 2.6), (1.1, 3.1)], 'fff3dc', seg=18); m.lathe([(0, 2.7), (3.1, 2.8), (3.3, 3.2), (2.9, 4.5), (1.7, 5.5), (0, 5.9)], lambda j, i: 'ffe1b0' if j == 0 else 'ff8f6b', 'neon', 26)
    for i in range(8): a = tau * i / 8 + .2; h = (i * 3 % 4) * .42; R = 3.02 - h * .72; m.ball(.42, (R * cos(a), R * sin(a), 3.7 + h), 'fff6d8', 'glow', 9, 6, scale=(1, 1, .8))
    [shut_eye(m, .26, (x * .4, -.95, 1.95), (0, 0, x * 18), thick=.2, lashes=0) for x in (-1, 1)]; smile(m, .55, (0, -1., 1.5), r=.06); return m


# ---------------------------------------------------------------- bigger things of the small places
@model
def PillowFort():
    """No grown-ups. There's a password, and everybody has forgotten it."""
    m = Model('PillowFort')
    for x in (-1, 1): pillow(m, 9, 8, 3.2, (x * 6.5, 1, 1.4), (0, 0, x * 5), ROSE if x < 0 else MINT, CREAM, 10); pillow(m, 8.4, 7.4, 3., (x * 6.6, 1, 3.9), (0, x * 4, -x * 6), SKY if x < 0 else BUTTER, CREAM, 10); pillow(m, 7.6, 7., 2.8, (x * 6.4, 1.2, 6.1), (0, -x * 3, x * 9), LILAC if x < 0 else PEACH, CREAM, 10)
    pillow(m, 10, 6, 2.8, (0, 5.2, 3.4), (90, 0, 0), BLUE, CREAM, 10); N = 12; P = [((i / N - .5) * 20, (j / 4 - .5) * 11 + .6, 8.3 + 2.3 * (1 - (2 * i / N - 1) ** 2) - .5 * (j % 4 == 0) + .25 * sin(i * 1.9) - (1.4 if i in (0, N) else 0)) for j in range(5) for i in range(N + 1)]
    F = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(4) for i in range(N)]; m.add(P, F, lambda i, q: (BERRY, CREAM)[int(q[0] / 1.7 + 30) % 2]); m.add([(x, y, z - .18) for x, y, z in P], [f[::-1] for f in F], 'b8476a')
    m.push((0, -4.9, 6.2)); m.box((6.6, .3, 1.7), rot=(0, -4, 0), col=WOOD, bevel=.12); m.push(rot=(0, -4, 0)); m.text('NO BEDTIME', 1., (0, -.2, 0), col=CREAM, wide=5.8); m.pop(); m.pop(); m.cyl(.5, .9, (1.6, -4.6, 0), col=NAVY, seg=14); m.ball(.55, (1.6, -4.6, 1.3), 'fff0a8', 'glow', 12, 8); return m
@model
def CardHouse():
    m = Model('CardHouse')
    def card(at, rot, k): m.push(at, rot); m.box((3.6, .1, 5.2), (0, 0, 2.6), col='fffaf0', bevel=.03); m.box((3., .13, 4.6), (0, 0, 2.6), col=(RED, BLUE, PLUM)[k % 3], bevel=.02); m.box((2.5, .15, 4.1), (0, 0, 2.6), col='fffaf0', bevel=.02); [m.star(.9, .24, (0, y, 2.6), col=(RED, BLUE, PLUM)[k % 3], mat='matt', points=4) for y in (-.05, .05)]; m.pop()
    k = 0
    for row, n in enumerate((3, 2, 1)):
        z = row * 5.05
        for i in range(n):
            y = (i - (n - 1) / 2) * 3.2; card((0, y - 1.35, z), (-15, 0, 0), k); card((0, y + 1.35, z), (15, 0, 0), k + 1); k += 2
        if n > 1: m.box((3.7, 3.2 * (n - 1) + 3, .12), (0, 0, z + 5.05), col='fffaf0', bevel=.03)
    return m
@model
def Train():
    """Goes round and round since Christmas. The driver is a peg and asleep."""
    m = Model('Train')
    for i, (c, a) in enumerate(((RED, 0), (BLUE, 27), (GOLD, 52), (TEAL, 77))):
        A = radians(a - 90); m.push((15 * cos(A), 15 * sin(A), .5), (0, 0, a + 90)); m.box((2.6, 5, .6), (0, 0, .8), col=WOOD, bevel=.15); [m.push((x * 1.35, y, .55), (0, 90, 0)) and m.cyl(.72, .34, (0, 0, -.17), col=(CREAM, BERRY)[i % 2], seg=16) and m.pop() for x in (-1, 1) for y in (-1.5, 1.5)]
        if i == 0: m.push((0, -.8, 2.1), (90, 0, 0)); m.cyl(1.05, 3.2, (0, 0, -1.2), col=c, mat='shine', seg=18); m.pop(); m.box((2.4, 1.9, 3.), (0, 1.5, 2.5), col=c, mat='shine', bevel=.2); m.box((2.9, 2.5, .4), (0, 1.5, 4.2), col=CREAM, bevel=.15); m.cyl(.34, 1.3, (0, -2., 2.9), col=GOLD, mat='shine', seg=12, r2=.6); m.ball(.3, (0, -3., 2.1), 'fff0a8', 'glow', 10, 7); m.push((0, -2.95, 2.5)); [shut_eye(m, .28, (x * .45, 0, .05), thick=.2, lashes=0) for x in (-1, 1)]; m.pop()
        else: m.box((2.5, 4.4, 1.5), (0, 0, 1.8), col=c, mat='shine', bevel=.2); [m.ball(.8, (x * .6, y, 2.9), (ROSE, MINT, BUTTER, LILAC)[(i + k) % 4], 'shine', 12, 8) for k, (x, y) in enumerate(((-1, -1.2), (1, -.5), (-.6, .6), (.8, 1.3)))]
        m.pop()
    return m
@model
def Rails():
    m = Model('Rails')
    for i in range(36): a = tau * i / 36; m.box((4.2, 1.1, .24), (15 * cos(a), 15 * sin(a), .14), (0, 0, degrees(a)), WOOD if i % 2 else WOOD2, bevel=.06)
    for r in (13.9, 16.1): m.ring(r, .2, (0, 0, .42), col='e2c08c', seg=60, sides=6)
    m.cyl(1.3, .3, (0, 0, 0), col=CREAM, seg=18); m.cyl(.24, 5.4, (0, 0, .2), col=WOOD, seg=8); board = m.push((0, 0, 5.2)); m.box((6.4, .4, 2), col=NAVY, bevel=.15); m.text('SLEEPER', 1.15, (0, -.26, 0), col=BUTTER, wide=5.6); m.text('SLEEPER', 1.15, (0, .26, 0), (0, 0, 180), BUTTER, wide=5.6); m.pop(); return m
@model
def Glasses():
    """Somebody fell asleep while reading."""
    m = Model('Glasses')
    for x in (-1, 1): m.push((x * 4.6, 0, 3.6), (84, 0, 0)); m.ring(3.5, .42, col=BERRY, mat='shine', seg=32, sides=8); m.pop(); m.disc(3.3, .1, (x * 4.6, 0, 3.6), (-6, 0, 0), 'cfeaf7', 'shine', 28); m.tube([(x * 8, .2, 5), (x * 8.6, 4, 4.6), (x * 8.6, 9, 3.2), (x * 8.4, 11, .9)], .38, BERRY, 'shine', 8)
    m.tube(arc(20, 160, 7, 1.5, 4.2), .36, BERRY, 'shine', 8); return m
@model
def Cookie():
    m = Model('Cookie'); n = 30; o = []
    for i in range(n): a = tau * i / n; r = 6.2 * (1 + .03 * sin(i * 2.7)); x, y = r * cos(a), r * sin(a); d = math.sqrt((x - 5.2) ** 2 + (y - 3.4) ** 2); o.append((x - (5.2 - x) * 0 - max(0, 3.1 - d) * .9, y - max(0, 3.1 - d) * .6))
    m.push((0, 0, .75), (-90, 0, 0)); m.flat([(x, -y) for x, y in o][::-1], 1.5, col='d99a55', side='c2813f', bevel=.09); m.pop()
    for i in range(11): a = i * 2.4; r = 1.3 * math.sqrt(i + .4); m.ball(.62, (r * cos(a) * 1.0 - .7, r * sin(a) - .5, 1.5), '5a3424', 'shine', 8, 6, scale=(1, .9, .6), rot=(0, 0, i * 40))
    for i, (x, y, r) in enumerate(((5.8, 4.2, .6), (7.1, 3, .4), (6.4, 5.8, .35), (8, 4.9, .5), (4.9, 6.6, .4))): m.ball(r, (x, y, r * .5), 'e8b976', seg=7, rings=5)
    return m
@model
def Cup():
    """Cocoa. It was hot when the story began."""
    m = Model('Cup'); m.lathe([(0, 0), (5.6, 0), (6.4, .5), (6.2, .8), (0, .7)], CREAM, 'shine', 32); m.lathe([(0, .7), (2.8, .7), (3.9, 2), (4.2, 6.2), (3.85, 6.2), (3.6, 5.4)], lambda j, i: PEACH if j < 5 else CREAM, 'shine', 30); m.cyl(3.7, .1, (0, 0, 5.35), col='7a4630', mat='shine', seg=28, bevel=0); m.push((4.9, 0, 3.8), (90, 0, 0)); m.ring(1.5, .4, col=PEACH, mat='shine', seg=20, sides=8); m.pop()
    [m.box((1.3, 1.2, .8), (x, y, 5.6), (8, 10, a), 'fff6f2', bevel=.25) for x, y, a in ((-1, .4, 20), (1.1, -.7, 50), (.5, 1.5, 5))]; [shut_eye(m, .55, (x * 1.3, -4.02, 3.9), (0, 0, x * 18), thick=.18) for x in (-1, 1)]; smile(m, 1.1, (0, -4.14, 3.1), r=.11); return m
@model
def SheepFence():
    """This is where they jump. One after the other, please."""
    m = Model('SheepFence'); [m.box((1, .8, 3.8), (x * 4.4, 0, 1.9), col=WOOD, bevel=.2) for x in (-1, 1)]; [m.ball(.62, (x * 4.4, 0, 4), RED, seg=12, rings=8) for x in (-1, 1)]; [m.box((8.6, .4, .8), (0, 0, z), (0, a, 0), 'f0dcb0', bevel=.15) for z, a in ((1.2, 2), (2.7, -2))]; m.box((4.6, .3, 1.5), (0, -.35, 2), (0, -3, 0), NAVY, bevel=.12); m.text('NEXT: 438', .9, (0, -.55, 2), (0, -3, 0), BUTTER, wide=4); return m


# ---------------------------------------------------------------- along the road
PINS = (RED, BLUE, GOLD, TEAL, PLUM)
def pin(name, col, lean): m = Model(name); m.push(rot=(0, lean, 0)); m.cyl(.16, 8.4, (0, 0, -.4), col=STEEL, mat='metal', seg=8, bevel=.02); m.ball(1.15, (0, 0, 8.6), col, 'shine', 18, 12); m.pop(); m.lathe([(.9, -.05), (.5, .16), (.2, .05)], 'e9dcc0', seg=10); return m
@model
def PinRed(): return pin('PinRed', RED, 7)
@model
def PinBlue(): return pin('PinBlue', BLUE, -9)
@model
def PinGold(): return pin('PinGold', GOLD, 4)
@model
def FeltTree():
    """Cut out of felt and sewn together by somebody with a lot of patience."""
    m = Model('FeltTree'); m.cyl(.62, 2.6, (0, 0, 0), col=WOOD, seg=10, r2=.5)
    for i, (r, z, h) in enumerate(((3.5, 1.9, 3.2), (2.8, 4.3, 2.9), (2., 6.5, 2.7))): m.lathe([(r * .5, z + .1), (r, z), (r * .96, z + .35), (0, z + h)], (LEAF, LEAF2, LEAF)[i], seg=10); stitch(m, [(r * .86 * cos(tau * k / 20), r * .86 * sin(tau * k / 20), z + .68) for k in range(20)], CREAM, .09, .9, .45, True)
    m.star(1., .4, (0, 0, 9.5), col=GOLD, mat='matt'); return m
@model
def PomTree():
    """A pompom on a pencil."""
    m = Model('PomTree'); m.cyl(.46, 5.4, (0, 0, 0), col=GOLD, seg=6, bevel=0); m.cyl(.48, .7, (0, 0, 4.7), col=STEEL, mat='metal', seg=12, bevel=.02)
    for i in range(34): t = (i + .5) / 34; a = i * 2.4; r = math.sqrt(1 - (1 - 2 * t) ** 2); m.ball(.95, (1.75 * r * cos(a), 1.75 * r * sin(a), 7.3 + 1.75 * (1 - 2 * t)), (ROSE, 'ffb6c9', BERRY)[i % 3], seg=7, rings=5)
    return m
@model
def PomMint():
    m = Model('PomMint'); m.cyl(.4, 4.2, (0, 0, 0), col=RED, seg=6, bevel=0)
    for i in range(28): t = (i + .5) / 28; a = i * 2.4; r = math.sqrt(1 - (1 - 2 * t) ** 2); m.ball(.85, (1.4 * r * cos(a), 1.4 * r * sin(a), 5.7 + 1.4 * (1 - 2 * t)), (MINT, TEAL, 'c8f0dc')[i % 3], seg=7, rings=5)
    return m
@model
def Spool():
    m = Model('Spool'); m.cyl(1.9, .6, (0, 0, 0), col=WOOD, seg=22, bevel=.14); m.cyl(1.9, .6, (0, 0, 3.4), col=WOOD, seg=22, bevel=.14); m.cyl(.5, .1, (0, 0, 4), col=WOOD2, seg=12, bevel=0)
    for i in range(9): m.ring(1.32, .2, (0, 0, .76 + i * .31), (3 * (-1) ** i, 0, 0), (TEAL, '37a096', '55c4b8')[i % 3], seg=22, sides=6)
    m.tube([(1.4, 0, 1), (2.2, -.6, .2), (3.2, -.4, .12), (4, -1.2, .12)], .12, TEAL, seg=5); return m
@model
def SafetyPin():
    m = Model('SafetyPin'); m.tube([(4.2, 0, .5), (-3.2, 0, .5)] + [(-4.2 + .9 * cos(radians(a)), 0, 1.3 + .8 * sin(radians(a))) for a in range(-90, -360, -30)] + [(-3.2, 0, 2.3), (4., 0, 2.5)], .2, STEEL, 'metal', 7); m.box((1.5, .9, 2.7), (4.4, 0, 1.5), col=GOLD, mat='metal', bevel=.3); return m
@model
def PinCushion():
    """Looks like a tomato, feels like a cactus."""
    m = Model('PinCushion'); m.lathe([(0, 0), (1.9, .1), (3., 1.2), (3.1, 2.2), (2.3, 3.4), (.8, 3.5), (0, 3.2)], lambda j, i: (RED, 'cf3a44')[i // 3 % 2], seg=24); [m.ball(.9, (.9 * cos(a), .9 * sin(a), 3.6), LEAF, seg=8, rings=5, scale=(1.3, .5, .2), rot=(0, 0, degrees(a))) for a in (tau * i / 6 for i in range(6))]
    for i in range(9): a = i * 2.4; e = .5 + .12 * i % .9; d = (cos(a) * cos(e), sin(a) * cos(e), sin(e)); p = (2.6 * d[0], 2.6 * d[1], 1.7 + 1.7 * d[2]); q = (4.5 * d[0], 4.5 * d[1], 1.7 + 3.9 * d[2]); m.tube([p, q], .07, STEEL, 'metal', 5); m.ball(.34, q, PINS[i % 5], 'shine', 9, 6)
    return m
@model
def Crayon():
    m = Model('Crayon'); m.push(rot=(4, -6, 0)); m.cyl(.8, 5.2, (0, 0, -.2), col=BLUE, seg=14, bevel=.05); m.cyl(.83, .5, (0, 0, .6), col=NAVY, seg=14, bevel=0); m.cyl(.83, .5, (0, 0, 4.), col=NAVY, seg=14, bevel=0); m.lathe([(.66, 5), (.28, 6.2), (0, 6.3)], BLUE, seg=14); m.pop(); return m
@model
def KnitFlower():
    m = Model('KnitFlower', shade=False); m.tube([(0, 0, 0), (.1, 0, 1), (0, .1, 1.7)], .09, LEAF, seg=5); m.push((0, .05, 1.8), (-24, 0, 0)); [m.ring(.36, .13, (.55 * cos(tau * i / 5), 0, .55 * sin(tau * i / 5)), (90, 0, 0), (ROSE, BUTTER)[0], seg=9, sides=5) for i in range(5)]; m.ball(.28, (0, -.08, 0), GOLD, seg=8, rings=6); m.pop(); return m
@model
def Tuft():
    """Where the stuffing comes out."""
    m = Model('Tuft', shade=False); [m.tube([(0, 0, 0), (.22 * cos(a), .22 * sin(a), h * .6), (.5 * cos(a + .3), .5 * sin(a + .3), h)], [.07, .06, .02], (CREAM, BUTTER, ROSE)[i % 3], seg=4) for i, (a, h) in enumerate((i * 1.05, .7 + .3 * (i % 3)) for i in range(6))]; return m
@model
def Feather():
    m = Model('Feather', shade=False); n = 7; P = [(0, 0, .05)] + [(.34 * sin(pi * i / n) ** .7 * s, -1 + 2 * i / n, .06 + .16 * sin(pi * i / n) * (1 if s else .6) + .1 * (i / n)) for i in range(1, n) for s in (-1, 0, 1)] + [(0, 1, .2)]
    F = [q for i in range(n - 2) for a in (1 + i * 3,) for q in ((a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4))]; m.add(P, F, 'ffffff'); m.add([(x, y, z - .01) for x, y, z in P], [f[::-1] for f in F], 'f6ece0'); m.tube([(0, -1.5, .04), (0, 0, .2), (0, .9, .2)], .035, 'efe3cf', seg=4); return m


# ---------------------------------------------------------------- what comes by, and the way out
@model
def Paw():
    """The cat isn't allowed on the bed. Its foot is down, its arm goes up to where the cat is."""
    m = Model('Paw'); f, f2 = 'f2a65a', 'd98438'; m.ball(4.6, (0, -.4, 2.9), 'fff3df', seg=26, rings=14, scale=(1.1, 1.22, .74))
    for i, x in enumerate((-3.1, -1.1, 1.1, 3.1)): m.ball(1.75, (x, -4.4 + abs(x) * .28, 1.7), 'fff3df', seg=14, rings=10, scale=(.9, 1.15, .95))
    for x in (-2.1, 0, 2.1): m.tube([(x, -6. + abs(x) * .25, 2.5), (x, -4.2, 3.5)], .1, 'd9b48a', seg=5)
    m.tube([(0, .6, 3.6), (0, 2, 12), (0, 4, 22), (0, 9, 44)], [3.9, 3.7, 4.2, 5.4], lambda i: f, seg=18)
    for k in range(7): z = 8 + k * 5; m.ring(4.05 + k * .2, .5, (0, 1.4 + k * 1.15, z), (-14, 0, 0), f2, seg=22, sides=6, turn=360)
    return m
@model
def Ridge():
    """Somebody turns over, and this is what the blanket does."""
    m = Model('Ridge'); n, k = 26, 12; L, W, H = 62, 22, 9.5; P = [((i / n - .5) * L, (j / k - .5) * W * (1 + .06 * sin(i * 1.3)), H * (.5 + .5 * cos(pi * (2 * j / k - 1))) * max(1 - (2 * i / n - 1) ** 6, 0) * (.9 + .12 * sin(i * .9)) - .4) for j in range(k + 1) for i in range(n + 1)]
    m.add(P, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], lambda i, q: CLOTH[(int(q[0] / 10 + 9) + 2 * int(q[1] / 8 + 9)) % 6])
    for x in range(-2, 3): stitch(m, [(x * 10.2, (j / 12 - .5) * W * .94, H * (.5 + .5 * cos(pi * (j / 6 - 1))) * .99 - .1) for j in range(13)], CREAM, .22, 2.2, .4)
    return m
@model
def Gate():
    """The way out of bed: a zip."""
    m = Model('Gate')
    for x in (-1, 1): pillow(m, 11, 9, 4.4, (x * 16, 0, 2), (0, 0, x * 6), BLUE, CREAM, 10); pillow(m, 9.6, 8, 4, (x * 16, 0, 5.3), (0, x * 4, -x * 8), ROSE, CREAM, 10); m.cyl(.9, 14, (x * 16, 0, 6), col=WOOD, seg=14); m.ball(2., (x * 16, 0, 20.6), GOLD, 'metal', 18, 12)
    pts = [(-15.6 + 31.2 * i / 24, 0, 17.6 - 2.6 * sin(pi * i / 24)) for i in range(25)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): x = (a[0] + b[0]) / 2; z = (a[2] + b[2]) / 2; t = degrees(math.atan2(b[2] - a[2], b[0] - a[0])); m.push((x, 0, z), (0, -t, 0)); m.box((1.34, 1.2, 3.8), (0, 0, 0), col=BERRY, bevel=.1); m.box((.62, 1.7, 1.3), (0, 0, (-1) ** i * .55), col=GOLD, mat='metal', bevel=.12); m.pop()
    m.push((3, -.9, 15)); m.box((3, 1.6, 3.8), (0, 0, 0), col=GOLD, mat='metal', bevel=.5); m.box((1.8, .6, 4.6), (0, -.9, -3.3), (6, 9, 0), GOLD, 'metal', bevel=.3); m.pop(); m.box((15, .8, 3.2), (-2, 0, 21.3), col=NAVY, bevel=.3); m.text('GET UP', 2.3, (-2, -.5, 21.3), col=BUTTER, wide=13); [m.tube([(-2 + x * 6, 0, 19.9), (-2 + x * 6.4, 0, 17)], .16, CREAM, seg=5) for x in (-1, 1)]; return m


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if not a.startswith('-')]; book = HERE.parent / 'glb' / 'nap.json'; notes = json.loads(book.read_text()) if book.exists() else {}
    for name, f in MODELS.items():
        if want and name not in want: continue
        n = save(f(), 'Nap'); notes[name] = {k: v for k, v in n.items() if k != 'name'}; print(n)
    book.write_text(json.dumps(notes, indent=0, sort_keys=True))
