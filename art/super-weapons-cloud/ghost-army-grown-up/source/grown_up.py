# The Grown-Up: how six babies become one really scary ghost. They stand on each other's shoulders under one giant patchwork quilt,
# made of all six of their blankies, and put on a hat, a tie and a stuck-on moustache. Nobody will ever know.
# Three prams abreast and two deep are its feet. Then one of them starts to cry, and there are six pairs of eyes in that quilt.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
# ------------------------------------------------------------------ the quilt: cloth over a pyramid of heads
#        x, y, z, radius: three babies at the bottom, two on their shoulders, one on top
HEADS = ((-4.35, -1.6, 6.0, 2.45), (0, -2.1, 6.0, 2.45), (4.35, -1.6, 6.0, 2.45), (-2.35, -1.1, 9.9, 2.35), (2.35, -1.1, 9.9, 2.35), (0, -.7, 13.9, 2.45))
TOP, HEM, NU, SPREAD = 16.32, 2.75, 98, 2.1
PATCH_U, PATCH_V = 14, 7                                     # patches around and down
PRAMS = [(x, y) for y in (-2.75, 2.6) for x in (-3.65, 0, 3.65)]
def way(a):
    d = V((SPREAD * sin(a), -cos(a), 0)); return d.normalized()                      # more columns on the broad front and back than on the narrow sides
def cloth(a, z):
    """How far the cloth is from the middle at angle a and height z. It lies on every head and hangs down from it"""
    d, total = way(a), 0
    for x, y, h, r in HEADS:
        if z >= h + r: continue
        k = r * sqrt(max(0, 1 - ((z - h) / r) ** 2)) if z > h else r * (1 - .17 * sin(min(pi, (h - z) * 1.15)) + .03 * (h - z)); c = V((x, y, 0)); along = c.dot(d); off = k * k - (c - d * along).length_squared
        if off > 0: total += max(0, along + sqrt(off)) ** 7
    back = max(0, d.y); low = max(0, min(1, (6.0 + 3.4 * back - z) / (3.2 + 3.2 * back))); wide = 1 / sqrt((d.x / 7.5) ** 2 + (d.y / (5.2 if d.y < 0 else 6.9)) ** 2)
    total += (wide * low ** (.30 + .12 * back)) ** 7 if low > 0 else 0
    return total ** (1 / 7)
def folds(a, z):
    k = max(0, (7.0 - z) / 4.2) ** 1.3; return 1 + k * (.045 * sin(11 * a + .6) + .025 * sin(17 * a))
def on_quilt(a, z, out=0):
    d = way(a); r = cloth(a, z) * folds(a, z) + out; return V((d.x * r, d.y * r, z))
def front(x, z, out=0):
    """The point on the front at this x and z, and which way the cloth faces there"""
    lo, hi = -pi / 2, pi / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if on_quilt(m, z).x < x: lo = m
        else: hi = m
    e = .05; p = on_quilt(lo, z); n = (on_quilt(lo + e, z) - on_quilt(lo - e, z)).cross(on_quilt(lo, z + .2) - on_quilt(lo, z - .2)).normalized(); n = n if n.y < 0 else -n; return p + n * out, n
def hang(p, tiers=True):
    """Which bones carry this point: the storeys of the pile, and near the ground the four sides of the hem"""
    z = p.z; k2, k3 = smoothstep(7.0, 9.0, z), smoothstep(11.0, 12.9, z); W = {'one': (1 - k2), 'two': k2 * (1 - k3), 'three': k2 * k3}; t = max(0, min(1, (5.6 - z) / 2.8)) ** 1.2
    if t > 0: q = p.x ** 2 + (p.y * 1.35) ** 2 or 1; W = {'hem_L' if p.x > 0 else 'hem_R': t * p.x ** 2 / q, 'hem_B' if p.y > 0 else 'hem_F': t * (p.y * 1.35) ** 2 / q, 'one': 1 - t}
    return {a: b for a, b in W.items() if b > .002}
def heights():
    # close together on the shoulders, where the cloth is nearly flat
    R = [TOP - .02, TOP - .16, TOP - .42, TOP - .80, TOP - 1.3, 14.4, 13.7, 13.0, 12.45, 12.1, 11.85, 11.5, 11.0, 10.3, 9.6, 9.0, 8.55, 8.25, 7.9, 7.4, 6.7, 6.0, 5.3, 4.6, 3.95, 3.35, HEM]; return R
