"""Everything small: flags, fences, piste markers, tower squares, signs, and the jokes lying about. None of it stops a car."""
from kit import *
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d


def slope_flag(m):
    """Stands on the ground, pole and cloth in one. The cloth points to +Y."""
    b = Kit(50)
    for k in range(6): b.tube([(0, 0, -.5 + k * .85), (0, 0, .35 + k * .85)], .1, 7, BLUE if k % 2 else CREAM, None, True, False)
    P = []; n = 7
    for i in range(n): t = i / (n - 1); h = .62 * (1 - t) + .02; w = .16 * sin(t * 5.) * t; P += [(w, .08 + t * 2.1, 3.9 - .12 * t + h), (w, .08 + t * 2.1, 3.9 - .12 * t - h)]
    b.add(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], ORANGE, True); b.lathe([(.16, 4.55), (.16, 4.75), (0, 4.9)], 7, [ORANGE]); b.heap(.55, .22, 8, at(0, 0, -.06), 1); return b.save('Slope flag', m['cloth'])


def fence(m):
    """One piece of the avalanche fence, 3.7 m along Y. Uphill is +X."""
    b = Kit(51); T = rot('Y', 8)
    for y in (-1.45, 1.45): b.log((0, y, -.6), (0, y, 2.75), .13, DARKWOOD, 7, T); b.log((-1.1, y, -.2), (-.05, y, 1.9), .1, DARKWOOD, 6)
    for k in range(4): b.box((.13, 0, .55 + k * .62), (.1, 3.66, .42), [WOOD, 'b5743f'][k % 2] if k != 2 else RED, T @ rot('X', [1.5, -1, .6, -1.8][k]), .04)
    b.pillow(.45, 0, -.12, 1.7, 3.9, .85, None, 6, 7, .1, 4); b.pillow(.1, 0, 2.6, .3, 3.5, .2, T, 5, 8, .05, 5); return b.save('Avalanche fence', m['timber'])


def marker(m, k):
    """At both edges of a piste, a round disc in its colour."""
    b = Kit(52); b.tube([(0, 0, -.5), (0, 0, 2.2)], .065, 6, CREAM); T = at(0, 0, 2.15) @ rot('Y', 90)
    b.lathe([(.46, -.05), (.46, .05)], 16, [CREAM], T, False); b.lathe([(.38, .05), (.38, .075)], 16, [PISTE[k]], T, False); b.lathe([(.38, -.075), (.38, -.05)], 16, [PISTE[k]], T, False); b.pillow(0, 0, 2.55, .22, .6, .16, None, 5, 5, .1, k); b.heap(.42, .18, 8, at(0, 0, -.05), k); return b.save('Piste disc %d' % (k + 1), m['enamel'])


def berth(m, linked):
    """A tower square, 8 x 8 m, dug free: warm planks in a frame. Linked ones have blue corners. Its top is as high as the layout's."""
    b = Kit(53 + linked); r = Random(4)
    for i in range(8): b.box((0, -3.36 + i * .96, -.02), (7.7, .92, .14), mix('c48a55', 'dba873', r.random()), None, .02)
    for f in (-1, 1): b.box((f * 3.86, 0, 0), (.3, 8., .16), DARKWOOD, None, .03); b.box((0, f * 3.86, 0), (8., .3, .16), DARKWOOD, None, .03)
    c = '27b7e8' if linked else CREAM
    for x in (-1, 1):
        for y in (-1, 1): b.box((x * 3.1, y * 3.5, .035), (1.5, .34, .1), c, None, .02); b.box((x * 3.5, y * 3.1, .035), (.34, 1.5, .1), c, None, .02)
    return b.save('Berth linked' if linked else 'Berth', m['timber'])


def foundation(m, corners, name):
    """The flat place under a group of squares: packed snow in a frame of logs."""
    b = Kit(55); n = len(corners); top = .035; b.add([(x, y, top) for x, y in corners], [tuple(range(n))], 'c3d6ee', False, None, 0)
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]): b.tube([(x0, y0, .02), (x1, y1, .02)], .16, 6, WOOD, None, True, True)
    return b.save('Foundation ' + name, m['timber'])


