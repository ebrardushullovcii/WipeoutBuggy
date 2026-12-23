"""Two giant hands of water that grow out of the ends of the personal wave. Run by package.py after kit.py.

The left hand is modelled flat and straight: fingers towards -Y, back of the hand up, thumb towards the car.
The right one is its mirror image. The arms are stretchy: six bones sit on a curve between shoulder and wrist.
"""
import numpy as np

WRIST = V((4.2, -1.4, 2.6))                                      # of the left hand, at rest
ARM = (6.0, 5.0, 4.0, 2.9, 1.8, .7)                              # the six arm bones, metres behind the wrist
FINGERS = {                                                      # knuckle, direction, length, radius at the knuckle and the tip
    'f1': ((.86, -1.95, .02), (.24, -1, 0), 1.55, .40, .37),
    'f2': ((.02, -2.12, .06), (.0, -1, 0), 1.95, .43, .40),
    'f3': ((-.82, -1.95, .02), (-.24, -1, 0), 1.75, .42, .39),
    'th': ((-.92, -.62, -.10), (-.92, -.72, -.10), 1.45, .45, .42),
}
JOINT = (.0, .40, .72)                                           # where the three bones of a finger start
SHOULDER = V((3.0, 1.95, -.45))


def finger(k):
    p, d, l, r0, r1 = FINGERS[k]
    return V(p), V(d).normalized(), l, r0, r1


def bone_heads():
    d = {'root': ((0, 0, 0), None), 'heap': ((0, -6.4, 0), 'root')}
    for s, t in ((1, '_L'), (-1, '_R')):
        at = lambda p: (s * (WRIST.x + p[0]), WRIST.y + p[1], WRIST.z + p[2])
        for i, y in enumerate(ARM): d['arm%d%s' % (i + 1, t)] = (at((0, y, 0)), 'root')
        d['hand' + t] = (at((0, 0, 0)), 'root')
        d['grip' + t] = (at((0, -1.5, -.75)), 'hand' + t)        # the middle of the palm, to hang a surfer on
        for k in FINGERS:
            p, u, l, _, _ = finger(k); par = 'hand' + t
            for j, q in enumerate(JOINT): n = '%s%s%s' % (k, 'abc'[j], t); d[n] = (at(p + u * l * q), par); par = n
    return d


def water(p, n):
    """Skin weights and the place in the water map for a point of the left hand, in the hand's own space."""
    # how much the point belongs to each finger, and how far along it is
    best = None
    for k in FINGERS:
        o, u, l, r0, r1 = finger(k); q = p - o; a = q.dot(u); off = (q - u * a).length; near = smoothstep(r0 * 1.9, r0 * .95, off)
        own = smoothstep(-.30, .30, a) * near if k != 'th' else smoothstep(-.10, .55, a) * near
        if best is None or own > best[1]: best = (k, own, a, q - u * a, u, l, r0)
    k, own, a, off, u, l, r = best
    w = {}
    if own > 0:
        e = a / l; s1 = smoothstep(JOINT[1] - .13, JOINT[1] + .13, e); s2 = smoothstep(JOINT[2] - .11, JOINT[2] + .11, e)
        w = {k + 'a': own * (1 - s1), k + 'b': own * s1 * (1 - s2), k + 'c': own * s1 * s2}
    rest = 1 - own; h = smoothstep(.75, -.30, p.y); w['hand'] = rest * h; arm = rest * (1 - h)
    y = max(ARM[-1], min(ARM[0], p.y))
    for i in range(5):
        if ARM[i + 1] <= y <= ARM[i]:
            t = smoothstep(ARM[i + 1], ARM[i], y); w['arm%d' % (i + 1)] = arm * t; w['arm%d' % (i + 2)] = arm * (1 - t); break
    w = {b: x for b, x in w.items() if x > .004}; top = dict(sorted(w.items(), key=lambda x: -x[1])[:4]); s = sum(top.values()); w = {b: x / s for b, x in top.items()}
    # the map runs from deep blue at V = 0 to foam at 1: palms are deep, backs are light. U flows from the shoulder to the fingertips
    wide = interp([(-2.4, 1.25), (-1.2, 1.22), (0, .72), (6, .95)], p.y); flat = interp([(-2.4, .52), (-1.2, .60), (0, .66), (6, .95)], p.y)
    lift = lambda x, z: atan2(z, abs(x) + 1e-6) / pi + .5
    side = u.cross(Z).normalized(); v = lift(p.x / wide, p.z / flat) * rest + lift(off.dot(side) / r, off.dot(Z) / r) * own
    along = (6 - p.y) * rest + (6 - finger(k)[0].y + a) * own
    return w, (along * .20, .05 + .69 * v - .10 * own * smoothstep(.45, 1, a / l))


