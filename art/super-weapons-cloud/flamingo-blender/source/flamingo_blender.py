# Flamingo blender: the flamingos auditioned for Swan Lake and were too pink. Now they dance it around the car, in tutus made of dizzy saw fish.
# Pieces: SawBallerina (eleven of them ring the car) and MusicBlender, the blender on the car that thinks it is a music box.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
at = lambda c, M, o=(0, 0, 0): Matrix.Translation(V(c) + V(o)) @ M @ Matrix.Translation(-V(c))
ev = lambda k: Matrix.Scale(max(.002, k), 4)
def polar(a, r, z): return V((r * sin(a), -r * cos(a), z))
def spoke(a, r, z): o = polar(a, 1, 0); return frame(o, Z.cross(o), Z, polar(a, r, z))     # local +X points outwards

# ------------------------------------------------------------------ parts that both pieces share
def bow(b, M, s, sw='satin', dk='satindk'):
    with b.on(M @ Matrix.Scale(s, 4)):
        for k in (-1, 1):
            b.loft([((0, 0, 0), Y * .06, Z * .12), ((k * .55, 0, .02), Y * .13, Z * .34), ((k * 1.02, 0, .03), Y * .12, Z * .42), ((k * 1.16, 0, .03), Y * .03, Z * .30)], sw, 6)
            b.prism([(k * .05, 0), (k * .62, -.92), (k * .34, -.84), (k * .16, -1.0)], .06, dk, dk, 0, FRONT())
        b.ball((0, -.03, 0), (.20, .18, .22), dk, 6, 4)
def sawfish(b, M, s, saw=1.3, teeth=7, fine=True):
    # lies on its belly along local +X with its tail at the origin. The saw starts at .79 and is `saw` long
    n = 12 if fine else 10
    with b.on(M @ Matrix.Scale(s, 4)):
        rows = [(.02, .035, .060, 0), (.13, .050, .062, .0), (.26, .100, .100, 0), (.38, .150, .130, .004), (.50, .178, .132, .006), (.61, .176, .108, .004), (.70, .146, .080, .0), (.76, .100, .050, 0), (.80, .05, .030, 0)]
        if not fine: rows = [rows[i] for i in (0, 2, 4, 5, 6, 8)]
        b.loft([((x, 0, z), Y * w, Z * h) for x, w, h, z in rows], 'fishart', n, uv=lambda u, v: (u, .04 + .92 * v))
        b.prism([(.52, .10), (.47, .19), (.38, .27), (.28, .30), (.315, .21), (.30, .15), (.24, .08)], .040, 'fishdk', 'fish', 0, frame(X, Z, -Y))
        for k in (-1, 1):
            b.prism([(.63, k * .11), (.60, k * .24), (.50, k * .35), (.36, k * .40), (.27, k * .385), (.355, k * .27), (.32, k * .10)][::k], .040, 'fish', 'fishdk', 0, T((0, 0, -.035), (k * -13, 0, 0)))
            b.eye((.625, k * .098, .098), (.086, .090) if fine else (.095, .10), (.34, k * .26, 1), up=X, art='dizzy', n=12 if fine else 8, flat=.62, rim='ink' if fine else None)
            if fine:
                for i in range(2): b.tube([(.49 - .055 * i, k * (.172 - .004 * i), .040), (.468 - .055 * i, k * (.184 - .006 * i), -.015)], .010, 'fishdk', 3, cap=False)
        if fine: b.tube([(.72, .125, -.012), (.70, .22, .02), (.63, .30, -.005), (.53, .33, .035)], [(.030, .013), (.042, .015), (.044, .015), (.022, .010)], 'tongue', 6, up=Z, ends=True)
        w0, w1 = (.100, .066) if fine else (.085, .06); L = saw
        with b.on(T((.785, 0, 0))):
            b.prism([(0, -w0), (L * .90, -w1), (L * .97, -.034), (L, 0), (L * .97, .034), (L * .90, w1), (0, w0)], .042, 'bladeart', 'chrome', 0, None, art=('bladeart', 0, -w0, L, w0))
            if fine: b.tube([(0, 0, 0), (L * .86, 0, 0)], [(.034, .028), (.016, .021)], 'fishlt', 5, up=Z, cap=False)
            for i in range(teeth):
                p = L / teeth * .93; x = p * (i + .62); w = w0 + (w1 - w0) * x / L; h = .175 - .045 * i / teeth
                for k in (-1, 1): b.prism([(x - p * .44, k * w * .85), (x + p * .44, k * w * .85), (x + p * .30, k * (w + h))][::k], .036, 'blade', 'chrome')
def tulle(b, z0, z1, r0, r1, waves, amp, sw, hem, n, phase=0, l=3, flip=1.2, d=.032):
    # one stiff layer of net: nearly flat, rippling more and more towards the hem
    v0, f0 = len(b.v), len(b.f)
    def pt(j, t): a = tau * j / n; r = r0 + (r1 - r0) * t; return polar(a, r * (1 + .02 * cos(waves * a + phase) * t), z0 + (z1 - z0) * t ** flip + amp * sin(waves * a + phase) * t ** 1.5)
    G = [[b.vt(pt(j, i / l)) for j in range(n)] for i in range(l + 1)]; q = n // 3
    for i in range(l):
        for j in range(n): k = (j + 1) % n; u = (j % q) / q; b.fc([G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]], sw, [(u, 1 - i / l), (u + 1 / q, 1 - i / l), (u + 1 / q, 1 - (i + 1) / l), (u, 1 - (i + 1) / l)])
    b.close(v0, f0, Z); b.tube([pt(j, 1) for j in range(n)], d, hem, 4, closed=True, up=Z)
