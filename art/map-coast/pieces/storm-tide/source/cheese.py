"""The Big Cheese: the moon, made of cheese, the best surf judge there is. He sits on his storm cloud like on a sofa.

Made small, 20 m across, and seven times as big in the game. All places are measured from the middle of his head; `UP` lifts them onto the water."""
from kit import *

R = 10.; UP = V((0, 0, 17)); LOD = (1, .42, .17, .06)
RIND, CHEESE, PALE, HOLE, DEEP = 'f09a1c', 'ffcc2b', 'ffe262', 'c26f12', '8a430c'
WHITE, INK, RED, CREAM, TEAL = 'fffdf6', '1d2436', 'e0413a', 'fff1d8', '1fa39a'
# holes in the cheese: degrees around (0 is the front), degrees up, size. They stay off his face
HOLES = [(-58, 30, 2.5), (-66, -2, 1.5), (-50, -36, 2.1), (-92, 12, 2.3), (49, -33, 1.9), (74, 2, 1.7), (66, -52, 1.5), (108, -2, 2.4), (-125, -12, 2.6), (150, 10, 2.6), (180, 45, 2.4), (-150, 45, 1.8), (120, -25, 2.2), (-22, -56, 1.5), (13, -47, .9), (-43, 12, .8), (0, 37, .8), (180, -15, 1.9), (-38, 47, 1.2)]
EYE = {'L': V((3.0, -8.35, 2.7)), 'R': V((-3.0, -8.35, 2.7))}; ER = 2.55
MOUTH = V((0, 0, -3.5)); MW, MT, MB = 3.7, .35, 2.1       # half width, up and down of the open grin he was made with
SHOULDER = {'L': V((9.1, -2.4, -3.2)), 'R': V((-9.1, -2.4, -3.2))}
ELBOW = {'L': V((13.6, -5.5, -5.6)), 'R': V((-13.6, -5.5, -5.6))}
HAND = {'L': V((12.4, -10.4, -4.2)), 'R': V((-12.0, -10.6, -2.6))}
BUCKET = V((-11.2, -8.6, -8.6)); BINO = V((0, -13.4, 2.7)); CARD = V((12.4, -11.75, -3.6))
KIDS = ('L', 'R')
SLICE = (5.9, 3.1)                          # the point of the slice that is missing
SCORES = tuple(range(3, 11))


def polar(a, e, r=1.): a, e = radians(a), radians(e); return np.array([sin(a) * cos(e), -cos(a) * cos(e), sin(e)]) * r


def head_sdf(P):
    d = np.linalg.norm(P * (1, 1, 1.02), axis=-1) - R
    for q in (-1, 1): d = smin(d, blob(P, (q * 5.1, -7.0, -1.9), (2.5, 2.2, 1.9)), 1.3)                          # cheeks
    d = smin(d, blob(P, (0, -7.6, -6.6), (3.2, 2.2, 1.7)), 1.4)                                                 # chin
    for a, e, r in HOLES: d = smax(d, -blob(P, polar(a, e, R * 1.01 + r * .22), r), .28)
    c, s = P[..., 0], P[..., 2]; o = np.array(SLICE); u, w = c - o[0], s - o[1]                            # somebody has had a slice
    cut = u * -sin(radians(56)) + w * cos(radians(56)); lo = u * -sin(radians(8)) + w * cos(radians(8)); inside = np.maximum(-lo, cut); return smax(d, -inside, .18)