def quilt(b):
    Z_ = heights(); rows = []; N = len(Z_); length = [0]
    for a_, c_ in zip(Z_, Z_[1:]): length.append(length[-1] + (on_quilt(.4, a_) - on_quilt(.4, c_)).length)
    down = [s / length[-1] for s in length]; seam = lambda t, n: abs(((t * n + .5) % 1) - .5) / .5      # 0 on a seam, 1 in the middle of a patch
    for i, z in enumerate(Z_):
        r = []
        for j in range(NU):
            a = tau * j / NU; puff = .20 * min(1, seam(j / NU, PATCH_U) * 1.7) * min(1, max(seam(down[i], PATCH_V), .25) * 1.7) * smoothstep(0, .10, down[i]); p = on_quilt(a, z, puff)
            if i == N - 1: p.z += .20 * sin(9 * a + 1) + .12 * sin(16 * a)
            r.append(p)
        rows.append(r)
    v0, f0 = len(b.v), len(b.f); ids = [[b.vt(p, hang(p)) for p in r] for r in rows]; q = NU // PATCH_U; order = (0, 3, 1, 4, 2, 5)
    for i in range(N - 1):
        k = min(PATCH_V - 1, int((down[i] + down[i + 1]) / 2 * PATCH_V))
        for j in range(NU):
            c = j // q; reg = 'bl%d' % (order[(c + 2 * k + (k // 3)) % 6] + 1); u, u1 = (j % q) / q, (j % q + 1) / q; f = lambda d: .12 + .84 * (1 - (d * PATCH_V - k))      # the painted hem of each blankie stays out of the patches
            a, z = max(.10, min(.98, f(down[i]))), max(.10, min(.98, f(down[i + 1]))); b.fc([ids[i][j], ids[i + 1][j], ids[i + 1][(j + 1) % NU], ids[i][(j + 1) % NU]], reg, [(u, a), (u, z), (u1, z), (u1, a)])
    b.fc(ids[0], 'bl1', [(.5 + .2 * cos(tau * j / NU), .6 + .2 * sin(tau * j / NU)) for j in range(NU)]); b.close(v0, f0)
    # a thick binding along the hem, and the dark inside
    b.tube([p + V((0, 0, -.02)) for p in rows[-1][::2]], .15, 'coral', 6, closed=True, ws=[hang(p) for p in rows[-1][::2]])
    v0, f0 = len(b.v), len(b.f); I = [[b.vt((p.x * k, p.y * k, z_ if z_ else p.z), hang(p)) for p in rows[i][::2]] for i, k, z_ in ((N - 1, .975, 0), (N - 4, .95, 0), (N - 7, .80, 0))]; m = len(I[0])
    for g, h in zip(I, I[1:]):
        for j in range(m): b.fc([g[j], g[(j + 1) % m], h[(j + 1) % m], h[j]], 'cloth', [(.5, .10)] * 4)
    b.fc(I[-1][::-1], 'maroon', [(.5, .05)] * m)
    # big hand-made stitches across the seams that run down
    for c in range(PATCH_U):
        a = tau * c / PATCH_U
        for z in [5.0, 6.2, 7.4, 9.1, 10.3, 11.4, 13.2, 14.4]:
            p, w = on_quilt(a, z, .05), way(a); s = (on_quilt(a + .03, z) - on_quilt(a - .03, z)).normalized(); up = (on_quilt(a, z + .1) - on_quilt(a, z - .1)).normalized(); n = s.cross(up).normalized(); n = n if n.dot(w) > 0 else -n
            b.bone = hang(p); t = up * .10; b.fc([b.vt(p - s * .34 - t - n * .04, hang(p)), b.vt(p - t * 1.3 + n * .09, hang(p)), b.vt(p + t * 1.3 + n * .09, hang(p)), b.vt(p - s * .34 + t - n * .04, hang(p))], 'navy', [(.5, .5)] * 4); m_ = len(b.v); b.fc([m_ - 3, b.vt(p + s * .34 - t - n * .04, hang(p)), b.vt(p + s * .34 + t - n * .04, hang(p)), m_ - 2], 'navy', [(.5, .5)] * 4)
