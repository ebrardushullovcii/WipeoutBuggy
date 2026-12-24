# Nest Egg, the evolved rubber duck army. Every duck that bursts leaves a paratrooper: an egg in an army helmet, under a fried egg for a parachute.
# It lands behind sandbags, peeks out, and hatches into a recruit who marches off with the lower half of his shell as trousers.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
H, RIM = .80, .43             # height of the shell and where it cracks
LOW = .10                     # the recruit's feet lift his shell this far off the ground
def shell_r(z):               # an egg: widest a little below the middle
    t = min(1, max(0, z / H)); return .315 * sin(pi * t ** .86) ** .62 if 0 < t < 1 else 0
def zig(i, n): return (.042, -.030, .020, -.042, .034, -.016)[i % 6]
def shell(b, z0, z1, n=28, m=7, lo=False, hi=False, off=0, a0=0, a1=1, flip=0):
    # part of the shell with a jagged edge at z0 (lo) or z1 (hi), painted inside and out. a0..a1: share of the way round
    for inner in (0, 1):
        v0, f0 = len(b.v), len(b.f); G = []; N = round(n * (a1 - a0))
        for j in range(m + 1):
            row = []
            for i in range(N + 1):
                k = i + round(a0 * n); u = k / n; a = z0 + (zig(k % n, n) if lo else 0); c = z1 + (zig(k % n, n) if hi else 0); z = a + (c - a) * j / m; r = max(.0005, shell_r(min(H - 1e-4, max(1e-4, z))) - .022 * inner); t = tau * (u - .5)
                row.append((b.vt((r * sin(t), -r * cos(t), max(.012 * inner, min(H - .012 * inner, z)) + off)), (u, z / H)))
            G.append(row)
        for j in range(m):
            for i in range(N):
                q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]; q = q[::-1] if inner else q; b.fc([p[0] for p in q], 'inside' if inner else 'egg', [(.1 + .8 * (p[1][0] * 4 % 1), p[1][1]) if inner else p[1] for p in q])
        E = G
        if inner:   # the broken edge is as thick as the shell
            for e, on, s in ((0, lo, 1), (m, hi, 0)):
                if on:
                    for i in range(N): q = [F[e][i], F[e][i + 1], E[e][i + 1], E[e][i]]; q = q[::-1] if s else q; b.fc([p[0] for p in q], 'cream', [(.5, .9)] * 4)
        F = G
def helmet(b, twigs=1):
    # origin at the middle of its opening. As on the old ducks, plus a net and half a hedge
    b.ball((0, 0, 0), (.300, .305, .255), 'net', 22, 10, z0=.5, uv=lambda u, v: (u, .04 + .92 * v)); b.lathe([(.298, .0), (.352, -.030), (.356, .008), (.300, .045)], 'olive', 22, cap=False); b.ball((0, 0, -.004), (.297, .302, .01), 'ink', 18, 2)
    b.ring((0, 0, .055), .303, .017, 'navy', 22, 5); b.prism(star(.088, .45), .028, 'glowgold', 'navy', .006, FRONT() @ T((0, .135, .272), (-24, 0, 0)))
    if twigs:
        for x, y, a, l in ((.17, .02, 34, 1.), (-.15, -.02, -30, .95), (.02, .15, 6, 1.2), (.21, .14, 62, .8), (-.20, .12, -58, .85)):
            with b.on(T((x, y, .20)) @ rot('Y', a) @ rot('X', -10)):
                b.tube([(0, 0, -.02), (0, 0, .16 * l)], [.012, .007], 'brown', 5)
                for s, z in ((-1, .06), (1, .09), (0, .13)): leaf(b, (0, 0, z * l), s, .155 * l)
def leaf(b, p, s, l):
    d = V((s * .85, -.12, .62 if s else 1)).normalized(); side = d.cross(Y).normalized(); v0, f0 = len(b.v), len(b.f); c = [b.vt(V(p) + d * l * t - Y * .028 * sin(pi * t)) for t in (0, .5, 1)]
    e = [[b.vt(V(p) + d * l * t + side * w * l * k) for k in (-1, 1)] for t, w in ((.28, .24), (.66, .20))]
    for k in (0, 1):
        q = ((c[0], e[0][k], c[1]), (c[1], e[0][k], e[1][k]), (c[1], e[1][k], c[2])); uv = {c[0]: (.5, .02), c[1]: (.5, .5), c[2]: (.5, .98), e[0][k]: (.05 + .9 * k, .3), e[1][k]: (.1 + .8 * k, .7)}
        for f in q: b.fc(f, 'leaf', [uv[i] for i in f]); b.fc(f[::-1], 'leaf', [uv[i] for i in f[::-1]])
