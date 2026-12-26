"""The critics: three art judges from far away who come to look at crop circles. They sit at the front edge of their saucer, so you can see them from the ground once it leans towards you."""
from rig import *

CARDS = (-24, 0, 24)                                                              # where the three score cards stand on the rim, in degrees
HUES = ('8fd86a', '6fcfa0', 'd7e05a'); COATS = (VIOLET, '2f3a6a', 'b0344a')


def judge(m, i, x, y, z, k):
    """0: the enthusiast with beret and moustache. 1: bored, with a very long neck and a coffee. 2: small, strict, with pointed glasses."""
    M = at(x, y, z) @ rot('Z', (-14, 0, 14)[i]) @ Matrix.Scale(k, 4); W = lambda *p: tuple(M @ V(p)); hue, coat = HUES[i], COATS[i]; neck = (.25, 1.0, .1)[i]; n = 'ABC'[i]
    b = m.part('Judge_' + n, W(0, 0, 0), 'Saucer'); b.lathe([(1.02, -.1), (1.0, .5), (.78, 1.35), (.4, 1.75)], 14, coat, M); b.tube([(0, 0, 1.6), (0, -.05, 1.9 + neck)], [.24, .2], 10, hue, M)
    for s in (-1, 1): b.add([(s * .06, -.80, 1.45), (s * .55, -.62, 1.52), (s * .12, -1.03, .55)], [[0, 1, 2], [2, 1, 0]], CREAM, False, M, .02)
    if i == 0: [b.add([(0, -.98, 1.42), (s * .42, -1.02, 1.66), (s * .42, -1.02, 1.2)], [[0, 1, 2], [2, 1, 0]], RED, False, M) for s in (-1, 1)]
    if i == 2: b.lathe([(.2, 0), (.2, .06)], 10, GOLD, M @ at(.5, -.82, .95) @ rot('X', 90), False)
    h = m.part('Head_' + n, W(0, -.05, 1.85 + neck), 'Judge_' + n); H = M @ at(0, -.12, 2.55 + neck); w = (1.12, .92, 1.02)[i]
    h.lathe([(.05, -.86), (.5, -.72), (.8, -.3), (w, .2), (w * .96, .62), (w * .62, .98), (.05, 1.12)], 18, lambda p: mix(hue, 'ffffff', .12 + .1 * p.z), H, True)
    for s in (-1, 1):
        e = H @ at(s * .48, -.68, .16) @ rot('Y', s * 14); h.ball((0, 0, 0), .4, INK, 12, 9, 1.22, e @ Matrix.Diagonal((1, .72, 1, 1))); h.ball((-.12, -.27, .2), .1, 'ffffff', 7, 5, 1., e); h.ball((.12, -.28, -.14), .05, 'ffffff', 6, 4, 1., e)
        t = m.part(f'Feeler_{n}_' + 'LR'[s > 0], tuple(H @ V((s * .4, 0, 1.0))), 'Head_' + n); t.tube([(s * .4, 0, .92), (s * .62, -.05, 1.5), (s * .8, -.2, 1.75)], .055, 6, hue, H); t.ball((s * .8, -.22, 1.8), .17, GOLD, 9, 6, 1., H)
    if i == 0:
        h.lathe([(.98, 0), (1.12, .14), (.9, .36), (.05, .46)], 14, RED, H @ at(.16, .05, .78) @ rot('Y', 10), True); h.ball((.2, .05, 1.28), .1, RED, 6, 4, 1., H)
        for s in (-1, 1): h.tube([(s * .04, -.99, -.3), (s * .34, -.99, -.38), (s * .62, -.82, -.24), (s * .66, -.78, -.08)], [.1, .1, .06, .03], 7, INK, H)
    if i == 1:                                                                    # heavy lids
        for s in (-1, 1): h.add([(s * .48 + .5 * sin(p) * cos(q), -.68 - .37 * sin(p) * sin(q) - .02, .16 + .54 * cos(p)) for p in (.01, .55, 1.1, 1.5) for q in np.linspace(-.3, pi + .3, 9)], [[a * 9 + j, a * 9 + j + 1, a * 9 + j + 10, a * 9 + j + 9] for a in range(3) for j in range(8)], '4faa82', True, H, .02, (s * .48, -.5, .1))
        h.tube([(-.2, -.86, -.42), (.22, -.86, -.45)], .05, 6, '2f5a48', H)
    if i == 2:
        for s in (-1, 1): F = [(s * (.48 + .56 * cos(t)) , -1.0 + .22 * abs(cos(t)) * (s * cos(t) * s > 0), .16 + .42 * sin(t) + (.26 if .3 < t < 1.2 else 0)) for t in np.linspace(0, tau, 15)]; h.tube(F, .07, 6, RED, H, True, False)
        h.beam((-.1, -1.0, .2), (.1, -1.0, .2), .1, RED, H, .02); h.tube([(-.24, -.84, -.5), (0, -.88, -.38), (.24, -.84, -.5)], .055, 6, '6a6a20', H); h.lathe([(.42, 0), (.5, .3), (.3, .62), (.04, .7)], 10, '5b4a8a', H @ at(0, .1, .98), True)
    # the card arm goes up, the other leans on the rim
    a = m.part('Card_arm_' + n, W(.74, -.1, 1.2), 'Judge_' + n); a.tube([(.7, -.05, 1.25), (1.12, -.3, 1.05), (1.2, -.7, 1.3)], [.19, .15, .13], 8, [coat, coat], M); a.ball((1.2, -.76, 1.36), .2, hue, 8, 6, 1., M); a.tube([(1.2, -.8, 1.1), (1.2, -.8, 2.0)], .06, 6, WOOD, M)
    a = m.part('Arm_' + n, W(-.74, -.1, 1.2), 'Judge_' + n); a.tube([(-.7, -.05, 1.25), (-1.08, -.45, .85), (-.72, -.95, .72)], [.19, .15, .13], 8, coat, M); a.ball((-.66, -1.0, .72), .2, hue, 8, 6, 1., M)
    if i == 1: a.lathe([(.18, 0), (.24, .5), (.26, .52)], 10, [CREAM, CREAM], M @ at(-.62, -1.08, .72), False); a.lathe([(.2, .47), (.001, .47)], 10, '5a3420', M @ at(-.62, -1.08, .72), False, (False, False)); a.tube([(-.86, -1.08, .85), (-1.02, -1.08, 1.0), (-.87, -1.08, 1.14)], .045, 5, CREAM, M)