_head = {}
def head(lod):
    if lod not in _head:
        s = carve(head_sdf, (-10.4, -10.8, -10.4), (10.4, 10.4, 10.4), (.2, .22, .3, .4)[lod], int(9000 * LOD[lod]) + 300, 1); r = np.linalg.norm(s.v * (1, 1, 1.02), axis=1); inner = np.clip((R - .16 - r) / .45, 0, 1); front = s.v[:, 1] < 0
        c = mix(CHEESE, PALE, np.clip((s.v[:, 2] - 1) / 11, 0, 1)); c = mix(c, RIND, np.clip((-s.v[:, 2] - 2.5) / 9, 0, .85)); u, w = s.v[:, 0] - SLICE[0], s.v[:, 2] - SLICE[1]; slab = (u > -.05) & (np.abs(np.degrees(np.arctan2(w, u)) - 32) < 27)
        c = mix(c, HOLE, inner * (~slab)); c = mix(c, DEEP, np.clip((R - 1.3 - r) / 1.2, 0, .8) * (~slab)); c = mix(c, 'fff3b8', .95 * slab * np.clip(inner * 3, 0, 1))
        for q in (-1, 1): c = mix(c, 'ff7d5a', .55 * np.clip(1.25 - np.linalg.norm((s.v - (q * 6.0, -8.1, -1.4)) / (2.1, 3, 1.5), axis=1), 0, 1))
        a = shade(s, 2.2) if lod < 2 else np.ones(len(r)); s.c = mix(c, DEEP, .5 * np.clip((.72 - a) / .7, 0, 1)); _head[lod] = s
    return _head[lod]


def surface(x, z):
    """How far in front his skin is at this place. Close enough for a mouth."""
    return -math.sqrt(max(4., R * R - x * x - (z * 1.02) ** 2)) - .55 * math.exp(-((z + 5.6) / 2.6) ** 2 - (x / 3.4) ** 2)


# ---------------------------------------------------------------- the mouth: four bones pull its rim
def rim(a, k=1.): c, s = cos(a), sin(a); x = MW * c * k; return x, MOUTH.z + (MT if s > 0 else MB) * abs(s) ** .9 * (1 if s > 0 else -1) * k + .95 * (x / MW) ** 2 * k
def pull(a, k): """Which of the four bones a point follows, from its way around and how close to the rim it is."""; c, s, k = cos(a), sin(a), min(1, k); return {'mouth.L': max(0, c) ** 2 * k, 'mouth.R': max(0, -c) ** 2 * k, 'mouth.T': max(0, s) ** 2 * k, 'mouth.B': max(0, -s) ** 2 * k, 'head': 1 - k}
def weights(rows): return {b: np.array([q[b] for q in rows]) for b in rows[0]}


def mouth(p, lod):
    n = (40, 24, 14, 8)[lod]; A = [tau * j / n for j in range(n)]; m = toy_mat()
    def lay(k0, ks, off, colour, squash=None):
        rings = []; W = []
        for k in ks:
            row = []
            for a in A: x, z = rim(a, k); x, z = squash(x, z, a, k) if squash else (x, z); row.append(V((x, surface(x, z) - off(k), z))); W.append(pull(a, k))
            rings.append(row)
        s = loft(rings, True, False); s.f = s.f if s.normals()[:, 1].mean() < 0 else s.f[:, ::-1]; s.c = colour(np.repeat(ks, n)); p.add(s, m, weights(W))
    lay(1, (1.02, .8, .55, .3, .02), lambda k: .12, lambda k: mix('4a1220', '8e2433', k))
    if lod < 3:
        t = 11 if lod == 0 else 7; X_ = np.linspace(-.76, .76, t); rows = []; W = []                             # teeth: one strip that follows the upper lip
        for dz, off in ((.0, .30), (-.12, .42), (-.72, .42), (-.80, .22)):
            row = []
            for x in X_: a = math.acos(x); px, pz = rim(a, 1); pz += dz * (1 - .25 * abs(x)); row.append(V((px, surface(px, pz) - off, pz))); W.append(pull(a, .97))
            rows.append(row)
        s = loft(rows, False, False); s.f = s.f if s.normals()[:, 1].mean() < 0 else s.f[:, ::-1]; p.add(s.paint(WHITE), m, weights(W))
        rows = []; W = []                                                                                      # tongue: follows the lower lip
        for k in (1., .75, .45, .002):
            row = []
            for j in range(n): a = tau * j / n; x = 1.75 * cos(a) * k; z = MOUTH.z - MB + .55 + .62 * sin(a) * k; row.append(V((x, surface(x, z) - .16 - .34 * (1 - k * k), z))); W.append({'mouth.B': .9, 'head': .1})
            rows.append(row)
        s = loft(rows, True, False); s.f = s.f if s.normals()[:, 1].mean() < 0 else s.f[:, ::-1]; p.add(s.paint('ff7f86'), m, weights(W))
    q = (8, 6, 4, 3)[lod]; rows = []; W = []; r = .40
    for a in A + A[:1]:
        x, z = rim(a); c = V((x, surface(x, z) - .10, z)); out = V((cos(a), 0, sin(a) * (1.3 if sin(a) < 0 else .5))).normalized(); rows.append([c + out * cos(tau * j / q) * r - Y * sin(tau * j / q) * r for j in range(q)]); W += [pull(a, 1.)] * q
    s = loft(rows, True, False); n_ = s.normals(); mid = np.repeat([np.mean([tuple(u) for u in row], 0) for row in rows], q, 0); s.f = s.f if ((s.v - mid) * n_).sum(1).mean() > 0 else s.f[:, ::-1]; p.add(s.paint('e8892b'), m, weights(W))