def duckling(b, feet=True):
    # sits in the lower half of the shell, at rest as he stands on his feet. Fluff on top of rubber
    o = LOW; b.bone = 'body'; b.ball((0, .01, .33 + o), (.262, .262, .22), 'duck', 16, 9)
    b.tube([(0, .20, .40 + o), (0, .31, .46 + o), (0, .37, .56 + o)], [(.12, .09), (.085, .06), 0], 'yellow', 8, sm=2)
    for s in (-1, 1):
        b.bone = 'wing_L' if s > 0 else 'wing_R'; b.tube([(s * .225, -.02, .47 + o), (s * .325, -.03, .44 + o), (s * .395, -.02, .35 + o), (s * .405, .0, .28 + o)], [(.05, .075), (.062, .105), (.05, .08), 0], 'yellow', 8, sm=2)
    b.bone = 'head'; z = .70 + o; b.ball((0, -.03, z), (.245, .235, .225), 'duck', 18, 11)
    for s in (-1, 1):
        b.ball((s * .160, -.165, z - .065), (.062, .045, .045), 'coral', 8, 5); c = V((s * .096, -.222, z + .045)); d = (s * .30, -1, .06); b.eye(c, (.088, .104), d, look=(-.10 * s, .0), art='eye', n=16, flat=.6)
        b.tube([(s * .030, -.290, z + .108), (s * .100, -.286, z + .152), (s * .170, -.222, z + .150)], [(.010, .015), (.016, .024), (.008, .010)], 'brown', 6, sm=2, ends=True)
    b.tube([(0, -.225, z - .055), (0, -.315, z - .050), (0, -.395, z - .068), (0, -.42, z - .078)], [(.105, .036), (.135, .036), (.105, .026), (.03, .01)], 'beak', 10, up=Z, sm=2); b.tube([(0, -.225, z - .098), (0, -.31, z - .104), (0, -.36, z - .108)], [(.085, .026), (.088, .024), (.02, .008)], 'orange', 8, up=Z)
    if feet:
        for s in (-1, 1):
            b.bone = 'foot_L' if s > 0 else 'foot_R'; b.tube([(s * .125, .0, .20), (s * .13, -.005, .04)], .036, 'orange', 8)
            b.prism([(x + s * .135, y) for x, y in ((-.045, .06), (.045, .06), (.105, -.17), (.052, -.135), (0, -.20), (-.052, -.135), (-.105, -.17))], .036, 'beak', 'orange', .010, T((0, 0, .020), (0, 0, 0)))
def stick(b):
    # one red stick and a very short fuse. The old ducks carry three
    with b.at((0, .235, .50 + LOW), (-14, 0, 0)):
        b.tube([(-.14, .05, 0), (.14, .05, 0)], .060, 'red', 10); [b.lathe([(.052, 0), (.046, .012)], 'cream', 10, aim((e * .14, .05, 0), (e, 0, 0))) for e in (-1, 1)]; b.box((.07, .145, .145), 'navy', .02, T((0, .05, 0)))
        b.tube([(.14, .05, 0), (.20, .06, .03), (.215, .06, .10)], .013, 'rope', 5, sm=2); b.mat = 'glow'; b.prism(star(.07, .42), .022, 'glowgold', 'orange', .004, T((.215, .06, .125), (70, 0, 20))); b.mat = 'paint'
