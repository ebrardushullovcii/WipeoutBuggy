"""The crew of the Regatta: a rower who has been lying in his boat since 1911. Seat at the origin, faces -Y, so in the boat he looks back at whoever chases him.

One armature, 'Regatta rower', with his mesh, his two oars and eight hats, one for each boat."""
from kit import *

SHO, HIP = V((.36, .0, .80)), V((.17, .0, .13)); UP, FORE, THIGH, SHIN = .46, .44, .54, .54
NECK = V((0, 0, .88)); HEAD = V((0, -.03, 1.33)); LOCK = V((1.04, -.42, .25)); GRIP = .72; WAIST = V((0, .02, .34))
side = lambda p, s: V((p.x * s, p.y, p.z))
FOOT = V((.2, -.86, -.42)); HAND = V((.44, -.55, .32))


def rest():
    B = dict(root=(None, (0, 0, 0), (0, 0, .2)), pelvis=('root', (0, 0, .08), (0, 0, .3)), chest=('pelvis', WAIST, NECK), head=('chest', NECK, HEAD + V((0, 0, .36))), jaw=('head', HEAD + V((0, .03, -.2)), HEAD + V((0, -.3, -.42))), eyes=('head', HEAD + V((0, -.3, 0)), HEAD + V((0, -.45, 0))), hat=('head', HEAD + V((0, 0, .27)), HEAD + V((0, 0, .6))))
    for s, k in ((1, 'L'), (-1, 'R')):
        a, h = side(SHO, s), side(HAND, s); e = bend(a, h, UP, FORE, (s * .8, .35, -.7)); p, f = side(HIP, s), side(FOOT, s); n = bend(p, f, THIGH, SHIN, (s * .25, 0, 1))
        B |= {'arm.' + k: ('chest', a, e), 'fore.' + k: ('arm.' + k, e, h), 'hand.' + k: ('fore.' + k, h, h + V((0, -.16, 0))), 'thigh.' + k: ('pelvis', p, n), 'shin.' + k: ('thigh.' + k, n, f), 'foot.' + k: ('shin.' + k, f, f + V((0, -.24, 0))), 'oar.' + k: ('root', side(LOCK, s), side(LOCK, s) + V((s * .5, 0, 0)))}
    return {n: (p, V(a), V(b)) for n, (p, a, b) in B.items()}


REST = rest()


def limb(b, a, c, r, n=8):
    """A cartoon bone: thin shaft, two round knobs at each end."""
    a, c = V(a), V(c); d = (c - a); L = d.length; M = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    b.lathe([(0, -r * 1.1), (r * 1.25, -r * .75), (r * 1.75, r * .3), (r * 1.35, r * 1.5), (r * .9, r * 2.8), (r * .82, L / 2), (r * .9, L - r * 2.8), (r * 1.35, L - r * 1.5), (r * 1.75, L - r * .3), (r * 1.25, L + r * .75), (0, L + r * 1.1)], n, lambda p: mix('dcbf93', BONE, .55 + .45 * abs(2 * min(max(p.z / L, 0), 1) - 1)), M, True, (False, False))


