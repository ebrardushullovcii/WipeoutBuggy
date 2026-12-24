"""The things that stand along Black Run, each one a function that returns a Blender mesh. Z is up, the front is -Y, one unit is one metre.

Made with the moon's tools (map-moon/look/pieces.py), so both look like one world: same paints, same letters, colour in the points, no pictures to load."""
import importlib.util, sys
from math import *
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector as V
MOON = Path(__file__).resolve().parents[2] / 'map-moon/look'
if str(MOON) not in sys.path: sys.path.append(str(MOON))
import pieces as P
from pieces import Piece, Shape, ball, blob, board, box, both, carve, copies, disc, flat, lathe, letters, loft, material, mix, move, rgb, rod, smin, smooth, stripe, text, tube, turn
NIGHT, ORANGE, CREAM, WHITE, SNOW, SHADE, ICE, DEEPICE, LAMP = '1f2745', 'ff8427', 'fff3d6', 'ffffff', 'f3f1ff', 'b4b3ea', 'a6e3f3', '3f8fd0', 'ffd36b'
LOG, LOG_DARK, PLANK, SHINGLE, PINE, PINE_DARK, STEEL, STEEL_DARK, ROCK, ROCK_DARK, GOLD = '9a5a34', '5e3420', 'c88a52', 'c23f3c', '2f7a5f', '1d5049', 'b9c3d6', '66719a', '7775ab', '45467c', 'f6b93b'
snow_, paint_, glow_ = (lambda: material('Moon cheese', .7)), P.paint_, P.glow_
def cap(p, r, z=0.): """A cushion of snow."""; s = ball(p, r, 2); s.c = mix(SHADE, SNOW, np.clip((s.v[:, 2] - p[2]) / (r[2] if isinstance(r, tuple) else r) * .6 + .6, 0, 1)); return s
def icicles(a, b, n, seed, lo=.5, hi=1.8, r=.2):
    g = np.random.default_rng(seed); out = Shape(); a, b = np.array(a, float), np.array(b, float)
    for t in np.sort(g.uniform(0, 1, n)): q = a + (b - a) * t; l = g.uniform(lo, hi); out.add(rod(q, q - (0, 0, l), r * (.6 + .5 * l / hi), ICE, 5, .02))
    return out
def diamond(x, y, z, r, c=ORANGE): s = box((0, 0, 0), (r, .16, r), c, .03); return move(turn(s, 'Y', 45), x, y, z)      # the sign of a black run, in orange


# ---------------------------------------------------------------- trees and mountains
def fir(k):
    h, g = (8., 12., 10.)[k], np.random.default_rng(20 + k); p = Piece('Fir %d' % (k + 1), 70); p.add(rod((0, 0, -1.2), (0, 0, h * .3), .32, LOG_DARK, 6)); n = 4 + (k > 0); m = 9; up = []
    for i in range(n):
        t = i / n; z = h * (.13 + .72 * t); r = h * .25 * (1 - t) ** .8 + .25; hi = h * .36 * (1 - .35 * t); a0 = g.uniform(0, 6); rings = []
        for q, s, dz in ((0., 1., 0.), (.32, .72, .0), (1., .04, 0.)): rings.append([(r * s * (1 + (.16 if j % 2 else -.1) * (q == 0)) * cos(a0 + tau * j / (2 * m)), r * s * (1 + (.16 if j % 2 else -.1) * (q == 0)) * sin(a0 + tau * j / (2 * m)), z + hi * q - (.28 if j % 2 and q == 0 else 0)) for j in range(2 * m)])
        s = loft(rings, True, True); c = np.clip((s.v[:, 2] - z) / hi, 0, 1); s.c = mix(PINE_DARK, PINE, c * 1.2); s.c[2 * m:4 * m] = mix(PINE, SNOW, np.array([.85 if j % 4 < 2 else .12 for j in range(2 * m)])); s.c[4 * m:] = rgb(SNOW); p.add(s)
    return p.mesh()


def wood(k):
    """Fourteen small firs in one piece, for far away."""
    g = np.random.default_rng(140 + k); s = Shape()
    for i in range(14):
        x, y = g.uniform(-13, 13, 2); h = g.uniform(8, 15); c = lathe([(h * .24, -.8, PINE_DARK), (h * .2, h * .2, PINE), (h * .1, h * .6, '7fb0a6'), (.01, h, SNOW)], 7); s.add(move(c, x, y))
    return Piece('Wood %d' % (k + 1), 60).add(s).mesh()


def mountain(k):
    """A peak far away: big flat faces, dark stone below and snow on top, pink where the last light is."""
    g = np.random.default_rng(60 + k); n = 13; R = [(1., 0., .0), (.80, .2, .05), (.56, .45, .09), (.33, .72, .09), (.13, .93, .05)]; rings = []
    for r, z, j in R: rings.append([(r * (1 + g.uniform(-.16, .16)) * cos(tau * (i + .5 * (len(rings) % 2)) / n), r * (1 + g.uniform(-.16, .16)) * sin(tau * (i + .5 * (len(rings) % 2)) / n), z + g.uniform(-j, j)) for i in range(n)])
    s = flat(loft(rings, True, True)); t = s.v[s.f]; q = t.mean(1); nm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nm /= np.linalg.norm(nm, axis=1)[:, None] + 1e-9; line = .5 + .13 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3 + k); high = q[:, 2] > line
    c = np.where(high[:, None], mix('9d9be0', 'ffe3e6', np.clip(-nm[:, 0] * .7 + nm[:, 2] * .5 + .3, 0, 1)), mix('3a3c74', '7f79b8', np.clip(-nm[:, 0] * .6 + nm[:, 2] * .5 + .25, 0, 1))); s.c = np.repeat(c, 3, 0); s.v = s.v * ((130, 110, 150), (170, 120, 210), (120, 150, 120), (95, 90, 175))[k]; return Piece('Mountain %d' % (k + 1), 1).add(s, mat=snow_()).mesh()