HELM = V((0, -.02, .815 + LOW))     # where the helmet sits on his head
BN = {'root': ((0, 0, 0), None), 'body': ((0, 0, LOW + .2), 'root'), 'low': ((0, 0, LOW), 'body'), 'head': ((0, 0, .55 + LOW), 'body'), 'helmet': (HELM, 'head'), 'wing_L': ((.225, -.02, .47 + LOW), 'body'), 'wing_R': ((-.225, -.02, .47 + LOW), 'body'), 'foot_L': ((.125, 0, .20), 'root'), 'foot_R': ((-.125, 0, .20), 'root')}
def march_pose(f, N=16):
    # chest out, knees up, the helmet a beat behind
    a = tau * (f - 1) / N; s = sin(a); up = .055 * abs(sin(a)); B_ = at((0, 0, LOW + .1), rot('Y', 9 * s) @ rot('Z', -6 * s) @ rot('X', -5 + 2 * sin(2 * a)), Z * up) @ at((0, 0, LOW), scl(1 + .03 * cos(2 * a), 1 + .03 * cos(2 * a), 1 - .04 * cos(2 * a)))
    D = {'root': I4, 'body': B_, 'low': B_}; hd = B_ @ at(BN['head'][0], rot('Y', -7 * s) @ rot('X', 4)); D['head'] = hd; D['helmet'] = hd @ at(HELM, rot('Y', 8 * sin(a - .9)) @ rot('X', 7 + 4 * sin(2 * a - .8)), Z * (.012 + .012 * sin(2 * a - 1.2)))
    for k, g in (('L', 1), ('R', -1)):
        l = max(0, g * s); D['wing_' + k] = B_ @ at(BN['wing_' + k][0], rot('X', -g * 42 * s) @ rot('Y', -g * 8)); D['foot_' + k] = Matrix.Translation((0, -.16 * g * cos(a) * .9, .17 * l)) @ at((g * .125, 0, .15), rot('X', -34 * l))
    return D
def recruit():
    root = empty('Recruit'); rig = armature('Recruit_Rig', bone_table(BN), root); b = B(); duckling(b); b.bone = 'low'
    shell(b, .008, RIM, hi=True, off=LOW); b.bone = 'body'; stick(b); b.bone = 'helmet'
    with b.on(T(HELM)): helmet(b)
    b.make('Recruit_Mesh', rig=rig, sharp=50); clip(rig, 'Recruit_March', 17, lambda f: move(rig, march_pose(f)), 1); rest(rig); return root
# ------------------------------------------------------------------ the egg, with the recruit inside it
CH = 1.72      # the parachute's hub above the ground, when the egg stands
def sandbag(b, a, r, z, k, l=.40):
    with b.on(rot('Z', a) @ T((0, -r, z), (0, k, 0))):
        n = 10; b.loft([((l * (t - .5), .10 * (2 * t - 1) ** 2, 0), Y * .100 * w, Z * .078 * w) for t, w in ((0, .25), (.04, .72), (.16, .98), (.5, 1.06), (.84, .98), (.96, .72), (1, .25))], 'sack', n, k=.82, uv=lambda u, v: (v, u))
        for s in (-1, 1): b.tube([(s * l * .5, .10, 0), (s * (l * .5 + .035), .115, .012), (s * (l * .5 + .075), .13, .03)], [.024, .026, .045], 'rope', 6)