def grin(l=(0, 0), r=None, t=0., b=0.):
    """Moves the rim: the corners by (out, up), the upper and lower lip by a height. Keeps it on his round face."""
    r = l if r is None else r; out = {}
    for bone, a, dx, dz in (('mouth.L', 0, l[0], l[1]), ('mouth.R', pi, -r[0], r[1]), ('mouth.T', pi / 2, 0, t), ('mouth.B', -pi / 2, 0, b)): x, z = rim(a); out[bone] = (V((dx, surface(x + dx, z + dz) - surface(x, z), dz)), Quaternion(), 1.)
    return out


# ---------------------------------------------------------------- hands, props, cloud
def glove(lod):
    """His right hand on the left of the picture, palm to the front, fingers a little bent. The middle of the palm is 0."""
    F = [((-.75, 0, .7), (-.95, -.25, 2.0), (-.85, -.95, 2.75)), ((.05, 0, .85), (.05, -.3, 2.3), (.05, -1.05, 3.0)), ((.8, 0, .7), (1.0, -.25, 2.0), (.95, -.9, 2.7)), ((1.0, -.1, -.3), (1.95, -.45, .3), (2.35, -1.0, 1.0))]
    def fn(P):
        d = blob(P, (0, 0, .05), (1.45, .95, 1.45))
        for a, b, c in F: d = smin(d, np.minimum(capsule(P, a, b, .60, .60), capsule(P, b, c, .60, .52)), .18)
        return d
    s = carve(fn, (-2.4, -2.2, -1.8), (3.2, 1.4, 4.0), .13 if lod < 2 else .2, int(1500 * LOD[lod]) + 60, 1); a = shade(s, .9) if lod < 2 else np.ones(len(s.v)); s.c = mix('b9bfd6', WHITE, (a - .25) / .45); return s


def ring(c, r0, r1, n, colour, axis=Z, m=8):
    s = tube([V((cos(tau * k / n), sin(tau * k / n), 0)) * r0 for k in range(n)] + [V((r0, 0, 0))], r1, m, up=Z).paint(colour); q = V(axis).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return s.move(Matrix.Translation(V(c)) @ q)


def arm(p, side, lod):
    """A noodle that follows shoulder, elbow and hand without any joint."""
    S, E, W, H = SHOULDER[side], ELBOW[side], HAND[side] + V((0, .6, -3.6)), HAND[side] + V((0, .1, -.7)); n = (14, 9, 6, 3)[lod]; T = np.linspace(0, 1, n + 1); path = [S * (1 - t) ** 3 + E * 3 * t * (1 - t) ** 2 + W * 3 * t * t * (1 - t) + H * t ** 3 for t in T]; m = (10, 7, 5, 3)[lod]; s = loft([[c + u * cos(tau * j / m) * r + w * sin(tau * j / m) * r for j in range(m)] for c, r, (u, w) in zip(path, .95 - .2 * T, frames(path)[2])], True, False); n_ = s.normals(); mid = np.repeat([tuple(c) for c in path], m, 0); s.f = s.f if ((s.v - mid) * n_).sum(1).mean() > 0 else s.f[:, ::-1]
    t = np.repeat(T, m); s.c = mix(RIND, CHEESE, .3 + .7 * t); p.add(s, toy_mat(), {'head': (1 - t) ** 3, 'elbow.' + side: 3 * t * (1 - t) ** 2, 'hand.' + side: 3 * t * t * (1 - t) + t ** 3})