def village(k):
    """Three houses in one, with light in the windows. They lie far below the road through the sky."""
    g = np.random.default_rng(80 + k); p = Piece('Village %d' % (k + 1), 20)
    for i in range(3):
        a = tau * i / 3 + k; x, y, w, d, h, t = 13 * cos(a), 13 * sin(a), g.uniform(7, 10), g.uniform(8, 12), g.uniform(4, 6), g.uniform(0, 90); s = box((0, 0, h / 2), (w, d, h), (LOG, 'e8d2b0', 'c9655a')[(i + k) % 3], 0); r = Shape([(-w * .62, -d * .58, h - .4), (w * .62, -d * .58, h - .4), (0, -d * .58, h + w * .5), (-w * .62, d * .58, h - .4), (w * .62, d * .58, h - .4), (0, d * .58, h + w * .5)], [(0, 1, 2), (3, 5, 4), (0, 2, 5), (0, 5, 3), (1, 4, 5), (1, 5, 2), (0, 3, 4), (0, 4, 1)]).paint(SNOW)
        L = Shape()
        for q in (-1, 1): L.add(*[box((q * w / 2, e * d * .28, h * .5), (.25, 1.5, 1.7), LAMP, 0) for e in (-1, 0, 1)], *[box((e * w * .24, q * d / 2, h * .5), (1.4, .25, 1.7), LAMP, 0) for e in (-1, 1)])
        p.add(*[move(turn(q, 'Z', t), x, y) for q in (s, flat(r))]); p.add(move(turn(L, 'Z', t), x, y), mat=glow_())
    return p.mesh()


# ---------------------------------------------------------------- gates
def gate(word, side, moon=False):
    """Dresses the two posts (1.2 m thick, 12 m high) and the beam of the plain gate."""
    p = Piece('Gate %s' % word.title()); a, b = (P.CHEESE, P.RIND) if moon else (NIGHT, ORANGE); top = P.PALE if moon else SNOW
    for q in (-1, 1):
        post = stripe(lathe([(1.32, z, WHITE) for z in np.arange(0, 12.6, 2.1)], 20, WHITE), 2, 2.1, a, b); p.add(move(post, q * side, 0, 0), move(lathe([(2.4, -4, top), (2.3, .2, top), (1.9, .75, top), (1.35, 1., top)], 16), q * side, 0, 0))
        p.add(cap((q * side, 0, 14.), (2., 2., .9))) if not moon else p.add(move(lathe([(2.1, 13.5, P.RED), (2.3, 13.9, P.RED), (2.3, 15., P.RED), (2.1, 15.4, P.RED), (.01, 15.45, P.RED)], 20), q * side, 0, 0))
        p.add(rod((q * (side - 1.3), -.5, 9.2), (q * (side - 1.3), -.5, 8.6), .08, NIGHT, 5)); p.add(ball((q * (side - 1.3), -.5, 8.), .62, 2).paint(LAMP), mat=glow_())
    w = 2 * side; p.add(box((0, 0, 11.6), (w + 1.2, 1.7, 4.4), NIGHT, .22), box((0, -.8, 11.6), (w - 1., .3, 3.7), a if not moon else P.CHEESE, .1))
    ink = WHITE if not moon else NIGHT; p.add(text(word, 2.5, (0, -1.0, 11.6), ink, .2), turn(text(word, 2.5, (0, -.9, 11.6), WHITE, .2), 'Z', 180))
    reach = min(side - 2.6, len(word) * 1.35 + 1.6); [p.add(diamond(q * reach, -1.05, 11.6, 1.5, ORANGE if not moon else P.RED)) for q in (-1, 1)]
    if moon:
        g = np.random.default_rng(5)                                      # cheese runs down from the beam
        p.add(box((0, 0, 14.1), (w + 1.6, 2.2, .7), P.PALE, .3), *[lathe_at(q, l) for q, l in zip(np.linspace(-side + 1, side - 1, 17), g.uniform(.5, 2., 17))])
    else:
        p.add(carve(lambda A: smin(blob(A, (0, 0, 13.9), (side + 1.1, 1.3, .55)), smin(blob(A, (-side * .45, 0, 14.2), (side * .32, 1.2, .75)), blob(A, (side * .3, 0, 14.25), (side * .4, 1.15, .85)), .5), .5), (-side - 2, -2, 13.2), (side + 2, 2, 15.6), .34, 1100).paint(SNOW), mat=snow_())
        for y in (-.9, .9): p.add(icicles((-side + 1, y, 9.5), (side - 1, y, 9.5), 16, 3 + int(y > 0), .3, 1.3, .16))
    return p.mesh()
def lathe_at(x, l): return move(lathe([(.01, 0, P.PALE), (.26, .12, P.PALE), (.3, .35, P.PALE), (.2, l * .7, P.PALE), (.34, l, P.PALE)], 8), x, -1.15, 14.0 - l)