def skull(b):
    """One surface for skull and cheeks, the face painted onto it, everything a little larger than life."""
    M = Matrix.Translation(HEAD); E_ = [((0, .02, .03), (.37, .40, .34)), ((0, -.13, -.15), (.275, .26, .2)), ((0, -.2, -.24), (.19, .185, .12))]
    def hit(d):
        t = 0
        for c, r in E_:
            o = V([-c[i] / r[i] for i in range(3)]); e = V([d[i] / r[i] for i in range(3)]); A, B, C = e.dot(e), o.dot(e), o.dot(o) - 1; D = B * B - A * C
            if D > 0: t = max(t, (-B + sqrt(D)) / A)
        return t
    ray = lambda a, e: V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); n, m = 26, 17; P = []
    raw = [[hit(ray(tau * i / n, -pi / 2 + pi * j / m)) for i in range(n)] for j in range(1, m)]
    for _ in range(1): raw = [[.5 * raw[j][i] + .125 * (raw[j][i - 1] + raw[j][(i + 1) % n] + raw[max(j - 1, 0)][i] + raw[min(j + 1, m - 2)][i]) for i in range(n)] for j in range(m - 1)]
    for j in range(1, m):
        for i in range(n): P.append(ray(tau * i / n, -pi / 2 + pi * j / m) * raw[j - 1][i])
    P += [V((0, 0, -1)) * hit(V((0, 0, -1))), V((0, 0, 1)) * hit(V((0, 0, 1)))]; k = n * (m - 1)
    def tone(p): return mix(mix('d9b98c', BONE, min(max((p.z + .36) / .34, 0), 1)), 'fffdf2', .5 * min(max(p.z / .35, 0), 1))
    b.add(P, [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(m - 2) for i in range(n)] + [[k, (i + 1) % n, i] for i in range(n)] + [[k - n + i, k - n + (i + 1) % n, k + 1] for i in range(n)], tone, True, M, 0)
    def on(u, v, h): d = V((u, -.4, v)).normalized(); return d * (hit(d) + h)
    def paint(Q, col, h):
        c = [sum(q[i] for q in Q) / len(Q) for i in (0, 1)]; N = len(Q); K = (1, .72, .4)            # three rings, so it follows the bend
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(Q, Q[1:] + Q[:1])) < 0: Q = Q[::-1]
        A = [on(c[0] + (u - c[0]) * k, c[1] + (v - c[1]) * k, h) for k in K for u, v in Q] + [on(*c, h)]
        b.add(A, [[r * N + i, r * N + (i + 1) % N, r * N + N + (i + 1) % N, r * N + N + i] for r in range(len(K) - 1) for i in range(N)] + [[(len(K) - 1) * N + i, (len(K) - 1) * N + (i + 1) % N, len(K) * N] for i in range(N)], col, True, M, 0)
    for s in (-1, 1):                                                   # big round sockets with a fat rim
        c = (s * .155, .015); m_ = 16; ring = lambda rx, rz: [(c[0] + rx * cos(tau * i / m_), c[1] + rz * sin(tau * i / m_)) for i in range(m_)]
        A = [on(u, v, h) for Q, h in ((ring(.158, .172), -.012), (ring(.142, .156), .046), (ring(.118, .13), .044), (ring(.108, .12), .02)) for u, v in Q]
        b.add(A, [[r * m_ + i, r * m_ + (i + 1) % m_, r * m_ + m_ + (i + 1) % m_, r * m_ + m_ + i] for r in range(3) for i in range(m_)], [BONE] * m_ + ['fffdf2'] * m_ + ['c9a374'] * m_, True, M, 0); paint(ring(.112, .124), '241521', .024)
        paint([(s * .008, -.115), (s * .05, -.185), (s * .012, -.17)], '241521', .012)                                   # nose
        b.on('eyes'); e = on(c[0], c[1], .03); b.lathe([(.056, 0), (.047, .016), (.026, .025), (.0, .028)], 14, 'ffffff', M @ Matrix.Translation(e) @ rot('X', 90), True, (False, False)); b.on('head')
        brow = [on(c[0] + s * x, .225 + y, .045) for x, y in ((-.115, -.012), (-.02, .03), (.075, .026), (.15, -.03))]; b.tube(brow, [.024, .037, .034, .012], 6, HAIR, M, True)
        q = [on(s * x, y, h) for x, y, h in ((.0, -.218, .04), (.075, -.222, .066), (.16, -.232, .07), (.235, -.205, .085), (.285, -.14, .10), (.275, -.075, .10), (.235, -.07, .095))]; b.tube(q, [.045, .062, .056, .042, .03, .021, .01], 7, HAIR, M, True)                       # the moustache of 1911
    for i in range(6):                                                  # upper teeth, below the moustache
        u = -.138 + .0555 * i; w = .047; z0, z1 = -.268, -.35; q = [on(x, z, .02) for x, z in ((u, z1 + .012), (u + w, z1 + .012), (u + w, z0), (u, z0))]; q2 = [p + V((0, .05, 0)) for p in q]; b.add(q + q2, [[0, 1, 2, 3], [0, 4, 5, 1], [0, 3, 7, 4], [1, 5, 6, 2]], 'fffcf0', False, M, .02)
    paint([(-.17, -.255), (.17, -.255), (.15, -.4), (.07, -.46), (-.07, -.46), (-.15, -.4)], '3a1a26', .008)                 # dark behind the teeth
    b.on('jaw'); k = 14; rows = [(.225, -.34, .0), (.24, -.385, .0), (.21, -.46, .02), (.13, -.505, .04)]; P = []
    for r, z, back in rows:
        for i in range(k): a = pi * i / (k - 1); P.append((r * cos(a) * 1.02, -.13 - back * .3 - (r * 1.12) * max(sin(a), 0) ** .8, z + .2 * (1 - sin(a)) ** 1.5 * (1 if z > -.4 else .8)))
    b.add(P, [[j * k + i + 1, j * k + i, j * k + k + i, j * k + k + i + 1] for j in range(len(rows) - 1) for i in range(k - 1)], lambda p: mix('d9b98c', BONE, min(max((p.z + .51) / .13, 0), 1)), True, M, 0, (0, .1, -.38))
    b.add(P[:k] + [(x * .8, y * .8 - .02, z - .01) for x, y, z in P[:k]], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], '5a2f38', False, M, 0, (0, -.2, -1)); b.add(P[-k:], [list(range(k))], 'd9b98c', False, M, 0, (0, -.2, 0))
    for i in range(5):
        a = pi / 2 + (i - 2) * .27; x, y = .2 * cos(a), -.13 - .235 * sin(a); T = M @ at(x, y, -.32) @ Matrix.Rotation(a - pi / 2, 4, 'Z'); block(b, (0, 0, 0), (.05, .05, .07), 'fffcf0', T, 'z')
    b.on('head')