def corn(seed, size=1., faces=260):
    """A piece of popcorn: puffs that burst out of a bit of brown shell. Yellow with butter where the puffs meet."""
    r = random.Random(seed); C = [(V((cos(i * 2.4) * .50, sin(i * 2.4) * .50, r.uniform(-.12, .30))), r.uniform(.36, .50)) for i in range(5)] + [(V((r.uniform(-.15, .15), r.uniform(-.15, .15), .55)), .47), (V((0, 0, 0)), .5)] + [(V((r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(.35, .7))), r.uniform(.2, .28)) for _ in range(3)]
    def fn(P):
        d = np.full(P.shape[:-1], 9.)
        for c, q in C: d = smin(d, blob(P, tuple(c), q), .045)
        return smin(d, blob(P, (.06, 0, -.52), (.34, .32, .20)), .03)
    s = carve(fn, (-1.3,) * 3, (1.3,) * 3, .07 if faces > 300 else .11, faces, 1); a = shade(s, .6); a = (a - np.percentile(a, 4)) / max(.1, np.percentile(a, 70) - np.percentile(a, 4)); s.c = mix(mix('e39a22', 'ffdf7a', a / .35), 'fffaf0', (a - .30) / .35); s.c = mix(s.c, '8a4a1c', (-.40 - s.v[:, 2]) / .08 * (np.hypot(s.v[:, 0] - .06, s.v[:, 1]) < .42)); s.v *= size; return s


def bucket(p, lod):
    n = 20 if lod < 2 else 10; m = toy_mat(); rows = [(1.75, -2.6), (2.0, -1.0), (2.25, .8), (2.45, 2.3), (2.6, 2.45), (2.42, 2.55), (2.2, 1.9)]
    s = loft([[BUCKET + V((cos(tau * j / n) * r, sin(tau * j / n) * r, z)) for j in range(n)] for r, z in rows], True, False); per = len(rows)
    sh = Shape();                                             # stripes with hard edges: every stripe is its own strip
    for j in range(n):
        q = loft([[BUCKET + V((cos(tau * (j + k) / n) * r, sin(tau * (j + k) / n) * r, z)) for k in (0, .5, 1)] for r, z in rows], False, False); q.f = q.f if (q.normals()[:3] @ np.array([cos(tau * (j + .5) / n), sin(tau * (j + .5) / n), 0])).mean() > 0 else q.f[:, ::-1]; sh.add(q.paint(RED if j % 2 else CREAM))
    bot = loft([[BUCKET + V((cos(tau * j / n) * r, sin(tau * j / n) * r, -2.6)) for j in range(n)] for r in (1.75, .1)], True, False); p.add(sh, m, 'bucket').add(bot.paint(CREAM), m, 'bucket')
    if lod < 3:
        p.add(ball(BUCKET + V((0, 0, 1.9)), (2.25, 2.25, .8), 2 if lod else 3).paint('ffe39a'), m, 'corn'); r = random.Random(3)
        for i in range((17, 11, 6)[lod]): a = i * 2.4; d = 2.0 * math.sqrt((i + .5) / 17); p.add(corn(20 + i % 5, .82, (170, 80, 40)[lod]).move(Matrix.Translation(BUCKET + V((cos(a) * d, sin(a) * d, 3.0 - .22 * d * d + r.uniform(-.1, .25)))) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(r.uniform(-1, 1), 4, 'X')), m, 'corn')
        w = letters('POP', 1.15, .14, lod); w = bend(w, lambda x, y, z: (BUCKET.x + (2.2 + .15 * z - y) * sin(x / 2.24 + .5), BUCKET.y - (2.2 + .15 * z - y) * cos(x / 2.24 + .5), BUCKET.z + z + .1)); p.add(w.paint(INK), m, 'bucket', True)
    p.add(corn(41, 1.05, (260, 120, 50, 24)[lod]).move(Matrix.Translation(HAND['R'] + V((.35, -1.35, 2.75)))), m, 'snack')