def interp(tab, x):
    if x <= tab[0][0]: return tab[0][1]
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return tab[-1][1]


def left_hand(b):
    """Everything of the left hand, in its own space with the wrist at the origin."""
    F_ = fields(); S = []
    S.append(('+', F_.chain([(0, 6.2, 0), (0, 4, 0), (0, 1.6, 0), (0, .2, 0)], [1.0, .84, .72, .66], .3), 0))
    S.append(('+', F_.ell((0, -1.10, 0), (1.27, 1.32, .60)), .55))
    S.append(('+', F_.ell((-.62, -.55, -.22), (.62, .85, .50)), .4))           # ball of the thumb
    S.append(('+', F_.ell((.62, -.70, -.20), (.50, .85, .44)), .4))            # heel of the hand
    for k in FINGERS:
        p, u, l, r0, r1 = finger(k); at = lambda t: tuple(p + u * l * t)
        S.append(('+', F_.chain([at(-.12), at(JOINT[1]), at(JOINT[2]), at(1)], [r0, r0 * .97, r1 * .93, r1], .12), .30))
        for t, r in ((JOINT[1], r0 * 1.04), (JOINT[2], r0)): S.append(('+', F_.ell(at(t), r), .10))      # knuckles
    S.append(('-', F_.ell((-.05, -1.25, -1.02), (.85, .95, .55)), .5))         # hollow of the palm
    mat = bpy.data.materials.new('x'); o = F_.solid('hand', S, 5200, mat, .055, .15)
    # the shoulder end stays open, it is under water
    me = o.data; N = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    pts = [v.co.copy() for v in me.vertices]; data = [water(p, V(n)) for p, n in zip(pts, N)]; b.mat = 'water'; ids = [b.vt(p, d[0]) for p, d in zip(pts, data)]
    for f in me.polygons:
        if min(pts[i].y for i in f.vertices) > 6.0: continue
        b.fc([ids[i] for i in f.vertices], 'WATER', [data[i][1] for i in f.vertices])
    bpy.data.objects.remove(o); bpy.data.materials.remove(mat); b.mat = 'paint'
    foam(b)