def sleeves(b):
    # the arms belong to the two in the middle, so they are too short and too low
    for s, n in ((1, 'L'), (-1, 'R')):
        A_ = [V((s * 3.8, -1.2, 10.4)), V((s * 5.0, -1.6, 10.1)), V((s * 6.0, -2.0, 9.4)), V((s * 6.75, -2.4, 8.6)), V((s * 7.25, -2.7, 7.8))]
        b.tube(A_, [(.95, .90), (1.0, .92), (.95, .85), (.92, .80), (1.02, .92)], 'bl3' if s > 0 else 'bl6', 14, sm=2, ws=['arm_' + n, 'arm_' + n, {'arm_' + n: .5, 'fore_' + n: .5}, 'fore_' + n, 'fore_' + n], uv=lambda u, v: ((u * 2) % 1 if u < 1 else 1, .15 + .8 * v))
        d = (A_[-1] - A_[-2]).normalized(); b.bone = 'fore_' + n; b.ring((0, 0, 0), (1.0, .92), .14, 'coral', 16, 5, M=aim(A_[-1], d))
        # a chubby fist looks out of the sleeve
        b.ball(A_[-1] + d * .35, (.62, .58, .62), 'yellow', 12, 8)
        for k in range(4): b.ball(A_[-1] + d * .82 + V((s * (.34 - .22 * k), -.22 + .05 * k, .05)), .20, 'yellow', 7, 5)
        b.ball(A_[-1] + d * .45 + V((-s * .42, -.42, .22)), (.20, .20, .28), 'yellow', 7, 5)
def peep(b, x, z, r, mouth, eye, tears, n, low=.98):
    """The holes for one baby: two eyes like headlights in the dark, and a mouth"""
    for s in (1, -1):
        c, d = front(x + s * r * .78, z + .15 * r, .20); b.bone = eye if isinstance(eye, str) else eye[0 if s > 0 else 1]; k = 1 if s > 0 else .93; q = (.70 * r * k, .92 * r * k)
        b.disc(c, d, q, 'xblack', n, bulge=.10 * r); b.mat = 'glow'; c2 = c + d * .14 * r; b.disc(c2, d, (.47 * r, .58 * r), 'glowgold', n, bulge=.10 * r); b.mat = 'paint'; b.disc(c2 + d * .12 * r + V((-s * .07 * r, 0, -.05 * r)), d, (.22 * r, .31 * r), 'ink', max(8, n - 6), bulge=.05 * r); b.ball(c2 + d * .19 * r + V((-.17 * r, 0, .22 * r)), .11 * r, 'white', 6, 4)
        # cut with nail scissors
        u = d.orthogonal().normalized(); X_ = Z.cross(d).normalized(); Y_ = d.cross(X_).normalized()
        for h in range(7): a = tau * h / 7 + .3; p = c - d * .06 + X_ * (q[0] * 1.06 * cos(a)) + Y_ * (q[1] * 1.06 * sin(a)); b.tube([p, p + (X_ * cos(a + .3) + Y_ * sin(a + .3)) * .28 * r - d * .10], .035 * r + .01, 'steel', 4)
        # tears in an arc, as if somebody had turned on two garden hoses. They go to the sides, so that every face stays in view
        b.bone = tears; o = c + V((s * .3 * r, -.25, -.1)); g = V((s * (1.5 if x else 1.9) + .30 * x, -1, 0)).normalized(); far, lift = 7.0 + .34 * z, 1.5 + .09 * z; drop = o.z
        P_ = [o + g * far * t + Z * (4 * lift * t * (1 - t) - drop * t * t * .97) for t in [i / 9 for i in range(10)]]; b.tube(P_, [(.08, .08), (.18, .18), (.24, .24), (.27, .27), (.29, .29), (.29, .29), (.28, .28), (.25, .25), (.19, .19), (.06, .06)], 'tears', 7, sm=1)
        for t, w, r_ in ((.35, .5, .20), (.55, -.6, .26), (.72, .7, .24), (.88, -.55, .30), (.98, .5, .34)): p = o + g * far * t + Z * (4 * lift * t * (1 - t) - drop * t * t * .97) + V((-g.y, g.x, 0)) * w + Z * .35; b.ball(p, (r_, r_, r_ * 1.4), 'tears', 6, 5)
    b.bone = mouth; c, d = front(x, z - low * r, .20); b.disc(c, d, (.62 * r, .46 * r), 'xblack', n, bulge=.08 * r); b.ball(c + d * .10 * r + V((0, 0, -.20 * r)), (.34 * r, .10 * r, .18 * r), 'tongue', 10, 5)