def binoculars(p, lod):
    m = toy_mat(); n = (22, 14, 8, 6)[lod]
    def pipe(x):
        prof = [(1.0, 2.5), (1.25, 2.5), (1.45, 2.2), (1.45, 1.3), (1.75, .9), (1.95, -1.6), (2.35, -1.9), (2.35, -2.8), (2.05, -2.8), (1.95, -2.35)]; s = loft([[BINO + V((x + cos(tau * j / n) * r, y, sin(tau * j / n) * r)) for j in range(n)] for r, y in prof], True, False); mid = np.array([BINO.x + x, 0, BINO.z]); out = s.v - mid; out[:, 1] = 0; half = np.repeat([1 if i < 8 else 0 for i in range(len(prof))], n) > 0
        s.f = s.f if (s.normals()[half] * out[half]).sum(1).mean() > 0 else s.f[:, ::-1]; s.c = mix(INK, '3c4a6e', np.repeat([0, 0, .4, .2, .5, .7, 0, 0, 0, 0], n)); s.c[np.repeat([r > 2.3 for r, _ in prof], n)] = rgb(TEAL); g = loft([[BINO + V((x + cos(tau * j / n) * r, -2.4 - .45 * (1 - (r / 1.98) ** 2), sin(tau * j / n) * r)) for j in range(n)] for r in (1.98, 1.3, .7, .02)], True, False); g.f = g.f if g.normals()[:, 1].mean() < 0 else g.f[:, ::-1]; g.c = mix('2f7fd0', 'c4f1ff', np.clip((g.v[:, 2] - BINO.z + (g.v[:, 0] - BINO.x - x) * .6 + 1.2) / 2.6, 0, 1)); return s, g
    for x in (-2.5, 2.5):
        for q in pipe(x): p.add(q, m, 'binos')
    p.add(tube([BINO + V((-1.2, 0, .7)), BINO + V((0, 0, 1.05)), BINO + V((1.2, 0, .7))], .55, 8 if lod < 2 else 5).paint(INK), m, 'binos'); p.add(ball(BINO + V((0, -.3, 1.25)), .62, 2 if lod < 2 else 1).paint(TEAL), m, 'binos')