def torso(b, n=26):
    # plump and proud, chest out. Waist at 1.8, shoulders at 2.7
    rows = [(1.44, .02, 0), (1.47, .22, 0), (1.58, .40, 0), (1.76, .50, .0), (1.95, .55, -.01), (2.16, .63, -.04), (2.38, .665, -.07), (2.58, .625, -.07), (2.76, .52, -.05), (2.90, .39, -.03), (3.00, .28, -.02), (3.06, .20, -.02)]
    b.loft([((0, y, z), X * r, Y * r * (1.04 if z > 1.9 else 1)) for z, r, y in rows], 'body', n, uv=lambda u, v: (u, v), phase=n / 2); return rows
def sash(b, rows, n=39):
    # pageant sash from the left shoulder to the right hip. She wrote it herself
    R_ = lambda z: interp([(z_, r) for z_, r, _ in rows], z); YO = lambda z: interp([(z_, y) for z_, _, y in rows], z); v0, f0 = len(b.v), len(b.f); G = []
    H_ = (-.170, -.160, -.055, .055, .160, .170); W_ = (0, .03, .34, .66, .97, 1)
    for h, o in zip(H_, (0, .034, .034, .034, .034, 0)):
        g = []
        for j in range(n): a = tau * j / n; z = 2.33 + .30 * sin(a) + h; r = R_(z) + o; p = polar(a, r, z); p.y = p.y * 1.04 + YO(z); g.append(b.vt(p))
        G.append(g)
    for i in range(5):
        for j in range(n): k = (j + 1) % n; w = W_[i:i + 2]; a, c = j / n + .25, (j + 1) / n + .25; s_ = floor(a + 1e-6); a, c = a - s_, c - s_; b.fc([G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]], 'sash', [(a, w[0]), (min(1, c), w[0]), (min(1, c), w[1]), (a, w[1])])
    b.close(v0, f0)
def neck(b, P, r0, r1, rolls, names, n=14, per=4, cuts=None):
    # inflated rolls. names: the bones from bottom to top
    m = rolls * per; C_ = catmull(P, 12); D_ = [0]
    for a, c in zip(C_, C_[1:]): D_.append(D_[-1] + (c - a).length)
    def on_(s):
        s *= D_[-1]
        for i in range(len(D_) - 1):
            if s <= D_[i + 1] + 1e-9: return C_[i].lerp(C_[i + 1], (s - D_[i]) / (D_[i + 1] - D_[i]))
        return C_[-1]
    Q = [on_(i / m) for i in range(m + 1)]; r = [(r0 + (r1 - r0) * i / m) * (1 + .13 * (abs(sin(pi * i / per)) ** .7 - .5)) for i in range(m + 1)]; w = []; k = len(names)
    for i in range(m + 1):   # soft weights, two or three bones each
        t = i / m * k; d = {q: max(0, 1 - abs(t - q - .5) / 1.0) for q in range(k)}; e = sum(d.values()); w.append({names[q]: v / e for q, v in d.items() if v > .02})
    w[0] = {names[0]: 1}; w[-1] = {names[-1]: 1}
    for q in w: e = sum(q.values()); [q.__setitem__(x, v / e) for x, v in q.items()]
    b.tube(Q, r, 'roll', n, up=X, ws=w, uv=lambda u, v: (u, .5 + .47 * abs(((v * rolls) % 1) * 2 - 1)))
