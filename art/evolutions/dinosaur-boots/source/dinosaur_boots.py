# Dinosaur Boots, the evolved meteor landing: two giant yellow rubber boots stomp off by themselves. Both are left ones.
# Nobody is in them, as far as anyone can see. From high above, something in there looks back.
import os; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
SIGNS = ('left', 'also', 'eye'); KEEP = ()
OFF, ANKLE, TOP, BEND = 1.62, V((0, .50, 1.35)), V((0, .56, 2.95)), V((0, -.62, .30))     # half the distance between the boots, then the joints of one boot
SHAFT = [(.85, .98), (1.10, .90), (1.40, .84), (1.80, .88), (2.40, .96), (3.10, 1.03), (3.78, 1.08)]
def rad(z): return interp(SHAFT, max(SHAFT[0][0], min(SHAFT[-1][0], z)))
TOES = ((0, 1.0, 1.72, .60), (1, .74, 1.55, .50), (-1, .74, 1.55, .50))      # side, turn in radians, length, thickness

def shape(q):
    q.ball((0, .52, .92), (.98, .98, .88), 'boot', 20, 12); q.ball((0, -.25, .84), (.98, .95, .72), 'boot', 20, 12)
    for s, a, l, r in TOES:
        d = V((sin(a) * s, -cos(a) if s else -1, 0)); p = V((s * .22, -.12, .80)); q.tube([p, p + d * l * .55 - Z * .06, p + d * l - Z * .20], [r * 1.05, r * .94, r * .98], 'boot', 16, ends=True)
    q.loft([((0, .50 + .02 * z, z), X * r, Y * r) for z, r in SHAFT], 'boot', 28)