def critics():
    m = Model('Critics'); b = m.part('Saucer'); n = 32; R = 9.
    b.lathe([(2.6, -2.0), (5.4, -1.65), (8.3, -.5), (R + .35, .05), (R + .35, .4), (R - .5, .75), (6.2, 1.3), (4.6, 1.55)], n, ['7a86b8', '98a6cc', '5d5f98', GOLD, GOLD, 'b7c4de', '98a6cc'], None, True, (False, True))
    b.lathe([(2.6, -2.0), (2.45, -1.75), (.01, -1.7)], n, 'b8ffd0', None, False, (False, False)); b.lathe([(2.9, -2.02), (2.75, -2.2), (2.55, -2.0)], n, GOLD, None, True, (False, False))
    for i in range(16): t = (i + .5) * tau / 16; b.ball((8.15 * cos(t), 8.15 * sin(t), -.62), .42, ['ffe07a', 'ff8ac2', '8affc9'][i % 3], 9, 6, .7)
    # the judges' desk along the front edge, with a cloth and a plate that says what they are
    arc = lambda r, z, k=13: [(r * sin(t), -r * cos(t), z) for t in np.linspace(-.82, .82, k)]
    for (r0, z0), (r1, z1), c in (((8.1, .7), (8.1, 2.15), VIOLET), ((8.1, 2.15), (6.9, 2.15), CREAM), ((6.9, 2.15), (6.9, .9), '4d3578')): A, B_ = arc(r0, z0), arc(r1, z1); b.add(A + B_, [[j, j + 1, 13 + j + 1, 13 + j] for j in range(12)], c, False, None, .02, (0, -7.5, 1.3))
    for j in range(12): t = -.82 + 1.64 * (j + .5) / 12; b.ball((8.14 * sin(t), -8.14 * cos(t), 1.95), .24, GOLD if j % 2 else CREAM, 7, 5, .8)
    b.box((0, -8.35, 1.4), (4.6, .2, .82), CREAM, None, .06); b.write('ART CRITICS', .6, RED, at(0, -8.47, 1.4), .05, wide=4.1)
    b.lathe([(3.4, 1.5), (3.2, 2.6), (2.2, 3.6), (.05, 4.0)], 20, ['5d5f98', '7a86b8', '98a6cc'], at(0, 2.6), True, (False, True)); b.tube([(0, 2.6, 3.9), (0, 2.6, 5.6)], .1, 6, STEEL); b.ball((0, 2.6, 5.8), .34, 'ff8ac2', 9, 6)
    for i, n_ in enumerate('ABC'): t = radians(CARDS[i]); m.part('card_' + n_, (8.5 * sin(t), -8.5 * cos(t), 2.15), 'Saucer')      # nothing but a place: the middle of the card, on the front of the desk, so no face is covered
    for i, x in enumerate((-3.6, 0, 3.6)): judge(m, i, x, (-5.0, -5.6, -5.0)[i], 1.2, (1.25, 1.2, 1.05)[i])

    def look(p, t):
        w = tau * t; k = p[-1] if p[-1] in 'ABC' else p.split('_')[1] if p.startswith('Feeler') else ''; i = 'ABC'.find(k)
        if p.startswith('Judge'): return turn((7, 2, 9)[i] + 3 * sin(w * (1, 1, 2)[i] + i), 2.5 * sin(w + i * 2), 0)
        if p.startswith('Head'): return turn(12 + 6 * sin(w * 2 + i), (10 * sin(w), -14 + 3 * sin(w), 6 * sin(w * 3))[i], (22 * sin(w + 1), 8 * sin(w), 26 * sin(w * 2 + 2))[i])
        if p.startswith('Feeler'): return turn(9 * sin(w * 4 + i), 12 * sin(w * 3 + i * 2) * (1 if p[-1] == 'L' else -1), 0)
        if p.startswith('Card_arm'): return turn(38, 0, 0)
        if p.startswith('card_'): return shift(0, 0, -2.6) @ turn(0, 0, CARDS[i])
        if p.startswith('Arm'): return turn(3 * sin(w * 2 + i), 0, 5 * sin(w + i))
    def score(p, t):
        s = t * 2.6; k = p[-1]; i = 'ABC'.find(k); q = look(p, 0) or Matrix()
        if p.startswith('Card_arm'):
            e = (s - (.15, .95, 1.6)[i]) / .28; up = 0 if e < 0 else ease(e) + .16 * sin(min(1, max(0, e - .8) / 1.2) * pi); return turn(38 * (1 - up) - 62 * up, 0, 0) @ shift(0, 0, .35 * up)
        if p.startswith('card_'): e = max(0, (s - (.15, .95, 1.6)[i]) / .28); return shift(0, 0, -2.6 * (1 - ease(e)) + .35 * sin(min(1, max(0, e - .6) / 1.2) * pi)) @ turn(0, 0, CARDS[i])      # up out of the saucer, with a little hop
        if p.startswith('Judge'): e = ease((s - (.1, .9, 1.55)[i]) / .3); return q.lerp(turn(-4, 0, 0), e)
        if p.startswith('Head'): e = ease((s - (.1, .9, 1.55)[i]) / .3); return q.lerp(turn((-6, 6, 2)[i], (8, -10, 0)[i], 0), e)
        return q
    def hold(p, t):
        w = tau * t; i = 'ABC'.find(p[-1]); q = score(p, 1.)
        if p.startswith('Card_arm'): return q @ turn(3 * sin(w * 2 + i), 4 * sin(w + i * 2), 0)
        if p.startswith('Head'): return q @ turn(5 * sin(w * 2 + i) * (i == 0), 3 * sin(w), (3, 2, 12)[i] * sin(w * (1, 1, 2)[i]))
        if p.startswith('Feeler'): return look(p, t)
        return q
    m.clip('Critics_Look', 4., look); m.clip('Critics_Score', 2.6, score); m.clip('Critics_Hold', 2., hold); return m