def trestle(side, k):
    """Dresses the posts of a DROP: 0.8 m thick, 13 m high."""
    p = Piece('Drop %d posts' % k)
    for q in (-1, 1): p.add(move(stripe(lathe([(.92, z, WHITE) for z in np.arange(0, 13.3, 1.9)], 14, WHITE), 2, 1.9, NIGHT, ORANGE), q * side), cap((q * side, 0, 13.4), (1.25, 1.25, .6)), rod((q * side, 0, -10 if k == 3 else -1.6), (q * side, 0, .1), 1.05, STEEL_DARK, 12)); p.add(ball((q * side, -.95, 11.2), .5, 2).paint(LAMP), mat=glow_())
    p.add(rod((-side, 0, 12.8), (side, 0, 12.8), .22, NIGHT, 7)); return p.mesh()


# ---------------------------------------------------------------- what hangs over the road
def window(x, z, w, h, y): return box((x, y, z), (w, .16, h), 'bfe8f7', .05)
def gondola():
    """13.6 x 3.6 m, full of people who would rather get off."""
    p = Piece('Breakaway gondola'); body = box((0, 0, 1.25), (13.8, 3.7, 3.3), 'e2433b', .55); p.add(body, box((0, 0, 3.05), (14.4, 4.2, .4), CREAM, .16), box((0, 0, -.25), (13.2, 3.4, .5), NIGHT, .15), cap((0, 0, 3.3), (6.8, 1.9, .55)), box((0, 0, .35), (13.95, 3.85, .5), GOLD, .1))
    for q in (-1, 1):
        for x, c, m in ((-5.1, 'f3b27c', 0), (-3.1, 'c98256', 1), (-1.1, 'f7c79a', 0), (1.1, 'e3a072', 1), (3.1, 'f3b27c', 0), (5.1, 'a96a44', 1)):
            p.add(window(x, 1.85, 1.7, 1.5, q * 1.86)); f = Shape().add(ball((x, q * 1.86, 1.75), (.5, .22, .56), 2).paint(c), ball((x, q * 1.9, 2.2), (.54, .24, .34), 2).paint((P.TEAL, ORANGE, 'f06aa8', GOLD)[(m + int(x > -2) + int(x > 2) + (q > 0)) % 4]), *[ball((x + e * .18, q * 2.05, 1.85), .11, 1).paint(WHITE) for e in (-1, 1)], *[ball((x + e * .18, q * 2.14, 1.84), .055, 1).paint(NIGHT) for e in (-1, 1)], ball((x, q * 2.06, 1.5), (.13, .06, .16), 1).paint('7a1f2b')); p.add(f)
        p.add(turn(text('MAX. 8 PEOPLE, OR 1 COW', .5, (0, -1.98, .36), NIGHT, .06), 'Z', 0 if q < 0 else 180))
    for x in (-4, 4): p.add(rod((x, 0, 3.1), (x * .6, 0, 5.3), .2, STEEL_DARK, 7))
    return p.mesh()


def cannon():
    """A snow cannon, 14 m long. The front shows to the right."""
    p = Piece('Breakaway snow cannon'); R = Matrix.Rotation(radians(90), 3, 'Y')
    def along(prof, n, st=None): s = lathe(prof, n, None, st); s.v = s.v @ np.array(R).T; return move(s, 0, 0, 1.6)
    p.add(along([(.4, -7.2, NIGHT), (1.1, -7., NIGHT), (1.65, -6.2, ORANGE), (1.75, -2, ORANGE), (1.75, 3.2, ORANGE), (1.9, 3.3, NIGHT), (2.4, 6.6, NIGHT), (2.5, 7., CREAM), (2.2, 7.2, CREAM), (2., 6.4, NIGHT), (.01, 6.3, NIGHT)], 22))
    for x in (-4.5, -.5, 2.6): p.add(along([(1.86, x - .25, CREAM), (1.86, x + .25, CREAM)], 22))
    fan = Shape().add(*[turn(box((6.55, 0, 2.6), (.12, .55, 1.8), STEEL, 0), 'X', 60 * i, (0, 0, 1.6)) for i in range(6)]); p.add(fan, ball((6.7, 0, 1.6), .5, 2).paint(P.RED))
    p.add(box((-3, 0, -.45), (5.4, 3.2, .8), STEEL_DARK, .12), cap((-2, 0, 3.35), (4.2, 1.2, .5)), cap((4.6, 0, 3.9), (1.9, 1.3, .5)))
    for q in (0, 180): p.add(turn(text('SNOW, 0% REAL', .9, (-1.0, -1.86, 1.6), CREAM, .14), 'Z', q))
    return p.mesh()