HAIR = '6b3420'


def rower():
    b = Parts(3); r = .046
    b.on('pelvis'); b.lathe([(.12, .0), (.235, .03), (.255, .12), (.2, .23), (.1, .25)], 14, [DEEP, FOAM, DEEP, DEEP], None, True, (True, True), 0, .72)         # shorts
    for z in (.27, .335): b.lathe([(.05, z - .03), (.085, z), (.05, z + .03)], 8, [BONE], None, True)
    b.on('chest')
    for z in (.40, .465): b.lathe([(.05, z - .03), (.085, z), (.05, z + .03)], 8, [BONE], None, True)
    S = [(.13, .505), (.215, .52), (.262, .58), (.285, .64), (.292, .70), (.285, .76), (.25, .82), (.17, .87), (.08, .885)]; b.lathe(S, 18, [DEEP, FOAM, DEEP, FOAM, DEEP, FOAM, DEEP, FOAM], None, True, (True, True), 0, .72)
    b.lathe([(.055, .86), (.08, .915), (.055, .95), (.08, .985), (.06, 1.03)], 8, [BONE], None, True)
    F = at(0, -.212, .665) @ rot('X', 90 + 2); prism(b, F, [(-.17, -.085), (.17, -.085), (.17, .085), (-.17, .085)], .02, FOAM, GOLD); words(b, F @ at(0, 0, .011), [('1911', RED)], .29, .13, 0, 0, .006, False, .008)                                    # his number
    for s in (-1, 1): b.lathe([(.05, -.02), (.1, .02), (.105, .07), (.06, .115)], 9, [FOAM, DEEP, FOAM], at(s * .335, 0, .74) @ rot('Y', s * 24), True)              # sleeves
    b.on('head'); skull(b)
    for s, k in ((1, 'L'), (-1, 'R')):
        g = lambda n: REST[n + '.' + k][1:]
        for n in ('arm', 'fore', 'thigh', 'shin'): b.on(n + '.' + k); limb(b, *g(n), r if n in ('arm', 'fore') else r * 1.12)
        h = REST['hand.' + k][1]; b.on('hand.' + k); H = Matrix.Translation(h)     # a fist round a handle that runs along X
        b.box((0, .055, .0), (.17, .075, .13), BONE, H, .025)
        for q in range(4): x = (-.066 + .044 * q); b.tube([(x, .05, .055), (x, -.035, .066), (x, -.075, .005), (x, -.035, -.055), (x, .02, -.05)], .021, 5, BONE, H)
        b.tube([(-s * .085, .06, -.02), (-s * .105, .0, .055), (-s * .06, -.055, .075)], .024, 5, BONE, H)
        f = REST['foot.' + k][1]; b.on('foot.' + k); T = Matrix.Translation(f); b.lathe([(.075, -.02), (.088, .06), (.105, .2), (.112, .215), (.08, .215)], 10, [RED, RED, FOAM, NIGHT], T, True, (False, True))      # rubber boots, just in case
        O = [(-.075, .09), (.075, .09), (.085, -.06), (.095, -.2), (.06, -.29), (-.06, -.29), (-.095, -.2), (-.085, -.06)]; n = len(O); P = [(x * w, y * w - (1 - w) * .06, z) for w, z in ((1, -.1), (1.02, -.035), (.8, .04)) for x, y in O]
        b.add(P, [list(range(n))[::-1], [2 * n + i for i in range(n)]] + [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in (0, 1) for i in range(n)], [NIGHT, RED] + [FOAM] * n + [RED] * n, False, T, .02, (0, -.08, -.03))
    return b