def doormat(m):
    """+X is the way into the valley. Whoever arrives can read it."""
    b = Kit(56); b.box((0, 0, .05), (6.4, 11, .12), 'a5703f', None, .04); b.box((0, 0, .1), (5.6, 10.2, .05), 'c08a52', None, .02); T = at(0, 0, .14) @ rot('Z', -90); b.letters('WELCOME', 1.75, DARKWOOD, T @ at(0, .75), fit=9.4); b.letters('NOT YOU', 1.0, 'd9412f', T @ at(0, -1.25), fit=6)
    return b.save('Door mat', m['cloth'])


SIGNS = {                                                               # name: width, height, back, ink, lines
    'Sign sneeze': (6.4, 3.0, 'd9412f', CREAM, [('DO NOT', .8, None), ('SNEEZE', 1.15, YELLOW)]),
    'Sign hotel': (9.5, 3.4, NAVY, CREAM, [('HOTEL IGLOO', 1.25, None), ('ROOMS WITH ICE', .7, YELLOW)]),
    'Sign heating': (5.4, 2.2, CREAM, NAVY, [('THE HEATING IS OFF', .5, None), ('ON PURPOSE', .62, 'd9412f')]),
    'Sign rink': (6., 2.6, BLUE, CREAM, [('SLIDE', 1., None), ('RESPONSIBLY', .56, YELLOW)]),
    'Sign record': (9., 3.6, NAVY, CREAM, [('JUMP RECORD', .8, YELLOW), ("HASN'T LANDED YET", .9, None)]),
    'Sign slope': (5.6, 2.4, YELLOW, NAVY, [('LOOSE SNOW', .8, None), ('PLEASE LAND HERE', .46, None)]),
    'Sign last ski': (5.2, 2.2, CREAM, NAVY, [('LOST: ONE SKI', .58, None), ('FOUND: THE OTHER', .5, 'd9412f')]),
    'Sign level': (4.8, 2.2, TEAL, CREAM, [('SEA LEVEL', .7, None), ('1812 M THAT WAY', .46, YELLOW)]),
    'Sign tank': (6.2, 2.6, 'd9412f', CREAM, [('LAST WATER', .85, None), ('THAT IS STILL WET', .5, YELLOW)]),
    'Sign school': (6., 2.6, YELLOW, NAVY, [('SKI SCHOOL', .8, None), ('LESSON 1: STOPPING', .46, 'd9412f')]),
    'Sign mogul': (5.4, 2.2, CREAM, NAVY, [('THESE ARE NOT', .52, None), ('SPEED BUMPS', .62, 'd9412f')])}


def signs(m):
    out = {}
    for i, (n, (w, h, back, ink, lines)) in enumerate(SIGNS.items()):
        b = Kit(60 + i)
        for x in (-w * .33, w * .33): b.log((x, .16, -.8), (x, .16, 1.25 + h), .13, DARKWOOD, 7); b.heap(.6, .26, 9, at(x, .16, -.06), i)
        b.board(w, h, lines, upright(0, 0, 1.15 + h / 2) @ rot('Z', [1.2, -1.5, .8][i % 3]), back, ink, WOOD, .16, True, i); out[n] = b.save(n, m['enamel'])
    return out


def snowball(b, r, x=0, y=0, z=0): b.lathe([(r * sin(pi * j / 7), z + r - r * cos(pi * j / 7)) for j in range(8)], 11, snowy(None, z, z + 1.6 * r), at(x, y), True, (False, False))