def nest_egg():
    root = empty('NestEgg'); bn = dict(BN); bn.update({'top': ((0, .27, RIM), 'root'), 'bags': ((0, 0, 0), 'root'), 'chute': ((0, 0, CH), 'root'), 'lines': ((0, 0, .95), 'root')})
    for i in range(4): t = tau * (i + .5) / 4; bn['bit_%d' % (i + 1)] = ((.2 * sin(t), -.2 * cos(t), .55), 'top')
    rig = armature('NestEgg_Rig', bone_table(bn), root); b = B(); duckling(b); b.bone = 'low'; shell(b, .008, RIM, hi=True, off=LOW); b.bone = 'body'; stick(b); b.bone = 'helmet'
    with b.on(T(HELM)): helmet(b)
    for i in range(4): b.bone = 'bit_%d' % (i + 1); shell(b, RIM, H - .004, m=6, lo=True, a0=i / 4, a1=(i + 1) / 4)
    b.bone = 'bags'; b.lathe([(.36, .004), (.34, .05), (.22, .035), (0, .02)], 'straw', 18, uv=lambda u, v: (u * 2 % 1, v)); q = random.Random(3)
    for i in range(30): a = i * 2.4; r = q.uniform(.24, .38); l = q.uniform(.10, .2); t = q.uniform(0, tau); p = V((r * sin(a), r * cos(a), .05)); b.tube([p, p + V((l * cos(t), l * sin(t), q.uniform(.0, .06)))], .010, ('straw', 'bamboo', 'rope')[i % 3], 3)
    for i in range(7): sandbag(b, 26 + 308 * i / 6, .565, .078, 0)          # open at the front, so everyone can read the shell
    for i in range(5): sandbag(b, 84 + 192 * i / 4, .555, .222, 0)
    b.make('NestEgg_Mesh', rig=rig, sharp=50)
    # the parachute is a mesh of its own, so the game can drop it after the landing
    b = B(); b.bone = 'chute'; n = 30; edge = lambda i: 1 + .055 * sin(tau * i * 7 / n) + .03 * sin(tau * i * 3 / n + 1)
    for side in (0, 1):
        v0, f0 = len(b.v), len(b.f); G = []; prof = ((.0, .0), (.30, -.012), (.55, -.05), (.78, -.14), (.93, -.255), (1.0, -.36))
        for r, z in prof: G.append([(b.vt((r * R0 * sin(tau * i / n), -r * R0 * cos(tau * i / n), CH + z - .025 * side)), (.5 + .49 * r * sin(tau * i / n), .5 + .49 * r * cos(tau * i / n))) for i in range(n) for R0 in (.88 * (1 + (edge(i) - 1) * r),)])
        for j in range(len(prof) - 1):
            for i in range(n):
                q_ = [G[j][i], G[j][(i + 1) % n], G[j + 1][(i + 1) % n], G[j + 1][i]]
                if j == 0: q_ = [G[0][0], G[1][(i + 1) % n], G[1][i]]
                b.fc([p[0] for p in (q_ if side else q_[::-1])], 'chute', [p[1] for p in (q_ if side else q_[::-1])])
        if side:
            for i in range(n): q_ = [F[-1][i], G[-1][i], G[-1][(i + 1) % n], F[-1][(i + 1) % n]]; b.fc([p[0] for p in q_], 'brown', [(.5, .8)] * 4)
        F = G
    b.ball((.04, -.05, CH - .035), (.36, .35, .25), 'yellow', 20, 6, z0=.5); b.tube([V((.04, -.05, CH + .0)) + V((.36 * sin(t) * .55 - .0, -.35 * cos(t) * .55, .19)) for t in (.35, .75, 1.15)], [.018, .032, .018], 'cream', 6, sm=2, ends=True)
    b.bone = 'lines'
    for i in range(8): t = tau * (i + .5) / 8; e = V((.84 * sin(t), -.84 * cos(t), CH - .34)); b.tube([e, V((.30 * sin(t), -.30 * cos(t), .73))], .011, 'rope', 4)
    b.make('NestEgg_Chute', rig=rig, sharp=60)
    top0 = V((0, .27, RIM)); inside = Matrix.Translation((0, 0, -LOW))     # standing recruit -> sitting in his egg
    def egg(sq=1, open_=0, tilt=I4, lift=0, look=0, bags=1, hop=(0, 0, 0), peek=0):
        # everything of a closed or half open egg. open_: degrees the lid stands open
        w = 1 / sqrt(max(.2, sq)); Eg = Matrix.Translation(V(hop)) @ tilt @ scl(w, w, sq); D = {'root': I4, 'low': Eg @ inside, 'body': Eg @ inside @ at((0, 0, .3), scl(.86, .86, .8))}
        # his head is tucked down until it fits, and comes up a little to look out
        D['head'] = Eg @ Matrix.Translation((0, .055 * (1 - peek), -LOW - .235 + .075 * peek)) @ at((0, 0, .70 + LOW), rot('Z', look) @ Matrix.Scale(.60 + .26 * peek, 4))
        for k in 'LR': D['wing_' + k] = D['body'] @ at(BN['wing_' + k][0], Matrix.Scale(.12, 4)); D['foot_' + k] = Eg @ at((0, 0, .2), Matrix.Scale(.02, 4))
        D['top'] = Eg @ at(top0, rot('X', -open_), Z * lift); [D.__setitem__('bit_%d' % (i + 1), D['top']) for i in range(4)]
        D['helmet'] = D['top'] @ Matrix.Translation(V((0, 0, .585)) - HELM) @ at(HELM, rot('X', 3)); D['bags'] = ev(bags) if bags < 1 else I4; return D
    gone = lambda D: D.update({'chute': at((0, 0, CH), ev(0)), 'lines': at((0, 0, .95), ev(0))}) or D
    def wait(f):
        # trembles, opens the hatch a hand's breadth, looks left, looks right, and shuts it again. Did you see anything?
        t = f - 1; o = keys(t, [(8, 0), (12, 34), (15, 29), (36, 29), (39, 0)]); lk = keys(t, [(14, 0), (18, 26), (24, 26), (28, -28), (34, -28), (37, 0)]); j = 3.2 * sin(t * 2.2) * (1 if 1 < t < 7 or 41 < t < 47 else 0) * (1 if t % 48 else 0)
        sq = keys(t, [(8, 1), (10, .95), (12, 1.03), (15, 1), (37, 1), (39, .92), (42, 1.02), (44, 1)]); return gone(egg(sq, o, rot('Y', j), 0, lk, peek=keys(t, [(10, 0), (13, 1), (35, 1), (38, 0)])))
    def drop(f):
        # thrown up by the bang, the fried egg opens with a jerk, two swings, thump behind the sandbags
        t = f - 1; z = keys(t, [(0, .55), (7, 3.15), (10, 3.0)]) if t < 10 else 3.0 * (1 - (t - 10) / 20) if t < 30 else 0; sw = 15 * sin((t - 8) * .42) * max(0, min(1, (30 - t) / 14)) if t > 7 else 0; spin = -360 * smoothstep(0, 8, t) if t < 8 else 0
        sq = keys(t, [(0, 1.25), (6, 1.05), (8, 1), (9, 1.14), (12, 1)]) if t < 30 else keys(t, [(30, .68), (33, 1.14), (36, .95), (39, 1)])
        hang = at((0, 0, z + 1.9), rot('Y', sw)); D = egg(sq, 0, rot('X', spin) if t < 8 else I4, bags=keys(t, [(28, 0), (32, 1.16), (36, .96), (39, 1)]))
        for k in list(D):
            if k not in ('root', 'bags'): D[k] = (at((0, 0, z + .4), rot('X', spin)) @ Matrix.Translation((0, 0, z)) @ (Matrix.Translation((0, 0, 0)) @ rot('X', -spin)) if 0 else hang @ Matrix.Translation((0, 0, z))) @ D[k]
        o = keys(t, [(6, 0), (9, 1.22), (12, .94), (15, 1), (29, 1), (33, 1.12), (40, .002)]); fold = keys(t, [(29, 1), (34, .45), (40, .02)]); fall = keys(t, [(30, 0), (39, -1.2)])
        D['chute'] = hang @ Matrix.Translation((0, 0, z)) @ at((0, 0, CH), scl(max(.002, o), max(.002, o), max(.002, o * fold)), (0, .25 * -fall, fall)); s_ = max(.002, o if t < 30 else keys(t, [(30, 1), (34, .002)])); D['lines'] = hang @ Matrix.Translation((0, 0, z)) @ at((0, 0, .73), scl(s_, s_, s_)); return D
    M1 = march_pose(1)
    def hatch(f):
        # drums on the shell, the lid flies off in four pieces, he shoots up at attention, and the helmet comes down last. Too big, of course
        t = f - 1; j = (2 + t * .55) * sin(t * 2.5) if t < 11 else 0; sq = keys(t, [(0, 1), (7, .97), (10, .80), (12, 1.16), (15, .97), (18, 1)]); D = gone(egg(sq if t < 12 else 1, 0, rot('Y', j), .012 * abs(sin(t * 2.5)) if t < 11 else 0))
        if t >= 11:
            u = t - 11; g = keys(u, [(0, 0), (3, 1)]); up = keys(u, [(0, -.24), (3, .16), (6, -.03), (9, 0)]); s2 = keys(u, [(0, .75), (3, 1.20), (6, .88), (9, 1.04), (12, 1)]); sit = -LOW * (1 - g)
            Bd = Matrix.Translation((0, 0, sit + up * .5 * g)) @ at((0, 0, LOW), scl(1 / sqrt(s2), 1 / sqrt(s2), s2)); mix_ = smoothstep(20, 25, u); w = 1 - mix_; D['body'] = D['low'] = Bd
            hd = Bd @ at(BN['head'][0], rot('X', keys(u, [(0, 0), (4, 12), (12, 6), (14, -9), (18, 0)])), Z * (up * .4 - .22 * (1 - g))) @ at((0, 0, .7 + LOW), Matrix.Scale(.7 + .3 * g, 4)); D['head'] = hd
            for k, s_ in (('L', 1), ('R', -1)): fl = keys(u, [(0, 0), (3, 118), (10, 96), (15, 10), (20, 0)]); D['wing_' + k] = Bd @ at(BN['wing_' + k][0], rot('Y', -s_ * fl) @ Matrix.Scale(max(.12, g), 4)); D['foot_' + k] = at((s_ * .125, 0, .2), ev(keys(u, [(0, .02), (3, 1.25), (6, 1)])))
            hz = .20 * u - .0135 * u * u; hz = max(0, hz) if u < 15 else 0; bonk = keys(u, [(14, 0), (15, -.055), (18, -.015), (20, 0)]) if u > 13 else 0; tw = 360 * smoothstep(0, 15, u)
            D['helmet'] = (hd if u > 9 else Bd) @ at(HELM, rot('Z', tw) @ rot('X', 16 * sin(u * .42) if u < 15 else keys(u, [(15, 13), (21, 7)])), Z * (hz + bonk) + V((0, -.03 if 14 < u < 20 else 0, 0)))
            for i in range(4):
                q_ = tau * (i + .5) / 4; v_ = V((sin(q_), -cos(q_), 0)); h_ = max(-.36, .15 * u - .0165 * u * u); D['bit_%d' % (i + 1)] = at(V((0, 0, .55)), rot('Z', 14 * u * (1 if i % 2 else -1)) @ Matrix.Rotation(radians(24 * min(u, 13)), 4, Z.cross(v_)) @ ev(keys(u, [(13, 1), (19, .002)])), v_ * (.115 * min(u, 14)) + Z * h_)
            D['bags'] = ev(keys(u, [(14, 1), (22, .002)]))
            if mix_ > 0:      # eases into the first step of the march
                for k in ('body', 'low', 'head', 'helmet', 'wing_L', 'wing_R', 'foot_L', 'foot_R'): D[k] = D[k].lerp(M1[k], mix_)
        return D
    clip(rig, 'Egg_Wait', 49, lambda f: move(rig, wait(f)), 1); clip(rig, 'Egg_Drop', 41, lambda f: move(rig, drop(f)), 1); clip(rig, 'Egg_Hatch', 37, lambda f: move(rig, hatch(f)), 1); rest(rig); return root