def oars():
    b = Parts(5)
    for s, k in ((1, 'L'), (-1, 'R')):
        b.on('oar.' + k); M = Matrix.Translation(side(LOCK, s)) @ (Matrix() if s > 0 else rot('Z', 180))
        b.tube([(-.86, 0, 0), (-.58, 0, 0)], .036, 8, WOOD[1], M); b.tube([(-.58, 0, 0), (-.1, 0, 0), (1.75, 0, 0)], [.05, .052, .042], 8, 'f3d3a0', M); b.tube([(-.09, 0, 0), (.09, 0, 0)], .078, 8, NIGHT, M); b.tube([(1.28, 0, 0), (1.42, 0, 0)], .055, 8, RED, M)
        L = M @ at(1.7, 0) @ Matrix((Z, X, Y)).transposed().to_4x4(); A = [(-.05, 0), (.05, 0), (.2, .22), (.235, .72), (.15, .86), (-.15, .86), (-.235, .72), (-.2, .22)]; prism(b, L, A, .05, FOAM, GOLD)
        for z in (1, -1): mark(b, L @ (Matrix() if z > 0 else rot('Y', 180)), 0, .55, .36, .2, .031, RED)
        b.on('root'); q = side(LOCK, s); b.tube([q + V((0, 0, -.3)), q + V((0, 0, -.06))], .035, 6, BRASS[1])
        for e in (-1, 1): b.tube([q + V((0, 0, -.09)), q + V((0, e * .085, -.05)), q + V((0, e * .09, .07))], .022, 5, BRASS[1])
    return b


