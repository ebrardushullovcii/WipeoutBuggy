"""Everything around him: the suitcases he throws, socks, the empty shells and the old lady who comes to fetch him."""
from base import *


def paint(P):
    P['teal2'] = Paint('EB teal case', '12a7a5', .4, wear=.5, wear_col='8fe6df', grain=.5, ao=.8).finish(); P['yellow'] = Paint('EB yellow', 'ffbf2b', .5, wear=.3, grain=.4).finish()


def eyes(m, P, c, r, gap, look=0):
    for s in (-1, 1): e = V(c) + X * s * gap; m.ball(e, (r, r * .5, r), P['white'], 10, 6); m.ball(e + V((look, -r * .42, 0)), (r * .45, r * .2, r * .5), P['dark'], 8, 5); m.box(e + V((0, -r * .35, r * .75)), (r * 1.15, r * .4, r * .3), P['yellow'], r * .1, rot(0, -s * 20, 0))


def flying(P, name, c, bone):
    """1.6 m, half open, with an attitude: this is what he throws at your towers."""
    c = V(c); m = Mesh(); q = P['teal2']; m.box(c + V((0, 0, -.28)), (.8, .4, .42), q, .1); L = about(c + V((0, .4, .14)), rot(-26)); R = L.to_3x3(); m.box(L @ (c + V((0, 0, .32))), (.8, .4, .2), q, .1, R)
    m.box(c + V((0, 0, .13)), (.72, .32, .03), P['pink'], .02); m.box(L @ (c + V((0, 0, .12))), (.72, .32, .02), P['pink'], .01, R)
    for s in (-1, 1):
        m.box(c + V((s * .48, 0, -.28)), (.09, .43, .45), P['yellow'], .03); m.box(L @ (c + V((s * .48, 0, .32))), (.09, .43, .23), P['yellow'], .03, R); m.box(c + V((s * .48, -.45, -.12)), (.13, .04, .1), P['gold'], .03)
        m.box(c + V((s * .3, -.12, -.76)), (.1, .2, .08), P['navy'], .03); m.box(c + V((s * .3, 0, -.7)), (.05, .05, .1), P['navy'], .02)
    for i in range(6): m.box(c + V((-.55 + .22 * i, -.4, .2)), (.07, .04, .07), P['ivory'], .02)
    m.tube([L @ (c + V((x, 0, z))) for x, z in ((-.25, .5), (-.2, .66), (.2, .66), (.25, .5))], .055, P['navy'], 6); eyes(m, P, c + V((0, -.4, -.22)), .15, .2); return done(m, name, bone, texel=1.3)


def sockball(P, name, c, r, bone, kind=0):
    a, b = (P['sock_red'], P['red']) if kind % 2 == 0 else (P['sock_navy'], P['navy']); c = V(c); m = Mesh(); m.ball(c, (r, r * .92, r * .86), a, 11, 7); m.tube([c + V((r * .5, -r * .3, r * .5)), c + V((r * .95, -r * .55, r * .62)), c + V((r * 1.2, -r * .7, r * .3))], [(r * .42, r * .26), (r * .4, r * .24), (r * .2, r * .14)], b, 8); m.lathe(c - X * r * .8, -X, [(0, r * .62), (r * .22, r * .56), (r * .26, r * .36), (r * .1, r * .3)], b, 10, cap=False); return done(m, name, bone)


def cargo(P):
    import moves
    O = [flying(P, 'EBX_Cargo', moves.CASE, 'tail')]; O += [sockball(P, 'EBX_Sock%d' % i, moves.H0(n), .5, n, i) for i, n in enumerate(moves.SOCKS)]; return O


# ------------------------------------------------------------------ pieces the game places by itself
def tower_case(P):
    """4.4 x 4.4 x 5 m. The game stretches it over the tower."""
    q = P['teal2']; O = [solid('Baggage_Case', [('+', rbox((0, 0, 2.38), (2.1, 2.1, 2.28), .42), 0), ('+', ell((0, 0, 2.38), (2.0, 2.16, 2.0)), .3), ('-', chain([(-2.3, -2.25, 3.3), (0, -2.3, 3.3), (2.3, -2.25, 3.3)], [.05, .05, .05]), .05)], 700, q, .09)]; m = Mesh()
    for s in (-1, 1):
        ring = [V((s * 1.15, y, z)) for y, z in ((-2.17, .2), (-2.2, 1.2), (-2.22, 3.6), (-2.08, 4.62), (-1.7, 4.76), (1.7, 4.76), (2.08, 4.62), (2.22, 3.6), (2.2, 1.2), (2.17, .2))]; m.tube(ring, [(.3, .06)] * len(ring), P['yellow'], 6, X); m.box((s * 1.15, -2.3, 1.7), (.42, .08, .36), P['gold'], .08)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.ball((x * 1.82, y * 1.82, .42), (.5, .5, .46), P['navy'], 9, 5); m.ball((x * 1.82, y * 1.82, 4.3), (.5, .5, .46), P['navy'], 9, 5)
    m.tube([V((x, 0, z)) for x, z in ((-.6, 4.6), (-.55, 4.9), (.55, 4.9), (.6, 4.6))], .1, P['navy'], 7)
    m.tube([(-1.9, -2.18, 3.3), (1.9, -2.18, 3.3)], .09, P['navy'], 6); eyes(m, P, (0, -2.16, 3.95), .42, .55); [m.box((-.7 + .28 * i, -2.24, 3.2), (.1, .06, .13), P['ivory'], .03) for i in range(6)]; O.append(done(m, 'case_bits', {})); return join('Baggage_Case', O)