def head(b, c, k, hd, jaw, lids, fine=True):
    # flamingo profile in swimming goggles, with the crown and white feathers of a swan princess. Units of the parent's head, looks along -Y
    n = 20 if fine else 14
    with b.at(c, (0, 0, 0), k):
        b.bone = hd; b.ball((0, .008, .004), (.118, .138, .120), 'body', n, 12 if fine else 8, uv=lambda u, v: (.30 + .40 * u, .52 + .40 * v), phase=n / 2)
        for s in (-1, 1): b.ball((s * .088, -.062, -.045), (.040, .045, .034), 'coral', 8, 5)
        # bill: pale, a hooked black tip, and lipstick
        b.tube([(0, -.085, .000), (0, -.150, .006), (0, -.212, -.010), (0, -.252, -.040), (0, -.284, -.088), (0, -.293, -.138), (0, -.282, -.188), (0, -.279, -.196)], [(.078, .062), (.070, .056), (.062, .050), (.056, .046), (.048, .042), (.032, .029), (.009, .009), 0], ['cream'] * 3 + ['ink'] * 5, 16, up=Z, sm=2 if fine else 0)
        for s in (-1, 1): b.ball((s * .024, -.196, .036), (.007, .014, .006), 'maroon', 6, 4)
        b.bone = jaw; b.tube([(0, -.085, -.050), (0, -.155, -.056), (0, -.215, -.082), (0, -.252, -.130)], [(.064, .026), (.058, .024), (.044, .022), (.014, .012)], 'red', 12, up=Z, sm=2 if fine else 0, ends=True)
        for s in (-1, 1):
            e = V((s * .072, -.070, .050)); d = V((s * .60, -1, .10)).normalized(); b.bone = hd
            b.ring((0, 0, 0), (.070, .074), .018, 'aqua', 18 if fine else 12, 6, M=aim(e + d * .008, d)); b.eye(e, (.066, .070), d, look=(-.12 * s, -.04), art='eye', n=18 if fine else 12, flat=.66, rim=None)
            b.bone = lids; b.lid(e + d * .003, (.0655, .069), d, Z, 'lid', .44, roll=-13 * s, flat=.72, n=14 if fine else 10)
            b.bone = hd
            # lashes sweep out of the goggles
            for i in range(3 if fine else 2): q = e + V((s * (.052 + .012 * i), -.020 + .016 * i, .052 - .024 * i)); b.tube([q - V((s * .020, -.018, .014)), q + V((s * .030, -.026, .022 - .004 * i)), q + V((s * .066, -.022, .052 - .012 * i))], [.0085, .0075, 0], 'lash', 5)
            b.tube([(s * .020, -.126, .130 + .010 * (s > 0)), (s * .062, -.112, .150 + .014 * (s > 0)), (s * .112, -.066, .134 + .010 * (s > 0))], [(.005, .007), (.009, .012), (.003, .003)], 'lash', 6, sm=2 if fine else 0, ends=True)
            b.tube([(s * .128, -.035, .050), (s * .128, .040, .045), (s * .092, .112, .040), (0, .148, .038)], (.013, .007), 'aqua', 6, up=Z, sm=2 if fine else 0)
            # swan feathers over the ears
            for i, (l, a) in enumerate(((.150, 58), (.170, 26), (.140, -8))):
                M = Matrix.Translation((s * .112, .015 + .010 * i, .052 - .020 * i)) @ frame(V((0, cos(radians(a)), sin(radians(a)))), V((0, -sin(radians(a)), cos(radians(a)))), X * 1.0) @ rot('Y', -s * 20)
                with b.on(M): b.tube([(0, 0, 0), (l * .35, .008, 0), (l * .75, .010, 0), (l, .024, 0)], [(.012, .010), (.036, .012), (.032, .010), (.004, .004)], 'plume', 7, up=Z, sm=2 if fine else 0)
        # crown
        with b.at((0, .012, .108), (-6, 0, 0)):
            b.lathe([(.062, 0), (.066, .006), (.064, .020), (.056, .020)], 'gold', 16 if fine else 10, cap=False); m = 7
            for i in range(m): a = tau * i / m; q = .062; b.tube([polar(a, q, .012), polar(a, q * 1.12, .044 + .014 * (i == 0)), polar(a, q * 1.26, .074 + .030 * (i == 0))], [(.019, .006), (.012, .006), (.003, .003)], 'gold', 5, up=polar(a, 1, 0)); b.ball(polar(a, q * 1.28, .080 + .030 * (i == 0)), .0105, 'pearl', 6, 4)
            b.ball(polar(0, .070, .024), (.013, .008, .016), 'gem', 8, 5)
def wing(b, s, n1, n2, S0, E0, H0, k=1, fine=True):
    # an arm of a pool toy with long feather fingers, carried like a real dancer's
    S0, E0, H0 = V(S0), V(E0), V(H0); mid = {n1: .5, n2: .5} if n1 != n2 else {n1: 1}
    b.tube([S0, S0.lerp(E0, .55), E0, E0.lerp(H0, .6), H0], [(.20 * k, .15 * k), (.21 * k, .13 * k), (.19 * k, .11 * k), (.17 * k, .09 * k), (.12 * k, .06 * k)], 'pink', 10, up=Z, ends=True, ws=[n1, n1, mid, n2, n2]); o = (H0 - E0).normalized()
    for i, (a, l, c) in enumerate(((-34, .62, 'pinkdk'), (-14, .78, 'pink'), (6, .86, 'pinklt'), (26, .72, 'plume'))):
        b.bone = n2; d = (Matrix.Rotation(radians(-a * s), 3, 'Z') @ o); p = E0.lerp(H0, .72) + V((0, .05 * k * i, 0)); b.tube([p, p + d * l * .45 * k + Z * .02 * k, p + d * l * .85 * k + Z * .07 * k, p + d * l * k + Z * .13 * k], [(.10 * k, .035 * k), (.155 * k, .045 * k), (.125 * k, .035 * k), (.012 * k, .01 * k)], c, 6, up=Z, sm=2 if fine else 0)
    b.bone = n1; p, q = S0.lerp(E0, .38), S0.lerp(E0, .92); b.tube([p, q], [(.25 * k, .205 * k), (.235 * k, .19 * k)], 'orange', 12, up=Z, ends=True); b.ring((0, 0, 0), (.245 * k, .212 * k), .028 * k, 'yellow', 14, 5, M=aim(p.lerp(q, .5), q - p, up=Z) @ T(r=(0, 0, 90)) @ T(r=(0, 0, -90)))
def pointe(b, M, up=1.0):
    # ballet shoe standing on its toe, with crossed ribbons up to `up`
    with b.on(M):
        b.lathe([(0, 0), (.075, .0), (.098, .03), (.122, .14), (.150, .30), (.158, .42), (.140, .53), (.118, .58)], ['satindk', 'satindk', 'satin', 'satin', 'satin', 'satin', 'satin'], 14)
        for s in (-1, 1): b.tube([(s * (.128 + .012 * sin(pi * t)) * cos(pi * 1.6 * t + .2), -.135 * sin(pi * 1.6 * t + .2) - .0, .50 + .36 * t) for t in [i / 9 for i in range(10)]], (.030, .010), 'satindk', 4, up=Z)
        bow(b, T((0, .15, .86), (0, 0, 180)), .17)

