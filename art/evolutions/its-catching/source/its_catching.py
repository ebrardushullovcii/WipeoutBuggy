# It's Catching, the evolved frost exhaust. The snowman's germs have grown as big as surfers, and they hop from nose to nose.
# Pieces: Germ with three woolly hats, one for each jump, and Passenger, a small one that rides on the snowman's head.
ATLAS = 'Germ'; import os; D_ = os.path.dirname(os.path.abspath(__file__)); exec(open(D_ + '/../../strike/source/kit.py', encoding='utf8').read().replace("os.path.dirname(os.path.abspath(__file__))", "os.path.dirname(os.path.abspath(D_ + '/../../strike/source/kit.py'))", 1))
C, BR = V((0, 0, .86)), V((.50, .45, .47)); front = lambda x, z: -BR.y * sqrt(max(.02, 1 - (x / BR.x) ** 2 - ((z - C.z) / BR.z) ** 2))
SHO = {s: V((s * .455, -.04, .84)) for s in (1, -1)}; ELB = {s: V((s * .63, -.02, .70)) for s in (1, -1)}; HAN = {s: V((s * .74, -.16, .86)) for s in (1, -1)}; HIP = {s: V((s * .19, .0, .50)) for s in (1, -1)}; ANK = {s: V((s * .21, .0, .19)) for s in (1, -1)}
EYE = {s: V((s * .165, front(.165, .99) + .045, .99)) for s in (1, -1)}; HAT = V((0, .02, 1.17)); SIDE_ = {1: 'L', -1: 'R'}
BONES = {'root': ((0, 0, 0), None), 'body': (C, 'root'), 'lids': (EYE[1] * .5 + EYE[-1] * .5, 'body'), 'brows': (V((0, -.40, 1.13)), 'body'), 'mouth': (V((0, -.42, .64)), 'body'), 'nose': (V((0, -.45, .82)), 'body'), 'hat': (HAT, 'body'), 'tail': (V((.10, .05, 1.52)), 'hat'), 'drops': (C, 'root'),
         **{'up_' + n: (SHO[s], 'body') for s, n in SIDE_.items()}, **{'lo_' + n: (ELB[s], 'up_' + n) for s, n in SIDE_.items()}, **{'hand_' + n: (HAN[s], 'lo_' + n) for s, n in SIDE_.items()}, **{'leg_' + n: (HIP[s], 'body') for s, n in SIDE_.items()}, **{'foot_' + n: (ANK[s], 'root') for s, n in SIDE_.items()}}