def ramp(P, name, w, l, h, skin, strap, corner):
    """An empty case lying on its back, burst open: flat in front, h high behind, and you can drive up."""
    m = Mesh(); up = lambda x, y, t=0: V((x, y, .07 + (h - .07) * ((y + l / 2) / l) + t)); n = 7; xs = [-w / 2, -w * .3, w * .3, w / 2]; bul = lambda x: .1 * h / 2.5 * (1 - (2 * x / w) ** 2)
    ys = np.linspace(-l / 2, l / 2, n); top = [[up(x, y, bul(x)) for x in np.linspace(-w / 2, w / 2, 7)] for y in ys]; k = len(m.v); m.v += [p for r in top for p in r]
    for j in range(n - 1):
        for i in range(6): a = k + j * 7 + i; m.face((a, a + 1, a + 8, a + 7), skin)
    for s in (0, 6):      # sides, a little fallen in
        k = len(m.v); m.v += [top[j][s] for j in range(n)] + [V((top[j][s].x * (1.0 + .015 * (j % 2)), top[j][s].y, 0)) for j in range(n)]
        for j in range(n - 1): q = (k + j, k + j + 1, k + n + j + 1, k + n + j); m.face(q if s else q[::-1], skin)
    k = len(m.v); m.v += [p for p in top[-1]] + [V((p.x, p.y, 0)) for p in top[-1]]; [m.face((k + i + 1, k + i, k + 7 + i, k + 8 + i), P['pink']) for i in range(6)]
    for x in (-w / 2, w / 2): m.tube([up(x, y, .02) for y in ys], .1, strap[1], 6)
    m.tube([up(x, l / 2, .03 + bul(x)) for x in np.linspace(-w / 2, w / 2, 7)], .12, strap[1], 6)
    for s in (-1, 1): m.tube([up(s * w * .36, y, .02 + bul(s * w * .36)) for y in ys], [(w * .045, .05)] * n, strap[0], 6, X); m.box(up(s * w * .36, -l * .16, .1), (w * .065, .3, .06), P['gold'], .05, rot(degrees_(h / l), 0, 0))
    for sx in (-1, 1):
        for y in (-l / 2 + .55, l / 2 - .3): p = up(sx * (w / 2 - .3), y, -.05); m.ball(p, (.6 * w / 9, .7 * w / 9, .24), corner, 9, 5)
    on = lambda x, y, t=.03: up(x * w, y * l, t + bul(x * w)); tape = lambda pts, wd: m.tube([on(*p) for p in pts], [(wd * w, .035)] * len(pts), P['tape'], 4, V((1, .35, 0)))
    for s in (-1, 1): [tape([(s * .15 + k * d * .095, .18 + d * .07) for d in (-1, -.5, 0, .5, 1)], .024) for k in (-1, 1)]      # crosses for eyes: this one has had enough
    m.tube([on(x, -.12 + .03 * sin(x * 42) - .5 * x * x, .06) for x in np.linspace(-.24, .24, 21)], .1 * w / 9, strap[1], 5); [m.box(on(x, -.12 + .03 * sin(x * 42) - .5 * x * x, .13), (.012 * w, .05 * w / 2, .03), P['gold'], .01, rot(degrees_(h / l), 0, 12 * i)) for i, x in enumerate(np.linspace(-.19, .19, 6))]
    r = random.Random(w)
    for i, mt in enumerate(('sock_red', 'teal', 'hearts', 'sock_navy')): x = (-.36 + .24 * i) * w; m.ball((x, l / 2 + .05, h * r.uniform(.3, .7)), (w * .075, .4, h * .17), P[mt], 8, 5)
    m.tube([V((x, l / 2 + y, z)) for x, y, z in ((-w * .16, 0, h * .55), (-w * .17, .75, h * .42), (0, 1.0, h * .2), (w * .17, .75, h * .42), (w * .16, 0, h * .55))], .15, strap[1], 7); return done(m, name, {})
degrees_ = lambda t: math.degrees(math.atan(t))