# ------------------------------------------------------------------ the dancer. Saws reach 2.9 m, 5.6 m to the crown, toe on the ground
HIP, KNEE, TUTU, FISH = 1.92, 1.12, 2.26, 6
JN = [V((0, -.04, 3.34)), V((0, -.24, 3.62)), V((0, -.20, 3.94)), V((0, .08, 4.22)), V((0, .13, 4.52))]; HEAD = V((0, -.06, 4.84)); HK = 3.55
PASSE = (V((-.22, -.03, HIP - .02)), V((-.96, -.42, 1.50)), V((-.20, -.14, 1.18)))
WINGS = {'L': (V((.48, -.04, 3.00)), V((1.12, -.20, 3.10)), V((1.62, -.42, 3.38)))}; WINGS['R'] = tuple(V((-p.x, p.y, p.z)) for p in WINGS['L'])
BONES = {'root': ((0, 0, 0), None), 'hips': ((0, 0, HIP), 'root'), 'leg_2': ((0, 0, HIP), 'hips'), 'leg_1': ((0, 0, KNEE), 'leg_2'), 'thigh': (PASSE[0], 'hips'), 'shin': (PASSE[1], 'thigh'), 'torso': ((0, 0, 2.20), 'hips'), 'tail': ((0, .52, 2.65), 'torso'),
         **{'neck_%d' % (i + 1): (JN[i], 'neck_%d' % i if i else 'torso') for i in range(4)}, 'head': (JN[4], 'neck_4'), 'jaw': (HEAD + V((0, -.085, -.050)) * HK, 'head'), 'lids': (HEAD + V((0, -.07, .05)) * HK, 'head'),
         'wing_L1': (WINGS['L'][0], 'torso'), 'wing_L2': (WINGS['L'][1], 'wing_L1'), 'wing_R1': (WINGS['R'][0], 'torso'), 'wing_R2': (WINGS['R'][1], 'wing_R1'), 'tutu': ((0, 0, TUTU), 'hips'), **{'fish_%d' % (i + 1): (polar(tau * i / FISH, .56, TUTU + .14), 'tutu') for i in range(FISH)}, 'streaks': ((0, 0, TUTU + .14), 'tutu')}
def ballerina():
    root = empty('SawBallerina'); rig = armature('SawBallerina_Rig', bone_table(BONES), root); b = B()
    # standing leg on the very tip of the toe
    b.bone = 'leg_1'; pointe(b, I4)
    b.lathe([(.095, .52), (.118, .63), (.098, .74), (.118, .85), (.098, .96), (.108, 1.06)], 'weld', 12); b.ball((0, 0, KNEE), (.152, .152, .135), 'weld', 12, 7)
    b.bone = 'leg_2'; b.lathe([(.105, 1.18), (.128, 1.30), (.106, 1.42), (.134, 1.54), (.114, 1.66), (.150, 1.80), (.17, 1.95)], 'weld', 12)
    # the other one in passé
    h, k, f = PASSE; b.bone = 'thigh'; b.tube([h, h.lerp(k, .3), h.lerp(k, .65), k], [.17, .150, .135, .125], 'weld', 10, ends=True); b.ball(k, .150, 'weld', 10, 6)
    b.bone = 'shin'; b.tube([k, k.lerp(f, .35), k.lerp(f, .7), f], [.12, .115, .105, .10], 'weld', 10); d = (f - k).normalized(); pointe(b, aim(k.lerp(f, .62) + d * .60, -d, up=-Y))
    # body, sash, tail, valve and a plaster from an earlier career
    b.bone = 'torso'; b.on(T((0, 0, .40))); rows = torso(b); sash(b, rows)
    b.lathe([(.075, 0), (.075, .05), (.048, .06), (.048, .13), (0, .135)], 'white', 12, aim((.0, .55, 2.66), (0, 1, .35))); b.tube([(.05, .66, 2.70), (.16, .70, 2.62), (.21, .67, 2.50)], .014, 'white', 5); b.ball((.215, .665, 2.47), (.045, .045, .03), 'white', 8, 4)
    bow(b, T((0, .64, 2.24), (-10, 0, 180)), .46, 'teal', 'teal'); b.bone = 'tail'
    for x, l, c, z in ((0, .85, 'pinkdk', 0), (-.20, .70, 'pink', -.02), (.20, .70, 'pink', -.02), (0, .52, 'plume', .12)): b.tube([(x * .6, .48, 2.22 + z), (x * 1.0, .48 + l * .45, 2.40 + z), (x * 1.5, .48 + l * .80, 2.68 + z), (x * 1.7, .48 + l * .92, 2.95 + z)], [(.13, .08), (.18, .085), (.14, .06), (.015, .012)], c, 8, up=Z, ends=True)
    b.M = b.stack.pop(); neck(b, [(0, -.03, 3.24)] + JN[1:] + [HEAD + V((0, .02, -.10))], .225, .150, 9, ['torso', 'neck_1', 'neck_2', 'neck_3', 'neck_4', 'head']); b.bone = 'torso'
    b.on(T((0, 0, .40))); b.ring((0, 0, 0), (.252, .252), .055, 'plume', 16, 5, M=T((0, -.05, 2.99), (8, 0, 0))); b.M = b.stack.pop()
    head(b, HEAD, HK, 'head', 'jaw', 'lids')
    for s, n in ((1, 'L'), (-1, 'R')): wing(b, s, 'wing_%s1' % n, 'wing_%s2' % n, *WINGS[n])
    # tutu: three stiff layers of net, a gold belt, and the part that does the work
    b.bone = 'tutu'
    tulle(b, TUTU + .02, TUTU + .00, .46, 1.66, 10, .055, 'tulle', 'plume', 60); tulle(b, TUTU - .05, TUTU - .14, .46, 1.50, 8, .055, 'tuluf', 'satin', 48, 1, l=1); tulle(b, TUTU - .10, TUTU - .30, .40, 1.22, 7, .055, 'tuluf', 'satin', 42, 2, l=1)
    b.lathe([(.50, TUTU + .10), (.62, TUTU + .11), (.665, TUTU + .17), (.675, TUTU + .24), (.58, TUTU + .28)], ['navy', 'gold', 'gold', 'navy'], 26, cap=False)
    for i in range(FISH):
        a = tau * i / FISH; b.bone = 'fish_%d' % (i + 1); M = spoke(a, .56, TUTU + .16); b.box((.20, .20, .17), 'navy', .035, M @ T((.05, 0, 0)), 1); b.ball((M @ V((.05, .0, .095))), (.05, .05, .03), 'gold', 8, 4); sawfish(b, M @ T((.02, 0, .05)), 1.24, 1.08, 6)
    b.bone = 'streaks'; b.mat = 'glow'
    for i in range(3):   # wind torn off the blades, trailing them
        P, q = [], []
        for j in range(9): t = j / 8; P.append(polar(tau * i / 3 + radians(-7 - 46 * t), 2.86 - .12 * t - (.50 if i == 1 else 0), TUTU + .20 + .06 * sin(3 * t))); w = sin(pi * (.06 + .94 * t)) ** .8 * (1 - .6 * t); q.append((.010 + .15 * w, .004 + .012 * w))
        q[-1] = (0, 0); b.tube(P, q, 'streak', 5, up=Z)
    b.mat = 'paint'; b.make('SawBallerina_Mesh', rig=rig, sharp=52); return root, rig

