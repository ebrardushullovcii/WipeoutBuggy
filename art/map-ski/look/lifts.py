"""Gondola stations, cabins, chairlifts. Every post stands where the layout has one and is exactly as thick, so you hit what you see."""
from kit import *


def station(m):
    """7 m each way along the run (+X is downhill), 13.5 m to both sides. Cars and surfers pass between the posts, 22 m apart, under 8.6 m."""
    b = Kit(1); g = Kit(2)
    for y in (-11, 11):                                                 # stone feet, timber heads, exactly over the solid posts
        T = at(0, y); b.lathe([(1.36, -4), (1.36, 2.2), (1.42, 2.3), (1.42, 2.75), (1.32, 2.85)], 12, ['8d97a8', 'a3adbd', '77839a'], T, False); b.lathe([(1.31, 2.8), (1.31, 8.7)], 12, [WOOD], T, False, (False, False))
        for z in (4.2, 6.6): b.lathe([(1.4, z), (1.4, z + .34)], 12, [IRON], T, False)
        for k in range(12):                                             # stones and planks painted on
            if k % 2: b.box((1.33 * cos(tau * (k + .5) / 12), y + 1.33 * sin(tau * (k + .5) / 12), 5.7), (.1, .34, 5.4), DARKWOOD, None, .02)
            q = .4 + (k * 7 % 5) * .42; b.box((1.32 * cos(tau * (k + .5) / 12), y + 1.32 * sin(tau * (k + .5) / 12), q), (.22, .5, .34), ['b9c2cf', '7f8aa0', '99a4b5'][k % 3], at(0, 0), .06)
        for sx in (-1, 1): b.log((sx * .9, y, 6.2), (sx * 5.2, y, 8.9), .26, DARKWOOD)
        s_ = -1 if y > 0 else 1; b.log((0, y + s_ * 1.1, 6.3), (0, y + s_ * 4.4, 8.9), .26, DARKWOOD); b.heap(2.1, .62, 12, at(0, y, -.15), int(y))
    b.box((0, 0, 9.), (14, 27, .5), DARKWOOD, None, .08)
    for y in range(-13, 14, 2): b.box((0, y, 8.7), (14.4, .32, .34), WOOD, None, .05)
    # The chalet: logs, windows with warm light, a gable towards the valley
    for x in (-5.6, 5.6):
        for k in range(5): b.tube([(x, -12.4, 9.55 + k * .62), (x, 12.4, 9.55 + k * .62)], .33, 8, WOOD if k % 2 else 'b5743f')
    for y in (-12., 12.):
        for k in range(5): b.tube([(-6.1, y, 9.55 + k * .62), (6.1, y, 9.55 + k * .62)], .33, 8, WOOD if k % 2 else 'b5743f')
    for x, f in ((5.98, 1), (-5.98, -1)):
        for y in (-9.6, -6.4, 6.4, 9.6):
            b.box((x, y, 10.9), (.3, 1.7, 1.7), CREAM, None, .05); g.box((x + f * .13, y, 10.9), (.14, 1.35, 1.35), WARM, None, .02); b.box((x + f * .2, y, 10.9), (.08, .12, 1.4), CREAM, None, .01); b.box((x + f * .2, y, 10.9), (.08, 1.4, .12), CREAM, None, .01)
            for e in (-1, 1): b.box((x + f * .02, y + e * 1.2, 10.9), (.2, .55, 1.7), RED, None, .04)
            b.box((x + f * .34, y, 9.93), (.46, 1.9, .34), DARKWOOD, None, .04)
            for i in range(5): b.lathe([(.05, 0), (.2, .16), (.12, .34), (0, .38)], 6, [['e5484d', 'ff8fb0', 'fff3dc'][(i + int(y)) % 3]], at(x + f * .36, y - .7 + i * .35, 10.05))
    # Roof: two slopes that look to the valley and the mountain, thick snow, ridge along Y
    for f in (-1, 1):
        L = hypot(8.3, 2.5); T = at(f * 4.15, 0, 13.95) @ rot('Y', f * degrees(atan2(2.5, 8.3))); b.box((0, 0, 0), (L, 29, .34), DARKWOOD, T, .06); b.pillow(0, 0, .15, L * .98, 28.6, .95, T, 9, 16, .05, 3 + f)
        for y in (-14.6, 14.6): b.box((0, y, .1), (L + .3, .3, .6), 'e8d3ae', T, .06)
        for i in range(8): b.tube([(f * 7.4, -13 + i * 3.7, 12.3), (f * 6., -13 + i * 3.7, 12.)], .16, 6, DARKWOOD)
        b.icicles((f * 8.25, -14, 12.62), (f * 8.25, 14, 12.62), 30, 1.1, None, 7 + f)
    for y in (-12.3, 12.3): b.add([(-6.2, y, 12.4), (6.2, y, 12.4), (0, y, 14.9)], [(0, 1, 2)] if y < 0 else [(2, 1, 0)], WOOD)
    # Machinery: the big yellow wheel under the roof, its motor, and the ropes that leave for the mountain
    for z in (7.9, 8.25): b.lathe([(4.9, z), (5.25, z), (5.25, z + .22), (4.9, z + .22), (4.9, z)], 28, [YELLOW], at(-3.2, 0), True, (False, False))
    b.lathe([(.7, 7.7), (.7, 9.)], 10, [IRON], at(-3.2, 0))
    for k in range(6): b.box((2.5, 0, 8.12), (4.9, .3, .3), YELLOW, at(-3.2, 0) @ rot('Z', k * 60), .04)
    b.box((-5.6, 0, 15.6), (3., 3.4, 2.6), 'd9dfe8', at(1.2, 0), .12); b.pillow(-4.4, 0, 16.9, 3.1, 3.5, .5, None, 7, 7, .06, 5)
    for k in range(5): b.box((-2.86, -1.2 + k * .6, 15.7), (.1, .4, 1.6), IRON, None, .02)
    b.tube([(-5.2, 1.1, 16.8), (-5.2, 1.1, 18.5)], .28, 8, RED); b.lathe([(.45, 18.4), (.45, 18.7), (0, 19.)], 8, [IRON], at(-5.2, 1.1))
    return {'Gondola station': b.save('Gondola station', m['timber']), 'Gondola station lamps': g.save('Gondola station lamps', m['lamp'])}