def foam(b):
    rnd_ = random.Random(8)
    for k in FINGERS:       # foam fingernails: a fat rounded plate that hugs the finger, with bubbles along the cuticle
        p, u, l, r0, r1 = finger(k); side = u.cross(Z).normalized() ; up = side.cross(u).normalized(); up = up if up.z > 0 else -up
        b.bone = k + 'c'; R = r1 * 1.02; n, m = 12, 8; v0, f0 = len(b.v), len(b.f); G = []
        for lay in (0, 1):
            for j in range(m + 1):
                t = j / m; row = []
                for i in range(n + 1):
                    e = 2 * i / n - 1; half = 47 * (1 - .22 * abs(2 * t - 1) ** 3); g = radians(e * half); lift = (.02 if lay == 0 else .125 * (1 - abs(e) ** 5) * (1 - abs(2 * t - 1) ** 6) + .03)
                    drop = smoothstep(.62, 1.05, t); a = l * .70 + t * (l * .30 + r1 * .92 - abs(e) ** 2.4 * .17)       # past the fingertip, rounded in front
                    c = max(.0, a - l) / R; rr = (R + lift) * (sqrt(max(.0, 1 - min(1, c * .62) ** 2))); row.append(b.vt(p + u * a + side * sin(g) * rr + up * cos(g) * rr))
                G.append(row)
        for a, c in [(j, j + 1) for j in range(m)]:
            for i in range(n): b.fc([G[m + 1 + a][i], G[m + 1 + a][i + 1], G[m + 1 + c][i + 1], G[m + 1 + c][i]], 'white')
        edge = [G[0][i] for i in range(n + 1)] + [G[j][n] for j in range(1, m + 1)] + [G[m][i] for i in range(n - 1, -1, -1)] + [G[j][0] for j in range(m - 1, 0, -1)]
        top = [G[m + 1][i] for i in range(n + 1)] + [G[m + 1 + j][n] for j in range(1, m + 1)] + [G[2 * m + 1][i] for i in range(n - 1, -1, -1)] + [G[m + 1 + j][0] for j in range(m - 1, 0, -1)]
        for i in range(len(edge)): q = (i + 1) % len(edge); b.fc([edge[i], edge[q], top[q], top[i]], 'white')
        b.close(v0, f0, up)
        for i in range(6):
            g = radians(-54 + 108 * i / 5); q = p + u * (l * .70 - .05 * cos(g * 1.4)) + (side * sin(g) + up * cos(g)) * R * 1.0; b.ball(q, (.115 + .025 * (i % 2),) * 3, 'foam', 8, 6)
    # cuff of foam, like lace on a sleeve
    b.bone = {'arm6': .55, 'hand': .45}
    for ring, (y, r, q, n) in enumerate(((.60, .72, .27, 11), (.98, .82, .31, 11))):
        for i in range(n):
            t = tau * (i + .5 * ring) / n; k = q * (1 + .22 * sin(i * 2.7 + ring)); b.ball((sin(t) * r, y + .06 * sin(i * 1.9), cos(t) * r), (k, k * .95, k), 'foam', 11, 8)
    # drops running off the underside of the arm
    for i in range(9):
        y = rnd_.uniform(1.4, 5.2); x = rnd_.uniform(-.5, .5); b.bone = 'arm%d' % (2 if y > 4.5 else 3 if y > 3.4 else 4 if y > 2.3 else 5); r = rnd_.uniform(.07, .14); b.ball((x, y, -.98 - rnd_.uniform(.05, .45)), (r, r, r * 1.35), 'foam' if i % 3 else 'aqua', 7, 5)
    # where the arm leaves the wave: a collar of splashing foam
    b.bone = 'arm1'
    for i in range(13): t = tau * i / 13; k = .36 * (1 + .22 * sin(i * 2.3)); b.ball((sin(t) * 1.10, 5.42 + .20 * sin(i * 1.7), cos(t) * 1.10), k, 'foam', 12, 8)
    for i in range(7): t = tau * (i + .4) / 7; k = .24 * (1 + .3 * sin(i * 3.1)); b.ball((sin(t) * 1.16, 4.95 + .16 * sin(i * 2.9), cos(t) * 1.16), k, 'foam', 9, 6)