def board(w, h, r, d, n=6):
    """A flat card with round corners, its front at y = 0."""
    P = [(sx * (w / 2 - r) + r * cos(a), sz * (h / 2 - r) + r * sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for a in [a0 + pi / 2 * k / (n - 1) for k in range(n)]]
    s = loft([[V((x * k, y, z * k)) for x, z in P] for k, y in ((.0005, 0), (.97, 0), (1, .08), (1, d - .08), (.97, d), (.0005, d))], True, False); f = s.v[np.argmin(s.v[:, 1])]; s.f = s.f if s.normals()[len(P) // 2][1] < 0 else s.f[:, ::-1]; return s


def card(p, lod):
    m = toy_mat(); k = 5 if lod < 2 else 3
    p.add(tube([CARD + V((0, .1, -3.2)), CARD + V((0, .1, 3.4))], .30, 8 if lod < 2 else 4).paint('c99f6d'), m, 'card'); p.add(board(7.0, 5.8, .9, .45, k).paint(RED).move(CARD + V((0, -.35, 5.9))), m, 'card'); p.add(board(6.2, 5.0, .7, .25, k).paint(WHITE).move(CARD + V((0, -.55, 5.9))), m, 'card')


def number(k, lod=0):
    """The figure for the card, one mesh for every score."""
    p = Piece('Score %d' % k); w = letters(str(k), 3.7, .3, lod); wide = np.ptp(w.v[:, 0]); w.v[:, 0] *= min(1, 5.3 / wide); p.add(w.paint(INK if k < 10 else 'd9261f').move(CARD + V((0, -.62, 5.9)) + UP), toy_mat(), 'card', True); return p


def eyes(p, lod):
    m = toy_mat(); n = (28, 18, 10, 8)[lod]
    for s_ in KIDS:
        c = EYE[s_]; p.add(ball(c, ER, 3 if lod < 2 else 2 if lod == 2 else 1).paint(WHITE), m, 'head')
        inn = -1 if s_ == 'L' else 1
        for w, col, up, lift in ((1.42, TEAL, 0, .03), (1.16, '35c9b8', 0, .045), (.86, INK, 0, .06), (.33, 'ffffff', 1, .09))[:4 if lod < 3 else 3:1 if lod < 2 else 2]:
            look = V((inn * .10, -1, -.02)).normalized(); u = look if not up else (look + V((-.24, 0, .26))).normalized(); q = u.to_track_quat('Y', 'Z').to_matrix(); rr = ER + lift
            g = loft([[c + (u * cos(t) + (q @ V((cos(tau * j / n), 0, sin(tau * j / n)))) * sin(t)) * rr for j in range(n)] for t in (w / ER, w / ER * .5, .002)], True, False); g.f = g.f if (g.normals() @ np.array(u)).mean() > 0 else g.f[:, ::-1]; p.add(g.paint(col), m, 'eye.' + s_)
        k = 10 if lod < 2 else 5; rows = []                        # upper lid: a shell that turns around the middle of the eye
        for i in range(k + 1): e = pi * .52 * max(.0005, i / k); rows.append([c + V((cos(a) * sin(e) * (ER + .16), -sin(e) * 0 + sin(a) * sin(e) * (ER + .16), cos(e) * (ER + .16))) for a in [tau * j / n for j in range(n)]])
        g = loft(rows, True, False); out = g.v - np.array(c); g.f = g.f if (g.normals() * out).sum(1).mean() > 0 else g.f[:, ::-1]; g.c = mix('e8982a', 'f7bb45', (g.v[:, 2] - c.z) / ER); p.add(g, m, 'lid.' + s_)
        if lod < 3: e = pi * .52; q = [c + V((cos(a) * sin(e) * (ER + .18), sin(a) * sin(e) * (ER + .18), cos(e) * (ER + .18))) for a in [tau * j / n for j in range(n + 1)]]; p.add(tube(q, .17, 6 if lod == 0 else 4).paint('b9691c'), m, 'lid.' + s_)
        x = 1 if s_ == 'L' else -1; path = [EYE[s_] + V((x * a, b, z)) for a, b, z in ((-1.9, -1.35, 3.05), (-.7, -1.6, 3.45), (1.0, -1.15, 3.25), (2.7, .1, 2.2))]; path = smooth(path, (5, 3, 2, 1)[lod]); u = np.linspace(0, 1, len(path)); p.add(tube(path, list(.28 + .62 * np.sin(pi * np.clip(u * .86 + .10, 0, 1)) ** .8), (9, 6, 5, 3)[lod], flat=.8).paint('9c5316'), m, 'brow.' + s_)


def visor(p, lod):
    """A judge's cap without a top: a tall panel in front, low at the back."""
    m = toy_mat(); n = (48, 30, 16, 10)[lod]; z0 = 6.5; r0 = math.sqrt(R * R - z0 * z0) + .22; tilt = Matrix.Rotation(radians(-3), 4, 'X') @ Matrix.Rotation(radians(-4), 4, 'Y'); high = lambda a: 1.0 + 3.7 * ((1 + cos(a)) / 2) ** 1.5
    prof = [(-.45, 0), (.05, 0), (.14, .06), (.14, .16), (.02, .9), (0, 1), (-.35, 1), (-.4, .1)]; A = [tau * j / n for j in range(n)]
    s = loft([[V((sin(a) * (r0 + d - .05 * k * high(a)), -cos(a) * (r0 + d - .05 * k * high(a)), z0 + k * high(a))) for a in A] for d, k in prof], True, False); out = s.v * (1, 1, 0); s.f = s.f if (s.normals()[n * 3:n * 5] * out[n * 3:n * 5]).sum() > 0 else s.f[:, ::-1]
    s.c = np.repeat([rgb(c) for c in (RED, 'b52d2a', CREAM, RED, RED, CREAM, CREAM, 'b52d2a')], n, 0); p.add(s.move(tilt), m, 'head')
    W = 1.02; A = np.linspace(-W, W, (25, 15, 9, 5)[lod]); rows = []                                              # the brim
    for off, top in ((0, 0), (1, 0), (1, 1), (0, 1)): rows.append([V((sin(a) * (r := r0 - .1 + off * 1.9 * max(0, cos(a / W * pi / 2)) ** .6), -cos(a) * r, z0 + .0 + top * .34 - off * .55 * cos(a / W * pi / 2))) for a in A])
    rows.append(rows[0]); s = loft(rows, False, False); k = len(A); s.f = s.f if s.normals()[2 * k + k // 2][2] > 0 else s.f[:, ::-1]; s.c = np.repeat([rgb(c) for c in ('8e1f1d', '8e1f1d', 'ff6a55', RED, '8e1f1d')], k, 0); p.add(s.move(tilt), m, 'head', True)
    if lod < 3: w = letters('JUDGE', 1.8, .22, lod); w.v[:, 0] *= 1.12; w = bend(w, lambda x, y, z: (sin(x / r0) * (r0 + .06 - y), -cos(x / r0) * (r0 + .06 - y), z0 + 3.05 + z)); p.add(w.paint(CREAM).move(tilt), m, 'head', True)


def legs(p, lod):
    m = toy_mat()
    for s_ in KIDS:
        x = 1 if s_ == 'L' else -1; k = 5 if lod < 2 else 2; path = smooth([(x * 3.3, -6.2, -8.6), (x * 3.6, -9.6, -9.4), (x * 3.9, -11.6, -11.2), (x * 4.0, -11.9, -13.6)], k); s = tube(path, .95, (10, 7, 5, 4)[lod]); s.c = mix(RIND, CHEESE, (s.v[:, 2] + 14) / 6); p.add(s, m, 'leg.' + s_)
        foot = V((x * 4.1, -12.5, -14.2)); p.add(ball(foot, (1.25, 2.0, .85), 3 if lod == 0 else 2 if lod < 3 else 1).paint(CHEESE), m, 'leg.' + s_)
        s = loft([[foot + V((cos(tau * j / 16) * 1.5 * a, sin(tau * j / 16) * 2.35 * a - .15, z)) for j in range(16)] for a, z in ((.02, -.55), (1, -.55), (1.04, -.75), (1, -.98), (.02, -.98))], True, False); s.f = s.f if s.normals()[24][2] > 0 else s.f[:, ::-1]; p.add(s.paint(TEAL), m, 'leg.' + s_)
        if lod < 3: p.add(tube(smooth([foot + V((-1.35, .5, -.6)), foot + V((-.75, -.7, .62)), foot + V((0, -1.35, .50)), foot + V((.75, -.7, .62)), foot + V((1.35, .5, -.6))], 4), .24, 6).paint(RED), m, 'leg.' + s_)


def cloud(p, lod):
    r = random.Random(12); B = [((0, .5, -12.2), (13.5, 9.5, 3.0)), ((0, 1.2, -14.2), (11, 7.5, 2.4))]
    for i in range(9): a = (i / 8 - .5) * 2; B.append(((a * 12.5, 8.6 - 2.2 * a * a, -2.0 + 6.8 * (1 - a * a) - 3.5 * abs(a) + r.uniform(-1, 1)), r.uniform(4.0, 5.2)))      # backrest
    for q in (-1, 1): B += [((q * 13.6, 3.5, -7.8), 4.6), ((q * 14.4, -1.8, -9.4), 4.3), ((q * 13.8, -6.6, -11.6), (4.6, 4.2, 3.2)), ((q * 17.6, .8, -12.0), 3.4), ((q * 9.6, -6.6, -13.8), 3.3)]
    for i in range(7): B.append(((-9 + 3 * i, -7.0 + abs(i - 3) * .35, -13.9 + r.uniform(-.4, .4)), r.uniform(2.1, 2.9)))
    for i in range(12): a = tau * i / 12; B.append(((cos(a) * 12.5, 2 + sin(a) * 6.5, -14.6), r.uniform(2.2, 3.3)))
    def fn(P):
        d = np.full(P.shape[:-1], 99.)
        for c, q in B: d = smin(d, blob(P, c, q), .5)
        return d
    s = carve(fn, (-21.5, -11.5, -18.5), (21.5, 14.5, 11), (.42, .5, .7, 1.)[lod], int(6500 * LOD[lod]) + 200, 1); a = shade(s, 5.) if lod < 2 else .6 + .4 * s.normals()[:, 2]; h = np.clip((s.v[:, 2] + 17) / 20, 0, 1); s.c = mix(mix('18224a', '374b82', h * 1.2), '8299cc', np.clip((a - .55) / .5, 0, 1) * (.25 + .75 * h)); p.add(s, soft_mat(), 'cloud')
    if lod < 3:
        for i, (x, y, k) in enumerate(((-8.2, -3.2, 1.), (7.6, -4.2, 1.15), (.8, 2.4, .9))):                     # his bolts double as the legs of the sofa
            P = [(-.2, 0), (1.5, 0), (.75, -2.1), (1.9, -2.1), (-.5, -6.4), (.05, -3.2), (-1.0, -3.2)]; s = Shape()
            v = [(x + a * k, y + d, -14.6 + b * k * .82) for d in (-.45, .45) for a, b in P]; n = len(P); tri = [(0, 1, 2), (0, 2, 6), (2, 5, 6), (2, 3, 5), (3, 4, 5)]; f = [t for t in tri] + [tuple(q + n for q in t[::-1]) for t in tri] + [q for j in range(n) for q in ((j, n + j, n + (j + 1) % n), (j, n + (j + 1) % n, (j + 1) % n))]
            s = Shape(v, f); s.f = s.f if s.normals()[1][1] < 0 else s.f; s.c = mix('ffb31f', 'fff08a', (s.v[:, 2] + 20) / 6); p.add(s, toy_mat(), 'bolt_%d' % (i + 1), True)


def nose(p, lod): p.add(ball((0, -10.7, .15), (1.55, 1.45, 1.35), 3 if lod < 2 else 2 if lod < 3 else 1).paint('ff9d3c'), toy_mat(), 'nose')


def big_cheese(lod=0):
    p = Piece('Big Cheese'); p.add(head(lod).copy(), toy_mat(), 'head'); mouth(p, lod); eyes(p, lod); nose(p, lod); visor(p, lod); legs(p, lod); bucket(p, lod); binoculars(p, lod); card(p, lod); cloud(p, lod)
    for s_ in KIDS:
        arm(p, s_, lod); g = glove(lod)
        if s_ == 'L': g.move(Matrix.Diagonal((-1, 1, 1, 1)))
        p.add(g.move(Matrix.Translation(HAND[s_])), toy_mat(), 'hand.' + s_); p.add(ring(HAND[s_] + V((0, .3, -1.45)), .95, .42, 16 if lod < 2 else 8, RED, V((0, -.1, 1)), 7 if lod < 2 else 4), toy_mat(), 'hand.' + s_)
    for s, *_ in p.parts: s.move(UP)
    return p


def cheese_rig():
    B = {'root': ((0, 0, 0), None), 'cloud': (UP + V((0, 0, -13)), 'root'), 'head': (UP + V((0, 0, -9)), 'cloud'), 'nose': (UP + V((0, -9.6, .1)), 'head'), 'bucket': (UP + BUCKET, 'cloud'), 'corn': (UP + BUCKET + V((0, 0, 1.5)), 'bucket'), 'binos': (UP + BINO, 'head')}
    x_ = {'mouth.L': rim(0), 'mouth.R': rim(pi), 'mouth.T': rim(pi / 2), 'mouth.B': rim(-pi / 2)}
    for b, (x, z) in x_.items(): B[b] = (UP + V((x, surface(x, z), z)), 'head')
    for s in KIDS: B['eye.' + s] = (UP + EYE[s], 'head'); B['lid.' + s] = (UP + EYE[s], 'head'); B['brow.' + s] = (UP + EYE[s] + V((0, -1.4, 3.2)), 'head'); B['elbow.' + s] = (UP + ELBOW[s], 'cloud'); B['hand.' + s] = (UP + HAND[s], 'cloud'); B['leg.' + s] = (UP + V(((3.6 if s == 'L' else -3.6), -9.8, -9.6)), 'cloud')
    B['card'] = (UP + CARD, 'hand.L'); B['snack'] = (UP + HAND['R'] + V((.35, -1.35, 2.75)), 'hand.R')
    for i, (x, y) in enumerate(((-8.2, -3.2), (7.6, -4.2), (.8, 2.4))): B['bolt_%d' % (i + 1)] = (UP + V((x, y, -14.6)), 'cloud')
    return skeleton('BigCheese_Rig', B)