def signs(m, names):
    """One board and one round shield per run, in its colour."""
    out = {}; small = ['PLEASE KNOCK FIRST', 'NOT THAT RED', 'BRING A TORCH', 'SUGGESTIONS WELCOME']
    for k, n in enumerate(names):
        b = Kit(20 + k); T = upright(8.3, 0, 15.5, 90); word = n.upper() if k < 3 else 'THE RUN NOBODY\nHAS NAMED'; b.board(15 if k < 3 else 16, 3.6, [(word, 1.55, None), (small[k], .62, YELLOW if k != 3 else NAVY)] if k < 3 else [('THE RUN NOBODY HAS NAMED', 1.1, NAVY), (small[k], .66, NAVY)], T, PISTE[k], CREAM, WOOD, .3, True, k)
        for y in (-6, 6): b.log((7.9, y, 12.4), (7.9, y, 17.), .2, DARKWOOD)
        for f in (1, -1): Q = at(f * 7.6, 0, 11.) @ rot('Z', 90 * f) @ rot('X', 90); b.lathe([(1.5, -.1), (1.5, .1)], 24, [CREAM], Q, False); b.lathe([(1.28, .1), (1.28, .16)], 24, [PISTE[k]], Q, False); b.letters(str(k + 1), 1.9, CREAM, Q @ at(0, 0, .2))
        out[n] = b.save('Station sign ' + n, m['enamel'])
    return out