def satellite():
    p = Piece('Breakaway satellite'); p.add(box((0, 0, 1.6), (4.1, 3.5, 3.3), GOLD, .18), *[box((x, -1.78, z), (1.7, .06, .08), 'c98a1e', 0) for x in (-1, 1) for z in (.6, 1.1, 2.3)])
    for e in (-1, 1): p.add(rod((e * 2, 0, 1.6), (e * 2.6, 0, 1.6), .2, STEEL, 7), box((e * 5.2, 0, 1.6), (5.4, 2.8, .2), CREAM, .05), *[box((e * (3.25 + 1.3 * i), j * .66, 1.6), (1.16, 1.2, .3), '2c4fa8', .02) for i in range(4) for j in (-1, 1)])
    dish = lathe([(.12, 0, STEEL), (.3, .3, STEEL), (1.1, .55, WHITE), (1.8, 1.15, WHITE), (1.72, 1.2, 'd7dcf2'), (.3, .5, 'd7dcf2'), (.05, .5, NIGHT), (.05, 1.6, NIGHT), (.16, 1.7, P.RED), (.01, 1.9, P.RED)], 20); turn(dish, 'X', 90); p.add(move(dish, 0, -1.7, 1.9))
    p.add(ball((-1.2, -1.8, 2.4), .16, 1).paint(P.RED), rod((1.4, 0, 3.2), (1.9, 0, 4.7), .06, STEEL, 5), ball((1.9, 0, 4.75), .16, 1).paint(ORANGE)); return p.mesh()


# ---------------------------------------------------------------- shortcut 1: six houses whose roofs you drive over
def sleeper(x, y, z, turned, hat):
    """Somebody in a nightcap who had been asleep."""
    s = Shape().add(ball((0, 0, .1), (.62, .42, .6), 2).paint(hat), ball((0, -.05, .95), .46, 2).paint('f3b27c'), ball((0, .04, 1.18), (.48, .46, .34), 2).paint(hat), rod((.1, .1, 1.4), (.55, .1, 1.95), .24, hat, 7, .06), ball((.6, .1, 1.95), .14, 1).paint(WHITE), *[ball((e * .17, -.45, 1.02), .12, 1).paint(WHITE) for e in (-1, 1)], *[ball((e * .17, -.55, 1.), .055, 1).paint(NIGHT) for e in (-1, 1)], ball((0, -.47, .72), (.15, .08, .12), 1).paint('7a1f2b'), rod((.45, -.1, .3), (.95, -.35, 1.05), .15, hat, 6), ball((.98, -.36, 1.15), .2, 1).paint('f3b27c'))
    return move(turn(s, 'Z', turned), x, y, z)


def chalet(w, d, h, k):
    """A wooden house, w wide, d along the road above it and h high. The road is its roof. Both long sides show windows."""
    p = Piece('Chalet %d' % (k + 1), 25); wall = (LOG, 'b06c3c', '8a4b2c')[k % 3]; base = min(1.6, h * .3); p.add(box((0, 0, h / 2), (w - .5, d - .5, h), wall, .1), box((0, 0, base / 2 - .6), (w - .1, d - .1, base + 1.2), ('8c8ab8', '9d9bc6')[k % 2], .12), box((0, 0, h - .1), (w + .7, d + 1.5, .55), LOG_DARK, .1))
    for z in np.arange(base + .9, h - .5, .95): p.add(box((0, 0, z), (w - .3, d - .3, .1), LOG_DARK, 0))
    lights = Shape(); flowers = ('e2433b', 'ffd36b', 'f06aa8')[k % 3]; rows = [z for z in np.arange(base + 1.5, h - 1.6, 3.)] or [h * .55]
    for q in (-1, 1):
        X = q * (w / 2 - .2)
        p.add(cap((q * (w / 2 + .3), 0, h + .12), (.5, d / 2 + .7, .34))); p.add(icicles((q * (w / 2 + .3), -d / 2, h - .3), (q * (w / 2 + .3), d / 2, h - .3), 13, 90 + 9 * k + q, .3, 1.3, .13))
        for r, z in enumerate(rows):
            for i, y in enumerate(np.linspace(-d / 2 + 2.6, d / 2 - 2.6, max(2, int(d / 4.2)))):
                lights.add(box((X, y, z), (.24, 1.5, 1.6), LAMP, .03)); p.add(box((X, y, z), (.32, .12, 1.7), CREAM, 0), box((X, y, z), (.32, 1.6, .12), CREAM, 0), *[box((X + q * .05, y + e * 1.18, z), (.2, .72, 1.75), ('2f8f80', 'c23f3c', '2f6fb0')[k % 3], .04) for e in (-1, 1)], box((X + q * .3, y, z - 1.05), (.55, 1.8, .4), PLANK, .06), *[ball((X + q * .35, y + e, z - .75), .24, 1).paint(flowers) for e in (-.6, 0, .6)])
        if h > 4.5:                                                       # a balcony, with somebody on it
            z = rows[-1] - .95; p.add(box((X + q * .9, 0, z - .1), (1.9, d * .5, .22), PLANK, .04), box((X + q * 1.75, 0, z + .95), (.16, d * .5, .18), PLANK, .03), *[box((X + q * 1.75, y, z + .45), (.12, .22, .9), CREAM, 0) for y in np.linspace(-d * .24, d * .24, 9)], sleeper(X + q * 1.05, (-1) ** k * d * .1, z + .5, 90 * q + 10, ('7fb6e8', 'f06aa8', '9fd88a')[(k + (q > 0)) % 3]))
    p.add(lights, mat=glow_()); return p


def chalets(spots):
    """All six in one mesh. spots: middle on the ground, turn in radians, w, d, h."""
    whole = Piece('Chalets', 25)
    for k, (at, t, w, d, h) in enumerate(spots):
        for s, m in chalet(w, d, h, k).parts: whole.add(move(turn(s, 'Z', degrees(t)), *at), mat=m)
    return whole.mesh()