def jokes(m):
    out = {}; b = Kit(80)                                                # skis stuck in a heap of snow
    b.heap(1.5, .5, 12, None, 3)
    for x, a, c in ((-.55, -9, RED), (-.25, -4, RED), (.35, 7, TEAL), (.62, 12, TEAL)): T = at(x, .1, 0) @ rot('Y', a); b.box((0, 0, 1.5), (.2, .06, 3.1), c, T, .02); b.box((0, -.02, 2.2), (.21, .07, .3), CREAM, T, .01); b.tube([(0, 0, 3.0), (0, -.1, 3.3), (0, -.35, 3.5)], .08, 5, c, T)
    for x in (-.9, 1.): b.tube([(x, -.2, 0), (x * 1.1, -.2, 1.9)], .035, 5, NAVY); b.lathe([(.16, .35), (.16, .38)], 8, [YELLOW], at(x * 1.02, -.2, 0), False)
    out['Skis in the snow'] = b.save('Skis in the snow', m['enamel'])
    b = Kit(81)                                                          # a sledge, upside down
    for y in (-.45, .45): b.tube([(-1.1, y, .75), (.8, y, .75), (1.2, y, .62), (1.35, y, .3)], .07, 6, RED)
    for x in (-.8, -.25, .3, .85): b.box((x, 0, .3), (.34, 1.15, .09), WOOD, None, .02)
    for x in (-.7, .7):
        for y in (-.45, .45): b.tube([(x, y, .3), (x, y, .75)], .05, 5, RED)
    b.heap(1.1, .28, 10, at(-.1, 0, 0), 8); out['Sledge'] = b.save('Sledge', m['enamel'])
    b = Kit(82)                                                          # a pile of snowballs, ready
    for z, n in ((0, 3), (1, 2), (2, 1)):
        for i in range(n):
            for j in range(n): snowball(b, .5, (i - (n - 1) / 2) * .92, (j - (n - 1) / 2) * .92, z * .74 - .1)
    out['Snowballs'] = b.save('Snowballs', m['snow'])
    b = Kit(83)                                                          # legs of a surfer who fell in head first, with a board beside
    b.heap(1., .42, 11, None, 5)
    for f in (-1, 1): b.tube([(f * .2, 0, .2), (f * .34, .05, .85), (f * .45, -.12 * f, 1.5)], [.17, .15, .11], 7, 'eab08a'); b.tube([(f * .45, -.12 * f, 1.5), (f * .47, -.12 * f - .3, 1.62)], .1, 6, 'eab08a')
    b.tube([(-.2, 0, .3), (-.3, .03, .62)], .24, 8, 'ff4f8b'); b.tube([(.2, 0, .3), (.3, .03, .62)], .24, 8, 'ff4f8b'); T = at(1.1, .1, 0) @ rot('Y', 14)
    P = [(.36 * sin(pi * t) ** .6 * f, 0, t * 2.9) for f in (-1, 1) for t in np.linspace(.02, .98, 9)]; q = 9
    for d in (-.05, .05): b.add([(x, d, z) for x, _, z in P], [[i, i + 1, q + i + 1, q + i][::(1 if d < 0 else -1)] for i in range(q - 1)], TEAL if d < 0 else YELLOW, False, T)
    out['Surfer in the snow'] = b.save('Surfer in the snow', m['enamel'])
    b = Kit(84)                                                          # the rescue dog. It's soup in the barrel, and he drinks it himself
    fur, white = 'b5682f', 'fbf3e4'; ell = lambda x, y, z, rx, ry, rz, c, n=12, k=7: b.lathe([(sin(pi * j / k), -cos(pi * j / k)) for j in range(k + 1)], n, c, at(x, y, z) @ Matrix.Diagonal((rx, ry, rz, 1)), True, (False, False))
    ell(-.35, 0, .62, .72, .5, .6, fur); ell(.18, 0, .8, .45, .44, .62, white); ell(.5, 0, 1.62, .44, .42, .42, fur); ell(.86, 0, 1.5, .3, .25, .22, white); ell(1.14, 0, 1.58, .09, .11, .08, '2b2320', 8, 5); ell(.62, 0, 1.76, .3, .12, .3, white)
    for f in (-1, 1): ell(.42, f * .42, 1.5, .13, .1, .36, '6e4128', 8, 5); ell(.83, f * .2, 1.76, .06, .06, .08, '1d1a1a', 6, 4); b.tube([(.42, f * .26, .7), (.55, f * .28, .1)], [.17, .15], 7, white); ell(.62, f * .28, .1, .2, .14, .12, white, 8, 5); ell(-.55, f * .42, .25, .42, .2, .22, fur, 8, 5)
    ell(.98, 0, 1.33, .12, .08, .2, 'ff7f9a', 7, 4); b.lathe([(.2, -.3), (.27, -.12), (.27, .12), (.2, .3)], 10, ['a8663a', YELLOW, 'a8663a'], at(.72, 0, 1.02) @ rot('X', 90), False); b.tube([(.35 * cos(a) + .35, .42 * sin(a), 1.2 - .1 * cos(a)) for a in np.linspace(0, tau, 14)], .06, 6, RED, None, True, False); b.tube([(-1., 0, .6), (-1.35, .1, .9), (-1.4, .15, 1.3)], [.16, .15, .05], 7, white)
    b.lathe([(.3, 0), (.42, .16), (.38, .16), (.28, .06)], 12, [RED, RED, 'e8902e'], at(1.5, .1, 0), False, (True, True)); out['Soup dog'] = b.save('Soup dog', m['enamel'])
    b = Kit(85)                                                          # one track of a ski on each side of this small tree... and a hat on top
    b.lathe([(.5, 0), (.62, .3), (.55, .62), (0, .95)], 12, [RED, RED, RED], None, True); b.tube([(.6 * cos(a), .6 * sin(a), .1) for a in np.linspace(0, tau, 17)], .14, 6, CREAM, None, True, False); snowball(b, .2, 0, 0, .82); out['Bobble hat'] = b.save('Bobble hat', m['cloth'])
    b = Kit(86)                                                          # the bar. The menu says ICE
    for y in range(-3, 4):
        for z in range(2): b.box((0, y * .78 + (.39 if z else 0), .3 + z * .56), (.8, .74, .52), ['bfe0f7', 'dcf0fc', 'a9d2f2'][(y + z) % 3], None, .06)
    b.box((0, .1, 1.46), (1.1, 5.9, .16), 'eaf7ff', None, .05)
    for y in (-2.7, 2.9): b.log((-.9, y, -.4), (-.9, y, 4.2), .1, DARKWOOD, 7)
    for i in range(8): y = -2.9 + i * .86; b.add([(-1.5, y, 3.95), (-1.5, y + .86, 3.95), (-.4, y + .86, 4.4), (-.4, y, 4.4), (.7, y + .86, 3.8), (.7, y, 3.8)], [(0, 1, 2, 3), (3, 2, 4, 5)], RED if i % 2 else CREAM)
    b.board(3.6, 1.9, [('MENU', .42, YELLOW), ('ICE', .6, None), ('ICE WITH ICE', .3, None)], at(-.75, .1, 2.65) @ rot('Z', 90) @ rot('X', 90), '20242f', CREAM, WOOD, .1, False)
    for y, c in ((-1.9, ORANGE), (-1.5, 'ff8fb0'), (1.4, TEAL)): b.lathe([(.05, 0), (.05, .16), (.16, .4)], 8, [c], at(.2, y, 1.54), False)
    for y in (-1.8, 0, 1.8): b.lathe([(.3, .7), (.3, .85)], 10, ['c9e6fa'], at(1.1, y, 0), False); b.tube([(1.1, y, 0), (1.1, y, .7)], .08, 6, IRON)
    b.heap(1., .3, 10, at(-1., -3.2, 0), 2); out['Frozen bar'] = b.save('Frozen bar', m['enamel'])
    b = Kit(87)                                                          # hockey goal, someone is in it
    b.tube([(0, -1.5, 0), (0, -1.5, 1.5), (0, 1.5, 1.5), (0, 1.5, 0)], .09, 7, RED); b.tube([(0, -1.5, .05), (-1.2, -1.2, .05), (-1.2, 1.2, .05), (0, 1.5, .05)], .06, 6, RED); b.tube([(0, -1.5, 1.5), (-1.2, -1.2, .05)], .05, 6, CREAM); b.tube([(0, 1.5, 1.5), (-1.2, 1.2, .05)], .05, 6, CREAM)
    for i in range(1, 8): y = -1.5 + i * .375; b.tube([(0, y, 1.5), (-1.2, y * .8, .05)], .022, 4, CREAM, None, True, False)
    for i in range(1, 5): t = i / 5; b.tube([(-1.2 * t, -1.5 + .3 * t, 1.5 - 1.45 * t), (-1.2 * t, 1.5 - .3 * t, 1.5 - 1.45 * t)], .022, 4, CREAM, None, True, False)
    out['Hockey goal'] = b.save('Hockey goal', m['enamel'])
    for k, (r, h) in enumerate(((2.6, .9), (1.7, .7), (3.6, 1.2))): b = Kit(90 + k); b.heap(r, h, 14, at(0, 0, -.1), k, .75); b.heap(r * .55, h * .75, 11, at(r * .8, r * .3, -.1), k + 4); out['Snow heap %d' % k] = b.save('Snow heap %d' % k, m['snow'])
    b = Kit(95)                                                          # a board on two posts with how far you flew
    b.log((0, 0, -.6), (0, 0, 2.1), .12, DARKWOOD, 7); out['post'] = None; del out['post']
    return out