def body(b, fine=True):
    b.bone = 'body'; n, l = (28, 16) if fine else (18, 10); b.ball(C, tuple(BR), 'skin', n, l, uv=lambda u, v: (u, v))
    # stubs all round, like the small ones in the sneeze
    for az, el, k in ((62, 34, 1), (-62, 34, 1), (118, 20, 1), (-118, 20, 1), (180, 42, 1.1), (150, -18, 1), (-150, -18, 1), (58, -34, .8), (-58, -34, .8), (180, -6, 1.1)):
        d = P(az, el); p = C + V((d.x * BR.x, d.y * BR.y, d.z * BR.z)) * .96; q = p + d * .115 * k; b.tube([p, p.lerp(q, .5), q], [.050 * k, .030 * k, .028 * k], 'teal', 8); b.ball(q + d * .02, .050 * k, 'teal', 9 if fine else 7, 6 if fine else 4)
    for s in (1, -1):
        b.bone = 'body'; d = V((s * .24, -1, .02)).normalized(); b.lathe([(.158, -.035), (.166, .0), (.156, .022), (.140, .012)], 'tealdk', 20, aim(EYE[s] + d * .035, d, Z), cap=False); eyeball(b, EYE[s], .150, V((s * .07, -1, -.05)), 'eyegerm', 20)
        b.bone = 'lids'; b.lid(EYE[s], .152, d, Z, 'lid', .10, roll=s * 17, flat=1.0, n=16); b.lid(EYE[s], .150, d, -Z, 'lid', .62, roll=-s * 6, flat=1.0, n=16)      # tired bags under them
        b.bone = 'brows'; b.tube([(s * .045, front(.05, 1.10) - .070, 1.085), (s * .15, front(.15, 1.15) - .075, 1.155), (s * .30, front(.29, 1.18) - .030, 1.195)], [(.022, .030), (.026, .036), (.008, .010)], 'tealdk', 8, sm=3, ends=True)
        b.bone = 'body'; b.ball((s * .325, front(.325, .79) + .004, .79), (.070, .030, .046), 'fever', 11, 6)
    # his nose runs too
    b.bone = 'nose'; y = front(0, .82); b.ball((0, y - .035, .825), (.074, .072, .066), 'nose', 14, 8); b.tube([(.022, y - .060, .785), (.024, y - .068, .750), (.024, y - .066, .722)], [.016, .020, .013], 'ice', 8, sm=2, ends=True)
    # a grin that is up to something, with clear skin between it and the nose
    b.bone = 'mouth'; top = lambda u: ((u - .5) * .50, .655 + .055 * (2 * u - 1) ** 2); bot = lambda u: ((u - .5) * .50, .655 + .055 * (2 * u - 1) ** 2 - .165 * max(0, 1 - (2 * u - 1) ** 2) ** .6); f = lambda x, z: front(x, z) - .006
    patch(b, top, bot, f, 'mouth', 16, 4, 'lid', .015); g = lambda x, z, o=0: V((x, front(x, z) - .012 - o, z))
    b.ball(g(.03, .560, -.012), (.085, .035, .036), 'tongue', 12, 6)
    for x, dz, w, h in ((-.125, 0, .030, .070), (-.055, 0, .026, .040), (.012, 0, .028, .044), (.118, 0, .030, .074)): z = top(x / .50 + .5)[1]; b.tube([g(x, z + .004), g(x, z - h * .5, .006), g(x, z - h, .006)], [(w, .014), (w * .8, .014), (.004, .004)], 'tooth', 8)
    for x, w, h in ((-.075, .024, .052), (.070, .024, .058)): z = bot(x / .50 + .5)[1]; b.tube([g(x, z - .004), g(x, z + h * .5, .006), g(x, z + h, .006)], [(w, .014), (w * .8, .014), (.004, .004)], 'tooth', 8)
    for s, n in SIDE_.items():
        b.bone = 'up_' + n; b.ball(SHO[s], .066, 'teal', 9, 6); b.tube([SHO[s], ELB[s]], [.056, .050], 'teal', 9, ends=True); b.bone = 'lo_' + n; b.tube([ELB[s], HAN[s] - (HAN[s] - ELB[s]).normalized() * .05], [.050, .046], 'teal', 9, ends=True)
        # mittens
        b.bone = 'hand_' + n; u = (HAN[s] - ELB[s]).normalized(); M = aim(HAN[s], u, -Y)
        with b.on(M): b.ring((0, 0, -.045), .066, .028, 'cream', 14, 7); b.ball((0, 0, .055), (.094, .072, .108), 'red', 12, 8); b.ball((-s * .088, .015, .030), (.036, .036, .062), 'red', 9, 6, rot=(0, -s * 32, 0)); b.prism(star(.045, .42, 6), .012, 'cream', None, 0, T((0, -.070, .06), (90, 0, 0))) if fine else None
        b.bone = 'leg_' + n; b.tube([HIP[s], ANK[s] + Z * .03], [.080, .070], 'teal', 10, ends=True)
        # snow boots
        b.bone = 'foot_' + n; a = ANK[s]; b.lathe([(.088, -.075), (.094, .0), (.092, .050)], 'boot', 14, T(a)); b.ring(a + Z * .055, .088, .036, 'fluff', 14, 7); b.ball(a + V((s * .008, -.085, -.095)), (.108, .175, .082), 'boot', 14, 8); b.lathe([(.100, -.022), (.112, -.012), (.112, .012), (.100, .022)], 'sole', 16, T(a + V((s * .008, -.082, -.168))) @ scl(.96, 1.58, 1))
def pom(b, p, r, sw='cream', n=10):
    b.ball(p, r * .86, sw, n, 7)
    for i in range(14): t = i * 2.39996; h = 1 - 2 * (i + .5) / 14; q = sqrt(1 - h * h); b.ball(V(p) + V((q * cos(t), q * sin(t), h)) * r * .62, r * .46, sw, 6, 4)
