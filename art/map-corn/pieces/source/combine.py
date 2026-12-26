"""The Harvest's combine, 24 m wide, with the cow at the wheel. She has a license. She's looking at her phone.

The code draws the wheels and legs itself: it lifts the whole thing over towers on its own legs, like somebody with a long skirt over a puddle."""
from rig import *

DARK, DEEP, GLASS = '2c2438', '7a1d22', '86d8e8'
HALF = 12.


def cow_parts(m, y, z, k=1.75):
    """She sits at the wheel. Bigger than life, so you can see her from the field."""
    M = at(0, y, z) @ Matrix.Scale(k, 4); W = lambda x, yy, zz: tuple(M @ V((x, yy, zz)))
    hide, dark, pink = 'fff6e6', '2f2a40', 'f4a3a0'
    spot = lambda p: dark if sin(p.x * 5.1 + 1.0) * cos(p.y * 3.1 + p.z * 5.6 + .6) > .22 else hide
    b = m.part('Cow', W(0, 0, 0), 'Body'); b.lathe([(.5, 0), (.66, .25), (.62, .7), (.4, 1.12), (.24, 1.3)], 14, spot, M, True); b.lathe([(.36, 1.14), (.39, 1.2), (.36, 1.27)], 12, RED, M, False); b.ball((0, -.4, 1.12), .11, GOLD, 8, 5, 1., M)
    h = m.part('Cow_head', W(0, 0, 1.3), 'Cow'); H = M @ at(0, -.08, 1.62)
    h.ball((0, 0, 0), .44, hide, 14, 9, .98, H); h.ball((.2, -.16, .16), .27, dark, 9, 6, 1., H @ Matrix.Scale(1.02, 4)); h.ball((0, -.36, -.17), .32, pink, 12, 8, .78, H)
    for q in (-1, 1):
        h.ball((q * .12, -.655, -.12), .045, 'b85f6a', 6, 4, 1., H); h.ball((q * .17, -.33, .2), .135, 'ffffff', 10, 7, 1.15, H); h.ball((q * .16, -.44, .155), .066, INK, 7, 5, 1.1, H)
        h.add([(q * .17 + .15 * cos(t), -.33 - .135 * sin(p) - .012, .2 + .165 * cos(p)) if False else (q * .17 + .15 * sin(p) * cos(t), -.33 - .15 * sin(p) * sin(t), .2 + .17 * cos(p)) for p in (0.01, .5, 1.0, 1.32) for t in np.linspace(-.2, pi + .2, 8)], [[i * 8 + j, i * 8 + j + 1, i * 8 + j + 9, i * 8 + j + 8] for i in range(3) for j in range(7)], 'e3cdb8' if q < 0 else dark, True, H, .03, (q * .17, -.3, .1))   # half shut
        h.lathe([(.085, 0), (.07, .14), (.012, .32)], 7, CREAM, H @ at(q * .22, 0, .36) @ rot('Y', q * 24), True)
        e = m.part('Cow_ear_' + 'LR'[q > 0], tuple(H @ V((q * .38, 0, .18))), 'Cow_head'); e.ball((0, 0, 0), .2, dark if q > 0 else hide, 9, 6, .42, H @ at(q * .58, .02, .16) @ rot('Y', q * 16)); e.ball((0, -.05, -.02), .13, pink, 7, 5, .3, H @ at(q * .58, .0, .14) @ rot('Y', q * 16))
    j = m.part('Cow_jaw', tuple(H @ V((0, -.1, -.3))), 'Cow_head'); j.ball((0, -.31, -.33), .23, 'e98f90', 10, 6, .5, H)
    h.tube([(-.3, -.45, -.27), (-.62, -.62, -.2), (-.8, -.66, .02)], .02, 5, GOLD, H)     # a straw to chew on
    a = m.part('Cow_arm_L', W(-.5, -.1, .95), 'Cow'); a.tube([(-.42, 0, .98), (-.72, -.42, .72), (-.5, -.86, .74)], [.17, .15, .14], 9, hide, M); a.tube([(-.52, -.82, .74), (-.36, -1.04, .76)], [.155, .17], 9, INK, M)
    a = m.part('Cow_arm_R', W(.5, -.1, .95), 'Cow'); a.tube([(.42, 0, .98), (.86, -.3, .74), (.74, -.72, .84)], [.17, .15, .14], 9, spot, M); a.tube([(.76, -.68, .84), (.66, -.84, .96)], [.155, .165], 9, INK, M)
    P = M @ at(.6, -.92, 1.2) @ rot('Z', 24) @ rot('X', 34); a.box((0, 0, 0), (.42, .07, .74), VIOLET, P, .05); a.box((0, .045, .01), (.35, .02, .62), 'c8fff0', P, .01); a.ball((.1, -.05, .25), .045, INK, 6, 4, 1., P); a.add([(-.1, -.045, -.2), (.1, -.045, -.2), (0, -.045, .0)], [[0, 1, 2]], GOLD, False, P)
    t = m.part('Thumb', tuple(P @ V((-.2, .06, -.3))), 'Cow_arm_R'); t.tube([(-.24, .02, -.34), (-.16, .1, -.2), (-.02, .11, -.1)], [.06, .055, .05], 7, INK, P)
    # her cap, back to front
    h.lathe([(.4, .27), (.39, .37), (.26, .5), (.02, .55)], 12, [TEAL, TEAL, TEAL], H @ rot('X', 8), True, (False, True)); h.box((0, .5, .29), (.42, .34, .05), CREAM, H @ rot('X', 8), .02)