# ------------------------------------------------------------------ the old lady. 1.75 m with her hat
def bone_list():
    b = {}; add = lambda n, p, q, par: b.__setitem__(n, (V(p), V(q), par)); add('g_root', (0, 0, 0), (0, 0, .3), None); add('g_hips', (0, .02, .62), (0, .02, .85), 'g_root'); add('g_chest', (0, .02, .85), (0, -.02, 1.2), 'g_hips'); add('g_head', (0, -.04, 1.22), (0, -.04, 1.6), 'g_chest')
    for t, s in (('_L', 1), ('_R', -1)): add('g_arm1' + t, (s * .2, 0, 1.13), (s * .31, -.03, .9), 'g_chest'); add('g_arm2' + t, (s * .31, -.03, .9), (s * .33, -.12, .69), 'g_arm1' + t); add('g_leg1' + t, (s * .09, .02, .56), (s * .1, 0, .32), 'g_hips'); add('g_leg2' + t, (s * .1, 0, .32), (s * .1, .02, .07), 'g_leg1' + t)
    add('g_leash', (0, -.3, .9), (0, -.3, .6), 'g_root'); return b


def granny_paint(P):
    for n, c, r in (('g_coat', '8f7ad6', .75), ('g_skin', 'e9b48c', .55), ('g_hair', 'eef0f4', .7), ('g_dress', '2fa39a', .8), ('g_shoe', '7a3420', .5), ('g_lip', 'c9584f', .5), ('g_blush', 'ea8f78', .6)): P[n] = Paint('EB ' + n, c, r, wear=0, grain=.4, ao=.7).finish()
    P['g_flower'] = Paint('EB g_flower', 'ffffff', .8, wear=0, grain=.2, image='floral', image_scale=.5).finish()