# ---------------------------------------------------------------- ice
def frozen_fall(top, foot, along):
    """Columns of ice under the edge. top and foot: rows of points. A surfer and a fish didn't get out in time."""
    p = Piece('Frozen waterfall', 50); g = np.random.default_rng(4); n = len(top)
    for i, (a, b) in enumerate(zip(top, foot)):
        a, b = V(a), V(b); m = a.lerp(b, .5) + V(along) * g.uniform(-.2, .8); s = tube(smooth([a, a.lerp(m, .6), m, m.lerp(b, .6), b], 3), list(np.interp(np.linspace(0, 1, 13), [0, .45, 1], [1.5, 1.15, 2.5]) * g.uniform(.85, 1.15)), 8); t = np.clip((s.v[:, 2] - b.z) / max(a.z - b.z, 1), 0, 1); s.c = mix(DEEPICE if i % 3 == 1 else '6fc0e4', 'e6fbff', t ** 1.2); p.add(s)
        if i % 2: q = b + V(along) * g.uniform(1.5, 3); p.add(cap(q, (2.2, 2., 1.)))
        if i < n - 1: c = a.lerp(V(top[i + 1]), .5) + V(along) * .8; p.add(rod(c, c - V((0, 0, g.uniform(2, 5.5))), .5, 'cdf3fb', 6, .03))
    return p.mesh()
def block(name, inside):
    """A block of clear ice, 5 x 3.4 x 6 m: only its edges are drawn, so nothing is see-through."""
    p = Piece(name, 30); w, d, h = 5., 3.4, 6.; p.add(box((0, .9, h / 2), (w - .3, d - 1.9, h - .3), '7cc9ea', .3), box((0, 0, -.2), (w + .6, d + .6, 1.), SNOW, .3), cap((0, 0, h), (w * .55, d * .6, .7)))
    for x in (-1, 1): p.add(rod((x * w / 2, -d / 2, 0), (x * w / 2, -d / 2, h), .2, 'd9f7ff', 6), rod((x * w / 2, -d / 2, h), (x * w / 2, d / 2, h), .2, 'd9f7ff', 6))
    p.add(rod((-w / 2, -d / 2, h), (w / 2, -d / 2, h), .2, 'd9f7ff', 6), *[turn(box((x, -.12, z), (.12, .1, l), 'e6fbff', 0), 'Y', 35, (x, 0, z)) for x, z, l in ((-1.7, 4.6, 1.6), (-1.35, 4.4, .9), (1.8, 1.6, 1.3))]); p.add(*inside); return p.mesh()
def frozen_surfer():
    y = -.45; return block('Frozen surfer', [ball((0, y, 3.), (.55, .4, .85), 2).paint(P.TEAL), ball((0, y, 4.3), .55, 2).paint('f3b27c'), ball((0, y + .12, 4.6), (.6, .5, .42), 2).paint(GOLD), rod((-.4, y, 3.5), (-1.6, y, 4.5), .18, 'f3b27c', 7), rod((.4, y, 3.5), (1.6, y, 4.2), .18, 'f3b27c', 7), rod((-.25, y, 2.3), (-.7, y, 1.2), .24, 'f3b27c', 7), rod((.25, y, 2.3), (.7, y, 1.4), .24, 'f3b27c', 7), *[ball((e * .2, y - .48, 4.4), .15, 1).paint(WHITE) for e in (-1, 1)], *[ball((e * .2 + .05, y - .6, 4.4), .07, 1).paint(NIGHT) for e in (-1, 1)], ball((0, y - .5, 4.02), (.2, .1, .16), 1).paint('7a1f2b'), turn(ball((0, y, 1.1), (2., .5, .16), 2).paint(ORANGE), 'Y', -8, (0, 0, 1.1))])
def frozen_fish():
    y = -.4; return block('Frozen fish', [ball((0, y, 3.1), (1.35, .5, .95), 2).paint(ORANGE), move(turn(box((0, 0, 0), (1.1, .2, 1.1), 'ffb35c', .1), 'Y', 45), 1.7, y, 3.1), ball((-.7, y - .4, 3.4), .3, 2).paint(WHITE), ball((-.76, y - .66, 3.4), .15, 1).paint(NIGHT), ball((-1.25, y - .2, 2.9), (.16, .14, .2), 1).paint('7a1f2b'), *[ball((-1.6 - .2 * i, y, 3.7 + .5 * i), .13 + .05 * i, 1).paint('e6fbff') for i in range(3)]])