def cuff(b, sw, r=(.415, .385), z=1.13, tall=.115):
    # the turned-up brim: a flat roll, with the ribs of the knitting standing up. Highest in front, so his brows stay free
    n = 30; rows = []
    for i, (q, h) in enumerate(((1.0, 0), (1.10, .010), (1.135, .30), (1.13, .72), (1.06, .98), (.96, 1.0))): rows.append([V((r[0] * q * sin(tau * j / n), .02 - r[1] * q * cos(tau * j / n), z + tall * h + .050 * cos(tau * j / n))) for j in range(n + 1)])
    grid(b, rows, sw, lambda i, j, c: (j / n, i / 5), Z)
def dome(b, sw, rows):
    # rows: centre, radii, share of the pattern
    b.loft([(c, X * r[0], Y * r[1]) for c, r, _ in rows], sw, 26, False, uv=lambda u, v: (u, rows[min(len(rows) - 1, round(v * (len(rows) - 1)))][2]))
def hat(b, k):
    b.bone = 'hat'
    if k == 1:      # the classic with a bobble
        dome(b, 'knit1', [((0, .02, 1.18), (.425, .395), .02), ((0, .02, 1.27), (.425, .398), .24), ((0, .03, 1.37), (.375, .355), .52), ((0, .04, 1.45), (.27, .26), .76), ((.01, .05, 1.505), (.13, .125), .95), ((.01, .05, 1.52), (0, 0), 1)]); cuff(b, 'rib1'); b.bone = 'tail'; pom(b, (.015, .05, 1.60), .125)
    if k == 2:      # with flaps over the ears he hasn't got
        dome(b, 'knit2', [((0, .02, 1.18), (.430, .400), .02), ((0, .02, 1.28), (.415, .390), .28), ((0, .03, 1.40), (.325, .31), .62), ((0, .03, 1.52), (.17, .16), .90), ((0, .03, 1.60), (.045, .045), 1), ((0, .03, 1.61), (0, 0), 1)]); cuff(b, 'rib2', tall=.075)
        for s in (1, -1):
            b.bone = 'hat'; b.ball((s * .468, .02, 1.03), (.034, .150, .185), 'yellow', 14, 8, rot=(0, s * -6, 0)); b.ball((s * .458, .02, 1.03), (.030, .172, .208), 'navy', 14, 8, rot=(0, s * -6, 0))
            q = V((s * .505, .02, .85)); b.bone = 'tail'
            for i in range(5): b.ball(q - Z * .058 * i + X * s * .012 * (i % 2), (.036, .036, .038), 'cream' if i % 2 else 'red', 8, 5)
            for j in (-1, 0, 1): b.tube([q - Z * .27, q + V((j * .035, 0, -.37))], [.016, .008], 'red', 5, ends=True)
        b.bone = 'hat'
        for i in range(7): a = tau * i / 7; b.tube([(0, .03, 1.60), (.05 * cos(a), .03 + .05 * sin(a), 1.70), (.11 * cos(a), .03 + .11 * sin(a), 1.69)], [.020, .017, .008], ('red', 'cream')[i % 2], 5, sm=2, ends=True)
    if k == 3:      # the sleepy one, far too long
        path = [((0, .02, 1.18), (.425, .395)), ((0, .02, 1.28), (.41, .385)), ((.02, .03, 1.40), (.335, .32)), ((.09, .04, 1.52), (.25, .24)), ((.22, .05, 1.595), (.19, .185))]; b.bone = 'hat'
        dome(b, 'knit3', [(c, r, .02 + .245 * i) for i, (c, r) in enumerate(path)]); b.bone = 'tail'; b.ball((.17, .046, 1.560), .213, 'violet', 18, 10); b.tube([(.15, .045, 1.555), (.30, .055, 1.605), (.46, .06, 1.53), (.56, .06, 1.36), (.60, .055, 1.17)], [.215, .175, .135, .095, .050], ['violet', 'pink', 'violet', 'pink'], 18, sm=3); pom(b, (.605, .05, 1.10), .105, 'pink'); b.bone = 'hat'; cuff(b, 'rib3')

def seg(p, q, p1, q1, tilt=None):
    # carries the straight piece p-q onto p1-q1, longer or shorter if it has to be
    a, c = V(q) - V(p), V(q1) - V(p1); w = a.normalized(); return TR(p1) @ a.rotation_difference(c).to_matrix().to_4x4() @ Matrix.Scale(max(.05, c.length / a.length), 4, w) @ TR(-V(p))