def cabin(m, name, col, skis_only):
    b = Kit(5); r = lambda q: [(cos(tau * (i + .5) / 16), sin(tau * (i + .5) / 16)) for i in range(16)]; P = []; prof = [(.62, -1.75), (.92, -1.62), (1., -1.2), (1., -.25), (.98, .85), (.8, 1.45), (.5, 1.66)]
    sq = lambda a, k, sx, sy: ((abs(cos(a)) ** .5) * copysign(1, cos(a)) * k * sx, (abs(sin(a)) ** .5) * copysign(1, sin(a)) * k * sy)
    for k, z in prof:
        for i in range(20): x, y = sq(tau * i / 20, k, 2., 1.6); P.append((x, y, z))
    F = []; C = []
    for j in range(len(prof) - 1):
        for i in range(20): F.append([j * 20 + i, j * 20 + (i + 1) % 20, j * 20 + 20 + (i + 1) % 20, j * 20 + 20 + i]); C.append(col if j != 3 else (CREAM if i in (2, 3, 7, 12, 13, 17) else '35648c'))
    F += [list(range(20))[::-1], list(range(120, 140))]; C += [IRON, col]; b.add(P, F, C, True)
    b.lathe([(1.02, -.42), (1.05, -.38), (1.05, -.24), (1.02, -.2)], 20, [CREAM], Matrix.Diagonal((1.98, 1.6, 1, 1)), False, (False, False)); b.pillow(0, 0, 1.52, 2.9, 2.3, .45, None, 8, 7, .04, 2)
    b.box((0, 0, 2.9), (.26, .3, 2.7), IRON, None, .05); b.box((0, 0, 4.05), (1.3, .36, .36), IRON, None, .06)
    for x in (-.45, .45): b.lathe([(.24, -.12), (.24, .12)], 10, [YELLOW], at(x, 0, 4.2) @ rot('X', 90), False)
    b.box((2.05, 0, -.7), (.16, 1.6, .5), IRON, None, .03)
    for i, c in enumerate([ORANGE, TEAL, 'ff8fb0', CREAM]): y = -.6 + .4 * i; b.box((2.16, y, .15), (.07, .16, 2.5), c, None, .02); b.box((2.16, y, 1.45), (.07, .16, .3), c, at(0, 0) @ at(0, 0, 0), .02)
    if skis_only:
        for a in (-24, 24): b.box((0, -1.62, .3), (.2, .06, 1.7), YELLOW, at(0, 0, .3) @ rot('Y', a) @ at(0, 0, -.3), .02)
    return b.save(name, m['enamel'])


def ropes(m):
    """From the station up to the mountain, in the station's own frame. The cabins hang on the right one, at 13, 16 and 19 m."""
    b = Kit(6); z = lambda u: 12.95 + (-14 - u) * 3 / 16
    for y in (-5, 5): b.tube([(-3.2, y, 8.2), (-7.5, y, 10.4), (-14, y, 12.95)] + [(u, y, z(u) - 1.2 * sin(pi * ((-u - 14) % 48) / 48)) for u in range(-22, -207, -8)] + [(-206, y, z(-206))], .09, 5, IRON)
    return b.save('Gondola ropes', m['steel'])


def pylon(m):
    b = Kit(7); L = 40
    for sx in (-1, 1):
        for sy in (-1, 1): b.tube([(sx * 3.2, sy * 3.2, -L), (sx * .7, sy * .7, 0)], .28, 6, 'c8413a')
    for k in range(9):
        z0, z1 = -L * k / 9, -L * (k + 1) / 9; a, c = [.7 + 2.5 * -q / L for q in (z0, z1)]
        for t in range(4): M = rot('Z', 90 * t); b.tube([(a, -a, z0), (c, c, z1)], .13, 5, 'e8e2d6', M, True, False); b.tube([(c, -c, z1), (c, c, z1)], .15, 5, 'e8e2d6', M, True, False)
    b.box((0, 0, .3), (1.2, 12.4, .7), IRON, None, .1)
    for y in (-5, 5): b.box((0, y, .95), (3.4, .4, .5), YELLOW, None, .08)
    b.pillow(0, 0, .62, 1.2, 8.6, .4, None, 5, 9, .06, 1); return b.save('Gondola pylon', m['steel'])


