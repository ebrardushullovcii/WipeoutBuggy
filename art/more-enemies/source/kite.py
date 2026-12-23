"""Kite surfer: hoisted into the sky by his own underpants, hooked to a giant manta ray kite."""
from kit import *
from kids import *

K = V((0, -.35, 4.15)); TILT = rot(-16)      # kite centre and its nose-up tilt
PEAK = V((0, .42, 2.62))
BONES = {'root': ((0, 0, 0), (0, 0, .3), None), 'hips': ((0, .12, .98), (0, .06, 1.22), 'root'), 'chest': ((0, .06, 1.22), (0, .0, 1.56), 'hips'), 'head': ((0, -.02, 1.56), (0, -.06, 2.1), 'chest'), 'dizzy': ((0, -.27, 1.86), (0, -.37, 1.86), 'head'), 'wedgie': (tuple(PEAK), (0, .42, 2.9), 'hips'),
         'kite': (tuple(K), tuple(K + TILT @ V((0, -.8, 0))), 'root')}
for s, t in ((1, '.L'), (-1, '.R')):
    BONES.update({'arm_1' + t: ((s * .19, .01, 1.5), (s * .5, -.02, 1.52), 'chest'), 'arm_2' + t: ((s * .5, -.02, 1.52), (s * .72, -.12, 1.78), 'arm_1' + t), 'thigh' + t: ((s * .1, .08, .96), (s * .2, -.38, .84), 'hips'), 'shin' + t: ((s * .2, -.38, .84), (s * .26, -.36, .28), 'thigh' + t),
                  'fin_1' + t: (tuple(K + TILT @ V((s * .7, 0, .0))), tuple(K + TILT @ V((s * 1.7, .1, .2))), 'kite'), 'fin_2' + t: (tuple(K + TILT @ V((s * 1.75, .1, .16))), tuple(K + TILT @ V((s * 2.8, .5, .1))), 'fin_1' + t)})
BONES.update({'board': ((0, -.3, .18), (0, -.8, .18), 'root'), 'tail_1': (tuple(K + TILT @ V((0, 1.05, 0))), tuple(K + TILT @ V((0, 2.0, 0))), 'kite'), 'tail_2': (tuple(K + TILT @ V((0, 2.1, .02))), tuple(K + TILT @ V((0, 3.2, 0))), 'tail_1')})


def chord(x):
    """Manta outline: nose edge and back edge (y) for a half span from 0 to 1."""
    xs = [0, .1, .2, .35, .5, .65, .8, .92, 1]; return float(np.interp(x, xs, [-1.02, -1.0, -.93, -.72, -.45, -.13, .22, .5, .74])), float(np.interp(x, xs, [1.12, .98, .8, .56, .44, .45, .56, .69, .78]))