def gpose(at_=(0, 0, 0), turn_=(0, 0, 0), sq=1, hands=None, feet=None, toes=(0, 0), wrist=((0, 0, 0), (0, 0, 0)), lids=0, brow=0, mouth=1, nose=1, hat_=(0, 0, 0), lift=0, tail=(0, 0, 0), gone=1, drops=0, hat_free=None):
    # hands: left and right in his own space, moving with the body. feet: on the ground, unless feet='body'
    B_ = TR(at_) @ about(C - Z * .3, E_(*turn_)) @ about(C - Z * .47, scl(1 / sq ** .5, 1 / sq ** .5, sq)); D = {'root': I4, 'body': B_ @ about(C, scl(gone, gone, gone))}; K = D['body']; J = lambda n: V(BONES[n][0])
    D['lids'] = K @ about(J('lids'), rot('X', lids)); D['brows'] = K @ TR(0, 0, brow); D['mouth'] = K @ about(V((0, -.42, .70)), scl(1, 1, mouth)); D['nose'] = K @ about(J('nose'), scl(nose, nose, nose)); D['hat'] = hat_free or B_ @ TR(0, 0, lift) @ about(HAT, E_(*hat_)); D['tail'] = D['hat'] @ about(J('tail'), E_(*tail)); D['drops'] = B_ @ about(C, scl(*[max(.002, drops)] * 3))
    for i, (s, n) in enumerate(SIDE_.items()):
        h = V(hands[i]) if hands else HAN[s]; S1, H1 = B_ @ SHO[s], B_ @ h; D['up_' + n], D['lo_' + n] = reach(SHO[s], ELB[s], HAN[s], S1, H1, V((s * .6, .3, -.7))); D['hand_' + n] = TR(H1) @ D['lo_' + n].to_quaternion().to_matrix().to_4x4() @ E_(*wrist[i]) @ TR(-HAN[s])
        a = V(feet[i]) if feet else ANK[s]; D['foot_' + n] = TR(a) @ E_(toes[i], 0, 0) @ TR(-ANK[s]); D['leg_' + n] = seg(HIP[s], ANK[s], B_ @ HIP[s], a)
        if gone < 1:
            if hat_free is None and i == 0: D['hat'] = about(B_ @ C, scl(gone, gone, gone)) @ D['hat']; D['tail'] = about(B_ @ C, scl(gone, gone, gone)) @ D['tail']
            for q in ('up_', 'lo_', 'hand_'): D[q + n] = about(B_ @ C, scl(gone, gone, gone)) @ D[q + n]
            for q in ('leg_', 'foot_'): D[q + n] = about(B_ @ C, scl(gone, gone, gone)) @ D[q + n]
    return D
L = lambda x, y, z: (V((x, y, z)), V((-x, y, z)))      # the same for left and right
def pop(f):         # out of somebody's sneeze: a ball first, then arms and legs, then the hat comes down after him
    t = f - 1; g = keys(t, [(0, .06), (5, 1.14), (8, .95), (11, 1)]); z = keys(t, [(0, .54), (6, .80), (12, 0), (14, 0)]); y = .55 * (1 - smoothstep(0, 6, t)); q = keys(t, [(0, 1.1), (6, 1.12), (12, .74), (15, 1.10), (18, 1)]); k = smoothstep(5, 10, t) * (1 - smoothstep(12, 17, t))
    return gpose((0, y, z), (0, 0, 360 * (1 - smoothstep(0, 9, t))), q, [HAN[s].lerp(V((s * .74, -.10, 1.24)), k) for s in (1, -1)], [ANK[s] + V((s * .06 * k, y, z)) for s in (1, -1)], (20 * k, 20 * k), lids=-22 * k, brow=.03 * k, mouth=1 + .3 * k, gone=max(.06, min(1, g)) if g < 1 and t < 5 else .999, lift=keys(t, [(0, 0), (6, .02), (11, .40), (16, -.03), (18, 0)]), tail=(-20 * k, 0, 0))