def metre(m, text, col):
    b = Kit(96)
    for y in (-1.1, 1.1): b.log((0, y, -.8), (0, y, 2.9), .12, DARKWOOD, 7)
    for f in (0, 180): b.board(3., 1.5, [(text, .95, None)], at(0, 0, 2.2) @ rot('Z', f + 90) @ rot('X', 90) @ at(0, 0, .16), col, CREAM, CREAM, .12, f == 0)
    return b.save('Metre board ' + text, m['enamel'])


def tracks(m, ht, plan, free):
    """Lines of skis down the open slopes, two narrow blue grooves painted 4 cm over the snow. One pair passes a small tree on both sides."""
    b = Kit(97); r = Random(21); made = 0; X0, X1, Y0, Y1 = plan['extent']
    grad = lambda x, y: ((ht(x + 1, y) - ht(x - 1, y)) / 2, (ht(x, y + 1) - ht(x, y - 1)) / 2)
    for _ in range(400):
        if made >= 26: break
        a = r.uniform(0, tau); x, y = 292 * cos(a) * r.uniform(.75, .96), 246 * sin(a) * r.uniform(.75, .96); way = atan2(-y, -x) + r.uniform(-.5, .5); swing, long, ph = r.uniform(.35, .9), r.uniform(9, 17), r.uniform(0, 6); path = []
        for i in range(90):
            if not free(x, y, 1.5): break
            path.append((x, y)); t = way + swing * sin(i * 1.4 / long * tau + ph); gx, gy = grad(x, y); x += 1.4 * cos(t) - .5 * gx; y += 1.4 * sin(t) - .5 * gy
        if len(path) < 26: continue
        made += 1; q = CubicSpline(np.arange(len(path)), gaussian_filter1d(np.array(path), 1.3, axis=0, mode='nearest')); path = [tuple(q(i / 2)) for i in range(2 * len(path) - 1)]        # skis draw curves, not corners
        for off in (-.34, .34):
            L, R = [], []
            for i, (px, py) in enumerate(path):
                qx, qy = path[min(i + 1, len(path) - 1)]; ox, oy = path[max(i - 1, 0)]; d = hypot(qx - ox, qy - oy); nx, ny = -(qy - oy) / d, (qx - ox) / d; w = .09 * min(1, i / 6, (len(path) - 1 - i) / 6)
                for S, e in ((L, w), (R, -w)): u, v = px + nx * (off + e), py + ny * (off + e); S.append((u, v, ht(u, v) + .045))
            b.ribbon(R, L, '9dbde8', None, True)
    print('TRACKS', made, len(b.f)); return b.save('Ski tracks', m['snow'])