FACES = ((-4.2, 6.45, 1.02), (0, 6.45, 1.05), (4.2, 6.45, 1.02), (-2.3, 10.35, 1.02), (2.3, 10.35, 1.02)); BOSS = (0, 14.55, 1.22)
def disguise(b):
    x, z, r = BOSS
    # the moustache, held by two strips of tape. One of them won't last
    c, d = front(0, 13.62, .42); b.bone = 'stache'
    for s in (1, -1): b.tube([c + V((s * .02, -.05, .06)), c + V((s * .62, -.02, .20)), c + V((s * 1.25, .22, .02)), c + V((s * 1.85, .62, .10)), c + V((s * 2.22, .85, .62))], [(.20, .24), (.30, .42), (.26, .36), (.16, .22), (.03, .04)], 'orange', 9, sm=3, ends=True)
    for s in (1, -1): b.box((1.25, .10, .46), 'plaster', .04, Matrix.Translation(c + V((s * 1.62, .10, .34))) @ rot('Z', s * 34) @ rot('Y', -s * 38), 1)
    # a bowler hat, a little too small
    b.bone = 'hat'; H_ = Matrix.Translation(V((0, -.75, TOP - .35))) @ rot('X', 5) @ rot('Y', 7); k = 1.0
    b.lathe([(1.35, .10), (1.75, .06), (2.15, .20), (2.32, .46), (2.24, .52), (2.02, .30), (1.70, .20), (1.44, .22)], 'navy', 26, H_); b.lathe([(1.44, .18), (1.47, .75)], 'coral', 26, H_, cap=False); b.lathe([(1.45, .72), (1.48, 1.20), (1.36, 1.75), (1.02, 2.18), (.50, 2.38), (0, 2.42)], 'navy', 26, H_)
    with b.on(H_): b.tube([(1.44, -.25, .5), (1.75, -.35, 1.0), (1.80, -.40, 1.7)], [(.05, .16), (.05, .22), (.02, .04)], 'yellow', 6, sm=2)
    # collar and tie on the storey below
    b.bone = 'tie'; c, d = front(0, 12.35, .30); down = (front(.9, 9.4, .25)[0] - c); down.x = 0; down.normalize(); F = frame(X, -down, X.cross(-down), c)      # it lies on his stomach
    with b.on(F):
        for s in (1, -1): b.prism([(0, .30), (s * 1.35, .62), (s * 1.45, .10), (s * .62, -.52)], .12, 'white', 'navy', .02)
        b.prism([(-.38, .34), (.38, .34), (.24, -.30), (-.24, -.30)], .34, 'hotpink', None, .06, T((0, 0, .12))); L_ = 3.5
        for i in range(5):
            w = lambda t: .26 + .42 * t; a, e = i / 5, (i + 1) / 5; b.prism([(-w(a), -.28 - L_ * a), (w(a), -.28 - L_ * a), (w(e), -.28 - L_ * e), (-w(e), -.28 - L_ * e)], .16, 'coral' if i % 2 == 0 else 'yellow', None, 0, T((0, 0, .16 + .10 * sin(pi * a))))
        b.prism([(-.68, -.28 - L_), (.68, -.28 - L_), (0, -1.05 - L_)], .16, 'coral', None, 0, T((0, 0, .16)))
def finished(file, names):
    """Finished parts that already use this map, as they are"""
    with bpy.data.libraries.load(os.path.join(ART, file)) as (x, y): y.objects = [n for n in names if n in x.objects]
    out = {}
    for o in y.objects:
        me = o.data.copy(); ob = bpy.data.objects.new(o.name.split('.')[0], me); COL.objects.link(ob); kinds = [next(k for k in MATS if k in m.name.lower()) for m in me.materials]
        for i, k in enumerate(kinds): me.materials[i] = MAT[k]
        me.uv_layers[0].name = 'UVMap'; [ob.vertex_groups.new(name=g.name) for g in o.vertex_groups] if not ob.vertex_groups else None; out[o.name.split('.')[0]] = ob
    return out
def dominant(o):
    n = [g.name for g in o.vertex_groups]; return [n[max(v.groups, key=lambda a: a.weight).group] if len(v.groups) else '' for v in o.data.vertices]
def rebind(o, names, rig):
    """Every point follows exactly one bone"""
    o.vertex_groups.clear(); G_ = {n: o.vertex_groups.new(name=n) for n in sorted(set(names))}
    for i, n in enumerate(names): G_[n].add([i], 1, 'REPLACE')
    o.parent = rig; m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rig