def kite():
    m = Mesh(); P = skins('k', 'face-strain', 'eye-worried'); top = Paint('manta top', 'f0148c', .42, art='manta-top', wear=.15); rim = Paint('manta rim', YELLOW, .35, wear=.2); cord = Paint('cord', INK, .6, wear=0); white = Paint('underpants', 'fff4e4', .75, art='undies', wear=0)
    short = Paint('shorts', 'b8e000', .7, art='shorts-kite', wear=0); band = Paint('band', 'f0148c', .6, wear=0); deck = Paint('deck', '35207a', .3, art='board-kite', wear=.4); P.update(sole=Paint('sole', INK, .6, wear=0), strap=Paint('strap', YELLOW, .5, wear=0), tie=band)
    gog = Paint('goggle frame', 'b8e000', .35, wear=0); lens = Paint('goggle glass', '2a1a6a', .08, art='lens', wear=0, ao=.2)
    pinkt = Paint('manta tail', 'f0148c', .42, wear=.15)
    # manta
    m.part = 'manta'; H = 2.75; xs = [-1, -.96, -.88, -.76, -.62, -.48, -.35, -.23, -.12, 0, .12, .23, .35, .48, .62, .76, .88, .96, 1]; rows = []; ws = []
    def lift(x): return .34 * sin(min(1, abs(x) * 1.25) * pi * .62) - .28 * max(0, abs(x) - .55) ** 1.4 * 2
    for x in xs:
        a, b = chord(abs(x)); th = .05 + .2 * max(0, 1 - abs(x) / .36) ** 1.3 + .05 * (1 - abs(x)); rows.append((K + TILT @ V((x * H, (a + b) / 2, lift(x))), TILT @ Y * (b - a) / 2, TILT @ Z * th * (1 if abs(x) < 1 else .5)))
    def fw(x): s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s
    Ti = TILT.transposed()
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (1.2 - q.y) / 2.4)
    m.tx = .8; m.loft(rows, top, 16, w=[fw(x) for x in xs], art=art, cap=3); m.tx = 1
    q = [(x, chord(abs(x))[0]) for x in xs]; m.tube([K + TILT @ V((x * H, y - .02, lift(x))) for x, y in q], [.03] + [.075] * 17 + [.03], rim, 7, w=[fw(x) for x in xs])
    for s in (1, -1): m.bone = 'kite'; m.tube([K + TILT @ V(p) for p in ((s * .36, -.86, -.02), (s * .42, -1.16, -.08), (s * .3, -1.4, -.16), (s * .16, -1.44, -.2))], [.1, .12, .1, .03], rim, 8, sub=1); m.ball(K + TILT @ V((s * .5, -.78, -.0)), (.15, .15, .15), Paint('manta eye', 'fff8e9', .2, art='eye', wear=0, grain=.1, ao=.3), 10, 7, R=TILT @ Matrix.Rotation(.45 * s, 3, 'Z'), art=planar(K + TILT @ V((s * .5, -.78, 0)), TILT @ Matrix.Rotation(.45 * s, 3, 'Z'), .15, .15))
    tl = [K + TILT @ V((0, y, z)) for y, z in ((.95, 0), (1.5, .02), (2.1, .0), (2.8, -.04), (3.5, .02), (4.0, .1))]; m.tube(tl, [.13, .1, .08, .065, .05, .04], [pinkt, rim, pinkt, rim, pinkt], 8, w=['kite', 'tail_1', mixw('tail_1', 'tail_2', .5), 'tail_2', 'tail_2', 'tail_2']); m.bone = 'tail_2'
    for d in ((.75, .7, .1), (-.75, .7, .1)): m.tube([tl[-1] - Y * .1, tl[-1] + V(d) * .3, tl[-1] + V(d) * .55 + Y * .15], [(.05, .03), (.16, .03), (.01, .01)], rim, 7, axis=Z.cross(V(d)))
    # cords from the kite to the underpants
    m.part = 'cords'
    for x, y in ((-1.35, -.35), (-.45, .35), (.45, .35), (1.35, -.35)): e = K + TILT @ V((x, y, lift(x / H) - .1)); m.tube([PEAK + V((x * .06, 0, .02)), e], .016, cord, 4, w=['wedgie', fw(x / H)], cap=0)
    # body: hangs by the seat, folded, legs forward on the board
    m.part = 'body'; m.bone = 'hips'
    m.body([(.8, .11, .11, .1), (.88, .175, .15, .1), (1.0, .185, .15, .1), (1.1, .16, .13, .09)], short, 14, cap=1, vs=[0, .3, .7, 1]); m.body([(1.08, .165, .135, .09), (1.13, .165, .135, .088)], band, 14, cap=0)
    m.body([(1.07, .15, .12, .09), (1.22, .15, .115, .06), (1.36, .18, .125, .03), (1.48, .19, .12, .01), (1.55, .11, .09, 0), (1.62, .07, .07, -.02)], P['skin'], 14, cap=0, w=['hips', mixw('hips', 'chest', .5), 'chest', 'chest', 'chest', 'chest'])
    # the wedgie
    m.part = 'wedgie'; w0 = [((0, .11, 1.1), .172, .15), ((0, .16, 1.2), .2, .1), ((0, .25, 1.5), .24, .04), ((0, .34, 1.95), .18, .032), ((0, .4, 2.4), .1, .03), (tuple(PEAK), .055, .03)]
    m.loft([(c, X * a, Y * b) for c, a, b in w0], white, 12, cap=2, w=['hips', 'hips', mixw('hips', 'wedgie', .3), mixw('hips', 'wedgie', .62), 'wedgie', 'wedgie'], art=lambda p, u, f: (p[0] * 2 + .5, p[2] * .7)); m.bone = 'wedgie'; m.lathe(PEAK - Z * .03, Z, [(0, .05), (0, .075), (.07, .075), (.07, .05)], band, 10); m.tube([PEAK + V((.06 * cos(q), 0, .1 + .06 * sin(q))) for q in [tau * i / 8 for i in range(8)]], .02, rim, 5, closed=True, axis=Y)
    for s, t in ((1, '.L'), (-1, '.R')):
        a, b, c = V(BONES['thigh' + t][0]), V(BONES['shin' + t][0]), V(BONES['shin' + t][1]); u, v = 'thigh' + t, 'shin' + t
        m.part = 'legs'; m.tube([a - (b - a) * .1, a.lerp(b, .3), a.lerp(b, .78)], [.12, .14, .15], short, 10, w=['hips', u, u], cap=2, vs=[1, .5, 0]); m.tube([a.lerp(b, .6), b, b.lerp(c, .35), c], [.085, .092, .085, .066], P['skin'], 9, w=[u, mixw(u, v, .5), v, v], cap=0); m.bone = v; foot(m, P, c + V((0, -.02, -.115)), s, 1.4)
        a, b, c = V(BONES['arm_1' + t][0]), V(BONES['arm_2' + t][0]), V(BONES['arm_2' + t][1]); u, v = 'arm_1' + t, 'arm_2' + t; m.part = 'arms'; m.tube([a + V((-.06 * s, 0, .0)), a.lerp(b, .35), b, b.lerp(c, .5), c], [.085, .076, .068, .072, .054], P['skin'], 9, w=['chest', u, mixw(u, v, .5), v, v], sub=1); m.bone = v; d = (c - b).normalized(); m.lathe(b.lerp(c, .72), d, [(0, .072), (.07, .072)], band, 9)
        h = c + d * .06; m.ball(h, (.09, .066, .092), P['skin'], 9, 6)
        for i in range(4): f = V((s * (-.35 + .3 * i), -.12, 1)).normalized(); o = h + V((s * (-.055 + .037 * i), 0, .04)); L_ = .14 if i in (1, 2) else .12; m.tube([o, o + f * L_ * .75, o + f * L_], [.034, .032, .014], P['skin'], 6)
        m.tube([h + V((-.05 * s, 0, 0)), h + V((-.12 * s, -.035, .04)), h + V((-.15 * s, -.045, .06))], [.036, .033, .014], P['skin'], 6)
    # scared stiff
    m.part = 'head'; m.bone = 'head'; T = at((0, -.03, 1.58), rot(2)); a, h = .275, .55
    def blown(m_, P_, p, a_, h_):
        m_.ball(p(0, .1, .7), (a_ * 1.06, a_ * .97, h_ * .37), P_['root'], 16, 7, rot(-12))
        for i in range(-2, 3): x = i * .36; m_.tube([p(x, -.55 + .1 * abs(i), 1.0 - .03 * i * i), p(x * 1.05, -.05, 1.16 - .05 * i * i), p(x * 1.1, .6, 1.12 - .07 * i * i), p(x * 1.05, 1.15 + .1 * (i % 2), 1.18 - .1 * abs(i)), p(x, 1.62 - .1 * abs(i), 1.34 - .12 * abs(i))], [a_ * .16, a_ * .3, a_ * .32, a_ * .22, a_ * .01], P_['hair'], 8, sub=1)
        for s in (1, -1): m_.tube([p(s * .95, -.2, .8), p(s * 1.06, .3, .66), p(s * .98, .9, .62), p(s * .9, 1.3, .7)], [a_ * .16, a_ * .24, a_ * .17, a_ * .01], P_['hair'], 7, sub=1)
    head(m, P, a, h, M=T, hair=blown, n=20, dizzy='dizzy', brow=((.12, .84), (.4, .83), (.74, .7)), eye_z=.52, eye_r=.35, eyes=(1.08, .95)); m.M = T
    m.tube([(s_ * a * 1.09 * sin(q), -a * .99 * cos(q) + .005, h * .92 - .02 * cos(q)) for s_, q in [(1, tau * i / 14) for i in range(14)]], (.012, .028), band, 5, closed=True, axis=Y)
    for s in (1, -1): R = rot(-22, 0, 17 * s); c = V((s * .118, -.285, h * .96)); m.tube([c + R @ V((.092 * cos(q), 0, .07 * sin(q))) for q in [tau * i / 10 for i in range(10)]], .022, gog, 6, closed=True); m.plate([(.09 * cos(q), .068 * sin(q)) for q in [tau * i / 10 for i in range(10)]], .02, lens, R, c, puff=.012)
    m.M = Matrix()
    # little board, still strapped on
    m.part = 'board'; m.bone = 'board'; prof = [(-.86, .02), (-.8, .11), (-.6, .19), (-.2, .23), (.25, .22), (.5, .17), (.62, .04)]
    m.loft([((0, y - .1, .13 + .16 * (max(0, -y - .2) / .66) ** 2), X * w, Z * (.03 if i not in (0, 6) else .014)) for i, (y, w) in enumerate(prof)], deck, 12, k=.8, art=lambda p, u, f: (.25 + .25 * p[0] / .24 + (.5 if .25 < f < .75 else 0), (.55 - p[1]) / 1.5))
    for x in (-.1, .1): m.plate([(-.07, 0), (.07, 0), (.1, -.1), (.04, -.1)], .02, rim, rot(0, 0, 90), (x, .38, .1))
    return m


