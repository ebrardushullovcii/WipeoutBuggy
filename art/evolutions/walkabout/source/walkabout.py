"""Walkabout, the evolved black hole drain: whoever lives down there has come up to eat.

The root is the middle of the pool, on the ground, exactly like the drain's. The pool reaches 4 m and it moves along -Y.
One unit is one metre.
"""

GROUND, LOOK_AT = 0.0, ((0, .7, 1.45), 6.6)
MOUTH = V((0, -.30, 1.22))                       # middle of the mouth
TILT = 40                                        # how far the mouth leans forward
UP_ = V((0, cos(radians(TILT)), sin(radians(TILT))))       # across the mouth, from the lower lip to the upper one
OUT_ = V((0, -sin(radians(TILT)), cos(radians(TILT))))     # out of the mouth
WIDE, HIGH = 1.46, 1.10
EYE = {1: V((.72, .02, 3.34)), -1: V((-.80, .06, 3.14))}   # one a little lower, because he is not a morning person
EYE_R = {1: .50, -1: .46}
STALK = {s: [V((s * .52, .82, 1.72)), V((s * .66, 1.12, 2.10)), V((s * .80, .92, 2.58)), EYE[s] + V((0, .16, -.34))] for s in (1, -1)}
PLUG = V((.35, 5.05, .69))
RING = V((0, .16, .20))
RING_R = 1.92
POOL = [(1.2, .16), (1.6, .15), (2.0, .13), (2.6, .13), (3.1, .16), (3.5, .20), (3.8, .19), (4.05, .10), (4.28, .0)]
TONGUE = [(0, .10, .80), (0, -.62, .86), (0, -1.22, .98), (0, -1.66, .78), (0, -1.92, .54), (0, -2.28, .42), (0, -2.80, .41), (0, -3.16, .52)]
JUNK = [(2.55, 20), (2.95, 150), (3.05, 262)]    # radius and angle of what people lose


def lip(a, k=1, n=0):
    """Middle line of the lips. a = 0 is the lower lip, pi the upper one, pi / 2 the corner on his left (+X)."""
    c = cos(a); s_ = -HIGH * copysign(abs(c) ** 1.22, c) - .10 * exp(-((a % tau - pi) / .22) ** 2)          # with a small dip in the middle of the upper lip
    return MOUTH + X * WIDE * sin(a) * k + UP_ * s_ * k + OUT_ * n


def lip_r(a):
    """How thick the lips are."""
    a = (a + pi) % tau - pi; up = abs(abs(a) - pi)
    return .15 + .27 * exp(-(a / .85) ** 2) + .21 * exp(-((up - .52) / .42) ** 2) + .06 * exp(-(up / .30) ** 2)


def lip_weights(a, share=1, rest_='body'):
    c, s_ = cos(a), sin(a); w = {'lip_low': max(0, c) ** 2, 'lip_up': max(0, -c) ** 2, 'lip_L': max(0, s_) ** 2, 'lip_R': max(0, -s_) ** 2}
    w = {k: v * share for k, v in w.items() if v * share > .004}; w[rest_] = max(0, 1 - sum(w.values()))
    return {k: v for k, v in w.items() if v > .001} if len(w) < 5 else dict(sorted(w.items(), key=lambda q: -q[1])[:4])


def normal(w):
    t = sum(w.values()); return {k: v / t for k, v in w.items()}


def sheet(b, G, region, out=None, uv=None, W_=None):
    """A closed strip of rings. G[i][j]: points, j runs round. uv(j / n, i / m)."""
    v0, f0 = len(b.v), len(b.f); m, n = len(G) - 1, len(G[0]); I = [[b.vt(p, W_[i][j] if W_ else None) for j, p in enumerate(g)] for i, g in enumerate(G)]
    uv = uv or (lambda u, v: (u, v))
    for i in range(m):
        for j in range(n): k = (j + 1) % n; b.fc([I[i][j], I[i][k], I[i + 1][k], I[i + 1][j]], region, [uv(j / n, i / m), uv((j + 1) / n, i / m), uv((j + 1) / n, (i + 1) / m), uv(j / n, (i + 1) / m)])
    if out is not None and sum((b.v[f[1]] - b.v[f[0]]).cross(b.v[f[2]] - b.v[f[0]]).dot(out((b.v[f[0]] + b.v[f[2]]) / 2)) for f in b.f[f0:]) < 0:
        for k in range(f0, len(b.f)): b.f[k].reverse(); b.uv[k][1].reverse()


# ------------------------------------------------------------------ the pool
def pool_z(r):
    return interp(POOL, r)