# ---------------------------------------------------------------- things to laugh at
def snowman(k):
    p = Piece('Snowman %d' % (k + 1), 60); c = (ORANGE, P.TEAL, 'f06aa8')[k]; p.add(cap((0, 0, .9), 1.25), cap((0, 0, 2.55), .92), cap((0, 0, 3.8), .68), rod((0, -.6, 3.8), (0, -1.45, 3.72), .13, ORANGE, 6, .02), tube(smooth([(.72 * cos(a), .72 * sin(a), 3.22) for a in np.linspace(0, tau, 9)], 2), .17, 6).paint(c), rod((.4, -.6, 3.2), (.5, -.85, 2.3), .16, c, 6), *[ball((0, -.86 - .06 * i, 2.9 - .35 * i), .09, 1).paint(NIGHT) for i in range(3)])
    if k == 0: p.add(box((-.27, -.62, 4.), (.42, .12, .26), NIGHT, .04), box((.27, -.62, 4.), (.42, .12, .26), NIGHT, .04), box((0, -.62, 4.06), (.3, .1, .07), NIGHT, 0), move(lathe([(.8, 0, NIGHT), (.8, .08, NIGHT), (.5, .1, NIGHT), (.5, .75, NIGHT), (.01, .76, NIGHT)], 12), 0, 0, 4.3))
    else: p.add(*[ball((e * .24, -.62, 4.), .1, 1).paint(NIGHT) for e in (-1, 1)])
    if k == 1: p.add(move(lathe([(.72, 0, c), (.7, .3, c), (.45, .62, c), (.01, .75, c)], 12), 0, 0, 4.1), ball((0, 0, 4.95), .2, 1).paint(WHITE))
    if k == 2: p.add(move(lathe([(.62, 0, STEEL), (.8, .8, STEEL), (.7, .8, STEEL_DARK), (.01, .3, STEEL_DARK)], 12), 0, 0, 4.15))
    arms = ((1.9, 4.4), (2.1, 3.6), (1.7, 4.6))[k]; p.add(rod((.7, 0, 2.8), (arms[0], -.1, arms[1]), .08, LOG_DARK, 5), rod((-.7, 0, 2.8), (-2., -.1, 3.3 + .6 * k), .08, LOG_DARK, 5))
    if k == 0: p.add(*[move(q, 0, -.2, 4.4) for q in (box((1.9, 0, .5), (2.5, .12, 1.2), CREAM, .04), text('FASTER', .4, (1.9, -.1, .5), NIGHT, .05))])
    return p.mesh()


def penguin():
    p = Piece('Penguin', 60); s = ball((0, 0, 1.), (.62, .55, 1.), 2).paint(NIGHT); p.add(s, ball((0, -.2, .95), (.48, .42, .82), 2).paint(WHITE), ball((0, 0, 2.05), .46, 2).paint(NIGHT), *[ball((e * .17, -.36, 2.12), (.17, .12, .2), 1).paint(WHITE) for e in (-1, 1)], *[ball((e * .16, -.47, 2.12), .06, 1).paint(NIGHT) for e in (-1, 1)], rod((0, -.4, 1.98), (0, -.75, 1.92), .13, ORANGE, 6, .03), *[ball((e * .27, -.35, .08), (.2, .34, .09), 1).paint(ORANGE) for e in (-1, 1)], turn(ball((.72, 0, 1.25), (.12, .3, .62), 1).paint(NIGHT), 'Y', -38, (.6, 0, 1.6)), turn(ball((-.72, 0, 1.25), (.12, .3, .62), 1).paint(NIGHT), 'Y', 38, (-.6, 0, 1.6)), tube([(.5 * cos(a), .5 * sin(a), 1.68) for a in np.linspace(0, tau, 10)], .12, 5).paint(ORANGE)); return p.mesh()


def fondue():
    """The biggest pot in the mountains, 15 m wide. Everybody brought a fork."""
    p = Piece('Fondue pot', 35); p.add(lathe([(4.6, 2.6, 'a8322e'), (6.4, 3.4, 'c23f3c'), (7.4, 5.2, 'e2433b'), (7.5, 7.6, 'e2433b'), (7.9, 8., CREAM), (7.9, 8.6, CREAM), (7.3, 8.7, CREAM), (7.1, 7.9, P.CHEESE), (.01, 8.3, P.PALE)], 32), *[ball((7.3 * cos(a) * .6, 7.3 * sin(a) * .6, 8.1), r, 2).paint(P.PALE) for a, r in ((.4, .9), (2., .6), (3.1, 1.1), (4.5, .7), (5.6, .5))])
    for a in range(0, 360, 90): p.add(turn(Shape().add(rod((6.6, 0, -1), (5.3, 0, 3.6), .4, NIGHT, 8), rod((5.9, 0, .9), (0, 0, 1.1), .22, NIGHT, 6)), 'Z', a + 45))
    p.add(tube(smooth([(7.6, 0, 6.6), (11, 0, 7.4), (13.4, 0, 7.6)], 4), .7, 8).paint(LOG_DARK), cap((12.6, 0, 8.25), (1.3, .8, .35)))
    for i, (a, l, t) in enumerate(((20, 9., 34), (75, 10.5, 24), (140, 8.6, 40), (205, 10., 30), (300, 9.4, 26))):
        s = Shape().add(rod((0, 0, -1.5), (0, 0, l), .17, STEEL, 6), rod((0, 0, l), (0, 0, l + 2.6), .34, (ORANGE, P.TEAL, 'f06aa8', GOLD, '7fb6e8')[i], 8), box((0, 0, -.3), (1.7, 1.7, 1.5), 'd99a52', .2)); p.add(turn(move(turn(s, 'Y', t), 3.4, 0, 8.8), 'Z', a))
    fire = Shape()
    for i in range(9): a = tau * i / 9; fire.add(rod((1.7 * cos(a), 1.7 * sin(a), 0), (.7 * cos(a + .5), .7 * sin(a + .5), 2. + .5 * (i % 3)), .62, (ORANGE, GOLD, 'ff5a2a')[i % 3], 6, .04))
    p.add(fire, mat=glow_()); p.add(*[turn(rod((-2.8, 0, .1), (2.8, 0, .4), .34, LOG_DARK, 7), 'Z', 60 * i) for i in range(3)]); return p.mesh()