def idle(f):        # hops from one foot to the other in the cold, rubs his mittens and picks the next nose
    a = tau * (f - 1) / 48; h = abs(sin(2 * a)); w = sin(2 * a); r = .035 * sin(8 * a); return gpose((.05 * w, 0, .05 * h), (3, 6 * w, 17 * sin(a)), 1 + .05 * h - .03, (V((.135, -.56, .43 + r)), V((-.135, -.56, .43 - r))), [ANK[s] + V((0, 0, .15 * max(0, -s * w) ** .8)) for s in (1, -1)], [-16 * max(0, -s * w) for s in (1, -1)], lids=6 + 10 * sin(a), brow=.012 * sin(3 * a), mouth=1 + .08 * sin(3 * a), nose=1 + .06 * sin(4 * a), hat_=(0, 3 * w, 0), tail=(0, -9 * sin(2 * a - .8), 0))
def leap(f):        # down, off on frame 7, a star in the air, and down again on frame 20
    t = f - 1; q = keys(t, [(0, 1), (4, .70), (7, 1.24), (13, 1.02), (18, 1.12), (21, .74), (24, 1)]); u = smoothstep(5, 10, t) * (1 - smoothstep(15, 20, t)); c = keys(t, [(0, 0), (4, 1), (7, 0), (18, 0), (21, 1), (24, 0)]); k = sin(t * 1.3) * u
    return gpose((0, 0, .12 * u), (keys(t, [(0, 0), (4, 14), (8, -4), (16, 12), (21, 8), (24, 0)]), 6 * k, 0), q, [HAN[s].lerp(V((s * .78, -.12, 1.32 + .06 * k)), u).lerp(V((s * .70, .22, .62)), c * .9) for s in (1, -1)], [ANK[s] + V((s * .20 * u, (.16 if s > 0 else -.20) * u, .24 * u)) for s in (1, -1)], (34 * u, -24 * u), lids=-26 * u + 12 * c, brow=.035 * u, mouth=1 + .45 * u - .3 * c, lift=keys(t, [(0, 0), (7, -.03), (13, .09), (18, .07), (21, -.03), (24, 0)]), hat_=(-7 * u, 5 * k, 0), tail=(0, 0, 0) if u == 0 else (-24 * u, 10 * k, 0))
def nose_(f):       # nose to nose. Hangs on the other one's cheeks, rubs three times, and pushes off again
    t = f - 1; k = keys(t, [(0, 0), (5, 1), (25, 1), (30, 0)]); r = sin(tau * (t - 7) / 6) * (7 <= t <= 25); kick = sin(t * .9) * k
    return gpose((.030 * r, -.05 * k, 0), (6 * k, 9 * r, 7 * r), 1 - .05 * k + .02 * abs(r), [HAN[s].lerp(V((s * .30, -.80, .90)), k) for s in (1, -1)], [ANK[s] + V((s * .02, -.10 * k + .11 * s * kick, .06 * k)) for s in (1, -1)], (18 * k + 20 * kick, 18 * k - 20 * kick), lids=26 * k + 6 * abs(r), brow=.02 * k, mouth=1 - .25 * k, nose=1 + .10 * k, hat_=(-5 * k, 3 * r, 0), tail=(0, -12 * r, 0))
def melt(f):        # after the last jump he catches it himself: aah... aaah... and on frame 18 he is all over the place. Only the hat is left
    t = f - 1; q = keys(t, [(0, 1), (6, 1.05), (9, .98), (16, 1.22), (18, .80)]); ln = keys(t, [(0, 0), (6, -9), (9, -4), (16, -20), (17, 16)]); go = t >= 17; k = smoothstep(2, 15, t); e = 1 - (1 - min(1, max(0, (t - 17) / 12))) ** 2
    fall = lambda: TR(.05 * e, 0, (1.05 * (t - 17) / 13 * (1 - (t - 17) / 13) * 2.6 - 1.10 * smoothstep(17, 29, t))) @ about(HAT + Z * .1, E_(0, 360 * smoothstep(17, 28, t), 40 * e))
    return gpose((0, 0, 0), (ln, 3 * sin(t * 1.4) * k * (not go), 0), q, [HAN[s].lerp(V((s * .50, -.42, 1.06)), k) for s in (1, -1)], None, lids=26 * k, brow=.035 * k, mouth=1 + .5 * k, nose=1 + .5 * k, gone=.002 if go else 1, drops=0 if not go else (.45 + 1.25 * e) * (1 - smoothstep(24, 30, t)), hat_=(6 * k, 0, 0), hat_free=fall() if go else None, tail=(0, 0, 0))