def lifebuoy(b):
    """The left hand is taken: a lifebuoy as a wedding ring."""
    p, u, l, r0, _ = finger('f1'); b.bone = 'f1a'; c = p + u * l * .20
    M = Matrix.Translation(c) @ u.to_track_quat('Z', 'X').to_matrix().to_4x4(); b.ring((0, 0, 0), r0 + .07, .155, lambda i, j: 'red' if (i // 3) % 2 else 'cream', 24, 8, M)


def starfish(b):
    """The right hand wears a starfish."""
    p, u, l, r0, _ = finger('f2'); b.bone = 'f2a'; c = p + u * l * .20; M = Matrix.Translation(c) @ u.to_track_quat('Z', 'X').to_matrix().to_4x4()
    b.ring((0, 0, 0), r0 + .05, .085, 'gold', 20, 6, M)
    with b.on(Matrix.Translation(c + Z * (r0 + .20))):
        pts = []
        for i in range(10): t = tau * i / 10; q = (.56 if i % 2 == 0 else .25); pts.append((sin(t) * q, cos(t) * q))
        b.prism(pts, .17, 'orange', 'coral', .06)
        for i in range(5): t = tau * i / 5; b.ball((sin(t) * .27, cos(t) * .27, .085), .05, 'cream', 6, 4)
        b.ball((0, 0, .08), .075, 'cream', 7, 4)


# ------------------------------------------------------------------ movement
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


def track(K, f):
    """K: (frame, ease, values...). ease: s soft, o fast then slow, i slow then fast. Values may be numbers or tuples."""
    if f <= K[0][0]: return K[0][2:]
    for p, q in zip(K, K[1:]):
        if f <= q[0]:
            t = (f - p[0]) / (q[0] - p[0]); t = {'s': t * t * (3 - 2 * t), 'o': 1 - (1 - t) ** 2.2, 'i': t ** 2.2}[q[1]]
            return tuple(lerp(a, b, t) if isinstance(a, tuple) else a + (b - a) * t for a, b in zip(p[2:], q[2:]))
    return K[-1][2:]


def orient(fwd, up):
    """Turns the rest pose, fingers -Y and back of the hand +Z, into these two directions."""
    y = -V(fwd).normalized(); z = V(up); z = (z - y * z.dot(y)).normalized(); return Matrix((y.cross(z), y, z)).transposed()


READY = ((4.45, -.9, 3.55), (-.16, -.66, .74), (.14, .74, .66), (6, 15, 14), 5., 2., 1.)


def pose(arm, f, state):
    """state(f, side) -> wrist, direction of the fingers, back of the hand, bend of the three joints, spread, thumb, size"""
    heads = bone_heads(); D = {'root': I4.copy(), 'heap': I4.copy()}
    for s, t in ((1, '_L'), (-1, '_R')):
        w, fwd, up, bend, spread, thumb, size = state(f, s); flip = Matrix.Diagonal((s, 1, 1)); W = V(w)
        R = orient(fwd, up); local = {}
        # everything is worked out for the left side and mirrored at the end
        wr = WRIST; H = Matrix.Translation(W) @ R.to_4x4() @ Matrix.Scale(size, 4) @ Matrix.Translation(-wr); local['hand'] = H; local['grip'] = H
        for k in FINGERS:
            p, u, l, _, _ = finger(k); par = H; ax = u.cross(Z).normalized(); phase = {'f1': 0, 'f2': 1.1, 'f3': 2.2, 'th': 3.0}[k] + (0 if s > 0 else 1.7)
            if k == 'th': ang = (thumb * .5, thumb, thumb); wig = 4
            else: ang = bend; wig = 11
            for j in range(3):
                c = wr + p + u * l * JOINT[j]; a = -(ang[j] + wiggle(f, phase - j * .5) * wig * (1 if j else .7)); M = Matrix.Rotation(radians(a), 4, ax)
                if j == 0 and k != 'th': M = Matrix.Rotation(radians({'f1': 1, 'f2': 0, 'f3': -1}[k] * spread), 4, Z) @ M
                par = par @ about(c, M); local[k + 'abc'[j]] = par
        # the arm: a curve from the shoulder, up and out of the wave, into the back of the wrist
        S0 = SHOULDER; back = -(R @ V((0, -1, 0))); far = (W - S0).length; lean = .8 * smoothstep(4.5, 11, far); T0 = V((.55, .25, 1)).normalized().lerp((W - S0).normalized() + V((.35, 0, .45)), lean).normalized() * far * (1.05 - .35 * lean); T1 = -back * far * 1.0
        def at(q): return S0 * (2 * q ** 3 - 3 * q * q + 1) + T0 * (q ** 3 - 2 * q * q + q) + W * (3 * q * q - 2 * q ** 3) + T1 * (q ** 3 - q * q)
        # one frame carried down the curve from the wrist, so the arm never twists
        N = 40; pts = [at(i / N) for i in range(N + 1)]; ups = [None] * (N + 1); ups[N] = V(R.col[2]); dirs = [(pts[min(N, i + 1)] - pts[max(0, i - 1)]).normalized() for i in range(N + 1)]
        for i in range(N - 1, -1, -1): ups[i] = dirs[i + 1].rotation_difference(dirs[i]) @ ups[i + 1]
        thick = size * max(.74, min(1.10, (ARM[0] / max(1, far * 1.15)) ** .35))
        run = [0.]
        for a, c in zip(pts, pts[1:]): run.append(run[-1] + (c - a).length)
        for i, y in enumerate(ARM):         # the bones share the length of the curve evenly, so the water stretches evenly
            j = min(range(N + 1), key=lambda k: abs(run[k] - run[-1] * (1 - y / ARM[0]))); q = j / N; local['arm%d' % (i + 1)] = Matrix.Translation(at(q)) @ orient(dirs[j], ups[j]).to_4x4() @ scl(thick, 1, thick) @ Matrix.Translation(-(wr + Y * y))
        for n, M in local.items():
            if s < 0: m4 = flip.to_4x4(); M = m4 @ M @ m4
            D[n + t] = M
    move(arm, D)


def wiggle(f, ph): return sin(tau * f / 24 * WIG[0] + ph) * WIG[1]
WIG = [1, 1.]


def build_hands():
    root = empty('GrabbyWater'); heads = bone_heads(); rig = armature('GrabbyWater_Rig', bone_table(heads), root)
    l = B(); left_hand(l); r = B(); r.v, r.f, r.uv, r.mi, r.w = [p.copy() for p in l.v], [list(f) for f in l.f], [[a, list(u) if u else u] for a, u in l.uv], list(l.mi), list(l.w)
    lifebuoy(l); starfish(r); out = B()
    for b, s, t in ((l, 1, '_L'), (r, -1, '_R')):
        n = len(out.v); out.v += [V((s * (p.x + WRIST.x), p.y + WRIST.y, p.z + WRIST.z)) for p in b.v]
        out.w += [{k + t: x for k, x in (w if isinstance(w, dict) else {w: 1}).items()} for w in b.w]
        out.f += [[i + n for i in (f if s > 0 else f[::-1])] for f in b.f]; out.uv += [[a, (u if s > 0 else u[::-1])] for a, u in b.uv]; out.mi += b.mi
    ob = out.make('GrabbyWater_Mesh', None, rig=rig, sharp=88)

    def ready(f, s):
        a = tau * (f - 1) / 48; k = s * .9; (x, y, z), fw, up, bend, sp, th, size = READY
        return (x + .16 * sin(a + k), y + .22 * sin(a + k + 1), z + .24 * sin(2 * a + k)), (fw[0], fw[1], fw[2] + .07 * sin(2 * a + k - .8)), (up[0] + .10 * sin(a + k), up[1], up[2]), bend, sp, th, size

    def grab(f, s):
        r0 = ready(1, s); f = f if s > 0 or f <= 8 or f >= 62 else f - 1        # the right hand is a frame behind
        K = [(1, 's', *r0),
             (9, 'o', (5.0, .5, 5.0), (.05, -.62, .78), (.12, .78, .62), (2, 8, 6), 13., -8., 1.08),            # wind up, fingers wide
             (13, 's', (5.2, .2, 5.3), (.05, -.60, .80), (.12, .80, .60), (-4, 4, 4), 16., -12., 1.10),
             (22, 'i', (5.6, -8.2, 3.3), (-.25, -.95, -.30), (.35, -.30, .95), (14, 18, 14), 10., 6., 1.10),     # out over their heads
             (27, 'o', (4.9, -10.9, 1.60), (-.80, -.55, -.05), (.45, -.85, .10), (12, 16, 12), 6., 2., 1.12),   # down behind them, thumbs up
             (32, 's', (4.35, -10.9, 1.45), (-1, .10, .0), (.0, -1, -.08), (12, 12, 8), 2., -4., 1.10),        # closed, palms towards the car
             (48, 's', (4.20, -7.8, 1.40), (-.98, .14, .02), (.0, -.96, -.28), (13, 13, 9), 2., -4., 1.06),     # rake them in
             (52, 'o', (3.85, -7.3, 1.50), (-.97, .16, .06), (.0, -.92, -.40), (18, 20, 14), 0., 4., 1.06),      # squeeze
             (56, 's', (4.10, -7.6, 1.45), (-.98, .16, .03), (.0, -.95, -.32), (13, 13, 9), 1., -2., 1.06),
             (60, 'o', (3.85, -7.3, 1.50), (-.97, .16, .06), (.0, -.92, -.40), (18, 20, 14), 0., 4., 1.06),
             (66, 's', (4.3, -5.6, 2.9), (-.55, -.80, .20), (.25, -.10, 1), (6, 12, 10), 10., 2., 1.03),         # let go
             (76, 's', *r0)]
        return track(K, f)

    def still_ready(f, s): return ready(1, s)

    def rise(f, s):
        r0 = ready(1, s); g = f - (0 if s > 0 else 2) * (1 if f < 21 else 0)
        return track([(1, 's', (3.0, 1.6, -3.0), (.0, -.10, 1), (.1, 1, .1), (60, 70, 50), 0., 40., .55), (11, 'o', (4.1, .1, 4.9), (.0, -.35, 1), (.1, 1, .3), (10, 12, 10), 12., -6., 1.08), (15, 's', (4.2, -.3, 4.6), (.0, -.6, .8), (.1, .8, .6), (0, 4, 4), 14., -10., 1.08), (22, 's', *r0)], g)

    def sink(f, s):
        r0 = ready(1, s); return track([(1, 's', *r0), (6, 'o', (4.4, -1.2, 4.0), (-.1, -.8, .5), (.2, .5, .8), (4, 8, 8), 12., -4., 1.04), (17, 'i', (3.0, 1.6, -3.4), (.0, -.10, 1), (.1, 1, .1), (50, 60, 40), 0., 30., .55)], f)
    WIG[:] = [1, 1.]; clip(rig, 'Hands_Ready', 49, lambda f: pose(rig, f - 1, lambda _, s: ready(f, s)), 1)
    def fade(f, a, b): return max(0, 1 - max(0, f - a) / 6) if f < b else min(1, (f - b) / 6)
    def play(name, n, fn, a, b):
        def go(f): WIG[1] = fade(f, a, b); pose(rig, f - 1 if f < b else f - n, lambda _, s: fn(f, s))      # the wiggle ends on frame 1 of the loop
        clip(rig, name, n, go, 1); WIG[1] = 1.
    play('Hands_Grab', 76, grab, 4, 68); play('Hands_Rise', 22, rise, -9, 15); play('Hands_Sink', 17, sink, 3, 99)
    pose(rig, 0, still_ready); return root


def dizzy():
    """What circles over a dizzy surfer: two starfish, two drops and a tiny lifebuoy on a ring of foam bubbles. The root is the middle of the ring."""
    root = empty('DizzyRing'); rig = armature('DizzyRing_Rig', bone_table({'root': ((0, 0, 0), None), 'spin': ((0, 0, 0), 'root'), **{'thing_%d' % (i + 1): ((.52 * sin(tau * i / 5), .52 * cos(tau * i / 5), 0), 'spin') for i in range(5)}}), root)
    b = B(); at = lambda i: V((.52 * sin(tau * i / 5), .52 * cos(tau * i / 5), 0))
    for i in (0, 2):
        b.bone = 'thing_%d' % (i + 1)
        with b.on(aim(at(i), at(i))): b.prism(star(.22, .46), .085, 'yellow' if i else 'orange', 'gold' if i else 'coral', .028); b.ball((-.055, .02, .045), .026, 'ink', 6, 4); b.ball((.055, .02, .045), .026, 'ink', 6, 4)
    for i in (1, 3):
        b.bone = 'thing_%d' % (i + 1); b.lathe([(0, -.13), (.075, -.105), (.115, -.03), (.095, .05), (.045, .13), (0, .21)], 'aqua', 10, T(at(i)))
    b.bone = 'thing_5'
    b.ring((0, 0, 0), .115, .05, lambda i, j: 'red' if (i // 2) % 2 else 'cream', 16, 6, aim(at(4), at(4)))
    b.bone = 'spin'
    for i in range(10): t = tau * (i + .5) / 10; r = .035 + .018 * (i % 2); b.ball((.52 * sin(t), .52 * cos(t), .03 * sin(i * 2.1)), r, 'foam', 7, 5)
    ob = b.make('DizzyRing_Mesh', None, rig=rig, sharp=60)

    def go(f):
        a = tau * (f - 1) / 48; tilt = rot('X', 11 * sin(a)) @ rot('Y', 11 * cos(a)); D = {'root': I4.copy(), 'spin': tilt @ rot('Z', -360 * (f - 1) / 48)}
        for i in range(5): D['thing_%d' % (i + 1)] = D['spin'] @ Matrix.Translation(Z * .06 * sin(3 * a + i * 2.5)) @ about(at(i), rot(at(i), 16 * sin(2 * a + i)))
        move(rig, D)
    clip(rig, 'Dizzy_Loop', 49, go, 1); return root