def carry(D, dz, turn, head_, sway, bend=0, nod=0, arms=(0, 0), fold=0, beak=0, blink=0, lean=0, tutu=None, tilt=(0, 0), flap=0, fw=0, leg=1, side=0):
    # one pose. turn: body, head_: where she looks, both in degrees about Z. The neck shares out the difference like a wrung towel
    up_ = Z * dz; S = rot('Z', turn); H_ = Matrix.Translation(up_) @ at((0, 0, HIP), S @ rot('Y', side)); D['hips'] = H_; D['leg_2'] = H_ @ at((0, 0, HIP), scl(1 + .25 * (1 - leg), 1 + .25 * (1 - leg), leg)); D['leg_1'] = Matrix.Translation(Z * (dz + (HIP - KNEE) * (1 - leg))) @ at((0, 0, KNEE), S @ scl(1 + .25 * (1 - leg), 1 + .25 * (1 - leg), leg)) if side == 0 else D['leg_2']
    B_ = H_ @ at((0, 0, 2.20), rot('X', lean) @ rot('Y', sway)); D['torso'] = B_; D['tail'] = B_ @ at(BONES['tail'][0], rot('X', 10 * sin(radians(turn * 2)) + nod * .3)); tw = (head_ - turn) / 5; N = B_
    for i in range(4): N = N @ at(JN[i], rot('Z', tw) @ rot('X', bend * (1, .6, -.5, -1)[i]) @ rot('Y', -sway * .45)); D['neck_%d' % (i + 1)] = N
    N = N @ at(JN[4], rot('Z', tw) @ rot('X', nod - lean * .5)); D['head'] = N; D['jaw'] = N @ at(BONES['jaw'][0], rot('X', beak)); D['lids'] = N @ at(BONES['lids'][0], rot('X', blink))
    for s, n in ((1, 'L'), (-1, 'R')):
        up1, fwd = arms if not isinstance(arms[0], tuple) else arms[0 if s > 0 else 1]; W_ = B_ @ at(WINGS[n][0], rot('Y', -s * up1) @ rot('Z', -s * fwd)); D['wing_%s1' % n] = W_; D['wing_%s2' % n] = W_ @ at(WINGS[n][1], rot('Y', -s * fold) @ rot('Z', -s * fold * .3))
    U = Matrix.Translation(up_) @ at((0, 0, TUTU), rot('X', tilt[0]) @ rot('Y', tilt[1]) @ rot('Z', turn if tutu is None else tutu)); D['tutu'] = U; D['streaks'] = U @ at(BONES['streaks'][0], ev(1))
    for i in range(FISH): a = tau * i / FISH; D['fish_%d' % (i + 1)] = U @ at(BONES['fish_%d' % (i + 1)][0], Matrix.Rotation(radians(flap * sin(fw + 2 * a) - .0), 4, polar(a + pi / 2, 1, 0)))
    return D
def spot(t, a=.36, e=.67):   # a dancer keeps her eyes on the audience and whips her head round at the last moment
    return 360 * (floor(t) + smoothstep(a, e, t % 1))
def pirouette(f, N=24):
    t = (f - 1) / N; a = tau * t; D = {'root': I4}
    return carry(D, .05 * (1 - cos(2 * a)) * .5, 360 * t, spot(t), 3 * sin(a), 5 * sin(2 * a), -4 + 3 * sin(2 * a), (8 + 7 * sin(a), 6), 10 + 6 * cos(a), beak=5 + 4 * sin(2 * a), blink=2 * sin(a), tilt=(9 * cos(a), 9 * sin(a)), flap=6, fw=a * 2)