def drops(b):
    # what is left of him flies out in all directions
    b.bone = 'drops'; q = random.Random(3)
    for i in range(16): t = i * 2.39996; h = 1 - 2 * (i + .5) / 16; r = sqrt(1 - h * h); d = V((r * cos(t), r * sin(t), h)); b.ball(C + d * q.uniform(.42, .62), (lambda k: (k, k, k))(q.uniform(.06, .13)), ('mint', 'teal', 'ice')[i % 3], 8, 5)
def make(b, name, rig): return b.make(name, rig=rig, sharp=62)
def germ():
    root = empty('Germ'); rig = armature('Germ_Rig', bone_table(BONES), root); b = B(); body(b); drops(b); make(b, 'Germ_Mesh', rig)
    for k in (1, 2, 3): b = B(); hat(b, k); make(b, 'Germ_Hat_%d' % k, rig)
    for n, l, fn in (('Germ_Idle', 49, idle), ('Germ_Pop', 19, pop), ('Germ_Leap', 25, leap), ('Germ_Nose', 31, nose_), ('Germ_Melt', 31, melt)): clip(rig, n, l, lambda f: move(rig, fn(f)), 1)
    rest(rig); return root

# ------------------------------------------------------------------ on the car: he has taken the place of the ice bag
KP, PM = .37, V((0, -.125, .630))      # size, and where his own origin is on the snowman
def passenger():
    # faces +Y like the snowman, straight at the player
    M = TR(PM) @ rot('Z', 180) @ Matrix.Scale(KP, 4); I_ = M.inverted(); root = empty('Passenger'); T_ = {k: (M @ V(p), q) for k, (p, q) in BONES.items() if k != 'drops'}; rig = armature('Passenger_Rig', {k: (h, h + Z * .1, p) for k, (h, p) in T_.items()}, root); b = B(); b.on(M); body(b, False); hat(b, 1); make(b, 'Passenger_Mesh', rig)
    def go(D): move(rig, {k: M @ m @ I_ for k, m in D.items() if k != 'drops'})
    SIT = lambda k=0: [V((s * .23, -.50, .40 + s * k)) for s in (1, -1)]
    def ride(f):    # as long as Snowman_Sniffle. Swings his boots and looks for noses
        a = tau * (f - 1) / 72; w = sin(4 * a); return gpose((0, 0, .012 * abs(sin(4 * a))), (2 * sin(2 * a), 4 * sin(2 * a), 22 * sin(a)), 1 + .02 * sin(4 * a), [HAN[1] + V((.02, -.10, .10 + .20 * max(0, sin(a)) * (1 + .5 * sin(12 * a)))), HAN[-1] + V((0, -.10, -.04))], SIT(.05 * w), (-22 + 12 * w, -22 - 12 * w), lids=4 + 8 * sin(3 * a), brow=.012 * sin(3 * a), tail=(0, 7 * sin(4 * a), 0))
    def sneeze(f):  # as long as Snowman_Sneeze: holds on tight, and is thrown up on frame 11
        t = f - 1; u = keys(t, [(0, 0), (9, 0), (13, 1), (19, 0), (28, 0)]); h = keys(t, [(0, 0), (5, 1), (10, 1), (13, 0), (28, 0)]); q = keys(t, [(0, 1), (9, .84), (12, 1.22), (19, .82), (23, 1.05), (28, 1)])
        return gpose((0, 0, .42 * u), (10 * h - 12 * u, 0, 0), q, [HAN[s].lerp(V((s * .46, -.40, 1.12)), h).lerp(V((s * .74, -.1, 1.28)), u) for s in (1, -1)], [p + V((p.x * .5 * u, 0, .42 * u)) for p in SIT()], (-22 - 20 * u,) * 2, lids=24 * h - 26 * u, brow=.03 * u, mouth=1 - .3 * h + .4 * u, lift=.22 * keys(t, [(0, 0), (11, 0), (15, 1), (21, -.1), (24, 0)]), tail=(0, 0, 0))
    clip(rig, 'Passenger_Sniffle', 73, lambda f: go(ride(f)), 1); clip(rig, 'Passenger_Sneeze', 29, lambda f: go(sneeze(f)), 1); rest(rig); return root
KEEP = ('lids', 'brows', 'mouth', 'nose'); LODS = {'Germ_Mesh': (.36, .11), 'Passenger_Mesh': (.40, .13)}
def build_its_catching():
    collection("It's Catching"); r = [germ(), passenger()]; r[1].location = (2.2, 0, 0)