def bob():
    """They took the shortcut."""
    p = Piece('Lost bobsled', 45); hull = carve(lambda A: np.maximum(np.maximum(blob(A, (0, 0, .9), (1.15, 3.6, 1.)), -(A[..., 2] - .25)), -blob(A, (0, .5, 1.5), (.8, 2.3, .9))), (-1.4, -3.9, 0), (1.4, 3.9, 2.1), .16, 700).paint(ORANGE); s = Shape().add(hull, *[box((e * .85, 0, 0), (.14, 5.4, .16), STEEL, .03) for e in (-1, 1)], *[rod((e * .85, y, 0), (e * .6, y, .5), .08, STEEL, 5) for e in (-1, 1) for y in (-1.6, 1.6)]); p.add(move(turn(turn(s, 'X', 62), 'Z', 20), 0, 0, 1.6), cap((0, .4, .1), (3.2, 2.6, 1.)))
    for x, y, c in ((-1.9, -1.2, P.TEAL), (1.7, -1.6, 'f06aa8'), (2.6, .9, GOLD)): p.add(*[rod((x + e * .25, y, .3), (x + e * .5, y - .1, 1.7), .2, c, 7) for e in (-1, 1)], *[box((x + e * .52, y - .3, 1.85), (.32, .8, .28), NIGHT, .08) for e in (-1, 1)], cap((x, y, .1), (.9, .9, .4)))
    return p.mesh()


def judges():
    """They've been waiting for him to land since 1974. Their table is 9 m wide and stands on a cloud."""
    p = Piece('Judges', 45); p.add(*[cap(q, r) for q, r in (((0, 0, -1.4), (6., 4.4, 1.7)), ((-4.4, .5, -1.2), (3., 2.8, 1.4)), ((4.6, -.3, -1.3), (3.2, 2.7, 1.5)), ((0, 1.6, -2.6), (4., 3., 1.6)))], mat=snow_()); p.add(box((0, -1.4, 1.3), (9., 1.3, .22), PLANK, .06), box((0, -1.95, .55), (8.8, .14, 1.6), NIGHT, .04), text('JURY, SINCE 1974', .62, (0, -2.08, .62), CREAM, .08))
    for x, c, n in ((-3, ORANGE, '9.8'), (0, P.TEAL, '9.9'), (3, '7fb6e8', '?')):
        p.add(ball((x, 0, 1.6), (.8, .62, 1.1), 2).paint(c), ball((x, -.05, 3.1), .62, 2).paint('f3b27c'), ball((x, .06, 3.45), (.66, .62, .42), 2).paint(c), ball((x, 0, 3.95), .18, 1).paint(WHITE), ball((x, -.32, 2.4), (.5, .36, .95), 2).paint('eceaf6'), ball((x, -.42, 1.55), (.34, .3, .6), 2).paint('dcd9ee'), *[ball((x + e * .22, -.56, 3.2), .15, 1).paint(WHITE) for e in (-1, 1)], *[ball((x + e * .22, -.68, 3.26), .07, 1).paint(NIGHT) for e in (-1, 1)], ball((x, -.66, 3.), .14, 1).paint('e08a62'), rod((x + .7, -.2, 2.), (x + 1.2, -.8, 3.4), .2, c, 7), rod((x + 1.2, -.8, 3.), (x + 1.2, -.8, 4.3), .06, PLANK, 5), box((x + 1.2, -.85, 4.9), (1.5, .12, 1.25), CREAM, .05), text(n, .75, (x + 1.2, -.96, 4.9), NIGHT, .06))
    return p.mesh()


def balloon():
    """Ten metres of weather balloon, ball in the middle at 0. It looks as if it knows."""
    p = Piece('Weather balloon', 45); m = 24; s = lathe([(5 * sin(t), -5 * cos(t), 'e2433b') for t in np.linspace(.05, pi - .05, 13)], m, None, (CREAM, 3)); p.add(s, *[ball((e * 1.35, -4.45, .9), (.85, .55, 1.05), 2).paint(WHITE) for e in (-1, 1)], *[ball((e * 1.2, -4.95, .95), (.36, .24, .45), 2).paint(NIGHT) for e in (-1, 1)], tube(smooth([(-1.6, -4.55, -1.4), (0, -4.6, -2.1), (1.6, -4.55, -1.4)], 5), .16, 6).paint(NIGHT))
    p.add(*[rod((e * .8, f * .8, -10), (e * 2.4, f * 2.4, -4.4), .05, NIGHT, 4) for e in (-1, 1) for f in (-1, 1)], box((0, 0, -10.9), (2.4, 2.4, 1.8), LOG, .15), box((0, 0, -10.), (2.7, 2.7, .3), PLANK, .08), box((0, -1.35, -10.9), (2.2, .12, .8), CREAM, .03), text('WEATHER: YES', .26, (0, -1.44, -10.9), NIGHT, .04)); return p.mesh()