BABIES = ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker')
def grown_up():
    root = empty('GrownUp', size=2); bn = {'root': ((0, 0, 0), None), 'one': ((0, 0, 2.6), 'root'), 'two': ((0, -.9, 8.0), 'one'), 'three': ((0, -.8, 12.0), 'two'), 'hat': ((0, -.7, TOP - .1), 'three'), 'stache': (tuple(front(0, 13.62, .42)[0] + V((1.15, .1, .3))), 'three'), 'tie': (tuple(front(0, 12.35, .3)[0] + V((0, 0, .3))), 'two'), 'shot': (tuple(front(0, 9.6, .6)[0]), 'two')}     # shot carries no mesh: things can fly out of the quilt there
    for n, v in (('hem_F', (0, -5.2, 2.8)), ('hem_B', (0, 6.6, 2.8)), ('hem_L', (7.5, 0, 2.8)), ('hem_R', (-7.5, 0, 2.8))): bn[n] = (v, 'one')
    for s, n in ((1, 'L'), (-1, 'R')): bn['arm_' + n] = ((s * 3.6, -1.1, 10.5), 'two'); bn['fore_' + n] = ((s * 6.0, -2.0, 9.4), 'arm_' + n); bn['eye_' + n] = (tuple(front(BOSS[0] + s * BOSS[2] * .78, BOSS[1] + .15 * BOSS[2], .2)[0]), 'three')
    bn['mouth'] = (tuple(front(0, BOSS[1] - .95 * BOSS[2], .2)[0]), 'three'); bn['tears'] = (tuple(front(0, BOSS[1], .2)[0]), 'three')
    for i, (x, z, r) in enumerate(FACES): p = 'one' if i < 3 else 'two'; bn['eyes_%d' % (i + 1)] = (tuple(front(x, z + .15 * r, .15)[0]), p); bn['mouth_%d' % (i + 1)] = (tuple(front(x, z - .66 * r, .15)[0]), p); bn['tears_%d' % (i + 1)] = (tuple(front(x, z, .15)[0]), p)
    for i, (x, y) in enumerate(PRAMS): bn['pram_%d' % (i + 1)] = ((x, y, 0), 'root'); bn['baby_%d' % (i + 1)] = (tuple(V((x, y, 0)) + G * SEAT), 'pram_%d' % (i + 1)); bn['front_%d' % (i + 1)] = ((x, y - 1.12 * G, .60 * G), 'pram_%d' % (i + 1)); bn['back_%d' % (i + 1)] = ((x, y + 1.12 * G, .74 * G), 'pram_%d' % (i + 1))
    rig = armature('GrownUp_Rig', bone_table(bn), root); b = B(); quilt(b); sleeves(b); disguise(b); b.make('Quilt', rig=rig, sharp=70); b = B()
    peep(b, *BOSS, 'mouth', ('eye_L', 'eye_R'), 'tears', 18, 1.30)
    for i, (x, z, r) in enumerate(FACES): peep(b, x, z, r, 'mouth_%d' % (i + 1), 'eyes_%d' % (i + 1), 'tears_%d' % (i + 1), 14)
    b.make('Faces', rig=rig, sharp=50)
    # six real prams, exactly as big as the ones that follow the car, and all six babies
    parts = []; pram_ = finished('super-weapons/ghost-army.blend', ['Pram_LOD1'])['Pram_LOD1']; babies = borrow('last-weapons', 'roof-tower.blend', ['Baby_%s_LOD1' % n for n in BABIES], 'W6'); dom = dominant(pram_)
    for i, (x, y) in enumerate(PRAMS):
        o = pram_ if i == 5 else pram_.copy()
        if i < 5: o.data = pram_.data.copy(); COL.objects.link(o)
        o.modifiers.clear(); o.matrix_basis = I4; o.parent = None; o.data.transform(T((x, y, 0))); rebind(o, [('front_%d' if n in ('w_FL', 'w_FR') else 'back_%d' if n in ('w_BL', 'w_BR') else 'pram_%d') % (i + 1) for n in dom], rig); parts.append(o)
        f = babies['Baby_%s_LOD1' % BABIES[i]]; f.modifiers.clear(); f.matrix_basis = I4; f.parent = None; f.data.transform(T((x, y, 0)) @ Matrix.Scale(G, 4) @ Matrix.Translation(SEAT) @ Matrix.Scale(BABY, 4)); rebind(f, ['baby_%d' % (i + 1)] * len(f.data.vertices), rig); parts.append(f)
    join(parts, 'GrownUp_Prams'); C = lambda n: V(bn[n][0]); R3 = lambda e: rot('Z', e[2]) @ rot('Y', e[1]) @ rot('X', e[0])
    # ------------------------------------------------------------------ poses
    def pose_(sway=(0, 0, 0), t2=(0, 0, 0), t3=(0, 0, 0), sq=1, up=0, lift=0, hem=(0, 0, 0), hat=(0, 0, 0), arms=((0, 0), (0, 0)), fore=(0, 0), tie=(0, 0), stache=0, off=0, eyes=(1, 1), mouth=1, kids=(0,) * 5, kid_eye=1, kid_mouth=1, cry=0, kid_cry=0, jit=0, prams=None, roll=0, all_=1, flat=1, duck=.45):
        all_ = max(.02, all_); D = {'root': I4}; w = 1 / sqrt(sq); ONE = Matrix.Translation(Z * (up + lift)) @ at(C('one'), R3(sway) @ scl(w * all_, w * all_, sq * all_ * flat)); D['one'] = ONE; TWO = ONE @ at(C('two'), R3(t2)); D['two'] = D['shot'] = TWO; TOP_ = TWO @ at(C('three'), R3(t3)); D['three'] = TOP_
        D['hat'] = TOP_ @ at(C('hat'), scl(1, 1, 1 / flat) @ R3((hat[1], hat[2], 0)), Z * hat[0]); D['stache'] = TOP_ @ at(C('stache'), rot('Y', stache) @ rot('X', -.15 * abs(stache)), V((0, -off, 0))); D['tie'] = TWO @ at(C('tie'), rot('X', tie[0]) @ rot('Y', tie[1]))
        for n, v, o in (('hem_F', V((0, -1, 0)), hem[0]), ('hem_B', V((0, 1, 0)), hem[1]), ('hem_L', X, hem[2]), ('hem_R', -X, hem[2])): D[n] = ONE @ Matrix.Translation(v * o + Z * .55 * abs(o))
        for s, n, k in ((1, 'L', 0), (-1, 'R', 1)): D['arm_' + n] = TWO @ at(C('arm_' + n), rot('Y', -s * arms[k][0]) @ rot('X', arms[k][1])); D['fore_' + n] = D['arm_' + n] @ at(C('fore_' + n), rot('Y', -s * fore[k])); D['eye_' + n] = TOP_ @ at(C('eye_' + n), scl(eyes[0], 1, eyes[1]))
        D['mouth'] = TOP_ @ at(C('mouth'), scl(hold(mouth), 1, hold(mouth))); D['tears'] = TOP_ @ at(C('tears'), Matrix.Scale(hold(cry), 4))
        for i in range(5):
            P_ = ONE if i < 3 else TWO; q = 'eyes_%d' % (i + 1); e = hold(kids[i]); D[q] = P_ @ at(C(q), scl(e, 1 if e > .05 else .01, hold(kids[i] * kid_eye * (1 + .05 * jit * sin(i * 2.1))))); q = 'mouth_%d' % (i + 1); m = kids[i] * kid_mouth; D[q] = P_ @ at(C(q), scl(hold(m), 1 if m > .05 else .01, hold(m * (1 + .10 * jit * (-1) ** i)))); q = 'tears_%d' % (i + 1); D[q] = P_ @ at(C(q), Matrix.Scale(hold(kid_cry * kids[i] * (1 + .10 * jit * (-1) ** i)), 4))
        for i, (x, y) in enumerate(PRAMS):
            M = prams(i) if prams else I4; D['pram_%d' % (i + 1)] = M; D['baby_%d' % (i + 1)] = M @ at(C('baby_%d' % (i + 1)), scl(1, 1, duck))      # they keep their heads down under the quilt
            for n in ('front', 'back'): D['%s_%d' % (n, i + 1)] = M @ at(C('%s_%d' % (n, i + 1)), rot('X', roll))
        return D
    def bump(t):        # the prams rattle over the grass, each in its own time
        return lambda i: Matrix.Translation(Z * .10 * abs(sin(t + i * 1.1))) @ about((PRAMS[i][0], PRAMS[i][1], 0), rot('Y', 2.0 * sin(t + i * 1.7)))
    def march(f):       # very dignified, very wobbly. Every storey has its own idea of where they are going
        a = tau * (f - 1) / 36; s = sin(a); return pose_((2.0 * sin(2 * a), 4.5 * s, 2.5 * s), (2 * sin(2 * a - .5), -7.0 * sin(a - .5), 4 * s), (4 * sin(2 * a - 1), 8.5 * sin(a - 1.0), -5 * s), 1 + .022 * sin(2 * a), .10 + .10 * sin(2 * a), 0, (.25 + .22 * sin(2 * a - 1), .25 + .22 * sin(2 * a - 1.5), .22 + .20 * sin(2 * a - .8)),
            (.10 * abs(sin(a)), 3 * sin(2 * a - 1.5), 6 * sin(a - 1.5)), ((10 + 14 * sin(a - .6), 16 * s), (10 - 14 * sin(a - .6), -16 * s)), (14 + 12 * sin(2 * a - 1), 14 + 12 * sin(2 * a - 1)), (5 + 4 * sin(2 * a), 9 * sin(a - 1.2)), 2.5 * sin(2 * a - 1), 0, (1, 1), .55 + .08 * sin(2 * a), prams=bump(a), roll=360 * (f - 1) / 36)
    def boohoo(f):      # three beats of 0.6 s: a deep breath, BOO!, and then somebody inside notices how high up they are
        t = f - 1; b_ = keys(t, [(0, 0), (7, -.9), (11, 1.12), (14, .92), (19, 1), (25, .1), (30, 0), (54, 0)]); h = keys(t, [(28, 0), (33, 1), (47, 1), (53, 0)]); u = max(0, b_); j = sin(t * 2.4) * h; kid = tuple(keys(t, [(17 + 2 * n, 0), (20 + 2 * n, 1.25), (22 + 2 * n, 1), (48, 1), (53, 0)]) for n in (2, 0, 4, 1, 3)); a = tau * t / 54
        return pose_((-7 * b_ + 3 * h, 3.2 * j, 0), (-6 * b_ + 4 * h, -4.5 * j + 5 * sin(a), 0), (-9 * b_ + 9 * h, 6 * j - 5 * sin(a), 5 * j), 1 + .17 * b_ - .05 * h + .02 * j, .10 + .25 * h * abs(sin(t * 1.2)), 0, (.25 + 2.0 * u + .4 * h, .25 + 1.7 * u + .4 * h, .22 + 2.1 * u + .4 * h),
            (1.6 * keys(t, [(9, 0), (13, 1), (18, .1), (31, 0), (35, .8), (40, .2), (50, 0)]) , -14 * u + 4 * j, 7 * j), ((10 + 70 * u + 40 * h + 16 * j, -14 * u), (10 + 70 * u + 40 * h - 16 * j, -14 * u)), (14 + 26 * u + 30 * h, 14 + 26 * u + 30 * h), (5 + 46 * u + 10 * h, 12 * j), 2.5 * sin(-1) * (1 - h) * (1 - u) + 74 * h + 6 * j, .5 * u + .3 * h, (1 + .30 * u, 1 + .38 * u - .52 * h), .55 + .95 * u + 1.05 * h + .1 * j, kid, 1 - .55 * h, .75 + .95 * h, h * (1 + .06 * j), h, j,
            prams=lambda i: Matrix.Translation(Z * (.35 * u + .18 * h * abs(sin(t * 1.5 + i))) ) @ about((PRAMS[i][0], PRAMS[i][1], 0), rot('X', -7 * u) @ rot('Y', 3 * j * (-1) ** i)), roll=360 * t / 54)
    STAR = [atan2(x * 1.0, -y) for x, y in PRAMS]       # where each pram drives to, front ones to the front
    def spot(i, u, s=1, turn=1):
        x, y = PRAMS[i]; a = (-60, 0, 60, -120, 180, 120)[i]; e = V((sin(radians(a)), -cos(radians(a)), 0)) * 12.5; p = V((x, y, 0)).lerp(e, u); return Matrix.Translation(p) @ rot('Z', a * turn if i != 4 else 180 * turn) @ Matrix.Scale(hold(s), 4) @ Matrix.Translation(-V((x, y, 0)))
    def appear(f):      # six prams race in from all sides, the quilt comes down on them, and up goes the pile. Hat on, moustache on
        t = f - 1; go = smoothstep(2, 15, t); fall = smoothstep(8, 17, t); s = keys(t, [(0, 0), (4, 1.1), (6, 1)]); rise = keys(t, [(8, .34), (17, .22), (24, 1.10), (28, .96), (32, 1)]); o = keys(t, [(7, 0), (10, 1.0)])
        return pose_((0, 5 * sin(t * .5) * (1 - smoothstep(22, 36, t)), 0), (0, -8 * sin(t * .5 - .5) * (1 - smoothstep(24, 36, t)), 0), (0, 10 * sin(t * .5 - 1) * (1 - smoothstep(26, 36, t)), 0), 1, .10 + 2.3 * keys(t, [(9, 0), (15, 1), (18, 1), (23, 0)]), 17 * (1 - fall) ** 1.4, tuple(k + 2.4 * keys(t, [(8, 1), (15, 1), (19, -.1), (24, .25), (30, 0)]) for k in (.25, .25, .22)),
            (keys(t, [(20, 14), (30, 0)]), 0, 360 * (1 - smoothstep(20, 30, t))), ((10 + 60 * keys(t, [(10, 1), (18, 1), (24, .8), (32, 0)]), 0),) * 2, (14, 14), (5 + 40 * keys(t, [(17, 0), (22, 1), (30, 0)]), 0), 2.5 * sin(-1) + 90 * keys(t, [(24, 1), (31, 0)]), 3 * keys(t, [(26, 1), (32, 0)]), (1, keys(t, [(18, .06), (24, 1.35), (28, 1)])), keys(t, [(18, .1), (24, 1.2), (30, .55)]), prams=lambda i: spot(i, 1 - go, s, 1 - smoothstep(6, 15, t)), roll=540 * go + 180 * (1 if t >= 36 else t / 36), all_=o, flat=rise, duck=keys(t, [(11, 1), (15, .30), (22, .30), (28, .45)]))
    def burst(f):       # it was a good plan. The quilt goes up like a balloon that somebody let go of, and six prams go everywhere
        t = f - 1; w = keys(t, [(0, 0), (6, 1)]); j = sin(t * 2.4) * w; go = keys(t, [(12, 0), (30, 1)]); fly = smoothstep(11, 38, t); sq = keys(t, [(0, 1), (8, .72), (12, .66), (15, 1.30), (19, 1)]); o = keys(t, [(17, 1), (39, .02)]); kid = (keys(t, [(0, 0), (4, 1.2), (6, 1)]),) * 5; hop = 2.2 * 4 * go * (1 - go)
        return pose_((0, 3 * j + 420 * fly ** 1.5, 0), (0, -5 * j - 20 * sin(t * .9) * fly, 0), (6 * w, 7 * j + 26 * sin(t * .9 - 1) * fly, 0), sq, .10, 26 * fly ** 1.2, tuple(k + .3 * w + 2.6 * keys(t, [(11, 0), (15, 1), (26, .5)]) for k in (.25, .25, .22)), (.3 * w + 12 * smoothstep(11, 30, t), 0, 200 * smoothstep(11, 38, t)), ((10 + 45 * w + 16 * j + 45 * smoothstep(11, 15, t), 0), (10 + 45 * w - 16 * j + 45 * smoothstep(11, 15, t), 0)), (14 + 30 * w,) * 2, (5 + 10 * w + 60 * smoothstep(11, 16, t), 14 * j), 2.5 * sin(-1) * (1 - w) + 74 * w + 200 * fly, 6 * fly, (1 + .15 * w, 1 - .40 * w), .55 + 1.05 * w, kid, .5, 1.6, w * (1 - smoothstep(14, 22, t)), w * (1 - smoothstep(14, 22, t)), j,
            prams=lambda i: Matrix.Translation(Z * hop) @ spot(i, go, 1, smoothstep(10, 17, t)), roll=720 * go, all_=o, duck=keys(t, [(10, .45), (14, 1.12), (17, 1)]))
    def joined(fn, first, last=None):
        # the other clips start and end in the first picture of the walk, so they follow each other without a jump
        home = march(1)
        def g(f):
            D, t = fn(f), f - 1; w = max(1 - smoothstep(0, 5, t) if first else 0, smoothstep(last - 6, last, t) if last else 0)
            if not w: return D
            N = {n: Matrix([D[n][r] * (1 - w) + home[n][r] * w for r in range(4)]) for n in D}
            for n in N:
                if n.startswith(('front_', 'back_')): p = 'pram_' + n[-1]; N[n] = N[p] @ D[p].inverted() @ D[n]      # the wheels keep turning
            return N
        return g
    for n, l, fn in (('GrownUp_March', 37, march), ('GrownUp_BooHoo', 55, joined(boohoo, True, 54)), ('GrownUp_Appear', 37, joined(appear, False, 36)), ('GrownUp_Burst', 41, joined(burst, True))): clip(rig, n, l, lambda f, fn=fn: move(rig, fn(f)), 1)
    rest(rig); return root
LODS = {'Quilt': (.42, .14), 'Faces': (.42, .20), 'GrownUp_Prams': (.42, .16)}; KEEP = ('hat', 'stache', 'eye_L', 'eye_R', 'mouth', 'tie') + tuple('%s_%d' % (a, i) for a in ('eyes', 'mouth') for i in range(1, 6))
def build_grown_up(layout=True): collection('05 The Grown-Up'); grown_up()