def leap(f, N=32):
    # grand jeté with a full turn: both legs fly out, wings up, and down again on the toe
    t = (f - 1) / N; a = tau * t; j = smoothstep(.10, .24, t) * (1 - smoothstep(.74, .88, t)); u = max(0, min(1, (t - .12) / .72)); dz = 7.6 * u * (1 - u); q = keys(t, [(0, 0), (.09, 1), (.15, 0), (.84, 0), (.91, 1), (1, 0)]); D = {'root': I4}; go = 360 * smoothstep(.06, .94, t)
    carry(D, dz - .30 * q, go, spot(smoothstep(.06, .94, t) if t < 1 else 1), 0, 8 * j - 12 * q, -14 * j + 8 * q, (8 + 30 * j - 14 * q, 6 - 16 * j), 10 + 4 * j, beak=5 + 22 * j, blink=-18 * j, lean=6 * q - 8 * j, tilt=(6 * j, 0), flap=6 + 7 * j, fw=a * 2, leg=1 - .32 * q)
    if j > 0: H_ = D['hips']; D['leg_2'] = H_ @ at((0, 0, HIP), rot('Y', -74 * j)) if q == 0 else D['leg_2']; D['leg_1'] = D['leg_2'] if q == 0 else D['leg_1']; D['thigh'] = H_ @ at(PASSE[0], rot('Y', 34 * j) @ rot('Z', 8 * j)); D['shin'] = D['thigh'] @ at(PASSE[1], rot('Z', -150 * j) @ rot('Y', 18 * j))
    return D
def curtsy(f, N=48):
    # for the ones between camera and car: folded low, tutu still running. 3 m to the crown
    t = (f - 1) / N; a = tau * t; s = sin(a); D = {'root': I4}
    return carry(D, -.95 + .05 * sin(2 * a), 0, 10 * s, 2 * s, 34 + 3 * s, 10 + 6 * sin(2 * a), (-16 + 6 * s, -34), -14 + 6 * s, beak=4, blink=20 + 8 * s, lean=58, tutu=720 * t, tilt=(4 * sin(a), 3 * cos(a)), flap=5, fw=a * 3, leg=.473)
def change(f, out):
    t = f - 1; D = {'root': I4}
    if not out:
        # lies there like a towel, then the pump: leg, body, neck, and the tutu snaps open
        lg = keys(t, [(0, .03), (6, .10), (11, 1.12), (14, .96), (17, 1)]); bo = keys(t, [(0, .10), (7, .16), (13, 1.16), (17, .95), (20, 1)]); nk = keys(t, [(0, .04), (12, .06), (18, 1.18), (22, .94), (25, 1)]); tu = keys(t, [(0, .02), (15, .03), (20, 1.22), (23, .93), (26, 1)]); tn = -540 * (1 - keys(t, [(12, 0), (30, 1)])) if t < 30 else 0; tn = -(30 - t) ** 2 / 18 * 15 if t > 12 else -270
        carry(D, 0, tn, 0 if tn > -120 else tn + 120, 0, 26 * max(0, 1 - nk), 0, (8 - 70 * max(0, 1 - nk), 6), 10, beak=5 + 24 * max(0, nk - 1), flap=6 * tu); low = Matrix.Translation(Z * (-HIP * (1 - lg)))
        for n in list(D):
            if n in ('root',): continue
            k = lg if n in ('leg_1', 'leg_2') else tu if n in ('tutu', 'streaks') or n[:4] == 'fish' else bo
            if n in ('leg_1', 'leg_2'): D[n] = scl(1, 1, lg) @ D[n]
            else: c = (0, 0, TUTU) if k is tu else (0, 0, HIP); D[n] = low @ at(c, ev(k)) @ D[n]
        T0 = low @ at((0, 0, HIP), ev(bo))
        for n in ('neck_1', 'neck_2', 'neck_3', 'neck_4', 'head', 'jaw', 'lids'): D[n] = T0 @ at(JN[0], ev(nk)) @ T0.inverted() @ D[n]
        D['thigh'] = low @ at((0, 0, HIP), ev(bo)) @ rot('Z', tn); D['shin'] = D['thigh']; return D
    # a last bow, then the plug comes out: she whizzes off like a balloon and leaves the tutu spinning on its own
    c = keys(t, [(0, 0), (9, 1), (12, .8)]); carry(D, -.38 * c, 0, 0, 0, 20 * c, 6 * c, (8 - 20 * c, 6 - 26 * c), 10 - 20 * c, beak=5 + 30 * (t > 10), blink=10 * c - 40 * (t > 10), lean=30 * c, tutu=15 * t + (4 * max(0, t - 10) ** 1.35), flap=6, fw=t * .6, leg=1 - .38 * c / 1.52 * 1.52 / HIP)
    if t > 10:
        u = min(1, (t - 10) / 18); k = keys(t, [(10, 1), (12, 1.10), (16, .80), (28, .004)]); w = tau * (2.1 * u ** .8); p = V((1.9 * sin(w) * u ** .5, -1.6 * (1 - cos(w)) * u ** .5 * .8, 8.2 * u ** .85 + .5 * sin(2.5 * w))); M = Matrix.Translation(p) @ at((0, 0, 2.4), rot('Z', 500 * u) @ rot('Y', 150 * sin(w * .9)) @ rot('X', 80 * sin(w * 1.3)) @ ev(k))
        for n in list(D):
            if n != 'root' and n not in ('tutu', 'streaks') and n[:4] != 'fish': D[n] = M @ D[n]
        for n in ('thigh', 'shin'): D[n] = D['hips']
        z = keys(t, [(10, 0), (14, .55), (22, -1.62), (30, -1.62)]); s = keys(t, [(0, 1), (24, 1), (30, .004)]); G = at((0, 0, TUTU), ev(s), (0, 0, z))
        for n in ['tutu', 'streaks'] + ['fish_%d' % (i + 1) for i in range(FISH)]: D[n] = G @ D[n]
    return D
def saw_ballerina():
    root, rig = ballerina(); mv = lambda fn: (lambda f: move(rig, fn(f)))
    clip(rig, 'Ballerina_Pirouette', 25, mv(pirouette), 1); clip(rig, 'Ballerina_Leap', 33, mv(leap), 1); clip(rig, 'Ballerina_Curtsy', 49, mv(curtsy), 1); clip(rig, 'Ballerina_Appear', 31, mv(lambda f: change(f, False)), 1); clip(rig, 'Ballerina_Vanish', 31, mv(lambda f: change(f, True)), 1); rest(rig); return root