def hats():
    """One for each boat, in the order of their numbers. They sit on the bone 'hat', a little askew."""
    out = []; T = Matrix.Translation(HEAD + V((.02, .02, .235))) @ rot('X', -7) @ rot('Y', 7)
    def new(): b = Parts(20 + len(out)); b.on('hat'); out.append(b); return b
    b = new(); b.lathe([(.3, -.02), (.52, -.012), (.53, .026), (.325, .04)], 20, [mix(STRAW, DUSK, .3), STRAW, mix(STRAW, 'ffffff', .25)], T, False, (True, False)); b.lathe([(.322, .035), (.316, .13), (.30, .235)], 20, [RED, STRAW], T, False, (False, True))       # 1 the boater
    b = new(); C = T @ at(0, 0, -.03); n = 20; prof = [(.31, 0), (.375, .1), (.39, .24), (.33, .4), (.2, .49), (.06, .5)]                                            # 2 a cactus that moved in
    P = [((r_ * (1 + (.06 if i % 2 else -.05))) * cos(tau * i / n), (r_ * (1 + (.06 if i % 2 else -.05))) * sin(tau * i / n), z) for r_, z in prof for i in range(n)]; b.add(P, [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(len(prof) - 1) for i in range(n)] + [[(len(prof) - 1) * n + i for i in range(n)]], lambda p: mix(GREEN, SEA2, .1 + .7 * min(max((p - HEAD).z - .2, 0), .5)), False, C)
    for i in range(7): t = tau * i / 7; petal = [(.03 * cos(t), .03 * sin(t), .5), (.17 * cos(t - .35), .17 * sin(t - .35), .6), (.22 * cos(t), .22 * sin(t), .64), (.17 * cos(t + .35), .17 * sin(t + .35), .6)]; b.add(petal, [[0, 1, 2, 3]], 'ff7fa8', False, C); b.add([(x, y, z - .004) for x, y, z in petal], [[3, 2, 1, 0]], 'ff7fa8', False, C)
    b.lathe([(.06, .5), (.05, .58), (.0, .6)], 8, GOLD, C)
    b = new(); K = T @ rot('Y', 9); b.lathe([(.44, -.06), (.44, -.02), (.4, .02), (.33, .36), (.33, .4)], 16, [FOAM, FOAM, RED, FOAM], K, False, (False, True)); b.tube([(.42 * cos(a), .1 - .42 * sin(a) * 1.0 - .1, -.02 - .22 * sin(a)) for a in [pi * i / 8 for i in range(9)]], .018, 5, BRASS[1], K)   # 3 the bucket
    b = new(); b.lathe([(.40, -.05), (.41, .03), (.375, .05), (.35, .17), (.24, .29), (.05, .345)], 16, [BRASS[1], BRASS[1], 'a9b4bd', 'b9c4cc', 'cfd8dd'], T, False)                                                                    # 4 better armed than the others
    for s in (-1, 1): b.tube([(s * .33, 0, .1), (s * .5, 0, .12), (s * .62, -.02, .24), (s * .63, -.05, .42)], [.085, .08, .055, .012], 8, [FOAM, FOAM, 'e3c79b'], T)
    b = new(); b.lathe([(.395, -.1), (.40, .0), (.375, .13), (.25, .26), (.05, .31)], 16, [WOOD[0], mix(WOOD[0], NIGHT, .2), WOOD[0], WOOD[1]], T, True)                              # 5 cap and goggles of a racing driver
    for s in (-1, 1): G = T @ at(s * .15, -.365, .08) @ rot('X', 78) @ rot('Y', s * 16); b.lathe([(.125, -.03), (.135, .03), (.105, .05)], 14, [BRASS[1], BRASS[0]], G, False, (False, False)); b.lathe([(.105, .035), (.02, .055)], 14, [LIGHT, 'dff4ff'], G, True, (False, True))
    b = new(); n, m = 24, 8; P = [((.37 + .115 * cos(tau * j / m)) * cos(tau * i / n), (.37 + .115 * cos(tau * j / m)) * sin(tau * i / n), .05 + .115 * sin(tau * j / m)) for i in range(n) for j in range(m)]                                       # 6 a lifebuoy, for safety
    b.add(P, [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(n) for j in range(m)], [(FOAM, RED)[(i // 3) % 2] for i in range(n) for j in range(m)], True, T)
    b = new(); b.lathe([(.36, -.04), (.375, .02), (.33, .13), (.2, .22), (.03, .25)], 14, [SEA, FOAM, SEA, SEA], T, True); D = T @ at(0, .03, .22) @ rot('Z', 14)                 # 7 a swimming cap, and the rubber duck he trusts
    duck = lambda p: mix('e8a21c', 'ffd84a', min(max((D.inverted() @ p).z / .3, 0), 1))
    b.lathe([(.05, -.02), (.2, .03), (.27, .13), (.22, .23), (.06, .27)], 12, duck, D @ Matrix.Diagonal((.86, 1.12, 1, 1)), True); b.lathe([(.05, .23), (.15, .3), (.175, .4), (.12, .5), (.02, .54)], 12, duck, D @ at(0, -.13, 0), True)
    b.tube([(0, .2, .14), (0, .33, .22), (0, .4, .33)], [.12, .07, .01], 6, 'ffd84a', D); b.lathe([(.075, 0), (.07, .05), (.045, .1)], 8, 'f0662a', D @ at(0, -.27, .375) @ rot('X', 90) @ Matrix.Diagonal((1.25, .55, 1, 1)), False)
    for s in (-1, 1): b.lathe([(.034, 0), (.026, .02), (0, .026)], 8, NIGHT, D @ at(s * .095, -.245, .44) @ rot('X', 78) @ rot('Y', s * 30), False)
    b = new(); A = [(-.47, -.03), (.47, -.03), (.40, .12), (.03, .5), (-.03, .5), (-.40, .12)]; q = lambda y0, y1: [(x, (y0 if z < .13 else y1) , z) for x, z in A]                                # 8 folded from his treasure map
    fr, ba = q(-.33, -.02), q(.33, .02); b.add(fr + ba, [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6], [1, 7, 8, 2], [2, 8, 9, 3], [3, 9, 10, 4], [4, 10, 11, 5], [5, 11, 6, 0]], [FOAM] * 7, False, T, .0, (0, 0, .15))
    N = T @ at(0, -.335, .05); b.add([(-.44, -.004, -.08), (.44, -.004, -.08), (.385, -.004, .07), (-.385, -.004, .07)], [[0, 1, 2, 3]], mix(FOAM, STRAW, .55), False, N)
    X_ = T @ at(.0, -.2, .25) @ rot('X', 90 - 40)
    for a in (45, -45): plate(b, X_ @ rot('Z', a), 0, 0, .22, .05, .02, RED)
    out[0], out[6] = out[6], out[0]                                     # the duck belongs on DRY RUN, and SEA YOU has a parasol already
    return out


# ---- How he moves
def body(P=(0, 0, 0), lean=0., look=(0, 0, 0), jaw=0., hands=None, oar=((0, 14, 0),) * 2, feet=None, twist=0., head=None, hat=None, eyes=(0, 0), roll=0., tilt=0.):
    """P: where the seat of his shorts is. lean: degrees back from upright. look: nod, turn, tilt of the head. oar: sweep, dip and feather for left and right.
    hands: None holds the oars, otherwise two places. head: a free 4x4 movement for when it has come off."""
    P = V(P); M = {'root': Matrix()}; pel = Matrix.Translation(P) @ rot('X', -tilt); M['pelvis'] = pel
    RX = rot('X', -lean) @ rot('Z', twist) @ rot('Y', roll); w = pel @ WAIST; ch = Matrix.Translation(w) @ RX @ Matrix.Translation(-WAIST); M['chest'] = ch
    hd = head if head is not None else ch @ Matrix.Translation(NECK) @ rot('X', lean * .75 + look[0]) @ rot('Z', look[1]) @ rot('Y', look[2]) @ Matrix.Translation(-NECK); M['head'] = hd
    J = REST['jaw'][1]; M['jaw'] = hd @ Matrix.Translation(J) @ rot('X', jaw) @ Matrix.Translation(-J); M['eyes'] = hd @ at(eyes[0], 0, eyes[1])
    if hat is not None: M['hat'] = hat
    for i, (s, k) in enumerate(((1, 'L'), (-1, 'R'))):
        sw, dip, fe = oar[i]; o = side(LOCK, s); turn = rot('Z', s * sw) @ rot('Y', s * dip) @ rot('X', fe); M['oar.' + k] = Matrix.Translation(o) @ turn @ Matrix.Translation(-o)
        g = o + (turn @ V((-s * GRIP, 0, 0))) if hands is None or hands[i] is None else V(hands[i]); a = ch @ side(SHO, s); d = g - a
        if d.length > UP + FORE - .01: g = a + d.normalized() * (UP + FORE - .01) if hands is not None and hands[i] is not None else g
        e = bend(a, g, UP, FORE, (s * .8, .45, -.75)); n = lambda q: REST[q + '.' + k][1:]
        M['arm.' + k] = aim(*n('arm'), a, e); M['fore.' + k] = aim(*n('fore'), e, g)
        M['hand.' + k] = move(n('hand')[0], g, turn.to_3x3() if hands is None or hands[i] is None else (rot('X', lean * 0 + (-90 if g.z > a.z else 0))).to_3x3())
        f = side(FOOT, s) if feet is None else V(feet[i]); h = pel @ side(HIP, s); kn = bend(h, f, THIGH, SHIN, (s * .25, 0, 1)); M['thigh.' + k] = aim(*n('thigh'), h, kn); M['shin.' + k] = aim(*n('shin'), kn, f); M['foot.' + k] = move(n('foot')[0], f)
    return M


def row(f, n=36):
    """Catch, pull, finish, and back. He puts his whole back into it, and his jaw rattles along."""
    t = f / n; pull = .44; u = ease(t / pull) if t < pull else 1 - ease((t - pull) / (1 - pull)); wet = ease(min(t / .07, 1)) * (1 - ease((t - pull + .05) / .08)) if t < .95 else ease((t - .95) / .05) * 0
    lean = -24 + 50 * u; sw = 40 - 74 * u; dip = 7 + 33 * wet; fe = 85 * (1 - ease(min(t / .08, 1)) if t < .3 else ease((t - pull) / .1)) if t < .9 else 85 * (1 - ease((t - .9) / .1)) * 0 + 85
    fe = 0 if t == 0 or t == 1 else track(t * 100, (0, 0.), (44, 0.), (54, 82.), (88, 82.), (100, 0.))
    late = sin(tau * (t - .12)); return body((0, .015 * sin(tau * t), .025 * wet), lean, (-6 + 9 * late, 0, 4 * sin(tau * t)), 5 + 11 * max(0, sin(tau * t * 2)) , None, ((sw, dip, fe),) * 2)


REACH = lambda s: V((s * .46, -.3, 1.62))


def bonk(f):
    """Somebody bumped into the boat. His head comes off, he catches it, puts it on the wrong way round and turns it back."""
    trail = track(f, (0, 0.), (12, -46.), (56, -46.), (72, 0.)); o = ((trail, track(f, (0, 14.), (10, 22.), (58, 22.), (72, 14.)), 0),) * 2; lean = track(f, (0, 0.), (4, 17.), (12, -6.), (24, 4.), (72, 0.))
    free = track(f, (4, 0.), (6, 1.)) * (1 - track(f, (31, 0.), (38, 1.))); base = body(lean=lean)['chest']; on = base @ Matrix.Translation(NECK) @ rot('X', lean * .75) @ rot('Z', track(f, (40, 180.), (47, 180.), (55, 0.)) if f >= 31 else 0) @ Matrix.Translation(-NECK)
    t = min(max((f - 4) / 27, 0), 1); up = 4 * 1.25 * t * (1 - t) + .22 * t; c = HEAD
    H = Matrix.Translation(c + V((0, .1 * sin(pi * t), up))) @ rot('X', -720 * t) @ rot('Z', 180 * ease(t)) @ Matrix.Translation(-c); at_hand = Matrix.Translation(V((0, -.04, .22)) * (1 - ease((f - 31) / 7))) @ on
    hd = on if f <= 4 else H if f < 31 else at_hand; th = min(max((f - 4) / 46, 0), 1); hc = REST['hat'][1]; hp = 4 * 2.1 * th * (1 - th); hat = None
    if 4 < f < 50: hat = Matrix.Translation(hc + V((.25 * sin(pi * th), 0, hp + .02))) @ rot('Z', 900 * th) @ rot('X', 360 * th) @ Matrix.Translation(-hc)
    ball = hd @ (HEAD + V((0, 0, -.05))); near = track(f, (8, 0.), (16, .75), (27, .8), (31, 1.), (56, 1.), (66, 0.)); hands = []
    for i, s in enumerate((1, -1)):
        grip = body(oar=o, lean=lean); g = V((s * .44, -.5, .32)); g = (side(LOCK, s) + (rot('Z', s * trail) @ rot('Y', s * o[0][1])) @ V((-s * GRIP, 0, 0))); feel = base @ NECK + V((s * (.36 + .1 * sin(f * .9 + i)), -.12, .32 + .1 * cos(f * .8)))
        hold = ball + V((s * .40, -.02, -.06)); want = feel.lerp(hold, track(f, (20, 0.), (30, 1.))); hands.append(None if near == 0 else g.lerp(want, near))
    return body(lean=lean, jaw=track(f, (3, 0.), (8, 26.), (30, 22.), (40, 4.), (52, 4.), (58, 16.), (72, 0.)), oar=o, hands=hands, head=hd, hat=hat, eyes=(0, 0))


def cheer(f, n=40):
    t = tau * f / n; o = ((-40 + 3 * sin(t), 20, 0),) * 2; hop = abs(sin(t)); hands = [V((s * (.62 + .1 * sin(t + (0 if s > 0 else pi))), -.1, 1.62 + .16 * sin(t + (0 if s > 0 else pi)))) for s in (1, -1)]
    return body((0, 0, .1 * hop), 4 + 3 * cos(2 * t), (-10 + 5 * cos(2 * t), 0, 9 * sin(t)), 20 + 9 * cos(2 * t), hands, o, roll=5 * sin(t))


def toss(f):
    """Throws the chest to whoever caught up."""
    o = ((track(f, (0, 0.), (8, -40.), (30, -40.), (40, 0.)), track(f, (0, 14.), (8, 20.), (30, 20.), (40, 14.)), 0),) * 2; h = lambda s: track(f, (0, V((s * .44, -.55, .32))), (9, V((s * .3, -.5, .12))), (13, V((s * .3, -.42, .1))), (19, V((s * .36, -.66, 1.38))), (27, V((s * .5, -.5, 1.42))), (40, V((s * .44, -.55, .32))))
    return body((0, 0, track(f, (9, 0.), (13, -.02), (18, .12), (26, 0.))), track(f, (0, 0.), (10, -26.), (13, -28.), (19, 12.), (27, 8.), (40, 0.)), (track(f, (0, 0.), (12, 10.), (19, -14.), (40, 0.)), 0, 0), track(f, (0, 0.), (13, 2.), (18, 24.), (30, 18.), (40, 0.)), [h(1), h(-1)], o)


def sit_up(f):
    """From lying in the boat, where nobody sees him, to ready at the oars. 115 years are a long time: he stretches first."""
    P = track(f, (0, V((0, -.95, -.52))), (26, V((0, -.95, -.52))), (38, V((0, -.62, -.42))), (48, V((0, .0, .12))), (53, V((0, 0, 0)))); lean = track(f, (0, 84.), (14, 84.), (24, 4.), (28, 12.), (34, 0.), (54, 0.), (64, 20.), (76, 18.), (90, 0.))
    fd = [track(f, (0, V((s * .2, -1.98, -.5))), (28, V((s * .2, -1.98, -.5))), (36, V((s * .26, -1.35, -.42))), (46, side(FOOT, s))) for s in (1, -1)]; fold = track(f, (0, -76.), (76, -76.), (90, 0.)); dip = track(f, (0, -16.), (74, -16.), (90, 14.)); o = ((fold, dip, 0),) * 2; base = body(P, lean); H = []
    for i, s in enumerate((1, -1)):
        lie = V((s * .3, P.y - .35, P.z + .16)); rim = V((s * .72, -.5, .22)); st = V((s * .62, .18, 1.78)); g = side(LOCK, s) + (rot('Z', s * fold) @ rot('Y', s * dip)) @ V((-s * GRIP, 0, 0))
        H.append(None if f >= 88 else track(f, (0, lie), (13, lie), (24, V((s * .5, -1.2, .25))), (38, rim), (50, rim), (62, st), (74, st), (88, g)))
    return body(P, lean, (track(f, (14, 0.), (24, -24.), (31, 14.), (40, 0.), (62, -20.), (76, -14.), (90, 0.)), track(f, (28, 0.), (33, 38.), (39, -38.), (45, 0.)), 0), track(f, (52, 0.), (63, 34.), (74, 28.), (84, 0.)), H, o, fd)


CLIPS = (('Rower_Row', 36, row), ('Rower_Bonk', 72, bonk), ('Rower_Cheer', 40, cheer), ('Rower_Toss', 40, toss), ('Rower_Sit_Up', 90, sit_up))


def make(paint):
    rig = armature('Regatta rower', REST); out = [rower().mesh('Rower', paint, rig), oars().mesh('Rower oars', paint, rig)] + [h.mesh('Rower hat %d' % (i + 1), paint, rig) for i, h in enumerate(hats())]
    for n, k, f in CLIPS: clip(rig, n, k, f)
    return rig, out