def ring():
    """5.6 m to the middle of the tube, like the plain one. It glows."""
    p = Piece('Ring', 60); n = 48; s = tube([(5.6 * cos(a), 0, 5.6 * sin(a)) for a in np.linspace(0, tau, n + 1)], .5, 8); i = (np.arange(len(s.v)) // 8) % (n + 1); s = flat(s); k = (np.arctan2(s.v[s.f].mean(1)[:, 2], s.v[s.f].mean(1)[:, 0]) / tau * 16 % 2).astype(int); s.c = np.repeat(np.where(k[:, None] == 1, rgb(ORANGE), rgb('ffe9a8')), 3, 0); p.add(s, mat=glow_()); return p.mesh()


# ---------------------------------------------------------------- a chairlift up to the moon
def mast(h=16.):
    """The road's side is empty, so the two ropes hang 3 m left and right of the pole."""
    p = Piece('Lift mast', 40); p.add(lathe([(.95, -9, STEEL_DARK), (.95, 0, STEEL_DARK), (.8, .1, '3f74d8'), (.6, h, '3f74d8')], 12), box((0, 0, h), (7.6, 1., .6), GOLD, .12), cap((0, 0, h + .45), (3.4, .7, .4)), *[move(turn(lathe([(.62, -.14, NIGHT), (.62, .14, NIGHT)], 12), 'Y', 90), e * 3, o, h - .5) for e in (-1, 1) for o in (-.7, .7)]); p.add(*[cap(q, r) for q, r in (((0, 0, -8.6), (5., 4.6, 2.)), ((3, 1, -9.3), (3.6, 3., 1.7)), ((-3, -1, -9.2), (3.4, 3.2, 1.6)))], mat=snow_()); return p.mesh()
def chair(k):
    """Hangs from 0 downwards, 5 m. The second one is taken."""
    p = Piece('Lift chair %d' % (k + 1), 40); p.add(rod((0, 0, .1), (0, .1, -3.2), .1, STEEL_DARK, 5), box((0, 0, -4.4), (2.8, 1., .22), 'e2433b', .06), box((0, .55, -3.75), (2.8, .2, 1.2), 'e2433b', .06), *[rod((e * 1.35, .5, -3.2), (e * 1.35, -.5, -4.4), .08, GOLD, 5) for e in (-1, 1)], rod((-1.35, .5, -3.2), (1.35, .5, -3.2), .08, GOLD, 5), rod((-1.35, -.7, -3.8), (1.35, -.7, -3.8), .07, GOLD, 5))
    if k:
        for x, c in ((-.65, ORANGE), (.65, P.TEAL)): p.add(ball((x, .1, -3.6), (.42, .36, .62), 2).paint(c), ball((x, .05, -2.75), .36, 2).paint('f3b27c'), ball((x, .1, -2.55), (.39, .38, .28), 2).paint(c), box((x, -.3, -2.7), (.55, .16, .2), NIGHT, .05), *[rod((x + e * .17, -.2, -4.2), (x + e * .17, -.75, -5.1), .13, NIGHT, 5) for e in (-1, 1)])
        p.add(ball((-.65, -.2, -5.25), (1.1, 1.9, .1), 1).paint(CREAM))
    else: p.add(cap((0, .05, -4.2), (1.3, .5, .2)))
    return p.mesh()
def ropes(lines):
    p = Piece('Line • lift ropes', 80)
    for l in lines: p.add(tube(l, .09, 4).paint(NIGHT))
    return p.mesh()


# ---------------------------------------------------------------- beside the road
def post():
    """A slalom pole with a light on top."""
    p = Piece('Slalom post', 40); p.add(rod((0, 0, -.5), (0, 0, .75), .14, NIGHT, 7), rod((0, 0, .75), (0, 0, 1.15), .15, ORANGE, 7)); p.add(ball((0, 0, 1.36), .24, 1).paint(LAMP), mat=glow_()); return p.mesh()
def sail():
    """A flag 6 m high that blows to +X."""
    p = Piece('Race flag', 40); p.add(rod((0, 0, -.5), (0, 0, 6.1), .09, CREAM, 6), ball((0, 0, 6.2), .18, 1).paint(GOLD)); xs = np.linspace(0, 2.6, 6); w = lambda x: .22 * sin(x * 2.6)
    for q in (-1, 1): v = [(x, w(x) + q * .03, z) for x in xs for z in (3.5 + .32 * x, 6. - .32 * x)]; f = [t for i in range(5) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))]; p.add(Shape(v, f if q < 0 else [t[::-1] for t in f]).paint(NIGHT))
    p.add(*[move(diamond(.95, q * .16 + w(.95), 4.75, .78), 0, 0, 0) for q in (-1, 1)]); return p.mesh()
def sign(word, small=None, w=9.):
    """Read from the car. Same place and size as the plain board: 4.4 m to its middle, 2.6 m high."""
    p = Piece('Course sign • ' + word.title(), 40); z = 4.4; p.add(box((0, 0, z), (w + .3, .34, 3.), NIGHT, .1), box((0, -.12, z), (w - .1, .26, 2.6), CREAM if not small else NIGHT, .06), *[rod((e * w * .36, .3, -4), (e * w * .36, .3, z + 1.2), .22, LOG_DARK, 7) for e in (-1, 1)], cap((0, .05, z + 1.6), (w * .5, .5, .36)))
    t = letters(word, 1.15 if small else 1.3, .12, 1); s = min(1, (w - 2.6) / np.ptp(t.v[:, 0])); t.v = t.v * (s, 1, s); p.add(move(t, 0, -.3, z + (.5 if small else 0)).paint(CREAM if small else NIGHT)); [p.add(diamond(e * (w / 2 - .75), -.3, z + (.5 if small else 0), .75)) for e in (-1, 1)]
    if small: t = letters(small, .62, .1, 1); s = min(1, (w - 1.4) / np.ptp(t.v[:, 0])); t.v = t.v * (s, 1, s); p.add(move(t, 0, -.3, z - .75).paint(GOLD))
    return p.mesh()