def granny(P):
    O = []; a = O.append; B = bone_list(); sk, co, ha = P['g_skin'], P['g_coat'], P['g_hair']
    a(soft('coat', [('+', cone((0, .02, .5), (0, .02, .95), .27, .2), 0), ('+', ell((0, .03, 1.02), (.23, .19, .2)), .12), ('+', ell((0, -.05, .8), (.24, .2, .2)), .1), ('-', rbox((0, 0, .25), (1, 1, .14), .02), .02)], 900, co, .025)); c = coords(O[-1]); t = st(c[:, 2], .72, .95); put(O[-1], {'g_hips': 1 - t, 'g_chest': t}); m = Mesh(); m.lathe((0, .02, .385), Z, [(-.04, .235), (0, .27), (.03, .27), (.04, .2)], P['g_flower'], 18); a(done(m, 'skirt', 'g_hips'))
    m = Mesh(); m.tube(curve([(.15, -.1, 1.19), (0, -.2, 1.13), (-.15, -.1, 1.19), (-.13, .1, 1.21), (.13, .1, 1.21)], 3, True), .055, P['g_flower'], 8, closed=True); [m.ball((0, (-.215, -.24, -.262)[i], .98 - .13 * i), (.024, .016, .024), P['gold'], 8, 5) for i in range(3)]; o = done(m, 'scarf', {}); t = st(coords(o)[:, 2], .72, .95); put(o, {'g_hips': 1 - t, 'g_chest': t}); a(o)      # the buttons bend with the coat
    h = V((0, -.05, 1.4)); a(soft('head', [('+', ell(h, (.185, .175, .18)), 0), ('+', ell(h + V((0, -.05, -.075)), (.14, .13, .1)), .06), ('+', ell(h + V((.1, -.11, -.045)), (.062, .05, .05)), .04), ('+', ell(h + V((-.1, -.11, -.045)), (.062, .05, .05)), .04), ('+', ell(h + V((0, -.205, -.015)), (.04, .05, .038)), .025), *[('+', ell(h + V((s * .185, .01, -.01)), (.028, .04, .055)), .02) for s in (-1, 1)], ('-', chain([h + V((x, -.19, -.092 + 1.6 * x * x)) for x in (-.07, -.035, 0, .035, .07)], [.007, .012, .014, .012, .007]), .01)], 1100, sk, .013, 'g_head')); m = Mesh()
    for i in range(15): t = pi * (.02 + i / 14 * .96); m.ball(h + V((cos(t) * .19, .04 + .13 * sin(t), .02 + .03 * sin(i * 2.1))), .068, ha, 8, 5)
    for i in range(9): t = pi + pi * (i + .5) / 9; m.ball(h + V((cos(t) * .165, -.02 + .125 * sin(t), .135)), .05, ha, 8, 5)
    m.ball(h + V((0, .19, .1)), .1, ha, 10, 6); a(done(m, 'hair', 'g_head')); m = Mesh(); q = h + V((0, 0, .175)); R = rot(-6, 8, 0); m.lathe(q, R @ Z, [(-.01, .19), (.01, .235), (.025, .235), (.03, .15), (.1, .135), (.125, .1), (.13, 0)], P['g_coat'], 16, cap=False); m.lathe(q, R @ Z, [(.03, .155), (.06, .152)], P['yellow'], 16); [m.ball(q + V((.12 + .035 * cos(k), -.09 + .0 * k, .06 + .035 * sin(k))), .024, P['red'], 7, 4) for k in np.arange(5) * tau / 5]; m.ball(q + V((.12, -.115, .06)), .018, P['yellow'], 7, 4); a(done(m, 'hat', 'g_head'))
    m = Mesh()
    for s in (-1, 1):
        e = h + V((s * .072, -.15, .035)); m.ball(e, (.05, .035, .052), P['white'], 12, 7); m.ball(e + V((-s * .006, -.03, 0)), (.022, .012, .026), P['dark'], 9, 5); m.ball(e + V((-s * .012, -.042, .01)), .006, P['white'], 6, 4); m.tube([e + V((cos(k) * .064, -.045, sin(k) * .064)) for k in np.arange(16) * tau / 16], .009, P['gold'], 6, closed=True); m.tube([e + V((s * .06, -.045, .01)), h + V((s * .175, .0, .04))], .007, P['gold'], 5); m.tube([e + V((-.045, -.03, .085)), e + V((0, -.04, .1)), e + V((.045, -.03, .085))], .012, ha, 6)
    m.tube([h + V((-.012, -.2, .035)), h + V((.012, -.2, .035))], .008, P['gold'], 5); con = caster([o for o in O if o.name == 'head']); on = lambda x, z: con(h + V((x, -1, z)), V((0, -1, 0)), .004)
    m.tube([on(x, -.098 + 5.5 * x * x) for x in np.linspace(-.062, .062, 9)], [.004, .009, .012, .013, .013, .013, .012, .009, .004], P['g_lip'], 6)      # she smiles, she has him back
    for s in (-1, 1): m.ball(on(s * .118, -.062), (.03, .012, .024), P['g_blush'], 8, 5)
    a(done(m, 'face', 'g_head'))
    for t, s in (('_L', 1), ('_R', -1)):
        S, E, W_ = [B[n][0] for n in ('g_arm1' + t, 'g_arm2' + t)] + [B['g_arm2' + t][1]]; m = Mesh(); m.tube(curve([S - X * s * .05, S, S.lerp(E, .5), E, E.lerp(W_, .55), E.lerp(W_, .85)], 3), [.065, .078, .078, .075, .072, .068, .065, .063, .062, .062, .063, .064, .066, .068, .07, .072][:16], co, 9); o = done(m, 'sleeve' + t, {}); c = coords(o); k = st(-c[:, 2], -.96, -.84); put(o, {'g_arm1' + t: 1 - k, 'g_arm2' + t: k}); a(o); m = Mesh(); m.lathe(E.lerp(W_, .8), W_ - E, [(0, .08), (.05, .08)], P['cream'], 9); m.ball(W_, (.045, .052, .058), sk, 9, 6); m.ball(W_ + V((-s * .04, -.02, .01)), (.018, .02, .034), sk, 7, 4); a(done(m, 'hand' + t, 'g_arm2' + t)); L, K, A = B['g_leg1' + t][0], B['g_leg2' + t][0], B['g_leg2' + t][1]
        m = Mesh(); m.tube([L, L.lerp(K, .5), K, K.lerp(A, .5), A], [.07, .065, .06, .055, .048], P['cream'], 9); o = done(m, 'leg' + t, {}); c = coords(o); k = st(-c[:, 2], -.38, -.26); put(o, {'g_leg1' + t: 1 - k, 'g_leg2' + t: k}); a(o); m = Mesh(); m.ball(A + V((0, -.035, -.025)), (.058, .11, .048), P['g_shoe'], 10, 6); m.box(A + V((0, .045, -.05)), (.04, .035, .02), P['g_shoe'], .01); a(done(m, 'shoe' + t, 'g_leg2' + t))
    w = B['g_arm2_R'][1]; m = Mesh(); m.box(w + V((-.02, 0, -.21)), (.05, .14, .1), P['red'], .03); m.tube([w + V((-.02, y, z)) for y, z in ((-.08, -.12), (-.05, -.01), (.05, -.01), (.08, -.12))], .012, P['g_shoe'], 6); m.ball(w + V((-.02, 0, -.11)), .02, P['gold'], 7, 4); a(done(m, 'bag', 'g_arm2_R')); o = join('Granny', O); o['damage_steps'] = '3'; return o


def leash(P):
    """From her left hand to his handle. Bones pull both ends."""
    m = Mesh(); q = [V((0, -.3 - .05 * i, .9)) for i in range(13)]; m.tube(q, .035, P['red'], 6); m.ball(q[-1], .075, P['gold'], 8, 5); return m.build('Granny_Leash')