def pool(b):
    b.bone = 'swirl'; n = 44; G = []
    for r, z in POOL:
        G.append([V((r * (1 + .035 * sin(5 * t + r)) * cos(t), r * (1 + .035 * sin(5 * t + r)) * sin(t), z * (1 + .17 * sin(3 * t - r * 1.7) * (r / 4)))) for t in [tau * i / n for i in range(n)]])
    v0, f0 = len(b.v), len(b.f); I = [[b.vt(p) for p in g] for g in G]; U = lambda k: (.5 + b.v[k].x / 8.9, .5 + b.v[k].y / 8.9)
    for A, C in zip(I, I[1:]):
        for i in range(n): j = (i + 1) % n; q = [A[i], C[i], C[j], A[j]]; b.fc(q, 'pool', [U(k) for k in q])
    b.close(v0, f0, Z)
    for k in range(5):                           # foam arms on top of the painted ones
        P_, q = [], []
        for i in range(15):
            t = i / 14; r = 3.80 - 1.95 * t ** .9; a = tau * k / 5 + .10 + 1.55 * t; P_.append((r * cos(a), r * sin(a), pool_z(r) + .04)); w = (.21 * (1 - t) ** .7 + .03) * sqrt(min(1, .12 + t / .16)); q.append((w, w * .60))
        q[-1] = (0, 0); b.tube(P_, q, 'foam', 7, up=Z)
        for i in range(3): a = tau * k / 5 - .02 - .22 * i; r = 3.80 + .08 * sin(i * 3.); b.ball((r * cos(a), r * sin(a), .19), (.25 - .04 * i, .25 - .04 * i, .14), 'foam', 8, 4, z0=.2)


def bow(b):
    """The wave he pushes along, like the moustache of a fast boat."""
    b.bone = 'bow'; rs = random.Random(6)
    for i in range(17):
        a = radians(-64 + 128 * i / 16); k = cos(a * 1.2); r = 4.02 + .10 * rs.uniform(-1, 1); q = .13 + .15 * k + .06 * rs.uniform(-1, 1); b.ball((r * sin(a), -r * cos(a), .05 + .05 * k), (q * 1.25, q * 1.1, q * .85), 'foam', 9, 5, z0=.25)
        if i % 2: a += .05; b.ball((4.26 * sin(a), -4.26 * cos(a), .03), (q * .55, q * .55, q * .45), 'foam', 7, 4, z0=.3)
    b.tube([(3.86 * sin(a), -3.86 * cos(a), .16 + .05 * cos(a)) for a in [radians(-58 + 116 * i / 14) for i in range(15)]], [(.05 + .15 * sin(pi * i / 14), .05 + .13 * sin(pi * i / 14)) for i in range(15)], 'foam', 8, up=Z, ends=True)


def junk(b):
    def at(i): r, a = JUNK[i]; return T((r * cos(radians(a)), r * sin(radians(a)), pool_z(r) + .02), (0, 0, a + 40))
    b.bone = 'junk_1'
    with b.on(at(0) @ T(s=1.25)):                # the duck has been here before
        b.ball((0, 0, .16), (.22, .27, .16), 'yellow', 11, 7); b.ball((0, -.15, .37), .145, 'yellow', 11, 7); b.tube([(0, -.26, .35), (0, -.35, .34)], [(.075, .032), (.06, .018)], 'orange', 8, up=Z, ends=True); b.prism([(-.06, 0), (.06, 0), (0, .16)], .06, 'yellow', 'yellow', .01, SIDE((0, .26, .22)))
        for s in (-1, 1): b.ball((s * .068, -.255, .415), .028, 'ink', 6, 4); b.tube([(s * .19, -.06, .20), (s * .25, .06, .22), (s * .22, .18, .25)], [(.03, .06), (.03, .07), (.01, .02)], 'yellow', 6, sm=2, ends=True)
    b.bone = 'junk_2'
    with b.on(at(1) @ T(s=1.3)):
        o = [(.15 * sin(t) * (1.12 if cos(t) > 0 else .92), .36 * cos(t)) for t in (tau * i / 16 for i in range(16))]; b.prism(o, .08, 'coral', 'cream', .018, T((0, 0, .08)))
        for s in (-1, 1): b.tube([(0, .18, .11), (s * .09, .08, .20), (s * .14, -.06, .11)], .026, 'teal', 6, sm=2)
    b.bone = 'junk_3'
    with b.on(at(2) @ T((0, 0, .18), (66, 0, 20), 1.25)):
        b.lathe([(.15, -.18), (.21, .16), (.235, .17), (.235, .21), (.20, .20), (.14, -.14), (0, -.14)], ['aqua', 'yellow', 'yellow', 'yellow', 'blue', 'blue'], 16); b.tube([(-.22, 0, .18), (-.17, 0, .38), (.17, 0, .38), (.22, 0, .18)], .018, 'cream', 6, sm=3)


# ------------------------------------------------------------------ the mouth
def bezier(p, t):
    a, b_, c, e = p; u = 1 - t; return a * u ** 3 + b_ * (3 * u * u * t) + c * (3 * u * t * t) + e * t ** 3