def boot(b, s, art, cache={}):
    x = OFF * s; n_ = 'LR'[s < 0]; B0 = V((x, 0, 0))
    if not cache: cache['m'] = melt(shape, .062, 2700, 7, .27)
    P, F = cache['m']; hit = tree(P, F)
    def w(p):
        u = smoothstep(1.02, 1.72, p.z); t = smoothstep(2.35, 3.60, p.z); f = smoothstep(-.35, -1.0, p.y) * (1 - u); g = {'foot_' + n_: 1 - u - f, 'toes_' + n_: f, 'shaft_' + n_: u * (1 - t), 'top_' + n_: u * t}; return {k: v for k, v in g.items() if v > .001}
    with b.at(B0):
        # a little thinner under the band, so that it can't show through in the lighter meshes
        for p in P:
            if 2.56 < p.z < 3.19: c = V((0, .50 + .02 * p.z, p.z)); p.xy = (c + (p - c) * .95).xy
        coat(b, P, F, lambda q, c, n: ('boot', [(.5 + .4 * sin(p.x * 2 + p.y), .06 + .88 * max(0, min(1, (p.z - .2) / 3.4))) for p in q]), w, lambda c, n: not (c.z > 3.45 and n.z > .5))
        # sole: follows the outline of the three toes, thick, with lugs. The bottom shows a paw when the boot lifts off
        N = 72; mid = V((0, -.20, 0)); R_ = [0] * N
        for p in P:
            if p.z < .85:
                v = p - mid; k = int((atan2(v.x, -v.y) % tau) / tau * N) % N; R_[k] = max(R_[k], V((v.x, v.y)).length)
        for _ in range(3): R_ = [max(R_[i], (R_[i - 1] + R_[(i + 1) % N]) / 2 if R_[i] == 0 else 0) for i in range(N)]
        for _ in range(2): R_ = [(R_[i - 1] + 2 * R_[i] + R_[(i + 1) % N]) / 4 for i in range(N)]
        def ring_(z, k, add, lug=0): return [mid + V((sin(tau * i / N), -cos(tau * i / N), 0)) * (R_[i] * k + add + (lug if (i // 2) % 2 else 0)) + Z * z for i in range(N)]
        def layers(L, sw):
            v0, f0 = len(b.v), len(b.f); G = [[b.vt(p, w(p)) for p in r] for r in L]
            for k in range(len(G) - 1):
                for i in range(N): b.fc([G[k][i], G[k][(i + 1) % N], G[k + 1][(i + 1) % N], G[k + 1][i]], sw)
            return v0, f0, G
        v0, f0, G = layers([ring_(.045, .0, .02), ring_(.045, .45, 0), ring_(.045, .92, 0), ring_(0, 1, -.06), ring_(0, 1, .06, .05), ring_(.17, 1, .08, .05), ring_(.20, 1, .10), ring_(.36, 1, .10), ring_(.40, 1, .04), ring_(.40, .55, 0), ring_(.40, 0, .01)], 'teal'); b.close(v0, f0)
        v0, f0, G = layers([ring_(.355, 1, .075), ring_(.36, 1, .125), ring_(.43, 1, .125), ring_(.45, 1, .06), ring_(.47, 1, -.04)], 'cream'); b.close(v0, f0)
        for s_, a, l, r in TOES:
            d = V((sin(a) * s_, -cos(a) if s_ else -1, 0)); c = V((s_ * .22, -.12, 0)) + d * l * .93; c.z = .03
            b.bone = 'toes_' + n_; b.lathe([(.36, .05), (.34, -.02), (0, -.02)], 'coral', 14, T((c.x, c.y, 0)), cap=False)
            # a claw on every toe, moulded in cream rubber
            t = V((s_ * .22, -.12, .60)) + d * (l + r * .72); b.tube([t - d * .28 + Z * .16, t + d * .10 + Z * .14, t + d * .36 - Z * .02, t + d * .52 - Z * .24], [(.24, .19), (.25, .21), (.17, .15), 0], 'claw', 10, up=Z, sm=2, ends=False)
        b.bone = 'foot_' + n_; b.lathe([(.62, .05), (.60, -.02), (0, -.02)], 'coral', 18, T((0, .45, 0)), cap=False)
        b.tube([(0, 1.36, .82), (0, 1.58, .80), (0, 1.76, .70), (0, 1.88, .54)], [(.20, .18), (.20, .18), (.13, .12), 0], 'claw', 10, up=Z, sm=2)
        # fins down the back, because these are dinosaur boots
        for z, h in ((1.06, .66), (1.60, .74), (2.10, .60)):
            y = .50 + .02 * z + rad(z) - .10; b.bone = w(V((0, y, z))); b.prism([(y - .06, z - h * .40), (y + h * .42, z - h * .26), (y + h * .84, z + h * .06), (y + h * 1.06, z + h * .58), (y + h * .50, z + h * .36), (y - .06, z + h * .36)], .20, 'coral', 'coral', .055, SIDE())
        # soft scales, thickest on the toes and the sides
        q = random.Random(5); got = []
        for i in range(900):
            a, z = q.uniform(0, tau), q.uniform(.75, 2.40); o = V((sin(a) * 4, -cos(a) * 4 + .3, z + (1.2 if z < 1.3 else 0))); h = hit.ray_cast(o, (V((sin(a) * .3, .3 - cos(a) * .5, z)) - o).normalized())
            if h[0] is None or h[0].z < .62 or h[0].z > 2.36 or (h[0].y > .9 and abs(h[0].x) < .45) or (h[0].z > 1.1 and h[0].z < 1.62 and h[0].y < .2): continue
            r = q.choice((.10, .13, .17))
            if any((h[0] - c).length < (r + e) * 1.45 for c, e in got): continue
            got.append((h[0], r)); b.bone = w(h[0]); b.lathe([(r, -.03), (r * .93, .022), (r * .55, .05), (0, .058)], 'bump', 9, aim(h[0], h[1]), cap=False)
            if len(got) == 34: break
        # rolls of rubber where the ankle bends
        for z, a0 in ((1.20, 62), (1.42, 54)):
            r = rad(z); b.bone = None; Q = [V((sin(radians(a)) * (r + .015), .50 + .02 * z - cos(radians(a)) * (r + .015), z + .16 * (a / a0) ** 2)) for a in range(-a0, a0 + 1, 9)]; b.tube(Q, [.01] + [(.075, .06)] * (len(Q) - 2) + [.01], 'boot', 7, sm=1, ws=[w(p) for p in Q], uv=lambda u, v: (.5, .42))
        # the band says which foot it is
        zs = (2.50, 2.75, 3.00, 3.25); b.bone = None; b.loft([((0, .50 + .02 * z, z), X * (rad(z) + .045), Y * (rad(z) + .045)) for z in zs], art, 40, False, ws=[w(V((0, 0, z))) for z in zs], uv=lambda u, v: (u, v), phase=20)
        # rolled rim, pull loops, and a dark inside
        b.bone = 'top_' + n_; c = (0, .575, 3.74); b.ring(c, 1.08, (.15, .19), 'coral', 36, 9)
        inward(b, [((0, .5 + .02 * z, z), X * r, Y * r) for z, r in ((3.80, .99), (3.40, .92), (2.9, .85))], 'inside', 28); b.bone = 'shaft_' + n_; inward(b, [((0, .5 + .02 * z, z), X * r, Y * r) for z, r in ((3.15, .855), (2.9, .84), (2.3, .78), (1.7, .72), (1.7, 0))], 'ink', 28)
        b.bone = 'top_' + n_
        for sd in (-1, 1):
            b.tube([V((sd * 1.10, .575 - .24, 3.30)), V((sd * 1.24, .575 - .25, 3.72)), V((sd * 1.27, .575 - .20, 4.16)), V((sd * 1.27, .575, 4.28)), V((sd * 1.27, .575 + .20, 4.16)), V((sd * 1.24, .575 + .25, 3.72)), V((sd * 1.10, .575 + .24, 3.30))], [(.10, .045)] * 7, 'teal', 8, up=X, sm=3)
        if s < 0:     # as far as anyone can see
            b.bone = 'eyes'
            for sd in (-1, 1):
                c = V((sd * .33, .62, 2.62)); b.mat = 'glow'; b.eye(c, (.27, .30), (sd * .05, -.30, 1), up=Y, art='eye', n=16, flat=.6, rim=None); b.mat = 'paint'
        b.bone = None
JOINTS = {'foot': V((0, .50, .35)), 'shaft': ANKLE, 'top': TOP, 'toes': BEND}
def boots():
    root = empty('DinoBoots'); bn = {'root': ((0, 0, 0), None)}
    for s, n in ((1, 'L'), (-1, 'R')): bn.update({'%s_%s' % (k, n): (p + X * OFF * s, 'root') for k, p in JOINTS.items()})
    bn['eyes'] = ((-OFF, .62, 2.62), 'root'); rig = armature('DinoBoots_Rig', bone_table(bn), root); b = B(); boot(b, 1, 'left'); boot(b, -1, 'also'); b.make('DinoBoots_Mesh', rig=rig, sharp=50)
    def leg(D, s, at_=(0, 0, 0), pitch=0, yaw=0, lean=0, roll=0, sq=1, wob=(0, 0), toe=0, pivot=.4, foot=0):
        # at_: where the boot stands. pitch: toes down. lean, roll: of the shaft. sq: squash. wob: the soft top. toe: bent up. pivot: what it tips over, along y
        n = 'LR'[s < 0]; H = {k: p + X * OFF * s for k, p in JOINTS.items()}; c = V((OFF * s, pivot, 0)); Fm = Matrix.Translation(V(at_)) @ about(V((OFF * s, 0, 0)), rot('Z', yaw)) @ about(c, rot('X', pitch) @ rot('Y', foot)); Fr = rot('Z', yaw) @ rot('X', pitch) @ rot('Y', foot); w = 1 / sqrt(sq)
        D['foot_' + n] = Fm; D['toes_' + n] = joint(H['toes'], Fm @ H['toes'], Fr @ rot('X', -toe)); Rs = rot('Z', yaw) @ rot('X', lean) @ rot('Y', roll); D['shaft_' + n] = joint(H['shaft'], Fm @ H['shaft'], Rs, scl(w, w, sq)); D['top_' + n] = joint(H['top'], D['shaft_' + n] @ H['top'], Rs @ rot('X', wob[0]) @ rot('Y', wob[1]), scl(w ** .7, w ** .7, sq ** .6))
        if s < 0: D['eyes'] = joint(bn['eyes'][0], D['shaft_R'] @ V(bn['eyes'][0]), Rs, scl(1, D.get('blink', 1), 1))
    def K(t, k): return keys(t, k)
    L_, N = 4.2, 36     # length of a step, frames of two steps
    def step(D, s, p):
        # one boot through the cycle. p = 0 is the hit. It stands for half of it, moving back exactly as fast as the root moves on
        p %= 1; y = -L_ / 2 + L_ * p / .5 if p <= .5 else L_ / 2 - L_ * smoothstep(.50, .97, p)
        z = K(p, [(0, 0), (.5, 0), (.60, .30), (.76, 1.75), (.86, 1.95)]) if p < .86 else 1.95 * (1 - ((p - .86) / .14) ** 2)
        pitch = K(p, [(0, -4), (.03, 0), (.40, 0), (.52, 16), (.62, 40), (.76, 8), (.88, -26), (.97, -12), (1, -4)]); toe = K(p, [(0, 0), (.38, 0), (.51, 20), (.60, 10), (.72, -8), (.88, 14), (1, 0)])
        lean = K(p, [(0, -13), (.06, -2), (.14, -9), (.45, 15), (.60, 34), (.76, 24), (.90, -20), (1, -13)]); sq = K(p, [(0, .92), (.045, .76), (.12, 1.10), (.19, .97), (.26, 1), (.5, 1), (.60, 1.06), (.86, 1.05), (1, .92)]); wo = K(p, [(0, 12), (.05, 16), (.13, -12), (.21, 7), (.30, -3), (.45, 0), (.60, -14), (.76, 8), (.90, 14), (1, 12)])
        leg(D, s, (-.10 * s * (z > 0) * min(1, z), y, z), pitch, 0, lean, K(p, [(0, 0), (.05, 3 * s), (.14, -3 * s), (.25, 0), (1, 0)]), sq, (wo, 0), toe, -.9 if .4 < p < .72 else .9)
    def walk(f):
        t = (f - 1) / N; D = {'root': I4, 'blink': K((f - 1) % N, [(24, 1), (26, .08), (28, 1)])}; step(D, 1, t); step(D, -1, t + .5); D.pop('blink'); return D
    clip(rig, 'Boots_Walk', N + 1, lambda f: move(rig, walk(f)), 1)
    def drop(f):
        # they fall out of the sky, thud, thud. A moment to think, then the left one takes the first step. Ends on frame 1 of the walk
        t = f - 1; D = {'root': I4, 'blink': K(t, [(17, 1), (19, .08), (21, 1)])}; y = L_ / 2
        for s, h in ((1, 7), (-1, 11)):
            z = 11 * max(0, 1 - (t / h) ** 1.6) if t < h else 0; u = t - h
            sq = K(u, [(-7, 1.12), (0, 1.08), (2, .62), (5, 1.16), (8, .93), (11, 1.02), (14, 1)]); wo = K(u, [(-7, -16), (0, -14), (2, 20), (5, -16), (8, 9), (11, -4), (14, 0)]); ro = K(u, [(-7, 7 * s), (0, 4 * s), (2, -5 * s), (6, 4 * s), (10, 0)])
            if s > 0 and t >= 24:
                p = .5 + .5 * (t - 24) / 14; step(D, s, p if t < 38 else 0); continue
            leg(D, s, (0, y, z), K(u, [(-7, 14), (0, 0)]), K(t, [(0, 9 * s), (h, 0)]), 0 if s > 0 else K(t, [(24, 0), (38, 0)]), ro, sq, (wo, 0), K(u, [(-7, -10), (0, 0), (10, 0), (12, 26), (14, 0), (16, 26), (18, 0)]) if s > 0 else K(u, [(-7, -10), (0, 0)]))
        if t >= 24:     # the right one leans along until it matches the walk
            E = {'root': I4}; step(E, -1, .5); k = smoothstep(24, 38, t)
            for n in ('foot_R', 'toes_R', 'shaft_R', 'top_R', 'eyes'):
                A, B_ = D[n], E[n]; D[n] = Matrix.LocRotScale(A.to_translation().lerp(B_.to_translation(), k), A.to_quaternion().slerp(B_.to_quaternion(), k), A.to_scale().lerp(B_.to_scale(), k))
        D.pop('blink'); return D
    clip(rig, 'Boots_Drop', 39, lambda f: move(rig, drop(f)), 1)
    def leave(f):
        # starts on frame 1 of the walk. The right one catches up, they click their heels twice and jump home
        t = f - 1; D = {'root': I4, 'blink': 1}; y = -L_ / 2; up = K(t, [(14, 0), (17, .9), (20, 0), (22, 0), (25, .9), (28, 0)]); go = 0 if t < 35 else 17 * ((t - 35) / 13) ** 1.5; cl = max(K(t, [(14, 0), (17, 1), (20, 0)]), K(t, [(22, 0), (25, 1), (28, 0)]))
        sq = K(t, [(0, .92), (2, .76), (5, 1.10), (8, 1), (13, .86), (17, 1.08), (20, .82), (22, .90), (25, 1.08), (28, .82), (30, .72), (34, .60), (37, 1.35), (42, 1.18), (48, 1.1)])
        for s in (1, -1):
            if s < 0 and t < 11: step(D, s, .5 + .5 * t / 11 if t else .5); continue
            u = 1 if s < 0 else smoothstep(0, 9, t); w0 = K(t - (11 if s < 0 else 0), [(0, 12), (2, 16), (5, -12), (8, 6), (11, 0)])
            leg(D, s, (-s * .52 * cl, y, up + go), K(t, [(36, 0), (44, 24)]) if t > 36 else 0, s * 34 * cl, (-13 * (1 - u) if s > 0 else 0) + K(t, [(28, 0), (34, 10), (38, 0)]), s * 12 * cl, sq if s > 0 or t > 13 else K(t - 11, [(0, .92), (2, .8)]), (w0 + 10 * (up > 0) * sin(t * 1.1), 0), K(t, [(34, 0), (37, -24), (48, -24)]))
        D.pop('blink'); return D
    clip(rig, 'Boots_Leave', 49, lambda f: move(rig, leave(f)), 1); rest(rig); return root
def rex_boots():
    # for Rex on the car: he is so proud of his footprints that he has bought the boots. Same origin as Rex, on his feet, which never move
    root = empty('RexBoots'); b = B()
    for s in (-1, 1):
        def small(q):
            q.ball((0, .012, .072), (.080, .088, .052), 'boot', 14, 8); q.tube([(0, -.02, .070), (0, -.115, .064)], [.050, .046], 'boot', 12, ends=True)
            for k in (-1, 1): q.tube([(k * .018, -.01, .068), (k * .052, -.082, .062)], [.044, .038], 'boot', 12, ends=True)
            q.lathe([(.082, .07), (.080, .12), (.086, .20), (.090, .238)], 'boot', 20, T((0, .015, 0)))
        P, F = melt(small, .0085, 700, 4, .034); hit = tree(P, F)
        with b.at((s * .112, -.028, 0)):
            coat(b, P, F, lambda q, c, n: ('boot', [(.5, .06 + .88 * max(0, min(1, (p.z - .03) / .2))) for p in q]), lambda p: None, lambda c, n: not (c.z > .22 and n.z > .5))
            N = 40; mid = V((0, -.03, 0)); R_ = [0] * N
            for p in P:
                if p.z < .075: v = p - mid; k = int((atan2(v.x, -v.y) % tau) / tau * N) % N; R_[k] = max(R_[k], V((v.x, v.y)).length)
            for _ in range(4): R_ = [r or (R_[i - 1] + R_[(i + 1) % N]) / 2 for i, r in enumerate(R_)]
            R_ = [(R_[i - 1] + 2 * R_[i] + R_[(i + 1) % N]) / 4 for i in range(N)]; b.prism([(mid.x + sin(tau * i / N) * (r + .008), mid.y - cos(tau * i / N) * (r + .008)) for i, r in enumerate(R_)], .024, 'teal', 'teal', .003, T((0, 0, .046)))
            b.ring((0, .015, .236), .091, .0135, 'coral', 20, 7); inward(b, [((0, .015, z), X * r, Y * r) for z, r in ((.240, .083), (.18, .078))], 'inside', 16)
            for k, a in ((0, 0), (1, .55), (-1, -.55)):
                d = V((sin(a), -cos(a), 0)); h = V((k * .018, -.01, .066)) + d * (.150 if k == 0 else .124); b.tube([h - d * .012 + Z * .008, h + d * .018 + Z * .004, h + d * .036 - Z * .014], [.020, .016, 0], 'claw', 7)
            for z, h in ((.095, .042), (.158, .046)): b.prism([(.085, z - h * .5), (.094 + h * .42, z - h * .3), (.094 + h * 1.02, z + h * .62), (.085, z + h * .5)], .020, 'coral', 'coral', .005, SIDE())
    b.make('RexBoots_Mesh', root, sharp=50); return root
LODS = {'DinoBoots_Mesh': (.36, .13), 'RexBoots_Mesh': (.40, .12)}
def build_dinosaur_boots(layout=True):
    for n, fn, p in (('01 Dinosaur boots', boots, (0, 0, 0)), ('02 Boots for Rex', rex_boots, (5, 0, 0))):
        collection(n); r = fn()
        if layout: r.location = p