# ------------------------------------------------------------------ car part: a kitchen blender that thinks it is a music box. Same footprint as the inflatable flamingo it replaces
CB = {'root': ((0, 0, 0), None), 'base': ((0, 0, .03), 'root'), 'key': ((.225, 0, .165), 'base'), 'dial': ((0, -.205, .195), 'base'), 'shake': ((0, 0, .40), 'base'), 'dancer': ((0, 0, .46), 'base'), 'tutu': ((0, 0, .745), 'dancer'), 'neck': ((0, -.005, .915), 'dancer'), 'head': ((0, -.01, 1.005), 'neck'), 'jaw': ((0, -.065, 1.05), 'head'), 'lids': ((0, -.05, 1.09), 'head'), 'wing_L': ((.075, 0, .865), 'dancer'), 'wing_R': ((-.075, 0, .865), 'dancer')}
def music_blender():
    root = empty('MusicBlender'); root['socket'] = 'flat'; rig = armature('MusicBlender_Rig', {n: (h, V(h) + Z * .06, p) for n, (h, p) in CB.items()}, root); b = B(); b.bone = 'root'
    b.box((.56, .46, .030), 'navy', .010, T((0, 0, .015))); [b.ball((x, y, .031), .017, 'gold', 6, 3) for x in (-.24, .24) for y in (-.19, .19)]
    b.bone = 'base'; sq = lambda z, x, y: ((0, 0, z), X * x, Y * y)
    b.loft([sq(.030, .200, .170), sq(.036, .222, .190), sq(.060, .226, .194), sq(.066, .222, .190)], 'chrome', 24, k=.62); b.loft([sq(.062, .214, .182), sq(.075, .222, .190), sq(.16, .212, .182), sq(.235, .182, .160), sq(.262, .160, .146), sq(.270, .140, .130)], 'pastel', 24, k=.66)
    b.lathe([(.135, .262), (.150, .268), (.152, .288), (.142, .300), (.120, .302)], ['chrome', 'chrome', 'pasteldk', 'pasteldk'], 22)
    b.prism([(-.150, -.034), (.150, -.034), (.150, .034), (-.150, .034)], .014, 'brand', 'gold', .004, FRONT((0, -.192, .098)) @ T(r=(-3, 0, 0)), art=('brand', -.15, -.034, .15, .034))
    for s in (-1, 1): b.lathe([(.019, 0), (.022, .006), (.020, .018), (0, .022)], 'yellow' if s < 0 else 'coral', 10, aim((s * .110, -.166, .190), (s * .22, -1, .22)))
    b.lathe([(.060, 0), (.063, .008), (.058, .014)], 'gold', 20, aim((0, -.170, .200), (0, -1, .20)), cap=False); b.disc((0, -.1835, .2028), (0, -1, .20), .058, 'dial', 20)
    b.bone = 'dial'; b.box((.012, .062, .014), 'red', .004, aim((0, -.194, .205), (0, -1, .20)), 1); b.ball((0, -.196, .205), .012, 'gold', 8, 4)
    # the key of a music box
    b.bone = 'key'; b.tube([(.200, 0, .165), (.272, 0, .165)], .014, 'brass', 8); [b.ring((0, 0, 0), (.036, .026), .010, 'brass', 12, 5, M=frame(Y, Z, X, (.285, s * .038, .165))) for s in (-1, 1)]
    # jug: glass with a handle and measuring marks, half full of something pink
    b.bone = 'base'
    b.mat = 'glass'; b.lathe([(.132, .302), (.146, .345), (.170, .50), (.192, .660), (.200, .668), (.190, .672)], 'glass', 26, cap=False); b.mat = 'paint'
    b.ring((0, 0, .668), .196, .009, 'white', 26, 5); b.tube([(-.186, 0, .630), (-.262, 0, .632), (-.290, 0, .560), (-.272, 0, .440), (-.215, 0, .390), (-.150, 0, .385)], (.020, .016), 'pastel', 8, up=Y, sm=3)
    for i in range(5): z = .37 + .055 * i; r = .134 + (.192 - .134) * (z - .302) / .358 + .003; a0, w = radians(38), .16 if i % 2 else .26; b.tube([polar(a0 + w * q, r, z) for q in (-1, 0, 1)], (.0045, .003), 'white', 4, up=Z)
    for a, w, z0, z1 in ((-46, .030, .50, .645), (-30, .012, .40, .640), (150, .026, .42, .640)): rj = lambda z: .134 + .058 * (z - .302) / .358 + .002; b.tube([polar(radians(a), rj(z), z) for z in (z0, (z0 + z1) / 2, z1)], [(w * .5, .0015), (w, .002), (w * .5, .0015)], 'white', 5, up=polar(radians(a), 1, 0), ends=True)
    b.bone = 'shake'; b.lathe([(.120, .306), (.135, .345), (.152, .455), (.150, .462)], 'shake', 22, cap=False); b.disc((0, 0, .456), Z, .153, 'swirl', 22, bulge=.022)
    q_ = random.Random(3); [b.ball(polar(q_.uniform(0, tau), q_.uniform(.08, .135), .462), q_.uniform(.012, .024), 'plume', 7, 4) for _ in range(9)]; b.bone = 'base'
    b.tube([(.075, .06, .44), (.135, .115, .70), (.150, .130, .765)], .011, 'plume', 7); [b.tube([V((.075, .06, .44)).lerp(V((.135, .115, .70)), t), V((.075, .06, .44)).lerp(V((.135, .115, .70)), t + .09)], .0118, 'coral', 7) for t in (.15, .42, .69, .90)]; b.tube([(.150, .130, .765), (.190, .165, .785)], .011, 'coral', 7, ends=True)
    # the dancer, on her toe in the smoothie. Tutu above the rim, face towards the player
    s = .172; O_ = T((0, 0, .745 - TUTU * s), s=s); b.bone = 'dancer'
    with b.on(O_): b.lathe([(.12, .20), (.150, .34), (.150, .50), (.118, .58), (.135, .74), (.120, .92), (.155, .98), (.120, 1.05), (.150, 1.25), (.17, 1.50)], ['satin'] * 3 + ['pinkdk'] * 6, 9); sash(b, torso(b, 16), 20); [b.tube([(x * .6, .48, 2.22), (x, .85, 2.42), (x * 1.5, 1.12, 2.85)], [(.13, .08), (.18, .08), (.02, .015)], c, 6, up=Z, ends=True) for x, c in ((0, 'pinkdk'), (-.2, 'pink'), (.2, 'pink'))]
    neck(b, [(0, -.004, .895), (0, -.030, .935), (0, -.004, .985), (0, -.008, 1.04)], .046, .036, 4, ['dancer', 'neck', 'head'], 10, 3); head(b, (0, -.016, 1.085), .66, 'head', 'jaw', 'lids', fine=False)
    for k, n in ((1, 'L'), (-1, 'R')): wing(b, k, 'wing_' + n, 'wing_' + n, (k * .080, 0, .868), (k * .170, -.024, .885), (k * .225, -.050, .925), .150, fine=False)
    b.bone = 'tutu'; tulle(b, .748, .742, .078, .255, 10, .009, 'tulle', 'plume', 40, d=.0055, l=2); tulle(b, .738, .715, .078, .215, 9, .009, 'tuluf', 'satin', 36, 1, l=1, d=.005); b.lathe([(.090, .755), (.102, .758), (.102, .776), (.090, .780)], 'gold', 18, cap=False)
    for i in range(FISH): sawfish(b, spoke(tau * i / FISH, .092, .770), .165, .80, 4, fine=False)
    b.make('MusicBlender_Mesh', rig=rig, sharp=52); b = B()
    for x in (-.15, .15): b.tube([(x, -.12, -.013), (x, .40, -.013), (x, .545, -.020)], .024, 'steel', 8, ends=True); b.ring((0, 0, 0), .066, .020, 'chrome', 14, 6, M=frame(Y, Z, X, (x, .60, -.020)))
    b.make('MusicBlender_HitchArms', root)
    def play_(f, N, go):
        t = (f - 1) / N; a = tau * t; D = {'root': I4}; sh = .010 * go; bs = at((0, 0, .03), rot('Y', (1.6 * go + .3) * sin(a * (4 if go else 1))) @ rot('X', 1.2 * go * sin(a * 6)), (0, 0, sh * abs(sin(a * 4)))); D['base'] = bs
        D['key'] = bs @ at(CB['key'][0], rot('X', 360 * t)); D['dial'] = bs @ at((0, -.194, .205), Matrix.Rotation(radians(100 - 6 * sin(8 * a) if go else -100 + 3 * sin(a)), 4, V((0, -1, .20)).normalized())); D['shake'] = bs @ at((0, 0, .40), rot('Z', 720 * t if go else 360 * t) @ rot('X', 5 * go))
        th = 360 * t if go else 14 * sin(a); hd = th + max(-78, min(78, spot(t) - th)) if go else 26 * sin(a + .4); S = bs @ at((0, 0, .46), rot('Z', th), (0, 0, .012 * abs(sin(2 * a)) * (1 + go))); D['dancer'] = S; tw = (hd - th) / 2
        N_ = S @ at(CB['neck'][0], rot('Z', tw) @ rot('Y', 6 * sin(a)) @ rot('X', 4 * sin(2 * a))); D['neck'] = N_; N_ = N_ @ at(CB['head'][0], rot('Z', tw) @ rot('X', -4 + 5 * sin(2 * a + 1))); D['head'] = N_; D['jaw'] = N_ @ at(CB['jaw'][0], rot('X', 6 + 6 * sin(4 * a))); D['lids'] = N_ @ at(CB['lids'][0], rot('X', 14 * max(0, sin(a)) if not go else 0))
        for k, n in ((1, 'L'), (-1, 'R')): D['wing_' + n] = S @ at(CB['wing_' + n][0], rot('Y', -k * (10 + 12 * sin(a if not go else 2 * a))))
        D['tutu'] = S @ at((0, 0, .745), rot('Z', 0 if go else 10 * sin(a + .6)) @ rot('X', 3 * sin(2 * a)) @ rot('Y', 3 * cos(2 * a))); return D
    clip(rig, 'MusicBlender_Idle', 49, lambda f: move(rig, play_(f, 48, 0)), 2); clip(rig, 'MusicBlender_Blend', 25, lambda f: move(rig, play_(f, 24, 1)), 1); rest(rig); return root
LODS = {'SawBallerina_Mesh': (.30, .10), 'MusicBlender_Mesh': (.33, .16), 'MusicBlender_HitchArms': (.5, .25)}
KEEP = ('head', 'lids')
def build_flamingo_blender(layout=True):
    for n, fn, p in (('01 Saw ballerina', saw_ballerina, (0, 0, 0)), ('02 Music blender', music_blender, (6, 0, 0))):
        collection(n); r = fn()
        if layout: r.location = p