# ---------------------------------------------------------------- clips
def hang(swing=(0, 0, 0), off=(0, 0, 0), chest=(0, 0, 0), head_=(0, 0, 0), arms=((0, 0, 0), (0, 0, 0)), fore=((0, 0, 0), (0, 0, 0)), legs=(0, 0), knees=(0, 0), splay=0, kite=(0, 0, 0), koff=(0, 0, 0), fins=(0, 0), tips=(0, 0), tail=((0, 0), (0, 0)), dizzy=0, slack=0, bscale=1):
    """He swings under PEAK, where the cords meet. off moves him and the peak together. slack 1 lets the underpants snap back."""
    p = Pose(BONES); H = V(BONES['hips'][0]); M = Matrix.Translation(PEAK + V(off)) @ rot(*swing).to_4x4() @ Matrix.Translation(-PEAK); p.L['hips'] = M; p.set('wedgie', off=(H + V((0, .12, .32)) - PEAK) * slack); p.set('chest', *chest); p.set('head', *head_); p.set('dizzy', off=(0, -.06 * dizzy, 0))
    for i, (s, t) in enumerate(((1, '.L'), (-1, '.R'))): p.set('arm_1' + t, *arms[i]); p.set('arm_2' + t, *fore[i]); p.set('thigh' + t, legs[i], 0, s * splay); p.set('shin' + t, knees[i]); p.set('fin_1' + t, 0, -s * fins[i], 0); p.set('fin_2' + t, 0, -s * tips[i], 0)
    p.set('kite', *kite, off=koff); p.set('tail_1', *tail[0][:1], 0, tail[0][1]); p.set('tail_2', *tail[1][:1], 0, tail[1][1])
    a, b = p.world('shin.L'), p.world('shin.R'); c = V(BONES['board'][0]); q = a.to_quaternion().slerp(b.to_quaternion(), .5); p.L['board'] = Matrix.Translation(((a @ c) + (b @ c)) / 2) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c); return p