# ------------------------------------------------------------------ on the car: the drill sergeant broods on a shelf beside the gumball machine
def brood():
    root = empty('BroodNest'); root['socket'] = 'Brood_Spot of BroodShelf'; bn = {'root': ((0, 0, 0), None), 'body': ((0, 0, .16), 'root'), 'head': ((0, -.08, .50), 'body'), 'hat': ((0, -.06, .82), 'head'), 'whistle': ((0, -.40, .60), 'head'), 'wing_L': ((.24, -.05, .36), 'body'), 'wing_R': ((-.24, -.05, .36), 'body'), 'egg': ((0, .02, .10), 'root'), 'egg_L': ((.31, -.20, .12), 'root'), 'egg_R': ((-.31, -.16, .12), 'root')}
    rig = armature('BroodNest_Rig', bone_table(bn), root); b = B(); b.bone = 'root'
    b.lathe([(.16, -.06), (.24, -.045), (.40, .03), (.455, .11), (.45, .165), (.38, .185), (.30, .13), (0, .09)], 'straw', 22, uv=lambda u, v: (u * 3 % 1 if u * 3 % 1 or u == 0 else 1, v)); q = random.Random(5)
    for i in range(54):
        a = i * 2.4; r = q.uniform(.38, .47); z = q.uniform(.03, .18); t = a + q.choice((-1, 1)) * q.uniform(.9, 1.5); p = V((r * sin(a), -r * cos(a), z)); l = q.uniform(.12, .24); b.tube([p, p + V((l * sin(t), -l * cos(t), q.uniform(-.05, .09)))], .011, ('bamboo', 'rope', 'straw')[i % 3], 3)
    b.prism([(-.27, -.068), (.27, -.068), (.27, .068), (-.27, .068)], .022, 'olive', 'navy', .005, FRONT((0, -.475, .095)) @ rot('X', -8), art=('plate', -.27, -.068, .27, .068))
    b.bone = 'body'; b.loft([((0, y, z), X * a, Z) for y, a, t, d, z in ((-.34, 0, 0, 0, .27), (-.325, .12, .09, .10, .27), (-.25, .22, .15, .15, .27), (-.10, .285, .175, .17, .27), (.05, .295, .175, .17, .275), (.19, .245, .155, .15, .285), (.29, .155, .12, .09, .32), (.38, .075, .08, .05, .40), (.43, 0, 0, 0, .49))], 'duck', 18, ring=lambda i, a, d: (a, d * ([0, .09, .15, .175, .175, .155, .12, .08, 0][i] if d > 0 else [0, .10, .15, .17, .17, .15, .09, .05, 0][i])))
    for s in (-1, 1):
        b.bone = 'wing_L' if s > 0 else 'wing_R'; b.tube([(s * .235, -.15, .33), (s * .315, .0, .35), (s * .315, .15, .37), (s * .28, .27, .44)], [(.05, .085), (.07, .13), (.055, .10), 0], 'yellow', 8, sm=2); b.disc((s * .392, .02, .355), (s, -.05, .12), (.088, .088), 'chevron', 14, bulge=.006)
    b.bone = 'head'; b.ball((0, -.12, .64), (.225, .22, .215), 'duck', 18, 11)
    for s in (-1, 1):
        c = V((s * .092, -.300, .675)); d = (s * .34, -1, .06); b.eye(c, (.076, .090), d, look=(-.12 * s, -.04), art='eyemad', n=16); b.lid(c, (.076, .090), d, Z, 'yellow', .30, roll=26 * s); b.tube([(s * .028, -.380, .722), (s * .10, -.366, .760), (s * .172, -.290, .765)], [(.016, .020), (.022, .032), (.008, .012)], 'brown', 6, sm=2, ends=True)
    b.tube([(0, -.30, .58), (0, -.385, .585), (0, -.465, .57), (0, -.49, .56)], [(.105, .036), (.130, .035), (.105, .025), (.03, .01)], 'beak', 10, up=Z, sm=2); b.tube([(0, -.30, .545), (0, -.385, .54), (0, -.435, .535)], [(.088, .025), (.088, .022), (.02, .008)], 'orange', 8, up=Z)
    # campaign hat, brim as flat as his jokes
    b.bone = 'hat'
    with b.on(T((0, -.105, .822), (3, 0, 0))):
        b.lathe([(.20, -.012), (.385, -.018), (.402, .0), (.385, .016), (.20, .014)], 'olive', 26); b.lathe([(.212, .0), (.212, .07), (.195, .15), (.150, .235), (.06, .262), (0, .240)], 'olive', 20); b.lathe([(.217, .012), (.218, .060)], 'navy', 20, cap=False)
        for i in range(4): t = tau * (i + .5) / 4; b.ball((.125 * sin(t), .125 * cos(t), .185), (.062, .062, .075), 'olive', 8, 5)
        b.prism(star(.060, .45), .022, 'glowgold', 'navy', .005, FRONT((0, -.222, .055)))
    b.bone = 'whistle'
    with b.on(T((.10, -.455, .53), (0, 14, 18))): b.lathe([(.046, -.03), (.050, -.024), (.050, .024), (.046, .03)], 'chrome', 12, rot('Y', 90)); b.box((.035, .10, .028), 'chrome', .008, T((0, .045, .026)))
    b.tube([(.12, -.46, .49), (.17, -.38, .42), (.16, -.24, .42), (.10, -.18, .44)], .009, 'red', 5, sm=2)
    for n, p, r, k in (('egg_L', (.300, -.215, .035), (8, 16, -24), .40), ('egg_R', (-.305, -.18, .035), (8, -18, 20), .36), ('egg', (0, .02, .02), (0, 0, 0), .46)):
        b.bone = n
        with b.at(p, r, k): shell(b, .008, H - .004, n=16, m=8); b.v; 
        with b.on(T(p, r, k) @ T((0, 0, .57))): helmet(b, 0)
    b.make('BroodNest_Mesh', rig=rig, sharp=50)
    def base(a, w=1):
        Bd = at((0, 0, .14), rot('Y', 3 * sin(a) * w) @ scl(1 + .02 * sin(2 * a), 1 + .02 * sin(2 * a), 1 - .03 * sin(2 * a))); D = {'root': I4, 'body': Bd, 'egg': at((0, .02, .10), ev(.02))}; hd = Bd @ at((0, -.08, .50), rot('Z', 38 * tanh(2.2 * sin(a)) / tanh(2.2) * w)); D['head'] = hd; D['hat'] = hd; D['whistle'] = hd @ at((0, -.40, .60), rot('Y', 6 * sin(3 * a)))
        for k, s in (('L', 1), ('R', -1)): D['wing_' + k] = Bd @ at(BN2['wing_' + k], rot('Y', -s * (4 + 4 * sin(2 * a)))); D['egg_' + k] = at(BN2['egg_' + k], rot('Y', 7 * sin(3 * a + s)))
        return D
    BN2 = {k: v[0] for k, v in bn.items()}
    def drill(f):
        # one long blow on the whistle: he jumps off the nest, a fresh egg stands to attention under him, and he sits down on it again
        t = f - 1; D = base(0); z = keys(t, [(0, 0), (4, -.05), (8, .40), (16, .36), (21, 0), (24, 0)]); s2 = keys(t, [(0, 1), (4, .80), (8, 1.16), (14, 1), (20, 1.05), (22, .86), (24, 1)]); w = 1 / sqrt(s2); sh = 2.5 * sin(t * 2.6) * (6 < t < 17); Bd = at((0, 0, .14), rot('Y', sh) @ scl(w, w, s2), Z * z); D['body'] = Bd
        hd = Bd @ at((0, -.08, .50), rot('X', keys(t, [(0, 0), (4, 10), (8, -14), (16, -10), (22, 0)]))); D['head'] = hd; D['whistle'] = hd @ at((0, -.40, .60), Matrix.Scale(1 + .22 * (6 < t < 17) * abs(sin(t * 2.6)), 4)); D['hat'] = hd @ at((0, -.06, .82), rot('X', 0), Z * keys(t, [(5, 0), (9, .10), (13, .03), (16, 0), (21, .06), (24, 0)]))
        for k, s in (('L', 1), ('R', -1)): D['wing_' + k] = Bd @ at(BN2['wing_' + k], rot('Y', -s * (keys(t, [(0, 4), (4, 0), (7, 70), (17, 70), (22, 4)]) + 22 * sin(t * 2.4) * (6 < t < 19)))); D['egg_' + k] = at(BN2['egg_' + k], I4, Z * .05 * max(0, sin(t * 1.3 + s)) * (6 < t < 18))
        D['egg'] = at((0, .02, .10), ev(keys(t, [(4, .02), (8, 1.15), (11, 1), (18, 1), (21, .02)]))); return D
    clip(rig, 'Brood_Guard', 73, lambda f: move(rig, base(tau * (f - 1) / 72)), 2); clip(rig, 'Brood_Drill', 25, lambda f: move(rig, drill(f)), 1); rest(rig); return root