def chair(m):
    """Hangs 4.6 m under its rope and faces +X, the way it goes. The game moves these: the mesh has to be called Chair float and its origin has to stay."""
    b = Kit(8); w = 1.7
    b.box((.02, 0, -.02), (1.5, 3.3, .2), RED, None, .08); b.box((-.76, 0, .72), (.2, 3.3, 1.15), RED, rot('Y', -7), .08)
    for y in (-.82, 0, .82): b.box((.02, y, .09), (1.42, .05, .05), 'a82630', None, .01); b.box((-.66, y, .75), (.05, .05, 1.1), 'a82630', rot('Y', -7), .01)
    b.pillow(-.95, 0, 1.27, .34, 3.2, .2, None, 5, 9, .06, 4)
    for y in (-w, w): b.tube([(.75, y, -.12), (-.72, y, -.12), (-.95, y, 1.3), (-.5, y * .8, 2.1), (0, y * .35, 2.6)], .075, 7, STEEL); b.tube([(-.8, y, .85), (.35, y, .95), (.85, y, .55)], .06, 6, YELLOW)
    b.tube([(.85, -w, .55), (.85, w, .55)], .06, 6, YELLOW); b.tube([(.95, -1.2, -.72), (.95, 1.2, -.72)], .06, 6, YELLOW)
    for y in (-.6, .6): b.tube([(.85, y, .55), (.95, y, -.72)], .045, 6, YELLOW)
    b.tube([(0, -.6, 2.6), (0, .6, 2.6)], .09, 7, STEEL); b.tube([(0, 0, 2.6), (-.28, 0, 3.2), (-.28, 0, 3.9), (0, 0, 4.55)], .09, 8, STEEL); b.box((0, 0, 4.6), (.62, .2, .24), IRON, None, .04); return b.save('Chair float', m['enamel'])


def mast(m, end=False):
    """Over the layout's solid mast, 1 m in radius up to 12.5 m."""
    b = Kit(9); b.lathe([(1.02, -4), (1.02, 2.3)], 14, ['f0f3f8'], None, False)
    for k in range(4): b.lathe([(1.05, .1 + k * .55), (1.05, .38 + k * .55)], 14, [ORANGE], None, False)
    b.lathe([(1.01, 2.3), (.96, 7), (.86, 12.4)], 14, ['3f7fc4', '4a8bd0'], None, True); b.lathe([(1.1, 2.3), (1.1, 2.55)], 14, [IRON], None, False); b.heap(2., .55, 12, at(0, 0, -.12), 3)
    for z in np.arange(3.2, 12, .62): b.box((0, -1.12, z), (.62, .07, .07), 'e8eef6', None, .01)
    for x in (-.34, .34): b.tube([(x, -1.13, 2.9), (x, -1.13, 12.4)], .05, 5, 'e8eef6')
    b.box((0, 0, 12.35), (.95, 7.2, .72), YELLOW, None, .1); b.pillow(0, 0, 12.68, .95, 7.1, .42, None, 5, 12, .1, 6)
    for y in (-3, 3):
        b.box((0, y, 11.93), (3.4, .16, .3), IRON, None, .05)
        for x in (-1.35, -.45, .45, 1.35): b.lathe([(.31, -.1), (.24, -.05), (.24, .05), (.31, .1)], 10, ['2b3546', 'c9d2dd'], at(x, y, 12.22) @ rot('X', 90), False)
    return b.save('Lift tower', m['steel'])


def wheel(m):
    """The wheel at each end of a lift, on top of the mast. The rope goes round it, 3 m from the middle."""
    b = Kit(10); b.lathe([(2.72, 12.28), (3.05, 12.34), (3.05, 12.42), (2.86, 12.5), (3.05, 12.58), (3.05, 12.66), (2.72, 12.72), (2.72, 12.28)], 28, [YELLOW], None, True, (False, False))
    for k in range(6): b.box((1.5, 0, 12.5), (2.7, .26, .26), YELLOW, rot('Z', k * 60 + 30), .04)
    b.box((0, 0, 13.6), (3.4, 4.6, 1.6), 'd9412f', None, .14); b.pillow(0, 0, 14.38, 3.5, 4.7, .75, None, 8, 9, .08, 8); b.icicles((1.75, -2.2, 12.85), (1.75, 2.2, 12.85), 7, .8, None, 4); b.icicles((-1.75, -2.2, 12.85), (-1.75, 2.2, 12.85), 7, .8, None, 5)
    for f in (-1, 1): b.box((f * 1.72, 0, 13.65), (.1, 2.6, .8), CREAM, None, .03); b.letters('LIFT', .74, 'd9412f', at(f * 1.79, 0, 13.65) @ rot('Z', 90 * f) @ rot('X', 90))
    return b.save('Lift wheel', m['enamel'])


def rope(m): b = Kit(11); b.tube([(-.5, 0, 0), (.5, 0, 0)], .085, 6, '39465a', None, True, False); return b.save('Lift rope', m['steel'])