def body(b):
    n, m = 40, 12; G, W_ = [], []
    for i in range(m + 1):
        t = i / m; g, ws = [], []
        for j in range(n):
            a = tau * j / n - pi; e = V((sin(a), -cos(a), 0)); foot = RING + e * (RING_R + .06); foot.z = .05; L = lip(a, 1.02, -.10); r = lip_r(a)
            c1 = RING + e * RING_R * .80 + Z * .22; c2 = L - OUT_ * .55 - (L - MOUTH).normalized() * .24; c2.z = max(c2.z, .20)
            g.append(bezier((foot, c1, c2, L + (L - MOUTH).normalized() * r * .35), t)); share = smoothstep(.30, 1, t); w = lip_weights(a, share)
            if t < .3: k = smoothstep(0, .25, t); w = {'ring': 1 - k, 'body': k} if 0 < k < 1 else {'body' if k else 'ring': 1}
            ws.append(normal(w))
        G.append(g); W_.append(ws)
    sheet(b, G, 'skin', lambda p: p - V((0, .1, .5)), W_=W_)
    # the lips themselves
    n, m = 56, 12; G, W_ = [[] for _ in range(m + 1)], [[] for _ in range(m + 1)]
    for j in range(n):
        a = tau * j / n - pi; p = lip(a); t_ = (lip(a + .02) - lip(a - .02)).normalized(); out = (p - MOUTH); out = (out - t_ * out.dot(t_)).normalized(); nn = t_.cross(out).normalized(); nn = nn if nn.dot(OUT_) > 0 else -nn; r = lip_r(a)
        for i in range(m + 1):
            q = radians(-150 + 300 * i / m)      # from the outer edge over the top and into the mouth
            G[i].append(p + nn * (r * 1.06 * cos(q) + r * .25) - out * r * sin(q) * (1.0 if q < 0 else .92)); W_[i].append(normal(lip_weights(a, 1)))
    sheet(b, G, 'lips', None, W_=W_); v0 = len(b.f) - n * m
    if sum((b.v[f[1]] - b.v[f[0]]).cross(b.v[f[2]] - b.v[f[0]]).dot(OUT_) for f in b.f[v0 + n * (m // 2 - 1):v0 + n * (m // 2 + 1)]) < 0:
        for k in range(v0, len(b.f)): b.f[k].reverse(); b.uv[k][1].reverse()


def throat(b):
    n, m = 32, 7; G, W_ = [], []; deep = MOUTH - OUT_ * .92 + UP_ * .05
    for i in range(m + 1):
        t = i / m; g, ws = [], []
        for j in range(n):
            a = tau * j / n - pi; L = MOUTH + (lip(a) - MOUTH) * .93 - OUT_ * .03; e = (X * sin(a) - UP_ * cos(a)); c = deep + e * .50; mid = (L + c) / 2 + e * .30 - OUT_ * .12
            g.append(L * (1 - t) ** 2 + mid * 2 * t * (1 - t) + c * t * t); ws.append(normal(lip_weights(a, 1 - smoothstep(.1, .8, t))))
        G.append(g); W_.append(ws)
    sheet(b, G, 'throat', lambda p: deep + OUT_ * .5 - p, W_=W_); b.bone = 'body'; b.mat = 'glow'; b.disc(deep, OUT_, .56, 'void', 22, up=UP_, bulge=-.10); b.mat = 'paint'
    # gums and teeth: four big ones above with a gap and a gold crown, two small ones below
    def tooth(a, w, h, bone, col='tooth', turn_=0):
        b.bone = bone; p = MOUTH + (lip(a) - MOUTH) * .86 - OUT_ * .10; to = (MOUTH - p); to = (to - X * to.x * .75).normalized(); x_ = to.cross(OUT_).normalized()
        with b.on(frame(x_, OUT_, x_.cross(OUT_) if x_.cross(OUT_).dot(to) > 0 else -x_.cross(OUT_), p) if False else aim(p, to, OUT_) @ T(r=(0, 0, turn_))):
            b.loft([((0, 0, z), X * w * x, Y * w * y) for z, x, y in ((-.10, .84, .62), (.0, .94, .66), (h * .45, 1.0, .64), (h * .80, .94, .54), (h * .96, .74, .38), (h * 1.02, .40, .20))], col, 12, k=.62)
    for a, w, h, c in ((pi - .24, .185, .46, 'tooth'), (pi + .20, .185, .44, 'tooth'), (pi - .60, .150, .34, 'gold'), (pi + .56, .155, .35, 'tooth')): tooth(a, w, h, 'lip_up', c)
    for a, w, h in ((.58, .125, .26), (-.62, .135, .28)): tooth(a, w, h, 'lip_low')
    for a0, a1, bone in ((pi - .92, pi + .92, 'lip_up'), (-.95, .95, 'lip_low')):
        b.bone = bone; b.tube([MOUTH + (lip(a) - MOUTH) * .885 - OUT_ * .13 for a in [a0 + (a1 - a0) * i / 12 for i in range(13)]], [.10] * 13, 'gum', 7, ends=True, ws=[normal(lip_weights(a0 + (a1 - a0) * i / 12, 1)) for i in range(13)])


def tongue(b):
    path = catmull([V(p) for p in TONGUE], 3); m = len(path) - 1; rows, ws = [], []; wide = [(0, .42), (.25, .50), (.5, .56), (.8, .60), (.92, .50), (.98, .30), (1, .06)]
    for i, p in enumerate(path):
        d_ = (path[min(m, i + 1)] - path[max(0, i - 1)]).normalized(); up = X.cross(d_).normalized(); up = up if up.dot(Z) > -.1 else -up; up = V((0, -d_.z, d_.y)); up = up if (up.z > 0 or up.y < 0) else -up
        rows.append((p, X * interp(wide, i / m), up * (.135 - .05 * i / m) * (1 if i < m else .4))); ws.append(stops(i / m, [('tongue_0', .30), ('tongue_1', .45), ('tongue_2', .62), ('tongue_3', .84)]))

    def groove(i, a, dd): return a, dd * (1 - .40 * exp(-(a / .22) ** 2)) - (.18 * abs(a) ** 2 if dd < 0 else 0)
    b.loft(rows, 'tongue', 18, ws=ws, ring=groove, uv=lambda u, v: (.5 + .47 * sin(tau * u), 1 - v))


def eyes(b):
    for s, k in ((1, 'L'), (-1, 'R')):
        path = catmull(STALK[s], 5); m = len(path) - 1; ws = [stops(i / m, [('lip_up', .10), ('stalk_%s1' % k, .36), ('stalk_%s2' % k, .68), ('stalk_%s3' % k, .95)]) for i in range(m + 1)]
        b.tube(path, [.215 - .085 * smoothstep(0, .6, i / m) + .05 * smoothstep(.85, 1, i / m) for i in range(m + 1)], 'stalk', 12, ws=ws, uv=lambda u, v: (u, v))
        b.bone = 'lip_up'; b.ring((0, 0, 0), .235, .075, 'violetlt', 14, 6, M=aim(STALK[s][0] + V((0, .02, .02)), STALK[s][1] - STALK[s][0]))
        c, r = EYE[s], EYE_R[s]; b.bone = 'eye_' + k; eyeball(b, c, r, V((-s * .06, -1, -.12)), 'eye', 24, 125)
        # cup below, lid above: half a shell that can roll shut
        b.bone = 'stalk_%s3' % k
        with b.on(Matrix.Translation(c) @ T(r=(33, 0, 0))): b.ball((0, 0, 0), r * 1.085, 'lid', 20, 6, z0=0, z1=.5); b.ring((0, 0, 0), r * 1.085, .040, 'violetlt', 22, 6)
        b.bone = 'lid_' + k
        with b.on(Matrix.Translation(c) @ T(r=(-44 - 5 * s, s * 9, 0))): b.ball((0, 0, 0), r * 1.11, 'lid', 20, 6, z0=.5, z1=1); b.ring((0, 0, 0), r * 1.085, .050, 'violetlt', 24, 6)


def drain_ring(b):
    """What is left of the drain: a chrome ring round his neck, and the bars he came through."""
    b.bone = 'ring'; b.ring(RING, RING_R, .125, 'chrome', 40, 8); b.ring(RING - Z * .10, RING_R + .10, .09, 'chrome', 40, 6)
    for i, (deg, l) in enumerate(((44, 1.0), (84, .75), (128, 1.0), (-52, .85), (-92, 1.05), (-134, .8))):
        a = radians(deg); e = V((sin(a), -cos(a), 0)); q = RING + e * RING_R; b.tube([q + Z * .03, q + e * .10 + Z * .34 * l, q + e * .36 * l + Z * .60 * l, q + e * .66 * l + Z * .58 * l], [.088, .080, .076, .080], 'chrome', 8, sm=3, ends=True)
        t = q + e * .69 * l + Z * .575 * l; b.lathe([(.080, -.03), (.086, .015), (.0, .03)], 'steel', 8, aim(t, e - Z * .10))
        b.ball(q + Z * .06, (.14, .14, .10), 'steel', 9, 5)


def chain_path(n=30):
    a, e = RING + V((.10, RING_R + .10, .0)), PLUG + V((-.05, -.62, .02)); P_ = catmull([a, V((.20, 2.62, .16)), V((-.10, 3.25, .13)), V((.30, 3.85, .16)), e], 8)
    return P_


def plug(b):
    P_ = chain_path(); length = [0]
    for p, q in zip(P_, P_[1:]): length.append(length[-1] + (q - p).length)
    n = 11
    for i in range(n):
        l = length[-1] * (i + .5) / n; k = next(j for j in range(1, len(length)) if length[j] >= l); f = (l - length[k - 1]) / (length[k] - length[k - 1]); c = P_[k - 1].lerp(P_[k], f); d_ = (P_[k] - P_[k - 1]).normalized()
        b.bone = 'chain_%d' % (1 + min(3, i * 4 // n)); side = d_.cross(Z).normalized(); top = side.cross(d_); u = side if i % 2 else top
        with b.on(aim(c, d_.cross(u), u) if False else frame(d_, u, d_.cross(u), c)): b.ring((0, 0, 0), (.205, .115), .048, 'chrome', 12, 6)
    b.bone = 'plug'
    with b.on(Matrix.Translation(PLUG) @ T(r=(90, 0, 0)) @ Matrix.Translation((0, 0, -.28))):
        b.lathe([(0, 0), (.50, 0), (.56, .05), (.66, .36), (.71, .38), (.71, .47), (.64, .51), (.20, .51), (.18, .57), (0, .58)], ['rubber', 'rubber', 'rubber', 'coral', 'coral', 'coral', 'rubber', 'chrome', 'chrome'], 28); b.ring((0, 0, 0), .13, .040, 'chrome', 14, 6, M=T((0, 0, .68), (90, 0, 90)))
        for i in range(3): b.lathe([(.27 + .12 * i, .509), (.29 + .12 * i, .526), (.31 + .12 * i, .509)], 'grey', 24, cap=False)


def burp(b):
    """Only seen when he leaves: a cloud of foam, and somebody's shorts."""
    b.bone = 'burp'; q = random.Random(2); c = MOUTH + OUT_ * .25
    for i in range(13): a = i * 2.4; r = .12 + .52 * sqrt(i / 13); k = q.uniform(.17, .28); b.ball(c + X * r * cos(a) + UP_ * r * sin(a) + OUT_ * .3 * q.random(), (k, k, k * .9), 'mint' if i % 3 == 0 else 'foam', 8, 5)
    b.bone = 'shorts'
    with b.on(Matrix.Translation(c) @ T(s=1.25)):
        for s in (-1, 1): b.loft([((s * x, 0, z), X * r, Y * .17) for z, x, r in ((.30, .13, .20), (.18, .14, .19), (.02, .18, .19), (-.12, .20, .205))], 'teal', 12, cap=False); b.ring((0, 0, 0), .205, .022, 'cream', 12, 5, M=T((s * .20, 0, -.12), s=(1, .83, 1)))
        b.ring((0, 0, 0), .325, .035, 'coral', 18, 6, M=T((0, 0, .31), s=(1, .54, 1)))
        for x, z in ((-.17, .12), (.15, .16), (.20, -.02)): b.ball((x, -.175, z), (.05, .02, .05), 'yellow', 7, 4)


# ------------------------------------------------------------------ skeleton and movement
def joints():
    d = {'root': ((0, 0, 0), None), 'swirl': ((0, 0, .05), 'root'), 'bow': ((0, -3.9, .05), 'root'), 'ring': (tuple(RING), 'root'), 'body': ((0, .16, .10), 'root')}
    for i, (r, a) in enumerate(JUNK): d['junk_%d' % (i + 1)] = ((r * cos(radians(a)), r * sin(radians(a)), pool_z(r)), 'root')
    for k, a in (('lip_low', 0), ('lip_up', pi), ('lip_L', pi / 2), ('lip_R', -pi / 2)): d[k] = (tuple(lip(a)), 'body')
    d.update({'mouth': (tuple(MOUTH), 'body'), 'tongue_0': (TONGUE[1], 'body'), 'tongue_1': (TONGUE[3], 'tongue_0'), 'tongue_2': (TONGUE[4], 'tongue_1'), 'tongue_3': (TONGUE[6], 'tongue_2'), 'burp': (tuple(MOUTH + OUT_ * .25), 'root'), 'shorts': (tuple(MOUTH + OUT_ * .25), 'root')})
    for s, k in ((1, 'L'), (-1, 'R')):
        for i in range(3): d['stalk_%s%d' % (k, i + 1)] = (tuple(STALK[s][i]), 'lip_up' if i == 0 else 'stalk_%s%d' % (k, i))
        d['eye_' + k] = (tuple(EYE[s]), 'stalk_%s3' % k); d['lid_' + k] = (tuple(EYE[s]), 'stalk_%s3' % k)
    P_ = chain_path(); n = len(P_) - 1
    for i in range(4): d['chain_%d' % (i + 1)] = (tuple(P_[n * i // 4]), 'root')
    d['plug'] = (tuple(PLUG), 'root')
    return d


JOINT = joints()
HIDE = .002
TURNED = frame(X, UP_, OUT_, (0, 0, 0))


def FLAT(k):
    """Squeeze along the mouth's own upright, to press its corners shut."""
    return TURNED @ scl(1, max(.25, k), 1) @ TURNED.inverted()


def pose(spin=0, body_=I4, squash=(1, 1), open_=0, purse=0, cheeks=0, drop=0, tongue_=((0, 0), (0, 0), (0, 0)), tongue_k=1, stalk=((0, 0, 0),) * 6, stalk_k=1, look=(0, 0), cross=0, blink=(0, 0), chain=((0, 0),) * 4, plug_=(0, 0, 0), plug_turn=(0, 0, 0), pool_k=(1, 1), ring_=(1, 0), bow_=1, junk_=1, junk_in=0, burp_=(0, 0), shorts=None, chain_k=1):
    """One pose. open_: how far the lips part. purse: 1 is a kiss. drop: the upper lip and both eyes nod over the food. stalk: turns of the left and right stalk, joint by joint."""
    J = {k: V(p) for k, (p, _) in JOINT.items()}; D = {'root': I4}
    after = lambda parent, k, M: D.__setitem__(k, D[parent] @ about(J[k], M))
    D['swirl'] = rot('Z', degrees(spin)) @ scl(pool_k[0], pool_k[0], pool_k[1]); D['bow'] = about(J['bow'], scl(max(HIDE, bow_), max(HIDE, bow_), max(HIDE, bow_))); D['ring'] = Matrix.Translation((0, 0, ring_[1])) @ about((RING.x, RING.y, 0), scl(ring_[0], ring_[0], ring_[0]))
    for i, (r, a) in enumerate(JUNK):
        k = 'junk_%d' % (i + 1); w = spin * (1 if i != 1 else 2); rr = r * (1 - junk_in); q = V((rr * cos(radians(a) + w), rr * sin(radians(a) + w), 0)); s_ = max(HIDE, junk_ * (1 - junk_in * .6))
        D[k] = Matrix.Translation(V((q.x, q.y, J[k].z + .05 * sin(4 * spin + i) - .10 * junk_in))) @ rot('Z', degrees(w * 2)) @ turn(9 * sin(3 * spin + i), -8, 0) @ scl(s_, s_, s_) @ Matrix.Translation(-J[k])
    D['body'] = body_ @ about((0, .16, .05), scl(squash[0], squash[0], squash[1]))
    o = open_; pu = purse
    D['lip_low'] = D['body'] @ Matrix.Translation(-UP_ * (.42 * o - .52 * pu) + OUT_ * (.05 * o + .22 * pu)) @ about(J['lip_low'], rot('X', -16 * o) @ scl(1 - .46 * pu, 1 - .1 * pu, 1 - .1 * pu))
    hinge = MOUTH - OUT_ * .25
    D['lip_up'] = D['body'] @ about(hinge, rot('X', 58 * drop)) @ Matrix.Translation(UP_ * (.46 * o - .52 * pu) + OUT_ * (.05 * o + .22 * pu)) @ about(J['lip_up'], rot('X', 14 * o) @ scl(1 - .46 * pu, 1 - .1 * pu, 1 - .1 * pu))
    for s, k in ((1, 'lip_L'), (-1, 'lip_R')): D[k] = D['body'] @ Matrix.Translation(X * s * (.30 * cheeks - .10 * o - .72 * pu) + OUT_ * (.05 * cheeks + .22 * pu)) @ about(J[k], rot('X', 24 * drop) @ FLAT(1 + .36 * min(0, o)))
    after('body', 'mouth', I4)
    tk = max(HIDE, tongue_k); D['tongue_0'] = D['body'] @ Matrix.Translation(-UP_ * .36 * max(0, o) + V((0, .95, .05)) * (1 - min(1, tk))) @ about(J['tongue_0'], scl(tk, tk, tk)); after('tongue_0', 'tongue_1', turn(tongue_[0][0], 0, tongue_[0][1])); after('tongue_1', 'tongue_2', turn(tongue_[1][0], 0, tongue_[1][1])); after('tongue_2', 'tongue_3', turn(tongue_[2][0], 0, tongue_[2][1]))
    for j, (s, k) in enumerate(((1, 'L'), (-1, 'R'))):
        for i in range(3):
            r_ = stalk[j * 3 + i]; M = turn(*r_)
            if i == 0: M = M @ scl(max(HIDE, min(1, stalk_k * 1.1)), max(HIDE, min(1, stalk_k * 1.1)), max(HIDE, stalk_k))
            after('lip_up' if i == 0 else 'stalk_%s%d' % (k, i), 'stalk_%s%d' % (k, i + 1), M)
        up = 1 / max(.2, stalk_k) if .2 < stalk_k else 1
        after('stalk_%s3' % k, 'eye_' + k, turn(look[1], 0, look[0] - s * cross)); after('stalk_%s3' % k, 'lid_' + k, rot('X', (74 + 5 * s) * blink[j]))
    for i in range(4): k = 'chain_%d' % (i + 1); D[k] = Matrix.Translation(V((chain[i][0], 0, chain[i][1])) + V((0, 0, 0))) @ about((RING.x, RING.y + RING_R, .1), scl(max(HIDE, chain_k), max(HIDE, chain_k), max(HIDE, chain_k)))
    D['plug'] = Matrix.Translation(V(plug_)) @ about(J['plug'], turn(*plug_turn))
    c = V(J['burp']); D['burp'] = about(c, scl(*(max(HIDE, burp_[0]),) * 3)) if burp_[1] == 0 else Matrix.Translation(OUT_ * burp_[1]) @ about(c, scl(*(max(HIDE, burp_[0]),) * 3))
    D['shorts'] = about(c, scl(HIDE, HIDE, HIDE)) if shorts is None else shorts
    return D


def sway_stalks(a, k=1, nod=0):
    """Both eyes swing along, every joint a little later than the one below."""
    out = []
    for s in (1, -1):
        for i in range(3): out.append((nod * (.5, .3, .2)[i] + k * (5, 6, 7)[i] * sin(2 * a - .7 * i - (0 if s > 0 else .5)), k * (4, 5, 6)[i] * sin(a - .7 * i - (0 if s > 0 else .9)), 0))
    return out


def rattle(a):
    """The plug hops, tips and rolls behind him, and the chain jumps with it."""
    h = abs(sin(2 * a)) ** 1.4; g = abs(sin(3 * a + .6)) ** 2
    return [(.03 * sin(2 * a), .02 * abs(sin(4 * a))), (.10 * sin(2 * a - .5), .07 * abs(sin(4 * a - .5))), (.17 * sin(2 * a - 1.0), .12 * h), (.22 * sin(2 * a - 1.4), .20 * h)], (.26 * sin(2 * a - 1.6), .05 * sin(4 * a), .30 * h + .05 * g), (10 * sin(4 * a), 34 * sin(2 * a - 1.2), 13 * sin(2 * a - 1.9))


def roam(f):
    """Two steps of a very large snail. Licks his lips, looks for the next group, blinks once."""
    a = tau * (f - 1) / 48; st = sin(2 * a); c, p, r = rattle(a); bl = max(0, 1 - abs((f - 1) - 33) / 3.2)
    return pose(-a, Matrix.Translation((0, -.10 * st, 0)) @ about((0, .16, .1), turn(3 + 3.5 * st, 3 * sin(a), 5 * sin(a))), (1 - .025 * st, 1 + .055 * st), .10 + .12 * sin(2 * a - .8), 0, .10 + .14 * sin(2 * a + 1.8), .02 * st,
                ((-13 - 6 * st + 3 * sin(2 * a - 1), 8 * sin(a)), (-3 + 5 * sin(2 * a - 1.8), 12 * sin(a - .7)), (-5 + 9 * sin(2 * a - 2.6), 16 * sin(a - 1.4))), 1, sway_stalks(a), 1, (24 * sin(a), 5 * sin(2 * a)), 3, (bl, bl), c, p, r)


def blend_pose(A, C, t):
    """Mix of two poses, bone by bone, so that a move can start and end inside another one."""
    if t <= 0: return A
    if t >= 1: return C
    out = {}
    for k in A:
        if k in ('lip_L', 'lip_R'): out[k] = A[k].lerp(C[k], t); continue          # these two are squeezed at an angle
        l0, q0, s0 = A[k].decompose(); l1, q1, s1 = C[k].decompose(); out[k] = Matrix.LocRotScale(l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t))
    return out


def gulp(f):
    """36 frames. Rears up, throws himself on the group, snaps shut on frame 14, chews twice, swallows on 28. Starts and ends in frame 1 of the walk."""
    t = f - 1; a = tau * t / 36; c, p, r = rattle(a); chew = sin((t - 15) * tau / 6) * smoothstep(14, 16, t) * (1 - smoothstep(25, 27, t))
    o = keys(t, [(0, .1), (8, 1.25), (11, 1.35), (13.5, -1.95), (16, -1.85), (26, -1.85), (29, -1.2), (36, .1)]) + .30 * abs(chew)
    back = keys(t, [(0, 0), (7, -20), (13, 25), (17, 14), (26, 4), (29, -8), (36, 0)]); fwd = keys(t, [(0, 0), (7, .35), (13, -.85), (20, -.4), (36, 0)]); h = keys(t, [(0, 1), (7, 1.20), (13, .84), (16, 1.0), (26, 1.0), (28, .86), (31, 1.10), (36, 1)])
    wide = keys(t, [(0, 0), (12, -.2), (14, .9), (26, .8), (29, 0), (36, 0)]) + .35 * chew; dr = keys(t, [(0, 0), (8, -.22), (13.5, .24), (20, .20), (27, .22), (32, 0), (36, 0)])
    sq = keys(t, [(0, 0), (11, 0), (13, 1), (17, 1), (20, .25), (25, .3), (27, 1), (29, 1), (32, 0), (36, 0)])
    nod = keys(t, [(0, 0), (7, -34), (13, 12), (18, 4), (27, 22), (31, -14), (36, 0)])
    D = pose(-a, Matrix.Translation((0, fwd, 0)) @ about((0, .16, .1), turn(back, 5 * chew, 0)), (1 + (1 - h) * .6 + .05 * abs(chew), h), o, 0, wide, dr, ((keys(t, [(0, 0), (7, 42), (12, 16), (14, -8), (24, 6), (29, 38), (36, 0)]), 10 * chew), (keys(t, [(0, 0), (7, -20), (14, 8), (24, 0), (29, -30), (36, 0)]), 14 * chew), (keys(t, [(0, 0), (7, -24), (14, 10), (24, 0), (29, -40), (36, 0)]), 18 * chew)), keys(t, [(0, 1), (12.4, 1), (14.4, .30), (27, .28), (32, 1.08), (36, 1)]),
             [(nod * k_, 6 * chew * s, 0) for s in (1, -1) for k_ in (.5, .3, .2)], 1, (0, keys(t, [(0, 0), (7, -14), (12, 16), (36, 0)])), keys(t, [(0, 3), (10, 16), (24, 8), (36, 3)]), (sq, sq), c, p, r)
    return blend_pose(blend_pose(roam(1), D, smoothstep(0, 4, t)), roam(1), smoothstep(31, 36, t))


def grown(t):
    """How far he is out of the ground, 0 to 1 and a bit over."""
    return keys(t, [(0, .02), (4, .06), (13, 1.16), (17, .94), (21, 1.0)])


def rise(f):
    """25 frames, once. The plug pops on frame 5, the lips push up through the ring, the eyes shoot out last. Ends in frame 1 of the walk."""
    t = f - 1; g = grown(t); k = keys(t, [(0, .10), (4, .14), (12, .90), (16, 1.05), (20, 1)]); e = keys(t, [(0, .003), (10, .003), (16, 1.35), (20, .92), (24, 1)])
    u = smoothstep(4, 17, t); up = keys(t, [(0, .02 - PLUG.z), (4, .2 - PLUG.z), (10, 3.0), (17, 0)]) if t < 10 else 3.0 * (1 - ((t - 10) / 7) ** 2) if t < 17 else .22 * sin(pi * min(1, (t - 17) / 5))
    A = pose(-tau * .6 * (t / 24 - 1) if t < 24 else 0, about((0, .16, .05), turn(10 * sin(t * .8) * (1 - smoothstep(12, 22, t)), 0, 0)), (keys(t, [(0, .10), (5, .22), (12, .92), (16, 1.06), (20, 1)]), max(.02, g)), keys(t, [(0, -.3), (11, .2), (15, .9), (20, .3), (24, .1)]), keys(t, [(0, .8), (9, .8), (14, 0)]), 0, 0,
             ((keys(t, [(0, 40), (13, 40), (18, -12), (24, 0)]), 0), (0, 0), (0, 0)), keys(t, [(0, .003), (10, .003), (17, 1.15), (24, 1)]), [(keys(t, [(0, 0), (16, -16), (20, 10), (24, 0)]) * q, 0, 0) for q in (.5, .3, .2)] * 2, e, (0, 0), 3, (0, 0),
             ((0, 0),) * 4, (-PLUG.x * (1 - u), -PLUG.y * (1 - u) + .16 * (1 - u), up), (-90 * (1 - u) + 360 * u, 0, 0), (k, max(.05, k)), (max(.24, k), 0), smoothstep(13, 20, t), k, 0, chain_k=smoothstep(8, 17, t))
    return blend_pose(A, roam(1), smoothstep(20, 24, t))


def leave(f):
    """43 frames, once. A burp on frame 10, somebody's shorts, then he goes down, and the plug drops into the hole on frame 36."""
    t = f - 1; g = keys(t, [(0, 1), (7, 1.10), (10, .84), (14, 1.02), (18, 1.0), (29, .02), (42, .004)]); k = keys(t, [(0, 1), (17, 1), (30, .30), (36, .16), (42, .003)]); w = 1 - smoothstep(17, 27, t); e = keys(t, [(0, 1), (9, 1.12), (14, 1), (19, 1), (26, .003)])
    pu = keys(t, [(0, 0), (7, .75), (9.5, .85), (12, .15), (17, 0), (24, .8), (42, .8)]); u = smoothstep(18, 32, t); hop = 2.6 * sin(pi * min(1, (t - 18) / 14) * .62) if t > 18 else 0
    top = 2.6 * sin(pi * .62); z = (hop if t <= 32 else top + (.02 - PLUG.z - top) * ((t - 32) / 3) ** 2 if t < 35 else .02 - PLUG.z) if t > 18 else 0
    v = max(0, min(1, (t - 9) / 20)); s_ = max(HIDE, 1 if t < 28 else 1 - (t - 28) / 3) if t >= 9 else HIDE
    shorts = Matrix.Translation(V((1.6 * v, -4.4 * v, 7.2 * v * (1 - v) - 1.15 * v))) @ about(JOINT['shorts'][0], turn(420 * v, 150 * v, 260 * v) @ scl(s_, s_, s_))
    A = pose(-tau * .9 * smoothstep(0, 40, t), about((0, .16, .05), turn(keys(t, [(0, 0), (7, -12), (10, 13), (16, 0)]), 0, 0)), (max(.02, keys(t, [(0, 1), (18, 1), (30, .22), (42, .02)])), g), keys(t, [(0, .1), (6, -.75), (8, -.85), (10, .75), (14, .5), (18, .1), (24, -.8)]), pu, keys(t, [(0, 0), (7, .8), (10, 0)]), 0,
             ((keys(t, [(0, 0), (18, 0), (24, 50)]), 0), (0, 0), (0, 0)), keys(t, [(0, 1), (5, .25), (8, .25), (12, 1), (18, 1), (24, .003)]), [(keys(t, [(0, 0), (7, -18), (10, 26), (16, 0)]) * q, 0, 0) for q in (.5, .3, .2)] * 2, e, (0, 0), 3, (keys(t, [(0, 0), (6, .5), (9, 1), (12, 1), (15, 0)]),) * 2,
             ((0, 0),) * 4, (-PLUG.x * u, -(PLUG.y - .16) * u, z), (-90 * u + 360 * u, 0, 0), (k, max(.03, k)), (max(.004, keys(t, [(0, 1), (18, 1), (30, .30), (37, .28), (42, .003)])), 0), 1 - smoothstep(16, 22, t), w, min(.96, smoothstep(14, 27, t)), (keys(t, [(0, 0), (8, .003), (11, 1.35), (18, .9), (24, .003)]), 1.6 * smoothstep(8, 24, t)), shorts, 1 - smoothstep(18, 27, t))
    if t > 36: s2 = max(HIDE, 1 - (t - 36) / 6); A['plug'] = A['plug'] @ about(JOINT['plug'][0], scl(s2, s2, s2))
    return blend_pose(roam(1), A, smoothstep(0, 4, t))


def walkabout():
    root = empty('Walkabout')
    table = bone_table(JOINT)
    for k in ('lip_L', 'lip_R'): table[k] = (table[k][0], V(table[k][0]) + UP_ * .3, 'body')          # these lie along the mouth, so that the corners can be pressed flat
    rig = armature('Walkabout_Rig', table, root)
    b = B(); pool(b); bow(b); junk(b); drain_ring(b); body(b); throat(b); tongue(b); eyes(b); plug(b); burp(b)
    b.make('Walkabout_Mesh', None, rig=rig, sharp=60)
    for name, frames, fn in (('Walkabout_Roam', 49, roam), ('Walkabout_Gulp', 37, gulp), ('Walkabout_Rise', 25, rise), ('Walkabout_Leave', 43, leave)): smooth_clip(rig, name, frames, fn)
    return root


# for package.py: how much the lighter versions keep, and what is never thinned
LODS = {'Walkabout_Mesh': (.36, .13)}
KEEP = ('lip_up', 'lip_low', 'lid_L', 'lid_R')
KEEP_ART = ('eye',)
SMALL = .040