def combine():
    m = Model('Combine'); b = m.part('Body')
    # ---- the hull: a barn on wheels
    side = lambda x: [(-4.15, .9), (6.9, .9), (6.9, 7.2), (5.9, 8.), (-2.9, 8.), (-4.15, 6.6)]
    pts = [(x, y, z) for x in (-6.6, 6.6) for y, z in side(x)]; n = 6
    b.add(pts, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], RED, False, None, .02, (0, 1.4, 4.4))
    for s in (-1, 1):
        for y0, y1 in ((-3.7, -.4), (-.1, 3.2), (3.5, 6.5)): b.box((s * 6.72, (y0 + y1) / 2, 5.25), (.34, y1 - y0, 3.3), 'd8483a', None, .12)
        b.box((s * 6.75, 1.4, 7.35), (.5, 10.6, .38), CREAM, None, .1); b.box((s * 6.75, 1.4, 3.3), (.5, 10.9, .34), CREAM, None, .1)
        b.write('HOLY COMBINE', 1.5, CREAM, at(s * 6.95, 1.4, 5.3) @ rot('Z', 90 * s), .1, wide=9.2)
        for y in (-3.95, 6.7): b.box((s * 6.5, y, 4.3), (.6, .5, 6.7), CREAM, None, .12)
        # wheel arches: the wheels are pieces of their own
        for y, r in ((-1.9, 2.75), (4.7, 2.15)):
            arc = [(s * 7.25, y + r * cos(t), 1.9 + r * sin(t) if r > 2.5 else 1.45 + r * sin(t)) for t in np.linspace(0, pi, 10)]
            for a, c in zip(arc, arc[1:]): b.beam(a, c, (1.5, .26), DARK, None, .05)
        b.tube([(s * 7.0, -3.6, 1.1), (s * 7.0, -3.6, 3.)], .1, 6, STEEL); [b.box((s * 7.35, -3.9, z), (.9, .5, .14), STEEL, None, .04) for z in (1.2, 2., 2.8)]
        b.box((s * 5.2, 7.1, 6.1), (.8, .3, .8), 'ff7a4a', None, .1); b.box((s * 5.2, 7.1, 5.1), (.8, .3, .6), GOLD, None, .1)
    # ---- its face, over the mouth
    for s in (-1, 1):
        M = at(s * 3.7, -4.2, 5.35) @ rot('X', 90); b.lathe([(1.5, -.1), (1.5, .35), (1.28, .42)], 20, [INK, CREAM], M, False); b.lathe([(1.26, .3), (1.2, .52), (.75, .68), (.02, .74)], 20, ['fff7cf', 'fff7cf', 'ffffff'], M, True, (False, False)); b.lathe([(.52, .6), (.5, .78), (.02, .82)], 14, INK, M @ at(-s * .28, -.28), True, (False, False)); b.ball((-.13 - s * .28, -.05, .82), .13, 'ffffff', 6, 4, 1., M)
        L = [(s * 3.7 + 1.62 * cos(t), 1.62 * sin(t)) for t in np.linspace(.12, pi - .12, 11)]; pts = [(x, -4.2 - d, 5.35 + z * k + e) for d, k, e in ((.1, 1., .05), (.95, .96, .1), (1.0, .28, .28)) for x, z in L]      # sleepy lids
        b.add(pts, [[i * 11 + j, i * 11 + j + 1, i * 11 + j + 12, i * 11 + j + 11] for i in range(2) for j in range(10)], DEEP, True, None, .02, (s * 3.7, -3.4, 5.2))
        b.beam((s * 2.3, -5.05, 7.0 - .1), (s * 5.2, -5.05, 7.35), (.36, .5), DARK, None, .08)
    for i in range(5): b.box((0, -4.35, 4. + i * .62), (3.2 - .18 * i, .35, .32), CREAM if i % 2 == 0 else STEEL, None, .08)
    b.box((0, -4.5, 7.0), (2.9, .22, .95), GOLD, None, .08); b.write('MOO 1', .72, INK, at(0, -4.63, 7.0), .06, wide=2.4)
    # ---- the throat down to the mouth
    b.add([(x, y, z) for x in (-2.7, 2.7) for y, z in ((-4.0, 1.2), (-4.0, 3.9), (-6.2, 2.7), (-6.2, .55))], [[0, 1, 2, 3], [7, 6, 5, 4], [1, 5, 6, 2], [0, 3, 7, 4]], DEEP, False, None, .02, (0, -5, 2))
    # ---- the mouth: 24 m of it
    b.add([(x, y, z) for x in (-HALF, HALF) for y, z in ((-6.1, .35), (-6.1, 3.5), (-6.45, 3.65), (-6.5, .9), (-8.9, .42), (-8.9, .25))], [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)], 'e0a326', False, None, .02)
    b.beam((-HALF, -6.3, 3.62), (HALF, -6.3, 3.62), .42, CREAM, None, .08)
    for s in (-1, 1):
        q = [(-5.9, .3), (-5.9, 3.7), (-7.0, 3.9), (-9.0, 1.9), (-10.1, .35)]; k = 5; x0, x1 = s * (HALF - .05), s * (HALF + .5)
        b.add([(x, y, z) for x in (x0, x1) for y, z in q], [list(range(k)), list(range(k, 2 * k))[::-1]] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], RED, False, None, .02, (s * (HALF + .2), -7.4, 1.9)); b.box((s * (HALF + .56), -7.2, 2.), (.14, 1.6, 1.3), CREAM, None, .06)
        b.ball((s * (HALF + .2), -6.6, 4.35), .42, 'ff9a3a', 8, 6); b.tube([(s * (HALF + .2), -6.6, 3.6), (s * (HALF + .2), -6.6, 4.1)], .1, 5, DARK)
    N = 13                                                                       # snouts between the rows: its lower teeth
    for i in range(N): x = -HALF + 24 * (i + .5) / N; b.lathe([(.62, 0), (.5, .7), (.26, 1.6), (.05, 2.05)], 8, [CREAM, 'fff7e2', 'ffffff'], at(x, -8.6, .52) @ rot('X', 90 + 4) @ Matrix.Diagonal((1.1, .62, 1, 1)), True)
    # ---- the grain tank with a bit too much in it
    b.add([(x * w, y, z) for w, z, g in ((3.6, 8., 0), (5.2, 9.7, .7)) for x, y in ((-1, 1.7 - g), (1, 1.7 - g), (1, 6.3 + g * .4), (-1, 6.3 + g * .4))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'd8483a', False, None, .02, (0, 4, 8.6)); [b.beam(*q, .3, CREAM, None, .06) for q in (((-5.2, 1., 9.75), (5.2, 1., 9.75)), ((-5.2, 6.6, 9.75), (5.2, 6.6, 9.75)), ((-5.2, 1., 9.75), (-5.2, 6.6, 9.75)), ((5.2, 1., 9.75), (5.2, 6.6, 9.75)))]
    g = m.part('Corn', (0, 3.9, 9.4), 'Body'); r = Random(5); g.lathe([(1., 9.2), (.92, 9.75), (.55, 10.5), (.12, 10.95)], 14, ['f3b72e', 'ffc93f', 'ffd968'], at(0, 3.9) @ Matrix.Diagonal((5., 2.7, 1, 1)), True, (False, True))
    for i in range(26): t = r.uniform(0, tau); d = r.uniform(.1, .85); g.ball((5 * d * cos(t), 3.9 + 2.6 * d * sin(t), 10.75 - 1.05 * d), r.uniform(.24, .42), ['fff3d0', 'ffe08a', 'ffc93f'][i % 3], 7, 5)
    M = at(2.1, 3.4, 10.6) @ rot('Y', 38) @ rot('X', -14); g.lathe([(.3, -1.1), (.62, -.6), (.66, .3), (.4, 1.2), (.05, 1.6)], 10, ['ffcf45', 'f6b52a'], M, True); [g.add([(0, 0, 0), (-.4, .2, .9), (0, .3, 2.1), (.4, .2, .9)], [[0, 1, 2, 3], [3, 2, 1, 0]], '6fae3c', False, M @ rot('Z', 90 * q) @ at(0, .55, -1.3), .05) for q in range(4)]
    # ---- the pipe it spits with, folded along the side
    b.tube([(-5.6, 5.4, 8.), (-5.6, 5.4, 9.2), (-6.6, 4.2, 9.6), (-7.5, -.2, 8.9), (-7.7, -2.6, 8.5)], [.62, .62, .6, .55, .55], 10, [TEAL, CREAM, TEAL, TEAL]); b.tube([(-7.7, -2.6, 8.5), (-7.75, -3.3, 7.7)], [.62, .8], 10, DARK)
    # ---- the exhaust with a lid that rattles
    b.tube([(4.6, .1, 8.), (4.6, .1, 10.6)], [.42, .36], 10, STEEL); b.lathe([(.5, 9.0), (.5, 9.9)], 10, DARK, at(4.6, .1), False); l = m.part('Lid', (4.6, .5, 10.65), 'Body'); l.box((4.6, .08, 10.7), (.9, .95, .12), STEEL, None, .04)
    # ---- the cab: a shed with a porch, open in front so everybody sees who drives
    for x in (-2.5, 2.5):
        for y in (-3.8, .3): b.box((x, y, 10.15), (.32, .32, 4.4), CREAM, None, .07)
    b.box((0, -1.75, 8.05), (5.4, 4.5, .3), DARK, None, .08); b.box((0, -3.85, 8.6), (5.2, .3, 1.), RED, None, .08); b.box((0, .3, 10.), (4.9, .22, 3.8), 'e8d2ac', None, .05); [b.box((s * 2.5, -1.75, 8.6), (.26, 4., 1.), RED, None, .06) for s in (-1, 1)]
    for s in (-1, 1): b.add([(0, -4.6, 13.75), (0, 1., 13.75), (s * 3.4, 1., 12.25), (s * 3.4, -4.6, 12.25), (0, -4.6, 13.4), (0, 1., 13.4), (s * 3.4, 1., 11.9), (s * 3.4, -4.6, 11.9)], [[0, 1, 2, 3], [4, 5, 6, 7], [3, 2, 6, 7], [0, 3, 7, 4], [1, 2, 6, 5]], DEEP, False, None, .03, (0, -1.8, 12.4))
    for s in (-1, 1): b.beam((0, -4.65, 13.7), (s * 3.5, -4.65, 12.15), .3, CREAM, None, .05)
    b.box((0, -.6, 9.0), (1.9, 1.3, 1.6), TEAL, None, .25); b.box((0, .0, 10.4), (2.2, .4, 2.), TEAL, None, .16)
    b.tube([(-.5, -3.5, 8.5), (-.5, -2.9, 9.8)], .1, 6, INK); w = [(-.5 + .85 * cos(t), -2.86 + .34 * sin(t), 9.86 + .78 * sin(t)) for t in np.linspace(0, tau, 17)]; b.tube(w, .11, 6, INK, None, True, False)
    cow_parts(m, -1.35, 9.2, 1.7)
    # ---- the light on top
    b.lathe([(.55, 13.6), (.5, 13.9)], 12, DARK, at(0, -1.8), False); q = m.part('Beacon', (0, -1.8, 13.9), 'Body'); q.lathe([(.44, 13.9), (.46, 14.4), (.3, 14.75), (.02, 14.85)], 12, 'ff9a2e', at(0, -1.8), True); q.box((0, -2.25, 14.35), (.5, .12, .5), 'fff6c8', None, .03)
    # ---- the back: a ramp that drives. Its line is that of the solid ramp in the game
    A, B_ = V((0, 6.75, 7.72)), V((0, 21.25, .02)); d = (B_ - A).normalized(); up = V((0, -d.z, d.y)); up = up if up.z > 0 else -up; T = lambda x, t, h: tuple(A + d * t + up * h + X * x); Ln = (B_ - A).length
    b.add([T(x, t, h) for t in (0, Ln) for x, h in ((-7.5, 0), (7.5, 0), (7.5, -.6), (-7.5, -.6))], [[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7], [0, 3, 2, 1], [4, 5, 6, 7]], 'c98d4a', False, None, .02, T(0, Ln / 2, -.3))
    for i in range(12): t = .5 + (Ln - 1.2) * i / 11; b.beam(T(-6.7, t, .0), T(6.7, t, .0), (.12, .5), 'e8b56a' if i % 2 else 'b87a3a', None, .02)
    for s in (-1, 1): b.beam(T(s * 7.3, 0, .1), T(s * 7.3, Ln - .3, .1), (.55, .5), CREAM, None, .08); [b.beam(T(s * 7.3, t, -.4), (s * 7.3, (A + d * t).y - .2 * t, .9 if t < 9 else .4), .3, DARK, None, .05) for t in (3.5, 7., 10.5)]
    for i in range(3):                                                           # arrows: up here
        t = 11.6 - i * 3.6; b.add([T(x, t + e, .13) for x, e in ((-3., 1.4), (0, -.9), (3., 1.4), (3., 2.6), (0, .4), (-3., 2.6))], [[0, 1, 4, 5], [1, 2, 3, 4]], GOLD, False, None, .02, T(0, t, -9))
    b.box((0, 7.05, 4.2), (9.6, .3, 4.4), DARK, None, .1); M = at(0, 7.25, 5.9) @ rot('Z', 180); b.box((0, -.05, 0), (8.4, .2, 1.4), CREAM, M, .06)
    M = at(0, 21.3, 0) @ rot('Z', 180); [b.box((s * 6.6, -.2, .55), (1.1, .4, .5), 'ff5a4a', M, .08) for s in (-1, 1)]
    M = at(0, 0, 0); S = m.part('Sticker', T(0, 1.2, 0), 'Body'); q = Matrix((X * -1, d * -1, up)).transposed().to_4x4(); q.translation = A + d * 13.6 + up * .14; S.add([(-5., -.8, 0), (5., -.8, 0), (5., .8, 0), (-5., .8, 0)], [[0, 1, 2, 3]], CREAM, False, q, 0, (0, 0, -3)); S.write("HOW'S MY MOOING?", 1.05, RED, q @ at(0, 0, .02) @ rot('X', -90), 0, wide=9.2)
    # ---- the reel
    R = m.part('Reel', (0, -7.35, 2.55), 'Body'); C = at(0, -7.35, 2.55); r0 = 1.85
    R.tube([(-HALF + .15, 0, 0), (HALF - .15, 0, 0)], .3, 8, DARK, C)
    for x in (-HALF + .3, -HALF / 3, HALF / 3, HALF - .3):
        for i in range(6): t = tau * i / 6; R.beam((x, 0, 0), (x, r0 * cos(t), r0 * sin(t)), (.2, .24), RED, C, .04)
    for i in range(6):
        t = tau * i / 6; Q = C @ Matrix.Rotation(t, 4, 'X') @ at(0, r0, 0); R.box((0, 0, 0), (23.5, .34, .34), GOLD if i % 2 else CREAM, Q, .07)
        for j in range(20): x = -11.4 + 22.8 * j / 19; R.box((x, .34, -.12), (.13, .5, .1), DARK, Q, .03)
    A_ = m.part('Auger', (0, -6.85, 1.05), 'Body'); A_.tube([(-HALF + .2, -6.85, 1.05), (HALF - .2, -6.85, 1.05)], .34, 8, STEEL)
    for s in (-1, 1): p = [(s * (HALF - .3 - 11.2 * k / 40), -6.85 + .62 * cos(k * .8), 1.05 + .62 * sin(k * .8)) for k in range(41)]; A_.tube(p, .1, 4, 'c5d2d6', None, False)

    def drive(p, t):
        w = tau * t
        if p == 'Body': return shift(0, 0, .05 * sin(w * 9)) @ turn(.25 * sin(w * 4), .35 * sin(w * 5), 0)
        if p == 'Reel': return turn(360 * 3 * t)
        if p == 'Auger': return turn(360 * 4 * t)
        if p == 'Beacon': return turn(0, 0, 360 * 4 * t)
        if p == 'Lid': return turn(-14 - 13 * sin(w * 18))
        if p == 'Corn': return shift(0, 0, .06 * sin(w * 9 + 1)) @ turn(0, .8 * sin(w * 5 + 1))
        # once in a while she looks up. Then the phone wins again
        up = ease((t - .62) / .05) * (1 - ease((t - .84) / .06))
        if p == 'Cow': return turn(0, 2.5 * sin(w * 5 + 2), 2 * sin(w * 2))
        if p == 'Cow_head': return turn(11 - 15 * up, 3 * sin(w * 3) - 6 * (1 - up), 24 - 24 * up + 9 * up * sin(w * 9))
        if p == 'Cow_jaw': return shift(.05 * sin(w * 10), 0, -.055 + .055 * cos(w * 10))
        if p == 'Cow_ear_L': return turn(0, 26 * max(0, sin(w * 7)) ** 8, 0)
        if p == 'Cow_ear_R': return turn(0, -26 * max(0, sin(w * 5 + 1)) ** 8, 0)
        if p == 'Cow_arm_L': return turn(4 * sin(w * 3), 0, 6 * sin(w * 2))
        if p == 'Cow_arm_R': return turn(2.5 * sin(w * 4) + 7 * up, 0, 0)
        if p == 'Thumb': return turn(0, 0, 0) @ shift(0, 0, .11 * abs(sin(w * 8)) * (1 - up))
    m.clip('Combine_Drive', 4., drive); return m


def wheel():
    """One metre in radius. The code makes it as large as it needs."""
    m = Model('Combine_Wheel'); b = m.part('Wheel'); M = rot('Y', 90)
    b.lathe([(.62, -.36), (.9, -.4), (.96, -.3), (.96, .3), (.9, .4), (.62, .36)], 20, [DARK, '3a3048', DARK, '3a3048', DARK], M, False); b.lathe([(.62, -.3), (.55, -.34), (.2, -.42), (.18, .42), (.55, .34), (.62, .3)], 14, [GOLD, GOLD, RED, GOLD, GOLD], M, False)
    for i in range(12):
        t = tau * i / 12
        for s in (-1, 1): b.box((s * .19, 0, .97), (.42, .15, .13), '3a3048', rot('X', degrees(t) + s * 8) @ rot('Z', s * 18), .03)
        if i % 2 == 0:
            for s in (-1, 1): b.ball((s * .37, .36 * cos(t), .36 * sin(t)), .055, CREAM, 6, 4)
    return m


def leg():
    """One metre high, from the axle up. The code stretches it. Striped, because it is a stocking."""
    m = Model('Combine_Leg'); b = m.part('Leg'); n = 10; b.lathe([(.5, i / n) for i in range(n + 1)], 14, [CREAM, RED], None, True, (True, True)); return m


def car_bale():
    """What you are for a second and a half: 5.6 m of hay with your lights still on. Its middle is the origin and it is as long as a car."""
    m = Model('Car_Bale'); b = m.part('Bale'); r = Random(4); M = rot('X', 90); hay = lambda p: mix(STRAW, 'c08a30', .5 + .5 * sin(atan2(p.z, p.x) * 13 + p.y * 2.3) * cos(p.y * 5.1))
    b.lathe([(1.9, -2.72), (2.1, -2.5), (2.14, -1.2), (2.09, 0), (2.14, 1.2), (2.1, 2.5), (1.9, 2.72)], 26, hay, M, False, (True, True))
    for s in (-1, 1):
        sp = [(.1 + 1.72 * k / 46) for k in range(47)]; b.tube([(q * cos(k * .52), s * 2.75, q * sin(k * .52)) for k, q in enumerate(sp)], .06, 4, 'b9822c', None, False)
    for y in (-1.45, 1.45): b.lathe([(2.16, -.1), (2.24, 0), (2.16, .1)], 26, 'b5472f', at(0, y, 0) @ M, False, (False, False)); b.ball((0, y, 2.26), .22, 'c9583a', 7, 5); [b.tube([(0, y, 2.28), (s * .5, y - .2, 2.62), (s * .78, y - .05, 2.3), (.05 * s, y, 2.26)], .07, 5, 'c9583a') for s in (-1, 1)]
    for s in (-1, 1): b.lathe([(.5, -.05), (.5, .16), (.4, .2)], 14, [STEEL, STEEL, 'c5d2d6'], at(s * .95, -2.75, .35) @ M, False); b.lathe([(.39, .15), (.34, .26), (1e-4, .32)], 14, ['fff3b0', 'fffbe0'], at(s * .95, -2.75, .35) @ M, True, (False, False)); b.beam((s * .5, -2.98, .98), (s * 1.5, -2.98, 1.12 if s > 0 else 1.0), .13, 'a06a22', None, .03)
    b.box((0, -2.85, -.75), (1.5, .24, .34), STEEL, None, .1); b.tube([(1.2, 1.6, 1.7), (1.35, 1.9, 3.1)], .045, 5, INK); b.add([(1.35, 1.9, 3.1), (1.35, 2.75, 2.95), (1.33, 1.87, 2.62)], [[0, 1, 2], [2, 1, 0]], RED)
    for i in range(70):
        t = r.uniform(0, tau); y = r.uniform(-2.5, 2.5); a = V((2.1 * cos(t), y, 2.1 * sin(t))); e = V((cos(t), r.uniform(-.9, .9), sin(t))).normalized(); w = e.cross(Y).normalized() * .05; q = r.uniform(.35, .75); b.add([a - w, a + w, a + e * q], [[0, 1, 2], [2, 1, 0]], ['f6dc86', 'd9ab44', 'e8c763'][i % 3], False)
    return m


def hay_bale():
    """Around a surfer who went through. Origin and long axis (Y) are those of the lawnmower's bale, because the clip Surfer_Baled fits that one. His head and feet stick out."""
    m = Model('Hay_Bale'); b = m.part('Bale'); M = rot('X', 90); r = Random(9); hay = lambda p: mix(STRAW, 'c08a30', .5 + .5 * sin(atan2(p.z, p.x) * 9 + p.y * 7))
    b.lathe([(.4, -.44), (.47, -.36), (.485, 0), (.47, .36), (.4, .44)], 14, hay, M, False)
    for y in (-.2, .2): b.lathe([(.487, -.025), (.505, 0), (.487, .025)], 14, 'b5472f', at(0, y, 0) @ M, False, (False, False))
    for i in range(22):
        t = r.uniform(0, tau); a = V((.46 * cos(t), r.uniform(-.38, .38), .46 * sin(t))); e = V((cos(t), r.uniform(-1, 1), sin(t))).normalized(); w = e.cross(Y).normalized() * .018; b.add([a - w, a + w, a + e * r.uniform(.12, .22)], [[0, 1, 2], [2, 1, 0]], ['f6dc86', 'd9ab44'][i % 2], False)
    return m