def clips(arm):
    def fly(f):      # 36 frames
        t = tau * f / 36; a = tau * f / 12; w = 15 * sin(t); return hang((5 + 5 * sin(t - 1.2), 6 * sin(t - .4), 5 * sin(t)), (0, 0, .07 * sin(t - .9)), (6 + 3 * sin(t), 0, 6 * sin(t - .8)), (-8 + 4 * sin(t - 1.4), 8 * sin(t - 1), -8 * sin(t - .8)),
                    ((22 * sin(a), 24 * sin(a + 1), 12 * cos(a)), (22 * sin(a + 2.2), -24 * sin(a + 3.2), -12 * cos(a + 2.2))), ((26 * sin(a - .9), 20 * cos(a), 0), (26 * sin(a + 1.3), -20 * cos(a + 2.2), 0)), (8 * sin(t - .6), 8 * sin(t - 1.1)), (10 * sin(t - 1.2) - 4, 10 * sin(t - 1.7) - 4), 2,
                    (2.5 * sin(t + .5), 2 * sin(t), 0), (0, 0, .1 * sin(t)), (w, w), (17 * sin(t - .9), 17 * sin(t - .9)), ((9 * sin(t - 1), 10 * sin(t)), (13 * sin(t - 1.9), 16 * sin(t - .9))))
    clip(arm, 'Fly', 36, True, fly, floor=False)
    def attack(f):   # the kite dives, he swings through feet first and kicks on frame 17
        b = track(f, (0, 0), (9, 1, 'out'), (16, 0, 'in')); k = track(f, (9, 0), (16, 1, 'in'), (20, .92), (34, 0)); z = track(f, (0, 0), (9, .3, 'out'), (17, -.35, 'in'), (24, -.1), (36, 0)); y = track(f, (0, 0), (9, .35, 'out'), (17, -.75, 'in'), (24, -.45), (36, 0)); r = fly(f); base = fly(f)
        p = hang((5 + 32 * b - 52 * k, 0, 0), (0, y, z), (14 * b - 10 * k, 0, 0), (-16 * b + 26 * k, 0, 0), ((-40 * b + 30 * k, 26 * k - 20 * b, 0), (-40 * b + 30 * k, -26 * k + 20 * b, 0)), ((-30 * b, 0, 0),) * 2, (24 * b - 34 * k, 24 * b - 34 * k), (34 * b - 60 * k, 34 * b - 60 * k), 0, (-10 * b + 20 * k, 0, 0), (0, y * .8, z * .9), (24 * b - 16 * k,) * 2, (28 * b - 20 * k,) * 2, ((-12 * k, 0), (-16 * k, 0)))
        e = 1 - min(1, f / 5, (36 - f) / 6)          # blend out of and into the flying pose
        if e > 0:
            for n in BONES:
                A, B = p.L.get(n, Matrix()), base.L.get(n, Matrix()); h = V(BONES[n][0]); p.L[n] = Matrix.Translation((A @ h).lerp(B @ h, ease(e))) @ A.to_quaternion().slerp(B.to_quaternion(), ease(e)).to_matrix().to_4x4() @ Matrix.Translation(-h)
        return p
    clip(arm, 'Attack', 36, False, attack, {16: 'HIT'}, floor=False)
    def hit(f):
        k = math.exp(-f / 4.5) * (f > 0) * (1 - ease((f - 10) / 4)); w = k * sin(f * 1.1); return hang((5 + 26 * w, 30 * w, 46 * w), (0, .1 * k, .12 * w), (-16 * k, 0, 0), (-20 * k, 20 * w, 0), ((0, -50 * k, 0), (0, 50 * k, 0)), ((0, -30 * k, 0), (0, 30 * k, 0)), (-26 * w, 30 * w), (-20 * k, 26 * w), 12 * k, (-14 * k, 14 * w, 8 * w), (0, .12 * k, -.15 * k), (-34 * k, -22 * k), (-40 * k, -30 * k), ((20 * w, 20 * w), (26 * w, 30 * w)), 1 if 1 < f < 9 else 0)
    clip(arm, 'Hit', 14, False, hit, floor=False)
    def fall(f):     # 16 frames, the kite folds up like an umbrella and he windmills
        t = tau * f / 16; a = 2 * t; return hang((12 * sin(t), 12 * cos(t), 14 * sin(t)), (0, 0, 0), (-10 + 6 * sin(a), 0, 0), (-18 + 6 * sin(a), 10 * sin(t), 0), ((40 * sin(a), -34 + 18 * cos(a), 0), (40 * sin(a + pi), 34 - 18 * cos(a), 0)), ((30 * sin(a - .8), -30, 0), (30 * sin(a + 2.3), 30, 0)), (-20 + 34 * sin(a), -20 - 34 * sin(a)), (-10 + 26 * cos(a), -10 - 26 * cos(a)), 14, (-14 + 8 * sin(t), 12 * sin(t + 1), 0), (0, .3, -.35), (54 + 7 * sin(a), 54 + 7 * sin(a + 1)), (30 + 14 * sin(a - .9), 30 + 14 * sin(a + .4)), ((-58 + 10 * sin(t), 12 * sin(t)), (-14 + 10 * sin(t - 1), 16 * sin(t - 1))))
    clip(arm, 'Fall', 16, True, fall, floor=False)
    def crash(f):    # head first into the sand, legs kick, the kite sits down behind him, the underpants snap back
        r = track(f, (0, 100), (4, 178, 'in'), (6, 186), (9, 180), (60, 180)); hz = track(f, (0, 1.75), (4, .8, 'in'), (6, .77), (60, .77)); kick = (f > 6) * track(f, (6, 1), (24, 1), (30, .25), (33, .25), (36, 1.2), (62, .3)); s1 = sin(f * .95); jolt = bump(f, 31, 36)
        H = V(BONES['hips'][0]); kz = track(f, (0, -.7), (12, -1.1), (30, -3.72, 'in'), (33, -3.62), (36, -3.76)); ky = track(f, (0, .6), (30, 3.1)); kp = track(f, (0, -30), (16, 6), (28, 24), (32, 16)); fold = track(f, (0, 50), (14, 24, 'out'), (30, 4), (33, -9), (37, 0)); fl = 7 * sin(f * .5) * track(f, (30, 1), (60, 0)) * (f > 30)
        p = hang((0, 0, 0), (0, 0, 0), (-4, 0, 0), (0, 0, 0), ((0, 40 + 10 * s1, 0), (0, -40 + 10 * s1, 0)), ((0, 50, 0), (0, -50, 0)), (10 + 40 * s1 * kick, 10 - 40 * s1 * kick), (26 + 30 * cos(f * .95) * kick, 26 - 30 * cos(f * .95) * kick), 10 + 12 * abs(s1) * kick, (kp, 0, 0), (0, ky, kz), (fold + fl, fold - fl), (fold * .8 + fl, fold * .8 - fl), ((track(f, (0, -40), (16, -6), (30, -12)), 0), (track(f, (0, -20), (30, 4)), 14 * sin(f * .3) * (f > 30))), 1)
        M = Matrix.Translation(V((0, -.1, hz + .1 * jolt))) @ rot(r, 6 * sin(f * .5) * kick, 14 * jolt).to_4x4() @ Matrix.Translation(-H); p.place('hips', M); w = V((0, 1.25, track(f, (0, 2.6), (30, .75)))); snap = track(f, (30, 0), (33, 1, 'in')); inn = M @ (H + V((0, .13, .3))); q = w.lerp(inn, snap); p.place('wedgie', Matrix.Translation(q) @ rot(180 * snap).to_4x4() @ Matrix.Translation(-PEAK))
        a, b = p.world('shin.L'), p.world('shin.R'); c = V(BONES['board'][0]); j = track(f, (9, 0), (22, 1, 'l')); C = ((a @ c) + (b @ c)) / 2; e = V((1.25, -.75, .12)); z = C.lerp(e, j) + Z * 1.5 * 4 * j * (1 - j) * .8 if f >= 9 else C
        bq = a.to_quaternion().slerp(b.to_quaternion(), .5) if f < 9 else Euler((radians(track(f, (9, 180), (22, 360, 'l'))), 0, radians(track(f, (9, 0), (22, 400), (27, 425))))).to_quaternion(); p.L['board'] = Matrix.Translation(z) @ bq.to_matrix().to_4x4() @ Matrix.Translation(-c); return p
    clip(arm, 'Crash', 62, False, crash, {4: 'LAND', 33: 'SNAP'}, skip=('hips', 'chest', 'head', 'dizzy', 'wedgie', 'arm_1.L', 'arm_1.R', 'arm_2.L', 'arm_2.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'))


ENEMY = dict(name='kite-surfer', bones=BONES, build=kite, clips=clips, size=2048, lods=(3200, 1100), opens='Fly')