def shelf():
    # her seat: a round shelf that is clamped to the neck of the gumball machine, under the yellow plate. Its origin is the foot of the machine, it points to -Y, and she sits at Brood_Spot
    root = empty('BroodShelf'); root['socket'] = 'foot of DuckDispenser'; b = B()
    b.lathe([(.196, .300), (.232, .300), (.232, .345), (.196, .345)], 'navy', 20, cap=False); b.lathe([(.196, .345), (.196, .300)], 'navy', 20, cap=False)
    for x in (-.05, .05): b.tube([(x, -.215, .322), (x, -.50, .318)], .017, 'chrome', 7)
    b.tube([(0, -.215, .312), (0, -.40, .262), (0, -.60, .300)], .015, 'orange', 7, sm=3)
    b.lathe([(0, .312), (.30, .312), (.318, .322), (.318, .336), (.30, .345), (0, .345)], 'bamboo', 26, T((0, SEAT[1], 0)))
    b.lathe([(.310, .306), (.330, .306), (.330, .340), (.310, .340)], 'olive', 26, T((0, SEAT[1], 0)), cap=False)
    for a in (60, 120, 240, 300): b.ball((.255 * sin(radians(a)), SEAT[1] - .255 * cos(radians(a)), .345), (.018, .018, .010), 'chrome', 7, 4)
    b.make('BroodShelf_Mesh', root, sharp=50); empty('Brood_Spot', root, SEAT, (0, 0, 0), .2, 'ARROWS'); return root
SEAT = (0, -.76, .390)          # where BroodNest stands on it, at size .8
LODS = {'NestEgg_Mesh': (.34, .12), 'NestEgg_Chute': (.45, .2), 'Recruit_Mesh': (.36, .13), 'BroodNest_Mesh': (.34, .12), 'BroodShelf_Mesh': (.5, .25)}
KEEP = ('head',)
def build(layout=True):
    for n, fn, p in (('01 The egg and its parachute', nest_egg, (0, 0, 0)), ('02 The recruit', recruit, (2.4, 0, 0)), ('03 The sergeant on the car', brood, (4.6, 0, 0)), ('04 Her shelf', shelf, (6.4, 0, 0))):
        collection(n); r = fn()
        if layout: r.location = p