def card(n):
    """One score card, front and back the same. Its middle is the origin."""
    m = Model(f'Critics_Card_{n}'); b = m.part('Card'); b.box((0, 0, 0), (1.9, .14, 2.0), CREAM, None, .1); b.box((0, 0, 0), (1.66, .16, 1.76), 'ffffff', None, .06)
    for t in (0, 180): b.write(str(n), 1.65 if n < 10 else 1.3, {1: RED, 2: RED, 3: RED, 4: ORANGE, 5: ORANGE, 6: 'd9a21f', 7: 'd9a21f', 8: '3f9a4c', 9: '3f9a4c', 10: VIOLET}[n], rot('Z', t) @ at(0, -.1, -.02), .05, wide=1.5)
    return m


def board():
    """The farm's board: the best circle of the round. The card on it is one of the critics' own, hung by the game at (1.55, -.14, 3)."""
    m = Model('Farm_Board'); b = m.part('Board')
    for x in (-2.3, 2.3): b.box((x, .12, 1.9), (.28, .28, 3.9), WOOD, rot('Y', x * .7), .04)
    b.box((0, 0, 2.95), (5.7, .2, 2.5), CREAM, rot('Y', 1.2), .08); b.box((0, .02, 2.95), (5.95, .16, 2.75), RED, rot('Y', 1.2), .08)
    for t, z, c, s in (('BEST CIRCLE', 3.62, RED, .62), ('OF THE EVENING', 3.08, INK, .46), ('THE JUDGES ARE FINAL', 2.52, VIOLET, .32), ('SO IS THE CORN', 2.14, VIOLET, .32)): b.write(t, s, c, at(-.98, -.12, z), 0, wide=3.4)
    b.box((1.55, -.08, 3.0), (1.7, .06, 1.78), 'c9b48a', None, .05)                 # where the card hangs
    b.write('?', 1.0, 'a08a60', at(1.55, -.115, 3.0), 0); b.ball((1.55, -.16, 3.86), .09, GOLD, 7, 5)
    b.ball((-2.32, .1, 4.12), .3, 'fff6e6', 10, 7, .9); b.ball((-2.32, -.16, 4.2), .1, INK, 6, 4)   # an eye that watches the road
    for k in range(5): b.tube([(2.1 + .1 * k, -.1, 0), (2.0 + .16 * k, -.2, .5 + .1 * (k % 3))], [.05, .01], 5, 'c9a23a')
    return m
